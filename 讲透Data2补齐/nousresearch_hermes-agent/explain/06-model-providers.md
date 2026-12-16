# 06 · agent/transports + plugins/model-providers —— 传输层 ABC 与 28 插件 provider 矩阵

## 一、角色定位

hermes-agent 同时对接 Anthropic/OpenAI 兼容/Gemini/Bedrock/Codex/ACP 等迥异 API，靠两条正交注册表线：

- **传输线（协议归一化）**：`agent/transports/` 把 API 方言翻成统一 NormalizedResponse——四传输类在模块尾自注册，基类 `ProviderTransport` ABC（agent/transports/base.py:16）。
- **档案线（厂商元数据）**：`plugins/model-providers/` 28 个插件目录，`__init__.py` 在 import 时 `register_provider(profile)` 声明 name/aliases/env_vars/base_url/api_mode——厂商叫什么、key 放哪、走哪种传输。

两线在 `api_mode` 字符串会师：profile 声明 `api_mode="anthropic_messages"`，运行时取对应传输。凭据多账号轮换由 `agent/credential_pool.py`（2184 行）独立承担。

## 二、内部结构

**注册机制**（agent/transports/__init__.py）：模块级 `_REGISTRY` + `register_transport()`；`get_transport()` 首调触发 `_discover_transports()`——依次 try-import 四模块（ImportError 静默吞），import 副作用即注册，且**未命中也再 discover 一次**（防单独 import 致半填充）。自注册点全在文件尾：`"anthropic_messages"`（agent/transports/anthropic.py:189）、`"codex_responses"`（codex.py:359）、`"chat_completions"`（chat_completions.py:704）、`"bedrock_converse"`（bedrock.py:154）。

**ProviderTransport ABC**（agent/transports/base.py:16-83）五抽象方法钉死契约：`api_mode`（base.py:21）/`convert_messages`（:26）/`convert_tools`（:35）/`build_kwargs`（:43）/`normalize_response`（:60），另有默认实现 `validate_response`（:67）等三个。统一产物是 types.py 三 dataclass（`ToolCall` types.py:19、`Usage` :80、`NormalizedResponse` :90，加 `build_tool_call` :140、`map_finish_reason` :155）。四子：AnthropicTransport（anthropic.py:13）、ChatCompletionsTransport（chat_completions.py:118，normalize_response :599）、ResponsesApiTransport（codex.py:14，:269）、BedrockTransport（bedrock.py:15）。

**28 插件档案**（plugins/model-providers/，29 项含 README）：anthropic/openrouter/nous 到 zai/xiaomi/kimi-coding，每目录 plugin.yaml + `__init__.py`。发现机制（providers/__init__.py docstring）：**bundled 与 `$HERMES_HOME/plugins/model-providers/` 双址扫描、惰性发现、用户插件同名覆写内置（last-writer-wins）**。基类 `ProviderProfile`（providers/base.py:39）是 dataclass，可覆写 `fetch_models`（providers/base.py:162）、`prepare_messages`（:111）、`get_max_tokens`（:148）。

**一插件多实例**：minimax 一文件三档（minimax/__init__.py:10、20、30，register :43-45）；gemini 两档（gemini/__init__.py:52、62）；deepseek/nous/custom/qwen-oauth/bedrock/openrouter/copilot-acp 各 2 实例。anthropic 单实例三别名（anthropic/__init__.py:45，fetch_models 用 x-api-key 头直连 /v1/models）。api_mode 分布：anthropic_messages ×4、codex_responses ×2、chat_completions 占大头（openai_compat 即一传输多插件）、bedrock_converse ×1；copilot-acp 的 `copilot_acp` 是例外——docstring 明言 "handled separately in run_agent.py"（copilot-acp/__init__.py:4），走 ACP 子进程（agent/copilot_acp_client.py）。

**credential_pool**：`PooledCredential`（agent/credential_pool.py:130，`__getattr__` 委托旧字段）与 `CredentialPool`（credential_pool.py:449）实现同 provider 多凭据轮换（ok/exhausted/dead 三态，永久失效不轮换）。顶层 import hermes_cli.auth 的 15 个符号（credential_pool.py:22-40，含 `_load_auth_store` 等私有函数）；函数体内另有六处凭据函数延迟 import：`is_source_suppressed`（:1633、1964、2091）、`is_provider_explicitly_configured`（:1644）、`resolve_qwen_runtime_credentials`（:1812）、`get_provider_auth_state`（:1843）。

## 三、外部连接

- **AIAgent 侧**：run_agent.py 的 `_get_transport`（run_agent.py:4339）按 api_mode 取传输缓存于 `_transport_cache`；消费大户是 agent/chat_completion_helpers.py:560-1459 七处——主请求/工具分支/摘要模型各走各的实例。agent/agent_init.py:349 构造期也调它校验。
- **auth.py（第 3 篇）**：池子借它的存储锁与读写原语，`read/write_credential_pool`（hermes_cli/auth.py:1215、1262）是持久化底层。
- **config.py（第 4 篇）**：custom provider 走 `providers_dict_to_custom_providers`（hermes_cli/config.py:3852）+ `get_custom_provider_pool_key`（credential_pool.py:378）进池；策略读 `get_pool_strategy`（:430）。
- **模型目录 UI**：fetch_models 服务 CLI `/model` 选择器。

## 四、数据流

模型调用：AIAgent 由 profile 解析 api_mode → `_get_transport`（run_agent.py:4339）→ 查注册表 → 实例缓存命中 → 请求方向 `convert_messages`/`convert_tools`/`build_kwargs` 翻成方言 → 响应方向 `normalize_response` 收敛成 NormalizedResponse（ToolCall/Usage/finish_reason 归一）→ conversation_loop 统一处理。

凭据侧：credential_pool 从 auth store 读池 → 按策略选活凭据 → 401/429 标 exhausted/dead 换下一条 → 特殊来源（Qwen/xAI OAuth）延迟 import auth 函数处理（credential_pool.py:1812、1843）→ 回写 auth store。

## 五、设计决策

1. **传输与档案解耦**：方言（少数）与档案（几十个）分开注册、api_mode 弱耦合——新增 openai 兼容厂商约 30 行 profile 即可，不碰传输层。
2. **import 副作用注册 + miss-再-discover**：与第 5 篇工具注册表同构，多了对"注册表半填充"的防御——get_transport 注释直说为测试/顺序依赖 import 而设。
3. **ABC 渐进迁移**：get_transport 查不到返回 None、调用点可回退 legacy——传输层是从 run_agent 巨型 if/else 里逐方言长出来的，不是大爆炸替换。
4. **双址插件 + 用户覆写内置**：last-writer-wins 让第三方不改仓替换任意内置 profile——与 tools registry 的 override=True 对照（这里宽松：profile 只是元数据无执行代码）。
5. **凭据池的公私混用**：顶层 import 私有函数是性能取舍；函数内六处延迟 import 把低频、可能交互式刷新的凭据函数推到调用点——防 auth 在池子 import 期反查配置成环。

## 六、新人提示

- **加新厂商**：openai 兼容则拷 deepseek/minimax 改 base_url/env_vars/api_mode 即可；真新方言才在 transports/ 写第五个 ProviderTransport（对照 bedrock.py 最小实现）并在 `_discover_transports` 补一行。
- **排"响应解析怪异"**：先定位方言——normalize_response 四实现（anthropic.py:80、chat_completions.py:599、codex.py:269、bedrock.py:67）各有 finish_reason/工具参数修复逻辑；ACP 另走 copilot_acp_client.py。
- **凭据不生效三查**：池里该条是否 exhausted/dead、来源是否被 `suppress_credential_source`（hermes_cli/auth.py:1283）抑制、env_vars 名与实际环境变量是否一致。
- **锚点提示**：get_transport 与 base.py 五抽象方法最稳；插件锚以各 `__init__.py` 的 Profile 实例行（如 minimax/__init__.py:10）为准。
- 相关阅读：第 2 篇（_get_transport 消费）、第 3 篇（auth.py）、第 5 篇（同构注册表）。
