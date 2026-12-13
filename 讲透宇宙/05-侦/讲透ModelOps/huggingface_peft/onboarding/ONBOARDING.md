# huggingface/peft 源码 ONBOARDING

> 基于本仓 HEAD `eb74a79a4b6ab7f1e4afe7a54a7d862c36d34ecc`（提交日期 2026-09-29）的静态源码阅读。图谱：仓内 `.understand-anything/knowledge-graph.json`（1,974 节点／3,846 边／16 层／16 步导览）。

## 1. 这是什么项目

PEFT（Parameter-Efficient Fine-Tuning，参数高效微调）是 Hugging Face 生态的微调方法库：把一个已训练的 `nn.Module`「就地改装」成只训练少量新增参数的模型，其余权重全部冻结。版本 `0.21.1.dev0`（`setup.py:18`、`src/peft/__init__.py:15`），要求 `python_requires=">=3.10.0"`（`setup.py:67`），核心依赖十项（`setup.py:68-79`：`torch>=1.13.0`、`accelerate>=0.21.0`、`huggingface_hub>=0.25.0`、`transformers`、`numpy>=1.17`、`packaging>=20.0`、`psutil`、`pyyaml`、`tqdm`、`safetensors`）。

方法版图由两张枚举划定：`PeftType` 45 个成员（`src/peft/utils/peft_types.py:19`）与 `TaskType` 6 个成员（`src/peft/utils/peft_types.py:106`）。`src/peft/tuners/__init__.py:15-78` 共 46 条子包导入——45 个提供 Config/Model（或 Encoder）的算法子包，外加 `.mixed` 的 `MixedModel`；`__all__` 109 项（`src/peft/tuners/__init__.py:81` 起）。按数学形态可归为八大谱系：低秩 LoRA 生态（lora 及其变体）、自适应/路由（adalora、xlora、poly 等）、随机基共享（vera 族）、乘积分解（loha/lokr/glora）、正交旋转/子空间（oft/boft/hra/osf/psoft/road）、谱域/稀疏支撑（fourierft/waveft/c3a/miss/shira/supertuning）、轻量缩放/偏置/词元（ia3/beft/ln_tuning/trainable_tokens/shadow）、提示学习/KV 前缀（prompt_tuning 四件套、cartridge、cpt、adaption_prompt），另有 3 个专用优化器（LoRA+、LoRA-FA、黎曼，图谱层 4）。

## 2. 五分钟架构

三条主线贯穿全仓：

**主线一：注入与包装。** 用户调 `get_peft_model(model, config)`（`src/peft/mapping_func.py:105`）→ `PeftConfig` 描述方法与目标模块 → 按 `TaskType` 映射到 `PeftModel`（`src/peft/peft_model.py:134`）或六个任务子类（`src/peft/peft_model.py:1805` SequenceClassification、`src/peft/peft_model.py:2055` CausalLM、`src/peft/peft_model.py:2396` Seq2SeqLM、`src/peft/peft_model.py:2647` TokenClassification、`src/peft/peft_model.py:2877` QuestionAnswering、`src/peft/peft_model.py:3129` FeatureExtraction），也可用 `PeftMixedModel` 混用多方法 → 具体方法落到 `BaseTuner`／`BaseTunerLayer`（`src/peft/tuners/tuners_utils.py`，2,800 行）或提示学习一族的 `BasePromptEncoder`。注册表是 `src/peft/mapping.py:30-33` 的四张空 dict，靠各子包 `__init__.py` 调 `register_peft_method` 填充。

**主线二：存取与热替换。** `save_pretrained`/`from_pretrained`/`AutoPeftModel` 走 `src/peft/utils/save_and_load.py`（993 行）——键名还原沿模块树实走而非字符串替换（`src/peft/utils/save_and_load.py:860-865`）；`auto.py` 用导入白名单拦安全风险（`src/peft/auto.py:55-61` 四项：diffusers/lerobot/megatron-core/transformers，`src/peft/auto.py:64-73` 校验函数）。`src/peft/utils/hotswap.py`（723 行）支持 torch.compile 图不重编原地换秩；`src/peft/utils/transformers_weight_conversion.py` 仅支持 v4→v5 单向权重转换（`src/peft/utils/transformers_weight_conversion.py:140-141`、`src/peft/utils/transformers_weight_conversion.py:167-168`、`src/peft/utils/transformers_weight_conversion.py:195-196` 三个 `reverse_op` 全部 raise NotImplementedError）。

**主线三：量化统一桥。** 旧模式是每种量化后端写一套 PEFT 层子类（LoRA 有 9 个：aqlm/awq/bnb/eetq/gptq/hqq/inc/te/torchao，见图谱层 6）；2026 年新抽象 `QuantizationBackend`（`src/peft/utils/quantization_utils.py:44`）已有五实现（`src/peft/utils/quantization_utils.py:99` ForwardOnly、`src/peft/utils/quantization_utils.py:123` Bnb8bit、`src/peft/utils/quantization_utils.py:149` Bnb4bit、`src/peft/utils/quantization_utils.py:182` Hqq、`src/peft/utils/quantization_utils.py:206` Torchao），vera 等新方法已改走该协议。

## 3. 目录地图

图谱 16 层归并成 7 组（层名与文件数取自 `onboard-input.json`）：

- **工程底座（图谱层 1，10 文件）**：`setup.py`、`Makefile`、`pyproject.toml` 等仓根配置与 `README.md`、`CONTRIBUTING.md`、`SECURITY.md`；`AGENTS.md` 与 `CLAUDE.md` 均为指向 `.ai/AGENTS.md` 的符号链接。
- **API 门面（图谱层 2，11 文件）**：`src/peft/__init__.py`（`__all__` 154 项）、`config.py`、`mapping.py`/`mapping_func.py`、`peft_model.py`（3,535 行）、`mixed_model.py`、`auto.py`、`helpers.py`、`import_utils.py`、`functional.py` 与类型标记 `py.typed`。被图谱层 3–14 其余 12 个代码层全部导入。
- **横切工具（图谱层 3，14 文件＋图谱层 4，4 文件）**：`utils/` 下 peft_types、constants、other、save_and_load、hotswap、quantization_utils、integrations、loftq_utils、merge_utils、incremental_pca、transformers_weight_conversion 等，加 `optimizers/` 三件。
- **调优器基座（图谱层 5，6 文件）**：`tuners/__init__.py`、`tuners_utils.py`、`_buffer_dict.py`、`lycoris_utils.py`、`mixed/`。
- **方法家族（图谱层 6–13，合计 218 文件）**：LoRA 生态（层 6，25 文件）→ 自适应路由（层 7，30）→ 随机基共享（层 8，30）→ 乘积分解（层 9，29）→ 正交子空间（层 10，29）→ 谱域稀疏（层 11，29）→ 轻量旁路（层 12，22）→ 提示学习（层 13，24）。跨层导入方向固定：各家族层导入基座层 5 与工具层 3、门面层 2。
- **运维与镜像（图谱层 14＋15，13 文件）**：`scripts/` 10 个脚本＋两套 Dockerfile。
- **DeepWiki 快照（图谱层 16，39 文件）**：2026-11-17 抓取的 35 页正文＋4 个索引文件，读时须对源码（见第 7 节勘误）。

## 4. 核心子系统深读

**① 包门面、配置与模型包装（图谱层 2）。** `src/peft/__init__.py` 是 barrel：常量→类→函数分组导出。`PeftConfig` 基类提供 `_check_and_remove_unused_kwargs` 前向兼容（`src/peft/config.py:37-49`：旧版本加载新配置时剥除未知 kwargs）。`auto.py` 的白名单闸防止 `auto_mapping.parent_library` 被用来执行任意模块导入（`src/peft/auto.py:64-73`）。`peft_model.py` 的 `PeftModel` 承载 save/load、适配器管理、prompt encoder 装配；`get_layer_status`/`get_model_status` 是查看适配器状态的窗口，内部函数名两处拼作 `check_irrgular`（`src/peft/peft_model.py:3314`、`src/peft/peft_model.py:3497`）。

**② 工具、存取、量化桥（图谱层 3）。** `other.py`（1,846 行）的 `infer_device` 实含 mlu 分支（`src/peft/utils/other.py:149-150`，探测在 `src/peft/utils/other.py:91-95`）；`src/peft/utils/constants.py:67` 的 LoRA 40 键主表被 26 条 `.copy()` 复用（25 个唯一映射名，其中 C3A 在 `src/peft/utils/constants.py:112` 与 `src/peft/utils/constants.py:150` 重复定义、后者覆盖前者；另有 FROD/PVERA 从 VERA 表二次 copy）。`src/peft/import_utils.py:24-40` 顶部 7 个 transformers 版本布尔常量支撑跨版本分支。

**③ 调优器基座与混合容器（图谱层 5）。** `BaseTuner.__init__` 的 XLORA 跳过分支 `if peft_config != PeftType.XLORA or …`（`src/peft/tuners/tuners_utils.py:343`）把配置对象与枚举成员比较、恒为真，属历史死代码。`_buffer_dict.py` 的 `BufferDict` 注释明言等 pytorch#37385 合入即删（`src/peft/tuners/_buffer_dict.py:8`）。`src/peft/tuners/lycoris_utils.py:66` 的 `other_param_names` 六项是 loha/lokr 公共基类契约。`src/peft/tuners/mixed/model.py:41` 声明六种可混用 PeftType，`src/peft/tuners/mixed/model.py:42-48` 的 PREFIXES 只有五个前缀（无 adalora）。

**④ LoRA 主力生态（图谱层 6）。** `layer.py`（2,852 行）覆盖 Linear/Embedding/Conv/`MultiheadAttention`/MoE `ParamWrapper` 全形态；基类 `loftq_init(self, adapter_name, config)`（`src/peft/tuners/lora/layer.py:655`）与三处调用 `self.loftq_init(adapter_name)`（`src/peft/tuners/lora/layer.py:1332`、`src/peft/tuners/lora/layer.py:1724`、`src/peft/tuners/lora/layer.py:2566`）签名不符——LoftQ 初始化路径会 TypeError。`model.py` 的 `_create_new_module`（`src/peft/tuners/lora/model.py:499-564`）是 13 个 dispatch_* 的有序先命中先用链；DTensor 张量并行要求 transformers>=5.17.0（`src/peft/tuners/lora/model.py:114-115`）。`config.py`（1,353 行）12 个 dataclass、主类 `LoraConfig` 在 `src/peft/tuners/lora/config.py:514`。

**⑤ 专用优化器（图谱层 4）。** `create_loraplus_optimizer`（`src/peft/optimizers/loraplus.py:32`）、`create_lorafa_optimizer`（`src/peft/optimizers/lorafa.py:231`）、`create_riemannian_optimizer`（`src/peft/optimizers/riemannian.py:110`），独立于 tuner 家族、不被门面再导出。

**⑥ 其余七大方法家族（图谱层 7–13）。** 各家族的代表与深读入口见 explain-06 至 explain-11。关键分野是 merge/unmerge 可逆性：lora/loha/lokr/shira 等做加/减可逆合并；deft 用非持久小因子缓存精确恢复；peanut 快照恢复；glora 代数逆；shadow/lily/poly 在 API 层声明不可合并。

**⑦ 运维能力矩阵与镜像（图谱层 14–16）。** `scripts/generate_method_capabilities.py`（769 行）对全部注册方法跑 13 类能力检查生成能力矩阵；`scripts/check_doc_coverage.py`（597 行）用 griffe 守 API 文档覆盖门禁；`scripts/triage_prs.py`（380 行）自动分诊 PR。Docker 见第 6 节；DeepWiki 快照勘误见第 7 节。

## 5. 新人第一周路线（16 步导览排 5 天）

图谱 16 步导览天然分五天：

- **Day 1（步骤 1–3）**：工程底座→门面与安全自动加载→`get_peft_model` 与六任务子类。读懂「一个方法如何被注册与发现」：`register_peft_method` 写四张表，`mapping.py` 持有映射。
- **Day 2（步骤 4–5）**：横切工具（存取/热替换/v4→v5 转换）→调优器基座 `BaseTuner`/`BaseTunerLayer` 与 `BufferDict`。动手：`make quality`（`CONTRIBUTING.md:89`）跑 lint；文档覆盖检查的说明在 `CONTRIBUTING.md:93`。
- **Day 3（步骤 6–8）**：LoRA 核心（layer/config/model）→量化后端桥→三个专用优化器。对照 explain-04/05。
- **Day 4（步骤 9–12）**：自适应路由族→随机基共享族→乘积分解族→正交子空间族。重点对比各家共享参数策略与序列化。
- **Day 5（步骤 13–16）**：谱域稀疏族→轻量旁路族→提示学习族→运维脚本与 Docker。通读 `README.md` 方法总览收尾。

注意：`tests/`、`examples/`、`docs/source/`、`.github/` 均未入图（见 `.understand-anything/.understandignore`），本文档不给它们的行号锚；动手命令以 `Makefile`、`setup.py`、`README.md`、`CONTRIBUTING.md` 真有的为准。

## 6. 构建、测试与发布

- **依赖与 extras**：核心十项见上；`requirements.txt`（15 行）全无版本约束且含 `peft` 自身（`requirements.txt:6`）。quality extras 带 `griffe` 供文档覆盖脚本使用。
- **Lint**：`pyproject.toml:27-40` ruff ignore 14 条（如 E501 交给 ruff-format、RUF012 允许可变默认值）；`required-version == 0.16.4` 与 `.pre-commit-config.yaml` 双处钉死。
- **测试**：`Makefile:23-54` 九个 GPU 目标（examples/core 各分单卡/多卡再交叉 bnb 八目标＋`tests_common_gpu`，后者排除 gemma 防 torch.compile 副作用）；`Makefile:66-76` 的 `tests_training` 十条 `accelerate launch` 覆盖 deepspeed/fsdp/fsdp2/tp 配置与 4bit/8bit 量化。
- **CI 与 AI 协作**：`AGENTS.md:13` 明言纯代码 agent PR 不允许（人类提交者须能端到端辩护）；`AGENTS.md:36` 定义 `@peft-triage approved` 自动分诊凭证。
- **镜像**：`docker/peft-cpu/Dockerfile` 注释声称 GPU 与 multi-staged（`docker/peft-cpu/Dockerfile:1-3`）但全文仅 `docker/peft-cpu/Dockerfile:5` 一个 FROM、且无 torch 安装行，实为单阶段 CPU 镜像；`docker/peft-gpu/Dockerfile` 是真两阶段（`docker/peft-gpu/Dockerfile:5` miniconda3 compile-image → `docker/peft-gpu/Dockerfile:29` nvidia/cuda:13.2.1-cudnn-devel-ubuntu24.04）。

## 7. 设计哲学与坑

- **安全优先的门面**：`auto.py` 白名单、prompt_tuning TEXT 初始化弹掉 `trust_remote_code`、`triage_prs.py` 防日志注入——库把「加载不可信制品」当一等风险面（`SECURITY.md` 亦明言信任边界）。
- **merge/unmerge 可逆性分谱**：加减可逆（lora/loha/lokr/shira）、缓存精确恢复（deft/peanut）、代数逆（glora）、API 层拒绝（shadow/lily/poly）。共享参数方法的序列化靠 `save_projection`/`save_indices` 等开关控制投影是否入 state_dict——工程取舍是「重生成确定性 vs checkpoint 体积」。
- **注释与实现打架（源码样本）**：`docker/peft-cpu/Dockerfile:1-3` 与实际相反；`src/peft/mixed_model.py:130` 注释称与 `PeftModel` 相同、但 `src/peft/mixed_model.py:143` 只乘 2 而 `PeftModel` 在 `src/peft/peft_model.py:962-968` 是 `2 * num_bytes`；`src/peft/tuners/gralora/model.py:30` docstring 抄 VeRA 忘改全称；`src/peft/tuners/miss/model.py:40` docstring 抄 HRA 忘改。
- **上游源码缺陷（实证样本）**：`src/peft/peft_model.py:2613` 在 try 内直接 return、跳过 `src/peft/peft_model.py:2619` 的 else 不恢复 `prepare_inputs_for_generation` 备份；`src/peft/peft_model.py:2241` 硬编码 `"default"` 适配器名；`src/peft/peft_model.py:1584` 的旧版 accelerate 防护被 `src/peft/peft_model.py:1605` 无条件赋值废掉；`src/peft/tuners/lora/layer.py:1332` 等三处 `loftq_init` 缺参。
- **DeepWiki 快照六处勘误（引用快照页口径时必对照本地源码）**：①`deepwiki/6.1-installation-and-setup.md:86`、`deepwiki/6.1-installation-and-setup.md:90` 称 Python 3.9+，`setup.py:67` 实为 >=3.10.0；②`deepwiki/6.2-testing-framework.md:148` 的 `infer_device` 清单漏 mlu；③`deepwiki/3.4-other-adapter-methods.md:248` 把 MiSS 写成 Minimal Subspace Search，仓内口径为 Matrix Shard Sharing（且 `src/peft/tuners/miss/model.py:40` 的 docstring 本身就抄错了 HRA）；④同页 `deepwiki/3.4-other-adapter-methods.md:249` HRA 全称与类名双错（本地 `src/peft/tuners/hra/model.py:26` 为 Householder reflection adaptation、`src/peft/tuners/hra/layer.py:28` 类名 `HRALayer`）；⑤同页 `deepwiki/3.4-other-adapter-methods.md:255` HiRA 实为 Hadamard 高秩适配（`src/peft/tuners/hira/config.py:31`）；⑥`deepwiki/wiki_full.md`（7,300 行）含 21 处代码块围栏内伪一级标题（首例 `deepwiki/wiki_full.md:231`），按行首井号切分必误判。

## 8. 深入索引

- 精讲 12 篇：`../explain/explain-01-root-facade-and-config.md` 至 `explain-12-scripts-docker-and-deepwiki-audit.md`，按图谱层 1–16 全覆盖 315 个入图文件。
- 图谱与中间产物：仓内 `.understand-anything/knowledge-graph.json`（终图）、`onboard-input.json`（精简输入）、`intermediate/batch-*.json`（61 件批产物）。
- DeepWiki 快照：仓内 `deepwiki/INDEX.md` 入口（39 文件，图谱层 16）。
