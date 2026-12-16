# AlphaFold（google-deepmind/alphafold）onboarding

> 图谱基线：542 节点 / 1217 边 / 13 层 / 16 步 tour，fingerprints 117 文件 @c77e5d2a（v2.3.2）。
> 本文档所有 `文件:行号` 锚均经源码核实（2026-11-18）。

## 1. 一句话定位

DeepMind AlphaFold2 的官方开源推理实现（JAX/Haiku）：输入一条或一组氨基酸序列，经 MSA 搜索与模板匹配构造特征，跑 EvoFormer+结构模块得到全原子 3D 坐标与置信度指标，最后可选 Amber 物理松弛。仓内只含推理与数据处理，**不含训练代码**（训练版在 DeepMind 内部，独立开源的是 ColabFold 等社区项目）。

## 2. 快速上手：环境与数据

三条路径按重量递减：

- **本地 Docker**：`docker/run_docker.py` 一条命令拉起容器跑完整管线；Dockerfile 十阶段（apt 基座→源码编译 hh-suite→miniconda/CUDA→OpenMM→requirements→拉取 stereo_chemical_props 立体化学参数→copy-repo），因为 HHsearch 系工具不在 pip 生态里，必须源码编译。
- **Colab 轻量版**：`notebooks/AlphaFold.ipynb` + `alphafold/notebooks/notebook_utils.py`，用预计算 MSA 绕过巨型数据库下载。
- **数据准备**：`scripts/download_all_data.sh` 总装 11 个下载器——模型参数（`download_alphafold_params.sh`）、MSA 库（UniRef90/UniRef30/BFD/small_bfd/MGNify）、模板库（PDB mmCIF + pdb70 HMM）、配对库（UniProt，多聚体用）。全量约 2.2TB，`small_bfd` 档可降到 ~500GB 级。

版本语义看 `docs/technical_note_v2.3.0.md`：v2.3.0 起多聚体支持自定义模板 JSON 输入等行为变更，是该仓最权威的变更日志。

## 3. 总体架构：13 层

图谱把 117 个源文件分为 13 层，三大区：

**入口与外围（L01-L04）**：工程配置文档 → 包门面与 notebooks → `run_alphafold.py` 端到端入口 + Docker 部署 + server JSON API 契约 → 数据资产下载脚本。

**数据面（L05-L07）**：`common/` 化学字典与蛋白质 IO（全仓底座）→ `data/` 特征管线主链（pipeline/templates/配对/解析）→ `data/tools/` 外部比对二进制封装（jackhmmer/hhblits/hhsearch/kalign，仓内唯一进程外 IO 层）。

**模型面与收尾（L08-L13）**：配置系统与 RunModel 骨架 → EvoFormer 与结构模块网络 → 全原子表示与四元数仿射 → `geometry/` 刚体子库 → `model/tf/` TF 输入管线 → `relax/` Amber 松弛。

一个关键分野：**单聚体/多聚体双轨实现**。`modules.py`+`folding.py`+`all_atom.py`+`r3.py` 是 CASP14 单聚体线；`modules_multimer.py`+`folding_multimer.py`+`all_atom_multimer.py`+`geometry/` 是 v2.2+ 多聚体重写线（几何基元从命名元组换成 struct-of-arrays）。读代码时先确认在哪条线上。

## 4. 端到端数据流

以 `run_alphafold.py:558` 的 `main()` 为总调度，`predict_structure()`（`run_alphafold.py:345`）跑每个模型：

1. **序列特征**：`pipeline.py:37` `make_sequence_features` 做 one-hot 与残基索引。
2. **MSA 搜索**：`pipeline.py:94` `run_msa_tool` 调 `data/tools/jackhmmer.py:31`（分块迭代打 UniRef90/BFD，MSA 主力）、hhblits（UniRef30）。
3. **模板搜索**：hhsearch 打 pdb70 得命中；`templates.py:175` `_assess_hhsearch_hit` 预过滤（日期/对齐比/重复/长度四关，对应 `templates.py:72-84` 的 DateError/AlignRatioError/DuplicateError/LengthError）→ `_find_template_in_pdb`（`templates.py:244`）逐个解析 mmCIF → `_realign_pdb_template_to_query`（`templates.py:316`）kalign 对齐 → `_get_atom_positions`（`templates.py:477`）提取 atom37 真值。
4. **多聚体分支**：`pipeline_multimer.py:130` `add_assembly_features` 加装配/链区分特征；`msa_pairing.py:256` `pair_sequences` 按序列相似度跨链配对 MSA（同物种各链序列拼成一行），`_merge_homomers_dense_msa`（`msa_pairing.py:469`）稠密化同源多聚体；`feature_processing.py:74` `pair_and_merge` 合并。
5. **TF 预处理**：`model/tf/data_transforms.py` 26 个算子（`:173` `sample_msa` 采样、`:149` `randomly_replace_msa_with_unknown` 等随机化），`input_pipeline.py` 按 config 编排 ensembled/nonensembled 两类。
6. **网络前向**：`model.py:72` `RunModel` 的 `init_params`/`process_features`/`predict` 三段式（`model.py:104/122/153`）。
7. **置信度与落盘**：`common/confidence.py:30` `compute_plddt`、`:127` `compute_predicted_aligned_error`、`:184` `predicted_tm_score`；`protein.py:232` `to_pdb`（B 因子槽存 pLDDT 是输出约定）、`:384` `to_mmcif`。
8. **可选 relax**：`run_alphafold.py:214` `models_to_relax` flag（`ModelsToRelax` 枚举在 `:51`）决定是否跑物理松弛。

## 5. 核心模块深读

**EvoFormer（`modules.py`）**：单文件 2340 行承载整个网络。`EmbeddingsAndEvoformer`（`:1904`）是主体：输入 MSA 表示+pair 表示，`EvoformerIteration`（`:1751`）由 MSA 行注意力带 pair 偏置（`:795`）+列注意力（`:858`）+`OuterProductMean`（`:1600`，MSA 信息压入 pair 轴）+`TriangleMultiplication`（`:1358`）与 `TriangleAttention`（`:963`）显式编码"三角形两边定第三边"的几何先验组成；`TemplateEmbedding`（`:2258`）旁路注入模板 pair 栈。五个输出头：Distogram（`:1519`）、PredictedLDDT（`:1079`）、PredictedAlignedError（`:1181`）、MaskedMsa（`:1027`）、ExperimentallyResolved（`:1284`）。48 层 block 的参数复用靠 `layer_stack.py:212` 的 `layer_stack`（jax.lax.scan 每层独立参数）。

**结构模块（`folding.py`）**：`InvariantPointAttention`（`:37`）在 SE(3) 不变点空间交换残基信息；`FoldIteration`（`:290`）迭代精修；`StructureModule`（`:465`）组装 backbone 刚体+侧链扭转角。损失族：`backbone_loss`（`:634`）、`sidechain_loss`（`:701`）、`structural_violation_loss`（`:746`）、`supervised_chi_loss`（`:907`），全部基于 FAPE（frame aligned point error）。多聚体版 `folding_multimer.py` 换用 geometry 库基元（`:65` QuatRigid、`:144` PointProjection、`:552` StructureModule）并处理 per-chain rigid 与界面损失。

**几何代数双轨**：单聚体线 `r3.py:73` `rigids_from_3_points`（N-CA-C 三点构 frame）+ `quat_affine.py:200` `QuatAffine`（四元数+平移）；多聚体线 `geometry/` 的 Vec3Array/Rot3Array/Rigid3Array（struct-of-arrays，`struct_of_array.py` 提供机制）。`all_atom.py` 在其上完成 atom37↔atom14 转换、`atom37_to_frames`（`:115`）、`atom37_to_torsion_angles`（`:288`）、`torsion_angles_to_frames`（`:495`）与键长（`:685`）/碰撞（`:847`）损失。

**配置系统（`config.py` 1151 行）**：从 `:688` 起是按网络结构组织的嵌套 dataclass 树（Evoformer/TemplateAttention/各 head），底部是 `model_config()` 工厂按 model_1..5 名称打 CASP14 预设差异补丁（ensembling/分辨率阶梯），以及 multimer_v3、ptm 预设。`base_config.py` 的 ConfigMeta 元类把 dict 自动装配成嵌套 Config。

**Amber relax（`relax/`）**：`cleanup.py:27` `fix_pdb` 用 pdbfixer 清洗（补缺失原子/删 heterogens/`:97` `_replace_met_se` 修 MET-Se）；`amber_minimize.py:162` `clean_protein` → `:194` `make_atom14_positions` → `:333` `find_violations` → `:446` `run_pipeline`（OpenMM+Amber 力场受限最小化，violation 加调和约束迭代弛豫）；`relax.py` 门面保证失败回退原结构。

## 6. 设计决策与权衡

- **推理优先的代码组织**：无训练循环、无 optimizer，`is_training` flag 只控制 dropout 与 ensemble 随机化——损失函数保留在仓内（folding.py 损失族）但只被测试消费，用于验证前向正确性。
- **双轨几何实现**：多聚体重写不是简单 fork，而是把 r3.py 的命名元组（每字段一个数组）换成 struct_of_arrays（一次 vmap 全字段），配合 `mapping.py:70` `sharded_map`/`:224` `inference_subbatch` 控制三角注意力在长序列/多链下的峰值内存。
- **子进程封装而非重写**：jackhmmer/hhblits/hhsearch/kalign 全部走二进制包装（`data/tools/`，每个管理调用+输出文件+解析三件事），保持与 HMMER/hh-suite 生态兼容而非重造比对算法。
- **预过滤前置**：`templates.py` 在解析 mmCIF 前先过四关预过滤（日期/对齐比/重复/长度），把昂贵的结构解析留给真正有用的命中——14 种异常类型分层（Error/PrefilterError 两族）。
- **B 因子=pLDDT 约定**：`protein.py` 把置信度塞进 PDB 的 B 因子槽，让下游可视化工具（PyMOL/Chimera）零改动着色——兼容性压过语义纯度。
- **config 即文档**：1151 行 dataclass 树+预设补丁函数，模型间差异全部显式落在 config 层而非代码分支。

## 7. 坑与勘误

- **atom37 vs atom14 两套表示并存**：全原子（含氢不同）用 atom37，网络内部高效表示用 atom14，`residue_constants.py` 的编码表与 `all_atom.py:75/95` 的转换函数是两界的桥，读张量 shape 时先确认在哪套编码。
- **`AlphaFoldIteration` 不是网络**：`modules.py:134` 的 AlphaFoldIteration 是单次前向（含 Evoformer+结构模块+头），`:289` 的 `AlphaFold` 才是加 ensemble 循环的外壳；run_alphafold 的 model_1..5 差异来自 TF 管线 ensemble 随机化+config 预设，不是五个不同网络。
- **多聚体线不吃 r3.py**：`folding_multimer.py`/`all_atom_multimer.py` 只 import `geometry/` 库，`r3.py`+`quat_affine.py` 仅单聚体线消费，改几何代码时两条线要分开验证。
- **relax 失败是常态路径**：`relax.py` 显式处理弛豫异常回退原结构，`amber_minimize.py:123` `_check_cleaned_atoms` 会因 pdbfixer 丢原子而主动报错——收不到弛豫结果先查清洗日志而非网络输出。
- **数据库路径硬依赖**：`run_alphafold.py:67` `data_dir` flag 指向的目录结构必须与下载脚本产物一致（bfd/pdb70/pdb_mmcif/uniref90 等子目录名不可改），否则管线在工具封装层报晦涩的子进程错误。
- **测试是结构快照式的**：common/model 的 *_test 多用 testdata PDB 断言数值（`relax/testdata/with_violations_casp14.pdb` 是 CASP14 violation 回归样例），改动几何代码后跑全量测试是唯一安全网。

## 8. 导览路线与延伸

图谱 16 步 tour 即推荐阅读顺序：T01 入口总览 → T02 部署与数据 → T03-T05 化学字典/结构 IO/mmCIF 解析 → T06-T09 数据面（工具封装→单聚体管线→模板工厂→多聚体配对）→ T10 TF 输入管线 → T11 配置与 RunModel → T12 EvoFormer → T13 结构模块 → T14 原子级几何 → T15 置信度 → T16 Amber relax 收尾。

按目的选入口：**跑通推理**从 L03+L04 入手；**改网络结构**直进 L09（modules/folding 双版本）配 L08 config；**接数据管线**（自定义数据库/模板）从 L06+L07 入手，`templates.py` 的预过滤参数是最常被调的旋钮；**做评估/后处理**看 L05 的 confidence.py 与 L13 relax。延伸阅读：AlphaFold2 论文（Nature 2021, Jumper et al.）对应 T12-T13；多聚体能力（v2.2+）对应 T09 与 folding_multimer 线；AlphaFold Database 的 JSON 输出格式见 `afdb/README.md` 与 confidence.py 的 `confidence_json`。
