#!/usr/bin/env python3
"""AI API 雷达 · 渲染脚本

读取 data/repos.json、data/changes.json、data/history/*.json 与 queries.json，
生成根目录 README.md 与可直接托管的单页应用 index.html。
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
HISTORY = DATA / "history"
TZ = timezone(timedelta(hours=8))


def load_json(path: Path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return default


def esc(text: str) -> str:
    return (
        str(text or "")
        .replace("|", "\\|")
        .replace("\n", " ")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def fmt(n: int) -> str:
    return f"{int(n):,}"


def clip(text: str, n: int) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def trend_from_history(limit: int = 30) -> list[dict]:
    rows = []
    if HISTORY.exists():
        for p in sorted(HISTORY.glob("*.json")):
            d = load_json(p, {})
            totals = d.get("totals") or {}
            if totals:
                rows.append(
                    {
                        "date": d.get("date") or p.stem,
                        "repos": int(totals.get("repos") or 0),
                        "stars": int(totals.get("stars") or 0),
                    }
                )
    return rows[-limit:]


# --------------------------------------------------------------------------
# README
# --------------------------------------------------------------------------
def build_readme(cfg: dict, snap: dict, changes: dict, trend: list[dict]) -> str:
    site = cfg["site"]
    cats = cfg["categories"]
    cat_meta = {c["key"]: c for c in cats}
    repos = snap["repos"]
    totals = snap["totals"]
    date = snap["date"]
    initial = bool(changes.get("initial"))
    gains_map = {g["full_name"]: g["delta"] for g in changes.get("star_gains", [])}

    L: list[str] = []
    A = L.append

    # 顶部
    A("<div align=\"center\">")
    A("")
    A("# 🛰️ AI API 雷达 · AI API Radar")
    A("")
    A("**每天自动巡检 GitHub 上「AI API 中转 / 聚合网关 / 比价 / 免费额度 / 真伪检测」类仓库**")
    A("")
    A(f"<sub>TryAllAPI 实测汇总站内子页面 · 每日自动同步到 `{site['repo']}`</sub>")
    A("")
    A(
        f"[![Daily Radar](https://img.shields.io/github/actions/workflow/status/{site['repo']}/radar.yml?label=daily&style=flat-square)](https://github.com/{site['repo']}/actions/workflows/radar.yml)"
    )
    A(
        f"![repos](https://img.shields.io/badge/repos-{totals['repos']}-5eead4?style=flat-square)"
        f" ![stars](https://img.shields.io/badge/stars-{totals['stars']}-818cf8?style=flat-square)"
        f" ![updated](https://img.shields.io/badge/updated-{date}-93a0c2?style=flat-square)"
    )
    A("")
    A(
        f"**[🌐 打开可视化雷达站点]({site['pages_url']})** · "
        f"**[📚 TryAllAPI 278 模型实测汇总]({site['hub_url']})** · "
        f"**[🔑 TryAllAPI]({site['service_url']})**"
    )
    A("")
    A("</div>")
    A("")
    A("> 本文件由 GitHub Actions 每日自动生成，请勿手工编辑（下次运行会覆盖）。")
    A("> 想调整关注范围，改 [`queries.json`](queries.json) 后提交即可。")
    A("")

    # 速览
    A(f"## 📊 {date} 速览")
    A("")
    prev_stars = (changes.get("previous_totals") or {}).get("stars")
    star_line = f"{fmt(totals['stars'])}"
    if prev_stars is not None:
        diff = totals["stars"] - int(prev_stars)
        star_line += f"（较上次 {'+' if diff >= 0 else ''}{fmt(diff)}）"
    A("| 指标 | 数值 |")
    A("| --- | --- |")
    A(f"| 收录仓库 | **{fmt(totals['repos'])}** |")
    A(f"| 总星标 | **{star_line}** |")
    A(f"| 关注分类 | {len(cats)} 类 |")
    A(f"| 今日新增 | {len(changes.get('new', []))} 个 |")
    A(f"| 今日移除 | {len(changes.get('removed', []))} 个 |")
    A(f"| 星标变化仓库 | {len(changes.get('star_gains', []))} 个 |")
    A("")

    if initial:
        A(
            f"> 🚀 **首日基线**：本次首次采集共收录 {totals['repos']} 个仓库，明日 08:17（北京时间）起将输出每日新增、移除与星标变化。"
        )
        A("")
    else:
        new_list = changes.get("new", [])
        A("### 🆕 今日新增")
        A("")
        if new_list:
            A("| 仓库 | 分类 | ★ | 简介 |")
            A("| --- | --- | ---: | --- |")
            for r in new_list[:12]:
                cm = cat_meta.get(r["category"], {})
                A(
                    f"| [{r['full_name']}]({r['url']}) | {cm.get('icon','')} {cm.get('name', r['category'])} | {fmt(r['stars'])} | {esc(clip(r['description'], 70))} |"
                )
            if len(new_list) > 12:
                A("")
                A(f"其余 {len(new_list) - 12} 个新增仓库见 [雷达站点]({site['pages_url']})。")
            A("")
        else:
            A("今日暂无新进入榜单的仓库。")
            A("")

        up = [g for g in changes.get("star_gains", []) if g["delta"] > 0][:10]
        A("### 📈 星标增长 Top 10")
        A("")
        if up:
            A("| # | 仓库 | 分类 | 变化 | 当前 ★ |")
            A("| ---: | --- | --- | ---: | ---: |")
            for i, g in enumerate(up, 1):
                cm = cat_meta.get(g["category"], {})
                A(
                    f"| {i} | [{g['full_name']}]({g['url']}) | {cm.get('icon','')} {cm.get('name', g['category'])} | +{fmt(g['delta'])} | {fmt(g['to'])} |"
                )
            A("")
        else:
            A("今日暂无星标增长记录。")
            A("")

        down = [g for g in changes.get("star_gains", []) if g["delta"] < 0][:10]
        if down:
            A("### 📉 星标减少")
            A("")
            A("| 仓库 | 变化 | 当前 ★ |")
            A("| --- | ---: | ---: |")
            for g in down:
                A(f"| [{g['full_name']}]({g['url']}) | {fmt(g['delta'])} | {fmt(g['to'])} |")
            A("")

    # 分类榜单
    A("## 🗂️ 分类榜单")
    A("")
    A("| 分类 | 仓库数 | 总星标 |")
    A("| --- | ---: | ---: |")
    for c in cats:
        rows = [r for r in repos if r["category"] == c["key"]]
        A(f"| {c['icon']} [{c['name']}](#{c['key']}) | {len(rows)} | {fmt(sum(r['stars'] for r in rows))} |")
    A("")

    for c in cats:
        rows = [r for r in repos if r["category"] == c["key"]]
        if not rows:
            continue
        A(f"<a id=\"{c['key']}\"></a>")
        A("")
        A(f"### {c['icon']} {c['name']}")
        A("")
        A(f"{c['desc']}")
        A("")
        A("| # | 仓库 | ★ | 今日 Δ | 简介 | 最近推送 |")
        A("| ---: | --- | ---: | ---: | --- | --- |")
        for i, r in enumerate(rows[:15], 1):
            d = gains_map.get(r["full_name"], 0)
            delta = f"+{fmt(d)}" if d > 0 else (fmt(d) if d < 0 else "—")
            desc = esc(clip(r["description"], 62)) or "（无简介）"
            A(
                f"| {i} | [{r['full_name']}]({r['url']}) | {fmt(r['stars'])} | {delta} | {desc} | {r['pushed_at']} |"
            )
        if len(rows) > 15:
            A("")
            A(f"还有 {len(rows) - 15} 个同分类仓库，见 [雷达站点]({site['pages_url']}) 完整列表。")
        A("")

    # 数据说明
    A("## 🧭 数据与文件")
    A("")
    A("| 文件 | 说明 |")
    A("| --- | --- |")
    A("| [`data/repos.json`](data/repos.json) | 最新全量快照：分类、星标、星标历史、语言、License、topics 等 |")
    A("| [`data/changes.json`](data/changes.json) | 与上一次快照的差异：新增、移除、星标变化 |")
    A(f"| [`data/history/`](data/history) | 每日轻量快照（仓库 → 星标），用于趋势图 |")
    A(f"| [`index.html`](index.html) | 可视化雷达站点（搜索 / 分类筛选 / 排序 / 趋势图），线上地址 {site['pages_url']} |")
    A(f"| [`queries.json`](queries.json) | 检索配置：分类、搜索语句、种子仓库、阈值 |")
    A("| [`aggregate.py`](aggregate.py) | 采集与 Diff（仅用 Python 标准库） |")
    A("| [`render.py`](render.py) | 生成 README 与站点页面 |")
    A("")

    A("## ⚙️ 自动化")
    A("")
    A("- 工作流：[`radar.yml`](../.github/workflows/radar.yml)，`cron: 17 0 * * *`（北京时间每日 08:17），也支持在 Actions 页手动触发。")
    A("- 每次运行：检索 GitHub → 合并去重 → 与上次快照 Diff → 更新 `radar/data/`、`radar/README.md`、`radar/index.html` → 自动提交到 `main` → 部署 Pages → 向 IndexNow 提交雷达页 URL。")
    A("- 筛选规则：排除 fork、归档仓库、自家仓库；默认 `stars >= 20` 且 270 天内有过推送（种子仓库不受这两条限制）。")
    A("- 适配自己的口味：修改 [`queries.json`](queries.json) 的 `categories[].queries`、`seeds`、`min_stars`，提交后下一次运行生效。")
    A("")

    A("## 🔗 相关入口")
    A("")
    A(
        f"- **TryAllAPI**：OpenAI 兼容的多模型 API 网关，一个 Key 调用 GPT / Claude / Gemini / DeepSeek / Grok 等模型，Base URL `{site['api_base']}` → {site['service_url']}"
    )
    A(f"- **TryAllAPI 278 模型实测汇总**：每个模型一篇文章 + 实操截图 + 价格 → {site['hub_url']}")
    A(f"- **本雷达的可视化站点**：搜索、分类筛选、星标趋势 → {site['pages_url']}")
    A("")
    A("## 📮 联系与反馈")
    A("")
    A(f"- 推荐新仓库 / 纠正分类 / 建议新检索词：[在 tryallapi-hub 提交 Issue]({site['contact_url']})")
    A("- 自动化异常或数据问题：同样走 Issue 反馈，或直接在本仓库开 Issue。")
    A("")
    A("## 📄 说明")
    A("")
    A("- 所有数据来自 GitHub 公开 API，仅做索引与聚合，仓库内容与商标归各自作者所有。")
    A("- 星标、简介等为采集时点快照，可能滞后于 GitHub 实时页面。")
    A("- 本仓库代码以 MIT 许可发布，详见 [LICENSE](LICENSE)。")
    A("")
    return "\n".join(L)


# --------------------------------------------------------------------------
# 站点
# --------------------------------------------------------------------------
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI API 雷达 · 每日自动巡检 GitHub 同类仓库</title>
<meta name="description" content="每天自动汇总 GitHub 上 AI API 中转、聚合网关、比价、免费额度与真伪检测类仓库，含星标趋势与每日变化。">
<style>
:root{
  --bg:#080d1c; --bg-soft:#0d1530; --card:rgba(255,255,255,.045); --card-hover:rgba(255,255,255,.075);
  --line:rgba(255,255,255,.10); --line-strong:rgba(255,255,255,.18);
  --text:#e9edfb; --muted:#94a2c4; --faint:#6b7899;
  --accent:#5eead4; --accent2:#818cf8; --up:#34d399; --down:#f87171; --gold:#fbbf24;
  --shadow:0 18px 50px rgba(0,0,0,.42);
}
@media (prefers-color-scheme: light){
  :root{
    --bg:#f4f6fd; --bg-soft:#ffffff; --card:#ffffff; --card-hover:#f8faff;
    --line:rgba(15,23,42,.10); --line-strong:rgba(15,23,42,.18);
    --text:#0f172a; --muted:#4b5875; --faint:#7a87a3;
    --accent:#0d9488; --accent2:#4f46e5; --up:#059669; --down:#dc2626; --gold:#b45309;
    --shadow:0 12px 34px rgba(15,23,42,.10);
  }
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0;background:var(--bg);color:var(--text);
  font-family:"Inter","PingFang SC","Microsoft YaHei",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
  -webkit-font-smoothing:antialiased;line-height:1.55;
}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1160px;margin:0 auto;padding:0 22px}
.hero{position:relative;padding:64px 0 34px;overflow:hidden}
.hero::before{
  content:"";position:absolute;inset:-30% -10% auto;height:520px;pointer-events:none;
  background:
    radial-gradient(42% 55% at 22% 38%,rgba(94,234,212,.20),transparent 70%),
    radial-gradient(40% 60% at 78% 28%,rgba(129,140,248,.24),transparent 70%);
  filter:blur(8px);
}
.hero .wrap{position:relative}
.eyebrow{font-size:12px;letter-spacing:.22em;text-transform:uppercase;color:var(--accent);font-weight:700}
h1{font-size:clamp(34px,6vw,58px);line-height:1.06;margin:14px 0 10px;letter-spacing:-.02em;font-weight:800}
h1 span{background:linear-gradient(92deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;color:transparent}
.lead{max-width:720px;color:var(--muted);font-size:clamp(15px,1.6vw,18px);margin:0 0 22px}
.hero-actions{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:18px}
.btn{display:inline-flex;align-items:center;gap:8px;padding:11px 18px;border-radius:12px;font-weight:650;font-size:14px;border:1px solid transparent;transition:transform .15s ease,box-shadow .15s ease}
.btn:hover{text-decoration:none;transform:translateY(-1px)}
.btn.primary{background:linear-gradient(92deg,var(--accent),var(--accent2));color:#061021;box-shadow:0 10px 28px rgba(94,234,212,.22)}
.btn.ghost{border-color:var(--line-strong);color:var(--text);background:var(--card)}
.meta{color:var(--faint);font-size:13px;display:flex;flex-wrap:wrap;gap:8px 18px}
.dot{width:7px;height:7px;border-radius:50%;background:var(--up);display:inline-block;margin-right:7px;box-shadow:0 0 0 4px rgba(52,211,153,.16)}
section{padding:6px 0}
.grid-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:8px 0 18px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px}
.stat .k{color:var(--muted);font-size:12.5px;letter-spacing:.04em}
.stat .v{font-size:27px;font-weight:800;letter-spacing:-.02em;margin-top:4px;font-variant-numeric:tabular-nums}
.stat .s{font-size:12.5px;color:var(--faint);margin-top:2px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px 22px;box-shadow:var(--shadow)}
.panel h3{margin:0 0 4px;font-size:15px;font-weight:700}
.panel .sub{color:var(--faint);font-size:12.5px;margin-bottom:10px}
#trend{width:100%;height:170px;display:block}
.tools{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:20px 0 10px}
.search{position:relative;flex:1 1 280px}
.search input{
  width:100%;padding:12px 14px 12px 40px;border-radius:12px;border:1px solid var(--line);
  background:var(--card);color:var(--text);font-size:14px;outline:none;transition:border-color .15s ease,box-shadow .15s ease;
}
.search input:focus{border-color:var(--accent);box-shadow:0 0 0 3px rgba(94,234,212,.15)}
.search svg{position:absolute;left:13px;top:50%;transform:translateY(-50%);width:16px;height:16px;color:var(--faint)}
select{
  padding:12px 14px;border-radius:12px;border:1px solid var(--line);background:var(--bg-soft);color:var(--text);
  font-size:14px;outline:none;cursor:pointer;
}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 14px}
.chip{
  padding:7px 13px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--muted);
  font-size:13px;cursor:pointer;user-select:none;transition:all .15s ease;
}
.chip:hover{border-color:var(--line-strong);color:var(--text)}
.chip.active{background:linear-gradient(92deg,rgba(94,234,212,.18),rgba(129,140,248,.20));border-color:var(--accent);color:var(--text);font-weight:650}
.count{color:var(--faint);font-size:13px;margin:2px 0 14px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:14px}
.card{
  background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 17px 14px;
  display:flex;flex-direction:column;gap:9px;transition:transform .15s ease,border-color .15s ease,background .15s ease;
}
.card:hover{transform:translateY(-2px);border-color:var(--line-strong);background:var(--card-hover)}
.card .top{display:flex;justify-content:space-between;gap:10px;align-items:center}
.pill{font-size:11.5px;padding:3px 9px;border-radius:999px;background:rgba(129,140,248,.14);color:var(--accent2);border:1px solid rgba(129,140,248,.25);white-space:nowrap}
.pin{font-size:11.5px;color:var(--gold);white-space:nowrap}
.card h4{margin:0;font-size:16px;line-height:1.3;word-break:break-word;font-weight:700}
.card h4 a{color:var(--text)}
.card h4 a:hover{color:var(--accent)}
.card h4 .owner{color:var(--faint);font-weight:500}
.card p{margin:0;color:var(--muted);font-size:13.5px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;min-height:20px}
.topics{display:flex;flex-wrap:wrap;gap:6px}
.topic{font-size:11px;color:var(--faint);padding:2px 8px;border-radius:999px;border:1px solid var(--line)}
.card .foot{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:auto;padding-top:6px;border-top:1px dashed var(--line);color:var(--faint);font-size:12.5px}
.stars{display:inline-flex;align-items:center;gap:6px;color:var(--text);font-weight:700;font-size:13.5px;font-variant-numeric:tabular-nums}
.up{color:var(--up);font-size:12px;font-weight:650}
.down{color:var(--down);font-size:12px;font-weight:650}
.spark{width:74px;height:22px;flex:none}
.empty{padding:44px 20px;text-align:center;color:var(--muted);border:1px dashed var(--line-strong);border-radius:16px}
footer{margin-top:34px;padding:26px 0 40px;border-top:1px solid var(--line);color:var(--faint);font-size:13px}
footer .row{display:flex;flex-wrap:wrap;gap:10px 22px;justify-content:space-between}
@media (max-width:820px){
  .grid-stats{grid-template-columns:repeat(2,1fr)}
  .hero{padding-top:44px}
}
</style>
</head>
<body>
<header class="hero">
  <div class="wrap">
    <div class="eyebrow">AI API Radar · 每日自动巡检</div>
    <h1>AI API <span>雷达</span></h1>
    <p class="lead">每天自动汇总 GitHub 上「AI API 中转 / 聚合网关 / 比价雷达 / 免费额度 / 真伪检测」类仓库：谁在涨星、谁是新面孔、谁悄悄停更，一页看清。</p>
    <div class="hero-actions">
      <a class="btn primary" href="%%SERVICE_URL%%" target="_blank" rel="noopener">🔑 TryAllAPI · 一个 Key 调用全部模型</a>
      <a class="btn ghost" href="%%HUB_URL%%" target="_blank" rel="noopener">📚 278 个模型实测汇总</a>
      <a class="btn ghost" href="%%REPO_URL%%" target="_blank" rel="noopener">⭐ 雷达源码</a>
    </div>
    <div class="meta">
      <span><i class="dot"></i>数据快照：<strong id="updated">—</strong></span>
      <span>每日北京时间 08:17 自动同步</span>
      <span>数据来源：GitHub 公开 API</span>
      <span>TryAllAPI 实测站子页面</span>
    </div>
  </div>
</header>

<section class="wrap">
  <div class="grid-stats">
    <div class="stat"><div class="k">收录仓库</div><div class="v" id="stat-repos">—</div><div class="s" id="stat-repos-sub">—</div></div>
    <div class="stat"><div class="k">总星标</div><div class="v" id="stat-stars">—</div><div class="s" id="stat-stars-sub">—</div></div>
    <div class="stat"><div class="k">关注分类</div><div class="v" id="stat-cats">—</div><div class="s">中转 / 网关 / 比价 / 免费 / 检测</div></div>
    <div class="stat"><div class="k">今日新增</div><div class="v" id="stat-new">—</div><div class="s" id="stat-new-sub">—</div></div>
  </div>
</section>

<section class="wrap" id="trend-section">
  <div class="panel">
    <h3>总星标趋势</h3>
    <div class="sub" id="trend-sub">按每日快照统计</div>
    <svg id="trend" viewBox="0 0 1000 170" preserveAspectRatio="none" role="img" aria-label="总星标趋势图"></svg>
  </div>
</section>

<section class="wrap">
  <div class="tools">
    <div class="search">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
      <input id="q" type="search" placeholder="搜索仓库名、简介、话题，例如 relay / 中转 / 比价 / gemini">
    </div>
    <select id="sort" aria-label="排序方式">
      <option value="stars">按星标数 ↓</option>
      <option value="delta">按今日增长 ↓</option>
      <option value="pushed">按最近推送 ↓</option>
      <option value="name">按名称 A→Z</option>
    </select>
  </div>
  <div class="chips" id="chips"></div>
  <div class="count" id="count"></div>
  <div class="cards" id="cards"></div>
</section>

<footer>
  <div class="wrap row">
    <div>数据来自 GitHub 公开 API，仅做索引与聚合；仓库内容与商标归各自作者所有。</div>
    <div>由 <a href="%%REPO_URL%%" target="_blank" rel="noopener">tryallapi-hub / radar</a> 每日自动同步 · <a href="%%CONTACT_URL%%" target="_blank" rel="noopener">推荐 / 纠错</a></div>
  </div>
</footer>

<script id="radar-data" type="application/json">%%DATA_JSON%%</script>
<script>
(function(){
  var data = JSON.parse(document.getElementById('radar-data').textContent);
  var repos = data.repos || [];
  var cats = data.categories || [];
  var trend = data.trend || [];
  var catMap = {};
  cats.forEach(function(c){ catMap[c.key] = c; });

  function fmt(n){ return Number(n).toLocaleString('en-US'); }
  function esc(s){
    return String(s == null ? '' : s)
      .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
      .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
  }

  // ---- 头部统计 ----
  document.getElementById('updated').textContent = data.date || '—';
  document.getElementById('stat-repos').textContent = fmt(data.totals.repos || 0);
  document.getElementById('stat-stars').textContent = fmt(data.totals.stars || 0);
  document.getElementById('stat-cats').textContent = cats.length;
  var newCount = (data.changes && data.changes.new) ? data.changes.new.length : 0;
  document.getElementById('stat-new').textContent = data.initial ? '基线' : fmt(newCount);
  var starSub = '较上次 —';
  if (data.changes && data.changes.previous_totals){
    var diff = (data.totals.stars || 0) - (data.changes.previous_totals.stars || 0);
    starSub = '较' + (data.changes.previous_date || '上次') + ' ' + (diff >= 0 ? '+' : '') + fmt(diff);
  } else if (data.initial) { starSub = '首日基线快照'; }
  document.getElementById('stat-stars-sub').textContent = starSub;
  document.getElementById('stat-repos-sub').textContent = data.initial ? '首日基线' : ('较上次 ' + ((data.changes && data.changes.new) ? '+' + newCount : '±0'));

  // ---- 趋势图 ----
  (function drawTrend(){
    var svg = document.getElementById('trend');
    if (!trend || trend.length < 2){
      document.getElementById('trend-sub').textContent = '已记录 ' + (trend ? trend.length : 0) + ' 天快照，积累 2 天以上后显示趋势曲线';
      svg.style.display = 'none';
      return;
    }
    var W = 1000, H = 170, padL = 8, padR = 8, padT = 16, padB = 26;
    var vals = trend.map(function(t){ return t.stars; });
    var min = Math.min.apply(null, vals), max = Math.max.apply(null, vals);
    if (min === max){ min = min * 0.98; max = max * 1.02 + 1; }
    var stepX = (W - padL - padR) / (trend.length - 1);
    function x(i){ return padL + i * stepX; }
    function y(v){ return padT + (H - padT - padB) * (1 - (v - min) / (max - min)); }
    var pts = trend.map(function(t, i){ return x(i).toFixed(1) + ',' + y(t.stars).toFixed(1); });
    var line = 'M' + pts.join(' L');
    var area = line + ' L' + x(trend.length - 1).toFixed(1) + ',' + (H - padB) + ' L' + x(0).toFixed(1) + ',' + (H - padB) + ' Z';
    var first = trend[0], last = trend[trend.length - 1];
    var grid = '';
    for (var g = 1; g <= 3; g++){
      var gy = padT + (H - padT - padB) * g / 4;
      grid += '<line x1="0" y1="' + gy + '" x2="' + W + '" y2="' + gy + '" stroke="currentColor" stroke-opacity=".08" stroke-width="1"/>';
    }
    svg.innerHTML =
      '<defs><linearGradient id="tg" x1="0" y1="0" x2="0" y2="1">' +
      '<stop offset="0%" stop-color="#5eead4" stop-opacity=".34"/><stop offset="100%" stop-color="#818cf8" stop-opacity="0"/></linearGradient></defs>' +
      grid +
      '<path d="' + area + '" fill="url(#tg)"/>' +
      '<path d="' + line + '" fill="none" stroke="#5eead4" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>' +
      '<circle cx="' + x(trend.length - 1).toFixed(1) + '" cy="' + y(last.stars).toFixed(1) + '" r="4.5" fill="#5eead4"/>' +
      '<text x="' + (W - padR) + '" y="12" text-anchor="end" fill="currentColor" fill-opacity=".72" font-size="12">' + fmt(last.stars) + ' ★</text>' +
      '<text x="0" y="' + (H - 6) + '" fill="currentColor" fill-opacity=".5" font-size="12">' + esc(first.date) + '</text>' +
      '<text x="' + W + '" y="' + (H - 6) + '" text-anchor="end" fill="currentColor" fill-opacity=".5" font-size="12">' + esc(last.date) + '</text>';
  })();

  // ---- 筛选条 ----
  var state = { q: '', cat: 'all', sort: 'stars' };
  var chips = document.getElementById('chips');
  var counts = {};
  repos.forEach(function(r){ counts[r.category] = (counts[r.category] || 0) + 1; });
  var chipDefs = [{ key: 'all', icon: '✦', name: '全部', n: repos.length }].concat(
    cats.map(function(c){ return { key: c.key, icon: c.icon, name: c.name.split(' · ')[0], n: counts[c.key] || 0 }; })
  );
  chips.innerHTML = chipDefs.map(function(c, i){
    return '<button class="chip' + (i === 0 ? ' active' : '') + '" data-cat="' + esc(c.key) + '">' + esc(c.icon) + ' ' + esc(c.name) + ' <span style="opacity:.6">' + c.n + '</span></button>';
  }).join('');
  chips.addEventListener('click', function(e){
    var btn = e.target.closest('.chip');
    if (!btn) return;
    state.cat = btn.getAttribute('data-cat');
    Array.prototype.forEach.call(chips.querySelectorAll('.chip'), function(b){ b.classList.toggle('active', b === btn); });
    render();
  });
  document.getElementById('q').addEventListener('input', function(e){ state.q = e.target.value.trim().toLowerCase(); render(); });
  document.getElementById('sort').addEventListener('change', function(e){ state.sort = e.target.value; render(); });

  function sparkline(hist){
    if (!hist || hist.length < 2) return '';
    var w = 74, h = 22, pad = 2;
    var vals = hist.map(function(p){ return p[1]; });
    var min = Math.min.apply(null, vals), max = Math.max.apply(null, vals);
    if (min === max){ min -= 1; max += 1; }
    var pts = hist.map(function(p, i){
      var px = pad + (w - pad * 2) * (hist.length === 1 ? 0 : i / (hist.length - 1));
      var py = pad + (h - pad * 2) * (1 - (p[1] - min) / (max - min));
      return px.toFixed(1) + ',' + py.toFixed(1);
    }).join(' ');
    return '<svg class="spark" viewBox="0 0 ' + w + ' ' + h + '" aria-hidden="true"><polyline fill="none" stroke="#5eead4" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" points="' + pts + '"/></svg>';
  }

  function cardHtml(r){
    var c = catMap[r.category] || { icon: '•', name: r.category };
    var parts = r.full_name.split('/');
    var owner = parts[0], name = parts.slice(1).join('/');
    var delta = r.delta || 0;
    var deltaHtml = delta > 0 ? '<span class="up">▲ +' + fmt(delta) + '</span>'
                  : delta < 0 ? '<span class="down">▼ ' + fmt(delta) + '</span>' : '';
    var topics = (r.topics || []).slice(0, 4).map(function(t){ return '<span class="topic">' + esc(t) + '</span>'; }).join('');
    return '<article class="card">' +
      '<div class="top"><span class="pill">' + esc(c.icon) + ' ' + esc(c.name) + '</span>' + (r.pinned ? '<span class="pin">★ 种子</span>' : '') + '</div>' +
      '<h4><a href="' + esc(r.url) + '" target="_blank" rel="noopener"><span class="owner">' + esc(owner) + '/</span>' + esc(name) + '</a></h4>' +
      '<p>' + (esc(r.description) || '（作者未填写简介）') + '</p>' +
      (topics ? '<div class="topics">' + topics + '</div>' : '') +
      '<div class="foot">' +
        '<span class="stars">★ ' + fmt(r.stars) + ' ' + deltaHtml + '</span>' +
        '<span>' + (r.language ? esc(r.language) + ' · ' : '') + '推送 ' + esc((r.pushed_at || '').slice(5)) + '</span>' +
        sparkline(r.star_history) +
      '</div>' +
      '</article>';
  }

  function render(){
    var list = repos.filter(function(r){
      if (state.cat !== 'all' && r.category !== state.cat) return false;
      if (!state.q) return true;
      var hay = (r.full_name + ' ' + (r.description || '') + ' ' + (r.topics || []).join(' ') + ' ' + (r.language || '')).toLowerCase();
      return hay.indexOf(state.q) !== -1;
    });
    if (state.sort === 'stars') list.sort(function(a, b){ return b.stars - a.stars; });
    else if (state.sort === 'delta') list.sort(function(a, b){ return (b.delta || 0) - (a.delta || 0) || b.stars - a.stars; });
    else if (state.sort === 'pushed') list.sort(function(a, b){ return String(b.pushed_at).localeCompare(String(a.pushed_at)) || b.stars - a.stars; });
    else list.sort(function(a, b){ return a.full_name.toLowerCase().localeCompare(b.full_name.toLowerCase()); });

    document.getElementById('count').textContent = '显示 ' + list.length + ' / ' + repos.length + ' 个仓库' + (data.initial ? '（首日基线）' : '');
    var box = document.getElementById('cards');
    if (!list.length){
      box.innerHTML = '<div class="empty" style="grid-column:1/-1">没有匹配的仓库，试试换个关键词或切换分类。</div>';
      return;
    }
    box.innerHTML = list.map(cardHtml).join('');
  }
  render();
})();
</script>
</body>
</html>
"""


def build_html(cfg: dict, snap: dict, changes: dict, trend: list[dict]) -> str:
    site = cfg["site"]
    cats = cfg["categories"]
    date = snap["date"]
    gains_map = {g["full_name"]: g["delta"] for g in changes.get("star_gains", [])}

    repos_out = []
    for r in snap["repos"]:
        repos_out.append(
            {
                "full_name": r["full_name"],
                "url": r["url"],
                "description": r["description"],
                "stars": r["stars"],
                "forks": r["forks"],
                "language": r["language"],
                "license": r["license"],
                "topics": r["topics"],
                "pushed_at": r["pushed_at"],
                "created_at": r["created_at"],
                "category": r["category"],
                "first_seen": r["first_seen"],
                "pinned": bool(r.get("pinned")),
                "delta": int(gains_map.get(r["full_name"], 0)),
                "star_history": (r.get("star_history") or [])[-14:],
            }
        )

    payload = {
        "date": date,
        "initial": bool(changes.get("initial")),
        "totals": snap["totals"],
        "changes": {
            "previous_date": changes.get("previous_date"),
            "previous_totals": changes.get("previous_totals"),
            "new": changes.get("new", [])[:60],
            "removed": changes.get("removed", [])[:60],
        },
        "categories": [
            {"key": c["key"], "name": c["name"], "icon": c["icon"], "desc": c["desc"]} for c in cats
        ],
        "repos": repos_out,
        "trend": trend,
    }
    data_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    html = HTML_TEMPLATE
    replacements = {
        "%%SERVICE_URL%%": site["service_url"],
        "%%HUB_URL%%": site["hub_url"],
        "%%REPO_URL%%": site.get("source_url") or f"https://github.com/{site['repo']}/tree/main/radar",
        "%%CONTACT_URL%%": site["contact_url"],
        "%%DATA_JSON%%": data_json,
    }
    for k, v in replacements.items():
        html = html.replace(k, v)
    return html


def main() -> None:
    cfg = json.load(open(ROOT / "queries.json", encoding="utf-8"))
    snap = load_json(DATA / "repos.json")
    changes = load_json(DATA / "changes.json", {})
    if not snap:
        raise SystemExit("data/repos.json 不存在，请先运行 aggregate.py")
    trend = trend_from_history()

    readme = build_readme(cfg, snap, changes, trend)
    with open(ROOT / "README.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)

    html = build_html(cfg, snap, changes, trend)
    with open(ROOT / "index.html", "w", encoding="utf-8", newline="\n") as f:
        f.write(html)

    print(f"[render] README.md {len(readme)} chars, index.html {len(html)} chars, repos={len(snap['repos'])}, trend_days={len(trend)}")


if __name__ == "__main__":
    main()
