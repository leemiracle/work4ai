# Evoformer 双轨：单聚体主干与多聚体重构版

## ① 角色定位

alphafold/model/modules.py 是单聚体 AlphaFold2 的全部网络定义，modules_multimer.py 是多聚体重构版。公共脊柱都是 Evoformer：同时迭代 MSA 表示 m 与 pair 表示 z，两轨每块互相喂信息。模块树：AlphaFold（recycling 外壳，alphafold/model/modules.py:289）→ AlphaFoldIteration（alphafold/model/modules.py:134）→ EmbeddingsAndEvoformer（alphafold/model/modules.py:1904）→ EvoformerIteration（alphafold/model/modules.py:1751）→ 输出头。多聚体版 import 复用 EvoformerIteration 等积木（alphafold/model/modules_multimer.py:743），只重写嵌入、模板与 MSA 采样逻辑。

## ② 内部结构

EvoformerIteration.__call__（alphafold/model/modules.py:1765）固定次序：OuterProductMean 可选先跑（alphafold/model/modules.py:1803）→ MSARowAttentionWithPairBias（alphafold/model/modules.py:1812）→ 列注意力或 extra 栈专用 GlobalAttention 版（alphafold/model/modules.py:1824）→ MSA Transition → 三角乘法 outgoing/incoming（alphafold/model/modules.py:1852）→ 三角注意力 starting/ending（alphafold/model/modules.py:1873）→ pair Transition。MSA→pair 的桥是 OuterProductMean（alphafold/model/modules.py:1600）：投影后 einsum 外积按 mask 归一，inference_subbatch 分块省显存（alphafold/model/modules.py:1675）。pair→MSA 的桥藏在行注意力：pair 投影成多头 bias 加进 logits（alphafold/model/modules.py:833）。

输出头六个：masked_msa、distogram、structure_module、predicted_lddt、predicted_aligned_error、experimentally_resolved（alphafold/model/modules.py:219）；后两个置信度头必须在 StructureModule 之后（alphafold/model/modules.py:262）。recycling 外壳用 hk.while_loop，上轮输出经 stop_gradient 喂回（alphafold/model/modules.py:332）。

多聚体重构四差异：①MSA 采样入网——Gumbel 选行（alphafold/model/modules_multimer.py:266）、BERT 掩码（alphafold/model/modules_multimer.py:121）、cluster_profile（alphafold/model/modules_multimer.py:164），单聚体全在 TF 预处理侧；②链感知 _relative_encoding：跨链残基对独立 bin+entity/sym id 编码（alphafold/model/modules_multimer.py:584）；③模板 2D 带 multichain_mask 只留链内对（alphafold/model/modules_multimer.py:716），1D 拼 MSA 行（alphafold/model/modules_multimer.py:782）；④recycling early stop（alphafold/model/modules_multimer.py:512）。

## ③ 外部连接

上游被 model.py 的 _forward_fn 调用；下游依赖 common_modules、folding、quat_affine/all_atom。两工具：layer_stack（alphafold/model/layer_stack.py:212）把"同一函数叠 N 次"编译成 lax.scan，参数不共享——48 块 Evoformer 编译成一个 scan 核，显存只留一份激活；mapping.py 提供省显存原语 sharded_map（alphafold/model/mapping.py:70）与 sharded_apply（alphafold/model/mapping.py:213），行注意力、三角注意力、外积均值全走这条路（alphafold/model/modules.py:1013）。

## ④ 数据流

输入 batch：单聚体含 target_feat、msa_feat、seq_mask、prev_pos/prev_msa_first_row/prev_pair、template_* 与 extra_msa。嵌入：preprocess_1d 加 preprocess_msa 相加成 msa_activations（alphafold/model/modules.py:1927）；pair 由 left_single/right_single 外加成对（alphafold/model/modules.py:1937），叠 recycling dgram（alphafold/model/modules.py:1949）与 relpos one-hot（alphafold/model/modules.py:1977）。输出四键：single、pair、msa、msa_first_row（alphafold/model/modules.py:2134）；模板行输出处裁掉（alphafold/model/modules.py:2142）。

## ⑤ 设计决策

重点是三角更新。z_ij 是残基 i 与 j 的"几何边"，三角形三边彼此约束（三角不等式的软形式）。TriangleMultiplication outgoing 把共享端点 k 的两边投影相乘更新第三边（einsum ikc,jkc->ijc，alphafold/model/modules.py:1435），incoming 对偶；TriangleAttention 让 z_ij 聚合同起点/同终点的边，边特征直接当 attention bias（alphafold/model/modules.py:1010）。每个三角算子强制一条边与同三角形另两边协商——三角不等式先验显式写进架构，网络难以产出几何自相矛盾的 pair 表示；消融上去掉三角更新是 AF2 最大精度崩塌项，乘法后 sigmoid 门控残差（alphafold/model/modules.py:1458）保稳定。模板旁路"晚进早出"：2D 路径在 Evoformer 前折进 pair（alphafold/model/modules.py:1995），1D 路径当伪 MSA 行拼进主栈（alphafold/model/modules.py:2053）——无模板时乘零门（alphafold/model/modules.py:2338）自动失效。

## ⑥ 新人提示

阅读顺序：EvoformerIteration.__call__ 九步次序 → EmbeddingsAndEvoformer 嵌入 → DistogramHead（alphafold/model/modules.py:1519）→ layer_stack 与 mapping。易混点：outgoing/incoming 差别只在 einsum 下标顺序，独立参数；extra MSA 栈复用同款 EvoformerIteration 但列注意力换 GlobalAttention；多聚体 ensemble 用 hk.scan 而非 while_loop（alphafold/model/modules_multimer.py:360）；recycling 单聚体恒跑满、多聚体可早停。看懂三角更新最快是手算 N=3 三角形例子。
