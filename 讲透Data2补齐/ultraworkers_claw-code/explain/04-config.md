# 04 · 配置中枢：runtime/src/config.rs

## 角色定位

`rust/crates/runtime/src/config.rs` 是 runtime crate 内最大模块（3894 行），也是知识图谱 pagerank #3 节点——全 CLI 每个子系统（hooks/plugins/MCP/sandbox/权限/provider）启动时都来问它要配置。图上形态很特别：**文件级节点只有 1 条邻接边，符号级节点群（ConfigLoader/RuntimeConfig 等 40+ 个类型节点）边数却很高**。原因是消费方式单一：下游全部经 lib.rs barrel（runtime lib.rs:67-77，一次性 re-export 33 个 config 符号）以 `runtime::ConfigLoader` 形态引用——main.rs 里 `ConfigLoader` 出现 24 次，但没有一处写 `config::`，文件到文件的直接边被 barrel 吸收。这是 barrel 架构在图谱上的典型投影：连接都记在 crate 根，模块文件反而显得"孤悬"。

## 内部结构

**进程级状态（config.rs:10-34）**：`EMITTED_CONFIG_WARNINGS`（OnceLock<Mutex<HashSet>>）做进程生命周期去重的弃用告警（#698：一次 CLI 调用多次 load 不重复刷屏）；`SUPPRESS_CONFIG_WARNINGS_STDERR`（AtomicBool）+ `suppress_config_warnings_for_json_mode()`（L21-23）让 JSON 模式 stderr 全静默（#824）。入口在 main.rs:1000-1003——解析参数**之前**就调用，因为设置文件加载早于 parse 完成。

**类型层（config.rs:39-405）**，按语义五簇：

- 装载报告簇：`ConfigSource`（L44，User/Project/Local 三档优先级）、`ConfigEntry`（L60）、`ConfigFileStatus`（L75，loaded/not_found/skipped/load_error 四态）、`ConfigFileReport`（L96，单文件状态含 `wins_for_keys`/`shadowed_keys`——直接告诉用户"这文件哪些键赢了/被遮蔽"）、`ConfigInspection`（L110，整机发现画像）。
- 聚合体：`RuntimeConfig`（L66，merged BTreeMap + loaded_entries + feature_config 三字段；impl 在 L823 起 20 个方法）；`RuntimeFeatureConfig`（L151-160，hooks/plugins/mcp/oauth/model/aliases/permission_mode/permission_rules/sandbox 九视图）。
- 子系统配置簇：`RuntimePluginConfig`（L119）、`ApiTimeoutConfig`（L130-147，默认连接 30s/请求 300s/重试 8 次）、`McpConfigCollection` 及 11 个 `Mcp*` 类型、`OAuthConfig`。
- 持久化：`save_user_provider_settings`（L1114，写用户级 settings.json 并设 0o600 保护 API key）、`clear_user_provider_settings`（L1166）。

**装载器（config.rs:407-533）**：`ConfigLoader`（L409）仅 cwd+config_home 两字段。`discover()`（L436-463）返回五层固定序清单：① 用户遗留 `~/.claw.json` ② 用户 `~/.claw/settings.json` ③ 项目 `<cwd>/.claw.json` ④ 项目 `<cwd>/.claw/settings.json` ⑤ 本地 `<cwd>/.claw/settings.local.json`——浅层到深层，后者深度覆盖前者。

`load()`（L465-497）主循环每文件四步：格式检查（`check_unsupported_format` L472，拒绝 YAML/TOML 等实验格式）→ 解析+schema 校验（L476-484，有 error 即整体失败）→ hooks 结构校验 + MCP 服务器集合合并（L486-487）→ `deep_merge_objects`（L2564）深合并进累积 BTreeMap，最后 `build_runtime_config`（L782）产出聚合体。三个变体满足三种消费口径：`load`（警告打 stderr）、`load_collecting_warnings`（L504，警告结构化返回，#773 JSON 信封用）、`inspect_collecting_warnings`（L541，best-effort 巡检，坏文件进 files[] 不炸全局）。

**杂项机制**：环境变量引用展开（`expand_env_references`）、权限模式标签解析（`parse_permission_mode_label` L2039）、`CLAW_SETTINGS_SCHEMA_NAME="SettingsSchema"`（L40，生成文件自标识）。

## 外部连接

- **rusty-claude-cli**：`claw config` 命令族（run() 的 Config 臂 main.rs:1103-1116，text 走 `render_config_report`、json 走 `render_config_json`）；`config_model_for_current_dir`（main.rs:221）供 ModelProvenance 查 config 层模型。
- **session_control.rs**：`global_sessions_root`（session_control.rs:526）调 `default_config_home()`（config.rs:1104-1109：`$CLAW_CONFIG_HOME` → `$HOME/.claw` → 兜底 `.claw`）——会话存储目录根由本模块决定。
- **plugins crate**（经 CLI 转手）：`PluginManagerConfig` 的 enabled_plugins 表来自 `RuntimePluginConfig`。
- **config_validate.rs**：独立校验子模块（诊断类型经 lib.rs:78-81 导出），load 主循环每文件都过它。
- **sandbox.rs**：`RuntimeFeatureConfig.sandbox` 字段类型 `SandboxConfig` 来自 config.rs:37 的 use——配置聚合体是反向依赖汇聚点。

## 数据流

**启动装载流**：run() L1000 预判 JSON 模式 → suppress 开关 → LiveCli 构建期间 `ConfigLoader::default_for(cwd).load()` → 五文件按序读 → 每文件：格式闸 → JSON 解析（`read_optional_json_object` L1513，三态 NotFound/Skipped/Loaded）→ validate_config_file 校验（错误即中止）→ merge_mcp_servers（L1561，Project 覆盖 User 的同名服务器，无效项进 `McpInvalidServerConfig` 而非报错）→ deep_merge_objects 深合并 → build_runtime_config 固化。

**配置消费流**：`RuntimeConfig.feature_config()` 把 BTreeMap 投影成强类型 `RuntimeFeatureConfig` → 各子系统按需读取（hooks 执行器取 RuntimeHookConfig、MCP 引导取 McpConfigCollection、权限闸取 permission_mode/permission_rules）。BTreeMap 是唯一真相源，feature_config 是派生视图——新增配置键不需要改装载代码。

**写回流**：仅一处——`claw setup`/provider 登录经 `save_user_provider_settings`（L1114）写用户层 settings.json（0o600）；其余文件全部只读。

**告警流**：validation.warnings → `emit_config_warning_once`（L25-34）查重后 stderr；JSON 模式被 AtomicBool 短路；或经 load_collecting_warnings 进 JSON 信封 warnings 数组——一条告警三种出口。

## 设计决策

- **JSON 单格式 + 显式拒绝他格式**：`check_unsupported_format` 把 YAML/TOML 一律拦下——Claude Code 生态里 settings 格式碎片化是痛点，claw 用强闸门守住单格式承诺，代价是迁移用户需转换。
- **五层序而非任意层**：discover 返回固定 5 条 Vec 而非递归发现——可预测性优先；`precedence_rank`（load 循环 L550）直接用数组序号，报告里能稳定复现谁覆盖谁。
- **错误策略分双轨**：schema error = 硬失败（用户配置写错了必须修），warning = 软提示（弃用键照常工作）。`inspect` 三态（Loaded/NotFound/Skipped）让 `claw config` 永不因单个坏文件失去全局可见性。
- **MCP 合并容错**：无效服务器配置不炸装载而是收进 invalid 集合（L487）——MCP 生态质量参差，坏一个服务器不该废掉整个 CLI。
- **BTreeMap 中间态**：合并结果用 BTreeMap<String, JsonValue> 而非立即强类型化——深合并逻辑（L2564）对任意嵌套 JSON 通用，类型化推迟到最后一刻（build_runtime_config），减少 schema 演进时的装载器改动。

## 新人提示

1. 查"我的配置为什么没生效"用 `claw config --output-format json`：ConfigFileReport 的 `wins_for_keys`/`shadowed_keys` 字段直接给出逐键裁决，不用手工推优先级。
2. 加新配置键只需：消费方从 feature_config 取（多数走 `RuntimeFeatureConfig` 既有字段），装载代码零改动——但新**文件**或新格式必须动 discover/check_unsupported_format。
3. 测试配置行为时记得进程级告警去重（L10）：同一进程内第二次 load 不再打告警，断言 stderr 内容的测试要用子进程。
4. `default_config_home` 的三级兜底（CLAW_CONFIG_HOME → HOME/.claw → 相对 .claw，L1104-1109）在容器/CI 无 HOME 环境会落到相对路径——沙箱测试时显式设 CLAW_CONFIG_HOME 最稳。
5. 图谱上 config.rs 文件节点度数=1 不是"低重要性"，pagerank #3 与符号节点群的高连接才是真相——barrel crate 里判断模块热度要看符号层。
