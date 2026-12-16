# 08 · 工具注册表与执行分发：rust/crates/tools/src 三件套

## 角色定位

`rust/crates/tools/` 是 claw-code 的工具层心脏：把 runtime 的文件/bash/搜索原语、api 的模型能力、plugins 的插件工具组装成带权限元数据的工具清单，并承担"工具调用 → 权限检查 → 执行"的完整分发链。主文件 `tools/src/lib.rs` 高达 10892 行，是 sub-agent 循环的发动机。两个侧翼职责鲜明：`lane_completion.rs`（193 行）做 lane 完成态自动判定（多 agent 车道治理），`pdf_extract.rs`（548 行）是零依赖手写 PDF 文本抽取器。

crate 对上呈现三张脸：**静态清单**（`mvp_tool_specs()`，tools/src/lib.rs:484——12 个内建工具的 ToolSpec 表）、**动态注册表**（`GlobalToolRegistry`，tools/src/lib.rs:113——插件工具+运行时工具+enforcer 三元容器）、**执行器**（`SubagentToolExecutor` 实现 runtime 的 `ToolExecutor` trait，tools/src/lib.rs:5361）。三张脸共用 `required_permission: PermissionMode` 元数据，权限模型贯穿始终。

## 内部结构

**lib.rs 开场是全仓最壮观的 import 之一**：`use runtime::{...}`（tools/src/lib.rs:17-34）横跨 18 行、收编 45 个顶层条目——从 `execute_bash`/`edit_file_in_workspace` 等函数，到 `lsp_client::LspRegistry`/`mcp_tool_bridge::McpToolRegistry`/`task_registry::TaskRegistry`/`team_cron_registry::{CronRegistry, TeamRegistry}`/`worker_boot::{WorkerReadySnapshot, WorkerRegistry, WorkerTaskReceipt}` 等子模块类型，再到 `PermissionMode`/`Session`/`ConversationRuntime`/`ToolExecutor` 等对话循环核心。这条 use 就是 tools↔runtime 耦合面的完整清单，图谱期被解析成一束高权重 import 边。

紧接着六个进程级单例（tools/src/lib.rs:39-73）：`global_lsp_registry`（L39）、`global_mcp_registry`（L45）、`global_team_registry`（L51）、`global_cron_registry`（L57）、`global_task_registry`（L63）、`global_worker_registry`（L69）——全部 `OnceLock` 惰性初始化，注释 L38 明言"session 内跨工具调用共享"。

核心类型群：`ToolSpec`（tools/src/lib.rs:105-110）四字段，`input_schema` 是 `serde_json::Value`（schema 即数据）；`GlobalToolRegistry`（L113-117）= `plugin_tools` + `runtime_tools` + `enforcer: Option<PermissionEnforcer>`；构造链自带防冲突——`with_plugin_tools`（L137）先收 mvp 名集（L138-141），插件名撞内建名报"conflicts with a built-in tool name"（L146-150），互重名也报（L151-153）；`with_runtime_tools`（L163）对 mvp+插件名链式去重（L167-184）。`normalize_allowed_tools`（L196 起）解析 `--allowedTools`：逗号/空白分词（L222-225）、别名映射（L214-218）、未知名报 `invalid_tool_name` 附可用清单与别名提示（L226-232）。

`mvp_tool_specs()`（tools/src/lib.rs:484）是 12 工具静态表，权限梯度清晰：bash=**DangerFullAccess**（L505）、read_file=ReadOnly（L520）、write_file/edit_file=**WorkspaceWrite**（L534、L550）、glob_search/grep_search=ReadOnly、WebFetch/WebSearch=**DangerFullAccess**、TodoWrite=WorkspaceWrite、Skill=ReadOnly、Agent=**DangerFullAccess**、ToolSearch 兜底。

**执行分发核心** `execute_tool_with_enforcer`（tools/src/lib.rs:1369，其上挂 `#[allow(clippy::too_many_lines)]` 与 `#[aspect(LoggingAspect::new().log_args().log_result())]` L1367-1368——切面宏自动记参数与结果日志）。`match name`（L1374）逐工具走"分类→检查→执行"三步：`"bash"` 臂先 `classify_bash_permission(&bash_input.command)`（L1376-1378）动态定权限档，再 `maybe_enforce_permission_check_with_mode`（L1379，函数体 L1505），最后 `run_bash`；read/write/edit/glob/grep 五臂各有 `classify_read_path_permission`/`classify_file_path_permission` 等分类器，WebFetch 臂直接钉死 DangerFullAccess（L1405-1411）。两个公开入口：`execute_tool`（L1363）不带 enforcer 直执行；`enforce_permission_check`（L1349-1361）供外部单独问询——拒绝时把 `Denied.reason` 抽成 Err 字符串。

**SubagentToolExecutor**（tools/src/lib.rs:5342-5374）：`impl ToolExecutor for SubagentToolExecutor`（L5361）的 `execute` 先过 allowed_tools 白名单（经 `canonical_allowed_tool_name` 归一，L5363-5369，未启用报"not enabled for this sub-agent"），再解析 JSON 入参（L5370-5371），落入 `execute_tool_with_enforcer`（L5372）。装配点在 `build_agent_runtime`（L4214 起）：`SubagentToolExecutor::new(allowed_tools).with_enforcer(PermissionEnforcer::new(permission_policy.clone()))`（L4222-4223），随即连同 `ProviderRuntimeClient`/`Session` 喂给 `ConversationRuntime::new`——sub-agent 循环三件套在此合龙。`tool_specs_for_allowed_tools`（L5375-5385）按白名单过滤 mvp 表；`convert_messages`（L5381 起）把内部 `ConversationMessage` 翻译回 api 层 `InputMessage`（System/User/Tool 三角色统一映射 "user"，L5387-5391；四类 ContentBlock 逐块搬运）。

**lane_completion.rs**：`detect_lane_completion`（lane_completion.rs:23-72）五道闸全过才判完成——无 error（L29）、状态 completed/finished（L34-38）、无 current_blocker（L41）、测试绿（L46）、代码已推送（L51）；全过产出 `green_level: 3`（Workspace green，L58）且 `completed: true`（L64）的 `LaneContext`。`evaluate_completed_lane`（L76-96）搭两规则 `PolicyEngine`：`closeout-completed-lane`（LaneCompleted AND GreenAt{3} → CloseoutLane，优先级 10，L78-86）与 `cleanup-completed-session`（优先级 5，L87-92）。注意两函数都挂 `#[allow(dead_code)]`（L22、L75）——**当前是休眠能力**；模块 doc（L1-9）自述补的是"`LaneContext::completed` 曾是没人自动置位的被动 bool"这个缺口。

**pdf_extract.rs**：手写极简抽取管线。`extract_text_from_bytes`（pdf_extract.rs:22-75）裸扫 `stream`/`endstream` 关键字（L27、L35），回看最多 512 字节字典窗口判 `/FlateDecode`（L42-44），flate2 解压（`inflate` L78-85），`extract_bt_et_text`（L94-144）只在 BT/ET 标记间（L101、L105）认四个文本显示算子：`Tj`（L114）、`TJ` 数组（L123，`extract_tj_array` L215 拼接）、`'` 与 `"` 换行显示（L133）。`extract_parenthesized_string`（L154-212）处理括号嵌套与 PDF 转义（含最多 3 位八进制，L186-202）。应用层入口 `maybe_extract_pdf_from_prompt`（L295-306）：用户提示里出现 `.pdf` 路径（`looks_like_pdf_path` L278-288）且文件存在就自动抽文本——模型读 PDF 不需要专门工具。

## 外部连接

- **runtime（最大依赖）**：L17-34 巨型 use 为证；反向地 runtime 提供 `ToolExecutor` trait、全部 workspace 文件操作函数与 `PermissionEnforcer`。
- **api**：L9-14 引入 `ProviderClient`/`MessageRequest`/`ToolDefinition` 等——sub-agent 自己发 API 请求（L4218 `ProviderRuntimeClient::new`）。
- **plugins**：L15 `PluginTool` 注入注册表第一元。
- **测试消费者**：`mod tests`（tools/src/lib.rs:6829）从 L6845-6847 导入 `mvp_tool_specs` 与 `GlobalToolRegistry`，L6919/6928/6957 直接测 spec 表，L7666 测 `builtin().with_enforcer(...)` 执法路径，L10397/L10410 两个 helper 用 `mvp_tool_specs().into_iter().fold(...)` 逐工具建策略——**两者都被自身测试模块密集消费**；另有集成测试 tools/tests/path_scope_enforcement.rs 专测路径域执法。
- claw-analog 与 rusty-claude-cli 不直接用本注册表（claw-analog 自带精简工具集，见 10 篇），tools 的主要宿主是 sub-agent 路径。

## 数据流

sub-agent 一次工具调用的完整旅程：

1. `ConversationRuntime` 吐 tool_use 块 → `SubagentToolExecutor::execute`（L5362）接住。
2. 白名单闸（L5363-5369）：`canonical_allowed_tool_name` 归一后查 `allowed_tools`。
3. JSON 解析（L5370）→ `execute_tool_with_enforcer`（L1369）按名分派。
4. 分类器定档（如 `classify_bash_permission` L2190）→ enforcer 判定（接 07 篇四判定口）→ 放行才 `run_*`。
5. 结果 String 上浮回 tool_result 消息（`convert_messages` L5381 的反向对称面）。

六个全局注册表（L39-73）在这条流之外提供横切能力：LSP 补全、MCP 桥接、team/cron/task/worker 会话级状态——执行体内按需取单例，不随调用传参。

## 设计决策

- **权限档位进 ToolSpec 而非运行时配置**：`required_permission` 是静态字段（L109），分类器只在 bash/路径类工具动态升档——静态默认+动态收紧，避免全动态的不可预测。
- **名字冲突三重防**（L137-188）：插件 vs mvp、插件 vs 插件、runtime 工具 vs 全体——注册期拒绝重名，而非执行期二义分派。
- **切面宏记日志**（L1368）：几十个分发臂的入参/结果统一记录，不用每臂手写 log——10 万行文件里省掉的样板极可观。
- **PDF 抽取零依赖手写的取舍**：不引 pdf crate，代价是不支持加密/字体子集/非文本页（doc 注释 pdf_extract.rs:12-14 明言"非文本页或加密 PDF 返回空串而非报错"），收益是编译面干净、行为完全可测——tests 里 `build_simple_pdf`（L315-359）连 xref 表都手工字节拼装。
- **lane_completion 的 dead_code 标注是诚实债**：能力写好了但接线未发生，`#[allow(dead_code)]` 把"未接线"留在源码里。
- **单例 OnceLock 而非依赖注入**：六注册表（L39-73）简化执行签名，代价是测试要串行化。

## 新人提示

- 读 `execute_tool_with_enforcer` 别想一次读完：L1374 的 match 几十个臂，先抓"分类→检查→执行"骨架再按需读单臂；改臂必须同步改对应 `classify_*`，否则权限档位与实际行为脱节。
- 新增内建工具清单：mvp 加 spec（L484 起）→ match 加臂（L1374 起）→ 查 `canonical_allowed_tool_name`（L437）是否需别名归一 → 跑 tests（会点名 spec 数量与名字）。
- `allowed_tools` 存 **canonical snake_case 名**（L5365 归一后比对），用户输入可能是别名或驼峰——调试"明明传了却说 not enabled"先查别名表（L214-218）。
- pdf_extract 的测试构造器（L315、L362）是理解 PDF 结构的活教材（Catalog/Pages/Page/Contents 四对象+xref+trailer）；但别用它解析真实扫描件——只认 BT/ET 间文本算子。
- lane_completion 当前休眠（L22/L75），激活前需先接 PolicyEngine 消费端，否则判定结果无人消费。
