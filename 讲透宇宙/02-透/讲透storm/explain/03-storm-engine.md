# 03 · STORM Wiki 引擎：engine.py 的五阶段编排与 callback 解耦

## 角色定位
`knowledge_storm/storm_wiki/engine.py` 是经典 STORM 管线的"总指挥"：不干活，只定顺序、传资源、发事件。`engine.py:171` `STORMWikiRunner` 把"话题→带引用长文"拆成五个阶段依次执行，是读懂整条管线的地图。`modules/callback.py` 的 `BaseCallbackHandler` 则是引擎与外界的唯一观测通道——demo UI 的进度条、中间产物落盘全靠它。

## 内部结构
三个核心类：
- `engine.py:21` `STORMWikiLMConfigs(LMConfigs)`：五个槽位——conv_simulator_lm（对话模拟，除提问）、question_asker_lm（提问）、outline_gen_lm（大纲）、article_gen_lm（成文）、article_polish_lm（润色）。每个槽位可独立配模型与温度；
- `engine.py:128` `STORMWikiRunnerArguments`：运行参数 dataclass，`engine.py:146` `max_search_queries_per_turn` 与 `engine.py:162` `max_thread_num` 控制检索预算与并发（`engine.py:181` 构造 `Retriever(rm, max_thread=...)` 时消费）；
- `engine.py:171` `STORMWikiRunner(Engine)`：持有模块实例，`__init__` 完成装配（persona 生成器/对话模拟器/大纲/成文/润色五模块各拿自己的 LM 槽位），`post_run` 串行执行五阶段，每阶段前后回调 callback。

callback.py 侧钩子按阶段命名对齐：`callback.py:4` `on_identify_perspective_start/end`（视角生成）、`:12/:16` `on_information_gathering_start`/`on_dialogue_turn_end`（采集逐轮）、`:24` `on_information_organization_start`、`:28/:32` `on_direct_outline_generation_end`/`on_outline_refinement_end`（大纲两路）、成文/润色各一对——空实现默认，子类按需覆盖，demo_light 的 Streamlit handler 即子类。

## 外部连接
上游装配：examples 各脚本先造 LMConfigs（如 `run_storm_wiki_gpt.py:89` `STORMWikiRunnerArguments`）再实例化 Runner；引擎把五个 LM 下发给各模块（persona_generator/knowledge_curation/outline_generation/article_generation/article_polish），把 rm 下发给对话模拟与检索环节。产物侧对接 `storm_dataclass.py` 的 StormInformationTable 与 StormArticle。

## 数据流
一次完整 run：topic → ①persona 生成（Wikipedia TOC+相关话题）→ ②逐 persona 多轮对话（每轮提问→QuestionToQuery 转检索式→rm 检索→AnswerQuestion 用 snippet 作答）→ 全部对话存入 StormInformationTable（带 citation index）→ ③大纲（可选基于对话改进）→ ④逐节成文（ConvToSection 挑相关对话作上下文，输出带 [n] 引用）→ ⑤导语+整页润色 → Article 落盘。callback 在每阶段边界把中间态推给监听者。

## 设计决策
①**槽位化 LM 配置**是该库最大胆的工程选择——不同阶段复杂度差异大，论文默认配置就是混搭（NAACL'24 原始 setup 见 `engine.py:40` 起的 init_openai_model 注释"Legacy"）；②**Engine 基类+回调**让管线对 UI/日志/断点续跑零侵入；③五阶段**串行不可重排**，但每阶段产物（对话表/大纲树）都是可序列化 dataclass，方便离线复盘与 ablation（NaiveOutlineGen 对照组就是证明）。代价：阶段间无重试机制，单阶段 API 失败会整体中断。

## 新人提示
读代码从 `post_run` 的调用顺序入手对照本文数据流；调参先看 `STORMWikiRunnerArguments` 字段注释；想挂自己的观测就继承 callback.py 的 handler 传给 Runner。注意 `max_conv_turn` 是**每个 persona** 的轮数上限，总调用量=persona 数×轮数×每轮检索数，成本估算别只看一个参数。写自己的 Runner 变体时遵守一条纪律：新阶段务必配一对 start/end 钩子，否则 UI 与日志全部失明——这是引擎层唯一的"社会契约"。
