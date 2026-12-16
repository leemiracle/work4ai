# 05 · alphafold/data/msa_pairing.py：多聚体 MSA 配对引擎

## 角色定位

多聚体能力的算法核心（567 行）：不同链的同源序列怎么拼进同一张 MSA。直觉：同一个物种里各条链的同源序列来自同一个祖先基因组，把它们配成 MSA 的同一行，网络就能从"哪些残基跨链共同进化"读出界面信息——这是 AlphaFold-Multimer 精度的数据面根基。

## 内部结构

统计与入口：`MSAStatistics`（`msa_pairing.py:71`）、`create_paired_features`（`msa_pairing.py:153`）总入口。配对核心：`_match_rows_by_sequence_similarity`（`msa_pairing.py:220`）、`pair_sequences`（`msa_pairing.py:256`，贪心最优分配式配对）、`reorder_paired_rows`（`msa_pairing.py:322`）。合并体系：`block_diag`（`msa_pairing.py:349`，未配对序列的块对角拼接——链 A 的独有序列只在自己的列块里有值）、`_correct_post_merged_feats`（`msa_pairing.py:358`）、`_pad_templates`（`msa_pairing.py:411`）、`_merge_features_from_multiple_chains`（`msa_pairing.py:434`）、`_concatenate_paired_and_unpaired_features`（`msa_pairing.py:498`）、`merge_chain_features`（`msa_pairing.py:513`）。特殊处理：`_merge_homomers_dense_msa`（`msa_pairing.py:469`，同源多聚体把链 A 的 MSA 复制对齐到链 B 列块，稠密化信号）、`deduplicate_unpaired_sequences`（`msa_pairing.py:546`）。

## 外部连接

上游 `pipeline_multimer.py:184` DataPipeline 逐链产出 MSA 后，经 `feature_processing.py:74` `pair_and_merge` 调入本模块；物种/分类信息来自 `msa_identifiers.py`（解析 UniProt 物源）；输出合并特征字典进 TF 输入管线（`model/tf/`），被 `modules_multimer.py` 的链感知注意力消费（配对行的 MSA mask 决定哪些行参与跨链注意力）。

## 数据流

每链各有一份 MSA → `pair_sequences` 对每对链按行相似度匹配（`_match_rows_by_sequence_similarity` 打分，同一物种优先），挑出配对行 → 配对行堆成稠密块（各链列拼接）→ 未配对行 `block_diag` 块对角排布（互不干扰）→ 同源多聚体额外稠密化 → `deduplicate_unpaired_sequences` 去重 → 输出统一大 MSA（行数=配对行+各链独有行，列数=各链长度和）。

## 设计决策

- **行=进化事件**是设计哲学：配对行编码共同进化（界面信号），独有行块对角隔离（单链内部信号），两种信息不混淆。
- **贪心而非全局最优匹配**：链对序列匹配用相似度排序贪心，多链全局分配是 NP-hard，工程上贪心够用。
- **同源多聚体特殊稠密化**（`msa_pairing.py:469`）：同型二聚体两条链序列相同时，复制 MSA 对齐到对方列块等效于把单链信号翻倍并显式给出"两份拷贝共进化"先验。
- **`_correct_post_merged_feats`**（`msa_pairing.py:358`）：合并后 mask/索引修正独立成函数，因为列拼接会破坏原链内相对索引。

## 新人提示

理解本文件先记住输出 shape：MSA 矩阵列数=各链残基总和，"行"的含义在配对区与独有区不同。调界面对比实验时，把配对行数打出来（`MSAStatistics`）是第一诊断步——配对稀少往往因为物种注释缺失（查 `msa_identifiers` 的解析覆盖）。异源多聚体和同源多聚体走不同合并分支，读代码先分叉。`block_diag` 的 pad_value=0 与 mask 联动，改 mask 逻辑时必须同步检查这里。


## 与单聚体特征的关系

配对合并只发生在多聚体管线：单聚体的 MSA 直接用原始行序，多聚体则重建行语义。合并后的特征字典里 `num_alignments`/MSA mask 等字段都按新行数重算（`_correct_post_merged_feats`，`msa_pairing.py:358`）。模板特征也参与合并：各链模板数不同时 `_pad_templates`（`msa_pairing.py:411`）补零对齐。下游 `model/tf/data_transforms.py` 的 MSA 采样算子对配对行与独有行一视同仁地随机采样——保护配对结构的责任全在数据面，网络侧不感知行类型（这也是为什么配对质量直接决定界面精度）。

## 常见排查

界面预测差时按序查：配对行数（`MSAStatistics`，`msa_pairing.py:71`）→ 物种注释覆盖（`msa_identifiers.py` 的 UniProt 物源解析）→ 是否走了同源稠密化分支。链数多时贪心配对质量下降，v2.3 未提供全局最优选项——社区 fork 里的 Hungarian 匹配是已知改进方向。
