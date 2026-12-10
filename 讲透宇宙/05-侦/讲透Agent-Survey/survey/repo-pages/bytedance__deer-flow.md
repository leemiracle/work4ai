# bytedance/deer-flow（仓一页）

> ★ 85296 · 深度 B · 图谱 653 节点／1376 边 · 知识层 69 页 · 克隆 symlink
> **一句话定位**：字节开源 super agent harness（DeerFlow 2.0）——双进程（LangGraph Server 跑 agent + FastAPI Gateway 暴露 REST）+ 配置驱动（config.yaml 字符串路径反射装载一切实现类）的单主代理架构，主代理按需拆活给子代理与沙箱。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **2.0 与 v1 零共享代码的地面重写**：README.md:11 自述 ground-up 重写——v1（`main-1.x` 分支）是 planner/researcher/reporter 多角色 LangGraph 图，2.0 彻底抛弃该形态，改 langchain v1 `create_agent` + `AgentMiddleware` 栈（onboarding/ONBOARDING.md L7、L11）
- **五服务拓扑一图可记**：LangGraph Server :2024（`backend/langgraph.json:9` 注册 make_lead_agent）、Gateway :8001、Frontend :3000、Nginx :2026 统一入口（`/api/langgraph/*`→2024、其余→8001）、Provisioner :8002 可选（onboarding/ONBOARDING.md L11）
- **harness/app 分层有 CI 牙齿**：app 可 import deerflow 框架包、反向被 `backend/tests/test_harness_boundary.py` 禁止（onboarding/ONBOARDING.md L11）
- **中间件栈即 agent 行为学**：磁盘 11 个 AgentMiddleware 分体验线（thread_data/title/clarification/todo）与健壮性线（loop_detection/dangling_tool_call/tool_error_handling/subagent_limit）（onboarding/ONBOARDING.md L51）
- **CLAUDE.md 是唯一当代准确文档**的代差样本：README 9 vs CLAUDE.md 10 vs 磁盘 11 三方中间件计数漂移（onboarding/ONBOARDING.md L73）

## 2 · 关键机制
- **make_lead_agent 组装线**（`agents/lead_agent/agent.py:257`）：`_build_middlewares`（agent.py:207）先装共享五件套（ThreadData/Uploads/Sandbox/DanglingToolCall/ToolError）再按需追加，Clarification 恒最后（agent.py:252）；子代理用精简链（onboarding/ONBOARDING.md L38、L49）
- **工具三源合一**：`get_available_tools`（`tools/tools.py:22`）= config 工具+内建交互工具（含条件 view_image）+MCP 缓存工具每次读盘——Gateway 改配置即刻生效（onboarding/ONBOARDING.md L40）
- **记忆闭环四段**：MemoryMiddleware 过滤（只留人类消息与无 tool_calls 的最终 AI 回复）→ MemoryUpdateQueue 30s 防抖队列（同 thread 新替旧）→ MemoryUpdater LLM 增量合并（置信度默认 0.7 过滤+max_facts 100 截断）→ 装配期 `<memory>` 标签注入；上传信息三道防线（中间件剥离/跳空轮/保存前句删除）——代码不信任 prompt 规则（explain/04-memory闭环.md L9-15、L29）
- **沙箱虚拟路径+温池**：agent 见 `/mnt/user-data/{workspace,uploads,outputs}`，物理落 `threads/{thread_id}/user-data/`；Docker 隔离 AioSandboxProvider（609 行）release 有真实动作——容器停入温池复用免冷启动（onboarding/ONBOARDING.md L42、L53）
- **子代理委派防递归**：内建注册表 general-purpose/bash，disallowed_tools 默认 `["task"]`；双线程池各 3 worker（onboarding/ONBOARDING.md L55）
- **dangling_tool_call 的位置精妙**：选 `wrap_model_call` 而非 before_model——后者只能追加到消息末尾，无法在悬空 AIMessage 正确位置插占位 ToolMessage（onboarding/ONBOARDING.md L51）
- **Gateway 刻意不做 MCP 初始化**：双进程各自缓存 MCP 工具，`app/gateway/app.py:45-49` 注释明示（onboarding/ONBOARDING.md L59）
- **ThreadState 双自定义 reducer**：merge_artifacts 保序去重、merge_viewed_images 空字典=清空（onboarding/ONBOARDING.md L41）

## 3 · 已知问题与边界
- **文档三方代差**：backend/CONTRIBUTING.md L66-127 仍写 `backend/src/` 旧布局（磁盘无此目录）；ARCHITECTURE.md 引用的 `mcp/manager.py`、`sandbox/local.py` 不存在——路径以磁盘为准，架构事实以 CLAUDE.md 为准（onboarding/ONBOARDING.md L74）
- **generate_spreadsheet 死规格**：CHART_TYPE_MAP 实测 25 键，SKILL.md 宣称 26 选项——有文档无映射，按 SKILL.md 调用报 Unknown tool（onboarding/ONBOARDING.md L75）
- **release「空操作」三层语义勿混**：local 进程内 release 确为 `pass`；但 `sandbox/middleware.py:66-78` after_agent 确实调用 release（「intentionally not called」注释陈旧）；AioSandbox 层温池回收有真实动作（onboarding/ONBOARDING.md L76）
- **skills 计数口径**：「13 技能」实为磁盘 17 个（README.md L28）；`vercel-deploy-claimable` frontmatter name=vercel-deploy 名实分离（onboarding/ONBOARDING.md L78）
- **图谱工具误报族**：函数体内延迟 import 是本仓规避循环依赖的标准手法（agent.py:258 等），报 import 缺边先怀疑这个（onboarding/ONBOARDING.md L79）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（拓扑+九步数据流+坑） | onboarding/ONBOARDING.md |
| lead agent 装配与中间件序 | explain/01-lead-agent装配.md |
| 记忆闭环（防抖队列+LLM 增量） | explain/04-memory闭环.md |
| 子代理委派链 | explain/05-subagents委派.md |
| 勘误精选（12 条源码级实证） | README.md |
| 章节全貌（69 页 wiki） | deepwiki/INDEX.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`README.md`；`onboarding/ONBOARDING.md`；`explain/04-memory闭环.md`；图谱元信息 `/usr-data/data2/repos/agent-repos/agent-projects/deer-flow/.understand-anything/meta.json`（258 文件@76803b82）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
