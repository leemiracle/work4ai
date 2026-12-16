# 06 · 插件系统与"主动拒绝兼容"：rust/crates/plugins/src/lib.rs

## 角色定位

`rust/crates/plugins/src/lib.rs` 是 3863 行单文件 crate，承载插件域全部：manifest 解析校验、三市场（builtin/bundled/external）发现、安装/更新/卸载生命周期、注册表聚合与子进程工具执行（仅 `mod hooks` 与 `cfg(test)` test_isolation 两个子模块，hooks 类型经 lib.rs:16 转手）。

本文件藏着全仓最重要的**勘误级事实**：claw-code 不是"Claude Code 插件兼容复刻"，而是**主动拒绝 Claude Code 插件契约**。`detect_claude_code_manifest_contract_gaps`（plugins/src/lib.rs:1689-1745）在 manifest 反序列化**之前**扫描原始 JSON，命中 Claude Code 专有字段即整体拒绝装载。任务书若把本仓描述为"插件兼容层"，此处即为纠偏锚点。

## 内部结构

**常量与身份层（lib.rs:18-65）**：三个市场名常量；两个 manifest 定位常量——`plugin.json`（根直放，lib.rs:23）与 `.claude-plugin/plugin.json`（打包布局，lib.rs:24），`plugin_manifest_path`（L1747-1763）双探测兼容**Claude Code 的文件布局**（这是它唯一"像"兼容的地方：认得你的目录结构，然后拒绝你的字段）。`PluginKind` 三分类（L28）决定市场归属与默认启停（External 默认关）。`PluginMetadata.id` 是 `name@marketplace` 格式。

**manifest 数据模型（lib.rs:67-120）**：`PluginHooks` 三列表（serde rename 成 `PreToolUse`/`PostToolUse`/`PostToolUseFailure` 大写键，L68-75）+ `merged_with` 聚合算子（L86-98）；`PluginLifecycle` 仅 Init/Shutdown 两组命令（L102-107）。

**契约甄别器（lib.rs:1689-1745，本篇核心）**，拒绝规则逐一核实：

1. **skills 字段**（L1698-1702）：错误文案明说"claw 不从插件装载 skills，改为从本地根发现（`.claw/skills`、`.omc/skills`、`.agents/skills`、`~/.omc/skills`、`~/.claude/skills/omc-learned`）"。
2. **mcpServers 字段**（L1703-1706）：claw 不从插件 manifest 导入 MCP 服务器。
3. **agents 字段**（L1707-1710）：不装载插件管的 agent markdown 目录。
4. **字符串形式的 commands**（L1719-1727）：Claude Code 用目录 glob 字符串数组；claw 的斜杠命令仍内置、只接受**结构化对象条目**。
5. **钩子名白名单**（L1729-1742）：`PreToolUse|PostToolUse|PostToolUseFailure` 三钩子之外（如 Claude Code 的 `SessionStart`）逐个报 `UnsupportedManifestContract`。

命中任何一条，`load_manifest_from_path`（L1670-1687）在 serde 反序列化前直接返回 `PluginError::ManifestValidation`——三段式把关（raw JSON 甄别 → RawPluginManifest 反序列化 → build_plugin_manifest 校验升级 L1765-1814）的第一道闸。

**注册表与管理器（lib.rs:775-1174）**：`PluginRegistry`（L775）按 id 排序持 `RegisteredPlugin` 列表；`aggregated_hooks`（L808-816）过滤启用插件、逐个 validate、`try_fold` 用 merged_with 拼合三钩子；`aggregated_tools`（L818-837）聚合工具并用 `seen_names` BTreeMap 做跨插件重名检查（重名即拒）；`initialize` 顺序执行（L839-845）、`shutdown` **逆序**执行（L847-857）。`PluginManager`（L885）29 方法覆盖三市场发现、`sync_bundled_plugins` 自动同步、install（git 来源走 `git clone --depth 1` 暂存）/update/uninstall、`installed.json` 与 `settings.json` enabledPlugins 双持久化。

**双定义勘误（lib.rs:1169-1174）**：`PluginManager::aggregated_hooks`/`aggregated_tools` 与 `PluginRegistry` 同名方法是纯转发——图谱批回执注明"PluginManager 上有同名转发方法未建节点避免 id 冲突"。追实现时务必进 Registry 版本，Manager 版只是门面糖。

## 外部连接

- **rusty-claude-cli**：`LiveCli.print_plugins`/`handle_plugins_command` 消费 PluginManager；main.rs:12028 `runtime_hook_config_from_plugin_hooks` 把聚合钩子翻译成 runtime 的 `RuntimeHookConfig`——插件钩子汇入统一 hooks 执行管线的转换器。
- **hooks 子模块**：`HookRunner::from_registry` 消费 `aggregated_hooks` 产物；Pre/Post 工具事件拦截点在工具执行路径上。
- **tools crate**：`PluginTool::execute` 的子进程协议被全局注册表接入——插件工具以 `CLAWD_PLUGIN_ID`/`CLAWD_TOOL_NAME` 环境变量+stdin JSON 与宿主通信。
- **runtime crate（勘误）**：`rust/crates/runtime/Cargo.toml:11` 声明 `plugins = { path = "../plugins" }` 依赖，但 `grep "plugins::" rust/crates/runtime/src/` **零命中**——依赖只在 Cargo 清单存在，源码层从未接线。这是"声明未用"的死依赖（或预留），构建图与调用图的真实性差集，依赖审计时应记一笔。
- **config.rs**：`RuntimePluginConfig`（config.rs:119-126）是本 crate `PluginManagerConfig` 的配置上游。

## 数据流

**装载流**：`claw plugins list` 或 REPL 启动 → PluginManager 三路并流：builtin（编译期 `builtin_plugins()` 硬编码，目前仅 example-builtin 脚手架默认禁用）→ bundled（发行版捆绑根自动同步，根解析链：FHS share 布局→exe 相邻目录→CARGO_MANIFEST_DIR 开发回退→规范默认路径）→ external（installed.json 注册表+install_root 目录双通道互为回退扫描，坏插件进 failures 不阻塞好插件）→ 每个候选目录进 `load_manifest_from_path` 三段闸 → `PluginRegistry` 聚合。

**钩子流**：Registry.aggregated_hooks → main.rs:12028 翻译成 RuntimeHookConfig → HookRunner 在工具调用前后 spawn 外部命令（按平台 `sh -lc` 或 `cmd /C`，工作目录切到插件根）→ 失败包成 `CommandFailed` 带插件 id 与阶段名。

**工具流**：模型请求插件工具 → CliToolExecutor 分派进 GlobalToolRegistry → `PluginTool::execute` fork 子进程：注入四个 CLAWD_* 环境变量、stdin 喂工具输入 JSON、收集 stdout——插件工具**进程隔离**，崩溃不连坐宿主。

**安装流**：`install(source)` 解析来源（git URL 或本地路径）→ git 来源 `clone --depth 1` 进 `.tmp` 暂存 → manifest 过三段闸 → 清旧目录复制进 install_root → 写 installed.json + settings.json 启用位。卸载对 bundled 插件拒绝并提示改用 disable。

## 设计决策

- **拒绝而非兼容（本篇灵魂）**：对 Claude Code 插件生态，claw 选择"认你的目录布局、拒你的字段语义"。理由藏在错误文案里：skills 走本地根发现（用户目录自治而非插件托管）、MCP 不经插件导入（配置单一来源）、斜杠命令保持内置（`claw slash dispatch is still built-in`，L1725）。这是**有意的范围收窄**：插件只做"钩子+工具+生命周期命令"最小可信面，把 skills/agents/MCP 留给核心自己的发现机制——与 Claude Code"插件即万物容器"路线正面分化。
- **错误即指引**：每条拒绝文案带迁移指引（如 skills 的五个本地根路径）——契约失败可操作，不是裸 reject。
- **宽容发现+严格使用**：发现期坏插件进 failures（PluginRegistryReport），零失败才还原严格 Registry——烂件不阻塞启动，进执行面的插件全过校验。
- **校验批量化**：build_plugin_manifest 累积全部错误一次性返回（L1799-1801）而非首错即停——manifest 作者一次修完。
- **逆序 shutdown**：与初始化顺序严格镜像，防止依赖前序插件状态的清理命令空跑。

## 新人提示

1. 从 Claude Code 迁移插件必先读 lib.rs:1689-1745：把 manifest 里的 skills/mcpServers/agents 字段摘出去（skills 挪进 `.claw/skills` 本地根）、commands 从 glob 字符串改成结构化对象、删掉 SessionStart 等第四种钩子——过了这五条闸才轮得到常规校验。
2. 排查"插件没生效"三步：`claw plugins list` 看启停位 → `aggregated_hooks` 是否含你的命令（Manager 方法只是转发）→ HookRunner 日志找 CommandFailed。
3. 工具重名是硬错误不是覆盖：两个插件定义同名工具整个聚合失败（L827-832），命名空间约定要在生态层自觉。
4. runtime 的 plugins 依赖（Cargo.toml:11）是零引用状态——若你在此做重构，别假设 runtime 能感知插件类型；同样别"顺手清理"它，可能是有意预留。
5. 插件工具调试直接手动复现子进程契约：设 CLAWD_* 环境变量、echo JSON 进 stdin，比走宿主循环快。
