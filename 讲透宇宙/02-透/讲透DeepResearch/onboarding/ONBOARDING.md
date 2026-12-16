# Alibaba-NLP/DeepResearch 仓库 ONBOARDING

> 基于知识图谱（500 节点/856 边/16 层/16 步 tour，commit f72f75d）与全源码行号核实撰写。所有 `文件:行号` 锚均经 Read 源文件验证。

## 1. 仓库定位与一句话理解

一句话：**阿里通义实验室的 Deep Research agent 聚合仓——顶层是 Tongyi-DeepResearch-30B-A3B 模型的官方推理主线，WebAgent/ 子目录沉淀了从 WebDancer 到 WebWatcher 十余代研究项目的完整演进现场**。

根 `README.md:32` 明确模型定位：30.5B 总参数、3.3B 激活（MoE），专为 long-horizon、deep information-seeking 任务设计，在 HLE/BrowseComp/WebWalkerQA 等基准上达到 SOTA。`README.md:34` 交代了血缘：Tongyi DeepResearch 建立在 WebAgent 项目之上——这解释了仓库的"洋葱"结构：外层是成品模型的工程化交付（`inference/` + `evaluation/`），内层 `WebAgent/` 是十几篇论文的实验代码按时间堆叠的家族相册，另有 `Agent/` 下 AgentFounder/AgentScaler 两个 CPT/环境规模化子项目。README `:198-215` 列出 18 篇家族论文（WebWalker ACL 2025 到 NestBrowse），是理解本仓的最短索引。

新人第一印象应建立三个预期：①这不是单一项目，而是"一个产品 + 十四个研究遗迹"的复合体，各子项目代码风格、依赖版本互不兼容；②主线 `inference/` 才是可跑的交付物，子项目多为论文复现参考，部分（WebLeaper/WebResearcher/WebSailor-V2）只有 README 占位；③仓库仍在活跃期（HEAD commit 2026-02），勘误与半成品并存，下文如实标注。

## 2. 总体架构：三层组织

**第一层·顶层主线 `inference/`**：通用 ReAct agent 五件套——`react_agent.py` 循环体、`prompt.py` 系统提示、五个工具文件（search/visit/scholar/python/file）、`run_multi_react.py` 多进程跑批器、`run_react_infer.sh` 一键脚本，加 `eval_data/` 与 `file_tools/`（PDF/视频解析）。它不依赖任何子项目，直接对标 GAIA 式评测。

**第二层·`WebAgent/` 子项目矩阵**（14 个目录）：WebDancer（第一代端到端 demos 全栈：agent+gui+llm 双后端+私有工具）、WebSailor（SailorFog 数据合成+src 推理）、WebWalker（走图 RAG）、WebShaper（500 条任务合成样例）、NestBrowse（全异步 MCP 浏览）、AgentFold（树折叠上下文管理）、ParallelMuse（并行 rollup 聚合）、WebResummer（断点续跑+摘要压缩）、WebWeaver（两阶段报告生成，最大子项目含 topsdk）、WebWatcher（视觉线：docker+vl_search_r1+browsecomp-vl）、WebSailor-V2/WebLeaper/WebResearcher（README-only 占位）。

**第三层·`evaluation/` 官方评测**：`evaluate_deepsearch_official.py` 与 `evaluate_hle_official.py` 两个裁判脚本 + judge prompt。三层之外还有 `Agent/`（AgentFounder=agentic CPT、AgentScaler=环境规模化）与 `Tech_Report.pdf`。

架构上最值得注意的是**工具链的血脉继承**：主线 `inference/tool_search.py:18` 的 `@register_tool("search")` 与 WebDancer `demos/tools/private/search.py:12` 的同名注册器同构（后者用 GOOGLE_SEARCH_KEY，前者换 SERPER_KEY），WebSailor/WebResummer/WebWeaver 的 src 又各自复制一份——每个子项目自带全套工具副本而非引用公共库，是"论文代码各自封装"研究仓的典型形态。

## 3. 目录导航：16 层图谱地图

知识图谱 16 层与目录的映射（层号→内容）：

- **L01 门面层**：README/FAQ/requirements(188 行 pinned)/.env.example 与占位项目。勘误：`assets/README.md` 实为 1290x414 PNG 图片非文档。
- **L02-L03 主线层**：inference/ 全家（L02）+ evaluation/ 官方评测（L03）。
- **L04 WebDancer 层**：demos/agents/search_agent.py:10 `class SearchAgent(Assistant)`（继承 qwen_agent 的 Assistant 而非 FnCallAgent，是家族中最老的一代写法）+ gui/web_ui.py 可视化。
- **L05 WebSailor 家族层**：src/ 复刻版 react_agent + dataset/sailorfog-QA.jsonl。
- **L06 WebWalker/WebShaper 层**。
- **L07 NestBrowse 层**：唯一 MCP 通道子项目。
- **L08 AgentFold/ParallelMuse 层**。
- **L09 WebResummer 层**。
- **L10-L12 WebWeaver 层**：报告生成主线（L10）+ tool/ 工具链（L11）+ topsdk 淘宝网关副本（L12）。
- **L13 WebWatcher 容器与 VL 数据层**。
- **L14-L15 vl_search_r1 内嵌 qwen_agent 框架层**：agent.py:16 `class Agent(ABC)` 基类 + llm/ 十余种后端（qwenvl/qwenaudio/qwenomni 全模态系列）+ tools/private 阿里内搜链。
- **L16 分词与评测收官层**：qwen.tiktoken（151643 行 BPE 数据）+ 四评测集。

导航口诀：**跑模型只看 L02-L03；读演进史按 L04→L13 顺序；改视觉线才需要下潜 L14-L16**。

## 4. 核心数据流

### 4.1 主线 ReAct 循环（inference/react_agent.py）

一次问答的完整生命周期：

1. **初始化**：`run_multi_react.py:167` 构造 `MultiTurnReactAgent`，工具列表 `["search","visit","google_scholar","PythonInterpreter"]`；`react_agent.py:31-37` 实际注册五工具（含 parse_file）。
2. **系统提示组装**：`prompt.py:1` 的 SYSTEM_PROMPT（"You are a deep research assistant"）内嵌五个工具 JSON schema（`:9-27`），尾部 `:35` 预留 "Current date: " 由 `react_agent.py:134` 拼接当天日期注入时效感知。
3. **循环体**（`react_agent.py:138-209` 的 while）：调 `call_server()`（`:59`，OpenAI 兼容协议打 vLLM 端口，stop 序列 `:77` 为 `<tool_response>`）→ 模型输出含 `<tool_call>{json}</tool_call>` 则在 `:159-177` 解析执行，结果包上 `<tool_response>` 标签（`:26-27` 定义的 OBS_START/OBS_END）回灌为 user 消息；输出含 `<answer>` 则 `:180-182` 终止。
4. **三重保险**：调用次数上限 `:29` MAX_LLM_CALL_PER_RUN=100（环境变量可覆盖）；墙钟超时 `:140` 150 分钟；token 上限 `:186-193` 超 110K 时注入"停止搜索立即作答"指令强制收尾。
5. **跑批**：`run_multi_react.py:96-108` 读已输出 jsonl 跳过已处理 question（断点续跑），`:113` 定义 6001-6008 八个 planning 端口，`:118-140` 对 question 做粘性端口分配，`:174` ThreadPoolExecutor（默认 20 worker × 3 rollout）并发。

### 4.2 WebWeaver 两阶段报告流

问答升级为写报告：`run_search_outline.py` 驱动 `react_agent_search_id.py:29` 的 `MultiTurnReactAgentSearch` 做带身份多跳检索（MAX_LLM_CALL_PER_RUN 降为 `:25` 的 40），产出 outline 存入 page_info；`check_invalid_item`（run_search_outline.py:17-23）过滤 outline<100 字符的废品；再由 `run_write_outline.py` 驱动 `react_agent_outline_write.py:27` 的 `MultiTurnReactAgentWrite` 按大纲成文。检索阶段核心工具是 `tool/tool_search_and_visit.py:24-27` 的 `search_and_visit`——`:64-71` 显示它在一次调用内串接 Search()→SelectURL()→Visit() 三步。

### 4.3 vl_search_r1 视觉线

WebWatcher 的推理底座是**内嵌魔改的 qwen_agent 框架**（`WebWatcher/infer/vl_search_r1/qwen-agent-o1_search/`）：`qwen_agent/agent.py:16` 是标准 `class Agent(ABC)` 基类，`llm/` 目录含 qwenvl_dashscope/qwenvl_oai 等视觉后端，`tools/private/` 是阿里内搜链（nlp_web_search/jialong_visit/sfilter）。

## 5. 关键设计决策

1. **五工具极简主义**。主线只给 search/visit/google_scholar/PythonInterpreter/parse_file 五件（`react_agent.py:31-37`），且 search/visit 均接受**数组批量入参**（`tool_search.py:113-130` 循环多 query），把"并行搜索"的决策权交给模型而非框架——这是 Tongyi 报告中 ReAct 范式"严格考察模型内禀能力"哲学的代码落点。
2. **中英分流搜索**。`tool_search.py:38-56` 检测 query 含 CJK 字符即切 Serper 的 China/zh-cn location，否则 United States/en——一个朴素的 locale 路由。
3. **PythonInterpreter 双协议**。prompt 层规定 `<code>` 标签包裹代码（`prompt.py:11-25`），解析层 `react_agent.py:162-167` 特判 "python" 关键字提取 code 块，执行层 `tool_python.py:21-25` 打 SandboxFusion 远端沙箱（字节开源沙箱，endpoints 逗号分隔多实例）。
4. **搜索访问一体化**。WebWeaver `tool_search_and_visit.py` 把三步合成一个工具调用，显式降低 agent 轮次（对比主线每步一往返）。
5. **两阶段报告生成**。search_id→outline→write 流水线，page_info 结构在阶段间传递已访问页面避免重复爬取（`:45-50` parse_existing_page_info 去重）。
6. **SailorFog 幻觉任务合成**。`WebSailor/dataset/sailorfog-QA.jsonl` 用"不存在实体"构造高不确定性问题（样例问某虚构仪器名），逼模型在"知识不存在"压力下学会真搜索而非背诵。
7. **断点续跑与摘要压缩**。WebResummer 双机制：run_multi_react 的 question 级断点 + `summary_utils.py:33-39` 对历史轨迹剥 `<think>` 提取 `<summary>`、`:50-59` 的 QUERY_SUMMARY_PROMPT/_LAST 两模板增量摘要，防长程上下文爆炸。
8. **每子项目内嵌全套依赖**。WebWeaver `tool/` 里甚至放着 `redis_for_sdk-0.1.0-py3-none-any.whl` 内嵌 whl；WebWatcher 内嵌整个 qwen-agent 改版——研究仓"自包含优先于工程洁癖"的取舍。

## 6. 子项目演进谱系

按 README 论文列表（`README.md:198-215`）与代码形态排出时间线，每代的创新点与代码入口：

| 代际 | 项目 | 核心创新 | 代码入口 |
|---|---|---|---|
| 2025 初 | **WebWalker** | 浏览建模为图遍历；observation 信息抽取+critic 双段判别 | `WebWalker/src/agent.py:19`；记忆累积在 `:46`（变量名 momery，拼写原文如此） |
| 2025.05 | **WebDancer** | 端到端 agentic 训练框架四阶段（数据/轨迹/屏蔽 RL/评测） | `demos/agents/search_agent.py:10`，`:61` 默认 max_llm_calls=20 |
| 2025.07 | **WebSailor** | SailorFog 幻觉诱导合成+DUPO 策略优化 | `src/react_agent.py:15-16`（40 次调用/31K token 低预算口径） |
| 2025.07 | **WebShaper** | 信息寻求形式化（命题集合建模）合成任务 | `data/webshaper.500.jsonl`（500 条样例） |
| 2025.08 | **WebWatcher** | 视觉 DeepResearch（VL 模型进搜索循环） | `infer/docker_env/Dockerfile:2`（cuda:11.8 基镜像）+ vl_search_r1 |
| 2025.09 | **WebResummer** | 上下文摘要压缩（ReSum）长程搜索 | `src/summary_utils.py:50` |
| 2025.09 | **WebWeaver** | 动态大纲两阶段报告生成 | `react_agent_search_id.py:29` / `react_agent_outline_write.py:27` |
| 2025.09 | **WebSailor-V2** | 合成数据+可扩展 RL 逼近专有 agent | **仅 README，代码未开源** |
| 2025.09 | **WebResearcher** | 虚拟文档迭代深研 | **仅 README 占位** |
| 2025.10 | **AgentFold** | 树搜索+折叠式主动上下文管理 | `AgentFold/infer.py:26`（复用主线 inference 工具），serve.sh `:9` 第七八卡跑 gpt-oss-120b 做评估 |
| 2025.10 | **ParallelMuse** | 并行 agentic thinking（partial rollout+压缩聚合） | `compressed_reasoning_aggregation.py:15-19` |
| 2025.12 | **NestBrowse** | 嵌套 browser-use 异步子任务展开 | `infer_async_nestbrowse.py:19-31` 四工具全 async 分派 |
| 2026.02 | **WebLeaper** | 高效信息富集寻求 | **仅 README 占位** |

主线 Tongyi-DeepResearch-30B-A3B（2025.09 发布，`README.md:61`）是这条线的集大成者：合成数据管线 + agentic CPT + 端到端 on-policy RL 三板斧（`README.md:44-47`），Agent/ 下的 AgentFounder（CPT）与 AgentScaler（环境规模化）是训练侧的延续。

演进主线一句话：**从"教 agent 搜索"（WebDancer）到"造任务逼 agent 搜索"（WebSailor/WebShaper）到"管上下文"（WebResummer/AgentFold）到"写报告"（WebWeaver）到"看得见"（WebWatcher）**。

## 7. 评测体系

三层评测资产：

1. **官方裁判 `evaluation/`**：`evaluate_deepsearch_official.py:33-51` 用 json_schema 强约束 judge 输出（extracted_final_answer/reasoning/correct/confidence/strict 五字段），`:53-69` 另有中文 xbench 变体（"最终答案/解释/结论"）；`evaluate_hle_official.py` 对齐 Humanity's Last Exam 官方口径。judge 的角色提示在 `evaluation/prompt.py:1`（"Web Information Seeking Master"，要求反复交叉验证）。
2. **子项目自带 evaluate**：WebSailor `src/evaluate.py`、WebWalker `src/evaluate.py`、WebResummer `src/judge_prompt.py + evaluate.py` 各成闭环；AgentFold 直接在 serve.sh 里起 gpt-oss-120b 当 judge。
3. **视觉评测**：WebWatcher 双资产——`browsecomp-vl/bc_vl_level1.jsonl`（199 题）+ `bc_vl_level2.jsonl`（200 题）+ images/ 两级 tar 包；`infer/vl_search_r1/eval_data/` 下 hle/livevqa/mmsearch/simplevqa 四评测集；`infer/scripts_eval/mmrag_r1/` 提供多模态 RAG 沙箱（sandbox_module 代码执行沙箱）。

注意评测口径差异：主线 100 次 LLM 调用/110K token/150 分钟预算（`react_agent.py:29,140,186`），WebSailor 40 次/31K（低预算对比口径），跑分对比时预算参数不可混用。

## 8. 上手指南

**最小路径（约 30 分钟）**：

1. 环境：Python 3.10.0（README `:73` 明确其他版本可能有依赖问题），`conda create -n react_infer_env python=3.10.0` 后 `pip install -r requirements.txt`（188 行 pinned 全量锁）。
2. 配置：`cp .env.example .env`，必填 MODEL_PATH/SERPER_KEY_ID（搜索）/JINA_API_KEYS（网页阅读）/API_KEY+API_BASE（页面摘要模型）；可选 DASHSCOPE_API_KEY（文件解析）、SANDBOX_FUSION_ENDPOINT（代码沙箱，见 `.env.example` 的 SandboxFusion 注释段）。
3. 数据：`eval_data/` 下放 jsonl（每行 `{"question","answer"}`），文件题把文件名前缀进 question 并将文件放 `eval_data/file_corpus/`（README `:141-143`）。
4. 跑：改 `run_react_infer.sh` 的 MODEL_PATH/DATASET/OUTPUT_PATH 后 `bash run_react_infer.sh`——脚本 `:30-37` 会在 8 张卡各起一个 vLLM 实例（6001-6008 端口），`:56-92` 轮询 /v1/models 等就绪，`:117` 再调 run_multi_react.py。**没有 8 卡就删减端口并同步改 run_multi_react.py:113 的 planning_ports 列表**。
5. 评：跑 `evaluation/evaluate_deepsearch_official.py` 得官方口径分数。
6. 免 GPU 替代：按 README `:176-180` 改 `react_agent.py` 的 call_server 指 OpenRouter（需启用 `:87-88` 被注释的 reasoning_content 拼接）。

**深入子项目的建议顺序**：WebDancer demos（结构最完整）→ WebSailor src（与主线 diff 最小，看低预算差异）→ WebResummer（学摘要压缩工程）→ WebWeaver（学两阶段编排）→ NestBrowse（学 asyncio+MCP 写法，`mcp_client.py:17-30` 是仓内唯一 SSE MCP 客户端样例）→ WebWatcher（视觉线，先看 docker_env 再下潜 vl_search_r1）。

**勘误与坑清单（全部源码实证）**：

1. `WebAgent/.gitigore`——文件名拼错（igore≠ignore），git 完全不生效（`git check-ignore` 验证 exit 1），WebAgent 子树无任何 ignore 规则；知识图谱记录名为 `.gitigfore` 亦与实际不符，实际拼写是 `.gitigore`（3228 字节标准 Python 模板内容）。
2. `WebAgent/WebSailor-V2/README.md:1` 标题仍是 "# WebSailor" 未随项目改名更新，且代码未开源，目录仅 39 行 README。
3. WebLeaper/WebResearcher 同为 README+assets 占位，无任何代码。
4. `WebAgent/WebWeaver/topsdk/`（淘宝 TOP 网关 SDK 裁剪副本）中 3 个文件语法残缺：`ability304/request/taobao_httpdns_get_request.py:14`、`taobao_appip_get_request.py:14`、`taobao_openuid_get_request.py:14` 均 IndentationError（无法 import）；另 `topsdk/client.py:63` 有 `is not 200` 字面量比较 SyntaxWarning。
5. `assets/README.md` 实为 1290x414 PNG 图片（72KB），非文档。
6. `WebAgent/WebWalker/src/agent.py:46` 变量名 `self.momery`（memory 拼错）；`prompts.py:29` `STSTEM_CRITIIC_INFORMATION` 双拼错（SYSTEM/CRITIC）——引用时保持原文拼写。
7. `WebAgent/AgentFold/infer.py:32-37` API key 占位串拼作 "EMTPY"（应为 EMPTY）。
8. `inference/prompt.py:50` EXTRACTOR_PROMPT 末尾 "feilds" 拼错（fields）。
9. 知识图谱 L13 记"docker_env Dockerfile×2（cpu/cuda 双变体）"，实测 `find WebWatcher -name "Dockerfile*"` 仅一个 `infer/docker_env/Dockerfile`（cuda:11.8 单变体）——图谱记录与盘上实际不符。
10. WebWalker 的 `rag_system.py:12-19` 依赖 volcenginesdkarkruntime（火山方舟 Ark SDK）及 GEMINI 变量，暗示其曾对接多供应商后端，与 README 宣称的纯开源工具有出入。

**延伸阅读**：根目录 `Tech_Report.pdf`（Tongyi DeepResearch 技术报告）、`FAQ.md`（本地部署问答）、`WebAgent/README.md`（家族总索引）。

（完）

