#!/usr/bin/env python3
"""向 IndexNow（api.indexnow.org / Bing）提交 sitemap.xml 中的 URL。

用法：
    python indexnow.py                 # 提交 sitemap.xml 中全部 URL
    python indexnow.py --only-changed  # 仅提交最近一次提交中变更的页面（CI 用）
    python indexnow.py --dry-run       # 打印将提交的 URL，不发请求

密钥与 keyLocation 记录在 indexnow-meta.json，密钥文件 <key>.txt 托管在站点根目录。
GitHub Pages 部署后 CDN 生效有延迟，脚本会先轮询 keyLocation 直到可访问再提交。
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
ENDPOINTS = [
    "https://api.indexnow.org/indexnow",
    "https://www.bing.com/indexnow",
]


def log(msg):
    print(msg, flush=True)


def http_request(url, data=None, timeout=30):
    """返回 (status, body)；网络异常返回 (None, 错误信息)。"""
    headers = {"User-Agent": "workbuddy-indexnow/1.1"}
    if data is not None:
        headers["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(
        url, data=data, headers=headers, method="POST" if data is not None else "GET"
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "ignore")[:300]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")[:300]
    except Exception as e:  # 网络错误、超时等
        return None, str(e)


def read_sitemap_urls():
    with open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8") as f:
        return re.findall(r"<loc>(.*?)</loc>", f.read())


def url_to_page_path(url):
    """https://xianyu110.github.io/tryallapi-hub/models/x.html -> models/x.html"""
    path = url.split("://", 1)[-1]
    path = path.split("/", 1)[1] if "/" in path else ""
    if not path:
        return "index.html"
    if path.endswith("/"):
        path += "index.html"
    return path.lstrip("/")


def changed_files_from_git():
    """最近一次提交中新增/修改的文件集合；读取失败返回 None。"""
    cmd = ["git", "-C", ROOT, "diff", "--name-only", "--diff-filter=AM", "HEAD~1", "HEAD"]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    except Exception as e:
        log(f"[warn] 无法读取 git 变更（{e}），回退为提交全部 URL")
        return None
    return {line.strip() for line in out.splitlines() if line.strip()}


def select_changed_urls(urls, files):
    """按变更文件筛选 URL：首页/样式/脚本/生成器变动影响全站则全量提交。"""
    if not files:
        return []
    if any(f == "index.html" or f == "generate.py" or f.startswith("assets/") for f in files):
        return urls
    if "sitemap.xml" in files and len(files) == 1:
        # 仅 sitemap 变动（如新增页面但未改 index.html）时全量提交
        return urls
    return [u for u in urls if url_to_page_path(u) in files]


def wait_for_key(key_location, key, attempts=12, interval=10):
    """部署后等待密钥文件可访问；已可访问时立即返回。"""
    for i in range(1, attempts + 1):
        status, body = http_request(key_location, timeout=20)
        if status == 200 and body.strip() == key:
            log(f"[key] 密钥文件可访问 HTTP 200（第 {i} 次检查）")
            return True
        log(f"[key] 第 {i}/{attempts} 次检查未通过：HTTP={status} {body[:80]!r}")
        if i < attempts:
            time.sleep(interval)
    return False


def submit(urls, host, key, key_location, retries=3):
    payload = json.dumps(
        {"host": host, "key": key, "keyLocation": key_location, "urlList": urls},
        ensure_ascii=False,
    ).encode("utf-8")
    ok_endpoints = 0
    for endpoint in ENDPOINTS:
        for attempt in range(1, retries + 1):
            status, body = http_request(endpoint, data=payload, timeout=60)
            if status in (200, 202):
                log(f"{endpoint} HTTP={status} urls={len(urls)}")
                ok_endpoints += 1
                break
            log(f"{endpoint} 第 {attempt}/{retries} 次失败：HTTP={status} BODY={body[:120]!r}")
            if attempt < retries:
                time.sleep(min(60, 5 * 2 ** (attempt - 1)))
    return ok_endpoints


def main():
    parser = argparse.ArgumentParser(description="向 IndexNow 提交站点 URL")
    parser.add_argument("--only-changed", action="store_true", help="仅提交本次提交中变更的页面")
    parser.add_argument("--dry-run", action="store_true", help="只打印 URL，不发送请求")
    parser.add_argument("--no-wait-key", action="store_true", help="跳过密钥文件可访问性等待")
    args = parser.parse_args()

    with open(os.path.join(ROOT, "indexnow-meta.json"), encoding="utf-8") as f:
        meta = json.load(f)
    key, key_location, host = meta["key"], meta["keyLocation"], meta["host"]

    urls = read_sitemap_urls()
    if args.only_changed:
        files = changed_files_from_git()
        if files is not None:
            filtered = select_changed_urls(urls, files)
            if not filtered:
                log(f"[diff] 最近一次提交（{len(files)} 个文件）不含站点页面变更，跳过 IndexNow 提交")
                return 0
            log(f"[diff] 变更 {len(files)} 个文件 -> 提交 {len(filtered)}/{len(urls)} 个 URL")
            urls = filtered

    if args.dry_run:
        log(f"[dry-run] 将提交 {len(urls)} 个 URL 到 {ENDPOINTS}")
        for u in urls[:20]:
            log("  " + u)
        if len(urls) > 20:
            log(f"  ... 其余 {len(urls) - 20} 个省略")
        return 0

    if not args.no_wait_key and not wait_for_key(key_location, key):
        log("[error] 密钥文件仍不可访问，放弃提交（避免无效请求）")
        return 1

    ok = submit(urls, host, key, key_location)
    total = len(ENDPOINTS)
    log(f"[done] {ok}/{total} 个 IndexNow 端点接收成功，共 {len(urls)} 个 URL")
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as f:
            f.write(
                "### IndexNow 提交\n\n"
                f"- URL 数量：{len(urls)}\n"
                f"- 成功端点：{ok}/{total}（api.indexnow.org、www.bing.com）\n"
            )
    return 0 if ok > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
