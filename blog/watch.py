#!/usr/bin/env python3
"""Watch kie.ai's blog sitemap and maintain blog/queue.json of new topics.

Designed for the scheduled GitHub Actions workflow and the WorkBuddy
weekly expansion automation. Only topics newer than --days that are not
already covered by blog/posts.py / blog/posts_en.py are queued.
"""
import argparse
import datetime as dt
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from posts import POSTS  # noqa: E402
from posts_en import EN_POSTS  # noqa: E402

SITEMAP = "https://kie.ai/sitemaps/blog-0.xml"
QUEUE_FILE = os.path.join(HERE, "queue.json")
PUBLISHED_FILE = os.path.join(HERE, "published.json")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "TryAllAPI-Hub-BlogBot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")


def parse_sitemap(text):
    import re
    out = []
    for block in re.findall(r"<url>(.*?)</url>", text, re.S):
        loc = re.search(r"<loc>\s*(https://kie\.ai/blog/[a-z0-9-]+)\s*</loc>", block)
        if not loc:
            continue
        mod = re.search(r"<lastmod>\s*(\d{4}-\d{2}-\d{2})\s*</lastmod>", block)
        out.append((loc.group(1), mod.group(1) if mod else ""))
    return out


def parse_date(s):
    try:
        return dt.date.fromisoformat(s[:10])
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description="Detect new kie.ai blog articles for expansion")
    ap.add_argument("--days", type=int, default=14, help="Only consider articles modified within N days")
    ap.add_argument("--limit", type=int, default=12, help="Maximum pending items to keep in queue")
    args = ap.parse_args()

    today = dt.date.today()
    published = set()
    for p in POSTS + EN_POSTS:
        if p.get("source_url"):
            published.add(p["source_url"])
    if os.path.exists(PUBLISHED_FILE):
        published |= set(json.load(open(PUBLISHED_FILE, encoding="utf-8")).get("urls", []))

    old = json.load(open(QUEUE_FILE, encoding="utf-8")) if os.path.exists(QUEUE_FILE) else {"items": []}
    by_url = {it["url"]: it for it in old.get("items", [])}
    for url in published:
        if url in by_url and by_url[url].get("status") != "skipped":
            by_url[url]["status"] = "done"

    entries = parse_sitemap(fetch(SITEMAP))
    cutoff = today - dt.timedelta(days=args.days)
    new_count = 0
    for url, lastmod in entries:
        if url in published:
            continue
        d = parse_date(lastmod)
        if not d or d < cutoff:
            continue
        if url in by_url:
            if by_url[url].get("status") == "pending":
                by_url[url]["lastmod"] = lastmod or by_url[url].get("lastmod", "")
            continue
        by_url[url] = {
            "url": url,
            "slug_hint": url.rsplit("/", 1)[-1],
            "lastmod": lastmod,
            "status": "pending",
            "added_at": today.isoformat(),
        }
        new_count += 1

    pending = sorted(
        [it for it in by_url.values() if it.get("status") == "pending"],
        key=lambda x: (x.get("lastmod") or "", x["url"]),
        reverse=True,
    )[: args.limit]
    items = pending
    payload = {
        "source": SITEMAP,
        "checked_at": today.isoformat(),
        "pending_count": len(pending),
        "new_count": new_count,
        "items": items,
    }
    old_normalized = {"items": old.get("items", [])}
    new_normalized = {"items": items}
    if old_normalized != new_normalized:
        with open(QUEUE_FILE, "w", encoding="utf-8", newline="\n") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("queue updated: new=%d pending=%d" % (new_count, len(pending)))
    else:
        print("queue unchanged: new=%d pending=%d" % (new_count, len(pending)))
    for it in pending[: args.limit]:
        print("  -", it.get("lastmod", "?"), it["url"])


if __name__ == "__main__":
    main()
