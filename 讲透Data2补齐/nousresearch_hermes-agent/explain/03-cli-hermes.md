# 03 · cli.py + 双 mixin —— HermesCLI：终端 REPL 宿主与斜杠命令分诊台

## 一、角色定位

`cli.py`（仓根，13595 行）定义 `HermesCLI`（cli.py:3083-13013，图谱口径 157 方法），是 hermes-agent 的终端交互宿主：prompt_toolkit 固定输入区 TUI、rich 渲染、斜杠命令、会话恢复、语音输入、皮肤引擎。它与 GatewayRunner（第 1 篇）是平行的两种宿主——同一个 AIAgent（第 2 篇），一个服务终端前的单人，一个服务多平台多人。

文件采用**双 mixin 拆解**：`class HermesCLI(CLIAgentSetupMixin, CLICommandsMixin)`（cli.py:3083）。两个 mixin 在 `hermes_cli/` 下：cli_agent_setup_mixin.py（681 行）管 agent 生命周期，cli_commands_mixin.py（2175 行）管 31 个 `_handle_*_command` 斜杠命令处理器。配套的凭据子系统 `hermes_cli/auth.py`（7780 行、186 个模块级函数）虽不在本文件，但 CLI 每次启动都要过它一道。

## 二、内部结构

**cli.py 的三段**：模块前段是约 3000 行辅助（含 `_SkinAwareAnsi` 皮肤感知色码类（cli.py:1880）、`ChatConsole` rich 控制台封装（cli.py:2810））；中段是 HermesCLI 本体；尾部 `main()`（cli.py:13110）用 fire 风格暴露全部 CLI 参数（query/toolsets/skills/provider/resume/worktree…），`--gateway` 分支 `asyncio.run(start_gateway())`（cli.py:13188）把网关形态也从这个入口拉起。

**__init__（cli.py:3092）**：装配 Rich Console 与 `CLI_CONFIG`，处理一批 display 配置的边角——最有代表性的是 tool_progress 归一化（cli.py:3110 附近）：YAML 1.1 会把裸 `off` 解析成布尔 False，代码显式转回字符串 `"off"`。

**REPL 主循环 `run()`（cli.py:10578）**：先 `_claim_active_session("cli")` 防多实例同会话；把 TUI 钉到终端底部（打印空行滚屏）；banner + 供应链安全公告 + 恢复会话的历史回放；空闲窗口预热 `/model` 选择器的 provider-models 缓存（`prewarm_picker_cache_async`（cli.py:10630 附近），注释：首次打开要阻塞 1-2 秒串行拉 /v1/models）；redaction 关闭时打醒目警告（#17691，与网关 start() 同款）。

**斜杠命令分诊 `process_command()`（cli.py:6993）**：小写化匹配、原样保留参数大小写；经 `hermes_cli.commands.resolve_command` 中央别名注册表解析规范名（注释：加别名从改五处变成改一处）；裸 `/resume` 待选态会被非 resume/sessions 命令解除（#34584）；`/exit --delete` 连会话记录一起删（注释注明移植自 google-gemini/gemini-cli#19332）；随后进入巨型 if/elif 链分派到各 `_handle_*`。

**两个 mixin**：
- `CLIAgentSetupMixin`（cli_agent_setup_mixin.py:22）：`_ensure_runtime_credentials`（cli_agent_setup_mixin.py:25）等 agent 构建与会话恢复展示方法。模块 docstring 自报家门：god-file decomposition campaign Phase 4 step 2 的产物，"每个方法 verbatim 搬迁、行为零变化"。
- `CLICommandsMixin`（cli_commands_mixin.py:38）：31 个处理器从 `/rollback`（cli_commands_mixin.py:46）、`/snapshot`（cli_commands_mixin.py:140）到 `/voice`（cli_commands_mixin.py:2153）——回滚/快照/停止/代理列表/粘贴/复制/图像/工具/profile/交接/恢复/会话/分支/配额/人格/cron/策展/看板/技能/后台/bundles/浏览器/目标/子目标/皮肤/页脚/推理/忙碌/快速/调试/更新/语音。

**auth.py（凭据侧翼）**：186 个函数覆盖 Anthropic key `get_anthropic_key`（hermes_cli/auth.py:483）、端点探测 `detect_zai_endpoint`（hermes_cli/auth.py:624）、auth 存储文件锁 `_file_lock`/`_auth_store_lock`/`_load_auth_store`/`_save_auth_store`（hermes_cli/auth.py:952、1024、1042、1082）、凭据池读写 `read_credential_pool`/`write_credential_pool`（hermes_cli/auth.py:1215、1262）、来源抑制（hermes_cli/auth.py:1283）、provider 解析 `resolve_provider`（hermes_cli/auth.py:1482）。

## 三、外部连接

- **上游**：`main()`（cli.py:13110）是 `hermes` 命令的落点之一（另一入口 hermes_cli/main.py）；`--gateway` 直接引出网关线。
- **下游**：CLIAgentSetupMixin 构造 AIAgent（经 `hermes_cli.runtime_provider.resolve_runtime_provider`（cli_agent_setup_mixin.py:40 附近惰性导入））；对话执行走 run_conversation。
- **命令注册表**：`hermes_cli/commands.py` 的中央别名解析——process_command 是它最大的消费方。
- **回调网**：类内 `_on_tool_start/_on_tool_progress/_on_tool_complete`（cli.py:8622-8735 一带）把 agent 的工具事件翻译成 rich 渲染；clarify 模态（cli.py:9200 附近）用队列+键绑定实现限时选择，超时自动回答"用户未响应，自行判断"（cli.py:9240 附近）。
- **auth.py 的消费者**：CLI 启动、网关、credential_pool（第 6 篇）都读它；`_auth_store_lock` 这类私有函数也被跨模块引用（credential_pool.py:22-40 顶层 import 了 15 个符号）。

## 四、数据流

一次交互会话：`main()` 解析参数 → 构造 HermesCLI → `run()`（cli.py:10578）打底 UI → 用户输入经 prompt_toolkit 进入循环 → 以 `/` 开头走 `process_command`（cli.py:6993）→ 别名归一 → if/elif 分派（大部分落 CLICommandsMixin 的处理器）→ 返回 True 继续/False 退出；非命令文本走 agent 路径：`_ensure_runtime_credentials`（cli_agent_setup_mixin.py:25，密钥轮换无需重启 CLI）→ 复用或新建 AIAgent → run_conversation → 流式增量经 `_on_*` 回调渲染 → 工具事件进工具进度显示（tool_progress 四档 off/new/all/verbose）。

会话状态是持久化的：`/resume` 恢复 SQLite 历史（resume_display 控制全量/一行式回放）；`/exit --delete` 反向清除。clarify 模态展示了线程边界：agent 线程发起提问、主线程渲染键绑定、`response_queue` 传递答案、倒计时每秒刷新（cli.py:9218-9236 的 while True 轮询）。

## 五、设计决策

1. **mixin 而非拆类**：与 run_agent 的"整函数搬迁"不同，CLI 的拆法是按**关注面**切两刀（agent 构建 vs 命令处理），HermesCLI 通过 MRO 继承回来——`self.<handler>` 调用点零改动。
2. **防 import 环的惰性导入纪律**：两个 mixin 的 docstring 都强调"cli.py 内部符号（`_cprint`/`_ACCENT`/`save_config_value`…）在方法体内 `from cli import ...`"——调用时 cli 已加载完毕，模块顶层永不引 cli。cli_commands_mixin 注明此纪律"mirrors gateway/slash_commands.py, PR #41886"——同一手法已在网关侧验证过。
3. **中央命令注册表**：别名解析集中在 hermes_cli/commands.py，dispatch 点不再各自拼写。
4. **TUI 钉底 + 固定输入区**：prompt_toolkit 固定输入区（cli.py:58-62 的 import 组）配"打印空行滚到底"的土法（run()（cli.py:10596 附近）），避免整帧重绘复杂度。
5. **上游智慧显式致敬**：`/exit --delete`（cli.py:7020 附近）注释标移植来源（gemini-cli#19332）——代码考古时这类注释就是变更动机的一手证据。

## 六、新人提示

- **加一条斜杠命令的路径**：commands.py 注册 → process_command（cli.py:6993）的 if/elif 加一支 → 处理器写进 cli_commands_mixin.py（勿写回 cli.py，那是回流 god-file）。已有 31 个处理器可当模板，`/rollback`（cli_commands_mixin.py:46）最短，`/browser`（cli_commands_mixin.py:1501）最重。
- **改渲染前先分清三个输出通道**：`_console_print`（rich 面板）、`_cprint`（模块级速印）、`_SkinAwareAnsi`（皮肤色码）——混用会出现皮肤不生效的"幽灵颜色"。
- **YAML 1.1 布尔陷阱**：读 display 配置时 `off`/`on` 可能已是 bool，tool_progress 的归一化（cli.py:3110 附近）是标准防御姿势，新配置项照抄。
- **锚点提示**：cli.py:3083（类）、cli.py:6993（process_command）、cli.py:10578（run）、cli.py:13110（main）最稳；mixin 处理器以 cli_commands_mixin.py:46 起步的文件内锚为准。
- 相关阅读：第 2 篇（agent 本体）、第 4 篇（CLI_CONFIG 从哪来）。
