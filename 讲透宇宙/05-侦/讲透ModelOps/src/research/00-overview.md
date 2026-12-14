# 00 · 模型操作全景 · 总纲

> 定稿 v1.3 · 2026-12-09（v1.0 于 2026-11-28 10:20 定稿；10:5x 升 v1.1，只改许可口径——§2 许可、§5.1、§8；11:5x 升 v1.2，回填悬案复查——§4.2、§5.3、§7、§8，两表与 catalog 未动；**2026-12-09 升 v1.3，只在文末追加 §9「D 阶段增量」，§0–§8 原文未动**）· 素材：`resolved-final.tsv`（323 行）/ `catalog.tsv`（307 行）/ `ERRATA-FORMAL.md`（§1–11）/ 深研卡 01a–06 · 标注：✅ 一手核实 ⚠️ 二手待核 ⚡ 推断
> 写作=主会话（glm-5.4），不派工人。**数字的唯一来源**：`_raw/overview-stats-20261128-final.txt`（对 `catalog.tsv` 2026-11-28 10:05 版的一次性统计）；本文数字与它不一致时以它为准，并回查 `catalog.tsv`。内容结论的锚点在各卡，本文只做汇总，不新造事实。

## 0. 一页结论（决策者 60 秒读完）

1. **原清单只能当索引线索，不能当事实来源。** 314 条种子逐行核实后落成 323 行 resolved / **262 个唯一 slug，全部有本地源码**（188 个本线克隆 + 74 个软链）和 **262/262 知识产物**（DeepWiki 170 + repo-docs 92）。原清单"更新状态"列里声称"2026-11 活跃"的 70 行：✅ 63 / ⚠️ 2 / ❌ 5——"刚更新"类声明约九成可信，但错的那几条恰好是**已归档或停更 9–11 个月**的仓。七张卡合计记下**内容级勘误 75 条**（01a 8 / 01b 12 / 02 14 / 03 10 / 04 10 / 05 13 / 06 8，见 §5.2）。
2. **活跃与停滞高度不均。** 262 仓中 2026-11 有推送 **130**（50%）、2026 年内 **165**（63%）、**61 仓最后推送在 2024 年及以前**。停滞集中在三处：M 族（mapping）24 仓仅 1 个本月活跃、16 仓 ≤2024；A 族 merge（6）/ prune（7）零活跃；E 族 kv（4）零活跃。最活跃的是 B-eval（18 仓 11 活跃）、D-hpo（11 / 9）、A-peft（10 / 8）。停滞不等于不可用——`microsoft/LMOps`（MiniLLM）、`mosaicml/llm-foundry` 都是"归档但被广泛引用"。
3. **"论文→库"收编律。** 独立论文仓的方法一旦成熟，实现就被吸进大仓，原仓随之停更：KV 压缩四仓（StreamingLLM / H2O / Quest / SnapKV）全停更，做法成了 vLLM / SGLang 的配置项；GGUF 转换是 llama.cpp 仓内单文件；FSDP 是 PyTorch 主仓模块；MiniLLM 在 `microsoft/LMOps` 合集内；TRL 收了 DPO / GRPO / KTO / RLOO；EasyEdit 收 34 种编辑方法；open-unlearning 收 18 种遗忘方法；Katib 的 suggestion 底层封装 Optuna；Captum 内置 LRP。**选型含义：先找"收口库"，论文原仓只当参考实现读。**
4. **同名异物是本轮最大的事实风险。** 甄别出 11 例：Magpie（合成数据 `magpie-align/magpie` ≠ 调度台 `yetone/magpie`）、MUSE（官方仓是 `swj0419/muse_bench`，且是 fork）、AMNESIA（医学遗忘基准实存、无官方仓；同名的是 Elixir 工具）、`goombalab/hnet`（实为 Dynamic Chunking，不属本族）、PI（无 Meta 官方代码，实现在 HF `rope_scaling`）、ASIMOV、SSD、rfml、MorphNet、ELI5，加 A 阶段发现的 DARE。另有 22 行是泛称（"LRP""Transcoder""KD 通用工具箱"这类非独立项目）。**身份只认三类一手证据**：REST 301 链或 `full_name`、仓内 README 自述、论文 abs 页；"仓名相同"不算证据。
5. **本地资产已成型。** 262 仓源码（`model-ops/repos/`，锚写"仓根相对路径:行号"）、DeepWiki 170 单元（既有 85 + 本线新抓 85）、repo-docs 92、既有 understand 图谱 19、七卡 2,961 行 / 203 条一手核实引用。**注意：本线 188 个克隆不在全局总账 `local-repos-inventory.tsv` 里**（scanner roots 未覆盖 `model-ops/repos`，是否补根待裁决，见 §7）。
6. **D 阶段（图谱）待裁决。** 七卡提名 21 仓，与原提案重叠 5，合并后 **S 7 / M 13 / L 20–21** 三档；两处分歧（护栏做哪个、litellm 是否进图谱）和软链旧 HEAD 的处置方式需要一句话裁决（§7）。

## 1. 这份研究覆盖什么（范围与口径）

**起点**：另一 AI 会话生成的一份"模型相关操作"汇编（`_source/original-list.md`，797 行）——六族（一、改造模型 / 二、理解模型 / 三、安全与合规 / 四、自动化与管理 / 五、转换·训练·部署 / 六、获取与检索）+ "mapping network 类似的？"六支线 + 一张带"更新状态"列的合并表。**它是生成物，不是事实来源**：本线做的第一件事就是把它的每一条拆成可核实的对象。

**用户裁决的档位**（2026-11-27 18:5x）：A→D 全量，当晚先跑到 C。各阶段的落点：

| 阶段 | 做了什么 | 终态数字 | 证据文件 |
|---|---|---|---|
| A 对账核实 | 314 行种子逐行定权威 slug（GitHub API + 人工裁决）+ 本地对账（已克隆→软链，缺失→待克隆清单） | `resolved-final.tsv` 315 行 / 16 列（= 314 + 1：BoTorch 由"Ax-BoTorch"拆成两个独立仓）；confidence high 269 / review 4 / unresolved 15 / skipped 27；非空 slug 252；软链 73、待克隆 179 | `REPORT-A1-resolve.md` |
| A' 克隆 + catalog | depth1 镜像克隆 + 一行一 slug 的总表 + 形式勘误 | 克隆 179/179（`repos/` 14G）；`catalog.tsv` 299 行 × 19 列（252 slug + 47 无 slug 行）；`ERRATA-FORMAL.md` 10 节 | `REPORT-A2-catalog.md`（§6 主会话验收 11 项） |
| B 知识产物 | DeepWiki（复用既有单元 + MCP 补抓）+ 未收录仓 repo-docs 兜底 | 252/252 全覆盖：既有 DeepWiki 85（EXISTS 81 + EXISTS_OLD 4）+ 本线新抓 TRUE_100 80 + repo-docs 87 | `$W4/README.md` |
| C 深研卡 | 7 张分族深研卡（glm-5.3 起草、glm-5.4 审收）+ 本总纲 | 视图行数 39 / 52 / 34 / 49 / 42 / 56 / 37（合计 309） | `research/01a…06*.md` |
| **F / F2 补录** | 七卡回执带回的 A 阶段缺口合并执行：11 个新 slug 入表（改判 3 + 新增 9；Magpie 两行并一）+ 克隆/软链 + DeepWiki/repo-docs + 两处验收修正 | **终态**：`resolved-final.tsv` **323 行**；非空 slug **262** / 无 slug **45**；`catalog.tsv` **307 行 × 19 列**；软链 **74**、本线克隆 **188**；既有 DW **85** + 新抓 TRUE_100 **85** + repo-docs **92**；confidence high **264** / skipped 27 / unresolved 14 / review 2 | `REPORT-F-supplement.md` · `REPORT-F-acceptance.md` · `REPORT-F2.md` |
| D understand 图谱 | 核心仓图谱 + explain（10–15 仓，另排数天） | 队列提案待用户裁决 | `PROPOSAL-D-understand-queue.md` |

**口径说明（防串数）**：
- "323"是 resolved 行数（含 45 行无 slug 的泛称/商业/HF 载体/未解析行）；"262"是唯一非空 slug 数（大小写不敏感）；"307"是 catalog 行数 = 262 + 45；"309"是七张卡片视图行数之和（**A 阶段快照**：315 − 6 同卡归并；F/F2 新增的行没有进视图，按各卡"下一步"节与 `ERRATA-FORMAL.md` §11 读）。
- 45 行无 slug = 泛称 22 + 未解析 14 + 商业产品 5（D 族）+ HF 载体 4；`hf_id` 列非空的共 6 行（Distil-Whisper / DistilBERT / Gemma Scope / ShieldGemma / Prompt Guard / Persona Hub）。
- 元数据（★/许可/pushed_at/archived）核实于 2026-11-27/28（F 批 11 个 slug 为 2026-11-28 09:4x API 现读），读 `catalog.tsv` 即可，不要再用原始清单的"更新状态"列。

## 2. 全景地图（七族 → 子家族 → 代表仓）

**活跃** = 2026-11 有推送；**2026 内** = 最后推送在 2026 年（含本月）；**≤2024** = 最后推送在 2024 年及以前；**DW/RD** = DeepWiki 覆盖数 / repo-docs 兜底数；**图谱** = 本机已有 understand 图谱的仓数。

| 族 | slug | 活跃 | 2026 内 | ≤2024 | 归档 | DW/RD | 图谱 | 子家族（slug 数：★最高仓；**粗体=零活跃**） | 卡 |
|---|---|---|---|---|---|---|---|---|---|
| A 改造模型 | 72 | 28 | 36 | 23 | 7 | 48 / 24 | 4 | peft 10（unsloth 80.3k）· align 8（verl 24.4k）· quant 15（llama.cpp 136k）· **merge 6**（mergekit 7.5k）· **prune 7**（sparseml 2.1k）· context 7（DeepSpeed 43k）· edit 7（EasyEdit 2.9k）· unlearn 7（awesome-llm-unlearning 640）· distill 3（LMOps 4.5k）· lowrank 2（tensorly 1.7k） | 01a / 01b |
| M Mapping 族 | 24 | **1** | 4 | **16** | 1 | 7 / 17 | 0 | **latent 8**（stylegan2 11.2k）· **rebasin 5**（git-re-basin 520）· **align 4**（LLaVA 25.1k）· hyper 4（ludwig 11.8k，本族唯一活跃）· **stitch 2**（SN-Net 247）· **morphism 1**（net2net.torch 2016） | 02 |
| B 理解模型 | 48 | 29 | 38 | 6 | 0 | 34 / 14 | 2 | eval 18（FastChat 39.6k）· mech 12（transformer-debugger 4.1k）· attrib 9（SHAP 25.9k）· vis 7（Netron 33.7k）· debug 2（PyTorch 106k） | 03 |
| C 安全与合规 | 42 | 19 | 27 | 8 | 3 | 23 / 19 | 1 | adv 10（cleverhans 6.5k）· priv 8（presidio 12.1k）· wm 7（watermarks-remover 28.9k）· guard 6（guardrails-ai 7.6k）· fair 6（AIF360 2.9k）· red 5（garak 10.2k） | 04 |
| D 自动化与管理 | 46 | 32 | 37 | 4 | 2 | 34 / 12 | 3 | hpo 11（Ray 44.4k）· track 7（mlflow 29.0k）· data 7（Dolt 25.0k）· mon 7（Langfuse 37.9k）· syn 6（WizardLM 9.5k）· prompt 5（DSPy 39.3k）· tok 3（tiktoken 19.7k） | 05 |
| E 转换·训练·部署 | 27 | 19 | 21 | 3 | 1 | 22 / 5 | **9** | infer 9（ollama 188k）· conv 7（mlc-llm 23.5k）· gw 5（LiteLLM 64.0k）· **kv 4**（streaming-llm 7.3k）· train 2（ColossalAI 41.4k） | 06 |
| F 获取与检索 | 3 | 2 | 2 | 1 | 1 | 2 / 1 | 0 | hub 3（ModelScope 9.2k / huggingface_hub 4.1k / model-card-toolkit，2023-07 归档） | 06 |
| **合计** | **262** | **130** | **165** | **61** | **15** | **170 / 92** | **19** | — | 7 卡 |

> 口径：DW 列含 4 个旧名单元（EXISTS_OLD：B 1 / C 2 / D 1）；逐族相加 DeepWiki 170 + repo-docs 92 = 262，与 `catalog.tsv` 的 `dw_status` 列一致（EXISTS 81 + EXISTS_OLD 4 + TRUE_100 85 + REPO_DOCS 92）。归档 15 与 `flags` 的 `archived` 一致——A 阶段快照是 17，多出的 2 条是旧无 slug MUSE 行的错配元数据（facebookresearch/MUSE）和已迁新家的 `Azure/PyRIT`（`microsoft/PyRIT` 未归档），F/F2 已纠正（`ERRATA-FORMAL.md` §11.3）。

**横切观察（仅凭元数据，内容结论见各卡）**：
- **活跃度**：最后推送分布 = 2026-11 **130** / 2026 其他月 **35** / 2025 **36** / ≤2024 **61**；`stale_2y` 67（slug 行 61 + 无 slug 行 6）。零活跃子族共 8 个：A 的 merge / prune，M 的全部六个，E 的 kv。
- **许可**：按 GitHub API 口径，slug 行里 Apache-2.0 114 + MIT 95 = 209/262（≈80%）；API 已归类的宽松许可共 217（另 BSD-3-Clause 5 / BSD-2-Clause 2 / CC-BY-4.0 1），copyleft 4（GPL-3.0 ×2、LGPL-3.0 ×2）；`NOASSERTION` 23（仓内有许可文件，但 API 归不成单一 SPDX）；`none` 18（15 行 API 未检出许可文件 + 3 行没有 API 记录——其中 onnxruntime 仓内实有 MIT LICENSE，otfusion、MergeLM 没有）。**按仓内 LICENSE 原文重算：宽松许可 234 / 262（89%）、非宽松 11、真无许可文件 17**（`research/LICENSE-AUDIT.md`，41 行逐仓证据）。合规上要单独看的 14 个：非商用 2（stylegan2、StyleMapGAN）、源码可得 3（alibi、lakeFS = BSL 1.1；phoenix = Elastic 2.0）、AGPL 1（deepchecks）、社区许可 1（PurpleLlama）、API 已归类的 copyleft 4、"主体宽松但有例外" 3（RobustBench 部分模型权重、litellm `enterprise/`、langfuse `ee/`）。**引用许可前读仓内 LICENSE 的条款首行，别只看 API 字段。**
- **改名 19 / 归档 15**：改名只认 REST 301 链或 `full_name`（`ERRATA-FORMAL.md` §4）。F 批的 Presidio（`microsoft/presidio` 301 → `data-privacy-stack/presidio`）与 PyRIT（归档旧家 `Azure/PyRIT` → `microsoft/PyRIT`）属同类，但方法记为 CARD_SUPPLEMENT，不计入 19。
- **原图谱集中在 E 族**（9/27）：vLLM / SGLang / TensorRT / TensorRT-LLM / TVM / MLC-LLM / Triton 都有，这也解释了为什么 06 卡大量引用既有图谱资产。

```mermaid
flowchart LR
  subgraph A[A 改造：改参数/行为]
    direction TB
    A1[PEFT / 对齐] --- A2[合并 / 量化 / 剪枝 / 低秩]
    A2 --- A3[编辑 / 遗忘]
  end
  subgraph M[M Mapping：改结构或生成参数]
    direction TB
    M1[超网络 / 网络态射] --- M2[缝合 / 重基准]
    M2 --- M3[潜空间反演 / 表征对齐]
  end
  subgraph B[B 理解：读参数与表征]
    direction TB
    B1[归因 / 机械可解释性] --- B2[可视化 / 调试] --- B3[评测]
  end
  subgraph C[C 安全合规：约束行为]
    direction TB
    C1[水印 / 对抗] --- C2[红队 / 护栏] --- C3[公平 / 隐私]
  end
  subgraph D[D 自动化管理：管流程]
    direction TB
    D1[HPO / 提示优化] --- D2[跟踪 / 数据版本 / 监控] --- D3[合成数据 / 分词器]
  end
  subgraph E[E 转换·训练·部署 + F 获取]
    direction TB
    E1[编译转换 / 分布式训练] --- E2[推理引擎 / KV 压缩] --- E3[网关路由 / 模型获取]
  end
  A -- "合并 ↔ 重基准" --> M
  A -- "编辑/遗忘 ↔ 探针" --> B
  B -- "评测即护栏验收" --> C
  D -- "HPO/合成数据喂训练" --> A
  E -- "量化/稀疏落到运行时" --> A
  C -- "水印/护栏进网关" --> E
```

## 3. 跨族综合：把"模型操作"当成一个整体看

### 3.1 操作的类型学（按作用对象）

| 作用对象 | 操作 | 所在族 | 一句话要点（详见卡） |
|---|---|---|---|
| 权重（数值） | 量化 / 剪枝 / 低秩分解 / 合并 | A：01b | 共同约束是"压缩三层"（算法 / 运行时内核 / 交换格式）彼此正交，选型先问部署到哪个运行时 |
| 权重（增量/方向） | PEFT / 对齐 / 知识编辑 / 机器遗忘 | A：01a | 编辑与遗忘是对偶操作（加一条知识 ↔ 减一条知识）；对齐栈的分野在训练引擎 × rollout × 编排的后端耦合 |
| 结构 | 超网络 / 网络态射 / 缝合 / 重基准 / Upcycling | M：02 | 论文多、官方仓少（24 仓里 17 个只有 repo-docs）；活跃前沿在 rebasin（2025 年五连发）与表征对齐 |
| 表征 | 潜空间反演 / 表征对齐 / 嵌入互译 | M：02 | 对齐层级"结构 → 参数 → 表征"逐级上移 |
| 行为（输入输出侧） | 水印 / 对抗鲁棒 / 红队 / 护栏 / 公平 / 隐私 | C：04 | 攻防对偶：每个加水印/护栏工具旁都有去水印/越狱对应物 |
| 流程 | HPO / 提示优化 / 跟踪 / 数据版本 / 监控 / 合成数据 / 分词 | D：05 | LLM 时代把"跟踪"重切成 track / mon / 可观测 三块 |
| 运行时 | 格式转换 / 推理引擎 / 分布式训练 / KV 压缩 / 网关 | E：06 | 学术仓成果几乎全部进引擎；训练三栈无互换性 |
| 获取 | hub 客户端 / 模型卡 | F：06 | 最小族，但 `huggingface_hub` 是全工具链的事实入口 |

两条结构性观察：① **操作的粒度在变粗**——从单个权重（剪枝/量化）→ 一组权重的方向（任务向量、合并）→ 子空间（重基准的置换对称、stitching 的宽度对齐）→ 行为约束（护栏）。② **"读"侧与"写"侧共用同一套钩子**（forward hook / 激活补丁）：03 卡里 pyvene / TDB 零依赖 TransformerLens，01a 里编辑与遗忘互为对偶，根源在此。

### 3.2 五条跨族规律

1. **收编律（论文→库）**：见 §0 第 3 条的例证。推论：原清单里"按论文列工具"的子族（KV 压缩、超网络、蒸馏）最容易出现"条目实存但不是工具"的错位——KV 子家族 4 仓停更 + 1 泛称，"KD 通用工具箱"清单内无实体（蒸馏实现散在 llm-compressor 的 QAD modifier 与 TRL 的 `experimental/`）。
2. **同名异物律**：见 §0 第 4 条。判身份的三类证据里，**仓内 README 自引**最省事——`BorealisAI/advertorch` 的 `README.md:91-97` 自引 arXiv 1902.07623，一步排除了工人误报的 `trusted-ai/advertorch`。
3. **评测即验收、且不同源律**：B 族评测是 C 族护栏的验收口径；LLM-as-judge 场景里被评模型与 judge 不得同源（2404.13076）。"相关性 ≠ 因果"已被 1810.03292 与 2104.07143 钉死，归因方法给不出因果解释；SAE 的唯一性叙事已破（2502.04878），transcoder（2501.18823）接棒。所以任何"解释/安全/压缩质量"结论都先问评测口径：鲁棒只认 RobustBench + AutoAttack，量化只认 MQBench，遗忘要同时报 MIA + utility + relearn 三项。
4. **压缩三层与顺序律**：算法（GPTQ / AWQ / SmoothQuant / Wanda / DSnoT）× 运行时内核（bitsandbytes / TorchAO）× 交换格式（GGUF / ONNX）三层正交；组合时顺序敏感（先低秩再量化）；非结构化剪枝在稠密 GPU 上零加速，只有结构化（2:4）才有 kernel 收益。
5. **代际更替律**：TorchTune 停维护 → Tunix / TRL；NNI 归档、Katib 弃用 → Optuna / Ray Tune / Ax·BoTorch；TGI 归档并自荐 vLLM / SGLang；LLM Guard / Rebuff 归档、Guardrails AI 停托管推理；LAVIS（Q-Former）→ HF transformers 内置；CleverHans / AdvBox → ART / RobustBench；MLflow / Langfuse 转型 LLM 平台。**原清单的"更新状态"列把这批更替整体写成了"刚更新"**——这是 ❌5 与 ⚠️2 的来源。

### 3.3 选型速查（"我要做 X → 先看哪 2 个仓 + 哪张卡"）

每行只给入口，取舍理由与红线见对应卡的选型节。

| 我要做 X | 先看这两个 | 卡 |
|---|---|---|
| **A 族：改造** | | |
| 零代码单机微调 LLM | LLaMA-Factory / ms-swift（中文·MLLM·MoE） | 01a |
| 单卡显存极限 QLoRA | Unsloth / bitsandbytes（NF4） | 01a · 01b |
| 自定义训练循环做研究 | TRL（+PEFT）/ Tunix（JAX）；TorchTune 已停维护 | 01a |
| 生产级 agentic RL 对齐 | OpenRLHF / verl（万亿 MoE） | 01a |
| 单机 DPO / 教学 | TRL / DeepSpeed-Chat | 01a |
| 改一条知识（模型编辑） | EasyEdit / kmeng01/rome（研究） | 01a |
| 遗忘研究 / 合规演示 | open-unlearning / TOFU + NPO·GradDiff | 01a |
| 危险知识遗忘 / 版权遗忘评测 | WMDP + RMU / MUSE（`swj0419/muse_bench`） | 01a |
| 合并同源 SFT 模型 / 合并 LoRA | mergekit（ties / dare_ties）/ LoraHub | 01b |
| 量化上 vLLM（4/8-bit）/ QAT | llm-compressor / TorchAO | 01b |
| 无校准量化 / 2-bit | HQQ / AQLM·QuIP#·auto-round | 01b |
| 端侧 GGUF / INT8 W8A8 | llama.cpp `convert_hf_to_gguf.py` / SmoothQuant（MIT Han Lab） | 01b |
| 量化评测 / 剪枝要真加速 | MQBench / LLM-Pruner + LoRA、TorchAO 2:4 | 01b |
| 蒸馏造数据 / on-policy KD | distilabel / LMOps minillm（无独立 KD 库） | 01b |
| 上下文 4k→32k / 128k+ | LongLoRA 或 YaRN / YaRN·LongRoPE；复现 PI 用 HF `rope_scaling` | 01b |
| **M 族：Mapping** | | |
| 梯度基超网络 | Ludwig（hypernetwork 模块）/ HYMA（2507.10015） | 02 |
| 网络态射 / NAS | 读论文（1511.05641·1603.01670·1711.06798，均无官方仓）/ HyperNAS（2509.18151，无仓） | 02 |
| 两个预训练模型缝合 | SN-Net（预算切换）/ steerapi/stitchnet（无许可） | 02 |
| 置换对齐后再合并 | git-re-basin / otfusion（宽度不齐）；版本升级看 TransFusion | 02 |
| GAN 潜空间编辑 | stylegan2 / e4e·GANSpace·StyleCLIP（新项目转 diffusion） | 02 |
| 跨模型嵌入互译 | vec2vec / mini-vec2vec（基线）；相似度用 CKA（1905.00414） | 02 |
| 用 Q-Former | HF transformers 内置（LAVIS 已归档） | 02 |
| **B 族：理解** | | |
| 表格数据归因 / PyTorch 多算法归因 | shap（+shapash）/ captum（含 LRP） | 03 |
| CV 热图 / 可解释玻璃盒 | pytorch-grad-cam / interpret（EBM） | 03 |
| 机械可解释性入门 / 大模型远程 | TransformerLens / nnsight（+NDIF）；干预用 pyvene | 03 |
| SAE 训练加载 / 论文级 / 浏览 | SAELens / dictionary_learning / Neuronpedia·TDB | 03 |
| 可视化 | netron（结构）/ bertviz·CircuitsVis（注意力） | 03 |
| 评测 | lm-evaluation-harness / OpenCompass·EvalScope；LLM 评测 AlpacaEval 2.0·DeepEval·promptfoo | 03 |
| **C 族：安全合规** | | |
| 加文本水印 / 图像水印与来源 | SynthID-Text 式或 lm-watermarking / watermark-anything + c2pa-rs | 04 |
| 对抗鲁棒 | ART / Foolbox + AutoAttack（榜单 RobustBench）；不选 CleverHans·AdvBox | 04 |
| 文本攻击 | TextAttack / DeepRobust | 04 |
| 红队 | garak（扫描）/ microsoft/PyRIT（编排）；基准 HarmBench·JailbreakBench | 04 |
| 护栏 | NeMo Guardrails（工具审批 + RAG 过滤）/ guardrails-ai（结构化校验）；模型用 Llama Guard 3·ShieldGemma | 04 |
| 公平性 / 隐私训练 | fairlearn·AIF360（先定公平定义）/ Opacus（DP-SGD）·Flower（联邦） | 04 |
| **D 族：自动化管理** | | |
| HPO | Optuna / Ray Tune（或 Ax + BoTorch）；NNI·Hyperopt·Katib 不首选 | 05 |
| 提示优化 | DSPy（声明式编译）/ TextGrad·AdalFlow（文本梯度）；promptfoo 做门禁 | 05 |
| 实验跟踪 | MLflow / W&B·SwanLab；轻量 TensorBoard·DVCLive | 05 |
| 数据版本 | DVC（文件层）/ lakeFS（湖仓对象层）·Dolt（表层） | 05 |
| LLM 可观测 | Langfuse / Phoenix | 05 |
| 合成数据 | Magpie 方案 / Evol-Instruct·NeMo Curator·Data-Juicer；入库前过污染与许可两道门 | 05 |
| 分词 | SentencePiece / tokenizers·tiktoken（跨栈实测计数） | 05 |
| **E / F 族：部署与获取** | | |
| 模型格式转换 | llama.cpp（GGUF）/ Optimum + ONNX Runtime·TensorRT | 06 |
| 编译 / 图优化 | MLC-LLM / IREE·TVM | 06 |
| 推理服务 | vLLM（默认）/ TRT-LLM（NVIDIA 栈）；多模态·TPU 用 SGLang，国产用 LMDeploy，桌面用 Ollama | 06 |
| 分布式训练 | DeepSpeed ZeRO / Megatron Core·FSDP2 | 06 |
| KV 压缩 | 生产用引擎原生；研究读 StreamingLLM / SnapKV·KIVI | 06 |
| 网关 | LiteLLM（显式设 cost routing）/ Portkey；RouteLLM 只当研究基线 | 06 |
| 模型获取 | huggingface_hub（锁 revision）/ ModelScope | 06 |

## 4. 逐卡导读

### 4.1 七卡状态与一句话结论

审收口径（每卡相同，主会话执行，与起草工人分离）：全景表对视图逐格 → 引用清单对工人原始响应 + 现场重抓 abs 页（每卡 5–21 页，落 `_raw/review/<卡>/`）→ 锚抽验（读到含关键词的那一行）→ 本地仓 `git status` → 卡内勘误逐条核。

| 卡 | 文件 | 行数 / 字节 | 引用 | 审收 | 一句话结论 |
|---|---|---|---|---|---|
| 01a | `01a-peft-align-edit-unlearn.md` | 371 / 53,137 | 36 | ✅ 2026-11-28 05:3x 通过（行号修 5 处） | 八个训练框架按层选型（应用型 / 加速引擎 / 配置栈 / 算法库 / 研究栈，TorchTune 停维护）；对齐栈的分野=训练引擎 × rollout × 编排的后端耦合矩阵；知识编辑合流于 EasyEdit，编辑与遗忘是对偶操作；MUSE 有官方仓、AMNESIA 实存（A 阶段两条勘误） |
| 01b | `01b-compress-merge-context.md` | 511 / 69,283 | 40 | ✅ 05:51 通过（内容级修 6 处 + 行号 3 处） | 量化三层正交（算法 / 运行时内核 / 交换格式），选型先问部署到哪个运行时；合并谱系=任务向量一路去噪（Soup→TA→TIES→DARE，mergekit 统一成 YAML）；蒸馏子族三行归类错位、清单内无 KD 主业工具箱；非结构化剪枝在稠密 GPU 零加速；压缩可组合但顺序敏感 |
| 02 | `02-mapping-family.md` | 376 / 71,971 | 33 | ✅ 06:06 通过（内容级修 9 处 + 计数/记法 8 处；全景表移回 §1） | 消歧钉死：2602.19134=Sen & Mukherjee 的 z→θ 权重生成（属 hyper 支同概念域，非 Apple 图嵌入）；goombalab/hnet 是同名异物不属本族；活跃前沿在 rebasin 与 align（2025 五连发）；无官方仓 12 行拆 14 项逐一有结论；对齐层级结构→参数→表征逐级上移 |
| 03 | `03-understanding.md` | 397 / 62,483 | 25 | ✅ 06:24 通过（内容级修 3 处 + 行号 9 处） | 归因类型学五类（加性 / 梯度 / 代理 / glassbox / 反事实）各安其位，但「相关性≠因果」边界已被 1810.03292 与 2104.07143 钉死；mech 工具链是双中心（TransformerLens 中心四下游 + nnsight 中心），pyvene/TDB 零依赖 TL，电路发现两仓停更；SAE 唯一性叙事已破（2502.04878），transcoder 接棒；评测按对象六层归位，LLM-as-judge 四偏差成产品级去偏议题；BetterBench「阿里等」归属错（实为个人推理服务基准，阿里的一站式是 EvalScope）；四个无 slug 行判定=三个泛称 + Gemma Scope 走 HF 载体；nnterp（2511.14465，Dumas）是 TL/nnsight 之外的接口标准化尝试 |
| 04 | `04-safety-compliance.md` | 377 / 66,310 | 25 | ✅ 06:4x 通过（"归档日期"改"最后推送" 11 处、行号 8 处、无据数字 3 处） | 攻防对偶结构：每个加水印/护栏工具旁都有去水印/越狱对应物，去水印仓 ★28959 压过五个水印仓之和（★3328）；视觉对抗攻击库线收缩，RobustBench+AutoAttack 成事实标准；红队三形态（garak 扫描器 / HarmBench·JailbreakBench 基准 / PyRIT 编排）；护栏 2026 洗牌（Guardrails AI 停托管推理转 pip、LLM Guard/Rebuff archived、PyRIT 迁 microsoft/PyRIT）；EU AI Act 2026-08-02 全面适用→五类义务映射；公平/隐私线停滞在传统 ML 时代（DP-SGD×peft 例外）；ASIMOV/rfml 系同名异物弃用、ShieldGemma 无代码仓 |
| 05 | `05-automation-management.md` | 463 / 83,610 | 24 | ✅ 06:55 通过（锚 162 处全量回源：更正 8 + 补仓前缀 5） | HPO「双退潮、三极尚立」（NNI 归档、Katib 弃用 → Optuna / Ray Tune / Ax·BoTorch）；提示优化三范式（DSPy 声明式编译 / TextGrad·AdalFlow 文本梯度 / APE 借法），promptfoo 是评测器非优化器；跟踪被 LLM 平台化分流（MLflow 转型、Langfuse 2026-01 并入 ClickHouse、可观测独立成族）；数据版本三层三物；合成数据谱系 Self-Instruct→Evol-Instruct→UltraChat→Magpie→PersonaHub，双 Magpie 甄别成立 |
| 06 | `06-deploy-acquire.md` | 466 / 81,732 | 20 | ✅ 07:3x 通过（84 处修正） | 部署三层不可混谈（交换格式 ≠ 编译/图优化 ≠ 厂商运行时）；推理引擎六大技术成基线、战场移到 PD 分离 + 大规模 EP + 新硬件，TGI 归档并自荐 vLLM/SGLang；训练三栈无互换性；KV 压缩学术仓全停更、实现进引擎；LiteLLM 默认 simple-shuffle；onnxruntime 远端不可达（五证）原因未证实而 PyPI 仍发版 1.32.0 |

合计 2,961 行 / 203 条引用（每条 arXiv ID 均现场核实 abs 页）。

### 4.2 逐卡：D 候选 / 仍开待核实 / 已销项

| 卡 | D 阶段候选（卡内提名） | 仍待核实 | 已销项 |
|---|---|---|---|
| 01a | open-unlearning · EasyEdit · torchtune 或 tunix（代际更替对照组） | DUET 基准（2602.19612）与 muse_bench 仓内容；AMNESIA 数据集落地处；PEFT 46 种 tuner 的工业采用率 | MUSE 官方仓入表（F 批）；AMNESIA 按论文行补录（F 批）；GradDiff「AAAI 2024」= A 阶段错记、LLM Foundry 无官方后继（归档日 2026-10-23）、muse_bench 上游已核（11-28 悬案复查，`ERRATA-FORMAL.md` §11.5） |
| 01b | llm-compressor · mergekit · auto-round（次选） | `thinking-machines-lab/tinker-cookbook` 的 distillation 模块（清单外候选，未入线）；upcycling 质量争议的代表性反驳论文；LMOps/dpkd 的论文出处 | `distilabel-ai/distilabel` 404（维持 `argilla-io/distilabel`）；HF `rope_scaling` 实现锚（跨线克隆 `modeling_rope_utils.py`） |
| 02 | git-re-basin · SN-Net · vec2vec | HyperNAS 的单位与 venue；Firefly（2102.08574）与 Filter Grafting（2001.05868）的官方仓；von Oswald（1906.00695）官方代码仓下落 | `讲透mapping-networks` 组 README 三处错描述已回写并加勘误块（2026-11-28 05:3x） |
| 03 | lm-evaluation-harness（须裁 `lm_eval/tasks/`）· transformer-debugger · interpret | Jacovi & Goldberg 论文有无 arXiv 版（卡内已弃引）；BetterBench 作者 bkuyper 的归属（仅 desc 提及）；EAP 原论文有无 arXiv 版 | Anthropic attribution-graphs methods 页、nnterp 2511.14465 首作者（审收时重抓核实）；nnterp / SAEBench / lmms-eval 入表（F 批） |
| 04 | ART · NeMo Guardrails · watermarks-remover | ShieldGemma HF 模型卡字段；RobustBench 2026 年数据集增补节奏；What-If Tool 是否已停线；AIF360「70+ 指标」口径；EUR-Lex 正文 | PyRIT / c2pa-rs / advertorch / presidio 入表（F 批，Presidio 用新家、advertorch 正主 BorealisAI） |
| 05 | dspy · langfuse（提案不建议：TS 巨仓）· optuna | JMLR 的 SMAC3 论文页；promptfoo→OpenAI 与 lakeFS 转 source-available 的公告日期；OptimizationJob 的 alpha 进度；PersonaHub 有无 GitHub 仓 | Magpie 调度台 slug（F2 并回原行）；kubeflow/trainer、neptune-client-scale 入表（F 批） |
| 06 | lmdeploy · litellm（提案不建议）· huggingface_hub | onnxruntime 远端事件归因（11-28 多视角复测仍 404，原因未证实；盯 PyPI/官网，不猜）；Megatron-npu 主托管渠道；onnxruntime-genai 现状（11-28：与本体同族三个 slug 一并不可见，`ERRATA-FORMAL.md` §11.5）；AI 网关新竞品（Bifrost 等）是否增补 | Magpie 调度台 = `yetone/magpie`（F/F2 入表） |

## 5. 原清单可信度总账

### 5.1 形式级勘误（摘自 `ERRATA-FORMAL.md`，终态口径）

| 类别 | 行数 | 读法 |
|---|---|---|
| 更新状态声明 | 203 条声明；声称"2026-11 活跃"的 **70** 行：✅ 63 / ⚠️ 2 / ❌ 5 | ❌ 5 = SparseML（2025-06-02 已归档）、Deepchecks（2025-12-28）、pyvene（2026-03-06）、PyRIT（旧家 `Azure/PyRIT` 2026-03-25 归档——按 F 批新家 `microsoft/PyRIT` 2026-11-27 重判应为 ✅，§9 保留 A 阶段快照未改写）、Magpie 合成数据（`magpie-align/magpie` 2025-03-17）。⚠️ 2 = mergekit（2026-10-31）、awesome-llm-unlearning（2026-10-06）。**"刚更新"类声明约九成可信，但错的那几条恰好是"已归档"** |
| 版本声明 | llama.cpp "v1.1.0 刚更" ✅（最大标签 v1.1.0，"26 日"未独立证实）；Langfuse "v4 刚更" ✅（最大 v4.88.0；严格三段式 `v4.X.Y` 标签 98 个） | 证据 `_raw/a2/lsremote-*.tags.txt` |
| 论文 ID | 4 个（2301.01947 StitchNet / 2505.22697 TransFusion / 2507.00037 Retrofitting / 2510.02348 mini-vec2vec）4/4 真实 | 原始响应 `_raw/arxiv/` |
| 改名 | 19 | 只认 301 链/`full_name`；"仓名同仅 owner 异"不算 |
| 归档 | 15 | A 阶段快照 17 → 15（见 §2 口径）；归档≠不可用 |
| 停更 ≥2 年 | 67（slug 行 61 + 无 slug 行 6） | `stale_2y`；slug 行口径 = 最后推送在 2024 年及以前 |
| 重复条目 | 14 | 已并入 `other_names` |
| 泛称（非独立项目） | 22 | 如 "LRP"、"Transcoder"、"2:4 稀疏"、"KD 通用工具箱" |
| 商业/闭源 | 6 | 无公开仓（W&B 另有开源客户端仓 `wandb/client` 在表内） |
| 未解析 | 14 | 检索后仍无定论：A 6 / M 5 / C 2 / E 1，见 `ERRATA-FORMAL.md` §8 |
| API 未归类许可（`NOASSERTION`） | 23（slug 行） | 仓内有许可文件但 API 归不成单一 SPDX；其中 19 行曾被折叠成 `none`，F3 还原（`ERRATA-FORMAL.md` §11.4）；逐仓实况见 `research/LICENSE-AUDIT.md` |
| 无许可（`none`） | 55（slug 行 18 + 无 slug 行 37） | slug 行 18 = 15 行仓根确无 LICENSE + 3 行无 API 记录（onnxruntime 例外，仓内有 MIT）；无 slug 行是"没有仓"而非"没有许可" |

### 5.2 内容级勘误汇总（七卡 75 条）

每条的论文/行号锚在各卡的勘误节（01a §6、01b §8、02 §8、03 §8、04 §8、05 §9、06 §8），这里只列代表项。

| 卡 | 条数 | 代表性勘误 |
|---|---|---|
| 01a | 8 | TRL 无 `ppo_trainer`（七种 trainer）；TorchTune 已停维护；MUSE 官方仓 `swj0419/muse_bench`（A 阶段漏检）；AMNESIA 实存（2605.30599）无官方仓；REMEDI 是知识表示编辑方法（2304.00740）；SERAC 论文实题 "Memory-Based Model Editing at Scale"（2206.06520）；"SISA/SSD"并列可疑；NPO 有官方仓而 GradDiff/GA 是朴素基线 |
| 01b | 12 | SmoothQuant 是 MIT Han Lab（2211.10438）非"英伟达"；AutoRound 是 Intel；MQBench 是量化基准（2111.03759）非 QAT 工具；DSnoT 与 Intel 无关；distilabel 非蒸馏；KD 通用工具箱清单内无实体；Sheared LLaMA 第二阶段是继续预训练；上下文扩展表混装三类；PI 无 Meta 官方代码；DARE 是 ICML 2024 且 ID 2311.03099；MiniLLM 在 LMOps 合集内；`distilabel-ai/distilabel` 404 |
| 02 | 14 | `讲透mapping-networks` README 三处描述全错（2602.19134 = Sen & Mukherjee）；goombalab/hnet 三处全错（2507.07955 是 Dynamic Chunking，正主 von Oswald 1906.00695，官方仓 404）；HyperNAS 2509.18151 实存无官方仓；"H-embedding Hypernet 清华"疑似捏造；"Chunked Hypernetworks"无独立工作；Grafting 真身是 Filter Grafting / Polyhistor 疑似捏造；Firefly 2102.08574 实存；StitchNet 的 CKA 证实；OT Fusion 是 1910.05653（1910.04160 是引力物理论文）；vec2vec 团队归属未核实；StyleMapGAN 实题 2104.14754；Network Morphism 1603.01670 无官方仓；MorphNet 1711.06798 同名异物；Model Stitching 源头是 2014 年的 1411.5908 |
| 03 | 10 | LRP / Transcoder / 遗忘检测探针是泛称；Gemma Scope 载体在 HF；W&B 归属应在 05；BetterBench「阿里等」归属错（→ 06 的 infer 域）；simple-evals 半退役；eli5 身份确认但是遗产库；MT-Bench 仓名误导（= FastChat）；captum / TransformerLens 改名 301 |
| 04 | 10 | ASIMOV 弃用（同名的是 Time Machine 工具）；rfml 弃用（射频 ML）；ShieldGemma 无独立代码仓；PyRIT 归属变更（Azure → microsoft）；watermark-anything 是图像局部水印且已归档；SynthID-Text 开源的是参考实现（非生产用）；AIF360「70+」数字漂移；C 族大面积缺项（ART / Guardrails AI / Flower / Presidio 等，原清单覆盖约一半）；RobustBench 实为 MIT |
| 05 | 13 | Hyperopt 实为 BSD-3-Clause；lakeFS 是 source-available 非 OSI；Langfuse core 开源 + `ee/` 双轨；TensorBoard 归 track 偏宽；MatrixOne 归 data 存疑（HTAP）；Neptune 归档的只是 2.x client；Magpie 同名异物判定正确；promptfoo desc 过时（已并入 OpenAI）；distilabel 双卡预期；UltraChat 仓名与论文题不一致；WizardLM 行名不副实（Evol-Instruct 是方法名）；"BPE/WordPiece/ULM 实现"+ 5 个商业产品 = 无仓行；1804.10959 是 Subword Regularization 非 SentencePiece demo |
| 06 | 8 | GGUF 转换是 llama.cpp 仓内单文件；Megatron-npu「Gitee 主托管」未证实（404）；license=none 六行实况（F3 前口径，见 §2 许可与 `research/LICENSE-AUDIT.md`）；PyTorch FSDP 两代并存陷阱；DeepSpeed-MII 假活跃；KV 子家族 4 仓停更 + 1 泛称；Ollama Library 是 Web 资产非独立仓；Magpie 调度台（销案：`yetone/magpie`） |
| **合计** | **75** | — |

### 5.3 F / F2 补录落地（12 行 / 11 个 slug，`method=CARD_SUPPLEMENT`）

| slug | 族 | ★ | 许可 | 最后推送 | 知识源 | 来源 |
|---|---|---|---|---|---|---|
| `swj0419/muse_bench` | A/unlearn | 34 | none | 2025-03-13 | repo-docs | 01a：MUSE 官方仓，是共同一作 `jaechan-repo/muse_bench` 的 fork（论文 2407.06460；论文官网指向本 fork，上游 2024-08-09 后无推送——11-28 已核，`ERRATA-FORMAL.md` §11.5） |
| （无 slug）AMNESIA | A/unlearn | — | — | — | — | 01a：医学遗忘基准 2605.30599，无官方仓 |
| `microsoft/PyRIT` | C/red | 5153 | MIT | 2026-11-27 | repo-docs | 04：旧家 `Azure/PyRIT` 已归档 |
| `yetone/magpie` | E/gw | 42541 | MIT | 2026-11-27 | DeepWiki | 06：调度台 Magpie（与合成数据 Magpie 同名异物） |
| `contentauth/c2pa-rs` | C/wm | 456 | NOASSERTION | 2026-11-26 | DeepWiki | 04 |
| `ndif-team/nnterp` | B/mech | 126 | MIT | 2026-11-18 | DeepWiki | 03：2511.14465 官方仓 |
| `adamkarvonen/SAEBench` | B/mech | 186 | none | 2026-11-21 | repo-docs | 03 |
| `EvolvingLMMs-Lab/lmms-eval` | B/eval | 4513 | NOASSERTION | 2026-11-27 | repo-docs | 03 |
| `BorealisAI/advertorch` | C/adv | 1360 | LGPL-3.0 | 2023-09-14 | repo-docs | 04：工人误报 `trusted-ai/advertorch`，正主由仓内 README 自引定位 |
| `data-privacy-stack/presidio` | C/priv | 12090 | MIT | 2026-11-27 | DeepWiki | 04：原 `microsoft/presidio`，301 |
| `kubeflow/trainer` | D/hpo | 2293 | Apache-2.0 | 2026-11-27 | DeepWiki | 05：Katib 迁移去向（软链，本地 HEAD 落后远端） |
| `neptune-ai/neptune-client-scale` | D/track | 16 | none | 2026-01-19 | repo-docs | 05：Neptune 2.x 新客户端 |

四条经验：
1. **工人回报的 slug 要复核**：`trusted-ai/advertorch`（与 ART 的 org 混淆，404）、`microsoft/presidio`（301 新家）都是核了才对。
2. **任务书要与台账既定处置一致**：台账待办写的是"改 slug"，F 批任务书写成了"新增行"，于是 Magpie 两行并存，F2 才并回（catalog 308→307、review 3→2）。
3. **生成器里写死的数字会过期**："252 唯一 slug""315 行"曾硬编码在两个 README 生成器里，已改为现算。
4. **fork 如实入表**（`muse_bench` 挂 `fork` 标记），不擅自替换成上游；上游身份 11-28 已核（`ERRATA-FORMAL.md` §11.5）：官方入口就是本 fork。

## 6. 本地资产怎么用

| 想做什么 | 去哪 | 说明 |
|---|---|---|
| 查一个仓的状态（★/许可/最后推送/归档/改名/本地位置/知识源/图谱） | `catalog.tsv` | 307 行 × 19 列，一行一 slug；`local_status` ∈ symlink/clone/missing；`dw_status` ∈ TRUE_100/EXISTS/EXISTS_OLD/REPO_DOCS/NONE；`flags` 是形式勘误标记 |
| 看原始清单某一行是怎么被裁定的 | `resolved-final.tsv`（323 行，16 列，含 `method`/`confidence`/`note`）→ `REPORT-A1-resolve.md` | 人工裁决的行都有 note；F/F2 的 12 行见 `ERRATA-FORMAL.md` §11 |
| 读某个仓的结构化知识 | `dw_unit` 列指向的目录：`讲透宇宙/05-侦/讲透ModelOps/<org>_<name>/deepwiki/`（先读 `INDEX.md`）或 `repo-docs/` | 既有单元（EXISTS/EXISTS_OLD）在别的组，路径在 `dw_unit` 列，**跨组引用不复制** |
| 读源码取证据 | `model-ops/repos/<org>/<name>` | 74 个软链指向别线既有克隆、188 个本线 depth1 克隆；锚写"仓根相对路径:行号"；**不要在软链仓里 `git pull`**（会动别线的 fingerprints 基线） |
| 找已有图谱的仓 | `catalog.tsv` 的 `graph` 列（20 行 / 20 仓） | 图谱 JSON 体量大，只 grep 关键字定位模块 |
| 分族深读 | `research/01a…06*.md` + 本总纲 | 每张卡固定结构，全部 arXiv ID 一手核实（原始响应在 `_raw/c/<卡>/`，审收复抓在 `_raw/review/<卡>/`） |
| 重跑总表 | `python3 tools/finalize_catalog.py`（幂等）→ `python3 tools/w4_readme.py` | 补录新 slug 后必须重跑（两表按行号对齐，删行/改行须同步） |
| 查全局本地仓总账 | `~/ai/pipeline-bin/git/local-repos-inventory.tsv` | **不含本线克隆**（见 §7）；查本线的仓用 `catalog.tsv` |

## 7. 未决与下一步

**需要你裁决的事（回一句即可）**：

1. **D 阶段档位**（`PROPOSAL-D-understand-queue.md` §5）：**S** 7 仓（OpenRLHF、mergekit、bitsandbytes、guardrails-ai + M 族三小仓 git-re-basin / SN-Net / vec2vec）｜**M** 13 仓（+ LLaMA-Factory、EasyEdit、open-unlearning、interpret、ART、huggingface_hub）｜**L** 20–21 仓（+ torchtune 或 tunix、llm-compressor、transformer-debugger、lmdeploy、optuna、dspy、trl、lm-evaluation-harness）。默认最省档 S。
2. **软链仓的旧 HEAD**：(a) 就旧 HEAD 做图谱并在 meta 里钉 commit（零副作用，默认）｜(b) 在本线 `repos/` 另克隆一份替换软链。已知 HEAD 落后远端的软链仓：opencompass / mlflow / lmdeploy / kubeflow-trainer；候选里较旧的：lm-evaluation-harness（09-14）、huggingface_hub（09-29）、EasyEdit（10-04）。
3. **护栏做哪个**：默认只做 `guardrails-ai/guardrails`（校验器轨，S 档）；`NVIDIA-NeMo/Guardrails`（Colang 可编程轨，只有 repo-docs）要进就 L 档点名。litellm 按提案不进图谱（TS 巨仓，靠既有 DeepWiki）。
4. **全局总账是否加根**：`scan_local_repos.py` 的 roots 不含 `/usr-data/data1/aiplus/model-ops/repos`，本线 188 个克隆因此不在 `local-repos-inventory.tsv` 里。①不加——以 `catalog.tsv` 为账（推荐，零成本）；②给 scanner 追加根并重扫（改变共享总账的语义）。

**可裁决的小事（有默认值，不回也按默认走）**：
- F 批 9 行清单外新增（见 §5.3）默认**保留**在 catalog，带 `CARD_SUPPLEMENT` 标记可随时过滤。
- `thinking-machines-lab/tinker-cookbook`（业界 KD 工具箱最近候选，清单外）默认**不进线**，只在 01b 卡登记。
- `catalog.tsv` 的 license 列保持 GitHub API 口径**不回写**；F3 起 `NOASSERTION` 与 `none` 分列（`ERRATA-FORMAL.md` §11.4）；逐仓实有许可与合规清单见 `research/LICENSE-AUDIT.md`，引用时以仓内 LICENSE 原文为准。
- `ERRATA-FORMAL.md` §9 的 PyRIT ❌ 保留 A 阶段快照口径不改写（说明已写在 §5.1）。

**悬案复查结果（2026-11-28 11:5x，详见 `ERRATA-FORMAL.md` §11.5；两表与 `catalog.tsv` 未动）**：①onnxruntime 远端不可达——多视角复测仍不可见（core API 在配额未耗尽时回 404、`git ls-remote` 直连 Repository not found、gh-proxy 的 API 路径 404、WebFetch 404），同族三个 slug 一并不可见；而 PyPI 2026-11-13 照常发版 1.32.0、官网三处链接仍指向原仓且无公告——**原因仍未证实，不猜**，本机克隆可用；②GradDiff「AAAI 2024 原始论文」= A 阶段注记的说法、原始清单里没有，四篇最相关论文（2203.12817 / 2210.01504 / 2310.10683 / 2402.08787）逐条核实均非 AAAI——**判为错记**，GradDiff 是多论文共用的朴素基线、无单一原始论文；③LLM Foundry 的归档日是 **2026-10-23**（2026-03-25 是最后一次推送），README 无后继声明，`databricks/compose-rl` 是下游依赖方不是后继——**无官方点名的后继**；④`muse_bench` 上游 = 共同一作的仓（2024-08-09 后无推送），官方入口就是已入表的 `swj0419/muse_bench`——不改表。逐卡其余待核实见 §4.2。

## 8. 引用与来源

- 元数据：`catalog.tsv` / `resolved-final.tsv`（GitHub REST，2026-11-27/28；原始响应 `_raw/api/`，F 批在 `_raw/f/api-*.json`）。
- 形式勘误：`ERRATA-FORMAL.md` §1–10（A'）+ §11（F / F2 / F3 / 11.5 悬案复查）。
- 论文：各卡末尾"引用清单"（每个 arXiv ID 现场核实 abs 页；原始响应 `_raw/c/<卡>/`，审收复抓 `_raw/review/<卡>/`）。
- 统计口径：`_raw/overview-stats-20261128-final.txt`（2026-11-28 10:05，F3 前快照）+ `_raw/overview-stats-20261128-postF3.txt`（10:49，许可与 flags 两行以它为准）；A' 期快照 `_raw/overview-stats.txt`、F 批后快照 `_raw/overview-stats-20261128-postF.txt` 仅作对照。
- 验收记录：`REPORT-A1-resolve.md`、`REPORT-A2-catalog.md`、`REPORT-F-supplement.md`、`REPORT-F-acceptance.md`、`REPORT-F2.md`、`REPORT-F3.md`；许可审计 `research/LICENSE-AUDIT.md`。

## 9. D 阶段增量（v1.3 · 2026-12-09 追加；§0–§8 原文未改）

> 本节由主会话（glm-5.4）追加，只汇总已验收的图谱单元文档，不新造事实；v1.2（2026-11-28）之后总纲的**唯一**变化就是本节。**锚约定**：`U:L<n>`＝`~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/UNDERSTAND.md` 第 n 行（组索引，44 行）；仓内细节的锚（仓根相对路径:行号）都在它引用的各行里。可信度口径：本节各条均为**静态读源码核实、未运行**（沿各单元 README 的口径）。

### 9.1 §0 第 6 条与 §7 第 1–3 条已成历史

- **D 阶段已执行**：S 档 7 仓＋M 档 4 仓共 **11 仓全链收官**（图谱＋ONBOARDING 八节＋explain 6–12 篇），合计 9,638 节点／16,938 边，validator 全部 0 issues 0 warnings（U:L8-18；节点与边两列由主会话按该表 11 行现加）。§7 第 1 条的「默认最省档 S」实际走到 S＋M 的 4 仓；第 2 条按默认 (a) 执行（软链仓就地钉 commit，不 `git pull`）；第 3 条按默认只做 `guardrails-ai`。
- **M 档余量**：LlamaFactory 图谱已 finalize（1,560 节点／2,978 边／16 层／16 步）但 ONBOARDING＋explain 未做（U:L19）；EasyEdit 未开工。**L 档 7 仓**（peft／trl／verl／dspy／optuna／shap／lm-eval）未开，须用户明示。
- 因此 §0 第 5 条的「既有 understand 图谱 19」在本线口径下应读作 **19＋12**（11 个全链＋LlamaFactory 仅图谱；19 个既有图谱与这 12 个仓无重叠，`catalog.tsv` 的 `graph` 列是 11-28 口径、未回写）。

### 9.2 图谱实证对七卡的影响（按族；选型速查 §3.3 全部维持，新增的是「能用但有坑」的使用级警告）

**A 族·改造（卡 01a）**
- **OpenRLHF**：卡 01a 的「后端耦合矩阵」在源码层得到佐证——vLLM 侧扩展点全是字符串挂载（点分路径挂 `WorkerWrap`、agent 线 `.py` 路径 `importlib` 加载），静态 import 图上看不到；`openrlhf/trainer/__init__.py` 首行明禁隐式导入 deepspeed。同批钉下四处坑：README 顶部横幅推荐的是另一个框架（NVIDIA Molt）；`serve_rm` 的 `app` 建在 `__main__` 里，`uvicorn openrlhf.cli.serve_rm:app` 起不来；多轮 gem 示例是 `async def __init__`（实例化即 TypeError）；`--eval_dataset` 校验文案写的 flag 名与真实 flag 不符（U:L46）。
- **open-unlearning**：卡 01a L265 列的 18 个方法在配置层有坑——UNDIAL 的配置注释把类指到 `grad_diff.py`（实际在 `undial.py`）且 defaults 不是 `- GradDiff`；`sustainabilty.yaml` 文件名拼错并把 forget_split 覆盖成 forget_4；SatImp 的 `run.sh` 让 alphas／betas 各只含一个元素，README 宣称的网格实际只跑单组合（U:L50）。**复现论文数字前先核配置。**

**M 族·Mapping（卡 02）**
- 知识层升级：vec2vec／git-re-basin／SN-Net 三仓现在都有图谱＋ONBOARDING＋explain（卡 02 全景表「知识源」列的 `TRUE_100`／`REPO_DOCS` 是 11-28 口径）。
- **vec2vec**：8 种 translator style 只有 identity／linear／res_mlp 三种能装配；训练循环没有对比损失（`contrastive_loss_fn`／`uni_loss_fn` 全仓零消费者）；similarity GAN 的判别器输入宽度与 `latent_dim` 不一致（被配置里的 0 系数掩盖）（U:L43）。**当论文参考实现读，不当生产件。**
- **git-re-basin**：四处悬空导入（`from mnist_mlp_run import …`，现名 `mnist_mlp_train.py`）import 即 ImportError；`src/resnet.py` 引用不存在的 `src/common.py`，ImageNet 线整条断；CIFAR-10/100 两个 weight matching 的 `__main__` 入口整段被注释；`parallel_cifar10_run.py` 的 clever 分支没做置换（U:L44）。核心算法可读、脚本层需修——与 §0 第 3 条「论文→库收编律」同向。
- **SN-Net**：四条线四套实现并存、文件名大量重名（`main.py`×5／`README.md`×5），读任何锚先归线；DeiT 线是模块级副作用设计（`import params` 即 `parse_args()` 并建输出目录）；`main.py` 调不存在的 `reset_latency_level`；`in_chanes` 拼写；随仓 timm fork 里 `if C1 != C1` 恒 False（U:L45）。卡 02 L187「stitchable 红利依赖同源训练配方」的判断不受影响。

**A 族·压缩与合并（卡 01b）**
- **mergekit**：README 方法表漏两个已注册方法（`ram`／`ramplus_tl`，以 `merge_methods/registry.py` 为准）；tokensurgeon 三处潜在 bug；CLI 入口名三坑（`mergekit-multimerge`／`bakllama`／`fill_missing_params.py`）；evolve 的非 wandb 路径遇 `{"score": None}` 会炸（U:L47）。卡 01b L51「方法最全的一站式合并器」维持。
- **bitsandbytes**：8-bit blockwise 优化器里注释写 `# LION` 的分支，条件用的是 Adagrad 的优化器 id（疑似解耦衰减打错目标）；`AdEMAMix32bit` 直接继承 `Optimizer2State`，`t_alpha`／`t_beta3` 失效；两棵解码树在 CPU 侧零调用（U:L48）。**覆盖口径**：7 个后端文件里 66 个同名 kernel `def _` 实现只有 7 个入图（U:L13）——查优化器 kernel 实现要回源码，别只看图谱。卡 01b L63「运行时内核层」维持；量化权重路径不受上述影响，用 8-bit 优化器的 Lion／AdEMAMix 前先自查。

**B 族·理解（卡 03）**
- **interpret**：Permutation Importance 是死功能（`blackbox/_permutationimportance.py` 210 行逐行注释）；5 个 Objective 头从未登记即死代码；C API 没有 Fast 开关；差分隐私下砍掉 inner bags 并改用非确定性熵源，「同 seed 同模型」不成立（U:L51）。卡 03 L108 的 EBM（glassbox）定位维持——**不要承诺 PI 与 fast 模式**。

**C 族·安全合规（卡 04）**
- **guardrails-ai**：RAIL 的纯 `allOf` 分支把子 schema 属性并进 `factored_schema` 后，递归传的仍是原 schema，合并结果被丢下（疑似 bug）；`guardrails create` 生成的新项目配置仍用已标 deprecated 的 `from guardrails.hub import …`；Hub token 双份维护；TODO 写「≥0.6.x 移除 Runner」而 0.11.0 仍在（U:L49）。卡 04 L74「结构化输出＋校验护栏」维持。
- **ART**：SmoothAdv 的 warmup 赋值落在 PGD 门面属性上、内层攻击不读（warmup 未生效）；`KerasNeuralCleanse.loss_gradient`／`class_gradient` 自调用无限递归；`PyTorchRegressor.fit_generator` 对回归标签做 `torch.argmax`（U:L53）。卡 04 L57「攻击＋防御＋毒化＋抽头全栈」维持；Keras 侧的 Neural Cleanse 与 SmoothAdv 要预期不工作。

**D 族·自动化管理（卡 05）**：本轮 11 个图谱单元里没有 D 族仓（Optuna／DSPy／mlflow 等在 L 档），**卡 05 无图谱增量**。

**E/F 族·部署与获取（卡 06）**
- **huggingface_hub**：`validate_hf_hub_args` 只装饰 `HfApi` 105/176 个公开方法；`EntryNotFoundError` 是公共基类，远端 404 实走 `RemoteEntryNotFoundError`；上传链只用 `SliceFileObj` 不加文件锁，`WeakFileLock` 是缓存／本地文件夹／沙箱缓存／令牌文件的共用锁；`HfFileSystem` 不经 `hf_hub_download`、读内容直接 `http_get`；`StringIO` 在 `CommitOperationAdd` 被拒；发版说明链依赖仓外 `opencode` 二进制（U:L52）。卡 06 L101／L355 的定位维持；做 SDK 封装时按上面几条设计异常捕获、并发上传与重试。

### 9.3 方法层：图谱阶段钉下的量具教训（复用流水线前必读）

- **结构闸全绿≠摘要是真的**：ART 最早一片 40 个节点主会话逐行回源 19 条错（工人没看源码就写，逐条见 `NOTES-D-art-b1p2-audit.md`）；对策＝摘要机械闸 `tools/summary_gate.py`（v1.1.1，任务书附录 `TASKBOOK-D-GATE-ADDENDUM.md`）＋独立复核任务书 `TASKBOOK-D-REVERIFY.md`（带「把引用的每一行打印出来逐条过目」「数字必须命令数出来」两条必做步骤）。
- **残余错误率**：工人复核＋闸 PASS 之后，主会话抽看仍有约 1/3 节点带小错，集中在纯行锚与数字两类闸的盲区；带「逐行过目」步骤复核后的批次，主会话抽看事实错 0（仅 1 处措辞不准）。**引用图谱节点摘要前回源码对读。**
- **calls 边**：量具的 UNVERIFIED ≠ 存疑——「子类名调父类方法／实例方法／实例化后调用」三类真边它天生认不出；结构闸与摘要闸都不查边，入图前要单跑 calls 自检。
- **覆盖闸盲区**：同一全路径下有多个同名定义时只要有一个节点就算「已建」（bitsandbytes 59 个、interpret 49 个未建，见 9.2 与 U:L16）。
- 逐条出处：上述四份＋`NOTES-D-art-merge-20261202.md`、`NOTES-D-hf-merge-20261130.md`、台账 `PROGRESS.md`（知识库内各有 digest：`doc-taskbook-gate-addendum`／`doc-notes-art-merge`／`doc-notes-hf-merge`）。

### 9.4 四种读法（知识层入口）

| 想知道 | 去哪 |
|---|---|
| 某仓 internals（架构／子系统／坑） | `讲透ModelOps/<单元>/onboarding/ONBOARDING.md`（八节）→ `explain/*.md` → 图谱 JSON（在各仓 `.understand-anything/`，U:L29-38） |
| 某仓最重的源码级坑 | U:L42-51（逐仓一行，带仓内锚）→ 该单元 `README.md` |
| 让 agent 查 | `model-ops/_kb/`：`INDEX.tsv` → `digest/<id>.md` → 源件行区间；路由 skill `model-research-kb` |
| 人读 | `model-ops/模型操作手册.md` |

### 9.5 LlamaFactory 全链收官后的增量（2026-12-10 追加）

- **收官状态更新**：§9.1 的「LlamaFactory 仅图谱」已成历史——2026-12-10 ONBOARDING＋explain 12 篇验收完成，D 阶段全链 **12 仓**（合计 11,198 节点／19,916 边，validator 全 0；U:L19）。M 档只剩 EasyEdit（55 批，批分析进行中）；**L 档 7 仓**（peft／trl／dspy／optuna／shap／lm-evaluation-harness／verl）用户已于 12-09 晚明示「继续做完所有」，7 仓均已 prepare（合计 135 批），批分析未开。§0 第 5 条的图谱口径因此读作 **19＋12（12 个全部全链）**；`UNDERSTAND.md` 现 47 行（LlamaFactory 的「图谱文件位置」并进 L32、坑条在 L46；lm-evaluation-harness 的表格行在 L20、位置并进 L32、坑条在 L47——本节与各卡里的 `U:L` 行号已随表格增行整体顺延）。
- **A 族·改造（卡 01a）**：LlamaFactory 源码层佐证「应用框架」定位（workflow 薄装配、trainer 继承 transformers／trl 基类）；使用级警告——decision 阶段 WebUI 选不到、CLI `eval` 已停用、`hparams/parser.py` import 即版本检查、v1 实验代占位多且高级后端是窄白名单（卡 01a §10 末条、U:L54）。
- **方法层（本轮文档验收新钉）——短锚归属错**：精讲文档里「全路径不带行号＋其后的短锚 `:N`」是合法写法，但短锚左邻的路径必须就是它所指的文件；`anchor_verify.py` 只查全锚界内，查不到这类错。LlamaFactory 12 篇里有 6 处左邻路径不是所指文件（如「换 `PackedSupervisedDatasetProcessor`（`:146`）」左邻是 `template.py`，实指 `processor/supervised.py:146`），靠把短锚按同行左邻路径归位、再把所引源码行整行打出来对读才抓出来。配套纪律：工人的回修与主会话验收并发写盘时，先 `cp -a` 拍快照，收工后按快照 diff 只审差异（本轮 165 处缩写锚展开即如此复核）。

### 9.6 lm-evaluation-harness 全链收官（2026-12-10 追加）

- **D 阶段 13 仓全链**（合计 12,091 节点／21,178 边）：lm-evaluation-harness 九批批分析 → merge → 13 层／14 步导览 → finalize（893 节点／1262 边，validator 0/0）→ ONBOARDING 八节＋explain 12 篇（981 锚全界内）。§0 第 5 条的图谱口径因此读作 **19＋13**（13 个全部全链；EasyEdit 与 L 档其余 6 仓在做）。克隆按默认 (a) 就地钉在 2026-09-14 的 `d6de8164`、不 pull。
- **它是 L 档里第一个全链的仓，也把量具问题暴露得最全**：①文件级节点的「N 行」系统性多 1（批工人按换行切分数行）——回溯普查 13 个终图，LlamaFactory 30 处、ART 9 处、OpenRLHF／interpret／huggingface_hub 各 1 处、本仓 21 处，已全部按 `nl -ba` 末行口径改正并重新校验；②带装饰器的类节点行段起点要统一成 def／class 行；③文档锚机器闸全绿仍可有成片「锚指到别的行」，必须把每个锚所指源码行整行打出来对读。
- **选型结论**：做 LLM 评测仍以它为事实标准，但要知道四处现状——模型惰性注册表有两条类名失配（`hf-audiolm-qwen`、`ipex` 实例化即报错）、去污染过滤器和两个采样器是存根、去污染存档函数存错了对象、`tasks/<task>/` 任务子目录与 `tests/` 不在图谱里（查具体任务定义要回仓）。

### 9.7 EasyEdit 全链收官（2026-12-11 追加）

- **D 阶段 14 仓全链**（合计 14,744 节点／25,860 边）：EasyEdit 55 批 107 片批分析（2026-12-10 00:50 首片落盘 → 12-11 00:3x 全部验收）→ merge（2,653 节点／4,682 边）→ 16 层／16 步导览 → finalize（validator 0/0）→ ONBOARDING 八节＋explain 12 篇（1,201 锚全界内）。§0 第 5 条的图谱口径因此读作 **19＋14**（14 个全部全链）；M 档清空，**L 档只剩 6 仓**（dspy→shap→optuna→trl→peft→verl，批分析在做）。克隆按默认 (a) 就地钉在 2026-10-04 的 `4c10987`、不 pull。`UNDERSTAND.md` 现 49 行（EasyEdit 的表格行在 L21、「图谱文件位置」并进 L33、坑条在 L49——本节之前各节与各卡里的 `U:L` 行号已随表格增行整体顺延）。
- **它是 D 阶段目前最大的图谱**（2,653 节点，次席 ART 2,500），也是第一次把「两代代码同仓」拆开读：`easyeditor/`（知识编辑 1.0，34 个算法目录）与 `steer/`（行为引导 2.0）零 import 依赖、各带一份 requirements。两代都靠「注册表＋超参类」驱动，坑却各在一头——1.0 侧 `ALG_TRAIN_DICT`（`easyeditor/util/alg_train_dict.py:14`）没有 KE 而 `hparams/TRAINING/KE/` 有 3 份配置、`edit.py:22` 引用的 `KEHyperParams` 类不存在；2.0 侧 `hparams/Steer/prism_hparams/` 两份 yaml 写 `alg_name: prism` 而注册表零处注册，应用侧对未注册方法 `return NotImplementedError(...)`——返回异常对象不抛（`steer/vector_appliers/vector_applier.py:44`）。
- **选型结论**（A 族·改造卡 01a 的编辑一支）：做知识编辑仍以它为方法枢纽，但拿来即跑的门槛在工程形态——无 `setup.py`／`pyproject.toml`、无 CLI、Docker 构建断在 `environment.yml`（仓内不存在）；examples 与 README 里八处坏命令、五份坏 yaml（EMMET／FT／MEMIT-FE／Steer 两份）；两套 requirements 不兼容，2.0 须另建环境。
- **方法层（本轮验收新钉）**：①**configures 边要用两把尺子判**——仓内 `X.from_hparams(路径)` 调用点＋yaml 键集对类字段的覆盖率。任务书给的「算法目录→超参类」映射表是简化：多模态模型的 yaml 实际由 `*Multimodal*` 超参类加载（22 条边改指），Steer 的生成／应用 yaml 只各配一类（16 条双挂边删除）。②**工人的同一个行为误读会跨工人复现**——多名工人独立把 `assert (…) or print(...)` 写成「断言失败只打印不抛」，实测是打印后仍抛 AssertionError；「行为语义」类断言要跑一下再采信。③**文档短锚必须先展开再对读**——本仓 `README.md` ×17、`utils.py` ×13，只带文件名的短锚无法回源，538 处短锚令工人全部展开成全路径。④**机器闸全绿之后仍要整行对读**——13 篇的闸全 PASS，整行对读仍抓出行号成片错位（explain-06 七个文件偏 2–8 行）与事实错（`DTYPES_DICT` 的键数、方法目录数、`ALG_TRAIN_DICT` 与训练目录的对应关系等），共施加约 105 条订正。

### 9.8 dspy 全链收官（2026-12-12 追加）

- **D 阶段 15 仓全链**（合计 15,798 节点／27,740 边）：dspy 11 批 26 片批分析（2026-12-11 01:3x 首批 → 18:37 全部落盘）→ 逐节点回源审查 → merge（1,054 节点／1,880 边）→ 14 层／16 步导览 → finalize（validator 0/0）→ ONBOARDING 八节＋explain 12 篇（1,146 锚全界内、路径逐字存在）。§0 第 5 条的图谱口径因此读作 **19＋15**（15 个全部全链）；L 档只剩 5 仓（shap→optuna→trl→peft→verl；shap 批分析在做）。克隆按默认 (a) 就地钉在 `ccf375e`（提交日期 2026-05-28）、不 pull。`UNDERSTAND.md` 现 51 行（dspy 的表格行在 L22、「图谱文件位置」并进 L34、坑条在 L51——本节之前各节与各卡里的 `U:L` 行号已随表格增行整体顺延）。
- **它把「提示优化三范式」里的编译范式落成了代码**（族卡 05 §3 的线二）：签名声明输入输出（`dspy/signatures/signature.py`）→ 模块组合成程序（`Predict` 及 ReAct／PoT／Refine 等包装，`dspy/predict/`）→ 优化器改程序（`dspy/teleprompt/` 24 文件：demo 基／指令基／权重基／元四象限，共同基类 `Teleprompter` 的 `compile` 协议）。源码层最重的一条：**Avatar 线在本提交是断的**（`dspy/predict/avatar/avatar.py:52` 与 `dspy/teleprompt/avatar_optimizer.py:90` 调的 `dspy.TypedPredictor` 在包内零定义零导入）；`GRPO` 不在包门面的 `__all__` 里、须模块路径导入。
- **选型结论**（提示优化一支）：要用「编译」范式，本提交可用的是 BootstrapFewShot／MIPROv2／COPRO／GEPA／SIMBA／BetterTogether 与 BootstrapFinetune；`fail_count` 类参数的实际容忍次数小于字面 N；BetterTogether 不给 valset 时返回的是最后一个策略的产物而非最高分；metric 要同时实现「直评返 float、优化器标注返 bool」两种返回。
- **方法层（本轮验收新钉）**：①**批产物的摘要闸全绿不代表摘要对**——工人收到错例反馈前的批，逐节点回源错率 50–65%；反馈后约 3%。审查因此分两档（反馈前的批全读、反馈后的批抽样，错率到 10% 升级全读）。②**量具不找漏建的边**——inherits 边漏了 14 条，`calls_check`／`imports_truth` 都看不到，用只读审计脚本（AST 取基类→解析到仓内类→对比盘上边）才查出；同批盲区还有 tags 不合规只给 WARN、文件级节点类型写错无人查、`sig_check` 的参数表对账对新摘要格式空转。③**精讲锚的两个工具都按文件名唯一匹配兜底**——目录前缀写错的锚会被判「好」；验收固定加一道「每个锚的路径逐字存在」。④**「X 的调用方是 A、B、C」是精讲工人最稳定的错型**——每篇都有，须逐条 `grep -rln` 复核（tests 也在仓里）。

### 9.9 shap 全链收官（2026-12-12 追加）

- **D 阶段 16 仓全链**（合计 16,526 节点／29,003 边）：shap 14 批 32 片批分析（SHAP-A＋SHAP-B）→ 批 3 升级全读订正 34 节点（全仓批阶段共订正 47 节点）→ merge（728 节点／1,263 边：drop 6 条指向 `<10 行` 辅助函数的悬空 calls 边，AST 验真保留 3 条 importMap 回补边）→ 14 层／16 步导览 → finalize（双 validator 0/0，fingerprints 154 文件 `@146a3317`）→ ONBOARDING 八节＋explain 12 篇（112,322 不计空格字符，1,326 锚全界内、路径逐字存在 0 缺，主会话全量整行对读施加 28 处精修）。§0 第 5 条的图谱口径因此读作 **19＋16**（16 个全部全链）；L 档只剩 4 仓（optuna 已完成全 13 批分析与 merge，trl／peft／verl 待开）。`UNDERSTAND.md` 现 53 行（shap 表格行在 U:L23、「图谱文件位置」并进 U:L39、坑条在 U:L58——本节之前各节与各卡里的 `U:L` 行号已随表格增行整体顺延）。
- **它把「加性特征归因事实标准」重做成了现代多语言构建栈**（族卡 03 §2 的 attrib 枢纽）：`scikit-build-core`＋`nanobind>=2.0` 编译双 CPU 扩展 `_cext`（TreeSHAP，含 `quadrature_tree_shap.h` 与 `interventional_tree_shap.h` 两实验重写）与 `_cutils`（取代旧 numba 内核并刻意复刻 `[-1]` 回绕与先乘后除舍入逐位一致）；`backends/shap-cuda/` 作为 uv 工作区独立包经 `shap.tree_backends` 入口点注册 `GPUTreeExplainer`（四个算法头符号链接共用 `shap/cext/`）；前端 `javascript/`（React 19＋D3 v7）经 `Makefile` 跑完 jest 后回拷 `bundle.js`。
- **选型与使用警告（源码实证，均静态核实未运行，见 U:L58 与族卡 03 §11）**：①**CUDA 后端 `transform` 全链路死码**——`_gpu_tree.py:95,119` 传变换码、`_cext_gpu.cu:406` 取函数指针传入三个 GPU 入口（`:257`/`:304`/`:354`）但函数体内从未调用，非 `raw` 模式（如 `probability`/`log_loss`）静默返回 raw margin 值；②**TreeSHAP 两处静默失效**——`_tree.py:877` 断言被注释，CPU 与 GPU 对 `independent + interactions` 均只向 stderr 打警告即 return 返回全零矩阵；`tree_shap.h:276-282` 的 `tree_saabas` 不查 `threshold_types`，把 LightGBM 类别位掩码阈值当数值比较；③**`other/` 对照组与 `benchmark/` 科研遗留体整体失修**——`methods.py` 七处引用 6 个不存在的 `other.*Explainer` 旧名、`LimeTabular` 1D 分类无限递归、`TreeMaple` `fe_type="gbdt"` 致 `feature_scores` 静默全零、`framework.py:7` 断链、`_explanation_error.py:191` 只返末行、`KerasWrap.fit` 未缩放 `X`、`remove_retrain`/`keep_retrain` 缺 `axis=0`、`old_seed = np.random.seed()` 恒 None 跨 5 文件。
- **方法层（本轮验收新钉）**：①**多语言仓暴露 `docs_anchor_check.py` 扩展名盲区**——该工具 `PATH_RE` 不认 `.h`/`.cc`/`.cpp`/`.cu`/`.js`/`.jsx`/`.snap`，会把 C++/CUDA/JS 行号锚携带误配到前一个 `.py` 文件报假 OOB（本仓 ONBOARDING 与 explain-08/09/10/11 均复现）；多语言仓须以 `anchor_verify.py`＋「路径逐字存在且界内」机械闸＋主会话逐锚整行对读为硬准绳。②**逐批审查纠偏机制再验有效**——SHAP-B 批 3 首轮抽样即命中 9 处凭印象编造摘要，升级全量回源订正 34 节点并发紧急纠偏令后，后续批 7（仅 4 处精修）与批 5／10／11／13 全部零错一次通过。

### 9.10 optuna 全链收官（2026-12-12 追加）

- **D 阶段 17 仓全链**（合计 17,802 节点／31,362 边）：optuna 13 批 30 片批分析（OPTUNA-A 批 1/2/6/7/8/10/13＋OPTUNA-B 批 4/3/5/9/11/12，2026-12-12 03:2x 首批 → 07:42 全部落盘）→ 主会话逐批抽验（全仓 `verify_batches` 13 批 FAIL 0 WARN 0、`_GATE_ALLOW.json` 零豁免、累计仅订正 26 处微小偏差）→ merge（1,276 节点／2,359 边：0 条悬空边；merge 回补的 36 条 importMap 推断边经 AST 逐条核实 **36/36 全假**——7 条 stdlib `import logging`/`threading` 被同名误映到仓内文件、29 条 `from pkg import 子模块` 被归一到包 `__init__`，全删）→ 16 层／16 步导览 → finalize（双 validator 0/0，fingerprints 235 文件 `@0f1cc4c5`）→ ONBOARDING 八节＋explain 12 篇（82,093 不计空格字符，858 锚全界内、`docs_anchor_check` 13/13 PASS、路径逐字存在 0 缺，主会话全量整行对读施加 28 处精修）。§0 第 5 条的图谱口径因此读作 **19＋17**（17 个全部全链）；**L 档只剩 3 仓**（trl→peft→verl，批分析未开）。克隆按默认 (a) 就地钉在 `0f1cc4c5`（提交日期 2026-10-20，v5.1.0.dev）、不 pull。`UNDERSTAND.md` 现 55 行（optuna 的表格行在 U:L24、「图谱文件位置」并进 U:L39、坑条在 U:L59——本节之前各节与各卡里的 `U:L` 行号已随表格增行整体顺延）。
- **它是 HPO 三极里唯一纯 Python 核心仓**（族卡 05 §2 的 hpo 枢纽；§12 候选 3 至此完成）：本提交（v5.1.0.dev）把「默认即优」做到极致——运行依赖仅 7 项（`pyproject.toml:33-41`，仅 `PyYAML` 带「只供 CLI」注释），TPE 用内嵌的 FreeBSD `s_erf.c` 与 SciPy 截断正态实现零 SciPy 运行时依赖，GP 采样器是自研纯 PyTorch+SciPy 栈（含 `torch.set_num_threads(1)` 治 OpenBLAS/OpenMP 争核、可选 `greenlet` 批量 L-BFGS-B），原仓内 19 个外部集成模块全部退化为 `optuna_integration` 重定向壳。
- **选型与使用警告（源码实证，均静态核实未运行，见 U:L59 与族卡 05 §13）**：①**v5 的默认值反转**——`TPESampler` 现默认 `constant_liar=True`、单目标默认 `multivariate=True`（`optuna/samplers/_tpe/sampler.py:345,414-429`），旧教程「默认 independent TPE 且 constant_liar=False」作废；7 个 TPE 超参走弃用线统一 v6.0.0 移除；②**重要性评估默认已换代 PED-ANOVA**（`optuna/importance/__init__.py:127-128`，自定义 `target` 强制按最小化处理）——fANOVA/MDI 仍在但拒绝动态搜索空间（`optuna/importance/_base.py:99-106`）；③**Alembic 降级三残缺**——`v3.0.0.c.py:191` 误引不存在的 `FloatTypeEnum` 必 AttributeError、`v3.2.0.a_.py:24-28` MySQL 不可 DROP INDEX、`v2.4.0.a.py:185-187` downgrade 空 pass；④**`optuna.terminator` 整模块已弃用**（v4.9.0→v6.0.0）、`journal/_redis.py:63-69` 读缺号是无限退避不超时抛错、`_grpc/server.py:75-78` 不支持 JournalStorage。
- **方法层（本轮验收新钉）**：①**merge 回补边必须逐条验真**——dspy 轮 5 条回补全假、shap 轮 3 条全真、本轮 36 条全假；importMap 推断边的假率无规律，AST 取 import 语句对账是唯一可靠判据（stdlib 同名误映与 `from pkg import 子模块` 归一是两大假型）。②**文档工人的同句短锚靠「机械闸＋反馈」两道清零**——ONBOARDING 初稿仍有 3 处 `:NNN` 短锚，反馈后 12 篇 explain 全部自觉写全路径，终盘零短锚。③**工人自查能抓幻觉**——explain-11 初稿的「CLI importance 子命令」与 explain-12 的「`optuna/testing/distributions.py`」均由工人 `grep` 零命中自删，explain-10 的「terminator 整模块弃用」框架性遗漏由工人对照 NOTES 自补。

### 9.11 trl 全链收官（2026-12-13 追加）

- **D 阶段 18 仓全链**（合计 19,089 节点／33,730 边）：trl 26 批 42 片批分析（五位工人 TRL-A…TRL-E，2026-12-12～13 凌晨全部落盘）→ 主会话逐批回源（全仓 `verify_batches` 26 批 FAIL 0 WARN 0、留有清单的订正 52 处，另给 DeepWiki 页节点追加 5 条「页与源码不符」批注）→ merge（1,287 节点／2,368 边：importMap 回补边 0 条、悬空边 0；**新查出并补齐一类系统性漏边**——md 节点早于目标文件节点建出的 `documents` 边 20 条，其中 15 条是无扩展名文件〔`Makefile`／`VERSION`／Dockerfile〕的提及，此前的枚举只匹配带扩展名路径；已工具化为 `tools/documents_backfill_audit.py`）→ 18 层／16 步导览 → finalize（双 validator 0/0，fingerprints 366 文件 `@0c59cc22`）→ ONBOARDING 八节＋explain 12 篇（102,329 不计空格字符，824 锚全界内、`docs_anchor_check` 13/13 PASS、路径逐字存在 0 缺，主会话逐锚整行对读施加 96 处精修）。§0 第 5 条的图谱口径因此读作 **19＋18**（18 个全部全链）；L 档只剩 2 仓（peft 批分析在途、verl 待开）。`UNDERSTAND.md` 现 57 行（trl 表格行在 U:L25、「图谱文件位置」并进 U:L39、坑条在 U:L60——本节之前各节引用的 `U:L<n>` 已随本次插行整体 +1）。
- **它是「后训练库」这一层的枢纽仓**（族卡 01a §2／§3 的训练框架支点；七条稳定训练线＋21 个实验子包）：本提交（`1.15.0.dev0`）把 SFT／DPO／GRPO／KTO／RLOO／奖励模型／蒸馏做成 `XTrainer`＋`XConfig` 成对组件并与 `trl` 命令行七个训练子命令一一对应，核心依赖仅五项且不含 torch（`pyproject.toml:31-36`）；63 个聊天模板 jinja 在 import 时全量读成模块级常量换 O(1) 匹配；`trl/experimental/` 是新方法的孵化区，kto／distillation 已晋升稳定 API、原路径留弃用壳到 v2.0.0。
- **选型与使用警告（源码实证，均静态核实未运行，见 U:L60 与族卡 01a §10）**：①**蒸馏别再选 GKD 的默认配置**——`lmbda=1.0`＋`temperature=1.0` 已被稳定 `DistillationTrainer` 完全覆盖（`trl/experimental/gkd/gkd_trainer.py:201-213`），两边 `beta` 默认值还不同；`iw_opd` 是冻结快照不再维护；②**教师放 server 的两条路径各有静默风险**——`server_distillation` 的 `reverse_kl_top_1_mode='argmax'` help 与校验矛盾（`trl/experimental/server_distillation/server_distillation_config.py:103-107`），异步蒸馏缺 dtype 对账（`trl/experimental/async_distillation/weight_transfer.py:82`）；③**vLLM 版本窗外只告警**（`trl/import_utils.py:97-111`，0.20.0–0.30.0），别把「没报错」当「受支持」；④**DeepWiki 快照比源码新**（2026-11-17 对 2026-09-29）——九处不符里三处是幽灵路径（`examples/sft_beam/`、`examples/xtoken/`、`examples/sft_mistral_large_4/`），抄 wiki 里的路径前先 ls。
- **方法层（本轮验收新钉）**：①**主会话笔记三次成为错源**（模板常量行段取了中段子集、`sync_weights` 顺序词抄反、`wiki_full.md` 代码块注释被记成「一级标题」）——笔记里的「✅已核」只对「当时核了什么」负责，核行存在≠核定性；定性句（标题／顺序／包含关系）要单独留证，且以 `#` 开头的行先过代码围栏状态机再定性。②**同一条错会沿「笔记→任务书→层摘要→导览→ONBOARDING→explain」传多层**，批产物本身常是对的——发现一处要沿链回溯到底并重新 finalize。③**「批内口径当全量」在文档工人身上再犯**（「30 个脚本全部指向 `_common.py`」实为终图 61 个＋4 条例外）——任务书引用批回执数字时先问是全量还是批内。④**文档锚工具的 `.jinja` 盲区**：`docs_anchor_check.py` 不识别 `.jinja` 路径，其后的裸行号会误挂到前一个路径判假 OOB——改散文式行号（「`x.jinja` 第 N 行」）或以 `anchor_verify.py`＋机械闸为准。⑤**节点摘要订正要三处同改**（批产物＋`assembled-graph.json`＋终图，raw 文本替换保原格式）再重新 finalize 跑校验器。

### 9.12 peft 全链收官（2026-12-13 追加）

- **D 阶段 19 仓全链**（合计 21,063 节点／37,576 边）：peft 32 批 61 片批分析（四位工人 PEFT-A…PEFT-D，2026-12-13 全部落盘）→ 主会话 32 批全覆盖回源（`verify_batches` 32 批 FAIL 0 WARN 0、留有清单的订正 32 份／施加脚本 28 份）→ 统一回补（1 合规 tag＋2 `inherits`＋2 跨批 `calls`＋17 `imports_truth`〔1 imports＋16 depends_on〕＋261 `documents`〔排除唯一假阳 `CONTRIBUTING.md→README.md`〕）→ merge（1,974 节点／3,846 边：importMap 回补边 255 条经 AST 逐条验真 255/255 全真、悬空边 0）→ 16 层／16 步导览（主会话纠正 9 层跨层 `importEdges` 方向读反＋1 步导览）→ finalize（双 validator 0/0，fingerprints 315 文件 `@eb74a79a`）→ ONBOARDING 八节＋explain 12 篇（105,010 不计空格字符，1,067 锚全界内、`docs_anchor_check` 13/13 PASS、路径逐字存在 0 缺，主会话逐锚整行对读施加 62 处精修）。§0 第 5 条的图谱口径因此读作 **19＋19**（19 个全部全链）；**L 档只剩 1 仓**（verl 批分析在途）。`UNDERSTAND.md` 现 59 行（peft 表格行在 U:L26、「图谱文件位置」并进 U:L39、坑条在 U:L61——本节之前各节引用的 `U:L>=26` 已随本次插行整体 +1）。
- **它是参数高效微调的统一基座仓**（族卡 01a §2 的 PEFT 枢纽）：本提交（`0.21.1.dev0`，2026-09-29）在 `src/peft/tuners/__init__.py` 聚合 46 条子包导入（45 个算法子包＋`.mixed`），按继承体系三分——38 个层包装 Model 继承 `BaseTuner`（另加 `MixedModel`）、6 个提示学习编码器继承 `BasePromptEncoder`、1 个 `AdaptionPromptModel` 直接继承 `nn.Module`；量化后端分化为两代体系（LoRA 走 `dispatch_*` 9 件量化桥，oft/boft/miss/shira/vera 五个新架构方法走统一 `QuantizationBackend` 协议）；质量链 ruff `0.16.4` 在 `setup.py:25`、`pyproject.toml:10` 与 `.pre-commit-config.yaml` 三处钉死。
- **选型与使用警告（源码实证，均静态核实未运行，见 U:L61 与族卡 01a §10）**：①**框架与提示学习层真 bug**——`PeftModel._cpt_forward` 硬编码 `self.peft_config["default"]`（`src/peft/peft_model.py:2241`），非 default 适配器名取错配置或 KeyError；`generate` 的 prompt 系分支在 `try:` 内直接 return（`src/peft/peft_model.py:2613`）跳过 `else:`（`:2619`）不恢复 `prepare_inputs_for_generation` 备份；`adaption_prompt/utils.py:105` 双 None 时从 `q_len` 起 `arange` 而非从 0 起；②**配置与文档自相矛盾**——`waveft` 小波族三表失配（配置放行 74 族 `waveft/constants.py:21` vs 实现仅 24 族 `waveft/wavelet.py:135`，50 族运行时炸，`haar` 反向被配置拒）；`oft` `use_cayley_neumann` docstring 写 `False` 实为 `default=True`（`oft/config.py:48,:164`）；`psoft` Cayley-Neumann `t=3` off-by-one 实际产出 4 项（`psoft/layer.py:150`）；③**合并／量化／许可陷阱**——`ia3` `_unload_and_optionally_merge` 不查 `merge` 布尔（`ia3/model.py:211,:225`）致量化模型 `unload()` 也抛异常；`boft` `Conv2d.merge` `safe_merge` 漏 `isfinite`（`boft/layer.py:826`）；`shadow` `unload_shadow(copy=False)` 共享嵌入不入 state_dict（`shadow/layers.py:387`）；**`waveft/waverec2d.py:4` 为 EUPL v1.2 许可**与仓主体 Apache 2.0 异质；④**DeepWiki 快照六处不符**（Python 3.9+／`infer_device` 漏 `mlu`／MiSS·HRA·HiRA 三全称错／`wiki_full.md` 21 处围栏内 `# `）。
- **方法层（本轮验收新钉）**：①**LT 跨层 `importEdges` 方向必须回源复核**——LT 工人把 9 个层摘要里的「层 A 导入层 B」与「层 B 导入层 A」全读反（把 `tuners/__init__.py` 聚合导入子包误读成子包依赖基座）。②**精讲工人易脑补缩略词全称与默认开关**——CPT 实为 Context-aware Prompt Tuning（`cpt/config.py:25`）却被脑补成「Continued PreTraining」、`supertuning` 默认 `init_weights=True` 为恒等更新却被归入「默认非恒等家族」，逐锚整行对读配合关键声明回源才抓出。③**merge 回补边四连证伪律**：dspy 5/5 假、shap 3/3 真、optuna 36/36 假、peft 255/255 全真——无经验比例可猜，始终 AST 逐条验真。④**`TASKBOOK-D-GATE-ADDENDUM.md` 同步纠偏**：`linecount_check.py` 是位置参数无 `--repo` 标志，顺手修回附录防后续 verl 工人踩坑。

### 9.13 verl 全链收官（2026-12-14 追加）

- **D 阶段 20 仓全链、L 档清零**（合计 24,169 节点／43,525 边）：verl 28 批 151 片批分析（三位工人 VERL-A／VERL-B／VERL-D，2026-12-13 08:00 首片 → 12-14 07:15 末片落盘，跨两班夜槽）→ 主会话 28 批全覆盖回源（`verify_batches` 28 批 FAIL 0、`py_symbol_coverage` 应建 2,694 缺 0；订正施加脚本 88 份、pre-fix 备份目录 115 个）→ merge 链（G10 同文件 calls 回补 759 条〔846 个调用点去重〕＋`configures` 回补 75 条＋`documents` 回补 10 条删 2 条假阳＋importMap 回补 24 条经 AST 验真 20 真 4 假已删；230 条悬空边机械归因全部为「目标低于建节点门槛」；3,106 节点／5,949 边）→ 16 层／16 步导览（主会话重算全部层间边数、订正 10 处措辞＋展开 13 个短锚）→ finalize（双 validator 0/0，fingerprints 413 文件 `@24385f9`）→ ONBOARDING 八节＋explain 12 篇（84,909 不计空格字符，628 锚全界内、`docs_anchor_check` 13/13 PASS、路径逐字存在 0 缺，主会话逐篇打印被锚行对读施加 58 处精修）。§0 第 5 条与 §9.12 的「L 档只剩 1 仓」至此清零。`UNDERSTAND.md` 现 62 行（verl 表格行在 U:L27、「图谱文件位置」条在 U:L40、坑条在 U:L62——本节之前各节引用的 `U:L>=28` 已随本次插行整体 +1 或 +2）。
- **它是 LLM RL 训练框架里「注册表驱动」的典型**（族卡 01a §3 的 RL 训练侧枢纽）：本提交（`0.11.0.dev`，2026-12-09）把六套训练后端压进 `EngineRegistry` 的四元组注册（`verl/workers/engine/base.py:380`，七键懒加载、昇腾侧 mindspeed 必须先于 megatron 导入）、三套推理后端压进 `(engine, mode)` 字符串注册表（`verl/workers/rollout/base.py:140`，三键全 async）、九个权重同步引擎压进 `CheckpointEngineRegistry`（`verl/checkpoint_engine/base.py:51`）；训练主线只走 V1（`verl/trainer/main_ppo.py:119` 的 `TaskRunnerV1.run` → `get_trainer_cls` → `PPOTrainer` 三子类），`run` 里强制 `config.transfer_queue.enable = True`（`:176`）；配置侧是 Hydra `model_engine` 单轴选变体（`verl/trainer/config/ppo_trainer.yaml:10`）＋`workers/config` 数据类 schema 层（65 条 `configures` 边的落点）。
- **选型与使用警告（源码实证，均静态核实未运行，见 U:L62 与族卡 01a §10）**：①**权重同步注册表撞键真 bug**——`verl/checkpoint_engine/delta_checkpoint_engine.py:710` 的昇腾 HCCL 变体与同文件 `:240` 的 CUDA 基版同注册 `"delta_sharded"`，装饰器顶层裸执行、无平台守卫，CUDA 环境 import 即被昇腾版静默覆盖；同仓 reward manager 注册表却查重即 raise（`verl/experimental/reward_loop/reward_manager/registry.py:34`）——两套冲突语义并存。②**其余真 bug**——`scripts/megatron_merge_lora.py:58` 的 `device="device"` 字面量（开 param offload 必炸）；`verl/utils/tensor/torch_dtypes.py:41` 的 `supported_type` 迭代已去枚举化的类；`verl/utils/dataset/vision_utils.py:229` 无 grid 分支按 2D 取 `shape[1]`；`verl/trainer/sft_trainer.py:354`、`verl/trainer/sft_trainer_ray.py:289` 的 `train_time` 从未累加。③**注释与实现矛盾**——`verl/plugin/platform/platform_cuda.py:51` vs `:66-67`（注释称缺 `nvidia-smi` 以 torch.cuda 构建为证，实际 `return False`）；`verl/trainer/config/algorithm.py:88` 的 3 个 `k1_rs` 预设已不存在；`verl/workers/engine/base.py:507` 的 `EngineRegistry.new` docstring 仍是旧单键签名。④**行为陷阱**——`support_publish_weights`（`verl/checkpoint_engine/base.py:136`）本提交无引擎开启、解耦发布是预留能力；限流器类级全局先建锁定（`verl/experimental/reward_loop/reward_manager/limited.py:265`）；`Role.from_string`（`verl/trainer/ppo/utils.py:59`）不含 teacher。
- **方法层（本轮验收新钉，五条）**：①**工人回执的闸输出不可信，主会话一律对回执 md5 的盘上件重跑全闸**——连续两片把 G4／G5 的输出当「G6 双口径」上报，盘上件实跑 G6 均 FAIL（锚行号错位、锚子串跨两行）；根治＝**锚子串必须是单行内字面子串**＋回执贴最后一次写盘后的实跑输出。②**G6 是 `summary_gate --anchors` 双词汇表**，这个闸号口径要写进任务书（工人曾把 G5 当 G6 且漏挂 `--anchors`）。③**量具自身也要求验**：G10 v2 三处 bug（staticmethod 节点 id 须类限定、嵌套 def 调用点被当遮蔽名、`--apply` 对多调用点重复加边）在预演里暴露；`missing_edges` 是调用点数不是边数（846 → 786 → 759，随落盘收敛）。④**合并后全图机械对源复核能抓批阶段漏网的边错误**——`calls` 1,950 条查「被调名在源节点行段内」（余 24 条全为装饰器／`super().__init__`／别名导入等合法形态）、`contains` 单亲树（0 函数作父、0 文件级作子）、`depends_on` 逐条找证据（抓出 1 条错挂＋2 条冗余）、`configures` 按 yaml `_target_` 的再导出链解析（抓出早批建不了边的 75 条缺口）——建议固化为 pipeline-bin 工具。⑤**精讲工人的五类高频错**（本轮 58 处精修的分布）：文件行数当类体行数、消费方计数凭印象、能力口径过头（把预留能力写成已有）、结构写散（补丁族／注册表／文件件数）、锚指到空行或邻行——逐篇「打印被锚行对读」是唯一抓法，机械闸只查界内不查指对。
