# 01 · dynamicemb：动态嵌入 KV 表

## 角色定位

全仓最大子库（图谱 L02+L03，159 文件），解决生成式推荐里**百亿 key 级稀疏特征的存取**：GPU 哈希表 + 多级存储（HBM/主机/UVM）+ LFU 加权淘汰 + 准入控制 + 训练→服务增量同步，并作为 TorchRec `EmbeddingCollection` 的即插替代对外分片（README.md:15）。

## 内部结构

三层金字塔。**Python 面子层**：表容器 `dynamicemb/batched_dynamicemb_tables.py:553`（`BatchedDynamicEmbeddingTablesV2`，45 方法，2388 行——checkpoint 编解码、分层字节统计、`:527` `_ReplayJob` 重放）；配置权威 `dynamicemb_config.py`（1141 行，驱逐/评分策略归一校验+dtype 三向转换）。**存储状态机层**：`dynamicemb/key_value_table.py`（**4155 行全仓最大 Python 文件**）`DynamicEmbCache`（`:2330`）/`DynamicEmbStorage`（`:2462`）/`HybridStorage`（`:3092`）三级类族。**评分与策略层**：`scored_hashtable.py:86`（`ScoredHashTable`）/`:291`（`LinearBucketTable`）实现 **LruLfu 复合评分——每 key 双物理分字（时间戳+频次）**，`:541` 明注分字数=2；准入 `embedding_admission.py:180`（频率准入）/`:307`（概率准入）；自定义评分 JIT（`jit/score_jit.py` 210 行）。

**CUDA 里子层**：`src/dynamic_emb_op.cu`（1028 行 torch 算子桥）、`src/index_calculation.cu`（252 行哈希桶定位）、`src/lookup_kernel.cuh`（1102 行查表主内核：去重/缓存/预取路径）、`src/table_operation/insert_and_evict.cu`（475 行满桶受害者逐出与收集）、`src/table_operation/kernels.cuh`（1165 行内核模板总集）。

## 外部连接

向上：HSTU 推理线嵌入三后端之一（`examples/hstu/configs/inference_config.py` 的 EmbeddingBackend.TorchRec/DynamicEmb/NVEmb）；横向：TorchRec 分片协议——`shard/embedding.py:84`（`ShardedDynamicEmbeddingCollection` 扩展 TorchRec 上下文携带 LFU 频率计数器）与 planner（`planner/planners.py:558` 1083 行规划器；`planner/plan.py:329` `per_rank_storage`/`:476` `topology_minus`——DynamicEmb 先结算自身容量再让 TorchRec 规划余量）；下游：增量同步服务副本（`incremental_dump.py:455` `replay_increment`，README.md:25 钉版）。

## 数据流

训练步内：稀疏 key 批 → `key_ownership.py:132`（`owning_shard`，murmur3_fmix64 `:61` 现算归属 rank，非记录元数据）→ all2all 到持有者 → CUDA 哈希查（lookup_kernel 去重+缓存命中）→ miss 的 key 经准入策略（频次/概率）决定进表，表满则按 LruLfu 分（时间戳+频次双字）选受害者逐出 → 优化器原地更新（`optimizer.py:40-54` 只补 FBGEMM `EmbOptimType` 没有的成员，字符串值兼容 `==` 比较）。服务同步周期：`incremental_dump.py:324` 产 `DeltaDumpResult`（`:29` 结构化：keys/values/evicted/slot/元数据）→ 服务端 `:455` 增量重放，免全量 checkpoint。

## 设计决策

1. **键归属用规则（哈希现算）而非元数据记录**——零同步成本，代价是扩缩容需重分布（`key_ownership.py` 三函数即全部逻辑）。
2. **评分=存储内嵌字**：时间戳+频次作为 key 的物理伴随字（scored_hashtable.py:541），驱逐决策 O(1) 无需额外索引；`:1395` 保多字布局的转储兼容。
3. **策略可编程**：驱逐评分开放 JIT（score_jit.py）实现 time-decayed LFU（README.md:32），准入开放频率/概率双策略。
4. **增量而非快照**：replay_increment 管道面向"服务副本不重载"设计（README.md:25），对齐推荐系统分钟级热更需求。

## 新人提示

从 `corelib/dynamicemb/example/example.py`（1142 行 MovieLens 全流程）跑起；读源码顺序 key_value_table 三类 → scored_hashtable 评分 → CUDA 侧 insert_and_evict；验收对照 `test/test_batched_dynamic_embedding_tables_v2.py`（3646 行，内含 `PyDictStorage` 纯 Python 参照实现——正确性基准在测试里不在库里）。多卡语义先看 planner 的容量账本（plan.py）再看 shard。
