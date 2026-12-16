# 03 · channels_encoder.py — transmitter 主战场（959 行仓内最大文件）

## 角色定位
`shap_e/models/transmitter/channels_encoder.py` 是 Shap-E 第一阶段的实现主体：把多模态 3D 数据（点云+多视角渲染+相机位姿）编码成 latent 通道数组，并用**多轮 unroll** 的自蒸馏方式训练——这是论文相对朴素 autoencoder 的核心增益来源。它也是仓内最大的单文件（959 行），与姊妹篇 `pc_encoder.py`（向量输出版）共享设计但复杂度高一档。

## 内部结构
- **双骨干抽象**（:29/:101）：`TransformerChannelsEncoder` 与 `PerceiverChannelsEncoder`，各自定义 `encode_input`/`encode_latents` 钩子；
- **数据集迭代器**（:221）：`DatasetIterator` 对 CLIP 嵌入等外部数据集做 shuffle+分批，每轮 epoch 自动 reset——把「整个训练集的嵌入」作为 per-encoder 上下文喂进模型；
- **输入变体**（:265 起）：`PointCloudTransformerChannelsEncoder`（input_channels=6 的 xyz+rgb 投影）与 Perceiver 版（:501 `sample_pcl_fps` 最远点采样）、多视角版本；
- **unroll 机制**（:114-115/:194-196/:208）：`min_unrolls/max_unrolls` 配置，`get_n_unrolls` 每次训练步随机取轮数，循环内 encoder 的输出被 re-zip 回输入做下一轮编码——**模型在推理时自己生成训练目标**；
- **采样工具**（:916/:939）：`sample_pcl_fps`/`sample_fps` 模块级函数。

## 外部连接
上游三路：`load_or_create_multimodal_batch`（data_util.py:19）组装的 batch（点云+多视角+相机）；CLIP 嵌入经 `DatasetIterator` 进入（连接 generation/pretrained_clip.py:13 的 ImageCLIP）；配置经 `configs.py` 的 encoder 节。下游输出直接进 `LatentWarp`（bottleneck.py:23）与扩散训练。它实现的 `ChannelsEncoder` 契约来自同包 transmitter/base.py:82，与 `MultiviewTransformerEncoder`（multiview_encoder.py:16，向量版）形成两条平行线。

## 数据流
一次前向：`batch.points` [B,6,N] → input_proj 到 width 维 → transformer/perceiver 骨干（带 dataset 嵌入 cross-attention）→ 输出 token 序列 → 取 latent 通道数组 [B, n_ctx, d_latent]。**unroll 训练时**：首轮编码输出经 decoder 还原成新 batch（多视角重建），再喂回 encoder 编第二轮，循环 `n_unrolls` 次——encoder 被迫在「自己重建的数据」上保持编码稳定，等效于深层信息瓶颈。

## 设计决策
（1）**unroll 随机轮数**（:208-210 `torch.randint`）：每步随机 1..max_unrolls 轮，既练单轮也练多轮一致性，推理时只需一轮——训练深度与推理成本解耦，这是从循环一致性文献借来的技巧。
（2）**DatasetIterator 全量驻留**：整个数据集嵌入一次性放显存、按 batch 切片——对 80 万资产规模不可行，但对单 GPU 的子集训练是合理取舍；注意 `_shuffle` 用 `torch.gather` 原位重排（:221-260）。
（3）**Perceiver 用于 image 条件线**：`PerceiverChannelsEncoder` 的 latent token 做 query、数据嵌入做 key/value 的交叉注意力，参数量小于全自注意力——与 generation 包 perceiver.py:161 的选择一致。

## 新人提示
这个文件长但骨架清晰：先读 :29-100（Transformer 骨干的 `encode_input`/`encode_latents` 两个钩子），再跳 :185-220（`__call__`/unroll 循环），最后按需看输入变体。**易迷路点**：`PointCloudTransformerChannelsEncoder` 与 pc_encoder.py 的 `PointCloudTransformerEncoder` 名字几乎相同但输出形状不同（通道数组 vs 单向量），grep 时注意包路径。unroll 数值实验可用 `get_n_unrolls` 的分布（均匀 randint）复现。959 行里约三分之一是四个输入变体的排列组合，不要试图一次读完。
