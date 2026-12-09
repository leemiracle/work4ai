# explain-01 · 根目录工程配置、数据登记、依赖与 Docker（图谱层 1＋层 16）

> 覆盖 16＋49＝65 个文件级节点：仓库门面（README 双语、pyproject、Makefile、pre-commit、.github 模板）＋数据资产（data/）＋依赖清单（requirements/ 27 件）＋Docker 四套。这些是「config/document 节点为主」的一层——本文的重点是写清**每个配置项在代码里的消费者**。

## 1. 角色定位

这一层是仓库的**门面与输入侧**：所有训练/推理行为的第一份声明都在这里——README 告诉你能做什么，`data/dataset_info.json` 声明用什么数据，`requirements/` 声明跑起来需要什么，`docker/` 声明在哪跑。它们本身不含逻辑，但每一项都有代码侧的对应消费者；理解「配置→消费者」的映射，是从这层毕业的标志。

## 2. 内部结构

**门面四件**：`README.md`（1,018 行）与 `README_zh.md`（1,019 行）双语对读。README 章节地图（`grep -n '^## '` 现取）：Features `README.md:104`、Changelog `README.md:145`（最新条目在第 147 行附近：Megatron-core 训练后端与 mcore_adapter 适配、OFT/OFTv2 微调支持）、Supported Models `README.md:286`、Supported Training Approaches `README.md:368`、Provided Datasets `README.md:384`、Requirement `README.md:491`、Getting Started `README.md:525`、License `README.md:994`、Citation `README.md:1000`。训练方法表英文版 `README.md:370` 有 Full/Freeze/LoRA/QLoRA/OFT/QOFT 六列，中文版 `README_zh.md:371` 只有四列（缺 OFT/QOFT，勘误见第 5 节）；快速开始三命令在 `README.md:699-701`（train/chat/export 各一条，全用 `examples/train_lora/qwen3_lora_sft.yaml` 系配置）；vLLM 起 OpenAI 风格 API 的命令在 `README.md:834`。`pyproject.toml`（149 行）：`requires-python >=3.11.0`（`pyproject.toml:11`）、console scripts `llamafactory-cli`/`lmf` 双名同指 `llamafactory.cli:main`（`pyproject.toml:78-80`）、wheel 只打包 `src/llamafactory`（`pyproject.toml:86-87`）、版本动态取自 `src/llamafactory/extras/env.py` 的 `VERSION`（`pyproject.toml:89-91`，当前值 `0.9.6.dev0`，见 `src/llamafactory/extras/env.py:22`）、ruff 配置 target py311＋line-length 119（`pyproject.toml:93-95`）。`Makefile`（31 行）六目标：build（`Makefile:12`）/commit（`Makefile:15`）/license（`Makefile:19`）/quality（`Makefile:22`）/style（`Makefile:26`）/test（`Makefile:30`），作用域 `check_dirs := scripts src tests tests_v1`（`Makefile:3`）。`MANIFEST.in` 只有一行 `include LICENSE`（`MANIFEST.in:1`）。

**质量门**：`.pre-commit-config.yaml`（28 行）三段 repo——pre-commit-hooks v6.0.0（`:2`）、pyupgrade v3.20.0（`:17`，参数 `--py39-plus`）、ruff-pre-commit v0.15.5（`:23`，与 `Makefile:5` 钉的 `ruff_version := 0.15.5` 同源）。

**.github 七件**：`CONTRIBUTING.md`（67 行）、`CODE_OF_CONDUCT.md`（128 行）、`PULL_REQUEST_TEMPLATE.md`（8 行）、`SECURITY.md`（7 行）、`.github/copilot-instructions.md`（180 行，给 GitHub Copilot 的仓库指引，`.github/copilot-instructions.md:14` 写明 `USE_V1` 切换双架构、`:16-20` 给出两代文件分层），以及两个 **0 字节空文件** `.github/instructions-v0.md` 与 `.github/instructions-v1.md`（`wc -c` 实测均为 0）。`CLAUDE.md` 是软链（`ls -la` 实测 `CLAUDE.md -> .ai/CLAUDE.md`），真身 `.ai/CLAUDE.md`（105 行）是给 Claude Code 的协作指引：`.ai/CLAUDE.md:5` 起 Commands 节列 make 五目标、`:41` 起 Entry Points 节钉 CLI 入口、`:47` 起 Training Flow 节画 v0 训练流、`:61` 起列四个 dataclass、`:67` 起八行模块表、`:93` 起 Testing 节强调 `WANDB_DISABLED=true`。

**数据资产**：`data/` 目录 26 个文件。`data/dataset_info.json`（753 行）顶层 **105 个**数据集条目（`python -c "len(json.load(...))"` 实测），首条 `gs1_demo`（`formatting: gs1`，指向本地 `gs1_demo.jsonl`）；字段频次现算：`hf_hub_url` 89、`columns` 62、`formatting` 39、`ms_hub_url` 37、`file_name` 15、`tags` 15、`ranking` 12、`subset` 7、`split` 4、`om_hub_url` 2、`folder` 1；`formatting` 取值只有 sharegpt（38 条）与 gs1（1 条）两种显式写法，其余条目走默认 alpaca。最简条目只带 `file_name`（如 `identity`），偏好数据条目带 `ranking: true`＋`formatting: sharegpt`＋`columns` 映射（如 `dpo_en_demo`）。格式规范在 `data/README.md`（475 行）：第 1 行就声明自定义数据集必须先在 `dataset_info.json` 登记、训练时用 `dataset:` 引用；`data/README.md:3` 写明 `dataset_dir` 默认 `./data`；`data/README.md:9` 列数据源字段优先级（hf_hub_url 最先，指定则忽略 script_url/file_name/cloud_file_name）；`data/README.md:14` `formatting` 默认 alpaca、可选 `{alpaca, sharegpt}`；`data/README.md:20` 起 `columns` 的 13 个列名映射（prompt 默认 instruction、query 默认 input、response 默认 output、messages 默认 conversations）。三大格式章：Alpaca 自 `data/README.md:47`、Sharegpt 自 `:168`、OpenAI 格式自 `:433`。另有 `data/README_zh.md` 中文版与三个 v1 demo 样例：`data/v1_sft_demo.yaml`（9 行，两条目各带 `path/source/converter` 键，`alpaca_en_demo` 条目多一个 `size: 500` 截断采样）、`data/v1_dpo_demo.yaml`、`data/v1_multimodal_demo.yaml`——v1 侧数据描述从「JSON 注册表」换成「YAML 条目」，键名也随之改为 path/source/converter。

**依赖 27 件**（`requirements/` 全目录实测 27 个 .txt）：核心区间的有 `requirements/deepspeed.txt:1` 的 `deepspeed>=0.10.0,<=0.18.4`、`requirements/vllm.txt:1` 的 `vllm>=0.4.3,<0.29.0`、`requirements/gs1.txt` 的 `pydantic>=2.8,<3` 与 `pillow>=11,<13`（另有四条 `==` 钉版：`torch==2.9.1`、`torchvision==0.24.1`、`transformers==5.3.0`、`typesafe-sdk==0.7.0`）——所以「vllm.txt 是唯一区间式约束」不成立。硬件专项：`requirements/npu.txt`（`torch==2.10.0`）、`requirements/xpu.txt`（`torch==2.13.0+xpu`）、`requirements/triton_ascend.txt`（带 `--extra-index-url` 指向 triton-ascend 源）。

**Docker 四套 16 文件**：`docker/docker-cuda/`（Dockerfile＋Dockerfile.base＋Dockerfile.mbridge＋Dockerfile.megatron＋README＋compose 共 6 件；主 Dockerfile 在 `docker/docker-cuda/Dockerfile:35-36` 安装本仓＋metrics＋deepspeed 两份 requirements；`docker/docker-cuda/Dockerfile.megatron:3` 基底换 `nvcr.io/nvidia/pytorch:25.06-py3`；`Dockerfile.mbridge` 头注释自述镜像 Megatron Bridge 运行时：Python 3.12、PyTorch 2.12.1+cu126、megatron-core 0.18、megatron-bridge 0.5）、`docker/docker-npu/`（5 件，含 OVERVIEW 双语与 supported_tags）、`docker/docker-rocm/`（2 件）、`docker/docker-xpu/`（3 件，README 206 行——七个二级节（Image Details → Prerequisites → Usage → Build arguments → Design notes → Troubleshooting → Additional Notes），第 111 行起 Design notes、其中第 115 行的 Pinned torch stack 讲钉版 torch 栈，第 151 行起的长段解释 deepspeed XPU 特例（第 156 行给出钉版安装命令））。

## 3. 外部连接

- `README.md` 的三命令分别消费 `examples/train_lora/qwen3_lora_sft.yaml`、`examples/inference/qwen3_lora_sft.yaml`、`examples/merge_lora/qwen3_lora_sft.yaml`（层 15）；`README.md:834` 消费 `examples/inference/qwen3.yaml`。
- `Makefile:30` 的 test 目标跑 `tests/ tests_v1/`（两目录未入图谱）；`Makefile:19` 的 license 目标跑 `tests/check_license.py`。
- `requirements/metrics.txt`（首行 `nltk`）与 `requirements/deepspeed.txt` 被 `docker/docker-cuda/Dockerfile:36` 一起安装；`docker/docker-npu/Dockerfile:37-42` 先卸载 torch 三件套，再依次装 `requirements/npu.txt`、`requirements/triton_ascend.txt`、`requirements/deepspeed.txt`、`requirements/fsdpturbo.txt`（Dockerfile 第 38–41 行，末项带 `--no-deps`），最后钉 `transformers==5.8.0`（第 42 行）。
- `data/dataset_info.json` 被代码侧 `src/llamafactory/extras/constants.py` 的 `DATA_CONFIG = "dataset_info.json"` 常量引用（v0 数据加载的文件名基准）。
- `.github/copilot-instructions.md:17` 写的 v0 分层 `api, webui > chat, eval, train > data, model > hparams > extras` 与 `.ai/CLAUDE.md` 一致——两份 AI 协作指引同源。

## 4. 数据流

一条数据集条目的旅程：写在 `data/dataset_info.json`（或 `dataset_dir` 指定的其它注册表）→ 训练 YAML 里 `dataset: identity,alpaca_en_demo` 引用 → v0 由 `src/llamafactory/data/loader.py` 的 `_load_single_dataset`（`src/llamafactory/data/loader.py:51`）按条目的 `hf_hub_url`/`ms_hub_url`/`file_name` 等字段五分支取数（优先级见 `data/README.md:9` 起）；v1 由 `src/llamafactory/v1/core/data_engine.py:70` 的 `_get_dataset_info` 解析 `data/v1_sft_demo.yaml` 这类 YAML 描述（`path/source/converter/size/weight` 键）。`.env.local`（45 行 36 个空值变量）**不在这条流上**：`.env.local:1` 注释自陈 "actually we do not support .env, just for reference"，且 `src/` 下 grep 零引用——它是给人抄的环境变量清单，按用途分组：api 组（`.env.local:3-9`，`API_HOST`/`API_PORT`/`MAX_CONCURRENT` 等）、通用组（`.env.local:11-21`，含 `USE_MODELSCOPE_HUB`/`USE_RAY`/`USE_KT`/`RECORD_VRAM`/`OPTIM_TORCH`）、torchrun 组（`.env.local:23-28`，`FORCE_TORCHRUN`/`MASTER_ADDR`/`NNODES`）、wandb 组（`.env.local:30-32`，`WANDB_DISABLED` 等）、Gradio 组（`.env.local:34-38`）、backend／setup／reserved 三小段（`.env.local:40-45`，`USE_MCA`／`ENABLE_SHORT_CONSOLE`／`LLAMABOARD_ENABLED`）。其中真正被代码消费的例子：`API_HOST`/`API_PORT` 由 `src/api.py:26-27` 的 `os.getenv` 读取、`USE_V1` 由 `src/llamafactory/cli.py:19` 判断。

## 5. 设计决策

- **双语 README 分叉是真实存在的**：`README.md:370` 六列 vs `README_zh.md:371` 四列——中文表漏 OFT/QOFT 两列。引用支持面时以英文表为准（LF-H 验收记录钉过同一条）。
- **依赖按功能拆 27 份**而不是一个大文件：装什么取决于你用什么后端（vllm/deepspeed/gs1/npu/xpu…），Dockerfile 们各自取所需（见第 3 节）；`requirements/gs1.txt` 为了 GS1 决策线钉了整套精确版本栈，与主依赖解耦。
- **XPU 镜像的 deepspeed 特例**：`requirements/deepspeed.txt:1` 上限 `<=0.18.4` 是给共享线的，但 `docker/docker-xpu/README.md` 的 Design notes 明说 XPU 镜像内另行钉 `deepspeed==0.19.6`（旧区间版本在 XPU 上 import 失败）——同一依赖在不同硬件镜像里版本口径不同。
- **两个 0 字节的 `instructions-v0.md`/`instructions-v1.md`**：文件存在但内容为空，不要在文档里引用它们的「内容」。
- `Makefile:7-10` 用 `$(shell command -v uv ...)` 在 uv 与裸 python 工具链之间自动切换——CI 与本地共用一套目标。

## 6. 新人提示

- 先读 `data/README.md:1-45` 的字段模板再写自己的第一条 `dataset_info.json` 条目；`columns` 映射（`data/README.md:20` 起）是 alpaca/sharegpt 格式对齐的关键，默认列名（prompt=instruction、query=input、response=output）记不住就回来查。
- 查「某个可选功能要装什么」直接进 `requirements/` 对号入座（27 个文件名即功能名）；判断版本兼容看区间式约束的那三份（deepspeed/vllm/gs1）。
- 跑 `make quality` 前确认 ruff 版本对上 `Makefile:5`（0.15.5），否则 line-length 119 的格式判定可能漂移。
- Docker 起步选 `docker/docker-cuda/README.md`；异构硬件（NPU/XPU）先读各自 OVERVIEW/README 的 Prerequisites——XPU 那份 206 行里 BIOS 开 Resizable BAR 这类宿主要求写在前面，漏了会浪费一下午。
- 引用 README 数据时给行号锚并注明英文/中文版：两份不是逐行镜像（1,018 vs 1,019 行）。
