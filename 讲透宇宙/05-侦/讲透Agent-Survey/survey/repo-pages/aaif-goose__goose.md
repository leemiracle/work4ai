# aaif-goose/goose（仓一页）

> ★ 56513 · 深度 B · 图谱 4437 节点／9220 边 · 知识层 52 页 · 克隆 symlink
> **一句话定位**：Block 开源、现归 AAIF 基金会治理的 Rust AI agent 全家桶——同一套核心引擎长出桌面（Electron）/CLI/HTTP API 三种形态，15 家以上 providers、70 个以上 MCP extensions、recipe/skills/cron/权限审批/本地 Whisper 完整工程能力（onboarding/ONBOARDING.md L7）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **架构铁律「非平凡功能一律进 goose crate，各端只做调用」**：CLI/goosed/ACP 都是 crates/goose 引擎的薄壳；换模型、换前端、换接入协议互不牵连（onboarding/ONBOARDING.md L9）。
- **12 条源码级实证勘误钉版**：subagent 委派不在 agent.rs、scheduler 对 scheduled job 硬编码 retry_config: None（recipe.retry 无效）、ToolPermissionStore 死代码等（README.md L39-L52）。
- **5063 个模型的 canonical 目录**：goose-providers crate 内联 canonical_models.json 免网络解析限额（onboarding/ONBOARDING.md L34）。
- **两代 reply 端点并存=渐进迁移活标本**：一代绑死 POST 不可重连；二代总线+512 重放缓冲+单调 seq 断线补发（README.md L51）。
- **五检查员安全管线**：Security→Egress→Adversary→Permission→Repetition 以 permission 决定为基线、其余只收紧不放松（tool_inspection.rs:243）（README.md L50）。

## 2 · 关键机制
- **reply 主循环**：agent.rs（3395 行）——reply（:1406）入口→reply_internal（:1616，约 800 行）跑真循环：每轮会话交 provider 流式消费，工具请求经 dispatch_tool_call（:916）分发；reply_parts.rs:141 每轮准备工具与系统提示词（onboarding/ONBOARDING.md L32）。
- **Provider trait 三路线**：base.rs:460 定义 pub trait Provider（stream 在 :469）；托管 API/CLI coding agent（子进程驱动）/本地推理三分支；openai_compatible.rs 通道构造器被大量第三方复用（onboarding/ONBOARDING.md L34）。
- **MCP 扩展机制**：ExtensionManager（extension_manager.rs:743 起，2932 行）管 stdio/http/unix socket/oauth 多传输；内置扩展在 goose-mcp lib.rs:57 注册四件套（autovisualiser/computercontroller/memory/tutorial），spawn_and_serve 进程内 DuplexStream 伺服——不起子进程（onboarding/ONBOARDING.md L36）。
- **ACP 协议层**：GooseAcpAgent（server.rs:203）管会话生命周期；自定义方法分发由 goose-acp-macros 过程宏编译期把约 60 个 _goose/unstable/* 方法生成 JSON-RPC 分发器，wire 契约在 acp-schema.json（144 个 $defs）（onboarding/ONBOARDING.md L38）。
- **会话持久化**：SQLite 三表+13 版迁移链+BEGIN IMMEDIATE（建表语句 session_manager.rs:730/746/779）；import_formats 能转换 claude_code/codex/pi 四种外来会话格式（onboarding/ONBOARDING.md L44；README.md L30）。
- **上下文压缩**：context_mgmt/mod.rs（815 行）触发自动压缩与工具响应裁剪，token_counter.rs tiktoken+LRU 全程计数（onboarding/ONBOARDING.md L13、L44；README.md L35）。
- **schema 生成链+自测配方（CI 强制）**：server 改路由必须 just generate-openapi（105 路径/115 操作）重生成前端客户端，漂移守卫 ci.yml:190 强制执行；goose-self-test.yaml（447 行）让 goose 用自己的工具测自己（onboarding/ONBOARDING.md L71-L72）。

## 3 · 已知问题与边界
- **两处死活代码甄别**：scheduler.rs:923 调度路径 retry_config: None 硬编码——recipe.retry 对 scheduled job 无效、Temporal 调度器已移除；permission_store.rs 的 ToolPermissionStore 全仓零消费者，活权限表=config/permission.rs 的 PermissionManager（permission.yaml），LLM 判官工具名 platform__tool_by_tool_permission 非 read_only_check（README.md L48-L49）。
- **subagent 禁止嵌套是架构性的**：subagent_handler.rs:141 新建独立 Agent+白名单扩展后复用同一 reply()——引擎无 parent 字段，无 nest/depth 守卫（README.md L41）。
- **goosed 入站头甄别**：只有 X-Secret-Key 与 Last-Event-ID 两个头；agent-session-id/agent-working-dir 是注入 MCP CallToolRequest._meta 的字段+task-local（README.md L45）。
- **生成物绝对勿手改**：openapi.json/types.gen.ts/acp-schema.json 全是生成链产物——改 Rust 忘跑 just generate-openapi，CI schema-check 直接红；crates/goose-server/ui/desktop/openapi.json 是 60KB 旧副本别改错（onboarding/ONBOARDING.md L79-L80）。
- **i18n 陷阱**：非英文目录无完备性闸门（tr 键 1610 多于 en 1586）；en.json 运行时不加载（onboarding/ONBOARDING.md L86）。
- **图谱 scanner 盲区与页数口径**：Rust 跨 crate use 靠源码重扫补齐（179 条）；GitHub workflow steps 提取恒空（PyYAML 补扫）；React.memo const 组件 extractor 全漏手工补建（onboarding/ONBOARDING.md L82）；DeepWiki 页数 README「51 页 100%」vs REPOS.tsv 52，引言块采后者。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/02-透/讲透goose/onboarding/ONBOARDING.md（8 节 97 锚，16 层地图+3 天计划） |
| reply 引擎 | 同目录 explain/01-agent-reply-engine.md（六出口漏斗） |
| 扩展/会话 | 同目录 explain/03-mcp-extension-manager.md、05-session-persistence.md |
| 压缩与调度 | 同目录 explain/10-context-compaction.md、11-recipe-scheduler.md |
| 章节全貌 | 同目录 deepwiki/INDEX.md（11 章） |
| 图谱元信息 | /usr-data/data2/repos/aaif-projects/repos/goose/.understand-anything/（@390dfb8c，1350 文件）——README.md L16 |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/02-透/讲透goose/{README.md、onboarding/ONBOARDING.md}（explain 篇名经 README 索引表转述）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `agent.rs:1616`）系原写手逐条回源核实（onboarding 14 锚独立抽验全命中），本页照抄未重验。转述声明：未重跑任何基准。
