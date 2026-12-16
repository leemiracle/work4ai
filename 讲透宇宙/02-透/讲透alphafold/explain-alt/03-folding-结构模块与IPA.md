# 03 · alphafold/model/folding.py：结构模块与 IPA

## 角色定位

从抽象表示到 3D 坐标的那一跳（1065 行，单聚体线）。EvoFormer 输出 single/pair 表示后，结构模块用不变点注意力（IPA）+迭代精修把每个残基的 backbone 刚体与侧链扭转角预测出来，并配齐全套训练损失（本仓为推理保留、被测试消费）。论文 Suppl. Alg. 20-23 的对应物。

## 内部结构

三件套：`InvariantPointAttention`（`folding.py:37`）——在局部参考系生成 query/key 点，变换到全局系后按欧氏距离做注意力，天然 SE(3) 等变于全局旋转平移（等变性=不管蛋白整体怎么摆，注意力权重不变）；`FoldIteration`（`folding.py:290`）——单轮精修（IPA→transformer→更新 QuatAffine）；`StructureModule`（`folding.py:465`）——迭代 8 轮 FoldIteration，顺带预测侧链 chi 角（`MultiRigidSidechain`，`folding.py:989`）。损失族四件：`backbone_loss`（`folding.py:634`）与 `sidechain_loss`（`folding.py:701`）都基于 FAPE（对齐 frame 后算点误差，`folding.py:573` 处理对称残基的最优重命名）；`structural_violation_loss`（`folding.py:746`）配 `find_structural_violations`（`folding.py:765`）查键长/碰撞违例；`supervised_chi_loss`（`folding.py:907`）监督扭转角。`compute_violation_metrics`（`folding.py:868`）产出 relaxed 前后对比指标。

## 外部连接

刚体代数依赖 `r3.py`（命名元组 Rigids/Rots/Vecs）与 `quat_affine.py:200` QuatAffine；atom 级真值构造走 `all_atom.py`（`all_atom.py:115`、`all_atom.py:495`）；被 `modules.py:134` 的 AlphaFoldIteration 调用。多聚体版本在 `folding_multimer.py`——用 geometry 库重写（`folding_multimer.py:65`、`folding_multimer.py:144`、`folding_multimer.py:194`），处理 per-chain rigid 生成（`folding_multimer.py:483`）与界面损失。

## 数据流

输入 single/pair 表示+初始 backbone frame（`folding.py:973` 全零初始化）→ StructureModule 每轮：IPA 拿 single 表示与当前刚体算注意力更新 → 单层 transformer → 刚体更新（QuatAffine 平移+旋转）→ 侧链扭转角 → 输出最终 atom14 坐标（`frames_and_literature_positions_to_atom14_pos`，在 all_atom.py:599）与各级中间量。ret 里的 act/frames/plddt 供头计算。

## 设计决策

- **刚体表示用四元数+平移而非旋转矩阵**：避免正交约束， quat 归一化即可，`quat_affine.py:93` 与 `quat_affine.py:145` 提供 quat↔rot 双向转换。
- **IPA 而非普通注意力**：等变性让预测不依赖蛋白全局朝向，训练数据增广免费获得；同时把 3D 几何距离直接作为注意力偏置。
- **迭代精修 8 轮共享结构**：渐进式细化，配合 recycling（EvoFormer 输出回灌）组成两重精修环路。
- **损失保留是刻意的**：推理仓仍带全套训练损失，让社区能验证前向正确性并在 fork 里做微调实验。

## 新人提示

读 IPA 先看 docstring（`folding.py:37-52`）——"queries/keys 是局部参考系里的点、全局系里算距离"这句话是全部直觉。shape 上注意 points 维度是 `[num_res, num_points, 3]`。多聚体改动只碰 folding_multimer，别在这文件加 chain 维度。损失函数数值对齐用 *_test 里的 FAPE 快照断言。violation 指标（`folding.py:868`）是判断"结构是否物理合理"的快速手段，比肉眼看 PDB 高效。


## recycling 的位置

结构模块的迭代精修与 recycling 是两回事：前者是网络内部 8 轮 FoldIteration（一次前向内），后者是整个 EvoFormer+结构模块的外层循环（上一轮的 pair 表示与结构输出回灌输入，`config.py` 的 num_recycle 控制，推理默认 3 次自动早停）。两重精修嵌套——外层修表示，内层修几何。看最终精度来源时先分清在哪一层起作用：模板/MSA 质量影响外层，IPA 容量影响内层。
