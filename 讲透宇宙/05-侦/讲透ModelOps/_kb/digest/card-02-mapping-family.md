---
unit: card-02-mapping-family
title: 02 · Mapping 族：参数与表征空间的映射、缝合与对齐（深研卡）
type: card
source: research/02-mapping-family.md
level: 前沿
topics: [模型缝合, 网络态射, 超网络, re-basin, 潜空间反演, 表征对齐, CKA, 任务向量, mapping network 消歧, 模型合并前置]
related: [card-01b-compress-merge-context, card-03-understanding, unit-vec2vec, unit-git-re-basin, unit-sn-net]
---
# Mapping 族六支（hyper/morphism/stitch/rebasin/latent/align）消歧与对齐层级深研卡
回答「当映射对象不是数据而是模型自身时，映射怎么设计」：权重生成／结构变形／层缝合／重基准／潜空间反演／表征互译。34 行全景＋32 条 arXiv abs 核实（2026-11-28）。

## 根本价值
以「一个模型=一个坐标系，映射让两个坐标系可互译」为公分母组织六支；「mapping network」四义消歧与 E1/E2 两条重磅勘误是跨库引用前必过的闸；对齐层级「结构→参数→表征」主线直接对接 01b 合并栈。

## 关键结论
- 「mapping network」四义钉死：A=StyleGAN 的 z→w（G_mapping，latent 支原义）；B=超网络 z→θ 权重生成（Ha 1609.09106）；C=本机讲透mapping-networks 单元（同名异物，实属义 B 概念域）；D=weight matching 神经元匹配（rebasin 用法）（L30-42）
- E1 重磅勘误：讲透mapping-networks 组索引 README 三处全错——arXiv 2602.19134 非 Apple（实为 NIT Rourkela）、非图→度量嵌入（实为 z→θ 权重生成）、非官方实现（第三方复现）；该行已由主会话 2026-11-28 改正（L9、L304）
- 活跃前沿在 rebasin 与 align 两端：2025 五连发（TransFusion→Retrofitting→HYMA→vec2vec→mini-vec2vec，ID 见 L328-366）；morphism/latent 两支工具仓全部停在 2016-2024，hyper 支只剩 Ludwig 与 HYMA 仍有推送（L10）
- 无官方仓 12 行（拆 14 项）逐一有结论：论文实存无仓 5（Network Morphism/MorphNet/HyperNAS/Firefly/Grafting）；在别的大仓 3（Q-Former→LAVIS、LLaVA Projector→LLaVA、Retiarii→NNI）；方法论无独立仓 2（Model Stitching、CKA）；捏造疑似 2；未能核实 2（名单见 L366）（L11）
- 归类判定：goombalab/hnet 不属 hyper 支（2507.07955 动态分块序列模型，grep hypernetwork 全仓 0 命中）；ludwig 的 HyperNetworkCombiner 属 hyper 支（Ha 范式生产级落地，combiners.py:1360）（L12、L123、L127）
- 承接主线：对齐层级从结构（CKA/stitch）→参数（OT 1910.05653→置换 2209.04836→任务向量 2505.22697）→表征（2505.12540→2510.02348）逐级上移；rebasin 是 01b 合并栈「坐标系已同」假设掉的前置步（L13、L202-204）
- OT Fusion（1910.05653，2019-10）先于 Git Re-Basin（2209.04836，2022-09），是同一对齐问题松弛谱系两端：软传输 vs 置换规范形式（L202）
- latent 支第一性约束＝反演-可编辑性权衡（e4e 主题：W 近重建好但编辑僵、W+ 反之）；8 仓全停 2021-2024，图像编辑动能已迁扩散模型，价值转为方法论遗产（L236、L255、L325）
- align 支两层：度量层 CKA（度量非系统、无独立仓）＋映射层——有配对（Q-Former 压缩式 vs LLaVA Projector 直通式）、免配对（vec2vec 对抗互译→mini-vec2vec 线性映射数个量级提速）；LAVIS 已归档，Q-Former 实现应取 HF transformers 侧（L273、L288）
- LLM 级 re-basin 仍是空白：现役证据止于 CLIP/ViT-B 与 SD UNet 级，7B+ 置换匹配成本与激活显存是硬障碍（⚡）（L324）
- 记忆 ID 陷阱实例：OT Fusion 常被误记的 1910.04160 实为引力物理论文，正确 ID 1910.05653（L312）

## 去哪查
- L1-5 头部：核实口径＋审收记录
- L7-13 §0 结论速览：5 条
- L15-67 §1 问题地图：六支定义＋四义消歧＋族接口
- L69-106 全景表：34 行仓清单
- L108-139 §2 hyper 支：Ha 谱系＋四仓横评＋hnet 判定＋选型
- L141-167 §3 morphism 支：Net2Net/MorphNet 谱系＋NNI 归档判定
- L169-196 §4 stitch 支：StitchNet→SN-Net→HYMA 承接链＋批判
- L198-230 §5 rebasin 支：OT→Git Re-Basin 顺序钉死＋2025 续作
- L232-267 §6 latent 支：StyleGAN 谱系＋反演三连＋编辑三线
- L269-298 §7 align 支：CKA＋配对/免配对映射层
- L300-317 §8 与原清单的勘误
- L319-326 §9 开放问题与趋势
- L328-366 §10 引用清单：32 条 arXiv abs 核实
- L368-376 §11 下一步
- L378-385 §12 〔图谱补核〕：三仓源码级实证

## 何时来查
- 问「两个模型能不能直接合并/缝合/互译」→ 先读 L17-28 六支定义，再读对应支横评与选型表
- 问「mapping network 是什么/讲透mapping-networks 单元对不对」→ L30-42 四义消歧＋L304 勘误 E1
- 引用本族论文/仓前 → L300-317 勘误 14 条＋L366 待核说法
- 问「hnet 是不是超网络」「Ludwig 的 combiner 算不算」→ L127、L123 归类判定

## 局限与勘误
- 审收记录：主会话 2026-11-28 通过，内容级修正 9 处（SN-Net 四套变体目录非三套/CKA 记号/Ludwig 219 是行号/LLaVA projector 默认 linear 等）＋计数/记法修正 8 处；25 克隆仓 git status 全净（L5）
- E1/E2 重磅勘误：讲透mapping-networks README 三错（主会话已回写改正）；goombalab/hnet 视图 manual_adj 三错（L304-305）
- 未能核实项零容忍清单：vec2vec「ICLR 2025/Nasty CLIP 团队」、HyperNAS「川大/CVPR 2026」、Retrofitting「ICML 2026」（仅 README 自述）、MorphNet「ICML 2018」、H-embedding Hypernet/Polyhistor/NetMorph/Chunked Hypernetworks（L366）
- 「线性模式连通」强假设未被普遍证实：Git Re-Basin 自报告 weight matching 在 ResNet50/ImageNet 仍有明显 barrier（⚡）（L220）
- LLM 级 re-basin 空白、latent 支生态位迁移均为 ⚡ 推断（L324-325）
