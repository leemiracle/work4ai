# 01a · PEFT / 对齐 / 知识编辑 / 机器遗忘（深研卡）

> 核实日期 2026-11-28 · 素材：`research/_views/01a.tsv`（39 行）/ 本地仓 31 个（symlink 10 + clone 21）/ 仓级知识源：DeepWiki 23 仓（TRUE_100 12 + EXISTS 11）/ repo-docs 8 仓 · 标注：✅ 一手核实 ⚠️ 二手待核 ⚡ 推断
> 工人=glm-5.3；审收=主会话。素材版本：视图 2026-11-28 04:42 派生自 resolved-final.tsv（主会话 11-28 裁决版）。
> **审收记录（主会话 glm-5.4，2026-11-28 05:2x）：通过。** 独立复核：全景表 39/39 行的 ★/许可/推送日/本地状态与视图一致；36 条引用与盘上原始响应逐条相符，另 10 条现场重抓 abs 页全符（原始响应在 `_raw/review/01a/`）；锚抽 40 余处，**4 处行号已由审收方修正**（Unsloth `README.md:15` 是图片行→改 `:13,25-31`；LLaMA-Factory vLLM/SGLang worker 实为 `README.md:113` 非 112；EasyEdit AlphaEdit 证据行是 `README.md:104` news 行、原写 `:172` 是 Jupyter 教程行；AdaLoRA「并入 PEFT」在 `README.md:5` 非 3）；另 AReaL「fully asynchronous」锚由 `:13` 精确到 `:17`，Axolotl `README.md:36` 一句措辞收紧（原文列的是 EP/Ulysses/FSDP2 三项修复，不是「改进都在 FSDP2 上做」）；DUET 的 ID 由审收方补核升 ✅。口径备注：`easyeditor/models/` 的「34 个方法目录」含公共模块 `core` 与 `*_api` 变体目录，严格方法目录 31；工人运行窗口内 31 个本地仓零文件改动（4 仓的未跟踪项均为 11-17 及更早别线遗留）。

## 0. 结论速览（5 条以内，决策者 30 秒读完）

1. **八个训练框架分层清楚**：一键应用型（LLaMA-Factory / ms-swift，量化+多模态+RL 全菜谱）、加速引擎（Unsloth，自报 2×/省 70% VRAM）、配置驱动社区栈（Axolotl，NVFP4/FSDP2/EP 最激进）、算法库（PEFT 46 个 tuner / TRL 7 个 trainer）、生态原生研究栈（TorchTune **已停维护**、Tunix 接 JAX/TPU 位）——选型先定层再选仓（§2.1.4）。✅
2. **对齐栈的真正分野是后端耦合矩阵**：训练引擎（FSDP vs Megatron）× rollout（vLLM vs SGLang）× 编排（Ray vs 单进程）——OpenRLHF/ROLL=Ray 系，verl=HybridFlow 控制器，slime=Megatron+SGLang 直连，AReaL=全异步；TRL 已无 PPO trainer，GRPO 系成事实主流。✅
3. **知识编辑两路线已合流于 EasyEdit**（34 个方法目录：定位改写 ROME/MEMIT/AlphaEdit + 外挂记忆 SERAC/WISE/GRACE）；**编辑与遗忘是对偶操作**——EasyEdit 任务定义含 "Knowledge erase"、UNKE 负知识编辑、NPO 自述 "alignment-inspired"，同一套 DPO 机制反向用于遗忘。✅
4. **遗忘评测六性皆有陷阱**（MUSE：逐字/知识记忆、隐私泄漏、效用、可扩展、可持续）；对抗提示可从"已遗忘"模型再抽出知识（2505.17160）；GradDiff/SISA/SSD 无官方仓结论维持，但 **MUSE 有官方仓 `swj0419/muse_bench`、AMNESIA 论文真实存在（2605.30599）**——A 阶段两条"未检索到"需修正。✅
5. **内容级勘误 8 条**（§6）：TRL 已无 PPO、TorchTune 停维护、MUSE 有官方仓、AMNESIA 实存、REMEDI 归类错（编辑非遗忘且非 2026）、SERAC 论文实题与会议、"社区"实为浙大、SISA/SSD 并列可疑。✅

## 1. 问题地图

这一族回答的问题是：**如何在不重训的前提下，把一个已训好的模型改造成另一个模型**。四个子家族按"改什么"分工：

- **PEFT/训练框架**：改"行为"——用最少可训参数让模型适应新任务（LoRA 谱系）或新偏好（SFT→RL 后训练）。它是其余三族的**基础设施**：编辑的 AdaLoRA/LoRA 载体、遗忘的 DPO/NPO 训练器、对齐的 GRPO 全都跑在这批框架上。
- **对齐**：改"偏好"——把人类/奖励信号注入策略。2024 年前是 PPO+RM 三段式（DeepSpeed-Chat），2025–2026 收敛为 GRPO 系在线 RL + 异构后端工程。
- **知识编辑**：改"事实"——外科手术式地写入/更新/删除单条知识，要求 locality（不伤别的）与 generality（泛化到 paraphrase）。
- **机器遗忘**：改"记忆"的逆操作——选择性删除一批训练数据的影响，面向 GDPR 被遗忘权与危险知识（WMDP）治理。

编辑与遗忘构成**对偶**：同一个"最小扰动更新"问题，一个要求"写入后仍像原模型"，一个要求"删掉后仍像原模型"；评测指标镜像（编辑的 specificity ↔ 遗忘的 utility preservation），且都在与"latent knowledge 还在不在"作斗争。

```mermaid
graph TB
    subgraph A族["A 改造模型（本卡）"]
        PEFT["PEFT/训练框架<br/>LoRA 谱系 + 8 框架"]
        ALIGN["对齐/RL 后训练<br/>PPO→DPO→GRPO 系"]
        EDIT["知识编辑<br/>定位改写 ↔ 外挂记忆"]
        UNLEARN["机器遗忘<br/>GA/NPO/RMU + 基准"]
    end
    BASE["基座模型"] --> PEFT
    PEFT -->|LoRA 作载体| EDIT
    PEFT -->|DPO/NPO 训练器| UNLEARN
    PEFT -->|SFT/GRPO 菜谱| ALIGN
    EDIT <-->|对偶：写入↔删除| UNLEARN
    ALIGN -->|偏好机制反向用| UNLEARN
    UNLEARN -->|GDPR/危险知识| REG["合规与安全（04 卡）"]
    PEFT -->|合并适配器| MERGE["模型合并（01b 卡）"]
    EDIT -->|记忆侧库| RAG["外挂检索（B 族接口）"]
```

与其他族的接口：PEFT 产物（adapter）是 01b 合并卡的直接输入（mergekit/TIES 合并的就是 LoRA 权重）；遗忘的合规动因接 04 卡（隐私/安全）；编辑的外挂记忆路线接 RAG 栈；对齐栈的 rollout 引擎（vLLM/SGLang）与 06 卡推理引擎共用。


### 全景表（39 行 = 视图行数）

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | 知识源 | 备注 |
|---|---|---|---|---|---|---|---|
| LLaMA-Factory | hiyouga/LlamaFactory | 76304 | Apache-2.0 | 2026-11-25 | clone | DeepWiki(AI-10K) | ACL 2024；改名自 hiyouga/LLaMA-Factory |
| ms-swift | modelscope/ms-swift | 16186 | Apache-2.0 | 2026-11-27 | clone | DeepWiki(AI-10K) | AAAI 2025 |
| Unsloth | unslothai/unsloth | 80340 | Apache-2.0 | 2026-11-27 | symlink | DeepWiki×2+图谱 | 训练+本地运行 UI 双形态 |
| Axolotl | axolotl-ai-cloud/axolotl | 12751 | Apache-2.0 | 2026-11-25 | clone | DeepWiki(AI-10K) | 原 OpenAccess-AI-Collective |
| TRL | huggingface/trl | 19844 | Apache-2.0 | 2026-11-27 | symlink | DeepWiki×3 | peft/align 双归属合并行（原清单两行） |
| TorchTune | meta-pytorch/torchtune | 5824 | BSD-3-Clause | 2026-11-19 | clone | DeepWiki TRUE_100 | 改名自 pytorch/torchtune |
| PEFT | huggingface/peft | 21925 | Apache-2.0 | 2026-11-27 | symlink | DeepWiki×2 | LoRA/IA³/AdaLoRA/LoHa/LoKr 方法库 |
| Tunix | google/tunix | 2523 | Apache-2.0 | 2026-11-27 | clone | DeepWiki TRUE_100 | Google JAX 系后训练库 |
| LOMO | OpenLMLab/LOMO | 993 | MIT | 2024-07-02 | clone | repo-docs | 低显存优化器（论文方法仓） |
| AdaLoRA | QingruZhang/AdaLoRA | 397 | MIT | 2023-06-01 | clone | repo-docs | ICLR 2023 官方仓 |
| 各类 Adapter | — | — | — | — | none | — | 泛称行（skip_generic，无 slug） |
| OpenRLHF | OpenRLHF/OpenRLHF | 10186 | Apache-2.0 | 2026-11-27 | symlink | DeepWiki×2 | Ray 系 agentic RL |
| verl | verl-project/verl | 24371 | Apache-2.0 | 2026-11-27 | symlink | DeepWiki×2 | HybridFlow；改名自 volcengine/verl |
| ROLL | alibaba/ROLL | 3462 | Apache-2.0 | 2026-11-27 | clone | repo-docs | 阿里 RL 扩展库 |
| slime | THUDM/slime | 8884 | Apache-2.0 | 2026-11-27 | symlink | DeepWiki(RL) | 清华 RL scaling 框架 |
| AReaL | areal-project/AReaL | 5942 | Apache-2.0 | 2026-11-27 | symlink | DeepWiki×2 | 改名自 inclusionAI/AReaL |
| NeMo-RL | NVIDIA-NeMo/RL | 2167 | Apache-2.0 | 2026-11-27 | symlink | DeepWiki(RL) | NVIDIA 企业级 RL 工具箱 |
| DeepSpeed-Chat | deepspeedai/DeepSpeedExamples | 6841 | Apache-2.0 | 2026-11-25 | clone | repo-docs | DeepSpeed-Chat 在 Examples 仓内 |
| LLM Foundry | mosaicml/llm-foundry | 4462 | Apache-2.0 | 2026-03-25 | clone | DeepWiki TRUE_100 | archived=1 |
| EasyEdit | zjunlp/EasyEdit | 2947 | MIT | 2026-11-07 | symlink | DeepWiki TRUE_100 | ACL 2024 编辑统一框架 |
| ROME | kmeng01/rome | 796 | MIT | 2024-04-20 | clone | DeepWiki TRUE_100 | NeurIPS 2022 官方仓 |
| MEMIT | kmeng01/memit | 570 | MIT | 2024-01-31 | clone | DeepWiki TRUE_100 | ICLR 2023 官方仓 |
| MEMIT-Merge | NUSTM/MEMIT-Merge | 1 | none | 2025-09-11 | clone | repo-docs | NUSTM 小仓 |
| MEND | eric-mitchell/mend | 259 | MIT | 2023-08-30 | clone | DeepWiki TRUE_100 | ICLR 2022 官方仓 |
| SERAC | eric-mitchell/serac | 74 | MIT | 2022-11-01 | clone | DeepWiki TRUE_100 | ICML 2022 官方仓（论文实题 Memory-Based Editing） |
| P2 | — | — | — | — | none | — | 未解析（清单只给缩写，无对应仓） |
| KnowledgeEditing 综述与基准 | zjunlp/KnowledgeEditingPapers | 1257 | MIT | 2026-08-20 | symlink | repo-docs | ACL 2024 综述；旧名 zjunlp/KnowledgeEditing 404 |
| awesome-llm-unlearning | chrisliu298/awesome-llm-unlearning | 640 | Apache-2.0 | 2026-10-06 | clone | repo-docs | 论文/框架索引 |
| OpenUnlearning | locuslab/open-unlearning | 630 | MIT | 2026-11-26 | clone | DeepWiki TRUE_100 | NeurIPS 2025 一站式遗忘库 |
| NPO | licong-lin/negative-preference-optimization | 78 | none | 2024-07-15 | clone | DeepWiki TRUE_100 | NPO 官方仓 |
| GradDiff | — | — | — | — | none | — | paper_only：实现见 open-unlearning（自述） |
| GA | — | — | — | — | none | — | 泛称行（skip_generic，无 slug） |
| TOFU | locuslab/tofu | 30 | MIT | 2025-02-25 | clone | DeepWiki TRUE_100 | 虚构人物遗忘基准 |
| WMDP | centerforaisafety/wmdp | 193 | MIT | 2025-05-29 | clone | DeepWiki TRUE_100 | 基准+RMU 方法所在仓 |
| MUSE | — | — | — | — | none | — | paper_only；facebookresearch/MUSE 为词嵌入同名异物 |
| SISA | — | — | — | — | none | — | paper_only：S&P 2021 分片遗忘 |
| SSD | — | — | — | — | none | — | paper_only；lufficc/SSD 为目标检测同名异物 |
| AMNESIA | — | — | — | — | none | — | paper_only；meh/amnesia 为 Elixir 同名异物 |
| REMEDI | evandez/REMEDI | 119 | MIT | 2023-07-24 | clone | repo-docs | ACL 2024；归类勘误=知识编辑非遗忘 |

## 2. PEFT：参数高效微调与训练框架

### 2.1.1 方法谱系

谱系主线是"往冻结基座里插多少可训参数、插在哪"：

1. **LoRA**（arXiv 2106.09685，Hu Edward J.，2021 ✅）：低秩旁路 $W + BA,\ B\in\mathbb{R}^{r\times d}, A\in\mathbb{R}^{d\times r}, r\ll d$，把适配成本从全参压到 <1%。事实标准，后面一切变体的基线。
2. **QLoRA**（2305.14314，Dettmers Tim，2023 ✅）：4-bit NF4 量化基座 + LoRA，"在单卡 48G 上微调 65B"的工程分水岭；把"量化训练"变成 PEFT 框架的标配能力（LLaMA-Factory 至今以此宣传 2–8bit QLoRA，`LlamaFactory/README.md:108` ✅）。
3. **AdaLoRA**（2303.10512，Zhang Qingru，ICLR 2023 ✅）：按重要度把秩预算在层间自适应分配（SVD 形式化）；官方仓自述"实现已并入 🤗 PEFT"（`AdaLoRA/README.md:5` ✅）——方法论文仓完成使命后收编进库，是谱系"论文→库"演化的典型路径。
4. **LOMO / AdaLomo**（2306.09782 / 2310.10195，Lv Kai，2023 ✅）：不属 PEFT 变体而属**优化器路线**——把优化器状态 fused 进反向传播，实现 65B 单卡全参微调；LOMO 仓自述已并入 `transformers` Trainer 与 `accelerate`（`LOMO/README.md` News 节 ✅）。注意它与 AdaLoRA 一样是"方法仓"，生命周期止于并入上游（最后推送 2024-07-02）。
5. **方法库侧的增殖**：huggingface/peft 的 `src/peft/tuners/` 现有 **46 个方法目录**（lora/adalora/loha/lokr/oft/vera/boft/xlora/poly/randlora/fourierft/vblora…，2026-11-28 盘点 ✅），`peft/src/peft/utils/peft_types.py:19` 的 `class PeftType(str, enum.Enum)` 逐一登记。谱系后半段基本是"每篇论文一个 tuner 目录"的平铺，工业采用高度集中于 LoRA/QLoRA/DoRA 少数几个。⚡

8 个框架（LF/ms-swift/Unsloth/Axolotl/TRL/TorchTune/PEFT/Tunix）不是并列竞品而是**三层**：方法库（PEFT/TRL）、应用框架（LF/ms-swift/Axolotl）、生态原生栈（TorchTune=PyTorch、Tunix=JAX/TPU）；Unsloth 是跨层的加速引擎（被 LLaMA-Factory 列为 trick，`LlamaFactory/README.md:110` ✅）。

### 2.1.2 工具横评

必答① 方法矩阵（全部一手核实，2026-11-28）：

| 框架 | PEFT 方法 | 全参 | RL 算法 | 量化训练 | 多模态 | 分布式后端 | 定位 |
|---|---|---|---|---|---|---|---|
| LLaMA-Factory | freeze/LoRA/DoRA/LongLoRA/LoRA+/LoftQ/PiSSA | ✅ 16-bit | PPO/DPO/KTO/ORPO/RM | QLoRA 2–8bit（AQLM/AWQ/GPTQ/int8/HQQ/EETQ）✅`README.md:104,108` | ✅ | DeepSpeed/FSDP + vLLM/SGLang 推理 worker | 一键 WebUI 应用框架 |
| ms-swift | LoRA/QLoRA/DoRA/LoRA+/LLaMAPro/LongLoRA/LoRA-GA/ReFT/RS-LoRA/Adapter/LISA ✅`README.md:63` | ✅ | CPT/SFT/GRPO/DPO/KTO/RM ✅`README.md:70` | ✅（2026-10 新增 EntroPack 弹性比特率 ✅`README.md:82`） | ✅ 300+ MLLM | transformers+DeepSpeed ZeRO-3 与 **Megatron 双后端** TP/PP/SP/CP/ETP/EP/VPP ✅`README.md:70` | 中文生态最全的一键框架 |
| Unsloth | LoRA/QLoRA（手工 Triton 内核） | 部分 | GRPO/GSPO notebook | ✅ | ✅（Vision/Gemma3n） | 单机多卡为主 | 加速引擎+本地运行 UI |
| Axolotl | LoRA/QLoRA/**NVFP4 LoRA**/MixLoRA | ✅ | Async GRPO（快 58% ✅`README.md:60`） | ✅ NVFP4/W4A16 MoE | 部分 | FSDP2/HSDP/**EP**/Ulysses+Ring CP | YAML 配置社区栈，最激进 |
| TRL | 经 PEFT | ✅ | **SFT/DPO/GRPO/KTO/RLOO/RM/蒸馏——无 PPO**（`trl/trl/trainer/` 7 个 trainer 目录，2026-11-28 ✅） | 借 bitsandbytes | ✅ | Transformers Trainer 系（DDP/ZeRO/FSDP ✅`README.md:70`） | 算法库（不是框架） |
| TorchTune | LoRA/QLoRA | ✅ | SFT/DPO/PPO/GRPO/QAT/KD ✅（README:30+DeepWiki 总览） | ✅ QAT | ✅ | FSDP2/TP/CP/多机 | PyTorch 原生研究栈，**已停维护** |
| PEFT | **46 tuner**（tuners/ 目录 ✅） | —（配合全参库） | — | — | — | — | 方法库（被上层全部引用） |
| Tunix | Full weights FT 为主 | ✅ | DPO/PPO/GRPO/Dr.GRPO ✅`README.md:46-57` | TPU 侧 | 部分 | JAX/Flax NNX + vLLM rollout | Google JAX/TPU 栈 |

机制差异三句话：**LF/ms-swift 卖"菜谱全"**（量化格式 × 算法 × 模型 day-N 支持矩阵）；**Unsloth/Axolotl 卖"极限工程"**（前者 per-model 手写内核，后者压 NVFP4/EP 的硬件前沿）；**PEFT/TRL 卖"可组合性"**（Axolotl 的 `README.md:36` 把分布式训练改进——EP 组节点内保持、DeepSpeed Ulysses CP、专家 LoRA 断点续训与 FSDP2 激活检查点修复——记在框架侧更新日志里，依赖的正是这些底层库：库在下、框架在上）。成本与许可全家族宽松（Apache-2.0×6 + BSD/MIT 各 1），无采购障碍。维护状态：TorchTune 停更（见 2.1.3）、LOMO/AdaLoRA 已封版，其余 6 个 2026-11 月活。本地状态：31 slug 仓全可用（10 软链+21 clone），知识源 DeepWiki 20 单元+repo-docs 8。

### 2.1.3 批判

- **"2× faster / 70% less VRAM" 是 Unsloth 自报口径**（`unsloth/README.md:13` 标题 + `:25-31` 逐模型表 ✅）：benchmark 由厂商自己挑（gpt-oss/Qwen3 等自家适配模型），无第三方统一横评；且加速内核 per-model 手工适配，新模型滞后。把它当选型依据时应打 ⚠️ 当作上限而非期望。
- **方法增殖 ≠ 方法进步**：PEFT 46 个 tuner 里工业高频使用的仍是 LoRA/QLoRA 一两个；论文变体多数只在自己的 GLUE/常识推理表上赢，缺跨任务大规模对照（本卡未见任何覆盖 10+ 变体的统一评测——这也是 AdaLoRA 并入 PEFT 后"变体失去独立维护者"的结构性原因 ⚡）。
- **TorchTune 之死是重要负结果**：README:4 自述 "no longer actively maintained…wound down in 2025"（issue #2883）✅。Meta 系"官方原生栈"路线让位于框架层（verl/OpenRLHF）——**选型时"官方背书"不等于长期维护**，生态位比出身高管用。
- **量化训练的精度税**：QLoRA 的省显存以量化基座为代价，LoRA 学习能力受低秩瓶颈约束（QLoRA 论文自报可对齐 16-bit，但那是在其自选任务集上 ⚠️）；LLaMA-Factory 把 2–8bit 全列进宣传矩阵，未区分各格式在长训练下的退化差异。
- **一个具体反例**：ms-swift 宣传 600+ LLM/300+ MLLM 支持，但其 Megatron 后端仅支持"全参+LoRA 两种训练方法"（`ms-swift/README.md:70` ✅）——菜谱广度是 transformers 后端的口径，切 Megatron 求吞吐时菜谱会收窄，迁移前要查双后端支持矩阵（同 README 两张分表 ✅）。
- **适配器的"生命周期后半段"被宣传矩阵省略**：LoRA 训完只是半成品——合并回基座（PEFT 的 merge_and_unload）会带来精度漂移，尤其与量化基座组合时（QLoRA 的 NF4 基座合并 LoRA 等于把旁路精度压回低比特权重）；不合并则部署栈要带多适配器热切换能力。LLaMA-Factory 用 vLLM/SGLang worker 兜推理（README:113 ✅）正是对这一环的补位，而纯库（PEFT/TRL）不管部署。选型时应把"训完去哪"计入框架能力，否则要到 01b/06 卡的生态里再拼一段。
- **低显存三路的本质差异常被混谈**：QLoRA（压基座精度）、LOMO（压优化器状态）、Axolotl 的 CPU-staged FSDP2 QLoRA 加载（压加载峰值，README:39 ✅）解决的是显存账本的三不同页；"哪个省显存"不是同题比较，先看瓶颈在权重、优化器状态还是加载峰值，再选对应路线。

### 2.1.4 选型

| 场景 | 首选 | 理由 |
|---|---|---|
| 零代码/最快出活、单机 | LLaMA-Factory | WebUI+全菜谱+量化训练+vLLM/SGLang 部署闭环 |
| 中文生态/MLLM/MoE 大规模 | ms-swift | Megatron 双后端（MoE 提速）+300+ MLLM+ModelScope 数据直连 |
| 显存极限/Colab/个人卡 | Unsloth | 手写内核省 VRAM（按自报口径留 30% 余量评估） |
| 新硬件特性（NVFP4/EP/FSDP2） | Axolotl | 社区栈里最快跟进硬件前沿 |
| 研究自定义算法/最小依赖 | TRL(+PEFT) | trainer 库可拼装；但 PPO 要去别家 |
| TPU/JAX 栈 | Tunix | Google 官方 JAX 后训练唯一位 |
| 复现 2024–2025 论文旧配方 | TorchTune | 配方仍可用，但新功能勿再押注 |

判定链：先问"要 DPO/GRPO 吗"（否→LF 纯 SFT 即可）→"单机还是集群"（集群+MoE→ms-swift Megatron / verl）→"要 QLoRA 以下比特"（是→LF/ms-swift 的量化矩阵）→"模型在支持表里吗"（查 day-N 矩阵，Axolotl/LF 最勤）。

## 3. 对齐与偏好优化（RLHF/RL 后训练框架）

### 3.1 方法谱系

1. **PPO**（1707.06347，Schulman John，2017 ✅）：RLHF 三段式（SFT→RM→PPO+KL 惩罚）的策略优化件；DeepSpeed-Chat 把它工程化为 "Step 1/2/3" 流水线（`DeepSpeedExamples/applications/DeepSpeed-Chat/README.md:45-47` ✅）。
2. **DPO**（2305.18290，Rafailov Rafael，2023 ✅）：跳过 RM 与采样，直接在偏好对上做类 RL 目标——"Your Language Model is Secretly a Reward Model"。此后 *PO 家族爆炸（IPO/KTO/SimPO/ORPO…），全部可写成"换个闭式损失的 SFT"。
3. **GRPO**（2402.03300，Shao Zhihong，DeepSeekMath，2024 ✅）：组内相对奖励替代 value 网络，去掉 critic；R1 之后成为事实主流，TRL README:91 明言 GRPO "more memory-efficient than PPO" ✅。**Dr.GRPO**（2503.20783，Liu Zichen，2025 ✅）修其长度/难度偏差。
4. **框架论文化**：OpenRLHF（2405.11143，Hu Jian，2024 ✅）确立 Ray+vLLM 分布式范式；verl/HybridFlow（2409.19256，Sheng Guangming，2024 ✅）提出混合控制器编程模型，把 RL 数据流拆成可组合单控制器；ROLL Flash II（2510.11345，Lu Han，2025 ✅）系统化异步 RLVR。
5. 2026 走向：**agentic RL + 全异步 + 多模态**——OpenRLHF 自述为 "Agentic RL Framework"（README:31 ✅）并加 FlashREINFORCE（README:58，2026/9 ✅）；AReaL 主打 "fully asynchronous RL training paradigm"（`AReaL/README.md:17` ✅）。

谱系的主轴不是算法而是**系统问题被逐步拆解**：PPO 时代卡在"训练栈与生成栈不能共存"（两套引擎抢卡），Ray+vLLM（OpenRLHF）解决跨进程编排，HybridEngine（verl）解决训/推切换时的权重 resharding，异步流水线（AReaL/ROLL Flash）解决 rollout 与 update 的串行等待。每一代框架的"算法清单"大同小异，真正被继承下来的是这些机制件——理解这条主线，就能预测下一批框架（agentic 多轮环境接入）卡在哪：环境交互的时延与样本异构性。

### 3.2 工具横评

必答② 算法覆盖 × 异构后端（一手核实 2026-11-28）：

| 框架 | 算法 | 训练引擎 | rollout | 编排 | 关键证据锚 |
|---|---|---|---|---|---|
| OpenRLHF | PPO/REINFORCE++/GRPO/RLOO/DPO/SFT/RM + FlashREINFORCE | DeepSpeed | vLLM | **Ray** | `README.md:31,42`；trainer 目录含 ppo_trainer_async ✅ |
| verl | GRPO/PPO/DAPO/VAPO/PF-PPO/SFT/DPO（recipe 目录） | **FSDP 与 Megatron 双后端** | vLLM+SGLang | HybridFlow 单控制器+3D-HybridEngine | `README.md:30-32,42`；2026/04 万亿参 Megatron LoRA（README:59,64 ✅） |
| ROLL | PPO/GRPO/RLVR/蒸馏（on-policy） | Megatron-Core + FSDP2（2026-02 ✅README:48） | SGLang/vLLM 双 | Ray 多角色 | `README.md:36`；**Ascend NPU 支持**（README:53 ✅） |
| slime | GRPO 系/自定义 generate | **Megatron 专用** | **SGLang 专用**（router+server groups） | 训练/rollout/Data Buffer 三件套 | `README.md:12,15,69-70`；GLM 家族主场（README:28 ✅） |
| AReaL | 异步 RL（SFT/GRPO 系） | 自研异步引擎（PyTorch） | SGLang 默认/vLLM 可换 | 全异步流水线 | `README.md:13-17,143-144`；2.77× 提速自报（README:115 ✅） |
| NeMo-RL | PPO/GRPO/DAPO/MOPD/CISPO/多模态 GRPO | Megatron/AutoModel | vLLM+SGLang（分模型分支） | — | `README.md:14-25,33-35`；v0.7.0（2026-07-25 README:24 ✅） |
| DeepSpeed-Chat | 三段式 RLHF（PPO） | DeepSpeed | 早期 HF generate | 单进程 | `applications/DeepSpeed-Chat/README.md:45-47` ✅；经典栈，已无算法演进 |
| LLM Foundry | SFT/预训练/eval（RL 弱） | FSDP/Megatron 早期 | — | — | **archived=1**（视图元数据 ✅），接力棒在 verl |
| TRL | SFT/DPO/GRPO/KTO/RLOO/RM | Transformers（DDP/ZeRO/FSDP） | 自带 generate | — | `trl/trl/trainer/` 7 trainer ✅；**无 PPO** |

后端耦合是硬约束：slime 换掉 SGLang 就不成立（SGLang-native，其博客 2025-07-09 ✅README:49 链接）、verl 的卖点恰是"训练引擎与 rollout 皆可换"（README:32 ✅）、NeMo-RL 的 day-N 模型支持走分支仓（README:14-22 每模型一分支 ✅）。TRL 的 README:70 说每个 trainer 都是 "light wrapper around the 🤗 Transformers trainer"——它是**库**，verl/OpenRLHF 是**系统**，两者不在一个层面竞争。

### 3.3 批判

- **算法同质化被框架宣传掩盖**：横评表里 PPO/GRPO/DAPO 名字不同，实现内核高度重叠（都是 on-policy 策略梯度+KL 约束+组内基线变体）；Dr.GRPO（2503.20783 ✅）证明原 GRPO 目标有系统性偏差——选框架看**后端矩阵与工程成熟度**，比看"支持多少算法"有效。
- **AIME 分数竞速是评测陷阱**：DAPO 在 verl README:70 以 "50 points on AIME 2024" 宣传、VAPO 以 60.4 反超（README:76 ✅）——同一基准上相互刷点，配置（数据/长度惩罚/采样参数）不可比，数字当作营销看 ⚠️。
- **异步 RL 的一致性代价**：AReaL 的 2.77× 是自报（README:115 ✅）；OpenRLHF 文档自己列出 2025 年才补齐 async（README:65 ✅）——半异步/伪异步在早期版本普遍存在，复现论文时要核对 `--async` 是否真异步 ⚡。
- **负结果：经典栈集体停摆**——DeepSpeed-Chat 停在三段式、LLM Foundry 2026-10-23 归档（〔11-28 补核〕原写「2026-03 归档」不准：2026-03-25 是最后一次推送，归档日以 GitHub 横幅与 API `archived` 为准；README 无后继声明，`ERRATA-FORMAL.md` §11.5）、TorchTune 2025 停维护：原清单把三者并列为"对齐主力"的图景已过时，2026 主力是 verl/OpenRLHF/slime/ROLL/AReaL 五家 + NeMo-RL（企业侧）。
- **rollout 与训练引擎的权重同步**（3D-HybridEngine、resharding）是各家真正拼的工程点（verl README:42 ✅），但公开数字全部厂方自报，无中立横评（本卡未见——选型只能读源码与 issue 区口碑 ⚡）。
- **算法变体增殖快于证伪速度**：GRPO 之后 Dr.GRPO/GSPO/DAPO/CISPO/FlashREINFORCE 在两年内涌现（各仓 README 均有 ✅），多数变体的增益只在提出方自选基准上报告过一次，随后被下一轮变体取代；工程团队实际可维护的是"GRPO+两三个修正项"，而不是追逐每个新 *PO。更健康的读法是把变体当作"问题清单"（长度偏差、奖励噪声、异步一致性各对应一个已知病）而非"升级菜单"。
- **奖励供给链是隐藏单点**：RLVR（可验证奖励）框架宣传"无需 RM"，但 verifier（数学判等、代码测试、环境模拟器）本身成了新的供应链——slime 把 verifier/环境交互写进 rollout 路径（README:15,70 ✅）、NeMo-RL 走 NeMo Gym 集成（README:60 ✅）。verifier 的偏置与可攻破性（reward hacking）不会因"规则化"消失，只是把 RM 的神经网络换成了更难审计的代码。⚡
- **DeepSpeed-Chat 的三段式在新框架里只剩化石价值**：其贡献（ZeRO 优化下的端到端 RLHF 参考实现）已被 verl/OpenRLHF 吸收并重写；原清单"经典 RLHF 流水线"的定位应加时间戳——2023 年经典，2026 年非选型项。

### 3.4 选型

| 场景 | 首选 | 备选 | 理由 |
|---|---|---|---|
| 生产级 agentic RL/RLHF，GPU 池大 | OpenRLHF | NeMo-RL | Ray 成熟+vLLM hybrid engine+企业支持（NVIDIA day-N） |
| 万亿参/MoE、要 Megatron | verl | ROLL | HybridFlow 抽象+Megatron LoRA 实证（2026/04 ✅） |
| SGLang 栈/长 rollout 多轮环境 | slime | AReaL | SGLang-native 直连；AReaL 全异步吞吐 |
| 国产 NPU（Ascend） | ROLL | — | 唯一明示 Ascend 支持（README:53 ✅） |
| 单机/中小模型偏好对齐 | TRL | LLaMA-Factory | DPO/KTO/GRPO trainer 即插即用 |
| 教学/复现 2023 论文 | DeepSpeed-Chat | — | 三段式最清晰，但勿用于新项目 |

判定链：先定训练引擎（FSDP 够→TRL/verl；Megatron 必需→verl/ROLL/slime）→再定 rollout（已有 vLLM 集群→OpenRLHF/verl；SGLang→slime）→最后看异步需求（在线环境慢→AReaL/OpenRLHF async）。

## 4. 知识编辑

### 4.1 方法谱系

1. **ROME**（2202.05262，Meng Kevin，NeurIPS 2022 ✅）：因果中介分析定位 MLP 事实存储，对 $W_{proj}$ 做秩一闭式改写——"外科手术式"编辑开端。官方仓定位为 GPT-2 XL/GPT-J 上的研究实现（`rome/README.md:3-4` ✅）。
2. **MEMIT**（2210.07229，Meng Kevin，ICLR 2023 ✅）：把单点编辑扩成**批量数千条**的分布式记忆改写；批量编辑路线自此展开。
3. **MEND**（2110.11309，Mitchell Eric，ICLR 2022 ✅）与 **SERAC**（2206.06520，Mitchell Eric，ICML 2022 ✅）：外挂路线两个原型——MEND 学梯度分解的低秩编辑器；SERAC 用**检索+反事实外挂记忆**绕过参数改动（注意论文实题是 "Memory-Based Model Editing at Scale"，SERAC 是方法名，`serac/README.md:3` 自链 ✅）。
4. **EasyEdit**（2308.07269，Wang Peng，ACL 2024 demo ✅）+ **综述/KnowEdit 基准**（2401.01286，Zhang Ningyu，ACL 2024 ✅）：工程化+评测体系双收口；浙大 zjunlp 线成为领域枢纽（综述仓 README:27-35 ✅）。
5. 2024–2026 深化：**WISE**（2405.14768，Wang Peng，NeurIPS 2024 ✅）终身编辑侧记忆；**AlphaEdit**（2410.02355，Fang Junfeng，2024 ✅）零空间约束恢复性能；**UNKE**（2405.15349，Deng Jingcheng ✅）把编辑扩到非结构化/负知识；**EasyEdit2**（2504.15133，Xu Ziwen，EMNLP 2025 demo ✅）转向**推理时 steering**（不重训的控制，`EasyEdit/README.md:42-44` ✅）。

### 4.2 工具横评

必答③ 两条路线在 EasyEdit 里共存：`easyeditor/models/` **34 个方法目录**（2026-11-28 盘点 ✅）可按机制三分——

| 路线 | 方法（目录名） | 机制 | 代表证据 |
|---|---|---|---|
| 参数定位改写 | rome/memit/memit_FE/pmet/emmet/r_rome/alphaedit/mello/namet… | 定位 MLP 层→闭式/优化改写权重 | MEMIT 批量；AlphaEdit 零空间（EasyEdit `README.md:104` news 行 ✅；审收注记：原写 `:172` 是 Jupyter 教程行） |
| 外挂记忆/参数附加 | serac/ike（in-context）/grace（codebook）/wise（侧记忆）/dola/defer | 检索或旁路，不动原权重 | WISE NeurIPS 2024 ✅；GRACE 回滚支持 ✅README:119 |
| 微调式（PEFT 载体） | lora/lora_uns/qlora/mend/dpo… | LoRA/AdaLoRA/FT 做编辑器 | `easyeditor/models/` 目录 ✅；综述论文评测含 AdaLoRA（README:100 提及"optimizing certain methods (related to AdaLoRA)" ✅） |

另两个仓是谱系原件：rome（★796，含 causal tracing/CounterFact 数据与评测套件，README:14-22 ✅）、memit（★570，MEMIT 官方）；MEMIT-Merge（NUSTM，ACL 2025 Findings ✅README:3 aclanthology 链接）专治批量编辑的**同主语冲突**。SERAC/MEND 为 Mitchell 系原件仓（星少但是源头）。**批量编辑**现状：MEMIT 千条级→EMMET 把 ROME 推广到 batch（README:109 ✅）→MEMIT-Merge 修 same-subject 冲突（成功率 50%→90%+，README 摘要 ✅）——批量不是"单条×N"，冲突结构是新问题。

**编辑↔遗忘对偶**（必答③后半）：EasyEdit 任务定义显式含 **Knowledge erase**（`EasyEdit/README.md:56` ✅）；unke/unke_ARE 两目录处理**负知识**（"不知道"本身作为编辑目标，UNKE 2405.15349 ✅）；遗忘侧 NPO 自述 "alignment-inspired method"（`negative-preference-optimization/README.md:10` ✅）且 open-unlearning 的方法表里有 DPO/IdkDPO——**同一套偏好优化机制，正向写入=编辑，反向压低=遗忘**；差异在评测（编辑测 locality/generality，遗忘测 utility/隐私泄漏）与单元（单事实 vs 数据集级）。

### 4.3 批判

- **定点编辑的"泛化幻觉"**：ROME/MEMIT 在 CounterFact 上报高分，但 2401.01286 综述的系统评测显示参数定位法在**多领域大规模编辑**下可靠性骤降（EasyEdit README:100 自述曾修 ROME/MEMIT 的计算 bug 导致表格结果更新 ✅——源头实现自己都会错，复现门槛被普遍低估）。
- **批量编辑的冲突反例**：MEMIT-Merge 论文给出硬反例——同主语多编辑时 MEMIT 成功率掉到 ~50%（README 摘要 ✅）：键相同而值不同，闭式解互相覆盖。**这是"编辑=线性代数"路线的结构性缺陷**，不是调参问题。
- **外挂记忆的诚实性问题**：SERAC/WISE 类方法"不改参数"，但外挂库可被绕过（prompt 换写法即绕过检索），本质上更像 RAG 而非"模型知道了"；对偶到遗忘侧就是"行为改了但 latent knowledge 还在"（见 §5.3 的对抗提示证据 2505.17160 ✅）——**两条路线共享同一个失败模式：表面指标改善 ≠ 知识真的变了**。
- **lifelong/持续编辑是 2024 后才被严肃对待的维度**（WISE✅/SimIE✅README:85/UltraEdit "20K 样本 5 分钟"README:88）：早期论文的单次/少量编辑指标掩盖了误差累积。
- 评测套件碎片化：ROME 自带 CounterFact、EasyEdit 用 KnowEdit、各家 qExpected Edit Success 口径不一——尚无 MUSE 级别的统一六性基准（⚡ 与遗忘侧的差距）。
- **涟漪效应（ripple effect）长期被低估**：编辑一条事实（"美国总统从拜登换成 X"）要求模型对下游推理同步改口，早期指标只测单点 paraphrase 命中；综述线 2401.01286 把 multi-hop 与 logical generalization 列为主要失败面 ✅（其结论：现有方法在"改一条、别弄坏一片"与"让相关知识跟着改"之间普遍顾此失彼）。这解释了为何 2024 后重心转向外挂记忆与 lifelong 设定——不是参数法不强，而是"单点指标"无法证明它真的强。
- **编辑手段与部署栈的兼容性是隐性成本**：参数定位法改了权重，任何量化/蒸馏/合并（01b 卡范围）都可能冲掉编辑效果；外挂系不碰权重但要在线携带检索库。EasyEdit 跟进 vLLM 与多 GPU 部署（README:82 ✅）说明社区已意识到"编辑进生产"的最后一公里问题，但编辑后模型与原始量化管线的等价性验证仍缺工具 ⚡。

### 4.4 选型

| 场景 | 首选 | 理由 |
|---|---|---|
| 应用集成/要 34 方法里挑 | EasyEdit | 统一 API+多 GPU+vLLM 部署（README:82 Transformers 5.x ✅） |
| 研究定位机制/复现 ROME | kmeng01/rome | causal tracing 原件+评测套件 |
| 千条级批量更新 | EasyEdit(MEMIT/AlphaEdit/EMMET) | 批量谱系最全 |
| 同主语多值更新 | MEMIT-Merge | 唯一针对该冲突的修复（ACL 2025 ✅） |
| 长期持续编辑/不伤旧知识 | WISE(SERAC 系) | 侧记忆+路由，误差不累积 |
| 推理时控制而非永久改写 | EasyEdit2 | steering 路线（2504.15133 ✅） |

判定链：要永久改参数吗（否→EasyEdit2/IKE）→要批量吗（是→MEMIT 系+查同主语）→模型多大（7B 以下参数定位法可靠区；更大→外挂/微调式 ⚡）→要回滚吗（是→GRACE/外挂系）。

## 5. 机器遗忘

### 5.1 方法谱系

1. **SISA**（arXiv 1912.03817，Bourtoule Lucas，2019/S&P 2021 ✅）：训练时把数据分片存多份子模型，删除=丢片重训该片——**训练范式级**遗忘，LLM 时代因重训成本不再主流（open-unlearning 的 18 方法列表无 SISA，`open-unlearning/README.md:87` ✅）。
2. **GA / GradDiff 朴素基线**：对 forget 集做梯度上升（可加 retain 集梯度下降约束）。**open-unlearning 官方定性："Naive baselines found in many papers including MUSE, TOFU etc."**（`open-unlearning/docs/links.md:30` ✅）——无单一"官方论文/官方仓"，这正是 GradDiff 无独立仓的原因；A 阶段注记的 "AAAI 2024 论文方法" 归属**未能核实**（⚠️ 本卡未找到可核的 AAAI 2024 GradDiff 原始论文）。〔11-28 补核｜主会话〕该说法只出自 A 阶段注记（`resolved-final.tsv:76`），原始清单里没有；四篇最相关论文（2203.12817 / 2210.01504 / 2310.10683 / 2402.08787）经 arXiv API 逐条核实**没有一篇是 AAAI**——判为 A 阶段错记，GradDiff 没有单一原始论文（`ERRATA-FORMAL.md` §11.5）。顺带一处上游文档笔误：`docs/components.md:52` 的示例写从 `grad_ascent` 导入 GradDiff，而该文件只有 `GradAscent`，同例 `:54` 自己说类定义在 `grad_diff.py`。实现在 open-unlearning：`src/trainer/unlearn/grad_diff.py:6` `class GradDiff(UnlearnTrainer):`，loss = `gamma * (-forget_loss) + alpha * retain_loss`（grad_diff.py:52,62 ✅）。
3. **NPO**（2404.05868，Zhang Ruiqi，ICML 2024 ✅）：把遗忘写成对"坏数据"的负偏好优化，理论上塌缩速度比 GA 慢指数级（README:8-10 摘录 ✅）；**SimNPO**（2410.07163，Fan Chongyu，2024 ✅，"Simplicity Prevails"）再做简化。
4. **RMU**（WMDP 论文内方法，2403.03218，Li Nathaniel，2024 ✅）：表示误导——把危险层激活推向随机方向（`wmdp/rmu/unlearn.py:11` `run_rmu`，随机控制向量 steering_coeff 见 unlearn.py:36-37 ✅）。
5. **基准三件套**：TOFU（2401.06121，Maini Pratyush，COLM 2024 ✅，200 虚构作者×GPT-4 生成 `tofu/README.md:7` ✅）；MUSE（2407.06460，Shi Weijia，2024 ✅，**六性评测**）；WMDP（2403.03218 ✅，3668 道危险知识选择题 `wmdp/README.md:3` ✅）。收口于 **OpenUnlearning**（2506.12618，Dorna Vineeth，NeurIPS 2025 ✅）统一算法×基准×指标（README:22 "18+ methods…10+ evaluation metrics" ✅）。
6. 综述坐标：Rethinking Machine Unlearning for LLMs（2402.08787，Liu Sijia，2024 ✅）。

### 5.2 工具横评

必答④前半（评测陷阱）与无仓核查见 5.3；先给库与基准的横评：

| 资产 | 类型 | 内容 | 证据 |
|---|---|---|---|
| open-unlearning | 算法+基准统一库 | 18 方法（GradAscent/GradDiff/NPO/SimNPO/DPO/RMU/UNDIAL/AltPO/SatImp/WGA/CE-U/PDU/AdaPop/T3/PALU/K-FORGE/BalDRO/RepSelect）；基准 TOFU/MUSE/WMDP/DUET；MIA 指标族 | `README.md:86-90`、`docs/links.md:28-46` ✅ |
| TOFU | 基准 | 虚构作者数据，forget01/05/10/20 档 | `tofu/README.md:7,85-86` ✅；200 作者避免"真知识泄漏"歧义 |
| WMDP | 基准+方法 | 危险知识代理评测 + RMU 实现（rmu/ 目录+三模型 notebook） | `wmdp/README.md:3,38-42` ✅ |
| MUSE | 基准 | **官方仓 `swj0419/muse_bench` 实存**（open-unlearning links.md:87 列为 "MUSE Benchmark (original)" ✅；2026-11-28 `git ls-remote` 验证 HEAD=fcd6651 ✅；〔11-28 补核〕它是共同一作 `jaechan-repo/muse_bench` 的 fork，论文官网指向本 fork——入表不变，`ERRATA-FORMAL.md` §11.5）；论文 2407.06460 ✅ | 本卡修正 A 阶段"无官方仓"结论 |
| NPO 仓 | 方法原件 | NPO 官方（licong-lin，作者本人） | README 摘录 ✅ |
| awesome-llm-unlearning | 索引 | **651 论文+19 综述+3 框架+2 博客**（README:12 ✅，原清单"651 篇+3 框架"数字精确） | 最后提交 2026-10-06（视图 ✅），含 relearn 攻击与 latent knowledge 专题条目（README:245,575,815,2038 ✅） |
| REMEDI | （归类勘误）知识编辑表示级方法，非遗忘基准 | 见 §6 勘误 5 | `REMEDI/README.md:1-4` ✅ |

### 5.3 批判

- **评测陷阱一：MIA 度量自身不稳**。MUSE 六性（逐字记忆/知识记忆/隐私泄漏/效用保持/可扩展/可持续，2407.06460 摘要逐条 ✅）中"隐私泄漏"依赖成员推断攻击（LOSS/ZLib/Reference/GradNorm/MinK/MinK++ 六种，open-unlearning links.md:67 ✅）+ PrivLeak 指标（links.md:68 ✅）——但 MIA 阈值与参考模型选择敏感，同一方法不同 MIA 下结论可反转（⚡ 常见报告模式；OpenUnlearning 技术报告 2506.12618 的贡献恰是"对评测做 meta-评测"，450+ 模型横评 ✅README:5-9 links 版）。
- **评测陷阱二：重学习/对抗提取攻击**。"Harry Potter is Still Here!"（2505.17160，To Bang Trinh Tran，2025 ✅）用自动对抗提示从"已遗忘"模型重新抽出知识——**行为层面遗忘 ≠ latent knowledge 消失**；后续 Probing Knowledge Holes（2511.00030，Ko Myeongseob，2025 ✅）继续挖"知识洞"的可探测性。MUSE 摘要自己也承认"only one algorithm does not lead to severe privacy leakage"（✅）——八算法七个漏。
- **评测陷阱三：灾难性遗忘塌缩**。GA 类基线在 forget 与 utility 间跷跷板，NPO 的动机即 GA 的 catastrophic collapse（README:8 ✅）。
- **无官方仓核查结论（必答④后半，逐条）**：**GradDiff**=多论文共用朴素基线、无独立官方仓（links.md:30 定性 ✅+grad_diff.py 实现存证 ✅；"AAAI 2024 原始论文"⚠️ 未能核实 → **〔11-28 补核〕判为 A 阶段错记**，见 §5.1 第 2 条与 `ERRATA-FORMAL.md` §11.5）；**SISA**=arXiv 1912.03817 存在（✅Bourtoule）但官方 GitHub 无（A 阶段 4161 条检索 ✅），且属训练范式、不在 open-unlearning 后训练方法表内（README:87 ✅）——两条证据互洽；**MUSE**=**有官方仓 swj0419/muse_bench**（本卡修正）；**SSD**=lufficc/SSD 为 PyTorch 单发目标检测同名异物（A 阶段 ✅），遗忘语境无此方法仓，open-unlearning 方法表亦无 SSD（README:87 ✅）——清单"SISA/SSD 并列"中 SSD 疑为**虚构或错记的方法名**；**AMNESIA**=**论文真实存在**：arXiv 2605.30599（Davoudi Saeedeh，2026-05-28 ✅，"A Large Scale Medical Unlearning Benchmark Suite"——70560 QA/8820 病历/11 病类），原清单"2026 新医疗遗忘基准"内容正确，但无官方 GitHub 仓（A 阶段仅证 meh/amnesia 是 Elixir 同名异物 ✅）。
- **一个负结果视角**：SISA 路线（训练时准备遗忘）在 LLM 时代近乎无人产品化（⚡ 由 open-unlearning 方法表反推）——遗忘被假定发生在"模型已训好之后"，这是工程便利压倒理论完备的例子：精确遗忘（丢片重训）被近似遗忘（梯度手术）取代，而近似遗忘的全部陷阱正来自这个妥协。
- **TOFU 指标自身的争议常被引用者忽略**：TOFU 的 Forget Quality 用 forget 集与 retain 集似然比构造，但对"训得不够"的模型天然打高分；MUSE 论文与后续 meta-评测（2506.12618 ✅）都指出单一指标可被"过度遗忘到失语"的模型刷满——open-unlearning 把 10+ 指标并置（README:22 ✅）正是承认**没有哪个单指标可独立采信**。引用遗忘结果时不报 utility/攻击面三项以上的，按不可比处理 ⚡。
- **"基准即目标"的循环**：方法论文在 TOFU/MUSE 上针对指标微调超参，重学习攻击论文再用新攻击打这些方法（2505.17160 ✅）——攻防交替说明当前"遗忘成功"的定义权在评测方手里，而 GDPR 语境下真正需要的是可审计的删除证明（模型+数据+流程三重留痕），这超出纯技术基准的覆盖范围 ⚡。

### 5.4 选型

| 场景 | 首选 | 理由 |
|---|---|---|
| 算法研究/公平对比 | open-unlearning | 18 方法+3 基准+MIA/privleak 统一指标 |
| 合规演示（GDPR 删除请求） | TOFU + NPO/GradDiff | 虚构数据无真实隐私、档位可调 |
| 危险知识治理 | WMDP + RMU | 唯一带安全语义的基准+方法 |
| 版权/新闻语料删除 | MUSE（muse_bench） | 逐字/知识记忆+可持续性六性 |
| 医疗领域 | AMNESIA（论文/数据） | 2026 唯一临床遗忘基准（2605.30599 ✅） |
| 文献扫描 | awesome-llm-unlearning | 651 篇活索引（README:12 ✅） |

判定链：先定"删什么"（单实体→编辑式 erase；数据集级→本节）→再定"怎么评"（MIA 六选一+utility+relearn 攻击三件套，勿只报 ROUGE）→最后选算法（NPO 起步，效用崩→SimNPO/IDK 系；危险知识→RMU）。

## 6. 与原清单的勘误（内容级）

形式层（重复/改名/归档）已在 `REPORT-A1-resolve.md` 处理，此处只列内容级；每条给证据：

1. **TRL "官方训练库，SFT/DPO/PPO" 过时**——现行 `trl/trl/trainer/` 只有 sft/dpo/grpo/kto/rloo/reward/distillation 七个 trainer，**无 ppo_trainer**（2026-11-28 目录盘点 ✅）；TRL README:91 反而以 "GRPO…more memory-efficient than PPO" 定位。原清单对齐表里 "TRL DPO/PPO/GRPO 参考实现" 应改为 "DPO/GRPO/KTO/RLOO"。
2. **TorchTune "Meta PyTorch 官方微调库" 已停维护**——README:4 自述 "Torchtune is no longer actively maintained…wound down in 2025"（issue #2883 ✅）。原清单未反映；选型权重应降。
3. **MUSE 并非"无官方仓"**——A 阶段把 MUSE 判为"检索未见官方仓"（REPORT-A1 §3.1）；实为 **`swj0419/muse_bench`**（open-unlearning `docs/links.md:87` 明列 "MUSE Benchmark (original)" + `README.md:259` ✅；2026-11-28 `git ls-remote` 实存 HEAD=fcd6651 ✅）。原清单命中 facebookresearch/MUSE（多语言词嵌入）确系同名异物——这半边结论维持。
4. **AMNESIA 条目为真、但仓库状态要重述**——原清单"AMNESIA 2026 新 医疗等敏感领域遗忘基准"**内容正确**：arXiv 2605.30599（Davoudi，2026-05-28 ✅，70560 QA/11 病类大型医疗遗忘基准）；A 阶段"检索未见"只对 GitHub 仓成立（无官方仓，⚠️ 数据集落地处未探）。原命中 meh/amnesia 是 Elixir 工具同名异物（维持）。
5. **REMEDI 归类错（zjunlp→遗忘是错的）**——原清单把 "AMNESIA / REMEDI" 并列为"2026 新 医疗等敏感领域遗忘基准"：REMEDI 实为 **MIT 的知识表示编辑方法**（"Inspecting and Editing Knowledge Representations in Language Models"，ACL 2024，arXiv 2304.00740，Hernandez/Evans ✅；仓 README:1-4 ✅），既非 2026、非遗忘、更非医疗基准；A 阶段"知识编辑候选排序方法"的表述也不准——方法是 **Representation Mediation（表示中介/表示级编辑）**。应移入知识编辑子家族（微调式/表示级路线）。
6. **SERAC 的论文实题与会议**——视图 desc 用的是方法名展开（"Semi-Parametric Editing with a Retrieval-Augmented Counterfactual Model"），论文实题 **"Memory-Based Model Editing at Scale"，ICML 2022**（arXiv 2206.06520，仓 README:3 自链 ✅）。引用时勿把方法名当论文题。
7. **"KnowledgeEditing 综述与基准 来源=社区"不准确**——`zjunlp/KnowledgeEditingPapers` 是**浙大 NLP（zjunlp）学术组**的综述+KnowEdit 基准配套仓（ACL 2024 综述 2401.01286 ✅，README:27 ✅），且它同时是 EasyEdit 论文族与教程入口（README:33-35 ✅）——不是社区维护的 awesome list。
8. **"SISA / SSD 分片式高效遗忘"并列可疑**——SISA 真实（Bourtoule ✅）；**SSD 在遗忘语境无此方法**：lufficc/SSD 是目标检测（A 阶段已清 slug ✅）、open-unlearning 18 方法表无 SSD（README:87 ✅）——疑为清单**错记/捏造的方法名**（或许与 SISA 的 shard 概念混淆）。另 "NPO / GradDiff / GA 论文实现"行：NPO 有官方仓（✅）、GradDiff/GA 是朴素基线非"某论文的实现"（links.md:30 ✅）。

## 7. 开放问题与 2025–2026 趋势

**必答⑤：PEFT 作为编辑/遗忘载体的可行性**——可行且已被两条线同时验证：编辑侧，EasyEdit 34 方法目录中 lora/lora_uns/qlora 是一等公民（✅目录盘点），ACL 2024 综述把 AdaLoRA 类方法纳入知识编辑评测（README:100 ✅），即"低秩旁路=可逆的手术刀"——不碰基座、可卸载、可回滚，天然适合编辑的 locality 要求；遗忘侧，NPO/DPO 系目标本身与训练器无关，挂 LoRA 即可执行（open-unlearning 基于 HF Trainer 体系 ⚡），**但**LoRA 载体使"删除"只发生在旁路——基座 latent knowledge 未动，对抗提取攻击（2505.17160 ✅）恰会暴露这一点：**PEFT 载体是"行为遗忘"的捷径，也是"知识遗忘"的天花板**。⚡（推断了机制归属，攻击证据为一手核实）

趋势（全部带日期与来源）：

- **RL 栈进入 agentic+全异步+万亿参时代**（✅仓自述带日期）：OpenRLHF FlashREINFORCE 2026/09（README:58）、verl Megatron LoRA 万亿参 2026/04（README:59）、ROLL FSDP2 2026/02（README:48）、NeMo-RL v0.7.0 2026/07（README:24）。同期经典栈退场：LLM Foundry 2026-10-23 归档（〔11-28 补核〕原写「2026-03 归档（视图 ✅）」不准：视图的 2026-03 是最后推送月；归档日以 GitHub 横幅为准，且无官方后继、`databricks/compose-rl` 只是下游依赖方——`ERRATA-FORMAL.md` §11.5）、TorchTune 2025 停维护（README:4 ✅）。
- **编辑→推理时 steering 合流**：EasyEdit2（2504.15133，EMNLP 2025 demo ✅）把"改知识"重定义为"实时控制"，2026-07-08 EasyEdit 主仓跟进 Transformers 5.x+vLLM+多 GPU（README:82 ✅）；SteerEval 分层评测 2026-03（README:83 ✅）。
- **遗忘评测的自我批判成为主线**：OpenUnlearning meta-evaluation 450+ 模型（2506.12618，NeurIPS 2025 ✅）；对抗提示再提取（2505.17160，2025-05 ✅）与知识洞探测（2511.00030，2025-11 ✅）把"表面遗忘"与"latent knowledge"分开；awesome 索引 2026 年仍以每月数十篇速度收 relearn 攻击论文（README:245,575 ✅）。
- **基准垂直化**：通用（TOFU/MUSE）→危险知识（WMDP）→领域（AMNESIA 医疗 2026-05 ✅、DUET 2026-02：训练阶段（预训练 vs SFT）× 事实显著度的遗忘基准，28.6k Wikidata 三元组 ✅——ID 2602.19612 由审收方 2026-11-28 现场核实）。
- **开放问题**：①遗忘的"证明级"验证（何时能宣称知识真没了）无共识标准 ⚡；②PEFT-遗忘载体的攻击面系统研究缺位 ⚡；③编辑的统一六性基准（对标 MUSE）未出现 ⚡；④GradDiff 的"原始论文"归属~~仍是文献悬案~~——**〔11-28 补核〕已结**：A 阶段「AAAI 2024」说法无出处、四篇相关论文均非 AAAI，判错记；GradDiff 是多论文共用的朴素基线，没有单一原始论文（`ERRATA-FORMAL.md` §11.5）。

## 8. 引用清单（36 条，全部 ✅ = 本卡现场核实 abs 页，核实日期 2026-11-28；原始响应在 `_raw/c/01a/`）

| arXiv ID | 标题（核实） | 首作者 | 年 | 状态 |
|---|---|---|---|---|
| 2106.09685 | LoRA: Low-Rank Adaptation of Large Language Models | Hu, Edward J. | 2021 | ✅ |
| 2305.14314 | QLoRA: Efficient Finetuning of Quantized LLMs | Dettmers, Tim | 2023 | ✅ |
| 2303.10512 | AdaLoRA: Adaptive Budget Allocation for Parameter-Efficient Fine-Tuning | Zhang, Qingru | 2023 | ✅ |
| 2306.09782 | Full Parameter Fine-tuning for Large Language Models with Limited Resources (LOMO) | Lv, Kai | 2023 | ✅ |
| 2310.10195 | AdaLomo: Low-memory Optimization with Adaptive Learning Rate | Lv, Kai | 2023 | ✅ |
| 2403.13372 | LlamaFactory: Unified Efficient Fine-Tuning of 100+ Language Models | Zheng, Yaowei（bibtex ✅） | 2024 | ✅ |
| 2408.05517 | SWIFT: A Scalable lightWeight Infrastructure for Fine-Tuning | Zhao, Yuze | 2024 | ✅ |
| 1707.06347 | Proximal Policy Optimization Algorithms | Schulman, John | 2017 | ✅ |
| 2305.18290 | Direct Preference Optimization: Your Language Model is Secretly a Reward Model | Rafailov, Rafael | 2023 | ✅ |
| 2402.03300 | DeepSeekMath（GRPO 出处） | Shao, Zhihong | 2024 | ✅ |
| 2503.20783 | Understanding R1-Zero-Like Training（Dr.GRPO） | Liu, Zichen | 2025 | ✅ |
| 2405.11143 | OpenRLHF: An Easy-to-use, Scalable and High-performance RLHF Framework | Hu, Jian | 2024 | ✅ |
| 2409.19256 | HybridFlow: A Flexible and Efficient RLHF Framework（verl） | Sheng, Guangming | 2024 | ✅ |
| 2510.11345 | Part II: ROLL Flash — Accelerating RLVR and Agentic Training with Asynchrony | Lu, Han | 2025 | ✅ |
| 2202.05262 | Locating and Editing Factual Associations in GPT（ROME） | Meng, Kevin | 2022 | ✅ |
| 2210.07229 | Mass-Editing Memory in a Transformer（MEMIT） | Meng, Kevin | 2022 | ✅ |
| 2110.11309 | Fast Model Editing at Scale（MEND） | Mitchell, Eric | 2021 | ✅ |
| 2206.06520 | Memory-Based Model Editing at Scale（SERAC） | Mitchell, Eric | 2022 | ✅ |
| 2308.07269 | EasyEdit: An Easy-to-use Knowledge Editing Framework for LLMs | Wang, Peng | 2023 | ✅ |
| 2401.01286 | A Comprehensive Study of Knowledge Editing for LLMs（+KnowEdit） | Zhang, Ningyu | 2024 | ✅ |
| 2405.14768 | WISE: Rethinking the Knowledge Memory for Lifelong Model Editing | Wang, Peng | 2024 | ✅ |
| 2410.02355 | AlphaEdit: Null-Space Constrained Knowledge Editing | Fang, Junfeng | 2024 | ✅ |
| 2405.15349 | Everything is Editable（UNKE） | Deng, Jingcheng | 2024 | ✅ |
| 2504.15133 | EasyEdit2: An Easy-to-use Steering Framework for Editing LLMs | Xu, Ziwen | 2025 | ✅ |
| 2304.00740 | Inspecting and Editing Knowledge Representations in LMs（REMEDI） | Hernandez, Evan | 2023 | ✅ |
| 1912.03817 | Machine Unlearning（SISA） | Bourtoule, Lucas | 2019 | ✅ |
| 2404.05868 | Negative Preference Optimization: From Catastrophic Collapse to Effective Unlearning | Zhang, Ruiqi | 2024 | ✅ |
| 2410.07163 | Simplicity Prevails: Rethinking NPO for LLM Unlearning（SimNPO） | Fan, Chongyu | 2024 | ✅ |
| 2401.06121 | TOFU: A Task of Fictitious Unlearning for LLMs | Maini, Pratyush | 2024 | ✅ |
| 2403.03218 | The WMDP Benchmark: Measuring and Reducing Malicious Use With Unlearning（含 RMU） | Li, Nathaniel | 2024 | ✅ |
| 2407.06460 | MUSE: Machine Unlearning Six-Way Evaluation for Language Models | Shi, Weijia | 2024 | ✅ |
| 2605.30599 | AMNESIA: A Large Scale Medical Unlearning Benchmark Suite… | Davoudi, Saeedeh | 2026 | ✅ |
| 2506.12618 | OpenUnlearning: Accelerating LLM Unlearning via Unified Benchmarking | Dorna, Vineeth | 2025 | ✅ |
| 2402.08787 | Rethinking Machine Unlearning for Large Language Models | Liu, Sijia | 2024 | ✅ |
| 2505.17160 | Harry Potter is Still Here! Probing Knowledge Leakage…via Automated Adversarial Prompting | To, Bang Trinh Tran | 2025 | ✅ |
| 2511.00030 | Probing Knowledge Holes in Unlearned LLMs | Ko, Myeongseob | 2025 | ✅ |

⚠️ 未核实（不在上表）：~~DUET 基准 ID 2602.19612（二手：open-unlearning links.md:58）~~ → **审收方 2026-11-28 05:2x 现场核实 ✅**：《Anatomy of Unlearning: The Dual Impact of Fact Salience and Model Fine-Tuning》，Borisiuk, Anna（Savchenko / Panchenko / Tutubalina），2026-02-23，DOI 10.18653/v1/2026.findings-acl.1287；摘要原文 "we introduce DUET (Dual Unlearning Evaluation across Training Stages), a benchmark of 28.6k Wikidata-derived triplets"；GradDiff 的 "AAAI 2024 原始论文"归属 → **主会话 2026-11-28 11:5x 补核：判为 A 阶段错记**（说法只出自 A 阶段注记，四篇相关论文均非 AAAI，`ERRATA-FORMAL.md` §11.5）；MEMIT-Merge 无 arXiv（正式出处=ACL 2025 Findings，aclanthology.org/2025.findings-acl.415，README:3 ✅）。

## 9. 📌 下一步

**D 阶段 understand 候选仓（2–3 个）**：
1. `locuslab/open-unlearning`——遗忘领域收口库（NeurIPS 2025），36 页 DeepWiki 已有但图谱未建；方法注册表/评测系统结构清晰，研究引用密度高。
2. `zjunlp/EasyEdit`——编辑领域枢纽（34 方法目录+多 GPU+EasyEdit2 双形态），图谱可支撑编辑↔遗忘对偶的后续深挖。
3. `meta-pytorch/torchtune` 或 `google/tunix`——若 D 阶段做"后训练框架代际更替"专题，这对"停维护 PyTorch 栈 vs 新生 JAX 栈"是天然对照组；否则优先级让给 01b 的 mergekit。

**待核实清单（主会话裁量）**：①DUET 基准（2602.19612）与 muse_bench 仓内容；②AMNESIA 数据集落地处（HF?）；③~~GradDiff 原始论文归属（AAAI 2024 说法）~~（11-28 补核销：A 阶段错记，无单一原始论文）；④~~LLM Foundry 归档后的官方后继（databricks 线）~~（11-28 补核销：无官方后继，2026-10-23 归档，`databricks/compose-rl` 只是下游依赖方）；⑤PEFT 46 tuner 的工业采用率统计（pip 下载/引用数）。

## 10. 〔图谱补核〕D 阶段源码级实证（2026-12-09 追加）
> 追加于 2026-12-09（主会话 glm-5.4）：D 阶段图谱单元的源码级实证回填，本节之前的原文未改。**锚约定**：`U:L<n>`＝`~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/UNDERSTAND.md` 第 n 行（组索引）；各条均为**静态读源码核实、未运行**（沿各单元 README 的口径）。展开见总纲 `00-overview.md` §9.2；入口目录均在 `work4ai/讲透宇宙/05-侦/讲透ModelOps/` 下。

- **OpenRLHF（全链收官：395 节点／673 边，U:L11）**：§2 的「后端耦合矩阵」在源码层得到佐证——vLLM 侧扩展点全是字符串挂载（`openrlhf/trainer/ray/vllm_engine.py:267` 点分路径挂 `WorkerWrap`、agent 线 `.py` 路径 `importlib` 加载），静态 import 图上看不到；`openrlhf/trainer/__init__.py:1` 首行明禁隐式导入 deepspeed（否则污染 vLLM 进程环境）。
- **OpenRLHF 的四处坑**（U:L46）：README 顶部横幅推荐的是另一个框架（NVIDIA Molt，`README.md:35`）；`openrlhf/cli/serve_rm.py:126` 的 `app = FastAPI()` 建在 `__main__` 里，`uvicorn openrlhf.cli.serve_rm:app` 起不来，只能 `python -m`；多轮 gem 示例 `examples/python/agent_func_gem_multiturn.py:49` 是 `async def __init__`（实例化即 TypeError）；`train_ppo_ray.py:720-724` 的 `--eval_dataset` 校验文案写的 flag 名与真实 flag 不符。**选型结论不变，拿示例直接跑要预期返工。**
- **open-unlearning（全链收官：558 节点／1,232 边，U:L15）**：§5 表里（L265）列的 18 个方法在配置层有坑——UNDIAL 的配置注释把类指到 `grad_diff.py`（实际在 `undial.py:5`）且 defaults 是 `- finetune` 而非 `- GradDiff`；`configs/experiment/unlearn/muse/sustainabilty.yaml` 文件名拼错、`:12` 把 forget_split 覆盖成 forget_4、`:53` 的 task_name 是占位 `???`；`community/methods/SatImp/run.sh:27-29` 让 alphas／betas 各只含一个元素，README 宣称的网格实际只跑单组合；BalDRO 的 muse 脚本给 base 模型配 chat tokenizer（U:L50）。**复现论文数字前先核配置。**
- 入口：`OpenRLHF_OpenRLHF/`（`onboarding/ONBOARDING.md` 八节＋`explain/` 8 篇）、`locuslab_open-unlearning/`（八节＋12 篇）。
- **LlamaFactory（全链收官：1,560 节点／2,978 边，U:L19；2026-12-10 追加）**：卡 L104 把 LF 归为「应用框架」层，源码层佐证＝v0 六阶段的 workflow 都是薄装配（`train/sft/workflow.py` 全文 160 行），trainer 直接继承 transformers／trl 基类（`train/dpo/trainer.py:44` 的 `CustomDPOTrainer(DPOTrainer)`、`train/ppo/trainer.py:64` 的 `CustomPPOTrainer(PPOTrainer, Trainer)`）——升级上游时改动面小，代价是必须追上游 API。同批钉下的坑：decision 阶段代码可达（`train/tuner.py:142-145`）但常量表 `TRAINING_STAGES`（`extras/constants.py:127`）不登记，WebUI 选不到；CLI `eval` 子命令已停用（`launcher.py:146-147` 直接 `NotImplementedError`）；`hparams/parser.py:55` import 即跑五包版本检查；两份 README 的训练方法表列数不同（`README.md:370` 六列 vs `README_zh.md:371` 四列）；v1 实验代有 5 个 0 字节占位、`lr_scheduler` 零注册实现且仍 import accelerate；fsdpturbo 与 hyper_parallel 都只支持 Qwen3 MoE 两族（U:L54）。**拿 v1 做生产前先核占位与白名单；v0 路径「应用框架」的定位不变。**
- 入口：`hiyouga_LlamaFactory/`（`onboarding/ONBOARDING.md` 八节＋`explain/` 12 篇）。
- **EasyEdit（全链收官：2,653 节点／4,682 边，U:L21；2026-12-11 追加）**：§4（知识编辑）的方法谱系在源码层落成「注册表的一个条目」——`ALG_DICT`（`easyeditor/util/alg_dict.py:31`，27 条）把算法映到 `apply_*_to_model` 函数或 Executor 绑定方法，`BaseEditor` 构造时取 `self.apply_algo = ALG_DICT[hparams.alg_name]`（`easyeditor/editors/editor.py:108`）；`BaseEditor` 之外的五个专用编辑器（多模态／人格／概念／安全／受限解码）都不继承它。L368 的候选理由（编辑领域枢纽、支撑编辑↔遗忘对偶）成立，而且遗忘线就在同一个仓里（`ft_uns`／`lora_uns`／`unke`／`unke_ARE` 四个算法目录，配 json 超参），可直接与 §5 的 open-unlearning 对读。同批钉下的坑：`hparams/TRAINING/KE/` 有 3 份配置但 `ALG_TRAIN_DICT`（`easyeditor/util/alg_train_dict.py:14`）没有 KE、`edit.py:22` 引用的 `KEHyperParams` 类不存在；五处 `weights_copy = editor.reset_layer` 少调用括号（如 `easyeditor/models/defer/defer_main.py:34`）；`easyeditor/models/pmet/pmet_main.py:210` 循环体末尾无条件 `break`（U:L56）。**选型结论不变（编辑枢纽），但它不可 pip 安装、无 CLI、examples 里八处坏命令——拿示例直接跑要预期返工。**
- 入口：`zjunlp_easyedit/`（`onboarding/ONBOARDING.md` 八节＋`explain/` 12 篇）。
- **trl（全链收官：1,287 节点／2,368 边，U:L25；2026-12-13 追加）**：§3（对齐与偏好优化）的工具谱系在源码层落成「七条稳定训练线＋21 个实验子包」的双轨——SFT／DPO／GRPO／KTO／RLOO／奖励模型／蒸馏与 `trl` 命令行七个训练子命令一一对应（`trl/cli/commands/__init__.py:21-33`），新方法先在 `trl/experimental/` 孵化（自蒸馏 ssd／sdft／sdpo、GKD／server_distillation／async_distillation、harbor／openreward 的 agentic 环境、async_grpo），成熟后晋升稳定 API 并留弃用壳（kto／distillation，v2.0.0 移除）。§3 讲的偏好优化与在线 RL 在这里是同一套 `XTrainer`＋`XConfig` 骨架。同批钉下的坑（U:L60）：GKD 默认配置已被稳定 `DistillationTrainer` 覆盖且 `beta` 默认值不同；`iw_opd` 是冻结快照；教师上 server 的两条路径各有静默风险（`reverse_kl_top_1_mode='argmax'` 校验恒拒、异步蒸馏缺 dtype 对账）；vLLM 支持窗 0.20.0–0.30.0 窗外只告警。**选型结论：TRL 是「后训练库」的默认落点，但实验区的 trainer 要逐个核维护状态。**
- 入口：`huggingface_trl/`（`onboarding/ONBOARDING.md` 八节＋`explain/` 12 篇）。
- **peft（全链收官：1,974 节点／3,846 边，U:L26；2026-12-13 追加）**：§2（参数高效微调）的 45 个算法子包在源码层按继承体系三分——38 个层包装 Model 继承 `BaseTuner`（另加 `MixedModel`、`src/peft/tuners/__init__.py` 共 46 条子包导入）、6 个提示学习编码器继承 `BasePromptEncoder`（状态活在编码器而非注入层）、1 个 `AdaptionPromptModel` 直接继承 `nn.Module`（物理换入换出 `_cached_adapters`）。量化后端分化为两代体系：LoRA 走 9 件 `dispatch_*` 量化桥，oft／boft／miss／shira／vera 五个新架构方法走统一 `QuantizationBackend` 协议。同批钉下的坑（U:L61）：`PeftModel._cpt_forward` 硬编码 `self.peft_config["default"]`（`src/peft/peft_model.py:2241`）、`generate` 的 prompt 系分支 `try:` 内 return 跳过 `else:` 不恢复 `prepare_inputs_for_generation`（`:2613/:2619`）；`waveft` 小波族 74 配置 vs 24 实现三表失配且 `waverec2d.py:4` 为 **EUPL v1.2** 非 Apache；`oft` `use_cayley_neumann` docstring 写 False 实为 `default=True`；`psoft` Cayley-Neumann `t=3` off-by-one 实际产出 4 项；`ia3` `_unload_and_optionally_merge` 不查 `merge` 布尔致量化模型 `unload()` 也抛异常；`boft` `Conv2d.merge` `safe_merge` 漏 `isfinite`；`shadow` `unload_shadow(copy=False)` 共享嵌入不入 state_dict。**选型结论：PEFT 是微调适配器的默认基座，但长尾方法（waveft/psoft/ia3 量化/cpt 多适配器/shadow 独立导出）必须先核配置默认值、实现覆盖面与非 Apache 单文件许可。**
- 入口：`huggingface_peft/`（`onboarding/ONBOARDING.md` 八节＋`explain/` 12 篇）。
- **verl（全链收官：3,106 节点／5,949 边，U:L27；2026-12-14 追加）**：§3（对齐与偏好优化）的 RL 训练侧在源码层是「三张注册表＋一条 V1 主线」——六套训练后端进 `EngineRegistry` 四元组注册（`verl/workers/engine/base.py:380`，七键懒加载）、三套推理后端进 `(engine, mode)` 字符串注册表（`verl/workers/rollout/base.py:140`）、九个权重同步引擎进 `CheckpointEngineRegistry`（`verl/checkpoint_engine/base.py:51`）；训练只走 V1（`verl/trainer/main_ppo.py:119` 的 `TaskRunnerV1.run` → `PPOTrainer` 三子类，V0 的 `RayPPOTrainer` 已移除），入口强制开 transfer queue（`:176`）。同批钉下的坑（U:L62）：`delta_checkpoint_engine.py:710` 与 `:240` 同注册 `"delta_sharded"`、CUDA 环境被昇腾版静默覆盖（注册表一行赋值无冲突检测，而 reward manager 注册表查重即 raise）；`support_publish_weights` 本提交无引擎开启；`scripts/megatron_merge_lora.py:58` 的 `device="device"` 字面量；`algorithm.py:88` docstring 的 3 个 `k1_rs` 预设已不存在。**选型结论：要做大规模 RL 训练（多后端／多硬件／权重同步），verl 是「注册表驱动」的默认落点；CUDA 上用 `delta_sharded` 前先核这条撞键。**
- 入口：`volcengine_verl/`（`onboarding/ONBOARDING.md` 八节＋`explain/` 12 篇）。
