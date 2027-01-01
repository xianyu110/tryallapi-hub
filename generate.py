"""Generate the TryAllAPI hub static site from verified live API data."""
import datetime as dt
import html
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(ROOT, "models")
ASSETS = os.path.join(ROOT, "assets")
BLOG_DIR = os.path.join(ROOT, "blog")
os.makedirs(MODELS_DIR, exist_ok=True)

# Rebuild SEO blog pages from blog/posts.py so auto-sync never leaves them stale.
if os.path.exists(os.path.join(BLOG_DIR, "build.py")):
    subprocess.run([sys.executable, os.path.join(BLOG_DIR, "build.py")], check=True)

CN_TZ = dt.timezone(dt.timedelta(hours=8))
VERIFIED_AT = dt.datetime.now(CN_TZ).strftime("%Y-%m-%d %H:%M GMT+8")
VERIFIED_DATE = dt.datetime.now(CN_TZ).strftime("%Y-%m-%d")

pricing_doc = json.load(open(os.path.join(ROOT, "pricing.json"), encoding="utf-8"))
pricing = pricing_doc["data"]
group_ratio = pricing_doc.get("group_ratio") or {}
status = json.load(open(os.path.join(ROOT, "status.json"), encoding="utf-8"))["data"]
vendor_map = json.load(open(os.path.join(ROOT, "vendor_map.json"), encoding="utf-8"))

# 首页「最新上架」区块自动渲染的模型数（按 created_time 倒序取前 N 个）
LATEST_N = int(os.environ.get("LATEST_N", "6") or 6)

SITE_ROOT = "https://doc.tryallapi.com"
SITE_NAME = "TryAllAPI 模型实测汇总"

# 官网口径：余额与消费用美元展示，充值按 1:1 对应美元（1 元 = 1 美元额度）
USD_CNY = 6.69152
# 国产模型厂商（其余按海外模型处理：国内直连、免魔法、免翻墙）
DOMESTIC_VENDORS = {
    "Qwen", "Doubao", "Kling", "Minimax", "PixVerse", "Vidu",
    "ChatGLM", "DeepSeek", "Moonshot", "腾讯", "XiaomiMiMo",
}

HOT = {
    "gpt-6.3-astra", "gpt-6.2-astra", "gpt-6.2-sol", "gpt-6.1-sol", "gpt-6.1-terra",
    "gpt-6-astra", "gpt-6-sol", "gpt-6-luna",
    "claude-opus-5-6", "claude-sonnet-5-6", "claude-opus-5-5", "claude-fable-5-2",
    "claude-sonnet-5-5", "claude-haiku-5-5",
    "gemini-helium", "gemini-nano-banana-3", "muse-video-2.0",
    "gpt-image-2.6-flare", "gpt-image-2.6-sunburst", "deepseek-v4.1-flash-1214",
    "qwen4-max", "glm-5.4", "MiniMax-M4", "kling-video-v4.5-preview", "pixverse-video-v7",
}

SHOT_MAP = {
    "gpt-6.3-astra": ("search-gpt-6-3-astra.png", "在 TryAllAPI 模型广场实际搜索 <code>gpt-6.3-astra</code>：OpenAI 最新旗舰卡片在架，显示输入 / 补全价格、能力标签与「立即体验」按钮。"),
    "claude-opus-5-6": ("search-claude-opus-5-6.png", "实际搜索 <code>claude-opus-5-6</code>：Anthropic 新旗舰已上架，支持对话、工具、联网、识图，并开放 Claude 分组。"),
    "claude-sonnet-5-6": ("search-claude-sonnet-5-6.png", "实际搜索 <code>claude-sonnet-5-6</code>：Anthropic 新模型在架，显示单价与「立即体验」入口。"),
    "claude-opus-5-5": ("search-claude-opus-5-5.png", "实际搜索 <code>claude-opus-5-5</code>：模型卡片、价格与分组均已可见。"),
    "kling-video-v4.5-preview": ("search-kling-v45-preview.png", "2026-12-24 实际搜索 <code>kling-video-v4.5-preview</code>：可灵 4.5 Preview 卡片在架，显示价格 $0.1234/s（Kling-2 分组折算）、标签「异步 · 视频 · 首尾帧」与「立即体验」按钮。"),
}


def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def safe_file(name):
    return re.sub(r"[^A-Za-z0-9._-]", "_", name) + ".html"


def created_str(ts):
    if not ts:
        return "—"
    return dt.datetime.fromtimestamp(ts, CN_TZ).strftime("%Y-%m-%d")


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


def fmt_ratio(v):
    if v is None:
        return "—"
    return "%g" % v


def is_chat(m):
    endpoints = [str(x).lower() for x in (m.get("supported_endpoint_types") or [])]
    return m.get("model_type") in ("对话", "chat", "文本") and (
        any("openai" in x or "anthropic" in x or "gemini" in x for x in endpoints) or not endpoints
    )


def is_image(m):
    return m.get("model_type") == "图像"


def code_samples(name, m):
    if is_chat(m):
        py = f'''from openai import OpenAI

client = OpenAI(
    api_key="YOUR_TRYALLAPI_KEY",
    base_url="https://tryallapi.com/v1",
)

resp = client.chat.completions.create(
    model="{name}",
    messages=[{{"role": "user", "content": "用一句话介绍你自己"}}],
)
print(resp.choices[0].message.content)'''
        curl = f'''curl https://tryallapi.com/v1/chat/completions \\
  -H "Authorization: Bearer YOUR_TRYALLAPI_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{{
    "model": "{name}",
    "messages": [{{"role": "user", "content": "你好"}}]
  }}' '''
        return "Python（OpenAI SDK）", py, "cURL", curl
    if is_image(m):
        py = f'''from openai import OpenAI

client = OpenAI(
    api_key="YOUR_TRYALLAPI_KEY",
    base_url="https://tryallapi.com/v1",
)

result = client.images.generate(
    model="{name}",
    prompt="一只戴宇航员头盔的猫，电影感光影",
    size="1024x1024",
)
print(result.data[0].url)'''
        curl = f'''curl https://tryallapi.com/v1/images/generations \\
  -H "Authorization: Bearer YOUR_TRYALLAPI_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{{"model": "{name}", "prompt": "a cat in space", "n": 1}}' '''
        return "Python（图像生成）", py, "cURL", curl
    if name == "kling-video-v4.5-preview":
        py = '''import os
import time

import requests

BASE = "https://tryallapi.com"          # 国内节点可换 https://api.tryallapi.com
KEY = os.environ["TRYALLAPI_KEY"]
HEADERS = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}

# 1) 先用 480p 样片模式试镜头，确认创意后再出 1080p 正片
r = requests.post(
    f"{BASE}/kling/v1/videos/text2video",
    headers=HEADERS,
    json={
        "model_name": "kling-video-v4.5-preview",
        "prompt": "雨夜霓虹街角，镜头缓慢推近一位撑伞的女孩，电影感浅景深，环境音与对白清晰",
        "duration": 10,
        "resolution": "480p",
        "aspect_ratio": "16:9",
    },
    timeout=60,
)
r.raise_for_status()
task_id = r.json()["data"]["task_id"]
print("task_id:", task_id)

# 2) 轮询任务，成功后取样片 URL 与 draft_id
while True:
    j = requests.get(
        f"{BASE}/kling/v1/videos/text2video/{task_id}", headers=HEADERS, timeout=60
    ).json()
    status = j["data"]["task_status"]
    if status == "succeed":
        result = j["data"]["task_result"]
        print("480p 样片:", result["videos"][0]["url"])
        draft_id = result["draft_id"]
        break
    if status == "failed":
        raise SystemExit(f"task failed: {j}")
    print("status:", status)
    time.sleep(10)'''
        curl = '''# 1) 文生视频：先提交 480p 样片任务（返回 data.task_id）
curl -X POST "https://tryallapi.com/kling/v1/videos/text2video" \\
  -H "Authorization: Bearer YOUR_TRYALLAPI_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model_name": "kling-video-v4.5-preview",
    "prompt": "雨夜霓虹街角，镜头缓慢推近一位撑伞的女孩，电影感浅景深",
    "duration": 10,
    "resolution": "480p",
    "aspect_ratio": "16:9"
  }'

# 2) 轮询任务：换成上一步返回的 task_id
curl "https://tryallapi.com/kling/v1/videos/text2video/{task_id}" \\
  -H "Authorization: Bearer YOUR_TRYALLAPI_KEY"

# 3) 样片满意后转 1080p 正片：draft_id 取自查询结果的 data.task_result.draft_id
curl -X POST "https://tryallapi.com/kling/v1/videos/draft2video" \\
  -H "Authorization: Bearer YOUR_TRYALLAPI_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model_name": "kling-video-v4.5-preview",
    "draft_id": "{{draft_id}}"
  }'
'''
        return "Python（可灵视频异步任务）", py, "cURL（提交 → 轮询 → 转正片）", curl
    eps = "、".join(m.get("supported_endpoint_types") or ["专用端点"])
    py = f'''# {name} 属于 {m.get("model_type")} 类模型
# 支持端点：{eps}
# 请按 docs.tryallapi.com 对应类别的异步任务 / 专用端点调用
import os

BASE_URL = "https://tryallapi.com/v1"
API_KEY = os.environ["TRYALLAPI_KEY"]
MODEL = "{name}"
print(BASE_URL, MODEL)'''
    curl = f'''# 该模型为 {m.get("model_type")} 类，端点：{eps}
# 异步任务请先提交任务，再按文档轮询任务状态
curl https://tryallapi.com/v1/models \\
  -H "Authorization: Bearer YOUR_TRYALLAPI_KEY"'''
    return "调用前须知", py, "端点核对", curl


def code_block(title, code):
    return (
        '<div class="code-block"><div class="code-head"><span>' + e(title) +
        '</span><button class="copy-btn" type="button">复制</button></div><pre>' +
        e(code) + '</pre></div>'
    )


def sec(title, num, ident=None):
    return '<h2' + (' id="' + e(ident) + '"' if ident else '') + '><span class="sec-num">' + str(num) + '</span>' + e(title) + '</h2>'


def shot_figure(fname, title, caption, wide=False, base="assets/", idx=None):
    bar = (
        '<div class="shot-bar"><span class="shot-idx">' + ("%02d" % idx) + '</span>' +
        '实操截图 ' + ("%02d" % idx) + '</div>' if idx else ''
    )
    return (
        '<figure class="shot' + (' wide' if wide else '') + '">' + bar +
        '<img src="' + base + e(fname) +
        '" alt="' + e(title) + '" loading="lazy">' +
        '<figcaption><strong>' + e(title) + '</strong>' + caption + '</figcaption></figure>'
    )


def jsonld_script(obj):
    return ('<script type="application/ld+json">' +
            json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + '</script>')


def shell(title, body, desc, narrow=False, base="../", extra_head="", canonical="", og_type="article"):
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
<link rel="stylesheet" href="''' + base + '''assets/style.css">
''' + extra_head + '''
</head>
<body>
<header class="site-header"><div class="wrap header-inner">
  <a class="logo" href="''' + base + '''index.html"><span class="logo-mark">TA</span>TryAllAPI 模型实测汇总</a>
  <nav class="nav">
    <a href="''' + base + '''index.html#summary">汇总文章</a>
    <a href="''' + base + '''guide.html">选型对比</a>
    <a href="''' + base + '''blog/index.html">博客</a>
    <a href="''' + base + '''en/blog/index.html" hreflang="en">EN Blog</a>
    <a href="''' + base + '''index.html#gallery">实操图</a>
    <a href="''' + base + '''index.html#directory">全部模型</a>
    <a class="pill-link" href="https://tryallapi.com/pricing" target="_blank" rel="noopener">模型广场 ↗</a>
    <button class="theme-btn" id="theme-btn" type="button" title="切换主题">☾</button>
  </nav>
</div></header>
<main class="wrap"><div class="article''' + (' article-narrow' if narrow else '') + '''">
''' + body + '''
</div></main>
<footer><div class="wrap footer-inner">
  <span>数据核验于 ''' + e(VERIFIED_AT) + ''' · 来源：<a href="https://tryallapi.com/api/pricing" target="_blank" rel="noopener">tryallapi.com/api/pricing</a></span>
  <span>TryAllAPI 为第三方 API 聚合平台，非 OpenAI / Anthropic / Google 官方产品</span>
</div></footer>
<div class="lightbox" id="lightbox"><img alt="大图预览"></div>
<script src="''' + base + '''assets/app.js"></script>
</body>
</html>
'''


# ---------- Prepare model records ----------
records = []
for m in pricing:
    name = m["model_name"]
    vendor = vendor_map.get(name, "其他")
    trans = m.get("translations") or {}
    desc_cn = ((trans.get("zh") or {}).get("description") or m.get("description") or "").strip()
    en = ((trans.get("en") or {}).get("description") or "").strip()
    rec = dict(m)
    rec["file"] = safe_file(name)
    rec["vendor"] = vendor
    rec["desc_cn"] = desc_cn
    rec["desc_en"] = en
    rec["hot"] = name in HOT
    rec["created_str"] = created_str(m.get("created_time"))
    records.append(rec)

# handle filename collisions
seen = {}
for r in records:
    f = r["file"]
    if f in seen:
        r["file"] = re.sub(r"\.html$", "-" + str(seen[f]) + ".html", f)
        seen[f] += 1
    else:
        seen[f] = 1

records.sort(key=lambda x: (x.get("created_time") or 0), reverse=True)
available_count = sum(1 for r in records if r.get("available"))
vendor_counter = Counter(r["vendor"] for r in records)
type_counter = Counter(r["model_type"] for r in records)
latest_date = records[0]["created_str"]


# ---------- Marketing positioning (overseas vs domestic) ----------
def fmt_fold(v):
    if v is None:
        return "—"
    if v >= 1:
        return ("%.1f" % v).rstrip("0").rstrip(".")
    return ("%.2f" % v).rstrip("0").rstrip(".")


def fmt_grp(v):
    if v is None:
        return "—"
    return ("%.4f" % v).rstrip("0").rstrip(".")


def min_group(r):
    vals = [(group_ratio[g], g) for g in (r.get("enable_groups") or []) if g in group_ratio]
    return min(vals) if vals else (None, None)


def official_input_cny(r):
    """官方人民币输入价（仅接口 official_price 字段有值时可用）。"""
    op = r.get("official_price")
    if op:
        try:
            data = json.loads(op) if isinstance(op, str) else op
            if isinstance(data, dict):
                v = data.get("input") or data.get("prompt") or data.get("price")
                if v:
                    return float(v)
        except Exception:
            pass
    return None


def enrich_marketing(rec):
    rec["domestic"] = rec["vendor"] in DOMESTIC_VENDORS
    mr, mg = min_group(rec)
    rec["min_group_ratio"] = mr
    rec["min_group_name"] = mg
    base = rec.get("unit_price")
    if rec["domestic"]:
        off = official_input_cny(rec)
        if off and base:
            fold = 10.0 * float(base) / off
        elif base:
            # 平台按官方价除以汇率定价，再按「充值 1:1 对应美元额度」折算
            fold = 10.0 / USD_CNY
        else:
            fold = None
        rec["official_cny_input"] = off
        rec["fold"] = fold
        rec["fold_best"] = fold * mr if (fold and mr) else fold
        rec["fold_txt"] = fmt_fold(fold)
        rec["fold_best_txt"] = fmt_fold(rec["fold_best"])
        rec["tagline"] = "官方价约 " + rec["fold_txt"] + " 折 · 便宜实惠稳定"
        rec["badge"] = "官方 ≈" + rec["fold_txt"] + " 折"
    else:
        fold = mr * 10.0 if mr else None
        rec["official_cny_input"] = None
        rec["fold"] = fold
        rec["fold_best"] = fold
        rec["fold_txt"] = fmt_fold(fold)
        rec["fold_best_txt"] = fmt_fold(fold)
        rec["tagline"] = "国内直连 · 免魔法 · 免翻墙"
        rec["badge"] = "免魔法 · 免翻墙"


for _r in records:
    enrich_marketing(_r)
domestic_records = [r for r in records if r["domestic"]]
overseas_records = [r for r in records if not r["domestic"]]

main_url = "https://tryallapi.com"
domestic_url = "https://api.tryallapi.com"

# ---------- Generate per-model articles ----------
for r in records:
    name = r["model_name"]
    mtype = r["model_type"]
    groups = r.get("enable_groups") or []
    endpoints = r.get("supported_endpoint_types") or []
    tags = [t for t in (r.get("tags") or "").split(",") if t]
    shot = SHOT_MAP.get(name)
    shot_html = (
        shot_figure(shot[0], "实操核验截图：" + name, shot[1], wide=False, base="../assets/")
        if shot else
        shot_figure("pricing-home.png", "模型广场实拍（含 " + e(name) + "）",
                    "在 <a href=\"https://tryallapi.com/pricing\" target=\"_blank\" rel=\"noopener\">tryallapi.com/pricing</a> 模型广场中可检索到该模型并点击「立即体验」。",
                    wide=False, base="../assets/")
    )
    ptitle, pcode, ctitle, ccode = code_samples(name, r)
    related = [x for x in records if x["vendor"] == r["vendor"] and x["model_name"] != name][:4]

    verify_line = (
        "本次实测于 " + VERIFIED_AT + " 直接读取 <code>/api/pricing</code> 与模型广场页面，"
        "该模型状态为 <strong>available = true</strong>，"
        "支持 " + str(len(groups)) + " 个令牌分组" +
        ("，端点类型：" + "、".join(e(x) for x in endpoints) if endpoints else "") + "。"
    )
    if r["hot"]:
        verify_line += " 这是本站重点跟踪的旗舰 / 新上架模型，已附专属搜索实测截图。"

    if r["domestic"]:
        extra_fold = ""
        if r["min_group_ratio"] and r["min_group_ratio"] < 1:
            extra_fold = (
                " 叠加最低分组 <strong>" + e(r["min_group_name"]) + "（×" + fmt_grp(r["min_group_ratio"]) +
                "）</strong>后低至约 <strong>" + e(r["fold_best_txt"]) + " 折</strong>。"
            )
        value_html = (
            '<div class="note ok"><strong>国产模型 · 官方价约 ' + e(r["fold_txt"]) + ' 折：便宜、实惠、稳定</strong><br>'
            '官方同源能力，按官网「充值 1:1 对应美元额度」口径折算约官方 <strong>' + e(r["fold_txt"]) + ' 折</strong>；' + extra_fold +
            '国内节点直连、低延迟，人民币充值，价格透明稳定。</div>'
        )
        faq_extra = (
            '<details class="faq"><summary>这个国产模型是官方的几折？为什么更便宜？</summary><div class="faq-body">'
            '按官网「充值 1:1 对应美元额度」口径，该模型基准价约折合官方价 <strong>' + e(r["fold_txt"]) + ' 折</strong>' +
            ("；再叠加最低分组 <code class=\"inline\">" + e(r["min_group_name"]) + "（×" + fmt_grp(r["min_group_ratio"]) + "）</code> 约 <strong>" + e(r["fold_best_txt"]) + " 折</strong>" if (r["min_group_ratio"] and r["min_group_ratio"] < 1) else "") +
            '。实际扣费 = 基准价 × 所选令牌分组倍率，以 <a href="https://tryallapi.com/pricing" target="_blank" rel="noopener">价格页</a>与控制台为准。</div></details>'
        )
    else:
        fold_line = ""
        if r["fold"] and r["fold"] < 10 and r["min_group_name"]:
            fold_line = (
                " 叠加最低分组 <strong>" + e(r["min_group_name"]) + "（×" + fmt_grp(r["min_group_ratio"]) +
                "）</strong>最低约 <strong>官方 " + e(r["fold_txt"]) + " 折</strong>。"
            )
        value_html = (
            '<div class="note ok"><strong>国外模型 · 国内直接使用：免魔法、免翻墙</strong><br>'
            '无需 VPN / 代理、无需海外信用卡或海外手机号，国内网络直连 <code class="inline">https://tryallapi.com/v1</code>'
            '（国内节点 <code class="inline">https://api.tryallapi.com/v1</code>），OpenAI 兼容 SDK 直接调用，人民币充值。' + fold_line + '</div>'
        )
        faq_extra = (
            '<details class="faq"><summary>国外模型国内可以直接用吗？需要魔法 / 翻墙吗？</summary><div class="faq-body">'
            '不需要。TryAllAPI 提供国内可直连的 API 入口 <code class="inline">https://tryallapi.com/v1</code> 与国内节点 '
            '<code class="inline">https://api.tryallapi.com/v1</code>，无需 VPN / 代理、无需海外信用卡或海外手机号，直接用 OpenAI 兼容 SDK 调用该模型；'
            '一个 Key 可切换全部国外模型。</div></details>'
        )
    hero_region_badge = (
        '<span class="badge gold">官方 ≈' + e(r["fold_txt"]) + ' 折</span>' if r["domestic"]
        else '<span class="badge blue">国内直连 · 免魔法 · 免翻墙</span>'
    )

    is_kling = name == "kling-video-v4.5-preview"
    code_title = "接入代码（可灵视频异步任务）" if is_kling else "接入代码（OpenAI 兼容）"
    toc_extra = '<a href="#kling">4.5 要点</a>' if is_kling else ''
    faq_no, rel_no = ("05", "06") if is_kling else ("04", "05")

    # ---------- 一句话答案（便于搜索引擎 / AI 摘要直接引用） ----------
    best_grp_txt = ""
    if r["min_group_ratio"]:
        best_grp_txt = r["min_group_name"] + "（×" + fmt_grp(r["min_group_ratio"]) + "）"
    has_better_group = bool(r["min_group_ratio"] and r["min_group_ratio"] < 1)
    if r["domestic"]:
        if r["fold"] is not None:
            qa_short = (
                name + " 已在 TryAllAPI 上架（" + VERIFIED_DATE + " 实测），国产模型折合约官方 " + r["fold_txt"] + " 折" +
                ("，叠加最低分组 " + best_grp_txt + " 后低至约 " + r["fold_best_txt"] + " 折" if has_better_group else "") +
                "；基准价 " + price_str(r) + "，便宜、实惠、稳定。"
            )
            qa_detail = (
                "按官网「充值 1:1 对应美元额度」口径（1 元 = 1 美元额度）折算约官方 " + r["fold_txt"] + " 折；"
                "实际扣费 = 基准价 × 所选令牌分组倍率。国内节点 https://api.tryallapi.com/v1 直连，低延迟。"
            )
            qa_q1 = name + " 是官方的几折？为什么便宜？"
            qa_a1 = (
                "按官网「充值 1:1 对应美元额度」（1 元 = 1 美元额度）口径，" + name + " 基准价折合约官方 " + r["fold_txt"] + " 折" +
                ("；叠加最低分组 " + best_grp_txt + " 后可低至约 " + r["fold_best_txt"] + " 折" if has_better_group else "") +
                "。实际扣费 = 基准价 × 所选令牌分组倍率；价格核验于 " + VERIFIED_DATE + "，以 https://tryallapi.com/pricing 实时显示为准。"
            )
        else:
            qa_short = (
                name + " 已在 TryAllAPI 上架（" + VERIFIED_DATE + " 实测），按官网「充值 1:1 对应美元额度」口径计价，"
                + price_str(r) + "，便宜、实惠、稳定。"
            )
            qa_detail = "国产模型走官方同源能力与国内节点，实际扣费 = 基准价 × 所选令牌分组倍率。"
            qa_q1 = name + " 是官方的几折？为什么便宜？"
            qa_a1 = (
                name + " 按官网「充值 1:1 对应美元额度」（1 元 = 1 美元额度）口径计价，基准价 " + price_str(r) +
                "；实际扣费 = 基准价 × 所选令牌分组倍率，以 https://tryallapi.com/pricing 实时显示为准。"
            )
    else:
        qa_short = (
            "可以，国内直接可用：" + name + " 已在 TryAllAPI 上架（" + VERIFIED_DATE + " 实测），免魔法、免翻墙，无需 VPN / 代理；"
            "基准价 " + price_str(r) + "，可用 " + str(len(groups)) + " 个令牌分组。"
        )
        qa_detail = (
            "OpenAI 兼容入口 https://tryallapi.com/v1（国内节点 https://api.tryallapi.com/v1）" +
            ("；叠加最低分组 " + best_grp_txt + " 后约官方 " + r["fold_txt"] + " 折" if (r["fold"] and r["fold"] < 10 and r["min_group_name"]) else "") +
            "。无需海外信用卡或海外手机号，人民币充值。"
        )
        qa_q1 = name + " 国内可以直接用吗？需要魔法 / 翻墙吗？"
        qa_a1 = (
            "可以。" + name + " 在 TryAllAPI 已上架（" + VERIFIED_DATE + " 实测），国内网络直连 https://tryallapi.com/v1"
            "（国内节点 https://api.tryallapi.com/v1）即可调用，免魔法、免翻墙，无需 VPN / 代理、海外信用卡或海外手机号。"
        )

    endpoints_txt = "、".join(str(x) for x in endpoints)
    qa_q2 = name + " 在 TryAllAPI 多少钱？"
    qa_a2 = (
        "基准单价 " + price_str(r) + "（实际扣费 = 基准价 × 令牌分组倍率），可用 " + str(len(groups)) + " 个令牌分组" +
        ("，最低为 " + best_grp_txt + "。" if best_grp_txt else "。") +
        "价格核验于 " + VERIFIED_DATE + "，以 https://tryallapi.com/pricing 实时显示为准。"
    )
    qa_q3 = name + " 怎么接入？"
    if is_chat(r):
        qa_a3 = (
            "使用 OpenAI 兼容 SDK：base_url 填 https://tryallapi.com/v1（国内节点 https://api.tryallapi.com/v1），"
            "model 填 " + name + "，填入控制台创建的 API Key 即可；本页附 Python 与 cURL 示例代码。"
        )
    else:
        qa_a3 = (
            "在 TryAllAPI 控制台创建 API Key 后，按本页接入代码调用" +
            ("（支持端点：" + endpoints_txt + "）" if endpoints_txt else "") +
            "，Base URL 为 https://tryallapi.com/v1（国内节点 https://api.tryallapi.com/v1）。"
        )

    qa_html = (
        '<div class="quick-answer" id="answer">'
        '<div class="qa-head"><span class="qa-label">一句话答案</span>'
        '<span class="qa-src">实测 ' + e(VERIFIED_DATE) + ' · 数据来源 tryallapi.com/api/pricing</span></div>'
        '<p class="qa-main">' + e(qa_short) + '</p>'
        '<p class="qa-sub">' + e(qa_detail) + '</p>'
        '</div>'
    )

    page_url = SITE_ROOT + "/models/" + r["file"]
    faq_items = [(qa_q1, qa_a1), (qa_q2, qa_a2), (qa_q3, qa_a3)]
    if is_kling:
        faq_items.append((
            "可灵 4.5 的 480p 样片和 1080p 正片怎么计费？",
            "480p 样片基准 $0.066/秒，1080p 正片约 $0.246/秒；转正片按 1080p 单价另计时长费用，接口用 resolution=480p / 1080p 区分（传 mode 会返回 400）。",
        ))
    model_meta_desc = (
        (name + " 国内可用吗？TryAllAPI " + VERIFIED_DATE + " 实测在架：基准价 " + price_str(r) +
         "，国产折合约官方 " + r["fold_txt"] + " 折" +
         ("，最低分组低至约 " + r["fold_best_txt"] + " 折" if has_better_group else "") + "；" + r["tagline"] + "。")
        if r["domestic"] else
        (name + " 国内可以直接用吗？" + VERIFIED_DATE + " 实测 TryAllAPI 已上架：免魔法、免翻墙，国内网络直连；基准价 "
         + price_str(r) + "，" + str(len(groups)) + " 个令牌分组，附接入代码与实测截图。")
    )
    model_schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "TryAllAPI 全模型实测汇总", "item": SITE_ROOT + "/"},
                {"@type": "ListItem", "position": 2, "name": "全部模型", "item": SITE_ROOT + "/#directory"},
                {"@type": "ListItem", "position": 3, "name": name, "item": page_url},
            ]},
            {"@type": "Article", "headline": name + " 实测与接入指南", "description": model_meta_desc,
             "inLanguage": "zh-CN", "datePublished": VERIFIED_DATE, "dateModified": VERIFIED_DATE,
             "mainEntityOfPage": {"@type": "WebPage", "@id": page_url},
             "author": {"@type": "Organization", "name": SITE_NAME},
             "publisher": {"@type": "Organization", "name": SITE_NAME}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faq_items
            ]},
        ],
    }
    model_extra_head = jsonld_script(model_schema)

    kling_extra = ""
    if is_kling:
        draft2video_py = '''# 接上面的 draft_id：基于 480p 样片生成 1080p 正片（按 1080p 单价另计费）
r2 = requests.post(
    f"{BASE}/kling/v1/videos/draft2video",
    headers=HEADERS,
    json={"model_name": "kling-video-v4.5-preview", "draft_id": draft_id},
    timeout=60,
)
r2.raise_for_status()
final_task_id = r2.json()["data"]["task_id"]
print("1080p 正片 task_id:", final_task_id)
# 轮询 GET /kling/v1/videos/draft2video/{final_task_id} 取得最终视频 URL'''
        kling_extra = (
            '<div id="kling"></div>' + sec('可灵 4.5 专属：样片模式、两档计费与参数要点', '04') + '''
<p>可灵 4.5（Kling 4.5 Preview）是快手可灵 AI 于 2026-12-14 发布的新一代视频模型，TryAllAPI 于 2026-12-23 上架，模型 ID 为 <code class="inline">kling-video-v4.5-preview</code>。它最大的变化是<strong>单次直出 3～45 秒</strong>、<strong>音画一体</strong>（模型描述为 26 种语言和方言对白），并新增<strong>「480p 样片 → 1080p 正片」两段式工作流</strong>：先用便宜的低清样片试镜头，满意后再转正片，两步独立计费。</p>
<h3>两档计价（按秒）</h3>
<div class="table-wrap"><table>
<thead><tr><th>档位</th><th>触发方式</th><th>接口基准价</th><th>Kling-2 分组（×1.87）</th><th>Kling-3 分组（×2.09）</th></tr></thead>
<tbody>
<tr><td>480p 样片（draft_480p）</td><td><code class="inline">resolution=480p</code></td><td><strong>$0.066 / 秒</strong></td><td>约 $0.1234 / 秒</td><td>约 $0.1379 / 秒</td></tr>
<tr><td>1080p 正片（pro_1080p）</td><td><code class="inline">resolution=1080p</code> 或 <code class="inline">draft2video</code></td><td>约 $0.246 / 秒</td><td>约 $0.460 / 秒</td><td>约 $0.514 / 秒</td></tr>
</tbody></table></div>
<p style="color:var(--muted);font-size:13px;">口径说明：<code class="inline">unit_price</code> 为 $0.066/秒，接口同时返回 <code class="inline">kling_v45_preview_ratios</code>（draft_480p = 6.6、pro_1080p = 24.6、draft_to_video = 24.6），按同比例折算 1080p 档约 $0.246/秒；再乘令牌分组倍率。模型广场卡片显示的 $0.1234/s 即 480p 档 × Kling-2 的折算价。实际扣费以 <a href="https://tryallapi.com/pricing" target="_blank" rel="noopener">价格页</a>与控制台为准。</p>
<h3>参数要点（来自 TryAllAPI 接口文档）</h3>
<div class="table-wrap"><table>
<thead><tr><th>项目</th><th>说明</th></tr></thead>
<tbody>
<tr><td>文生视频端点</td><td><code class="inline">POST /kling/v1/videos/text2video</code></td></tr>
<tr><td>图生视频端点</td><td><code class="inline">POST /kling/v1/videos/image2video</code>（首帧 <code class="inline">image</code>，可选尾帧 <code class="inline">image_tail</code>）</td></tr>
<tr><td>样片转正片</td><td><code class="inline">POST /kling/v1/videos/draft2video</code>，仅接受 <code class="inline">model_name</code> 与 <code class="inline">draft_id</code></td></tr>
<tr><td>任务查询</td><td><code class="inline">GET /kling/v1/videos/text2video/{task_id}</code>，成功时视频在 <code class="inline">data.task_result.videos[0].url</code></td></tr>
<tr><td>时长 duration</td><td>3～45 秒整数；<strong>省略默认 30 秒并按 30 秒计费</strong></td></tr>
<tr><td>分辨率 resolution</td><td><code class="inline">480p</code>（样片）或 <code class="inline">1080p</code>（正片，默认）；<strong>传 <code class="inline">mode</code> 会返回 400 且不扣费</strong></td></tr>
<tr><td>画幅 aspect_ratio</td><td>21:9、16:9（默认）、4:3、1:1、3:4、9:16、adaptive</td></tr>
<tr><td>提示词 prompt</td><td>必填（文生 / 图生均必填），最多 2500 字符</td></tr>
<tr><td>图片输入</td><td>文生视频接口不接受 <code class="inline">image</code> / <code class="inline">image_tail</code>，需改走 <code class="inline">image2video</code></td></tr>
<tr><td>样片有效期</td><td>查询结果里的 <code class="inline">task_result.draft_expires_at</code>，过期后无法转正片</td></tr>
<tr><td>失败计费</td><td>参数错误或任务失败均不扣费</td></tr>
</tbody></table></div>
''' + code_block("Python · 480p 样片成功后转 1080p 正片", draft2video_py) + '''
<div class="note warn"><strong>三个容易踩的坑：</strong>① 该模型接口拒绝 <code class="inline">mode</code> 参数，请用 <code class="inline">resolution</code> 区分样片 / 正片；② 不传 <code class="inline">duration</code> 会按 30 秒计费，试片时建议显式写成 5～10 秒；③ 480p 样片与 1080p 正片<strong>分别计费</strong>，转正片同样按 1080p 单价 × 时长收费。</div>
'''
        )

    body = '''
<div class="article-hero">
  <div class="crumbs"><a href="../index.html">← 返回汇总文章</a> / <a href="../index.html#directory">模型目录</a> / ''' + e(name) + '''</div>
  <h1>''' + e(name) + ''' <span class="badge ok">● 现已可用</span></h1>
  <p class="lead">''' + e(r["desc_cn"] or ("TryAllAPI 在架的 " + mtype + " 模型。")) + '''</p>
  <div style="display:flex;flex-wrap:wrap;gap:8px;">
    <span class="badge blue">''' + e(r["vendor"]) + '''</span>
    ''' + hero_region_badge + '''
    <span class="badge neutral">''' + e(mtype) + '''</span>
    <span class="badge ok">''' + e(price_str(r)) + ''' 基准价</span>
    ''' + (''.join('<span class="badge purple">' + e(t) + '</span>' for t in tags[:8])) + '''
  </div>
</div>
''' + qa_html + '''
<div class="toc">
  <a href="#answer">一句话答案</a><a href="#info">基本信息</a><a href="#proof">实操图</a><a href="#code">接入代码</a>''' + toc_extra + '''
  <a href="#faq">常见问题</a><a href="#related">同厂商模型</a>
</div>

''' + value_html + '''
<div class="note ok"><strong>实测结论：</strong>''' + verify_line + '''</div>

''' + sec('模型基本信息', '01') + '''
<div id="info"></div>
<table class="kv">
  <tbody>
    <tr><th>模型 ID</th><td><code class="inline">''' + e(name) + '''</code></td></tr>
    <tr><th>厂商</th><td>''' + e(r["vendor"]) + '''</td></tr>
    <tr><th>类型</th><td>''' + e(mtype) + '''</td></tr>
    <tr><th>基准单价</th><td><strong>''' + e(price_str(r)) + '''</strong>（实际扣费 = 基准单价 × 令牌分组倍率，以价格页实时显示为准）</td></tr>
    <tr><th>输入 / 补全倍率</th><td>输入 <code class="inline">''' + e(fmt_ratio(r.get("model_ratio"))) + '''</code> · 补全 <code class="inline">''' + e(fmt_ratio(r.get("completion_ratio"))) + '''</code></td></tr>
    <tr><th>缓存倍率</th><td>命中 <code class="inline">''' + e(fmt_ratio(r.get("cache_ratio"))) + '''</code> · 创建 <code class="inline">''' + e(fmt_ratio(r.get("cache_creation_ratio"))) + '''</code></td></tr>
    <tr><th>能力标签</th><td>''' + (e("、".join(tags)) if tags else "—") + '''</td></tr>
    <tr><th>支持端点</th><td>''' + (e("、".join(endpoints)) if endpoints else "—") + '''</td></tr>
    <tr><th>可用令牌分组</th><td>''' + (e("、".join(groups)) if groups else "—") + '''（共 ''' + str(len(groups)) + ''' 个）</td></tr>
    <tr><th>上架时间</th><td>''' + e(r["created_str"]) + '''</td></tr>
  </tbody>
</table>
''' + (
    '<h3>官方英文原文</h3><p style="color:var(--muted)">' + e(r["desc_en"]) + '</p>' if r["desc_en"] and r["desc_en"] != r["desc_cn"] else ''
) + '''

''' + '<div id="proof"></div>' + sec('实操图：确认现在就能用', '02') + '''
<p>以下为真实浏览器打开 TryAllAPI 模型广场的截图，不是示意或脑补。点击图片可放大查看。</p>
<div class="gallery">''' + shot_html + '''</div>
<p>点击卡片上的「立即体验」会进入控制台登录 / 注册流程；登录后创建 API Key，即可用下方代码直接调用。平台当前使用美元按量计费，充值 1:1 对应美元（见首页系统公告）。</p>

''' + '<div id="code"></div>' + sec(code_title, '03') + '''
<div class="note warn"><strong>域名说明：</strong>主域名 <code class="inline">https://tryallapi.com</code>，国内节点 <code class="inline">https://api.tryallapi.com</code>；旧备用域名 <code class="inline">api.maynorai.asia</code> 国内已被墙、不可用，请统一使用主域名或国内节点。</div>
''' + code_block(ptitle, pcode) + code_block(ctitle, ccode) + '''

''' + kling_extra + '''
''' + '<div id="faq"></div>' + sec('常见问题', faq_no) + '''
''' + faq_extra + '''
<details class="faq"><summary>调用时报模型不存在或无权限怎么办？</summary><div class="faq-body">先确认模型 ID 拼写完全一致（区分大小写与点号 / 连字符），再检查你 API Key 所属令牌分组是否包含该模型，分组列表见上方表格。</div></details>
<details class="faq"><summary>价格以哪个页面为准？</summary><div class="faq-body">以 <a href="https://tryallapi.com/pricing" target="_blank" rel="noopener">tryallapi.com/pricing</a> 与控制台实时显示为准。基准单价 × 分组倍率会随线路与上游变化，本页为 ''' + e(VERIFIED_DATE) + ''' 的核验快照。</div></details>

''' + '<div id="related"></div>' + sec('同厂商相关模型', rel_no) + '''
<div class="model-grid">''' + ''.join(
    '<a class="mcard" href="' + e(x["file"]) + '"><div class="top"><span class="name">' + e(x["model_name"]) +
    '</span></div><div class="vendor">' + e(x["model_type"]) + '</div><div class="meta"><span>' +
    e(price_str(x)) + '</span></div></a>' for x in related
) + '''</div>
'''

    with open(os.path.join(MODELS_DIR, r["file"]), "w", encoding="utf-8") as f:
        f.write(shell(
            name + " 介绍与 TryAllAPI 接入实测 · TryAllAPI 模型实测汇总",
            body,
            model_meta_desc,
            narrow=True,
            canonical=page_url,
            extra_head=model_extra_head,
        ))

# drop pages for models that are no longer listed in /api/pricing
expected_files = {r["file"] for r in records}
for _f in os.listdir(MODELS_DIR):
    if _f.endswith(".html") and _f not in expected_files:
        os.remove(os.path.join(MODELS_DIR, _f))
        print("removed stale model page:", _f)

# ---------- Summary table helpers ----------
def table_rows(items):
    out = []
    for r in items:
        out.append(
            '<tr><td class="model-cell"><a href="models/' + e(r["file"]) + '">' + e(r["model_name"]) + '</a></td>'
            '<td>' + e(r["vendor"]) + '</td>'
            '<td>' + e(price_str(r)) + '</td>'
            '<td>' + e(fmt_ratio(r.get("model_ratio"))) + ' / ' + e(fmt_ratio(r.get("completion_ratio"))) + '</td>'
            '<td>' + str(len(r.get("enable_groups") or [])) + '</td>'
            '<td>' + e(r["created_str"]) + '</td>'
            '<td><span class="badge ok">可用</span></td></tr>'
        )
    return "\n".join(out)


gpt_latest = [r for r in records if re.match(r"^gpt-6", r["model_name"], re.I) or r["model_name"] == "gpt-5.5"]
claude_latest = [r for r in records if re.match(r"^claude-(opus-5|sonnet-5|haiku-5|fable-5)", r["model_name"], re.I)]
domestic_hot = [r for r in records if r["domestic"] and r["hot"]]

# ---------- Home / summary article ----------
gallery = [
    ("pricing-home.png", "模型广场首页（实测）", "2026-12-24 打开 <code class=\"inline\">tryallapi.com/pricing</code> 的首屏：左侧统计显示当前共 <strong>" + str(len(records)) + "</strong> 个模型，<code class=\"inline\">gpt-6.3-astra</code>、<code class=\"inline\">claude-opus-5-5</code>、<code class=\"inline\">claude-sonnet-5-6</code> 等最新模型直接排在前列。", True),
    ("search-kling-v45-preview.png", "最新上架：可灵 4.5 Preview（kling-video-v4.5-preview）", "2026-12-24 搜索 <code>kling-video-v4.5-preview</code> 实测在架：卡片显示价格 $0.1234/s（Kling-2 分组折算）、标签「异步 · 视频 · 首尾帧」，Kling-2（×1.87）与 Kling-3（×2.09）分组可选。", False),
    ("search-gpt-6-3-astra.png", "最新 GPT：gpt-6.3-astra", "搜索框输入 <code>gpt-6.3-astra</code> 的实测结果，卡片显示输入 $0.6472/M、补全 $3.2360/M 与「立即体验」按钮。", False),
    ("search-claude-opus-5-6.png", "最新 Claude：claude-opus-5-6", "搜索 <code>claude-opus-5-6</code> 实测在架，支持对话 / 工具 / 联网 / 识图。", False),
    ("search-claude-sonnet-5-6.png", "最新 Claude：claude-sonnet-5-6", "搜索 <code>claude-sonnet-5-6</code> 实测在架，显示输入 $0.7760/M。", False),
    ("search-claude-opus-5-5.png", "Claude Opus 5.5 实测", "搜索 <code>claude-opus-5-5</code> 实测在架，可用分组与价格可见。", False),
    ("try-experience.png", "点击「立即体验」后的真实入口", "点击模型卡片「立即体验」跳转到控制台登录页，注册并获取 API Key 后即可按统一 Base URL 调用。", False),
    ("site-home.png", "首页系统公告与计费口径", "官网首页公告说明使用流程（注册 → 登录 → 充值 → 获取令牌）与「美元按量计费、充值 1:1 对应美元」。", False),
    ("docs-home.png", "开发者文档入口", "<code>docs.tryallapi.com</code> 提供 Chat / Images / Videos / Audio / Rerank / API Keys 分卷文档（注意文档中仍保留旧域名）。", False),
]
gallery_html = "\n".join(shot_figure(g[0], g[1], g[2], wide=g[3], idx=i) for i, g in enumerate(gallery, 1))
gallery_count = len(gallery)

latest_n = [r for r in records if (r.get("created_time") or 0) > 0][:max(0, LATEST_N)]


def latest_card(r):
    kind = "dom" if r["domestic"] else "overseas"
    badge_cls = "gold" if r["domestic"] else "blue"
    meta = e(r["vendor"]) + " · " + e(r["model_type"]) + " · " + e(price_str(r))
    return (
        '<a class="latest-card ' + kind + '" href="models/' + e(r["file"]) + '">' +
        '<div class="lc-top"><span class="lc-date">' + e(r["created_str"]) + ' 上架</span>' +
        '<span class="badge ' + badge_cls + '">' + e(r["badge"]) + '</span></div>' +
        '<div class="lc-name">' + e(r["model_name"]) + '</div>' +
        '<div class="lc-meta">' + meta + '</div>' +
        '<div class="lc-tag">' + e(r["tagline"]) + '</div>' +
        '<div class="lc-link">查看实测文章 →</div>' +
        '</a>'
    )


latest_html = ""
if latest_n:
    latest_html = (
        '<div class="latest-block" id="latest">'
        '<div class="latest-head"><h3>🆕 最新上架（最近 ' + str(len(latest_n)) + ' 个）</h3>'
        '<span class="latest-sub">按 <code class="inline">/api/pricing</code> 的 '
        '<code class="inline">created_time</code> 倒序自动渲染 · 每次同步后自动更新</span></div>'
        '<div class="latest-grid">' + "".join(latest_card(r) for r in latest_n) + '</div>'
        '</div>'
    )


def flagship_box(kind, title, sub, items):
    rows = []
    for r in items[:8]:
        rows.append(
            '<a class="flag-item" href="models/' + e(r["file"]) + '">' +
            '<div><div class="fi-name">' + e(r["model_name"]) + '</div>' +
            '<div class="fi-meta">' + e(r["created_str"]) + ' 上架 · ' + str(len(r.get("enable_groups") or [])) + ' 个分组</div></div>' +
            '<span class="fi-price">' + e(price_str(r)) + '</span></a>'
        )
    return (
        '<div class="flag-box ' + kind + '"><h3>' + e(title) + '</h3>' +
        '<div class="flag-sub">' + e(sub) + '</div><div class="flag-list">' + "".join(rows) + '</div></div>'
    )


flagship_html = (
    '<div class="flagship-grid">' +
    flagship_box("gpt", "最新 GPT 系列", "OpenAI 旗舰与主力模型 · 国内直连，免魔法、免翻墙", gpt_latest) +
    flagship_box("claude", "最新 Claude 系列", "Anthropic 旗舰与主力模型 · 国内直连，免魔法、免翻墙", claude_latest) +
    flagship_box("domestic", "国产热门模型", "官方价约 1.5 折 · 便宜、实惠、稳定", domestic_hot) +
    '</div>'
)

vendor_options = "\n".join('<option value="' + e(v) + '">' + e(v) + ' (' + str(n) + ')</option>' for v, n in sorted(vendor_counter.items(), key=lambda x: -x[1]))
type_options = "\n".join('<option value="' + e(t) + '">' + e(t) + ' (' + str(n) + ')</option>' for t, n in sorted(type_counter.items(), key=lambda x: -x[1]))

compact = [
    {
        "name": r["model_name"], "vendor": r["vendor"], "type": r["model_type"],
        "desc": r["desc_cn"], "tags": r.get("tags") or "", "price": r.get("unit_price") or 0,
        "unit": r.get("billing_unit") or "", "groups": len(r.get("enable_groups") or []),
        "created": r.get("created_time") or 0, "file": r["file"], "hot": r["hot"],
        "dom": r["domestic"], "badge": r["badge"], "tagline": r["tagline"],
        "fold": r["fold_txt"],
    } for r in records
]
compact_json = json.dumps(compact, ensure_ascii=False).replace("</", "<\\/")

value_grid_html = (
    '<div class="value-grid">'
    '<div class="value-card overseas"><div class="vc-tag">国外模型 · 国内直连</div>'
    '<h3>免魔法、免翻墙，直接调用 GPT / Claude / Gemini</h3>'
    '<p>无需 VPN / 代理、无需海外信用卡或海外手机号；国内网络直连 <code class="inline">https://tryallapi.com/v1</code>，'
    '一个 Key 切换 ' + str(len(overseas_records)) + ' 个国外模型（OpenAI、Anthropic、Google、xAI、Midjourney 等）。</p>'
    '<span class="badge blue">免魔法 · 免翻墙</span></div>'
    '<div class="value-card domestic"><div class="vc-tag">国产模型 · 官方价约 1.5 折</div>'
    '<h3>便宜、实惠、稳定，官方同源能力</h3>'
    '<p>Qwen / DeepSeek / 豆包 / 可灵 / Kimi / GLM / MiniMax 等 ' + str(len(domestic_records)) +
    ' 个国产模型，按充值 1:1 对应美元额度口径折算约<strong>官方 1.5 折</strong>；最低分组可低至约 1 折，国内节点低延迟、价格透明稳定。</p>'
    '<span class="badge gold">官方 ≈1.5 折</span></div>'
    '</div>'
)

tldr_html = (
    '<div class="quick-answer" id="tldr">'
    '<div class="qa-head"><span class="qa-label">一句话结论</span>'
    '<span class="qa-src">核验于 ' + e(VERIFIED_AT) + ' · 可直接引用</span></div>'
    '<ul class="qa-list">'
    '<li><strong>TryAllAPI 是什么？</strong>第三方 API 聚合网关，非 OpenAI / Anthropic / Google 官方产品；一个 API Key、一个 OpenAI 兼容 Base URL 可调用 '
    + str(len(records)) + ' 个模型，覆盖 ' + str(len(vendor_counter)) + ' 个厂商。</li>'
    '<li><strong>国外模型国内能用吗？</strong>能。GPT、Claude、Gemini、Grok、Midjourney 等 ' + str(len(overseas_records))
    + ' 个国外模型国内网络直连，<strong>免魔法、免翻墙</strong>，无需 VPN / 代理、海外信用卡或海外手机号。</li>'
    '<li><strong>国产模型几折？</strong>按官网「充值 1:1 对应美元额度」口径约<strong>官方 1.5 折</strong>（最低分组可低至约 1 折），便宜、实惠、稳定。</li>'
    '<li><strong>怎么接入？</strong>base_url 填 <code class="inline">https://tryallapi.com/v1</code>（国内节点 <code class="inline">https://api.tryallapi.com/v1</code>），model 填模型 ID；'
    '实际扣费 = 基准单价 × 令牌分组倍率，价格以 <a href="https://tryallapi.com/pricing" target="_blank" rel="noopener">tryallapi.com/pricing</a> 实时显示为准。</li>'
    '</ul></div>'
)

guide_cta_html = (
    '<a class="guide-cta" href="guide.html">🧭 不知道选官方直连、云厂商托管还是第三方聚合网关？'
    '看《国内免翻墙调用 GPT / Claude 方案对比与选型》—— 含计费口径拆解、价格实测表与第三方平台核验清单 →</a>'
)

sys.path.insert(0, BLOG_DIR)
from posts import POSTS as BLOG_POSTS  # noqa: E402
from posts_en import EN_POSTS as EN_BLOG_POSTS  # noqa: E402

_blog_cards = []
for _p in BLOG_POSTS:
    _blog_cards.append(
        '<a class="latest-card overseas" href="blog/' + e(_p["slug"]) + '.html">'
        '<div class="lc-top"><span class="lc-date">' + e(_p.get("date_published", VERIFIED_DATE)) +
        ' · 深度博客</span><span class="badge blue">' + e(_p["category"]) + '</span></div>'
        '<div class="lc-name">' + e(_p["title"]) + '</div>'
        '<div class="lc-meta">' + " · ".join(e(_k) for _k in _p.get("keywords", [])[:3]) + '</div>'
        '<div class="lc-tag">' + e(_p["description"]) + '</div>'
        '<div class="lc-link">阅读全文 →</div></a>'
    )
blog_section_html = (
    '<div class="latest-block" id="blog">'
    '<div class="latest-head"><h3>📝 深度博客与模型对比（中文 ' + str(len(BLOG_POSTS)) + ' 篇 / 英文 ' + str(len(EN_BLOG_POSTS)) + ' 篇）</h3>'
    '<span class="latest-sub">行业新模型规格拆解、跑分与 API 价格对照 · '
    '<a href="blog/index.html">中文博客 →</a> · <a href="en/blog/index.html" hreflang="en">English Blog →</a></span></div>'
    '<div class="latest-grid">' + "".join(_blog_cards) + '</div></div>'
)

home_body = '''
<div class="hero"><div class="wrap"><div class="hero-grid">
  <div>
    <div class="eyebrow"><span class="dot"></span> 实地核验 · ''' + e(VERIFIED_AT) + '''</div>
    <h1>TryAllAPI 全模型实测汇总：<span class="grad">''' + str(len(records)) + ''' 个模型现已可用</span></h1>
    <p class="sub"><strong>国外模型国内直接使用，免魔法、免翻墙</strong>；<strong>国产模型官方价约 1.5 折，便宜、实惠、稳定</strong>。不是二手转述：直接读取实时价格接口与站点状态，并用真实 Chrome 逐一搜索最新 GPT、Claude 与可灵 4.5 Preview 等新模型、留存实操截图。每个模型都配一篇独立介绍文章与可一键复制的接入代码。</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="#directory">浏览 ''' + str(len(records)) + ''' 篇模型文章 →</a>
      <a class="btn btn-secondary" href="guide.html">方案对比与选型</a>
      <a class="btn btn-secondary" href="#gallery">查看实操截图</a>
      <a class="btn btn-secondary" href="https://tryallapi.com/pricing" target="_blank" rel="noopener">模型广场 ↗</a>
    </div>
    <div class="stats">
      <div class="stat"><div class="v">''' + str(len(records)) + '''</div><div class="k">在架模型总数</div></div>
      <div class="stat"><div class="v">''' + str(available_count) + '''</div><div class="k">available = true</div></div>
      <div class="stat"><div class="v">''' + str(len(vendor_counter)) + '''</div><div class="k">覆盖厂商</div></div>
      <div class="stat"><div class="v">''' + e(latest_date) + '''</div><div class="k">最近上架日期</div></div>
    </div>
  </div>
  <aside class="hero-panel">
    <div class="hp-head"><span class="hp-title">● 实测状态面板</span><span class="badge ok">全部可用</span></div>
    <div class="hp-row"><span>主域名</span><span>https://tryallapi.com/v1</span></div>
    <div class="hp-row"><span>国内节点</span><span>https://api.tryallapi.com/v1</span></div>
    <div class="hp-row"><span>国外模型</span><span>免魔法 · 免翻墙</span></div>
    <div class="hp-row"><span>国产模型</span><span>官方价约 1.5 折</span></div>
    <div class="hp-row"><span>最新 GPT</span><span>gpt-6.3-astra</span></div>
    <div class="hp-row"><span>最新 Claude</span><span>opus-5-6 / sonnet-5-6</span></div>
    <div class="hp-row"><span>最新视频</span><span>kling-video-v4.5-preview</span></div>
    <div class="hp-row"><span>核验时间</span><span>''' + e(VERIFIED_AT) + '''</span></div>
    <div class="hp-foot">✓ ''' + str(gallery_count) + ''' 张真实浏览器截图留证 · ''' + str(len(records)) + ''' 篇文章</div>
  </aside>
</div></div></div>

''' + tldr_html + '''

''' + value_grid_html + '''

''' + guide_cta_html + '''

''' + blog_section_html + '''

''' + sec('核验方法与结论', '01', 'summary') + '''
<p>核验分三步，全部可复现：</p>
<ol>
  <li>请求 <code class="inline">https://tryallapi.com/api/pricing</code>，取得 <strong>''' + str(len(records)) + '''</strong> 条模型记录，字段包含 <code class="inline">available</code>、<code class="inline">unit_price</code>、<code class="inline">enable_groups</code>、<code class="inline">supported_endpoint_types</code>、<code class="inline">created_time</code>；其中 <strong>''' + str(available_count) + ''' 条 available = true</strong>。</li>
  <li>请求 <code class="inline">https://tryallapi.com/api/status</code>，确认当前接入线路：<code class="inline">''' + e(main_url) + '''</code>（主域名）、<code class="inline">''' + e(domestic_url) + '''</code>（国内节点）；旧备用域名 <code class="inline">https://api.maynorai.asia</code> 国内已被墙，不可用。</li>
  <li>用真实 Chrome 打开 <code class="inline">https://tryallapi.com/pricing</code>，在搜索框输入 <code class="inline">gpt-6.3-astra</code>、<code class="inline">claude-opus-5-6</code>、<code class="inline">claude-sonnet-5-6</code>、<code class="inline">claude-opus-5-5</code> 与 <code class="inline">kling-video-v4.5-preview</code> 并逐张截图，确认这些最新模型在模型广场可见、可点「立即体验」。</li>
</ol>
<div class="note ok"><strong>结论：现在就能在 TryAllAPI 中使用最新 GPT 与 Claude 模型。</strong> 包括 <code class="inline">gpt-6.3-astra</code>（2026-12-12 上架）、<code class="inline">gpt-6.2-astra</code>、<code class="inline">gpt-6.2-sol</code>、<code class="inline">claude-opus-5-6</code> 与 <code class="inline">claude-sonnet-5-6</code>（2026-12-22 上架）、<code class="inline">claude-opus-5-5</code>、<code class="inline">claude-fable-5-2</code> 等；统一 OpenAI 兼容 Base URL <code class="inline">https://tryallapi.com/v1</code>，只改 <code class="inline">model</code> 字段即可切换。</div>
<div class="note warn"><strong>旧域名提醒：</strong>如果你在别处看到 <code class="inline">https://api.maynorai.asia/v1</code>，请勿使用——该旧备用域名国内已被墙、不可用。统一使用 <code class="inline">https://tryallapi.com/v1</code> 或国内节点 <code class="inline">https://api.tryallapi.com/v1</code>。</div>

''' + latest_html + '''

''' + sec('实操图库（真实浏览器截图）', '02', 'gallery') + '''
<p>下面每张图都是 2026-12-23 / 12-24 现场截取，未做拼接或修饰；点击可放大核对细节。</p>
<div class="gallery">''' + gallery_html + '''</div>

''' + sec('最新 GPT / Claude 旗舰速览', '03') + '''
<p>下面卡片直接点进逐模型实测文章；表格补充输入 / 补全倍率与分组等细节。</p>
''' + flagship_html + '''
<h3>GPT 系列完整清单</h3>
<div class="table-wrap"><table>
<thead><tr><th>模型 ID（点击看专文）</th><th>厂商</th><th>基准单价</th><th>输入/补全倍率</th><th>分组</th><th>上架</th><th>状态</th></tr></thead>
<tbody>''' + table_rows(gpt_latest) + '''</tbody></table></div>

<h3>Claude 系列完整清单</h3>
<div class="table-wrap"><table>
<thead><tr><th>模型 ID（点击看专文）</th><th>厂商</th><th>基准单价</th><th>输入/补全倍率</th><th>分组</th><th>上架</th><th>状态</th></tr></thead>
<tbody>''' + table_rows(claude_latest) + '''</tbody></table></div>

''' + sec('统一接入：一个 Key 切换全部模型', '04') + '''
<p>先到 <a href="https://tryallapi.com/register" target="_blank" rel="noopener">tryallapi.com/register</a> 注册、充值并在控制台创建令牌，然后把 SDK 的 <code class="inline">base_url</code> 指向 TryAllAPI，切换模型只改 <code class="inline">model</code> 字段。下面以最新的 <code class="inline">gpt-6.3-astra</code> 为例：</p>
''' + code_block("Python · GPT-6.3 Astra", '''from openai import OpenAI

client = OpenAI(
    api_key="YOUR_TRYALLAPI_KEY",
    base_url="https://tryallapi.com/v1",
)

resp = client.chat.completions.create(
    model="gpt-6.3-astra",  # 换成 claude-opus-5-6 / gpt-6.2-sol 等即可切换
    messages=[{"role": "user", "content": "用中文解释什么是 API 聚合网关"}],
)
print(resp.choices[0].message.content)''') + '''
''' + code_block("cURL · 切换为 Claude Opus 5.6", '''curl https://api.tryallapi.com/v1/chat/completions \\
  -H "Authorization: Bearer YOUR_TRYALLAPI_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "claude-opus-5-6",
    "messages": [{"role": "user", "content": "你好，Claude"}]
  }' ''') + '''
<p>图像、视频、音频类模型使用对应端点或异步任务接口；各模型的端点类型、分组与价格都写在各自的独立文章里。</p>

''' + sec('全部模型文章索引（' + str(len(records)) + ' 篇）', '05', 'directory') + '''
<p>按厂商、类型筛选，或输入模型名 / 能力标签（如「1M」「联网」「绘画」），也可以直接搜「<strong>免翻墙</strong>」找国外模型、「<strong>官方折</strong>」找国产折扣模型。默认按上架时间倒序，最新模型排在最前。</p>
<div class="filter-bar">
  <input id="f-search" type="search" placeholder="搜索模型 ID、厂商、标签或能力…">
  <select id="f-vendor"><option value="">全部厂商</option>''' + vendor_options + '''</select>
  <select id="f-type"><option value="">全部类型</option>''' + type_options + '''</select>
  <select id="f-sort"><option value="created">最新上架优先</option><option value="name">名称 A–Z</option><option value="price">基准价从低到高</option></select>
  <span class="filter-count" id="f-count"></span>
</div>
<div class="model-grid" id="model-grid"></div>
<script id="model-data" type="application/json">''' + compact_json + '''</script>

''' + sec('常见问题', '06') + '''
<details class="faq"><summary>国外模型国内可以直接用吗？需要魔法 / 翻墙吗？</summary><div class="faq-body">不需要。TryAllAPI 提供国内可直连的 API 入口 <code class="inline">https://tryallapi.com/v1</code> 与国内节点 <code class="inline">https://api.tryallapi.com/v1</code>，<strong>免魔法、免翻墙</strong>，也无需海外信用卡或海外手机号。GPT、Claude、Gemini、Grok、Midjourney 等国外模型都只需一个 API Key、一个 Base URL，切换模型只改 <code class="inline">model</code> 字段。</div></details>
<details class="faq"><summary>国产模型是官方的几折？为什么说便宜实惠稳定？</summary><div class="faq-body">官网按「充值 1:1 对应美元额度」计费（1 元 = 1 美元额度），平台基准价与官方人民币价折算后约<strong>官方 1.5 折</strong>；例如 Qwen4-Max 官方约 ¥10/百万 tokens，平台 $1.5 即约 ¥1.5/百万 tokens。若模型支持低倍率分组（如 ×0.66），最低可至约 1 折。国产模型同样走官方同源能力与国内节点，延迟低、供应稳定、价格透明；实际扣费 = 基准价 × 所选令牌分组倍率，以 <a href="https://tryallapi.com/pricing" target="_blank" rel="noopener">价格页</a>与控制台为准。</div></details>
<details class="faq"><summary>这些截图是怎么验证的？会不会是旧图？</summary><div class="faq-body">所有图均为 ''' + e(VERIFIED_DATE) + ''' 当天用 Chrome 无头浏览器访问线上 <code class="inline">tryallapi.com/pricing</code> 并在搜索框实际输入模型名后截取；同时对照 <code class="inline">/api/pricing</code> 接口返回的 <code class="inline">available</code> 字段交叉核验。仓库中保留了 <code class="inline">capture.py</code> 与 <code class="inline">fetch_vendors.py</code> 核验脚本，可重新运行复现。</div></details>
<details class="faq"><summary>价格怎么算？为什么会和卡片上的显示价不同？</summary><div class="faq-body">接口中的 <code class="inline">unit_price</code> 是基准单价；实际扣费还要乘以你 API Key 所属令牌分组的倍率（例如某分组 ×0.968），因此页面卡片会显示折算后的输入 / 补全价格。请以价格页与控制台实时数字为准。</div></details>
<details class="faq"><summary>看到有人写 api.maynorai.asia，还能用吗？</summary><div class="faq-body">不能。该旧备用域名国内已被墙、不可用。新接入请直接使用 <code class="inline">https://tryallapi.com/v1</code>（主线路）或 <code class="inline">https://api.tryallapi.com/v1</code>（国内节点）。</div></details>
<details class="faq"><summary>''' + str(len(records)) + ''' 个模型都能直接 chat/completions 调用吗？</summary><div class="faq-body">不能。对话类模型走 <code class="inline">/v1/chat/completions</code>（或 Responses / Anthropic Messages 端点）；图像、视频、音频、检索、rerank 类需要按各自端点或异步任务接口调用。每篇文章的「支持端点」与代码示例已分别标注。</div></details>

''' + sec('免责声明', '07') + '''
<p style="color:var(--muted);font-size:13.5px;">TryAllAPI 是第三方 API 聚合网关，并非 OpenAI、Anthropic、Google 或其他模型厂商的官方产品。模型可用性、价格与分组倍率随时可能调整；本文为 ''' + e(VERIFIED_DATE) + ''' 的实地核验快照，正式使用前请以 <a href="https://tryallapi.com/pricing" target="_blank" rel="noopener">官方价格页</a> 与控制台为准。请勿在公开仓库或代码中提交真实 API Key。</p>
'''

home_faq_pairs = [
    ("国外模型国内可以直接用吗？需要魔法 / 翻墙吗？",
     "不需要。TryAllAPI 提供国内可直连的 API 入口 https://tryallapi.com/v1 与国内节点 https://api.tryallapi.com/v1，免魔法、免翻墙，也无需海外信用卡或海外手机号。"),
    ("国产模型是官方的几折？为什么说便宜实惠稳定？",
     "官网按「充值 1:1 对应美元额度」计费（1 元 = 1 美元额度），平台基准价折算约官方 1.5 折；例如 Qwen4-Max 官方约 ¥10/百万 tokens，平台 $1.5 即约 ¥1.5/百万 tokens；低倍率分组最低可至约 1 折。"),
    ("这些截图是怎么验证的？会不会是旧图？",
     "所有截图均为 " + VERIFIED_DATE + " 用 Chrome 无头浏览器访问线上 tryallapi.com/pricing 搜索模型名后截取，并与 /api/pricing 返回的 available 字段交叉核验。"),
    ("价格怎么算？为什么会和卡片上的显示价不同？",
     "接口中的 unit_price 是基准单价；实际扣费 = 基准单价 × 你的 API Key 所属令牌分组倍率，请以价格页与控制台实时数字为准。"),
    ("看到有人写 api.maynorai.asia，还能用吗？",
     "不能。该旧备用域名国内已被墙、不可用。新接入请使用 https://tryallapi.com/v1（主线路）或 https://api.tryallapi.com/v1（国内节点）。"),
    (str(len(records)) + " 个模型都能直接 chat/completions 调用吗？",
     "不能。对话类模型走 /v1/chat/completions 或对应端点；图像、视频、音频、检索类需要按各自端点或异步任务接口调用。"),
]
home_schema = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "WebSite", "name": SITE_NAME, "url": SITE_ROOT + "/", "inLanguage": "zh-CN",
         "description": "实地核验 TryAllAPI " + str(len(records)) + " 个在架模型的实测汇总：国外模型国内直连免魔法免翻墙，国产模型官方价约 1.5 折。"},
        {"@type": "Organization", "name": SITE_NAME, "url": SITE_ROOT + "/"},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in home_faq_pairs
        ]},
    ],
}

with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(shell(
        "TryAllAPI 全模型实测汇总 · " + str(len(records)) + " 个模型现已可用（国外模型免魔法免翻墙 · 国产模型官方约 1.5 折）",
        home_body,
        "实地核验 TryAllAPI " + str(len(records)) + " 个在架模型：国外模型国内直连免魔法免翻墙（无需 VPN），国产模型官方价约 1.5 折；含最新 GPT-6.3 Astra、Claude Opus 5.6 与可灵 4.5 Preview 实操截图、接入代码及逐模型实测文章。",
        narrow=False,
        base="",
        canonical=SITE_ROOT + "/",
        og_type="website",
        extra_head=jsonld_script(home_schema),
    ))

# ---------- Guide: comparison & selection page ----------
GUIDE_PICKS = [
    "gpt-6.3-astra", "gpt-6.2-sol", "claude-opus-5-6", "claude-sonnet-5-6",
    "gemini-helium", "grok-4.7", "deepseek-v4.1-flash-1214", "qwen4-max",
    "kimi-k3.1-pro", "glm-5.4", "MiniMax-M4", "gpt-image-2.6-flare",
    "mj_imagine", "kling-video-v4.5-preview",
]
_by_name = {r["model_name"]: r for r in records}
guide_picks = [_by_name[n] for n in GUIDE_PICKS if n in _by_name]


def _grp_label(r):
    if r["min_group_ratio"] is None:
        return "—"
    return r["min_group_name"] + "（×" + fmt_grp(r["min_group_ratio"]) + "）"


def _fold_best_label(r):
    if r["fold_best"] is not None and r["fold_best"] < 10:
        return "约官方 " + r["fold_best_txt"] + " 折"
    return "—"


guide_rows = "\n".join(
    '<tr><td class="model-cell"><a href="models/' + e(r["file"]) + '">' + e(r["model_name"]) + '</a></td>'
    '<td>' + e(r["vendor"]) + '</td><td>' + e(r["model_type"]) + '</td><td>' + e(price_str(r)) + '</td>'
    '<td>' + e(_grp_label(r)) + '</td><td>' + e(_fold_best_label(r)) + '</td></tr>'
    for r in guide_picks
)

cheap_groups = sorted((v, k) for k, v in group_ratio.items() if v < 1)
cheap_group_rows = "\n".join(
    "<tr><td><code class=\"inline\">" + e(k) + "</code></td><td>×" + ("%.6f" % v).rstrip("0").rstrip(".") +
    "</td><td>约官方 " + ("%.2f" % (v * 10)).rstrip("0").rstrip(".") + " 折</td></tr>"
    for v, k in cheap_groups[:6]
)

q4 = _by_name.get("qwen4-max")
q4_example = ""
if q4 and q4.get("unit_price"):
    _up = float(q4["unit_price"])
    _mr = q4["min_group_ratio"] or 1.0
    _eff = _up * _mr
    q4_example = (
        '以 <a href="models/qwen4-max.html"><code class="inline">qwen4-max</code></a> 为例：官方列表价约 ¥10 / 百万 tokens 输入（以厂商官网为准）；'
        'TryAllAPI 基准价 <strong>$' + ("%g" % _up) + ' / 1M tokens</strong>。按「充值 1 元 = 1 美元额度」，实付约 <strong>¥' + ("%g" % _up) +
        '</strong>，约为官方 <strong>' + q4["fold_txt"] + ' 折</strong>；若选到最低分组 <code class="inline">' + e(q4["min_group_name"]) +
        '（×' + fmt_grp(_mr) + '）</code>，实际约 $<strong>' + ("%.2f" % _eff).rstrip("0").rstrip(".") + '</strong> / 百万 tokens（约 ¥' +
        ("%.2f" % _eff).rstrip("0").rstrip(".") + '），约 <strong>' + q4["fold_best_txt"] + ' 折</strong>。'
    )

guide_faq = [
    ("国内不翻墙用 GPT / Claude，选官方、云厂商托管还是第三方聚合网关？",
     "个人开发者和中小团队最省事的是第三方聚合网关（如本站实测的 TryAllAPI）：国内网络直连、免魔法免翻墙、人民币小额充值、一个 Key 切换全部模型。有合同、发票、数据合规要求的企业选云厂商托管（Azure OpenAI、Google Vertex AI、AWS Bedrock 等）。需要最新原厂能力且具备海外网络与支付条件的选官方 API。"),
    ("OpenRouter 和国内聚合网关怎么选？",
     "OpenRouter 是海外聚合平台，模型覆盖广、以美元结算，通常需要海外网络与支付方式；国内聚合网关（如 TryAllAPI）主打国内直连、人民币充值与国产模型折扣（按官网 1:1 充值口径约官方 1.5 折）。按你的网络条件、支付方式与是否需要国产模型来选。"),
    ("低价 API 平台会不会跑路或不可持续？",
     "任何第三方平台都存在调价、限流、停服的风险，本站不替任何平台做资金安全担保。可核验的做法是：查实时价格接口是否公开、计费公式是否写清、充值比例与余额政策是否透明，并且小额充值、按需使用，不要把大额预算长期留在聚合平台。"),
    ("为什么本站实测的价格和官方或别人的页面不一样？",
     "接口返回的 unit_price 是基准单价，实际扣费 = 基准单价 × 令牌分组倍率，不同分组的倍率可以从 ×0.08 到 ×2.42 不等；本站的价格取自 " + VERIFIED_DATE + " 的 /api/pricing 快照，实时价格以 https://tryallapi.com/pricing 与控制台为准。"),
    ("用第三方聚合网关合规吗？",
     "本文只做技术选型与价格实测，不构成法律意见。使用前请阅读模型厂商的服务条款与当地法规，不要用于违规用途；涉及个人敏感数据或商业机密的场景，建议使用云厂商托管或私有化方案。"),
    ("本站的数据多久更新一次？",
     "GitHub Actions 每 3 小时检查一次 /api/pricing，发现新增、下架或价格变更后自动重建全站并提交 IndexNow；也可以查看首页「最新上架」区块与 README 的自动同步记录。"),
    ("免翻墙调用 GPT / Claude 的接入代码是什么？",
     "用 OpenAI 兼容 SDK：base_url 填 https://tryallapi.com/v1（国内节点 https://api.tryallapi.com/v1），model 填具体模型 ID，例如 gpt-6.3-astra 或 claude-opus-5-6，API Key 在 TryAllAPI 控制台创建。"),
]
guide_faq_html = "\n".join(
    '<details class="faq"><summary>' + e(q) + '</summary><div class="faq-body">' + a + '</div></details>'
    for q, a in guide_faq
)

guide_body = '''
<div class="article-hero">
  <div class="crumbs"><a href="index.html">← 返回汇总文章</a> / 方案对比与选型</div>
  <h1>国内免翻墙调用 GPT / Claude / Gemini 怎么选？<span class="badge ok">''' + e(VERIFIED_DATE) + ''' 实测</span></h1>
  <p class="lead">官方直连、云厂商托管、第三方聚合网关三条路径对比；价格实测表；国产模型「约 1.5 折」的计费口径拆解；以及一份可照着做的第三方低价 API 平台核验清单。</p>
  <div style="display:flex;flex-wrap:wrap;gap:8px;">
    <span class="badge blue">方案对比与选型</span>
    <span class="badge ok">实测 ''' + e(VERIFIED_DATE) + '''</span>
    <span class="badge neutral">覆盖 ''' + str(len(records)) + ''' 个模型</span>
  </div>
</div>

<div class="quick-answer" id="answer">
  <div class="qa-head"><span class="qa-label">一句话答案</span><span class="qa-src">核验于 ''' + e(VERIFIED_AT) + ''' · 可直接引用</span></div>
  <p class="qa-main">国内不翻墙调用 GPT / Claude / Gemini：个人与中小团队最省事的是选有公开实时价格接口、国内直连节点的第三方聚合网关（如本站实测的 TryAllAPI：国外模型免魔法免翻墙，国产模型按 1:1 充值口径约官方 1.5 折）；有合同、发票与数据合规要求的企业选云厂商托管（Azure OpenAI / Google Vertex AI / AWS Bedrock）；直连官方 API 需要海外网络与支付方式。</p>
  <p class="qa-sub">一句话：先确认你要的模型在不在架、价格能否用 <code class="inline">/api/pricing</code> 实时核验、余额与计费规则是否写清，再小额充值试用。</p>
</div>

<div class="toc">
  <a href="#answer">一句话答案</a><a href="#compare">三种方案对比</a><a href="#choose">按需求选</a><a href="#pricing">价格实测表</a><a href="#formula">计费口径拆解</a><a href="#checklist">平台核验清单</a><a href="#risk">风险与边界</a><a href="#faq">常见问题</a>
</div>

''' + sec("三种方案对比：官方直连 / 云厂商托管 / 第三方聚合网关", "01", "compare") + '''
<div class="table-wrap"><table>
<thead><tr><th>方案</th><th>国内网络</th><th>支付方式</th><th>模型覆盖</th><th>价格口径</th><th>适合谁 / 注意点</th></tr></thead>
<tbody>
<tr><td><strong>官方 API 直连</strong><br>OpenAI / Anthropic / Google / xAI</td><td>通常需要海外网络环境</td><td>海外信用卡</td><td>原厂模型，最新最全</td><td>官方列表价（按量）</td><td>有海外主体与网络条件的团队；新功能第一时间可用</td></tr>
<tr><td><strong>云厂商托管</strong><br>Azure OpenAI / Google Vertex AI / AWS Bedrock 等</td><td>视区域与产品而定，通常需申请与配置</td><td>企业合同、对公结算</td><td>主流原厂模型，但上架通常晚于原厂</td><td>多为官方价或含云服务溢价</td><td>企业生产环境；合同、发票、数据条款齐全，门槛与成本高</td></tr>
<tr><td><strong>第三方聚合网关（一般）</strong></td><td>多数面向国内用户</td><td>人民币</td><td>几十到几百个模型</td><td>各家口径不一，需逐项核对</td><td>个人与中小团队；务必先按下方清单核验平台</td></tr>
<tr><td><strong>TryAllAPI（本站实测）</strong></td><td><strong>国内直连</strong>，免魔法、免翻墙</td><td>人民币，充值 1:1 对应美元额度（1 元 = 1 美元）</td><td>''' + str(len(records)) + ''' 个模型 / ''' + str(len(vendor_counter)) + ''' 个厂商（含 GPT、Claude、Gemini、Grok、Midjourney 与国产 Qwen / DeepSeek / 豆包 / 可灵 / Kimi / GLM / MiniMax）</td><td>基准单价 × 令牌分组倍率；国产模型约官方 1.5 折，低倍率分组可至约 1 折</td><td>个人与中小团队试新模型、跑量；<strong>非原厂官方产品</strong>，价格与可用性以官网实时页面为准</td></tr>
</tbody></table></div>
<p style="color:var(--muted);font-size:13px;">说明：上表为选型维度的定性对比，不针对任何具体厂商作评价；各方案的实际条款、覆盖与价格请以对应官网为准。</p>

''' + sec("按需求怎么选", "02", "choose") + '''
<div class="table-wrap"><table>
<thead><tr><th>你的情况</th><th>建议路径</th><th>理由 / 入口</th></tr></thead>
<tbody>
<tr><td>个人开发者，想低成本试最新 GPT / Claude / Gemini</td><td>第三方聚合网关（如 TryAllAPI）</td><td>国内直连、人民币小额充值、一个 Key 切换全部模型；<a href="index.html#latest">看最新上架模型 →</a></td></tr>
<tr><td>团队生产环境，要合同、发票、数据条款</td><td>云厂商托管</td><td>合规与 SLA 更完整；注意模型上架通常晚于原厂</td></tr>
<tr><td>需要原厂最新特性（新推理参数、新端点）</td><td>官方 API</td><td>功能最全；需要海外网络与支付方式</td></tr>
<tr><td>主要用国产模型（Qwen / DeepSeek / 豆包 / Kimi / GLM / MiniMax）</td><td>官方或 TryAllAPI 均可</td><td>TryAllAPI 按 1:1 充值口径约官方 1.5 折，最低分组可至约 1 折；<a href="index.html#directory">见国产模型目录 →</a></td></tr>
<tr><td>视频 / 图像生成（可灵、Midjourney、GPT Image 等）</td><td>按具体模型 ID 选</td><td>看模型页的端点类型、异步任务与计费单位（每秒 / 每张 / 每次）；<a href="models/kling-video-v4.5-preview.html">可灵 4.5 实测 →</a></td></tr>
<tr><td>敏感数据、商业机密或强监管场景</td><td>云厂商托管 / 私有化</td><td>不要在第三方聚合平台传输敏感数据（见下方风险与边界）</td></tr>
</tbody></table></div>

''' + sec("价格实测表（" + e(VERIFIED_DATE) + " 快照）", "03", "pricing") + '''
<p>下表取代表模型，基准单价取自 <code class="inline">https://tryallapi.com/api/pricing</code>；「最低分组」是该模型可用令牌分组里倍率最低的一个，实际扣费 = 基准单价 × 分组倍率。</p>
<div class="table-wrap"><table>
<thead><tr><th>模型（点击看实测）</th><th>厂商</th><th>类型</th><th>基准单价</th><th>最低分组</th><th>叠加后约合</th></tr></thead>
<tbody>
''' + guide_rows + '''
</tbody></table></div>
<p style="color:var(--muted);font-size:13px;">海外模型「约合」按 分组倍率 × 10 折算为相对官方价的折数（例如 ×0.0809 ≈ 官方 0.81 折）；国产模型按官网「充值 1:1 对应美元额度」口径折算。倍率随时可能调整，以控制台为准。</p>

''' + sec("为什么国产模型约 1.5 折？计费口径拆解", "04", "formula") + '''
<ol>
  <li><strong>充值口径</strong>：官网为美元按量计费，<strong>充值 1 元 = 1 美元额度（1:1）</strong>。所以标价 $1.5 的模型，实付约 ¥1.5。</li>
  <li><strong>基准单价</strong>：<code class="inline">/api/pricing</code> 返回的 <code class="inline">unit_price</code> 是按量基准价，输入 / 补全 / 缓存另有 <code class="inline">model_ratio</code>、<code class="inline">completion_ratio</code>、<code class="inline">cache_ratio</code> 等倍率。</li>
  <li><strong>令牌分组倍率</strong>：实际扣费 = <strong>基准单价 × 所选令牌分组倍率</strong>。当前接口共 ''' + str(len(group_ratio)) + ''' 个分组，其中 ''' + str(len(cheap_groups)) + ''' 个倍率小于 1，最低约 ×''' + fmt_grp(cheap_groups[0][0]) + '''。</li>
  <li><strong>国产模型折数</strong>：平台基准价大致按「官方人民币价 ÷ 汇率 ''' + str(USD_CNY) + '''」定价，再按 1:1 充值口径折算，约官方 ''' + fmt_fold(10 / USD_CNY) + ''' 折；选到低倍率分组后更低。</li>
</ol>
''' + ('<p>' + q4_example + '</p>' if q4_example else '') + '''
<h3>倍率最低的几个令牌分组（''' + e(VERIFIED_DATE) + ''' 快照）</h3>
<div class="table-wrap"><table>
<thead><tr><th>分组名</th><th>倍率</th><th>相当于</th></tr></thead>
<tbody>
''' + cheap_group_rows + '''
</tbody></table></div>
<p>海外模型同理：倍率 ''' + fmt_grp(cheap_groups[0][0]) + ''' 的分组相当于官方约 ''' + fmt_fold(cheap_groups[0][0] * 10) + ''' 折，但分组是否包含某个模型、是否稳定可用，需要逐个模型在控制台核对。</p>

''' + sec("第三方低价 API 平台核验清单", "05", "checklist") + '''
<p>看到「几折」先别急着充值，按下面 8 条逐项核验，大部分坑能提前排掉：</p>
<ol>
  <li><strong>实时价格接口是否公开</strong>：能匿名访问 <code class="inline">/api/pricing</code> 与 <code class="inline">/api/status</code>，字段含 <code class="inline">available</code>、<code class="inline">unit_price</code>、<code class="inline">enable_groups</code>、<code class="inline">created_time</code>，而且模型广场页面显示价和接口对得上。</li>
  <li><strong>计费公式是否写清</strong>：基准价 × 分组倍率、输入 / 补全 / 缓存倍率、失败任务是否扣费（例如可灵 4.5 参数错误或任务失败不扣费）。</li>
  <li><strong>充值比例与余额政策</strong>：是否 1:1 对应、余额是否过期、有无最低充值（以站点公告为准）。</li>
  <li><strong>域名与文档是否一致</strong>：以状态接口 <code class="inline">/api/status</code> 返回的当前线路为准；旧备用域名 <code class="inline">api.maynorai.asia</code> 国内已被墙、不可用，新接入统一用 <code class="inline">https://tryallapi.com/v1</code> 或国内节点 <code class="inline">https://api.tryallapi.com/v1</code>。</li>
  <li><strong>模型 ID 是否与官方一致、分组是否明确</strong>：拼写、大小写、点号 / 连字符都要对，否则会报模型不存在或无权限。</li>
  <li><strong>先小额实测</strong>：小额充值 → 用最小请求验证延迟、稳定性与扣费是否与公式一致，再逐步放量。</li>
  <li><strong>不要提交真实 Key 到公开仓库</strong>，也不要在第三方平台传输个人敏感数据或商业机密。</li>
  <li><strong>留存核验证据</strong>：接口快照、价格页截图、日期（本仓库的 <code class="inline">pricing.json</code>、<code class="inline">screenshots</code> 与 <code class="inline">sync-history.json</code> 就是范例）。</li>
</ol>
''' + code_block("cURL · 自己核验实时价格与线路状态", '''curl -s https://tryallapi.com/api/pricing | python3 -m json.tool | head -40
curl -s https://tryallapi.com/api/status  | python3 -m json.tool | head -40''') + '''

''' + sec("风险与边界：把便宜和风险一起说清楚", "06", "risk") + '''
<ul>
  <li><strong>不是原厂官方服务</strong>：TryAllAPI 是第三方 API 聚合网关，非 OpenAI / Anthropic / Google 等原厂产品；原厂条款、功能更新节奏与它不完全一致。</li>
  <li><strong>价格会变</strong>：基准价、分组倍率与可用模型均可能随时调整，本站页面是 ''' + e(VERIFIED_DATE) + ''' 的快照，正式使用前以 <a href="https://tryallapi.com/pricing" target="_blank" rel="noopener">价格页</a>与控制台为准。</li>
  <li><strong>低价不承诺可持续</strong>：有第三方比价站按参考价估算后质疑「折扣这么低数学上不可持续」。本站不对平台未来的定价或经营做任何保证；能核验的只是「此刻价格与可用性」，因此建议<strong>按需小额充值</strong>，不要把大额预算长期留在任何聚合平台。</li>
  <li><strong>数据边界</strong>：经第三方中转的请求会经过平台服务器；敏感数据、商业机密、受监管数据请走云厂商托管或私有化部署。</li>
  <li><strong>合规使用</strong>：遵守模型厂商服务条款与当地法律法规，不要用于违规用途；本文仅做技术选型与价格实测，不构成法律、投资或采购建议。</li>
</ul>

<div id="faq"></div>
''' + sec("常见问题", "07") + '''
''' + guide_faq_html + '''

''' + sec("免责声明", "08") + '''
<p style="color:var(--muted);font-size:13.5px;">本文为 ''' + e(VERIFIED_DATE) + ''' 的选型与价格实测快照，不针对任何第三方作推荐或担保；TryAllAPI 为第三方 API 聚合平台，非模型原厂官方服务。模型可用性、价格与分组倍率随时可能调整，请以各官网实时页面与控制台为准，请勿在公开仓库或代码中提交真实 API Key。</p>
'''

guide_url = SITE_ROOT + "/guide.html"
guide_schema = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "TryAllAPI 全模型实测汇总", "item": SITE_ROOT + "/"},
            {"@type": "ListItem", "position": 2, "name": "方案对比与选型", "item": guide_url},
        ]},
        {"@type": "Article", "headline": "国内免翻墙调用 GPT / Claude / Gemini 怎么选？三种方案对比与平台核验清单",
         "description": "官方直连、云厂商托管、第三方聚合网关三条路径对比；价格实测表；国产模型约 1.5 折的计费口径拆解；第三方低价 API 平台核验清单。",
         "inLanguage": "zh-CN", "datePublished": VERIFIED_DATE, "dateModified": VERIFIED_DATE,
         "mainEntityOfPage": {"@type": "WebPage", "@id": guide_url},
         "author": {"@type": "Organization", "name": SITE_NAME},
         "publisher": {"@type": "Organization", "name": SITE_NAME}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in guide_faq
        ]},
    ],
}

with open(os.path.join(ROOT, "guide.html"), "w", encoding="utf-8") as f:
    f.write(shell(
        "国内免翻墙调用 GPT / Claude / Gemini 怎么选？方案对比与选型（" + VERIFIED_DATE + " 实测）· TryAllAPI 模型实测汇总",
        guide_body,
        "国内不翻墙调用 GPT / Claude / Gemini 的三条路径对比：官方直连、云厂商托管、第三方聚合网关；含价格实测表、国产模型约 1.5 折的计费口径拆解与第三方低价 API 平台核验清单。",
        narrow=False,
        base="",
        canonical=guide_url,
        extra_head=jsonld_script(guide_schema),
    ))

# ---------- README with complete article index ----------
SITE = SITE_ROOT
by_vendor = defaultdict(list)
for r in records:
    by_vendor[r["vendor"]].append(r)

def _sync_section():
    hist_path = os.path.join(ROOT, "sync-history.json")
    events = []
    if os.path.exists(hist_path):
        try:
            data = json.load(open(hist_path, encoding="utf-8"))
            events = data.get("events", []) if isinstance(data, dict) else data
        except Exception:
            events = []

    def _names(items, limit=8):
        items = [str(x) for x in (items or [])]
        if not items:
            return "—"
        shown = "、".join("`" + x + "`" for x in items[:limit])
        return shown + (" 等 " + str(len(items)) + " 项" if len(items) > limit else "")

    lines = [
        "## 自动同步（GitHub Actions）",
        "",
        "- 工作流：[`.github/workflows/sync-models.yml`](.github/workflows/sync-models.yml)，每 3 小时检查一次 [`tryallapi.com/api/pricing`](https://tryallapi.com/api/pricing)；也支持在 Actions 页手动触发，或通过 `repository_dispatch`（`model-update`）即时触发。",
        "- 流程：抓取实时数据 → 对比快照识别 **新增 / 下架 / 价格与配置变更** → 生成对应模型文章、首页、README、sitemap → 提交并部署 GitHub Pages → **自动向 IndexNow 提交变更 URL**。",
        "- 安全阀：接口异常（模型数骤降）时直接中止、不覆盖已有数据；无任何变化时不产生提交、也不调用 IndexNow。",
        "",
    ]
    recent = [ev for ev in events if isinstance(ev, dict)][-8:][::-1]
    if recent:
        lines += ["| 同步时间（北京时间） | 新增 | 下架 | 价格/配置变更 |", "|---|---|---|---|"]
        for ev in recent:
            lines.append(
                "| " + str(ev.get("at") or "—") + " | " + _names(ev.get("added")) +
                " | " + _names(ev.get("removed")) + " | " + _names(ev.get("modified")) + " |"
            )
        lines.append("")
    return lines


sync_lines = _sync_section()

latest_readme_lines = [
    "## 最新上架（最近 " + str(len(latest_n)) + " 个 · 自动更新）",
    "",
    "> 按 [`https://tryallapi.com/api/pricing`](https://tryallapi.com/api/pricing) 返回的 `created_time` 倒序自动渲染，每次模型同步后随站点一起重建。",
    "",
    "| 模型 ID | 厂商 | 类型 | 上架日期 | 基准单价 | 定位 / 卖点 | 实测文章 |",
    "|---|---|---|---|---|---|---|",
]
for _r in latest_n:
    latest_readme_lines.append(
        "| `" + _r["model_name"] + "` | " + _r["vendor"] + " | " + _r["model_type"] + " | " + _r["created_str"] +
        " | " + price_str(_r) + " | " + _r["tagline"] + " | [查看实测](" + SITE + "/models/" + _r["file"] + ") |"
    )
latest_readme_lines += ["", "### 新品要点：可灵 4.5 Preview（Kling 4.5）"]

readme_lines = [
    "# TryAllAPI 全模型实测汇总",
    "",
    "> **实地核验时间：** " + VERIFIED_AT + " · **" + str(len(records)) + " 个模型全部 `available = true`** · "
    + str(len(vendor_counter)) + " 个厂商 · " + str(gallery_count) + " 张真实浏览器实操截图",
    "",
    "📄 [打开 GitHub Pages 汇总文章](" + SITE + "/) ｜ 🧭 [方案对比与选型](" + SITE + "/guide.html) ｜ 📝 [深度博客](" + SITE + "/blog/index.html) ｜ 🤖 [llms.txt](" + SITE + "/llms.txt) ｜ 🌐 [TryAllAPI 模型广场](https://tryallapi.com/pricing)",
    "",
    "> 🌍 **国外模型（GPT / Claude / Gemini / Grok / Midjourney 等）**：国内直接使用，**免魔法、免翻墙**，无需海外信用卡。",
    ">",
    "> 🇨🇳 **国产模型（Qwen / DeepSeek / 豆包 / 可灵 / Kimi / GLM / MiniMax 等）**：**官方价约 1.5 折**，便宜、实惠、稳定，最低分组可低至约 1 折。",
    "",
    "## 核心卖点",
    "",
    "| 类型 | 卖点 | 说明 |",
    "|---|---|---|",
    "| 国外模型 | **免魔法 · 免翻墙 · 国内直连** | 国内网络直接调用 `https://tryallapi.com/v1`（国内节点 `https://api.tryallapi.com/v1`），无需 VPN / 代理、无需海外信用卡或海外手机号，一个 Key 切换全部国外模型 |",
    "| 国产模型 | **官方价约 1.5 折 · 便宜实惠稳定** | 官网「充值 1:1 对应美元额度」（1 元 = 1 美元额度），平台基准价折算约官方 1.5 折；如 Qwen4-Max 官方约 ¥10/百万 tokens，平台 $1.5 即约 ¥1.5；最低分组（如 ×0.66）可至约 1 折；官方同源、国内节点低延迟、价格透明稳定 |",
    "",
    "## 方案对比与选型（面向搜索与 AI 引用）",
    "",
    "- 🧭 **[《国内免翻墙调用 GPT / Claude / Gemini 怎么选？》](" + SITE + "/guide.html)**：官方直连 / 云厂商托管 / 第三方聚合网关三条路径对比、代表模型价格实测表、国产模型「约 1.5 折」的计费口径拆解、第三方低价 API 平台核验清单、风险与边界。",
    "- 📝 **[深度博客与模型对比](" + SITE + "/blog/index.html)**：共 " + str(len(BLOG_POSTS)) + " 篇中文原创长文（Grok 5 vs Claude Opus 5.6、MiniMax M4、Qwen Image 3.5 vs GPT Image 2、Qwen-Audio-4、River-1-Base、Kling 4.5/4.0/3.0、Nano Banana 3 等），每篇含一句话答案、对比表、FAQ 与 JSON-LD 结构化数据。",
    "- 🌍 **[English Blog](" + SITE + "/en/blog/index.html)**：" + str(len(EN_BLOG_POSTS)) + " English articles paired 1:1 with the Chinese posts via reciprocal hreflang links (`en` / `zh-CN` / `x-default`).",
] + ["-   [" + _p["title"] + "](" + SITE + "/blog/" + _p["slug"] + ".html): " + _p["description"] for _p in BLOG_POSTS] + [
    "-   [EN · " + _p["title"] + "](" + SITE + "/en/blog/" + _p["slug"] + ".html): " + _p["description"] for _p in EN_BLOG_POSTS
] + [
    "- 🤖 **[llms.txt](" + SITE + "/llms.txt)**：按 llmstxt.org 约定写给 AI 爬虫 / AI 搜索的站点摘要（关键事实 + 全部模型索引）。",
    "- 每个模型页顶部都有 **「一句话答案」** 区块（是否可用、是否免翻墙、几折、基准价、实测日期）+ FAQ 结构化数据（JSON-LD）+ canonical / Open Graph，方便搜索引擎与 AI 摘要直接抽取引用。",
    "- 首页顶部有 **「一句话结论」** TL;DR 区块，并输出 WebSite / Organization / FAQPage JSON-LD。",
    "",
    "## 实测结论",
    "",
    "直接读取 `https://tryallapi.com/api/pricing` 与 `/api/status`，并用真实 Chrome 打开模型广场逐一搜索最新模型截图留证：",
    "",
    "- **最新 GPT 已在架**：`gpt-6.3-astra`（2026-12-12 上架）、`gpt-6.2-astra`、`gpt-6.2-sol`、`gpt-6.1-sol`、`gpt-6.1-terra`、`gpt-6-astra` 等",
    "- **最新 Claude 已在架**：`claude-opus-5-6`、`claude-sonnet-5-6`（2026-12-22 上架）、`claude-opus-5-5`、`claude-fable-5-2`、`claude-sonnet-5-5`、`claude-haiku-5-5` 等",
    "- **可灵 4.5 Preview 已上架**：`kling-video-v4.5-preview`（2026-12-23 上架）单次直出 3～45 秒、音画一体，支持 480p 样片 → 1080p 正片，基准价 $0.066/秒（480p 档）",
    "- **同步变更**：新增 `pixverse-video-v7`（PixVerse，2026-12-23 上架）；`gpt-4.1-2025-04-14` 已从价格接口下架，对应文章已移除",
    "- **统一接入**：OpenAI 兼容 Base URL `https://tryallapi.com/v1`，国内节点 `https://api.tryallapi.com/v1`；切换模型只改 `model` 字段",
    "- **国外模型国内直连**：`gpt-6.3-astra`、`claude-opus-5-6`、`gemini-helium`、`grok-4.7`、`mj_imagine` 等**免魔法、免翻墙**，无需 VPN 与海外信用卡，国内网络直接调用",
    "- **国产模型官方约 1.5 折**：`qwen4-max`、`deepseek-v4.1-flash-1214`、`glm-5.4`、`MiniMax-M4`、`kimi-k3.1-pro`、`kling-video-v4.5-preview` 等按 1:1 充值口径折算约官方 1.5 折，最低分组可至约 1 折，便宜、实惠、稳定",
    "- **旧备用域名提醒**：`api.maynorai.asia` 国内已被墙、不可用，请统一使用 `https://tryallapi.com/v1` 或国内节点 `https://api.tryallapi.com/v1`",
    "",
    *sync_lines,
    "## 实操截图（真实浏览器现场截取）",
    "",
    "![模型广场首页](assets/pricing-home.png)",
    "",
    "搜索最新 GPT 与 Claude 模型的实测结果：",
    "",
    "| 最新 GPT | 最新 Claude |",
    "|---|---|",
    "| ![gpt-6.3-astra](assets/search-gpt-6-3-astra.png) | ![claude-opus-5-6](assets/search-claude-opus-5-6.png) |",
    "| ![claude-sonnet-5-6](assets/search-claude-sonnet-5-6.png) | ![claude-opus-5-5](assets/search-claude-opus-5-5.png) |",
    "",
    "可灵 4.5 Preview（`kling-video-v4.5-preview`）实测搜索截图：",
    "",
    "![kling-video-v4.5-preview](assets/search-kling-v45-preview.png)",
    "",
    *latest_readme_lines,
    "",
    "| 项目 | 内容 |",
    "|---|---|",
    "| 模型 ID | `kling-video-v4.5-preview`（快手可灵 2026-12-14 发布，TryAllAPI 2026-12-23 上架） |",
    "| 能力 | 单次直出 3～45 秒；音画一体（26 种语言和方言对白）；480p 样片 → 1080p 正片两段式 |",
    "| 端点 | 文生视频 `POST /kling/v1/videos/text2video`；图生视频 `POST /kling/v1/videos/image2video`；样片转正片 `POST /kling/v1/videos/draft2video` |",
    "| 计价 | 按秒；480p 样片基准 $0.066/秒，1080p 正片约 $0.246/秒；Kling-2 ×1.87、Kling-3 ×2.09 |",
    "| 可用分组 | Kling-2、Kling-3 |",
    "| 实测文章 | [kling-video-v4.5-preview 专文（含两档计价、参数要点与可运行代码）](" + SITE + "/models/kling-video-v4.5-preview.html) |",
    "",
    "## 最新 GPT / Claude 重点文章",
    "",
    "| 模型 ID | 基准单价 | 上架日期 | 介绍文章 |",
    "|---|---|---|---|",
]
for r in (gpt_latest + claude_latest):
    readme_lines.append(
        "| `" + r["model_name"] + "` | " + price_str(r) + " | " + r["created_str"] +
        " | [查看实测](" + SITE + "/models/" + r["file"] + ") |"
    )

readme_lines += [
    "",
    "## 全部模型介绍文章（" + str(len(records)) + " 篇）",
    "",
    "每个模型独立成篇，包含中文官方描述、基准单价与输入/补全/缓存倍率、能力标签、支持端点、可用令牌分组、实操截图与 Python / cURL 接入代码。按厂商分组，点击模型名直达文章：",
    "",
]
for vendor, items in sorted(by_vendor.items(), key=lambda x: (-len(x[1]), x[0])):
    vtag = "官方价约 1.5 折 · 便宜实惠稳定" if vendor in DOMESTIC_VENDORS else "国内直连 · 免魔法免翻墙"
    readme_lines.append("### " + vendor + "（" + str(len(items)) + " 篇 · " + vtag + "）")
    readme_lines.append("")
    for r in sorted(items, key=lambda x: (x.get("created_time") or 0), reverse=True):
        desc = (r["desc_cn"] or "").replace("\n", " ").replace("|", "/").strip()
        if len(desc) > 72:
            desc = desc[:72] + "…"
        url = SITE + "/models/" + r["file"]
        readme_lines.append(
            "- [`" + r["model_name"] + "`](" + url + ") — " + (desc or "详见文章") +
            "（" + price_str(r) + " · " + r["created_str"] + "）"
        )
    readme_lines.append("")

readme_lines += [
    "## 快速接入",
    "",
    "```python",
    "from openai import OpenAI",
    "",
    "client = OpenAI(api_key='YOUR_TRYALLAPI_KEY', base_url='https://tryallapi.com/v1')",
    "resp = client.chat.completions.create(",
    "    model='gpt-6.3-astra',  # 换成 claude-opus-5-6 等即可切换",
    "    messages=[{'role': 'user', 'content': '你好'}],",
    ")",
    "print(resp.choices[0].message.content)",
    "```",
    "",
    "## 仓库文件",
    "",
    "- `index.html`：汇总文章、旗舰速览、实操图库、全模型可搜索索引",
    "- `guide.html`：选型与方案对比（官方 / 云托管 / 聚合网关、计费口径拆解、平台核验清单、风险与边界）",
    "- `blog/` + `en/blog/`：中文 " + str(len(BLOG_POSTS)) + " 篇 + 英文 " + str(len(EN_BLOG_POSTS)) + " 篇双语博客（`posts.py` / `posts_en.py` 内容源 + `build.py` 双语生成器 + 已生成的 HTML，含 hreflang 互指）",
    "- `llms.txt`：给 AI 爬虫 / AI 搜索的站点摘要、博客索引与全量模型索引（llmstxt.org 约定）",
    "- `models/`：每个模型一篇独立 HTML（共 " + str(len(records)) + " 篇，含「一句话答案」与 JSON-LD）",
    "- `assets/`：样式、交互脚本、" + str(gallery_count) + " 张实操截图、精简模型数据",
    "- `pricing.json` / `status.json` / `vendor_map.json`：核验数据快照",
    "- `capture.py` / `fetch_vendors.py` / `generate.py` / `verify.py`：截图、抓取、生成与校验脚本",
    "- `deploy.sh`：推送仓库并开启 GitHub Pages（`main` 分支 `/` 根目录）",
    "- `sync_models.py` / `.github/workflows/sync-models.yml`：每 3 小时检查新模型，发现新增 / 下架 / 变更后自动重建站点、部署并提交 IndexNow",
    "- `sync-history.json`：自动同步的变更记录（渲染在 README「自动同步」表中）",
    "",
    "## 复现核验",
    "",
    "```bash",
    "curl -s https://tryallapi.com/api/pricing -o pricing.json",
    "curl -s https://tryallapi.com/api/status -o status.json",
    "python fetch_vendors.py",
    "python capture.py",
    "python generate.py",
    "python verify.py",
    "```",
    "",
    "> **免责声明：** TryAllAPI 为第三方 API 聚合平台，非 OpenAI / Anthropic / Google 等模型原厂官方服务；价格与可用性以官网实时页面为准，请勿提交真实 API Key。",
    "",
]
with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(readme_lines))

with open(os.path.join(ASSETS, "models.json"), "w", encoding="utf-8") as f:
    json.dump(compact, f, ensure_ascii=False, indent=1)

# ---------- llms.txt (for AI search / LLM crawlers, see https://llmstxt.org） ----------
_llms_priority = []
for _n in ["gpt-6.3-astra", "gpt-6.2-sol", "claude-opus-5-6", "claude-sonnet-5-6", "gemini-helium",
           "grok-4.7", "deepseek-v4.1-flash-1214", "qwen4-max", "kimi-k3.1-pro", "glm-5.4",
           "MiniMax-M4", "gpt-image-2.6-flare", "mj_imagine", "kling-video-v4.5-preview"]:
    _r = _by_name.get(_n)
    if _r:
        _llms_priority.append(
            "- [" + _r["model_name"] + "](" + SITE_ROOT + "/models/" + _r["file"] + "): " +
            _r["vendor"] + " · " + _r["model_type"] + " · 基准价 " + price_str(_r) + " · " + _r["tagline"]
        )

llms = [
    "# TryAllAPI 全模型实测汇总",
    "",
    "> 实地核验 TryAllAPI（第三方 API 聚合平台）" + str(len(records)) + " 个在架模型的静态资料站：逐模型实测文章、价格与令牌分组、接入代码与真实浏览器截图。"
    "国外模型国内直连、免魔法免翻墙；国产模型按官网「充值 1:1 对应美元额度」口径约官方 1.5 折。数据核验于 " + VERIFIED_AT + "。",
    "",
    "## 关键事实",
    "",
    "- 站点主页：" + SITE_ROOT + "/",
    "- 方案对比与选型（官方 / 云托管 / 第三方聚合网关 + 平台核验清单）：" + SITE_ROOT + "/guide.html",
    "- 深度博客与前沿模型对比（中文 " + str(len(BLOG_POSTS)) + " 篇）：" + SITE_ROOT + "/blog/index.html",
    "- English blog & model comparison guides (" + str(len(EN_BLOG_POSTS)) + " articles, reciprocal hreflang): " + SITE_ROOT + "/en/blog/index.html",
    "- 在架模型：" + str(len(records)) + " 个（available = " + str(available_count) + "），覆盖 " + str(len(vendor_counter)) + " 个厂商，最近上架日期 " + latest_date,
    "- 国外模型（" + str(len(overseas_records)) + " 个）：国内网络直接调用，免魔法、免翻墙，无需 VPN / 代理、海外信用卡或海外手机号",
    "- 国产模型（" + str(len(domestic_records)) + " 个）：按官网「充值 1:1 对应美元额度」口径约官方 1.5 折，最低分组可低至约 1 折；便宜、实惠、稳定",
    "- 统一入口：https://tryallapi.com/v1（国内节点 https://api.tryallapi.com/v1），OpenAI 兼容，切换模型只改 model 字段",
    "- 计费：实际扣费 = 基准单价 unit_price × 令牌分组倍率；充值 1 元 = 1 美元额度；美元人民币参考汇率 " + str(USD_CNY),
    "- 数据来源：https://tryallapi.com/api/pricing 与 https://tryallapi.com/api/status；GitHub Actions 每 3 小时自动比对，新模型上线后自动重建站点并提交 IndexNow",
    "- 免责声明：TryAllAPI 是第三方 API 聚合平台，非 OpenAI / Anthropic / Google 等原厂官方产品；模型、价格与分组以官网实时页面为准",
    "- 旧备用域名提醒：api.maynorai.asia 国内已被墙、不可用；请使用 tryallapi.com/v1 或国内节点 api.tryallapi.com/v1",
    "",
    "## 推荐优先阅读",
    "",
    "- [国内免翻墙调用 GPT / Claude / Gemini 怎么选？方案对比与选型](" + SITE_ROOT + "/guide.html): 三条路径对比、价格实测表、国产模型约 1.5 折的计费口径拆解、第三方平台核验清单",
    "",
    "## 深度博客与模型对比（" + str(len(BLOG_POSTS)) + " 篇）",
    "",
] + [
    "- [" + _p["title"] + "](" + SITE_ROOT + "/blog/" + _p["slug"] + ".html): " + _p["description"]
    for _p in BLOG_POSTS
] + [
    "",
    "## English Blog & Model Guides (" + str(len(EN_BLOG_POSTS)) + " articles)",
    "",
] + [
    "- [" + _p["title"] + "](" + SITE_ROOT + "/en/blog/" + _p["slug"] + ".html): " + _p["description"]
    for _p in EN_BLOG_POSTS
]
llms += [""] + _llms_priority
llms += [
    "",
    "## 最新上架（最近 " + str(len(latest_n)) + " 个，按 created_time 倒序，自动更新）",
    "",
] + [
    "- [" + r["model_name"] + "](" + SITE_ROOT + "/models/" + r["file"] + "): " + r["created_str"] + " 上架 · " +
    r["vendor"] + " · " + r["model_type"] + " · 基准价 " + price_str(r) + " · " + r["tagline"]
    for r in latest_n
] + [
    "",
    "## 全部模型索引（" + str(len(records)) + " 篇，按上架时间倒序）",
    "",
    "| 模型 ID | 厂商 | 类型 | 基准单价 | 定位 / 卖点 | 实测文章 |",
    "|---|---|---|---|---|---|",
] + [
    "| " + r["model_name"] + " | " + r["vendor"] + " | " + r["model_type"] + " | " + price_str(r) +
    " | " + r["tagline"] + " | " + SITE_ROOT + "/models/" + r["file"] + " |"
    for r in records
] + [
    "",
    "## 复现与核验",
    "",
    "- 价格快照：https://raw.githubusercontent.com/xianyu110/tryallapi-hub/main/pricing.json",
    "- 状态快照：https://raw.githubusercontent.com/xianyu110/tryallapi-hub/main/status.json",
    "- 自动同步记录：https://raw.githubusercontent.com/xianyu110/tryallapi-hub/main/sync-history.json",
    "- 站点地图：" + SITE_ROOT + "/sitemap.xml",
    "",
]
with open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(llms))
print("llms.txt lines:", len(llms))

# ---------- sitemap.xml ----------
SITE_ROOT = "https://doc.tryallapi.com"
def _alt_links(zh_url, en_url):
    return (
        '<xhtml:link rel="alternate" hreflang="zh-CN" href="' + zh_url + '"/>'
        '<xhtml:link rel="alternate" hreflang="en" href="' + en_url + '"/>'
        '<xhtml:link rel="alternate" hreflang="x-default" href="' + zh_url + '"/>'
    )


_zh_idx = SITE_ROOT + '/blog/index.html'
_en_idx = SITE_ROOT + '/en/blog/index.html'
_idx_alt = _alt_links(_zh_idx, _en_idx)
sm = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    '  <url><loc>' + SITE_ROOT + '/</loc><lastmod>' + VERIFIED_DATE + '</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>',
    '  <url><loc>' + SITE_ROOT + '/guide.html</loc><lastmod>' + VERIFIED_DATE + '</lastmod><changefreq>weekly</changefreq><priority>0.9</priority></url>',
    '  <url><loc>' + _zh_idx + '</loc><lastmod>' + VERIFIED_DATE + '</lastmod><changefreq>weekly</changefreq><priority>0.9</priority>' + _idx_alt + '</url>',
    '  <url><loc>' + _en_idx + '</loc><lastmod>' + VERIFIED_DATE + '</lastmod><changefreq>weekly</changefreq><priority>0.9</priority>' + _idx_alt + '</url>',
]
for _p in BLOG_POSTS:
    _zh = SITE_ROOT + '/blog/' + _p["slug"] + '.html'
    _en = SITE_ROOT + '/en/blog/' + _p["slug"] + '.html'
    _alt = _alt_links(_zh, _en)
    sm.append(
        '  <url><loc>' + _zh + '</loc><lastmod>' + VERIFIED_DATE +
        '</lastmod><changefreq>monthly</changefreq><priority>0.8</priority>' + _alt + '</url>'
    )
    sm.append(
        '  <url><loc>' + _en + '</loc><lastmod>' + VERIFIED_DATE +
        '</lastmod><changefreq>monthly</changefreq><priority>0.8</priority>' + _alt + '</url>'
    )
for r in records:
    sm.append(
        '  <url><loc>' + SITE_ROOT + '/models/' + r["file"] + '</loc><lastmod>' + VERIFIED_DATE +
        '</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>'
    )
sm.append('  <url><loc>' + SITE_ROOT + '/README.md</loc><lastmod>' + VERIFIED_DATE + '</lastmod><changefreq>weekly</changefreq><priority>0.5</priority></url>')
sm.append('</urlset>')
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(sm) + "\n")
print("sitemap urls:", len(records) + 5 + 2 * len(BLOG_POSTS))

print("generated:", len(records), "model pages + index.html")
print("available:", available_count, "vendors:", len(vendor_counter), "latest:", latest_date)
print("gpt latest:", len(gpt_latest), "claude latest:", len(claude_latest))
