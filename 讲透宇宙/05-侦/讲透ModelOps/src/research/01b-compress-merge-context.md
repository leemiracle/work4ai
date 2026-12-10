# 01b · 压缩与合并：量化 / 剪枝 / 蒸馏 / 低秩 / 合并 / 上下文扩展（深研卡）

> 核实日期 2026-11-28 · 素材：`research/_views/01b.tsv`（52 行，全景表唯一来源）/ 本地仓 39 个（含软链）/ DeepWiki 单元 15 + repo-docs 12 / catalog.tsv 备用核对 · 标注：✅ 一手核实 ⚠️ 二手待核 ⚡ 推断
> 形式勘误（重复/改名/归档/未解析/“更新状态”列）一律引用 `ERRATA-FORMAL.md` / `REPORT-A1-resolve.md`，本卡只做内容级勘误。
> **审收记录（主会话 glm-5.4，2026-11-28 05:5x）：通过（内容级修正 6 处 + 行号修正 3 处）。** 独立复核：全景表 52 行与视图逐格一致（40 个有 slug 行的 ★/许可/推送日 0 差异）；40 条引用与 `_raw/c/01b/` 的 38 份原始响应逐条相符，另 9 条现场重抓 abs 页全符（含被误引的 2311.03054=AnyText；原始响应在 `_raw/review/01b/`），DoReMi 由审收方补核升 ✅；锚读到含关键词的那一行共 70 余处，行号修正 3 处（MergeLM 的 DARE 链接行 `README.md:5`→`:7` 两处；SmoothQuant "ICML 2023" 原锚 README:2 只是论文链接行→改引 abs 页 Comments）。**内容级修正 6 处**：①"TRL 无 distill trainer"→TRL `experimental/minillm` 等实验件实存；②"llm-compressor 无蒸馏模块"→有 QAD modifier + `distill_teacher`；③Distil-Whisper 的 <1% WER 是**分布外**评测集（原写"同分布"，与 README 原文相反）；④Model Soups"ICML 2022 最佳论文"——审收复抓 icml.cc 奖项页无该文，已删；⑤"KD 通用工具箱缺位"收紧为"独立 KD 库缺位、框架内蒸馏件不缺"（§0/§5.2/§5.4/§8.6 同步）；⑥PI 的 transformers 实现锚由审收用本机跨线克隆补上（docstring 署名 /u/kaiokendev）。**升级 2 处**：pytorch/ao 许可（LICENSE 文本即 BSD-3-Clause，⚡→✅）、Neural Magic 被 Red Hat 收购（`sparseml/README.md:28-30`，⚡→✅）。另补锚 2 处（AWQ 最佳论文 `README.md:58`、LongLoRA Oral `README.md:36`）。口径备注：`microsoft/LMOps/minillm` 的 venue 以 abs 页 Comments "Published as a conference paper in ICLR 2024" 为准；40 个涉及仓 `git status --porcelain` 的脏项 mtime 全在工人窗口（11-28 05:13–05:38）之前，属别线遗留（llama.cpp 的 `strace使用.md`、各仓 `.understand-anything/`、distil-whisper 的 `deepwiki/`），工人未污染。

## 0. 结论速览（5 条以内，决策者 30 秒读完）

1. **量化生态三层切分成立且各层正交**（§3.1）：算法层（GPTQ/AWQ/SmoothQuant/AQLM/QuIP#/HQQ/EETQ/AutoRound）只产出"量化权重+缩放参数"；运行时内核层（bitsandbytes/llm-compressor/TorchAO/AutoGPTQ/AutoAWQ）负责反量化 GEMM 与训练集成；交换格式层（GGUF/llama.cpp）定义单文件分发与 k-quant 位打包。选型的第一问不是"哪个算法"，而是"部署到哪个运行时"。
2. **合并谱系主线 = 任务向量空间的一路去噪**（§2.1）：Soup（直接平均）→ Task Arithmetic（差值向量算术）→ TIES（符号选举+去冗余）→ DARE（随机丢弃+重标定），mergekit 把它们统一成 YAML 配置里的方法枚举（`mergekit/README.md:349-351` ✅）；与 Mapping 族（02 卡）的界：merge 处理**同基座同构**检查点，mapping 处理**跨初始化/跨架构**的重基准与缝合。
3. **蒸馏子族四行里三行归类错位**（§5、§8）：distilabel 是合成数据/反馈平台、Distil-Whisper 与 DistilBERT 是模型产物不是方法；清单内**没有以 KD 为主业的独立工具箱**（torchao `torchao/` 目录 grep "distill" 零命中，审收复跑 ✅）；方法级 KD 实现散在框架内——LMOps 合集仓里的 MiniLLM（逆向 KL）+ DPKD、llm-compressor 的 QAD modifier、TRL experimental 的 `MiniLLMTrainer`/`gkd`（审收修正）。
4. **稀疏三形态与硬件落差**（§4.3）：非结构化 50% 剪枝在稠密 GPU 上**零加速**（只省盘不省时）；2:4 结构化稀疏有 Ampere+ Tensor Core 背书但需训练期配合（torchao 以 `KElementGrouper(k=4)+NMSparseConstraint(n_nonzero=2)` 模式支持，`torchao/prototype/pat/README.md:95` ✅）；结构化通道/头剪枝有真实加速但必须配恢复训练（LLM-Pruner 走 LoRA，Sheared 走 50B token 级继续预训练）。
5. **压缩可组合但顺序敏感**（§3.3/§6.2）：SVD-LLM 仓内置 `svdllm_gptq.sh`（先白化 SVD 再 GPTQ）是"低秩→量化"组合的一手实证；合并必须在**全精度/反量化**域做（GGUF 与 GPTQ checkpoint 互不兼容）；Sheared LLaMA 的第二阶段是**继续预训练而非蒸馏**——原清单"剪枝+蒸馏=Sheared"表述与仓内实现不符（`princeton-nlp/LLM-Shearing/README.md:42` ✅）。

## 1. 问题地图

本卡覆盖 A 族六个子家族（merge 8 / quant 15 / prune 9 / distill 6 / lowrank 5 / context 9 = 52 行），共同问题是：**在不（或尽量不）重训的前提下改变模型的体积、速度、能力构成或上下文容量**。六者的关系可以放进一个"操作对象"坐标系：

- **动权重数值（不动结构）**：量化（离散化）、合并（权重空间组合）、低秩压缩（子空间截断）；
- **动权重拓扑（动结构）**：剪枝（置零/删通道/删头/删层）、架构扩展（MoE 化、扩上下文）；
- **动训练信号（要训练）**：蒸馏（教师→学生）——这是六者中唯一必须开训练循环的，因此它与 01a（PEFT/训练框架）的接口最近，与 PTQ 系（免训练）的距离最远。

```mermaid
graph LR
  subgraph 免训练/轻校准
    Q[量化 PTQ] --- M[合并] --- LR[低秩压缩] --- P[剪枝]
  end
  subgraph 要训练
    D[蒸馏] --- QAT[QAT 量化感知训练]
    CL[LongLoRA 长上下文微调]
  end
  subgraph 内核与格式
    K[bitsandbytes/TorchAO/llm-compressor] 
    F[GGUF/llama.cpp]
  end
  Q --> K --> F
  LR -->|白化后 GPTQ| Q
  P -->|Sheared: 结构化剪枝+继续预训练| D2[继续预训练]
  M -->|合并后可再量化| Q
  PI[位置编码外推 PI/YaRN/LongRoPE] --> C[长上下文]
  AT[注意力内核 FlashAttention/xformers] --> C
  MOE[MoE 扩展 Megablocks/DeepSpeed-MoE] -.参数容量轴，与上下文正交.-> C
```

**与别的族的接口**：蒸馏的"教师信号"来自训练框架族（01a 的 TRL/DeepSpeed）；MoE/内核向上衔接部署族（06 卡的推理引擎）；量化产物的消费端是 06 卡的 conv/infer 仓（GGUF→llama.cpp、compressed checkpoints→vLLM）；合并的"同构"前提由 02 卡 mapping 族负责打破（跨架构缝合、re-basin）。原清单把六者塞进"改造模型"一大类没错，但**蒸馏与 PTQ 系的工程性质完全不同**（要 GPU 时 vs CPU 分钟级），这是本卡最重要的分层结论。

### 全景表（52 行 = `research/_views/01b.tsv` 行数）

| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | 知识源 | 备注 |
|---|---|---|---|---|---|---|---|
| mergekit | arcee-ai/mergekit | 7494 | LGPL-3.0 | 2026-10-31 | clone | DW TRUE_100 | 方法最全的一站式合并器 |
| Model Soup | mlfoundations/model-soups | 532 | MIT | 2024-07-15 | clone | DW TRUE_100 | uniform/greedy soup |
| Task Arithmetic | mlfoundations/task_vectors | 551 | none | 2024-01-11 | clone | DW TRUE_100 | 任务向量加减/否定 |
| DARE | yule-BUAA/MergeLM | 876 | none | 2024-05-05 | clone | repo-docs | ICML 2024；原命中 yjyddq/DARE 同名异物已纠（§8） |
| TIES-Merging | prateeky2806/ties-merging | 225 | BSD-3-Clause | 2024-02-03 | clone | DW TRUE_100 | Trim/Elect/Disjoint-Merge |
| LoraHub | sail-sg/lorahub | 671 | MIT | 2024-07-22 | clone | DW TRUE_100 | COLM 2024，LoRA 黑盒组合 |
| PEFT-merge | —(generic) | — | — | — | — | — | 泛称条目（ERRATA-FORMAL §2） |
| Frankenmerge / 层拼接 | —(generic) | — | — | — | — | — | 泛称条目；mergekit graph 路线即其实体化（§2.1） |
| GPTQ | IST-DASLab/gptq | 2401 | Apache-2.0 | 2024-03-27 | clone | repo-docs | ICLR 2023 算法原版 |
| AutoGPTQ | AutoGPTQ/AutoGPTQ | 5067 | MIT | 2025-04-11 | 软链 | repo-docs | 已归档（ERRATA-FORMAL §5） |
| AWQ | mit-han-lab/llm-awq | 3667 | MIT | 2025-07-17 | 软链 | DW 既有单元 | MLSys 2024 Best Paper |
| AutoAWQ | casper-hansen/AutoAWQ | 2343 | MIT | 2025-05-11 | clone | repo-docs | 已归档（ERRATA-FORMAL §5） |
| bitsandbytes | bitsandbytes-foundation/bitsandbytes | 8556 | MIT | 2026-11-25 | 软链 | DW TRUE_100 | 运行时内核层 |
| llm-compressor | vllm-project/llm-compressor | 3995 | Apache-2.0 | 2026-11-27 | 软链 | DW TRUE_100 | vLLM 生态压缩流水线 |
| AQLM | Vahe1994/AQLM | 1332 | Apache-2.0 | 2026-02-26 | clone | repo-docs | 加性量化 + PV-Tuning |
| HQQ | dropbox/hqq | 964 | Apache-2.0 | 2026-11-23 | clone | DW TRUE_100 | 改名 mobiusml/hqq（ERRATA-FORMAL §4） |
| EETQ | NetEase-FuXi/EETQ | 205 | Apache-2.0 | 2026-03-25 | clone | repo-docs | INT8 weight-only 内核 |
| QuIP# | Cornell-RelaxML/quip-sharp | 613 | GPL-3.0 | 2024-10-29 | clone | repo-docs | 2-bit；GPL 许可独此一家 |
| SmoothQuant | mit-han-lab/smoothquant | 1707 | MIT | 2024-07-12 | 软链 | DW 既有单元 | ICML 2023，MIT Han Lab（原清单写“英伟达”错，§8） |
| AutoRound | intel/auto-round | 1708 | Apache-2.0 | 2026-11-27 | clone | DW TRUE_100 | Intel； signings/舍入 PTQ |
| GGUF / llama.cpp 量化 | ggml-org/llama.cpp | 136485 | MIT | 2026-11-27 | 软链 | DW 既有单元 | k-quant/i-quant 家族；v1.1.0 见 ERRATA-FORMAL §9 |
| MQBench | ModelTC/MQBench | 890 | Apache-2.0 | 2025-04-20 | clone | repo-docs | 量化**基准**非 QAT 工具（§8） |
| TorchAO QAT | pytorch/ao | 3038 | none(本地 LICENSE 见正文) | 2026-11-25 | 软链 | DW 既有单元 | PyTorch 原生 QAT/PTQ |
| SparseGPT | IST-DASLab/sparsegpt | 904 | Apache-2.0 | 2024-08-20 | clone | repo-docs | ICML 2023 一次性剪枝 |
| Wanda | locuslab/wanda | 882 | MIT | 2024-08-09 | clone | DW TRUE_100 | 权重×激活幅度打分 |
| LLM-Pruner | horseee/LLM-Pruner | 1146 | Apache-2.0 | 2024-10-07 | clone | repo-docs | NeurIPS 2023 结构化剪枝 |
| Sheared LLaMA | princeton-nlp/LLM-Shearing | 643 | MIT | 2024-03-04 | clone | repo-docs | ICLR 2024 剪枝+继续预训练 |
| SparseML | neuralmagic/sparseml | 2141 | Apache-2.0 | 2025-06-02 | clone | DW TRUE_100 | 已归档；“2026-11 活跃”声明已证伪（ERRATA-FORMAL §9） |
| SparseZoo | neuralmagic/sparsezoo | 388 | Apache-2.0 | 2025-06-02 | clone | repo-docs | 已归档（ERRATA-FORMAL §5） |
| DSnoT | zyxxmu/DSnoT | 51 | none | 2024-04-09 | clone | repo-docs | ICLR 2024 训练自由微调稀疏 LLM |
| SNIP | —(generic) | — | — | — | — | — | 泛称条目；来源标注“Intel”与 DSnoT 不符（§8） |
| 2:4 结构化稀疏 | —(generic) | — | — | — | — | — | 泛称条目；硬件落差见 §4.3 |
| distilabel | argilla-io/distilabel | 3471 | Apache-2.0 | 2026-11-23 | clone | DW TRUE_100 | **合成数据/反馈平台非蒸馏方法**（§5、§8） |
| MiniLLM | microsoft/LMOps | 4482 | MIT | 2026-09-15 | 软链 | DW 既有单元 | 已归档（ERRATA-FORMAL §5）；MiniLLm 为子目录 |
| Distil-Whisper | huggingface/distil-whisper | 4117 | MIT | 2025-01-08 | 软链 | DW 既有单元 | HF **模型仓**非方法（§5） |
| DistilBERT | —(HF 模型行) | 1152 | apache-2.0 | 2024-05-06 | — | — | HF 模型行非代码仓（§5） |
| Gemma/Phi 蒸馏配方 | —(generic) | — | — | — | — | — | 泛称条目（各家 logit 蒸馏配方） |
| KD 通用工具箱 | —(generic) | — | — | — | — | — | 泛称条目；清单内无独立 KD 库、框架内蒸馏件不缺（§5.2，审收修正） |
| TensorLy | tensorly/tensorly | 1694 | none(BSD, 见正文) | 2026-11-27 | 软链 | DW 既有单元 | 张量分解通用库 |
| LoRA 分解分析 | —(generic) | — | — | — | — | — | 泛称条目 |
| SVD-LLM | AIoT-MLSys-Lab/SVD-LLM | 309 | Apache-2.0 | 2025-08-28 | clone | repo-docs | ICLR 2025 truncation-aware SVD |
| 低秩压缩 | —(generic) | — | — | — | — | — | 泛称条目；SVD-LLM 即其实体 |
| Block/Tensor 分解压模型 | —(generic) | — | — | — | — | — | 泛称条目 |
| YaRN | jquesnelle/yarn | 1821 | MIT | 2024-04-17 | clone | DW TRUE_100 | ICLR 2024 NTK-by-parts+注意力温度 |
| LongRoPE | microsoft/LongRoPE | 291 | MIT | 2025-10-28 | 软链 | DW 既有单元 | ICML 2024 非均匀重标 |
| LongLoRA | JIA-Lab-research/LongLoRA | 2685 | Apache-2.0 | 2024-08-14 | clone | repo-docs | ICLR 2024 Oral；改名仓（ERRATA-FORMAL §4） |
| Position Interpolation | —(unresolved) | 0 | none | 2017-02-16 | — | — | 同名异物；Meta 官方无独立仓（§8、ERRATA-FORMAL §8） |
| FlashAttention | Dao-AILab/flash-attention | 25356 | BSD-3-Clause | 2026-11-26 | 软链 | DW 既有单元 | 精确注意力内核（IO-aware） |
| xformers | facebookresearch/xformers | 10584 | none(BSD/Apache 双许可) | 2026-11-26 | clone | DW 既有单元 | Meta 可组合注意力算子库 |
| Megablocks | databricks/megablocks | 1597 | Apache-2.0 | 2026-03-25 | clone | DW TRUE_100 | 已归档；MoE block-sparse 训练 |
| DeepSpeed-MoE | deepspeedai/DeepSpeed | 43369 | Apache-2.0 | 2026-11-27 | 软链 | DW 既有单元 | DeepSpeed 主仓内的 MoE 模块 |
| 模型增长/Upcycling | —(generic) | — | — | — | — | — | 泛称条目；sparse upcycling 论文级路线 |

## 2. 子家族：模型合并（merge）

### 2.1 方法谱系

合并的研究对象是**同基座、同架构**的一组检查点（各自分叉微调而来），核心发现是：它们的权重落在同一个损失盆地（linear mode connectivity），因此可以直接在参数空间做算术。谱系是一条"从朴素平均到逐步去噪"的直线：

1. **Model Soups**（arXiv 2203.05482 ✅，Wortsman，ICML 2022；工人原写"最佳论文"，审收复抓 icml.cc/virtual/2022/awards_detail 无该文，已删）：同一预训练模型在不同超参下微调出的多个检查点，直接权重平均（uniform soup）或按验证集贪心加入（greedy soup）就能涨点，推理开销为零。仓内 `main.py:121` 的 uniform soup 就是逐状态字典乘 `1./NUM_MODELS` 累加，朴素到没有超参。
2. **Task Arithmetic**（2212.04089 ✅，Ilharco，ICLR 2023）：把"微调后权重 − 预训练权重"定义为**任务向量**，任务向量可加（多任务）、可减/取负（遗忘任务、去偏差）、可做类比组合（A:B = C:D）。`src/task_vectors.py:4` 的 `TaskVector` 类直接用 `__add__`/`__neg__` 运算符重载实现这套算术（`:25`/`:41`）。
3. **TIES-Merging**（2306.01708 ✅，Yadav，NeurIPS 2023）：指出多任务向量直接相加有两大干扰——**符号冲突**（同参一正一负互相抵消）与**冗余**（微调改动大部分是无关小量）。解法三步：Trim（按幅度只留前 20% 改动）→ Elect Sign（逐参数对保留部分做符号投票）→ Disjoint Merge（同号参数求平均）。官方仓把逻辑写在 `src/model/merge.py:64`（task_vectors）起，MergeLM 统一实现里 ties 的默认剪枝率 0.8 见 `yule-BUAA/MergeLM/model_merging_methods/merging_methods.py:418`。
4. **DARE**（2311.03099 ✅，Yu Le，ICML 2024）：更激进的发现——微调 delta 的 **90%~99% 可以随机置零**而不损失能力（置零后按 1/(1−p) 重标定），多个模型的稀疏化 delta 再平均即可互相"白嫖"能力（论文标题即 Language Models are Super Mario）。DARE 可以作为任意合并方法的前置预处理。注意 arXiv ID 以仓内 README 为准是 **2311.03099**（`yule-BUAA/MergeLM/README.md:7` ✅；审收改行号，原写 :5），社区常被引错成 2311.03054（该 ID 实为 AnyText，审收复抓 abs 页 ✅）。
5. **LoraHub**（2307.13269 ✅，Huang Chengsong，COLM 2024）：把合并对象从全量检查点换成 **LoRA 适配器**——随机组合多个任务的 LoRA、在少量样本上用带 L1 正则的黑盒优化学组合系数，实现免梯度回传的跨任务泛化（`sail-sg/lorahub/lorahub/algorithm.py:137` L1 正则、`:144` get_score 打分循环）。
6. **工程收口 = mergekit**（arcee-ai/mergekit，7494★）：把上述全部方法做成 YAML 里的一个枚举值，README 的方法表（`README.md:349-353`）列全 task_arithmetic/ties/dare_linear/dare_ties/model_stock/breadcrumbs 等；现代实现里 TIES/DARE 被重构为"广义任务算术 + 稀疏化过滤器"（`mergekit/merge_methods/generalized_task_arithmetic.py:65` 的 `SparsificationMethod.magnitude_outliers` ✅），即同一条任务向量流水线换 filter 即换算法。DeepWiki 总览（33 页）另显示它还有 **LoRA 提取、MoE 合并、进化搜索合并、多层自定义图合并**（`_views` 指向的 DW INDEX 第 4 章全列）——原清单里"Frankenmerge/层拼接""PEFT-merge"两个泛称条目的实体化身就是 mergekit 的 graph/passthrough 层选择与 LoRA 路线，无需另找仓。

**与 Mapping 族（02 卡）的划界（一句）**：merge 的输入检查点必须**同初始化分叉、同架构同拓扑**（差一个 permutation 都会退化成噪声），跨初始化/跨架构的对齐（re-basin、最优传输融合、网络缝合 stitch）是 02 卡 Mapping 族的领地——本卡 52 行内没有任何 mapping 仓，边界干净。

### 2.2 工具横评

| 仓 | 定位 | 机制核心 | 维护 | 本地/DW |
|---|---|---|---|---|
| arcee-ai/mergekit | 一站式合并 CLI/库 | YAML→DAG，方法枚举+过滤器 | 活跃 2026-10（⚠️ ERRATA-FORM §9：非 11 月） | clone/DW TRUE_100 |
| mlfoundations/model-soups | Soup 论文原版 | uniform/greedy 平均 | 停更 2024-07（论文仓常态） | clone/DW TRUE_100 |
| mlfoundations/task_vectors | 任务算术原版 | TaskVector ± 运算 | 停更 2024-01 | clone/DW TRUE_100 |
| yule-BUAA/MergeLM | DARE 原版+统一合并基线 | DARE 随机置零 + 10 余方法统一实现 | 停更 2024-05 | clone/repo-docs |
| prateeky2806/ties-merging | TIES 原版 | trim/elect/disjoint | 停更 2024-02 | clone/DW TRUE_100 |
| sail-sg/lorahub | LoRA 组合 | 黑盒系数优化+L1 | 停更 2024-07 | clone/DW TRUE_100 |

技术对比：六个仓里只有 mergekit 是"工具"（可配置、可扩展、纯 CPU 可跑、README:37 明言无需训练数据），其余五个是论文参考实现——代码即论文附录，接口只为复现实验服务（model-soups 的 main.py 绑死 ImageNet/文本分类管线）。MergeLM 的独特价值是**横向可比**：一套 dataloader/评测骨架下实现 averaging/Fisher/RegMean/TIES/DARE/task arithmetic 等十余方法（`merging_methods.py:57` task_arithmetic、`:266` regmean、`:418` ties），做合并算法消融时应从它起步。

### 2.3 批判

- **同构前提是最脆的假设**：以上全部方法在"检查点来自同一预训练权重"时才成立；不同随机种子从头训的两个模型直接合并≈平均噪声（这正是 02 卡 re-basin 要解的问题）。实践中从不同 LoRA rank/学习率分叉的检查点合并质量也会滑落，且没有任何仓提供"可合并性体检"工具。
- **榜单刷分与"免费能力"的夸大**：MergeLM README:16 自豪地记录 merged 模型 supermario_v2 曾登顶 Open LLM Leaderboard 7B——这恰恰是后来社区批评的合并模型刷榜污染案例；"Super Mario 式白嫖能力"在数学/代码等**能力互补且训练数据同分布**的模型间成立，跨数据源（不同 SFT 语料）的合并收益远小于论文叙事（⚡ 推断，依据是 TIES/DARE 论文自己的实验均构造于同源指令微调）。
- **TIES 的选举是逐参数独立投票**，没有参数间结构信息（同一行权重被不同模型投成相反符号时只能二选一），DSnoT 式的迭代精修思路（§4.1）未被带回合并族；greedy soup 依赖验证集且对加入顺序敏感。
- **负结果视角**：任务向量取负（遗忘某任务）在控制任务上并非零副作用（Task Arithmetic 论文自己报告 negation 会小幅伤害控制任务）；LoraHub 的黑盒优化在 OOD 任务上增益不稳定，其 COLM 版本与 arXiv v1 间结论有修订（仓内 README:3 引 2307.13269，2023-07 首发版）。
- **评测陷阱**：合并论文普遍用 5~20 个任务的 zero-shot 平均分报告，缺少"合并后模型的不确定性/校准是否被破坏"的检验；mergekit 对此也无内置评测，用户容易只看 leaderboard。

### 2.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 多个同源 SFT 检查点融合涨点 | mergekit（ties 或 dare_ties） | TIES 去干扰、DARE 前置稀疏化，两者在 mergekit 里是配置项 |
| 只有 LoRA 适配器、想跨任务泛化 | LoraHub（或 mergekit LoRA 合并） | 免全量权重操作，系数可学 |
| 做合并算法研究/消融 | MergeLM | 统一骨架下十余方法可比 |
| 想要"训练免费"的最稳基线 | uniform/greedy soup | 零超参、可回退（greedy 逐个验收） |
| 检查点异构/跨架构 | 本族无解 → 02 卡 mapping 线 | 重基准/缝合是前置条件 |

## 3. 子家族：量化（quant）

### 3.1 方法谱系与三层切分

**三层切分（必答①）**。原清单把 15 个量化条目平铺成一张表，掩盖了它们其实分属三个互补层：

| 层 | 回答的问题 | 本卡成员 | 产出物 |
|---|---|---|---|
| **算法层**（怎么算出最优的量化参数） | 给定比特数与格式，如何最小化重建误差 | GPTQ、AWQ、SmoothQuant、AQLM、QuIP#、HQQ、EETQ、AutoRound | 量化权重 + scale/zero/codebook |
| **运行时内核层**（怎么高效算反量化乘法/训练） | 部署侧用哪个库加载与前向 | bitsandbytes、TorchAO、llm-compressor、AutoGPTQ、AutoAWQ | PyTorch 扩展/算子 |
| **交换格式层**（怎么打包分发） | 一个文件拷到任何机器就能跑 | GGUF / llama.cpp 量化 | 单文件 + 元数据 + 位打包 |

三层可自由组合但有粘性：GPTQ 算法既有 IST-DASLab 原版也有 AutoGPTQ 封装，还能被打包进 GGUF；但一个 AWQ checkpoint 换到 bitsandbytes 运行时就需要重转换——**算法层的选择会被运行时层部分锁定**。

算法层的谱系沿"误差建模"展开：

1. **GPTQ**（2210.17323 ✅，Frantar，ICLR 2023）：把 OBQ/OBS 二阶信息（Hessian 逆）近似搬到 LLM 规模，逐层逐列量化并用剩余未量化列的梯度补偿误差——仓内 `gptq.py:17` 的 `GPTQ` 类里 `H` 的 Cholesky 分解三连（`gptq.py:101-103` ✅）就是这套二阶补偿的实装。一次校准（128 条序列）产出 3/4-bit 权重，W4A16。
2. **SmoothQuant**（2211.10438 ✅，Xiao Guangxuan——**MIT Han Lab，非英伟达**，§8 勘误）：解决 W8A8 全量化时激活离群值难覆盖的问题，把激活的难度**按 α 指数迁移给权重**：`s = act^α / w^(1-α)`（`smoothquant/smoothquant/smooth.py:34-35` ✅），随后权重和激活都好量化。这是唯一主攻 INT8 W8A8 的条目，与 W4A16 系目标不同。
3. **AWQ**（2306.00978 ✅，Lin Ji，MLSys 2024 最佳论文，`README.md:58` ✅）：观察到约 1% 的权重通道对激活分布特别重要，**不量化选择而是等比例缩放保护**——逐通道搜索缩放因子（`awq/quantize/auto_scale.py:87` `auto_scale_block` ✅，`:34` `scale_ln_fcs` 把缩放吸收进 LayerNorm）。免反向传播、跨域鲁棒是其卖点。
4. **AQLM**（2401.06118 ✅，Egiazarian）+ **PV-Tuning**（2405.14852 ✅，Malinovskii）：把权重量化升级为**加性矢量量化**（多本码书之和逼近原矩阵，`src/aq.py:46-47` `num_codebooks`/`nbits_per_codebook` ✅），主打 2-bit 极限；PV-Tuning 用直通估计之外的微调进一步压误差，是 2-bit 段当时的 SOTA。
5. **QuIP#**（2402.04396 ✅，Tseng，ICML 2024）：同样 2-bit 段，两条数学武器——Hadamard 旋转让权重更"各向同性"（incoherence）、格点码书（E8 lattice）让量化点分布更优。GPL-3.0 许可在整张量化表里独此一家（兼容性注意）。
6. **HQQ**（无 arXiv，官方引用是 Dropbox 博客 "HQQ quantization"，URL 已核 ✅ 2026-11-28）：半二次优化直接解出 scale/zero，**免校准数据**（`dropbox/hqq/Readme.md:7` "skips the need for calibration data" ✅；核心 `hqq/core/quantize.py:77` `def quantize`）。2025 年从 mobiusml 迁到 Dropbox 名下（ERRATA-FORMAL §4）。
7. **EETQ**（NetEase 网易伏羲，无 arXiv）：INT8 weight-only 推理内核，GEMM 改编自 FasterTransformer 的 fpA_intB kernel（`README.md:18-19` ✅）——严格说它是"算法+内核"小合体，但其价值主要在内核速度，归入算法层是勉强按原清单摆放。
8. **AutoRound**（2309.05516 ✅ SignRoundV1，Cheng Wenhua，Intel）：把"舍入方向"当可学习变量，用带符号梯度 descent 少量迭代（200 步量级）逼近 QAT 精度而保持 PTQ 成本——README 口号"PTQ-Level Efficiency, QAT-Level Accuracy"（catalog desc ✅）。2025-12 的 SignRoundV2（2512.04746 ✅）把极低比特段差距继续收窄。

**PTQ 与 QAT 的现实分界（必答①后半）**：PTQ=冻结模型、只用少量校准数据解量化参数（GPTQ/AWQ/SmoothQuant/HQQ/EETQ/QuIP#/AQLM 皆然，CPU~单卡分钟到小时级）；QAT=插入伪量化节点进训练循环、随任务训练收敛（清单内唯一原生 QAT 工具是 **TorchAO**，`torchao/quantization/qat/` 独立子包 ✅）。**中间地带**比教科书划分热闹：AutoRound 对舍入变量做梯度步但冻结原权重（论文仍归 PTQ）；AQLM 的 PV-Tuning 与 llm-compressor 的 finetune 管线都允许"量化后微调"——工程上真正的问题不是 PTQ/QAT 二分，而是**允许动多少参数、多少数据、多少步**。

### 3.2 工具横评

| 仓 | 层 | 位宽/目标 | 许可 | 维护 | 本地/DW |
|---|---|---|---|---|---|
| IST-DASLab/gptq | 算法 | W2-4 A16 | Apache-2.0 | 停更 2024-03 | clone/repo-docs |
| AutoGPTQ/AutoGPTQ | 内核+封装 | GPTQ 全家 | MIT | **已归档** 2025-04 | 软链/repo-docs |
| mit-han-lab/llm-awq | 算法 | W4 A16 | MIT | 2025-07 | 软链/DW 既有 |
| casper-hansen/AutoAWQ | 内核+封装 | AWQ | MIT | **已归档** 2025-05 | clone/repo-docs |
| bitsandbytes-foundation/bitsandbytes | 内核 | LLM.int8 + NF4 | MIT | 活跃 2026-11-25 | 软链/DW TRUE_100 |
| vllm-project/llm-compressor | 内核+流水线 | oneshot PTQ+微调 | Apache-2.0 | 活跃 2026-11-27 | 软链/DW TRUE_100 |
| pytorch/ao | 内核 | PTQ+QAT 原生 | BSD-3-Clause（LICENSE:1-13 ✅：Meta 2023 + Arm 2024–2026 双版权头、同一条 BSD-3 文本；审收由 ⚡ 升 ✅） | 活跃 2026-11-25 | 软链/DW 既有 |
| dropbox/hqq | 算法 | 2-8bit 免校准 | Apache-2.0 | 活跃 2026-11-23 | clone/DW TRUE_100 |
| Vahe1994/AQLM | 算法 | 2-bit 加性量化 | Apache-2.0 | 2026-02 | clone/repo-docs |
| Cornell-RelaxML/quip-sharp | 算法 | 2-bit | **GPL-3.0** | 停更 2024-10 | clone/repo-docs |
| NetEase-FuXi/EETQ | 内核偏 | INT8 W8A16 | Apache-2.0 | 2026-03 | clone/repo-docs |
| mit-han-lab/smoothquant | 算法 | INT8 W8A8 | MIT | 停更 2024-07 | 软链/DW 既有 |
| intel/auto-round | 算法 | 2-8bit 舍入优化 | Apache-2.0 | **活跃 2026-11-27**（README:56 2026/11 RRQ 新闻 ✅） | clone/DW TRUE_100 |
| ggml-org/llama.cpp | 格式+内核 | k-quant/i-quant 家族 | MIT | 活跃（v1.1.0 见 ERRATA-FORMAL §9） | 软链/DW 既有 |
| ModelTC/MQBench | **评测基准** | 算法×后端可比性 | Apache-2.0 | 2025-04 | clone/repo-docs |

bitsandbytes 的历史地位由两篇论文撑起：LLM.int8()（2208.07339 ✅，向量级量化+离群值 FP16 旁路）与 QLoRA 的 NF4（2305.14314 ✅，README:218 直接引）；`bitsandbytes/nn/modules.py:504` `Linear4bit`、`:1018` `Linear8bitLt` 是两种加载入口。llm-compressor 是 vLLM 生态的收编者（oneshot 入口 `src/llmcompressor/entrypoints/oneshot.py:409` ✅），AutoGPTQ/AutoAWQ 双双归档（ERRATA-FORMAL §5）后，活跃维护的 PTQ 封装事实上收敛到 llm-compressor/TorchAO/auto-round 三家。GGUF 层：量化枚举与位打包定义在 ggml 头文件（`ggml/include/ggml.h:413` `GGML_TYPE_IQ4_XS=23`、`:470` `GGML_FTYPE_MOSTLY_IQ4_XS` ✅），`convert_hf_to_gguf*.py`/`gguf-py` 是格式转换与读写的官方工具链。

### 3.3 批判（含失效模式与评测陷阱）

- **评测陷阱：perplexity ≠ 能力**。GPTQ/AWQ 一系普遍用 WikiText2 ppl 报告"几乎无损"，但代码生成、多步推理在 4-bit 以下衰减远快于 ppl（MQBench 的立身之本正是"同一算法换硬件/后端结论会漂"，2111.03759 ✅）；MQBench 本身也被原清单错标为 QAT 工具（§8）。
- **格式碎片化是真实失效模式**：GPTQ checkpoint（Marlin/exllama 内核）、AWQ checkpoint、GGUF 的 Q4_K_M 三者互不兼容，模型一旦走进某个格式，换推理引擎就要重走校准——这是"算法层被运行时层锁定"的另一面。合并操作必须在反量化后做（GGUF 无法直接参与 mergekit 的 safetensors 流水线）。
- **离群值路线分裂**：SmoothQuant（迁移难度给权重，W8A8）与 AWQ（缩放保护通道，W4A16）解的是同一个离群值现象但方向相反，选择取决于目标是 INT8 kernel 还是 4-bit 显存；LLM.int8() 的 FP16 旁路则把问题交给 kernel 内分支，三者不可互相替代。
- **2-bit 段的军备竞赛尚未收敛**：AQLM(2024-01)→QuIP#(2024-02)→PV-Tuning(2024-05)→SignRoundV2(2025-12) 四连更替，每代 SOTA 差距在 1 个 ppl 点内，且全部需要消费级 GPU 上的专用 kernel（AQLM 自带 CUDA kernel、QuIP# 的 quiptools）——**研究领先≠工程可用**，llama.cpp 生态至今默认不超过 4-bit 主流档。
- **归档即风险**：AutoGPTQ/AutoAWQ 停摆后，社区 checkpoint 仍大量是这两家格式，修复只能靠 llm-compressor 的兼容层（其 README 未明言支持迁移，⚠️ 待核）。
- **负结果视角**：HQQ 免校准的代价是没有数据分布信息，对激活离群值猛的新架构（如某些 MoE）需要额外处理（Readme.md 自述快速量化场景，未声称极限精度）；EETQ 这类单一 INT8 kernel 路线在 FP8 硬件普及后生存空间被压（⚡ 推断）。

### 3.4 选型

| 需求 | 推荐 |
|---|---|
| vLLM 生产部署 4/8-bit | llm-compressor（oneshot PTQ，vLLM 原生消费） |
| 训练内量化（QLoRA 系） | bitsandbytes（NF4）或 TorchAO |
| QAT 原生 PyTorch | TorchAO `qat/` 子包 |
| 无校准数据、快速量化 | HQQ |
| 极限 2-bit 压缩、有 GPU 调参预算 | AQLM(+PV-Tuning) / QuIP# / auto-round SignRoundV2 |
| CPU/端侧单文件分发 | llama.cpp GGUF（k-quant 档位表选 Q4_K_M 起步） |
| INT8 W8A8 服务端 kernel | SmoothQuant 算法 + 对应 runtime（EETQ/FasterTransformer 系） |
| 量化算法横向评测 | MQBench（基准，非工具） |

## 4. 子家族：剪枝与稀疏（prune）

### 4.1 方法谱系

**非结构化（单权重置零）线**：

1. **SparseGPT**（2301.00774 ✅，Frantar，ICML 2023）：把 GPTQ 的二阶补偿思路搬到稀疏上——逐层解一个带稀疏约束的回归问题，一次性（one-shot）把 OPT-175B/BLOOM-176B 剪到 50% 稠密度而零样本掉点可控。仓内 `sparsegpt.py:17` `class SparseGPT`、`:48` `def fasterprune` ✅。同一仓还带 `quant.py`——作者顺手实现了量化，佐证剪枝与量化共享"逐层误差补偿"骨架。
2. **Wanda**（2306.11695 ✅，Sun Mingjie，ICLR 2024）：极简反卷——每个权重的重要性 = |W|×|激活|，逐行按幅度剪，**无需重建/无需 Hessian**，接近 magnitude pruning 但乘上激活统计后大幅更稳。`lib/prune.py:127` `prune_wanda`、`:214` `prune_sparsegpt` 同文件并列（✅），`main.py:35` 的 `--prune_method` 枚举 magnitude/wanda/sparsegpt 并支持 `prune_n/prune_m`（即 2:4 模式）。
3. **DSnoT**（2310.08915 ✅，Zhang Yuxin，ICLR 2024）：指出 SparseGPT/Wanda 产出的稀疏模型其实还有大量免费改进空间——冻结权重、只迭代优化**掩码**（剪谁不剪谁），用少量校准数据迭代"再生长/再剪除"（`lib/prune.py:422` `prune_DSnoT` ✅，`:483` 起的 regrow/prune metric 循环）。

**结构化（删通道/头/层）线**：

4. **LLM-Pruner**（2305.11627 ✅，Ma Xinyin，NeurIPS 2023）：依赖图分析找耦合结构单元，Taylor 展开估重要性，剪后用 LoRA 低成本恢复（README:196/212 的 `--lora_r 8` 恢复脚本 ✅；`LLMPruner/pruner/hf_llama_pruner.py:215` `TaylorImportance` ✅）。
5. **Sheared LLaMA**（2310.06694 ✅，Xia Mengzhou，ICLR 2024）：目标结构化剪枝（targeted pruning 按目标形状配宽）+ **继续预训练**（dynamic batch loading + DoReMi 数据配比，README:42 ✅、`:194` 引 DoReMi 2305.10429）——从 Llama-2-7B 剪出 1.3B/2.7B，作者称只用 3% 预训练成本达到同级开源模型水平（README:9 ✅）。**注意其二阶段是继续预训练而非蒸馏**（§8 勘误：任务书示例"剪枝+蒸馏=Sheared"与仓不符）。

**训练与仓库线**：SparseML/SparseZoo（Neural Magic）曾是稀疏化训练配方（recipe）与稀疏模型库的标准组合，双双 2025-06-02 归档（ERRATA-FORMAL §5/§9：原清单"2026-11 活跃"声明已证伪，直接引用不重做）；其历史贡献是把"recipe yaml→训练循环注入稀疏/量化约束"工程化。

**2:4 与硬件（必答③见 4.3）**：2:4 结构化稀疏（每 4 个连续权重删 2 个）有 NVIDIA Ampere+ sparse tensor core 的原生加速承诺（NVIDIA 白皮书 2104.08378 ✅，Mishra）；Wanda/SparseGPT 都能以 `prune_n=2, prune_m=4` 直接产出该模式（`main.py:35` 旁的参数 ✅）。

### 4.2 工具横评

| 仓 | 稀疏形态 | 恢复手段 | 维护 | 本地/DW |
|---|---|---|---|---|
| IST-DASLab/sparsegpt | 非结构化/2:4 | 逐层重建（内置） | 停更 2024-08 | clone/repo-docs |
| locuslab/wanda | 非结构化/2:4 | 无（one-shot） | 停更 2024-08 | clone/DW TRUE_100 |
| zyxxmu/DSnoT | 非结构化掩码精修 | 迭代掩码更新 | 停更 2024-04 | clone/repo-docs |
| horseee/LLM-Pruner | 结构化（通道/头） | LoRA 微调 | 停更 2024-10 | clone/repo-docs |
| princeton-nlp/LLM-Shearing | 结构化（目标形状） | 50B token 级继续预训练 | 停更 2024-03 | clone/repo-docs |
| neuralmagic/sparseml | 训练期稀疏+量化配方 | recipe 训练 | **归档** 2025-06 | clone/DW TRUE_100 |
| neuralmagic/sparsezoo | 稀疏模型仓库 | — | **归档** 2025-06 | clone/repo-docs |

学术原版仓全部停更在 2024（论文仓常态，ERRATA-FORMAL §6 已标注 stale_2y），工程接力棒实际转移到了 TorchAO（训练期 2:4，见下）与 vLLM（稀疏 kernel 消费端，06 卡）。

### 4.3 批判：三形态与硬件支持的落差（必答③）

- **非结构化 50%：精度好、速度零**。稠密 GPU 上按单个索引取权重毫无收益——SparseGPT/Wanda 的 50% 稀疏模型只在**存储/显存**上省一半，推理时间不变。要兑现加速需要专门 sparse kernel 生态（Neural Magic deepsparse 路线），而该生态 2025 年随 Red Hat 收购 Neural Magic（2025-01，`neuralmagic/sparseml/README.md:28` ✅）后于 2025-06-02 整批弃用——DeepSparse/SparseML/SparseZoo/Sparsify 同批（`README.md:30` ✅；SparseML archived=1，catalog ✅）——**非结构化剪枝在 2026 年的工程现实是"已死路线+学术存量"**（⚡ 推断，基于归档事实与无活跃接棒仓）。
- **2:4：硬件在、模型难来**。Ampere/Hopper sparse tensor core 承诺最高 2x，但 PTQ 式产出 2:4（Wanda/SparseGPT）精度损失明显大于同比例非结构化；训练期渐进稀疏（ SparseML recipe 式）才是正路但成本是完整训练。TorchAO 给出了 2026 年的新接口形态：稀疏被表达为 PAT（post-training transform? 其 prototype 模块）中的 pattern 约束——`torchao/prototype/pat/README.md:95` 明列 `KElementGrouper(k=4)` + `NMSparseConstraint(n_nonzero=2)` 即 2:4 的声明式表达 ✅。
- **结构化：唯一真加速、但最贵**。删通道/头直接缩 GEMM 尺寸，任何硬件都加速；代价是精度悬崖必须用恢复训练补——LLM-Pruner 用 LoRA（小时级）、Sheared 用继续预训练（50B tokens，README:9 称 3% 预训练成本 ✅，但这仍是"另一场训练"）。
- **评测陷阱**：剪枝论文习惯报"50% 稀疏 + zero-shot 7 任务均值"，掩盖两点——稀疏模型对长尾任务的衰减更陡；2:4 与非结构化的"50%"完全不同概念却常被同表比较。
- **负结果视角**：DSnoT 证明了既有 PTQ 剪枝产出被系统性低估（还有免费午餐），反过来说明 SparseGPT/Wanda 的掩码远非最优；Sheared 的成功依赖 Llama-2 这个"超配基座"，从弱基座剪枝的收益会大打折扣（论文自身对照，⚡）。

### 4.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 只想验证稀疏可行性（CPU/研究） | Wanda | 一张卡一次前向，无恢复训练 |
| 已有稀疏模型想白拿精度 | DSnoT | 冻结权重只调掩码，迭代便宜 |
| 要真实推理加速（删结构） | LLM-Pruner + LoRA 恢复；预算足则 Sheared 路线 | 结构化才有 kernel 收益 |
| 训练期 2:4 + PyTorch 栈 | TorchAO prototype（PAT 约束式） | 活跃维护、声明式接口 |
| 找稀疏预训练模型 | SparseZoo（存量，归档只读） | 注意不再更新 |

## 5. 子家族：蒸馏（distill）

### 5.1 方法谱系与归类核查（必答④）

原清单蒸馏表六行，**逐行归类核查结论**（这是本卡最重要的勘误区）：

| 原清单行 | 核查结论 | 证据 |
|---|---|---|
| distilabel "合成数据+蒸馏流水线" | **不是蒸馏方法**。自述=「synthetic data and AI feedback」框架，用 LLM 生成/判别数据集 | `argilla-io/distilabel/README.md:34` ✅（"framework for synthetic data and AI feedback"） |
| MiniLLM "逆向 KL 蒸馏" | ✅ 是方法，但无独立仓——实现是 `microsoft/LMOps` 合集仓内的 `minillm/` 子目录 | `microsoft/LMOps/minillm/README.md:3` 引 2306.08543 ✅ |
| Distil-Whisper | **是模型仓不是方法**：HF 上发布的蒸馏版 Whisper 权重+模型卡（6x 快、49% 小、WER 差 <1%） | `huggingface/distil-whisper/README.md:8` ✅ |
| DistilBERT | **是 HF 模型行不是代码仓**（catalog kind=hf，slug 空） | 视图 01b.tsv:37 kind=hf ✅ |
| Gemma/Phi 蒸馏配方 | generic 泛称（ERRATA-FORMAL §2），各家 logit 蒸馏配方无独立仓 | — |
| KD 通用工具箱 "特征/关系/响应蒸馏" | generic 泛称；**清单内不存在独立的通用 KD 工具箱实体**（框架内蒸馏件见 5.2） | ERRATA-FORMAL §2 ✅ |

方法谱系本身：**DistilBERT**（1910.01108 ✅，Sanh，2019）确立"教师 logits 软标签 + 双头损失"的 BERT 压缩范式；**MiniLLM**（2306.08543 ✅，Gu Yuxian，ICLR 2024）针对 KL(KD 前向 KL) 的模式覆盖问题改用**逆向 KL + 教师混合采样**做生成模型蒸馏——arXiv 标题已更新为 "MiniLLM: On-Policy Distillation of Large Language Models"（abs 页 ✅ 2026-11-28），即官方现在直接以 on-policy distillation 自我定位；**Distil-Whisper**（2311.00430 ✅，Gandhi）是大模型伪标注（pseudo labelling）量产语音蒸馏数据的范例。同仓还有 **DPKD**（Direct Preference Knowledge Distillation，`LMOps/dpkd/README.md:1` ✅，无 arXiv 链接，论文 ID 未核实），显示 LMOps 是多个 KD 变体的合集而非 MiniLLM 专属仓。

### 5.2 工具横评（含"KD 通用工具箱是否缺位"的正面回答）

**正面回答：清单内没有以 KD 为主业的通用工具箱；"框架里也没有蒸馏件"不成立（审收修正，见下）。** 近邻仓核查：

- `pytorch/ao`：全仓 `grep -ril distill` **零命中**（2026-11-28 ✅）——量化/稀疏齐全、无 KD 模块；
- `vllm-project/llm-compressor`：定位 "compression built for production inference"（catalog desc），目录实有蒸馏件——`src/llmcompressor/modifiers/qad/`（Quantization-Aware Distillation，`qad/base.py:41` ✅）、`entrypoints/oneshot.py:477` 的 `distill_teacher` 参数 ✅、`core/session.py:104` 的 `teacher_model` ✅；工人原写"README 与目录均无蒸馏能力"经审收证伪；
- `tensorly/tensorly`：张量分解数学库，与 KD 无关；
- `microsoft/LMOps`：唯一的 KD **方法**集合，但是研究实现的拼盘（minillm/dpkd/promptist 等 20+ 子项目各自 README），不是可 pip install 的统一 KD API；
- DeepSpeedExamples（本地在盘）中 "distill" 命中仅 stable_diffusion/opsd 等无关目录 ✅——训练框架的示例库里也没有现成 LLM KD recipe。

结论：**"以 KD 为主业的通用工具箱"在清单内是空集，且这不是 A 阶段解析遗漏——它本来就没有独立实体可解析（kind=generic, skip_generic）**；但"框架里也没有蒸馏件"不成立。业界的真实形态是：KD 作为**训练框架/压缩框架的一个 trainer 或 modifier**散落在各项目内——审收修正工人原写"TRL 无 distill trainer"：TRL 稳定 API 确无，但 `trl/experimental/` 下有 `minillm`（`minillm/minillm_trainer.py:48` `class MiniLLMTrainer(GRPOTrainer)` ✅，即 on-policy 蒸馏被实现成带 reverse-KL advantage 的 RL 式 trainer，`minillm/minillm_config.py:37` ✅）、`gkd`、`distillation`、`iw_opd`、`server_distillation` 等实验件；LMOps 则是散装研究码，或由 2026 年新兴的 on-policy 蒸馏栈接管——LMOps 的 minillm README:7（2026 年更新）显式指出 MiniLLM 的 reverse-KLD on-policy 路线被 Thinking Machine Lab 的 on-policy distillation 博文引用、并链接其 `tinker-cookbook/distillation` 实现 ✅——**tinker-cookbook 不在本清单，列为待补候选（§11）**，本卡不为其编造条目。

| 仓 | 实体类型 | 机制 | 维护 | 本地/DW |
|---|---|---|---|---|
| argilla-io/distilabel | 合成数据平台 | LLM 生成+AI feedback 流水线 | 活跃 2026-11-23 | clone/DW TRUE_100 |
| microsoft/LMOps | 研究合集（含 MiniLLM/DPKD） | 逆向 KL on-policy / 偏好蒸馏 | **归档**（2026-09-15，ERRATA-FORMAL §5） | 软链/DW 既有 |
| huggingface/distil-whisper | 模型仓 | 伪标注数据蒸馏 | 2025-01 | 软链/DW 既有 |
| DistilBERT | HF 模型行 | 软标签蒸馏（2019 范式） | 模型资产 | — |

另一个形式发现：`distilabel-ai/distilabel`（catalog note 的 "also=" 别名）于 2026-11-28 GitHub API 探测返回 **404**（`_raw/c/01b/gh-distilabel-ai.json` ✅），而 `argilla-io/distilabel` 元数据活跃——org 状态与 catalog note 相左，建议主会话复核（§11）。

### 5.3 批判

- **名字陷阱**：distilabel 之 "distil" 指"蒸馏数据集"（UltraFeedback 谱系的 LLM 反馈蒸馏），与模型蒸馏（KD）无实现关系；把它当 KD 工具用会一无所获——这是原清单归类错误的最大实害。
- **蒸馏是压缩族里唯一要开训练循环的**：DistilBERT 时代蒸馏成本≈小模型一次微调；LLM 时代 on-policy 蒸馏需要**教师学生同时在卡**（MiniLLM 的 teacher-mixed sampling，`minillm/README.md:36` 提到为此魔改 transformers 支持张量并行与教师混合采样 ✅）——成本经常高于直接微调学生，"蒸馏省钱"的直觉在大模型上需要重算。
- **评测陷阱**：蒸馏模型常在教师生成数据的分布内评测，分布外衰减被低估——Distil-Whisper 是把分布外交代清楚的正面例子（用 Whisper 伪标注的 8 类领域音频训练，报的是**分布外评测集** long-form WER 差距 <1%，`README.md:8-9` ✅；审收修正：工人原写"同分布"，与 README 原文 "on out-of-distribution evaluation sets" 相反）；DistilBERT 报告的 97% 性能来自 GLUE 特定切分。"Gemma/Phi 蒸馏配方"这一泛称行同理：各家小模型的强能力（Phi 系"教科书质量"数据、Gemma 系 logit 蒸馏）核心资产在**数据管线与课程**而不在可开源的算法仓——把它列在工具清单里天然找不到实体，是泛称行里最"合理的一类"。
- **负结果视角**：前向 KL 的 mode-covering 问题（学生学成教师的"平均"而失去锐度）是 MiniLLM 立论的出发点，但逆向 KL 也有 mode-dropping 风险——2026 年 on-policy 蒸馏复兴（Gemma/Phi/DeepSeek 系小模型的公开配方均走 logit/轨迹蒸馏）说明路线未收敛，选边仍属工程赌注（⚡，公开访谈级证据，未引具体论文）。
- **LMOps 归档**意味着 MiniLLM 这条线的官方维护已停，引用其实现时按论文快照处理。

### 5.4 选型

| 场景 | 推荐 | 理由 |
|---|---|---|
| 造训练数据（含教师反馈蒸馏） | distilabel | 活跃、流水线化、多 provider |
| 复现/研究 on-policy 逆向 KL | LMOps/minillm（只读快照） | 唯一官方实现，已归档 |
| 直接要一个小的语音模型 | distil-whisper 模型（不再训练） | 产物直接可用 |
| 给自己的训练框架加 KD | 无独立通用库——可用 llm-compressor 的 QAD modifier（量化感知蒸馏）或 TRL experimental 的 `MiniLLMTrainer`/`gkd`（实验 API，非稳定承诺），否则手写 loss；tinker-cookbook（待核） | "独立 KD 库"缺位是客观现状，框架内蒸馏件已在（审收修正） |

## 6. 子家族：低秩与张量分解（lowrank）

### 6.1 方法谱系

低秩在本族的角色要分清两个方向：**低秩适配**（LoRA，加参数，属 01a PEFT 族）与**低秩压缩**（SVD 截断，减参数，属本卡）。两者共享同一数学对象（矩阵低秩分解）：

1. **LoRA**（2106.09685 ✅，Hu Edward，ICLR 2022）：ΔW=BA 的低秩假设——这是"低秩"在 LLM 时代的第一次大规模胜利，但它服务**训练**（省梯度内存），不压缩存量权重。原清单把"LoRA 分解分析"列为 generic 行是对的——分析 LoRA 秩/谱的工作散见论文，无独立工具仓。
2. **SVD-LLM**（2403.07378 ✅，Wang Xin，ICLR 2025）：**truncation-aware** 的 SVD 压缩——先对模型做数据感知白化（whitening，`SVDLLM.py:187` `def whitening` ✅，README:77-78 ✅），再做截断 SVD，保住离群敏感方向不进"被截断子空间"；截断数按目标压缩比解析计算（`SVDLLM.py:221` `num_s_after_trunc` ✅）。V2（2503.12340 ✅，NAACL 2025）进一步优化截断选择。
3. **TensorLy**（无 arXiv 条目；JMLR 论文，README.rst+CITATION.cff 在仓内 ⚠️ 未见 arXiv）：通用张量分解库（CP/Tucker/TT 等），早于 LLM 时代十年，是"Block/Tensor 分解压模型"泛称行背后的实际工具——但 LLM 权重压缩的主线已被 SVD/量化占据，张量分解在 LLM 压缩里属长尾（⚡ 推断：本卡 52 行内无任何 LLM 张量分解压缩仓即是旁证）。

### 6.2 工具横评与"低秩×量化"关系（必答⑤）

**关系一：互补正交，可串行**。低秩压缩掉的是**权重矩阵的冗余子空间**（结构性信息），量化压的是**数值表示精度**（逐元素信息）——先低秩后量化是自然顺序。一手证据：SVD-LLM 仓内置 `svdllm_gptq.sh` 与 `gptq/` 目录（仓根 ls ✅）+ `quant_llama.py`，官方支持 SVD→GPTQ 流水线；其主张是白化+截断先消掉离群方向，让随后的 GPTQ 更稳（README 的压缩比≤0.3 推荐白化，`:78` ✅）。

**关系二：同一谱系的两种用法**。LoRA（低秩**增**）与 SVD 压缩（低秩**减**）互为镜像；QLoRA（2305.14314 ✅）则把量化（NF4 基座）与低秩（适配器）**并联**在同一训练里——量化负责冻住的底座、低秩负责可训练增量，是"组合性"在训练侧的代表。

| 仓 | 方向 | 机制 | 维护 | 本地/DW |
|---|---|---|---|---|
| AIoT-MLSys-Lab/SVD-LLM | 压缩（减） | 白化+截断 SVD，可接 GPTQ | 2025-08 | clone/repo-docs |
| tensorly/tensorly | 数学库 | CP/Tucker/TT 分解 | 活跃 2026-11-27 | 软链/DW 既有 |
| LoRA 分解分析 / 低秩压缩 / Block-Tensor 分解 | generic ×3 | 泛称无实体 | — | — |

### 6.3 批判

- **压缩比-精度陡崖**：SVD 压缩在 ratio>0.4~0.5 后精度快速崩（README:78 自荐"低压缩比（≤0.3）下先白化" ✅——侧面承认高压缩比不推荐）；单靠低秩到不了 4-bit 量化的压缩率（4-bit≈8x，而 SVD 有损可用的区间只有 2-3x）。
- **白化的隐藏成本**：数据感知白化需要校准前向 + 存储/应用白化矩阵（`SVDLLM.py:30` 起 ✅），推理端要额外矩阵乘——收益和开销的平衡点随模型规模移动，V2 论文正是来修这个的。
- **TensorLy 的时代错位**：作为通用张量库它活跃（2026-11 仍在推送，catalog ✅），但 LLM 压缩论文与方法主线不经过它——在"模型操作"清单里它的角色更像数学基础设施而非压缩工具。
- **评测陷阱**：低秩压缩论文爱报"压缩比 vs WikiText ppl"曲线，缺下游任务与吞吐对照；SVD 后的模型再量化/再剪枝的复合衰减几乎无人系统报告（SVD-LLM 是少数给出 SVD+GPTQ 组合数的，✅ 仓内脚本可复现）。
- **秩与比特的预算竞争**：给一个权重矩阵固定的"信息预算"，花在低秩上还是花在量化比特上是此消彼长的——SVD 压掉冗余子空间后剩余奇异方向的动态范围反而更分散，极端低比特（2-bit）时先低秩再量化通常不如直接矢量量化（AQLM 路线）；SVD-LLM 官方也把推荐区间放在温和压缩比（≤0.3）再接 GPTQ（README:78 ✅），两个家族各自清楚自己的甜区。

### 6.4 选型

| 场景 | 推荐 |
|---|---|
| 2-3x 温和压缩、想保精度且之后还要量化 | SVD-LLM（白化版）→ GPTQ 流水线 |
| 训练侧省内存（低秩适配） | LoRA 系（01a 族），不是本族的压缩 |
| 非常规张量结构研究（TT/Tucker） | TensorLy |

## 7. 子家族：上下文与架构扩展（context）

### 7.1 方法谱系（必答⑥：位置编码路线 vs 注意力/MoE 层路线）

原清单这一表混装了三类操作，先分层再排谱系：

**A. 位置编码外推线（真正的"上下文扩展"）**——只动 RoPE 的频率基/缩放，让预训练于 4k 的模型吃 32k~2048k：

1. **Position Interpolation**（2306.15595 ✅，Chen Shouyuan，Meta 2023）：最朴素的线性插值——把位置索引缩到预训练区间内（"拉伸坐标而非外推坐标"），配少量长文本微调即可 4k→32k。**官方无独立仓**：abs 页无 code 链接（`_raw/c/01b/arxiv-2306.15595.html` 无 Comments/github 字段 ✅ 2026-11-28），A 阶段亦判 unresolved（ERRATA-FORMAL §8）；业界事实实现是 HF transformers 的 `rope_scaling="linear"`（审收补锚：本机跨线克隆 `/usr-data/data2/repos/agent-repos/huggingface/transformers`@f339035，`src/transformers/modeling_rope_utils.py:133` `_compute_linear_scaling_rope_parameters` ✅、`:669` `"linear"` 登记进 ROPE_INIT_FUNCTIONS ✅；docstring `:140` 把署名给了 Reddit 用户 /u/kaiokendev 而非 PI 论文）。原清单该行命中的 ★0 仓是 2017 年的动画插值同名异物（视图 desc ✅）。
2. **YaRN**（2309.00071 ✅，Peng Bowen，ICLR 2024）：把插值参数**按频率分段**（高频外推、低频插值的 NTK-by-parts）+ 注意力温度因子，少样本微调即可 4k→128k；官方仓发布 Llama-2 32K/64K/128K 权重（`jquesnelle/yarn/README.md:14` ✅）。
3. **LongRoPE**（2402.13753 ✅，Ding Yiran，ICML 2024）：承认"没有单一最优缩放"——用**进化搜索**找逐维非均匀重标定参数，配合渐进扩展（先 256k 微调再二次插值到 2048k，README:75-76 ✅）；已集成进 Microsoft Phi-3（README:3 ✅）。
4. **LongLoRA**（2309.12307 ✅，Chen Yukang，ICLR 2024 Oral，`README.md:36` ✅）：换一个轴——**训练效率**：S²-Attn（shifted sparse attention，训练期把全长注意力近似成两个半长稀疏块，`llama_attn_replace.py:287` `def shift` ✅）+ 只放开 embedding/normalization 的"LoRA+"配方，让长上下文微调在单卡 A100 可行；推理期仍用全注意力。

**B. 注意力内核线**——不改模型，改注意力的**实现**：**FlashAttention**（2205.14135 ✅ + FA2 2307.08691 ✅，Dao）：IO-aware 的精确注意力分块 kernel，显存 O(L)（接口 `flash_attn/flash_attn_interface.py:1156` `flash_attn_func` ✅；FA3 beta 面向 Hopper，README:30-31 ✅）；**xformers**（Meta）：可组合注意力算子库（`xformers/ops/__init__.py:93` 导出 `memory_efficient_attention` ✅）。这条线是上下文扩展的**使能条件**（长序列显存可承受）但不改变外推能力——FlashAttention 不解决 O(L²) 计算，也不教模型处理没见过的位置。

**C. MoE 参数容量线**——与上下文正交的另一维度：**MegaBlocks**（2211.15841 ✅，Gale）：把 MoE 的 all-to-all 散布重写成 block-sparse 矩阵乘，做到 dropless MoE（不丢 token，`megablocks/layers/dmoe.py:323` `class dMoE` ✅）；**DeepSpeed-MoE**（2201.05596 ✅，Rajbhandari）：MoE 训练/推理系统优化 + residual MoE 等变体（`deepspeed/moe/layer.py:29` 注释直引 2201.05596 ✅）。**模型增长/Upcycling**（2212.05055 ✅，Komatsuzaki）：稠密检查点直接复制 FFN 为专家初始化 MoE——这是"改造模型"族里少数把模型变大又保留能力的路线（generic 行，无独立仓要求）。

### 7.2 工具横评

| 仓 | 线 | 机制 | 维护 | 本地/DW |
|---|---|---|---|---|
| jquesnelle/yarn | A 位置编码 | NTK-by-parts+温度 | 停更 2024-04 | clone/DW TRUE_100 |
| microsoft/LongRoPE | A 位置编码 | 进化搜索非均匀重标 | 2025-10 | 软链/DW 既有 |
| JIA-Lab-research/LongLoRA | A+训练 | S²-Attn+LoRA+ | 停更 2024-08（改名仓 ERRATA-FORMAL §4） | clone/repo-docs |
| （PI 无仓） | A 位置编码 | 线性插值 | — | unresolved |
| Dao-AILab/flash-attention | B 内核 | IO-aware 精确注意力 | 活跃 2026-11-26 | 软链/DW 既有 |
| facebookresearch/xformers | B 内核 | 可组合 memory_efficient_attention | 活跃 2026-11-26 | clone/DW 既有 |
| databricks/megablocks | C MoE | block-sparse dropless MoE | **归档** 2026-03（ERRATA-FORMAL §5） | clone/DW TRUE_100 |
| deepspeedai/DeepSpeed | C MoE | MoE 系统+residual MoE | 活跃 2026-11-27 | 软链/DW 既有 |
| 模型增长/Upcycling | C | dense→MoE 初始化 | generic | — |

### 7.3 批判

- **位置编码路线的本质缺陷：外推≠有效上下文**。PI/YaRN/LongRoPE 把 perplexity 拉平很容易，但"大海捞针通过"不等于长程推理能力——LongRoPE 宣称 2048k，其证据链是 ppl+needle 检索；社区后续普遍发现 >128k 后检索可以过、聚合/多跳任务仍崩（⚡ 推断级共识，无单一引文，谨慎采信）。渐进扩展（256k→2048k 二次插值）本身说明一次插值有极限。
- **训练期稀疏 ≠ 推理期高效**：LongLoRA 的 S²-Attn 只在微调时省算力，推理仍走全注意力（论文自称训练近似）；真正省推理的是 B 线 kernel 或 KV 压缩（06 卡 kv 族）——两条线常被混谈。
- **PI 的"官方实现缺位"是工程史实**：Meta 未放代码，生态靠 kaiokendev 超参实验（SuperHot）与 HF `rope_scaling` 补完（transformers `modeling_rope_utils.py:140` 的 docstring 即署名 /u/kaiokendev ✅）；这导致 PI 的引用量巨大但可复现基准依赖第三方——引用其效果时应注明实现来源。
- **MoE 线的教训**：MegaBlocks 的 dropless 优雅但归档（2026-03），其思想被 Megatron-LM/DeepSpeed 吸收；DeepSpeed-MoE 的 residual 变体（layer.py:29 ✅）后来在 Mixtral/DeepSeek 时代的标准 MoE 里并非主流——系统优化活下来、结构变体被淘汰，是"架构扩展"族常见的存活模式。
- **Upcycling 争议**：2212.05055 之后社区有"upcycled MoE 不如从头训"的反驳声音（⚡ 无清单内引文，列为开放问题）。
- **评测陷阱**：长上下文论文自选 needle/叙事 QA/ppl 三件套的不同子集，跨论文不可比；YaRN 仓干脆只发模型不设 leaderboard。

### 7.4 选型

| 场景 | 推荐 |
|---|---|
| 4k→32k，能微调 | LongLoRA 配方（单卡可行）或 YaRN 少样本微调 |
| 4k→128k+，只要推理可用 | YaRN 现成权重 / LongRoPE 搜索结果（无微调 8x 档） |
| 长序列显存爆 | FlashAttention/xformers 内核（先查推理引擎是否已内置） |
| 模型扩容不重训 | Upcycling 路线（论文级，工程用 DeepSpeed-MoE/Megatron 栈） |
| 复现 PI | HF transformers `rope_scaling`（`rope_type="linear"`，无官方仓；锚见 §7.1） |

## 8. 与原清单的勘误（内容级）

形式类（重复/改名/归档/未解析/“更新状态”列失实）已由 `ERRATA-FORMAL.md` 与 `REPORT-A1-resolve.md` 处理，以下只列**内容级**（归属错/归类错/过时/可疑），每条给证据：

1. **SmoothQuant 来源写“英伟达/Intel”→ SmoothQuant 是 MIT Han Lab，非英伟达**。原清单“SmoothQuant / AutoRound｜英伟达/Intel”：AutoRound 确为 Intel（intel/auto-round），但 SmoothQuant 的官方仓是 `mit-han-lab/smoothquant`、论文 2211.10438 首作者 Xiao Guangxuan（MIT），ICML 2023——abs 页 Comments 栏 "ICML 2023"，审收复抓 ✅；工人原锚 README:2 只是论文链接行，已改）。Intel 2024 年的 AutoRound 倒是引用/对标了 SmoothQuant，方向不能反写。
2. **“MQBench / TorchAO QAT｜量化感知训练”→ MQBench 是量化基准不是 QAT 工具**。MQBench 论文（2111.03759 ✅ Yuhang Li，NeurIPS 2021 D&B）做的是“算法×硬件后端×部署”的可复现量化评测；本表 15 行里真做 QAT 的只有 TorchAO（`torchao/quantization/qat/` 子包 ✅）。归类把“评测”与“训练”混为一谈。
3. **“DSNOT / SNIP｜Intel”→ DSnoT 与 Intel 无关**。DSnoT 是 ICLR 2024 论文官方个人仓（`zyxxmu/DSnoT/README.md:1` ✅）；SNIP 是 2019 年连接敏感度剪枝泛称（generic 行，ERRATA-FORMAL §2 已记形式属性）。整行来源标注错误。
4. **“distilabel｜合成数据+蒸馏流水线”→ 不是蒸馏方法**。README:34 自述 "framework for synthetic data and AI feedback" ✅。列入“知识蒸馏”族属于名字误导性归类。
5. **“Distil-Whisper / DistilBERT｜语音/文本蒸馏模型”→ 是模型产物不是方法/工具**。distil-whisper 是 HF 模型仓（README:8 ✅），DistilBERT 是 HF 模型行（catalog kind=hf ✅）——本卡视图中它们没有可精读的算法代码仓，子家族的“方法”实体只剩 LMOps/MiniLLM。
6. **“KD 通用工具箱｜特征/关系/响应蒸馏”→ 清单内无实体，工具箱客观缺位**。近邻仓核查：torchao `torchao/` 目录 grep "distill" 零命中（审收复跑 ✅）、TensorLy 无关；**"llm-compressor 无蒸馏模块"经审收证伪**——它有 QAD modifier（`src/llmcompressor/modifiers/qad/base.py:41`）与 `distill_teacher` 入口参数；TRL 稳定 API 无 distill trainer 但 `experimental/` 有（均见 §5.1）。所以"清单内无 KD 独立库"成立，"框架里也没有"不成立。不编造清单外条目，业界候选 tinker-cookbook 列 §11 待核。
7. **“剪枝+蒸馏=Sheared”式组合表述（任务书示例）→ Sheared LLaMA 第二阶段是继续预训练，不是蒸馏**。README:42（pruning + dynamic batch loading 皆 Composer callback）、`:194`（DoReMi 数据配比）✅；论文标题亦为 "via Structured Pruning"。清单内真正的剪枝+恢复是 LLM-Pruner（LoRA 恢复）。
8. **“上下文与架构扩展”一表混装三类操作**：位置编码外推（PI/YaRN/LongRoPE/LongLoRA）是真上下文扩展；FlashAttention/xformers 是注意力**内核**（不改外推能力）；Megablocks/DeepSpeed-MoE 是 MoE **参数容量**轴（与上下文正交）。混装掩盖了“外推能力 vs 计算效率 vs 容量”三个不同问题。
9. **Position Interpolation 行**：原命中是 2017 年动画插值程序（同名异物，A 阶段已判 unresolved ✅）；补充内容级结论——**Meta 官方从未发布 PI 代码**（abs 页无 code 链接，2026-11-28 核 ✅），事实实现是 HF transformers `rope_scaling`（审收已用本机跨线克隆补锚，见 §7.1；未新克隆）。
10. **视图 note"DARE(ICML 2023)"笔误 → DARE 是 ICML 2024**。MergeLM README（2024-05-02 news："accepted at ICML 2024" ✅）；且常被误引的 arXiv ID 2311.03054 应为 **2311.03099**（`README.md:7` ✅，审收改行号；2311.03054 实为 AnyText）。
11. **MiniLLM 的实体位置**：无独立仓，`microsoft/LMOps` 是 20+ 子项目合集（minillm/dpkd/promptist/learn-to-coach…，仓根 ls ✅），把合集当“MiniLLM 官方仓”引用会低估其杂度；dpkd（Direct Preference KD，`dpkd/README.md:1` ✅）是清单没提的第二个 KD 变体。
12. **distilabel org 状态存疑**：catalog note 记 "also=distilabel-ai/distilabel"，但该 slug 2026-11-28 API 探测 **404**（`_raw/c/01b/gh-distilabel-ai.json` ✅）；argilla-io/distilabel 元数据活跃。审收复核（2026-11-28）：github.com 网页端同样 404、无 301 跳转；引用 slug 维持 `argilla-io/distilabel`，404 原因（org 变更未设跳转/仓库转移）未能证实。

## 9. 开放问题与 2025–2026 趋势

- **2025-12** SignRoundV2（2512.04746 ✅）把极低比特 PTQ 与全精度的差距进一步收窄；**2026-08** RRQ（2608.04048 ✅）实现"单 checkpoint 多精度（2/4/6/8-bit 装载期选择）"——auto-round README:56（[2026/11] 新闻 ✅）。趋势：**PTQ 的尽头是"装载期可调精度"**，QAT/PTQ 二分正在被"可变精度产物"稀释。
- **2026** 校准免费化：NeUQI（2505.17595 ✅）grid search 免校准量化进入 auto-round（README:75，[2026/09] ✅）——与 HQQ 的免校准主张（Readme.md:7）同一方向的两次独立推进。
- **on-policy 蒸馏复兴（2026）**：MiniLLM 的 arXiv 标题已更名 "…On-Policy Distillation…"（abs ✅ 2026-11-28）；LMOps minillm README:7 被 Thinking Machine Lab 博文引用并链到 tinker-cookbook 实现 ✅。逆 KL 路线从 2023 的边角走向 2026 年小模型（Gemma/Phi 系）公开配方的主流叙事（⚡ 后半句为公开常识级推断）。
- **量化工程栈收敛**：AutoGPTQ/AutoAWQ 归档（2025-04/05，ERRATA-FORMAL §5）后，活跃维护收敛到 llm-compressor（2026-11-27 ✅）+ TorchAO + auto-round 三家；HQQ 落户 Dropbox（2026-11-23 仍推送 ✅）是"工业收编研究者项目"的样本。bitsandbytes 的 2026 方向是多后端（CUDA/ROCm/XPU/CPU，DW 总览 2.2-2.3 节 ✅）。
- **稀疏路线的收敛与死亡**：SparseML/SparseZoo 归档（2025-06 ✅）后训练期稀疏配方生态停摆；2:4 的活口在 TorchAO prototype 的约束式接口（PAT README:95 ✅）——"稀疏即约束"正在取代"稀疏即算法仓"。
- **合并的工业化**：mergekit 2026-10-31 仍推送（⚠️ ERRATA-FORMAL §9：原清单“2026-11 活跃”差一月）；DeepWiki 总览显示其能力已扩到 MoE 合并与进化搜索（DW INDEX 4.5/4.6 ✅），但“合并模型刷榜”的评测污染问题 2025 年后随 leaderboard 退役转入隐性化（⚡）。
- **开放问题**：(a) 2-bit 段在 2026 年是否已到生产可用门槛（SignRoundV2/RRQ 声称 vs 生态默认档仍 4-bit 的落差）；(b) upcycled MoE vs 从头训 MoE 的质量争议（2212.05055 之后有反驳声音，⚡ 未核）；(c) 合并后模型的校准/不确定性评估缺基准；(d) 位置编码外推 >128k 的"有效上下文"定义之争（检索通过≠推理可用）。

## 10. 引用清单

arXiv ID 均经 abs 页一手核实（标题+首作者），原始响应落 `_raw/c/01b/arxiv-<id>.html`，核实日期 **2026-11-28**：

| arXiv ID | 标题（缩） | 首作者 | 年 | 状态 |
|---|---|---|---|---|
| 1910.01108 | DistilBERT, a distilled version of BERT | Sanh, Victor | 2019 | ✅ |
| 2104.08378 | Accelerating Sparse Deep Neural Networks（2:4/NVIDIA） | Mishra, Asit | 2021 | ✅ |
| 2106.09685 | LoRA: Low-Rank Adaptation of LLMs | Hu, Edward J. | 2021 | ✅ |
| 2111.03759 | MQBench: Towards Reproducible and Deployable Model Quantization Benchmark | Li, Yuhang | 2021 | ✅（arXiv API 检索核实） |
| 2201.05596 | DeepSpeed-MoE | Rajbhandari, Samyam | 2022 | ✅ |
| 2203.05482 | Model soups | Wortsman, Mitchell | 2022 | ✅ |
| 2205.14135 | FlashAttention | Dao, Tri | 2022 | ✅ |
| 2208.07339 | LLM.int8() | Dettmers, Tim | 2022 | ✅ |
| 2210.17323 | GPTQ | Frantar, Elias | 2022 | ✅ |
| 2211.10438 | SmoothQuant | Xiao, Guangxuan | 2022 | ✅ |
| 2211.15841 | MegaBlocks | Gale, Trevor | 2022 | ✅ |
| 2212.04089 | Editing Models with Task Arithmetic | Ilharco, Gabriel | 2022 | ✅ |
| 2212.05055 | Sparse Upcycling | Komatsuzaki, Aran | 2022 | ✅ |
| 2301.00774 | SparseGPT | Frantar, Elias | 2023 | ✅ |
| 2305.10429 | DoReMi（Sheared 内部引用） | Xie, Sang Michael | 2023 | ✅（审收 2026-11-28 复抓 abs：NeurIPS 2023；原始响应 `_raw/review/01b/arxiv-2305.10429.html`） |
| 2305.11627 | LLM-Pruner | Ma, Xinyin | 2023 | ✅ |
| 2305.14314 | QLoRA | Dettmers, Tim | 2023 | ✅ |
| 2306.00978 | AWQ | Lin, Ji | 2023 | ✅ |
| 2306.01708 | TIES-Merging | Yadav, Prateek | 2023 | ✅ |
| 2306.08543 | MiniLLM: On-Policy Distillation of LLMs（标题已更名） | Gu, Yuxian | 2023 | ✅ |
| 2306.11695 | A Simple and Effective Pruning Approach (Wanda) | Sun, Mingjie | 2023 | ✅ |
| 2306.15595 | Extending Context Window … via Positional Interpolation | Chen, Shouyuan | 2023 | ✅ |
| 2307.08691 | FlashAttention-2 | Dao, Tri | 2023 | ✅ |
| 2307.13269 | LoraHub | Huang, Chengsong | 2023 | ✅ |
| 2309.00071 | YaRN | Peng, Bowen | 2023 | ✅ |
| 2309.05516 | Optimize Weight Rounding via Signed Gradient Descent (SignRound) | Cheng, Wenhua | 2023 | ✅ |
| 2309.12307 | LongLoRA | Chen, Yukang | 2023 | ✅ |
| 2310.06694 | Sheared LLaMA | Xia, Mengzhou | 2023 | ✅ |
| 2310.08915 | Dynamic Sparse No Training (DSnoT) | Zhang, Yuxin | 2023 | ✅ |
| 2311.00430 | Distil-Whisper | Gandhi, Sanchit | 2023 | ✅ |
| 2311.03099 | Language Models are Super Mario (DARE) | Yu, Le | 2023 | ✅ |
| 2401.06118 | Extreme Compression … via Additive Quantization (AQLM) | Egiazarian, Vage | 2024 | ✅ |
| 2402.04396 | QuIP# | Tseng, Albert | 2024 | ✅ |
| 2402.13753 | LongRoPE | Ding, Yiran | 2024 | ✅ |
| 2403.07378 | SVD-LLM | Wang, Xin | 2024 | ✅ |
| 2405.14852 | PV-Tuning | Malinovskii, Vladimir | 2024 | ✅ |
| 2503.12340 | SVD-LLM V2 | Wang, Xin | 2025 | ✅ |
| 2505.17595 | NeUQI | Lin, Li | 2025 | ✅ |
| 2512.04746 | SignRoundV2 | Cheng, Wenhua | 2025 | ✅ |
| 2608.04048 | Recurrent Residual Quantization (RRQ) | Luo, Yu | 2026 | ✅ |

URL 类：

- `https://dropbox.github.io/hqq_blog/`｜HQQ quantization（官方唯一"论文级"引用，HQQ 无 arXiv）｜✅ 2026-11-28 核实可访问
- `http://jmlr.org/papers/v20/18-277.html`｜TensorLy: Tensor Learning in Python｜Kossaifi, Jean｜JMLR 2019, 20(26):1-6｜✅ 2026-11-28 抓取核实（`_raw/c/01b/tensorly-jmlr.html`）
- `https://openreview.net/forum?id=wHBfxhZu1u`｜YaRN ICLR 2024 版｜⚠️（OpenReview 浏览器验证页拦截，未能独立核实；yarn README:7 转引 ✅）

## 11. 📌 下一步

**D 阶段 understand 候选仓（2-3 个）**：

1. `vllm-project/llm-compressor`——量化工程栈 2026 年的收敛点（活跃 2026-11-27），modifiers/pipelines 分层值得图谱化，且与本线 06 卡推理引擎研究互补；
2. `arcee-ai/mergekit`——合并族唯一活跃工具仓，YAML→DAG→方法过滤器的架构 + MoE 合成/进化搜索扩展（DW 33 页已就位，understand 可补代码级图谱）；
3. `intel/auto-round`（次选）——Intel 持续投入 + 2026 年 RRQ/NeUQI 新算法迭代最频繁，但其代码结构较薄，图谱收益低于前两者。

**待核实清单（不新增清单外条目，只待核）**：

- ~~`distilabel-ai/distilabel` 404 与 catalog note 的矛盾~~ 已核（2026-11-28）：网页端亦 404、无 301；引用 slug 维持 `argilla-io/distilabel`，404 原因未证实；
- ~~HF transformers `rope_scaling` 实现锚~~ 已补（跨线克隆 `modeling_rope_utils.py:133/:669`，见 §7.1）；
- `thinking-machines-lab/tinker-cookbook` 的 distillation 模块（LMOps README:7 链接的 2026 on-policy KD 实现，业界"KD 工具箱"最接近的候选）；
- upcycling 质量争议的代表性反驳论文（2212.05055 之后，未定位到）；
- LMOps/dpkd 的论文出处（README 未给 arXiv，"Direct Preference Knowledge Distillation" 检索待做）。

**发现"官方实现所在但本线未克隆"的条目**：无新增（PI 确认官方无仓为负结论；tinker-cookbook 见上，属清单外候选非漏抓）。

## 12. 〔图谱补核〕D 阶段源码级实证（2026-12-09 追加）
> 追加于 2026-12-09（主会话 glm-5.4）：D 阶段图谱单元的源码级实证回填，本节之前的原文未改。**锚约定**：`U:L<n>`＝`~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/UNDERSTAND.md` 第 n 行（组索引）；各条均为**静态读源码核实、未运行**（沿各单元 README 的口径）。展开见总纲 `00-overview.md` §9.2；入口目录均在 `work4ai/讲透宇宙/05-侦/讲透ModelOps/` 下。

- **mergekit（全链收官：517 节点／1,052 边，U:L12）**：README 方法表（`README.md:344-358`）漏两个已注册方法 `ram`／`ramplus_tl`（`merge_methods/registry.py:19` 已注册）——**方法清单以注册表为准**；tokensurgeon 三处潜在 bug（`scripts/tokensurgeon.py:274` 对 int 取 len、`:466-474` 把 options 传给 `k: int`、`rope_helpers.py:193-235` 择优逻辑在提前 return 后成死代码）＋CLI 默认 omp 与 Options 默认 common_interpolation 不一致（`:590` vs `:88`）＋`trust_remote_code=True` 硬编码（`:511`／`:516`）；入口名三坑（`mergekit-multi` 的命令名是 `mergekit-multimerge`、`bakllama` 无前缀、`fill_missing_params.py` 无安装入口）；multimerge 的 lazy 短路只查文件存在（`multimerge.py:40-49`）；evo 的 monkeypatch 无卸载机制、非 wandb 路径遇 `{"score": None}` 会炸（U:L40）。§2 的「方法最全的一站式合并器」（L51）维持。
- **bitsandbytes（全链收官：487 节点／678 边，U:L13）**：8-bit blockwise 优化器 `bitsandbytes/backends/triton/kernels_optim.py:920` 注释写 `# LION` 但 `:921` 条件用 `OPTIMIZER_ID == 2`（`:19` 是 ADAGRAD，LION 在 `:22` 为 4），而 32-bit 路径 `:273-277` 明确把 LION 排除在耦合衰减外——疑似解耦衰减打到 Adagrad；`AdEMAMix32bit`（`optim/ademamix.py:355`）直接继承 `Optimizer2State`，`t_alpha`／`t_beta3` 失效；`csrc/cpu_ops.h:236`／`:278` 两棵解码树 CPU 侧零调用（U:L41）。**覆盖口径**：`csrc/pythonInterface.cpp` 只入图 18 个 function 节点；7 个后端文件里 66 个同名 kernel `def _` 实现只有 7 个入图（U:L13）。**量化权重路径不受上述影响；用 8-bit 优化器的 Lion／AdEMAMix 前先自查。**
- 入口：`arcee-ai_mergekit/`（八节＋8 篇）、`bitsandbytes-foundation_bitsandbytes/`（八节＋9 篇）。
