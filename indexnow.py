#!/usr/bin/env python3
"""? IndexNow ? Bing ?? sitemap.xml ???? URL?

??:python indexnow.py
??? keyLocation ??? indexnow-meta.json,???? <key>.txt ?????????
??????????? 403 SiteVerificationNotCompleted,???????????
"""
import json
import os
import re
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(ROOT, "indexnow-meta.json"), encoding="utf-8") as f:
    meta = json.load(f)

with open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8") as f:
    urls = re.findall(r"<loc>(.*?)</loc>", f.read())

payload = {
    "host": meta["host"],
    "key": meta["key"],
    "keyLocation": meta["keyLocation"],
    "urlList": urls,
}
data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

for endpoint in [
    "https://api.indexnow.org/indexnow",
    "https://www.bing.com/indexnow",
]:
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "workbuddy-indexnow/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(f"{endpoint} HTTP={resp.status} urls={len(urls)}")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "ignore")[:300]
        print(f"{endpoint} HTTP={e.code} BODY={body}")
    except Exception as e:
        print(f"{endpoint} ERR={e}")
