# 讲透 storm（stanford-oval/storm）

STORM/Co-STORM：斯坦福 Oval 组的长文写作 agent 系统——多视角提问→检索→大纲→成文（NAACL'24）与人机圆桌协同+树状知识库（ACL'24 outstanding paper）。

## 全链状态

| 步骤 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`（236n/590e/16 层/16 步 tour，validator 0 issues，fingerprints 64 文件@fb951af7） |
| ONBOARDING | ✅ | `ONBOARDING.md`（4998 字符不计空格，8 节，29 锚） |
| explain | ✅ | `explain/` 6 篇（2054-2474 字符/篇，六节结构，合计 78 锚） |

## explain 索引

1. [01-lm-layer.md](explain/01-lm-layer.md) — LM 模型层：全厂商拉平成 dspy 口径（12 包装类三族+SQLite 缓存）
2. [02-retrieval-layer.md](explain/02-retrieval-layer.md) — 检索层：11 个 dspy.Retrieve 子类+Encoder+Wikipedia 黑名单过滤器
3. [03-storm-engine.md](explain/03-storm-engine.md) — STORM Wiki 引擎：五阶段编排与 callback 八钩子解耦
4. [04-knowledge-curation.md](explain/04-knowledge-curation.md) — 论文心脏：persona 生成+多视角提问-检索对话循环
5. [05-costorm-engine.md](explain/05-costorm-engine.md) — Co-STORM 引擎：TurnPolicySpec 回合策略+圆桌三类 Agent
6. [06-knowledge-tree.md](explain/06-knowledge-tree.md) — 知识库树：KnowledgeNode 结构+逐层导航插入（insert/step/create）

## 关键甄别（源码实证）

- `KnowledgeBaseSummmary` 三重 m 拼写：`knowledge_base_summary.py:6` 与 `grounded_question_generation.py:23` 两文件重复定义同一拼错 Signature，各自实例化
- `CoStormRunner.from_dict`（`collaborative_storm/engine.py:555-556`）FIXME：不还原 lm_config，会话恢复静默丢模型配置
- `storm_wiki/modules/retriever.py` 名不副实：全文 233 行主体是 Wikipedia 不可靠来源黑名单字典（GENERALLY_UNRELIABLE/DEPRECATED/BLACKLISTED 并集判定），不做检索
- dspy.Signature/Module 双轨贯穿两条管线（全库 91 处），`requirements.txt:1` 锁 dspy_ai==2.4.9
- 两条管线各有一个 `article_generation.py`（STORM 从对话表、Co-STORM 从知识库树成文），同名异构

## 字数与锚口径

- 字数=不计空格总字符（ONBOARDING 4998；explain 2054-2474/篇）
- 锚格式 `文件:行号`，终验 107 锚 0 真坏；engine.py/callback.py/article_generation.py 三组双管线同名歧义锚均按篇主题归位并逐行核实
