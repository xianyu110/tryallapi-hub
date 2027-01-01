# TryAllAPI 全模型实测汇总

> **实地核验时间：** 2027-01-01 18:30 GMT+8 · **282 个模型全部 `available = true`** · 23 个厂商 · 9 张真实浏览器实操截图

📄 [打开 GitHub Pages 汇总文章](https://doc.tryallapi.com/) ｜ 🧭 [方案对比与选型](https://doc.tryallapi.com/guide.html) ｜ 📝 [深度博客](https://doc.tryallapi.com/blog/index.html) ｜ 🤖 [llms.txt](https://doc.tryallapi.com/llms.txt) ｜ 🌐 [TryAllAPI 模型广场](https://tryallapi.com/pricing)

> 🌍 **国外模型（GPT / Claude / Gemini / Grok / Midjourney 等）**：国内直接使用，**免魔法、免翻墙**，无需海外信用卡。
>
> 🇨🇳 **国产模型（Qwen / DeepSeek / 豆包 / 可灵 / Kimi / GLM / MiniMax 等）**：**官方价约 1.5 折**，便宜、实惠、稳定，最低分组可低至约 1 折。

## 核心卖点

| 类型 | 卖点 | 说明 |
|---|---|---|
| 国外模型 | **免魔法 · 免翻墙 · 国内直连** | 国内网络直接调用 `https://tryallapi.com/v1`（国内节点 `https://api.tryallapi.com/v1`），无需 VPN / 代理、无需海外信用卡或海外手机号，一个 Key 切换全部国外模型 |
| 国产模型 | **官方价约 1.5 折 · 便宜实惠稳定** | 官网「充值 1:1 对应美元额度」（1 元 = 1 美元额度），平台基准价折算约官方 1.5 折；如 Qwen4-Max 官方约 ¥10/百万 tokens，平台 $1.5 即约 ¥1.5；最低分组（如 ×0.66）可至约 1 折；官方同源、国内节点低延迟、价格透明稳定 |

## 方案对比与选型（面向搜索与 AI 引用）

- 🧭 **[《国内免翻墙调用 GPT / Claude / Gemini 怎么选？》](https://doc.tryallapi.com/guide.html)**：官方直连 / 云厂商托管 / 第三方聚合网关三条路径对比、代表模型价格实测表、国产模型「约 1.5 折」的计费口径拆解、第三方低价 API 平台核验清单、风险与边界。
- 📝 **[深度博客与模型对比](https://doc.tryallapi.com/blog/index.html)**：共 11 篇中文原创长文（Grok 5 vs Claude Opus 5.6、MiniMax M4、Qwen Image 3.5 vs GPT Image 2、Qwen-Audio-4、River-1-Base、Kling 4.5/4.0/3.0、Nano Banana 3 等），每篇含一句话答案、对比表、FAQ 与 JSON-LD 结构化数据。
- 🌍 **[English Blog](https://doc.tryallapi.com/en/blog/index.html)**：11 English articles paired 1:1 with the Chinese posts via reciprocal hreflang links (`en` / `zh-CN` / `x-default`).
-   [Grok 5 vs Claude Opus 5.6：跑分、API 价格与国内怎么调用](https://doc.tryallapi.com/blog/grok-5-vs-claude-opus-5-6.html): Grok 5 Beta 与 Claude Opus 5.6 的横向对比：AA 智能指数 60 vs 65、CodeBench 67.5% vs 63.9%、API 价格 $2/$6 vs $4/$20、上下文与国内调用方式；附站内已上架替代模型。
-   [MiniMax M4 深度解析：2.74T 参数、1M 上下文与 API 实测边界](https://doc.tryallapi.com/blog/minimax-m4-deep-dive.html): MiniMax M4 完整规格解读：2.74T 总参数、66B 激活、1M 上下文、$0.80/$3.10 定价、五档推理强度、昇腾 950DT 吞吐与独立安全评估；含 TryAllAPI 站内已上架调用入口。
-   [Qwen Image 3.5 vs GPT Image 2 对比：多轮编辑、RGBA 与成本](https://doc.tryallapi.com/blog/qwen-image-3-5-vs-gpt-image-2.html): Qwen Image 3.5 与 GPT Image 2 技术横评：Arena 编辑 Elo 1481、100+ 轮局部编辑、10 图融合、原生 RGBA、$0.012 vs $0.211 单图成本；附站内可调用图像模型对照。
-   [Qwen-Audio-4 是什么？Live / ASR / TTS 三模型规格与国内替代](https://doc.tryallapi.com/blog/what-is-qwen-audio-4.html): Qwen-Audio-4 全解析：全双工 Live、153 语言 ASR（1.58% WER）、138 语言 TTS（英文 #1）三项规格与价格；含国内可用 Qwen 音频模型替代方案与 FAQ。
-   [Qwen Image 3.5 是什么？统一视觉模型能力、规格与 API 用法](https://doc.tryallapi.com/blog/what-is-qwen-image-3-5.html): Qwen Image 3.5 入门与规格全解：阿里 ATH 统一文生图与多轮局部编辑模型，支持 100+ 轮一致、最多 10 张参考图融合、原生 RGBA 透明输出与多语言排版；含定价与接入 FAQ。
-   [River-1-Base 是什么？2.66T 开源基座模型规格、许可证与基准解读](https://doc.tryallapi.com/blog/what-is-river-1-base.html): River-1-Base 全解：River AI 发布的 2.66T 总参数、52.8B 激活、原生 1M 上下文开源基座模型；含 15.42T token 训练、$7.5M 估算、SWE-bench 59.91% 与许可证 caveat。
-   [Claude Opus 5.6 vs GPT-6.3 Astra API：价格、原生协议与编码 Agent 实测](https://doc.tryallapi.com/blog/claude-opus-5-6-vs-gpt-6-3-astra-api.html): 两款 2026 年 12 月旗舰编码模型的 API 横向对比：原生 Messages / Responses 协议、每百万 tokens 单价与缓存成本、月度重度仓库重构账单、工具调用限制，以及站内可直连入口。
-   [可灵 4.5 vs 4.0 vs 3.0 API 对比：45 秒长镜头、4K HDR 与每秒成本](https://doc.tryallapi.com/blog/kling-4-5-vs-kling-4-0-vs-kling-3-0-api.html): 三代可灵视频 API 横向拆解：4.5 单次 3–45 秒与 26 语种对白、4.0 原生 4K 10-bit HDR 与 15 路参考、3.0 最低每秒单价；附 7 天 P50/P90 延迟表与站内可调用版本。
-   [Nano Banana 3 vs GPT Image 2.6 API：按张计费 vs Token 计费与 8K 对比](https://doc.tryallapi.com/blog/nano-banana-3-vs-gpt-image-2-6-api.html): Google Nano Banana 3 与 OpenAI GPT Image 2.6 图像 API 全维度对比：固定按张价 $0.02–$0.09、Flare/Sunburst Token 计费、7 天 P50 延迟 53s vs 25s、14 张参考图、原生 8K 与 RGBA 分层。
-   [Gemini 3.8 Flash 是什么？1M 上下文、$0.75/$3.75 定价与国内调用](https://doc.tryallapi.com/blog/what-is-gemini-3-8-flash.html): Google Gemini 3.8 Flash 完整解读：稳定模型 ID gemini-3.8-flash、1,048,576 token 上下文、65,536 输出、多模态输入、$0.75/$3.75 发布价、DeepSWE 1.1 73.7% 与 AA 指数 59；附站内可直连入口。
-   [Claude Fable 5.1 是什么？Mythos 级定位、$10/$50 定价与缓存降价 75%](https://doc.tryallapi.com/blog/what-is-claude-fable-5-1.html): Anthropic Mythos 级模型 Claude Fable 5.1 解读：模型 ID claude-fable-5-1、1M 上下文、128K 输出、$10/$50 定价与缓存读降价 75%、Terminal-Bench 4.0 55.8%，以及站内直连入口。
-   [EN · Grok 5 vs Claude Opus 5.6: Benchmarks, API Pricing & How to Call It in China](https://doc.tryallapi.com/en/blog/grok-5-vs-claude-opus-5-6.html): Head-to-head comparison of Grok 5 Beta and Claude Opus 5.6: AA Intelligence Index 60 vs 65, CodeBench 67.5% vs 63.9%, API pricing $2/$6 vs $4/$20 per 1M tokens, context limits, and available alternatives.
-   [EN · MiniMax M4 Deep Dive: 2.74T Parameters, 1M Context & Real API Limits](https://doc.tryallapi.com/en/blog/minimax-m4-deep-dive.html): Complete MiniMax M4 breakdown: 2.74T total / 66B active parameters, 1M context, $0.80/$3.10 pricing, five reasoning effort levels, Ascend 950DT throughput, independent safety evaluation, and live API access.
-   [EN · Qwen Image 3.5 vs GPT Image 2: Multi-Turn Editing, RGBA & Cost](https://doc.tryallapi.com/en/blog/qwen-image-3-5-vs-gpt-image-2.html): Technical comparison of Qwen Image 3.5 and GPT Image 2: Arena editing Elo 1481, 100+ turn local edits, 10-image fusion, native RGBA transparency, $0.012 vs ~$0.211 per image, and callable live alternatives.
-   [EN · What Is Qwen-Audio-4? Live, ASR & TTS Specs and China Alternatives](https://doc.tryallapi.com/en/blog/what-is-qwen-audio-4.html): Qwen-Audio-4 explained: full-duplex Live ($0.039/min), 153-language ASR (1.58% AA-WER, #1) and 138-language TTS (#1 English voice arena), with closed API only and live TryAllAPI alternatives.
-   [EN · What Is Qwen Image 3.5? Unified Visual Model Specs, Pricing & API](https://doc.tryallapi.com/en/blog/what-is-qwen-image-3-5.html): Qwen Image 3.5 explained: Alibaba ATH's unified text-to-image and multi-turn local editing model with 100+ turn consistency, up to 10 reference images, native RGBA transparency and multilingual typography.
-   [EN · What Is River-1-Base? 2.66T Open Base Model Specs, License & Benchmarks](https://doc.tryallapi.com/en/blog/what-is-river-1-base.html): River-1-Base explained: River AI's 2.66T-total / 52.8B-active open base model with native 1M context, 15.42T training tokens, $7.5M compute estimate, SWE-bench 59.91% and license caveats.
-   [EN · Claude Opus 5.6 vs GPT-6.3 Astra API: Pricing, Native Protocols & Coding Agents](https://doc.tryallapi.com/en/blog/claude-opus-5-6-vs-gpt-6-3-astra-api.html): Compare Claude Opus 5.6 and GPT-6.3 Astra: native Messages vs Responses wire protocols, per-1M-token pricing, cache costs, monthly coding workload math, tool-calling limits and live China API access.
-   [EN · Kling 4.5 vs 4.0 vs 3.0 API: 45s Shots, 4K HDR & Per-Second Cost](https://doc.tryallapi.com/en/blog/kling-4-5-vs-kling-4-0-vs-kling-3-0-api.html): Compare three generations of Kling video APIs: 4.5's 3–45s shots and 26-language dialogue, 4.0's native 4K 10-bit HDR and 15 references, 3.0's lowest per-second cost, plus 7-day P50/P90 latency and live models.
-   [EN · Nano Banana 3 vs GPT Image 2.6 API: Flat Per-Image vs Token Billing](https://doc.tryallapi.com/en/blog/nano-banana-3-vs-gpt-image-2-6-api.html): Google Nano Banana 3 vs OpenAI GPT Image 2.6: flat $0.02–$0.09 per-image pricing vs Flare/Sunburst token billing, 7-day P50 53s vs 25s, 14 reference images, native 8K and RGBA layers.
-   [EN · What Is Gemini 3.8 Flash? 1M Context, $0.75/$3.75 Pricing & API Access](https://doc.tryallapi.com/en/blog/what-is-gemini-3-8-flash.html): Google Gemini 3.8 Flash explained: stable model ID gemini-3.8-flash, 1,048,576-token context, 65,536 output, multimodal inputs, $0.75/$3.75 launch pricing, DeepSWE 1.1 73.7% and AA Index 59.
-   [EN · What Is Claude Fable 5.1? Mythos-Class Pricing, Cache Cut & Agent Benchmarks](https://doc.tryallapi.com/en/blog/what-is-claude-fable-5-1.html): Anthropic's Mythos-class Claude Fable 5.1 explained: model ID claude-fable-5-1, 1M context, 128K output, unchanged $10/$50 pricing with 75% cheaper cache reads, Terminal-Bench 4.0 55.8% and live access.
- 🤖 **[llms.txt](https://doc.tryallapi.com/llms.txt)**：按 llmstxt.org 约定写给 AI 爬虫 / AI 搜索的站点摘要（关键事实 + 全部模型索引）。
- 每个模型页顶部都有 **「一句话答案」** 区块（是否可用、是否免翻墙、几折、基准价、实测日期）+ FAQ 结构化数据（JSON-LD）+ canonical / Open Graph，方便搜索引擎与 AI 摘要直接抽取引用。
- 首页顶部有 **「一句话结论」** TL;DR 区块，并输出 WebSite / Organization / FAQPage JSON-LD。

## 实测结论

直接读取 `https://tryallapi.com/api/pricing` 与 `/api/status`，并用真实 Chrome 打开模型广场逐一搜索最新模型截图留证：

- **最新 GPT 已在架**：`gpt-6.3-astra`（2026-12-12 上架）、`gpt-6.2-astra`、`gpt-6.2-sol`、`gpt-6.1-sol`、`gpt-6.1-terra`、`gpt-6-astra` 等
- **最新 Claude 已在架**：`claude-opus-5-6`、`claude-sonnet-5-6`（2026-12-22 上架）、`claude-opus-5-5`、`claude-fable-5-2`、`claude-sonnet-5-5`、`claude-haiku-5-5` 等
- **可灵 4.5 Preview 已上架**：`kling-video-v4.5-preview`（2026-12-23 上架）单次直出 3～45 秒、音画一体，支持 480p 样片 → 1080p 正片，基准价 $0.066/秒（480p 档）
- **同步变更**：新增 `pixverse-video-v7`（PixVerse，2026-12-23 上架）；`gpt-4.1-2025-04-14` 已从价格接口下架，对应文章已移除
- **统一接入**：OpenAI 兼容 Base URL `https://tryallapi.com/v1`，国内节点 `https://api.tryallapi.com/v1`；切换模型只改 `model` 字段
- **国外模型国内直连**：`gpt-6.3-astra`、`claude-opus-5-6`、`gemini-helium`、`grok-4.7`、`mj_imagine` 等**免魔法、免翻墙**，无需 VPN 与海外信用卡，国内网络直接调用
- **国产模型官方约 1.5 折**：`qwen4-max`、`deepseek-v4.1-flash-1214`、`glm-5.4`、`MiniMax-M4`、`kimi-k3.1-pro`、`kling-video-v4.5-preview` 等按 1:1 充值口径折算约官方 1.5 折，最低分组可至约 1 折，便宜、实惠、稳定
- **旧备用域名提醒**：`api.maynorai.asia` 国内已被墙、不可用，请统一使用 `https://tryallapi.com/v1` 或国内节点 `https://api.tryallapi.com/v1`

## 自动同步（GitHub Actions）

- 工作流：[`.github/workflows/sync-models.yml`](.github/workflows/sync-models.yml)，每 3 小时检查一次 [`tryallapi.com/api/pricing`](https://tryallapi.com/api/pricing)；也支持在 Actions 页手动触发，或通过 `repository_dispatch`（`model-update`）即时触发。
- 流程：抓取实时数据 → 对比快照识别 **新增 / 下架 / 价格与配置变更** → 生成对应模型文章、首页、README、sitemap → 提交并部署 GitHub Pages → **自动向 IndexNow 提交变更 URL**。
- 安全阀：接口异常（模型数骤降）时直接中止、不覆盖已有数据；无任何变化时不产生提交、也不调用 IndexNow。

| 同步时间（北京时间） | 新增 | 下架 | 价格/配置变更 |
|---|---|---|---|
| 2027-01-01 12:04 | — | — | `text-embedding-3-large`、`text-embedding-3-small` |
| 2027-01-01 01:56 | — | — | `gemini-3.7-flash`、`gemini-3.8-flash`、`gemini-3.8-flash-tts` |
| 2026-12-31 17:53 | `gpt-5.3-codex`、`gpt-5.5-pro` | — | `claude-haiku-4-5-20251001`、`claude-sonnet-5-5`、`gpt-4.1-mini`、`gpt-4o-mini`、`gpt-5.4-pro`、`o3-mini`、`text-embedding-3-large`、`text-embedding-3-small` 等 9 项 |
| 2026-12-31 10:47 | `kling-3.0-turbo` | — | `gpt-4.1`、`gpt-4.1-2025-04-14`、`gpt-4.1-mini`、`gpt-4.1-mini-2025-04-14`、`gpt-4.1-nano`、`gpt-4.1-nano-2025-04-14`、`gpt-4o`、`gpt-4o-2024-05-13` 等 37 项 |
| 2026-12-31 00:12 | — | — | `gemini-3.8-flash-tts`、`gpt-5.6-sol`、`gpt-6.1-terra`、`text-embedding-3-small` |
| 2026-12-30 15:58 | — | `kling-3.0-turbo` | `claude-fable-5`、`claude-fable-5-1`、`claude-fable-5-2`、`claude-opus-5-6`、`claude-sonnet-5-6`、`glm-5.4`、`seed-audio-1.0` |
| 2026-12-30 03:14 | — | — | `gemini-3-pro-image`、`gemini-3.1-flash-image`、`gemini-nano-banana-3` |
| 2026-12-29 19:44 | — | — | `claude-haiku-4-5-20251001`、`gemini-3.1-flash-lite-image`、`gemini-3.5-flash-lite`、`gpt-image-2.5-flare`、`gpt-image-2.5-sunburst`、`gpt-image-2.6-flare`、`gpt-image-2.6-sunburst` |

## 实操截图（真实浏览器现场截取）

![模型广场首页](assets/pricing-home.png)

搜索最新 GPT 与 Claude 模型的实测结果：

| 最新 GPT | 最新 Claude |
|---|---|
| ![gpt-6.3-astra](assets/search-gpt-6-3-astra.png) | ![claude-opus-5-6](assets/search-claude-opus-5-6.png) |
| ![claude-sonnet-5-6](assets/search-claude-sonnet-5-6.png) | ![claude-opus-5-5](assets/search-claude-opus-5-5.png) |

可灵 4.5 Preview（`kling-video-v4.5-preview`）实测搜索截图：

![kling-video-v4.5-preview](assets/search-kling-v45-preview.png)

## 最新上架（最近 6 个 · 自动更新）

> 按 [`https://tryallapi.com/api/pricing`](https://tryallapi.com/api/pricing) 返回的 `created_time` 倒序自动渲染，每次模型同步后随站点一起重建。

| 模型 ID | 厂商 | 类型 | 上架日期 | 基准单价 | 定位 / 卖点 | 实测文章 |
|---|---|---|---|---|---|---|
| `qwen-audio-3.1-asr-flash` | Qwen | 音视频 | 2026-12-28 | $0.15 / 1M tokens | 官方价约 1.5 折 · 便宜实惠稳定 | [查看实测](https://doc.tryallapi.com/models/qwen-audio-3.1-asr-flash.html) |
| `seed-audio-1.0` | Doubao | 音视频 | 2026-12-28 | $0.15 / minute | 官方价约 1.5 折 · 便宜实惠稳定 | [查看实测](https://doc.tryallapi.com/models/seed-audio-1.0.html) |
| `doubao-seed-audio-1-5-261128` | Doubao | 音视频 | 2026-12-28 | $0.05 / minute | 官方价约 1.5 折 · 便宜实惠稳定 | [查看实测](https://doc.tryallapi.com/models/doubao-seed-audio-1-5-261128.html) |
| `hy4.1-flash` | 腾讯 | 对话 | 2026-12-26 | $0.07 / 1M tokens | 官方价约 1.5 折 · 便宜实惠稳定 | [查看实测](https://doc.tryallapi.com/models/hy4.1-flash.html) |
| `kimi-k3.2-flash` | Moonshot | 对话 | 2026-12-25 | $0.3 / 1M tokens | 官方价约 1.5 折 · 便宜实惠稳定 | [查看实测](https://doc.tryallapi.com/models/kimi-k3.2-flash.html) |
| `doubao-seedance-2-6-flash-261215` | Doubao | 音视频 | 2026-12-25 | $4.7 / 1M tokens | 官方价约 1.5 折 · 便宜实惠稳定 | [查看实测](https://doc.tryallapi.com/models/doubao-seedance-2-6-flash-261215.html) |

### 新品要点：可灵 4.5 Preview（Kling 4.5）

| 项目 | 内容 |
|---|---|
| 模型 ID | `kling-video-v4.5-preview`（快手可灵 2026-12-14 发布，TryAllAPI 2026-12-23 上架） |
| 能力 | 单次直出 3～45 秒；音画一体（26 种语言和方言对白）；480p 样片 → 1080p 正片两段式 |
| 端点 | 文生视频 `POST /kling/v1/videos/text2video`；图生视频 `POST /kling/v1/videos/image2video`；样片转正片 `POST /kling/v1/videos/draft2video` |
| 计价 | 按秒；480p 样片基准 $0.066/秒，1080p 正片约 $0.246/秒；Kling-2 ×1.87、Kling-3 ×2.09 |
| 可用分组 | Kling-2、Kling-3 |
| 实测文章 | [kling-video-v4.5-preview 专文（含两档计价、参数要点与可运行代码）](https://doc.tryallapi.com/models/kling-video-v4.5-preview.html) |

## 最新 GPT / Claude 重点文章

| 模型 ID | 基准单价 | 上架日期 | 介绍文章 |
|---|---|---|---|
| `gpt-6.3-astra` | $8 / 1M tokens | 2026-12-12 | [查看实测](https://doc.tryallapi.com/models/gpt-6.3-astra.html) |
| `gpt-6.2-sol` | $2 / 1M tokens | 2026-11-18 | [查看实测](https://doc.tryallapi.com/models/gpt-6.2-sol.html) |
| `gpt-6.2-astra` | $8 / 1M tokens | 2026-11-18 | [查看实测](https://doc.tryallapi.com/models/gpt-6.2-astra.html) |
| `gpt-6.1-terra` | $1 / 1M tokens | 2026-10-27 | [查看实测](https://doc.tryallapi.com/models/gpt-6.1-terra.html) |
| `gpt-6.1-sol` | $2 / 1M tokens | 2026-09-30 | [查看实测](https://doc.tryallapi.com/models/gpt-6.1-sol.html) |
| `gpt-6-luna` | $0.1 / 1M tokens | 2026-09-23 | [查看实测](https://doc.tryallapi.com/models/gpt-6-luna.html) |
| `gpt-6-sol` | $2 / 1M tokens | 2026-09-23 | [查看实测](https://doc.tryallapi.com/models/gpt-6-sol.html) |
| `gpt-6-astra` | $10 / 1M tokens | 2026-09-05 | [查看实测](https://doc.tryallapi.com/models/gpt-6-astra.html) |
| `gpt-5.5` | $5 / 1M tokens | 2026-04-24 | [查看实测](https://doc.tryallapi.com/models/gpt-5.5.html) |
| `claude-sonnet-5-6` | $2 / 1M tokens | 2026-12-22 | [查看实测](https://doc.tryallapi.com/models/claude-sonnet-5-6.html) |
| `claude-opus-5-6` | $4 / 1M tokens | 2026-12-22 | [查看实测](https://doc.tryallapi.com/models/claude-opus-5-6.html) |
| `claude-fable-5-2` | $8 / 1M tokens | 2026-11-10 | [查看实测](https://doc.tryallapi.com/models/claude-fable-5-2.html) |
| `claude-haiku-5-5` | $0.1 / 1M tokens | 2026-10-08 | [查看实测](https://doc.tryallapi.com/models/claude-haiku-5-5.html) |
| `claude-sonnet-5-5` | $2 / 1M tokens | 2026-09-29 | [查看实测](https://doc.tryallapi.com/models/claude-sonnet-5-5.html) |
| `claude-opus-5-5` | $4 / 1M tokens | 2026-09-23 | [查看实测](https://doc.tryallapi.com/models/claude-opus-5-5.html) |
| `claude-fable-5-1` | $10 / 1M tokens | 2026-09-02 | [查看实测](https://doc.tryallapi.com/models/claude-fable-5-1.html) |
| `claude-sonnet-5` | $2 / 1M tokens | 2026-08-26 | [查看实测](https://doc.tryallapi.com/models/claude-sonnet-5.html) |
| `claude-opus-5` | $5 / 1M tokens | 2026-08-26 | [查看实测](https://doc.tryallapi.com/models/claude-opus-5.html) |
| `claude-fable-5` | $10 / 1M tokens | 2026-06-10 | [查看实测](https://doc.tryallapi.com/models/claude-fable-5.html) |

## 全部模型介绍文章（282 篇）

每个模型独立成篇，包含中文官方描述、基准单价与输入/补全/缓存倍率、能力标签、支持端点、可用令牌分组、实操截图与 Python / cURL 接入代码。按厂商分组，点击模型名直达文章：

### OpenAI（49 篇 · 国内直连 · 免魔法免翻墙）

- [`gpt-6.3-astra`](https://doc.tryallapi.com/models/gpt-6.3-astra.html) — GPT-6.3 Astra 是一个用于复杂编码、视觉设计和研究的推理模型。它可以遵循您的项目约定，检查其工作，并在检查失败时尝试不同的方法。（$8 / 1M tokens · 2026-12-12）
- [`gpt-6.2-sol`](https://doc.tryallapi.com/models/gpt-6.2-sol.html) — GPT-6.2 Sol 支持文本和图像输入，并输出文本。可通过 Responses API 将其与网页搜索、计算机操作等工具配合使用。（$2 / 1M tokens · 2026-11-18）
- [`gpt-6.2-astra`](https://doc.tryallapi.com/models/gpt-6.2-astra.html) — GPT-6.2 Astra 可以构建和修改软件、操作计算机以及处理文档。它支持文本和图像输入，并以文本形式响应。在 Responses API …（$8 / 1M tokens · 2026-11-18）
- [`gpt-image-2.6-sunburst-c`](https://doc.tryallapi.com/models/gpt-image-2.6-sunburst-c.html) — 高画质专业版，细节光影更强，多轮局部编辑时主体一致性稳定，适合商用定稿图。（$0.16 / 次 · 2026-11-05）
- [`gpt-image-2.6-flare-c`](https://doc.tryallapi.com/models/gpt-image-2.6-flare-c.html) — 极速经济型版本，出图快、成本更低，适合批量预览、草稿和 GIF 快速生成。（$0.16 / 次 · 2026-11-05）
- [`gpt-image-2.6-flare`](https://doc.tryallapi.com/models/gpt-image-2.6-flare.html) — 极速经济型版本，出图快、成本更低，适合批量预览、草稿和 GIF 快速生成。Azure和Openai分组支持全参数（$5 / 1M tokens · 2026-11-05）
- [`gpt-image-2.6-sunburst`](https://doc.tryallapi.com/models/gpt-image-2.6-sunburst.html) — 高画质专业版，细节光影更强，多轮局部编辑时主体一致性稳定，适合商用定稿图。Azure和Openai分组支持全参数（$5 / 1M tokens · 2026-11-05）
- [`gpt-6.1-terra`](https://doc.tryallapi.com/models/gpt-6.1-terra.html) — 高性价比中端多模态模型，主打 Agent 自动化、Computer Use 电脑界面操作、视觉识图、代码生成。（$1 / 1M tokens · 2026-10-27）
- [`gpt-6.1-sol`](https://doc.tryallapi.com/models/gpt-6.1-sol.html) — GPT-6.1-Sol 是 OpenAI 推出的 GPT-6 Sol 升级版推理模型，在智能体编程、计算机操作与专业复杂任务上能力贴近旗舰 GP…（$2 / 1M tokens · 2026-09-30）
- [`gpt-6-luna`](https://doc.tryallapi.com/models/gpt-6-luna.html) — GPT‑6‑Luna 是 OpenAI GPT‑6 系列高性价比轻量模型，105 万上下文、推理强度可调，继承 Astra 核心能力，主打极速、…（$0.1 / 1M tokens · 2026-09-23）
- [`gpt-6-sol`](https://doc.tryallapi.com/models/gpt-6-sol.html) — GPT‑6‑Sol 是 OpenAI GPT‑6 系列中端主力模型，105 万上下文、推理强度可调，继承 Astra 的前沿能力，主打 Agen…（$2 / 1M tokens · 2026-09-23）
- [`gpt-image-2.5-sunburst-c`](https://doc.tryallapi.com/models/gpt-image-2.5-sunburst-c.html) — 同系列高精度版本，细节与提示词还原更强，面向精品商业图像创作。支持返回url，base64，支持1k图片生成，gpt-image-2/3分组支持…（$0.16 / 次 · 2026-09-09）
- [`gpt-image-2.5-flare-c`](https://doc.tryallapi.com/models/gpt-image-2.5-flare-c.html) — 均衡低延迟的通用图像生成模型，适合批量快速出图。支持返回url，base64，支持1k图片生成，gpt-image-2/3分组支持1k、2k、4…（$0.16 / 次 · 2026-09-09）
- [`gpt-image-2.5-sunburst`](https://doc.tryallapi.com/models/gpt-image-2.5-sunburst.html) — gpt-image-2.5-sunburst 是同系列高精度版本，细节与提示词还原更强，面向精品商业图像创作。Azure和Openai分组支持全…（$5 / 1M tokens · 2026-09-09）
- [`gpt-image-2.5-flare`](https://doc.tryallapi.com/models/gpt-image-2.5-flare.html) — gpt-image-2.5-flare 是均衡低延迟的通用图像生成模型，适合批量快速出图。Azure和Openai分组支持全参数（$5 / 1M tokens · 2026-09-09）
- [`gpt-6-astra`](https://doc.tryallapi.com/models/gpt-6-astra.html) — GPT-6 Astra 是 OpenAI 最强大的模型，专为最困难的端到端工作而构建。可用于复杂推理、编码、计算机使用、研究和文档创建。reas…（$10 / 1M tokens · 2026-09-05）
- [`gpt-5.6-terra`](https://doc.tryallapi.com/models/gpt-5.6-terra.html) — GPT-5.6 Terra 主打算力与成本均衡，对应早期 GPT-5 迷你模型层级，兼容 -high/-xhigh/-low/-medium/-…（$2 / 1M tokens · 2026-08-26）
- [`gpt-5.6-sol`](https://doc.tryallapi.com/models/gpt-5.6-sol.html) — GPT-5.6 Sol 是 GPT-5.6 产品线的旗舰高端模型，其规格与顶级原始 GPT-5（无后缀）相当。您可以使用别名 gpt-5.6-s…（$5 / 1M tokens · 2026-08-26）
- [`gpt-5.6-luna`](https://doc.tryallapi.com/models/gpt-5.6-luna.html) — GPT-5.6 Luna 主打低成本、大批量处理场景，对应早期 GPT-5 Nano 轻量化模型层级，兼容 -high/-xhigh/-low/…（$0.2 / 1M tokens · 2026-08-26）
- [`gpt-chat-latest`](https://doc.tryallapi.com/models/gpt-chat-latest.html) — gpt-chat-latest 指向当前在 ChatGPT 中使用的最新实时模型。（$5 / 1M tokens · 2026-05-13）
- [`gpt-5.5-pro`](https://doc.tryallapi.com/models/gpt-5.5-pro.html) — GPT-5.5pro 可用于响应 API 请求，包括通过批量 API，支持在响应之前进行多轮模型交互，未来将推出更多高级 API 功能。由于 G…（$30 / 1M tokens · 2026-04-27）
- [`gpt-5.5`](https://doc.tryallapi.com/models/gpt-5.5.html) — GPT-5.5 是 OpenAI 于 2026 年 4 月 24 日发布的旗舰大型语言模型，旨在作为现实工作和代理的新智能。其核心突破是自主规划…（$5 / 1M tokens · 2026-04-24）
- [`gpt-image-2`](https://doc.tryallapi.com/models/gpt-image-2.html) — GPT Image2是我们最先进的图像生成模型，支持快速、高质量的图像生成和编辑。它支持灵活的图像尺寸和高保真度的图像输入。Azure和Open…（$5 / 1M tokens · 2026-04-22）
- [`gpt-5.4-nano-2026-03-17`](https://doc.tryallapi.com/models/gpt-5.4-nano-2026-03-17.html) — GPT-5.4 nano 是 GPT-5.4 中最轻便、最快速的版本，专为对速度和成本要求极高的任务而设计。（$0.2 / 1M tokens · 2026-03-18）
- [`gpt-5.4-nano`](https://doc.tryallapi.com/models/gpt-5.4-nano.html) — GPT-5.4 nano 是 GPT-5.4 中最轻便、最快速的版本，专为对速度和成本要求极高的任务而设计。（$0.2 / 1M tokens · 2026-03-18）
- [`gpt-5.4-mini`](https://doc.tryallapi.com/models/gpt-5.4-mini.html) — GPT-5.4 mini 将 GPT-5.4 的优势带入一个更快、更高效的模型，旨在处理高吞吐量的工作负载。（$0.75 / 1M tokens · 2026-03-18）
- [`gpt-5.4-pro`](https://doc.tryallapi.com/models/gpt-5.4-pro.html) — GPT-5.4-pro 使用更多计算资源以更深入地思考，并始终提供更好的答案。仅通过响应 API 访问，以支持在响应 API 请求之前的多轮模型…（$30 / 1M tokens · 2026-03-06）
- [`gpt-5.4`](https://doc.tryallapi.com/models/gpt-5.4.html) — GPT-5.4 是我们用于复杂专业工作的前沿模型。在模型名称后附加后缀 high/low/medium/xhigh 表示思维努力水平。（$2.5 / 1M tokens · 2026-03-06）
- [`gpt-5.1-2025-11-13`](https://doc.tryallapi.com/models/gpt-5.1-2025-11-13.html) — GPT-5.1-2025-11-13：一个更智能、更具对话性的 ChatGPT——最广泛使用的模型，现在更加温暖、更智能，并且更擅长遵循您的指示…（$1.25 / 1M tokens · 2025-12-30）
- [`gpt-5.2`](https://doc.tryallapi.com/models/gpt-5.2.html) — GPT-5.2，适用于各行业编码和智能任务的最佳模型。（$1.75 / 1M tokens · 2025-12-12）
- [`gpt-5.1`](https://doc.tryallapi.com/models/gpt-5.1.html) — GPT-5.1：一个更智能、更具对话性的ChatGPT。最常用的模型，现在更加温暖、更智能，并且更擅长遵循您的指示。（$1.25 / 1M tokens · 2025-11-13）
- [`gpt-4.1`](https://doc.tryallapi.com/models/gpt-4.1.html) — GPT-4.1 是由 OpenAI 提供的 AI 模型。（$2 / 1M tokens · 2025-11-01）
- [`gpt-4.1-mini`](https://doc.tryallapi.com/models/gpt-4.1-mini.html) — GPT-4.1 mini 是由 OpenAI 提供的 AI 模型。（$0.4 / 1M tokens · 2025-11-01）
- [`gpt-4o-2024-05-13`](https://doc.tryallapi.com/models/gpt-4o-2024-05-13.html) — GPT-4o 是 OpenAI 最先进的多模态模型，比 GPT-4 Turbo 更快、更便宜，并具有更强的视觉能力。该模型具有 128K 的上下…（$5 / 1M tokens · 2025-11-01）
- [`gpt-4.1-nano`](https://doc.tryallapi.com/models/gpt-4.1-nano.html) — GPT-4.1 nano 是由 OpenAI 提供的 AI 模型。（$0.1 / 1M tokens · 2025-11-01）
- [`o3-mini`](https://doc.tryallapi.com/models/o3-mini.html) — o3-mini 是 OpenAI 最新的小型推理模型，针对编码、数学和科学任务进行了优化。它的响应速度比 o1-mini 更快，并且在更高的推理…（$1.1 / 1M tokens · 2025-11-01）
- [`gpt-4o`](https://doc.tryallapi.com/models/gpt-4o.html) — GPT-4o 是 OpenAI 提供的 AI 模型。（$2.5 / 1M tokens · 2025-11-01）
- [`o3-mini-2025-01-31`](https://doc.tryallapi.com/models/o3-mini-2025-01-31.html) — o3-mini 是 OpenAI 最新的小型推理模型，针对编码、数学和科学任务进行了优化。o3-mini 的响应速度比 o1-mini 更快，并…（$1.1 / 1M tokens · 2025-11-01）
- [`gpt-4o-mini`](https://doc.tryallapi.com/models/gpt-4o-mini.html) — GPT-4o mini 是 OpenAI 提供的 AI 模型。（$0.15 / 1M tokens · 2025-11-01）
- [`gpt-4.1-mini-2025-04-14`](https://doc.tryallapi.com/models/gpt-4.1-mini-2025-04-14.html) — GPT-4.1-mini-2025-04-14：性价比高的中型模型，价格显著低于旗舰产品。（$0.4 / 1M tokens · 2025-11-01）
- [`gpt-4o-2024-08-06`](https://doc.tryallapi.com/models/gpt-4o-2024-08-06.html) — gpt-4o-2024-08-06 具有 128K 上下文窗口，每个请求最多输出 16K 令牌，知识截止日期为 2023 年 10 月。它支持更…（$2.5 / 1M tokens · 2025-11-01）
- [`text-embedding-3-small`](https://doc.tryallapi.com/models/text-embedding-3-small.html) — OpenAI的第三代嵌入模型——比第二代更快、更便宜，适合大多数任务。（$0.02 / 1M tokens · 2025-11-01）
- [`text-embedding-3-large`](https://doc.tryallapi.com/models/text-embedding-3-large.html) — OpenAI的第三代嵌入模型，比小型版本更强大，适用于需要最大性能的任务。（$0.13 / 1M tokens · 2025-11-01）
- [`gpt-4.1-nano-2025-04-14`](https://doc.tryallapi.com/models/gpt-4.1-nano-2025-04-14.html) — GPT-4.1-nano-2025-04-14：OpenAI 最小、最快和最实惠的模型，适合轻量级任务。（$0.1 / 1M tokens · 2025-11-01）
- [`gpt-4.1-2025-04-14`](https://doc.tryallapi.com/models/gpt-4.1-2025-04-14.html) — GPT-4.1-2025-04-14：OpenAI的旗舰模型，具有强大的编码能力和1M令牌上下文窗口。（$2 / 1M tokens · 2025-11-01）
- [`text-embedding-ada-002`](https://doc.tryallapi.com/models/text-embedding-ada-002.html) — 基于Ada的文本嵌入模型，针对广泛的自然语言处理任务进行了优化。（$0.1 / 1M tokens · 2025-11-01）
- [`o4-mini`](https://doc.tryallapi.com/models/o4-mini.html) — o4-mini 是 OpenAI 最新的高效推理模型，提供低延迟和高质量，并支持多模态输入。（$1.1 / 1M tokens · 2025-11-01）
- [`gpt-4o-2024-11-20`](https://doc.tryallapi.com/models/gpt-4o-2024-11-20.html) — GPT-4O 是 OpenAI 最新的语言模型，具有增强的理解和生成能力。它在多个自然语言处理领域表现出色，包括对话生成、文本摘要和信息检索。G…（$2.5 / 1M tokens · 2025-11-01）
- [`gpt-4o-mini-2024-07-18`](https://doc.tryallapi.com/models/gpt-4o-mini-2024-07-18.html) — gpt-4o-mini-2024-07-18。GPT-4o Mini旨在经济实惠且功能强大。它提供128K的上下文窗口，每个请求最多支持16K的…（$0.15 / 1M tokens · 2025-11-01）

### Qwen（45 篇 · 官方价约 1.5 折 · 便宜实惠稳定）

- [`qwen-audio-3.1-asr-flash`](https://doc.tryallapi.com/models/qwen-audio-3.1-asr-flash.html) — Qwen-Audio-3.1-ASR-Flash是一款支持短语音高效识别的大模型，面向高质量、多语种及文化内容转写场景。模型支持多语种与多地区中…（$0.15 / 1M tokens · 2026-12-28）
- [`happywan-prime`](https://doc.tryallapi.com/models/happywan-prime.html) — HappyWan-Prime 是 HappyWan 的高速版视频生成模型，能力与标准版对齐，最多支持70个全模态参考输入，可一次性生成最长45秒…（$0.068 / 秒 · 2026-12-08）
- [`happywan`](https://doc.tryallapi.com/models/happywan.html) — HappyWan 是新一代 all-in-one 视频生成模型，支持最多70个输入的全模态参考，全球首次实现45秒视频一次性直出，支持时段与画面…（$0.05 / 秒 · 2026-12-08）
- [`qwen4-max`](https://doc.tryallapi.com/models/qwen4-max.html) — Qwen4-Max 是通义千问新一代旗舰多模态模型，融合文本生成、图片与视频理解及深度思考能力，适用于编程开发、办公、前端设计与复杂智能体任务。…（$1.5 / 1M tokens · 2026-11-19）
- [`qwen3.8-omni-flash-realtime`](https://doc.tryallapi.com/models/qwen3.8-omni-flash-realtime.html) — Qwen3.8-Omni-Flash-Realtime 通过多种实时协议提供音视频双工交互，面向智能硬件、机器人与实时交互 Agent。支持多通…（$0.23 / 1M tokens · 2026-10-27）
- [`qwen3.8-omni-flash`](https://doc.tryallapi.com/models/qwen3.8-omni-flash.html) — Qwen 新一代原生全模态模型，支持 1M 长序列，可直接输入文本、图像、音频与视频，基于 Qwen3.8-Flash-Next 架构。模型面向…（$0.15 / 1M tokens · 2026-10-27）
- [`wan3.0-video`](https://doc.tryallapi.com/models/wan3.0-video.html) — 万相3.0是 all-in-one 视频生成模型，统一支持参考、编辑、复刻、驱动等多种创作功能，四模态全能参考，最长支持30秒视频生成，可解析文…（$0.05 / 秒 · 2026-09-03）
- [`qwen3.8-max-0902`](https://doc.tryallapi.com/models/qwen3.8-max-0902.html) — 是qwen3.8-max的快照版本。编码深度再突破，可驾驭更复杂的工程级项目与长程自主开发；协作智能体能力显著增强，在多工具调度与端到端交付中表…（$2 / 1M tokens · 2026-09-03）
- [`qwen3.8-flash`](https://doc.tryallapi.com/models/qwen3.8-flash.html) — Qwen3.8-Flash 是千问最新推出的多模态大模型，兼具强大的理解与生成能力和出色的响应速度。模型原生支持百万级上下文窗口，能够一次性处理…（$0.15 / 1M tokens · 2026-08-27）
- [`qwen3.8-max`](https://doc.tryallapi.com/models/qwen3.8-max.html) — 2.4万亿参数MoE旗舰，编程与办公能力全面跃升，可自主编程十数天交付完整项目。胜任法律、金融、设计等数百种专业任务，一次对话端到端交付生产级成…（$2 / 1M tokens · 2026-08-26）
- [`qwen3.8-27b`](https://doc.tryallapi.com/models/qwen3.8-27b.html) — Qwen3.8系列27B原生视觉语言Dense模型，模型效果相较3.6-27B重点提升了文本和视觉模态下的编程和办公场景能力，能更可靠地端到端完…（$0.5 / 1M tokens · 2026-08-26）
- [`happyhorse-1.1-r2v`](https://doc.tryallapi.com/models/happyhorse-1.1-r2v.html) — HappyHorse-1.1-R2V支持参考生视频，进一步提升主体、场景风格与画面一致性的稳定保持。模型最多支持9张参考图片输入，能够更精准理解…（$0.132354 / 秒 · 2026-08-20）
- [`happyhorse-1.1-i2v`](https://doc.tryallapi.com/models/happyhorse-1.1-i2v.html) — HappyHorse-1.1-I2V支持图生视频，进一步提升画面质感、动态表现与跨片段一致性。模型能够更精准地理解输入图像并延续创作意图，在人物…（$0.132354 / 秒 · 2026-08-20）
- [`happyhorse-1.1-t2v`](https://doc.tryallapi.com/models/happyhorse-1.1-t2v.html) — HappyHorse-1.1-T2V支持文生视频，进一步提升文本语义理解、镜头调度与动态生成表现。模型能够更精准地还原创作意图，在人物动作、场景…（$0.132354 / 秒 · 2026-08-20）
- [`qwen-image-3.0`](https://doc.tryallapi.com/models/qwen-image-3.0.html) — 指令理解清晰：支持最大 4.5k token 输入，复杂图文指令一次生成到位。 文字渲染稳定：10px 小字、12 国语言、20+ 字体清晰可辨…（$0.03 / 张 · 2026-08-10）
- [`qwen-image-3.0-pro`](https://doc.tryallapi.com/models/qwen-image-3.0-pro.html) — 内容丰实：支持最大 4.5k token 输入，支持图中图密集信息排版，让报纸、分镜、菜单、试卷等复杂版面一次生成。 细节真实：支持 10px …（$0.04 / 张 · 2026-08-10）
- [`qwen3.7-plus`](https://doc.tryallapi.com/models/qwen3.7-plus.html) — Qwen3.7系列中一种具有成本效益的Plus模型，具备强大的文本能力，全面升级的视觉语言理解，以及完整的编码、工具使用和生产力工作流程的代理能…（$0.4 / 1M tokens · 2026-06-03）
- [`qwen3.7-max`](https://doc.tryallapi.com/models/qwen3.7-max.html) — Qwen 3.7系列中最大、最强大的Max模型，目前提供纯文本模型功能。Qwen 3.7是为代理时代构建的下一代旗舰模型，核心优势在于代理能力的…（$2.5 / 1M tokens · 2026-05-22）
- [`qwen-image-2.0-2026-03-03`](https://doc.tryallapi.com/models/qwen-image-2.0-2026-03-03.html) — Qwen-Image-2.0系列中的加速模型，统一了图像生成和图像编辑。具有专业的文本渲染，支持高达1k的指令令牌，提供更细致的真实感以呈现详细…（$0.029412 / 张 · 2026-05-20）
- [`happyhorse-1.0-video-edit`](https://doc.tryallapi.com/models/happyhorse-1.0-video-edit.html) — HappyHorse-1.0-Video-Edit 支持通过自然语言指令进行视频编辑，最多可使用 5 张参考图像进行视频元素的本地或全局编辑，准…（$0.132354 / 秒 · 2026-05-08）
- [`happyhorse-1.0-t2v`](https://doc.tryallapi.com/models/happyhorse-1.0-t2v.html) — HappyHorse-1.0-T2V 支持文本到视频的生成，具有高度真实的动态场景渲染、对文本语义的精准理解，以及流畅、自然、细节丰富的高质量视…（$0.132354 / 秒 · 2026-05-08）
- [`happyhorse-1.0-r2v`](https://doc.tryallapi.com/models/happyhorse-1.0-r2v.html) — HappyHorse-1.0-R2V 支持更稳定的主题和场景引用的参考视频生成，最多支持 9 张参考图像，精确保留创意意图，以及更强的表现能力。（$0.132354 / 秒 · 2026-05-08）
- [`happyhorse-1.0-i2v`](https://doc.tryallapi.com/models/happyhorse-1.0-i2v.html) — HappyHorse-1.0-I2V 支持图像到视频生成，具有高度真实的动态场景渲染、精确的文本语义理解和高质量的输出，流畅、自然且细节丰富。（$0.132354 / 秒 · 2026-05-08）
- [`qwen3.6-27b`](https://doc.tryallapi.com/models/qwen3.6-27b.html) — Qwen3.6系列27B是一个原生视觉语言密集模型。与3.5-27B相比，它专注于改善代理编码，并进一步增强STEM和推理能力。在视觉方面，它显…（$0.6 / 1M tokens · 2026-04-23）
- [`qwen3.6-35b-a3b`](https://doc.tryallapi.com/models/qwen3.6-35b-a3b.html) — Qwen3.6系列35B-A3B是一个基于混合架构构建的原生视觉语言模型，结合了线性注意力和稀疏MoE，实现了更高的推理效率。与3.5-35B-…（$0.375 / 1M tokens · 2026-04-23）
- [`qwen3.6-plus`](https://doc.tryallapi.com/models/qwen3.6-plus.html) — Qwen3.6 原生视觉-语言 Plus 模型的性能可与当今顶尖前沿模型相媲美，相较于 3.5 系列有显著的质量飞跃。显著的改进包括自主编码、前…（$0.5 / 1M tokens · 2026-04-07）
- [`qwen3.6-plus-2026-04-02`](https://doc.tryallapi.com/models/qwen3.6-plus-2026-04-02.html) — Qwen3.6原生视觉语言Plus模型的性能可与当今顶尖前沿模型相媲美，相较于3.5系列有显著的质量飞跃。显著的改进包括自主编码、前端编程、氛围…（$0.5 / 1M tokens · 2026-04-07）
- [`qwen3.5-122b-a10b`](https://doc.tryallapi.com/models/qwen3.5-122b-a10b.html) — Qwen3.5系列122B-A10B原生视觉-语言模型，基于结合线性注意力和稀疏MoE的混合架构，以提高推理效率。其整体性能仅次于Qwen3.5…（$0.4 / 1M tokens · 2026-03-17）
- [`qwen3.5-27b`](https://doc.tryallapi.com/models/qwen3.5-27b.html) — Qwen3.5系列27B原生视觉语言密集模型，集成线性注意力。快速响应速度，推理吞吐量与整体性能之间的良好平衡。（$0.3 / 1M tokens · 2026-03-17）
- [`qwen3.5-35b-a3b`](https://doc.tryallapi.com/models/qwen3.5-35b-a3b.html) — Qwen3.5系列 35B-A3B 原生视觉-语言模型，基于结合线性注意力和稀疏MoE的混合架构构建，实现更高的推理效率。其整体性能接近Qwen…（$0.25 / 1M tokens · 2026-03-17）
- [`qwen3.5-397b-a17b`](https://doc.tryallapi.com/models/qwen3.5-397b-a17b.html) — Qwen3.5 397B-A17B 本地视觉-语言模型，基于结合线性注意力和稀疏 MoE 的混合架构，提供更高的推理效率。它在语言理解、逻辑推理…（$0.6 / 1M tokens · 2026-02-19）
- [`qwen3.5-plus`](https://doc.tryallapi.com/models/qwen3.5-plus.html) — Qwen3.5 原生视觉语言增强模型，基于结合线性注意力和稀疏 MoE 的混合架构，提供更高的推理效率。在多个基准测试中，3.5 系列与当前顶尖…（$0.4 / 1M tokens · 2026-02-19）
- [`qwen3.5-plus-2026-02-15`](https://doc.tryallapi.com/models/qwen3.5-plus-2026-02-15.html) — Qwen3.5 原生视觉-语言增强模型，基于混合架构，结合线性注意力与稀疏 MoE，以提高推理效率。在多个基准测试中，3.5 系列与当今顶尖前沿…（$0.4 / 1M tokens · 2026-02-19）
- [`qwen3-rerank`](https://doc.tryallapi.com/models/qwen3-rerank.html) — 一个基于 Qwen LLM 基础训练的文本重排序模型。它对输入查询与候选文档的相关性进行排名，支持 100 多种语言和长文本输入，适用于文本检索…（$0.1 / 1M tokens · 2026-01-15）
- [`qwen-image-max-2025-12-30`](https://doc.tryallapi.com/models/qwen-image-max-2025-12-30.html) — Qwen图像生成Max系列在各种生成任务中提供出色的结果。与Plus系列相比，它显著减少了AI生成图像的人工痕迹，增强了现实感，呈现出更逼真的人…（$0.075 / 次 · 2026-01-12）
- [`z-image-turbo`](https://doc.tryallapi.com/models/z-image-turbo.html) — Z-Image-Turbo 是一个高效的图像生成模型，在人工分析基准测试中排名第一，属于开源文本到图像模型。它仅使用 60 亿个参数和 8 步推…（$0.015 / 次 · 2026-01-10）
- [`qwen-image-max`](https://doc.tryallapi.com/models/qwen-image-max.html) — Qwen图像生成Max系列在广泛的生成任务中提供卓越的结果。与Plus系列相比，它显著减少了AI生成图像的人工痕迹，通过更逼真的人类纹理、更细腻…（$0.075 / 次 · 2026-01-10）
- [`qwen-plus-character`](https://doc.tryallapi.com/models/qwen-plus-character.html) — Qwen系列中的角色扮演模型。此动态更新版本针对拟人角色扮演进行了优化，增强了遵循特定角色指令、推进对话主题和同理心倾听的能力。支持个性化角色的…（$0.5 / 1M tokens · 2026-01-09）
- [`qwen-plus-2025-12-01`](https://doc.tryallapi.com/models/qwen-plus-2025-12-01.html) — 这是2025年12月1日的快照。与7月28日的快照相比，推理能力有所提高；代理能力和多轮工具调用进一步增强；在主观创意任务上的表现更好。支持1M…（$0.4 / 1M tokens · 2025-12-29）
- [`qwen-flash`](https://doc.tryallapi.com/models/qwen-flash.html) — Qwen3系列Flash模型有效地融合了思考和非思考模式，可以在对话中切换。擅长复杂推理任务，指令遵循和文本理解显著提高。支持1M上下文长度，基…（$0.05 / 1M tokens · 2025-12-15）
- [`qwen-plus`](https://doc.tryallapi.com/models/qwen-plus.html) — Qwen 大规模语言模型，支持中文、英文及其他语言。适用于文本创作、文本处理、编码辅助、翻译和对话模拟。（$0.4 / 1M tokens · 2025-11-01）
- [`qwen3-vl-plus`](https://doc.tryallapi.com/models/qwen3-vl-plus.html) — Qwen VL 是一个具有视觉（图像）理解的文本生成模型。除了 OCR，它还可以对图像进行总结和推理——例如，从照片中提取产品属性或根据图表解决…（$0.2 / 1M tokens · 2025-11-01）
- [`wan2.5-i2v-preview`](https://doc.tryallapi.com/models/wan2.5-i2v-preview.html) — wan2.5-i2v-preview 是阿里云百联提供的 AI 模型。（$0.143353 / 秒 · 2025-11-01）
- [`qwen-max`](https://doc.tryallapi.com/models/qwen-max.html) — 公共云版本。Qwen表现最佳的模型，旨在处理复杂的多步骤任务。一个拥有千亿参数的大型语言模型，支持中文、英文及其他语言。非常适合文本创作、文本处…（$1.6 / 1M tokens · 2025-11-01）
- [`qwq-32b`](https://doc.tryallapi.com/models/qwq-32b.html) — 开源 QwQ。一个基于 Qwen2.5-32B 训练的 QwQ 推理模型，通过强化学习显著增强推理能力。核心基准测试在数学和编码（AIME 24…（$2 / 1M tokens · 2025-11-01）

### Google（26 篇 · 国内直连 · 免魔法免翻墙）

- [`omni-1.2-flash`](https://doc.tryallapi.com/models/omni-1.2-flash.html) — Gemini多模态视频模型，支持视频编辑，速度快成本低（$0.08 / 秒 · 2026-12-23）
- [`gemini-helium`](https://doc.tryallapi.com/models/gemini-helium.html) — 一流智能，兼顾速度与效率，适配高并发业务、并行子智能体以及各类复杂日常任务；统一支持 100 万 token 上下文窗口，提供五档可配置思考强度…（$1.5 / 1M tokens · 2026-12-19）
- [`gemini-nano-banana-3`](https://doc.tryallapi.com/models/gemini-nano-banana-3.html) — 一个图像生成和对话编辑模型，具有原生 alpha 透明度、图层分解、对象分割、基于搜索的生成，以及在 1K、2K、4K 和 8K 分辨率下可配置…（$0.12923 / 张 · 2026-12-09）
- [`gemini-4-neon`](https://doc.tryallapi.com/models/gemini-4-neon.html) — 该模型具备前沿级智能能力，可在复杂软件工程、知识工作与科研工作流中快速完成端到端任务；搭载统一的 100 万 Token 上下文窗口，支持最高 …（$3 / 1M tokens · 2026-11-19）
- [`gemini-4-hydrogen`](https://doc.tryallapi.com/models/gemini-4-hydrogen.html) — 为所有人带来前沿智能，满足日常编码与智能代理工作流对速度和效率的需求，支持共享 100 万上下文窗口，最高输出可达 100 万 token（$1.5 / 1M tokens · 2026-11-13）
- [`gemini-4-carbon`](https://doc.tryallapi.com/models/gemini-4-carbon.html) — Gemini 4 Carbon（gemini-4-carbon）是我们推理能力最强的模型，专为复杂软件工程、数学与科学问题求解、高事实准确性、自…（$4 / 1M tokens · 2026-11-11）
- [`gemini-3.8-flash-tts`](https://doc.tryallapi.com/models/gemini-3.8-flash-tts.html) — 我们 3.8 版 Flash 文本转语音音频模型专为专业级声音保真、富有表现力的演绎和长时间稳定性而设计。（$1 / 1M tokens · 2026-10-10）
- [`gemini-nano-banana-2.1`](https://doc.tryallapi.com/models/gemini-nano-banana-2.1.html) — Nano Banana 2（Gemini 3.1 Flash Image）的更新，旨在实现高效的图像生成和对话编辑，具有更好的视觉质量、多轮角色…（$0.12923 / 张 · 2026-10-07）
- [`gemini-3.8-flash`](https://doc.tryallapi.com/models/gemini-3.8-flash.html) — Gemini-3.8-Flash 是通用可用性 (GA) 的旗舰多模态模型，旨在用于代码开发和 AI 代理场景。它支持可配置的推理深度，提供百万…（$1.5 / 1M tokens · 2026-09-03）
- [`gemini-3.5-flash-lite`](https://doc.tryallapi.com/models/gemini-3.5-flash-lite.html) — Gemini 3.5 Flash-Lite 是一种具有成本效益的多模态模型，能够低成本执行子代理任务和文档解析。该模型支持文本、图像、视频、音频…（$0.3 / 1M tokens · 2026-08-26）
- [`gemini-3.7-flash`](https://doc.tryallapi.com/models/gemini-3.7-flash.html) — gemini‑3.7‑flash为 GA 正式可用的多模态主力模型，面向代码开发与 AI 智能体场景，支持可配置思考深度，具备百万 Token …（$1.5 / 1M tokens · 2026-08-26）
- [`gemini-3.1-flash-lite-image`](https://doc.tryallapi.com/models/gemini-3.1-flash-lite-image.html) — Nano Banana Lite 旨在成为图片生成系列中的效率专家，提供超低延迟且经济实惠的图片生成和修改功能。仅支持1k图像生成（$0.12923 / 次 · 2026-07-28）
- [`gemini-3.1-flash-image`](https://doc.tryallapi.com/models/gemini-3.1-flash-image.html) — Nano Banana 2 提供高质量的图像生成和对话编辑，价格具有竞争力，延迟低。它是 Gemini 3.1 Pro Image 的高效版本，…（$0.1655 / 张 · 2026-06-10）
- [`gemini-3-pro-image`](https://doc.tryallapi.com/models/gemini-3-pro-image.html) — Nano Banana Pro 是一个以推理为驱动的精确引擎，适用于专业级图像编辑和生成，提供工作室级的准确性和高级创意控制。最适合复杂的图形设…（$0.33 / 张 · 2026-06-10）
- [`gemini-3.5-flash`](https://doc.tryallapi.com/models/gemini-3.5-flash.html) — Gemini 3.5 Flash 现在已正式发布，具有稳定的性能，适合大规模生产。作为我们最智能的 Flash 模型，它在代理执行、编码和长时间…（$1.5 / 1M tokens · 2026-05-20）
- [`gemini-3.1-flash-lite`](https://doc.tryallapi.com/models/gemini-3.1-flash-lite.html) — 谷歌最具性价比的模型，优化用于高容量代理任务、翻译和简单数据处理。（$0.25 / 1M tokens · 2026-05-09）
- [`gemini-3.1-flash-tts-preview`](https://doc.tryallapi.com/models/gemini-3.1-flash-tts-preview.html) — gemini-3.1-flash-tts-preview 是一个为成本效益、低延迟和可控语音生成优化的文本到语音音频模型。（$1 / 1M tokens · 2026-04-23）
- [`gemini-3.1-flash-lite-preview`](https://doc.tryallapi.com/models/gemini-3.1-flash-lite-preview.html) — 我们最具成本效益的多模态模型，提供针对高频、轻量级任务的最快性能。Gemini 3.1 Flash-Lite 最适合高容量的代理工作负载、简单的…（$0.25 / 1M tokens · 2026-03-04）
- [`gemini-3.1-flash-image-preview`](https://doc.tryallapi.com/models/gemini-3.1-flash-image-preview.html) — Nano Banana 2 提供高质量的图像生成和对话编辑，价格适中，延迟低。（$0.1655 / 张 · 2026-02-27）
- [`gemini-3.1-pro-preview`](https://doc.tryallapi.com/models/gemini-3.1-pro-preview.html) — Gemini 3.1 是谷歌迄今为止最智能的模型系列，基于先进的推理。它旨在通过掌握自主工作流程、自主编码和复杂的多模态任务，将任何想法变为现实…（$2 / 1M tokens · 2026-02-20）
- [`gemini-3-flash-preview`](https://doc.tryallapi.com/models/gemini-3-flash-preview.html) — gemini-3-flash-preview 是我们最智能的模型，结合了速度与前沿智能，并具备出色的搜索和基础能力。（$0.5 / 1M tokens · 2025-12-18）
- [`gemini-3-pro-image-preview`](https://doc.tryallapi.com/models/gemini-3-pro-image-preview.html) — Nano Banana Pro 是 Google Gemini 系列下一代 AI 图像生成和编辑模型，是 Gemini 2.5 Flash Im…（$0.33 / 张 · 2025-11-21）
- [`gemini-3-pro-preview`](https://doc.tryallapi.com/models/gemini-3-pro-preview.html) — Gemini 3 是谷歌迄今为止最智能的模型系列，基于先进的推理能力。它旨在通过掌握代理工作流程、自主编码和复杂的多模态任务，将任何想法变为现实…（$2 / 1M tokens · 2025-11-19）
- [`gemini-flash-latest`](https://doc.tryallapi.com/models/gemini-flash-latest.html) — Gemini Flash 最新版是由 google-vertex 提供的 AI 模型。支持开启或关闭思考模式。（$0.75 / 1M tokens · 2025-11-01）
- [`gemini-2.5-flash-image`](https://doc.tryallapi.com/models/gemini-2.5-flash-image.html) — 我们的标准模型，升级了图像生成和对话多轮编辑，优化了快速创意工作流程。（$0.15 / 次 · 2025-11-01）
- [`gemini-flash-lite-latest`](https://doc.tryallapi.com/models/gemini-flash-lite-latest.html) — 正式别名为 gemini-2.5-flash-lite-preview-09-2025，具有可控思维。（$0.3 / 1M tokens · 2025-11-01）

### Doubao（24 篇 · 官方价约 1.5 折 · 便宜实惠稳定）

- [`seed-audio-1.0`](https://doc.tryallapi.com/models/seed-audio-1.0.html) — 豆包音频生成模型，支持文生音频和参考音频生成，单次最长 120 秒，按输出音频时长计费。（$0.15 / minute · 2026-12-28）
- [`doubao-seed-audio-1-5-261128`](https://doc.tryallapi.com/models/doubao-seed-audio-1-5-261128.html) — 豆包音频生成模型，支持文生音频、参考音频或视频生成、视频翻配和音频分轨，按输出音频时长计费。（$0.05 / minute · 2026-12-28）
- [`doubao-seedance-2-6-flash-261215`](https://doc.tryallapi.com/models/doubao-seedance-2-6-flash-261215.html) — 豆包视频生成模型家族中面向高频、批量生产场景的轻量级成员，延续 Seedance 2.6 的多模态参考、视频编辑与指令遵循能力，支持 4–30 …（$4.7 / 1M tokens · 2026-12-25）
- [`doubao-seedance-2-6-261215`](https://doc.tryallapi.com/models/doubao-seedance-2-6-261215.html) — Seedance 2.6 是豆包大模型团队推出的新一代旗舰视频生成模型，已迈入“真 4K、原生音、强编辑、久续航”的全能创作新阶段。（$11.7 / 1M tokens · 2026-12-22）
- [`doubao-seedance-2-5-flash-261115`](https://doc.tryallapi.com/models/doubao-seedance-2-5-flash-261115.html) — Seedance 2.5 flash (doubao-seedance-2-5-flash-261115) 是字节跳动豆包推出的高效多模态视频生…（$7 / 1M tokens · 2026-11-19）
- [`doubao-seedream-5-5-261028`](https://doc.tryallapi.com/models/doubao-seedream-5-5-261028.html) — Doubao Seedream 5.5（以下简称 Seedream 5.5）支持文生图、单图生图和多参考图生图，并进一步增强多轮编辑一致性、原生…（$0.02 / 张 · 2026-11-18）
- [`doubao-seedance-2-0-mini-260615`](https://doc.tryallapi.com/models/doubao-seedance-2-0-mini-260615.html) — Seedance 2.0 mini 是面向更广泛视频生成需求推出的新一代高性价比视频生成模型。在保持竞争力效果的同时，将视频生成能力带入更低门槛…（$3.5 / 1M tokens · 2026-09-28）
- [`doubao-seed-2-1-pro-260915`](https://doc.tryallapi.com/models/doubao-seed-2-1-pro-260915.html) — 增强 Agent 执行能力与多模态理解。模型能够持续推进复杂任务、协同并验收异步子任务，将图片、视频和页面理解用于推理判断与实际操作，让深度调研…（$0.9 / 1M tokens · 2026-09-20）
- [`doubao-seedance-2-5-260628`](https://doc.tryallapi.com/models/doubao-seedance-2-5-260628.html) — Seedance 2.5 是豆包大模型团队推出的新一代多模态视频创作模型，已迈入“长叙事、强参考、准编辑、多语言”的工业级新阶段。注意Seeda…（$10.7 / 1M tokens · 2026-09-04）
- [`doubao-seed-2-1-pro-260628`](https://doc.tryallapi.com/models/doubao-seed-2-1-pro-260628.html) — 迈向生产级智能的新一代大模型，全面升级 Coding、Agent 与多模态能力，以更强的自主规划、长链路执行和动态修复能力，胜任企业真实复杂任务…（$0.9 / 1M tokens · 2026-08-26）
- [`doubao-seedream-5-0-pro-260628`](https://doc.tryallapi.com/models/doubao-seedream-5-0-pro-260628.html) — DouBao-Seedream-5-0-pro-260628 是字节跳动最新的图像创作模型，能够精准解析复杂指令和视觉内容。它具有增强的世界知识…（$0.04413 / 张 · 2026-07-31）
- [`doubao-seedance-2-0-fast-260128`](https://doc.tryallapi.com/models/doubao-seedance-2-0-fast-260128.html) — Seedance 2.0 fast是豆包大模型团队推出的新一代多模态视频创作模型，它继承了Seedance 2.0模型的核心功能和优势，生成速度…（$5.6 / 1M tokens · 2026-07-29）
- [`doubao-seedance-2-0-260128`](https://doc.tryallapi.com/models/doubao-seedance-2-0-260128.html) — 豆包大模型团队推出的新一代专业级多模态创作视频模型 Seedance 2.0，支持图像、视频、音频等多模态作为参考输入生成视频，还具备视频编辑、…（$7 / 1M tokens · 2026-07-29）
- [`doubao-seed-2-1-turbo-260628`](https://doc.tryallapi.com/models/doubao-seed-2-1-turbo-260628.html) — Doubao-Seed-2.1 是面向 Coding 和 Agent 时代打造的新一代大模型，提供 Pro 和 Turbo 两个版本，分别面向高…（$0.45 / 1M tokens · 2026-07-27）
- [`doubao-seed-2-0-lite-260428`](https://doc.tryallapi.com/models/doubao-seed-2-0-lite-260428.html) — 豆宝家族中的第一个全模态理解模型，支持视频、图像、音频和文本的原生统一理解，具备升级的代理、编码和图形用户界面功能。（$0.09 / 1M tokens · 2026-05-07）
- [`doubao-seed-2-0-pro-260215`](https://doc.tryallapi.com/models/doubao-seed-2-0-pro-260215.html) — Doubao-Seed-2.0-pro 是一款旗舰级通用模型，旨在应对代理时代的复杂推理和长期任务执行。它强调多模态理解、长上下文推理、结构化生…（$0.48 / 1M tokens · 2026-04-02）
- [`doubao-seed-2-0-lite-260215`](https://doc.tryallapi.com/models/doubao-seed-2-0-lite-260215.html) — Doubao-Seed-2.0-lite 是一个适用于高频企业场景的平衡模型，在性能与成本之间进行权衡。它在整体能力上超越了上一代 Doubao…（$0.09 / 1M tokens · 2026-04-02）
- [`doubao-seed-2-0-code-preview-260215`](https://doc.tryallapi.com/models/doubao-seed-2-0-code-preview-260215.html) — Doubao-Seed-2.0-Code 针对企业级编程需求进行了优化。基于 Seed 2.0 强大的 Agent 和 VLM 能力，它显著提升…（$0.48 / 1M tokens · 2026-04-02）
- [`doubao-seedream-5-0-260128`](https://doc.tryallapi.com/models/doubao-seedream-5-0-260128.html) — Doubao-Seedream-5.0-lite 是字节跳动最新的图像创作模型，能够精确解析复杂的指令和视觉内容。它具有增强的世界知识广度、参考…（$0.033 / 张 · 2026-02-26）
- [`doubao-seed-1-8-251228`](https://doc.tryallapi.com/models/doubao-seed-1-8-251228.html) — doubao-seed-1.8 提供更强的多模态理解和代理能力，在许多复杂的现实任务中实现卓越表现，进一步帮助企业创造价值。（$0.12 / 1M tokens · 2026-01-06）
- [`doubao-seedream-4-5-251128`](https://doc.tryallapi.com/models/doubao-seedream-4-5-251128.html) — Seedream 4.5 原生支持文本、单图像和多图像输入，能够实现主题一致的多图像融合创作、图像编辑和图像序列生成——使图像创作更加自由和可控…（$0.0375 / 张 · 2025-12-26）
- [`doubao-seed-1-6-250615`](https://doc.tryallapi.com/models/doubao-seed-1-6-250615.html) — 一个多功能的全能模型，是中国首个支持256K上下文和思考能力的模型。具有深度思考、多模态理解和图形用户界面操作的特点。用户可以根据需要灵活启用或…（$0.12 / 1M tokens · 2025-11-01）
- [`doubao-seedream-4-0-250828`](https://doc.tryallapi.com/models/doubao-seedream-4-0-250828.html) — Seedream 4.0 是字节跳动推出的多模态图像生成模型。在统一框架内，它集成了文本到图像、图像编辑和多图像合成：每次输入最多接受 10 张…（$0.03 / 张 · 2025-11-01）
- [`doubao-seedream-3-0-t2i-250415`](https://doc.tryallapi.com/models/doubao-seedream-3-0-t2i-250415.html) — Seedream 3.0 是一个支持中文和英文的双语图像生成基础模型，具有原生高分辨率支持。其整体能力与 GPT-4o 相当，位于全球顶尖水平。…（$0.015 / 次 · 2025-11-01）

### Kling（18 篇 · 官方价约 1.5 折 · 便宜实惠稳定）

- [`kling-video-v4.5-preview`](https://doc.tryallapi.com/models/kling-video-v4.5-preview.html) — Kling 4.5 Preview 是快手可灵 AI 于 2026 年 12 月 14 日发布的最新视频生成模型，支持单次直出 3～45 秒、音…（$0.066 / 秒 · 2026-12-23）
- [`kling-image-v4`](https://doc.tryallapi.com/models/kling-image-v4.html) — 专业旗舰生图模型，原生支持 2K / 4K / 8K 输出，大幅提升画面真实感、材质光影、文字渲染与主体一致性；支持文生图、图生图、多参考图、系…（$0.063 / 张 · 2026-12-14）
- [`kling-video-v4-flash`](https://doc.tryallapi.com/models/kling-video-v4-flash.html) — Kling 4.0 Flash，快手可灵 Kling 4.0 系列的轻量版视频生成模型，面向高频创作场景，主打生成速度与性价比。支持文生视频、图…（$0.094 / 秒 · 2026-11-12）
- [`kling-video-v4`](https://doc.tryallapi.com/models/kling-video-v4.html) — 快手可灵新一代视频生成模型，主打真实、可控、专业。重点攻克大幅度动态与复杂运镜，高速运动、跟拍、环绕等镜头下画面稳定连贯；单次原生生成 3–30…（$0.157 / 秒 · 2026-10-30）
- [`kling-3.0-turbo`](https://doc.tryallapi.com/models/kling-3.0-turbo.html) — Kling-3.0-Turbo 是快手可灵推出的轻量化极速视频生成模型，在保障人物动作稳定连贯的前提下大幅提升出片速度，降低调用成本，适合大批量…（$0.117648 / 秒 · 2026-08-06）
- [`kling-advanced-custom-elements`](https://doc.tryallapi.com/models/kling-advanced-custom-elements.html) — Kling官方主题创建服务已升级到新版本（支持3秒–8秒）。（$0.0014706 / 次 · 2026-04-02）
- [`kling-custom-elements`](https://doc.tryallapi.com/models/kling-custom-elements.html) — Kling的创建主题功能（支持3秒到8秒）。（$0.0014706 / 次 · 2026-01-09）
- [`kling-omni-video`](https://doc.tryallapi.com/models/kling-omni-video.html) — Kling O1 采用多模态视觉语言 (MVL) 哲学，使用自然语言作为语义基础，结合视频、图像和主题等多模态描述，以准确理解您的意图——使操作…（$0.088236 / 秒 · 2026-01-09）
- [`kling-motion-control`](https://doc.tryallapi.com/models/kling-motion-control.html) — Kling 2.6 动态控制 AI 动作转移技术 — 真实动作，精确控制。将参考视频中的精确动作转移到静态角色图像上。一次性生成最长 30 秒的…（$0.07355 / 秒 · 2026-01-08）
- [`kling-custom-voices`](https://doc.tryallapi.com/models/kling-custom-voices.html) — 一个自定义语音创建模型，允许用户通过上传音频文件或使用现有视频中的音频来创建个性化的语音档案。创建的自定义语音可以用于后续的文本转语音合成、配音…（$0.007353 / 次 · 2025-12-18）
- [`kling-audio`](https://doc.tryallapi.com/models/kling-audio.html) — 一个支持文本到音效和视频配音的AI音频生成模型。根据文本描述生成音效或自动为视频配音。适用于声音设计和视频后期制作。（$0.007353 / 次 · 2025-12-18）
- [`kling-advanced-lip-sync`](https://doc.tryallapi.com/models/kling-advanced-lip-sync.html) — 一个先进的唇动同步模型，具有面部检测和唇动同步能力。提供高精度的唇同步，实现自然、真实的语音。面部检测按调用计费；唇动同步按5秒单位计费。（$0.07353 / 5_seconds · 2025-12-18）
- [`kling-multi-elements`](https://doc.tryallapi.com/models/kling-multi-elements.html) — 一种多元素合成模型，智能地在视频中混合多个元素，以实现复杂的创意制作。专为需要多层次、多元素合成的高级视频创作而设计。（$0.44118 / 次 · 2025-12-18）
- [`kling-avatar-image2video`](https://doc.tryallapi.com/models/kling-avatar-image2video.html) — 一个数字化头像视频生成模型，将静态肖像图像转换为动态对话视频。支持标准（std）和高质量（pro）模式，按秒计费。适用于虚拟主持人、视频配音和数…（$0.058824 / 秒 · 2025-12-18）
- [`kling-image-recognize`](https://doc.tryallapi.com/models/kling-image-recognize.html) — 一个智能图像识别模型，分析和识别上传图像中的内容，提取关键信息、对象、场景和其他元素。（$0.014706 / 次 · 2025-12-18）
- [`kling-effects`](https://doc.tryallapi.com/models/kling-effects.html) — Kling AI 特效中心提供 136 种以上创意视频特效，包括节日主题、动态特效和风格迁移。定价根据场景而异，每次使用从 1 到 7 人民币不…（$0.14706 / 次 · 2025-11-01）
- [`kling-image`](https://doc.tryallapi.com/models/kling-image.html) — 支持文本到图像、图像到图像、多参考图像生成和图像编辑的AI图像生成模型。提供多个版本，包括Image-O1和V1.0到V2.1，适用于创意设计和…（$0.0058824 / 张 · 2025-11-01）
- [`kling-video`](https://doc.tryallapi.com/models/kling-video.html) — 支持文本到视频、图像到视频和视频续播的AI视频生成模型。提供多个版本，包括Video-O1和V1.0至V2.6，具有标准（std）和高质量（pr…（$0.14706 / 次 · 2025-11-01）

### Anthropic（15 篇 · 国内直连 · 免魔法免翻墙）

- [`claude-sonnet-5-6`](https://doc.tryallapi.com/models/claude-sonnet-5-6.html) — Claude Sonnet 5.6 专为范围明确的编码、智能体和企业工作负载而构建。典型用途包括错误修复、针对性代码生成、数据分析、内容创作、视…（$2 / 1M tokens · 2026-12-22）
- [`claude-opus-5-6`](https://doc.tryallapi.com/models/claude-opus-5-6.html) — claude-opus-5-6 专为长时间运行的 “agentic coding”（智能体编码）和知识工作而构建，是大多数工作负载的首选模型。典…（$4 / 1M tokens · 2026-12-22）
- [`claude-fable-5-2`](https://doc.tryallapi.com/models/claude-fable-5-2.html) — Claude Fable 5.2 专为高难度推理与长周期智能体任务打造。典型适用场景包括持续数小时的智能体会话、多步骤深度调研，以及可直接输出成…（$8 / 1M tokens · 2026-11-10）
- [`claude-haiku-5-5`](https://doc.tryallapi.com/models/claude-haiku-5-5.html) — Claude Haiku 5.5 是 Anthropic 5.5 系列里速度最快、成本最低的轻量模型，上下文 1M token，支持自适应思考与…（$0.1 / 1M tokens · 2026-10-08）
- [`claude-sonnet-5-5`](https://doc.tryallapi.com/models/claude-sonnet-5-5.html) — Claude Sonnet 5.5 是 Anthropic 兼顾速度、成本与能力的多模态商用模型，擅长文档、代码、Agent 自动化与图文分析。…（$2 / 1M tokens · 2026-09-29）
- [`claude-opus-5-5`](https://doc.tryallapi.com/models/claude-opus-5-5.html) — claude-opus-5-5 是 Anthropic 全新旗舰大模型，拥有百万级上下文，自适应思考不可关闭，Agent 与代码能力突出，速度更…（$4 / 1M tokens · 2026-09-23）
- [`claude-fable-5-1`](https://doc.tryallapi.com/models/claude-fable-5-1.html) — Claude Fable 5.1 是 Anthropic 于 2026‑09‑01 推出的旗舰前沿大模型，主打长周期 Agent 智能体、复杂编…（$10 / 1M tokens · 2026-09-02）
- [`claude-sonnet-5`](https://doc.tryallapi.com/models/claude-sonnet-5.html) — Claude Sonnet 5 配备了默认的 100 万标记上下文窗口（100 万标记既是其默认值也是最大容量；没有更小上下文限制的变体可用）。…（$2 / 1M tokens · 2026-08-26）
- [`claude-opus-5`](https://doc.tryallapi.com/models/claude-opus-5.html) — Claude Opus 5，Claude Max 的默认模型，也是 Claude Pro 最强大的模型，是一个深思熟虑、积极主动、成本效益高的代…（$5 / 1M tokens · 2026-08-26）
- [`claude-fable-5`](https://doc.tryallapi.com/models/claude-fable-5.html) — Claude‑fable‑5 是来自 Anthropic 的一款公开可用的高性能大型语言模型，具有超长上下文、多模态理解、复杂推理和企业级知识工…（$10 / 1M tokens · 2026-06-10）
- [`claude-opus-4-8`](https://doc.tryallapi.com/models/claude-opus-4-8.html) — claude-opus-4-8 是 Anthropic 最强大的模型，适用于持续、复杂的长时间工作。非常适合处理大型项目、构建代理或任何需要高自…（$5 / 1M tokens · 2026-05-29）
- [`claude-opus-4-7`](https://doc.tryallapi.com/models/claude-opus-4-7.html) — Claude Opus 4.7 支持 1M 令牌上下文窗口，128K 最大输出令牌，自适应思维，以及与 Claude Opus 4.6 相同的工…（$5 / 1M tokens · 2026-04-16）
- [`claude-sonnet-4-6`](https://doc.tryallapi.com/models/claude-sonnet-4-6.html) — Claude Sonnet 4.6 提供前沿智能，专为编码、代理工作流程和企业用例而设计。(温馨提示 claude 在走 chat 格式时不易触…（$3 / 1M tokens · 2026-02-18）
- [`claude-opus-4-6`](https://doc.tryallapi.com/models/claude-opus-4-6.html) — Claude Opus 4.6 是 Anthropic 最新的旗舰 AI 模型，在专业任务处理、长文本理解和多代理协作方面取得了重大进展。(温馨…（$5 / 1M tokens · 2026-02-06）
- [`claude-haiku-4-5-20251001`](https://doc.tryallapi.com/models/claude-haiku-4-5-20251001.html) — Claude Haiku 4.5 是最快且最具成本效益的模型，在编码、计算机使用和代理任务上与 Sonnet 4 相匹配。(温馨提示 claud…（$1 / 1M tokens · 2025-11-01）

### Minimax（14 篇 · 官方价约 1.5 折 · 便宜实惠稳定）

- [`MiniMax-M4`](https://doc.tryallapi.com/models/MiniMax-M4.html) — 2.74T 总参数原生多模态开源旗舰模型，支持 1M 上下文，长程编码能力全面进阶（$0.8 / 1M tokens · 2026-12-04）
- [`minimax-h3-z`](https://doc.tryallapi.com/models/minimax-h3-z.html) — minimax-h3-z 是一个通用型多模态视频生成模型。它支持文本、图像、视频和音频作为输入，可通过提示词结合首帧、尾帧、参考图、参考视频和参…（$0.0495 / 秒 · 2026-11-18）
- [`MiniMax-M3.1-Flash`](https://doc.tryallapi.com/models/MiniMax-M3.1-Flash.html) — 原生多模态、1M 上下文的 Frontier Coding 模型，思考深度可调（$0.15 / 1M tokens · 2026-10-22）
- [`MiniMax-H3`](https://doc.tryallapi.com/models/MiniMax-H3.html) — MiniMax H3 是一个通用型全模态生成系统。它能够统一理解由文本、图像、视频和音频构成的多模态上下文，可生成768p和 2K 分辨率、最长…（$0.08 / 秒 · 2026-10-09）
- [`MiniMax-M3`](https://doc.tryallapi.com/models/MiniMax-M3.html) — 最新的M系列语言模型，适合代理推理、工具调用、编码和长上下文任务。（$0.3 / 1M tokens · 2026-06-01）
- [`MiniMax-Voice-Design`](https://doc.tryallapi.com/models/MiniMax-Voice-Design.html) — 海洛语音音色设计。（$0.29412 / 10k_chars · 2026-04-17）
- [`speech-2.8-turbo`](https://doc.tryallapi.com/models/speech-2.8-turbo.html) — 下一代语音Turbo模型，具有超快响应和生动自然的表达。（$0.29412 / 10k_chars · 2026-03-26）
- [`speech-2.8-hd`](https://doc.tryallapi.com/models/speech-2.8-hd.html) — 下一代语音高清模型，精确再现现实世界的音调细微差别，并显著提高语音相似度。（$0.51471 / 10k_chars · 2026-03-26）
- [`MiniMax-M2.7`](https://doc.tryallapi.com/models/MiniMax-M2.7.html) — MiniMax-M2.7 在生产力场景中，包括编码、工具使用和搜索，以及办公应用，达成或设定了新的行业 SOTA。（$0.3 / 1M tokens · 2026-03-22）
- [`speech-2.6-hd`](https://doc.tryallapi.com/models/speech-2.6-hd.html) — MiniMax语音大型模型智能地从上下文中预测情感和语调，以生成超自然、高保真、个性化的声音。它在社交、播客、有声书、新闻、教育和数字人场景中表…（$0.51471 / 10k_chars · 2026-02-27）
- [`speech-2.6-turbo`](https://doc.tryallapi.com/models/speech-2.6-turbo.html) — MiniMax语音大型模型智能地从上下文中预测情感和语调，以生成超自然、高保真、个性化的声音。它在社交、播客、有声书、新闻、教育和数字人类场景中…（$0.29412 / 10k_chars · 2026-02-27）
- [`speech-02-turbo`](https://doc.tryallapi.com/models/speech-02-turbo.html) — MiniMax语音大模型智能地从上下文中预测情感和语调，以生成超自然、高保真、个性化的声音。它在社交、播客、有声书、新闻、教育和数字人场景中表现…（$0.29412 / 10k_chars · 2026-02-27）
- [`speech-02-hd`](https://doc.tryallapi.com/models/speech-02-hd.html) — MiniMax语音大模型智能地从上下文中预测情感和语调，以生成超自然、高保真、个性化的声音。它在社交、播客、有声书、新闻、教育和数字人场景中表现…（$0.51471 / 10k_chars · 2026-02-26）
- [`MiniMax-M2.5`](https://doc.tryallapi.com/models/MiniMax-M2.5.html) — MiniMax-M2.5 在编码、工具调用、搜索和办公任务等生产力场景中实现或设定了新的行业 SOTA。（$0.3 / 1M tokens · 2026-02-25）

### Midjourney（13 篇 · 国内直连 · 免魔法免翻墙）

- [`mj_custom_zoom`](https://doc.tryallapi.com/models/mj_custom_zoom.html) — Midjourney 自定义缩放。（按分组计费 · 2025-11-01）
- [`mj_imagine`](https://doc.tryallapi.com/models/mj_imagine.html) — Midjourney 想象模式。（$0.3 / 次 · 2025-11-01）
- [`mj_high_variation`](https://doc.tryallapi.com/models/mj_high_variation.html) — Midjourney 高变体模式（$0.3 / 次 · 2025-11-01）
- [`mj_low_variation`](https://doc.tryallapi.com/models/mj_low_variation.html) — Midjourney 低变体模式。（$0.3 / 次 · 2025-11-01）
- [`mj_upscale`](https://doc.tryallapi.com/models/mj_upscale.html) — Midjourney 放大模式（$0.15 / 次 · 2025-11-01）
- [`mj_reroll`](https://doc.tryallapi.com/models/mj_reroll.html) — Midjourney 重新生成（$0.3 / 次 · 2025-11-01）
- [`mj_blend`](https://doc.tryallapi.com/models/mj_blend.html) — Midjourney 混合模式。（$0.3 / 次 · 2025-11-01）
- [`mj_modal`](https://doc.tryallapi.com/models/mj_modal.html) — Midjourney 模态模式。（$0.3 / 次 · 2025-11-01）
- [`mj_upload`](https://doc.tryallapi.com/models/mj_upload.html) — Midjourney 上传服务。（$0.003 / 次 · 2025-11-01）
- [`mj_inpaint`](https://doc.tryallapi.com/models/mj_inpaint.html) — Midjourney 修复。（按分组计费 · 2025-11-01）
- [`mj_variation`](https://doc.tryallapi.com/models/mj_variation.html) — Midjourney 变体模式。（$0.3 / 次 · 2025-11-01）
- [`mj_zoom`](https://doc.tryallapi.com/models/mj_zoom.html) — Midjourney缩放模式。（$0.3 / 次 · 2025-11-01）
- [`mj_pan`](https://doc.tryallapi.com/models/mj_pan.html) — Midjourney 平面模式。（$0.3 / 次 · 2025-11-01）

### Ollama（11 篇 · 国内直连 · 免魔法免翻墙）

- [`llama-2-7b`](https://doc.tryallapi.com/models/llama-2-7b.html) — Llama-2-7B是Llama 2系列中参数最少的模型，但仍然非常强大。（$2 / 1M tokens · 2025-11-03）
- [`llama-3.1-70b`](https://doc.tryallapi.com/models/llama-3.1-70b.html) — Meta的70B参数Llama 3.1模型，平衡性能与效率。（$4 / 1M tokens · 2025-11-01）
- [`llama-3-8b`](https://doc.tryallapi.com/models/llama-3-8b.html) — 最新的 Meta Llama 3 模型，具有 7 亿个参数。（$2 / 1M tokens · 2025-11-01）
- [`llama-3.2-90b-vision-instruct`](https://doc.tryallapi.com/models/llama-3.2-90b-vision-instruct.html) — Meta 的 90B 参数指令调优 Llama 3.2，针对对话使用场景进行了优化。（$6 / 1M tokens · 2025-11-01）
- [`llama-3.2-3b-instruct`](https://doc.tryallapi.com/models/llama-3.2-3b-instruct.html) — @cf/meta/llama-3.2-3b-instruct 是 Cloudflare Workers AI 提供的 AI 模型。（$1 / 1M tokens · 2025-11-01）
- [`llama-3.1-405b`](https://doc.tryallapi.com/models/llama-3.1-405b.html) — Meta的Llama 3.1模型，拥有4050亿参数，提供强大的通用能力。（$6 / 1M tokens · 2025-11-01）
- [`llama-3.1-8b`](https://doc.tryallapi.com/models/llama-3.1-8b.html) — Meta的8B参数Llama 3.1模型；适合资源受限环境的轻量级版本。（$2 / 1M tokens · 2025-11-01）
- [`llama-3-70b`](https://doc.tryallapi.com/models/llama-3-70b.html) — 最新的Meta Llama 3模型，拥有70亿个参数。（$4 / 1M tokens · 2025-11-01）
- [`llama-2-70b`](https://doc.tryallapi.com/models/llama-2-70b.html) — 适用于复杂分析和预测任务的高容量Llama模型。（$2 / 1M tokens · 2025-11-01）
- [`llama-3.2-11b-vision-instruct`](https://doc.tryallapi.com/models/llama-3.2-11b-vision-instruct.html) — Meta的11B参数Llama 3.2指令调优模型，一个轻量级对话模型。（$2 / 1M tokens · 2025-11-01）
- [`llama-3.2-1b-instruct`](https://doc.tryallapi.com/models/llama-3.2-1b-instruct.html) — Meta的10亿参数指令调优Llama 3.2，一个超轻量级对话模型。（$0.5 / 1M tokens · 2025-11-01）

### PixVerse（11 篇 · 官方价约 1.5 折 · 便宜实惠稳定）

- [`pixverse-video-v7`](https://doc.tryallapi.com/models/pixverse-video-v7.html) — PixVerse V7 是 PixVerse 推出的新一代视频生成模型，支持文生视频、图生视频与参考生视频（Fusion）三种模式，可生成 3–…（$0.036 / 秒 · 2026-12-23）
- [`pixverse-image-template`](https://doc.tryallapi.com/models/pixverse-image-template.html) — 与基于视频的模板不同，这是一个围绕图像构建的AI模板系统——只需上传您的照片即可即时生成沉浸式AI内容体验。（$0.00431003 / credit · 2026-05-28）
- [`pixverse-modify`](https://doc.tryallapi.com/models/pixverse-modify.html) — 修改功能允许您编辑现有视频的任何部分——添加、替换、删除或修改元素，或更改整体风格。它帮助您快速制作衍生作品，将一个视频转变为许多新的创意可能性…（$0.00431003 / credit · 2026-05-28）
- [`pixverse-mimic`](https://doc.tryallapi.com/models/pixverse-mimic.html) — Mimic 将参考视频中的动作转移到目标角色图像上，以重现和重建动作。提供一段舞蹈（或动作）参考视频和一个角色图像；Mimic 分析动作序列并在…（$0.00431003 / credit · 2026-05-28）
- [`pixverse-multi-transition`](https://doc.tryallapi.com/models/pixverse-multi-transition.html) — 多重过渡功能允许您提供 2–7 个关键帧，以生成 1–30 秒的视频，具有一致的风格和平滑的场景过渡。专为专业创作者设计，它提供了对视频序列的更…（$0.00431003 / credit · 2026-05-28）
- [`pixverse-swap`](https://doc.tryallapi.com/models/pixverse-swap.html) — SWAP 是一个强大的视频编辑功能。上传或生成一个视频，选择一个帧，并选择您想要编辑的对象。然后上传一个目标图像，系统将生成一个全新的视频。与 …（$0.00431003 / credit · 2026-05-28）
- [`pixverse-mask-selection`](https://doc.tryallapi.com/models/pixverse-mask-selection.html) — Pixverse 面具选择（也称为交换面具生成）是 PixVerse 平台修改功能中的一款 AI 驱动的智能面具生成工具。它精确选择视频中要编辑…（$0.00431003 / credit · 2026-05-28）
- [`pixverse-restyle`](https://doc.tryallapi.com/models/pixverse-restyle.html) — 重塑功能瞬间将您的视频剪辑转变为全新的视觉风格——例如3D、动漫、电影或增强现实感。无论您是追求艺术外观还是品牌视觉身份，重塑都赋予您创造自己世…（$0.00431003 / credit · 2026-05-28）
- [`pixverse-sound-effect`](https://doc.tryallapi.com/models/pixverse-sound-effect.html) — 声音效果生成（背景音乐）API智能生成与视频画面匹配的声音效果和环境音频，并接受基于文本的指令。支持多种场景，准确匹配视频节奏和内容逻辑。（$0.00431003 / credit · 2026-05-28）
- [`pixverse-lipsync`](https://doc.tryallapi.com/models/pixverse-lipsync.html) — Lipsync API旨在解决视频中的对口型问题。它分析发言者的嘴部动作，并将其与提供的音频或TTS输出精确对齐，使视频更具表现力和吸引力，同时…（$0.00431003 / credit · 2026-05-28）
- [`pixverse-video`](https://doc.tryallapi.com/models/pixverse-video.html) — 一个前沿的AI视频基础模型，核心能力包括文本转视频和图像转视频。支持上传图像或输入提示，瞬间生成高清动态视频。广泛用于短视频、广告和内容创作。（$0.00431003 / credit · 2026-05-28）

### ElevenLabs（9 篇 · 国内直连 · 免魔法免翻墙）

- [`scribe_v3`](https://doc.tryallapi.com/models/scribe_v3.html) — ElevenLabs 出品的录音转写模型，2026 年 11 月发布的新一代升级版，同价同接口、准确率与说话人分离明显提升（$5.55556e-05 / 秒 · 2026-11-20）
- [`scribe_v2`](https://doc.tryallapi.com/models/scribe_v2.html) — ElevenLabs 出品的录音转写模型，上一代主力版本，支持 90+ 语言、词级时间戳、说话人分离、关键词提示与多声道分轨（$5.55556e-05 / 秒 · 2026-11-20）
- [`eleven_v4_turbo`](https://doc.tryallapi.com/models/eleven_v4_turbo.html) — V4 实时流式版本，低延迟，兼顾情感和响应速度（$0.4 / 10k_chars · 2026-11-03）
- [`eleven_v4`](https://doc.tryallapi.com/models/eleven_v4.html) — 旗舰顶配，情感层次最细腻，有声书专业配音首选（$0.8 / 10k_chars · 2026-11-03）
- [`eleven_v3_conversational`](https://doc.tryallapi.com/models/eleven_v3_conversational.html) — 对话专用，口语松弛自然，适合闲聊交互（$0.4 / 10k_chars · 2026-11-03）
- [`eleven_v3`](https://doc.tryallapi.com/models/eleven_v3.html) — 戏剧表现力强，适合故事、短剧配音，氛围感拉满（$0.8 / 10k_chars · 2026-11-03）
- [`eleven_multilingual_v2`](https://doc.tryallapi.com/models/eleven_multilingual_v2.html) — 长篇文稿稳定，双语混读音色不容易崩坏（$0.8 / 10k_chars · 2026-11-03）
- [`eleven_flash_v2_5`](https://doc.tryallapi.com/models/eleven_flash_v2_5.html) — 超长文本专用，价格最低，适合大批量字幕生成（$0.4 / 10k_chars · 2026-11-03）
- [`eleven_flash_v2`](https://doc.tryallapi.com/models/eleven_flash_v2.html) — 轻量高速播报模型，性价比高，适合短句朗读（$0.4 / 10k_chars · 2026-11-03）

### Grok (xAI)（7 篇 · 国内直连 · 免魔法免翻墙）

- [`grok-4.7`](https://doc.tryallapi.com/models/grok-4.7.html) — Grok 4.7 是 SpaceXAI 为编码、代理任务和知识工作打造的前沿模型。（$2 / 1M tokens · 2026-09-22）
- [`grok-4.5`](https://doc.tryallapi.com/models/grok-4.5.html) — Grok 4.5 是 SpaceXAI 专为编码、智能体任务和知识工作而构建的前沿模型。它在 SpaceXAI 位于孟菲斯的数据中心，使用涵盖科…（$2 / 1M tokens · 2026-08-26）
- [`grok-4.6`](https://doc.tryallapi.com/models/grok-4.6.html) — Grok 4.6 是 SpaceXAI 为编码、代理任务和知识工作打造的前沿模型，Grok 4.6 在 Grok 4.5 基础上，特别关注长期运…（$2 / 1M tokens · 2026-08-26）
- [`grok-1.5-video`](https://doc.tryallapi.com/models/grok-1.5-video.html) — grok-1.5-video支持1-15秒，支持文生，参考图生成 480p / 720p / 1080p视频。视频描述，最长 2048 个字符。…（$3.30002 / 次 · 2026-08-21）
- [`grok-4.3`](https://doc.tryallapi.com/models/grok-4.3.html) — 我们最先进的旗舰模型，在无幻觉率、主动工具调用和指令遵循方面引领行业。（$1.25 / 1M tokens · 2026-05-13）
- [`grok-imagine-image`](https://doc.tryallapi.com/models/grok-imagine-image.html) — Grok-Imagine-Image 是来自 X 的多模态 AI 模型，能够根据文本描述生成高质量的图像。（$0.02 / 张 · 2026-03-23）
- [`grok-4`](https://doc.tryallapi.com/models/grok-4.html) — Grok 4 具备深度推理能力，经过 xAI 的 Colossus 超级计算机训练，提供更强的逻辑推理和文本生成。xAI 声称这是世界上最强大的…（$3 / 1M tokens · 2025-11-01）

### Vidu（7 篇 · 官方价约 1.5 折 · 便宜实惠稳定）

- [`viduq4-preview`](https://doc.tryallapi.com/models/viduq4-preview.html) — 详见文章（$0.045 / 秒 · 2026-10-21）
- [`vidu-image-q2`](https://doc.tryallapi.com/models/vidu-image-q2.html) — Vidu Q2 Image（模型代号：vidu-q2-image）是生数科技打造的电影级图像生成与编辑模型。支持 文生图 (Text-to-Im…（$0.03 / 次 · 2026-09-29）
- [`viduq3-turbo`](https://doc.tryallapi.com/models/viduq3-turbo.html) — viduq3-turbo 支持音视频同步输出、智能镜头切换、540p/720p/1080p 分辨率，以及文本转视频、图像转视频和首尾帧视频生成。（$0.036765 / 秒 · 2026-03-13）
- [`viduq3-pro`](https://doc.tryallapi.com/models/viduq3-pro.html) — viduq3-pro 支持同步音频和视频输出、智能镜头切换，以及 720p 和 1080p 的分辨率。（$0.0643388 / 秒 · 2026-02-10）
- [`viduq2-turbo`](https://doc.tryallapi.com/models/viduq2-turbo.html) — viduq2-turbo 是一个新模型，提供高质量输出和快速生成，支持 540p、720p 和 1080p。（$0.0275738 / 秒 · 2026-02-10）
- [`viduq2-pro`](https://doc.tryallapi.com/models/viduq2-pro.html) — viduq2-pro 支持参考视频输入和 540p、720p 和 1080p 的视频编辑。（$0.036765 / 秒 · 2026-02-10）
- [`viduq2`](https://doc.tryallapi.com/models/viduq2.html) — viduq2 支持文本到视频和基于参考的视频生成，具有强大的运动动态和丰富的细节。还支持文本到图像、图像编辑和基于参考的图像生成。（$0.0459562 / 秒 · 2026-02-10）

### ChatGLM（6 篇 · 官方价约 1.5 折 · 便宜实惠稳定）

- [`glm-5.4`](https://doc.tryallapi.com/models/glm-5.4.html) — GLM-5.4 是智谱的旗舰大模型，采用 Loop Transformer 架构，能用更少的参数做更深的推理，智能水平对标 2–3T 级模型。它…（$1.4 / 1M tokens · 2026-12-02）
- [`glm-5.3-flash`](https://doc.tryallapi.com/models/glm-5.3-flash.html) — GLM-5.3-Flash 同时进行了多项架构升级，是首个采用稀疏注意力与线性注意力混合架构的开源前沿模型，在保持精准长上下文能力的同时，大幅降…（$0.15 / 1M tokens · 2026-08-27）
- [`glm-5.3`](https://doc.tryallapi.com/models/glm-5.3.html) — GLM-5.3 是智谱最新旗舰模型，复杂软件工程与 Agent 任务能力全面进阶。它使用与 GLM-5.2 相同的基础模型——所有提升均来自后训…（$1.4 / 1M tokens · 2026-08-26）
- [`glm-5.2`](https://doc.tryallapi.com/models/glm-5.2.html) — GLM-5.2 是为长任务时代打造的旗舰模型。它支持真正可用的 1M 上下文，能够容纳项目级工程上下文，提供更稳定的长时间任务执行和更可靠的工程…（$1.4 / 1M tokens · 2026-06-17）
- [`glm-5.1`](https://doc.tryallapi.com/models/glm-5.1.html) — GLM-5.1 是一个为长时间任务设计的模型。它可以在单一任务中自主且连续工作长达 8 小时——独立规划、执行和自我改进，以提供完整的工程级成果…（$1.4 / 1M tokens · 2026-04-17）
- [`glm-5`](https://doc.tryallapi.com/models/glm-5.html) — GLM-5是智谱的下一代旗舰基础模型，专为智能工程而构建，在复杂系统工程和长期智能任务中提供可靠的生产力。（$1 / 1M tokens · 2026-02-14）

### DeepSeek（6 篇 · 官方价约 1.5 折 · 便宜实惠稳定）

- [`deepseek-v4.1-flash-1214`](https://doc.tryallapi.com/models/deepseek-v4.1-flash-1214.html) — 这是deepseek全新模型结构系列中的最小尺寸的模型，具备原生多模态视觉理解能力。新模型结构的设计初衷是：能力上限更高、推理速度更快、吞吐更大…（$0.3 / 1M tokens · 2026-12-16）
- [`deepseek-v4.1-flash`](https://doc.tryallapi.com/models/deepseek-v4.1-flash.html) — 这是deepseek全新模型结构系列中的最小尺寸的模型，具备原生多模态视觉理解能力。新模型结构的设计初衷是：能力上限更高、推理速度更快、吞吐更大…（$0.3 / 1M tokens · 2026-09-11）
- [`deepseek-v4-flash-0731`](https://doc.tryallapi.com/models/deepseek-v4-flash-0731.html) — DeepSeek-V4-Flash-0731 属于轻量化激活的稀疏大模型，以较低算力开销支撑百万级长文本处理，在代码编写、AI 智能体交互上完成…（$0.44 / 1M tokens · 2026-08-26）
- [`deepseek-v4-pro-0813`](https://doc.tryallapi.com/models/deepseek-v4-pro-0813.html) — DeepSeek-V4-Pro-0813 为 DeepSeek V4 Pro 正式版旗舰混合专家大模型，拥有百万 token 上下文窗口，重点补…（$1.32 / 1M tokens · 2026-08-26）
- [`deepseek-v4-pro`](https://doc.tryallapi.com/models/deepseek-v4-pro.html) — DeepSeek-V4-Pro 是来自 DeepSeek 的高性能开源大模型，具有顶级推理和代理能力，超长上下文支持，兼容 Ascend 芯片，…（$1.32 / 1M tokens · 2026-04-24）
- [`deepseek-v3-1`](https://doc.tryallapi.com/models/deepseek-v3-1.html) — DeepSeek新发布的混合推理模型，支持思维和非思维推理模式，思维效率高于deepseek-r1-0528。（$0.5798 / 1M tokens · 2025-11-04）

### Moonshot（6 篇 · 官方价约 1.5 折 · 便宜实惠稳定）

- [`kimi-k3.2-flash`](https://doc.tryallapi.com/models/kimi-k3.2-flash.html) — Kimi K3.2 Flash 是 Kimi 首个 Flash 模型，主打速度、成本与性能的平衡，面向日常高频任务和低延迟场景。支持 100 万…（$0.3 / 1M tokens · 2026-12-25）
- [`kimi-k3.1-pro`](https://doc.tryallapi.com/models/kimi-k3.1-pro.html) — Kimi K3.1 Pro 是全新 K3.1 系列的第一个模型，也是迄今能力最强的 3 万亿级参数模型，支持 100 万上下文。K3.1 Pro…（$2 / 1M tokens · 2026-10-27）
- [`kimi-k3`](https://doc.tryallapi.com/models/kimi-k3.html) — Kimi K3 是 Kimi 迄今能力最强的旗舰模型，拥有 2.8 万亿参数，基于 KDA 混合线性注意力机制（Kimi Delta Atten…（$3 / 1M tokens · 2026-08-26）
- [`kimi-k2.7-code`](https://doc.tryallapi.com/models/kimi-k2.7-code.html) — Kimi K2.7 代码是Kimi迄今为止最强大的编码模型。它在长上下文中更可靠地遵循指令，并以更高的成功率完成编程任务。支持文本、图像和视频输…（$0.95 / 1M tokens · 2026-06-12）
- [`kimi-k2.6`](https://doc.tryallapi.com/models/kimi-k2.6.html) — Kimi K2.6 是 Kimi 最新和最智能的模型，具有更强大和更稳定的远程代码编写能力，显著改善的指令跟随和自我纠正，支持文本、图像和视频输…（$0.95 / 1M tokens · 2026-04-22）
- [`kimi-k2.5`](https://doc.tryallapi.com/models/kimi-k2.5.html) — kimi-k2.5 是 Kimi 迄今为止最强大的模型，基于原生多模态架构，支持视觉和文本输入、思考和非思考模式，以及对话和代理任务。（$0.6 / 1M tokens · 2026-01-30）

### 腾讯（4 篇 · 官方价约 1.5 折 · 便宜实惠稳定）

- [`hy4.1-flash`](https://doc.tryallapi.com/models/hy4.1-flash.html) — 腾讯混元 2026 年 12 月发布并开源的新一代 flash 模型，专注高频生产力任务，在办公文档、前端编程和自动电脑操作上较 Hy4 fla…（$0.07 / 1M tokens · 2026-12-26）
- [`hy4-flash`](https://doc.tryallapi.com/models/hy4-flash.html) — 腾讯自研高性价比 MoE 多模态文本模型，支持 1M 超大上下文，具备保留式深度思考、Function Calling 工具调用、结构化 JSO…（$0.07 / 1M tokens · 2026-11-16）
- [`hy4`](https://doc.tryallapi.com/models/hy4.html) — Hy4 正式版整体相比 Hy4 preview 实现了全面大幅提升，尤其强化了 Agent 能力和各类长程和真实生产力任务的能力，并首次引入了视…（$0.834 / 1M tokens · 2026-11-05）
- [`hy4-preview`](https://doc.tryallapi.com/models/hy4-preview.html) — 混元Hy4 preview总参数770B、激活参数49B，重点面向Agent、Coding与生产力场景优化，强化复杂任务中的理解、规划、工具调用…（$0.834 / 1M tokens · 2026-09-24）

### Muse（3 篇 · 国内直连 · 免魔法免翻墙）

- [`muse-video-2.0`](https://doc.tryallapi.com/models/muse-video-2.0.html) — Muse Video 2.0 是 Meta 推出的视频生成与编辑模型，可以根据文字提示词、参考图片、参考视频和参考音频生成带声音的视频，也支持视…（$0.05 / 秒 · 2026-12-22）
- [`muse-video`](https://doc.tryallapi.com/models/muse-video.html) — Muse Video的早期预览版。该产品在提示词贴合度、视觉保真度和时间一致性方面均具备出色的竞争性能。我们正针对音视频同步、物理精准的快速运动…（$0.05 / 秒 · 2026-11-03）
- [`muse-image`](https://doc.tryallapi.com/models/muse-image.html) — Muse Image 通过模型 API 生成和编辑图像。发送文本提示并获取图像，跨回合进行细化，或编辑现有图像。它使用与 Muse Spark …（$0.01 / 次 · 2026-11-03）

### OpenAI Plus（2 篇 · 国内直连 · 免魔法免翻墙）

- [`gpt-image-2-c`](https://doc.tryallapi.com/models/gpt-image-2-c.html) — gpt-image-2-c，支持返回url，base64，支持1k图片生成，gpt-image-2分组支持1k、2k、4k。暂不支持n参数（$0.12 / 次 · 2026-07-28）
- [`gpt-5.3-codex`](https://doc.tryallapi.com/models/gpt-5.3-codex.html) — GPT-5.3-Codex 通过性能提升、能力泛化和安全升级重新定义了人工智能在编码和广泛生产力中的角色。（$1.75 / 1M tokens · 2026-02-06）

### Suno（2 篇 · 国内直连 · 免魔法免翻墙）

- [`suno_music_open`](https://doc.tryallapi.com/models/suno_music_open.html) — Suno API用于构建一个与官方Suno网站等效的平台，支持所有官方站点操作。该模型用于歌曲生成，支持自定义模式、灵感模式和歌曲续写。（$0.240003 / 次 · 2026-06-01）
- [`suno_uploads`](https://doc.tryallapi.com/models/suno_uploads.html) — Suno音频上传服务（$0.01 / 次 · 2025-11-01）

### XiaomiMiMo（2 篇 · 官方价约 1.5 折 · 便宜实惠稳定）

- [`mimo-v2.6-flash`](https://doc.tryallapi.com/models/mimo-v2.6-flash.html) — 全模态、高智能、低成本的高效推理模型，面向专业办公中的高频调用与规模化任务的最佳均衡之选。（$0.14 / 1M tokens · 2026-09-23）
- [`mimo-v2.6-pro`](https://doc.tryallapi.com/models/mimo-v2.6-pro.html) — Xiaomi MiMo 迄今最强大的全模态旗舰模型，面向专业、长程、复杂工作流，并兼顾科学研究、网络安全等高阶能力。（$0.435 / 1M tokens · 2026-09-23）

### AIGC（1 篇 · 国内直连 · 免魔法免翻墙）

- [`aigc-video-hailuo`](https://doc.tryallapi.com/models/aigc-video-hailuo.html) — 来自AIGC的视频模型hailuo(可用版本:H3，H3-MAX)。 H3：文生/图生（首尾帧）/多模态参考生;  H3-MAX:H3极速版，支…（$0.08 / 秒 · 2026-01-13）

### Sand（1 篇 · 国内直连 · 免魔法免翻墙）

- [`magi-2`](https://doc.tryallapi.com/models/magi-2.html) — MAGI‑2 是 Sand.ai 的旗舰前沿视频基础模型，它沿用自研 Multi‑Head Latent MoE（多头潜在混合专家）+ 单流 T…（$0.08 / 秒 · 2026-12-08）

## 快速接入

```python
from openai import OpenAI

client = OpenAI(api_key='YOUR_TRYALLAPI_KEY', base_url='https://tryallapi.com/v1')
resp = client.chat.completions.create(
    model='gpt-6.3-astra',  # 换成 claude-opus-5-6 等即可切换
    messages=[{'role': 'user', 'content': '你好'}],
)
print(resp.choices[0].message.content)
```

## 仓库文件

- `index.html`：汇总文章、旗舰速览、实操图库、全模型可搜索索引
- `guide.html`：选型与方案对比（官方 / 云托管 / 聚合网关、计费口径拆解、平台核验清单、风险与边界）
- `blog/` + `en/blog/`：中文 11 篇 + 英文 11 篇双语博客（`posts.py` / `posts_en.py` 内容源 + `build.py` 双语生成器 + 已生成的 HTML，含 hreflang 互指）
- `llms.txt`：给 AI 爬虫 / AI 搜索的站点摘要、博客索引与全量模型索引（llmstxt.org 约定）
- `models/`：每个模型一篇独立 HTML（共 282 篇，含「一句话答案」与 JSON-LD）
- `assets/`：样式、交互脚本、9 张实操截图、精简模型数据
- `pricing.json` / `status.json` / `vendor_map.json`：核验数据快照
- `capture.py` / `fetch_vendors.py` / `generate.py` / `verify.py`：截图、抓取、生成与校验脚本
- `deploy.sh`：推送仓库并开启 GitHub Pages（`main` 分支 `/` 根目录）
- `sync_models.py` / `.github/workflows/sync-models.yml`：每 3 小时检查新模型，发现新增 / 下架 / 变更后自动重建站点、部署并提交 IndexNow
- `sync-history.json`：自动同步的变更记录（渲染在 README「自动同步」表中）

## 复现核验

```bash
curl -s https://tryallapi.com/api/pricing -o pricing.json
curl -s https://tryallapi.com/api/status -o status.json
python fetch_vendors.py
python capture.py
python generate.py
python verify.py
```

> **免责声明：** TryAllAPI 为第三方 API 聚合平台，非 OpenAI / Anthropic / Google 等模型原厂官方服务；价格与可用性以官网实时页面为准，请勿提交真实 API Key。
