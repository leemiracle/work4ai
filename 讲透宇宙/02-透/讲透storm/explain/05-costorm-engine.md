# 05 · Co-STORM 引擎：engine.py 主循环与 co_storm_agents 圆桌角色

## 角色定位
`collaborative_storm/engine.py` 与 `modules/co_storm_agents.py` 构成人机协同管线的中枢：CoStormRunner 是圆桌主持人+主循环，co_storm_agents 定义圆桌上"谁在说话"。与 storm_wiki 的无人值守不同，这里每回合要动态决定下一句由谁说、说完知识库怎么动——引擎复杂度因此上一个台阶。

## 内部结构
engine.py 四大件：
- `engine.py:24` `CollaborativeStormLMConfigs(LMConfigs)`：各环节独立槽位（专家话语/动作规划/主持人提问/知识库操作/成文等）；
- `engine.py:190` `RunnerArgument`：圆桌参数（专家数、回合策略窗口、知识库扩展触发阈值 node_expansion_trigger_count 等）；
- `engine.py:294` `TurnPolicySpec`：回合策略四元组——should_reorganize_knowledge_base / should_update_experts_list / should_polish_utterance / agent，决定本回合副作用与发言者；
- `engine.py:505` `CoStormRunner`：装配 KnowledgeBase、DiscourseManager（`engine.py:319`，策略执行核心）、conversation_history，暴露 run_query 给人类逐轮输入；`engine.py:555` `from_dict` 反序列化（带已知 FIXME）。

co_storm_agents.py 三类角色：`co_storm_agents.py:24` `CoStormExpert(Agent)`——两阶段（行动规划→话语生成，经 `:62` _get_costorm_expert_utterance_generator 接 utterance 模块）；`co_storm_agents.py:110` `SimulatedUser(Agent)`——按指定意图模拟真人（自动实验用）；`co_storm_agents.py:159` `Moderator(Agent)`——主持人。

## 外部连接
上游：LMConfigs/RM/Encoder 注入；DiscourseManager 调用 expert_generation（补专家）、grounded_question_generation/answering（主持人问答）、costorm_expert_utterance_generator（专家话语）、information_insertion（知识库生长）。下游：KnowledgeBase（dataclass.py）树与 callback 十三钩子（`modules/callback.py:5`，含 on_mindmap_insert/reorg 两个知识库专属钩子）。人类通过 `run_query` 进入循环。

## 数据流
一回合：TurnPolicy 选 agent → CoStormExpert 先行动规划（检索/询问/回应三选）→ 按计划调 rm 检索 → 话语生成（可 polish）→ utterance 附引用入 conversation_history → 按 policy 触发信息插入/知识库重组/专家名单更新 → 下一回合。人类输入与模拟用户走同一 ConversationTurn 结构。终局由 article_generation 模块从知识库树成文。

## 设计决策
①**策略与执行分离**（TurnPolicySpec 描述"要什么"，DiscourseManager 管"怎么做"）让回合逻辑可插拔可测试；②**专家两阶段生成**（先规划后说话）显著降低跑题率，与 STORM 侧"提问→检索→回答"三段式一脉相承；③**SimulatedUser 是为论文实验设计的假人**，让"human-in-the-loop"可以自动化评测。已知债：`engine.py:556` FIXME——from_dict 不还原 lm_config，恢复会话模型配置静默回默认；KnowledgeBaseSummmary 三重 m 拼写（`knowledge_base_summary.py:6`、`grounded_question_generation.py:23` 两处重复定义）是改名地雷。

## 新人提示
读主循环先抓 TurnPolicySpec 的四个开关，它们解释了圆桌"为什么有时在改知识库有时在换专家"。人类角色最小 demo 看 `examples/costorm_examples/run_costorm_gpt.py`。会话恢复功能别直接信——先修 from_dict 的 lm_config 丢失或恢复后重配槽位。改专家行为从 utterance_generator 的 Signature 入手，Agent 类本身很薄。
