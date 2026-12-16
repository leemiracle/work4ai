# claw-code ONBOARDING（ultraworkers/claw-code @08106b0c, 2026-08-16, 195k★）

> 图谱基座：1880 节点/3041 边/16 层/16 步 tour；行号锚全部经源码核实。

## ① 仓库定位与一句话本质

claw-code 是 Claude Code 的开源复刻：**Rust 内核承载真正的 agent 运行时，Python 层只做上游 TS 源的移植审计镜像**。但第一重身份藏在 README——作者钉版"Claw Code is not the serious production project here"，这是 **agent-managed exhibit（agent 管理的博物馆展品）**（README.md L54-62）：真要干活去 LazyCodex / Gajae-Code，本仓是"用 agent 开发 agent 复刻"的活化石。

一句话本质：**治理账本与代码本体同等重要的工程标本**——8016 行 ROADMAP（122 节、#96-#695 pinpoint 台账）、`.omx/` 编排账本、CC2 看板与 Rust 内核共生，读代码前须接受"这个仓一半是元数据"。

## ② 架构总览：11 crate workspace

`rust/Cargo.toml` L2 以 `members = ["crates/*"]` 通配挂载 11 个 crate，统一版本 0.1.3、`publish = false`、`unsafe_code = "forbid"`，workspace 共享依赖仅 serde_json。11 crate 分四圈：

- **核心圈（runtime 为心脏）**：`runtime`（47 模块：会话/权限/prompt 组装/MCP 管道/对话循环）、`api`（Provider+OpenAI 兼容翻译+SSE+prompt 缓存）、`tools`（工具注册与执行）、`commands`（斜杠命令面）、`plugins`（插件域模型）。
- **主 bin**：`rusty-claude-cli`（产出 `claw` 二进制）。
- **外围**：`claw-analog`（不依赖大 CLI 的最小 harness，lib+bin 双 target）、`claw-rag-service`（SQLite+embedding 附件服务）、`telemetry`（请求画像）、`compat-harness`（上游 TS 清单提取）。
- **测试**：`mock-anthropic-service`（手写 TCP 假 Anthropic 服务，12 场景 mock parity）。

依赖方向刻意设计：commands 只依赖 plugins/runtime/serde_json，**不依赖 tools**（方向 tools→commands）。会话快照考古出三代形态：v0.1.0 仅 2 成员→6 成员→当前 11 crate，早期 core/tool-exec/mcp-client 已消失于重构。

## ③ 目录地图

```
claw-code/
├── README/PHILOSOPHY/ROADMAP(8016行)/PARITY/USAGE  # 治理文档群（L01）
├── rust/
│   ├── Cargo.toml              # workspace 根（L03）
│   └── crates/                 # 11 crate（L04-L14）
│       ├── runtime/ api/ tools/ commands/ plugins/
│       ├── rusty-claude-cli/   # claw 主程序（L12）
│       ├── claw-analog/ claw-rag-service/ telemetry/ compat-harness/
│       └── mock-anthropic-service/
├── src/                        # Python TS 归档移植层（L15，38 py）
│   ├── _archive_helper.py + 29 占位桩（读 reference_data/ 快照）
│   └── query_engine.py / runtime.py / models.py 等 39 个真实模块
├── tests/                      # Python 测试（L16）
├── .omx/                       # ultragoal(13 goals)+cc2 看板（L02）
├── .claude/                    # 本仓 claw 配置+12 冒烟会话样本
└── scripts/                    # CC2 看板生成/roadmap 取号/dogfood 探针
```

图谱 16 层与目录对应：L01-L03 治理与骨架、L04 Provider、L05-L09 runtime 五大域、L10-L12 工具面与 CLI、L13-L14 外围、L15-L16 Python 层与质量面。

## ④ 核心子系统

**runtime agent 循环（L06 层）**：`conversation.rs` 是一切的地基——`trait ApiClient`（L57）与 `trait ToolExecutor`（L62）双 trait 注入，`ConversationRuntime<C, T>`（L130）聚合 Session/权限/hook/用量/压缩阈值；`run_turn`（L325）驱动"模型→工具→模型"迭代循环。

**rusty-claude-cli REPL（L12 层）**：`main.rs` 19831 行单文件巨石（生产约 1.4 万行+内嵌测试 5.6 千行），调用链 `main`（L330）→`run`（L995）→`parse_args`（L1479，函数体 792 行至 L2270）→`enum CliAction`（L1163）分发；`impl LiveCli`（L7628）44 方法承载 REPL；`DEFAULT_MODEL` 硬编码 `anthropic/claude-opus-4-7`（L73）。配套 `input.rs`（rustyline 补全）、`render.rs`（markdown/ANSI 渲染）。

**tools（L10 层）**：`lib.rs` 10892 行单体——`GlobalToolRegistry`（L113）注册全部工具、`mvp_tool_specs`（L484）863 行规格清单、`execute_tool_with_enforcer`（L1369）权限感知执行分派（bash/文件/web/git/lsp/mcp）。

**api（L04 层）**：ProviderClient 按 Anthropic/Xai/OpenAI 三变体分派，openai_compat 翻译到 chat/completions 线格式，`sse.rs` 字节级流分帧，`prompt_cache.rs` 检测缓存击穿。

**plugins（L11 层）**：`lib.rs` 3863 行单文件承载全部插件域模型；`hooks.rs` 以 shell 子进程执行钩子，退出码协议 L203-206：`Some(0)`=Allow、`Some(2)`=Deny、其他=Failed。**契约收紧是勘误级事实**：`detect_claude_code_manifest_contract_gaps`（L1689）对 Claude Code 插件的 `skills`/`mcpServers`/`agents` 字段（L1695-1712）、`commands` 目录 glob 写法（L1715-1726）与三钩子外的生命周期钩子（如 SessionStart；白名单 L1730-1740 仅 PreToolUse/PostToolUse/PostToolUseFailure）一律**主动拒绝并给指引性报错**，非静默忽略——claw 只支持三钩子+结构化 commands。

**commands（L10 层）**：`lib.rs` 7183 行单文件，120+ 条 SLASH_COMMAND_SPECS 静态表、约 65 变体 SlashCommand 枚举、text+JSON 双渲染。

## ⑤ 关键数据流：一次 REPL turn 的生命周期

1. **输入**：`input.rs` rustyline 行编辑 → 斜杠命令走 commands 解析，自然语言进入 `run_repl`（main.rs L7048）。
2. **turn 准备**：`LiveCli::run_turn`（L7751）先 `prepare_turn_runtime`（含 hook 中止监控），构造 `CliPermissionPrompter`。
3. **循环心脏**（conversation.rs L325）：上轮若发生过压缩先跑 session 健康探测（#38）；`push_user_text` 后进入迭代循环——组装 `ApiRequest{system_prompt+messages}` → `api_client.stream()` → `build_assistant_message` 汇聚事件流 → 提取 `pending_tool_uses`；无工具调用即 break，有则逐个执行：**pre_hook → 权限闸门 → 工具执行 → post_hook**，结果回填 Session。
4. **双保险**：`max_iterations` 防循环失控（L351-356）；每轮尾部 `maybe_auto_compact`（#3106）防会话膨胀——压缩三函数在 `compact.rs`：`estimate_session_tokens`（L35）/`should_compact`（L41）/`compact_session`（L96），生成结构化摘要并保留尾部消息。
5. **收尾**：成功路径 `replace_runtime`+`persist_session` 落盘；失败路径 `shutdown_plugins`。请求侧全程有 telemetry 画像与 prompt_cache 击穿检测。

## ⑥ 设计决策与取舍

- **巨石单文件哲学**：main.rs 19831 行、tools 10892 行、commands 7183 行、plugins 3863 行、config.rs 3894 行——与"小模块深封装"教科书反其道：单文件+AGENTS.md 行号地图让 agent 一次上下文导航整个子系统，牺牲人类 review 粒度换 agent 可导航性。
- **契约主动收紧优于静默忽略**：plugins 对 Claude Code 全家桶字段给指引性报错（④节），用户立刻知道差异在哪，而非运行半路神秘失效。
- **行为对等优先**：mock-anthropic-service 从请求正文反扫 `PARITY_SCENARIO:` 标记路由 12 场景，钉版 Rust 与上游 TS 行为对等（PARITY.md 9 lane）——先证"没跑偏"再扩张功能。
- **死依赖诚实保留**：runtime/Cargo.toml L11 声明 `plugins` 依赖但 src/ 零引用；test_isolation.rs 同为零消费死资产（ROADMAP #41 在案）。
- **权限默认放行**：本仓 `.claude.json` 仅含 `permissions.defaultMode = "dontAsk"`——展品仓的信任模型与生产工具相反。

## ⑦ 新人上手路径（tour 16 步择要）

1. **第 1 步·定位**（L01）：README+PHILOSOPHY，先接受"展品"设定，否则会误解治理文件的分量。
2. **第 3 步·建图**（L03）：rust/AGENTS.md 的 11 crate 结构表+PARITY.md 的 9 lane 对等账。
3. **第 4-6 步·心脏与 Provider**（L06/L04）：conversation.rs 的 ConversationRuntime、compact.rs 压缩管线、api 三变体分派——一切上层功能的地基。
4. **第 7-8 步·安全闸门**（L07）：bash 预执行校验→权限求值→bwrap/unshare 沙箱三层兜底。
5. **第 11 步·巨石**（L12）：main.rs 从 L330 main 起步按调用链读，别顺序翻。
6. **第 14-16 步·外围与闭环**（L13-L16）：claw-analog / claw-rag-service / src/ Python 审计面（先读其 AGENTS.md）；mock parity 12 场景+output_format_contract 124 用例；install.sh 六步装出 claw 收官。

## ⑧ 常见坑与勘误

1. **安装坑**：crates.io 的 `claw-code` 包是废弃 stub，只打印改名提示；正名 `agent-code`，但那也不是本仓二进制——README.md L117-119 警告勿用 `cargo install claw-code`，要么源码 build 要么装上游 binary。
2. **src/*.py 不是真代码**：38 个 py 里 29 个是同构 `__init__.py` 元数据桩（TS 归档占位），靠 `_archive_helper.py` 的 `load_archive_metadata` 导入期读 reference_data 快照；真代码全在 rust/crates/。
3. **src/task.py 是破损自引用壳**：全文件只有 `from .task import PortingTask` 且无定义，导入即 ImportError——它是移植未完成的诚实标记，不要试图"修复"。
4. **插件兼容预期**：拿 Claude Code 原版插件来用会被主动拒绝（三钩子白名单外全拒），报错已给出 claw 侧等价路径（skills 从 `.claw/skills` 等本地根发现，plugins/lib.rs L1695-1700）。
5. **看板读法**：`.omx/cc2/board.md` 是脚本渲染的筛选摘要视图，规范数据源是 board.json（schema cc2.board.v1，732 项）；`.omx/ultragoal/goals.json` 是 13 条 stream goal（G001-G013）的运行时账本。
6. **向量维度陷阱**：claw-rag-service mock 注释声称"1536 dims match common OpenAI models"（embed.rs L31），实现却是 `const DIM: usize = 16`（L104）——mock 向量仅测试用。
7. **workspace 演化**：会话快照里 2/6 成员时代已过时（core/tool-exec/mcp-client 消失于重构），旧文档对不上号时以 `rust/Cargo.toml` 现状为准。
8. **模型默认值**：DEFAULT_MODEL 硬编码 `anthropic/claude-opus-4-7`（main.rs L73），CLAW_MODEL/ANTHROPIC_MODEL 可覆盖（L250）。

---

*understand onboarding 管线 · 锚核实于 git 08106b0c*
