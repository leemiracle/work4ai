你是技术深读写手。任务：写一张「MiniMind 同类项目全景卡」（中文）——把第三方贴文里「七类同类项目」的说法逐条对着本机证据核实，并给每个项目写出带证据等级的画像与「怎么选」决策表。读者是想在「小模型从零训练 / 完全开放预训练 / 训练框架 / 推理部署 / 多模态小模型」之间做选择的工程师，也是研究 agent 方法论的人（关心这些项目在 D12 框架选择、D13 部署运维、D9 数据底座上的位置）。

MiniMind 本体的源码级事实**不在本卡范围**（已有验收过的 P8 卡，见下），本卡只写「同类项目」与「MiniMind 在谱系里的坐标」。

## 输入（路径均已由主会话 `ls` 核实存在）

**贴文（第三方，待核实对象）**：`/usr-data/data2/aiplus/agentic-books/projects/source-minimind-article-20261126.md` 的 **L105-185**（「二、同类项目全景」）。贴文原话不是证据，是待核实的对象；不要复述它来凑字数。

**P8 卡（已验收，MiniMind 事实以此为准）**：`/usr-data/data2/aiplus/agentic-books/projects/p8-minimind-deepdive.md`——读 §0-1（画像与模型家族表、许可、成本口径）、§7.5（训推分离：rollout 用什么推理后端）、§11 贴文账本里涉及 minimind-v / minimind-o 与「同类对比」的行、§12 D1-D14 定位表。本卡写「与 MiniMind 的关系」时引用 P8 已核实的事实（写「P8 §x 已核实：…」），不要另起炉灶重算，也不要与 P8 矛盾；发现矛盾要明写。

**全景原料目录**：`/data/usershare/ai/work4ai/讲透minimind-panorama/<org>__<name>/`（38 个目录）。每个目录下可能有：
- `deepwiki/INDEX.md`（章节清单）+ `deepwiki/<页名>.md`（单页）+ `_structure.txt` + `_coverage-check.md`——34 个仓有，都是当日 100% 覆盖。**DeepWiki 是二手摘要，可能滞后于当前版本**；每仓先读 INDEX.md 再按需读 3-8 页，不要通读（单仓全文 30-100 万字符）。
- `repo-docs/README.md`（官方 README 原文）+ `_filelist.txt`——25 个仓有。
- `repo-docs/HF-model-card-*.md`——3 个只有 Hugging Face model card（见下表）。

**本地源码仓（可做 A 级锚；只读）**——18 个，用短名指仓根：

| 短名 | 仓根 |
|---|---|
| OLMo | `/usr-data/data2/repos/agent-repos/allenai/OLMo` |
| nanoVLM | `/usr-data/data2/repos/agent-repos/huggingface/nanoVLM` |
| smollm | `/usr-data/data2/repos/agent-repos/huggingface/smollm` |
| Megatron-LM | `/data/usershare/ai/Megatron-LM` |
| torchtitan | `/usr-data/data2/repos/torchtitan` |
| picotron | `/usr-data/data2/repos/agent-repos/huggingface/picotron`（另有 `…/huggingface/picotron_tutorial`） |
| litgpt | `/usr-data/data2/repos/pytorch-landscape/repos/litgpt` |
| slime | `/usr-data/data2/repos/ai-labs/slime` |
| trl | `/usr-data/data2/repos/agent-repos/huggingface/trl` |
| llama.cpp | `/data/usershare/ai/llama.cpp` |
| ollama | `/data/usershare/ai/ollama` |
| executorch | `/usr-data/data2/repos/compiler-projects/pytorch_executorch` |
| DeepSpeed | `/usr-data/data2/repos/pytorch-landscape/repos/DeepSpeed` |
| unsloth | `/usr-data/data2/repos/pytorch-landscape/repos/unsloth` |
| verl | `/usr-data/data2/repos/verl` |
| vllm | `/usr-data/data2/repos/pytorch-landscape/repos/vllm` |
| sglang | `/usr-data/data2/repos/pytorch-landscape/repos/sglang` |
| mlc-llm | `/data/usershare/ai/mlc-llm` |

另外：FSDP 不是独立仓，是 pytorch 内模块 `/usr-data/data2/repos/pytorch-landscape/repos/pytorch/torch/distributed/fsdp/`；MiniMind 三仓在 `/usr-data/data2/repos/agent-repos/jingyaogong/minimind{,-v,-o}`（只在需要核对 P8 某条事实时定点打开）。

**这些仓另有一整份 DeepWiki 旧产物**（他日抓取，可能比上面的新抓版本旧，交叉时以新抓的为准，版本差要写明）：`/data/usershare/ai/work4ai/讲透宇宙/03-查/讲透DeepSpeed/deepwiki/INDEX.md`（84 页）· `…/03-查/讲透litgpt/`（34）· `…/03-查/讲透torchtitan/`（70）· `…/03-查/讲透unsloth/`（81）· `…/03-查/讲透verl/`（88）· `…/02-透/讲透MLC-LLM/`（28）· `…/02-透/讲透SGLang/`（110）· `…/02-透/讲透vLLM/`（74）· `…/03-查/讲透onnxruntime/`（72，onnxruntime 本体）。

**主会话已核实的 GitHub 元数据**（GitHub API，2026-11-26；stars 取整；**直接用，不要再去联网核**）：

| 类 | 仓 | stars | 许可 | 状态 | 本机证据 |
|---|---|---|---|---|---|
| 一 | karpathy/nanoGPT | 65,102 | MIT | 活跃 | DW 36 页 + README |
| 一 | karpathy/nanochat | 60,905 | MIT | 活跃 | DW + README |
| 一 | karpathy/llm.c | 31,556 | MIT | 活跃 | DW + README |
| 一 | karpathy/llama2.c | 20,326 | MIT | 活跃 | DW + README |
| 一 | karpathy/micrograd | 19,136 | MIT | 活跃 | DW + README |
| 一 | karpathy/makemore | 4,597 | MIT | 活跃 | DW + README |
| 二 | DLLXW/baby-llama2-chinese | 2,927 | MIT | 活跃 | DW + README |
| 二 | charent/ChatLM-mini-Chinese | 1,738 | Apache-2.0 | 活跃 | DW + README |
| 二 | OpenBMB/MiniCPM | 11,924 | Apache-2.0 | 活跃 | DW + README |
| 二 | iflytek/MiniRBT | 307 | Apache-2.0 | 最近 push 2025-07-15 | **本机无原料** |
| 二 | 二郎神 / Erlangshen | — | — | GitHub 搜索为空，定位不到官方仓 | **无** |
| 三 | allenai/OLMo | 6,752 | Apache-2.0 | 活跃 | DW 31 页 + 本地仓 |
| 三 | LLM360/amber-train | 179 | 未核实 | — | **仅 README**（DW 未收录） |
| 三 | multimodal-art-projection/MAP-NEO | 991 | API 未返回 | — | DW + README |
| 三 | EleutherAI/pythia | 3,009 | Apache-2.0 | 活跃 | DW + README |
| 三 | HuggingFaceTB/SmolLM2 | — | — | **GitHub 该 slug 已 404**（现归 huggingface/smollm，3,966★，Apache-2.0） | **仅 HF model card** + smollm 的 DW/README/本地仓 |
| 三 | TinyStories | — | — | 无官方仓（论文 arXiv:2305.07759 已核实） | **无** |
| 四 | jzhang38/TinyLlama | 8,999 | Apache-2.0 | **已归档** | DW + README |
| 四 | facebookresearch/MobileLLM | 1,472 | NOASSERTION（自定义，读 LICENSE/README 后定性） | — | DW + README |
| 四 | QwenLM/Qwen3 | 27,755 | API 未返回 | — | DW + README |
| 四 | google/gemma_pytorch | 5,707 | Apache-2.0 | **已归档**；注意这是 pytorch 实现仓，权重许可以 README/model card 为准 | DW + README |
| 四 | microsoft/phi-4 | — | — | **GitHub 该 slug 已 404** | **仅 HF model card** |
| 四 | meta-llama/llama | 59,653 | NOASSERTION（自定义 community license） | — | DW + README |
| 四 | meta-llama/llama-models | 7,732 | NOASSERTION | — | DW + README |
| 五 | NVIDIA/Megatron-LM | 18,509 | NOASSERTION | — | DW 86 页 + 本地仓 |
| 五 | deepspeedai/DeepSpeed | 43,365 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 84 页 |
| 五 | FSDP（pytorch 模块） | — | 随 pytorch（BSD-3 风格，以本地 LICENSE 为准） | — | 本地仓 |
| 五 | pytorch/torchtitan | 5,986 | BSD-3-Clause | 活跃 | 本地仓 + 讲透宇宙 70 页 |
| 五 | huggingface/picotron | 2,350 | Apache-2.0 | — | DW + 本地仓 |
| 五 | Lightning-AI/litgpt | 13,768 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 34 页 |
| 五 | OpenRLHF/OpenRLHF | 10,183 | Apache-2.0 | — | DW + README |
| 五 | verl-project/verl（volcengine/verl 已 301 迁到此处） | 24,362 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 88 页 |
| 五 | THUDM/slime | 8,877 | Apache-2.0 | — | DW 89 页 + 本地仓 |
| 五 | huggingface/trl | 19,837 | Apache-2.0 | — | DW 60 页 + 本地仓 |
| 五 | hiyouga/LlamaFactory | 76,293 | Apache-2.0 | — | DW + README |
| 五 | unslothai/unsloth | 80,289 | Apache-2.0 | — | 本地仓 + 讲透宇宙 81 页 |
| 六 | ggml-org/llama.cpp | 136,339 | MIT | — | DW + 本地仓 |
| 六 | ollama/ollama | 188,191 | MIT | — | DW + 本地仓 |
| 六 | vllm-project/vllm | 97,623 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 74 页 |
| 六 | sgl-project/sglang | 39,092 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 110 页 |
| 六 | mlc-ai/mlc-llm | 23,484 | Apache-2.0 | 活跃 | 本地仓 + 讲透宇宙 28 页 |
| 六 | microsoft/onnxruntime-genai | — | — | **GitHub 该 slug 已 404**（官方去向未查明；搜索只见第三方拷贝与 Liquid4All 的内部 fork） | **仅 DW 36 页**（当日抓取成功）+ 讲透onnxruntime 72 页 |
| 六 | pytorch/executorch | 5,198 | NOASSERTION | — | DW + 本地仓 |
| 六 | lmstudio-ai/lms | 5,447 | MIT | — | DW + README |
| 七 | jingyaogong/minimind-v | 8,901 | 见 P8 | — | P8 卡 + 讲透minimind DW |
| 七 | jingyaogong/minimind-o | 2,788 | 见 P8 | — | P8 卡 + 讲透minimind DW |
| 七 | huggingface/nanoVLM | 5,085 | Apache-2.0 | — | DW + 本地仓 |
| 七 | huggingface/smolvlm | — | — | **GitHub 该 slug 已 404** | **仅 HF model card**（SmolVLM-256M-Instruct） |
| 七 | moondream（目录名 `vikhyat__moondream`，现仓 m87-labs/moondream） | 10,175 | Apache-2.0 | — | DW + README |
| 七 | OpenBMB/MiniCPM-V | 27,204 | Apache-2.0 | — | DW + README |
| 七 | Qwen-VL（目录名 `QwenLM__Qwen2.5-VL`）：**两份原料不是同一代**——DW 快照（33 页）标题是 `QwenLM/Qwen2.5-VL`；README 是现仓 **QwenLM/Qwen3-VL** 的（API 请求旧 slug 被 301 跟随到新仓；GitHub 上 `QwenLM/Qwen2.5-VL` 这个 slug 现指向 Qwen3-VL） | 20,264 | Apache-2.0 | — | DW（Qwen2.5-VL 代）+ README（Qwen3-VL 代）；**引用时分开标注是哪一代** |
| 七 | CLIP | — | — | 本地仓 `/usr-data/data2/repos/agent-repos/openai/CLIP` | 本地仓（无 DW） |
| 七 | SigLIP | — | — | 本机无原料 | **无** |

**贴文未列、但本机有整份 DeepWiki 的同类**（检索表 `/data/usershare/ai/work4ai/讲透总索引-deepwiki检索表.md`，路径前缀 `/data/usershare/ai/work4ai/讲透宇宙/`）：训练框架类 `03-查/讲透NeMo/`、`03-查/讲透AReaL/`、`03-查/讲透TTRL/`、`03-查/讲透RLinf/`、`03-查/讲透accelerate/`；推理类 `03-查/讲透LMCache/`；RL+工具类 `03-查/讲透verl-tool/`、`03-查/讲透verl-omni/`、`03-查/讲透uni-agent/`。只在第 1 节总表后用一小段逐个一句话点名（各读其 INDEX.md 的头部与前两页即可），不展开。

**审计框架速查表**（D1-D14 每维一句定义）：`/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md`。

## 证据等级（全卡统一，每个事实后用括号标等级）

- **A 源码级**：本地仓文件，锚写 `仓短名/路径:行号`（必须打开文件核实，禁止凭记忆写行号）。
- **B 一手文档**：官方 README 或 HF model card，锚写 `README.md:行号`（须写明是哪个目录下的，例如 `nanochat/repo-docs/README.md:57`）；README 自述里的性能数字标「B（README 自述）」。
- **C 二手摘要**：DeepWiki 页，锚写 `<org>__<name>/deepwiki/<页名>.md`；凡关键结论尽量用 B 或 A 交叉；交叉不一致处必须写「DeepWiki 称 X，README/源码为 Y」。
- **D 主会话已核实元数据**：上表里的 stars / 许可 / 状态（2026-11-26）。
- **E 未核实**：贴文原话且本机无料可对——标 ❓，**不得升级**成事实；本机证据不足时宁可写「未核实」。

## 产出

写 `/usr-data/data2/aiplus/agentic-books/projects/p9-minimind-panorama.md`。**先写第 0 节与各节占位标题并落盘，再开始深读**；之后每写完一节立即落盘（防中断丢稿）。

0. **头部**：一句话定位；口径（证据等级图例、stars 时点、DeepWiki 抓取日、GitHub slug 现状）；「目录短名 → 仓 → 本机证据形态」对照表（可直接用上面两张表，补上 DW 页数——页数见各 INDEX.md 第 4 行「结构 N 页」）。
1. **谱系总图**：一张文字版（或 mermaid）谱系图：上游（Karpathy 系教学实现）→ 平行（中文从零训练）→ 开放预训练（研究级）→ 下游（只给权重的工业小模型），两侧是训练框架与推理部署，上方是多模态扩展；**MiniMind 的坐标**（它同时占了哪几类、每类里离谁最近、比谁多什么少什么——引用 P8 已核实事实）。后接**七类总表**：`项目 | 一句话定位 | 规模（参数/代码量，带等级） | 许可（D） | 开放程度（权重 / 数据 / 代码 / 训练日志，各写 开放·部分·闭） | 与 MiniMind 的关系 | 最高证据等级`。再后接「贴文未列的同类」一小段。
2. **第一类 极简教学型（Karpathy 系）**：nanoGPT、nanochat、llm.c、llama2.c、micrograd、makemore——每个一小节。重点核实：nanoGPT 的参数量与复现目标；nanochat 的流水线范围（tokenizer → 预训练 → SFT → RL → 评测 → 推理是否都在仓内）、「只有一个 --depth 旋钮」、`runs/speedrun.sh` 的硬件 / 时长 / 成本说法（找 README 原文或 DW 页里的对应段落，写清是「README 自述」还是「实测」）；llm.c 的依赖面；llama2.c 的文件形态。逐个写「它教什么、不教什么」。
3. **第二类 中文从零训练**：baby-llama2-chinese（24G 单卡、pretrain+SFT、LoRA、LongBench 评估四点逐一对）、ChatLM-mini-Chinese（0.2B 口径）、MiniCPM（1B～4B 端侧口碑的产品级权重——README 怎么说）、MiniRBT / 二郎神（编码器路线，本机无料 → ❓，只写贴文原话与「未核实」）。这一类是 MiniMind 最直接的同类：做一个三列对照（baby-llama2 / ChatLM-mini / MiniMind：数据规模、参数、硬件成本口径、训练阶段覆盖、许可），MiniMind 列直接引 P8。
4. **第三类 完全开放预训练**：OLMo、LLM360 Amber、MAP-Neo、Pythia、SmolLM2、TinyStories——每个项目的「开放四件套」逐项核实（权重 / 数据 / 代码 / 训练日志与中间 checkpoint），给出证据（A/B/C）；贴文里的规模数字（OLMo 2 7B/13B 5T tokens + OLMES、Amber 7B、MAP-Neo 7B 4.5T、Pythia 70M~12B 154 checkpoints、SmolLM2 135M/360M/1.7B）逐个对。TinyStories 无仓 → ❓。
5. **第四类 小参数量产模型**：TinyLlama（1.1B 3T）、MobileLLM（125M–1.5B；自定义许可定性）、Qwen3（0.6B 起）、Gemma（270M 起；gemma_pytorch 已归档、权重许可）、Phi 系列（phi-4 只有 HF model card）、Llama 3.2（1B/3B；community license 要点）。贴文说「共同缺陷是训练过程不透明」「Llama 这条线是上游原料」——用证据判定这两句（哪些仓有训练细节、哪些只有权重与 card）。
6. **第五类 训练框架**：Megatron-LM、DeepSpeed、FSDP、torchtitan、picotron、LitGPT、OpenRLHF、verl、slime、TRL、LLaMA-Factory、Unsloth——重点是**定位差异**（预训练并行 / ZeRO 系统优化 / 数据分片 / PyTorch 原生 / 单文件教学 / 配方库 / RL 后训练 / 低显存微调）与**和 MiniMind 的关系**（P8：MiniMind 训练核心零框架，只在训推分离处用了哪个推理后端就写哪个）。贴文两句要重点核实：picotron「3B 四维并行」；LLaMA-Factory 与 Unsloth「前者胜在覆盖面、后者胜在速度与显存优化」——找两边的 README 原文作证，判断这个二分法是否站得住。每个框架给出一个 A 级或 B 级锚（本地仓的 README、setup/pyproject、入口文件；或 panorama 里的 README）。
7. **第六类 推理部署**：llama.cpp（GGUF）、Ollama、vLLM、SGLang、MLC-LLM、ONNX Runtime GenAI、ExecuTorch、LM Studio（lms）。贴文说「vLLM、SGLang：前者重调度、后者重多轮与结构化输出」——用 README/DW 证据判定是否成立。写清各家的交付形态（二进制 / 服务 / 编译流程 / 桌面应用）与目标硬件；onnxruntime-genai 的 slug 现状照实写。
8. **第七类 多模态小模型**：MiniMind-V/O（引 P8：贴文「同样标称约 3 元、2 小时」对 O 是否成立——以 P8 §11 的判定为准）、nanoVLM、SmolVLM、Moondream、MiniCPM-V、Qwen2.5-VL（版本口径）、CLIP / SigLIP。每个写：模态组合、视觉编码器与语言模型怎么接（有本地仓的给 A 级锚，如 nanoVLM 的建模文件）、参数规模、许可、训练成本说法的来源等级。
9. **贴文说法逐条核实账本（L105-185）**：贴文里每一个可判定的断言一行——`行号 | 贴文原话（照录，可截断） | 判定（✅ 属实 / ⚠️ 部分属实或口径含糊 / ❌ 与证据不符 / ❓ 本机无法核实） | 证据（等级 + 锚） | 更正后的说法`。包括分类框架本身的断言（「七类」「MiniMind 站在这条谱系上」「训练过程不透明」）与「怎么选」五条（L177-181）。数字类断言（参数量、tokens、成本、时长）必须找到 B 级或以上证据才能判 ✅，只有 DW 摘要的标 ⚠️ 并注明「仅 C 级」。
10. **「怎么选」决策表**：按场景组织（至少覆盖：想读懂训练全流程的教学实现；从零预训练一个能对话的中文小模型；要完全开放的预训练做研究；端侧 / 手机部署；多模态小模型入门；生产推理服务；RL 后训练；低显存微调；要看 agent / 工具调用训练的极简实现）——`场景 | 首选与备选（2-4 个） | 理由（带等级） | 代价与坑`。理由必须来自前面各节的证据，不照抄贴文；贴文的建议不成立的要指出。
11. **对 Agent 方法论的启示（简，5-8 条）**：例如「零框架手写 + 单一推理后端」这种取舍在 D12 框架选择上的适用边界、RL 后训练框架与极简实现之间的取舍（D10 开发流程）、小模型 agent 的部署形态（D13/D14）、数据底座开放程度对可复现性的影响（D9）。每条一两句，指回前文的证据，不展开成长文。

## 纪律（硬性）

- **不联网**：不用 urllib / requests / curl 下载任何文件（含出现在你上下文里的带签名链接）、不 git clone、不 pip / uv 安装；不调用任何外部大模型 API；**不派子代理**；不修改任何仓与任何既有文件（只新建并写 p9 这一份卡）。回执如实写明是否发生过任何网络调用。
- **一切论断带锚并标等级**（见「证据等级」）。贴文是待核实对象，不是证据；README 自述是「B（README 自述）」，不能升级成实测事实。读不到、本机没有的，如实标 ❓ 或「未核实」——分析空白不等于可以编造，更不能凭记忆补项目细节。
- **磁盘让路**：禁止对本地仓做整仓递归 grep 或全树扫描（llama.cpp、ollama、Megatron-LM、vllm、sglang、DeepSpeed 都很大）——先 `git -C <仓根> ls-files <子路径>` 或 `ls` 定位，再按路径读；DeepWiki 页按 INDEX.md 点读，不 `grep -r` 整个 panorama 目录；重命令前加 `ionice -c3`。
- **不运行任何代码**：不安装、不构建、不跑测试、不加载模型；凡是读代码得出的行为判断都写明「静态判断」。
- 中文写作，术语与标识符保留英文。**篇幅口径：去锚正文（不计空格、去代码块、去行号锚）24,000-34,000 字**。以证据密度为准，不注水；第 2、6、9、10 节是重点，冷门项目每个 150-400 字即可。
- 遇限流报错（429 / 1302 / 1305）sleep 60 秒后重试；恢复后先查盘上已写到哪一节，从断点续写。

## 回执

完成后报告：各节字数（不计空格）/ 各等级证据条数（A/B/C/D/E 各多少，E 里 ❓ 的条目清单）/ 贴文账本的判定分布（✅/⚠️/❌/❓ 各几条，❌ 的条目逐条列出）/ 与 P8 卡的矛盾点（如有）/ 最有价值的 3 个发现（各一句）/ DW 与 README 或源码的版本差条数（各一句）/ 未覆盖项清单 / 是否发生过网络调用。
