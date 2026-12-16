# 05 · CLI 主线：hermes_cli/main.py、auth.py 与 kanban 内核

> 定位：`hermes` 命令的一体化门面。`hermes_cli/main.py`（14309 行）塞下 31 个子命令的代表节点；`hermes_cli/auth.py`（7988 行）是 OAuth/凭据的中央金库（带文件锁的 auth.json + credential_pool）；kanban 家族六文件 11914 行构成"任务看板"子系统，其中 `kanban_db.py`（7012 行）是内核，`kanban.py` 的 daemon 子命令已弃用留壳——dispatcher 搬进了 gateway。

## 一、角色定位

CLI 是用户与 hermes 的第一触点：`hermes`（chat）、`hermes gateway start`（常驻网关）、`hermes auth login`（凭据）、`hermes kanban`（任务板）、`hermes update`（自更新）全走这里。main.py 的角色不是实现而是**编排**——每个 `cmd_*` 函数薄薄一层，实现在 `hermes_cli/` 的 90 余个专题模块里（auth/doctor/setup/update/profile/kanban 六族最大）。顶层 import 只有 **15 条**（现场 grep 实证），与 gateway 同款延迟纪律。`auth.py` 单独成山是因为凭据复杂度：OAuth device code、外部 OAuth（Gemini CLI/Copilot）、API key、多供应商凭据池、刷新令牌轮换，全部收束到带锁的 `~/.hermes/auth.json`。

## 二、内部结构

### main.py：main() 与 31 个 cmd_*

入口 `main()`（`hermes_cli/main.py:11286`）三步走：①Windows UTF-8 stdio 先行 + 清理上次 update 留下的 `hermes.exe.old.*` 隔离文件；②Termux 快速通道（11297-11300，`_try_termux_fast_tui_launch`/`_try_termux_fast_cli_launch` 抢在重量 import 之前）；③`build_top_level_parser`（来自 `hermes_cli/_parser.py`）构建 argparse 树，把 chat_parser 默认指到 `cmd_chat`（11305-11306），随后逐个 `subparsers.add_parser` + `set_defaults(func=cmd_xxx)`——**225 处 add_parser/set_defaults**（grep 现场计数）织出完整命令树。

31 个 cmd_* 代表节点（按行号序）：chat（1664）、gateway（1849）、setup（2089）、model（2117）、login（6124）、auth（6138）、cron（6152）、kanban（6204）、doctor（6218）、config（6252）、uninstall（6324）、update（8838）、profile（10198）、dashboard（10868）、logs（10962）。行号间隔透露体量：`cmd_model` 到 `cmd_login` 隔 4000 行——那是整个模型选择器 TUI（curses_ui）；`cmd_uninstall` 到 `cmd_update` 隔 2500 行——自更新在 Windows 上要替换正在运行的 exe（隔离文件 dance）。

### auth.py：7988 行的凭据金库

结构分四层：①**存储层**——`_auth_file_path`（872）定位 auth.json，`_file_lock`（969）/`_auth_store_lock`（1041）锁文件串行化并发写，`_save_auth_store`（1099）落盘；②**provider 状态层**——`_load_provider_state`/`_save_provider_state`（1148/1177）按 provider_id 隔离，`read_credential_pool`/`write_credential_pool`（1214/1261）管理多凭据池（本组第 1 篇 429 轮换的燃料）；③**OAuth 流层**——`_request_device_code`（4204）、Nous 域回退版（4271）、`REFRESHABLE_SOURCES = {"device_code", "manual:device_code"}`（3364）；④**观测层**——`_oauth_trace`（858）把 OAuth 事件写成带序号的追踪日志。错误处理有专门的 `AuthError`（738）与 `is_rate_limited_auth_error`（755，配 Retry-After 解析 770）。

`ProviderConfig`（168）的 `auth_type` 字段枚举五种：oauth_device_code/oauth_external/oauth_minimax/api_key——与 providers 侧 `ProviderProfile.auth_type`（本组第 2 篇）一一呼应。

### kanban：六文件 11914 行的任务系统

家族分工：`kanban_db.py`（7012 行）是**内核**——board 目录布局（`boards_root` 230/`kanban_db_path` 343）、元数据读写（427/461）、数据类 Task/Run/Comment/Event（632/763/817/826）、**防损三层**：`KanbanDbCorruptError`（1122，损坏库的检测与恢复）、`HallucinatedCardsError`（3058，LLM 幻觉卡片的守卫——看板内容是模型生成的，必须防它捏造不存在的卡）、`_resolve_crash_grace_seconds`（147，崩溃宽限窗防止把崩溃中任务的 claim 判为泄漏）；`kanban.py`（2817 行）是 CLI 门面（board/task/swarm 子命令）；`kanban_swarm.py`（279）多 worker 并行；`kanban_decompose.py`（477）任务分解；`kanban_specify.py`（271）规格化；`kanban_diagnostics.py`（1058）诊断。

**daemon 弃用留壳**是本仓最佳工程实践样本：`_cmd_daemon`（`hermes_cli/kanban.py:2196`）的 docstring 写明迁移逻辑——dispatcher 已搬进 gateway 常驻，默认退出码 2 + 完整迁移指引（告诉用户 `hermes gateway start` 与 config.yaml 的 `dispatch_in_gateway: true`）；`--force` 逃生口留给"禁止长驻服务的宿主机"，且**故意不写进 --help**（注释明言"undocumented intentionally"）。为什么这么谨慎：网关与独立 daemon 同时跑会对同一 kanban.db **竞速抢单**。

## 三、外部连接

- **上游**：packaging（pyproject 的 `hermes` 入口点）、setup-hermes.sh 安装脚本、systemd/cron 单元。
- **下游**：`run_agent.AIAgent`（chat 命令最终产物）；`gateway/run.py`（gateway 命令包装）；`hermes_cli/plugins.py` 插件系统（cmd 动态扩展）；auth.json 被 `agent/credential_pool.py`、`agent/auxiliary_client.py`（本组第 2 篇）消费；kanban_db 被 `tools/kanban_tools.py`（agent 工具面）与 gateway 内嵌 dispatcher 双向消费。
- **周边**：`hermes_cli/env_loader.py`（.env 语义）、`hermes_cli/config.py`（config.yaml）、`hermes_cli/doctor.py`（体检）。

## 四、数据流

```
用户键入 hermes <cmd> → main() [main.py:11286]
  ├─ Windows stdio/隔离文件清理 [11289-11295]
  ├─ Termux 快速通道 [11297-11300]
  ├─ build_top_level_parser + set_defaults(func=cmd_*) [11302-11306]
  └─ args.func(args) → cmd_*（31 个代表节点）
       ├─ cmd_chat → curses UI → AIAgent.run_conversation
       ├─ cmd_auth → auth.py：device_code 流 [4204] → 带锁写 auth.json [1099]
       │    → credential_pool [1214] 供 429 轮换
       ├─ cmd_kanban → kanban.py 门面 → kanban_db 内核
       │    Task/Run 数据类 [632/763] → 幻觉守卫 [3058] → 损坏恢复 [1122]
       └─ cmd_daemon → 弃用壳：默认退出 2 + 迁移指引 [kanban.py:2196]
```

## 五、设计决策

1. **门面+专题模块**：main.py 只做 parser 编排，31 个 cmd_* 是寻址表而非实现体——14309 行里大块是 model picker/update 这类内联复杂度。
2. **弃用要"会说话"**：daemon 留壳不是偷懒，是把迁移知识放进口误现场——退出码、指引、undocumented --force 三件套防竞速事故。
3. **存储单点+锁**：auth.json 是全进程唯一凭据真源，flock 串行化让 CLI/gateway/curator 并发写不炸。
4. **对 LLM 输出做防御**：`HallucinatedCardsError` 承认看板内容是模型写的，数据库层验证卡片存在性——agent 系统里持久化层必须防自己的模型。
5. **Termux 快速通道前置**：Android 上 Python 冷启动贵，main() 的前几行就分流，避免完整 import 树。

## 六、新人提示

- **加子命令**：在专题模块写实现，main.py 里 add_parser + set_defaults；别把实现内联进 cmd_*——那是体量失控的起点（参考 cmd_model 到 cmd_login 的 4000 行例外）。
- **动 auth.json schema**：先读 `_load_provider_state`（1148）的版本迁移注释；凭据文件损坏=用户全部重新登录，是最贵的回归。
- **kanban 改动**：`tests/hermes_cli/` 有损坏库/幻觉卡/崩溃宽限的回归；`_resolve_crash_grace_seconds`（147）的窗口与 dispatcher tick 的关系要先读 `docs/hermes-kanban-v1-spec.pdf`。
- **自更新**：Windows 路径的 exe 隔离 dance 有专门测试（test_cli_*）；改动前读 `cmd_update`（8838）头部注释。
- **别建议用户跑 `kanban daemon`**：连 `--force` 都只在极端场景提；双 dispatcher 竞速是数据事故。

## 锚点清单

main.py:11286/11297/11302/1664/1849/2117/6124/6204/8838/10962；auth.py:168/738/872/969/1041/1099/1148/1214/3364/4204/4271；kanban.py:617/2196；kanban_db.py:147/230/343/632/763/1122/3058
