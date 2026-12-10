# ultraworkers/claw-code（仓一页）

> ★ 194966 · 深度 A · 图谱 1880 节点／3041 边 · 知识层 36 页 · 克隆 full
> **一句话定位**："Claw Code is not the serious production project here"——Claude Code 开源复刻：Rust 11 crate workspace 内核+Python 移植审计层，作者钉版它是 **agent-managed exhibit（agent 管理的展品）**：治理账本（8016 行 ROADMAP/.omx/ 看板）与代码本体同等重要（onboarding/ONBOARDING.md L7-L9）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **Claude Code 的可读实现**：黑盒观察（讲透ClaudeCode-REA）之外的另一条路——runtime 的会话/权限/prompt 组装/对话循环全部开源可读；README 推荐与 REA 06 权限沙箱/10 上下文持久化两册对读（深资产 README.md L30）。
- **能力卡 29 条（a7/b6/c5/d5/e7）+9/10 直列 6**：barrel crate 可见性契约、无 IO 纯函数执法器+三闸纵深、五层深合并配置、mock 上游行为对等等（深资产 README.md L14；CAPABILITY.md L12、L30、L74、L94）。
- **两线协作+独立抽验的质量样板**：f22 线完成图谱/onboard/explain，understand-queue 线采纳免重做、独立复核 130+ 行级锚/28 文件全中并核出两处计数错误——Tai-e 协议第 7 例（深资产 README.md L4、L20-L26）。
- **巨石单文件是刻意的 agent 可导航性设计**：main.rs 19831 行、tools 10892 行——「让 agent 一次上下文导航整个子系统，牺牲人类 review 粒度换 agent 可导航性」（onboarding/ONBOARDING.md L69）。

## 2 · 关键机制
- **11 crate workspace 四圈**：核心圈（runtime 心脏 47 模块/api/tools/commands/plugins）+主 bin rusty-claude-cli+外围（claw-analog/claw-rag-service/telemetry/compat-harness）+测试 mock-anthropic-service；依赖方向刻意 tools→commands（onboarding/ONBOARDING.md L13-L20）。
- **runtime agent 循环**：conversation.rs 双 trait 注入（ApiClient L57+ToolExecutor L62）→ConversationRuntime<C,T>（L130）聚合 Session/权限/hook/用量/压缩阈值；run_turn（L325）驱动「模型→工具→模型」迭代（onboarding/ONBOARDING.md L47、L63）。
- **turn 双保险**：max_iterations 防循环失控（L351-356）；每轮尾部 maybe_auto_compact——compact.rs 三函数（L35/L41/L96）生成结构化摘要保留尾部（onboarding/ONBOARDING.md L64）。
- **沙箱与权限执行双柱**：sandbox.rs 管「命令跑在什么隔离环境里」（OS 级，零项目内依赖）、permission_enforcer.rs 管「允不允许发生」（策略级）——二者互不引用；后者 20 个测试含带编号加固回归（#2 read-only bypass/#1 path traversal）（explain/07-sandbox-permission.md L5、L7）。
- **工具=带权限元数据的数据**：tools/lib.rs 10892 行单体，mvp_tool_specs（L484）863 行，现场计数 55 条 ToolSpec（24 全权/24 只读/7 工作区）（深资产 README.md L24）。
- **插件契约主动收紧**：对 Claude Code 的 skills/mcpServers/agents 字段与白名单外钩子一律主动拒绝并给指引性报错；hooks 退出码协议 Some(0)=Allow、Some(2)=Deny、其他=Failed（hooks.rs L203-206）（onboarding/ONBOARDING.md L55）。
- **行为对等优先**：mock-anthropic-service 从请求正文反扫 PARITY_SCENARIO: 标记路由 12 场景，钉版 Rust 与上游 TS 行为对等（PARITY.md 9 lane）（onboarding/ONBOARDING.md L71）。

## 3 · 已知问题与边界
- **安装坑**：crates.io 的 claw-code 包是废弃 stub 只打印改名提示（正名 agent-code 也不是本仓二进制）——README.md L117-119 警告勿 cargo install（onboarding/ONBOARDING.md L86）。
- **src/*.py 不是真代码**：38 个 py 里 29 个是 TS 归档占位桩；src/task.py 是破损自引用壳（导入即 ImportError）——移植未完成的诚实标记（onboarding/ONBOARDING.md L87-L88）。
- **向量维度陷阱**：claw-rag-service mock 注释声称 "1536 dims"（embed.rs L31），实现却是 const DIM: usize = 16（L104）（onboarding/ONBOARDING.md L91）。
- **权限默认放行**：本仓 .claude.json 仅含 permissions.defaultMode = "dontAsk"——展品仓信任模型与生产工具相反（onboarding/ONBOARDING.md L73）。
- **死依赖诚实保留**：runtime/Cargo.toml L11 声明 plugins 依赖但 src/ 零引用（onboarding/ONBOARDING.md L72；ROADMAP #41 在案）；纠错也要双向验证——对批 17 回执的「纠错」本身查错了文件（深资产 README.md L25）。
- **DeepWiki 页数三口径**：讲透AgentEco INDEX 头「结构 30 页」、深资产 README 状态表「TRUE_100（35 页）」=讲透AI-10K/ultraworkers__claw-code/deepwiki/ 副本（README.md L10）、REPOS.tsv dw_pages=36，引言块采 REPOS.tsv。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透Data2补齐/ultraworkers_claw-code/onboarding/ONBOARDING.md（8 节 47 锚，16 步 tour 择要） |
| 沙箱与权限（最值得学） | 同目录 explain/07-sandbox-permission.md |
| 插件契约/会话 | 同目录 explain/06-plugins.md、03-session.md |
| REPL 巨石读法 | 同目录 explain/02-cli-main.md |
| 可复用模式 | 讲透宇宙/05-侦/讲透Understand队列/claw-code/CAPABILITY.md（29 条）+CAPABILITY-SKILL-CANDIDATES.md |
| 章节全貌 | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/ultraworkers_claw-code/deepwiki/INDEX.md（结构 30 页） |
| 图谱元信息 | 仓内 .understand-anything/（@08106b0c，276 文件，validate 0/0）——深资产 README.md L11 |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 深资产目录（讲透宇宙/05-侦/讲透Understand队列/claw-code）只存能力卡两件；onboarding/explain 按其 README 指针在 讲透Data2补齐/ultraworkers_claw-code/——本页读过的源件：深资产 {README.md、CAPABILITY.md}；Data2补齐 {onboarding/ONBOARDING.md、explain/07（节选）}；讲透AgentEco deepwiki/INDEX.md。共 5 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 conversation.rs 的 run_turn 锚）系原写手逐条回源核实（能力卡另经独立抽验 130+ 锚全中），本页照抄未重验。转述声明：未重跑任何基准。
