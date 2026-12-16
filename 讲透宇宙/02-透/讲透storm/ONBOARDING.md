# stanford-oval/storm 新人导览（ONBOARDING）

> 基于仓内 understand 图谱（236n/590e/16 层/16 步，@fb951af7）+ 源码行号锚核实。锚 `文件:行号` 均以源码为准。

## 1. 项目速览：这个库在解什么题

STORM（斯坦福 Oval 组，NAACL'24）解决"从零把话题写成 Wikipedia 级带引用长文"。核心洞察：**直接让 LLM 写长文会平庸，因为提问视角单一**——所以把写作前置为"多视角知识采集"：模拟 Wikipedia 撰写人与多个领域专家对话，每个视角反复"提问→检索→追问"，再基于立体知识生成大纲与成文。Co-STORM（ACL'24 outstanding paper）把人拉进循环：LLM 专家、模拟用户与真人圆桌协同，讨论沉淀为树状知识库（knowledge pyramid）后成文。

代码规模克制：64 文件约 1.5 万行 Python，两条管线（`storm_wiki` 经典 / `collaborative_storm` 协作）+ LM/RM 适配层 + Streamlit demo。依赖面极窄——`requirements.txt:1` 锁死 `dspy_ai==2.4.9`，全库 prompt 工程架在 dspy Signature/Module 双轨上；`setup.py:19` 版本 1.1.1。

## 2. 十秒看懂目录结构
```
knowledge_storm/
├── interface.py         # ABC 契约：InformationTable/Article 等
├── lm.py                # LM 层：全厂商包装（1200+ 行）
├── rm.py                # RM 层：11 个 dspy.Retrieve 子类
├── encoder.py           # LiteLLM embedding 封装
├── logging_wrapper.py   # EventLog 观测层
├── utils.py             # Qdrant/清洗/IO 工具
├── dataclass.py         # Co-STORM 数据结构（KnowledgeNode 树）
├── storm_wiki/          # 管线 A：无人值守 STORM（engine+五阶段模块）
└── collaborative_storm/ # 管线 B：人机圆桌 Co-STORM（engine+13 模块）
examples/                # 13 个端到端示例
frontend/demo_light/     # Streamlit 演示前端
```

两条管线模块目录里各有 `article_generation.py`——同构不同实现（STORM 从对话表成文，Co-STORM 从知识库树成文），别混。

## 3. LM/RM 适配层：换模型零改动管线的秘密

全库最值得抄的一层。`lm.py:57` 基类 `LM` 往下 12 个包装类把所有厂商拉平成 dspy 口径：`lm.py:192` `LitellmModel`（聚合网关，`lm.py:116` `cached_litellm_completion` 带 SQLite 磁盘缓存）、`lm.py:276` `OpenAIModel`、`:366` `DeepSeekModel`、`:709` `ClaudeModel`、`:845` `VLLMClient`、`:935` `OllamaClient`、`:1159` `GoogleModel`。CONTRIBUTING 钉死扩展契约：**新模型只需往 lm.py 加一个类**，管线零改动。

RM 层同理：`rm.py:13` `YouRM` 起共 11 个 `dspy.Retrieve` 子类（`:179` `VectorRM` 自建向量库、`:406` `SerperRM`、`:644` `SearXNG`……），统一 `retrieve(query) -> Information` 出口。配套的 `storm_wiki/modules/retriever.py` 全文仅 233 行，主体是黑名单大字典：`retriever.py:11` `GENERALLY_UNRELIABLE`、`:202` `BLACKLISTED`，由 `:225` `is_valid_wikipedia_source` 做 URL 域过滤——引用质量第一道闸，论文口径的明确实验设计。

## 4. 管线 A：storm_wiki 五阶段流水线

`storm_wiki/engine.py:21` `STORMWikiLMConfigs` 摆明五阶段 LM 槽位（conv_simulator/question_asker/outline_gen/article_gen/article_polish）——**不同阶段可用不同档位模型**（gpt-4o 重活+4o-mini 杂活）。`engine.py:171` `STORMWikiRunner` 按序编排：

1. **视角生成**：`persona_generator.py:114` `StormPersonaGenerator` 抓 Wikipedia TOC 找相关话题，`:56` `GenPersona` 生成多元 persona；
2. **知识采集（论文心脏）**：`knowledge_curation.py:25` `ConvSimulator` 对每个 persona 跑多轮对话，`:128-154` 三个 Signature（AskQuestion/WithPersona/QuestionToQuery）负责提问与转检索式，`:84` `WikiWriter` 融合答案；深度由 `engine.py:146` `max_search_queries_per_turn` 控制；
3. **大纲**：`outline_generation.py:75` `WriteOutline` 生成初始大纲（`:140` `NaiveOutlineGen` 为无对话 ablation 对照）；
4. **成文**：`article_generation.py:15` 逐节收集相关对话，`:136` `ConvToSection` 转写为带引用正文；
5. **润色**：`article_polish.py:11` 先 `:56` `WriteLeadSection` 补导语，再 `:68` `PolishPage` 整页润色。

`storm_wiki/modules/callback.py` 的 `BaseCallbackHandler` 提供八阶段钩子（`:4` on_identify_perspective_start、`:16` on_dialogue_turn_end 等），demo UI 与观测全从这条官方通道挂入，引擎与展示解耦。

## 5. 管线 B：collaborative_storm 圆桌协同

`collaborative_storm/engine.py:24` `CollaborativeStormLMConfigs` 同样分槽位配 LM；`:190` `RunnerArgument` 聚合参数；`:294` `TurnPolicySpec` 四元组（重组知识库/更新专家/润色话语/发言 agent）决定每回合行为；`:319` `DiscourseManager` 执行；`:505` `CoStormRunner` 主循环暴露 `run_query` 给人类逐轮输入。

圆桌的核心结构是 `dataclass.py:86` `KnowledgeNode`：树状知识库节点，携带内容片段、引用集、嵌入向量与增删改（`:139` `add_child` 带 duplicate_handling 三策略、`:206` `insert_information`）。**知识库不是聊天记录的副本，而是讨论的再组织**：`expert_generation.py` 遴选专家；`costorm_expert_utterance_generator.py` 两阶段生成专家话语；`grounded_question_generation.py` 主持人总结讨论后转口语提问、`grounded_question_answering.py` 接地作答；`information_insertion_module.py:53` 把新信息**逐层导航**插入树（insert/step/create 三动作）；`warmstart_hierarchical_chat.py:126` 热启动（`:70` 简报转对话打底）；`modules/article_generation.py` 从树成文。`modules/callback.py:5` 13 钩子覆盖圆桌全生命周期。

## 6. 接口契约与数据结构：两条管线的公共骨架

`interface.py:23` `InformationTable`（ABC）与 `:41` `Information`（url/snippets/meta，自带 md5 去重哈希）定义"检索信息"统一形态；`:136` `ArticleSectionNode` 与 `:162` `Article`（ABC）定义文章骨架，支持整文序列化。两条管线各自扩展：storm_wiki 侧 `storm_dataclass.py` 的 `StormInformationTable`+`DialogueTurn`；Co-STORM 侧 `dataclass.py:11` `ConversationTurn`+`KnowledgeBase`。观测层 `logging_wrapper.py:10` `EventLog` 逐次记录 LM 调用 token 计数，`:55` `LoggingWrapper` 包装全部 LM 出口。

## 7. 周边工程：examples 矩阵与 demo_light 前端

`examples/` 是最好的使用文档：13 个脚本覆盖 10 种接入姿势——5 家 API、2 种自托管（vLLM/Ollama）、全离线组合（Ollama+SearXNG）、精简模板（`run_storm_wiki_serper.py` 175 行）、自建语料（VectorRM+Kaggle arXiv 预处理）。所有脚本同构：装配 LMConfigs→`STORMWikiRunnerArguments`→Runner.post_run（`run_storm_wiki_gpt.py:89` 起）。`frontend/demo_light/pages_util/CreateNewArticle.py:14/57/69/96` 用六态状态机驱动管线，中间产物逐态落盘。CI 上 `format-check.yml` 与 `.pre-commit-config.yaml` 构成 Black 双重防线。

## 8. 已知债务、勘误与上手路径

- **`KnowledgeBaseSummmary` 三重 m 拼写错误**：`knowledge_base_summary.py:6` 与 `grounded_question_generation.py:23` 两文件**重复定义**同一个拼错的 Signature，各自 `dspy.Predict` 实例化——改名需两处同步，且 Signature 的 docstring 即 prompt，改动即行为变化。
- **`CoStormRunner.from_dict` 丢配置**：`collaborative_storm/engine.py:555-556` FIXME 明言"does not use the lm_config data"——会话恢复时模型配置被静默重置为默认，离线复盘要警惕。
- dspy 双轨贯穿全库：**Signature（声明式 prompt 契约）+ Module（可组合 forward）**，全库命中 91 处；dspy_ai 锁 2.4.9（`requirements.txt:1`）因内部 API 新版本变动剧烈。
- 两条管线各有 `article_generation.py`，grep 注意路径前缀消歧；`retriever.py` 名不副实——不做检索，只做来源黑名单过滤。

**上手路径**：T01-T03 tour → 跑通 `run_storm_wiki_gpt.py` → 读 `storm_wiki/engine.py` 主编排 → 沉入 `knowledge_curation.py`（论文机制）→ 换读 `collaborative_storm/engine.py`+`dataclass.py`（KnowledgeNode 树）→ 最后用 demo_light 可视化全流程。
