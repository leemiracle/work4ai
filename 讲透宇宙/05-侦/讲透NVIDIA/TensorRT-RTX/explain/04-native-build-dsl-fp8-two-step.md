# 04 · 原生构建两路线：flux_network DSL 与 flux2 FP8 双步编译

> 对象：`demo/flux1.dev/flux_network.py`（823 行）+`flux_native_builder.py`+`demo/flux2/flux2_pipeline.py`（614 行），两条路线都绕开 ONNX。

## 角色定位

仓里"原生构建"有两个世代。**flux1 native**：`_Network` 强类型 DSL 从 safetensors 逐层手搭 FLUX，产出剥权重的 weightless plan 配 refit——managed_weights 的供给侧。**flux2**：FLUX.2 [klein] 4B 用 `torch.export.export`+`torch_tensorrt.dynamo.compile` 两步显式编译 FP8 transformer 换入 diffusers 管线——torch 图直通 TRT-RTX。docstring（`flux2_pipeline.py:17-28`）讲透分工：export 捕图（ModelOpt 把 FP8 quantizer 发射为 TRT quantize/dequantize 算子）、compile 转引擎（FP8 GEMM）。

## 内部结构（带行号）

**flux_network DSL**：

- `CheckpointWeights`（`flux_network.py:30`）：按 safetensors header 登记、按需范围读取（docstring :31；手解 8 字节 header :58-59），HF snapshot 符号链接只 stat 不读 payload；`_register_quantization_metadata`（:126-146）校验 nvfp4/float8_e4m3fn 元数据（NVFP4 scale 128×4 tile :138-140）；`refit`（:185 起）灌权重回引擎。
- `_Network`（`flux_network.py:236`）：构造即 STRONGLY_TYPED（:238），dtype 从 checkpoint 条目推断（:240-244）；28 个助手从 `out`（:250，None 即 raise "TensorRT rejected a layer"）、`input`（:255，带 profile 校验）、`constant/weight`（:283/:294）、`linear`（:357）到 `_quantized_linear`（:370）、`heads`（:498）、`attention`（:504）。weightless 模式用裸描述符做零拷贝常量。
- 四个建网函数：`clip`（:526）、`t5`（:580，含 relative position buckets :568）、`vae`（:611）、`transformer`（:653，双流+单流块+rotary :698）；统一入口 `create_network`（:753-823）：动态轴白名单（:766-789，**只许 batch 与图像维度变化**，txt_ids 恒定）、config 级 quantization_config 拒绝（:791-795）、四角色锚点权重定 dtype（:798-807）、图像边 16 倍数（:816-817）。

**flux_native_builder**（`flux_native_builder.py`）：三仓 revision 钉死（CHECKPOINT_REVISIONS :16-20，BF16/FP8/NVFP4 各一）；`MODEL_SPECS`（:21-26）+`QUANTIZED_TRANSFORMERS`（:27-30）定义下载图；`get_checkpoint_identity`（:73-86）把 config digest+文件 stat+两模块源码 digest 拼成来源身份；`build_weightless_engine`（:89-165）：权重 dtype 推断精度（:103-104）→ 拼 identity manifest（:108-119）→ 缓存命中即复用（:121-127）→ `build_serialized_network`（:145）前设 REFIT_INDIVIDUAL+STRIP_PLAN（:134-135）→ **断言全程零 payload 读取**（:148-149）→ plan+manifest 原子落盘（:150-161）。

**flux2 双步编译**（`flux2_pipeline.py`）：

- 常量层：BASE/FP8 两个 model id（:43-44）、FP8 除外全量的 allow_patterns（:47-54）、`FP8_E4M3_MAX=448.0`（:56，scale=amax/448）、默认 4 步蒸馏（:58）、尺寸 16 倍数（:60）。
- checkpoint 手术三连：`convert_fp8_state_dict`（:94-134）把 BFL 键名重映射到 diffusers——顶层键表 :63-72、双流块表 :73-84、单流块表 :85-90；BFL 存 (shift,scale) 而 diffusers 要 (scale,shift)，chunk 后对调（:102-105）；融合 QKV 三分（:119-127，scales 共享）。`split_fp8_state_dict`（:137-157）剥出 scales 并反量化 FP8 权重（:155-156，ModelOpt 导出时会重新量化回同一 FP8 值）。`configure_fp8_quantizers`（:160-193）：quantizer 按 checkpoint 灌 `amax=scale×448`（:177-178），无 scale 的全禁用（:180-184），checkpoint 有而模型没有的报缺失（:186-188）——**免校准数据**。
- 编译主流程 `compile_transformer`（:474-572）：先用 forward pre hook 跑一步真推理捕获确切输入（`_capture_transformer_inputs` :445-472，"engine 专化的是 shape 不是内容" :508）；`_TensorOutputTransformer` 包 return_dict=False（:196-204）；Step1 `export_torch_mode()+torch.export.export`（:519-521）；Step2 `torch_tensorrt.dynamo.compile`（:525-536），选项由 `torchtrt_compile_options`（:294-318）给出：require_full_compilation（:300，单引擎不回退）、offload_module_to_cpu（:302）、immutable_weights 取决于引擎缓存（:305）；裸 TorchTensorRTModule 用 `_KeywordEngine` 包装恢复关键字调用（:207-220，保留 `_run_on_acc_0` 子模块名让 weight_streaming 仍能定位 :212-216）；换入管线（:545-547）；可选 weight streaming（:321-337）与 runtime cache（:340-355）；跑一次触发 JIT（:563-569）。shape 钉死后存 `Flux2CompiledShape`（:285-291/:571）。
- 运行时适配 `CompiledFlux2Transformer`（:223-282）：guidance/joint_attention_kwargs/多余参数一律 NotImplementedError（:259-266）；packed latents 是转置视图须 contiguous（:268-275）。

## 外部连接

flux1 native 链：FluxPipeline._prepare_weightless_engine（`flux_pipeline.py:315-336`）是唯一调用方，产物 plan 与 (checkpoint, source_id) 喂给 ManagedWeightsScheduler。flux2 链：`flux2_demo.py` CLI（argparse :50-97）与 `flux2_demo.ipynb`；依赖 modelopt/diffusers/torch_tensorrt。测试：`test_flux_native_builder.py`（monkeypatch 全 CPU 跑）、`test_flux_network.py`、`test_flux2_pipeline.py`。

## 数据流

flux1 native：HF revision snapshot → CheckpointWeights 懒登记 → create_network 逐层搭（零 payload）→ STRIP_PLAN 引擎 → refit 灌真权重 → 备份/pinned/VMM 池（见 01 篇）。flux2：FP8 checkpoint → 键名手术 → meta device 建模+load_state_dict（:420-424）→ quantizer 灌 amax → export → compile → JIT warmup → diffusers 每步调 CompiledFlux2Transformer.forward。

## 设计决策

1. **DSL 手搭而非 ONNX**：safetensors 直达省一次转换；代价是 823 行网络定义须与 checkpoint 严格同构（identity 计入 flux_network.py 源码 digest :116-117，改一行即缓存失效）。
2. **revision 钉死**（builder :16-20）：兼容性靠不可变 commit 保证，不追 latest。
3. **FP8 免校准**：checkpoint 自带 scales，amax 反推绕开校准数据依赖。
4. **编译即专化**：flux2 引擎只认一个 shape，换分辨率重建管线——用编译期换运行期。
5. **两步显式化**：export 与 compile 分开计时（demo :137-141），哪步慢一目了然。

## 新人提示

先读 `flux2_pipeline.py:17-28` docstring 再读 compile_transformer；DSL 侧先看 `transformer()`（:653）双流/单流块再回头看助手。坑：`_KeywordEngine` 子模块名不能改（weight_streaming 靠 `_run_on_acc_0` 定位）；`convert_fp8_state_dict` 遇到不认识的键直接 raise（:113-114），BFL 改 checkpoint 布局这里最先炸；flux1 native 的 identity 计入源码 digest，改 flux_network.py 任何一行都让全部缓存失效重编。
