# 05 · Copilot 线：平台内嵌的 Claude Code 式智能体

## 一、角色定位：第二个执行引擎

`backend/copilot/`（156 个 py 文件，find 实测；图谱 L7 计 159 节点）是平台内嵌的 LLM 智能体——用户在 builder 里对话式改图、装 Block、查问题，背后就是它。与篇 03 的图执行引擎并列为**第二个执行引擎**：图引擎跑确定性 DAG，Copilot 跑开放对话 + 工具调用。进程形态独立成容器（compose 的 copilot_executor），入口 `copilot/executor/manager.py:57` 的 `class CoPilotExecutor(AppProcess)`（526 行文件）；`app.py` 全量模式下它还是**前台进程**（七服务最后一个，退出即全停）。值得先钉一个事实：**copilot/ 目录在 161 个本地未提交修改之外**（`git status --porcelain | grep copilot` 为空）——本仓汉化 WIP 没碰这条线，此处代码与上游 HEAD 一致。

架构上 Copilot 是"**Claude Code CLI 的托管化**"：会话状态以 JSONL transcript 持久化，工具面复刻文件读写/搜索/子代理那套，安全面用 hooks 拦截。平行双实现：`copilot/baseline/service.py`（基线路径）与 `copilot/sdk/`（SDK 路径）并存演进。

## 二、内部结构：2513 行 service.py 与 846 行单生成器

`copilot/sdk/service.py` 单文件 **2513 行**（wc -l 实测），AST 现场测量函数长度：最长的是 `stream_chat_completion_sdk`（`service.py:1668` 起）——**846 行的单一 async 生成器**；次长 `_run_stream_attempt`（`:1178`，488 行）、`_dispatch_response`（`:949`，110 行）。为驯服这个巨兽，代码拆出可测状态对象 `_StreamContext`（`service.py:277`）承载流式重试的全部中间态。围绕它的支撑件：`sdk/tool_adapter.py`（工具桥接）、`sdk/security_hooks.py`（安全钩子）、`sdk/compaction.py`（`CompactionResult:32`/`emit_compaction:81`）、`rate_limit.py`（572 行）、`prompting.py`（363 行）、`token_tracking.py` 与 `stream_registry.py`。

**上下文压缩阶梯**是 service.py 的核心生存策略：`_reduce_context`（`service.py:305-332`）两段式——首次重试用 `compact_transcript` 做 LLM 摘要压缩（`:322-325`），压缩失败或再次失败则**整个丢弃 transcript、仅从 DB 消息重建查询**（docstring `:314-316`）。流式循环内 `pending_task.cancel()`（`service.py:537`）配合显式"不中途取消 `__anext__`"的纪律（`:497-499` 注释），是 asyncio 取消语义的精细现场。

## 三、外部连接：transcript 迁移兼容层与 execution_context

**transcript 体系（迁移现场）**：`copilot/transcript.py`（**1247 行**）是正主——文件头（`transcript.py:1-11`）自述机制：Claude Code CLI 把会话持久化为 JSONL（每行一对象）；SDK 的 Stop hook 触发时读文件、剥除进度条目与陈旧 thinking 块（`strip_progress_entries`/`strip_stale_thinking_blocks`），上传桶存储（生产 GCS、自托管本地文件系统），下一轮下载写临时文件传 `--resume` 重建全对话。而 `sdk/transcript.py`（48 行）与 `sdk/transcript_builder.py`（10 行）是**纯迁移兼容层**：头注明言"canonical implementation now lives at backend.copilot.transcript"（`sdk/transcript.py:1-8`），17 个公共符号原位再导出（`:10-28`），让 SDK 包内旧的 `from .transcript import ...` 零改动存活——一次教科书级的"实现搬家、门面留壳"重构。

**execution_context（每轮上下文）**：`copilot/context.py` 用一组 ContextVar 承载当前执行环境——`_current_project_dir`（`:38`，路径校验用）、`_current_user_id`（`:40`）、`_current_session`（`:41-43`）、`_current_sandbox`（`:44-46`，E2B 沙箱）、`_current_sdk_cwd`（`:47`）、`_current_permissions` 能力过滤器（`:51-53`）。统一入口 `set_execution_context()`（`context.py:70-83`）一次写入，工具处理器经 `get_execution_context()`（`:86`）/`get_current_permissions()`（`:91`）读取。`encode_cwd_for_cli`（`:56-63`）复刻 Claude CLI 的目录名编码（非字母数字全替换为 `-`）。

**子代理治理（现场勘误）**：任务书所谓"预算随深度衰减"**未发现字面机制**——实际存在的是三件套：①**并发槽位**：`sdk/security_hooks.py` 的 `max_subtasks` 默认 **3**（`:161`），Task 工具（CLI v2.x 更名 Agent，`:209` 注释区）超限直接 deny（`:218-227`），后台异步代理同样计数（`:211-213`），槽位预约/释放在 `:248-258`；②**file-ref 展开预算**：`sdk/file_ref.py` 单引用上限 `_MAX_EXPAND_CHARS = 200_000`（`:82`）、总量 `_MAX_TOTAL_EXPAND_CHARS = 1_000_000`（`:84`），耗尽注入占位文本（`:284-287`）；③上述压缩阶梯。**级联 cancel** 体现在异常面：`BaseException` 捕获区分 `CancelledError` → "Session cancelled"（`service.py:2322-2327`）与流级 "Streaming cancelled"（`:2149`）。另有 20 层 Block 嵌套上限（`sdk/retry_scenarios_test.py:968`）。

## 四、数据流：一轮对话的生命周期

前端 SSE（`/api/chat`，篇 02 的 chat 路由）→ `stream_chat_completion_sdk` 起流 → 每轮先 `set_execution_context` 注入用户/会话/沙箱/权限 → 拉 transcript（无则冷启动）→ LLM 流式响应经 `_dispatch_response` 分发为 SSE 事件 → 工具调用经 `tool_adapter` 路由：E2B 文件工具**替换** SDK 内建 Read/Write/Edit/Glob/Grep（`tool_adapter.py:562`），Read 恒常保留读截断结果（`:573`），Task/Agent + WebSearch + TodoWrite 白名单常驻（`:593-596`）；每次工具调用先过 `permissions.py` 的 `apply_tool_permissions`（`permissions.py:355`，432 行文件）与 security_hooks 双闸 → 会话结束 Stop hook 触发 transcript 上传 → 下一轮 `--resume`。工具面现场计数：`copilot/tools/` 下 64 个 py、`class *Tool(BaseTool)` **38 个**（剔测试 37）——图谱"76 工具"是含 E2B 桥接与内建的宽口径，引用注意。

## 五、设计决策：为什么长成这样

**复刻 Claude Code 而非自研 agent 循环**，赌的是 CLI 生态的成熟度（JSONL 会话、--resume、hooks、子代理），平台只做托管壳：桶存储替代本地盘（`transcript.py:9-10`）、ContextVar 替代进程全局、E2B 沙箱替代本机执行。**846 行单生成器**是反面：流式状态机复杂度集中爆发，`_StreamContext` 与 `_run_stream_attempt` 的拆分是正在进行的驯服动作；读它要带着"这是活的重构现场"预期。**迁移留壳**（sdk/transcript 再导出）换来了 baseline 与 SDK 双路径共享一份实现而不交叉依赖——兼容层成本低（48+10 行）但必须有人记得最终删除。**子代理并发而非深度限制**：治理目标选了"同时跑几个"而非"嵌套多深"，因为 spawn 并发才是资源压力的真实来源，深度由 20 层 Block 嵌套上限兜底。

## 六、新人提示

- 读 service.py 别顺序读：先 `_StreamContext:277` → `_reduce_context:305` → `_run_stream_attempt:1178` → `stream_chat_completion_sdk:1668`，846 行主生成器最后啃。
- transcript 找"正主"去 `copilot/transcript.py`；`sdk/transcript.py` 是壳，改实现改错地方会双份漂移。
- 排查"工具被拒"看两道闸：`permissions.py:355`（能力面）与 `security_hooks.py:218`（子代理并发），日志关键词 "Sub-agent limit reached"。
- copilot 目录与 161 文件 WIP 无关（git 实测），此处行号与上游 HEAD 同基线——引用相对安全。
- 基线路径（`baseline/service.py`）与 SDK 路径并存，看清楚入口在用哪条再下结论；两边的 transcript 集成测试（`baseline/transcript_integration_test.py`）是行为契约的最好文档。

---
*锚点基线：commit ef477ae4（copilot 目录无本地修改，git status 实测）；行号锚全部 grep -n/cat -n/AST 现场核实于 2026-11-21。*
