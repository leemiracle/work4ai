# 02 · llm.py 文案引擎：19 个 provider 入口的巨型分发与三条生成线

## 角色定位

`app/services/llm.py`（1039 行）是项目的"文案大脑"：视频脚本、素材搜索词、社媒发布元数据全部出自这里。核心是 434 行的 `_generate_response()`（L119-550），把 config.toml 里 `llm_provider` 一个字符串翻译成对 **19 个 LLM 入口**的调用——同时承担适配（统一各家 SDK/REST 差异）、清洗（剥 `<think>`、删换行）与成本防线（截断、重试上限）三职。上游是 `controllers/v1/llm.py` 三个端点与 `services/task.py` 流水线。

## 内部结构

**分发器**：L124 首分支 `if "g4f"` 默认禁用（`enable_g4f=False` 直接 raise，L125-131 错误信息明示逆向端点的安全法律风险）。L154 起 else 块内是 **18 个 elif 配置分支**：moonshot L156（第一个 elif）、ollama L160（api_key 硬编码 "ollama"）、openai L167、aihubmix L173、oneapi L184、azure L188、gemini L193、grok L206、groq L212（最新 commit ed1dc67 新增）、qwen L218、cloudflare L222、minimax L227、mimo L233、deepseek L245、modelscope L251、ernie L257、pollinations L266、litellm L308。**外层文档说"七类 provider"是错的，实际 19 入口**。执行分支：qwen 走 DashScope SDK（L325-347）、gemini 走 genai SDK（L349-401，safety 全线 BLOCK_ONLY_HIGH）、cloudflare/ernie 走裸 REST（ernie 还要先 OAuth 换 token，L421-431）、azure 用 AzureOpenAI 专用客户端（L472-497，注释解释为何不能复用 base_url 逻辑）、modelscope 流式并显式关思考（`enable_thinking: False` L508）。其余 10 家 OpenAI 兼容厂商统一落 L526-546 兜底 `OpenAI(base_url=...)`。**三条生成线**：`generate_script`（L621-692，重试 5 次，`_max_retries` L13）+ `build_script_prompt`（L585-618）；`generate_terms`（L695-758）；社媒元数据线（L761-1024，四平台规格表 L770-775，失败降级 `_fallback_social_metadata` L953-971）。

## 外部连接

上游：`controllers/v1/llm.py:26/43/60` 的 `/api/v1/scripts`、`/terms`、社媒端点；`services/task.py:20/42` 流水线同样调前两者。配置读 `config.app` 字典。SDK 按需延迟导入（dashscope L326、genai L350、litellm L452），未装不影响其他 provider。

## 数据流

以脚本为例：主题+段落数进来 → `_limit_script_text` 截断（用户提示词 2000 上限 L18、system prompt 8000 L19）→ `build_script_prompt` 把"角色规则"与"运行时上下文"分开拼（L600-601 注释：用户覆盖 system prompt 后主题/段落数仍会带上）→ 分发调用 → 响应过 `_normalize_text_response`（L41-61）：剥完整与未闭合 `<think>` 块（L20-21 正则、L56-57），校验非空，**L61 删光所有换行** → `format_response`（L650-667）去 `*`/`#`/括号 Markdown 残留。`generate_terms` 多一步 JSON 解析，失败用正则 `\[.*]` 抢回数组（L742-745）。**关键勘误：L61 已删光换行，L661 的 `split("\n\n")` 永远只有一段**——"按空行切段落"是死代码，段落数只靠提示词约束模型，不参与输出切分。

## 设计决策

**错误字符串化**：L549-550 把一切异常 `return f"Error: {str(e)}"`，调用方用前缀判失败（L688/L729/L1009）——省了异常穿透样板，代价是错误文本可能混进正常输出（generate_terms 靠 L729-731 提前 return 才挡住）。**占位符绕过自校验**：qwen/cloudflare 不用 base_url，填 `"***"`（L221/L226）让 L320 非空校验通过。**统一清洗收口**：19 条路径全汇到 `_normalize_text_response`，R1/MiniMax M3 的思考链不会泄漏进配音字幕（L53-55 注释）。**litellm 作逃生舱**：接新厂商首选 litellm 前缀（`drop_params=True` L462），而非再加 elif。**社媒线降级哲学**：LLM 挂了退到"主题当标题+脚本首句兜底"（L960-963），API 永远返回可编辑结构。

## 新人提示

排查"脚本只有一段"别调 prompt——先看 L61 换行删除，多段只能靠提示词。新增 provider 三处联动：配置 elif、L311 校验白名单（pollinations/ollama/litellm 免 key）、选专属分支还是 L526 兜底；OpenAI 兼容厂商一律走兜底零新代码。调试可直接 `python llm.py`（L1027-1038 自测入口）。groq 配置键为 `groq_api_key/groq_model_name/groq_base_url`（L213-215）；Gemini 空响应查 L389-399 的 candidates 解析。

## 本篇锚点清单

llm.py:13, llm.py:18-19, llm.py:20-21, llm.py:41-61, llm.py:53-57, llm.py:61, llm.py:119-550, llm.py:124-131, llm.py:154, llm.py:156, llm.py:160, llm.py:167, llm.py:173, llm.py:184, llm.py:188, llm.py:193, llm.py:206, llm.py:212-215, llm.py:218, llm.py:221, llm.py:222, llm.py:226, llm.py:227, llm.py:233, llm.py:245, llm.py:251, llm.py:257, llm.py:266, llm.py:308, llm.py:311, llm.py:320, llm.py:325-347, llm.py:326, llm.py:349-401, llm.py:350, llm.py:421-431, llm.py:451-470, llm.py:452, llm.py:462, llm.py:472-497, llm.py:508, llm.py:526-546, llm.py:549-550, llm.py:585-618, llm.py:600-601, llm.py:621-692, llm.py:650-667, llm.py:661, llm.py:688, llm.py:695-758, llm.py:729-731, llm.py:742-745, llm.py:761-1024, llm.py:770-775, llm.py:953-971, llm.py:960-963, llm.py:1009, llm.py:1027-1038, controllers/v1/llm.py:26, controllers/v1/llm.py:43, controllers/v1/llm.py:60, task.py:20, task.py:42
