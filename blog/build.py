#!/usr/bin/env python3
"""Build bilingual SEO blog pages for doc.tryallapi.com from blog/posts*.py.

Outputs:
  - blog/index.html + blog/<slug>.html           (zh-CN)
  - en/blog/index.html + en/blog/<slug>.html     (en)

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
from posts import POSTS as ZH_POSTS  # noqa: E402
from posts_en import EN_POSTS  # noqa: E402

CN_TZ = dt.timezone(dt.timedelta(hours=8))
VERIFIED_AT = dt.datetime.now(CN_TZ).strftime("%Y-%m-%d %H:%M GMT+8")
VERIFIED_DATE = dt.datetime.now(CN_TZ).strftime("%Y-%m-%d")
SITE_ROOT = "https://doc.tryallapi.com"

I18N = {
    "zh": {
        "lang": "zh-CN",
        "out": HERE,
        "blog_url": SITE_ROOT + "/blog/",
        "depth": 1,
        "site_name": "TryAllAPI 模型实测汇总",
        "posts": ZH_POSTS,
        "other_lang": "en",
        "lang_switch_text": "EN",
        "lang_switch_title": "Switch to English blog",
        "nav": [
            ("../index.html#summary", "汇总文章"),
            ("../guide.html", "选型对比"),
            ("index.html", "博客"),
            ("../index.html#gallery", "实操图"),
            ("../index.html#directory", "全部模型"),
        ],
        "plaza": "模型广场 ↗",
        "theme_title": "切换主题",
        "footer_verified": "数据核验于",
        "footer_disclaimer": "TryAllAPI 为第三方 API 聚合平台，非 OpenAI / Anthropic / Google 官方产品",
        "copy": "复制",
        "back_blog": "← 返回博客列表",
        "home_crumb": "TryAllAPI 模型实测汇总",
        "qa_label": "一句话答案",
        "qa_src": "文章核验于",
        "qa_reusable": "· 可直接引用",
        "toc_answer": "一句话答案",
        "toc_hub": "本站对照模型",
        "toc_faq": "常见问题",
        "sections": "个章节",
        "updated": "更新",
        "related_title": "延伸阅读",
        "faq_title": "常见问题（FAQ）",
        "source_head": "资料来源与核验口径：",
        "source_mid": "）及模型厂商公开文档，由本站独立整理为中文导读与选型参考；站内模型在架与基准价取自 ",
        "source_tail": " 的 /api/pricing 快照。第三方聚合平台与模型原厂无隶属关系，价格、可用性与模型能力随时可能变化，请以各官网实时页面为准；本文不构成采购、投资或法律建议。",
        "crumb_blog": "博客",
        "hub_head": "本站可调用的对照模型",
        "hub_intro": "下表按 <a href=\"https://tryallapi.com/api/pricing\" target=\"_blank\" rel=\"noopener\">/api/pricing</a> 实时快照核对。行业新模型若尚未上架，不会在此标注为可调用；实际扣费 = 基准单价 × 令牌分组倍率，以控制台为准。",
        "hub_cols": ["模型 ID", "厂商", "类型", "本站基准单价", "在架状态"],
        "status_ok": "已在架",
        "status_no": "截至核验日未在架",
        "index_title": "前沿模型深度博客与 API 选型对比",
        "index_seo": "前沿模型深度博客与 API 选型对比 · TryAllAPI 模型实测汇总",
        "index_desc": "Grok 5、Claude Opus 5.6、MiniMax M4、Qwen Image 3.5、Qwen-Audio-4、River-1-Base 等前沿模型的中文深度解析、跑分对比与 API 选型：含一句话答案、价格实测与常见问题。",
        "index_lead": "对照行业最新模型发布，提供中文原创规格解读、跑分与 API 价格对比、国内可直连替代方案以及可直接引用的「一句话答案」与 FAQ 结构化数据。",
        "index_tags": ["共", "篇", "SEO 结构化数据", "更新"],
        "index_toc": [("../index.html#summary", "汇总首页"), ("../guide.html", "选型对比"), ("../index.html#directory", "全部模型")],
        "index_card_tag": "· 深度博客",
        "index_read": "阅读全文 →",
        "index_note_head": "内容口径：",
        "index_note": "博客文章讨论行业模型动态，站内「可调用模型」清单以 <a href=\"https://tryallapi.com/api/pricing\" target=\"_blank\" rel=\"noopener\">实时价格接口</a>为准；未上架模型不会标注为可调用。",
    },
    "en": {
        "lang": "en",
        "out": os.path.join(ROOT, "en", "blog"),
        "blog_url": SITE_ROOT + "/en/blog/",
        "depth": 2,
        "site_name": "TryAllAPI Verified Model Hub",
        "posts": EN_POSTS,
        "other_lang": "zh",
        "lang_switch_text": "中文",
        "lang_switch_title": "切换到中文博客",
        "nav": [
            ("../../index.html#summary", "Overview (ZH)"),
            ("../../guide.html", "Guide (ZH)"),
            ("index.html", "Blog (EN)"),
            ("../../index.html#gallery", "Screenshots (ZH)"),
            ("../../index.html#directory", "All Models (ZH)"),
        ],
        "plaza": "Model Plaza ↗",
        "theme_title": "Toggle theme",
        "footer_verified": "Data verified on",
        "footer_disclaimer": "TryAllAPI is a third-party API gateway, not affiliated with OpenAI, Anthropic or Google",
        "copy": "Copy",
        "back_blog": "← Back to blog index",
        "home_crumb": "TryAllAPI Verified Model Hub",
        "qa_label": "TL;DR Answer",
        "qa_src": "Verified",
        "qa_reusable": "· citable",
        "toc_answer": "TL;DR Answer",
        "toc_hub": "Live Models on This Site",
        "toc_faq": "FAQ",
        "sections": "sections",
        "updated": "Updated",
        "related_title": "Further Reading",
        "faq_title": "Frequently Asked Questions",
        "source_head": "Sources & verification: ",
        "source_mid": ") and public vendor documentation, independently summarized as an English guide and selection reference. Live model availability and base prices are taken from the ",
        "source_tail": " snapshot. Third-party gateways are not affiliated with model creators; pricing, availability and capabilities can change at any time — always check official pages. This article is not procurement, investment or legal advice.",
        "crumb_blog": "Blog",
        "hub_head": "Verified Callable Models on This Site",
        "hub_intro": "The table below is cross-checked against the live <a href=\"https://tryallapi.com/api/pricing\" target=\"_blank\" rel=\"noopener\">/api/pricing</a> snapshot. Industry models not yet listed are never marked as callable. Actual charge = base unit price x token-group multiplier; see your console for details.",
        "hub_cols": ["Model ID", "Vendor", "Type", "Site Base Price", "Status"],
        "status_ok": "Live",
        "status_no": "Not listed as of verification",
        "index_title": "Frontier Model Blog & API Selection Guides",
        "index_seo": "Frontier Model Blog & API Selection Guides · TryAllAPI Verified Model Hub",
        "index_desc": "In-depth English analysis, benchmarks and API pricing for Grok 5, Claude Opus 5.6, MiniMax M4, Qwen Image 3.5, Qwen-Audio-4, River-1-Base, Kling 4.5, Nano Banana 3 and more.",
        "index_lead": "Original English breakdowns of the latest industry model releases: specs, benchmark and API price comparisons, China-direct alternatives, citable TL;DR answers and FAQ structured data.",
        "index_tags": ["Articles", "SEO Structured Data", "Updated"],
        "index_toc": [("../../index.html#summary", "Overview (ZH)"), ("../../guide.html", "Guide (ZH)"), ("../../index.html#directory", "All Models (ZH)")],
        "index_card_tag": "· In-depth blog",
        "index_read": "Read article →",
        "index_note_head": "Scope: ",
        "index_note": "Blog articles discuss industry model releases; the site's callable model list follows the <a href=\"https://tryallapi.com/api/pricing\" target=\"_blank\" rel=\"noopener\">live pricing API</a>. Unlisted models are never presented as callable.",
    },
}


def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def safe_file(name):
    return re.sub(r"[^A-Za-z0-9._-]", "_", name) + ".html"


def price_str(m, lang):
    p, u = m.get("unit_price"), m.get("billing_unit")
    if p is None or p == 0:
        return "Group-based pricing" if lang == "en" else "按分组计费"
    unit = {
        "1M_tokens": "/ 1M tokens",
        "image": "/ image" if lang == "en" else "/ 张",
        "second": "/ sec" if lang == "en" else "/ 秒",
        "1M_characters": "/ 1M chars" if lang == "en" else "/ 1M 字符",
        "call": "/ call" if lang == "en" else "/ 次",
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
            "vendor": vendor_map.get(name, "Other" if False else "其他"),
            "type": m.get("model_type") or "—",
            "price_zh": price_str(m, "zh"),
            "price_en": price_str(m, "en"),
            "available": bool(m.get("available")),
        }
    return by_name


MODELS = load_models()


def rewrite_links(text, lang):
    """Fix relative links authored for blog/ when rendered under en/blog/."""
    if lang != "en":
        return text
    # '../index.html' or '../guide.html' -> '../../...' (avoid touching '../../')
    text = re.sub(r'(?<!\.)href="\.\./(?!\.\./)', 'href="../../', text)
    return text


def shell(title, body, desc, canonical, extra_head="", og_type="article", lang="zh", other_url=None, x_default=None):
    c = I18N[lang]
    base = "../" * c["depth"]
    if other_url is None:
        other_url = (SITE_ROOT + "/en/blog/index.html") if lang == "zh" else (SITE_ROOT + "/blog/index.html")
    if x_default is None:
        x_default = SITE_ROOT + "/blog/index.html"
    alt_links = (
        '<link rel="alternate" hreflang="' + c["lang"] + '" href="' + e(canonical) + '">\n'
        '<link rel="alternate" hreflang="' + I18N[c["other_lang"]]["lang"] + '" href="' + e(other_url) + '">\n'
        '<link rel="alternate" hreflang="x-default" href="' + e(x_default) + '">'
    )
    nav_html = "".join('<a href="' + e(href) + '">' + e(label) + '</a>' for href, label in c["nav"])
    return '''<!DOCTYPE html>
<html lang="''' + c["lang"] + '''">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>''' + e(title) + '''</title>
<meta name="description" content="''' + e(desc) + '''">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="''' + e(canonical) + '''">
''' + alt_links + '''
<meta property="og:type" content="''' + e(og_type) + '''">
<meta property="og:site_name" content="''' + e(c["site_name"]) + '''">
<meta property="og:title" content="''' + e(title) + '''">
<meta property="og:description" content="''' + e(desc) + '''">
<meta property="og:url" content="''' + e(canonical) + '''">
<meta property="og:locale" content="''' + e(c["lang"]) + '''">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="''' + base + '''assets/style.css">
''' + extra_head + '''
</head>
<body>
<header class="site-header"><div class="wrap header-inner">
  <a class="logo" href="''' + base + '''index.html"><span class="logo-mark">TA</span>''' + e(c["site_name"]) + '''</a>
  <nav class="nav">
    ''' + nav_html + '''
    <a href="''' + e(other_url) + '''" title="''' + e(c["lang_switch_title"]) + '''" hreflang="''' + e(I18N[c["other_lang"]]["lang"]) + '''">''' + e(c["lang_switch_text"]) + '''</a>
    <a class="pill-link" href="https://tryallapi.com/pricing" target="_blank" rel="noopener">''' + e(c["plaza"]) + '''</a>
    <button class="theme-btn" id="theme-btn" type="button" title="''' + e(c["theme_title"]) + '''">☾</button>
  </nav>
</div></header>
<main class="wrap"><div class="article">
''' + body + '''
</div></main>
<footer><div class="wrap footer-inner">
  <span>''' + e(c["footer_verified"]) + ''' ''' + e(VERIFIED_AT) + ''' · <a href="https://tryallapi.com/api/pricing" target="_blank" rel="noopener">tryallapi.com/api/pricing</a></span>
  <span>''' + e(c["footer_disclaimer"]) + '''</span>
</div></footer>
<div class="lightbox" id="lightbox"><img alt=""></div>
<script src="''' + base + '''assets/app.js"></script>
</body>
</html>
'''


def render_block(block, lang):
    kind = block[0]
    if kind == "p":
        return "<p>" + rewrite_links(block[1], lang) + "</p>"
    if kind == "h3":
        return "<h3>" + rewrite_links(block[1], lang) + "</h3>"
    if kind == "list":
        ordered, items = block[1], block[2]
        tag = "ol" if ordered else "ul"
        return "<" + tag + ">" + "".join("<li>" + rewrite_links(it, lang) + "</li>" for it in items) + "</" + tag + ">"
    if kind == "table":
        headers, rows = block[1], block[2]
        th = "".join("<th>" + rewrite_links(h, lang) + "</th>" for h in headers)
        tr = "".join("<tr>" + "".join("<td>" + rewrite_links(cell, lang) + "</td>" for cell in row) + "</tr>" for row in rows)
        return '<div class="table-wrap"><table><thead><tr>' + th + '</tr></thead><tbody>' + tr + '</tbody></table></div>'
    if kind == "note":
        cls, text = block[1], block[2]
        return '<div class="note ' + e(cls) + '">' + rewrite_links(text, lang) + '</div>'
    if kind == "code":
        title, code = block[1], block[2]
        return ('<div class="code-block"><div class="code-head"><span>' + e(title) +
                '</span><button class="copy-btn" type="button">' + e(I18N[lang]["copy"]) +
                '</button></div><pre><code>' + e(code) + '</code></pre></div>')
    if kind == "html":
        return rewrite_links(block[1], lang)
    raise ValueError("unknown block: " + kind)


def related_models_html(names, lang):
    if not names:
        return ""
    c = I18N[lang]
    base = "../" * c["depth"]
    rows = []
    for n in names:
        info = MODELS.get(n)
        price_key = "price_en" if lang == "en" else "price_zh"
        if info and info["available"]:
            link = '<a href="' + base + 'models/' + info["file"] + '">' + e(n) + '</a>'
            rows.append("<tr><td><code>" + link + "</code></td><td>" + e(info["vendor"]) +
                        "</td><td>" + e(info["type"]) + "</td><td>" + e(info[price_key]) +
                        "</td><td><span class=\"badge ok\">" + e(c["status_ok"]) + "</span></td></tr>")
        else:
            rows.append("<tr><td><code>" + e(n) + "</code></td><td>—</td><td>—</td><td>—</td>" +
                        "<td><span class=\"badge neutral\">" + e(c["status_no"]) + "</span></td></tr>")
    th = "".join("<th>" + h + "</th>" for h in c["hub_cols"])
    return (
        '<h2 id="hub-models"><span class="sec-num">⌁</span>' + e(c["hub_head"]) + '</h2>'
        '<p>' + c["hub_intro"] + '</p>'
        '<div class="table-wrap"><table><thead><tr>' + th + '</tr></thead><tbody>' + "".join(rows) +
        '</tbody></table></div>'
    )


def build_post(post, all_posts, lang):
    c = I18N[lang]
    slug = post["slug"]
    url = c["blog_url"] + slug + ".html"
    title = post["title"]
    seo_title = post.get("seo_title") or (title + " · " + c["site_name"])
    desc = post["description"]
    date = post.get("date_published", "2027-01-01")
    other_url = (SITE_ROOT + "/en/blog/" + slug + ".html") if lang == "zh" else (SITE_ROOT + "/blog/" + slug + ".html")

    parts = [
        '<div class="article-hero">',
        '<div class="crumbs"><a href="index.html">' + e(c["back_blog"]) + '</a> / <a href="' + "../" * c["depth"] + 'index.html">' + e(c["home_crumb"]) + '</a> / ' + e(post["category"]) + '</div>',
        '<h1>' + e(title) + '</h1>',
        '<p class="lead">' + e(desc) + '</p>',
        '<div style="display:flex;flex-wrap:wrap;gap:8px;">',
        '<span class="badge blue">' + e(post["category"]) + '</span>',
        '<span class="badge ok">' + e(c["updated"]) + ' ' + e(date) + '</span>',
        '<span class="badge neutral">' + str(len(post["sections"])) + ' ' + e(c["sections"]) + '</span>',
        '</div></div>',
        '',
        '<div class="quick-answer" id="answer">',
        '<div class="qa-head"><span class="qa-label">' + e(c["qa_label"]) + '</span><span class="qa-src">' + e(c["qa_src"]) + ' ' + e(VERIFIED_DATE) + ' ' + e(c["qa_reusable"]) + '</span></div>',
        '<p class="qa-main">' + rewrite_links(post["quick_answer"], lang) + '</p>',
        '<p class="qa-sub">' + rewrite_links(post["quick_answer_sub"], lang) + '</p>',
        '</div>',
        '',
        '<div class="toc"><a href="#answer">' + e(c["toc_answer"]) + '</a>',
    ]
    for s in post["sections"]:
        parts.append('<a href="#' + e(s["id"]) + '">' + e(s["nav"] or s["heading"]) + '</a>')
    parts.append('<a href="#hub-models">' + e(c["toc_hub"]) + '</a><a href="#faq">' + e(c["toc_faq"]) + '</a></div>')

    for idx, s in enumerate(post["sections"], 1):
        parts.append('<h2 id="' + e(s["id"]) + '"><span class="sec-num">' + ("%02d" % idx) + '</span>' + e(s["heading"]) + '</h2>')
        for b in s["blocks"]:
            parts.append(render_block(b, lang))

    parts.append(related_models_html(post.get("related_models", []), lang))

    parts.append('<div id="faq"></div><h2 id="faq"><span class="sec-num">' + ("%02d" % (len(post["sections"]) + 1)) + '</span>' + e(c["faq_title"]) + '</h2>')
    for q, a in post["faq"]:
        parts.append('<h3>' + e(q) + '</h3><p>' + rewrite_links(a, lang) + '</p>')

    others = [p for p in all_posts if p["slug"] != slug]
    parts.append('<h2 id="related"><span class="sec-num">' + ("%02d" % (len(post["sections"]) + 2)) + '</span>' + e(c["related_title"]) + '</h2><ul>')
    for p in others[:4]:
        parts.append('<li><a href="' + e(p["slug"]) + '.html">' + e(p["title"]) + '</a></li>')
    parts.append('</ul>')

    parts.append(
        '<div class="note"><strong>' + c["source_head"] + '</strong>'
        '<a href="' + e(post["source_url"]) + '" target="_blank" rel="noopener">' + e(post["source_title"]) + '</a>'
        '（' + e(post.get("source_date", "2027-01-01")) + '）' + c["source_mid"] + e(VERIFIED_DATE) +
        ' <a href="https://tryallapi.com/api/pricing" target="_blank" rel="noopener">/api/pricing</a>' + c["source_tail"] + '</div>'
    )

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": c["site_name"], "item": SITE_ROOT + "/"},
                {"@type": "ListItem", "position": 2, "name": c["crumb_blog"], "item": c["blog_url"] + "index.html"},
                {"@type": "ListItem", "position": 3, "name": title, "item": url},
            ]},
            {"@type": "Article", "headline": title, "description": desc,
             "inLanguage": c["lang"], "datePublished": date, "dateModified": VERIFIED_DATE,
             "keywords": ", ".join(post.get("keywords", [])),
             "mainEntityOfPage": {"@type": "WebPage", "@id": url},
             "author": {"@type": "Organization", "name": c["site_name"]},
             "publisher": {"@type": "Organization", "name": c["site_name"]}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
                for q, a in post["faq"]
            ]},
        ],
    }
    return shell(seo_title, "\n".join(parts), desc, url, jsonld_script(schema), og_type="article",
                 lang=lang, other_url=other_url, x_default=SITE_ROOT + "/blog/" + slug + ".html")


def build_index(all_posts, lang):
    c = I18N[lang]
    url = c["blog_url"] + "index.html"
    desc = c["index_desc"]
    cards = []
    for p in all_posts:
        cards.append(
            '<a class="latest-card overseas" href="' + e(p["slug"]) + '.html">'
            '<div class="lc-top"><span class="lc-date">' + e(p.get("date_published", VERIFIED_DATE)) +
            ' ' + e(c["index_card_tag"]) + '</span><span class="badge blue">' + e(p["category"]) + '</span></div>'
            '<div class="lc-name">' + e(p["title"]) + '</div>'
            '<div class="lc-meta">' + " · ".join(e(k) for k in p.get("keywords", [])[:3]) + '</div>'
            '<div class="lc-tag">' + e(p["description"]) + '</div>'
            '<div class="lc-link">' + e(c["index_read"]) + '</div></a>'
        )
    if lang == "zh":
        badge_count = str(len(all_posts)) + " " + c["index_tags"][1]
        badge_updated = c["index_tags"][3] + " " + VERIFIED_DATE
    else:
        badge_count = str(len(all_posts)) + " " + c["index_tags"][0]
        badge_updated = c["index_tags"][2] + " " + VERIFIED_DATE
    toc_html = "".join('<a href="' + e(h) + '">' + e(t) + '</a>' for h, t in c["index_toc"])
    body = (
        '<div class="article-hero">'
        '<div class="crumbs"><a href="' + "../" * c["depth"] + 'index.html">← ' + e(c["home_crumb"]) + '</a> / ' + e(c["crumb_blog"]) + '</div>'
        '<h1>' + e(c["index_title"]) + '</h1>'
        '<p class="lead">' + e(c["index_lead"]) + '</p>'
        '<div style="display:flex;flex-wrap:wrap;gap:8px;"><span class="badge ok">' + e(badge_count) + '</span>'
        '<span class="badge blue">' + e(c["index_tags"][2 if lang == "en" else 1]) + '</span>'
        '<span class="badge neutral">' + e(badge_updated) + '</span></div></div>'
        '<div class="toc">' + toc_html + '</div>'
        '<div class="latest-grid">' + "".join(cards) + '</div>'
        '<div class="note"><strong>' + c["index_note_head"] + '</strong>' + c["index_note"] + '</div>'
    )
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": c["site_name"], "item": SITE_ROOT + "/"},
                {"@type": "ListItem", "position": 2, "name": c["crumb_blog"], "item": url},
            ]},
            {"@type": "CollectionPage", "name": c["index_title"], "description": desc,
             "inLanguage": c["lang"], "url": url,
             "mainEntity": {"@type": "ItemList", "numberOfItems": len(all_posts), "itemListElement": [
                 {"@type": "ListItem", "position": i, "name": p["title"], "url": c["blog_url"] + p["slug"] + ".html"}
                 for i, p in enumerate(all_posts, 1)
             ]}},
        ],
    }
    return shell(c["index_seo"], body, desc, url, jsonld_script(schema), og_type="website", lang=lang)


def main():
    for lang in ("zh", "en"):
        c = I18N[lang]
        posts = c["posts"]
        os.makedirs(c["out"], exist_ok=True)
        with open(os.path.join(c["out"], "index.html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(build_index(posts, lang))
        for p in posts:
            with open(os.path.join(c["out"], p["slug"] + ".html"), "w", encoding="utf-8", newline="\n") as f:
                f.write(build_post(p, posts, lang))
        print("blog pages [" + lang + "]:", len(posts) + 1)


if __name__ == "__main__":
    main()
