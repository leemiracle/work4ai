# LlamaFactory ONBOARDING（hiyouga/LlamaFactory @ aef9c06）

> 对象：`/usr-data/data2/aiplus/model-ops/repos/hiyouga/LlamaFactory`（HEAD `aef9c06ff4e24839a282e70e1c8cac211a609814`，版本号 `src/llamafactory/extras/env.py:22` `VERSION = "0.9.6.dev0"`）。
> 知识图谱：`$REPO/.understand-anything/knowledge-graph.json`（1,560 节点／2,978 边，16 层，validator 0 issues）。本册所有锚均为「仓相对路径:行号」，行号以当前 HEAD 现读为准。

## 1. 这是什么项目

LlamaFactory 是一个统一的大模型微调框架：用一份 YAML 配置完成从预训练（PT）、指令微调（SFT）、奖励建模（RM）、PPO、DPO、KTO 到模型导出、推理服务（CLI chat／OpenAI 风格 API／Gradio WebUI）的全流程。`README.md:231` 的自我描述是 "Unified Efficient Fine-Tuning of 100+ LLMs"，`README.md:368-378` 的训练方法矩阵列出 Full-tuning／Freeze-tuning／LoRA／QLoRA／OFT／QOFT 六列方法 × 各训练阶段的支持面。

工程形态上有三件事先记住：

- **包在 `src/llamafactory/`**：`pyproject.toml:86-87` 声明 wheel 只打包 `src/llamafactory`，安装后的两个 console script `llamafactory-cli` 与 `lmf` 都指向 `llamafactory.cli:main`（`pyproject.toml:78-80`）；仓根 `src/train.py`、`src/webui.py`、`src/api.py` 只是三个不进包的薄入口脚本。
- **双架构并存**：v0 经典架构（默认）与 v1 实验架构（`src/llamafactory/v1/`）由环境变量 `USE_V1` 切换，入口在 `src/llamafactory/cli.py:19`。
- **数据即配置**：训练用哪些数据集，登记在 `data/dataset_info.json`（753 行，顶层 105 个数据集条目，第一个是 `gs1_demo`），格式规范在 `data/README.md`。

## 2. 五分钟架构（v0／v1 双架构与 `USE_V1` 切换是第一要点）

**入口链**：`llamafactory-cli train xxx.yaml` → `src/llamafactory/cli.py:16` `main()` → `src/llamafactory/cli.py:19` `is_env_enabled("USE_V1")` 二选一导入 launcher → `launcher.launch()`（`src/llamafactory/cli.py:24`）。`is_env_enabled` 定义在 `src/llamafactory/extras/misc.py:289`。

**v0 侧**：`src/llamafactory/launcher.py:38` `launch()`（185 行）分发十个命令——`train`（`src/llamafactory/launcher.py:154`）、`api`（`src/llamafactory/launcher.py:136`）、`chat`（`src/llamafactory/launcher.py:141`）、`eval`（`src/llamafactory/launcher.py:146`，直接 `raise NotImplementedError("Evaluation will be deprecated in the future.")`）、`export`（`src/llamafactory/launcher.py:149`）、`webchat`（`src/llamafactory/launcher.py:159`）、`webui`（`src/llamafactory/launcher.py:164`）、`env`（`src/llamafactory/launcher.py:169`）、`version`（`src/llamafactory/launcher.py:172`）、`help`（`src/llamafactory/launcher.py:175`）。`train` 在多卡或强制 torchrun 时以子进程拉起 torchrun（`src/llamafactory/launcher.py:60`），其余命令都是延迟导入对应入口函数。

**v1 侧**：`src/llamafactory/v1/launcher.py`（188 行）分发 train/sft/dpo/rm/chat/merge/env/version/help，分布式命令在多卡时组装 torchrun 参数重入本文件（`src/llamafactory/v1/launcher.py:48`）。

**v0 主数据流**（一条 YAML 的旅行）：

```
YAML ──run_exp()──> read_args/get_train_args（hparams/parser.py）
  ──> 四个 dataclass（ModelArguments/DataArguments/FinetuningArguments/TrainingArguments）
  ──> stage 分派（src/llamafactory/train/tuner.py:138-153）：run_pt/run_sft/run_rm/run_ppo/run_dpo/run_kto
  ──> 各 workflow：load_tokenizer → get_template_and_fix_tokenizer → get_dataset → load_model
  ──> trainer（CustomSeq2SeqTrainer 族）→ 训练 → export_model（LoRA 合并/量化导出）
```

**v1 主数据流**：`get_args` → `DataEngine`（数据集加载与前缀展开）→ `Renderer`（用模型自身 chat_template 渲染并 tokenize）→ `BatchGenerator`（有状态组批）→ `BaseTrainer.fit()`（按 dist_config 分流 DeepSpeed/FSDP2）。

`.ai/CLAUDE.md`（105 行，`CLAUDE.md` 是指向它的软链）第 36-37 行把两代分层写得很清楚：v0 为 `api, webui > chat, eval, train > data, model > hparams > extras`，v1 为 `trainers > core > accelerator, plugins, config > utils`，且注明多数活跃开发在 v0。

## 3. 目录地图（16 层归并成六组）

图谱 16 层共 448 个文件级节点，归并成六组看：

**A. 门面与工程（图谱层 1＋层 16，16＋49 文件）**——仓库门面、构建配置与数据/部署资产。代表：`README.md`（1,018 行）、`pyproject.toml`（149 行）、`Makefile`（31 行）、`data/dataset_info.json`（105 个数据集条目）、`requirements/` 27 个按功能拆分的依赖清单、`docker/` 四套镜像（cuda 6 文件、npu 5、rocm 2、xpu 3）。

**B. 入口（图谱层 2，6 文件）**——`src/train.py:15` 从 `llamafactory.train.tuner` 导入 `run_exp`；`src/webui.py:27` `create_ui().queue().launch(...)`；`src/api.py:24-29` 构造 `ChatModel` 后 `create_app` 再 `uvicorn.run`；加上 `src/llamafactory/cli.py` 与两个 launcher。

**C. v0 主线（图谱层 3-6，17＋20＋16＋27 文件）**——数据层（`template.py` 2,795 行、`mm_plugin.py` 3,502 行、`data/processor/` 七文件）、模型层（`loader.py`、`patcher.py`、`model_utils/` 16 文件）、超参与常量（`hparams/`、`extras/constants.py` 3,742 行）、训练线（`tuner.py`＋六阶段目录＋callbacks/trainer_utils）。

**D. v0 扩展（图谱层 7-10，16＋14＋19＋11 文件）**——高级训练后端（`train/hyper_parallel/`、`train/decision/`、`train/mca/`、`train/megatron_bridge/`）、推理服务（`chat/` 六文件、`api/` 五文件、`eval/`）、WebUI（`webui/` 19 文件）、vendored 第三方（`third_party/triton/` 八文件、`third_party/muon/` 两文件）。

**E. v1（图谱层 11-14，28＋19＋29＋22 文件）**——核心（`accelerator/`、`config/`、`core/`）、支撑（`trainers/`、`utils/`、`samplers/`）、模型侧插件（`plugins/model_plugins/`）、训练侧与数据插件（`plugins/trainer_plugins/`、`data_plugins/`、`sampler_plugins/`）。

**F. 示例与脚本（图谱层 15，139 文件）**——`examples/`（train_lora/train_full/train_qlora/accelerate/deepspeed/extras/ktransformers/megatron/merge_lora/v1 等目录）与 `scripts/` 21 个 Python 脚本。注意 `tests/` 与 `tests_v1/` 被 `.understand-anything/.understandignore` 裁掉**未入图**（`Makefile:3` 的 `check_dirs` 包含它们），引用其内容时须注明。

## 4. 核心子系统深读

### ① 入口链与双架构切换

见第 2 节。补充三个细节：`src/train.py:22-24` 的 `_mp_fn(index)` 是 TPU xla_spawn 多进程入口；`src/llamafactory/cli.py:27-30` 的 `__main__` 块做 `multiprocessing.freeze_support()`（Windows 打包兼容）；`src/api.py:26-27` 从环境变量读 `API_HOST`（默认 0.0.0.0）与 `API_PORT`（默认 8000）。

### ② v0 训练主线（`run_exp` → 六阶段 workflow/trainer/metric）

`src/llamafactory/train/tuner.py:167` `run_exp`（376 行）读参后按 `ray_args.use_ray` 二选一：`_ray_training_function`（`src/llamafactory/train/tuner.py:312`，Ray 多 worker，`Worker` 壳在 `src/llamafactory/train/tuner.py:287`）或 `_training_function`（`src/llamafactory/train/tuner.py:69`）。后者组装回调链后，先看三个可选后端开关——`use_hyper_parallel`（`src/llamafactory/train/tuner.py:92`）、`use_megatron_bridge`（`src/llamafactory/train/tuner.py:104`）、`use_mca`（`src/llamafactory/train/tuner.py:122`）——都不开才走六阶段常规分派（`src/llamafactory/train/tuner.py:138-153`）：`pt`→`run_pt`、`sft`→`run_sft`、`rm`→`run_rm`、`ppo`→`run_ppo`、`dpo`→`run_dpo`、`kto`→`run_kto`，另有 `decision` 分支（`src/llamafactory/train/tuner.py:142-145`，延迟导入 `from .decision import run_decision`）。参数侧由 `src/llamafactory/hparams/parser.py:118` `read_args`（767 行，支持 YAML/JSON＋CLI 覆写）与 `src/llamafactory/hparams/parser.py:433` `get_train_args` 产出四个 dataclass。`export_model`（`src/llamafactory/train/tuner.py:180`）负责 LoRA 合并、量化导出，收尾还会写 Ollama `Modelfile`（`src/llamafactory/train/tuner.py:281-284`）。

### ③ v0 数据层（`Template`／`TEMPLATES`／多模态插件／processor）

`src/llamafactory/data/template.py:41` `class Template` 是对话模板中枢：17 个字段（七个 Formatter＋default_system/stop_words/thought_words 等），`encode_oneturn/encode_multiturn` 把 messages 编码为 token id 对。`TEMPLATES` 注册表在 `src/llamafactory/data/template.py:754`，loader 侧入口 `get_template_and_fix_tokenizer` 在 `src/llamafactory/data/template.py:895`（查表、`parse_template` 反推、修特殊 token 与 jinja 一肩挑）。多模态在 `src/llamafactory/data/mm_plugin.py`（3,502 行）：`BasePlugin`（`src/llamafactory/data/mm_plugin.py:421`）是兜底实现，`get_mm_plugin` 工厂在 `src/llamafactory/data/mm_plugin.py:3491`，26 个插件类按模型家族各自覆写 `process_messages` 与 `get_mm_inputs`。阶段差异落在 `src/llamafactory/data/processor/` 七文件（`supervised.py`/`pairwise.py`/`pretrain.py`/`feedback.py`/`unsupervised.py`/`processor_utils.py`/`__init__.py`），`loader.py` 按训练阶段选 processor 做预计算。

### ④ v0 模型加载与补丁（`load_model`／`patch_config`／`patch_model`／`model_utils`）

`src/llamafactory/model/loader.py:72` `load_tokenizer` 与 `:138` `load_model`（255 行）是装载中枢，`TokenizerModule` 是 tokenizer＋processor 二元组出口。加载**前**过 `src/llamafactory/model/patcher.py:365` `patch_config`（串联 attn/rope/longlora/quantization/moe/visual/kv_cache 七专线），加载**后**过 `src/llamafactory/model/patcher.py:440` `patch_model`（generation_config 自洽、resize_vocab、训练态准备、qwen3.5 GDN 前向补丁等）。专题补丁在 `model_utils/` 16 文件：`visual.py`（复合视觉模型键位表）、`quantization.py`（三层量化优先级）、`moe.py`、`longlora.py`、`packing.py`、`valuehead.py`、`unsloth.py`、`mod.py` 等。

### ⑤ v0 高级训练后端（hyper_parallel／decision／mca／megatron_bridge）

四个后端都挂在 `_training_function` 的开关上：`src/llamafactory/train/hyper_parallel/workflow.py:95` `run_pt`／`src/llamafactory/train/hyper_parallel/workflow.py:173` `run_sft`（FSDP2 之上的 HSDP＋context parallel，`src/llamafactory/train/hyper_parallel/trainer.py:264` `_CPBatchRepeatedBatchSampler` 是 CP 组内重复采样器）；`src/llamafactory/train/decision/workflow.py:127` `run_decision`（GS1 决策阶段，损失在 `src/llamafactory/train/decision/trainer.py:22` `decision_loss`——分布 NLL＋期望多类 Brier，`DecisionTrainer` 在 `src/llamafactory/train/decision/trainer.py:31`）；`src/llamafactory/train/mca/workflow.py:163`／`src/llamafactory/train/mca/workflow.py:215`／`src/llamafactory/train/mca/workflow.py:281` 提供 run_pt/run_sft/run_dpo（Megatron-core 适配）；`src/llamafactory/train/megatron_bridge/workflow.py:287` `run_pt`／`src/llamafactory/train/megatron_bridge/workflow.py:330` `run_sft`（Megatron Bridge，训完把检查点导回 HF 格式）。

### ⑥ v0 推理服务（`chat/` 三后端、`api/`、WebUI）

`src/llamafactory/chat/` 六文件＝`__init__.py`＋`base_engine.py`（抽象）＋`chat_model.py`（门面，`run_chat` 里构造 `ChatModel`，`src/llamafactory/chat/chat_model.py:170`）＋`hf_engine.py`/`vllm_engine.py`/`sglang_engine.py` 三后端（没有 `kt_engine.py`）。API 层 `src/llamafactory/api/chat.py:73` `_process_request` 把 OpenAI 风格请求翻译成引擎输入（`ROLE_MAPPING` 在 `src/llamafactory/api/chat.py:64`）；已知口径：`src/llamafactory/api/chat.py:239` `prompt_tokens=prompt_length`——`n>1` 时 prompt_tokens 不按候选数累加。WebUI 是 Gradio：`src/llamafactory/webui/interface.py:38` `create_ui` 组装完整界面，`src/llamafactory/webui/interface.py:73` `create_web_demo` 只建聊天 demo；`src/llamafactory/webui/manager.py:23` `Manager`（70 行）维护组件注册表；`src/llamafactory/webui/runner.py:61` `Runner` 是 **Popen 子进程管理器**——`src/llamafactory/webui/runner.py:389-390` 用 `Popen(["llamafactory-cli", "train", ...])` 拉起训练子进程，`monitor`（`src/llamafactory/webui/runner.py:422`）轮询进度日志，不是线程内训练。

### ⑦ v1 核心（accelerator／config／core 三基类与渲染）

`src/llamafactory/v1/accelerator/interface.py:49` `Dim` 枚举定义 mp_replicate/mp_shard/dp/cp 四个维度；`:59` `DistributedStrategy` dataclass 描述并行规格；`src/llamafactory/v1/accelerator/interface.py:122` `DistributedInterface` 单例负责 process group 与两个 DeviceMesh（全文件 276 行；同目录 `profiler.py` 是 0 字节占位）。`src/llamafactory/v1/core/data_engine.py:47` `DataEngine` 是 torch Dataset：`_build_data_index`（`src/llamafactory/v1/core/data_engine.py:101`）做前缀展开多轮对话索引，`_prefix_cuts`（`src/llamafactory/v1/core/data_engine.py:130`）按受监督助手轮切前缀。`src/llamafactory/v1/core/rendering/rendering.py:46` `_render_messages` 用模型自身 chat_template 渲染并 tokenize，监督位置用「prompt 与全长序列的 token 前缀 diff」定位（前缀不稳定直接抛错）；`Renderer` 门面在 `src/llamafactory/v1/core/rendering/rendering.py:177`。`src/llamafactory/v1/core/base_trainer.py:56` `BaseTrainer`（385 行）：`__init__` 建 BatchGenerator → 按 dist_config.name 分流 DeepSpeed/FSDP2 → 检查点协调器 → 回调；`fit()`（`src/llamafactory/v1/core/base_trainer.py:250`）是训练主循环；`save_model`（`src/llamafactory/v1/core/base_trainer.py:369`）按后端分流保存。

### ⑧ v1 插件体系（model_plugins／trainer_plugins／data & sampler 插件）

插件基座是 `src/llamafactory/v1/utils/plugin.py` 的 `BasePlugin`：`__init_subclass__` 给每个子类家族一份隔离 `_registry`，`register()` 装饰器登记实现，实例是实现的透明代理。model_plugins（29 文件）：`kernels/base.py` 的 `BaseKernel` 固化 check_device→check_deps→`_apply` 调用序，8 个内置 kernel（liger／fla／cuda_fused_moe／npu_fused_moe／npu_swiglu／npu_rms_norm／supa_rms_norm／npu_rope，由 `src/llamafactory/v1/plugins/model_plugins/kernels/interface.py:22-29` 逐个导入注册）全走此模板；另有 `chunk_loss.py`（分块交叉熵省显存）、`peft.py`、`quantization.py`、`parallelization/`（ulysses 序列并行等）。trainer_plugins（22 文件）：`distributed/` 提供 DeepSpeed/FSDP2/FSDP-Turbo 后端，`batching.py` 定义三种批处理策略，`optimizers/` 有 muon_optimizer。data/sampler 插件：`data_plugins/converter.py`＋`loader.py`；`sampler_plugins/vllm.py` 是 0 字节占位。同步桥在 `src/llamafactory/v1/samplers/cli_sampler.py`（`SyncSampler` 用 daemon 线程＋事件循环把异步生成桥到同步世界）。

## 5. 新人第一周路线（16 步导览排 5 天）

图谱 16 步 tour（覆盖 63 个节点）天然可排成五天：

**Day 1｜仓库与入口（t01-t02）**：读 `README.md`（1,018 行，重点 `README.md:368-378` 方法矩阵、`README.md:694-702` 快速开始、`README.md:717-829` Docker）；过 `pyproject.toml`、`Makefile`；追入口链 `src/llamafactory/cli.py:16` → `src/llamafactory/launcher.py:38` → `src/train.py:18`。动手项（Makefile 真有）：`make quality`（`Makefile:22`）、`make style`（`Makefile:26`）。

**Day 2｜参数与数据（t03-t04）**：`src/llamafactory/hparams/parser.py:118` `read_args` 看配置怎么变成四个 dataclass；`src/llamafactory/extras/constants.py:127` `TRAINING_STAGES` 记住六阶段；再进 `src/llamafactory/data/template.py:41` `Template` 与 `src/llamafactory/data/template.py:754` `TEMPLATES`、`src/llamafactory/data/loader.py` 的 `get_dataset`。动手项：往 `data/dataset_info.json` 加一条自己的数据集（格式照 `data/README.md`）。

**Day 3｜模型与训练主线（t05-t06）**：`src/llamafactory/model/loader.py:138` `load_model` → `src/llamafactory/model/patcher.py:365`／`src/llamafactory/model/patcher.py:440` 前后补丁；然后 `src/llamafactory/train/tuner.py:167` `run_exp` 与 `src/llamafactory/train/tuner.py:138-153` 分派表，对照 `examples/train_lora/qwen3_lora_sft.yaml` 逐键找消费者。动手项（README 真有，需 GPU）：`llamafactory-cli train examples/train_lora/qwen3_lora_sft.yaml`（`README.md:699`）。

**Day 4｜高级后端与推理服务（t07-t08）**：四个高级后端只看入口签名（⑤小节锚点）；推理链 `src/llamafactory/chat/chat_model.py:170` → `src/llamafactory/api/chat.py:73`；WebUI 看 `src/llamafactory/webui/runner.py:389` 的 Popen 模式。动手项（README 真有）：`API_PORT=8000 llamafactory-cli api examples/inference/qwen3.yaml infer_backend=vllm vllm_enforce_eager=true`（`README.md:834`）。

**Day 5｜v1 与配置资产（t09-t16）**：t09 `src/llamafactory/v1/accelerator/interface.py:59` → t10 `data_engine.py`/`rendering.py`/`batching.py` → t11 model_plugins → t12 trainer_plugins → t13-t16 过一遍 examples、docker、`data/`、`scripts/`。无 GPU 就纯读代码；`make test`（`Makefile:30`）多数训练测试需 GPU，且 `tests/` 未入图谱。

## 6. 构建与测试

- **打包**：`pyproject.toml` 用 hatchling（`:2-3`），`requires-python >=3.11.0`（`pyproject.toml:11`），版本号动态取自 `src/llamafactory/extras/env.py` 的 `VERSION`（`pyproject.toml:89-91`）。**本 HEAD 没有 `setup.py`**，打包只走 pyproject；`make build`（`Makefile:12`）在有 uv 时用 `uv build`、否则 `python -m build`（`Makefile:8`）。
- **Makefile 六目标**（`Makefile:1`）：build（`Makefile:12`）／commit（`Makefile:15`，pre-commit install＋run）／license（`Makefile:19`，`tests/check_license.py`）／quality（`Makefile:22`，ruff check＋format --check）／style（`Makefile:26`，ruff --fix＋format）／test（`Makefile:30`，`WANDB_DISABLED=true pytest -vv --import-mode=importlib tests/ tests_v1/`）。作用域 `check_dirs := scripts src tests tests_v1`（`Makefile:3`）。
- **pre-commit**：`.pre-commit-config.yaml` 三段 repo——pre-commit-hooks v6.0.0（`.pre-commit-config.yaml:2`）、pyupgrade v3.20.0（`.pre-commit-config.yaml:17`）、ruff-pre-commit v0.15.5（`.pre-commit-config.yaml:23`，与 `Makefile:5` 的 `ruff_version := 0.15.5` 同源）。
- **Docker 四套**：`docker/docker-cuda/`（6 文件，另有 base/mbridge/megatron 三个变体 Dockerfile）、`docker/docker-npu/`（5 文件）、`docker/docker-rocm/`（2 文件）、`docker/docker-xpu/`（3 文件）。
- **测试**：`tests/`（v0）与 `tests_v1/`（v1）在盘上但**未入图谱**（被 `.understandignore` 裁剪）。

## 7. 设计哲学与坑

**① 双架构单仓、环境变量切换**。v0 与 v1 共享一个 CLI 门面（`src/llamafactory/cli.py:16-24`），`USE_V1=1` 才走 v1。读代码时先确认自己在哪一代——两代的「trainer」「config」「logging」同名不同物（v1 各自在 `src/llamafactory/v1/` 下）。

**② 一切皆注册表**。模型（`extras/constants.py` 的 `register_model_group`）、模板（`src/llamafactory/data/template.py:754` `TEMPLATES`）、多模态插件（`mm_plugin.py` 的 `PLUGINS`）、v1 插件（`v1/utils/plugin.py` 的家族隔离 `_registry`）都是「登记→查表→实例化」一个模式。加新模型 = constants 加组 + template 加模板 + 按需 patcher 加补丁（`.ai/CLAUDE.md` 第 80-84 行也是这么写的）。

**③ 补丁总线而非 fork**。v0 对 transformers 的适配集中在加载前后两个总修（`src/llamafactory/model/patcher.py:365`／`src/llamafactory/model/patcher.py:440`）＋`model_utils/` 16 个专题文件，运行期 monkey-patch 多（extras 侧连 `logging.Logger` 都被挂上 rank0 方法）。读「模型为什么这样跑」时，patcher 是第二真相源。

**④ 进程隔离**。多卡训练由 launcher 拉起 torchrun 子进程重入（`src/llamafactory/launcher.py:60`）；WebUI 的训练是 `Runner` 用 Popen 拉起 `llamafactory-cli train` 子进程（`src/llamafactory/webui/runner.py:389-390`），UI 与训练互不拖垮。

**⑤ 已知坑与勘误**（引用时注意口径）：
- `src/llamafactory/extras/constants.py:127-134` `TRAINING_STAGES` 只有 SFT/RM/PPO/DPO/KTO/PT 六项——**没有 decision**；decision 阶段走 CLI YAML（`src/llamafactory/train/tuner.py:142-145` 能分派），但 WebUI 下拉选不到它。
- `README_zh.md:371` 训练方法表只有四列（全参数/部分参数/LoRA/QLoRA），**缺 OFT/QOFT 两列**；英文版 `README.md:370` 是六列。看支持面以英文表为准。
- `src/llamafactory/api/chat.py:239` `prompt_tokens=prompt_length`：`n>1` 生成多个候选时 usage 里的 prompt_tokens 不按 n 累加。
- v0 launcher 的 `eval` 子命令是空壳：`src/llamafactory/launcher.py:146-147` 直接 `NotImplementedError`。
- `.env.local`（45 行 36 个空值变量）在 `src/` 下零引用——它是给人抄的模板，程序不读取。
- `src/llamafactory/v1/accelerator/profiler.py` 与 `src/llamafactory/v1/plugins/sampler_plugins/vllm.py` 都是 0 字节占位文件；v1 里非 `__init__.py` 的 0 字节文件共 5 个，另三个是 `src/llamafactory/v1/plugins/sampler_plugins/__init__.py`、`src/llamafactory/v1/plugins/model_plugins/add_token.py`、`src/llamafactory/v1/core/utils/callback.py`。

**⑥ 图谱口径局限**（用图谱时须知）：`__init__.py` 节点 name 已被 unify 改成目录名；三个无 `__init__.py` 的命名空间包目录（`v1/samplers/`、`v1/plugins/model_plugins/parallelization/`、`kernels/ops/linear_attention/`）在图谱里没有包入口节点；不足建点门槛的小函数不建节点（如 `scripts/api_example/test_toolcall.py:25` 的 `calculate_gpa`，7 行）。

## 8. 深入索引

- **explain 12 篇**（`$OUT/explain/`）：01 根目录工程配置与数据/依赖/Docker｜02 入口链与超参常量｜03 v0 数据层｜04 v0 模型加载与补丁｜05 v0 六阶段训练主线｜06 v0 高级后端与 vendored 第三方｜07 v0 对话/API/评测与 WebUI｜08 v1 核心｜09 v1 工具训练器采样器｜10 v1 model_plugins｜11 v1 训练器与数据插件｜12 示例与脚本。
- **知识图谱**：`$REPO/.understand-anything/knowledge-graph.json`（1,560 节点／2,978 边；节点类型：function 893／class 219／file 278／config 122／document 48）；精简导览输入 `$REPO/.understand-anything/onboard-input.json`（16 层＋16 步 tour＋30 个枢纽）。
- **DeepWiki 单元**：`讲透AI-10K/hiyouga__LlamaFactory/`（49 页，另一条知识线，结论以本册源码锚为准）。
- PageRank 前五文件（图谱现算）：`extras/constants.py`、`v1/utils/types.py`、`extras/logging.py`、`hparams/__init__.py`、`extras/__init__.py`——常量与参数层是全仓依赖汇聚点。
