# 09 · 斜杠命令巨库：rust/crates/commands/src/lib.rs（7183 行）

## 角色定位

`rust/crates/commands/src/lib.rs` 是 claw-code 的斜杠命令中枢：140 个命令规格表、SlashCommand 解析/校验/建议、以及 /plugins /agents /skills /mcp 四大子系统的完整处理器（安装/卸载/枚举/报告渲染，文本与 JSON 双格式）全部在这一个文件里。它有一条罕见的干净分界线：**L5402-5403 起是全文件唯一的 `#[cfg(test)] mod tests`，一路铺到文件尾（L5403-7183，约 1780 行、52 个测试函数）**——生产代码与测试代码五五开，中间没有第二个测试岛。

它的 crate 边界也很清爽：依赖只有 plugins 与 runtime 两个内部 crate（commands/src/lib.rs:7-14 引入 `PluginManager`/`compact_session`/`ConfigLoader`/`McpConfigCollection`/`Session` 等），下游消费者恰好三个——rusty-claude-cli/Cargo.toml:14、tools/Cargo.toml:10、compat-harness/Cargo.toml:9 都声明了 `commands = { path = "../commands" }`。CLI 负责 REPL 交互，commands 负责纯逻辑：给定输入字符串与 cwd，产出结果字符串或 JSON。

## 内部结构

按行号自然分成四大段：

**第一段：规格与类型（L16-1197）**。`CommandSource`（Builtin/InternalOnly/FeatureGated 三源，commands/src/lib.rs:23-26）先立清单骨架；随后是本文件的灵魂 `SLASH_COMMAND_SPECS`（commands/src/lib.rs:60 起，140 条 `SlashCommandSpec`）。规格五字段（commands/src/lib.rs:46-52）：name、aliases（仅 5 条非空）、summary、argument_hint、**resume_supported**（73 条 true——直接决定 `/resume` 能恢复哪些命令）。配套枚举 `SlashCommand`（commands/src/lib.rs:1048）与规格一一对应。

**第二段：解析与校验（L1198-2108）**。`SlashCommandParseError`（commands/src/lib.rs:1198）实现 Display（L1210）；`impl SlashCommand`（L1218）提供 `parse`（L1219）与 `slash_name`（L1227）——后者那个把每个变体映成 "/xxx" 的 match 从 L1240 一直铺到 L1333。校验总入口 `validate_slash_command_input`（commands/src/lib.rs:1304）：非 `/` 开头返回 Ok(None) 放行普通消息（L1309-1312），空命令名报错（L1316-1320），然后进入 L1374 起的大 match 逐命令分派。臂型分三类：无参命令走 `validate_no_args`（L1515），如 /commit（L1386-1389）；带余参命令直接把 remainder 塞进变体，如 `"plan" => SlashCommand::Plan { mode: remainder }`（L1491）、/review /tasks /theme /voice /usage 一排同款臂紧随其后（L1492 起）；结构化参数的用专门解析器——`parse_permissions_mode`（L1547）、`parse_session_command`（L1604）、`parse_mcp_command`（L1679）、`parse_plugin_command`（L1716）、`parse_skills_args`（L1810）。用户体验层有三件套：`slash_command_detail_lines`（L1875）画单命令详情、`render_slash_command_help`（L2070）画全表、以及拼写纠正 `suggest_slash_commands`（L1989）——它靠 `levenshtein_distance`（L1959）算编辑距离做"你是不是想输入"。

**第三段：四大子系统处理器（L2109-5293）**。`handle_plugins_slash_command`（L2281）、`handle_agents_slash_command`（L2434）与 `_json` 版（L2535）、`handle_mcp_slash_command`（L2675）、`handle_skills_slash_command`（L2699）与 `_json` 版（L2835）是六个大入口。skills 线最深：`classify_skills_slash_command`（L3015）判定本地执行还是转发调用（`SkillSlashDispatch::Local/Invoke`，L55-58）、`resolve_skill_invocation`（L3052）与 `resolve_skill_path`（L3087）定位技能、`install_skill`（L3692）/`uninstall_skill`（L3742）/`create_agent`（L3809）写操作、`discover_skill_roots`（L3528）多根发现。frontmatter 解析手写零依赖：`parse_toml_string`（L4206）、`parse_skill_frontmatter`（L4230）、`parse_agent_frontmatter`（L4278）。渲染函数三十余个（L4332-5290 区间），`redact_url`（L5272）对 URL 脱敏——MCP 报告不漏带凭据端点。

**第四段：总分发 + 测试（L5294-7183）**。`handle_slash_command`（commands/src/lib.rs:5294）是个刻意的瘦出口：match 里只有 **/compact**（L5311 调 runtime 的 `compact_session`）和 **/help**（L5319）真正返回 `SlashCommandResult`，从 L5337 到 L5396 是一整列 or-pattern（Status/Bughunter/Commit/Pr/…/Team/Setup/Unknown）统一 `=> None`——**其余 130 多个命令在本 crate 不落地，交回 CLI 层处置**。测试模块（L5403）导入表（L5404-5421）把 handle_*/render_*/validate 全点名，配 `temp_dir`（L5432）、`env_lock`/`env_guard`（L5439-5447）基础设施——第一个测试就是 `env_guard_recovers_after_poisoning`（L5445），用真实 panic 验证毒锁恢复。

## 外部连接

- **rusty-claude-cli（主宿主）**：CLI 的 REPL 把用户输入先交给 `validate_slash_command_input`/`handle_slash_command`，None 返回值再走自己的命令实现——两层的契约就是"commands 能处理的就处理，处理不了的明说"。
- **tools crate**：tools/src/lib.rs 引 commands 的 slash 分发做工具侧桥接（Cargo 边见 tools/Cargo.toml:10），sub-agent 收到 "/xxx" 形输入时复用同一套解析。
- **compat-harness**：mock parity 对拍（compat-harness/Cargo.toml:9）用 commands 的帮助渲染做行为对比基准。
- **runtime**：/compact 臂是唯一运行时副作用出口（L5311 `compact_session` + `CompactionConfig`，commands/src/lib.rs:9-10 引入）；MCP 报告线消费 `McpConfigCollection`/`ScopedMcpServerConfig`（L10-13）。
- **plugins**：/plugins 全线（L2281 处理器 + L3389/L3394 渲染）直接操作 `PluginManager`/`PluginSummary`（L7）。

## 数据流

一次 `/skills install <source>` 的旅程：

1. CLI 捕获输入 → `validate_slash_command_input`（L1304）中 `"skills"` 臂走 `parse_skills_args`（L1810）分解动作与参数，产出 `SlashCommand::Skills{...}` 变体。
2. CLI 调 `handle_skills_slash_command(_json)`（L2699/L2835）→ `classify_skills_slash_command`（L3015）判 dispatch 类型。
3. 安装路径：`resolve_skill_install_source`（L3855）解析来源（本地路径/引用）→ `derive_skill_install_name`（L3902）+ `sanitize_skill_invocation_name`（L3921）定名 → `install_skill_into`（L3697）+ `copy_directory_contents`（L3951）落盘。
4. 读侧：`discover_skill_roots`（L3528）多根枚举 → `load_skills_from_roots`（L4104）→ 每个技能文件过 `parse_skill_frontmatter`（L4230）抽名字与描述 → `render_skills_report`（L4480）或 JSON 版（L4529）出报告。
5. 文本与 JSON 双轨贯穿全程：每类结果都有 `render_*` 与 `render_*_json` 成对函数（如 agents 线 L4332/L4374），`--output-format json` 的 CI 消费者与人类用户各取所需。

## 设计决策

- **规格表驱动而非宏驱动**：140 条命令是纯数据 const（L60），帮助渲染（L2070）、详情（L1875）、resume 白名单（L1910 `resume_supported_slash_commands`）、建议（L1989）全部从同一张表派生——加命令只改一处数据，四处行为自动跟进。
- **parse/validate 与 execute 分层**：commands 包做前者全量、后者极小（只 /compact /help），命令真正执行散在 CLI 与各子系统——这解释了 handle_slash_command 那个巨型 None 臂（L5337-5396）：它是显式的"职责移交清单"，比静默忽略或全量实现都诚实。
- **文本/JSON 双渲染成对实现**（L4332/L4374 等约 15 对）：不复用"先文本再刮"的捷径，保证 JSON 是一等公民输出而非衍生品——自动化消费者拿到的是结构化保证。
- **frontmatter/TOML 手写解析**（L4206-4330）：不引 toml crate，只抽字符串键值——技能/agent 头部元数据就那么几个字段，手写 70 行换掉一个依赖。
- **单测试巨模块**（L5403-7183）：不拆 tests/ 目录，52 个测试与被测函数同文件，配合 env 互斥锁（L5439）串行化环境变量类测试——7183 行里测试占比 44%，改生产代码时 IDE 里滚屏就能看到对应测试。
- **levenshtein 拼写建议内建**（L1959/L1989）：打错命令名的第一反馈是候选清单而非裸错误，对 140 命令的规模这是必需品。

## 新人提示

- 找命令行为先查两处：规格表（L60 起，summary/argument_hint/resume_supported 元数据）与 validate 臂（L1374 起）；执行语义若在这里找不到，去 rusty-claude-cli 的 main.rs 找——handle_slash_command 返回 None（L5337-5396 清单）就是移交信号。
- `slash_name`（L1227）与规格表的 name 字段是两份真相：变体改名要同步改 match（L1240-1333）、规格条目、以及 validate 臂三处，漏一处 `/resume` 与帮助表就会失联（resume 靠 spec 的 resume_supported 标志，L1910 收集）。
- 新加带参命令优先复用三类既有臂型（无参/remainder/结构化），结构化必须写专门 parse_* 函数并在 L1515-1845 区间找模板——别在 match 臂里内联解析，测试（52 个）大量断言错误消息文本，内联会碎一地。
- skills/agents 的多根发现（L3460/L3528）顺序即优先级，报告里的冲突消解依赖这个顺序；动 `push_unique_root`（L3993）类函数前先读渲染测试。
- 本文件行号锚均以现行源码核对；任务书曾提"五 git 工具 ToolSpec 在 L1271-1331"，实查该区间是 `slash_name` 映射表且全 crate 无 git 工具定义——git 工具真身在 claw-analog（见 10 篇），引用勿混。
