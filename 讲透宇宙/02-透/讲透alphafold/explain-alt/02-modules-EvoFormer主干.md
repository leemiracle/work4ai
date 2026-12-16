# 02 · alphafold/model/modules.py：EvoFormer 主干

## 角色定位

AlphaFold2 的招牌架构所在（2340 行，单聚体线网络本体）。EvoFormer 同时在 MSA 轴与残基对（pair）轴传递信息，用三角更新显式编码几何一致性先验，最后接模板旁路与五个输出头。论文 Suppl. Alg. 6-18 的代码对应物几乎全部在此文件。

## 内部结构

按依赖自底向上：基础件 `Transition`（`modules.py:515`）、`Attention`（`modules.py:579`，带门控与零初始化输出投影）、`GlobalAttention`（`modules.py:686`）。MSA 轴三个注意力：`MSARowAttentionWithPairBias`（`modules.py:795`，行注意力用 pair 表示当 bias——MSA 与 pair 两轴的第一次耦合）、`MSAColumnAttention`（`modules.py:858`）、`MSAColumnGlobalAttention`（`modules.py:910`）。pair 轴三角对：`TriangleMultiplication`（`modules.py:1358`，出边/入边乘法）与 `TriangleAttention`（`modules.py:963`，三角行/列注意力）——"三角形两边之和约束第三边"的可学习实现。`OuterProductMean`（`modules.py:1600`）把 MSA 外积均值压进 pair 轴。组装层：`EvoformerIteration`（`modules.py:1751`）单块，`EmbeddingsAndEvoformer`（`modules.py:1904`）堆叠 48 块（`layer_stack.py:212` 提供每层独立参数的 lax.scan 复用）；`TemplateEmbedding`（`modules.py:2258`）模板 pair 旁路。五个头：Distogram（`modules.py:1519`）、PredictedLDDT（`modules.py:1079`）、PredictedAlignedError（`modules.py:1181`）、MaskedMsa（`modules.py:1027`）、ExperimentallyResolved（`modules.py:1284`）。顶层壳：`AlphaFoldIteration`（`modules.py:134`）单次前向，`AlphaFold`（`modules.py:289`）外加 ensemble 循环。

## 外部连接

依赖 `common_modules.py` 的 Linear/LayerNorm（fan-in 缩放初始化）做最底层积木；pair 轴输出喂给 `folding.py` 结构模块；config 来自 `config.py:779` 的 Evoformer dataclass；大蛋白内存控制依赖 `mapping.py` 的 sharded_map/inference_subbatch。多聚体不走此文件——对应物在 `modules_multimer.py`（加 MSA 聚类特征与链感知注意力 mask）。

## 数据流

输入 batch 含 MSA one-hot、pair 表示初始化（相对位置编码）、模板通道。`AlphaFold.__call__` 循环 ensemble → `AlphaFoldIteration` 先 `EmbeddingsAndEvoformer`：线性嵌入→48× EvoformerIteration（MSA 行/列注意力+外积均值+三角乘法/注意力+Transition）→输出 single/pair 表示 → five heads 各取所需（distogram 头吃 pair，pLDDT/pAE 吃 single，masked MSA 头吃 MSA 轴）。ret dict 携带全部头输出与中间量供损失与置信度计算。

## 设计决策

- **三角更新是全文核心先验**：刚体结构里三点距离满足三角不等式，TriangleMultiplication/Attention 让网络在 pair 表示上显式可学这一约束，消融显示去掉后精度大幅掉。
- **MSA 与 pair 双轴耦合尽早发生**（RowAttentionWithPairBias 每块都做），信息不等待最终汇聚。
- **dropout 统一走 `dropout_wrapper`**（`modules.py:66`），推理态 `is_training=False` 直接旁路，保证 eval 确定性。
- **48 块同构异参**：layer_stack 机制让代码写一次、参数每层独立，兼顾复用与容量。

## 新人提示

先读 `AlphaFoldIteration.__call__`（`modules.py:150`）把主干走通，再下钻单块 `EvoformerIteration`。张量 shape 混沌点：MSA 轴 `[seq, res]` 与 pair 轴 `[res, res]` 的 mask 各自独立，打印 shape 先确认轴序。调通道数/块数去 `config.py` 的 Evoformer 段，别改代码。三角注意力是显存大户，长序列 OOM 时看 `config.model.num_recycle` 与 subbatch 设置（`mapping.py:224`）。此文件的 *_test 断言数值快照，改任何初始化都会翻测试。
