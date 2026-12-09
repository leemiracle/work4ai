# ERRATA-FORMAL · 形式勘误(阶段 A' 产出 3)

> 范围声明:只纠"原清单(另一 AI 的模型操作汇编,`_source/original-list.md` 314 条)本身的**形式错误**"——重复/泛称/商业/改名/归档/停更/线索错/未解析/声明失实/论文 ID 错。**不做内容评判**(归类争议、方法好坏一概不写,归 C 阶段研究卡)。
> 数据来源:`resolved-final.tsv`(315 行,阶段 A 逐行裁决表)+ `catalog.tsv`(本阶段 19 列目录)+ 原始响应 `_raw/{arxiv,a2}/`。
> 生成:2026-11-28;由 `tools/errata_status_check.py` + 手工组装;每条给证据。

## 1. 重复条目(同 slug 多次出现,14 组)

原清单多个表格反复收录同一仓("（同上）"类与跨表重复)。组内 name 以 `;` 归并进 catalog 的 `other_names`:

| 首现 name | slug | 归并的重复名 |
|---|---|---|
| TRL | huggingface/trl | TRL(同上)(对齐表重复) |
| GGUF / llama.cpp 量化 | ggml-org/llama.cpp | GGUF 转换脚本;llama.cpp(同上) |
| distilabel | argilla-io/distilabel | distilabel(同上)(蒸馏表+数据合成表) |
| DeepSpeed-MoE | deepspeedai/DeepSpeed | DeepSpeed(同上) |
| HYMA | jaisidhsingh/hyma | (Almost) Free Modality Stitching(**同仓同论文**,arXiv 2507.10015) |
| Deepchecks | deepchecks/deepchecks | Deepchecks(同上)(理解表+监控表) |
| TensorBoard | tensorflow/tensorboard | Embedding Projector;TensorBoard(同上) |
| W&B | wandb/wandb | W&B(同上)(可视化表+实验表) |
| PyTorch hooks / torch.fx | pytorch/pytorch | PyTorch FSDP |
| promptfoo | promptfoo/promptfoo | promptfoo(同上)(评测表+提示优化表) |
| Llama Guard | meta-llama/PurpleLlama | Prompt Guard(同仓内子项目) |
| NNI | microsoft/nni | Retiarii(NNI 的 NAS 子包,独立仓 404) |
| Helicone | Helicone/helicone | Helicone(同上)(监控表+网关表) |
| Ollama | ollama/ollama | Ollama Library(库页与主仓同一仓) |

证据:catalog.tsv flags 含 `dup` 14 行;`_raw/a2/status-check.tsv` 的 `dup_of=` 标注。原清单 315 行 → 去重 299 条目(252 slug + 47 无 slug)。

## 2. 泛称条目(kind=generic,22 条)

不是一个独立项目,是方法类别/技术概念,无法给 slug(catalog 保留为独立行,slug 空):

各类 Adapter、PEFT-merge、Frankenmerge / 层拼接、SNIP、2:4 结构化稀疏、Gemma/Phi 蒸馏配方、KD 通用工具箱、LoRA 分解分析、低秩压缩、Block/Tensor 分解压模型、GA、模型增长/Upcycling、LRP、Transcoder、遗忘检测探针、FP8 分组量化 KV、model-index / 模型比对工具、Model Stitching、Polyhistor / Grafting、Firefly / NetMorph、CKA、BPE / WordPiece / ULM 实现

证据:catalog.tsv flags 含 `generic` 22 行(resolved kind=generic,confidence=skipped,note=skip_generic)。

## 3. 商业产品(无公开仓,6 条)

- 完全无 slug(5):PromptPerfect、Comet、LangSmith、Fiddler、WhyLabs(kind=commercial,skip_commercial)。
- **有 slug 但 kind=commercial**(1):W&B → `wandb/wandb`(开源 SDK 仓,产品商业;catalog 同时标 commercial)。

证据:catalog.tsv flags 含 `commercial` 6 行。

## 4. 改名仓(method=RENAMED,19 行)

`旧 slug → 现名`(证据:GitHub core API `full_name` 301 链 + note `renamed_from=`,2026-11-27 核):

| 旧 slug | 现 slug |
|---|---|
| hiyouga/LLaMA-Factory | hiyouga/LlamaFactory |
| pytorch/torchtune | meta-pytorch/torchtune |
| volcengine/verl | verl-project/verl |
| inclusionAI/AReaL | areal-project/AReaL |
| mobiusml/hqq | dropbox/hqq |
| dvlab-research/LongLoRA | JIA-Lab-research/LongLoRA |
| stanford-futuredata/megablocks | databricks/megablocks |
| pytorch/captum | meta-pytorch/captum |
| jbloomAus/SAELens | decoderesearch/SAELens |
| alan-cooney/CircuitsVis | TransformerLensOrg/CircuitsVis |
| explodinggradients/ragas | vibrantlabsai/ragas |
| Giskard-AI/giskard | Giskard-AI/giskard-oss |
| pytorch/opacus | meta-pytorch/opacus |
| adap/flower | flwrlabs/flower |
| facebook/Ax | meta/Ax |
| pytorch/botorch | meta-pytorch/botorch |
| iterative/dvclive | treeverse/dvclive |
| iterative/DVC | treeverse/dvc |
| modelscope/data-juicer | datajuicer/data-juicer |

其中 4 行(captum/opacus/flower/botorch)在 work4ai 有**旧名单元**,catalog 标 `EXISTS_OLD` 引用。

## 5. 已归档(archived=1,17 行)

| name | slug | 最后推送 |
|---|---|---|
| LLM Foundry | mosaicml/llm-foundry | 2026-03-25 |
| AutoGPTQ | AutoGPTQ/AutoGPTQ | 2025-04-11 |
| AutoAWQ | casper-hansen/AutoAWQ | 2025-05-11 |
| SparseML | neuralmagic/sparseml | 2025-06-02 |
| SparseZoo | neuralmagic/sparsezoo | 2025-06-02 |
| MiniLLM | microsoft/LMOps | 2026-09-15 |
| MUSE | (无 slug) | 2022-08-31(论文页) |
| Megablocks | databricks/megablocks | 2026-03-25 |
| Q-Former | salesforce/LAVIS | 2026-09-18 |
| watermark-anything | facebookresearch/watermark-anything | 2025-06-20 |
| PyRIT | Azure/PyRIT | 2026-03-25 |
| LLM Guard | protectai/llm-guard | 2026-07-08 |
| Rebuff | protectai/rebuff | 2024-08-07 |
| NNI | microsoft/nni | 2024-07-03 |
| Neptune | neptune-ai/neptune-client | 2026-03-17 |
| TGI | huggingface/text-generation-inference | 2026-03-21 |
| Model Card Toolkit | tensorflow/model-card-toolkit | 2023-07-26 |

证据:GitHub API `archived:true`(resolved-final archived=1 列);TGI 归档对应其继任者 `huggingface/text-generation-inference`→新名(见 LLM 系),NNI 归档带官方 DEPRECATED 自述。

## 6. 长期未更新(stale_2y,pushed_at 早于 2024-11-27,68 行)

族分布:A 改造 32 / M Mapping 14 / B 理解 6 / C 安全 10 / D 管理 4 / E 部署 2。全表(catalog flags=stale_2y;括号内 slug,`-`=无 slug):

LOMO(OpenLMLab/LOMO) 2024-07 · AdaLoRA(QingruZhang/AdaLoRA) 2023-06 · ROME(kmeng01/rome) 2024-04 · MEMIT(kmeng01/memit) 2024-01 · MEND(eric-mitchell/mend) 2023-08 · SERAC(eric-mitchell/serac) 2022-11 · Model Soup(mlfoundations/model-soups) 2024-07 · Task Arithmetic(mlfoundations/task_vectors) 2024-01 · DARE(yule-BUAA/MergeLM) 2024-05 · TIES-Merging(prateeky2806/ties-merging) 2024-02 · LoraHub(sail-sg/lorahub) 2024-07 · GPTQ(IST-DASLab/gptq) 2024-03 · QuIP#(Cornell-RelaxML/quip-sharp) 2024-10 · SmoothQuant(mit-han-lab/smoothquant) 2024-07 · SparseGPT(IST-DASLab/sparsegpt) 2024-08 · Wanda(locuslab/wanda) 2024-08 · LLM-Pruner(horseee/LLM-Pruner) 2024-10 · Sheared LLaMA(princeton-nlp/LLM-Shearing) 2024-03 · DSNOT(zyxxmu/DSnoT) 2024-04 · DistilBERT(HF 模型) 2024-05 · NPO(licong-lin/negative-preference-optimization) 2024-07 · MUSE(-) 2022-08 · SSD(-) 2024-01 · AMNESIA(-) 2022-09 · REMEDI(evandez/REMEDI) 2023-07 · YaRN(jquesnelle/yarn) 2024-04 · LongLoRA(JIA-Lab-research/LongLoRA) 2024-08 · Position Interpolation(-) 2017-02 · HyperNetworks(g1910/HyperNetworks) 2021-03 · Net2Net(soumith/net2net.torch) 2016-11 · MorphNet(-) 2018-10 · SN-Net(ziplab/SN-Net) 2023-03 · Git Re-Basin(samuela/git-re-basin) 2023-03 · OT Fusion(sidak/otfusion) 2022-11 · StyleGAN Mapping Network(NVlabs/stylegan2) 2024-05 · StyleMapGAN(naver-ai/StyleMapGAN) 2021-10 · pSp(eladrich/pixel2style2pixel) 2022-10 · e4e(omertov/encoder4editing) 2023-07 · ReStyle(yuval-alaluf/restyle-encoder) 2022-10 · LLaVA Projector(haotian-liu/LLaVA) 2024-08 · LIME(marcotcr/lime) 2024-07 · ACDC(ArthurConmy/Automatic-Circuit-Discovery) 2024-10 · EAP(Aaquib111/edge-attribution-patching) 2024-05 · LIDA(microsoft/lida) 2024-08 · Neuroscope(neelnanda-io/Neuroscope) 2023-02 · Factool(GAIR-NLP/factool) 2024-08 · CleverHans(cleverhans-lab/cleverhans) 2024-04 · Torchattacks(Harry24k/adversarial-attacks-pytorch) 2024-06 · AdvBox(advboxes/AdvBox) 2023-02 · AutoAttack(fra31/auto-attack) 2024-05 · HarmBench(centerforaisafety/HarmBench) 2024-08 · rfml(-) 2024-09 · ShieldGemma(HF 模型) 2024-09 · Rebuff(protectai/rebuff) 2024-08 · TF Encrypted(tf-encrypted/tf-encrypted) 2024-09 · NNI(microsoft/nni) 2024-07 · APE(keirp/automatic_prompt_engineer) 2024-04 · Self-Instruct(yizhongw/self-instruct) 2023-03 · UltraChat(thunlp/UltraChat) 2024-03 · StreamingLLM(mit-han-lab/streaming-llm) 2024-07 · H2O(FMInference/H2O) 2024-08 · RouteLLM(lm-sys/RouteLLM) 2024-08 · Model Card Toolkit(tensorflow/model-card-toolkit) 2023-07 · Merge-SD-without-distortion(ogkalu2/…) 2024-04 · StitchNet(steerapi/stitchnet) 2023-07 · StyleCLIP(orpatashnik/StyleCLIP) 2023-05 · PTI(danielroich/PTI) 2024-08 · GANSpace(harskish/ganspace) 2023-01

证据:catalog.tsv flags 含 `stale_2y`(pushed_at < 2024-11-27,GitHub API 字段)。注:论文配套仓停更≠失效(学术参考实现常态),仅形式标注。

## 7. 仓名线索纠错(41 行)

主会话凭知识写的 hints 候选(`hints.tsv`,自称"非权威")与检索验证后的终 slug 对照——**41 行全部不一致**,分三类(hint_first → final_slug 全表在 `_raw/a2/search-corrections.tsv`):

**(a) hints 拼写/owner 记错(17)**:AdaLoRA `Qin24/AdaLoRA`→`QingruZhang/AdaLoRA`;ELI5 `TeamHG-Medex`→`TeamHG-Memex`(拼写);Git Re-Basin `samuelastufo`→`samuela`;OT Fusion `sidak/ot-fusion`→`sidak/otfusion`(连字符);ReStyle `yuval-alaluf/restyle`→`yuval-alaluf/restyle-encoder`;AdalFlow `SylphAI`→`SylphAI-Inc`(org 改名);ClearML `allegroai`→`clearml`(org 改名);MiniLLM `OpenLMLab/MiniLLM`→`microsoft/LMOps`(仓在 LMOps 内);SVD-LLM `elelai`→`AIoT-MLSys-Lab`;awesome-llm-unlearning `chriszhang24`→`chrisliu298`;OpenUnlearning `CLIUT`→`locuslab`;HyperNetworks `osch/hypernetworks`→`g1910/HyperNetworks`;HNet `osch/hypernetworks`→`goombalab/hnet`;StyleMapGAN `jeongikj`→`naver-ai`;nnsight `ndif-framework`→`ndif-team`;Neuronpedia `hu-po`→`hijohnnylin`;Factool `chaitjo`→`GAIR-NLP`;Embedding Atlas `facebookresearch`→`apple`;Merge-SD-without-distortion 仓名少写 `models`。
**(b) hints 候选是同名异物/已 404(6)**:DARE `yule-BUAA/DARE`(扩散对齐)→`yule-BUAA/MergeLM`(合并 DARE 官方);KnowledgeEditing `zjunlp/KnowledgeEditing`(404)→`zjunlp/KnowledgeEditingPapers`;C2PA `c2pa-org/c2pa-spec`(404)→`c2pa-org/specifications`;Retiarii `microsoft/retiarii`(404)→`microsoft/nni`(子包);TransFusion/vec2vec/mini-vec2vec/StitchNet 等见 (c)。
**(c) hints 无候选、纯靠检索补出(18)**:MEMIT-Merge、DSNOT、REMEDI、HYMA、Net2Net、(Almost) Free Modality Stitching、TransFusion、vec2vec、mini-vec2vec、EAP、Neuroscope、BetterBench、iSeal、watermarks-remover、PromptInject、LiFT、Model Fusion via Retrofitting、StitchNet——终 slug 均经 GitHub search 验证(note `manual_adj:` 留证据)。

## 8. 未解析条目(confidence=unresolved,15 行)

| name | match_key | 说明 |
|---|---|---|
| P2 | p2 | 清单只给缩写无全称;检索无对应知识编辑仓 |
| GradDiff | graddiff | AAAI 2024 论文方法,无独立官方仓(实现见 locuslab/open-unlearning) |
| MUSE | muse | 遗忘基准(Shi et al. 2024)无官方 GitHub 仓 |
| SISA | sisa | Bourtoule et al. S&P 2021,检索无官方仓 |
| SSD | ssd | W1 误标 high——原命中 lufficc/SSD 是单发目标检测同名异物 |
| AMNESIA | amnesia | 清单称"2026 医疗遗忘基准"检索未见;原命中是 Elixir 工具 |
| Position Interpolation | position-interpolation | Meta 2023 论文,in:name 检索 0 条 |
| Chunked Hypernetworks | chunked-hypernetworks | 候选 ★25 教程仓非官方(cand 记录在案) |
| H-embedding Hypernet | h-embedding-hypernet | 检索 0 命中 |
| HyperNAS | hypernas | 原命中 ★0 空仓;"川大 CVPR 2026"未见 |
| Network Morphism | network-morphism | 候选均为无关高星仓 |
| MorphNet | morphnet | Google ICML 2018 无公开官方仓(独立仓/monorepo 目录双 404) |
| ASIMOV | asimov | 原命中是 macOS Time Machine 工具;"越狱评测集 2026"未见 |
| rfml | rfml | 原命中是射频机器学习同名异物;"多模态红队工具"未见 |
| Megatron-npu | megatron | 华为昇腾适配;原记「主托管在 Gitee」**未获证实**(06 卡两探 Gitee 404、11-28 审收 Gitee API 403 限流),GitHub 仅 Ascend/Megatron-LM ★2 镜像(2023-12 止,非官方组织);实际获取渠道未明(悬空清空) |

## 9. "更新状态"列核实(原清单 431 行起合并表,203 条声明)

方法:`tools/errata_status_check.py` 把每条声明行与 catalog 的 pushed_at/archived 对照(原始输出 `_raw/a2/status-check.tsv`;11 个原写法差异行手工补对:OpenCompass（司南）→open-compass/opencompass、ModelScope（魔搭）→modelscope/modelscope、Ollama Library→ollama/ollama、Weights & Biases→wandb/wandb、GGUF 转换脚本→ggml-org/llama.cpp、DeepSpeed→deepspeedai/DeepSpeed、PyTorch FSDP→pytorch/pytorch、🤗 tokenizers→huggingface/tokenizers、Embedding Projector→tensorflow/tensorboard、Transformer Debugger (TDB)→openai/transformer-debugger;遗忘检测探针=generic 无 slug)。

- 声明行 203,可对照 202(1 条泛称无 slug)。
- **含"2026-11"声明的 70 行:✅63 / ⚠️2 / ❌5**(其余 133 条为"稳定/活跃/2026 新"等非 11 月声明,不逐行)。
  - 主会话复核注记(2026-11-28 05:1x,审收方):`_raw/a2/status-check.tsv` 里 claim 含"2026-11"的行实为 **70**(工人初稿写 71 / ✅64,差 1 行无法从原始输出复现,以本行为准)。构成 = 脚本判 OK_11 **56** + 手工补对 **7**(OpenCompass→open-compass/opencompass 2026-11-24、Weights & Biases→wandb/wandb 2026-11-26、🤗 tokenizers→huggingface/tokenizers 2026-11-27、GGUF 转换脚本→ggml-org/llama.cpp 2026-11-27、DeepSpeed→deepspeedai/DeepSpeed 2026-11-27、ModelScope→modelscope/modelscope 2026-11-26、Ollama Library→ollama/ollama 2026-11-27;pushed_at 逐条取自 `catalog.tsv` 核对)= ✅**63**;⚠️2 / ❌5 与脚本输出一致。手工补对的另 4 行(PyTorch FSDP"活跃"、Embedding Projector"稳定"、Transformer Debugger (TDB)"2026 新"→实际 pushed_at 2026-04-15、遗忘检测探针泛称)不含 11 月声明,不计入。

**❌(5,声明 11 月活跃但停更≥6 个月或已归档)**:

| 原声明 | 实际 |
|---|---|
| SparseML "2026-11 活跃" | pushed_at 2025-06-02 且 archived=1 |
| Deepchecks "2026-11 活跃" | pushed_at 2025-12-28(停更 11 个月) |
| pyvene "2026-11 活跃" | pushed_at 2026-03-06(停更 9 个月) |
| PyRIT "2026-11 活跃" | pushed_at 2026-03-25 且 archived=1 |
| Magpie(合成数据)"2026-11 活跃" | pushed_at 2025-03-17(magpie-align/magpie) |

**⚠️(2,仍活跃但非 11 月)**:mergekit "2026-11 活跃"→实际 2026-10-31;awesome-llm-unlearning "2026-11 活跃"→实际 2026-10-06。

### 具体版本声明三条(`git ls-remote` 走镜像,0 API 配额)

1. **"GGUF / llama.cpp 量化 … 2026-11-26 v1.1.0 刚更"** → ✅(部分):`git ls-remote --tags https://gh-proxy.com/https://github.com/ggml-org/llama.cpp.git`(2026-11-28 04:53,8868 行标签表落 `_raw/a2/lsremote-llamacpp-tags.txt`)实证 `refs/tags/v1.1.0` 存在且为最大版本标签;API pushed_at=2026-11-27 证 11 月活跃。**"26 日"精确日无法独立证实**(ls-remote 不带标签日期;本地软链指向别线旧克隆,最新提交 2026-05-09)。
2. **"Langfuse … 2026-11 v4 刚更"** → ✅:ls-remote 标签最大 `v4.88.0`、v4 前缀标签行 131 个(落 `_raw/a2/lsremote-langfuse-tags.txt`;主会话复港口径:其中严格三段式 `v4.X.Y` **98** 个 + `v4.0.0-rc.*` 4 个 + ls-remote 的 `^{}` 解引用行 29 个,"131"是行数不是版本数);本地克隆 `package.json` version=4.79.0、最新提交 2026-11-13;API pushed_at=2026-11-27。
3. **"GGUF 转换脚本 … 2026-11-26 刚更"** → ✅(部分):同 llama.cpp 仓(原清单两行同仓重复,见 §1),同上证据;精确日同样未独立证实。

### 关键数字声明

**"awesome-llm-unlearning … 651 篇论文+3 框架"** → ✅(仓自述口径):本地克隆 `repos/chrisliu298/awesome-llm-unlearning/README.md` L12 原文 "there are **651** papers, **19** surveys and position papers, **3** frameworks, and **2** blog posts"。非独立计数——本机按 arXiv 链接行粗计 688(含综述/工具等非论文条目,口径不同)。

## 10. 论文 ID 一手核实(mapping 六支线 4 个)

`curl --noproxy '*' -sSL --max-time 60 -A 'Mozilla/5.0' https://arxiv.org/abs/<id>`,原始响应落 `_raw/arxiv/<id>.html`;核实时间 **2026-11-28 04:54 CST**(2301.01947/2505.22697 为 2026-11-27 23:2x 抓取):

| ID | 返回标题 | 首作者 | 与原清单名称相符 | 备注 |
|---|---|---|---|---|
| 2301.01947 | StitchNet: Composing Neural Networks from Pre-Trained Fragments | Teerapittayanon, Surat | ✅ | 页内官方仓 `github.com/steerapi/stitchnet` == catalog slug |
| 2505.22697 | Update Your Transformer to the Latest Release: Re-Basin of Task Vectors | Rinaldi, Filippo | ✅(⚠️ 标题层面) | 标题不含 "TransFusion",但页内含方法名 TransFusion 且官方仓 `github.com/aimagelab/TransFusion` == catalog slug——ID 无错,原清单用的是方法别名 |
| 2507.00037 | Model Fusion via Retrofitting | Luenam, Phoomraphee | ✅ | 页内官方仓 `github.com/AndrewSpano/model-fusion-via-retrofitting` == catalog slug |
| 2510.02348 | mini-vec2vec: Scaling Universal Geometry Alignment with Linear Transformations | Dar, Guy | ✅ | 页内无 GitHub 仓(纯方法论文),catalog slug guy-dar/mini-vec2vec 由检索验证 |

**结论:4/4 ID 全部真实且指向正确论文,无一捏造。**

## 11. C 阶段补录后的计数变更（2026-11-28，F 批）

C 卡审收发现 A 阶段漏检 3 行改判 + 清单外 9 仓新增（`tools/supplement_f.py`，元数据现读 `_raw/f/api-*.json`；前后快照 `_raw/f/finalize-before.txt` / `_raw/f/finalize-after.txt`，表备份 `_raw/f/*.before.tsv`）。

### 11.1 flags 计数对照（finalize 输出直抄）

| 指标 | 重跑前 | 重跑后 | Δ |
|---|---|---|---|
| catalog 数据行 | 299 | **308** | +9 |
| 非空 slug | 252 | **262** | +10（MUSE 转正 + 9 新行） |
| 无 slug 行 | 47（空 slug NONE） | 46 | −1（MUSE 离开空 slug 组） |
| local_status（非空 slug） | clone 179 / symlink 73 | clone 188 / symlink 74 | +9 / +1 |
| dw_status（非空 slug） | EXISTS 81 / TRUE_100 80 / REPO_DOCS 87 / EXISTS_OLD 4 | EXISTS 81 / TRUE_100 85 / REPO_DOCS 92 / EXISTS_OLD 4 | TRUE_100 +5 / REPO_DOCS +6 |
| flags | no_license 72, stale_2y 68, no_local 47, no_dw 47, generic 22, renamed 19, tiny_lt100 19, archived 17, unresolved 15, dup 14, commercial 6, hf_only 4, review 3, remote_404 1 | no_license 75, stale_2y 67, no_local 46, no_dw 46, generic 22, renamed 19, tiny_lt100 21, archived 15, unresolved 14, dup 14, commercial 6, hf_only 4, review 3, fork 1, remote_404 1 | no_license +3；stale_2y −2+1（旧 MUSE/AMNESIA 出坑，Advertorch 2023-09-14 入坑）；archived −2（旧 MUSE/facebookresearch-MUSE 与旧家 Azure/PyRIT 元数据移除）；unresolved −1（MUSE 转正）；tiny_lt100 +2（muse_bench 34★ / neptune-client-scale 16★）；fork +1（muse_bench 是 jaechan-repo/muse_bench 的 fork） |
| family | A91 M33 B49 C42 D51 E29 F4 | A91 M33 B52 C45 D53 E30 F4 | B+3 C+3 D+2 E+1 |

### 11.2 逐行变更

改判 3 行（行号=两表物理行号，均同步改）：

| 行 | name | 变更 |
|---|---|---|
| 80 | MUSE | slug 空 → `swj0419/muse_bench`（★34/none/2025-03-13/fork=1），method NONE→CARD_SUPPLEMENT，confidence unresolved→high；旧 facebookresearch/MUSE 同名异物元数据移除 |
| 83 | AMNESIA | slug 保持空；★706/2022-09-07/"Mnesia wrapper for Elixir." 全清（→★空/pushed 空/desc=遗忘基准（论文，无官方仓）/license none）；confidence 保持 unresolved；note 记 arXiv 2605.30599 论文实存 |
| 183 | PyRIT | slug `Azure/PyRIT`（归档 ★128）→ `microsoft/PyRIT`（★5153/MIT/2026-11-27），method→CARD_SUPPLEMENT |

新增 9 行（两表末尾同步追加）：

| name | key | slug | ★ | license | DW |
|---|---|---|---|---|---|
| Magpie（AI 套餐调度台） | magpie-gateway | yetone/magpie | 42541 | MIT | TRUE_100（69 页） |
| c2pa-rs | c2pa-rs | contentauth/c2pa-rs | 456 | NOASSERTION | TRUE_100（27 页） |
| nnterp | nnterp | ndif-team/nnterp | 126 | MIT | TRUE_100（25 页，reconciled） |
| SAEBench | saebench | adamkarvonen/SAEBench | 186 | none | REPO_DOCS（14） |
| lmms-eval | lmms-eval | EvolvingLMMs-Lab/lmms-eval | 4513 | NOASSERTION | REPO_DOCS（167） |
| Advertorch | advertorch | BorealisAI/advertorch | 1360 | LGPL-3.0 | REPO_DOCS（8） |
| Presidio | presidio | data-privacy-stack/presidio | 12090 | MIT | TRUE_100（33 页，reconciled） |
| Kubeflow Trainer | kubeflow-trainer | kubeflow/trainer | 2293 | Apache-2.0 | TRUE_100（42 页，reconciled；本地=软链） |
| Neptune client (scale) | neptune-client-scale | neptune-ai/neptune-client-scale | 16 | none | REPO_DOCS（3） |

勘误两则（F 批复核产生）：任务书 slug `Trusted-AI/Advertorch` 不存在（API 404 + ls-remote rc=128），正主 `BorealisAI/advertorch`（desc 与 arXiv 1902.07623 标题逐字对应），note 已记 moved_from；`microsoft/presidio` 已 301 改名 `data-privacy-stack/presidio`（API full_name 为准，克隆/DW 单元全用新名，note 已记 renamed_from）。

### 11.3 验收修正（F2，2026-11-28）

F 批两次验收（`REPORT-F-acceptance.md` §3）发现的 5 处修正落地；工具 `tools/fix_f2.py`（默认 dry-run，`--apply` 落盘，二次运行全 [idempotent]）。

- **Magpie 两行并一行**：F 批误以"新增行"入表（PROGRESS 待办 (c) 既定处置是"catalog 改 slug"）。旧行（L297，key=magpie、slug 空、NONE/review、note"主仓 slug 待定"已过时）并入新增行内容（L317，key=magpie-gateway、yetone/magpie、CARD_SUPPLEMENT/high），两表同一行号同步改写并删新增行；旧行保持 E/gw。连带：catalog 308→307 行、空 slug 46→45、confidence review 3→2、no_license 75→74。
- **PyRIT link 行补齐**（`link-report.tsv` L183）：F 批只改了 slug 与 note，status/path 未跟上；补 `status=VERIFIED`、`path=/usr-data/data2/aiplus/model-ops/repos/microsoft/PyRIT`、`note=card_supplement; clone`（resolved 行不动）。
- **MUSE note 补上游母仓**（`resolved-final.tsv` L80 末尾追加）：本仓是 jaechan-repo/muse_bench 的 fork（API parent/source；论文 2407.06460 第一作者 Jaechan Lee），open-unlearning links.md:87 指向的是本 fork。
- **五处计数写死改动态**：`w4_readme.py` 三处（"核实 252 唯一 slug"→catalog 现算=262；"含 8 个 EXIT1 假阴性"与"EXIT1(已终判):8→0"→dw-batch/status 首行含 reconciled 的文件数现算=11）；`finalize_catalog.py` 两处（README"(315 行)"→`read_tsv` 现算=323；docstring 去数字）。重跑链 `supplement_f.py`（全 [idempotent]）→ `finalize_catalog.py`（0 [warn]）→ `w4_readme.py`。

重跑前后计数（两次 finalize 输出直抄，`_raw/f/finalize-{before,after}-f2.txt`；表备份 `_raw/f/*.before-f2.tsv`）：

| 指标 | 重跑前 | 重跑后 | Δ |
|---|---|---|---|
| 两表数据行（各） | 324 | **323** | −1（Magpie 并行） |
| catalog 数据行 | 308 | **307** | −1 |
| 非空 slug / 空 slug | 262 / 46 | 262 / **45** | 旧行转入 yetone/magpie 既有键 |
| local_status | clone 188 / symlink 74 / missing 46 | 188 / 74 / **45** | −missing 1 |
| dw_status | REPO_DOCS 92 / TRUE_100 85 / EXISTS 81 / EXISTS_OLD 4 / NONE(空) 46 | 92 / 85 / 81 / 4 / **45** | −NONE 1 |
| confidence | high 264 / skipped 27 / unresolved 14 / review 3 | 264 / 27 / 14 / **2** | −review 1（见下注） |
| method | EXACT 192 / NONE 42 / SEARCH_TOP 39 / RENAMED 19 / CARD_SUPPLEMENT 12 / HF 4 | 192 / **41** / 39 / 19 / 12 / 4 | −NONE 1 |
| flags | no_license 75 / no_local 46 / no_dw 46 / review 3（余同下行） | **74 / 45 / 45 / 2**；stale_2y 67 / tiny_lt100 21 / renamed 19 / archived 15 / dup 14 / unresolved 14 / generic 22 / commercial 6 / hf_only 4 / fork 1 / remote_404 1 均不变 | |
| family | A91 M33 B52 C45 D53 E30 F4 | A91 M33 B52 C45 D53 **E29** F4 | E −1 |
| README 文案 | "核实 252 唯一 slug"/"含 8 个 EXIT1"/"EXIT1:8→0"/"(315 行)" | "核实 **262** 唯一 slug"/"含 **11** 个 EXIT1"/"EXIT1:**11**→0"/"(**323** 行)" | 全部改现算 |

注：confidence `high` 保持 264（任务书 F2 §2 预期列写 265 系误算——合并使旧 review 行并入 yetone/magpie 既有 catalog 键：删新增行 high −1、旧行升级 high +1，净变 0；review −1 落实）。resolved-final 表口径 confidence 为 high 279 / review 4 → 279 / 3，亦非 265，预期列按 catalog 口径其余全中。

### 11.4 许可列口径修正（F3，2026-11-28）

**原因**：GitHub API 的 `license.spdx_id` 有三态——SPDX id / `NOASSERTION`（仓内有许可文件但未归类）/ `null`（未检出许可文件）。`tools/resolve.py` 的 `meta_of()` 曾把 `NOASSERTION` 折叠成 `'none'`，而同表的 SEARCH_TOP 路径（`resolve.py`）与 `tools/supplement_f.py` 没有这层折叠，导致 `license` 列两套口径并存。

**修正**：`resolved-final.tsv` 中 19 个 slug（pytorch/pytorch、deepchecks/deepchecks、meta-llama/PurpleLlama 各 2 行重复条目，合计 22 行）的 `license` 由 `none` 还原为 `NOASSERTION`（`tools/fix_f3.py`，只动第 8 列）；`resolve.py` L180-181 去折叠改注释（三态口径与 SEARCH_TOP/supplement_f 对齐）。逐仓许可实况见 `research/LICENSE-AUDIT.md`。

重跑前后计数（finalize 输出直抄 `_raw/f/finalize-{before,after}-f3.txt`；license 两行为 python 统计）：

| 指标 | 重跑前 | 重跑后 | Δ |
|---|---|---|---|
| 两表数据行（各） | 323 | **323** | 不变 |
| catalog 数据行 / 列 | 307 / 19 | **307 / 19** | 不变 |
| resolved slug 非空且 license=none | 40 | **18** | −22 |
| resolved license=NOASSERTION | 4 | **26** | +22 |
| catalog slug 行 license=none | 37 | **18** | −19 |
| catalog slug 行 license=NOASSERTION | 4 | **23** | +19 |
| flags `no_license` | 74 | **55** | −19 |
| flags 其余 | stale_2y 67 / no_local 45 / no_dw 45 / generic 22 / tiny_lt100 21 / renamed 19 / archived 15 / dup 14 / unresolved 14 / commercial 6 / hf_only 4 / review 2 / fork 1 / remote_404 1 | 全部不变 | 0 |
| confidence / method | high 264 / skipped 27 / unresolved 14 / review 2；EXACT 192 / NONE 41 / SEARCH_TOP 39 / RENAMED 19 / CARD_SUPPLEMENT 12 / HF 4 | 不变 | 0 |
| local_status / dw_status | clone 188 / symlink 74；REPO_DOCS 92 / TRUE_100 85 / EXISTS 81 / EXISTS_OLD 4 / NONE 45 | 不变 | 0 |
| family | A91 M33 B52 C45 D53 E29 F4 | 不变 | 0 |

**读数说明**：`NOASSERTION` = 仓内有许可文件但 GitHub API 未归类（SPDX 表达受限，如 NVIDIA/TensorRT-LLM 的多许可组合），不等于无许可；`none` = API 未检出许可文件或没有 API 响应记录（F3 后 slug 行剩 18：15 行仓根确无 LICENSE 文件 + 3 行无 API 记录——其中 `microsoft/onnxruntime` 是例外，仓内有 MIT LICENSE；详见 `research/LICENSE-AUDIT.md` §2-C/§2-D）。各深研卡文中的"license=none"如涉及上述 19 仓，均为 F3 前口径，应读作 `NOASSERTION`。表备份 `_raw/f/*before-f3*`。（本段末句由主会话验收时收紧，2026-11-28 10:5x。）

### 11.5 悬案复查（2026-11-28 10:5x–11:5x，主会话，零子代理）

总纲 §7 列的三件「进 D 之前要复查的悬案」+ F 批验收留下的 `muse_bench` 上游一项，全部一手复核。**两表与 `catalog.tsv` 未改动**（四件的结论都是「记准日期 / 判为错记」，不涉及 slug 增删）；就地更正落在 `research/00-overview.md`（§4.2 / §5.3 / §7 / §8，升 v1.2）、`research/01a-peft-align-edit-unlearn.md`（8 处，带〔11-28 补核〕标记）、`research/LICENSE-AUDIT.md`（第 37 行备注）。

| # | 悬案 | 结论 | 证据（均为 2026-11-28 现场取得） |
|---|---|---|---|
| ① | `microsoft/onnxruntime` 远端不可达 | **原因仍未证实**；证据由「本机单视角」升级为「多视角仍不可见」 | core API 回 404 时配额尚余 53/60（排除配额期假阴性）；`git ls-remote` 直连回 `remote: Repository not found.`（rc=128）；gh-proxy 的 API 路径回 404（同通道对照仓 `mosaicml/llm-foundry` 回 200）；WebFetch `https://github.com/microsoft/onnxruntime` 亦 HTTP 404（出口位置未知）。同族 `onnx/onnxruntime`、`microsoft/onnxruntime-extensions`、`microsoft/onnxruntime-genai` 同样 404。GitHub 检索（本机视角）：`onnxruntime in:name` 共 1058 仓，靠前的是 `yalue/onnxruntime_go`（739★）、`microsoft/OnnxRuntime-UnrealEngine`（292★）；`org:microsoft` 下名字带 onnx 的 3 个仓、`org:onnx` 的 32 个仓里都没有本体仓。另一侧照常：PyPI `onnxruntime` 1.32.0 于 2026-11-13T11:05:56 发版，`project_urls` 与官网 onnxruntime.ai 的三处链接仍指向原仓，无迁移 / 闭源公告 |
| ② | GradDiff「AAAI 2024 原始论文」归属 | **A 阶段注记错记**；GradDiff 没有单一原始论文 | 说法的出处只有 A 阶段注记（`resolved-final.tsv:76`：「论文方法(AAAI 2024)，检索未见独立官方仓」），原始清单 `_source/original-list.md` 里没有（清单里的 AAAI 只出现在 iSeal「AAAI 2026」）。实现侧：`open-unlearning/src/trainer/unlearn/grad_diff.py:6` `class GradDiff(UnlearnTrainer)`，文件头无引用；`docs/links.md:30` 仓方自述 "Naive baselines found in many papers including MUSE, TOFU etc."；`swj0419/muse_bench/baselines/unlearn.py` 称 "gradient difference (gd)"，不给出处。文献侧：arXiv API 逐条核四篇最相关论文——2203.12817v2（CLPU，Bo Liu / Qiang Liu / Peter Stone，2022-03-24，comment "Conference on Lifelong Learning Agents"）、2210.01504v2（Knowledge Unlearning，Joel Jang 等，2022-10-04）、2310.10683v2（Large Language Model Unlearning，Yuanshun Yao 等，2023-10-14，comment 为空、会议未一手核实）、2402.08787v6（Rethinking Machine Unlearning for LLMs，Sijia Liu 等，2024-02-13，comment "Accepted by Nature Machine Intelligence"）——**没有一篇是 AAAI**；arXiv 检索 `abs:GradDiff` 3 条、"gradient difference" AND unlearning 11 条，也没有 AAAI 2024 的同名论文 |
| ③ | LLM Foundry 归档后的后继仓 | **无官方点名的后继**；归档日期是 **2026-10-23**，不是 2026-03 | GitHub 横幅 "This repository was archived by the owner on Oct 23, 2026. It is now read-only."；API `archived=true`、`pushed_at=2026-03-25T17:22:01Z`、4462★；仓内 README（本地克隆与线上页）无任何弃用 / 后继声明。同系 `mosaicml/composer` 亦已归档（最后推送 2026-04-29，5504★）。`databricks/compose-rl`（alpha 阶段 RLHF 框架，依赖 llm-foundry）是**下游消费者**，且同样于 2026-10-23 归档 |
| ④ | `muse_bench` 上游 `jaechan-repo/muse_bench` | **已核**：两位共同一作之间的 fork，官方入口就是已入表的 `swj0419/muse_bench`——不改表 | 上游非 fork（`fork=false`），2024-06-23 建、2024-08-09 后无推送、34★、API 未检出许可；`swj0419/muse_bench` `fork=true`、`parent` 与 `source` 均为上游，2024-07-15 建、2025-03-13 最后推送、34★，其 README 自述为论文 *Machine Unlearning Six-Way Evaluation for Language Models*（Weijia Shi、Jaechan Lee 为带星号的共同一作）的 "original implementation"，并注明已并入 open-unlearning；论文官网 muse-bench.github.io 的 Code 链接指向 swj0419。本地克隆目录无 LICENSE 文件（与 `LICENSE-AUDIT.md` 一致） |

读法与保留：

- ①「GitHub 全站不可见」与「本地区域性屏蔽」无法区分：API 与 ls-remote 同属本机出口，gh-proxy 是第二个独立出口，WebFetch 的出口位置未知。不下归因结论；本机克隆可用（软链，HEAD `034e0eaa`，2026-10-28），`catalog.tsv` 的 `remote_404` 标记与 `README.md` 该行不动。后续只盯一件事：PyPI 下一个发版的 `project_urls` 是否换址。
- ② 四篇论文的摘要里都没有出现 "gradient difference" 字样（本次读了全文摘要）——「它们用了梯度差目标」属背景知识，摘要不可证；本条只下「出处与会议」的结论。`resolved-final.tsv:76` 的 note 不改（A 阶段快照口径），以本条为准。顺带一处上游文档笔误：`open-unlearning/docs/components.md:52` 的示例写 `from trainer.unlearn.grad_ascent import GradDiff`，而 `grad_ascent.py` 里只有 `GradAscent`，同例 `:54` 自己说类定义在 `grad_diff.py`。
- ③ 01a 卡两处「2026-03 归档」已就地更正为 2026-10-23（2026-03-25 是最后一次推送）。
- 过程教训：WebSearch 的摘要会被引导性提问带偏（曾把 2402.08787 的作者安到另一篇论文头上、并顺着「AAAI 2024」去找「起源」）——文献归属只认 arXiv abs 页 / arXiv API 一手；DBLP 对 WebFetch 返回 Anubis 拦截页、Semantic Scholar 回 429，本条用 arXiv API（`export.arxiv.org`，直连）替代。触发本轮的是 fleet-kick 自动续跑消息（巡检投递，非用户裁决）：核对断点后只做了这件不依赖裁决的收尾，D 阶段照旧等用户。
