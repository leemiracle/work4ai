# model-ops · 模型操作清单目录(catalog)

> 一句话定位:另一 AI 的「模型操作」汇编(314 条)的核实落地目录——每条给 slug/许可/星数/最近推送/本地克隆/知识产物(DW·repo-docs·图谱)的形式化台账。
> 生成时间 2026-11-28 10:40 · 由 `tools/finalize_catalog.py` 从 `resolved-final.tsv`(323 行)+ `link-report.tsv` + 克隆/DW 状态文件生成,幂等可重跑。

## 0. 计数

- 条目(slug 去重后):**307** = 有 slug 262 + 无 slug(泛称/商业/未解析)45
- 本地:克隆 188、软链 74
- 知识产物(有 slug):docs 92、新 85、既有 81、旧名 4
- understand 图谱:19 行(链接见 catalog 的 graph 列)

| 族 | 行数 | 已落地本地 | 有 DeepWiki/repo-docs | 有图谱 | 未解析 |
|---|---|---|---|---|---|
| A · 改造(微调/合并/剪枝/量化/蒸馏) | 91 | 72 | 72 | 4 | 6 |
| M · Mapping 家族(超网络/网络态射/模型缝合/重基准/潜空间映射/表征对齐) | 33 | 24 | 24 | 0 | 5 |
| B · 理解(可解释/归因) | 52 | 48 | 48 | 2 | 0 |
| C · 安全合规(水印/对抗鲁棒/红队/护栏/公平/隐私) | 45 | 42 | 42 | 1 | 2 |
| D · 自动化管理(HPO/AutoML/提示优化/实验跟踪/数据版本/监控/合成数据/分词器) | 53 | 46 | 46 | 3 | 0 |
| E · 转换训练部署(格式转换/推理部署) | 29 | 27 | 27 | 9 | 1 |
| F · 获取检索(数据获取与检索) | 4 | 3 | 3 | 0 | 0 |

## 1. 明细(按族 → 子族)

### A · 改造(微调/合并/剪枝/量化/蒸馏)

#### A / peft(11)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| LLaMA-Factory | hiyouga/LlamaFactory | 76304 | Apache-2.0 | 2026-11-25 | 克隆 | 既有 | - | renamed |
| ms-swift | modelscope/ms-swift | 16186 | Apache-2.0 | 2026-11-27 | 克隆 | 既有 | - | - |
| Unsloth | unslothai/unsloth | 80340 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | 有 | - |
| Axolotl | axolotl-ai-cloud/axolotl | 12751 | Apache-2.0 | 2026-11-25 | 克隆 | 既有 | - | - |
| TRL(=TRL（同上）) | huggingface/trl | 19844 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | dup |
| TorchTune | meta-pytorch/torchtune | 5824 | BSD-3-Clause | 2026-11-19 | 克隆 | 新 | - | renamed |
| PEFT | huggingface/peft | 21925 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | - |
| Tunix | google/tunix | 2523 | Apache-2.0 | 2026-11-27 | 克隆 | 新 | - | - |
| LOMO | OpenLMLab/LOMO | 993 | MIT | 2024-07-02 | 克隆 | docs | - | stale_2y |
| AdaLoRA | QingruZhang/AdaLoRA | 397 | MIT | 2023-06-01 | 克隆 | docs | - | stale_2y |
| 各类 Adapter |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

#### A / align(8)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| OpenRLHF | OpenRLHF/OpenRLHF | 10186 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | - |
| verl | verl-project/verl | 24371 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | renamed |
| ROLL | alibaba/ROLL | 3462 | Apache-2.0 | 2026-11-27 | 克隆 | docs | - | - |
| slime | THUDM/slime | 8884 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | - |
| AReaL | areal-project/AReaL | 5942 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | renamed |
| NeMo-RL | NVIDIA-NeMo/RL | 2167 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | - |
| DeepSpeed-Chat | deepspeedai/DeepSpeedExamples | 6841 | Apache-2.0 | 2026-11-25 | 克隆 | docs | - | - |
| LLM Foundry | mosaicml/llm-foundry | 4462 | Apache-2.0 | 2026-03-25 | 克隆 | 新 | - | archived |

#### A / edit(8)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| EasyEdit | zjunlp/EasyEdit | 2947 | MIT | 2026-11-07 | 软链 | 新 | - | - |
| ROME | kmeng01/rome | 796 | MIT | 2024-04-20 | 克隆 | 新 | - | stale_2y |
| MEMIT | kmeng01/memit | 570 | MIT | 2024-01-31 | 克隆 | 新 | - | stale_2y |
| MEMIT-Merge | NUSTM/MEMIT-Merge | 1 | none | 2025-09-11 | 克隆 | docs | - | no_license;tiny_lt100 |
| MEND | eric-mitchell/mend | 259 | MIT | 2023-08-30 | 克隆 | 新 | - | stale_2y |
| SERAC | eric-mitchell/serac | 74 | MIT | 2022-11-01 | 克隆 | 新 | - | stale_2y;tiny_lt100 |
| P2 |  | none | none | none | 缺 | 无 | - | unresolved;no_license;no_local;no_dw |
| KnowledgeEditing 综述与基准 | zjunlp/KnowledgeEditingPapers | 1257 | MIT | 2026-08-20 | 软链 | docs | - | - |

#### A / merge(8)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| mergekit | arcee-ai/mergekit | 7494 | LGPL-3.0 | 2026-10-31 | 克隆 | 新 | - | - |
| Model Soup | mlfoundations/model-soups | 532 | MIT | 2024-07-15 | 克隆 | 新 | - | stale_2y |
| Task Arithmetic | mlfoundations/task_vectors | 551 | none | 2024-01-11 | 克隆 | 新 | - | stale_2y;no_license |
| DARE | yule-BUAA/MergeLM | 876 | none | 2024-05-05 | 克隆 | docs | - | stale_2y;no_license |
| TIES-Merging | prateeky2806/ties-merging | 225 | BSD-3-Clause | 2024-02-03 | 克隆 | 新 | - | stale_2y |
| LoraHub | sail-sg/lorahub | 671 | MIT | 2024-07-22 | 克隆 | 新 | - | stale_2y |
| PEFT-merge |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |
| Frankenmerge / 层拼接 |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

#### A / quant(15)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| GPTQ | IST-DASLab/gptq | 2401 | Apache-2.0 | 2024-03-27 | 克隆 | docs | - | stale_2y |
| AutoGPTQ | AutoGPTQ/AutoGPTQ | 5067 | MIT | 2025-04-11 | 软链 | docs | - | archived |
| AWQ | mit-han-lab/llm-awq | 3667 | MIT | 2025-07-17 | 软链 | 既有 | 有 | - |
| AutoAWQ | casper-hansen/AutoAWQ | 2343 | MIT | 2025-05-11 | 克隆 | docs | - | archived |
| bitsandbytes | bitsandbytes-foundation/bitsandbytes | 8556 | MIT | 2026-11-25 | 软链 | 新 | - | - |
| llm-compressor | vllm-project/llm-compressor | 3995 | Apache-2.0 | 2026-11-27 | 软链 | 新 | - | - |
| AQLM | Vahe1994/AQLM | 1332 | Apache-2.0 | 2026-02-26 | 克隆 | docs | - | - |
| HQQ | dropbox/hqq | 964 | Apache-2.0 | 2026-11-23 | 克隆 | 新 | - | renamed |
| EETQ | NetEase-FuXi/EETQ | 205 | Apache-2.0 | 2026-03-25 | 克隆 | docs | - | - |
| QuIP# | Cornell-RelaxML/quip-sharp | 613 | GPL-3.0 | 2024-10-29 | 克隆 | docs | - | stale_2y |
| SmoothQuant | mit-han-lab/smoothquant | 1707 | MIT | 2024-07-12 | 软链 | 既有 | 有 | stale_2y |
| AutoRound | intel/auto-round | 1708 | Apache-2.0 | 2026-11-27 | 克隆 | 新 | - | - |
| GGUF / llama.cpp 量化(=GGUF 转换脚本;llama.cpp（同上）) | ggml-org/llama.cpp | 136485 | MIT | 2026-11-27 | 软链 | 既有 | - | dup |
| MQBench | ModelTC/MQBench | 890 | Apache-2.0 | 2025-04-20 | 克隆 | docs | - | - |
| TorchAO QAT | pytorch/ao | 3038 | NOASSERTION | 2026-11-25 | 软链 | 既有 | - | - |

#### A / prune(9)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| SparseGPT | IST-DASLab/sparsegpt | 904 | Apache-2.0 | 2024-08-20 | 克隆 | docs | - | stale_2y |
| Wanda | locuslab/wanda | 882 | MIT | 2024-08-09 | 克隆 | 新 | - | stale_2y |
| LLM-Pruner | horseee/LLM-Pruner | 1146 | Apache-2.0 | 2024-10-07 | 克隆 | docs | - | stale_2y |
| Sheared LLaMA | princeton-nlp/LLM-Shearing | 643 | MIT | 2024-03-04 | 克隆 | docs | - | stale_2y |
| SparseML | neuralmagic/sparseml | 2141 | Apache-2.0 | 2025-06-02 | 克隆 | 新 | - | archived |
| SparseZoo | neuralmagic/sparsezoo | 388 | Apache-2.0 | 2025-06-02 | 克隆 | docs | - | archived |
| DSNOT | zyxxmu/DSnoT | 51 | none | 2024-04-09 | 克隆 | docs | - | stale_2y;no_license;tiny_lt100 |
| SNIP |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |
| 2:4 结构化稀疏 |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

#### A / distill(6)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| distilabel(=distilabel（同上）) | argilla-io/distilabel | 3471 | Apache-2.0 | 2026-11-23 | 克隆 | 新 | - | dup |
| MiniLLM | microsoft/LMOps | 4482 | MIT | 2026-09-15 | 软链 | 既有 | - | archived |
| Distil-Whisper | huggingface/distil-whisper | 4117 | MIT | 2025-01-08 | 软链 | 既有 | - | - |
| DistilBERT |  | 1152 | apache-2.0 | 2024-05-06 | 缺 | 无 | - | stale_2y;hf_only;no_local;no_dw |
| Gemma/Phi 蒸馏配方 |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |
| KD 通用工具箱 |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

#### A / lowrank(5)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| TensorLy | tensorly/tensorly | 1694 | NOASSERTION | 2026-11-27 | 软链 | 既有 | - | - |
| LoRA 分解分析 |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |
| SVD-LLM | AIoT-MLSys-Lab/SVD-LLM | 309 | Apache-2.0 | 2025-08-28 | 克隆 | docs | - | - |
| 低秩压缩 |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |
| Block/Tensor 分解压模型 |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

#### A / unlearn(12)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| awesome-llm-unlearning | chrisliu298/awesome-llm-unlearning | 640 | Apache-2.0 | 2026-10-06 | 克隆 | docs | - | - |
| OpenUnlearning | locuslab/open-unlearning | 630 | MIT | 2026-11-26 | 克隆 | 新 | - | - |
| NPO | licong-lin/negative-preference-optimization | 78 | none | 2024-07-15 | 克隆 | 新 | - | stale_2y;no_license;tiny_lt100 |
| GradDiff |  | none | none | none | 缺 | 无 | - | unresolved;no_license;no_local;no_dw |
| GA |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |
| TOFU | locuslab/tofu | 30 | MIT | 2025-02-25 | 克隆 | 新 | - | tiny_lt100 |
| WMDP | centerforaisafety/wmdp | 193 | MIT | 2025-05-29 | 克隆 | 新 | - | - |
| MUSE | swj0419/muse_bench | 34 | none | 2025-03-13 | 克隆 | docs | - | fork;no_license;tiny_lt100 |
| SISA |  | none | none | none | 缺 | 无 | - | unresolved;no_license;no_local;no_dw |
| SSD |  | 1587 | MIT | 2024-01-26 | 缺 | 无 | - | stale_2y;unresolved;no_local;no_dw |
| AMNESIA |  | - | none | - | 缺 | 无 | - | unresolved;no_license;no_local;no_dw |
| REMEDI | evandez/REMEDI | 119 | MIT | 2023-07-24 | 克隆 | docs | - | stale_2y |

#### A / context(9)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| YaRN | jquesnelle/yarn | 1821 | MIT | 2024-04-17 | 克隆 | 新 | - | stale_2y |
| LongRoPE | microsoft/LongRoPE | 291 | MIT | 2025-10-28 | 软链 | 既有 | - | - |
| LongLoRA | JIA-Lab-research/LongLoRA | 2685 | Apache-2.0 | 2024-08-14 | 克隆 | docs | - | renamed;stale_2y |
| Position Interpolation |  | 0 | none | 2017-02-16 | 缺 | 无 | - | stale_2y;unresolved;no_license;tiny_lt100;no_local;no_dw |
| FlashAttention | Dao-AILab/flash-attention | 25356 | BSD-3-Clause | 2026-11-26 | 软链 | 既有 | - | - |
| xformers | facebookresearch/xformers | 10584 | NOASSERTION | 2026-11-26 | 克隆 | 既有 | - | - |
| Megablocks | databricks/megablocks | 1597 | Apache-2.0 | 2026-03-25 | 克隆 | 新 | - | renamed;archived |
| DeepSpeed-MoE(=DeepSpeed（同上）) | deepspeedai/DeepSpeed | 43369 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | 有 | dup |
| 模型增长/Upcycling |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

### M · Mapping 家族(超网络/网络态射/模型缝合/重基准/潜空间映射/表征对齐)

#### M / hyper(7)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| HyperNetworks | g1910/HyperNetworks | 283 | GPL-3.0 | 2021-03-20 | 克隆 | docs | - | stale_2y |
| HNet | goombalab/hnet | 945 | MIT | 2025-11-20 | 克隆 | 新 | - | - |
| Chunked Hypernetworks |  | none | none | none | 缺 | 无 | - | unresolved;no_license;no_local;no_dw |
| HYMA(=(Almost) Free Modality Stitching) | jaisidhsingh/hyma | 3 | MIT | 2025-08-20 | 克隆 | docs | - | dup;tiny_lt100 |
| H-embedding Hypernet |  | none | none | none | 缺 | 无 | - | unresolved;no_license;no_local;no_dw |
| HyperNAS |  | 0 | none | 2025-04-02 | 缺 | 无 | - | unresolved;no_license;tiny_lt100;no_local;no_dw |
| Ludwig Hypernetwork Combiner | ludwig-ai/ludwig | 11792 | Apache-2.0 | 2026-11-23 | 克隆 | 既有 | - | - |

#### M / morphism(4)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| Net2Net | soumith/net2net.torch | 160 | none | 2016-11-22 | 克隆 | docs | - | stale_2y;no_license |
| Network Morphism |  | none | none | none | 缺 | 无 | - | unresolved;no_license;no_local;no_dw |
| MorphNet |  | 7 | MIT | 2018-10-18 | 缺 | 无 | - | stale_2y;unresolved;tiny_lt100;no_local;no_dw |
| Firefly / NetMorph |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

#### M / stitch(4)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| SN-Net | ziplab/SN-Net | 247 | Apache-2.0 | 2023-03-28 | 克隆 | docs | - | stale_2y |
| Model Stitching |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |
| StitchNet | steerapi/stitchnet | 2 | none | 2023-07-15 | 克隆 | docs | - | stale_2y;no_license;tiny_lt100 |
| Polyhistor / Grafting |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

#### M / rebasin(5)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| Git Re-Basin | samuela/git-re-basin | 520 | MIT | 2023-03-07 | 克隆 | docs | - | stale_2y |
| OT Fusion | sidak/otfusion | 155 | none | 2022-11-16 | 克隆 | docs | - | stale_2y;no_license |
| TransFusion | aimagelab/TransFusion | 24 | none | 2025-07-30 | 克隆 | docs | - | no_license;tiny_lt100 |
| Merge-SD-without-distortion | ogkalu2/Merge-Stable-Diffusion-models-without-distortion | 147 | MIT | 2024-04-30 | 克隆 | docs | - | stale_2y |
| Model Fusion via Retrofitting | AndrewSpano/model-fusion-via-retrofitting | 2 | MIT | 2026-05-29 | 克隆 | docs | - | tiny_lt100 |

#### M / latent(8)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| StyleGAN Mapping Network | NVlabs/stylegan2 | 11186 | NOASSERTION | 2024-05-18 | 克隆 | docs | - | stale_2y |
| StyleMapGAN | naver-ai/StyleMapGAN | 461 | NOASSERTION | 2021-10-15 | 克隆 | docs | - | stale_2y |
| pSp | eladrich/pixel2style2pixel | 3353 | MIT | 2022-10-01 | 克隆 | 新 | - | stale_2y |
| e4e | omertov/encoder4editing | 999 | MIT | 2023-07-15 | 克隆 | docs | - | stale_2y |
| ReStyle | yuval-alaluf/restyle-encoder | 1048 | MIT | 2022-10-01 | 克隆 | 新 | - | stale_2y |
| StyleCLIP | orpatashnik/StyleCLIP | 4116 | MIT | 2023-05-30 | 克隆 | docs | - | stale_2y |
| PTI | danielroich/PTI | 927 | MIT | 2024-08-01 | 克隆 | docs | - | stale_2y |
| GANSpace | harskish/ganspace | 1796 | Apache-2.0 | 2023-01-20 | 克隆 | 新 | - | stale_2y |

#### M / align(5)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| vec2vec | rjha18/vec2vec | 296 | none | 2026-07-07 | 克隆 | 新 | - | no_license |
| mini-vec2vec | guy-dar/mini-vec2vec | 19 | none | 2025-10-11 | 克隆 | docs | - | no_license;tiny_lt100 |
| Q-Former | salesforce/LAVIS | 11255 | BSD-3-Clause | 2026-09-18 | 克隆 | 既有 | - | archived |
| LLaVA Projector | haotian-liu/LLaVA | 25092 | Apache-2.0 | 2024-08-12 | 克隆 | docs | - | stale_2y |
| CKA |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

### B · 理解(可解释/归因)

#### B / attrib(10)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| SHAP | shap/shap | 25900 | MIT | 2026-11-24 | 克隆 | 既有 | - | - |
| Shapash | MAIF/shapash | 3302 | Apache-2.0 | 2026-11-27 | 克隆 | docs | - | - |
| LIME | marcotcr/lime | 12179 | BSD-2-Clause | 2024-07-25 | 克隆 | 既有 | - | stale_2y |
| Captum | meta-pytorch/captum | 5727 | BSD-3-Clause | 2026-11-25 | 软链 | 旧名 | - | renamed |
| InterpretML | interpretml/interpret | 6990 | MIT | 2026-11-23 | 克隆 | 新 | - | - |
| ELI5 | TeamHG-Memex/eli5 | 2861 | MIT | 2026-04-08 | 克隆 | docs | - | - |
| Alibi | SeldonIO/alibi | 2647 | NOASSERTION | 2025-10-17 | 克隆 | docs | - | - |
| Grad-CAM | jacobgil/pytorch-grad-cam | 13021 | MIT | 2026-11-01 | 克隆 | 既有 | - | - |
| LRP |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |
| Deepchecks(=Deepchecks（同上）) | deepchecks/deepchecks | 4067 | NOASSERTION | 2025-12-28 | 克隆 | 新 | - | dup |

#### B / mech(14)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| TransformerLens | TransformerLensOrg/TransformerLens | 4108 | MIT | 2026-11-25 | 软链 | 既有 | 有 | - |
| SAELens | decoderesearch/SAELens | 1592 | MIT | 2026-11-26 | 克隆 | 新 | - | renamed |
| dictionary_learning | saprmarks/dictionary_learning | 436 | MIT | 2026-11-21 | 克隆 | 新 | - | - |
| nnsight | ndif-team/nnsight | 1163 | MIT | 2026-11-23 | 克隆 | 新 | - | - |
| pyvene | stanfordnlp/pyvene | 921 | Apache-2.0 | 2026-03-06 | 克隆 | 新 | - | - |
| Transformer Debugger | openai/transformer-debugger | 4122 | MIT | 2026-04-15 | 软链 | 既有 | - | - |
| Neuronpedia | hijohnnylin/neuronpedia | 1236 | Apache-2.0 | 2026-11-26 | 克隆 | 新 | - | - |
| CircuitsVis | TransformerLensOrg/CircuitsVis | 377 | MIT | 2026-04-30 | 克隆 | docs | - | renamed |
| ACDC | ArthurConmy/Automatic-Circuit-Discovery | 302 | MIT | 2024-10-01 | 克隆 | docs | - | stale_2y |
| EAP | Aaquib111/edge-attribution-patching | 52 | none | 2024-05-31 | 克隆 | docs | - | stale_2y;no_license;tiny_lt100 |
| Gemma Scope |  | 19 | cc-by-4.0 | 2025-01-19 | 缺 | 无 | - | hf_only;tiny_lt100;no_local;no_dw |
| Transcoder |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |
| nnterp | ndif-team/nnterp | 126 | MIT | 2026-11-18 | 克隆 | 新 | - | - |
| SAEBench | adamkarvonen/SAEBench | 186 | none | 2026-11-21 | 克隆 | docs | - | no_license |

#### B / vis(7)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| Netron | lutzroeder/netron | 33731 | MIT | 2026-11-27 | 克隆 | 既有 | - | - |
| TensorBoard(=Embedding Projector;TensorBoard（同上）) | tensorflow/tensorboard | 7249 | Apache-2.0 | 2026-11-25 | 克隆 | 新 | - | dup |
| BertViz | jessevig/bertviz | 8224 | Apache-2.0 | 2026-01-08 | 克隆 | 新 | - | - |
| LIDA | microsoft/lida | 3299 | MIT | 2024-08-08 | 软链 | 既有 | - | stale_2y |
| Embedding Atlas | apple/embedding-atlas | 5049 | MIT | 2026-11-21 | 克隆 | 新 | - | - |
| W&B(=W&B（同上）) | wandb/wandb | 11335 | MIT | 2026-11-26 | 克隆 | 既有 | - | dup;commercial |
| FiftyOne | voxel51/fiftyone | 11341 | Apache-2.0 | 2026-11-26 | 软链 | 既有 | - | - |

#### B / debug(3)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| Neuroscope | neelnanda-io/Neuroscope | 15 | MIT | 2023-02-13 | 克隆 | docs | - | stale_2y;tiny_lt100 |
| PyTorch hooks / torch.fx(=PyTorch FSDP) | pytorch/pytorch | 105819 | NOASSERTION | 2026-11-27 | 软链 | 既有 | 有 | dup |
| 遗忘检测探针 |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

#### B / eval(18)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| lm-evaluation-harness | EleutherAI/lm-evaluation-harness | 14547 | MIT | 2026-11-04 | 软链 | 既有 | - | - |
| OpenCompass | open-compass/opencompass | 7650 | Apache-2.0 | 2026-11-24 | 软链 | 既有 | - | - |
| LightEval | huggingface/lighteval | 2594 | MIT | 2026-11-18 | 软链 | 既有 | - | - |
| HELM | stanford-crfm/helm | 2979 | Apache-2.0 | 2026-09-01 | 软链 | 既有 | - | - |
| AlpacaEval | tatsu-lab/alpaca_eval | 2027 | Apache-2.0 | 2025-08-09 | 克隆 | 新 | - | - |
| MT-Bench | lm-sys/FastChat | 39555 | Apache-2.0 | 2026-05-01 | 克隆 | 既有 | - | - |
| RAGAS | vibrantlabsai/ragas | 16443 | Apache-2.0 | 2026-11-14 | 软链 | 既有 | - | renamed |
| DeepEval | confident-ai/deepeval | 19705 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | - |
| TruLens | truera/trulens | 3701 | MIT | 2026-11-25 | 克隆 | 新 | - | - |
| promptfoo(=promptfoo（同上）) | promptfoo/promptfoo | 27740 | MIT | 2026-11-27 | 克隆 | 既有 | - | dup |
| Giskard | Giskard-AI/giskard-oss | 5974 | Apache-2.0 | 2026-11-26 | 克隆 | docs | - | renamed |
| LLM-eval | openai/simple-evals | 4715 | MIT | 2026-04-22 | 软链 | 既有 | - | - |
| Factool | GAIR-NLP/factool | 938 | Apache-2.0 | 2024-08-19 | 克隆 | docs | - | stale_2y |
| VLMEvalKit | open-compass/VLMEvalKit | 4509 | Apache-2.0 | 2026-11-27 | 克隆 | docs | - | - |
| MMBench | open-compass/MMBench | 312 | Apache-2.0 | 2025-05-22 | 克隆 | docs | - | - |
| EvalScope | modelscope/evalscope | 3743 | Apache-2.0 | 2026-11-27 | 克隆 | 新 | - | - |
| BetterBench | GGZ14/BetterBench | 93 | NOASSERTION | 2026-10-09 | 克隆 | docs | - | review;tiny_lt100 |
| lmms-eval | EvolvingLMMs-Lab/lmms-eval | 4513 | NOASSERTION | 2026-11-27 | 克隆 | docs | - | - |

### C · 安全合规(水印/对抗鲁棒/红队/护栏/公平/隐私)

#### C / wm(7)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| SynthID-Text | google-deepmind/synthid-text | 1260 | Apache-2.0 | 2026-11-18 | 软链 | 既有 | - | - |
| Kirchenbauer 绿名单水印 | jwkirchenbauer/lm-watermarking | 712 | Apache-2.0 | 2025-09-17 | 克隆 | 新 | - | - |
| iSeal | IntelliSys-Lab/iSeal | 7 | MIT | 2025-11-28 | 克隆 | docs | - | tiny_lt100 |
| watermark-anything | facebookresearch/watermark-anything | 1133 | MIT | 2025-06-20 | 克隆 | 新 | - | archived |
| watermarks-remover | guillaumemeyer/watermarks-remover | 28959 | MIT | 2026-11-23 | 克隆 | 新 | - | - |
| C2PA / 元数据标识工具 | c2pa-org/specifications | 216 | CC-BY-4.0 | 2026-11-25 | 克隆 | 新 | - | - |
| c2pa-rs | contentauth/c2pa-rs | 456 | NOASSERTION | 2026-11-26 | 克隆 | 新 | - | - |

#### C / adv(10)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| ART | Trusted-AI/adversarial-robustness-toolbox | 6331 | MIT | 2026-11-27 | 克隆 | docs | - | - |
| Foolbox | bethgelab/foolbox | 2984 | MIT | 2025-12-03 | 克隆 | 新 | - | - |
| CleverHans | cleverhans-lab/cleverhans | 6458 | MIT | 2024-04-10 | 克隆 | 新 | - | stale_2y |
| Torchattacks | Harry24k/adversarial-attacks-pytorch | 2188 | MIT | 2024-06-29 | 克隆 | docs | - | stale_2y |
| AdvBox | advboxes/AdvBox | 1405 | Apache-2.0 | 2023-02-15 | 克隆 | docs | - | stale_2y |
| TextAttack | QData/TextAttack | 3483 | MIT | 2026-08-15 | 克隆 | docs | - | - |
| DeepRobust | DSE-MSU/DeepRobust | 1082 | MIT | 2025-06-26 | 克隆 | docs | - | - |
| RobustBench | RobustBench/robustbench | 792 | NOASSERTION | 2026-04-14 | 克隆 | docs | - | - |
| AutoAttack | fra31/auto-attack | 754 | MIT | 2024-05-16 | 克隆 | 新 | - | stale_2y |
| Advertorch | BorealisAI/advertorch | 1360 | LGPL-3.0 | 2023-09-14 | 克隆 | docs | - | stale_2y |

#### C / red(7)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| Garak | NVIDIA/garak | 10207 | Apache-2.0 | 2026-11-25 | 软链 | 既有 | 有 | - |
| PyRIT | microsoft/PyRIT | 5153 | MIT | 2026-11-27 | 克隆 | docs | - | - |
| PromptInject | agencyenterprise/PromptInject | 532 | MIT | 2026-04-27 | 克隆 | docs | - | - |
| HarmBench | centerforaisafety/HarmBench | 1131 | MIT | 2024-08-16 | 克隆 | docs | - | stale_2y |
| JailbreakBench | JailbreakBench/jailbreakbench | 707 | MIT | 2025-04-04 | 克隆 | docs | - | - |
| ASIMOV |  | 1982 | MIT | 2026-09-17 | 缺 | 无 | - | unresolved;no_local;no_dw |
| rfml |  | 200 | BSD-3-Clause | 2024-09-24 | 缺 | 无 | - | stale_2y;unresolved;no_local;no_dw |

#### C / guard(7)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| NeMo Guardrails | NVIDIA-NeMo/Guardrails | 7589 | NOASSERTION | 2026-11-27 | 克隆 | docs | - | - |
| Guardrails AI | guardrails-ai/guardrails | 7645 | Apache-2.0 | 2026-11-24 | 克隆 | 新 | - | - |
| LLM Guard | protectai/llm-guard | 3223 | MIT | 2026-07-08 | 克隆 | 新 | - | archived |
| Llama Guard(=Prompt Guard) | meta-llama/PurpleLlama | 4497 | NOASSERTION | 2026-11-20 | 克隆 | docs | - | dup |
| ShieldGemma |  | 31 | gemma | 2024-09-06 | 缺 | 无 | - | stale_2y;hf_only;tiny_lt100;no_local;no_dw |
| Rebuff | protectai/rebuff | 1533 | Apache-2.0 | 2024-08-07 | 克隆 | 新 | - | archived;stale_2y |
| Detoxify | unitaryai/detoxify | 1320 | Apache-2.0 | 2026-11-27 | 克隆 | 新 | - | - |

#### C / fair(6)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| AIF360 | Trusted-AI/AIF360 | 2886 | Apache-2.0 | 2026-06-15 | 克隆 | docs | - | - |
| Fairlearn | fairlearn/fairlearn | 2312 | MIT | 2026-11-27 | 克隆 | 新 | - | - |
| What-If Tool | PAIR-code/what-if-tool | 1029 | Apache-2.0 | 2026-09-21 | 克隆 | docs | - | - |
| Aequitas | dssg/aequitas | 780 | MIT | 2026-05-12 | 克隆 | 新 | - | - |
| LiFT | linkedin/LiFT | 174 | BSD-2-Clause | 2025-12-19 | 克隆 | docs | - | - |
| Responsible AI Toolbox | microsoft/responsible-ai-toolbox | 1862 | MIT | 2026-11-26 | 软链 | 既有 | - | - |

#### C / priv(8)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| Opacus | meta-pytorch/opacus | 1972 | Apache-2.0 | 2026-09-24 | 软链 | 旧名 | - | renamed |
| TensorFlow Privacy | tensorflow/privacy | 2042 | Apache-2.0 | 2026-11-18 | 克隆 | 新 | - | - |
| Flower | flwrlabs/flower | 7226 | Apache-2.0 | 2026-11-27 | 软链 | 旧名 | - | renamed |
| FATE | FederatedAI/FATE | 6111 | Apache-2.0 | 2026-11-26 | 克隆 | docs | - | - |
| FedML | FedML-AI/FedML | 4069 | Apache-2.0 | 2026-11-12 | 克隆 | docs | - | - |
| PySyft | OpenMined/PySyft | 10064 | Apache-2.0 | 2026-11-26 | 克隆 | 既有 | - | - |
| TF Encrypted | tf-encrypted/tf-encrypted | 1240 | Apache-2.0 | 2024-09-25 | 克隆 | 新 | - | stale_2y |
| Presidio | data-privacy-stack/presidio | 12090 | MIT | 2026-11-27 | 克隆 | 新 | - | - |

### D · 自动化管理(HPO/AutoML/提示优化/实验跟踪/数据版本/监控/合成数据/分词器)

#### D / hpo(11)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| Optuna | optuna/optuna | 15092 | MIT | 2026-11-25 | 软链 | 既有 | - | - |
| Ray Tune | ray-project/ray | 44392 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | - |
| NNI(=Retiarii) | microsoft/nni | 14369 | MIT | 2024-07-03 | 克隆 | 既有 | - | dup;archived;stale_2y |
| AutoGluon | autogluon/autogluon | 10848 | Apache-2.0 | 2026-11-26 | 克隆 | 既有 | - | - |
| Hyperopt | hyperopt/hyperopt | 7601 | NOASSERTION | 2026-11-23 | 克隆 | 新 | - | - |
| SMAC | automl/SMAC3 | 1274 | NOASSERTION | 2026-11-23 | 克隆 | docs | - | - |
| Ax-BoTorch | meta/Ax | 2846 | MIT | 2026-11-25 | 克隆 | docs | - | renamed |
| BoTorch | meta-pytorch/botorch | 3659 | MIT | 2026-11-25 | 软链 | 旧名 | - | renamed |
| DeepCAVE | automl/DeepCAVE | 106 | Apache-2.0 | 2026-03-31 | 克隆 | docs | - | - |
| Katib | kubeflow/katib | 1707 | Apache-2.0 | 2026-11-23 | 克隆 | 新 | - | - |
| Kubeflow Trainer | kubeflow/trainer | 2293 | Apache-2.0 | 2026-11-27 | 软链 | 新 | - | - |

#### D / prompt(6)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| DSPy | stanfordnlp/dspy | 39260 | MIT | 2026-11-25 | 软链 | 既有 | - | - |
| TextGrad | zou-group/textgrad | 3805 | MIT | 2025-07-25 | 克隆 | 新 | - | - |
| AdalFlow | SylphAI-Inc/AdalFlow | 4237 | MIT | 2026-11-01 | 克隆 | docs | - | - |
| APE | keirp/automatic_prompt_engineer | 1367 | MIT | 2024-04-29 | 克隆 | 新 | - | stale_2y |
| AutoPrompt | ucinlp/autoprompt | 643 | Apache-2.0 | 2026-09-02 | 克隆 | 新 | - | - |
| PromptPerfect |  | none | none | none | 缺 | 无 | - | commercial;no_license;no_local;no_dw |

#### D / track(8)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| MLflow | mlflow/mlflow | 28992 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | - |
| SwanLab | SwanHubX/SwanLab | 4420 | Apache-2.0 | 2026-11-27 | 克隆 | docs | - | - |
| Aim | aimhubio/aim | 6300 | Apache-2.0 | 2026-11-07 | 克隆 | 新 | - | - |
| ClearML | clearml/clearml | 6948 | Apache-2.0 | 2026-11-26 | 软链 | 新 | 有 | - |
| Comet |  | none | none | none | 缺 | 无 | - | commercial;no_license;no_local;no_dw |
| Neptune | neptune-ai/neptune-client | 621 | Apache-2.0 | 2026-03-17 | 克隆 | docs | - | archived |
| DVCLive | treeverse/dvclive | 195 | Apache-2.0 | 2026-11-23 | 克隆 | docs | - | renamed |
| Neptune client (scale) | neptune-ai/neptune-client-scale | 16 | none | 2026-01-19 | 克隆 | docs | - | no_license;tiny_lt100 |

#### D / data(7)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| DVC | treeverse/dvc | 16003 | Apache-2.0 | 2026-11-24 | 克隆 | 既有 | - | renamed |
| LakeFS | treeverse/lakeFS | 5594 | NOASSERTION | 2026-11-26 | 克隆 | docs | - | - |
| Pachyderm | pachyderm/pachyderm | 6311 | Apache-2.0 | 2025-02-03 | 克隆 | 新 | - | - |
| Dolt | dolthub/dolt | 25004 | Apache-2.0 | 2026-11-25 | 克隆 | 既有 | - | - |
| Nessie | projectnessie/nessie | 1533 | Apache-2.0 | 2026-11-27 | 克隆 | 新 | - | - |
| Git LFS | git-lfs/git-lfs | 14626 | NOASSERTION | 2026-11-23 | 克隆 | 新 | - | - |
| MatrixOne | matrixorigin/matrixone | 2069 | Apache-2.0 | 2026-11-27 | 克隆 | 新 | - | - |

#### D / mon(10)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| Langfuse | langfuse/langfuse | 37917 | NOASSERTION | 2026-11-27 | 软链 | 既有 | - | - |
| Arize Phoenix | Arize-ai/phoenix | 12454 | NOASSERTION | 2026-11-27 | 软链 | 既有 | - | - |
| Helicone(=Helicone（同上）) | Helicone/helicone | 6293 | Apache-2.0 | 2026-11-26 | 克隆 | 新 | - | dup |
| Opik | comet-ml/opik | 23522 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | - |
| Evidently | evidentlyai/evidently | 8085 | Apache-2.0 | 2026-09-29 | 克隆 | 新 | - | - |
| whylogs | whylabs/whylogs | 2838 | Apache-2.0 | 2025-01-10 | 克隆 | 新 | - | - |
| OpenLLMetry | traceloop/openllmetry | 7559 | Apache-2.0 | 2026-11-26 | 克隆 | 新 | - | - |
| LangSmith |  | none | none | none | 缺 | 无 | - | commercial;no_license;no_local;no_dw |
| Fiddler |  | none | none | none | 缺 | 无 | - | commercial;no_license;no_local;no_dw |
| WhyLabs |  | none | none | none | 缺 | 无 | - | commercial;no_license;no_local;no_dw |

#### D / syn(7)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| Magpie | magpie-align/magpie | 906 | MIT | 2025-03-17 | 克隆 | 新 | - | - |
| Self-Instruct | yizhongw/self-instruct | 4617 | Apache-2.0 | 2023-03-27 | 克隆 | 新 | - | stale_2y |
| Evol-Instruct | nlpxucan/WizardLM | 9473 | none | 2025-06-07 | 克隆 | docs | - | no_license |
| Data-Juicer | datajuicer/data-juicer | 7284 | Apache-2.0 | 2026-11-27 | 克隆 | 新 | - | renamed |
| NeMo Curator | NVIDIA-NeMo/Curator | 1877 | Apache-2.0 | 2026-11-26 | 克隆 | docs | - | - |
| Persona Hub |  | 834 | cc-by-nc-sa-4.0 | 2025-09-26 | 缺 | 无 | - | hf_only;no_local;no_dw |
| UltraChat | thunlp/UltraChat | 2926 | MIT | 2024-03-13 | 软链 | docs | - | stale_2y |

#### D / tok(4)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| SentencePiece | google/sentencepiece | 12184 | Apache-2.0 | 2026-11-25 | 克隆 | 既有 | - | - |
| tokenizers | huggingface/tokenizers | 11326 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | 有 | - |
| tiktoken | openai/tiktoken | 19731 | MIT | 2026-11-08 | 软链 | 既有 | 有 | - |
| BPE / WordPiece / ULM 实现 |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

### E · 转换训练部署(格式转换/推理部署)

#### E / conv(7)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| ONNX | onnx/onnx | 21764 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | - |
| ONNX Runtime | microsoft/onnxruntime | none | none | 2026-10-28 | 软链 | 既有 | - | review;no_license;remote_404 |
| Optimum | huggingface/optimum | 3538 | Apache-2.0 | 2026-11-26 | 软链 | 既有 | - | - |
| MLC-LLM | mlc-ai/mlc-llm | 23519 | Apache-2.0 | 2026-11-21 | 软链 | 既有 | 有 | - |
| Apache TVM | apache/tvm | 13924 | Apache-2.0 | 2026-11-24 | 软链 | 既有 | 有 | - |
| IREE | iree-org/iree | 4033 | Apache-2.0 | 2026-11-27 | 软链 | 新 | - | - |
| TensorRT | NVIDIA/TensorRT | 13488 | Apache-2.0 | 2026-11-18 | 软链 | 既有 | 有 | - |

#### E / infer(9)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| vLLM | vllm-project/vllm | 97691 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | 有 | - |
| SGLang | sgl-project/sglang | 39128 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | 有 | - |
| TensorRT-LLM | NVIDIA/TensorRT-LLM | 15142 | NOASSERTION | 2026-11-27 | 软链 | 既有 | 有 | - |
| LMDeploy | InternLM/lmdeploy | 8157 | Apache-2.0 | 2026-11-27 | 软链 | 新 | - | - |
| TGI | huggingface/text-generation-inference | 10876 | Apache-2.0 | 2026-03-21 | 克隆 | 既有 | - | archived |
| Ollama(=Ollama Library（同上）) | ollama/ollama | 188295 | MIT | 2026-11-27 | 软链 | 既有 | - | dup |
| MLX | ml-explore/mlx | 29308 | MIT | 2026-11-27 | 克隆 | 既有 | - | - |
| DeepSpeed-MII | deepspeedai/DeepSpeed-MII | 2115 | Apache-2.0 | 2025-06-30 | 克隆 | docs | - | - |
| Triton | triton-lang/triton | 20655 | MIT | 2026-11-26 | 软链 | 既有 | 有 | - |

#### E / train(3)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| Megatron-LM | NVIDIA/Megatron-LM | 18560 | NOASSERTION | 2026-11-27 | 软链 | 既有 | - | - |
| Colossal-AI | hpcaitech/ColossalAI | 41428 | Apache-2.0 | 2026-11-25 | 软链 | 既有 | - | - |
| Megatron-npu |  | none | none | none | 缺 | 无 | - | unresolved;no_license;no_local;no_dw |

#### E / kv(5)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| StreamingLLM | mit-han-lab/streaming-llm | 7274 | MIT | 2024-07-11 | 软链 | 既有 | 有 | stale_2y |
| H2O | FMInference/H2O | 542 | none | 2024-08-01 | 克隆 | docs | - | stale_2y;no_license |
| FP8 分组量化 KV |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |
| Quest | mit-han-lab/Quest | 415 | MIT | 2025-07-10 | 软链 | docs | 有 | - |
| SnapKV | FasterDecoding/SnapKV | 340 | Apache-2.0 | 2025-07-10 | 克隆 | docs | - | - |

#### E / gw(5)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| LiteLLM | BerriAI/litellm | 64015 | NOASSERTION | 2026-11-27 | 软链 | 既有 | - | - |
| RouteLLM | lm-sys/RouteLLM | 5740 | Apache-2.0 | 2024-08-10 | 克隆 | docs | - | stale_2y |
| Portkey | Portkey-AI/gateway | 13458 | MIT | 2026-11-20 | 软链 | 既有 | - | - |
| Kong AI Gateway | Kong/kong | 44421 | Apache-2.0 | 2026-11-23 | 克隆 | 既有 | - | - |
| Magpie（AI 套餐调度台） | yetone/magpie | 42541 | MIT | 2026-11-27 | 克隆 | 新 | - | - |

### F · 获取检索(数据获取与检索)

#### F / hub(4)

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |
|---|---|---|---|---|---|---|---|---|
| Hugging Face Hub | huggingface/huggingface_hub | 4080 | Apache-2.0 | 2026-11-27 | 软链 | 既有 | - | - |
| ModelScope | modelscope/modelscope | 9231 | Apache-2.0 | 2026-11-26 | 克隆 | 新 | - | - |
| Model Card Toolkit | tensorflow/model-card-toolkit | 450 | Apache-2.0 | 2023-07-26 | 克隆 | docs | - | archived;stale_2y |
| model-index / 模型比对工具 |  | none | none | none | 缺 | 无 | - | generic;no_license;no_local;no_dw |

## 2. 重跑与关联文件

```bash
M=/usr-data/data2/aiplus/model-ops
python3 $M/tools/finalize_catalog.py   # 重产 catalog.tsv + README.md(幂等)
```

- 数据明细:`catalog.tsv`(19 列);形式勘误:`ERRATA-FORMAL.md`;阶段验收:`REPORT-A1-resolve.md` / `REPORT-A2-catalog.md`;深研卡:`research/`。

