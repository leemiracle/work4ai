# 特征管线：从 FASTA 到模型可吃的 FeatureDict

## ① 角色定位

alphafold/data/ 是"数据库搜索 + 特征工程"层，把一条氨基酸序列变成网络消费的 NumPy 字典。单聚体入口是 alphafold/data/pipeline.py 的 DataPipeline（alphafold/data/pipeline.py:123），多聚体是 pipeline_multimer.py 同名类（alphafold/data/pipeline_multimer.py:184）——组合而非继承。这层跑外部二进制、耗时小时级，产出可 pickle 复用。FeatureDict 就是 `MutableMapping[str, np.ndarray]`（alphafold/data/pipeline.py:33）。

## ② 内部结构

单聚体 process（alphafold/data/pipeline.py:174）五步：parse_fasta 校验只许一条序列；跑 uniref90 与 mgnify 搜索（支持磁盘缓存，alphafold/data/pipeline.py:94）；拿去重后的 uniref90 MSA 喂 hhsearch 搜模板（alphafold/data/pipeline.py:206-216）——用 MSA 搜模板能提高远缘命中；按 small_bfd/full_dbs 两形态跑 BFD（alphafold/data/pipeline.py:236-255）；合并：make_sequence_features 造 aatype/residue_index/seq_length（alphafold/data/pipeline.py:37），make_msa_features 把三个 MSA 去重拼接成 int 矩阵（alphafold/data/pipeline.py:57），模板特征经 get_templates 注入（alphafold/data/pipeline.py:257）后展开返回（alphafold/data/pipeline.py:280）。

parsers.py 是格式层：Msa 数据类三元组（alphafold/data/parsers.py:30），parse_stockholm/parse_a3m 解析两种 MSA 格式（alphafold/data/parsers.py:104、alphafold/data/parsers.py:166），parse_hhr 把 hhsearch 输出解析成 TemplateHit（alphafold/data/parsers.py:518）。

templates.py 是模板漏斗：_assess_hhsearch_hit 预过滤按日期/比对率/重复子序列/长度四类 PrefilterError 淘汰（alphafold/data/templates.py:175、alphafold/data/templates.py:220）；幸存者进 _find_template_in_pdb 三级匹配——chain ID 加序列精确、仅序列精确、X 通配模糊正则（alphafold/data/templates.py:244）；PDB70 与 mmCIF 不一致时 kalign 重对齐且要求至少 90% 相似（alphafold/data/templates.py:316）；_extract_template_features 把坐标重排进查询坐标系，可用原子少于 5 个整条拒绝（alphafold/data/templates.py:662-672）。HhsearchHitFeaturizer 按 sum_probs 降序取满 max_hits（alphafold/data/templates.py:985）；HmmsearchHitFeaturizer 零命中时造全零默认模板保形状（alphafold/data/templates.py:1121-1137）。

多聚体 process（alphafold/data/pipeline_multimer.py:269）逐链调单聚体管线（同序列 deepcopy 复用），非 homomer 时每链再搜未聚类 uniprot 做 `_all_seq` 配对特征（alphafold/data/pipeline_multimer.py:241-245）；convert_monomer_features 把 aatype 压回 int 索引（alphafold/data/pipeline_multimer.py:79）；add_assembly_features 打链标识三键（alphafold/data/pipeline_multimer.py:130）；pair_and_merge 合并后 pad_msa 垫到 512 行防 extra_msa 为空（alphafold/data/pipeline_multimer.py:318）。配对核心 msa_pairing.py：pair_sequences 对齐各链同物种行（alphafold/data/msa_pairing.py:256）后 block_diag 块对角拼接（alphafold/data/msa_pairing.py:349），merge_chain_features 再纵向接上未配对行（alphafold/data/msa_pairing.py:513）。

## ③ 外部连接

上层消费者是 run_alphafold.py:369 的 data_pipeline.process，下游是 RunModel.process_features；tools/ 子包包装六个外部二进制，mmcif_parsing 加 Biopython 解析模板。特征注册表在 alphafold/model/tf/protein_features.py:41 的 FEATURES 字典——键的权威 shape 契约：aatype [NUM_RES,21]、msa [NUM_SEQ,NUM_RES]、template_aatype [NUM_TEMPLATES,NUM_RES,22]、template_all_atom_positions [NUM_TEMPLATES,NUM_RES,37,3]（alphafold/model/tf/protein_features.py:43-68）。

## ④ 数据流

输入 FASTA（单聚体一条链，多聚体多条）。输出关键键：序列侧 aatype/residue_index/seq_length；MSA 侧 msa（HHblits 字母表 int 矩阵）、deletion_matrix_int、msa_species_identifiers；模板侧 template_aatype、template_all_atom_positions、template_all_atom_masks（多聚体侧改名单数，alphafold/data/pipeline_multimer.py:102-103）。多聚体额外有链标识三键与 `*_all_seq` 配对 MSA。规模感：uniref90 上限 10000 行、mgnify 501 行（alphafold/data/pipeline.py:139-140）。

## ⑤ 设计决策

三个批判点。其一，模板兜底哲学：宁可给全零模板也不给错误模板，零命中造零张量保批维恒定（alphafold/data/templates.py:1121-1137），网络靠 template_mask 学会忽略。其二，配对只用未聚类 uniprot：聚类会破坏"同物种同一蛋白质"信号；物种 ID 靠正则从描述行抽，抽不到就静默不配对。其三，模板-查询对齐固化在特征层（alphafold/data/templates.py:656-660），template 恒与 query 等长——对齐误差提前固化，插入缺失只能靠全零行表达。

## ⑥ 新人提示

上手顺序：pipeline.py 全文（280 行最短完整链路）→ parsers.py 数据类 → templates.py 的 _process_single_hit（alphafold/data/templates.py:763）单模板漏斗 → 最后啃 msa_pairing.py。易混点：deletion_matrix 记录该位置左侧删除数而非 gap 指示；features.pkl 存原始特征，process_features 产物不落盘。调试看 num_alignments[0] 与 template_sum_probs。
