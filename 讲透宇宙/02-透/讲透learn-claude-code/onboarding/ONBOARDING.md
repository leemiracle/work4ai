# learn-claude-code 仓库导览（ONBOARDING）

> shareAI-lab/learn-claude-code @ e57ced7d · 图谱 328 节点/612 边/13 层/16 步 tour · 155 文件基线
> 定位：用 12 个渐进式 Python 会话（每课一个独立可跑脚本）+ 三语讲义 + Next.js 可视化站，把 Claude Code 的 agent 内核从零讲到多 agent worktree 隔离。

## 1. 一句话定位与心智模型

这个仓不是 Claude Code 的源码，而是它的**教学重演**：每课把一个机制剥到最小可运行形态——`agents/s01_agent_loop.py` 全文仅 106 行（`agents/s01_agent_loop.py:1`），`agent_loop` 主循环就是一个 `while True`（`agents/s01_agent_loop.py:68`）加 `stop_reason != "tool_use"` 退出判定（`agents/s01_agent_loop.py:76`）。README 顶部的 THE AGENT PATTERN ASCII 图（`README.md:4-14`）即全仓总纲：User → messages[] → LLM → response → stop_reason 分叉。理解此图后，12 课全部是往这个循环上加"计划/记忆/并发/协作"四种器官。

## 2. 仓库地形（13 层图谱速览）

| 区域 | 内容 | 规模 |
|---|---|---|
| agents/ | s01-s12 教学脚本 + s_full 全量参考 | 14 文件 |
| docs/{zh,en,ja}/ | 三语讲义，五段式（问题/方案/代码/运行/要点） | 36 篇 |
| skills/ | agent-builder 主技能 + code-review/mcp-builder/pdf 三卡 | 9 文件 |
| web/ | Next.js 16 教学站（App Router + 三语 i18n） | 84 文件 |
| .github/workflows/ | ci.yml（web 构建）+ test.yml（Python 测试） | 2 文件 |
| 根 | 三语 README + .env 模板 + requirements.txt | 12 文件 |

两条主线互相咬合：**Python 线**（agents/ + docs/）讲机制，**Web 线**（web/）把每课机制做成动画与模拟器；`web/scripts/extract-content.ts` 是两条线之间的传送带（构建期从 agents/*.py 提取类/函数/工具/LOC 与版本 diff 生成 `versions.json` 1014 行，`web/scripts/extract-content.ts:19` 的 `s01_agent_loop.py -> s01` 即版本号推导规则）。

## 3. Python 教学线的递进逻辑

12 课是一条严格的能力叠加链，每课只加一个概念：

- **循环与工具（s01-s02）**：最小循环 → dispatch map。s02 的核心不变量写在注释里"加一个工具等于加一个 handler"（`agents/s02_tool_use.py:93`），`safe_path` 防目录逃逸（`agents/s02_tool_use.py:40`）。
- **单 agent 自管理（s03-s06）**：TodoManager 结构化计划（`agents/s03_todo_write.py:51`）→ `run_subagent` 递归进程子代理（`agents/s04_subagent.py:115`）→ SkillLoader 两层注入（元信息常驻 system prompt + 正文经 tool_result，`agents/s05_skill_loading.py:8`）→ 上下文压缩。
- **多 agent 协作（s07-s12）**：TaskManager 文件态任务图（`agents/s07_task_system.py:46`）→ BackgroundManager 守护线程+通知队列（`agents/s08_background_tasks.py:48-52`，daemon 线程 `:59`）→ MessageBus 文件邮箱（`agents/s09_agent_teams.py:77`）→ request_id 请求-响应协议（`agents/s10_team_protocols.py:6,44`）→ 任务板自主认领 `scan_unclaimed_tasks`/`claim_task`（`agents/s11_autonomous_agents.py:126,138`）→ 终局 worktree 隔离（780 行全系列最长，`agents/s12_worktree_task_isolation.py`，三大件 EventBus `:82` / TaskManager `:121` / WorktreeManager `:224`）。
- **s_full.py**（735 行）：把 s01-s11 全部机制组装进单文件，20+ 工具的 `TOOL_HANDLERS` 表（`agents/s_full.py:577`）与分派（`:689`）——"读完 12 课后的完整答案"，非教学课。

**控制面/执行面分离**是 s12 的点题句："Tasks are the control plane and worktrees are the execution plane"（`agents/s12_worktree_task_isolation.py:6`）。

## 4. Web 教学站的架构

Next.js 16.1.6 + React 19.2.3（`web/package.json:17-18`），App Router 以 `[locale]` 动态段生成 en/ja/zh 三站；`(learn)` 路由组下五条路由（版本详情/版本差异/时间线/对比/分层地图）。组织轴心是 `web/src/lib/constants.ts`：`LEARNING_PATH = VERSION_ORDER`（`:5`）与五层能力分组 `LAYERS`（`:31`）——tools/planning/memory/concurrency/collaboration，正好对应第 3 节的四段递进（工具层单列）。

每个版本页三个核心消费端：`SessionVisualization` 按版本号从 12 条 `React.lazy` 注册表取专属动画组件（`web/src/components/visualizations/index.tsx:10-21`）；`AgentLoopSimulator` 以 12 条动态 `import("@/data/scenarios/sNN.json")` 按需拉模拟对话脚本（`web/src/components/simulator/agent-loop-simulator.tsx:11-24`）再交给 `useSimulator` 播放引擎；diff 页消费 `versions.json` 里的版本间差异。

## 5. 数据流与内容生产线

web 站是"生成物驱动"的：`extract-content.ts` 构建期扫 Python 源码与三语 markdown，产出 `web/src/data/generated/versions.json`（12 版本元数据+diff+全量源码，1014 行）与 `docs.json`（36 条讲义）；`annotations/sNN.json` 12 份是每版的设计决策注解（设计卡数据源），`scenarios/sNN.json` 12 份是模拟器对话脚本；`execution-flows.ts` 是执行流程图数据。改 agents/ 或 docs/ 后必须重跑提取脚本，站点内容才会更新——这是新人最容易踩的第一坑。

## 6. 运行与验证

Python 线极轻：依赖仅 `anthropic>=0.25.0` 与 `python-dotenv` 两项（`requirements.txt:1-2`）。环境配置走 `.env.example`（Anthropic 默认端点，注释内给 MiniMax/GLM/Kimi/DeepSeek 四家 OpenAI 兼容改法）；`.env.zhipu` 是智谱 GLM-5 本地实验配置，指向 `open.bigmodel.cn/api/paas/v4/` 并硬编码 clash 代理 7890（`.env.zhipu:3,12-14`）——**这是个人实验残留而非通用配置，key 均为占位符**。Web 线 `cd web && npm ci && npm run dev`。

## 7. 已核实勘误与陷阱（新人必读）

1. **test.yml 引用不存在的 tests/**：`python tests/test_unit.py`（`.github/workflows/test.yml:24`）与 `python tests/test_${{ matrix.session }}.py`（`:47`，矩阵 v0-v9/8a/8b/8c）指向的 tests/ 目录在仓库中不存在——CI 里这两个 job 必然失败，属占位工作流；web-build job 才是有效的。
2. **s06 压缩实为两层**：讲义与注解说"三层压缩（micro/auto/archival）"，但源码只有 `micro_compact`（`agents/s06_context_compact.py:67`）与 `auto_compact`（`:97`）两个函数——"archival"由 auto_compact 第一步 save transcript 承担，无独立第三层代码。
3. **scanner 双盲区**（图谱质量口径）：12 条 React.lazy（`visualizations/index.tsx:10-21`）与 12 条动态 JSON import（`agent-loop-simulator.tsx:11-24`）均不被静态扫描捕获，相关 depends_on 边由人工补扫；引用本仓图谱时这两组边是工人核实产物。
4. **web/README.md 是脚手架残留**：create-next-app 默认模板文档，未做项目化改写，不要从中找架构信息。
5. **s01 的 `while` 出现三处**：`:7`（文档示例）、`:68`（agent_loop 主循环）、`:92`（bash 交互壳）——读代码时注意区分主循环与演示循环。

## 8. 推荐阅读路径

按 tour 16 步走：先 README 总纲（T01）→ s01+s02 吃透"循环不变"（T02-T03）→ s03-s06 单 agent 四件套（T04-T06）→ s07-s12 协作五连（T07-T09）→ s_full 对照（T10）→ skills 生态（T11）→ 转入 Web 线（T13-T16）。中文读者用 docs/zh/ 配读；想看"每版为什么这样设计"直接读 `web/src/data/annotations/sNN.json`（s12 有 6 条决策，全库最多）；想跑着玩直接 `python agents/s01_agent_loop.py` 起最小 agent。

（完 · 锚点 26 处，全部源码核实）
