# 04 · alphafold/data/templates.py：模板特征工厂

## 角色定位

1140 行的模板利用全链路：把 hhsearch 在 pdb70 里的命中转成网络可吃的结构特征（atom37 坐标/mask/角度等）。模板是 AlphaFold2 精度的重要支柱——同源结构存在时给网络直接的结构先验，不存在时优雅降级为全空特征。

## 内部结构

两大区。异常体系（`templates.py:35-84`）：两族分层——`Error` 系（NoChainsError/SequenceNotInTemplateError/NoAtomDataInTemplateError/TemplateAtomMaskAllZerosError/QueryToTemplateAlignError/CaDistanceError/MultipleChainsError，解析期问题）与 `PrefilterError` 系（DateError/AlignRatioError/DuplicateError/LengthError，预过滤淘汰），加 `_get_pdb_id_and_chain`（`templates.py:98`）。预过滤区：`_is_after_cutoff`（`templates.py:108`，release date 门槛）、`_parse_obsolete`（`templates.py:133`，PDB obsolete 映射）、`_parse_release_dates`（`templates.py:156`）、`_assess_hhsearch_hit`（`templates.py:175`，四关串联）。解析与对齐区：`_find_template_in_pdb`（`templates.py:244`，mmCIF 定位+链选择）、`_realign_pdb_template_to_query`（`templates.py:316`，调 kalign 把模板对到 query 序列）、`_check_residue_distances`（`templates.py:453`）、`_get_atom_positions`（`templates.py:477`，提取 atom37 真值）。组装区：`_extract_template_features`（`templates.py:544`）、`_process_single_hit`（`templates.py:763`）+`SingleHitResult`（`templates.py:750`）、抽象基类 `TemplateHitFeaturizer`（`templates.py:914`）与两个实现 `HhsearchHitFeaturer`（`templates.py:985`）/`HmmsearchHitFeaturer`（`templates.py:1053`）。`TEMPLATE_FEATURES`（`templates.py:88`）定义输出 schema。

## 外部连接

上游吃 hhsearch/hmmsearch 命中（`data/tools/hhsearch.py`）与 PDB mmCIF 快照（`mmcif_parsing.py` 解析）；kalign 对齐走 `data/tools/kalign.py`；输出特征字典进 `pipeline.py:123` DataPipeline 组装，最终被 `modules.py:2258` TemplateEmbedding 消费。多聚体线的模板 featurizer 在 `pipeline_multimer` 组装链里复用同套异常体系。

## 数据流

`get_templates(query_sequence, hits)` → 逐 hit：`_assess_hhsearch_hit` 预过滤（日期晚于训练截止、对齐比过低、重复、长度失衡即弃）→ 并行（线程池）`_process_single_hit`：找 PDB 条目→解析 mmCIF→确认 query 序列在模板中→kalign 对齐→提取 atom37 坐标/aatype/mask/all-atom 真值→`_check_residue_distances` 验 CA 距离一致性 → 成功结果堆叠成 `[num_templates, num_res, ...]` 张量，失败 hit 以异常丢弃；全空时返回零模板特征。

## 设计决策

- **预过滤前置**是性能关键：mmCIF 解析昂贵，四关先把明显无用的命中挡在门外——`_assess_hhsearch_hit` 里日期过滤还专门处理 obsolete 映射防止死链。
- **异常即控制流**：单个模板失败不炸管线，异常类型区分"这个 hit 不行"与"这批数据有问题"，粒度到单 hit。
- **v2.3.0 新增自定义模板 JSON 入口**（见 `docs/technical_note_v2.3.0.md`）：用户可绕过 pdb70 直接指定模板，走同套特征化路径。
- **kalign 而非内置比对**：模板-query 对齐质量决定特征正确性，专业工具比手写对齐算法可靠。

## 新人提示

调模板行为先看 `_assess_hhsearch_hit` 的四个阈值（config 的 template 预设可覆盖）；命中数为零不一定是 bug——日期门槛默认很严（防止测试泄漏）。`_process_single_hit` 的线程池并行是 IO 密集型设计，调大模板数时注意 mmCIF 缓存内存。多链模板会触发 MultipleChainsError，v2.3 的 JSON 自定义模板是绕行通道。读 PDB 条目相关 bug 时先看 `_parse_obsolete`——ID 改名是最常见的"找不到结构"根因。
