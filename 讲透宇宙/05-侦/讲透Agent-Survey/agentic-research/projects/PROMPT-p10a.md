你是技术深读写手。任务：对 Liquid AI（Liquid4All）组织里两个「训练侧」仓库——`liquid-finetune` 与 `antidoom`——做源码级详解，产出一张组卡（中文）。读者是研究 agent 方法论、要给小模型做后训练选型的工程师——他们要带源码证据的判断：这套微调栈的 GRPO / 奖励 / agentic 环境到底怎么实现，antidoom 的 FTPO 到底是什么。

## 输入（路径均已核实存在；子路径请先 ls 再用）

两个仓都在 `/usr-data/data2/repos/agent-repos/Liquid4All/` 下，**只读**。下文用短名 `liquid-finetune/…`、`antidoom/…` 指这两个仓根下的相对路径。

**liquid-finetune**（HEAD `f773cb7`，2026-11-24 16:04 +0800；69 个提交；244 个受管文件，其中 167 个 py；仓根有 `LICENSE`）。GitHub 元数据（主会话 2026-11-26 核实）：252 stars；许可 MIT；created 2025-07-28，pushed 2026-11-24；简介「A full model customization repo for Liquid Foundation Models」。**该仓没有 DeepWiki 产物**。
- 结构（受管文件数）：`src/liquid_finetune/{training 39, evaluation 17, quantization 13, distribution 13, data_loading 11, rl 9, checkpointing 7, cli 5, config 3}`；`tests/{e2e 34, numerics 15, quantization 4, distribution 3, config 3}` + `tests/README.md`；`rewards/`（见下）；`manifests/{quality 6, slurm 5}`；`envs/rocm 3`；`job_configs/chat_templates 2`。
- 关键文件行数：`README.md` 1133 · `AGENTS.md` 7 · `pyproject.toml` 104 · `src/liquid_finetune/config/job_config.py` 486 · `config/parser.py` 723 · `cli/main.py` 241 · `cli/env.py` 282 · `cli/export_gguf.py` 118 · `cli/export_manual_sharded_checkpoint.py` 164 · `rl/judge.py` 324 · `rl/rewards/loader.py` 379 · `rl/rewards/recipe.py` 37 · `rl/environments/adapter.py` 120 · `rl/environments/README.md` 128 · `rl/environments/env_reward.py` 12 · `rewards/README.md` 211 · `rewards/tasks/README.md` 188 · `rewards/accuracy.py` 8 · `rewards/judge_llm.py` 9 · `rewards/length.py` 23 · `rewards/tasks/{gsm8k/recipe.py 91, ifeval/recipe.py 164, mcqa/recipe.py 82, vlm_grounding/recipe.py 276}`。`training/` 下 39 个文件的名字请自己 `ls`。
- `README.md` 标题行地图：Setup 49（Backend Install Profiles 64）· Quickstart 182 · CLI and Python Usage 252 · Execution Backends 311（Modal 317 / SLURM 368 / Kubernetes-KubeRay 389 / Experiment Tracking 419）· Datasets 461（Loading Data 463 / SFT 481 / DPO 492 / KTO 529 / Retrieval and Embedding models 556 / VLM SFT 585 / VLM DPO 617 / GRPO and VLM GRPO 653）· Tool Calling Datasets 660 · Resuming Training 700 · GRPO 722（Dataset Contract 729 / Rewards 737 / Judge LLM Reward 762 / vLLM Rollouts 793 / Agentic Environments 835）· Evaluation 851（Async Eval 903 / lmms-eval 951）· Quantization / GGUF Export 990 · QAT 1039 · Advanced Configuration 1072 · Contributing 1100（Testing 1102）。
- `AGENTS.md`（7 行）是给 AI 编码代理的「仓库须知」，内容只有存储约定（不要把大的模型下载 / 缓存 / checkpoint 放 `/tmp`）。
- 主会话先前侦察到的线索（**待你回源码核实，不是事实**）：GRPO 部分（VLM GRPO）、Judge LLM Reward、vLLM Rollouts；`rl/environments/README.md` 描述 OpenEnv 集成——YAML 的 `rl_env:` 块、目前只支持 `max_turns: 1`、默认适配器 `adapter.py::build_openenv_rollout_func`、自定义 `rollout_func` 的契约是 `(prompts, trainer)` → 含 `prompt_ids` / `completion_ids` / `logprobs` 的 dict。

**antidoom**（HEAD `bd6a126`，2026-07-07 12:43 +0800；**只有 2 个提交**；21 个受管文件，其中 13 个 py；仓根有 `LICENSE`）。GitHub 元数据（主会话 2026-11-26 核实）：415 stars；许可 Apache-2.0；created 2026-07-07，pushed 2026-11-16；简介「Antidoom generates and trains targeted preference data for reducing model repetition loops (doom loops)」。**该仓没有 DeepWiki 产物**。
- 文件行数：`README.md`（标题行：Prerequisites 16 / Quick Start 29 / Why Doom Loops Happen 54 / How It Works 74 / Dataset 91 / Configure 102（Important Hyperparameters 121 / Other Hyperparameters 159）/ Generate and Train 255 / Stage Commands 282 / Filtering 306 / Outputs 310 / AMD-ROCm 333 / Citation 416）· `pyproject.toml`（入口 `antidoom = "antidoom.cli:main"`、`doomloop = "antidoom.cli:main"`，@25-27）· `configs/default.yaml` 119 · `configs/default_amd.yaml` 124 · `src/antidoom/{cli.py 368, client.py 180, config.py 157, ftpo_data.py 495, ftpo_train.py 615, generate.py 1245, prompts.py 267, reference_ftpo_trainer.py 374, repetition.py 95, sampling.py 66, tokens.py 80, trimmed.py 14}`。
- 主会话先前侦察到的线索（**待你回源码与 README 核实**）：FTPO = Final Token Preference Optimization；README 称方法改编自 Antislop 论文；默认数据集 `LiquidAI/antidoom-mix-v1.0`。
- **Antislop 论文身份（主会话 2026-11-26 经 arXiv abs 页核实）**：arXiv:2510.15061，*Antislop: A Comprehensive Framework for Identifying and Eliminating Repetitive Patterns in Language Models*，Samuel Paech、Allen Roush、Judah Goldfeder、Ravid Shwartz-Ziv，2025/10/16。**论文全文本机没有、你不联网**——所以凡是「antidoom 改编了 Antislop 的哪一部分」只能说「README / 代码注释自述」，论文原貌一律写未核实。
- 同组织的 `cookbook` 仓里有 `finetuning/notebooks/antidoom_with_trl.ipynb`——**不用读**（归另一张卡），只在用到时提一句路径。

**审计框架速查表**：`/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md`（D1-D14，每维一句定义）。

## 产出

写 `/usr-data/data2/aiplus/agentic-books/projects/p10a-liquid-finetune-antidoom.md`。**先写第 0 节与各节占位标题并落盘，再开始深读**；之后每写完一节立即追加写盘（防中断丢稿）。

0. **头部**：一句话定位；版本口径（两仓 HEAD 与日期）；核实图例（✅ 源码核实 / ⚠️ README 自述且与源码大体一致 / ❌ README 或旧说法与源码不符 / ❓ 本地无法核实）；「短名 → 全路径」对照表。
1. **liquid-finetune 画像**：定位、体量、成熟度信号（提交数、测试目录规模、CI 配置有无、README 的完整度）；支持的训练方法矩阵（SFT / DPO / KTO / GRPO / VLM 各项，以 `config/job_config.py` 与 `cli/main.py` 的枚举与分支为准）；执行后端矩阵（本地 / Modal / SLURM / Kubernetes、CUDA / ROCm——以 README 与 `cli/env.py`、`manifests/` 为准）。
2. **数据与配置契约**：`config/parser.py` + `job_config.py`——配置怎么表达（YAML → dataclass？）、数据集怎么声明、chat template 怎么来、resume（README 700）的实现；`data_loading/` 的关键类。只讲到「要接自己的数据 / 自己的方法需要改哪里」这个深度。
3. **GRPO 实现源码级（重点）**：在 `training/` 里定位 GRPO 训练器，讲清：rollout 怎么做（vLLM 接口在哪个文件、权重怎么同步到推理引擎、同步还是异步）、优势怎么算（组内标准化？长度归一？）、KL 项与参考模型、裁剪 / 重要性比、loss 怎么归约到 token、多模态分支与文本分支的差别。可取的写法与坑各列。
4. **奖励体系**：`rl/rewards/loader.py` 的加载机制（插件式？按名字导入？recipe 是什么）、`rl/rewards/recipe.py`、顶层 `rewards/` 目录（accuracy / length / judge_llm 与 `rewards/tasks/*` 四个 recipe：gsm8k、ifeval、mcqa、vlm_grounding）——每个 recipe 的奖励函数长什么样、输入是什么（completions？答案列？）、怎么防作弊（例如答案正则是否宽松）。
5. **Judge LLM Reward**：`rl/judge.py` 通读——judge 的 prompt 模板、输出解析、失败 / 超限 / 格式错的兜底、有没有缓存、judge 模型怎么配置（README 762）。评价：奖励可被 hack 的面在哪里。
6. **Agentic Environments**：`rl/environments/README.md` + `adapter.py` + `env_reward.py`——OpenEnv 环境怎么接（rollout_func 契约、`max_turns` 限制的含义：所谓「agentic」目前到底能做到几轮）、轨迹怎么变成训练样本（多轮的 prompt / completion 怎么切、mask 怎么做）、环境奖励怎么回流。给一段文字流程图。**MiniMind 的 `trainer/train_agent.py` 是另一张卡（P8）的对象，你不读它**；这里只留一小节「对照位」，写出可比的要点清单（轨迹级奖励怎么分项、多轮怎么切、同步瓶颈），不写结论。
7. **评测与导出**：`evaluation/` 的结构（Async Eval with vLLM、lmms-eval 集成）、`cli/export_gguf.py` 与量化 / QAT 的入口；一句一功能，带锚即可。
8. **antidoom 画像**：定位、成熟度（2 个提交却 415 star、README 416 行——这些信号说明什么，如实写）、默认配置概览。
9. **FTPO 机制源码级（重点）**：`README.md`「How It Works」与 `Stage Commands」自述的流水线 → 逐段对应到代码：生成（`generate.py`：怎么诱发 doom loop、采样策略 `sampling.py`）→ 检测（`repetition.py`：检测哪些重复模式、指标怎么算）→ 过滤（`ftpo_data.py`：偏好对怎么构造、「Final Token」指的是什么、被 trim 的部分 `trimmed.py` 怎么处理）→ 训练（`ftpo_train.py`：FTPO 的目标函数用 LaTeX 重写、与 DPO 的异同、参考模型、`reference_ftpo_trainer.py` 是干什么的）；`client.py` 调的是谁（本地推理 / vLLM / OpenAI 兼容端点）、`prompts.py` 的提示词结构。哪些是 README 自称「来自 Antislop」的，逐条标 ⚠️（论文原貌未核实）。
10. **两仓与生态的关系**：仓内出现的 LFM 模型名与用途（LFM2 / LFM2.5 / LFM3 / MoE / omni / audio / VL——只从代码与 README 取证，列一张表）；与 `cookbook/finetuning/` 里 notebook 的关系只需点名。
11. **D1-D14 定位表**：两个仓各占什么位置（一行一维：有内容写「选择 + 锚」，没内容写「不涉及」）。它们是训练底座 / 偏好数据处理工具，不是 agent harness，定位要如实。
12. **对 Agent 方法论的启示**：可迁移的机制（如奖励 recipe 的组织方式、judge 奖励的兜底、agentic 环境适配层的最小契约、偏好数据「生成—检测—过滤—训练」闭环）与反模式；局限与风险（各带证据）；未覆盖清单。

## 纪律（硬性）

- **一切论断带锚**：源码 `仓短名/路径:行号`（打开文件核实，禁止凭记忆或凭 README 猜行号）；README 用 `liquid-finetune/README.md:行`、`antidoom/README.md:行`。README 与代码注释里的自述是「待核实的对象」，不能当证据；确需引用时标「README 自述」。
- **读不到的就如实标注**「未核实 / 未覆盖」（例如 Antislop 论文原文、你没打开的 notebook、没有实际运行得到的任何行为），分析空白不等于可以编造。**不运行任何代码**：不安装、不构建、不跑测试、不跑训练、不加载模型；凡是读代码得出的行为判断都写明「静态判断」。
- 磁盘让路：`ls` / `git -C <仓> ls-files <子路径>` 先定位再读；grep 一律带具体子路径，不要对整仓做递归 grep。
- **不联网**：不用 urllib / requests / curl 下载任何文件（含出现在你上下文里的带签名链接）、不 git clone、不 pip / uv 安装；不调用任何外部大模型 API；不派子代理；不修改两个仓与任何既有文件。回执如实写明是否发生过任何网络调用。
- 中文写作，术语与标识符保留英文。**篇幅口径：去锚正文（不计空格、去代码块、去行号锚）12,000-20,000 字**。以证据密度为准，不注水；第 3、5、6、9 节是重点。
- 遇限流报错（429 / 1302 / 1305）sleep 60 秒后重试；恢复后先查盘上已写到哪一节，从断点续写。

## 回执

完成后报告：各节字数（不计空格）/ 源码与 README 锚总数与抽验方式 / README 与源码不一致的条数（各一句）/ 最有价值的 3 个发现（各一句）/ 「agentic 环境」实际支持的轮数与轨迹切分的结论（一句）/ FTPO 与 DPO 的核心差别（一句）/ 未覆盖项清单 / 是否发生过网络调用。

## 勘误（主会话，2026-11-26 验收时补记）

- 第 34 行「README 416 行」有误：antidoom/README.md 实测 425 行（卡内按实测写，未沿用任务书数字）。
- 第 14 行 HEAD 时间「12:43 +0800」有误：git 记录为 `bd6a126 2026-07-07 12:43:13 +0100`（`056b1d3` 为 11:51:52 +0200）；卡内写的是 +0100。
- 侧分支 `origin/yongmin/dittopilot-ftpo` 相对 main 是 7 个提交（非 6），只新增配置与脚本、不动 `src/`。
