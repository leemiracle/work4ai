# TensorRT-RTX Onboarding（307 节点图谱 · commit cbffacf）

> 图谱 `.understand-anything/knowledge-graph.json`（307n/402e，6 层/9 步 tour）。

## 1. 定位：RTX 平台上的 TensorRT 运行时官方演示仓

TensorRT-RTX 是 TensorRT 面向 RTX 消费级 GPU 的运行时分支（`import tensorrt_rtx as trt`），本仓用 FLUX 文生图主线讲透它，分三块：

- **samples/**：helloWorld/apiUsage/memoryManagement 三件套，各有 C++/Python 对等实现（`samples/helloWorld/cpp/helloWorld.cpp:186` 的 AOT 构建 vs `samples/helloWorld/python/hello_world.py:129` 同流程），API 教科书。
- **demo/flux1.dev/**：ONNX→polygraphy→engine 传统路线（`demo/utils/engine.py:158` 子进程调 `polygraphy convert`），加 safetensors 原生构建路线（`demo/flux1.dev/flux_native_builder.py:89`）。
- **demo/flux2/**：FLUX.2 [klein] 4B 的 torch.export→dynamo.compile 双步编译（`demo/flux2/flux2_pipeline.py:17` docstring 即方法论）。

flux1 走 ONNX 中间态或 DSL 建网，flux2 直吃 PyTorch 图；CI（`.github/workflows/build.py:23`）只编 samples，demo 靠 pytest 容器直通 GPU。

## 2. managed_weights 内核：管线阶段间权重卸载

`demo/utils/managed_weights.py`（854 行）是全仓最深模块，解决"四引擎顺序执行但显存放不下全部权重"：引擎以 STRIP_PLAN 剥权重构建（`demo/flux1.dev/flux_native_builder.py:135`），运行时按阶段恢复进共享池。

8 个执行类 + 3 个记录 dataclass（docstring `managed_weights.py:4-26` 即架构图）：

- **主机侧**：`_PinnedBuffer`（cudaMallocHost `managed_weights.py:98`）、`_PinnedWeightCache`（整文件 pinned 缓存，64MiB 分块预读 `managed_weights.py:173`）、`_FileStreamWriter`（trt.IStreamWriter 适配器 `managed_weights.py:77`）。
- **GPU 侧**：`_VmmBlock`（cuMemCreate 物理块 `managed_weights.py:221`，map_for_write 三步映射 `managed_weights.py:226-237`）、`_VmmBlockPool`（按引擎边界切分，ASCII 图 `managed_weights.py:259-277`：[x][xx][xxxxx] 对应 1/3/8GiB 引擎）。
- **双加载器**：`_BufferWeightLoader`（memmap/pinned 直灌 `managed_weights.py:368`）、`_VmmWeightLoader`（只拷缺失范围 `managed_weights.py:517`）。
- **调度器**：`ManagedWeightsScheduler`（`managed_weights.py:641`），`use_weights` 上下文（`managed_weights.py:837`）驱动状态机，manifest 七字段校验（`managed_weights.py:733-741`），备份 tmp+os.replace 原子落盘（`managed_weights.py:801-802`）。

## 3. flux1.dev 管线：FluxPipeline/Engine/EngineMetadata 四组件

- **Pipeline**（`demo/utils/pipeline.py:39` ABC）：五步生命周期（docstring `pipeline.py:43-49`）；`calculate_max_device_memory`（`pipeline.py:258`）取各引擎 workspace 的 max 而非 sum，共享一块 cudaMalloc。
- **Engine**（`demo/utils/engine.py:78`）：导入期强制 `POLYGRAPHY_USE_TENSORRT_RTX=1`（`engine.py:38-41`）；activate 支持 CUDA graph 整图捕获（`engine.py:259`）、runtime cache（`engine.py:262-281`）与共享 device memory（`engine.py:284`）。
- **EngineMetadata**（`demo/utils/engine_metadata.py:101`）：落盘 `.metadata.json` 决定重编译——TRT 版本（`engine_metadata.py:177-183`）、静/动模式（文件名 `_static.` 判定 `engine_metadata.py:186`）、动态 profile 区间（`engine_metadata.py:243-248`）、extra_args（`engine_metadata.py:251-257`）四重比对。
- **FluxPipeline**（`demo/flux1.dev/pipelines/flux_pipeline.py:57`）：执行序 t5→clip→transformer→vae（`flux_pipeline.py:60`）；infer 四段 `use_weights` 逐阶段换权重（`flux_pipeline.py:989-1032`）；sigma 漂移 `calculate_shift`（`flux_pipeline.py:44`）。`demo/flux1.dev/models/flux_model.py` 四个 BaseModel 子类产 profile/shape dict，transformer 动态模板在 `flux_model.py:85-141`。

## 4. flux2 原生构建：DSL + FP8 双步编译

flux1 weightless 路线用 `flux_network.py` 手写整个 FLUX：`_Network` 强类型 DSL 28 助手（`demo/flux1.dev/flux_network.py:236` 起），clip/t5/vae/transformer 四函数逐层搭（`flux_network.py:526/580/611/653`），`create_network` 校验动态轴白名单（`flux_network.py:766-789`，只许 batch 与图像维度变化）。`CheckpointWeights` 按 safetensors header 懒读（`flux_network.py:30`），weightless 构建断言零 payload 读取（`flux_native_builder.py:148-149`），checkpoint 以 revision 钉死（`:16-20`）。

flux2 另一条路：BFL FP8 checkpoint 键名重映射（`flux2_pipeline.py:94`，shift/scale 对调 `:102-105`、QKV 三分 `:119-127`）→ ModelOpt quantizer 灌 amax=scale×448（`:177-178`）→ `torch.export.export`（`:521`）→ `torch_tensorrt.dynamo.compile`（`:529`）→ 换入 diffusers 管线（`:545`）。编译只钉一个 shape（`:285`），换分辨率须重建。

## 5. PathManager：lean/full 双模式缓存治理

`demo/utils/path_manager.py:49` 管 `shared/{onnx,engines}/model_id/precision` 目录（结构图 `path_manager.py:52-70`），`.cache_state.json` 累积记账（`path_manager.py:94`）。full 只记账（`path_manager.py:444-448`）；lean 在 set_pipeline_models 清算差集（`path_manager.py:470-476`），同模型其他 shape_mode 仍活跃则保留 ONNX（`path_manager.py:496-507`）。删除有后缀白名单（`path_manager.py:222`），engine 侧车枚举含 weightless/safetensors 变体与三 sidecar（`path_manager.py:193-204`）。

## 6. samples：C++/Python 对等三件套 + CMake 链

三件套从易到难：helloWorld（两层 MLP+ONNX 可选解析 `helloWorld.cpp:80`/`hello_world.py:48`）；apiUsage（builder config 全量选项+InferenceContext+动态形状高级 API，`samples/apiUsage/python/api_usage.py:205` vs `apiUsage.cpp:402`）；memoryManagement（自定义 IGpuAsyncAllocator `memoryManagement.cpp:67`/`memory_management.py:52`，TRT 托管 vs 用户托管两路 `memoryManagement.cpp:282/311`）。CMake 链：根 `samples/CMakeLists.txt:20` 要求 TRTRTX_INSTALL_DIR（缺省 :27 FATAL_ERROR），子目录 `samples/helloWorld/cpp/CMakeLists.txt:36` 建目标，版本探测 `samples/cmake/modules/get_version.cmake:33` 正则抓 `#define TRT_*_RTX`。

## 7. 陷阱与勘误（源码级实证）

1. **samples 的 .cpp #include 全是 SDK 头**（NvInfer*.h/NvOnnxParser.h+std+CUDA），三件套零项目内引用，各自独立编译。
2. **两本 notebook 是 cell 级解析入图**：flux_demo.ipynb 33 cells、flux2_demo.ipynb 27 cells，cell 是独立节点，与同名 .py 无 import 关系。
3. **图谱管线 step 节点 type 须对齐白名单**：file-analyzer 规范 `step:<path>:<name>` 与 merge/validator 白名单同源，否则节点静默丢失。
4. **`engine_metadata.py:58` 死参数**：`set() if x is not None else set()` 双分支同值，extra_args 永远变空集；且 `is_compatible_with` 全仓无调用方（死代码），生效的是 Manager 的 dict 比对。
5. **`pipeline.py:94` assert 消息缺 f 前缀**：`{cuda_graph_strategy}` 不插值。
6. **`model_registry.py:281` onnx_path 恒 None**：MODELS 从未定义该键，本地 ONNX 是死路，实际全走 HF 下载（`path_manager.py:345`）。
7. **manifest 命名二义**：调度器默认名（`managed_weights.py:695` → .bin.json）不在 PathManager sidecar 枚举内；FluxPipeline 显式传 `.weights.json`（`flux_pipeline.py:369`）才对齐，默认值会产生清理死角。
8. **import 风格混用**：`base_model.py:20` 绝对导入 `from utils.base_params`（依赖 `demo/tests/conftest.py` 注入 sys.path），其余相对导入。

## 8. 上手路径

按 tour：helloWorld 双语对照（30 分钟懂 TRT 生命周期）→ `demo/utils/__init__.py:29-36` barrel 看公共 API → FluxPipeline.infer 顺数据流读 → 攻 managed_weights（配 `demo/tests/test_managed_weights.py` 假件最易懂）→ flux2 双步编译 → PathManager/lean 收尾。改码前先读 `demo/tests/README.md`（27 个测试文件的防线地图）。
