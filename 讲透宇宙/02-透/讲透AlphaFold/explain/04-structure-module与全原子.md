# 结构模块与全原子表示（folding / folding_multimer / 几何代数 / all_atom）

## ① 角色定位

结构模块是 AlphaFold2 网络的"最后一步"：把 Evoformer 输出的 single（N×384）与 pair（N×N×128）表征翻译成三维坐标。前级处理序列统计，这里处理 SE(3) 刚体。单聚体实现在 `alphafold/model/folding.py`，多聚体链感知版在 `folding_multimer.py`；几何代数双轨：单聚体线用 `r3.py`/`quat_affine.py`（namedtuple+四元数），多聚体线用 `model/geometry/` 库（Vec3Array/Rot3Array/Rigid3Array）；全原子转换与 FAPE 损失在 `all_atom.py`/`all_atom_multimer.py`；化学常量字典沉在 `common/residue_constants.py`。

## ② 内部结构

**IPA（Invariant Point Attention）**是核心算子（`folding.py:37`，Suppl. Alg. 22）。每个残基持有局部坐标系，从 single 表征线性投影出 query/key/value 点（`folding.py:136-166`），经 `affine.apply_to_point` 投到全局系后，注意力 logit 直接用欧氏距离（`folding.py:204`）。logit 三路求和（`folding.py:212`）：标量项、点距离项、从 pair 表征投影的 `attention_2d` 偏置，各路按方差归一，点的每头权重经 softplus 可学习（`folding.py:185`）。输出侧同样几何：全局点结果用 `affine.invert_point` 转回查询者局部系（`folding.py:259`），再拼点模长作旋转不变特征（`folding.py:262`）——"不变点"由此得名。

**迭代结构**：`FoldIteration`（`folding.py:290`）= IPA → 3 层 transition MLP+LayerNorm（`folding.py:357-371`）→ 6 维 affine 增量 `pre_compose` 更新刚体（`folding.py:376-383`）→ 侧链生成。外层 `generate_affines`（`folding.py:397`）循环 `c.num_layer` 次（配置默认 8），初始 affine 是单位四元数+零平移（`folding.py:973`），每轮输出堆成轨迹供逐轮监督（`folding.py:458`）。

**侧链全原子**：`MultiRigidSidechain`（`folding.py:989`）把激活映射为 7×2 的 (sin,cos) 扭转角（`folding.py:1032-1036`），经 `torsion_angles_to_frames` 用文献默认帧生成 8 个刚性组坐标系（`folding.py:1051`），再把文献坐标贴到各帧上得 atom14 全原子位置（`folding.py:1057`）。

**几何双轨**：单聚体 `QuatAffine`（`quat_affine.py:200`）用 (4+3) 张量表示刚体，四元数转旋转矩阵靠常量表 `QUAT_TO_ROT`（`quat_affine.py:44`），`pre_compose`（`quat_affine.py:291`）实现无穷小更新。`r3.py` 的 Vecs/Rots/Rigids 是 namedtuple 每分量一数组（`r3.py:34-41`），docstring 明说动机：避免 matmul/einsum 落到 tensor core/MXU 吃低精度（`r3.py:15-28`）。多聚体 `geometry/` 库是升级版：`Vec3Array`（`geometry/vector.py:33`）等用 struct-of-arrays dataclass 注册进 jax pytree，支持运算符重载。

## ③ 外部连接

上游消费 Evoformer 的 `representations['single']/['pair']`，下游被 `model.py` 的 head 循环按 `heads_config` 实例化。`atom14_to_atom37`（`all_atom.py:75`）连接紧凑与统一两种原子布局，atom37 是输出 PDB 的标准。结构输出交给 `relax/` 做 Amber 弛豫、交给 pLDDT/PAE 头算置信度。`residue_constants` 是化学底座：20 氨基酸 `restypes`（`residue_constants.py:573`）、chi 角原子定义 `chi_angles_atoms`（`residue_constants.py:34`）、π 周期表（`residue_constants.py:107`）、范德华半径与刚性组文献坐标（`residue_constants.py:396`/`856`）。

## ④ 数据流

单聚体前向：single/pair → LayerNorm+`initial_projection`（`folding.py:421-426`）→ 8 轮 FoldIteration → `StructureModule.__call__`（`folding.py:479`）取末轮：atom14 经 `atom14_to_atom37` 转换（`folding.py:507`），traj 乘 `position_scale=10` 恢复埃单位（`folding.py:497`）。损失族（`folding.py:527`）：backbone FAPE（`folding.py:634`）与侧链 FAPE（`folding.py:701`）按 `sidechain.weight_frac` 混合，加 supervised chi 损失（`folding.py:907`，π 周期角取 shifted/unshifted 最小误差）与结构违反损失（`folding.py:746`）。FAPE 本体在 `all_atom.frame_aligned_point_error`（`all_atom.py:1159`，Alg. 28）：双方点各自变到己方坐标系下比距离，clip 到 10Å（`all_atom.py:1218`）再除以 length_scale 归一。多聚体差异：`generate_monomer_rigids`（`folding_multimer.py:483`）用 `Rigid3Array.identity` 起步，损失按 `asym_id` 矩阵拆 intra/interface 两路 FAPE 分别配权（`folding_multimer.py:697-716`）。

## ⑤ 设计决策

- **对称原子重命名**：7/20 氨基酸有 180° 旋转对称歧义命名（如 ASP 的 OD1/OD2），训练前用 `find_optimal_renaming`（`all_atom.py:1058`）按预测位置选更近的真值套（`folding.py:573`），保证各损失朝同一方向拉。
- **use_clamped_fape 双计**：clamped 与 unclamped FAPE 按 batch 标志插值（`folding.py:673`），训练早期用 clamp 稳梯度。
- **梯度与初始化三防**：每轮对旋转四元数停梯度只学增量（`folding.py:391`）；末层投影零初始化使初始迭代等价恒等映射（`folding.py:281`）；点值聚合不用 einsum 而手写乘加保 float32（`folding.py:231`）。

## ⑥ 新人提示

读码顺序：`residue_constants.py` 字典 → `all_atom.py:1159` 的 FAPE → `folding.py:37` 的 IPA → multimer 差异。三个易混点：(1) atom14 是"每氨基酸最多 14 重原子"的紧凑布局，atom37 才是统一布局；(2) 扭转角 7×2 中前 3 对是骨架角（φ/ψ/ω），后 4 对才是 chi1-4（`folding.py:931` 的 `pred_angles[:, :, 3:]` 切的就是这段）；(3) `position_scale=10` 意味网络内部以 10Å 为单位工作，输出前才乘回。改几何代码警惕精度：引入 matmul 的"优化"可能悄悄把几何量降到 bfloat16。
