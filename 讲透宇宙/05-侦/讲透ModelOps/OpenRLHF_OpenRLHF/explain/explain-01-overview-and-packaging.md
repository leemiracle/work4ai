# explain-01 · 项目总览与打包（图谱层「项目总览与打包」）

覆盖文件：`README.md`（864 行）、`AGENTS.md`（31 行）、`CONTRIBUTING.md`（7 行，末行无换行）、`pyproject.toml`（56 行）、`setup.py`（92 行）、`version.txt`（1 行）、`requirements.txt`（29 行）、`.pre-commit-config.yaml`（38 行）、`openrlhf/__init__.py`（0 字节）。

## 1 角色定位

这一层是仓库的「门面＋地基」：README.md 是 864 行的主文档，承载 Ray+vLLM+DeepSpeed 三支柱架构说明、全部训练命令与性能调优表；setup.py 是**包元数据唯一所在**（pyproject.toml 只有 build-system）；版本号与依赖的单一事实源分别是 `version.txt:1`（单行 `0.11.3`）与 `requirements.txt`。AGENTS.md 定 AI 协作开发的硬规约，`.pre-commit-config.yaml` 配四组格式化钩子。`openrlhf/__init__.py` 是 0 字节空文件——消费方一律深层导入（`from openrlhf.models import Actor`），`import openrlhf` 零副作用。

对外定位一句话（README.md:31）：**首个**把 Ray + vLLM 分布式架构与统一 agent 范式结合的高性能、生产级开源 RLHF 框架。README.md:82 的 Architecture Foundation 节展开三支柱：Ray 做调度（README.md:92-93 把 Actor/Reward/Reference/Critic 分到不同 GPU，可扩到 70B+ 参数）、vLLM 做生成（README.md:97-98：「RLHF 训练 80% 的时间花在采样生成上」，AutoTP+PP 高吞吐）、DeepSpeed ZeRO-3 做训练侧显存优化（README.md:100，含 deepcompile/AutoTP/RingAttention）。

## 2 内部结构

**README.md 的骨架**（按 TOC README.md:40）：News 时间线（`:53` 起，最新 2026/9 FlashREINFORCE——critic-free 单 rollout 异步 RL，组合配置而非新算法，`:58`；2026/4 的 0.10 引入 Multi-Turn VLM RL `:59` 与 VLM RLHF `:60`；2025/5 的 0.8.0 引入 `--train.async_enable` 与 `--train.agent_func_path` `:65`）→ Architecture Foundation（`:82-101`）→ Design Paradigm（agent-based execution）→ RL Algorithms → Features → Quick Start → Training Guide → Performance Tuning（`:727` 起）。

**设计范式两档**（README.md:212-223）：Single-Turn 是默认（`99% of use cases`，`:212`），所有 RL 算法通用＋自定义奖励 `--reward.remote_url`（`:215`）；Multi-Turn 是进阶（`:218`），挂自定义 agent 函数 `--train.agent_func_path`（`:221`）、OpenAI 兼容服务执行器（`:222` 链到 `examples/python/agent_func_openai_server_executor.py`）、异步流水线（`:223`）。

**监督线表**（README.md:232-236）：SFT（packing）、DPO/IPO/cDPO、RM 三行，各自链到 examples/scripts/ 启动脚本（未入图）。

**Features 总览**（README.md:245-263）三组能力值得记住：Efficiency——sample packing `--ds.packing_samples` 全训练模式可用（`:246`）、vLLM 加速 `--vllm.num_engines`（`:247`）、DAPO 动态过滤 `--algo.dynamic_filtering_enable`（`:248-253`，按 reward/agent 的 0-1 `scores` 信号过滤每个 prompt 的多个生成，要求 `--rollout.n_samples_per_prompt > 1` 且配 `--reward.remote_url` 或 `--train.agent_func_path`，`:252`）；Scalability——AutoTP `--ds.tensor_parallel_size`（`:256`）、RingAttention 长上下文 `--ds.ring_attn_size`（`:257`）、SLURM 多机（`:258`）；Model Support——VLM 单轮与多轮图像反馈（`:261`，多轮链到 `examples/python/vlm_multiturn_agent.py`）、LoRA/QLoRA（`:262`，`--ds.lora.rank`/`--ds.load_in_4bit`）、MoE（`:263`，`--actor.aux_loss_coef`）。

**setup.py 的分支结构**：`OPENRLHF_BUILD_MODE` 环境变量（`:9`）驱动 nightly 分支——`_is_nightly()`（`:12`）为真时 `_fetch_version`（`:26-28` 读 version.txt）追加 `.dev{YYYYMMDD}` 后缀（`:30`）、`_fetch_package_name`（`:38-39`）返回 `openrlhf-nightly`。四个不到 10 行的 `_fetch_*` 辅助（`:16/:21/:26/:38`）均低于建节点阈值，只在 `setup()` 调用点出现。自定义 wheel 类 `bdist_wheel`（`:43-46` 设 `root_is_pure=False`）＋ `get_tag`（`:48`）在 Linux 上**硬编码平台 tag `manylinux1_x86_64`**（`:52-53`）——即使实际用 manylinux2014 工具链构建，wheel 名仍标 manylinux1（更宽的兼容声明）。

**requirements.txt 29 行**：四项精确 pin——`deepspeed==0.19.6`（`:5`）、`flash-attn==2.8.3`（`:7`）、`ray[default]==2.55.0`（`:19`）、`transformers==5.15.0`（`:26`）；下限约束 `grpcio>=1.74.0`（`:8`）、`huggingface_hub>=1.0.0`（`:9`）；其余（accelerate/bitsandbytes/peft/sympy/wandb…）不 pin。末行 `wheel`（`:29`）。

## 3 外部连接

- **PyPI 发布链**：setup.py → version.txt（版本）→ requirements.txt（install_requires，`setup.py:75` `_fetch_requirements` 读它）→ README.md（long_description，`:21-23` `_fetch_readme`、`:73-74` 以 markdown 上传）。extras_require 四组（`setup.py:76-80`）：`vllm==0.29.0`（`:77`）、`vllm>=0.29.0`（`:78`）、`ring_flash_attn`（`:79`）、`liger_kernel`（`:80`）——vLLM/RingAttention/Liger 都是**可选依赖**，不装也能跑单线 SFT/RM/DPO。
- **构建后端**：pyproject.toml `:1-7` 的 `[build-system]`，`requires = ["packaging", "setuptools >= 49.4.0", "wheel"]`（`:2-6`）、`build-backend = "setuptools.build_meta"`（`:7`）——setuptools 驱动 setup.py，是传统式打包（包元数据故意留在 setup.py）。
- **pre-commit 生态**：`.pre-commit-config.yaml` 四 repo——pre-commit-hooks v6.0.0（`:10`，check-yaml/detect-private-key/requirements-txt-fixer 等）、autoflake v2.3.3（`:20`，`--remove-all-unused-imports --in-place`）、isort 9.0.0a3（`:26`，black profile）、black 26.5.1（`:33`，钉 `click==8.0.2` 兼容）。CONTRIBUTING.md `:3-7` 全部内容就是「pip install pre-commit && pre-commit install」。
- **下游消费**：`find_packages(exclude=("data", "docs", "examples"))`（`setup.py:65-71`）——examples 与 docs 不进包；`python_requires=">=3.10"`（`:82`），classifiers 声明 3.10/3.11/3.12（`:83-86`）。
- README 引用的启动脚本（examples/scripts/ 18 个 .sh）与架构图 `docs/openrlhf_architecture.svg`（README.md:87）均**未入图**。
- **社区引用链**（README News 时间线倒序读最有信息量）：2026/9 FlashREINFORCE 作为配置组合进入本仓（README.md:58）；2026/2 NVIDIA ProRL V2 用 REINFORCE++-baseline 训出 1.5B 推理模型（`:61`）；2025/10 ScaleRL 论文（arXiv:2510.13786）验证 REINFORCE++-baseline 的大规模有效性（`:62`）；2025/6 Mistral Magistral 用「与 REINFORCE++-baseline 相当接近的方法」训推理模型（`:63`）；2025/5 MARTI 作为本仓 fork 发布做多智能体 RL（`:64`）。这条线说明仓的算法影响力主要沿 REINFORCE++ 系扩散。
- **两种启动包装**：单线命令用 `deepspeed --module openrlhf.cli.train_sft`（README.md:357-358，RM 同款 `:395-396`）；Ray 线用 `ray job submit`（address 指向 Ray dashboard 端口 8265）＋ `--runtime-env-json` 的 `working_dir: /openrlhf` ＋ `-- python3 -m openrlhf.cli.train_ppo_ray`（README.md:447-449）——runtime-env 的 working_dir 把整个仓打进 job，这是 Ray 集群分发代码的方式。

## 4 数据流

这一层没有运行时数据流，其「流」是**构建期与文档期的信息流**：

1. 发布流：开发者改 `version.txt:1` → `setup.py:64` `_fetch_version()` 读入 →（nightly 则加 `.dev` 后缀 `:30-33`）→ `setup(name=…, version=…)` → wheel 经 `bdist_wheel.get_tag`（`:48-57`）打 `cp3XX-cp3XX-manylinux1_x86_64` 标签。
2. 安装流：`pip install -e .` → setuptools 读 pyproject.toml build-system → 执行 setup.py → `install_requires=_fetch_requirements("requirements.txt")`（`:75`）拉 29 项依赖 → 用户按需补 extras（`:76-80`）。
3. 文档流：README.md 是 `long_description`（`:73`）——PyPI 页面即 README 渲染；README 内部用相对链接指向 examples/scripts/（未入图）与 `docs/openrlhf_architecture.svg`。
4. 规约流：开发者提交 → pre-commit 四钩子（autoflake 删无用 import → isort 排 → black 格式化）→ CI 按 AGENTS.md:30-31 跑 `python -m compileall -q openrlhf examples tests` 与 `python -m pytest -q`。

## 5 设计决策

- **包元数据留在 setup.py 而非 pyproject**：pyproject.toml 只有 build-system＋工具配置（isort `:9-11` line_length 119 与 black 对齐）。这限制了只有 `[tool.*]` 声明进 pyproject——动态元数据（版本从 version.txt 读、nightly 分支改包名）在 setup.py 里写更直接；代价是新式 PEP-621 工具链读不到元数据。
- **版本单一源 version.txt**：而非 setup.py 内嵌字符串——README 徽章、发布脚本、setup 三方共读一个文件（`setup.py:26-28`），避免多处改漏。（推断）这也是很多 HF 系项目的惯例。
- **平台 tag 硬编码 manylinux1**（`setup.py:52-53`）：manylinux1 是最宽松的符号兼容档——写死它可以让 wheel 在老 glibc 发行版上也允许安装。（推断）代价是不做平台精确匹配，纯 Python 包这样标是常见 hack（`root_is_pure=False` `:46` 配合避免装成 pure wheel 被重命名）。
- **openrlhf/__init__.py 0 字节**：不做顶层再导出。与本仓 import 卫生纪律一致（`openrlhf/trainer/__init__.py:1` 钉死「不隐式 import deepspeed 污染 vLLM 环境」）——顶层 barrel 一旦再导出 models/trainer，deepspeed/vllm import 会在 `import openrlhf` 时全量触发。（推断）
- **AGENTS.md 把规约写成硬规则**（`:3` "hard rules, not preferences"）：human readability first、agent 可追溯是最低闸（`:5-8`）、过度复杂即 bug（`:10`）、helper 需 3+ 调用点（`:12-13`）、不许以简为名删旋钮（`:14-15`）、shipped recipe 触发不了的 bug 不修（`:16`）。注释规则（`:20-24`）：只写 2-4 行 why、面向外部读者、不写 job id/commit hash/单次指标。细节指向 `.claude/skills/simplicity-first`（`:18`，未入图）。
- **性能调优表的三档取舍**（README.md:735-739）：Hybrid colocated 最稳（严格 on-policy，`--train.colocate_all`+`--vllm.enable_sleep`+`--ds.enable_sleep`，`:737`）→ Async 吞吐最高（`--train.async_enable`+`--train.async_queue_size`，off-policyness 可调，`:738`）→ Async+Partial Rollout 重叠最狠（`--train.partial_rollout_enable`，vLLM pause/resume 替代锁，`:739`）。另有速度优化表（`:741-750`：packing/dynamic batch/DeepCompile/overlap comm/prefix caching/oversampling）与显存档位建议（`:752-762`）。

## 6 新人提示

- 读 README 别从上往下顺读：`:35` 的 Molt 推荐横幅是**别的框架**（NVIDIA Molt）的推荐挂在 OpenRLHF 顶部，别误认成组件；先看 `:82-101`（三支柱）→ `:357-358`/`:447-449`（两类启动命令）→ `:729-739`（性能档位表）即可建立全局。
- 装环境时注意 flash-attn（`requirements.txt:7`）常要源码编译，装不上先看 CUDA 版本匹配；vLLM 是 extras（`setup.py:77`），跑 PPO 前要 `pip install -e ".[vllm]"`。
- 查版本别看 README 徽章，看 `version.txt:1`（单一事实源）；PyPI 上有 `openrlhf` 与 `openrlhf-nightly` 两个包名（`setup.py:38-39` 分支）。
- 改代码前先读 AGENTS.md（31 行，5 分钟）：特别是「3+ 调用点才配当 helper」（`:12-13`）与「不许删性能旋钮」（`:14-15`）——review 会按这个卡。
- 提 PR 前本地跑 AGENTS.md:30-31 的两条验证（compileall + pytest）＋ `bash -n`（如果改了 .sh）；pre-commit 钩子装一次（CONTRIBUTING.md:3-7）能省很多格式化来回。
- README.md:685-686 的异步稳定性 WARNING 值得抄下来：async 模式影响训练稳定性，只在吞吐关键且收敛已验证时用——这是 README 自己的话，不是社区传言。
- `openrlhf/__init__.py` 是空文件不是漏写——写新代码时保持深层导入习惯，别往顶层 barrel 加再导出（会破坏 vLLM 进程的 import 卫生，见 `openrlhf/trainer/__init__.py:1` 的约束）。
