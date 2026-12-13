# explain-01 · 仓根配置与门面层：从工程底座到 PeftModel

> 覆盖图谱层 1（仓根工程配置与协作文档，10 文件）＋图谱层 2（包门面、配置、映射与模型包装，11 文件）。

## 1. 角色定位

这两层是「用户看到的一切」与「工程怎么跑起来」的总和。图谱层 2 是库的公共 API 面：`src/peft/__init__.py` 作 barrel 再导出 154 个名字，其中 `src/peft/__init__.py:17-26` 一次导入 `auto.py` 的七个 `AutoPeftModel*` 类与 `MODEL_TYPE_TO_PEFT_MODEL_MAPPING`。`src/peft/peft_model.py`（3,535 行）是全仓最大文件，承载 `PeftModel` 基类（`src/peft/peft_model.py:134`）与六个任务子类；`src/peft/__init__.py:15` 声明 `__version__ = "0.21.1.dev0"`。图谱层 1 是 CI/lint/协作规范的地基；`AGENTS.md` 与 `CLAUDE.md` 均是指向 `.ai/AGENTS.md` 的符号链接，内容同一。图谱 imports 边显示：图谱层 2 被图谱层 3–14 其余全部 12 个代码层导入，是全图第一枢纽。

## 2. 内部结构

**仓根十件（图谱层 1）。** `setup.py:18` 定版 `0.21.1.dev0`；`setup.py:63-65` 的 `package_data` 把 `py.typed` 与 `tuners/boft/fbd/fbd_cuda.cpp`、`tuners/boft/fbd/fbd_cuda_kernel.cu` 两个 CUDA 源打进轮子——这是 BOFT 快速块对角扩展就地编译的物质基础；`setup.py:67` 要求 Python>=3.10.0、`setup.py:68-79` 十项核心依赖（torch>=1.13.0、accelerate>=0.21.0、huggingface_hub>=0.25.0、transformers、numpy>=1.17、packaging>=20.0、psutil、pyyaml、tqdm、safetensors）；`setup.py:21-27` quality extras 四项，其中 `griffe` 的注释明言供 `scripts/check_doc_coverage.py` 使用；`setup.py:97` 起是发版检查单注释（改版本→搜 TODO→提 Release PR）。`pyproject.toml:1-4` 声明 `[tool.black]` 仅 `hf-doc-builder` 使用（line-length 119、py310）；`pyproject.toml:27-40` ruff ignore 14 条（E501 交给 ruff-format、RUF012 允许可变默认值、BLE001 允许裸 Exception 等）。`.pre-commit-config.yaml:2-8` 钉 ruff-pre-commit v0.16.4（`--fix` 与 ruff-format 两钩子），`.pre-commit-config.yaml:9-13` pre-commit-hooks v4.6.0（check-merge-conflict、check-yaml）。`Makefile:3` 的 check_dirs 覆盖 src/tests/examples/docs/scripts/docker；`Makefile:8-12` `make quality` 四连（ruff check、ruff format --check、doc-builder style --max_len 119、`./scripts/check_doc_coverage.py`）；`Makefile:20-21` `make test` 用 pytest -n 3。`requirements.txt:6` 是 `peft` 自身——15 行全无版本约束，这是开发装法而非发布依赖清单。`README.md` 是方法总览入口，`SECURITY.md:75-80` 定义信任边界。

**门面十一件（图谱层 2）。** 除顶层 barrel `src/peft/__init__.py` 外分四组主件与四件辅助：①注册与分发——`src/peft/mapping.py:30-33` 四张空 dict 注册表（PEFT_TYPE_TO_CONFIG_MAPPING／PEFT_TYPE_TO_TUNER_MAPPING／PEFT_TYPE_TO_MIXED_MODEL_MAPPING／PEFT_TYPE_TO_PREFIX_MAPPING），靠各 tuner 子包的 `register_peft_method` 填充；`src/peft/mapping_func.py:105` `get_peft_model` 七参签名（`adapter_name="default"`、`mixed=False`、`autocast_adapter_dtype=True`、`revision=None`、`low_cpu_mem_usage=False`）。②配置——`src/peft/config.py:77` `PeftConfigMixin(PushToHubMixin)` 承载 save/load/版本戳等公共方法，`src/peft/config.py:355` `PeftConfig(PeftConfigMixin)` 在其上加五个字段。③自动加载——`src/peft/auto.py:197` 至 `src/peft/auto.py:227` 七个 `AutoPeftModel*` 类（基类 AutoPeftModel＋CausalLM/Seq2SeqLM/SequenceClassification/TokenClassification/QuestionAnswering/FeatureExtraction 六任务版）。④模型包装——`src/peft/peft_model.py` 与 `src/peft/mixed_model.py:67` `PeftMixedModel(PushToHubMixin, torch.nn.Module)`。辅助四件：`src/peft/functional.py:26-34` 的 `__all__` 七项轻量 API 面（cast_adapter_dtype、delete_adapter、get_peft_model_state_dict、inject_adapter_in_model、set_adapter、set_peft_model_state_dict、set_requires_grad，从 mapping/tuners_utils/utils 三处再导出）；`src/peft/helpers.py` 十个公开定义（七个函数与三个类）——`update_forward_signature`（`src/peft/helpers.py:33`）、`update_generate_signature`（`src/peft/helpers.py:67`）、`update_signature`（`src/peft/helpers.py:108`）、`check_if_peft_model`（`src/peft/helpers.py:143`）、`rescale_adapter_scale`（`src/peft/helpers.py:165`）、`disable_input_dtype_casting`（`src/peft/helpers.py:226`）、`MontecloraTrainerMixin`（`src/peft/helpers.py:262`）、`DoraCaching`（`src/peft/helpers.py:345`）、`KappaTuneSelector`（`src/peft/helpers.py:389`）与 `find_kappa_target_modules`（`src/peft/helpers.py:524`）；`src/peft/import_utils.py:24-40` 七个 transformers 版本布尔常量（ge_v5、ge_v5_1_0、ge_v5_4_0、ge_v5_6_0、ge_v5_13_0、le_4_53、ge_v5_17_0）；`src/peft/py.typed` 标记类型完备。

## 3. 外部连接

- 门面对内：`src/peft/mapping_func.py:105` 依 task_type 查表选六任务子类之一；`PeftModel.__init__` 内部按 `PEFT_TYPE_TO_TUNER_MAPPING` 实例化各方法 Model；`src/peft/mapping.py:47` `inject_adapter_in_model` 免包装注入（`functional.py` 再导出）。
- 门面对外：`AutoPeftModel.from_pretrained` 读配置里的 `auto_mapping.parent_library` 并 import——`src/peft/auto.py:64-73` `check_import_allowlist` 用白名单四项（diffusers/lerobot/megatron-core/transformers，`src/peft/auto.py:55-61`）拦截，防止 PEFT 被当作任意模块导入的跳板。
- 版本探测消费方：`src/peft/import_utils.py:24-40` 的布尔常量被 LoRA DTensor TP（要求 transformers>=5.17.0）等多处消费。
- 文档链：`CONTRIBUTING.md:93` 说明 `make quality` 会检查公共 API 是否全部入文档，呼应 `setup.py:21-27` 的 griffe 依赖。

## 4. 数据流

一次典型注入：`get_peft_model(model, LoraConfig(...))`（`src/peft/mapping_func.py:105`）→ 按 task_type 映射构造 `PeftModel` 或六子类（`src/peft/peft_model.py:1805` SequenceClassification、`src/peft/peft_model.py:2055` CausalLM、`src/peft/peft_model.py:2396` Seq2SeqLM、`src/peft/peft_model.py:2647` TokenClassification、`src/peft/peft_model.py:2877` QuestionAnswering、`src/peft/peft_model.py:3129` FeatureExtraction）→ `PeftModel.__init__` 查注册表拿 `LoraModel` 注入改写模块树。保存：`src/peft/peft_model.py:252` `save_pretrained`；加载：`src/peft/peft_model.py:432` `from_pretrained`、`src/peft/peft_model.py:1439` `load_adapter`；运行期管理：`src/peft/peft_model.py:1629` `set_adapter`、`src/peft/peft_model.py:946` `get_nb_trainable_parameters`、`src/peft/peft_model.py:1234` `get_layer_status`、`src/peft/peft_model.py:1262` `get_model_status`。`PeftMixedModel` 的对应实现 `src/peft/mixed_model.py:130` 标注「same as PeftModel」，但 `src/peft/mixed_model.py:143` 的 4bit 计数只乘 2，与 `PeftModel` 在 `src/peft/peft_model.py:962-968` 的 `2 * num_bytes` 并不等价——注释与代码失步的实例。

## 5. 设计决策

- **前向兼容优先**：`src/peft/config.py:37-49` `_check_and_remove_unused_kwargs` 让旧版本加载新版本存的配置时静默剥除未知 kwargs——牺牲严格性换 checkpoint 跨版本可读。版本戳由 `src/peft/config.py:57` `_get_commit_hash` 与 `src/peft/config.py:105` `_get_peft_version` 合作写入。
- **安全边界工程化**：`SECURITY.md:75-80` 把「加载不可信制品」定性为 documented risk 而非漏洞，同时承诺「绕过 safetensors/pin revision 防护才算漏洞」；`src/peft/auto.py:64-73` 白名单是该哲学在代码面的落地。
- **人机协作规范**：`AGENTS.md:13` 禁止纯代码 agent PR（人类提交者须能端到端辩护变更）；`AGENTS.md:36` 用 `@peft-triage approved` 评论作分诊凭证，与 `scripts/triage_prs.py` 呼应。
- **版本三钉**：ruff 0.16.4 同时钉死在 `setup.py:25`、`pyproject.toml` required-version 与 `.pre-commit-config.yaml:3`（`setup.py:24` 注释明确要求升级时三处同步）。
- **典型源码缺陷**（读码时应带着怀疑）：`src/peft/peft_model.py:2613` 在 try 块内直接 return，Python 语义下跳过 `src/peft/peft_model.py:2619` 的 else，`prepare_inputs_for_generation` 备份不恢复；`src/peft/peft_model.py:2241` `_cpt_forward` 硬编码 `"default"` 适配器名；`src/peft/peft_model.py:1584` 的旧版 accelerate 兼容检查被 `src/peft/peft_model.py:1605` 无条件赋值废掉；`src/peft/peft_model.py:3314` 与 `src/peft/peft_model.py:3497` 两处内部函数名拼作 `check_irrgular`（irregular 拼错）。

## 6. 新人提示

先读 `README.md` 方法总览建立词汇，再按 `get_peft_model` → `PeftModel` → 任一 tuner Model 的顺序跟一次注入。改门面代码前跑 `make quality`（`CONTRIBUTING.md:89`）；新增公共 API 必须同步文档否则 CI 挂（`CONTRIBUTING.md:93`）。`src/peft/import_utils.py` 的同类异常两种处置值得注意：`src/peft/import_utils.py:77-83` 对 optimum 探测失败「乐观假定版本够高」返回 True，而 `src/peft/import_utils.py:153-159` 对 torchao 同款异常返回 False——读依赖探测逻辑时别假设一致性。`src/peft/helpers.py:172-175` 明说 `rescale_adapter_scale` 的 multiplier∈[0,1] 严格等价 wise-ft（issue #1940），`src/peft/helpers.py:214-215` 无 `LoraLayer` 时抛 ValueError，只适用于 LoRA 系；`KappaTuneSelector` 的条件数口径 `kappa = S[0]/(S[-1]+1e-8)` 在 `src/peft/helpers.py:445-446`。
