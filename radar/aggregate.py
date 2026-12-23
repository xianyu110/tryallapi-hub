#!/usr/bin/env python3
"""AI API 雷达 · 每日采集脚本

读取 queries.json，通过 GitHub Search API 巡检同领域仓库，生成：
  data/repos.json            当前全量快照（含分类、星标历史）
  data/changes.json          与上一次快照的差异（新增 / 移除 / 星标变化）
  data/history/YYYY-MM-DD.json  当日轻量快照（仅仓库 -> 星标），用于趋势图

只依赖标准库，可在 GitHub Actions 或本地直接运行：
  GITHUB_TOKEN=... python3 aggregate.py
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
HISTORY = DATA / "history"
TZ = timezone(timedelta(hours=8))
UA = "xianyu110-ai-api-radar"
API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": UA,
    "X-GitHub-Api-Version": "2022-11-28",
}
if TOKEN:
    HEADERS["Authorization"] = "Bearer " + TOKEN


def load_config() -> dict:
    with open(ROOT / "queries.json", encoding="utf-8") as f:
        return json.load(f)


def log(msg: str) -> None:
    print(msg, flush=True)


def api(path: str, params: dict | None = None, retries: int = 4):
    """GET api.github.com，返回 (status, data)。失败自动退避重试。"""
    url = API + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    last_err = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                body = resp.read().decode("utf-8", "replace")
                return resp.status, json.loads(body)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:300]
            last_err = f"HTTP {e.code} {body}"
            if e.code == 404:
                return 404, None
            if e.code == 422:  # 非法检索语句，不重试
                return 422, {"message": body}
            if e.code in (403, 429, 500, 502, 503, 504) and attempt < retries - 1:
                wait = 30 if e.code in (403, 429) else 3 * (attempt + 1)
                time.sleep(wait)
                continue
            return e.code, {"message": body}
        except Exception as e:  # noqa: BLE001  IncompleteRead / 超时 / 连接重置
            last_err = repr(e)
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
    return 0, {"message": str(last_err)}


def normalize(item: dict, cfg: dict) -> dict:
    max_chars = int(cfg.get("description_max_chars", 240))
    desc = " ".join(str(item.get("description") or "").split())
    if len(desc) > max_chars:
        desc = desc[: max_chars - 1].rstrip() + "…"
    lic = item.get("license") or {}
    return {
        "full_name": item["full_name"],
        "url": item.get("html_url") or f"https://github.com/{item['full_name']}",
        "description": desc,
        "stars": int(item.get("stargazers_count") or 0),
        "forks": int(item.get("forks_count") or 0),
        "open_issues": int(item.get("open_issues_count") or 0),
        "language": item.get("language"),
        "license": (lic.get("spdx_id") if isinstance(lic, dict) else None) or "",
        "topics": (item.get("topics") or [])[:8],
        "created_at": (item.get("created_at") or "")[:10],
        "pushed_at": (item.get("pushed_at") or "")[:10],
        "archived": bool(item.get("archived")),
        "fork": bool(item.get("fork")),
        "homepage": (item.get("homepage") or "").strip(),
    }


def main() -> int:
    cfg = load_config()
    DATA.mkdir(parents=True, exist_ok=True)
    HISTORY.mkdir(parents=True, exist_ok=True)

    today = datetime.now(TZ).strftime("%Y-%m-%d")
    excluded_owners = {o.lower() for o in cfg.get("exclude_owners", [])}
    min_stars = int(cfg.get("min_stars", 20))
    per_query = int(cfg.get("per_query", 30))
    cap = int(cfg.get("per_category_cap", 30))
    delay = float(cfg.get("search_delay_seconds", 2.5))
    max_age = int(cfg.get("max_age_days", 270))
    cutoff = (datetime.now(TZ) - timedelta(days=max_age)).strftime("%Y-%m-%d")

    log(f"[start] date={today} token={'yes' if TOKEN else 'no'} categories={len(cfg['categories'])}")

    # 上一次快照
    prev_path = DATA / "repos.json"
    prev = {}
    if prev_path.exists():
        try:
            old = json.load(open(prev_path, encoding="utf-8"))
            prev = {r["full_name"]: r for r in old.get("repos", [])}
        except Exception as e:  # noqa: BLE001
            log(f"[warn] 无法读取旧快照: {e}")
    initial = not prev

    selected: dict[str, dict] = {}  # full_name -> record
    stats = {"queries": 0, "query_errors": 0, "candidates": 0, "filtered_out": 0}
    seen_query: set[str] = set()

    for cat in cfg["categories"]:
        key = cat["key"]
        cat_candidates: dict[str, dict] = {}
        pinned: dict[str, dict] = {}
        include_kw = [k.lower() for k in cat.get("include_keywords", [])]
        exclude_kw = [k.lower() for k in cat.get("exclude_keywords", [])]

        def relevant(it: dict) -> bool:
            if not include_kw and not exclude_kw:
                return True
            hay = " ".join(
                [
                    str(it.get("full_name") or ""),
                    str(it.get("description") or ""),
                    " ".join(it.get("topics") or []),
                ]
            ).lower()
            if exclude_kw and any(k in hay for k in exclude_kw):
                return False
            if include_kw and not any(k in hay for k in include_kw):
                return False
            return True

        # 1) 关键词检索
        for q in cat.get("queries", []):
            if q in seen_query:
                continue
            seen_query.add(q)
            stats["queries"] += 1
            status, data = api(
                "/search/repositories",
                {"q": q, "sort": "stars", "order": "desc", "per_page": per_query},
            )
            items = (data or {}).get("items", []) if isinstance(data, dict) else []
            if status != 200:
                stats["query_errors"] += 1
                log(f"[warn] query failed ({status}): {q} -> {str(data)[:120]}")
            log(f"[search] {key} | {q} -> {len(items)}")
            for it in items:
                owner = it["owner"]["login"].lower()
                if owner in excluded_owners or it.get("fork"):
                    continue
                if int(it.get("stargazers_count") or 0) < min_stars:
                    continue
                full = it["full_name"]
                # 同一次运行里，第一个命中的分类为准
                if full not in cat_candidates and full not in selected:
                    if not relevant(it):
                        stats["filtered_out"] += 1
                        continue
                    cat_candidates[full] = it
            time.sleep(delay)

        # 2) 种子仓库（保证核心项目永远在列，不受检索排序影响）
        for full in cat.get("seeds", []):
            if full.lower().split("/")[0] in excluded_owners:
                continue
            status, it = api(f"/repos/{full}")
            if status == 200 and isinstance(it, dict) and not it.get("fork"):
                pinned[it["full_name"]] = it
            else:
                log(f"[warn] seed failed ({status}): {full}")
            time.sleep(0.3)

        # 3) 过滤 + 截断
        pool: dict[str, dict] = {}
        for full, it in cat_candidates.items():
            pushed = (it.get("pushed_at") or "")[:10]
            if it.get("archived"):
                continue
            if pushed and pushed < cutoff and full not in pinned:
                continue
            pool[full] = it
        for full, it in pinned.items():
            pool.setdefault(full, it)

        rows = sorted(pool.values(), key=lambda x: -int(x.get("stargazers_count") or 0))
        keep = rows[:cap]
        pinned_names = set(pinned)
        for it in pinned.values():
            if it["full_name"] not in {k["full_name"] for k in keep}:
                keep.append(it)
        stats["candidates"] += len(rows)

        for it in keep:
            full = it["full_name"]
            if full in selected:
                continue
            rec = normalize(it, cfg)
            rec["category"] = key
            rec["pinned"] = full in pinned_names
            old = prev.get(full, {})
            rec["first_seen"] = old.get("first_seen") or today
            rec["last_seen"] = today
            hist = list(old.get("star_history") or [])
            if hist and hist[-1][0] == today:
                hist[-1] = [today, rec["stars"]]
            elif not hist or hist[-1][1] != rec["stars"]:
                hist.append([today, rec["stars"]])
            rec["star_history"] = hist[-60:]
            selected[full] = rec
        log(f"[category] {key}: pool={len(rows)} kept={len(keep)}")

    repos = sorted(
        selected.values(),
        key=lambda r: (
            next((i for i, c in enumerate(cfg["categories"]) if c["key"] == r["category"]), 99),
            -r["stars"],
        ),
    )

    # ---- 差异计算 ----
    cur_names = {r["full_name"] for r in repos}
    prev_names = set(prev)
    new_repos = []
    if not initial:
        for r in repos:
            if r["full_name"] not in prev_names:
                new_repos.append(
                    {
                        "full_name": r["full_name"],
                        "url": r["url"],
                        "category": r["category"],
                        "stars": r["stars"],
                        "description": r["description"],
                    }
                )
    removed = [
        {
            "full_name": n,
            "url": prev[n].get("url") or f"https://github.com/{n}",
            "category": prev[n].get("category"),
            "stars": prev[n].get("stars", 0),
        }
        for n in sorted(prev_names - cur_names)
    ]
    gains = []
    for r in repos:
        old = prev.get(r["full_name"])
        if not old:
            continue
        delta = r["stars"] - int(old.get("stars") or 0)
        if delta != 0:
            gains.append(
                {
                    "full_name": r["full_name"],
                    "url": r["url"],
                    "category": r["category"],
                    "from": int(old.get("stars") or 0),
                    "to": r["stars"],
                    "delta": delta,
                }
            )
    gains.sort(key=lambda x: (-x["delta"], x["full_name"]))
    new_repos.sort(key=lambda x: (-x["stars"], x["full_name"]))

    by_cat = {}
    for c in cfg["categories"]:
        rows = [r for r in repos if r["category"] == c["key"]]
        by_cat[c["key"]] = {"count": len(rows), "stars": sum(r["stars"] for r in rows)}
    totals = {
        "repos": len(repos),
        "stars": sum(r["stars"] for r in repos),
        "gained": sum(g["delta"] for g in gains),
        "by_category": by_cat,
    }

    prev_totals = None
    changes_path = DATA / "changes.json"
    prev_changes = None
    if changes_path.exists():
        try:
            prev_changes = json.load(open(changes_path, encoding="utf-8"))
            prev_totals = prev_changes.get("totals")
        except Exception:  # noqa: BLE001
            prev_changes = None
    previous_date = None
    if prev_changes and prev_changes.get("date") != today:
        previous_date = prev_changes.get("date")
    elif prev_changes:
        previous_date = prev_changes.get("previous_date")

    changes = {
        "date": today,
        "previous_date": previous_date,
        "initial": initial,
        "totals": totals,
        "previous_totals": prev_totals if previous_date else None,
        "new": new_repos,
        "removed": removed,
        "star_gains": gains,
    }

    with open(prev_path, "w", encoding="utf-8") as f:
        json.dump(
            {"date": today, "totals": totals, "repos": repos},
            f,
            ensure_ascii=False,
            indent=2,
        )
    with open(changes_path, "w", encoding="utf-8") as f:
        json.dump(changes, f, ensure_ascii=False, indent=2)
    with open(HISTORY / f"{today}.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "date": today,
                "totals": totals,
                "repos": {r["full_name"]: r["stars"] for r in repos},
            },
            f,
            ensure_ascii=False,
            indent=1,
        )

    log(f"[done] repos={totals['repos']} stars={totals['stars']} new={len(new_repos)} removed={len(removed)} gains={len(gains)}")
    log(f"[stats] queries={stats['queries']} errors={stats['query_errors']} candidates={stats['candidates']}")

    # GitHub Actions Job Summary
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        lines = [
            f"## AI API 雷达 · {today}",
            "",
            f"- 收录仓库：**{totals['repos']}**，总星标：**{totals['stars']}**",
            f"- 今日新增：**{len(new_repos)}**，移除：**{len(removed)}**，星标变化仓库：**{len(gains)}**",
            "",
        ]
        if new_repos:
            lines += ["### 今日新增", "", "| 仓库 | 分类 | ★ | 简介 |", "|---|---|---:|---|"]
            for r in new_repos[:15]:
                desc = (r["description"] or "").replace("|", "\\|")[:80]
                lines.append(f"| [{r['full_name']}]({r['url']}) | {r['category']} | {r['stars']} | {desc} |")
            lines.append("")
        top_gains = [g for g in gains if g["delta"] > 0][:10]
        if top_gains:
            lines += ["### 星标增长 Top", "", "| 仓库 | 变化 |", "|---|---|"]
            for g in top_gains:
                lines.append(f"| [{g['full_name']}]({g['url']}) | +{g['delta']} ({g['from']} → {g['to']}) |")
            lines.append("")
        with open(summary, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
