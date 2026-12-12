# explain-12 · DeepWiki 快照层与源码对勘（图谱层 18，61 文件）

## 1. 角色定位

层 18 是图谱里唯一的纯文档层：57 页 DeepWiki wiki 加四件元文件（INDEX、结构清单、覆盖率核对、全文汇编）。它有三重身份：新人的英文导览（16 个主题章，从 package structure 到 glossary）、图谱的 document 节点原料、以及本篇的重点——**勘误基线**。时间关系是理解本层的钥匙：快照抓取日 2026-11-17（`deepwiki/_coverage-check.md:4`），本地 HEAD 提交于 2026-09-29——**快照比源码新约七周**，与「文档落后于代码」的惯常认知相反。九处已核实的不符由此而来，归因要分两半：多数是上游 main 已演进、本地钉在发布版前；少数是 wiki 引用了本地从未落盘的路径（幽灵引用）。引用 wiki 任何具体断言前，先对下文本篇的对勘表。

## 2. 内部结构

57 页内容按 `1-overview` 到 `16-glossary` 编号组织，每章带子页（如 `12.2-ci-cd-pipeline`）：1-2 章是包结构与核心基础设施，3-7 章逐方法展开（SFT、DPO、GRPO、RLOO 与其他训练法），8-9 章是 vLLM 集成与分布式优化，10 章往后是 CLI、依赖兼容、测试 CI、VLM、agentic 训练与示例教程。四件元文件：`deepwiki/INDEX.md` 是 62 行的英文标题＋相对链接目录（wc 现数）；`deepwiki/_structure.txt` 是结构清单，`wc -l` 报 58 行、实 59 行——末行无换行；`deepwiki/_coverage-check.md` 8 行，记录 57/57 页 100% 覆盖与抓取日 2026-11-17（抓取通道写在每页首行注释，如 `deepwiki/5-group-relative-policy-optimization-grpo.md:1`）；`deepwiki/wiki_full.md` 是 496,068 字节（约 484 KiB）的单文件汇编（57 个 Page 分隔、`wc -l` 9638 行、`splitlines` 9639——同样末行无换行）。切页必须按 `# Page:` 前缀：全文件以 `# ` 开头的行共 130 行——57 行页界、57 行紧随其后的页标题，其余 16 行全在代码围栏内（逐页独立复核：每页恰一个围栏外一级标题）。例如 GRPO 数据集页 `deepwiki/wiki_full.md:3018` 与 `deepwiki/wiki_full.md:3021` 的 `# Standard`／`# Conversational` 是 Python 代码块里的注释行而非标题，按裸 `^# ` 切才会把代码块切碎。

## 3. 外部连接：九处不符对勘表（页锚＋本地锚）

**版本与依赖类**——
① 依赖表：页 11 的 mermaid 图把 `torch>=2.6.0` 与 `accelerate>=1.11.0` 列进强制依赖（`deepwiki/11-dependencies-and-compatibility.md:38-39`）；本地 `pyproject.toml:31-36` 的核心依赖是五项——accelerate>=1.4.0／datasets>=4.7.0／jinja2／packaging>20.0／transformers>=4.56.2——**没有 torch**（`pyproject.toml` 全文只在注释与 `torchvision` 里出现 torch 字样，核心依赖不直接钉它）。
② Python 版本：页 12 的环境表写 3.11–3.14（`deepwiki/12-testing-and-ci-cd.md:42`）；本地 `pyproject.toml:30` 是 `requires-python = ">=3.10"`。
③ 生产镜像：页 12.2 写基座 `nvidia/cuda:13.0.3-devel-ubuntu24.04`、装 `trl[kernels,peft,vlm,vllm]` 且 vllm>=0.31.0（`deepwiki/12.2-ci-cd-pipeline.md:129`）；本地 `docker/trl/Dockerfile:1` 基座是 `pytorch/pytorch:2.8.0-cuda12.8-cudnn9-devel`，`docker/trl/Dockerfile:5` 装的是 `trl[liger,peft,vlm]==${VERSION} kernels trackio`——extras 集合不同且不含 vllm；同段把开发镜像也写成 nvidia 基座（`deepwiki/12.2-ci-cd-pipeline.md:130`），本地 dev 镜像同样是 pytorch 基座。附带发现：vllm 版本三口径并存——页 11 写 `vllm>=0.22.0,<0.33.0`（`deepwiki/11-dependencies-and-compatibility.md:44`）、页 12.2 写 vllm>=0.31.0、本地 `pyproject.toml:87` 实为 `vllm>=0.20.0,<=0.30.0`。
④ CI 触发：页 12.2 写 tests-experimental 工作流每日 2AM UTC cron 触发（`deepwiki/12.2-ci-cd-pipeline.md:89`）；本地该工作流只有 pull_request 触发（.github/〔未入图〕，grep 现数）。

**幽灵路径类**——
⑤ 示例目录：页 15.1 列出 `examples/sft_beam/` 两个文件与 `examples/xtoken/` 四个文件（`deepwiki/15.1-training-script-examples.md:23-28`），段落标题还提 `sft_muse_spark_open`（`deepwiki/15.1-training-script-examples.md:86`）——三个目录本地 ls 均不存在。
⑥ 脚本引用：页 2.5 的文件清单链接 `scripts/check_chat_templates.py`（`deepwiki/2.5-chat-templates-and-dataset-formatting.md:13`），并在漂移检测节写每周 CI 跑它（`deepwiki/2.5-chat-templates-and-dataset-formatting.md:84-85`）——脚本与页里点名的工作流 `chat_templates_check.yml` 本地都不存在（.github/〔未入图〕，ls 现数 19 个工作流文件）。
⑦ 示例目录之二：页 3.2 列 `examples/sft_mistral_large_4/` 的 .py 与 .slurm 两文件（`deepwiki/3.2-sft-examples-and-scripts.md:11-12`）——目录本地不存在。

**行号漂移类**——
⑧ SFTTrainer 位置：页 3 写 SFTTrainer 类在 sft_trainer 源文件的 511-791 行（`deepwiki/3-supervised-fine-tuning-sft.md:68`）；本地类定义在 `trl/trainer/sft_trainer.py:809`（`class SFTTrainer(_BaseTrainer)`）——页引用的行段在本地连类头都没到。
⑨ RewardFunc 别名：页 5.1 的 Sources 行与正文都写别名定义在 grpo_trainer 源文件的 127-128 行（`deepwiki/5.1-grpo-reward-functions.md:31` 与 `deepwiki/5.1-grpo-reward-functions.md:37`）；本地在 `trl/trainer/grpo_trainer.py:124`（`RewardFunc = str | PreTrainedModel | Callable[..., list[float | None]]`）。

**页内与本地一致的正例**（避免一刀切否定快照）：`examples/sft_nemotron_3/` 的 `.py` 与 `.ipynb` 两件都存在且页链接有效（`deepwiki/3.2-sft-examples-and-scripts.md:13-14`）；`scripts/generate_zen_dataset.py` 与 `scripts/generate_toolcall_dataset.py` 都在（层 16 已述）；`16-glossary.md` 无尾换行、实 178 行（`wc -l` 口径 177）。

## 4. 数据流

快照的生成管道：经 mcp.deepwiki.com 的 MCP 通道拉取 wiki 结构 → 结构清单落 `_structure.txt` → 逐页落盘为编号 md（每页首行注释记来源与抓取日）→ 与结构清单对账出覆盖率（结果记进 `_coverage-check.md`）→ 全文汇编成 `wiki_full.md`。图谱侧每页一个 document 节点、以 documents 边指向页内提及的源码文件——层 18 与代码层只有阅读关系、没有 import 关系。消费方式是人的对勘：wiki 给全景与叙事，源码给最终事实。

## 5. 设计决策

- **快照层入图谱的价值恰在「可对勘」**：一份带时间戳的外部叙述钉在仓里，与源码的差异本身是知识——九处不符里，版本类差异标记「上游已演进」，幽灵路径类标记「wiki 引用了不存在的东西」，两类处置完全不同。
- **新鲜度必须显式声明**：本仓快照比本地源码**新**（2026-11-17 对 2026-09-29），这个反直觉方向不写出来，读者会默认文档旧、代码新，把所有差异都归给时间差——幽灵路径类是否同样源于上游演进（本地钉旧版、目录只在上游 main 出现）无法离线判定，能钉死的事实只有「本地树不存在这些路径」这一半，归因表述要止步于此。
- **对勘表的引用规范**：页侧断言锚到 deepwiki 页、本地事实锚到源码文件，两边都钉死行号——单侧锚无法复核。
- **行号引用是 wiki 最易腐的部分**：⑧⑨ 两处都是行号漂移（类与别名都存在、只是不在页写的行段）——对外写文档引源码位置时，锚到符号名（类／别名／函数）比锚到行段耐久：这两处的类与别名本地都在，变的只是行号。

## 6. 新人提示

- 读 wiki 学概念可以，抄配置先对表：版本号、行号、路径存在性三类断言是高危区——本篇九处全覆盖；依赖与 Python 版本以 `pyproject.toml:30` 与 `pyproject.toml:31-36` 为唯一真源，镜像细节看 `docker/trl/Dockerfile:1`。
- 页里给的示例路径先 ls 再抄（⑤⑥⑦ 三例本地都不存在）；页 15.1 的 xtoken／sft_beam 可能对应上游 main 的新示例，本地复现要另找等价物。
- 引用 wiki 的行号段（如 sft_trainer 源文件的 511-791 行）进自己文档前，回本地 grep 类定义行复核——七周时间差足以让任何行号失效，行号是快照里最易腐的引用形态。
- 切 `wiki_full.md` 按 `# Page:` 前缀切稳得 57 页整，别按裸 `^# ` 切——以 `# ` 开头的行里有 16 行在代码围栏内（如 `deepwiki/wiki_full.md:3018` 的 `# Standard` 是 Python 注释）。
- 快照的 coverage 元数据（57/57、抓取日）在 `deepwiki/_coverage-check.md:3-8`——引用快照结论时把抓取日带上，读者才能判断新鲜度。
