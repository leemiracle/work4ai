# AI-Scientist（SakanaAI/AI-Scientist）新人上手指南

> 基线：git `1de1dbc`（2025-12-19，v2）。图谱口径：476 节点 / 1241 边 / 16 层 / 16 步导览。行号均相对仓根、基于该 commit 现场核实。

## 1. 仓库定位与一句话本质

**定位**。这是 SakanaAI 的 The AI Scientist（v2），README 自述为“首个全自动科研的完整系统”（README.md:L16），对应论文 arXiv 2408.06292（README.md:L9）。它面向的是“小规模、可脚本化的 ML 实验”：官方只在三个模板上做过论文级实验——NanoGPT、2D Diffusion、Grokking（README.md:L59）；社区贡献了另外 7 个（README.md:L301-L307）；加上轻量版 `nanoGPT_lite`，仓内一共 11 个模板目录。官方大规模实验的口径是每个基座模型在每个模板上约 50 个想法（README.md:L18），主入口的 `--num-ideas` 默认值同样是 50（launch_scientist.py:L82）。

**一句话本质**。它不是通用 agent 框架，而是一台“批量驱动器 + 四个阶段函数 + 一组实验模板”组成的流水线。驱动器 `do_idea`（launch_scientist.py:L154）把模板目录整份拷贝成 `results/<模板>/<时间戳>_<想法名>/`（launch_scientist.py:L171），然后依次做四件事：生成想法、让 aider 改写并运行实验脚本、让 aider 往 LaTeX 模板里填内容并编译、用一个大模型按 NeurIPS 评审表单打分。所有“科研能力”都压在两样东西里：提示词，以及模板目录里人与 LLM 共同读写的几个文件（`experiment.py`、`plot.py`、`prompt.json`、`seed_ideas.json`、`latex/template.tex`，README.md:L288-L292）。没有规划器、工具路由或记忆模块——那些是别的仓的事。

**规模感**。核心包 `ai_scientist/` 只有 5 个模块：模型门面 `llm.py`（351 行）加四个阶段模块（166 到 579 行不等）。命令行入口 2 个：`launch_scientist.py`（420 行）与开放式的 `experimental/launch_oe_scientist.py`（394 行）。模板 11 个目录。另有两个“给审稿人打分”的评测目录 `review_iclr_bench/` 与 `review_ai_scientist/`。图谱 476 个节点分布在 16 层，其中 16 层的 fileCount 合计 126（见第 2 节）。

**必须知道的三件事**。(1) 流水线会直接执行 LLM 写出来的 Python 代码，README 的 Caution 明确建议在容器化环境里运行（README.md:L31-L32）；仓内附带的社区镜像入口只有一行 `python launch_scientist.py "$@"`（experimental/Dockerfile:L86）。(2) 硬性环境是 Linux + NVIDIA GPU + LaTeX（README.md:L63）；启动前代码会检查 `pdflatex` 与 `chktex` 是否存在（launch_scientist.py:L109）。(3) 许可证要求对 AI 参与的稿件做强制披露（README.md:L395）。

## 2. 架构总览：……

图谱把这个仓分成 **16 层**。按依赖方向看，它们其实是五块拼图：

- **A. 入口与环境（L01、L14）**：根目录的说明、依赖清单、镜像定义，外加两个命令行入口。入口只做三件事——解析参数（launch_scientist.py:L29）、生成并筛选想法、把每个想法分派给 `do_idea`。
- **B. 模型门面（L02）**：`ai_scientist/llm.py`。四个阶段都只通过它调模型，别的模块不直接碰各家 SDK 的客户端对象。
- **C. 阶段引擎与评审语料（L03、L04）**：`ai_scientist/` 里除 `llm.py` 外的四个模块，一一对应“想法 → 实验 → 写作 → 评审”；评审用的 few-shot 样例单独成层。
- **D. 实验模板（L05–L13）**：每个模板是一个自带 `experiment.py`、`plot.py`、`prompt.json`、`seed_ideas.json`、`latex/template.tex` 的目录，是流水线的读写对象。L05 是 nanoGPT 系的数据准备脚本，L06–L12 是各领域模板本体，L13 是 TensoRF 模板的外围代码。
- **E. 评测工具（L15、L16）**：不参与流水线，而是反过来评估“LLM 审稿人”本身。

依赖方向基本单向：A 调用 C，C 调用 B；D 只被 C 当作数据读写——模板里的 `experiment.py` 是以子进程方式运行的（ai_scientist/perform_experiments.py:L39），不被任何模块 import。评测工具则反过来依赖阶段引擎：它用 `sys.path.append("../")` 复用评审函数（review_iclr_bench/iclr_analysis.py:L7）。

各层一句话（“文件数”是图谱该层的 fileCount，16 层合计 126）：

| 层 | 名称 | 文件数 | 一句话 | 入口锚点 |
|---|---|---|---|---|
| L01 | 仓库总览与运行环境 | 3 | README 给出定位、逐模板基线与运行方式；requirements.txt 是 15 个不钉版本的包；experimental/Dockerfile 是社区镜像定义 | requirements.txt:L3；experimental/Dockerfile:L60 |
| L02 | 模型门面 | 2 | 41 个模型名的白名单做参数校验，再按模型名子串分派到各供应商分支，并按供应商建客户端；`__init__.py` 是 0 字节包标记 | ai_scientist/llm.py:L13；ai_scientist/llm.py:L143；ai_scientist/llm.py:L317 |
| L03 | 流水线阶段引擎 | 4 | 四个模块四个阶段：生成想法（含查新）、驱动 aider 做实验、写 LaTeX 并编译、结构化评审 | ai_scientist/generate_ideas.py:L76；ai_scientist/perform_experiments.py:L116；ai_scientist/perform_writeup.py:L401；ai_scientist/perform_review.py:L126 |
| L04 | 评审 few-shot 语料 | 6 | 三组样例（132_automated_relational、attention、2_carpe_diem）各一份 .txt 论文正文与一份 .json 评审；取用顺序写死在评审模块里 | ai_scientist/perform_review.py:L310；ai_scientist/perform_review.py:L316 |
| L05 | 语言建模数据准备 | 4 | `data/` 下三个 prepare.py，把原始文本切成 train.bin 与 val.bin 供 nanoGPT 系模板读取 | data/enwik8/prepare.py:L64 |
| L06 | 语言建模模板 nanoGPT 系 | 14 | `nanoGPT` 与 `nanoGPT_lite` 两个模板各 7 个文件；两份 experiment.py 只差数据集与种子数 | templates/nanoGPT/experiment.py:L681；templates/nanoGPT_lite/experiment.py:L687 |
| L07 | Grokking 模板 | 6 | 在 x_div_y、x_minus_y、x_plus_y、permutation 四个数据集上观察泛化突现，每个数据集 3 个种子 | templates/grokking/experiment.py:L379；templates/grokking/experiment.py:L389 |
| L08 | 2D 扩散模板 | 8 | 在 circle、dino、line、moons 四个玩具数据集上训练扩散模型；另带 datasets.py 与 ema_pytorch.py | templates/2d_diffusion/experiment.py:L185 |
| L09 | 视觉与草图序列模板 | 13 | mobilenetV3 在 CIFAR-10 上训练文件内手写的 MobileNetV3-Small；sketch_rnn 用 EncoderRNN / DecoderRNN 学笔画序列 | templates/mobilenetV3/experiment.py:L317；templates/sketch_rnn/experiment.py:L91 |
| L10 | 科学计算模板 | 20 | MACE 调外部 `mace_run_train` 命令训练分子动力学势；seir 用 `odeint` 解传染病方程；earthquake-prediction 做二分类 | templates/MACE/experiment.py:L27；templates/seir/experiment.py:L40 |
| L11 | 探针转向模板 | 7 | probes 在 gpt-j-6b 上做激活加法实验；唯一自带 requirements.txt 的模板，且没有 ideas.json 与 LaTeX 模板 | templates/probes/experiment.py:L265 |
| L12 | TensoRF 场景表示与渲染 | 6 | TensoRF 官方代码的裁剪版：TensorVM、TensorVMSplit、TensorCP 三种分解都继承 TensorBase | templates/tensorf/models/tensoRF.py:L130 |
| L13 | TensoRF 模板外壳 | 17 | 重建的训练循环 experiment.py、参数定义 opt.py、五个数据集类与光线工具 | templates/tensorf/opt.py:L6；templates/tensorf/dataLoader/__init__.py:L7 |
| L14 | 命令行入口 | 2 | 主入口“先批量生成再筛选”；开放式变体“逐条现场生成” | launch_scientist.py:L29；experimental/launch_oe_scientist.py:L29 |
| L15 | ICLR 评审基准工具 | 2 | 用 AI 审稿人给 ICLR 论文打分并与 OpenReview 的人工决定比较 | review_iclr_bench/iclr_analysis.py:L27；review_iclr_bench/iclr_analysis.py:L99 |
| L16 | 自动评审评测与语料 | 12 | 10 篇由 PDF 解析回来的 AI 生成论文正文，加两个负责跑评审与出图的 notebook | review_ai_scientist/parsed_ai_papers/manual_papers/20240801_032548_layerwise_lr_grokking.txt:L16 |

两个容易误解的边界。其一，“模板”不是被 import 的库，而是被整份拷贝、再由 aider 就地修改的工作目录；所以模板里的 bug 会原样进入每个结果目录。其二，L15 与 L16 的评测结论（比如某种基座模型的评审与人工决定的一致率）衡量的是“LLM 审稿人”，不是 AI Scientist 生成的论文质量，两者不能混用。

## 3. 目录地图（对照图谱 L01-L16）

下面这棵树按目录列出，右侧标注它落在图谱的哪一层。“不在层内”表示图谱没有为它建文件节点。

```
ai-scientist/
├── launch_scientist.py              L14  主入口：批量生成想法 → 查新 → 逐个 do_idea
├── requirements.txt                 L01  15 个不钉版本的包（18 行 = 3 行注释 + 15 行包名）
├── README.md                        L01  安装、逐模板基线、运行方式、FAQ
├── PROGRESS.md / LICENSE / docs/    不在层内（docs/ 里只有 3 张图片）
├── ai_scientist/                    L02–L04
│   ├── llm.py                       L02  模型门面
│   ├── generate_ideas.py            L03  阶段一：生成想法、文献检索、查新
│   ├── perform_experiments.py       L03  阶段二：让 aider 改代码并运行
│   ├── perform_writeup.py           L03  阶段三：写 LaTeX、加引用、编译
│   ├── perform_review.py            L03  阶段四：评审、元评审、按评审改进
│   └── fewshot_examples/            L04  三组评审样例（目录下 9 个文件，图谱收 6 个）
├── experimental/
│   ├── launch_oe_scientist.py       L14  开放式变体入口
│   └── Dockerfile                   L01  社区镜像定义
├── data/                            L05  enwik8 / shakespeare_char / text8 各一份 prepare.py
├── templates/                       L06–L13  11 个模板目录
│   ├── nanoGPT/  nanoGPT_lite/      L06
│   ├── grokking/                    L07
│   ├── 2d_diffusion/                L08
│   ├── mobilenetV3/  sketch_rnn/    L09
│   ├── MACE/  seir/  earthquake-prediction/   L10
│   ├── probes/                      L11
│   └── tensorf/                     L12 = models/、renderer.py、utils.py；L13 = 其余
├── example_papers/                  不在层内：10 个示例结果目录 + 10 份 PDF
├── review_iclr_bench/               L15  只有 iclr_analysis.py 与一个 notebook 入图
└── review_ai_scientist/             L16  parsed_ai_papers/ 的 10 篇正文 + 2 个 notebook
```

**模板目录的通用骨架**。绝大多数模板由五件套组成：`experiment.py`（唯一参数 `--out_dir`，templates/nanoGPT/experiment.py:L681）、`plot.py`、`prompt.json`（角色设定与任务说明）、`seed_ideas.json`（人工种子想法）、`latex/template.tex`（10 个模板都在第 28 行把图路径指向上级目录，templates/nanoGPT/latex/template.tex:L28）。此外各模板按需带自己的附属文件：2d_diffusion 有 `datasets.py` 与 `ema_pytorch.py`；sketch_rnn 有 `utils.py`；tensorf 是一整个 TensoRF 代码树，参数在 `opt.py` 里用 configargparse 声明并以 `--config` 读入 `configs/base_config.txt`（templates/tensorf/opt.py:L6）；probes 最特殊——自带 `requirements.txt` 与 `antonyms.json`，却没有 `ideas.json` 也没有 `latex/`，`plot.py` 是 0 字节占位（实验入口见 templates/probes/experiment.py:L265）。自建模板时照这五件套写即可（README.md:L288-L292）。

**流水线运行后目录会怎么变**。这一点最容易让新人迷路，分三处看。

1. **模板目录本身会被写回**。`generate_ideas` 把生成的想法归档到 `templates/<模板>/ideas.json`（ai_scientist/generate_ideas.py:L171），查新结果也写回同一个文件。也就是说仓里被 git 跟踪的 `ideas.json` 是“上一次运行的归档”，不是手写配置；重跑会覆盖它，除非加 `--skip-idea-generation`。
2. **每个想法一份结果目录**。`do_idea` 在 `results/<模板>/` 下新建 `<时间戳>_<想法名>/`，并把模板目录整份拷进去（launch_scientist.py:L166-L171）。之后 aider 改的是这份拷贝里的 `experiment.py`、`plot.py`、`latex/template.tex`，模板本体不动。目录里会依次出现：`notes.txt`（标题、实验描述、基线结果）、`log.txt`（主入口的并行模式与开放式变体才把 stdout 重定向进来）、`<时间戳>_<想法名>_aider.txt`（aider 对话记录，launch_scientist.py:L199）、`run_N.py`（每次运行前的脚本快照，只用于留痕，ai_scientist/perform_experiments.py:L33）、`run_1/` 起最多到 `run_5/`、若干 `.png`、`<想法名>.pdf`、`review.txt`；开了 `--improvement` 还会多出 `<想法名>_improved.pdf` 与 `review_improved.txt`。
3. **基线 `run_0/` 不在 git 里**。`.gitignore` 忽略了 `templates/*/run_0/`（.gitignore:L172）和 `.aider*`（.gitignore:L164）。没有基线，`do_idea` 在第一步读 `run_0/final_info.json` 时就会失败（launch_scientist.py:L172）。

**评测目录的口径**。`review_iclr_bench/` 里入图的只有分析脚本与一个出图 notebook，真正的大块数据是 `iclr_parsed/`（1019 个解析后的论文文件）与 `ratings_subset.tsv`（表头加 500 行人工评分，9 列），脚本把评审结果对齐到 17 列的 `llm_cols` 上（review_iclr_bench/iclr_analysis.py:L99）。`review_ai_scientist/` 下 `diffusion/`、`grokking/`、`nanoGPT/` 各有 4 份按基座模型命名的评分 csv，评审对象是 `parsed_ai_papers/manual_papers/` 里的 10 篇 AI 生成论文。

## 4. 核心子系统

**4.1 模型门面 `ai_scientist/llm.py`（L02）**。全仓只有这一个文件直接接触各家 SDK，它做三件事。

- 白名单：`AVAILABLE_LLMS` 共 41 个模型名（ai_scientist/llm.py:L13-L62）——Claude 2 个、OpenAI 的 gpt / o1 / o3 系列 18 个、llama3.1-405b 1 个、bedrock 5 个、vertex_ai 5 个、deepseek 3 个、gemini 7 个。两个入口的 `--model` 都拿它当 `choices`（launch_scientist.py:L52），不在名单里的名字在命令行就被拒。
- 按模型名子串分派：`get_response_from_llm`（ai_scientist/llm.py:L143）是一串 if/elif——含 claude 走 `messages.create`（ai_scientist/llm.py:L167），含 gpt（ai_scientist/llm.py:L186），含 o1 或 o3（ai_scientist/llm.py:L202；此时系统提示被塞进 user 消息，温度写死 1，ai_scientist/llm.py:L210），llama（ai_scientist/llm.py:L217），deepseek-chat / deepseek-coder（ai_scientist/llm.py:L232），deepseek-reasoner（ai_scientist/llm.py:L247），gemini（ai_scientist/llm.py:L260）；都不匹配就抛 ValueError（ai_scientist/llm.py:L275）。`create_client`（ai_scientist/llm.py:L317）用同一套命名规则建客户端：gpt / o1 / o3 用 `openai.OpenAI()`（ai_scientist/llm.py:L331），deepseek 指向 DeepSeek 官方端点（ai_scientist/llm.py:L332），llama3.1-405b 走 OpenRouter（ai_scientist/llm.py:L338），gemini 走 Google 的 OpenAI 兼容端点（ai_scientist/llm.py:L344）。
- 批量与容错：`get_batch_responses_from_llm`（ai_scientist/llm.py:L67）只对含 gpt 的模型用原生 `n` 参数（ai_scientist/llm.py:L80），其余模型是循环串行调用（ai_scientist/llm.py:L115）——评审集成的耗时因模型而异。`extract_json_between_markers`（ai_scientist/llm.py:L289）先找 ```json 围栏（ai_scientist/llm.py:L291），找不到就退而取第一个 `{…}`（ai_scientist/llm.py:L296），再去掉控制字符（ai_scientist/llm.py:L308），都不行返回 None（ai_scientist/llm.py:L314）。两个入口函数都挂了 backoff，但只捕获 OpenAI 的两类异常（ai_scientist/llm.py:L66、ai_scientist/llm.py:L142）。

**4.2 想法生成与查新 `ai_scientist/generate_ideas.py`（L03）**。

- `generate_ideas` 的签名默认 `max_num_generations=20`、`num_reflections=5`（ai_scientist/generate_ideas.py:L76-L82）；主入口把 `--num-ideas` 传成前者（launch_scientist.py:L348），把常量 `NUM_REFLECTIONS = 3` 传成后者（launch_scientist.py:L22）。加了 `--skip-idea-generation` 就直接读已有的 ideas.json 返回（ai_scientist/generate_ideas.py:L84-L87）；否则读 `seed_ideas.json`、`experiment.py`、`prompt.json` 拼提示词（ai_scientist/generate_ideas.py:L99-L107），循环 `max_num_generations` 次（ai_scientist/generate_ideas.py:L112），每次是一轮生成加至多 `num_reflections - 1` 轮反思，模型说 "I am done" 就提前停（ai_scientist/generate_ideas.py:L138-L159）。解析失败的这一次直接跳过（ai_scientist/generate_ideas.py:L162-L164），所以 `--num-ideas 50` 的含义是“至多 50 次尝试”。每条想法是一段 JSON，字段为 Name、Title、Experiment、Interestingness、Feasibility、Novelty（ai_scientist/generate_ideas.py:L41-L46），结果写回模板目录的 ideas.json（ai_scientist/generate_ideas.py:L171）。
- `check_idea_novelty` 默认最多 10 轮（ai_scientist/generate_ideas.py:L405-L411）。对每条还没有 `novel` 键的想法（ai_scientist/generate_ideas.py:L420），先假定不新颖（ai_scientist/generate_ideas.py:L426），再让模型做多轮检索式循环：每轮给出一个检索式（ai_scientist/generate_ideas.py:L461），调 `search_for_papers` 取 10 篇（ai_scientist/generate_ideas.py:L462），把标题、作者、会议、年份、引用数、摘要拼回去喂给下一轮；只有模型说出 "decision made: novel" 才算通过（ai_scientist/generate_ideas.py:L448-L451）。最后把 `novel` 写回每条想法并落盘（ai_scientist/generate_ideas.py:L485-L490）。
- `search_for_papers`（ai_scientist/generate_ideas.py:L285）有两个引擎。Semantic Scholar 分支请求的字段带 `citationStyles`（ai_scientist/generate_ideas.py:L295），每次请求后睡 1 秒（ai_scientist/generate_ideas.py:L305）；OpenAlex 分支惰性 `import pyalex`（ai_scientist/generate_ideas.py:L312），返回的字典没有 `citationStyles`（ai_scientist/generate_ideas.py:L338-L345）。这个差异到写作阶段会变成坑（见第 8 节）。
- `generate_next_idea`（ai_scientist/generate_ideas.py:L178）是开放式变体用的单条版本：首轮只拿第一条人工种子当示例（ai_scientist/generate_ideas.py:L191-L196），之后每轮带着已有归档继续生成。

**4.3 实验执行 `ai_scientist/perform_experiments.py`（L03）**。这个模块不 import `ai_scientist` 里的任何东西，它只做两件事：让 aider 改代码，然后用子进程跑。

- `run_experiment(folder_name, run_num, timeout=7200)`（ai_scientist/perform_experiments.py:L30）：先把当前的 experiment.py 拷成 `run_N.py` 留痕（ai_scientist/perform_experiments.py:L33-L36），再在结果目录里跑 `python experiment.py --out_dir=run_N`（ai_scientist/perform_experiments.py:L39-L43）。失败时删掉本次 run 目录，把 stderr 截到末尾 1500 字符回喂给 aider（ai_scientist/perform_experiments.py:L52-L60）；成功时读 `run_N/final_info.json`，对每个顶层键取 `v["means"]`（ai_scientist/perform_experiments.py:L62-L64）。
- `run_plotting(folder_name, timeout=600)`（ai_scientist/perform_experiments.py:L88）跑 `python plot.py`（ai_scientist/perform_experiments.py:L91-L94）。
- `perform_experiments(idea, folder_name, coder, baseline_results)`（ai_scientist/perform_experiments.py:L116）由两个常量控制：`MAX_ITERS = 4` 是连续失败上限，`MAX_RUNS = 5` 是需要的成功运行数（ai_scientist/perform_experiments.py:L8-L9）。循环里先让 aider 改一版代码，它回 "ALL_COMPLETED" 就结束（ai_scientist/perform_experiments.py:L132-L133），否则跑一次实验；成功一次 run 加一并清零失败计数（ai_scientist/perform_experiments.py:L135-L137），连续 4 次失败则放弃并返回 False（ai_scientist/perform_experiments.py:L139-L141）。之后的 `while True` 循环反复调 `run_plotting`（ai_scientist/perform_experiments.py:L153），把绘图说明追加进 notes.txt 后返回 True（ai_scientist/perform_experiments.py:L159-L166）。

**4.4 写作 `ai_scientist/perform_writeup.py`（L03）**。

- `perform_writeup(idea, folder_name, coder, cite_client, cite_model, num_cite_rounds=20, engine="semanticscholar")`（ai_scientist/perform_writeup.py:L401-L403）：先让 aider 填 Title 与 Abstract（ai_scientist/perform_writeup.py:L416），再依次填 Introduction、Background、Method、Experimental Setup、Results、Conclusion 六节（ai_scientist/perform_writeup.py:L422-L429），每节配一份写作提示，提示表 `per_section_tips` 有 8 个键（ai_scientist/perform_writeup.py:L130）。随后是引用轮（ai_scientist/perform_writeup.py:L465-L481）：读当前草稿，调 `get_citation_aider_prompt` 拿一段 aider 提示，模型说不再需要引用就停（ai_scientist/perform_writeup.py:L471-L472）；否则把提示里用三个双引号包着的 BibTeX 抠出来（ai_scientist/perform_writeup.py:L475），直接插到 `\end{filecontents}` 之前（ai_scientist/perform_writeup.py:L477-L478），再让 aider 在正文里加引用（ai_scientist/perform_writeup.py:L481）。最后整体润色并调 `generate_latex` 出 PDF（ai_scientist/perform_writeup.py:L512）。
- `get_citation_aider_prompt(client, model, draft, current_round, total_rounds, engine)`（ai_scientist/perform_writeup.py:L296-L298）是两步 LLM：先让模型给检索式（ai_scientist/perform_writeup.py:L317）并调 `search_for_papers`（ai_scientist/perform_writeup.py:L318）；再让模型从结果里挑编号，按编号取 `citationStyles` 里的 bibtex（ai_scientist/perform_writeup.py:L369）。任何异常都被吞成“这一轮没有引用”（ai_scientist/perform_writeup.py:L319-L321、ai_scientist/perform_writeup.py:L374-L376）。
- `generate_latex(coder, folder_name, pdf_file, timeout=30, num_error_corrections=5)`（ai_scientist/perform_writeup.py:L15）在结果目录的 `latex/` 下工作（ai_scientist/perform_writeup.py:L17）。先做四道机械检查并让 aider 修：引用键是否都在 bib 里（ai_scientist/perform_writeup.py:L23）、`\includegraphics` 引用的图是否都在结果目录根下（ai_scientist/perform_writeup.py:L44-L51）、重复的图（ai_scientist/perform_writeup.py:L56-L63）、重复的 `\section`（ai_scientist/perform_writeup.py:L68-L75）；再用 chktex 报错循环修 LaTeX 语法（ai_scientist/perform_writeup.py:L78-L80）；最后调 `compile_latex`（ai_scientist/perform_writeup.py:L91）。
- `compile_latex(cwd, pdf_file, timeout=30)`（ai_scientist/perform_writeup.py:L94）依次跑 pdflatex、bibtex、pdflatex、pdflatex（ai_scientist/perform_writeup.py:L97-L102），然后把 template.pdf 移成目标文件名（ai_scientist/perform_writeup.py:L125）。

**4.5 评审 `ai_scientist/perform_review.py`（L03，语料在 L04）**。

- 提示词：基础系统提示（ai_scientist/perform_review.py:L13-L16）加一句“拿不准就给低分拒掉”是默认的负向版（ai_scientist/perform_review.py:L18-L21、ai_scientist/perform_review.py:L136），另一版是“拿不准就接收”（ai_scientist/perform_review.py:L22-L25）。输出格式由 `template_instructions` 规定，评审 JSON 有 16 个字段（ai_scientist/perform_review.py:L44-L59），其中 9 个是数值分：7 个 1–4 分、Overall 1–10、Confidence 1–5（ai_scientist/perform_review.py:L177-L187）。
- `perform_review` 的默认值是 1 轮反思、1 个 few-shot 样例、1 份评审、温度 0.75（ai_scientist/perform_review.py:L126-L138）。它先把 few-shot 样例与论文正文拼进提示（ai_scientist/perform_review.py:L139-L149）。集成数大于 1 时（ai_scientist/perform_review.py:L151-L162），一次要 N 份评审，温度写死 0.75（ai_scientist/perform_review.py:L160）；逐份解析、丢掉解析失败的（ai_scientist/perform_review.py:L163-L169）；再让一个“领域主席”把 N 份评审汇总成一份元评审（ai_scientist/perform_review.py:L170；提示词在 ai_scientist/perform_review.py:L355，函数在 ai_scientist/perform_review.py:L361-L383），元评审失败就退回第一份有效评审（ai_scientist/perform_review.py:L173-L174）；然后把 9 个数值分替换成各份评审的均值（ai_scientist/perform_review.py:L177-L192）。集成数等于 1 时就是单次调用（ai_scientist/perform_review.py:L210-L220）。最后做 `num_reflections - 1` 轮反思（ai_scientist/perform_review.py:L222-L238），这一段用的才是参数里的 `temperature`（ai_scientist/perform_review.py:L231）。
- `load_paper(pdf_path, num_pages=None, min_size=100)`（ai_scientist/perform_review.py:L267-L298）把 PDF 转成文本，三级回退：pymupdf4llm 转 markdown（ai_scientist/perform_review.py:L270），失败退到 pymupdf 逐页取文本（ai_scientist/perform_review.py:L278-L287），再失败退到 pypdf（ai_scientist/perform_review.py:L289-L296）；文本不足 100 字符视为失败。
- few-shot 语料：三组样例的顺序是 132_automated_relational、attention、2_carpe_diem（ai_scientist/perform_review.py:L310-L320），`get_review_fewshot_examples` 默认只取第一组（ai_scientist/perform_review.py:L323、ai_scientist/perform_review.py:L328-L330）；论文正文优先读已解析好的 `.txt`（ai_scientist/perform_review.py:L331-L336）。
- `perform_improvement(review, coder)`（ai_scientist/perform_review.py:L386-L394）把评审 JSON 包进提示词，让 aider 据此改稿。

## 5. 关键数据流：一个想法从生成到论文到审稿的生命周期

以 README 的示例命令 `python launch_scientist.py --model "gpt-4o-2024-05-13" --experiment nanoGPT_lite --num-ideas 2`（README.md:L242）为例，一个想法从出现到被审稿要经过九步。每一步都标出读什么、写什么。

1. **启动**。`__main__` 块解析参数（launch_scientist.py:L322），把并行数压到不超过可用 GPU 数（launch_scientist.py:L325-L330）；`--writeup` 是 latex 时检查 `pdflatex` 与 `chktex`，缺了直接退出（launch_scientist.py:L335-L336）；再按 `--model` 建客户端（launch_scientist.py:L339）。读：命令行与环境变量里的 API key。写：无。
2. **生成想法**。`generate_ideas` 读模板的 `seed_ideas.json`、`experiment.py`、`prompt.json`（launch_scientist.py:L343-L350）。写：`templates/<模板>/ideas.json`。
3. **查新与筛选**。除非加 `--skip-novelty-check`，否则调 `check_idea_novelty`（launch_scientist.py:L351-L358），结果写回 ideas.json（launch_scientist.py:L360-L361）；随后只保留 `novel` 为真的想法（launch_scientist.py:L363）。筛选依据是文献库的实时检索，同一批想法隔天重跑，保留集合可能不同。
4. **分派**。`--parallel` 大于 0 时把想法放进队列（launch_scientist.py:L368-L370），GPU 按下标轮转（launch_scientist.py:L374），每启动一个进程睡 150 秒（launch_scientist.py:L390），想法发完后用 `None` 哨兵通知进程退出（launch_scientist.py:L394-L395）；等于 0 时串行逐个调 `do_idea`（launch_scientist.py:L401-L419）。
5. **建结果目录并取基线**。`do_idea` 新建 `results/<模板>/<时间戳>_<想法名>/`，把模板整份拷进去（launch_scientist.py:L166-L171），读模板的 `run_0/final_info.json` 并取 `means` 作基线（launch_scientist.py:L172-L176），再把标题、实验描述、基线结果写进 `notes.txt`（launch_scientist.py:L180-L185）。
6. **做实验**。交给 aider 的可编辑文件是 experiment.py、plot.py、notes.txt（launch_scientist.py:L197），以 diff 模式工作且不依赖 git（launch_scientist.py:L209-L216）。`perform_experiments` 反复“让 aider 改 → 跑 `python experiment.py --out_dir=run_N` → 把结果或报错回喂”（ai_scientist/perform_experiments.py:L39-L43、ai_scientist/perform_experiments.py:L62-L64）。模板脚本在自己的 `run_N/` 下写 `final_info.json` 与 `all_results.npy`（templates/nanoGPT/experiment.py:L716-L720），随后跑 `plot.py` 出图（ai_scientist/perform_experiments.py:L91-L94）。写：结果目录。
7. **写论文**。换一组可编辑文件——experiment.py、`latex/template.tex`、notes.txt——重建 aider 会话（launch_scientist.py:L236-L252），调 `perform_writeup`（launch_scientist.py:L254）。读：notes.txt、experiment.py、结果图、文献库。写：`latex/template.tex` 与 `<想法名>.pdf`（ai_scientist/perform_writeup.py:L512）。
8. **评审**。`load_paper` 把 PDF 转回文本（launch_scientist.py:L267），调 `perform_review`：评审模型写死为 gpt-4o-2024-05-13，5 轮反思、1 个 few-shot 样例、5 份集成、温度 0.1（launch_scientist.py:L268-L276）。写：`review.txt`（launch_scientist.py:L278-L279）。
9. **按评审改进（可选）**。加了 `--improvement` 才走：`perform_improvement` 让 aider 改稿（launch_scientist.py:L289），重新编译成 `<想法名>_improved.pdf`（launch_scientist.py:L290-L292），再评审一次并写 `review_improved.txt`（launch_scientist.py:L304-L305）。最后返回 True（launch_scientist.py:L309）。任何一步抛异常都只打印并返回 False（launch_scientist.py:L310-L312），不会中断其他想法。

**终态**。一个走完的想法会留下：被 aider 改过的 experiment.py 与 plot.py、若干 `run_N/` 目录、图、notes.txt、aider 对话记录、`<想法名>.pdf`、review.txt。失败的想法留下半成品目录，不会被清理；因为目录名带秒级时间戳，重跑一般不会撞名（撞名会被断言拦下，launch_scientist.py:L169）。

**并行的语义**。并行是“每个想法独占一个进程”，不是“一个想法内部并行”：`do_idea` 内部完全串行，aider 会话每个想法建两次（实验一次、写作一次）。进程通过环境变量 `CUDA_VISIBLE_DEVICES` 认领 GPU（launch_scientist.py:L133），取到哨兵前一直循环领活。

**开放式变体的差别**。`experimental/launch_oe_scientist.py` 不预先批量生成：每轮现场调 `generate_next_idea` 生成一条（experimental/launch_oe_scientist.py:L361-L367），查新之后不按 `novel` 筛选，直接取归档的最后一条去做（experimental/launch_oe_scientist.py:L368-L374），做完把评审的 Overall 分写回想法的 `Score` 字段（experimental/launch_oe_scientist.py:L390），供下一轮生成时参考。它的命令行只有 7 个旗标，没有 `--engine`，也没有两个 `--skip-*`（experimental/launch_oe_scientist.py:L33-L75）。

## 6. 设计决策与取舍

（待填）

## 7. 新人上手路径（tour 择要）

（待填）

## 8. 常见坑与勘误

（待填）
