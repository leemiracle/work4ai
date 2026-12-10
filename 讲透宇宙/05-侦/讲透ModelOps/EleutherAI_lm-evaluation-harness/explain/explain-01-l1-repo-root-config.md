# explain-01 · 仓根配置与说明文档（图谱层 1，9 文件）

## 角色定位

这一层是仓库的「门牌与工具链」：没有一个 Python 运行时模块，但每个新人和每条 CI 流水线都从这里出发。九个文件分四类——总入口文档 `README.md`（925 行，`README.md:925`）；包定义与依赖 `pyproject.toml`；代码质量工具链 `.pre-commit-config.yaml`＋codespell 忽略词表 `ignore.txt`；杂项元数据 `CITATION.bib`（引用条目）、`CODEOWNERS`（评审归属）、`LICENSE.md`（MIT，21 行，`LICENSE.md:21` 末行）、`MANIFEST.in`（sdist 清单）、`pile_statistics.json`（Pile 语料统计快照，是层 11 离线清洗流水线的输入数据）。understand 图谱把它单独立层（层 1，9 文件），是因为这些文件之间的「引用关系」不是 import 而是工具链约定：pre-commit 钩子读 `pyproject.toml` 的 ruff 配置、codespell 读 `ignore.txt`、setup 读 `MANIFEST.in`。

## 内部结构

- **README.md（925 行、49 个各级标题）**：骨架是 `README.md:7`（标题）→ `README.md:20`（最新消息）→ `README.md:42`（Overview：60+ 基准、多后端形态、Open LLM Leaderboard 后端）→ `README.md:59`（Install）→ `README.md:99`（Basic Usage）。Basic Usage 下的四份指南表在 `README.md:105`-`README.md:108`（CLI Reference／Configuration Guide／Python API／Task Guide，均指向 `docs/`——未入图）；随后十一节按后端的快速开始从 `README.md:118`（transformers）排到 `README.md:644`，vLLM 在 `README.md:456`。进阶内容集中在后段：Advanced Usage Tips `README.md:679`（`--model_args` 直通 `AutoModel` 构造器、PEFT 用法）、任务名通配符 `README.md:716`（`lambada_openai_mt_*`）、结果保存与缓存 `README.md:718`、引用段 `README.md:912`。
- **pyproject.toml（186 行）**：`pyproject.toml:7` 钉版本 `0.4.14.dev0`；`pyproject.toml:20`-`pyproject.toml:35` 十四个核心依赖（datasets/numpy/evaluate/jinja2/pytablewriter/rouge-score/sacrebleu/scikit-learn/sqlitedict/dill/word2number/more_itertools/typing_extensions/tqdm），模型后端与任务族全部下沉到约 31 组可选依赖；`pyproject.toml:41`-`pyproject.toml:42` 的 `[tool.setuptools.package-data]` 把 `**/*.yaml` 与 `tasks/**/*` 打进 wheel——任务 YAML 是运行时数据，漏打即任务全丢；`pyproject.toml:45`-`pyproject.toml:46` 定义 `lm-eval` 与 `lm_eval` 双控制台入口，同指 `lm_eval/__main__.py:5` 的 `cli_evaluate`。
- **.pre-commit-config.yaml（53 行）**：四个 hook 仓——`.pre-commit-config.yaml:4` pre-commit-hooks（`.pre-commit-config.yaml:7` check-added-large-files、`.pre-commit-config.yaml:8` check-ast）、`.pre-commit-config.yaml:29` ruff-pre-commit v0.16.3（`.pre-commit-config.yaml:33` ruff-check --fix＋`.pre-commit-config.yaml:36` ruff-format）、`.pre-commit-config.yaml:37` codespell v2.4.3（`.pre-commit-config.yaml:41` 起用 exclude 正则排除生成文件）、`.pre-commit-config.yaml:48` pymarkdown（`.pre-commit-config.yaml:52` 明确排除 `lm_eval/tasks/.*` 与 `docs/footguns.md`）。
- **ignore.txt（8 行）**：codespell 忽略词表，`ignore.txt:1` ROUGE/rouge（指标名）、`ignore.txt:8` extraversion（BIG5 术语）——都是「拼写像错但语义正确」的评测术语。
- **pile_statistics.json（37 行）**：`pile_statistics.json:3` Document Count 210607728、`pile_statistics.json:4` Total Pile Characters 421215456、`pile_statistics.json:5` 起 File Start Offsets 数组（30 个分片起始字节偏移）。
- **CITATION.bib（10 行）**：`CITATION.bib:1` `@misc{eval-harness}`，作者 24 人，`CITATION.bib:3` 标题 "A framework for few-shot language model evaluation"，`CITATION.bib:7` version v0.4.0、`CITATION.bib:8` DOI 10.5281/zenodo.10256836——注意 bib 钉的是 v0.4.0 而本仓代码版本是 0.4.14.dev0，引用时以 bib 为准。

## 外部连接

- **pyproject.toml → 运行时**：双入口指向 `lm_eval/__main__.py:5`；package-data 规则保证 `lm_eval/tasks/`（目录行走发现任务，见 explain-11）能随包分发。
- **pile_statistics.json → 层 11 清洗流水线**：`scripts/clean_training_data/generate_13_grams.py:122` 用 `json.load` 读它，`scripts/clean_training_data/generate_13_grams.py:123` 取 Document Count、`scripts/clean_training_data/generate_13_grams.py:124` 取 File Start Offsets 做分片均分；`scripts/clean_training_data/investigate_pile.py:80` 同样以它为统计基准。这是层 1 唯一一份数据文件，也是层 11 的地面真值。
- **README.md → 文档树**：指南表链接 `docs/`（未入图）与任务总目录 `lm_eval/tasks/README.md`（`lm_eval/tasks/README.md:215` 起有 Multimodal Tasks 节）。
- **CODEOWNERS 第 1 行**：`* @baberabb @0xSMT`——全仓默认评审人只有两位，PR 评审面较窄是社区现状。
- **.pre-commit-config.yaml → pyproject.toml**：ruff/pymarkdown 的细则都收在 `pyproject.toml` 的 `[tool.*]` 段（图内 config 边）。

## 数据流

这一层自身无运行时数据流，但站在两条流的端点：①**安装流**：`pip install -e .` → 读 `pyproject.toml:20`-`pyproject.toml:35` 装内核 → 按 `pyproject.toml:41`-`pyproject.toml:42` 打包任务 YAML → `lm-eval` 命令经 `pyproject.toml:45` 入口进入 `lm_eval/__main__.py:5`；②**离线清洗流**：Pile 原始语料 → `pile_statistics.json` 提供文档数与分片偏移 → `scripts/clean_training_data/generate_13_grams.py:122` 产出 13-gram 桶 →（后续经 sort/打包，见 explain-09）。CI 侧则是一条「提交流」：git commit → pre-commit 四钩子（`.pre-commit-config.yaml:4`-`.pre-commit-config.yaml:48`）依次做体量/AST/lint/拼写/Markdown 检查，codespell 查表 `ignore.txt:1`。

## 设计决策

- **内核极简＋后端全可选**：十四核心依赖里没有 torch/transformers——HF 系、vLLM、远端 API 全部进 optional-dependencies，`README.md:59` 的安装矩阵与此呼应。代价是「装了内核但没装后端」的报错要靠各后端自己的 ImportError 提示兜底。
- **双控制台入口**（`pyproject.toml:45`-`pyproject.toml:46`）：`lm-eval`（带连字符，官方推荐）与 `lm_eval`（合法 Python 标识符，防 shell 转义问题）并存，都指向同一个函数。
- **任务 YAML 是数据不是代码**：`pyproject.toml:41`-`pyproject.toml:42` 显式声明 package-data，任务发现走目录行走（`lm_eval/tasks/manager.py:37`）而非打包注册——新增任务零代码改动。
- **pymarkdown 排除任务目录**（`.pre-commit-config.yaml:52`）：`lm_eval/tasks/` 下几百份 README 是机器生成/社区贡献混合体，Markdown lint 只管主干文档，务实。
- **统计快照进仓**（`pile_statistics.json:3`）：Pile 语料本身不在仓里，但清洗脚本需要它的规模与偏移做确定性分片——用 37 行 JSON 替代「跑的时候再统计一遍 2.1 亿文档」。

## 新人提示

先读 `README.md:42` Overview 与 `README.md:99` Basic Usage，再按自己用的后端跳到对应快速开始节（如 vLLM `README.md:456`）；四份指南（`README.md:105`-`README.md:108`）是进阶阅读的导航页。装环境时注意可选依赖组名（`pip install -e .[vllm]`）。改 Markdown 前先本地跑 `pre-commit run --all-files`——pymarkdown 对表格格式很挑剔，且 `lm_eval/tasks/` 被排除在检查外（`.pre-commit-config.yaml:52`），别期待它帮你查任务 README。引用本仓写论文用 `CITATION.bib:1` 的条目（版本号 v0.4.0 与代码 0.4.14.dev0 不同步是有意为之的发布口径）。若参与层 11 数据清洗线，`pile_statistics.json:5` 的偏移数组是分片的唯一依据，改动它会破坏与既有 13-gram 桶的对齐。另外 `MANIFEST.in:1` 只有一条 `recursive-include tests`——sdist 与 wheel 的内容主要由 `pyproject.toml` 决定，两者分工要分清。
