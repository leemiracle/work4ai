# 06 · alphafold/relax/amber_minimize.py：Amber 物理松弛

## 角色定位

神经网络的输出是"数值上像蛋白质"的坐标，但键长键角、手性、原子间距可能违反化学常识。本文件（532 行）用 OpenMM+Amber 力场做受限能量最小化，把这些违例擦掉——AlphaFold 管线的最后一道质检与修正工序，决定最终交付结构的物理可用性。

## 内部结构

清洗与构造：`clean_protein`（`amber_minimize.py:162`，先经 `cleanup.py:27` `fix_pdb` 的 pdbfixer 清洗——补缺失原子/删 heterogens/修 MET-Se——再校验）、`_check_cleaned_atoms`（`amber_minimize.py:123`，清洗丢原子即报错）、`_check_residues_are_well_defined`（`amber_minimize.py:145`）、`_check_atom_mask_is_ideal`（`amber_minimize.py:155`）、`make_atom14_positions`（`amber_minimize.py:194`，从 atom37 构造带理想键合的 atom14 表示）。违例检测：`find_violations`（`amber_minimize.py:333`，键长/键角/手性/原子碰撞分类检出）、`get_violation_metrics`（`amber_minimize.py:370`，between-residue 与 residue 内指标汇总）。最小化：`_add_restraints`（`amber_minimize.py:49`，把 violation 转成调和约束加到 OpenMM system）、`will_restrain`（`amber_minimize.py:40`）、`_openmm_minimize`（`amber_minimize.py:79`）、`_run_one_iteration`（`amber_minimize.py:383`）与总管线 `run_pipeline`（`amber_minimize.py:446`，迭代弛豫：找违例→加约束→最小化→复查，最多 max_iterations 轮，`stiffness` 控制约束强度）。

## 外部连接

输入 `protein.py` 的 Protein 对象（`from_prediction` 构造，B 因子槽带 pLDDT）；atom 级真值与违例判据依赖 `residue_constants.py` 的立体化学上下界与 `all_atom.py` 的 between_residue_bond_loss/clash_loss 同源逻辑；上层被 `relax.py` 的 AmberRelaxation 门面包裹（失败回退原结构），由 `run_alphafold.py:345` predict_structure 按 `models_to_relax` flag 调度。GPU 加速开关 `use_gpu_relax`（`run_alphafold.py:227`）透传 OpenMM CUDA 平台。

## 数据流

预测坐标（atom37）→ `to_pdb` 序列化 → pdbfixer 清洗修复 → `make_atom14_positions` 重建理想 atom14 → `find_violations` 找出残基间/残基内违例与需固定原子 → 构造 OpenMM system（Amber14 力场，隐式溶剂）→ `_add_restraints` 对违例项加调和约束、对检测为可靠的原子加位置约束 → L-BFGS 最小化 → `_run_one_iteration` 复查，违例收敛或达迭代上限即出 → 弛豫后坐标+violation 指标回传。

## 设计决策

- **受限最小化而非自由弛豫**：直接最小化会破坏网络预测的全局折叠，约束只修局部化学违例，`stiffness` 与 max_iterations 双保险。
- **迭代式**（每轮重找违例）：修一批可能暴露新一批，单轮修不干净。
- **清洗与最小化分离**（cleanup.py vs 本文件）：pdbfixer 处理"数据缺失"类问题，Amber 处理"几何违例"类问题，两者失败模式不同故分开。
- **失败回退在门面层**：`relax.py` catch 后返回原结构+标记，不让物理后处理炸掉整条推理。

## 新人提示

弛豫后结构没有生成，先查 `_check_cleaned_atoms`——pdbfixer 丢原子是最高频失败源（罕见残基/修饰）。violation metrics 前后对比（`get_violation_metrics`:370）是量化松弛效果的标准做法，testdata 里的 `with_violations_casp14.pdb` 是现成的回归样例。CPU 上弛豫一个结构可达数分钟，GPU 开关收益巨大。改 `residue_constants` 的键长键角上下界会同时改变违例判据与约束强度，属于高危操作，必须跑 `amber_minimize_test.py` 全量快照。

（文末附排查速查：弛豫失败→查 `_check_cleaned_atoms` 清洗日志；弛豫后仍有违例→提高 `max_iterations`；结构变形过大→降 `stiffness`。）
