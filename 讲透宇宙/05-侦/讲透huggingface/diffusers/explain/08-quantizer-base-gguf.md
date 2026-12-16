# 08 · quantizers/base.py + gguf/gguf_quantizer.py：量化契约与 GGUF 后端——显存压缩的加载期魔法

> 源码：`src/diffusers/quantizers/base.py`（265 行）+ `quantizers/gguf/gguf_quantizer.py`（190 行）｜图谱：base.py 入边 20/出边 4，gguf 入边 3/出边 6，tour t10 首站。

## 一、角色定位

量化在 diffusers 里是**加载期行为**而非训练期技巧：`from_pretrained(..., quantization_config=...)` 时线性层被就地替换为量化版、权重以 4-8bit 落显存。ONBOARDING 钉版口径：quantizers 共 **8 目录 9 实现类**（bnb 双实现 4bit+8bit、torchao、GGUF、quanto、modelopt(FP8)、autoround、nunchaku(W4A4)、sdnq），由 `quantization_config.py:45` 的 `QuantizationMethod` 枚举（实测枚举体 L45-53）统一命名。`base.py:34` 的 `DiffusersQuantizer` 是全部后端的 ABC——docstring 明言"只服务于 `ModelMixin.from_pretrained` 内部"（L37-38）。GGUF 后端是理解契约的最佳样本：纯 torch 反量化、不依赖推理引擎，社区量化模型（city96 的 Flux GGUF 等）都走它。

## 二、内部结构

**DiffusersQuantizer（base.py）26 方法契约，四组**：

1. *构造（L54-66）*：收 `QuantizationConfigMixin`（L55）；`pre_quantized` 默认 True（L59）——diffusers 量化假设"权重已在 Hub 上量化好"，`requires_calibration` 方法配 `pre_quantized=False` 直接 raise（L61-66）。
2. *加载参数协商组*（小钩子全默认直通）：`update_torch_dtype`（L68）、`update_device_map`（L79，bnb 强制 "auto"）、`adjust_target_dtype`（L91，bnb 4bit 传 `CustomDtype.int4`）、`update_missing_keys`（L103）、`get_special_dtypes_update`（L113，不量化模块的 dtype 表）、`adjust_max_memory`（L133）、`maybe_update_loaded_keys`（L171）/`maybe_update_state_dict`（L174，改写 checkpoint 键名映射）。
3. *量化参数三件套*：`check_if_quantized_param`（L137，判断 state_dict 参数是否量化）、`create_quantized_param`（L151，造量化参数）、`check_quantized_param_shape`（L157，形状校验）——**在线量化（bnb/torchao）与离线量化（GGUF）的分水岭**：前者加载后现量化不需要这三件，后者靠它们解码预量化字节。
4. *生命周期*：`preprocess_model`（L190）打 `model.is_quantized=True`（L202）后调抽象钩子 `_process_model_before_weight_loading`（L248）——此刻模型还在 **meta device**（L193 注释），可自由换骨架；`postprocess_model`（L206）→ `_process_model_after_weight_loading`（L252）；`dequantize`（L219）删 `hf_quantizer` 还原（L227-228）；`is_serializable`/`is_trainable`（抽象）/`is_compileable` 三能力位（L254-263）；`get_cuda_warm_up_factor`（L232）等杂项。

**GGUFQuantizer（gguf_quantizer.py）14 方法**：

- *环境与协商*：`validate_environment`（L52）要求 accelerate≥0.26 与 gguf≥0.10（L53-60）；`adjust_target_dtype` 强制 `torch.uint8`（L68-71，GGUF 字节流容器 dtype）；`adjust_max_memory` 打九折（L63-66）；`update_torch_dtype` 默认给 `compute_dtype`（L73-76）。
- *解码三件套*：`check_if_quantized_param` 认 `GGUFParameter` 类型（L94-105）；`check_quantized_param_shape`（L78-92）用 `GGML_QUANT_SIZES[quant_type]` 把字节数反推逻辑形状（L85）与骨架比对——不匹配给出"期望 X 解码得 Y"的清晰报错（L87-90）；`create_quantized_param`（L107-140）核心：定位模块（L117）→ 命中 `modules_to_not_convert`/`keep_in_fp32_modules` 的参数**就地反量化**（L123-135，各配警告文案）→ 其余塞进 `module._parameters`（L137-140）。
- *骨架替换*：`_process_model_before_weight_loading`（L142-157）在 meta 阶段调 `_replace_with_gguf_linear`（L155）换 `GGUFLinear`；`_process_model_after_weight_loading` 空操作（L159）。
- *能力*：`is_serializable=False`（L162，GGUF 参数存不回 safetensors）、`is_trainable=False`（L166）、`is_compileable=True`（L170）；`_dequantize`（L174-189）整模型反量化，CPU 上的模型（开了 cpu offload）先搬加速器再搬回（L175-189）。

## 三、外部连接（图谱实证）

- **base.py 入边 20**：八个后端 quantizer 类的继承+文件引用边——全家族唯此一个父类。
- **出边 4**：→ `quantization_config.py`、→ `utils/__init__`。
- **gguf 入边 3**：`gguf/__init__.py` 与文件内；**出边 6**：→ `base.py:DiffusersQuantizer`（继承）+utils。
- 调用链上游：`ModelMixin.from_pretrained` 内 `get_quantizer` 按 config 实例化 → 01 篇管线层 `quantization_config`（L822 校验必须 `PipelineQuantizationConfig`）支持按组件字典下发；`quantizers/auto.py` 的 `from_dict/from_config`（L75/L96）做 config 反序列化路由。

## 四、数据流：一次 GGUF 加载的全程

用户 `DiffusionPipeline.from_pretrained(repo, quantization_config={"transformer": GGUFQuantizationConfig(compute_dtype=torch.bfloat16)})`：管线层包成 `PipelineQuantizationConfig`（01 篇 L822）→ `load_sub_model` 走到 transformer 时传给 `ModelMixin.from_pretrained` → `get_quantizer` 建 `GGUFQuantizer` → `validate_environment`（L52）查依赖 → dtype 协商（L73/L68）回灌加载器 → 模型以 meta device 建、`preprocess_model`（base L190）触发 `_replace_with_gguf_linear`（L155）换骨架 → 权重循环逐参数：`check_quantized_param_shape`（L78）验形 + `create_quantized_param`（L107）落位（排除名单内就地反量化，L123-135）→ `postprocess_model` 空过 → 推理时 `GGUFLinear.forward` 惰性反量化到 compute_dtype（`gguf_conversion.py` 的 `dequantize_gguf_tensor`）。显存里躺 uint8 字节、计算时才还原 bf16——8bit 约省一半、Q4 约 1/4。

## 五、设计决策

1. **契约全默认直通**：26 方法里 20 个有默认实现，后端只覆写需要的——GGUF 只写 14 个；ABC 抽象的只有生命周期两钩子+两能力位（L248-260）。
2. **meta-device 骨架替换窗口**：`before_weight_loading` 钩子运行在权重落显存之前（L193 注释），换线性层不产生搬运浪费。
3. **协商钩子组（dtype/device_map/max_memory）**：把"量化后端对加载参数的副作用"声明化，主流程无需 if-else 每个后端——与 06 篇 guider 声明制同一哲学。
4. **GGUF 排除名单就地反量化**（L123-135）：嵌入层/norm 等小参数量化不划算，排除+反量化一气呵成，两类原因配不同警告文案。
5. **`is_serializable=False` 诚实声明**（L162）：GGUF 参数写不回 safetensors，`save_pretrained` 前据此拦截——能力位而非异常。

## 六、新人提示

- 读码顺序：base.py 类 docstring（L35-49）→ L190-217（preprocess/postprocess）→ GGUF 的 `create_quantized_param`（L107-140）→ 对照 `bnb_quantizer.py:44`（4bit 在线量化版）。
- 坑：GGUF 模型 `save_pretrained` 会因 `is_serializable=False` 失败——先 `dequantize`（base L219）再存。
- 勘误：ONBOARDING 说 `base.py:34` 契约 26 方法——实测类内 def/property 恰 26 个，口径一致；"9 实现类"里 bnb 占两个（4bit+8bit），别写成"9 后端"（目录 8 个）。
- `check_quantized_param_shape`（L78）的报错是排查"GGUF 文件与 config 不匹配"的第一现场。
- 社区 GGUF 文件（`flux1-dev-Q4_0.gguf` 等）配 `FromSingleFileMixin.from_single_file`（09 篇）加载时同进这条链——单文件+量化是常见组合拳。
- 接新后端三处缺一不可：继承 DiffusersQuantizer、`QuantizationMethod` 枚举（L45）加值、`auto.py` 路由注册。
