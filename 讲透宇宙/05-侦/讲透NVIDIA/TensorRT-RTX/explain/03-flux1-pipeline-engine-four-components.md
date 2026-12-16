# 03 · flux1.dev：FluxPipeline 与 Engine 四组件

> 对象：`demo/flux1.dev/pipelines/flux_pipeline.py`（1111 行）+ 四组件 Engine/EngineMetadata/flux_model/flux_params，ONNX 路线的完整文生图管线。

## 角色定位

FluxPipeline 是 Pipeline ABC 的唯一完整实现，把 FLUX.1-dev 四模型（clip/t5 编码器、transformer 去噪、vae 解码）串成 text→image 管线，兼容三种引擎来源：ONNX 缓存、ONNX 重编译、safetensors 原生构建（weightless）。Engine 是引擎封装（构建/加载/激活/推理），EngineMetadata 是"要不要重编译"的裁判，flux_model 四类是 shape 供应商。

## 内部结构（带行号）

**FluxPipeline**（`flux_pipeline.py:57`）：

- `ENGINE_EXECUTION_ORDER = ("t5_text_encoder", "clip_text_encoder", "transformer", "vae_decoder")`（:60）——managed weights 的注册与执行序，t5 先行。
- `__init__`（:62-118）：weight_offload ∈ {none,buffer,vmm}（:92-93），pinned_host 必须搭配 offload（:94-95），offload 要求 TRT-RTX≥1.7（:102-103）；scheduler 从 HF 拉配置（:106-108）。
- `_prepare_engine`（:203-313）是缓存裁判现场：ONNX 缺失→registry 查仓 acquire（:229-246）；引擎存在→`metadata_manager.check_engine_compatibility`（:258-263），不兼容就 delete+rebuild（:272-275）；构建走 `Engine.build`（:300-308）。offload 模式改走 `_prepare_weightless_engine`（:315-336）：下载 checkpoint（:320）、建 weightless plan（:331-333）、记下 (checkpoint, source_id) 供调度器注册（:336）。
- `_initialize_weight_offloading`（:338-387）：建 stream（:341）、按 max workspace cudaMalloc（:345-346）、构造 ManagedWeightsScheduler（:350-355）、逐引擎 register（:360-372，backup=.weights.bin :368、manifest=.weights.json :369）、configure_memory_pool（:373），再"初始化→激活→立即卸载"循环（:377-386）——**上下文建好但权重不驻留**。
- `load_engines`（:389-499）：硬件闸门——offload 模式 fp8 需 compute capability≥(8,9)（Ada，:412-413）、fp4 需≥(12,0)（Blackwell，:414-415），非 offload 只告警放行（:416-425）；dynamic 模式下 VAE 强制 static 降 VRAM（:456-458）；`set_pipeline_models` 记账（:468）。
- `refresh_engines`（:501-596）：逐引擎查元数据兼容性（:521-541），要刷新的重编译后按 workspace 是否变大决定重分配共享内存+全量重激活或仅 reactivate（:564-595）。
- 推理四板斧：`encode_prompt`（:728-819，CLIP 取 pooled、T5 取 hidden，截断告警 :769-783）；`denoise_latents`（:821-908）：sigmas linspace（:835）、按 image_seq_len 算 shift μ（`calculate_shift` :44-54）、fp16 才开 autocast（:863-866）、每步 transformer 推理（:886-895）+ scheduler.step（:900）；`decode_latents`（:910-931）VAE 缩放+shift 因子（:913-915）；`infer`（:933-1057）总装：分辨率 16 倍数（:959-960），四段 `use_weights` 逐阶段装卸（:989-1032）。pack/unpack/latent ids 三静态方法拷自 diffusers v0.30.1（注释锚 :1072/:1081/:1094）。

**Engine**（`demo/utils/engine.py:78`）：导入期把 `POLYGRAPHY_USE_TENSORRT_RTX=1` 写进环境（:38-41）并硬性要求 polygraphy≥0.49.24（:47-48）；`_validate_input_profile`（:105-138）强制 profile 静态（纯 int）或动态（恰好 3 个 int 列表）且全 dict 风格一致，并与 static_shape 互检（:152-155）；`build`（:140-212）拼 `polygraphy convert … --trt-min/opt/max-shapes` 子进程执行（:158-198），成功后落元数据（:201-208）；`activate`（:254-305）三分支：注入共享 device_memory（:284-287）/延迟分配（:288-291）/独立 workspace（:292-296），CUDA graph 策略在 :259-260，JIT 耗时记账（:300-305）；`allocate_buffers`（:330-369）按 shape dict 建 torch tensor 并 set_input_shape（:348）；`infer`（:391-406）copy_→set_tensor_address→execute_async_v3 三步。

**EngineMetadata**（`demo/utils/engine_metadata.py`）：Manager.save_metadata 落 dict（:116-145，含 tensorrt_version :133）；check_engine_compatibility（:156-262）四重门——TRT 版本（:177-183）、文件名 `_static.` 与静/动模式（:186-191）、静态精确比对（:196-206，先 `_normalize_shapes_for_comparison` :280-300 归一）或动态区间逐维（:207-248）、extra_args 集合（:251-257）。

**flux_model**（`demo/flux1.dev/models/flux_model.py`）：FluxTransformerModel（:30）从 diffusers `FluxTransformer2DModel.load_config` 冻结配置（:46-52），静态 profile（:63-76）与动态 min/opt/max 模板（:85-141，img_ids 只随 latent_dim 变 :126-130）；FluxTextEncoderModel 处理嵌套 text_config 兜底（:206-209）；FluxT5EncoderModel 用 d_model 默认 4096（:253）；FluxVAEModel 走 AutoencoderKL 配置（:277）。

## 外部连接

上游：utils barrel（Pipeline/Engine/registry/PathManager/ManagedWeightsScheduler，`flux_pipeline.py:35-39`）；diffusers/transformers 提供 scheduler、tokenizer（:28/:34）与模型 config；下游：`flux_demo.py` CLI 与 `flux_demo.ipynb`（33 cells，图谱按 cell 解析）。测试：`test_flux_pipeline.py`、`test_flux_dynamic_offload.py`、`test_flux_quantization.py`（fp8/fp4 闸门）。

## 数据流

prompt → tokenizer/tokenizer2（:177-188）→ t5/clip 引擎 → embeds → randn latents（:1015-1023）→ pack（:1076-1078）→ 循环{transformer 推理→scheduler.step}×N → unpack（:1089-1091）→ vae 引擎 → images → uint8 落盘（:1040-1053）。offload 模式下每段由 `use_weights` 包住：开始恢复权重、结束卸载归还池。

## 设计决策

1. **三条引擎来源共用一套激活/推理面**：ONNX 与 weightless 只差 `_prepare_engine` 分叉（:217-220），后面 Engine.activate/infer 完全一致。
2. **硬件闸门宽严分档**：offload 模式 fp8/fp4 直接 raise，普通模式只告警放行（:411-425）。
3. **VAE 永远 static**（dynamic 时 :456-458）：解码器 shape 变化收益小、VRAM 代价大。
4. **元数据驱动重编译**：宁可编译慢一次，不让错误引擎上线。
5. **JIT 计时入日志**（engine.py:302-304）：runtime cache 的收益可观测。

## 新人提示

读码顺序：`infer`（:933）顺数据流往下，遇到 `_use_model_weights`（:196-201）就懂 offload 的阶段边界。坑三条：offload 模式 `_get_validated_input_shapes`（:598-639）拒掉静态引擎外的一切 shape 变化（:602-603）；`refresh_engines` 在 offload 模式直接 return False（:511-515，原生引擎按 shape 专化）；extra_args 与 safetensors 路线互斥（:318-319/:427-429）。勘误：`pipeline.py:94` assert 消息不插值；`engine_metadata.py:58` 的 `is_compatible_with` 双分支同值且全仓无人调用，真正裁判是 Manager 的 dict 比对。
