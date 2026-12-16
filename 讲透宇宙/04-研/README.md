# 讲透宇宙 · 04-研 ——「讲透」产品线研究层组级索引

「讲透宇宙」五层（01-学 / 02-透 / 03-查 / 04-研 / 05-侦）中的研究层：**DeepSeek 技术谱系逐论文精读群**，20 项覆盖模型主线（LLM→MoE→V2→R1→V4）、数学与定理证明线（Math→Math-V2→Prover-V1.5→V2）、多模态线（VL→VL2→Janus）、代码线（Coder→Coder-V2）、训练方法线（ESFT/Engram/DSpark）与基础设施（3FS）。标准产物三件套——**README.md**：一句话定位+commit 锚+产物清单表；**paper/PAPER-DEEPREAD.md**：论文精读（统一结构：① 一句话主张→② 与前代差异总表→分节深挖，论断锚 `§节/Eq式/Table表` 与本地仓 `文件:行号` 双轨）；**deepwiki/**：DeepWiki 中文镜像（内容页 10-57 页）。与 02-透 的分工：本层以论文为单位组织（V3/V3.2-Exp 等走仓级深读者在 02-透）。

## 总索引表（20 项，按目录名排序）

产物形态缩写：DW=deepwiki 镜像；paper=论文精读。DW 页数=盘上内容页实测（扣 INDEX/_structure/_links/_coverage 四件套）。

| 目录 | 一句话定位（含 commit 锚） | 产物形态 | 规模 |
|---|---|---|---|
| 讲透3FS | DeepSeek 高性能分布式文件系统（Fire-Flyer：SSD+RDMA 面向 AI 训练/推理的共享存储层）@22fca04 | README+DW+paper | DW 57 页；paper 1 |
| 讲透DeepSeek-Coder | 代码模型 V1→V2 演进主线：仓库级预训练+FIM+从零训练追平 GPT-3.5 @2f9fd85 | README+DW+paper | DW 19 页；paper 1 |
| 讲透DeepSeek-Coder-V2 | 首个 MoE 化代码模型：236B 总参/21B 激活，338 语言首次把开源推到 GPT-4-Turbo 同档 @a2b4e0a | README+DW+paper | DW 24 页；paper 1 |
| 讲透DeepSeek-LLM | 首代基座技术宣言：自拟合 scaling law 的长期主义，7B/67B 从零训练全面超越 LLaMA-2 70B @6712a86 | README+DW+paper | DW 21 页；paper 1 |
| 讲透DeepSeek-Math | 竞赛级 MATH 破 50% 的开源 7B：120B 自挖掘数学语料+提出 GRPO @b8b0f8c | README+DW+paper | DW 23 页；paper 1 |
| 讲透DeepSeek-Math-V2 | 数学 RL 奖励升级：verifier 给证明打分，训出首个开源自然语言定理证明模型族（IMO 2025 金牌线 83.3%）@665c840 | README+DW+paper | DW 39 页；paper 1 |
| 讲透DeepSeek-MoE | 极致专家专业化架构预研：细粒度专家分割+共享专家隔离，V2/V3/Coder-V2/VL2 全系路由基因 @66edeee | README+DW+paper | DW 17 页；paper 1 |
| 讲透DeepSeek-OCR | 上下文光学压缩：紧凑 VLM 从极少量 vision tokens 解码 10 倍文本（10× 压缩精度 ~97%）@09eaf52 | README+DW+paper | DW 45 页；paper 1 |
| 讲透DeepSeek-OCR-2 | Visual Causal Flow：encoder 换 0.5B LLM+混合掩码按语义因果重排视觉 token，OmniDocBench 91.09 @2f3699e | README+DW+paper | DW 35 页；paper 1 |
| 讲透DeepSeek-Prover-V1.5 | 7B Lean4 证明模型：SFT+RLPAF 训练侧/RMaxTS 推理侧双线，miniF2F-test 63.5% 双榜 SOTA @2c4ba91 | README+DW+paper | DW 17 页；paper 1 |
| 讲透DeepSeek-Prover-V2 | 子目标分解 RL：V3 出 `have...sorry` 草图、7B 递归求解再冷启动 RL，miniF2F-test 88.9% @e598a57 | README+DW+paper+专题 | DW 10 页；paper 1；minif2f 解集分析 1 |
| 讲透DeepSeek-R1 | 纯 RL+可验证奖励自发涌现反思/长链思考，追平 o1-1217 并蒸馏普惠，Nature 645:633-638 @0cf7856 | README+DW+paper | DW 14 页；paper 1 |
| 讲透DeepSeek-V2 | 架构级创新换经济性：MLA 压 93.3% KV+DeepSeekMoE 省 42.5% 训练成本，V3/R1 直系祖先 @ec98ee3 | README+DW+paper | DW 14 页；paper 1 |
| 讲透DeepSeek-V4 | 先压缩再稀疏：CSA/HCA 混合注意力把 1M 上下文成本打掉一个数量级（arXiv 2606.19348，Pro 1.6T-A49B/Flash 284B-A13B） | **仅 paper**（无 README/DW） | paper 1 |
| 讲透DeepSeek-VL | 首代务实主义多模态：SAM+SigLIP 混合编码器在 576 token 预算吃下 1024 分辨率 @681bffb | README+DW+paper | DW 22 页；paper 1 |
| 讲透DeepSeek-VL2 | 二代 MoE 多模态：动态 tiling（任意宽高比切片）+MoE/MLA，4.5B 激活打赢 7-8B dense @ef9f91e | README+DW+paper | DW 16 页；paper 1 |
| 讲透DSpark | 半自回归生成+置信度调度验证的投机解码：V4 生产同吞吐每用户提速 60-85%（arXiv 2607.05147，北大×DS） | **仅 paper**（无 README/DW） | paper 1 |
| 讲透Engram | PKU×DS ACL2026：N-gram 现代化成 O(1) 查表条件记忆，U 形稀疏分配律，Engram-27B 胜 MoE-27B @fb7f84a | README+DW+paper | DW 33 页；paper 1 |
| 讲透ESFT | MoE 原生 PEFT：路由分数只训最相关一小撮专家，~1.4B 可训参打平全参 15.7B @3746ca7 | README+DW+paper | DW 19 页；paper 1 |
| 讲透Janus | 统一多模态理解与生成的解耦路线：双视觉编码通路共用一个 transformer @1daa72f | README+DW+paper | DW 20 页；paper 1 |

## 异常盘点（2026-11-20 实测）

1. **仅 paper、无 README/deepwiki 项 2 个**：`讲透DeepSeek-V4`、`讲透DSpark`——上游**无 GitHub 代码仓**（V4 论文自述「开源实现」=HF checkpoint 仓 `DeepSeek-V4-Pro/tree/main/inference`，全文唯一 GitHub 引用是 DeepGEMM PR #304；DSpark 仅有 arXiv 论文），故 deepwiki 通道天然不可用，只落 PAPER-DEEPREAD.md；建议后续补仓根 README 收口。
2. **18/20 同构**：README+deepwiki+paper 三件套齐整；各 README 头部带 commit 锚与生成日期（2026-09-04/05 批量产线），定位段即本表数据源。
3. **层间分工提醒**：DeepSeek-V3 与 V3.2-Exp 不在本层（位于 02-透，走仓级深读+图谱）；同一 DeepSeek 谱系按「论文单位→04-研、仓库单位→02-透」分家，检索时勿漏另一半。
4. **深读附加物**：`讲透DeepSeek-Prover-V2` 另有顶层 `minif2f-solutions-ANALYSIS.md`（官方 minif2f zip 解集勘误分析，非 paper 目录）。

## 使用说明

- **读论文**：入口一律 `paper/PAPER-DEEPREAD.md`——统一「① 一句话主张 → ② 与前代差异总表 → 分节深挖」结构，论断双锚（论文 §节/Eq式 + 本地仓 `文件:行号`），引用结论优先采精读而非 README 摘要。
- **看工程**：README 产物清单表是导航；DW 镜像先看 `INDEX.md` 再按章节入页。
- **谱系速查**：基座线 LLM→MoE→V2→R1→V4；数学线 Math→Math-V2→Prover-V1.5→V2；多模态线 VL→VL2→Janus→OCR→OCR-2；代码线 Coder→Coder-V2；方法线 ESFT（微调）/Engram（记忆）/DSpark（推理加速）；infra 线 3FS。
- **与 05-侦/02-透 联动**：精读中标注的勘误（如 Prover-V2 apply-reward-hacking 实录、OCR-2 因果流语义）是引用 DeepSeek 数字前的必查项。
