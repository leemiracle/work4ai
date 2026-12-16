# explain 02：Global/models/mapping_model.py —— 三域翻译总装

## 角色定位
论文核心"triple domain translation"的落地点：域 A（合成退化老照片）与域 B（相对干净的老照片域）各有一个 VAE，两者潜空间之间架一个可训练的 mapping 网络。推理时破损图走 A 的编码器 → mapping 搬运 → B 的解码器，得到干净图。本文件同时装着总装模型与三个 mapping 变体。

## 内部结构
- `mapping_model.py:18` `Mapping_Model`：纯卷积变体（上采样 4 倍→ResnetBlock 堆→下采样回 64 通道），`Quality_restore` 档用它。
- `:60` `Pix2PixHDModel_Mapping`（287 行）：`initialize` 里 `:88/97` 用 `networks.GlobalGenerator_DCDCv2` 建 netG_A/netG_B 两个 VAE，`:109-123` 按 HR/mask 开关三选一建 mapping（`Mapping_Model_with_mask_2`/`Mapping_Model_with_mask` 来自 NonLocal_feature_mapping_model.py，`Mapping_Model` 在本文件），`:130` 权重初始化。
- 权重装配（`:133-142`）：`:137` `load_pretrainA`、`:138` `load_pretrainB` 载入两域 VAE，`:139-142` 双循环 `param.requires_grad = False` 冻结——**训练只动 mapping 网络**。
- `:248` `forward(label, inst, image, feat, pair, infer, ...)`：训练总入口。`:253` netG_A 编码（`flow='enc'`）→ `:258/260` mapping 前向（`NL_use_mask` 时多喂 inst mask）→ `:262` netG_B 解码（`flow='dec'`）出 fake_image；`:264` 真图也过 netG_B 编码取 image_feat。
- 损失栈（`:266-311`）：`:268` 潜空间 L2（`criterionFeat_feat × l2_feat`）约束映射后特征贴近真图特征；`:270-283` `feat_gan` 开关二选一——潜空间判别（mapping 输出 vs 真图特征）或图像空间判别（fake vs real，`pair=False` 时用 last_label/last_image 历史）；`:286-292` GAN 特征匹配（多尺度加权）；`:296-298` VGG 感知损失；`:303-304` 可选 Smooth_L1。
- `:325` `inference(label, inst)`：编码→mapping→解码三步，无损失计算。
- `:350` `Mapping_Model.forward` 与 `InferenceModel` 推理包装。

## 外部连接
上游权重由 `train_domain_A.py`/`train_domain_B.py` 产出（本模型消费）；`train_mapping.py` 用它训练、`Global/test.py` 用 `InferenceModel` 路径推理；网络构件来自 `networks.py` 的工厂与非局部块；`discriminate` 用 ImagePool 历史缓冲稳定判别器。

## 数据流
训练：配对样本（PairOldPhotos，可选带洞）→ A 编码 + B 编码 → mapping 对齐 → 潜空间 L2 + GAN/特征匹配/VGG 多头约束。推理：单图 → A 编码器（64 通道潜码）→ mapping → B 解码器 → `[-1,1]` 张量 → tensor2im 出图。

## 设计决策
- 潜空间映射而非像素域翻译：两个 VAE 冻结后训练参数量骤减，且两域的语义结构由各自 VAE 保证——这是论文相对 pix2pixHD 直翻的关键增量。
- 潜空间 L2 是第一监督力（`:268`）：比 GAN 更直接地把 mapping 拉向"真图特征位置"，GAN 只负责细节分布。
- 划痕信息以 mask 形式进 `Mapping_Model_with_mask` 的非局部块（`networks.py:401` `NonLocalBlock2D_with_mask_Res`）：检测线与修复线在这里正式握手。
- HR 档换 `Mapping_Model_with_mask_2`（Patch_Attention_4，`networks.py:621`）：大图上全局非局部块算不起，退到多尺度 Patch 级注意力。
- `label_feat.detach()`（`:253/258`）：编码器梯度不回流，与冻结权重策略一致。

## 新人提示
- 想看"修复到底发生了什么"，盯 `:325` `inference` 的三步即可；中间张量都在潜空间（64 通道）。
- 冻结逻辑在 initialize 里一次完成（`:139-142`），训练脚本里不会再 freeze——排查"为什么 VAE 不更新"先看这里。
- `forward` 的 `pair` 参数控制是否用配对监督（VGG/GAN_Feat 在 `pair=False` 时置零，`:292/298`），`train_mapping.py` 对带洞/不带洞数据集有不同传参。
