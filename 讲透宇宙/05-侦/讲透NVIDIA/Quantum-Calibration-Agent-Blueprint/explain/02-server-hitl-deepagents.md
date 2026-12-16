# 02 · server.py：deepagents 组装与 HITL 中断-恢复

## 角色定位

server.py（1510 行）是 QCAB 的后端枢纽：一条 FastAPI 进程同时提供四类 API——agent 对话（/chat/stream、/chat/resume）、知识库（/knowledge/*，server.py:860/906）、实验历史与数据（/history/*，server.py:975-1070）、实验发现与工作流只读（/experiment/* server.py:1072-1146、/workflows/* server.py:1244-1356）。它的独特价值是把 deepagents 框架（LangGraph 上的 deep agent：文件系统工具+子代理+规划）接入量子校准域，并实现完整的 human-in-the-loop 中断-恢复链路。

## 内部结构

**agent 组装**（server.py:127 `create_agent`）：`LocalShellBackend(root_dir=ROOT_DIR, virtual_mode=True, inherit_env=True)`（server.py:129-133）把 agent 的文件/命令工具圈进项目目录的虚拟模式；模型工厂 `create_chat_model`（server.py:74）按前缀分叉——`nvidia:` 走 ChatNVIDIA 且 `disable_streaming=True`（server.py:80-86，注释直言 NVIDIA 端点流式有截断 bug），其余走 `init_chat_model`（server.py:88-92）。工具加载 `load_tools`（server.py:95）把 tools/ 目录插进 sys.path（server.py:101）后逐个 try-import lab/run_experiment/workflow/vlm_inspect（server.py:100-122）。最终 `create_deep_agent(model, backend, tools, system_prompt, checkpointer=MemorySaver(), interrupt_on)`（server.py:150-157）。lifespan 钩子在启动时创建全局单例（server.py:171-179）。

**HITL 三件套**：
- `interrupt_on`（server.py:141-146）：dict 声明哪些工具执行前触发 LangGraph interrupt。**当前 `{}` 即 HITL 关闭**；注释里保留 run_experiment/write_file/execute 三工具模板，uncomment 即启用审批。
- `pending_interrupts: dict[str, dict]`（server.py:168）：thread_id → 中断数据的进程内存表。`/chat/stream`（server.py:337）以 `stream_mode=["messages","updates"]` + `subgraphs=True` 双模流式（server.py:353-357），只处理根命名空间 chunk（server.py:361-362）；updates 模式里捕获 `__interrupt__`（server.py:367-368），取出 interrupt value/id（server.py:371-376）与 action_requests（server.py:381-395），先把挂起工具步骤改标"⏳ Awaiting Approval"（server.py:398-408），再把 interrupt_id/interrupt_value/actions/awaiting_step_ids/**step_counter** 整体存表（server.py:412-418）——step_counter 是前端步骤 id 连续性的关键。随后 `_build_interrupt_messages`（server.py:278）产出 NAT `system_interaction_message`（binary_choice、Approve/Reject 两选项、timeout 300s，server.py:302-315）与 legacy interrupt（server.py:318-322）双格式 yield，然后 `return` 主动停流（server.py:428-430）。
- `ResumeRequest`（server.py:212-216，thread_id + decisions 数组）：`/chat/resume`（server.py:561）查表不存在即报错（server.py:567-568），`pop` 取出（server.py:571），approve/reject 决议转 LangGraph 格式（server.py:576-586），按 interrupt_id 有无构造 resume payload（server.py:589-592），以 `Command(resume=resume_payload)` 重新 astream（server.py:606-607）。续流里再遇 `__interrupt__` 就重存表再停（server.py:620-668）——链式审批场景天然支持。

**步骤追踪**：token 流走 messages 模式（server.py:470-476）；工具结果在 updates 模式按 ToolMessage 处理（server.py:433-468），用 pending_tool_ids 把 tool_call_id 对回先前 announce 的 step_id（server.py:452-457），保前端中间步骤开合状态稳定。

## 外部连接

上游是 proxy 网关（ui/proxy/server.js 把 /api/chat/stream、/api/chat/resume 转发到 8000，response-processors.js:196 `processChatStream` 解析它的 SSE 行协议——`thread_id:`/`intermediate_data:`/`interrupt:`/`data:` 前缀正对应 server.py:350/408/429/428 的 yield）。系统提示词来自 prompt.py:44 `load_system_prompt`（server.py:135 调用）。CORS 只放行 `http://localhost:3000`（server.py:190），即网关域名。

## 数据流

用户消息 → ChatRequest（server.py:207）→ convert_to_langchain_messages（server.py:219）→ agent.astream → 三类 SSE 行（thread_id / intermediate_data / data 或 interrupt）→ 前端/网关解析。中断分支：流停 + pending_interrupts 挂账 → 前端 ChatInteractionMessage 弹模态 → 用户决议 → /chat/resume → Command(resume) → 续流（step_counter 从 server.py:598 恢复）。

## 设计决策

1. **内存表而非 DB**：HITL 挂账用进程 dict（server.py:168）换实现简单；代价是重启丢中断、uvicorn workers>1 时各 worker 各持一份（config.yaml:21 workers:1 正是配套约束）。要水平扩展得先把它外置 Redis。
2. **双格式中断载荷**：NAT 交互消息给新前端，legacy interrupt 给 proxy 兼容层（server.py:317-322 注释明说"Legacy format for proxy compatibility"），网关 response-processors.js:98 也再做一次 legacy→NAT 转换——两处冗余是迁移期保险。
3. **interrupt_on 默认空**：蓝图演示优先跑通主链路，HITL 作为可开启能力而非默认行为（server.py:140 注释"HITL disabled - uncomment to re-enable"）。
4. **MemorySaver**：checkpointer 进程内（server.py:137），thread_id 会话恢复只在进程生命周期内有效——与 pending_interrupts 同一持久化级别，刻意对齐。

## 新人提示

调试 HITL 最快路径：把 server.py:141-145 的注释解开重启，跑一次会触发 run_experiment 的对话，观察 Network 面板里 `/chat/stream` 停在 `interrupt:` 行、前端弹 Approve/Reject、`/chat/resume` 带 decisions 数组回来。读代码先看 server.py:337-430（中断捕获）再对照 server.py:561-668（恢复），两段结构镜像，diff 一遍就懂。改流协议记得同步三处：server yield、proxy response-processors、前端 chatTransform——三方共用同一组行前缀约定。
