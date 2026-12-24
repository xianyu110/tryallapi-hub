#!/usr/bin/env python3
"""检测 TryAllAPI 新上架 / 下架 / 变更的模型，自动同步快照并重建整站。

用法：
    python sync_models.py                 # 检查并同步；无变化不写任何文件
    python sync_models.py --dry-run       # 只打印差异，不写文件
    python sync_models.py --force         # 即使无差异也强制重建
    python sync_models.py --pricing-file F --status-file S   # 用本地文件代替线上接口（调试）

CI 输出（写入 $GITHUB_OUTPUT）：
    changed=true|false
    summary=+N 新增 / -N 下架 / ~N 变更
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
CN_TZ = dt.timezone(dt.timedelta(hours=8))
PRICING_URL = "https://tryallapi.com/api/pricing"
STATUS_URL = "https://tryallapi.com/api/status"
HISTORY_FILE = "sync-history.json"
MIN_MODELS = 100  # 低于此数量视为接口异常，拒绝覆盖

# 这些字段每次请求都会变（调用量），不参与「是否有变化」判断
VOLATILE_KEYS = {"usage_count"}


def log(msg):
    print(msg, flush=True)


def fetch(url, attempts=4, timeout=45):
    """绕过本机代理直连，失败自动重试。返回 (bytes, status)。"""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    last = None
    for i in range(1, attempts + 1):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (tryallapi-hub sync)", "Accept": "application/json"},
            )
            with opener.open(req, timeout=timeout) as resp:
                return resp.read(), resp.status
        except Exception as e:  # noqa: BLE001
            last = e
            log(f"[fetch] 第 {i}/{attempts} 次失败 {url}: {e!r}")
            if i < attempts:
                time.sleep(3 * i)
    raise RuntimeError(f"无法拉取 {url}: {last}")


def fingerprint(record):
    clean = {k: v for k, v in record.items() if k not in VOLATILE_KEYS}
    blob = json.dumps(clean, sort_keys=True, ensure_ascii=False)
    return hashlib.sha1(blob.encode("utf-8")).hexdigest()[:12]


def read_bytes(name):
    with open(os.path.join(ROOT, name), "rb") as f:
        return f.read()


def write_text(name, text):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def set_github_outputs(changed, summary):
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"changed={'true' if changed else 'false'}\n")
            f.write(f"summary={summary}\n")


def write_step_summary(lines):
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")


def load_history():
    p = os.path.join(ROOT, HISTORY_FILE)
    if not os.path.exists(p):
        return []
    try:
        data = json.load(open(p, encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        log(f"[warn] {HISTORY_FILE} 解析失败，按空历史处理：{e}")
        return []
    if isinstance(data, dict):
        data = data.get("events", [])
    return data if isinstance(data, list) else []


def main():
    ap = argparse.ArgumentParser(description="同步 TryAllAPI 模型目录")
    ap.add_argument("--force", action="store_true", help="无差异时也强制重建")
    ap.add_argument("--dry-run", action="store_true", help="只打印差异，不写文件")
    ap.add_argument("--pricing-file", default=None, help="用本地 JSON 代替线上 /api/pricing")
    ap.add_argument("--status-file", default=None, help="用本地 JSON 代替线上 /api/status")
    args = ap.parse_args()

    # 1) 取实时数据
    if args.pricing_file:
        pricing_raw = open(args.pricing_file, "rb").read()
        log(f"[sync] 使用本地价格文件 {args.pricing_file}")
    else:
        pricing_raw, st = fetch(PRICING_URL)
        log(f"[sync] 拉取 {PRICING_URL} -> HTTP {st}，{len(pricing_raw)} bytes")
    if args.status_file:
        status_raw = open(args.status_file, "rb").read()
    elif args.pricing_file:
        status_raw = read_bytes("status.json")
    else:
        status_raw, st = fetch(STATUS_URL)
        log(f"[sync] 拉取 {STATUS_URL} -> HTTP {st}，{len(status_raw)} bytes")

    try:
        new_pricing = json.loads(pricing_raw)
        new_data = new_pricing["data"]
        if not isinstance(new_data, list):
            raise ValueError("data 不是数组")
    except Exception as e:  # noqa: BLE001
        log(f"[error] 价格接口返回格式异常：{e}")
        set_github_outputs(False, "pricing parse error")
        return 1
    try:
        json.loads(status_raw)
    except Exception as e:  # noqa: BLE001
        log(f"[warn] status 文件解析失败，沿用旧快照：{e}")
        status_raw = read_bytes("status.json")

    old_pricing = json.loads(read_bytes("pricing.json"))
    old_data = old_pricing.get("data") or []
    old_by_name = {r["model_name"]: r for r in old_data}
    new_by_name = {r["model_name"]: r for r in new_data}
    if len(new_by_name) != len(new_data):
        log("[error] 价格接口存在重复 model_name，中止同步")
        set_github_outputs(False, "duplicate model name")
        return 1

    # 2) 安全阀：模型数量骤降说明接口异常，绝不覆盖
    if len(new_data) < MIN_MODELS or len(new_data) < len(old_data) * 0.8:
        log(f"[error] 模型数量异常：{len(old_data)} -> {len(new_data)}，疑似接口故障，中止同步")
        set_github_outputs(False, f"abnormal model count {len(old_data)}->{len(new_data)}")
        return 1

    # 3) Diff
    added = sorted(set(new_by_name) - set(old_by_name))
    removed = sorted(set(old_by_name) - set(new_by_name))
    modified = sorted(
        n for n in set(new_by_name) & set(old_by_name)
        if fingerprint(new_by_name[n]) != fingerprint(old_by_name[n])
    )
    summary = f"+{len(added)} 新增 / -{len(removed)} 下架 / ~{len(modified)} 变更"
    log(f"[diff] 模型数 {len(old_data)} -> {len(new_data)}；{summary}")
    for n in added:
        log(f"  [新增] {n}")
    for n in removed:
        log(f"  [下架] {n}")
    for n in modified:
        log(f"  [变更] {n}")

    changed = bool(added or removed or modified or args.force)
    if not changed:
        log("[sync] 无变化，跳过重建")
        set_github_outputs(False, summary)
        write_step_summary(["### 模型同步", "", f"- 结果：无变化（{len(new_data)} 个模型）"])
        return 0

    if args.dry_run:
        log(f"[dry-run] 将更新 {len(added)} 新增 / {len(removed)} 下架 / {len(modified)} 变更，不写文件")
        return 0

    # 4) 写快照
    with open(os.path.join(ROOT, "pricing.json"), "wb") as f:
        f.write(pricing_raw)
    with open(os.path.join(ROOT, "status.json"), "wb") as f:
        f.write(status_raw)

    # 5) 更新厂商映射
    vm_path = os.path.join(ROOT, "vendor_map.json")
    vendor_map = json.load(open(vm_path, encoding="utf-8"))
    vendors = {v["id"]: v["name"] for v in (new_pricing.get("vendors") or [])}
    for n in added:
        rec = new_by_name[n]
        vendor_map[n] = vendors.get(rec.get("vendor_id"), "") or rec.get("owner_by") or "其他"
        log(f"[vendor] {n} -> {vendor_map[n]}")
    for n in removed:
        vendor_map.pop(n, None)
    stale = [k for k in vendor_map if k not in new_by_name]
    for k in stale:
        vendor_map.pop(k, None)
    with open(vm_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(vendor_map, f, ensure_ascii=False, indent=2)
        f.write("\n")

    # 6) 记录同步历史（先写历史，generate.py 会把最近记录渲染进 README）
    if added or removed or modified:
        history = load_history()
        history.append({
            "at": dt.datetime.now(CN_TZ).strftime("%Y-%m-%d %H:%M"),
            "total": len(new_data),
            "added": added,
            "removed": removed,
            "modified": modified,
        })
        history = history[-80:]
        write_text(HISTORY_FILE, json.dumps(history, ensure_ascii=False, indent=2) + "\n")

    # 7) 重建整站（index / models / README / assets/models.json / sitemap.xml）
    log("[sync] 运行 generate.py 重建站点")
    gen = subprocess.run(
        [sys.executable, os.path.join(ROOT, "generate.py")],
        cwd=ROOT, capture_output=True, text=True,
    )
    if gen.stdout:
        log(gen.stdout.rstrip())
    if gen.returncode != 0:
        log(gen.stderr.strip()[-2000:])
        log("[error] generate.py 执行失败")
        set_github_outputs(False, "generate failed")
        return 1

    # 8) 下架模型的旧页面由 generate.py 在重建时自动删除
    live_files = {m["file"] for m in json.load(open(os.path.join(ROOT, "assets", "models.json"), encoding="utf-8"))}
    orphan = [f for f in os.listdir(os.path.join(ROOT, "models")) if f.endswith(".html") and f not in live_files]
    if orphan:
        log(f"[warn] models/ 仍存在未被引用的页面：{orphan[:5]}")

    log(f"[done] 同步完成：{summary}；模型页 {len(live_files)} 个；sitemap URL {len(live_files) + 2} 个")
    set_github_outputs(True, summary)

    lines = [
        "### 模型同步",
        "",
        f"- 模型总数：**{len(new_data)}**（原 {len(old_data)}）",
        f"- 新增（{len(added)}）：" + ("、".join(f"`{x}`" for x in added[:15]) if added else "—"),
        f"- 下架（{len(removed)}）：" + ("、".join(f"`{x}`" for x in removed[:15]) if removed else "—"),
        f"- 变更（{len(modified)}）：" + ("、".join(f"`{x}`" for x in modified[:15]) if modified else "—"),
        f"- 重建：`index.html`、`models/`、`README.md`、`sitemap.xml`",
    ]
    write_step_summary(lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
