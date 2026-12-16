# explain 05：Face_Enhancement/models/networks/generator.py —— GPPFM 生成器

## 角色定位
人脸增强线的发电机组：`SPADEGenerator` 是 GPPFM（Guided Progressive Face Module 思路）的生成器，把"逐部位语义 label + 破损人脸"两个输入渐进解码成修复人脸。`Pix2PixHDGenerator`（`:231`）是同文件的 pix2pixHD 风格对照基线，主线不用。

## 内部结构
- `:14` `class SPADEGenerator(BaseNetwork)`。
- `:47-75` 构造期按 `opt.injection_layer` 逐层决定哪些 `SPADEResnetBlock` 注入 parsing map：`"all"` 或 `"1"`~`"6"`——**语义不是每层都喂**，这是 GPPFM 相对 SPADE 原版的关键改动。
- `:90` `compute_latent_vector_size`：由 `num_upsampling_layers`（normal/more/most→5/6/7 层上采样）推隐空间尺寸 sw/sh。
- `:105` `forward(input, degraded_image, z=None)`：
  - `:109-118` 入口双路——`use_vae=True` 时从 `torch.randn` 采样 z 过 fc；否则把语义图（或 `no_parsing_map` 时的破损图）下采样后过 fc；
  - `:120-138` 生成链 `head_0 → up → G_middle_0 → (up) → G_middle_1 → up_0..up_3 (→up_4)`，每个 SPADEResnetBlock 同时吃 x、seg、degraded_image 三路；
  - `:140-142` `conv_img + leaky_relu + tanh` 出 `[-1,1]` 图像。

## 外部连接
由 `networks/__init__.py` 的 `find_network_using_name`/`define_G` 按字符串 `opt.netG="spade"` 反射实例化；构件依赖 `normalization.py:49` `SPADE`（`:78-79` mlp_gamma/mlp_beta 双卷积、`:81` `forward(x, segmap, degraded_image)` 三路签名、`:98` `normalized*(1+gamma)+beta`）与 `architecture.py:SPADEResnetBlock` 三变体（含不注入语义的 non_spade 版）；被 `pix2pix_model.py` 总装进 GPPFM，权重从 checkpoints/FaceSR_256（HR 线 FaceSR_512）载入。

## 数据流
推理：对齐脸（+可选 CelebAMask-HQ 风格 19 部位合成 label）→ SPADE 渐进解码 → 修复脸（`test_face.py:36` `mode="inference"`，`(生成图+1)/2` 反归一化落盘到 each_img）。训练：再加 real_image 与多尺度判别器对抗。**注意 run.py 主线 Stage3 显式传 `--no_parsing_map`（`run.py:154-164`）且 label 目录是 `"./"` 占位——生产路径走 degraded 图入口，parsing 注入实际关闭**。

## 设计决策
- SPADE 归一化（语义逐像素调制特征统计）天然适合"部位级先验"：皮肤/头发/眼睛各部位修复强度不同，语义图就是控制信号——但主线推理选择关掉它，只用破损图自引导（GPPFM 的"progressive guided"），语义注入留给有标签的实验路径。
- `injection_layer` 选择性注入（`:47-75`）：可逐层决定哪些 SPADEResnetBlock 吃语义、哪些用 non_spade 退化版——省算力且避免语义过强导致的过平滑。
- 生成链每个块同时接收 degraded_image：修复而非凭空生成，身份保持靠这条路。
- `tanh` 出口（`:142`）配 `[-1,1]` 训练分布，与 tensor2im 的反归一化约定锁死。

## 新人提示
- `opt.num_upsampling_layers` 决定输出分辨率档位（normal/more/most），与 checkpoint 绑定，乱改会权重形状不匹配。
- 想开语义注入：去掉 `--no_parsing_map` 并准备真 parsing label 目录（FaceTestDataset 的 19 部位合成逻辑在 `Face_Enhancement/data/face_dataset.py:11`）。
- 本文件与 SPADE 上游高度同源但已分叉（injection_layer/degraded 三路输入/no_parsing_map），对照上游读时以本仓为准。
