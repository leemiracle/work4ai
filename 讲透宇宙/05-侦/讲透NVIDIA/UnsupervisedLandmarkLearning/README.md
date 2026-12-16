# 讲透 UnsupervisedLandmarkLearning（NVIDIA）

> NVIDIA ULL——**无监督关键点发现官方实现（arXiv:2001.09518）**：PartFactorizedModel 核心（架构灵感 arXiv:1903.06946）+SPADE 生成器/归一化（NVlabs 移植）+PatchGAN 判别器+VGG19 感知损失+BBCPose 数据集+TPSWarp 增强→线性回归到监督关键点评测链。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-18 | 仓内 `.understand-anything/knowledge-graph.json`：**76n/94e/4 层/8 步 tour**，双 validate 0/0，fingerprints 23@a777bea9 |
| README（自含小仓口径） | ✅ 2026-11-18 | 本文件（23 文件小仓，从简先例） |

## 甄别精选（源码级实证）

1. **PerceptualLoss 基类引用未定义的 self.L1Loss**；run_visualization 死引用 plot_offsets
2. **use_identity_covariance 实参误接 use_fixed_covar 形参**（语义反转）
3. **bbc_pose 'val'/'validation' 口径不一致**致 val_frac 永不生效
4. 三大血统：SPADE（NVlabs）/pix2pixHD（PatchGAN）/PartFactorized（自研）
5. InputType 双形态：KeyFrameExtractor 唯一 FOLDER 其余 MANIFEST（TAI 仓同源组件）
6. apex 子模块声明；docker nvcr pytorch:19.05-py3 时代钉版

## 分层速览（4 层，23 文件节点）

治理环境(5) → 配置与数据(5) → 模型群(9) → 训练评测工具(9)

*2026-11-18 · cuda-stack-第七轮会话（舰队 · 四仓 X）*
