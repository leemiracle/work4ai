# 04 · 论文心脏：persona_generator + knowledge_curation 的多视角知识采集

## 角色定位
这两个文件是 STORM 论文的立身之本（"perspective-guided question asking"）。`storm_wiki/modules/persona_generator.py` 负责生出多元视角；`knowledge_curation.py` 让 Wikipedia 撰写人逐一与每个视角的专家对话——把"一次扁平搜索"撑成"多视角立体知识网"。长文质量的上限在这里决定，后面的大纲成文只是消费。

## 内部结构
persona_generator.py：`persona_generator.py:114` `StormPersonaGenerator` 编排四步——抓 Wikipedia 同名页目录（get_wiki_page_title_and_toc）→ `FindRelatedTopic` 从 TOC 找相关话题 → 逐话题用 `persona_generator.py:56` `GenPersona`（dspy.Signature）生成 persona 描述 → 汇总去重。表 persona 与话题 persona 双轨供给。

knowledge_curation.py 的骨架：
- `knowledge_curation.py:25` `ConvSimulator(dspy.Module)`：总调度，构造参数（`:253` 起）收 retriever/persona_generator/两个 LM 槽/max_search_queries_per_turn/search_top_k/max_conv_turn/max_thread_num，对每个 persona 跑一场对话；
- 提问侧三 Signature：`knowledge_curation.py:128` `AskQuestion`（裸撰写人视角，docstring 规定"一次只问一个、不重复、无问可问时说 Thank you so much for your help! 终止"）、`:139` `AskQuestionWithPersona`（带 persona 聚焦，多一个 persona 输入字段）、`:154` `QuestionToQuery`（问题→"- query n" 格式搜索式列表）；
- 回答侧：`AnswerQuestion` Signature（docstring 原文要求"every sentence is supported by the gathered information"，答不上须明说"I cannot answer this question based on the available information"）；
- `knowledge_curation.py:84` `WikiWriter(dspy.Module)`：把检索到的 snippet 融合成专家回答；
- `knowledge_curation.py:286` `_run_conversation`：单场对话主循环。

产物结构在 storm_dataclass.py：`storm_dataclass.py:14` `DialogueTurn`（回合=问题+搜索式+答案+引用）、`:48` `StormInformationTable`（`:58` 起以 conversations 元组列表为原料建表，负责 snippet 聚合与 URL 去重）。

## 外部连接
上游：engine 把 conv_simulator_lm/question_asker_lm 与 rm 注入模块；wikipedia 库供 TOC 抓取；检索结果经 `retriever.py:225` 黑名单过滤后进入对话。下游：对话轮次（DialogueTurn）+ StormInformationTable 是大纲与成文阶段的直接输入——`article_generation.py:136` ConvToSection 挑选相关对话转写正文时，引用编号就来自这一阶段埋下的 citation index。

## 数据流
单场对话循环：AskQuestion(WithPersona) 基于 topic+历史生成下一问 → 若模型输出"Thank you so much for your help!"则终止 → QuestionToQuery 把问题转 2-N 条搜索式 → rm 并发检索 → AnswerQuestion/WikiWriter 用 snippet 合成带引用回答 → 问答对追加进 DialogueTurn。多 persona 各自独立成场，信息在 InformationTable 层面汇流去重。

## 设计决策
①**视角先行的本质是提问多样性工程**——单一"撰写人"问出的问题分布窄，persona 把提问分布拉开，论文消融显示这是相对 RAG 基线的最大增益来源；②**终止条件交给模型自己说**（礼貌结束语），避免生硬轮数截断，但要配 max_conv_turn 硬闸防失控；③**AskQuestionWithPersona 与 AskQuestion 并存**而非参数化单类，是 dspy Signature 的风格——prompt 即类，微调措辞=新类；④专家回答强制接地（"every sentence supported by gathered information"），答不上明说——幻觉在采集端就被压制。

## 新人提示
Signature 的 docstring 就是 prompt 本体，改一个词行为就变，别当注释读。想观察"视角多了到底问了什么"，跑 demo_light 看中间产物最直观。调 max_search_queries_per_turn（`engine.py:146`）比调轮数对成本更敏感。`NaiveOutlineGen` 对照组（outline_generation.py:140）可用来量化"多视角对话"的净增益——做 ablation 复现时从这里下手。多场 persona 对话由 `max_thread_num` 并发驱动（Retriever 拿到的是同一线程池），复现论文数字时注意并发下 LM 输出的非确定性。
