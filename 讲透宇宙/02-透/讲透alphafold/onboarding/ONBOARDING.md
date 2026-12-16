# AlphaFold（google-deepmind/alphafold）上手指南

> 基于知识图谱（542 节点/1217 边/13 层/16 步 tour）生成；git 基线 c77e5d2a，117 文件指纹。版本 `2.3.2`（`alphafold/version.py` 单行事实源）。

## 1. 仓库定位

DeepMind 官方的 **AlphaFold v2.0 推理管线实现**（`alphafold/__init__.py` docstring 原话），即 CASP14 夺冠架构的 JAX/Haiku 开源版，覆盖"序列 → 3D 坐标"完整推理链：MSA 检索、模板搜索、Evoformer、结构模块、置信度、Amber 弛豫。**边界**：只含推理代码，训练未开源；参数与数据库（BFD 全量 2.7TB+）由 `scripts/` 下 11 个脚本准备。单聚体与多聚体是**两套平行实现**（modules.py vs modules_multimer.py）而非一套参数化代码——阅读前第一个心理准备。

## 2. 代码地图：13 层纵览

| 目录 | 职责 | 代表文件 |
|---|---|---|
| `alphafold/common/` | 化学字典+结构 IO+置信度 | residue_constants.py (1197 行)、protein.py、confidence.py |
| `alphafold/data/` | 特征管线（序列→特征字典） | pipeline.py、templates.py (1140 行)、parsers.py、msa_pairing.py |
| `alphafold/model/` | 网络本体（JAX/Haiku） | modules.py (2340 行)、folding.py、config.py (1151 行)、geometry/、tf/ |
| `alphafold/relax/` | Amber 物理后处理 | amber_minimize.py (532 行)、cleanup.py |

外围：`run_alphafold.py`（732 行入口）、`docker/`（十阶段镜像，Dockerfile:16 起 nvidia/cuda 基座）、`notebooks/`（Colab 墓碑）。common 是被引用最广的底座，model 依赖 data 与 common。

## 3. 端到端数据流

以 `run_alphafold.py:558` 的 `main()` 为起点：

1. **flag 解析**：数据库路径、model_preset、是否 relax（`run_alphafold.py:269` `_check_flag` 互斥校验）。
2. **数据管线**：单聚体走 `pipeline.py:123` 的 `DataPipeline`，多聚体走 `pipeline_multimer.py:184`。底层是外部二进制包装层（`data/tools/`）：jackhmmer 分块迭代搜 UniRef90/BFD 建 MSA（主力），hhblits 打 UniRef30，hhsearch/hmmbuild/hmmsearch 构成模板搜索。产出 `FeatureDict`（numpy 字典，特征注册表在 `model/tf/protein_features.py` 声明类型与形状）。
3. **推理**：`model.py:72` 的 `RunModel` 组装一切——`process_features`（model.py:122）跑 TF 预处理，`predict`（model.py:153）过 `jax.jit(hk.transform(_forward_fn).apply)`。双态分叉在构造器：multimer 走 `modules_multimer.AlphaFold`（model.py:84），单聚体走 `modules.AlphaFold` 且 `ensemble_representations=True`（model.py:92）。
4. **落盘**：`run_alphafold.py:345` 的 `predict_structure` 逐模型预测，输出 ranked pdb、scores.json（pLDDT/ptm/iptm）、PAE 图、mmCIF（`_save_mmcif_file`，run_alphafold.py:301）。
5. **可选 relax**：`relax.py:23` `AmberRelaxation` 包裹 `amber_minimize.py:446` 的 `run_pipeline`，max_iterations/tolerance/max_outer_iterations 在 run_alphafold.py:689-693 注入。

五模型（model_1..5）各自独立预测后按置信度排名——**不是 ensemble 权重，是五次独立前向**。

## 4. 网络本体：Evoformer 与结构模块

**单聚体主干 `modules.py`（2340 行）**：`AlphaFold`(modules.py:289) → `AlphaFoldIteration`(:134) → `EmbeddingsAndEvoformer`(:1904)。每轮 `EvoformerIteration`（:1751）交替 MSA 轨与 pair 轨：MSA 轨是行注意力带 pair 偏置（`MSARowAttentionWithPairBias`, :795）+ 列注意力（:858）；pair 轨是三角乘法（:1358）与三角自注意力（:963）显式编码三角不等式几何先验——距离矩阵三点必须满足三角约束，AF2 招牌设计；`OuterProductMean`（:1600）把 MSA 信息外积压缩进 pair 表示。模板走旁路：`TemplateEmbedding`（:2258）→`SingleTemplateEmbedding`（:2150）→`TemplatePairStack`（:414），线性投影注入 pair 轨。六个输出头：MaskedMsa（:1027）、Distogram（:1519）、StructureModule、PredictedLDDT（:1079）、PAE（:1181）、ExperimentallyResolved（:1284）。

**结构模块 `folding.py`**：`StructureModule`（folding.py:465）迭代 8 次 `FoldIteration`（:290），核心是 `InvariantPointAttention`（:37）——在不变点空间交换残基信息，等变于全局刚体变换。backbone 刚体用四元数+平移（`QuatAffine`, quat_affine.py:200），`MultiRigidSidechain`（folding.py:989）出全原子。

**多聚体版** modules_multimer.py（1258 行）/folding_multimer.py（1228 行）同名类重写：IPA 换 geometry 库实现（folding_multimer.py:194），链感知损失+relative 序列编码进 pair 表示。Evoformer 块复用 `layer_stack.py:70` `_LayerStack`——`jax.lax.scan` 递归应用 N 次而各层参数独立；省显存靠 `mapping.py` 的 `sharded_map`/`inference_subbatch`。

## 5. 几何与化学底座

**几何双轨**是最易混淆处：单聚体线用 `r3.py` 命名元组 Rigids/Rots/Vecs + quat_affine 四元数；多聚体线换 `model/geometry/` 库——Vec3Array/Rot3Array/Rigid3Array struct-of-arrays（`geometry/struct_of_array.py` 装饰器把 dataclass 变成可 tree_map 的结构体数组）。两套 API 语义等价、代码不互通。

**化学字典 `residue_constants.py`（1197 行）**是全仓被引用最广的单文件：20 氨基酸 atom37 编码（`atom_types`，residue_constants.py:526；`atom_type_num=37`，:534）、chi 角原子索引（:34）、刚性组原子位置（:143）、键长键角立体化学上下界——从造特征到 Amber 检违例全线引用。`protein.py:65` 的 `Protein` 是结构交换格式（atom37 坐标/B 因子/链信息）。置信度在 `confidence.py`：pLDDT 分箱（:30）、PAE（:127）、pTM/ipTM（:184）。

## 6. 配置系统与运行方式

**配置**走 dataclass 树：`base_config.py:132` `BaseConfig` + `ConfigMeta`（:70）把 dict 递归装配成嵌套实例并 autocreate 补默认段；`config.py` 用 1151 行 dataclass 定义全部超参，`model_config(name)`（config.py:994）按名出 ConfigDict（CASP14 五模型差异+multimer 预设）。参数加载在 `model/data.py:25` `get_model_haiku_params`。

**TF 数据面**：`data_transforms.py` 26 个算子（sample_msa :173、make_pseudo_beta :320 等）做训练态随机化与推理态规范化；`input_pipeline.py` 编排——`nonensembled_map_fns`（:34）出共特征、`ensembled_map_fns`（:64）做可 ensemble 平均的随机变换、`process_tensors_from_config`（:130）推理态只跑 nonensembled。随机性防护用 `prng.py:28` `SafeKey`：消费即失效，防 dropout key 复用。部署走 Docker 十阶段（hh-suite 需源码编译，apt 无包）。

## 7. 测试与工程质量

核心模块配 *_test.py 约 1:1，`conftest.py` 做 absl flags 与 pytest 共存粘合。测试资产有真实结构（2rbg.pdb 残基常量真值、with_violations*.pdb 违例用例）。值得细读：`layer_stack_test.py`（9 用例验证 lax.scan 堆叠等价）、`all_atom_test.py`（FAPE 刚体不变性）。TF 双运行时并存——TF 只为数据预处理，网络纯 JAX。

## 8. 上手路径与批判性提示

**阅读顺序**：① `run_alphafold.py` main() 理解编排 → ② residue_constants.py 头注释+protein.py 建立数据直觉 → ③ pipeline.py+jackhmmer.py 看特征来源 → ④ config.py 对照 input_pipeline.py 看特征变换 → ⑤ modules.py EvoformerIteration 细读三角更新 → ⑥ folding.py IPA 与论文互证 → ⑦ amber_minimize.py 物理收尾。

**坑**：
- **双轨实现**：单/多聚体是两套文件，IPA 有两个同名类（folding.py:37 vs folding_multimer.py:194），读错线张冠李戴。
- **训练/推理代码混居**：modules.py 大量损失函数只在训练用，推理 `is_training=False` 只走头前向。
- **环境重于代码**：复现瓶颈在数据库下载（BFD 2.7TB）与显存（full_dbs 模式 MSA 不限深易爆，README 的 reduced_dbs 是妥协产物）。
- **v2.3.x 行为变更**：多聚体模板 JSON 输入等以 docs/technical_note_v2.3.0.md 为权威，勿凭旧 README。
- **relax 非必需**：默认不弛豫，失败回退原结构不阻断（relax.py 容错设计）。

---

*行号锚经源码核实（git c77e5d2a）。深入各主题见 `explain/` 6 篇精讲。*
