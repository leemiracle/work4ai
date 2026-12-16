# 04 · cli.py：Typer 主入口与四段 monkey-branding 序列

## 角色定位

cli.py（2134 行）是 Python 侧唯一人机入口，一个文件装下三种身份：**TUI 宿主**（无参启动 deepagents 交互终端）、**运维 CLI**（experiments/history/data/workflow 四组子命令管理实验全生命周期）、**服务启动器**（`qca serve` 起 FastAPI）。它最特别的一笔是启动时对上游包 deepagents_cli 做四段运行时 monkey-patch，把通用 agent 终端"改牌"成 QCA 专属体验——这是"用框架但不受框架品牌绑架"的范本。

## 内部结构

**入口分流**（cli.py:641 `main`）：全局选项 `-n` 非交互单任务、`-m` 初始提示、`-r` 按 thread 恢复、`--model`、`-q`/`--verbose`/`--no-stream`（要求配合 -n，cli.py:704-706 校验）、`-y` 自动审批、`-v` 版本（cli.py:643-675）。无子命令时进入 agent 线（cli.py:694 判 invoked_subcommand）：先连打四个 patch（cli.py:698-701），再按交互/非交互分叉——非交互 `create_cli_agent(interactive=False, auto_approve=True)`（cli.py:721-729）+ `_run_non_interactive`（cli.py:529/731）；交互 `DeepAgentsApp(agent, assistant_id="qca", initial_prompt, auto_approve, thread_id=resume)`（cli.py:759-767）。两分支工具表一致：find/lab/run_experiment/vlm_inspect/workflow 五件（cli.py:716/746）。

**四 patch 序列**（branding 核心）：
1. `_patch_banner`（cli.py:120-129）：换 `config.get_banner`，按 charset 探测返回 ASCII 或 Unicode 双横幅之一（cli.py:124-127）。
2. `_patch_colors`（cli.py:132-360，最重一段）：定义 NVIDIA 绿 `#10b981` + 工具紫 `#c084fc` 调色板（cli.py:139-140）；基于 textual-dark 建 `qca-dark` Theme（cli.py:144-157）；**替换 `DeepAgentsApp.__init__`** 注册并启用主题（cli.py:160-166，包装原 init 的经典手法）；改 theme 模块常量 PRIMARY/TOOL_HEADER（cli.py:170-171）；改 LoadingWidget 的 DEFAULT_CSS 字符串与 `_update_animation`（cli.py:177-191，spinner 换紫色）；重写 `ToolCallMessage.compose` 头部渲染（cli.py:198-211，先 yield 自制头再跳过原头）；对三个 Message 类的 CSS 做 `#10b981`/`#f59e0b` 字符串替换（cli.py:214-229）；后续还替换 ls 输出着色与命令展示（cli.py:232/267）。
3. `_patch_welcome`（cli.py:361-380）：换 `build_welcome_footer`，固定文案"Ready to calibrate! What quantum experiment shall we run?"+随机 tip（cli.py:372-378）。
4. `_patch_project_paths`（cli.py:383-420）：把上游的 `.deepagents` 项目目录改 `.qca`——patch `ProjectContext.project_skills_dir/project_agents_dir`（cli.py:387-398）、`find_project_agent_md` 候选列表（cli.py:400-407）、`Settings.get_project_*`（cli.py:409-420），四处全部重定向。

**子命令树**：四个子 Typer（cli.py:455-458）挂到主 app（cli.py:460-463）。experiments：list（cli.py:777）/validate（cli.py:817，调 discovery.validate_script 十项检查）/schema（cli.py:922）/run（cli.py:971）。history：list/show/delete/reindex（cli.py:1080/1126/1185/1217）。data：arrays/get/stats/plots/plot（cli.py:1239-1405）直通 storage。workflow：list/show/status/validate/history/nodes/watch（cli.py:1579-1973），watch 是轮询监控（cli.py:1973）。`serve`（cli.py:2089-2127）转 uvicorn 起 server:app。环境变量 QCAL_SCRIPTS_DIR/QCAL_DATA_DIR 可重定向目录（cli.py:428-439）。

## 外部连接

上行依赖 deepagents_cli（TUI/agent 工厂）与 prompt.py:44 系统提示词加载（cli.py:725/755 调用）；下行直连 core 三件套与 tools 五件（cli.py:714 import 汇总）。pyproject.toml 把 `qca` 注册为入口。测试 tests/integration/test_experiment_cli.py 与 test_workflow_cli.py（562 行）锁 CLI 行为回归。

## 数据流

`qca <args>` → main 分流 → （TUI 线）patches → create_cli_agent + DeepAgentsApp → 会话循环（agent 工具调用落 core/tools）；（子命令线）Typer 解析 → 直接函数调用 discovery/runner/storage/workflow 工具函数 → stdout 表格/JSON。非交互线把 agent 响应打印后以退出码结束（cli.py:731-736），供脚本管道使用。

## 设计决策

1. **monkey-branding 而非 fork**：不 fork deepagents_cli 就能定制横幅/配色/欢迎语/项目目录，升级时只承受 patch 点漂移风险（cli.py:166 这类"换 __init__"对上游重构最敏感）。四 patch 集中在 cli.py:120-420 一段，审计面小。
2. **单文件巨 CLI**：2134 行不分包，换来的是"读一个文件即懂全部命令面"；子命令实现全是 core/tools 的薄壳，无业务逻辑沉淀在 CLI 层。
3. **`-y` 与 auto_approve**：非交互模式硬编码 auto_approve=True（cli.py:728）——无人值守就没有审批者，交互模式才尊重 `-y` 开关（cli.py:764）。
4. **serve 内嵌**：不另写启动脚本，`qca serve --reload` 即开发模式（cli.py:2089-2127），与 config.yaml:20 的 8000 端口约定闭环。

## 新人提示

体验顺序：`qca --version` → `qca experiments list` → `qca -n "list experiments"` → 裸 `qca` 进 TUI 看四 patch 后的横幅与紫色工具头。改品牌色只需动 cli.py:139-140 两个常量与替换串；但改 `_patch_colors` 里任何 CSS replace 前，先 grep 上游 deepagents_cli 包确认目标字符串还在（patch 对不存在的旧串是静默无操作）。想找某命令的实现，从 cli.py:455-463 的子 Typer 表按名字顺藤摸瓜，命名与函数严格对应。
