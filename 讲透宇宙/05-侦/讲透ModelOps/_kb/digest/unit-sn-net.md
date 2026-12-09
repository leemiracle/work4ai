---
unit: unit-sn-net
title: SN-Net ONBOARDING（@c2dcf30）
type: audit
source: ../ziplab_sn-net/onboarding/ONBOARDING.md
level: 工程
topics: [可缝合神经网络, SN-Net, StitchingLayer, 锚网络切块, 教师蒸馏, 动态 FLOPs 切换, timm fork, 逐配置评测, 科研代码坑]
related: [card-02-mapping-family, unit-vec2vec, unit-git-re-basin]
---
# SN-Net：锚网络切块缝合、运行时换算力的官方实现图谱
《Stitchable Neural Networks》（CVPR 2023 Highlight）官方 PyTorch 实现的 understand 图谱单元。要做「一族 FLOPs/精度折中的子网络」「运行时切换计算图」类设计、或评估缝合式弹性推理时先读这里；四条实验线互相独立、21 条坑逐条带源码锚。

## 根本价值
解决「一个网络怎么按需换算力」：把预训练锚网络按 block 切开、切口插极简缝合层，运行时切换缝合位置即得不同 FLOPs/精度子网络。与量化/剪枝路线相比的独特之处是完全不改锚本体、只学切口映射，且最小二乘初始化让缝合层从「不破坏锚表征」的起点起步。

## 关键结论
- 定位：CVPR 2023 Highlight 论文《Stitchable Neural Networks》（arXiv 2302.06586，README.md:7）官方 PyTorch 实现（L7）；用极简缝合层（一个 nn.Linear 或 1x1 卷积）把前一锚的激活映射到后一锚表征空间、运行时 reset_stitch_id 切换缝合位置即得不同 FLOPs/精度折中的子网络（L7）；训练只花几十个 epoch 教师蒸馏（L7）。
- 四条实验线实现完全独立、互不 import（L9、L13）：stitching_deit（plain ViT）／swin／resnet_swin（内嵌 timm fork）／levit 四子目录（L9）；成熟度＝科研代码、全仓无单元测试（L9）。
- 初始化与训练：一个 batch（100 样本）对每对 block 边界特征解最小二乘 ps_inv、共享缝合层取权重平均（L28）；训练期 forward 每步随机采样缝合配置（L29）；损失＝基础 CE×(1-α)＋教师蒸馏×α（L29）。
- 评测：evaluate_snnet 逐配置 reset_stitch_id、FlopCountAnalysis 记 FLOPs、断点续评、逐行 JSON 追加写 stitches_res.txt（L30）。
- timm 双轨：resnet_swin 线内嵌 vendored fork、其余三线运行时解析到 pip timm 0.6.12（L57）；resnet_swin 靠脚本目录优先于 site-packages 吃到 fork——必须在 stitching_resnet_swin/ 下运行 train.py（L57）；fork 的 setup.py 包名就叫 timm、pip install 会顶替 pip timm 使其余线注册表变化，不要装（L74）。
- 环境坑：全仓唯一 requirements（4 行）不含 fvcore 与 timm 但三处直接 import，按它装跑不起来、以根 README 为准（L73、L81）；根 README 环境＝python 3.9＋torch 1.12.1+cu113＋timm 0.6.12（L71）。
- 高危坑：train.py:515 把 in_chans 拼写成 in_chanes、传 --in-chans 即 AttributeError（L83）；params.py 模块层 parse_args()、不带参数 import 即崩（L89）；单卡跑完第一个配置写结果时 model.module 直接 AttributeError（L92）；argparse type=bool 陷阱——传 --ls_init False 解析为 True、想关只能 --config JSON 覆盖（L90）。
- LeViT 线特有坑：no_weight_decay 返回从 deit 抄来的 {'pos_embed','cls_token'}、LeViT 根本没有这两个参数（L99）；块编址 stage_id*10 是结构常数、换 LeViT_128S 即错位（L100）。
- 设计取舍（源件标「推断」者为从代码/README 推断）：最小二乘初始化为冷启动快收敛、README 明说一百样本一个 batch 即可（L103）；分层学习率因锚已预训练、与缝合层最优步长差一个量级（L103）；CNN 线要 fork timm 推断是需在 stage 内插 forward_until/forward_from 接口、侵入模型定义（L103）。
- 运行门槛：所有训练都要 ImageNet-1k＋预训练权重＋GPU（L67）；README 训练命令需 8 卡 torch.distributed.launch（L62）。

## 去哪查
- L1-3 文首：图谱基座（348 节点/415 边/14 层/16 步 tour）
- L5-10 §1 这是什么项目：定位／四条线／成熟度
- L11-34 §2 五分钟架构：骨架流水线 mermaid＋建锚/配置/初始化/训练/评测
- L35-46 §3 目录地图：14 层归并五组、未入图文件提醒
- L47-58 §4 核心子系统深读：三份 SNNet 分叉／配置与 ls_init／训练策略／逐配置评测／timm fork 组织
- L59-68 §5 新人第一周路线：tour 16 步排 5 天＋四周环坑
- L69-76 §6 构建与测试：环境／requirements 缺依赖／fork 勿装
- L77-104 §7 设计哲学与坑：21 条坑清单＋设计取舍（最重要）
- L105-119 §8 深入索引：explain 七篇表格与图谱入口
- explain/ 7 篇（DeiT 缝合核心／DeiT 训练评测／fork 核心／ResNet-Swin 训练／Swin 线／Swin 数据与 DeiT 外围／LeViT 线）；图谱＝本地克隆 `.understand-anything/knowledge-graph.json`；另有 `repo-docs/`

## 何时来查
- 问「缝合式弹性推理怎么实现」→ 先读本 digest，再读 L7＋L28-30＋L49（三份实现分叉）
- 问「跑哪条线、环境怎么装」→ L71-74＋L62-67
- 问「哪些脚本会踩雷、为什么 CNN 线要 fork timm」→ L83-101＋L57/L103

## 局限与勘误
- 见单元 README：403 个行号锚全部界内（anchor_verify.py）；因四线文件名大量重名（main.py×5、snnet.py×4），裸文件名锚按章节所属线归位，主会话按主题定向回源码整行核对 100 余处全中；纠正 2 处（get_args_parser 归属线、fork 致谢锚行号）。
- 该仓 DeepWiki 未收录、走 repo-docs 兜底（见单元 README，源件 L3 亦载）。
- 源件自标可信度：设计取舍节「推断」标注（L103）；坑 10-21 标「新发现，任务书未提」（L90-101）。
