# explain-11 · tiny 模型工厂、测试数据与维护脚本（图谱层 15+16+17，80 文件）

## 1. 角色定位

这三层是仓库的**测试基建带**——不进 pip 包、不被 `trl/` import，却决定了 CI 与 doctest 能不能跑起来。层 15 的 `scripts/generate_tiny_models/`（71 文件，.py＋README 合计 4,168 行）是 tiny 模型工厂：README 钉明「一脚本一模型——随机权重、最小尺寸、搭在真实 tokenizer／processor 上，推到 Hub 的 `trl-internal-testing` 组织」（`scripts/generate_tiny_models/README.md:3`）。层 16 是七个维护脚本（1,992 行）：版权头检查、四个测试数据集生成器、CI 日志汇总。层 17 只有两份 5 行 Dockerfile（开发镜像与发布镜像）。策略核心：测试不载真实大模型，而是加载工厂预推到 Hub 的 tiny 模型——`trl-internal-testing` 在 tests/ 的引用面是 38 个测试文件（git grep 现数，tests/〔未入图〕）；在 `trl/` 包内零引用。

## 2. 内部结构

**_common.py（321 行公共件）**：`SEED = 42`（`scripts/generate_tiny_models/_common.py:36`）是全工厂的随机性锚点。七个公开助手（另有 `_transformers_floor_from_pyproject`／`_flatten`／`_format_diff_value`／`_parse_args` 四个私有件）串起流水线：`check_transformers_version`（`scripts/generate_tiny_models/_common.py:62`）要求安装的 transformers 与期望版本**精确相等**否则 RuntimeError，期望值缺省从 `pyproject.toml` 的 `transformers>=` 下限正则抽取；`set_seed`（`scripts/generate_tiny_models/_common.py:78`）的 docstring 钉死「不播种则重推同名 tiny 模型也会生成新的权重文件——多数脚本不调 `init_weights_tiny_model`，播种才是主防线」；`smoke_test`（`scripts/generate_tiny_models/_common.py:90`）跑最小前向抓 config 错配与 NaN；`check_dtype_pattern`（`scripts/generate_tiny_models/_common.py:166`）经 Hub API 读参考仓 safetensors 头、逐张量对账 dtype（动机：Qwen3.5 的 `linear_attn.A_log` 须保持 fp32）；`print_config_diff`（`scripts/generate_tiny_models/_common.py:205`）打印与参考 config 的逐键差异；`push_to_hub`（`scripts/generate_tiny_models/_common.py:247`）把全部产物落临时目录后单次 `create_commit`；`init_weights_tiny_model`（`scripts/generate_tiny_models/_common.py:295`）反而是少数派入口。

**四个输出目录**：`for_causal_lm/` 41 文件（顶层 38 个 .py 计 2,162 行：`__init__`＋37 个脚本；`_remote_code/` 三件 75 行）、`for_conditional_generation/` 20 文件 1,207 行（VLM＋T5＋Bart）、`for_sequence_classification/` 5 文件 222 行（reward 模型）、`for_block_diffusion/` 2 文件 97 行（DiffusionGemma）——布局注释就在 README（`scripts/generate_tiny_models/README.md:10`）。跑法是模块路径：`python -m scripts.generate_tiny_models.for_causal_lm.qwen3_for_causal_lm`（`scripts/generate_tiny_models/README.md:21`）；Hub 上已存在的仓默认跳过、`--create-pr` 改开 PR（`scripts/generate_tiny_models/README.md:34`），**直推 main 不被支持**（`scripts/generate_tiny_models/README.md:40`）。版本钉扎取 `max(模型引入版本, TRL floor)`（`scripts/generate_tiny_models/README.md:47`），README 专门论证为什么要精确匹配：transformers 向后兼容但不向前，CI 跑 floor，tiny 模型必须用支持它的最老版本保存，否则可能写入 floor 解析不了的 config 字段（`scripts/generate_tiny_models/README.md:52`）。

**脚本里的代表性坑**（每条都是上游 bug 或约束的绕法）：Qwen3.5 两版（think／nothink，`diff | grep -cE '^[<>]'` 口径差 8 行）强制 `layer_types=["linear_attention","full_attention"]`——默认间隔 4 在 2 层 tiny 上会全变 linear_attention 破坏动态缓存（`scripts/generate_tiny_models/for_conditional_generation/qwen3_5_for_conditional_generation_think.py:16`），转 bf16 后还要逐层把 `linear_attn.A_log` 与 norm 权重恢复 fp32（`scripts/generate_tiny_models/for_conditional_generation/qwen3_5_for_conditional_generation_think.py:66`）；DeepSeek-V3 是 MLA 非 GQA，`num_key_value_heads` 必须等于 `num_attention_heads`——KV 投影会静默忽略不匹配，但 SDPA 把已满的 K/V 头再 repeat 就崩（`scripts/generate_tiny_models/for_causal_lm/deepseek_v3_for_causal_lm.py:40`）；PEFT 两件（`peft_qwen3_for_causal_lm.py` 与 `peft_qwen3_for_causal_lm_2.py`）用 `LoraConfig(init_lora_weights=False)`——否则 `lora_B` 被清零、adapter 是恒等映射（源注释原话，适配器行为无从被测到；`scripts/generate_tiny_models/for_causal_lm/peft_qwen3_for_causal_lm.py:28`）；LFM2.5 显式锁 `check_transformers_version("5.0.0")`——其 TokenizersBackend 分词器高于 TRL floor，floor CI 作业加载不了（`scripts/generate_tiny_models/for_causal_lm/lfm2_for_causal_lm_2_5.py:29`）；`small_*` 两件 `hidden_size=128` 是 vLLM 的头比约束（hidden／heads 须为 32，`scripts/generate_tiny_models/for_causal_lm/small_qwen3_for_causal_lm.py:15`）。

**remote 线（trust_remote_code 测试夹具）**：`remote_for_causal_lm.py` 四个类各调 `register_for_auto_class`，但 `save_pretrained` 只记录保存类自己的 auto-map 条目，故 `config.auto_map` 手工补 `AutoModel` 与 `AutoModelForSequenceClassification` 两项（`scripts/generate_tiny_models/for_causal_lm/remote_for_causal_lm.py:69`）；`_remote_code/configuration_remote.py` 只把 `model_type` 改成 `"remote"`——让 Hub 仓不被任何内置架构加载器认领，只能走 trust_remote_code 路径；`modeling_remote.py` 的分类头 `__init__` 绕开 super 链直调 `LlamaPreTrainedModel.__init__` 手动组装（父类 MRO 会再触发一次 trust_remote_code 确认）。`_remote_code/__init__.py` 是全目录六个 `__init__` 里唯一带注释的（三行注释、零代码）——本目录就是 Hub 仓的源文件，被当子包加载后**逐字推上 Hub**（`scripts/generate_tiny_models/for_causal_lm/_remote_code/__init__.py:15`）。

**层 16 七件**：`add_copyrights.py` 的版权头是年份动态拼的 f-string（`scripts/add_copyrights.py:21`），非常规路径返回 None，None 混进 `all()` 同样触发 `sys.exit(1)`——CI 判失败（`scripts/add_copyrights.py:85`）。`generate_harmony_dataset.py` 的 `reasoning_effort` 出现 57 处（grep 现数）＝19 行 × 3 个数据集按 low→medium→high 循环，`model_identity` 恒为 "You are Tiny ChatGPT"（`scripts/generate_harmony_dataset.py:74`）。`generate_toolcall_dataset.py` 的 docstring 写默认仓 `trl-internal-testing/zen`，字段实际默认 `trl-internal-testing/toolcall`（`scripts/generate_toolcall_dataset.py:45`）——docstring 滞后，以字段为准；八个硬编码假工具经 `get_json_schema` 包装成 schema（`scripts/generate_toolcall_dataset.py:153`）。zen 三件按 `config_name` 分片推送：zen 12 片、zen-image 6 片、zen-multi-image 5 片（多图版无 `implicit_prompt_preference`），默认仓各在字段行（`scripts/generate_zen_dataset.py:44`、`scripts/generate_zen_image_dataset.py:48`、`scripts/generate_zen_multi_image_dataset.py:48`）；两份 19 元 `label` 字面量（`scripts/generate_zen_dataset.py:313` 与 `scripts/generate_zen_dataset.py:581`）是偏好数据的真值锚。`log_reports.py` 逐行解析 pytest 的 line-json 报告（`scripts/log_reports.py:27`），标题取 `TEST_TYPE` 环境变量（`scripts/log_reports.py:57`），glob 全部 `*.log`（`scripts/log_reports.py:59`），失败测试 tabulate 成 grid 表、处理完把日志文件删掉（`scripts/log_reports.py:79`）。

**层 17 两份 Dockerfile**：同基座 `pytorch/pytorch:2.8.0-cuda12.8-cudnn9-devel`。开发镜像（`docker/trl-dev/Dockerfile:4`）从 GitHub 主干直装 `trl[liger,peft,vlm]`——永远跟踪未发布的 main；发布镜像多一行 `ARG VERSION`，从 PyPI 按版本钉住装 `trl[liger,peft,vlm]==${VERSION} kernels trackio`（`docker/trl/Dockerfile:2`）。两文件 diff 实测 4 行（`diff | grep -cE '^[<>]'` 口径）。

## 3. 外部连接

- 消费关系（git grep 现数）：`trl-internal-testing` 全仓 51 个文件引用＝tests/ 38〔未入图〕＋docs/source 3〔未入图〕＋scripts 内部互引 10；`trl/` 包内零引用——本带是纯下游基建。工厂产物 `tiny-RemoteForCausalLM` 被 15 个 trainer 测试文件以 `trust_remote_code=True` 消费（tests/〔未入图〕）。
- 图谱内部：61 个生成脚本各有 imports 边指向 `_common.py`（终图现数）——星型依赖，公共件改动波及全体；例外仅 4 条（`remote_for_causal_lm.py` 与 `modeling_remote.py` 指向 `_remote_code/` 两件、`qwen3_moe_for_causal_lm_response_template.py` 指向 `trl/__init__.py`）。
- `_common.py` 读 `pyproject.toml` 文本抽 floor 版本——scripts 层对打包元数据的唯一依赖边。
- `log_reports.py` 的调用方是 slow-tests 工作流的两处步骤（.github/〔未入图〕），输出进 `GITHUB_STEP_SUMMARY`。
- 两份 Dockerfile 的 extras 集合（liger／peft／vlm）与 `pyproject.toml` 的 optional-dependencies 同名联动。

## 4. 数据流

**tiny 模型流**（README 钉的七步）：版本检查 → `set_seed` → 构建随机权重 tiny 模型 → smoke_test 前向 → dtype 对账 → config diff 打印 → 单 commit 推 Hub（默认跳过已存在，`--create-pr` 开 PR）。消费端在 CI：测试按仓库名从 Hub 拉，本地不生成。**数据集流**：zen 系三个脚本各自构造对话／偏好／图文样本，按 `config_name` 分片推到同一 Hub 仓；harmony 生成三个 effort 档的对话数据；toolcall 包装八个假工具的工具调用轨迹。**CI 汇总流**：pytest line-json 报告落 `*.log` → `log_reports.py` 表格化 → 写进 GitHub 步骤摘要、删源文件。**镜像流**：发布流程给 `ARG VERSION` 喂版本号 → PyPI 钉版安装；开发者日常用主干直装镜像。

## 5. 设计决策

- **随机权重＋真实分词器**：tiny 模型测的是「训练循环与 config 正确性」，不测模型质量——权重随机、tokenizer／processor 用真的，测试才能既快又贴近真实输入格式。
- **版本精确钉扎**：向后兼容不向前（`scripts/generate_tiny_models/README.md:52`）——tiny 模型必须用最老可用版本保存，floor CI 才载得动；这是「CI 跑下界」策略对生成端的必然约束。
- **播种是为了 Hub diff 干净**：`create_commit` 丢弃未变文件，无种子则每次权重必变、任何再生成都会开出无意义 PR；有种子时 config-only 改动产出 config-only diff（`scripts/generate_tiny_models/README.md:58`）。README 同时诚实标注边界：种子固定 RNG 流、不固定 torch——torch 升级仍可能改变权重。
- **禁止直推 main**：一切更新走 PR（`scripts/generate_tiny_models/README.md:40`）——Hub 上的测试夹具也有评审面。
- **`add_copyrights` 宁可误报不漏报**：非常规路径返回 None 也算失败——版权头检查的语义是「全部文件必须有头」，None 混入恰好保持了这个语义的严格性。
- **数据集与模型同 org**：`trl-internal-testing` 统一收纳模型与数据集，测试里的引用前缀单一。

## 6. 新人提示

- 新增 tiny 模型照 README 五步走（`scripts/generate_tiny_models/README.md:64`）：按类名后缀选子目录 → 抄最近的脚本改 → 模型晚于 floor 就显式钉版本 → 保留 `set_seed` → 推之前先看 smoke_test 与 config_diff 输出。
- 跑脚本用 `python -m` 模块路径（`scripts/generate_tiny_models/README.md:21`），不是直接 `python scripts/...`（相对 import 会断）。
- 重推前先想清楚：没改任何东西的重推应当是 no-op；如果开出了权重 diff，先查是不是环境里的 torch 变了。
- `generate_toolcall_dataset.py` 的默认仓以字段为准（`scripts/generate_toolcall_dataset.py:45`），别照 docstring 抄。
- 偏好数据改标签时两份 19 元 `label` 字面量都要对（`scripts/generate_zen_dataset.py:313` 与 `scripts/generate_zen_dataset.py:581`），它们是隐式配对的两半。
- 本地复现 CI 失败：先确认 transformers 版本与脚本钉的精确一致（`scripts/generate_tiny_models/_common.py:62`），版本漂移是这个工厂最常见的假故障源。
