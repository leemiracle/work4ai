# 05 · WebSailor 系与占位项目群 —— 实仓与论文占位层的分界

## 一、角色定位

这个仓的组织逻辑是"论文优先"：WebAgent/ 下 16 个子项目里，相当一部分目录只有 README 加 assets 配图，是论文发布的占位层；真正可运行的代码集中在少数几个实仓。WebSailor 系的分层是典型样本——WebSailor 本体是全功能实仓（数据+推理+评测），WebSailor-V2 只有一页 README（2379 字节加两张图），WebLeaper/WebResearcher 与 Agent/ 下的 AgentFounder/AgentScaler 同为 README-only。分清"有论文无代码"的占位层与可运行层，是使用这个仓的第一课：根 README 的论文索引（`README.md:200-210`）把四篇论文（WebSailor/WebResearcher/WebSailor-V2/WebLeaper）统一挂在一个仓名下，容易让人误以为都有代码。

## 二、内部结构

WebSailor 实仓三层：`dataset/sailorfog-QA.jsonl` 是 SailorFog-QA 合成数据的样例文件，仅 19 行 question/answer 对（如 SDO 太阳观测仪、Bloom's Taxonomy 溯源等高混淆度题目），全量数据在 HuggingFace，README 明确标注此处只是样例（`WebSailor/README.md:96`）；`src/` 是推理评测主体——`react_agent.py:20` 的 `MultiTurnReactAgent` 继承 FnCallAgent，`react_agent.py:15` 把每轮上限 `MAX_LLM_CALL_PER_RUN` 定为 40（比根主线 100 更保守），`react_agent.py:42` 指向本机 6001 端口的 SGLang 服务；配套 tool_search/tool_visit/prompt/evaluate 与 `eval_data/example.jsonl`（1 行格式样例）。`run.sh:33-40` 是资源布局的钥匙：8 卡切成两台 SGLang 服务器——6001 跑被测模型（tp 2），6002 跑摘要模型（默认 Qwen2.5-72B-Instruct，tp 4，README `WebSailor/README.md:63` 说明推理会跑三次再评测）。requirements 仅两行：`sglang[all]` 与 `qwen-agent[gui,rag,code_interpreter,mcp]`。占位层五个目录的物理形态：WebSailor-V2（README+2 图）、WebLeaper（README+assets）、WebResearcher（README+assets）、Agent/AgentFounder（README 26464 字节+assets）、Agent/AgentScaler（README 2413 字节+assets），全部零 .py 文件。

## 三、外部连接

实仓与占位层的对外依赖完全不同。WebSailor 对外连：HuggingFace 模型 `Alibaba-NLP/WebSailor-3B`（`WebSailor/README.md:47`）、serper/jina 搜索访问 API（凭据 `GOOGLE_SEARCH_KEY`/`JINA_API_KEY`）、SGLang 双服务。占位层只连论文与配图：WebSailor-V2 README 声称的 SailorFog-QA-2 数据集与双环境 RL 框架（`WebSailor-V2/README.md:13`）以及 Qwen3-30B-A3B 基座的成绩单（`:21`，BrowseComp-EN 35.3/HLE 30.6）目前只能从 arXiv 2509.13305（`:25`）读到，代码未随仓开源；WebResearcher 的 arXiv 徽章本身就是 2509.13309（`WebResearcher/README.md:9`），徽章后还残留着 `<!-- Placeholder link -->` 注释——占位层的自我供认；WebLeaper 论文号 2510.24697 挂在根 README `README.md:210`；AgentFounder 主张 Agentic CPT（持续预训练）造出 AgentFounder-30B（`AgentFounder/README.md:3`）；AgentScaler 讲环境规模化（`AgentScaler/README.md:4`），评测集是 τ-bench/τ2-Bench/ACEBench（`:9`）。

## 四、数据流

SailorFog 的核心思路（`WebSailor/README.md:13`）：把信息检索任务分三级，Level 3 = 高初始不确定性+非线性求解路径；合成方法是先构建稠密知识图谱再做信息混淆（obfuscation），逼 agent 做创造性探索而非模板化推理。评测数据流：选数据集（gaia/browsecomp_zh/browsecomp_en/xbench-deepsearch 四选一）→ `run.sh:106-108` 关掉私有链开关（NLP_WEB_SEARCH_ONLY_CACHE/ENABLE_READPAGE/ENABLE_SFILTER 全 false，走公开 serper/jina）→ run_multi_react.py 并发推理（MAX_WORKERS=20）→ evaluate.py 按三次推理结果出分。19 行样例即这条管线的最小输入。

## 五、设计决策

占位层的存在是学术开源的常见折衷：论文发布有时效压力，训练/RL 管线的代码工程量大且依赖内部基础设施（V2 的"managed real-world environment"涉及线上托管环境，天然难开源），先 README 占位再补代码是行业惯例。但批判地看有多处粗糙：WebSailor-V2 的 README 标题仍是 `# WebSailor: Navigating Super-human Reasoning for Web Agent`（`WebSailor-V2/README.md:1`），一代标题未随版本更新；WebLeaper 的 markdown 本身有语法损伤——`<p align="center"\>` 结尾括号被转义（`WebLeaper/README.md:3`），列表项缺 `-` 前缀，渲染是坏的；WebResearcher 徽章里的 Placeholder 注释说明是从模板复制后没清理。这些细节提示占位层是快速拼装的产物，内容以论文为准、代码承诺不可当真。

## 六、新人提示

找 WebSailor-V2/Leaper/Researcher/AgentFounder/AgentScaler 的代码会一无所获，五个目录只有 README——先读论文（arXiv 号都在各自 README），别在目录树里空耗。想跑通的是 WebSailor：按 `run.sh` 准备 8 卡（或改小 tp）、设 SUMMARY_MODEL_PATH、配 `GOOGLE_SEARCH_KEY`/`JINA_API_KEY`，从 `eval_data/example.jsonl` 起步。评估 19 行 sailorfog 样例只够冒烟，正式实验去 HuggingFace 下全量。引用 WebSailor-V2 成绩时注明"代码未开源"，避免读者误判可复现性。
