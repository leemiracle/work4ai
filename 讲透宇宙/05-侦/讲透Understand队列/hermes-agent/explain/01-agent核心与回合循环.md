# 01 · Agent 核心与回合循环：run_agent.py 分发中枢

> 定位：hermes-agent 的心脏。`run_agent.py`（4616 行）是分发中枢，`AIAgent` 单类收口 agent 状态；回合循环真身住在 `agent/conversation_loop.py`（4606 行）的 `run_conversation`；边角修复集中在 `agent/agent_runtime_helpers.py`（2366 行，含 DeepSeek V4 三处补丁）。三文件构成"门面—循环—工具箱"。

## 一、角色定位

`gateway/` 是耳朵和嘴（接 IM 消息），`tools/` 是手（执行工具），`run_agent.py` + `conversation_loop.py` 是大脑皮层——决定这一轮说什么、调什么工具、失败怎么办。三个身份：①库入口 `from run_agent import AIAgent`（`run_agent.py:17`）；②fire CLI 直跑通道（文件尾 `main()`，`run_agent.py:4400`；正式 CLI 见本组第 5 篇）；③巨型门面——`class AIAgent`（`run_agent.py:327`）类体约 4072 行，但大量方法只是转发器，真身在 `agent/` 包。保留空壳的理由：约 28 个测试文件依赖 `patch("run_agent.OpenAI", ...)` 模式（`run_agent.py:56-61`），AIAgent 是 patch 锚点。

## 二、内部结构

### AIAgent：参数海与初始化外包

`__init__` 从 `run_agent.py:350` 到 417 约 60 个参数：四件套之外有回调族（`tool_progress_callback`/`thinking_callback`/`stream_delta_callback` 等十余个）、平台元数据（platform/chat_id/gateway_session_key）、`iteration_budget`、checkpoint 三参、fallback_model、credential_pool。方法体只转发 `agent.agent_init.init_agent`（`run_agent.py:418-419`）。`max_iterations` 默认 90（`run_agent.py:361`，"shared with subagents"）。

### 模块级地基：四件防御工事

- **hermes_bootstrap 首 import**（`run_agent.py:23-32`）：Windows 强制 UTF-8 stdio，容错部分安装。
- **OpenAI 懒代理**（`run_agent.py:56-83`）：SDK import 约 240ms，`agent/process_bootstrap.py` 的 `_OpenAIProxy` 首次调用才加载真类。
- **`_openrouter_prewarm_done = threading.Event()`**（`run_agent.py:216`）：预热线程每进程一次——否则长驻 gateway 每条消息泄漏一个线程，直到 `RuntimeError: can't start new thread`。
- **`_pool_may_recover_from_rate_limit`**（`run_agent.py:240-272`）：429 后等池轮换还是直接 fallback。关键洞察：Google CloudCode/Gemini 配额是账户级（270-271 特判），多凭据同窗轮换无意义（#11314/#13636）。

### conversation_loop：4244 行的单函数回合

`run_conversation` 从 `agent/conversation_loop.py:362` 定义到文件尾，五段骨架：

1. **回合前置**：`set_runtime_main()` 告知 auxiliary_client 本回合主模型（400-410，防工具看到过期 config.yaml）、`set_session_context` 打日志标签支撑 `hermes logs --session`（413-415）、`_restore_primary_runtime()` 上回合激活过 fallback 则先还原主模型（432）、surrogate 消毒防粘贴炸 JSON（437-441）。
2. **七计数器清零**：`_invalid_tool_retries`/`_invalid_json_retries`/`_empty_content_retries`/`_incomplete_scratchpad_retries`/`_codex_incomplete_retries`/`_thinking_prefill_retries`/`_post_tool_empty_retried`（477-490 区）——上回合子代理的消耗不吃本回合预算。
3. **主循环**（`agent/conversation_loop.py:774`）：`while (api_call_count < agent.max_iterations and agent.iteration_budget.remaining > 0) or agent._budget_grace_call:`——双重预算 + 宽限位（IterationBudget 在 492 构造）。
4. **错误分类森林**（2207 起）：`classify_api_error()` 产出 `FailoverReason`，循环内 14+ 分支各自处置：billing（2223）、image_too_large（2255）、multimodal_tool_content_unsupported（2280）、thinking_signature（2425）、invalid_encrypted_content（2459）、long_context_tier（2610）、rate_limit/billing 触发 fallback 链（2666-2680）、context_overflow（2852）、content_policy_blocked（3077）——每支对应一种真实供应商失败形态。
5. **预算耗尽收尾**（4290-4341）：调 `agent._handle_max_iterations`（4315）剥掉工具做最后一次调用，逼模型说出结论而非硬截断。

工具分发在循环尾：`_ra().handle_function_call(...)`（4325）。

### `_ra()`：为 monkey-patch 保留的回环

`agent/conversation_loop.py:120-127` 函数体两行：`import run_agent; return run_agent`。docstring 明言让测试 patch 的 `run_agent.OpenAI` 动态到达此路径——顶层 import 会循环，但又必须看到 patch 后的模块。

### agent_runtime_helpers：DeepSeek V4 三连修

- **typed blocks 提取**（`agent/agent_runtime_helpers.py:1030-1051`）：V4 Pro 的 content 是 `[{"type":"thinking",...},{"type":"output",...}]` 块列表，漏判则 thinking 被静默丢弃、下轮 400（#21944）。
- **空格占位升级**（`copy_reasoning_content_for_api`，1926-1996）：DeepSeek/Kimi 思考模式要求 assistant 消息带 `reasoning_content` 且 V4 Pro 拒绝空串，占位用单空格而非 `""`（#17341）；同时防跨供应商投毒——MiniMax 写的 `reasoning` 不泄漏给 DeepSeek（#15748）。
- **fallback 后补 pad**（`reapply_reasoning_echo_for_provider`，1997-2027）：api_messages 在主 provider 活跃时构建，中途切到 DeepSeek/Kimi 则旧轮次缺 pad 会被 400，此函数按**当前** provider 幂等重打。

## 三、外部连接

上游：`gateway/run.py`（每条 IM 消息构建/复用 AIAgent）、`hermes_cli/main.py`、`tui_gateway/server.py`（惰性构建）。下游：`model_tools.handle_function_call`（工具总闸，`run_agent.py:104-109` import）、`agent/auxiliary_client`（本组第 2 篇）、terminal/browser 清理钩子（110-119）。配置：`hermes_cli/env_loader` 加载 .env（87-95）+ `hermes_cli.timeouts` 双超时闸。

## 四、数据流

```
调用方 → AIAgent.run_conversation [run_agent.py:4360 转发]
       → conversation_loop.run_conversation [conversation_loop.py:362]
         ├─ 回合前置 + 七计数器清零 + IterationBudget(90) [492]
         └─ while 主循环 [774]
             ├─ build api_messages（helpers 补 reasoning pad [1997]）
             ├─ 失败 → classify_api_error → 14+ 分支 [2207-3077]
             │         └─ 重试 / 池轮换 / switch_model fallback [helpers.py:1346]
             ├─ 成功 → extract_reasoning（V4 typed blocks [1030]）
             └─ tool_calls → _ra().handle_function_call [4325] → 回填 → 下一轮
```

返回 `Dict`：`final_response` + 完整 history；`chat()` 只取 final_response（`run_agent.py:4386`）。

## 五、设计决策

1. **门面转发而非拆类**：4072 行 AIAgent 是测试兼容契约（28 个文件的 patch 锚点），策略是"新逻辑进 agent/ 包，AIAgent 留转发器"。
2. **一回合一函数**：4244 行用作用域代替状态对象，免掉 30 个局部变量跨方法传递；代价是必须锚点导航。
3. **错误分类外置**：分类器纯函数可单测，处置策略留循环内按 FailoverReason 分派——"认出"与"处置"分离。
4. **丑修复文档化**：#17341/#15748/#21944 直接写进注释，空格占位不是懒惰而是供应商 API 怪癖。
## 六、新人提示

- **别在顶层加 import**：冷启动延迟被认真管理（OpenAI SDK 240ms 懒代理只是其一）。
- **改回合逻辑先读 774 行 while 条件**：三个退出条件相互作用，漏看 `_budget_grace_call` 会误判边界。
- **新 FailoverReason 分支**：先查 `agent/error_classifier.py` 分类粒度，再在循环内找相邻分支插入。
- **DeepSeek/Kimi 改动必过三关**：typed blocks/空格 pad/fallback 补 pad，`tests/agent/` 有回归。
- **AIAgent 加参数放尾部给默认值**：60 个现有参数顺序被大量调用方依赖（`run_agent.py:350-417`）。

## 锚点清单

run_agent.py:17/56/216/240/327/350/361/418/4360/4400；conversation_loop.py:120/362/400/432/492/774/2207/4315/4325；agent_runtime_helpers.py:1030/1346/1926/1997
