# 03 LLM 七 Provider 矩阵：trae_agent/utils/llm_clients/

## 角色定位

`trae_agent/utils/llm_clients/` 是 Trae Agent 的模型接入层：15 个文件撑起 7 家 provider（枚举在 `llm_client.py:15-24`：openai/anthropic/azure/ollama/openrouter/doubao/google）。三层结构——`llm_client.py:27` 的 `LLMClient` 门面按枚举 match-case 分发（:34-62，import 延迟到 case 内，未装的 SDK 不拖累启动）；`base_client.py:13` 的 `BaseLLMClient` ABC 定契约（`chat` 带 `reuse_history` :32-40）；各家实现落成三种形态。统一消息格式是 `llm_basics.py:10` 的 `LLMMessage` 四槽 dataclass（role/content/tool_call/tool_result），出向 `LLMResponse`（:44），token 记账用带 `__add__` 重载的 `LLMUsage`（:20-38）。

## 内部结构

七家实现分三派：**OpenAI 嫡系**——`openai_client.py:27` 走 Responses API（`client.responses.create`，:48），全仓最反直觉的一笔：同目录 `openai_compatible_base.py:94` 走的却是传统 `chat.completions.create`，即"本家用新 API、兼容阵营用旧 API"双轨制。**兼容基座派**——`openai_compatible_base.py:34` 的 `ProviderConfig` ABC 定五个抽象方法，:65 的 `OpenAICompatibleClient` 吃掉全部公共逻辑，azure/doubao/openrouter 三家退化成 50 行薄壳：`azure_client.py:25` 用 `openai.AzureOpenAI(azure_endpoint, api_version)`，另两家纯传 base_url。**独立 SDK 派**——anthropic 用原生 SDK（`anthropic_client.py:25`），google 用 `google-genai`（`google_client.py:27`），ollama 最怪：`ollama_client.py:32-38` 建了个 openai.OpenAI 却从未使用，实际走 :13 导入的 `ollama.chat`（:65）。

## 外部连接

各家的"门牌号"：openrouter 默认 `https://openrouter.ai/api/v1`（`openrouter_client.py:73`，仅配置为空时回填），并从 `OPENROUTER_SITE_URL/OPENROUTER_SITE_NAME` 环境变量填 `HTTP-Referer/X-Title` 归因头（:38/:42）；ollama 默认 `http://localhost:11434/v1`（`ollama_client.py:37`）；doubao 无默认值，火山方舟端点靠配置注入（README 示例 `https://ark.cn-beijing.volces.com/api/v3/`）；azure 必填 base_url 否则 ValueError（`azure_client.py:22-23`）。所有 client 共享 `retry_utils.py:13` 的 `retry_with`——`random.randint(3, 30)` 秒随机退避（:44），默认 3 次。每个 client 挂 `TrajectoryRecorder` 记轨迹（如 `openai_client.py:155-162`）。上游消费者是 `base_agent.py:216` 的同步 `chat`。

## 数据流

统一入口 `LLMClient.chat`（`llm_client.py:72-80`）→ 具体 client：增量 `LLMMessage` 译成原生格式追加进内部 `message_history`（reuse_history=False 时重置，openai_compatible_base.py:119-122）→ 组工具 schema → retry 包装的 API 调用 → 解析回 `LLMResponse` 并把 assistant 回复写回 history。三家翻译各有看点：OpenAI Responses 把工具结果译成 `function_call_output`（`openai_client.py:196-209`），输出侧遍历 `response.output` 块区分 function_call/message（:102-130）；Google 把 system 消息从消息流剥出塞 `GenerateContentConfig.system_instruction`（`google_client.py:60/:75`，parse_messages 返回二元组 :171-197），消息本体是 `(Content, parts)` 结构——逐 part 判 text/function_call（:106-122），工具响应用 `Part.from_function_response(name, dict)`（:229）；Anthropic 把工具结果译成 user 角色下的 `ToolResultBlockParam` 带 `is_error`（`anthropic_client.py:199-220`）。

## 设计决策

- **Responses vs Chat Completions 双轨**：OpenAI 嫡系享受 Responses 的 call_id 原生串联与 reasoning/cached token 细粒度计量（`openai_client.py:139-144`），兼容派保 chat.completions 最大公约数——代价是两套消息解析器并存，o3/o4-mini/gpt-5 的 temperature 抑制写了两遍（`openai_client.py:52-56` 与 `openai_compatible_base.py:98-102`）。
- **Anthropic 内置工具直通**：`str_replace_based_edit_tool` 映射官方 `TextEditor20250429`、`bash` 映射 `ToolBash20250124Param`（`anthropic_client.py:76-86`），Claude 直接用服务端原生工具。
- **call_id 缺失自造**：Google/Ollama 不返回调用 ID，各自 uuid4 造（`google_client.py:116`、`ollama_client.py:194-196`）；Ollama 干脆 usage/finish_reason 均为 None（:129-131，注释自嘲 "will check docs soon"）。
- openrouter 的 supports_tool_calling 白名单（:48-62）按模型名保守判断，与 doubao/azure 的"恒 True"对照。
- 历史放 client 内，`set_chat_history`（`llm_client.py:68`）是会话恢复钥匙。

## 新人提示

1. 加新 provider 最短路径：继承 `OpenAICompatibleClient` + ProviderConfig 薄壳（doubao_client.py 全文即模板）；消息结构不兼容才需独立实现。
2. `retry_with` 捕获一切 Exception——含参数错误这类不该重试的错，最坏 3 次 × 30 秒白等 90 秒。
3. `LLMUsage.__add__` 让 base_agent 直接 `+=` 累计 token（`base_agent.py:296-299`），但 ollama 恒 None，跨家统计要防空。
4. `max_completion_tokens` 与 `max_tokens` 的选择藏在 `openai_compatible_base.py:89-92`，新模型报参数错误先查这里。
5. Google 客户端要求 ToolResult 必带 `name` 否则 AttributeError（`google_client.py:225-228`），自造工具补 name 是硬契约。
