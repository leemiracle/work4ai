# OWL（Optimized Workforce Learning）新人导航

> 仓库：camel-ai/owl @ 8492847。Python 3.10–3.12（`pyproject.toml:10`），核心依赖 `camel-ai[owl]==0.2.84`（`requirements.txt:1`）。行号锚已在源码核实。

## 1. 项目定位与全貌

OWL 是 CAMEL-AI 开源的多 agent 任务自动化框架，立身之本是 GAIA 基准：`README.md:42` 宣称平均分 69.09、开源框架第一；2025-03-03 首次登顶 58.18（`README.md:161`），复现须切 `gaia58.18` 分支（`README.md:190`）。

OWL 是 camel-ai 之上的应用层剧本：ChatAgent、Workforce、toolkits、模型工厂全由 camel 提供，本体只贡献角色扮演引擎（`owl/utils/enhanced_role_playing.py`，610 行）、文档工具（`owl/utils/document_toolkit.py`，322 行）、GAIA 评测（`owl/utils/gaia.py`，428 行），外加入口剧本与社区场景。

## 2. 架构总览

图谱 12 层折叠为依赖链：配置→引擎→界面→示例→社区→交付。

- **配置基座**：`requirements.txt:1` 锁版本；`owl/.env` 承载 API key（`examples/run.py:39-40` 挂载）。
- **核心引擎**：`owl/utils/` 四模块，`owl/utils/__init__.py` 只导出 7 个符号。
- **界面层**：`owl/webapp.py`+zh/jp/backup 四变体，Gradio 7860 端口。
- **示例层**：`examples/` 六入口，全走 Workforce 范式。
- **社区生态**：15 个场景目录，各自独立 requirements
- **容器交付**：`.container/Dockerfile:1` 基于 python:3.10-slim，uv 虚拟环境（`Dockerfile:33`），浏览器场景封装 xvfb-python（`Dockerfile:44`）；`docker-compose.yml:32` 映射 7860；`.github/workflows/docker-build.yml:47` 推镜像。

## 3. 核心引擎深入

`OwlRolePlaying`（`enhanced_role_playing.py:31`）继承 camel RolePlaying，实现"指令-执行"双 agent 社会。子类 `OwlGAIARolePlaying`（`:394`）覆写 step()：user 消息含 `TASK_DONE`（`:415`）时切终局提示——以 `<analysis>`/`<final_answer>` 标签输出并遵守 GAIA 答案格式（`:426-440`）；未完时把原始任务作 auxiliary_information 注入（`:416-422`），提醒"先调工具再回话、写码要运行"（`:459-464`）。

`run_society`（`:481`）驱动循环：默认 `round_limit=15`，每轮 `society.step`（`:493-494`），tool_calls 记入 chat_history（`:505-520`），遇 terminated 或 `TASK_DONE`（`:531`）断，答案取末轮消息（`:537`）。异步版 `arun_society`（`:546`）。

`DocumentProcessingToolkit`（`document_toolkit.py:41`）只暴露 `extract_document_content`（`:61`）：按扩展名分派——图片交视觉模型（`:76`）、Excel 走 excel_tool（`:86`）、zip 解压（`:90`）、json/py/xml 直读、网页 requests 失败 fallback unstructured（`:121-147`）。

`GAIABenchmark`（`gaia.py:37`）：`download`（`:65`）拉数据集，划分 2023/validation 与 2023/test（`:113-114`），`question_scorer`（`:337`）归一化比对（数字容忍浮点、字符串去标点去冠词）。

## 4. 界面与示例体系

`owl/webapp.py`：`MODULE_DESCRIPTIONS`（`webapp.py:244`）注册模块清单供下拉框（`:1100`）选择；提问后 `run_owl` 动态 `importlib.import_module("examples.{module}")`（`:357-360`），检查 `construct_society`（`:378`）后构建社会（`:391`）交 `run_society`（`:404`）。四变体并存=每改界面需同步多处（见第 7 节）。

examples 侧：`run.py` 三函数——`construct_agent_list`（`run.py:45`）建六个同型模型、组装七类工具（`:82-94`），捏三个专职 ChatAgent：Web Agent（提示词内嵌"先查 Wikipedia""粗粒度搜索词"，`:96-124`）、Document Processing、Reasoning Coding；`construct_workforce`（`:173`）经 `add_single_agent_worker` 装进 Workforce（`:200`）；main 里 Task 交 `process_task`（`:225-231`）。五兄弟同构只换模型工厂。

## 5. 社区用例生态

治理契约 `community_usecase/COMMUNITY_CALL_FOR_USE_CASES.md`（双语征集令）：做用例或开发新工具两种贡献。

MCP 集成范式：7 个用例共享三步——`mcp_servers_config.json` 声明 server，`MCPToolkit(config_path=...)` 加载（`Mcp_use_case/Content_curator.py:68-69`），`get_tools()` 进工具表（`:59`/`:96`）；qwen3_mcp 是 SSE 变体（`qwen3_mcp/run_mcp_qwen3.py:266`，`:282`）。

两大金融战役：

- **stock-analysis（美股）**：`run.py:30` 导入 run_society，`:56` 包 `run_society_with_strict_limit` 轮次硬限；`tools/sec_tools.py`（194 行 SEC 检索），`agent/sec_agent.py:13` 组装 agent。
- **a_share（A 股）**：`src/agents/` 12 文件=基类+11 角色，`src/main.py` 实际接线 **10 个**（README.md:33 自述同）：市场数据（`market_data_agent.py:18`）、四分析师、多空双研究员、辩论室（`debate_room.py:15`）、风险、组合管理；`investment_agent.py` 是**双重孤儿**——main.py 不导入，其 :26 引用的 `"investment_analyst"` 在 `roles.py:208-219` 不存在。`src/main.py:278` argparse CLI；`src/tools/api.py:12` 走 akshare（`api.py:5`）。

## 6. 关键数据流

**CLI 链**：main（`run.py:217`）→ Task 包问题（`:225`）→ `workforce.process_task`（`:231`）→ 协调 agent 派三 worker → ChatAgent 自主调 FunctionTool（search_duckduckgo `run.py:119`、浏览器、代码执行）→ 回填打印。

**webapp 链**：`validate_input`（`webapp.py:331`）→ 动态导入（`:357-360`）→ `construct_society`（`:391`）→ `run_society`（`:404`）→ 每轮 user 产指令、assistant 调工具（`enhanced_role_playing.py:506-518`）→ `TASK_DONE` 终局格式化（`:426-440`）→ 末轮消息即答案（`:537`）→ token 报告返前端（`:414-428`）。

共同底座是"指令 agent+执行 agent"轮转：指令方拆解验收，执行方持全部工具，终止权在指令方——社会分工换单体 agent 自控力。

## 7. 工程决策与已知陷阱

已核实勘误：

1. **拼写错误钉死在公共类名**：`ExcelRolePalying`（Palying）——`excel_analyzer/data_analyzer_zh.py:44` 与 `data_analyzer_en.py:44` 双语同错。
2. **函数名笔误**：`licenses/update_license.py:22` `fine_license_start_line`，fine 应为 find。
3. **webapp 清单与执行契约双重过时**：MODULE_DESCRIPTIONS（`webapp.py:244`）列 15 模块而 examples 实际 6 入口；webapp 契约要求 `construct_society`（`:378`/`:391`），但六入口已全重构为 `construct_workforce`——**选任何模块都落 "Module interface incompatible"（`:385`）**，仓内最重的债。
4. **版本锁漂移**：主仓 0.2.84，stock-analysis 0.2.35（其 `requirements.txt:2`）、a_share 0.2.36（其 `requirements.txt:1`），混装易踩代差。
5. **GAIA 复现口径**：跑分须用 `gaia58.18` 分支（`README.md:190`）；含真实网页交互，结果随网络波动。
6. **a_share 口径**：investment_agent 双重孤儿；CLI 默认 qwen（`main.py:287`）与函数签名默认 gemini（`main.py:48`）不一致。

工程决策三笔：核心引擎只依赖 camel 三基类（RolePlaying/BaseToolkit/BaseBenchmark），610 行撑起全部差异——薄应用层存活之道；文档处理收敛单工具入口（`document_toolkit.py:61`）；webapp 动态导入+契约检查方向对但无人跟进——插件契约必须配迁移清单。

## 8. 新人上手路线

1. **跑通入口**：`OPENAI_API_KEY` 进 `owl/.env`，`python examples/run.py`（默认任务统计本仓 star/fork 画图，`run.py:220`）；再跑 `run_deepseek.py` 体会切模型。
2. **精读引擎**：通读 `enhanced_role_playing.py`，抠 OwlGAIARolePlaying 提示注入两分支（`:416-422`/`:426-440`）。
3. **改引擎**：照 excel_analyzer 子类范式（`data_analyzer_en.py:44`）改系统提示或 step 注入。
4. **加 worker**：在 `construct_agent_list`（`run.py:45`）加专职 agent。
5. **接 MCP**：抄 `Content_curator.py` 三步模板（config json → MCPToolkit `:68-69` → get_tools `:96`）。
6. **进社区**：对照征集令建目录+独立 requirements，锁定验证过的 camel 版本。
