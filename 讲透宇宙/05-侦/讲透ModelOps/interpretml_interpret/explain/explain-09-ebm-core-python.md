# explain-09 · EBM 核心 Python 层：boost 编排、压缩数据集与模型后处理

> 覆盖图谱层 11（EBM核心Python层，17 文件）：`glassbox/_ebm_core/{__init__.py,_bin.py,_boost.py,_callbacks.py,_compressed_dataset.py,_excel.py,_json.py,_measure_interactions.py,_merge_ebms.py,_multiclass.py,_preprocessor.py,_rank_interactions.py,_shared_dataset.py,_tensor.py,_utils.py}` 与 `_research/{__init__.py,_group_importance.py}`。

## 1 角色定位

`_ebm_core/` 是 `BaseEBM`（explain-08）甩出来的「纯函数车间」：训练编排（`_boost.py`）、数据集压缩（`_compressed_dataset.py`/`_shared_dataset.py`）、推理查表（`_bin.py`）、交互检测（`_measure_interactions.py`/`_rank_interactions.py`）、模型融合（`_merge_ebms.py`）、导入导出（`_json.py`/`_excel.py`）、多分类净化（`_multiclass.py`）。它与 `_ebm.py` 的分界：**有状态的方法在类里，无状态的算法在这里**——这里几乎所有顶层函数都接收 plain 数据返回 plain 数据，可单测可复用。

## 2 内部结构

**训练编排 `_boost.py`（462 行）**——现读完整 ctypes 调用链：`:13` `from ...utils._native import Booster, Native`（注意是 `Booster` 包装类，不是裸函数）；`:29` `def boost(` 主函数；`:66` 组装 `create_booster_flags`；`:98-110` `with Booster(...)` 上下文管理器创建 C 训练器；`:152` `native.extract_nominals(dataset)` 取类别特征位图；`:192` `native.shuffle(rng, random_cyclic_ordering)` 打乱 term 顺序；`:112-131` 截距轮：`booster.generate_term_update` → `get_term_update` → `apply_term_update`；`:275` 主循环逐 term `generate_term_update`；`:316` gainkey 用 `native.generate_seed(rng)` 决胜平局；`:321-333` `get_term_update`/`set_term_update`/`get_term_update_splits` 读取与回写更新；`:340` DP 分支 `native.generate_gaussian_random` 产噪声、`:355` `native.safe_sum` 聚合、`:366` `set_term_update` 注入带噪更新；`:371` `apply_term_update` 返回当轮验证 metric 供早停；`:456`/`:458` `get_best_model()`/`get_current_model()` 收割最优快照。`:20` `load_shared_memory` 支持跨进程共享数据集内存。

**分箱与推理**：`_preprocessor.py:73` `EBMPreprocessor`（sklearn 风格 transformer）、`:35` `_cut_continuous`、`:556` `construct_bins`（编排 C 侧 Cut* 四函数）。`_compressed_dataset.py:15` `bin_native`（把离散化数据压进 C 布局）、`:180` `bin_native_by_dimension`；`_shared_dataset.py:7` `class SharedDataset(AbstractContextManager)`（跨 bag 共享数据集的上下文——`_boost.py:20` 的 `load_shared_memory` 与它配合，让多进程 bagging 不必复制数据）。`_bin.py:38` `eval_terms`（按 term 查 bin 分）、`:200` `ebm_predict_scores`、`:236` `ebm_eval_terms`、`:265` `make_bin_weights`——预测热路径全在这四个函数里，纯查表零矩阵运算，这是 EBM 推理快于树模型的根本原因。`_tensor.py:12` `trim_tensor`（裁掉全零边缘 bin）、`:69` `restore_missing_value_zeros`（缺失值 bin 的分数回填零位——缺失值在 EBM 里有自己的 bin，trim 后需恢复语义）。

**回调协议**：`_callbacks.py:9` `class CallbackAction(Enum)` 定义 fit 期间可挂钩的动作点（每轮/每 bag 边界），`:31` `_coerce_callback_action` 把用户传入的字符串/可调用统一成标准形态——`BaseEBM.fit` 的 `bags` 参数（explain-08）承担分阶段语义、CallbackAction 承担观察语义，两者正交：前者改变训练数据划分，后者只旁路读取。

**交互与融合**：`_measure_interactions.py:34` `measure_interactions`（调 C `CalcInteractionStrength`）、`_rank_interactions.py:21` `rank_interactions`（FAST 风格贪心配对搜索的 Python 侧——「FAST」指 Forward-Additive Selection Tree 式的逐步选交互策略，不是速度含义）。`_merge_ebms.py:23` `_harmonize_tensor`（分箱不同的 EBM 如何对齐张量）、`:312` `merge_ebms`（联邦合并入口，`glassbox/__init__.py:15` 导出）。

**后处理与导出**：`_utils.py:150` `process_bag_terms`（bag 内平均）、`:200` `process_terms`（跨 bag 加权）、`:233` `generate_term_names`、`:354` `make_bag`（外层 bag 划分，训练/验证语义在此——与 `_ebm.py:549-557` 的 bags docstring 构成同一语义的两侧描述）。`_multiclass.py:9` `multiclass_postprocess_RESTORE_THIS`（76 行单函数文件，名字即状态——多分类后处理被标记待恢复）。`_json.py:55` `_to_json_inner`、`:330` `to_jsonable`（`_ebm.py:2052` `to_json` 的实现层）、`:400` `UNTESTED_dejsonify_lists` / `:414` `UNTESTED_dejsonify_item` / `:424` `UNTESTED_from_jsonable`（反向导入全 UNTESTED）。`_excel.py:1877` `class ExportableEBMModel`、`:2049` `generate_overview` / `:2059` `generate_variables` / `:2069` `generate_evaluation`（三个 sheet 的内容工厂：总览/变量/评估）、`:2079` `UNTESTED_to_excel_exportable`（2107 行文件的导出面板）。`_callbacks.py:9` `class CallbackAction(Enum)`、`:31` `_coerce_callback_action`（fit 期间回调协议）。**JSON 与 Excel 两条导出线的关系**：`to_jsonable` 产出的是「可 json.dumps 的纯结构」（给 web/前端与语言间交换），`ExportableEBMModel` 产出的是「面向人类的表格语义」（给分析师）——前者契约稳定、后者随排版演进，所以测试投入也不同：前者有 round-trip 测试路径（尽管 import 侧 UNTESTED），后者几乎全靠手工验收。

**研究区**：`_research/_group_importance.py:14` `compute_group_importance`——把若干 term 打包成组算组重要性（研究性功能，`_research/__init__.py` 仅版权行，与 `_ebm_core/__init__.py:1` 一样无导出）。

## 3 外部连接

- 上游：`_ebm.py:538` `fit` 调 `boost`（`_boost.py:29`）与 `construct_bins`（`_preprocessor.py:556`）；`explain_local`/`_predict_score` 走 `_bin.py` 查表。
- 下游：`Booster`/`Native`（`utils/_native.py:27`）是唯一 C 出口；`load_shared_memory`（`:20`）依赖 Python `multiprocessing.shared_memory`。
- 横向：`_measure_interactions` 产出的 pair 分数喂 `_ebm.py` 的 interactions 参数；`merge_ebms` 支撑联邦场景；`_utils.py:354` `make_bag` 消费 `utils/_seed.py:40` `increment_seed`。

## 4 数据流

`boost`（`:29`）主循环现读归纳：每个外层 bag 一个 `Booster` 上下文（`:98`）→ 先 boost 截距（`:112-131`）→ 按随机 cyclic 顺序（`:192`）逐 term `generate_term_update`（`:275`）→ 正常路径直接 `apply_term_update`（`:371`）记 metric；DP 路径先取更新张量（`:321-333`）、注入 Gaussian 噪声（`:340-366`）再 apply → 每 N 轮查 metric 无改善则早停，最终 `get_best_model`（`:456`）取最优快照 → 各 bag 的 term 张量经 `process_bag_terms`（`_utils.py:150`）与 `process_terms`（`:200`）平均成最终模型；`trim_tensor`（`_tensor.py:12`）裁边、`restore_missing_value_zeros`（`:69`）补缺失值零位。另两条周边流：交互检测流——`measure_interactions`（`_measure_interactions.py:34`）对候选特征对调 C `CalcInteractionStrength`，产出的分数表交 `rank_interactions`（`_rank_interactions.py:21`）做 FAST 风格的贪心配对搜索（含前向选对与剔除）；融合流——`merge_ebms`（`_merge_ebms.py:312`）先 `_harmonize_tensor`（`:23`）把分箱不一致的各方对齐到公共 bin 网，再按权重平均张量与截距，输出单个可用 EBM（联邦/集成场景的入口，`glassbox/__init__.py:15` 导出）。

## 5 设计决策

1. **Booster 上下文管理器包住 C 生命周期**：`with Booster(...)`（`_boost.py:98`）保证异常路径也 `FreeBooster`——把 C 侧手工引用计数（explain-02）在 Python 侧用 RAII 化解。
2. **训练随机性全部经 C RNG**：gainkey 决胜（`:316`）、shuffle（`:192`）、DP 噪声（`:340`）都走 `native` 的 RNG 函数——保证同 seed 跨平台复现（呼应 explain-05 的确定性 RNG）。
3. **DP 注入点在「更新张量回写前」**：`:340-366` 在 `get_term_update` 与 `set_term_update` 之间插噪声——对 C 侧完全透明，不需要 C 代码感知 DP。
4. **命名即警示**：`multiclass_postprocess_RESTORE_THIS`（`_multiclass.py:9`）、三个 `UNTESTED_*`（`_json.py:400-424`）、`UNTESTED_to_excel_exportable`（`_excel.py:2079`）——作者直接把测试状态写进符号名，调用前自担风险。
5. **merge 的难点抽象成 `_harmonize_tensor`**（`_merge_ebms.py:23`）：各模型分箱不同时先对齐张量再融合——联邦合并的正确性瓶颈显式化成一个函数。
6. **交互检测与训练共享 C 设施但分道编排**：`measure_interactions`（`_measure_interactions.py:34`）与 `boost` 都消费同一个 `Native` 单例（`utils/_native.py:107`）与同一套已压缩数据集，但前者只调 `CalcInteractionStrength` 族、后者走 Booster 生命周期——Python 侧用「编排器分文件」维持两条线清晰，而不是塞进一个 god function。

## 6 新人提示

- 读 `boost` 别顺读：先 `:29` 签名、`:98` 上下文、`:275` 主循环、`:371` 早停、`:456` 收割，五个锚点拎骨架；`:340-366` 只在 DP 模式走到。
- `_shared_dataset.py:7` 的跨进程共享依赖 `multiprocessing.shared_memory`——Windows 上子进程 spawn 模式的序列化行为与 Linux fork 不同，跨平台联邦测试要两边都跑。
- `bin_native`（`_compressed_dataset.py:15`）输出的字节数就是 `estimate_mem`（`_ebm.py:1778`）里数据集项的主体——内存不够先减 bin 数再减样本，前者线性后者占大头。
- `make_bag`（`_utils.py:354`）的 +1/-1/0 语义与 `_ebm.py:552-555` docstring 互为权威定义，改一处查另一处。
- JSON 导入功能（`UNTESTED_from_jsonable`）没回归测试护体——用它做 round-trip 前先写对拍脚本。
- `trim_tensor` 会改变 bin 数量——导出模型再导入后 shape 不一致先想到这里。
- `_research/` 是沙盒区：`compute_group_importance`（`:14`）不在任何 `__init__` 导出里，用前显式 import。
- 推理性能问题先确认走的是 `ebm_predict_scores`（`_bin.py:200`）批式路径——逐样本调 `predict` 会反复进 `eval_terms`（`:38`）的 Python 循环，差一个数量级。
- `SharedDataset`（`_shared_dataset.py:7`）是上下文管理器——忘记 `with` 直接持有会在子进程退出时报 shared memory 泄漏警告，POSIX 下还可能留下 /dev/shm 残件。
- 多分类训练结果可疑时先查 `_multiclass.py:9` 的状态：函数名 `multiclass_postprocess_RESTORE_THIS` 表明后处理曾整体摘除待恢复，当前多分类质量依赖 `_boost.py` 内的即时处理路径。
- `generate_term_names`（`_utils.py:233`）决定 explain 页面里 term 的显示名——特征改名后旧模型 pickle 反序列化的名字不会跟着变，导出报告前重新生成一次。
- `_rank_interactions.py:21` 的「FAST」是配对搜索策略名不是性能词——别在 profile 里找名为 fast 的代码路径。
- `merge_ebms`（`_merge_ebms.py:312`）各方不必同分箱——`_harmonize_tensor`（`:23`）会插值对齐；但 bin 数差太大的两模型合并会显著模糊边界，联邦场景尽量统一 `max_bins`。
- `_excel.py:2049-2069` 三个 generate_* 是 Excel 三个 sheet 的内容工厂，加自定义 sheet 时仿它们的签名（拿模型出 DataFrame）最省事。
