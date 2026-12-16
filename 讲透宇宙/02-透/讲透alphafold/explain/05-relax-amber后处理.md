# relax 子系统：Amber 受限最小化后处理

## ① 角色定位

relax 是推理管线的物理学校正层：网络输出的全原子坐标常有键长偏离、原子碰撞等化学不合理处，Amber 力场最小化在不破坏预测结构下消除违规。四文件分工：`amber_minimize.py` 是引擎（OpenMM+Amber99SB、violation 检测、迭代弛豫）；`cleanup.py` 用 pdbfixer 清洗；`relax.py` 是薄门面 `AmberRelaxation`；`utils.py` 负责 B 因子覆写与原子集校验。它完全脱离 JAX 前向——输入 `protein.Protein`，输出弛豫后 PDB 字符串。

## ② 内部结构

**清洗链**（`clean_protein`，`amber_minimize.py:162`）：先 `_check_atom_mask_is_ideal` 确认原子掩码理想（`amber_minimize.py:155`），再串 `cleanup.fix_pdb`（`amber_minimize.py:179`）与 `cleanup.clean_structure`（`amber_minimize.py:182`）。`fix_pdb`（`cleanup.py:27`）五步：替换非标残基→删 heterogens（含水）→补缺失残基与重原子（`cleanup.py:55`）→pH=7 加氢→keepIds 写回。`clean_structure`（`cleanup.py:64`）补两个边角：把 MSE 误标 MET 的 Se 改回 S（`cleanup.py:97`）、删除长度 1 的链——单残基链同时是 N/C 端，力场无模板（`cleanup.py:111`）。

**最小化核心**（`_openmm_minimize`，`amber_minimize.py:79`）：加载 `amber99sb.xml` 力场并以 `constraints=HBonds` 刚性化氢键（`amber_minimize.py:93-95`）；若 stiffness>0 加调和约束势 `0.5*k*((x-x0)^2+...)` 把重原子拉向预测位置（`amber_minimize.py:59`），约束集可选 `non_hydrogen` 或 `c_alpha`（`amber_minimize.py:40`）；`LangevinIntegrator(0, 0.01, 0.0)` 温度设 0 纯做最小化（`amber_minimize.py:99`）；`minimizeEnergy` 调 L-BFGS（`amber_minimize.py:108`）。外层 `_run_one_iteration`（`amber_minimize.py:383`）异常时重试至多 `max_attempts` 次（默认 100，`amber_minimize.py:421`）。

**迭代弛豫**（`run_pipeline`，`amber_minimize.py:446`）：`while violations > 0 and iteration < max_outer_iterations`（`amber_minimize.py:496`）——每轮最小化后重算 violation，把违规残基并入 `exclude_residues`（`amber_minimize.py:520`），下轮解除对它们的约束让力场自由修正。violation 判定直接复用模型侧代码：`find_violations`（`amber_minimize.py:333`）用 NumPy 版 `make_atom14_positions`（`amber_minimize.py:194`）拼 batch，调 `folding.find_structural_violations`（`amber_minimize.py:353`），容差取 `violation_tolerance_factor=12`/`clash_overlap_tolerance=1.5`（`amber_minimize.py:357`）。

## ③ 外部连接

上游是 `run_alphafold.py`：`AmberRelaxation` 以五个模块级常量实例化（`run_alphafold.py:688`），其中 `RELAX_MAX_ITERATIONS=0`（L-BFGS 步数不限）、`RELAX_STIFFNESS=10.0`、`RELAX_MAX_OUTER_ITERATIONS=3`（`run_alphafold.py:262-266`）。`--models_to_relax` 三态分流：BEST 只弛豫排名第一的模型、ALL 全部、NONE 跳过（`run_alphafold.py:482`）；产物写 `relaxed_{model_name}.pdb`（`run_alphafold.py:503`）。violation 检测依赖 `folding.py` 的训练期代码与 `residue_constants` 的范德华半径/键长界。`process`（`relax.py:60`）返回三元组：PDB、debug 数据、逐残基 violation 列表（`relax.py:87`）。

## ④ 数据流

`process`（`relax.py:60`）→ `run_pipeline`：先拒绝空残基输入（`amber_minimize.py:488`）→ `clean_protein` 清洗 → 循环{最小化 → `from_pdb_string` 回读 → 重摆氢（`amber_minimize.py:508`）→ CPU 上算 violation 规避 JAX CUDA 错误（`amber_minimize.py:513`）→ 更新排除集}。退出后 `process` 算弛豫前后 RMSD（`relax.py:75`），`overwrite_b_factors` 把 pLDDT 写回 B 因子列（`relax.py:83`）——B 因子承载的置信度不能丢，覆写按残基取 CA 列值（`alphafold/relax/utils.py:55`）。最后 `assert_equal_nonterminal_atom_types` 校验原子集未变（忽略末端 OXT，`alphafold/relax/utils.py:64`）。

## ⑤ 设计决策

- **violations>0 才继续迭代**：无违规即退出，多数蛋白一轮即止；`max_outer_iterations=1` 等价 CASP14 的非迭代过程，注释推荐 20 覆盖 >95% 坏例（`relax.py:45`），run_alphafold 折中取 3。
- **违规残基转排除集**而非加大惩罚：冲突处往往是网络高置信的错误，硬约束只会锁死冲突，解除约束让力场化学势接管（`amber_minimize.py:520`）。
- **训练损失代码复用为质检器**：violation 定义与训练期 `structural_violation_loss` 同源，"训练惩罚什么、relax 修什么"口径一致（`amber_minimize.py:353`）。
- **stiffness 调和势折中**：太软整体漂移、太硬违规修不掉，10.0 kcal/mol/Å² 是经验值。
- **清洗产物要校验**：`_check_cleaned_atoms` 断言 pdbfixer 没动已有原子坐标（`amber_minimize.py:123`），防第三方工具静默篡改。

## ⑥ 新人提示

两个迭代参数别混：`max_iterations` 是单轮 L-BFGS 内层步数（0=不设限），`max_outer_iterations` 是 violation 驱动的外层轮数（`amber_minimize.py:472` vs `469`）。常见坑：(1) relax 需 OpenMM+pdbfixer 额外依赖，`use_gpu_relax` 打开时走 CUDA platform（`amber_minimize.py:100`）；(2) 输出 PDB 的氢是 Amber 摆的、重原子坐标微调过，但 B 因子列仍是 pLDDT，下游别当温度因子用；(3) `models_to_relax=none` 时 `relaxed_*.pdb` 不产出但 `unrelaxed_*.pdb`/`ranked_*.pdb` 照常，排查"没有 relax 文件"先查这个 flag；(4) 单残基链会被静默删除（`cleanup.py:111`），多聚体输入里短肽链会消失，需对照 `alterations_info` 日志。
