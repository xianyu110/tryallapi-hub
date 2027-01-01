#!/usr/bin/env python3
"""Build SEO blog pages for doc.tryallapi.com from blog/posts.py.

Run standalone: python blog/build.py
Also invoked by generate.py so GitHub Actions auto-sync keeps blog pages,
navigation, sitemap, llms.txt and README consistent.
"""
import datetime as dt
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from posts import POSTS  # noqa: E402

CN_TZ = dt.timezone(dt.timedelta(hours=8))
VERIFIED_AT = dt.datetime.now(CN_TZ).strftime("%Y-%m-%d %H:%M GMT+8")
VERIFIED_DATE = dt.datetime.now(CN_TZ).strftime("%Y-%m-%d")
SITE_ROOT = "https://doc.tryallapi.com"
SITE_NAME = "TryAllAPI 模型实测汇总"


def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def safe_file(name):
    return re.sub(r"[^A-Za-z0-9._-]", "_", name) + ".html"


def price_str(m):
    p, u = m.get("unit_price"), m.get("billing_unit")
    if p is None or p == 0:
        return "按分组计费"
    unit = {
        "1M_tokens": "/ 1M tokens",
        "image": "/ 张",
        "second": "/ 秒",
        "1M_characters": "/ 1M 字符",
        "call": "/ 次",
    }.get(u, "/ " + str(u))
    return "$" + ("%g" % p) + " " + unit


def jsonld_script(obj):
    return ('<script type="application/ld+json">' +
            json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + '</script>')


def load_models():
    pricing = json.load(open(os.path.join(ROOT, "pricing.json"), encoding="utf-8"))["data"]
    vendor_map = json.load(open(os.path.join(ROOT, "vendor_map.json"), encoding="utf-8"))
    by_name = {}
    seen = {}
    for m in pricing:
        name = m["model_name"]
        f = safe_file(name)
        if f in seen:
            f = re.sub(r"\.html$", "-" + str(seen[f]) + ".html", f)
            seen[f] += 1
        else:
            seen[f] = 1
        by_name[name] = {
            "name": name,
            "file": f,
            "vendor": vendor_map.get(name, "其他"),
            "type": m.get("model_type") or "—",
            "price": price_str(m),
            "available": bool(m.get("available")),
        }
    return by_name


MODELS = load_models()


def shell(title, body, desc, canonical, extra_head="", og_type="article"):
    return '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>''' + e(title) + '''</title>
<meta name="description" content="''' + e(desc) + '''">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="''' + e(canonical) + '''">
<meta property="og:type" content="''' + e(og_type) + '''">
<meta property="og:site_name" content="''' + e(SITE_NAME) + '''">
<meta property="og:title" content="''' + e(title) + '''">
<meta property="og:description" content="''' + e(desc) + '''">
<meta property="og:url" content="''' + e(canonical) + '''">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="../assets/style.css">
''' + extra_head + '''
</head>
<body>
<header class="site-header"><div class="wrap header-inner">
  <a class="logo" href="../index.html"><span class="logo-mark">TA</span>TryAllAPI 模型实测汇总</a>
  <nav class="nav">
    <a href="../index.html#summary">汇总文章</a>
    <a href="../guide.html">选型对比</a>
    <a href="index.html">博客</a>
    <a href="../index.html#gallery">实操图</a>
    <a href="../index.html#directory">全部模型</a>
    <a class="pill-link" href="https://tryallapi.com/pricing" target="_blank" rel="noopener">模型广场 ↗</a>
    <button class="theme-btn" id="theme-btn" type="button" title="切换主题">☾</button>
  </nav>
</div></header>
<main class="wrap"><div class="article">
''' + body + '''
</div></main>
<footer><div class="wrap footer-inner">
  <span>数据核验于 ''' + e(VERIFIED_AT) + ''' · 来源：<a href="https://tryallapi.com/api/pricing" target="_blank" rel="noopener">tryallapi.com/api/pricing</a></span>
  <span>TryAllAPI 为第三方 API 聚合平台，非 OpenAI / Anthropic / Google 官方产品</span>
</div></footer>
<div class="lightbox" id="lightbox"><img alt="大图预览"></div>
<script src="../assets/app.js"></script>
</body>
</html>
'''


def render_block(block):
    kind = block[0]
    if kind == "p":
        return "<p>" + block[1] + "</p>"
    if kind == "h3":
        return "<h3>" + block[1] + "</h3>"
    if kind == "list":
        ordered, items = block[1], block[2]
        tag = "ol" if ordered else "ul"
        return "<" + tag + ">" + "".join("<li>" + it + "</li>" for it in items) + "</" + tag + ">"
    if kind == "table":
        headers, rows = block[1], block[2]
        th = "".join("<th>" + h + "</th>" for h in headers)
        tr = "".join("<tr>" + "".join("<td>" + c + "</td>" for c in row) + "</tr>" for row in rows)
        return '<div class="table-wrap"><table><thead><tr>' + th + '</tr></thead><tbody>' + tr + '</tbody></table></div>'
    if kind == "note":
        cls, text = block[1], block[2]
        return '<div class="note ' + e(cls) + '">' + text + '</div>'
    if kind == "code":
        title, code = block[1], block[2]
        return ('<div class="code-block"><div class="code-head"><span>' + e(title) +
                '</span><button class="copy-btn" type="button">复制</button></div><pre><code>' +
                e(code) + '</code></pre></div>')
    if kind == "html":
        return block[1]
    raise ValueError("unknown block: " + kind)


def related_models_html(names):
    if not names:
        return ""
    rows = []
    for n in names:
        info = MODELS.get(n)
        if info and info["available"]:
            link = '<a href="../models/' + info["file"] + '">' + e(n) + '</a>'
            rows.append("<tr><td><code>" + link + "</code></td><td>" + e(info["vendor"]) +
                        "</td><td>" + e(info["type"]) + "</td><td>" + e(info["price"]) +
                        "</td><td><span class=\"badge ok\">已在架</span></td></tr>")
        else:
            rows.append("<tr><td><code>" + e(n) + "</code></td><td>—</td><td>—</td><td>—</td>" +
                        "<td><span class=\"badge neutral\">截至核验日未在架</span></td></tr>")
    return (
        '<h2 id="hub-models"><span class="sec-num">⌁</span>本站可调用的对照模型</h2>'
        '<p>下表按 <a href="https://tryallapi.com/api/pricing" target="_blank" rel="noopener">/api/pricing</a> '
        '实时快照核对。行业新模型若尚未上架，不会在此标注为可调用；实际扣费 = 基准单价 × 令牌分组倍率，以控制台为准。</p>'
        '<div class="table-wrap"><table><thead><tr><th>模型 ID</th><th>厂商</th><th>类型</th>'
        '<th>本站基准单价</th><th>在架状态</th></tr></thead><tbody>' + "".join(rows) +
        '</tbody></table></div>'
    )


def build_post(post, all_posts):
    slug = post["slug"]
    url = SITE_ROOT + "/blog/" + slug + ".html"
    title = post["title"]
    seo_title = post.get("seo_title") or (title + " · TryAllAPI 模型实测汇总")
    desc = post["description"]
    date = post.get("date_published", "2027-01-01")

    parts = [
        '<div class="article-hero">',
        '<div class="crumbs"><a href="index.html">← 返回博客列表</a> / <a href="../index.html">TryAllAPI 模型实测汇总</a> / ' + e(post["category"]) + '</div>',
        '<h1>' + e(title) + '</h1>',
        '<p class="lead">' + e(desc) + '</p>',
        '<div style="display:flex;flex-wrap:wrap;gap:8px;">',
        '<span class="badge blue">' + e(post["category"]) + '</span>',
        '<span class="badge ok">更新 ' + e(date) + '</span>',
        '<span class="badge neutral">' + str(len(post["sections"])) + ' 个章节</span>',
        '</div></div>',
        '',
        '<div class="quick-answer" id="answer">',
        '<div class="qa-head"><span class="qa-label">一句话答案</span><span class="qa-src">文章核验于 ' + e(VERIFIED_DATE) + ' · 可直接引用</span></div>',
        '<p class="qa-main">' + post["quick_answer"] + '</p>',
        '<p class="qa-sub">' + post["quick_answer_sub"] + '</p>',
        '</div>',
        '',
        '<div class="toc"><a href="#answer">一句话答案</a>',
    ]
    for s in post["sections"]:
        parts.append('<a href="#' + e(s["id"]) + '">' + e(s["nav"] or s["heading"]) + '</a>')
    parts.append('<a href="#hub-models">本站对照模型</a><a href="#faq">常见问题</a></div>')

    for idx, s in enumerate(post["sections"], 1):
        parts.append('<h2 id="' + e(s["id"]) + '"><span class="sec-num">' + ("%02d" % idx) + '</span>' + e(s["heading"]) + '</h2>')
        for b in s["blocks"]:
            parts.append(render_block(b))

    parts.append(related_models_html(post.get("related_models", [])))

    parts.append('<div id="faq"></div><h2 id="faq"><span class="sec-num">' + ("%02d" % (len(post["sections"]) + 1)) + '</span>常见问题（FAQ）</h2>')
    for q, a in post["faq"]:
        parts.append('<h3>' + e(q) + '</h3><p>' + a + '</p>')

    others = [p for p in all_posts if p["slug"] != slug]
    parts.append('<h2 id="related"><span class="sec-num">' + ("%02d" % (len(post["sections"]) + 2)) + '</span>延伸阅读</h2><ul>')
    for p in others[:4]:
        parts.append('<li><a href="' + e(p["slug"]) + '.html">' + e(p["title"]) + '</a></li>')
    parts.append('</ul>')

    parts.append(
        '<div class="note"><strong>资料来源与核验口径：</strong>本文规格、跑分与价格对比参考 '
        '<a href="' + e(post["source_url"]) + '" target="_blank" rel="noopener">' + e(post["source_title"]) + '</a>'
        '（' + e(post.get("source_date", "2027-01-01")) + '）及模型厂商公开文档，由本站独立整理为中文导读与选型参考；'
        '站内模型在架与基准价取自 ' + e(VERIFIED_DATE) + ' 的 <a href="https://tryallapi.com/api/pricing" target="_blank" rel="noopener">/api/pricing</a> 快照。'
        '第三方聚合平台与模型原厂无隶属关系，价格、可用性与模型能力随时可能变化，请以各官网实时页面为准；本文不构成采购、投资或法律建议。</div>'
    )

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": SITE_NAME, "item": SITE_ROOT + "/"},
                {"@type": "ListItem", "position": 2, "name": "博客", "item": SITE_ROOT + "/blog/index.html"},
                {"@type": "ListItem", "position": 3, "name": title, "item": url},
            ]},
            {"@type": "Article", "headline": title, "description": desc,
             "inLanguage": "zh-CN", "datePublished": date, "dateModified": VERIFIED_DATE,
             "keywords": ", ".join(post.get("keywords", [])),
             "mainEntityOfPage": {"@type": "WebPage", "@id": url},
             "author": {"@type": "Organization", "name": SITE_NAME},
             "publisher": {"@type": "Organization", "name": SITE_NAME}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
                for q, a in post["faq"]
            ]},
        ],
    }
    return shell(seo_title, "\n".join(parts), desc, url, jsonld_script(schema))


def build_index():
    url = SITE_ROOT + "/blog/index.html"
    desc = "Grok 5、Claude Opus 5.6、MiniMax M4、Qwen Image 3.5、Qwen-Audio-4、River-1-Base 等前沿模型的中文深度解析、跑分对比与 API 选型：含一句话答案、价格实测与常见问题。"
    cards = []
    for p in POSTS:
        cards.append(
            '<a class="latest-card overseas" href="' + e(p["slug"]) + '.html">'
            '<div class="lc-top"><span class="lc-date">' + e(p.get("date_published", "2027-01-01")) +
            ' · 深度博客</span><span class="badge blue">' + e(p["category"]) + '</span></div>'
            '<div class="lc-name">' + e(p["title"]) + '</div>'
            '<div class="lc-meta">' + " · ".join(e(k) for k in p.get("keywords", [])[:3]) + '</div>'
            '<div class="lc-tag">' + e(p["description"]) + '</div>'
            '<div class="lc-link">阅读全文 →</div></a>'
        )
    body = (
        '<div class="article-hero">'
        '<div class="crumbs"><a href="../index.html">← 返回汇总首页</a> / 博客</div>'
        '<h1>前沿模型深度博客与 API 选型对比</h1>'
        '<p class="lead">对照行业最新模型发布，提供中文原创规格解读、跑分与 API 价格对比、国内可直连替代方案以及可直接引用的「一句话答案」与 FAQ 结构化数据。</p>'
        '<div style="display:flex;flex-wrap:wrap;gap:8px;"><span class="badge ok">共 ' + str(len(POSTS)) + ' 篇</span>'
        '<span class="badge blue">SEO 结构化数据</span><span class="badge neutral">更新 ' + e(VERIFIED_DATE) + '</span></div></div>'
        '<div class="toc"><a href="../index.html#summary">汇总首页</a><a href="../guide.html">选型对比</a><a href="../index.html#directory">全部模型</a></div>'
        '<div class="latest-grid">' + "".join(cards) + '</div>'
        '<div class="note"><strong>内容口径：</strong>博客文章讨论行业模型动态，站内「可调用模型」清单以 <a href="https://tryallapi.com/api/pricing" target="_blank" rel="noopener">实时价格接口</a>为准；未上架模型不会标注为可调用。</div>'
    )
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": SITE_NAME, "item": SITE_ROOT + "/"},
                {"@type": "ListItem", "position": 2, "name": "博客", "item": url},
            ]},
            {"@type": "CollectionPage", "name": "前沿模型深度博客与 API 选型对比", "description": desc,
             "inLanguage": "zh-CN", "url": url,
             "mainEntity": {"@type": "ItemList", "numberOfItems": len(POSTS), "itemListElement": [
                 {"@type": "ListItem", "position": i, "name": p["title"], "url": SITE_ROOT + "/blog/" + p["slug"] + ".html"}
                 for i, p in enumerate(POSTS, 1)
             ]}},
        ],
    }
    return shell("前沿模型深度博客与 API 选型对比 · TryAllAPI 模型实测汇总", body, desc, url, jsonld_script(schema), og_type="website")


def main():
    os.makedirs(HERE, exist_ok=True)
    with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(build_index())
    for p in POSTS:
        with open(os.path.join(HERE, p["slug"] + ".html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(build_post(p, POSTS))
    print("blog pages:", len(POSTS) + 1)


if __name__ == "__main__":
    main()
