# 06 · 知识库树：dataclass.py 的 KnowledgeNode 与 information_insertion 的生长闭环

## 角色定位
KnowledgeBase 树（mindmap）是 Co-STORM 区别于普通聊天记录堆的实体：讨论产生的信息被持续组织进一棵主题树，终局成文从树而非流水账取材。`dataclass.py` 定义树与回合的数据结构，`collaborative_storm/modules/information_insertion_module.py` 实现新信息如何"长"进树里。两者合起来是论文 knowledge pyramid 机制的代码化。

## 内部结构
dataclass.py 两大件：
- `dataclass.py:11` `ConversationTurn`：圆桌回合（角色/utterance/引用，to_dict/from_dict 序列化）；
- `dataclass.py:86` `KnowledgeNode`：树节点，一个类同时携带——内容片段集（content）、引用（references）、嵌入向量（embed）、路径与父子操作。关键方法：`:139` `add_child(duplicate_handling)` 三策略处理同名子节点、`:157/:166` get_parent/get_children、`:190` `get_path_from_root`、`:206` `insert_information(information_index)`、`:211/:228` 全后代/全祖先遍历。

information_insertion_module.py：`:53` `InsertInformationModule(dspy.Module)`，核心是 `_get_navigation_choice`——把"信息意图"（question+query 拼装）与"当前节点结构"（子节点名+已走路径）交给 `dspy.ChainOfThought(InsertInformation)`，解析出三选一动作：insert（就地插入）/ step:子节点名（下钻）/ create:新名（建新枝）；随后 `layer_by_layer_navigation_placement` 从根逐层导航到落点。`:70` 起的候选选择 Signature（InsertInformationCandidateChoice）处理多候选歧义。

## 外部连接
Encoder（encoder.py）为节点内容算嵌入，供候选打分与去重；KnowledgeBase 构造参数里的 node_expansion_trigger_count（engine.py RunnerArgument）决定节点何时触发重组扩展；callback 的 on_mindmap_insert_start/end、on_mindmap_reorg_start/end（`modules/callback.py:36-47`）把每次树变更广播给 UI。下游：warmstart 模块（`warmstart_hierarchical_chat.py:126` WarmStartConversation）预填这棵树；article_generation 遍历树逐节成文。

## 数据流
一段新检索信息（Information）到来 → 构造 intent（问题+查询式）→ 从根节点起每层问 LM"insert/step/create" → step 则下钻、create 则 add_child 新枝 → 到达落点后 insert_information 挂上内容与引用 → 引用编号回写 ConversationTurn → 若 policy 置位则触发全树 reorg（重组松散节点）。成文阶段按树路径组织章节，引用天然成体系。

## 设计决策
①**树形而非扁平库**：讨论主题天然分层，树让"检索→放置"变成 LLM 可执行的局部决策（每层只看当前子节点名），避免全局重排；②**导航式插入**（逐层下钻）把一次困难的"全局归类"分解为多次简单的"三选一"，这是 LLM 擅长的粒度；③**duplicate_handling 显式三策略**——skip/merge 等，承认重名子节点是常态而非异常；④已知笔误：KnowledgeBaseSummary 类名三重 m（Summmary，两文件重复定义），说明该区域缺测试覆盖。

## 新人提示
调试树结构用 demo_light 的 mindmap 视图（CreateNewArticle 六态状态机里 prepare_to_show_research 态）最直观。读 _get_navigation_choice 时注意它的输出解析靠字符串前缀匹配（"insert"/"step:"/"create:"），LM 输出格式漂移会抛 Undefined predicted action 异常——这是线上最常见的崩溃点。改 KnowledgeNode 字段务必同步 from_dict/to_dict 与 fingerprints。
