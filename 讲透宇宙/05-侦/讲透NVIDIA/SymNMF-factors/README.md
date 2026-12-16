# 讲透 SymNMF-factors（NVIDIA）

> NVIDIA SymNMF-factors——**量化因子协方差阵的非负矩阵分解库**：AdaptGrow 求解器族（`_core` 数值内核状态机：迹恒等式省一次 A@H+投影梯度 / AdaGrad phi=1 全批量 vs Block-SVRG phi<1 随机爬行 / 谱探针定 phi_0）+corr（Ghita 线性构造）与 TPDM（Pareto 重尾）双矩阵模型+分布式行分片+主演示 notebook 9 步滚动窗。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-17 | 仓内 `.understand-anything/knowledge-graph.json`：**136n/251e/6 层/10 步 tour**，双 validate 0/0，fingerprints 45@f58e6752 |
| README（自含小仓口径） | ✅ 2026-11-17 | 本文件（45 文件小仓，从简先例） |

## 甄别精选（源码级实证）

1. **AST 重扫净收益 6 条边**：全部为函数体内延迟 import 或 `from . import` 形态（scanner 静态表盲区，与 Gymnasium 轮互证）；notebook cell 内 import 人工补 3 条（静态扫描对 ipynb 全盲）
2. `_normalise_unit_diagonal` 死导入（corr L36）；`spherical_kmeans_distributed` 是显式 NotImplementedError 存根；AdaGrow 仅为向后兼容别名
3. CONTRIBUTING 禁止添加金融策略/因子定义（合规红线入档）
4. 迹恒等式省一次 A@H 的内核优化；谱探针（n≤crossover_n 或谱隙分流）；Block-SVRG 饱和爬行控制器
5. 分布式=行分片+H 复制+NCCL all_gather；Slurm 16 节点×4 GPU 模板
6. 测试三层：CPU 必跑+GPU 精度选入（FP32 对比）+分布式冒烟

## 分层速览（6 层，45 文件节点）

治理社区(10) → 求解器内核(5) → 矩阵构造与 I/O(9) → scripts(6) → docs+notebook(5) → 测试+配置(9)

*2026-11-17 · cuda-stack-第七轮会话（舰队 · 三连 IX）*
