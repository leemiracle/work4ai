# ONBOARDING — NVIDIA/trt-samples-for-hackathon-cn 讲透导览

> 图谱基线：4605 节点 / 7090 边 / 16 层 / 16 步 tour / validator 0 issues / fingerprints 1912 文件 @ a7d5daee（2026-11-11）
> 本文全部锚点（`路径:行号`）已逐一对源码核实。仓根：`/usr-data/data2/repos/agent-repos/NVIDIA/trt-samples-for-hackathon-cn`（下文相对路径均以此为根）。

## 1. 仓库定位：cookbook 教学主线 + 三届黑客松实战的双轮仓

本仓是 NVIDIA 官方 TensorRT 中文黑客松配套样例仓，由两条腿走路：

- **教学腿（cookbook/）**：即上游 TensorRT cookbook 的完整镜像与持续演进——`00-Data` 到 `10-TensorRT-RTX` 的编号章节覆盖 TRT 全 API、全算子、插件、量化、工具链，是"一个目录一个可运行案例"的教科书式组织。统一入口 `README.md` 由 `cookbook/build-README.py` 自动再生成，`CLAUDE.md` 则是给 Claude Code 的协作契约（环境搭建/运行约定/代码风格）。
- **实战腿（Hackathon20xx/）**：三届赛事存档——`Hackathon2021/README.md` 仅一页历史存档；`Hackathon2022/README.md:27` 写明初赛赛题是"利用 TensorRT 加速 **ASR 模型 WeNet**（包含 encoder 和 decoder 两个部分）"，复赛为自选 Transformer 开放赛（`Hackathon2022/README.md:40`）；`Hackathon2023/README.md` 是生成式 AI 主题总入口，初赛细则在 `Hackathon2023/preliminary_round.md`，复赛细则在 `Hackathon2023/final_round.md`（TensorRT-LLM 专题：非公开预览版、无 ONNX parser 必须手工建模）。2023 决赛实战落在 `Hackathon2023/controlnet/`（SD+ControlNet 的 TRT 化，详见第 6 节）。

两条腿的物理连接点是 `.gitattributes:1-2`：只有 `Hackathon2022/code/encoder.onnx` 与 `decoder.onnx` 两件走 Git LFS——全仓唯一的二进制大模型都来自 2022 赛道，cookbook 侧的 .onnx 一律由代码现场生成（如 `cookbook/07-Tool/OnnxVisualization/90-Research/04-APIChoice/prepare_input.py` 明示"本仓不提交任何 .onnx"）。

## 2. 全景地图：16 层知识图谱

图谱 16 层从仓根到孤岛逐层展开，建议按此顺序建立心智模型：

| 层 | 主题 | 规模 | 一句话 |
|---|---|---|---|
| L01 | 仓根导览与三届赛题文档 | 10 件 | README/CLAUDE/.gitattributes + 三届赛事文档 |
| L02 | cookbook 工程基座 | 64 件 | tensorrt_cookbook 共享包 26 件 + include + 00/01/99 章 |
| L03 | 02-API 核心对象与 Layer 全谱 | 227 件 | 16 核心类目 + 62 个算子子目录（全仓最大章） |
| L04 | 03-Workflow 六框架迁移 | 44 件 | PyTorch/TF2/Paddle/OneFlow/MindSpore/JAX → ONNX → TRT |
| L05 | 04-Feature 引擎特性 | 118 件 | 量化/Refit/权重流式/剖析/兼容 38 子目录 |
| L06 | 05-Plugin 插件全景 | 158 件 | 三件套入门 + 四条现代路线，31 子目录 |
| L07 | 06-DLFrameworkTRT | 56 件 | Torch-TensorRT 13 子目录 39 件为绝对主线 |
| L08 | 07-Tool 工具链主体 | 276 件 | Polygraphy 153 件 + trtexec + Nsight + OGS |
| L09 | trex 与 ONNX 可视化 | 108 件 | 引擎解析五类报告卡 + onnx_outliner 双拷贝 |
| L10 | ListAPIs 版本快照 | 41 件 | 38 份 .pyi 冻结 TRT 8.6→11.1 API 演化 |
| L11 | 08-Advance + 09-LLM 占位 + 10-RTX | 80 件 | CUDA Graph/多卡/GreenContext/Context 并行 |
| L12 | 90-Misc + 91-OldStuff 遗产 | 158 件 | TRT 6→11 纵向演化博物馆 |
| L13 | tests 测试基建 | 57 件 | 统一 runner + 网络序列化回归 |
| L14 | Hackathon2023 ControlNet 主线 | 122 件 | cldm/ldm/annotator/plugin（uniformer 之外） |
| L15 | vendored mmcv/mmseg 孤岛 | 327 件 | uniformer 携带的冻结第三方栈，图谱最大孤岛 |
| L16 | Hackathon2022 + .claude/skills | 66 件 | 历史插件战场 + 5 个 agent 技能 |

两个结构异常需要提前知道：① L15 孤岛的 import 边基本封闭在岛内（mmcv 170 个 .py + mmseg 100 个 .py 互相引用，很少外溢到 ControlNet 主线）；② L10 的 38 份 .pyi 是工具产物快照而非手写源码（`cookbook/07-Tool/ListAPIs/main.py:22` 调 `list_api("tensorrt", ...)` 生成），读图谱时应视作"冻结的证据链"而不是维护对象。

## 3. 工程基座：tensorrt_cookbook 共享包与 C++ include

所有编号章节的 `main.py` 都 `from tensorrt_cookbook import ...`。包入口 `cookbook/tensorrt_cookbook/__init__.py:20-38` 用星号 re-export 聚合 12 个 utils 模块——这意味着函数跨模块搬家不破坏任何示例（CLAUDE.md 明文的设计决策）。两处特殊：

- `__init__.py:26-29`：`utils_private` 用 try/except 静默跳过——该模块依赖 TRT 非公开的 plan 序列化布局，**有意不入库**；
- `__init__.py:39`：`from .onnx_outliner import OutlineConfig, outline`——包内嵌了一份 onnx_outliner 拷贝（与 `cookbook/07-Tool/OnnxVisualization/standalone/onnx_outliner/` 构成仓内双拷贝，`graph_ir.py` 两边逐字节一致）。

模块分工（依赖方向是铁律，`utils_function` 不得 import 包内其他模块、`utils_onnx` 零 import tensorrt——grep 实证 0 条）：

- **`utils_class.py`**：15 个类的中枢（行号锚）——`CookbookLogger:33`、`CookbookProfiler:51`、`CookbookDebugListener:62`、`CookbookErrorRecorder:105`、`CookbookGpuAllocator:178`、`CookbookGpuAsyncAllocator:259`、`CookbookOutputAllocator:290`、`CookbookProgressMonitor:344`、`CookbookStreamWriter:383`、`CookbookStreamReaderV2:397`、`TRTWrapperV1:425`、`TRTWrapperDDS:644`、`TRTWrapperShapeInput:762`、`TRTWrapperV2:891`、`TRTWrapperV2Torch:1005`。
- **`utils_cookbook.py`**：`cookbook_path:70` 路径解析（`TRT_COOKBOOK_PATH` 环境变量在 `__init__.py:42` 设置）、`check_api_coverage:170`、`list_api:299`（L10 快照的生成器）、`case_mark:534`（每个案例 main.py 的标配装饰器）。
- **`utils_network.py`**：`build_mnist_network_trt:33`、`load_large_network_trt:140`、`print_network:223`、`export_network_as_onnx:286`、`layer_dynamic_cast:517`。
- **`utils_engine.py`**：`print_engine_io_information:78`、`print_context_io_information:174`、`export_engine_as_onnx:269`（引擎信息 JSON→ONNX）。
- **`utils_workflow.py`**：`check_torch_operator:80`——一个算子过 torch→ONNX→ORT→Polygraphy→TRT 五段流水，报告断在哪级。
- **`utils_plugin.py`**：`get_plugin:65`——从 .so 取注册插件的标准入口。

C++ 侧等价物是 `cookbook/include/cookbookHelper.cuh`（224 行）：`CHECK:47` 错误检查宏、`using namespace nvinfer1:59`、`CEIL_DIVIDE:61`/`ALIGN_TO:62`、`WHERE_AM_I:199` 调试宏；`cookbook/include/cnpy.h`（321 行）提供 .npy/.npz 读写，是 C++ 样例与 Python 数据互通的基础。

## 4. 核心数据流：build → serialize → infer 与 TRTWrapper 家族

全仓反复出现的主循环只有一条：**Builder 建 Network →（ONNX parser 进图或手工 add_layer）→ OptimizationProfile 定动态形状 → build_serialized_network 序列化 → Runtime 反序列化 → ExecutionContext 推理**。`02-API` 章把这七个对象拆成 16 个类目逐成员演示（`cookbook/02-API/Builder/main.py`、`BuilderConfig/main.py`、`HostMemory/main.py`、`Dims/main.py` 等）。

Python 侧的封装演化在 `01-SimpleDemo` 一目了然：同一个小网络有四个平行入口——`cookbook/01-SimpleDemo/main-numpy.py`（裸 API+numpy）、`main-pytorch.py`、`main.cpp`（C++ 裸 API）、`main-cookbook.py`（TRTWrapperV1 封装）。TRTWrapper 家族的继承关系（`utils_class.py`）：`TRTWrapperV1:425` 覆盖 build+infer 基本盘；`TRTWrapperDDS:644` 加 DataDependentShape（输出形状由数据决定，配合 OutputAllocator）；`TRTWrapperShapeInput:762` 加 shape input 推理路径；`TRTWrapperV2:891` 多继承 DDS+ShapeInput 并改用 set_tensor_address/enqueueV3 现代 API；`TRTWrapperV2Torch:1005` 把数据面换成 torch tensor。

## 5. 编号章节主线速览

- **02-API/Layer（62 个算子子目录，177 件，全仓最大单章）**：从 Convolution/MatrixMultiply/Elementwise 到 QDQStructure/TopK/NMS，再到 TRT11 专属新算子——`cookbook/02-API/Layer/MoE/main.py:23` 的 `case_api_minimal` 演示专家路由（selected_experts/scores 双输入，`:36-37`），`cookbook/02-API/Layer/KVCacheUpdate/main.py:36` 的 `add_kv_cache_update(..., trt.KVCacheMode.LINEAR)` 是 LLM 推理专用就地 KV 更新层（`:45` 明确提示需新版本+强类型网络，`:71` set_tensor_address 绑定 cache_out）。每个子目录 = README + main.py + unit_test.yaml 三件套。
- **03-Workflow（六框架迁移）**：通用范式"框架导出 ONNX → parse 进 TRT"。`cookbook/03-Workflow/pyTorch-ONNX-TensorRT/main.py` 是基线样例（FP32+INT8 QAT 两版）；`pyTorch-TensorRT/main.py` 演示绕过 ONNX 从 .npz 权重手工建网；`pyTorch-KVCache-ONNX-TensorRT/main.py` 深潜自回归 LLM（gpt2-medium 解码图 99 个 I/O 的爆炸问题）；`JAX-ONNX-TensorRT/main.py:23-24` 文件头带 numpy `StringDType` 新旧 API 桥接补丁；`TensorFlow2-ONNX-TensorRT/main.py` 用 subprocess 调 tf2onnx CLI；`SemanticSegmentation-C++` 是 export→Makefile→C++ 部署的完整工程链。
- **04-Feature（38 个特性子目录）**：量化（LowBitQuantization）、Refit 热替换、WeightStreaming/WeightStripping 显存换算力、Profiler 剖析、TimingCache/TacticSource 构建加速、VersionCompatibility 兼容部署。代表作 `cookbook/04-Feature/BuilderOptimizationLevel/main.py`（优化等级 0-5 的构建耗时 vs 推理延迟权衡）、`AuxStream/main.py`（10×10 分支 GEMM 图派发辅助流）。
- **05-Plugin（31 个子目录）**：入门三件套=`BasicExample`（现行 V3）+ `BasicExample-V2-deprecated` + `BasicExample-static-deprecated` 三代对照，`MigrationV2toV3/` 是同插件两代实现并排的迁移尺。V3 接口实证：`cookbook/05-Plugin/BasicExample/AddScalarPlugin.h:31` 类声明 `class AddScalarPlugin : public IPluginV3, IPluginV3OneCore, IPluginV3OneBuild, IPluginV3OneRuntime`，`:73` Creator 类，`:84` createPlugin；`main.py:35` 经 `TRTWrapperV1(plugin_file_list=["AddScalarPlugin.so"])` 装载，`:53` `add_plugin_v3(..., get_plugin(...))` 进网。现代路线四条：PythonPlugin 五宿主（cuda-python/cupy/numba/torch/triton）、`CuteDSLPlugin/main.py:36`（CUTLASS CuTe DSL，缺依赖 `:46` 打印 [SKIP] 后优雅退出）、`INT8-QDQ-Plugin`（量化插件骨架）、`ONNXParserWithPlugin`（自定义算子解析）。
- **06-DLFrameworkTRT**：Torch-TensorRT 13 个子目录（ConverterOverloading/CudaGraphs/CustomKernelPlugin/DistributedInference/DynamicShapes/EngineCaching/MixedPrecisionAutocast/MutableModule/Refit/SaveLoad/TorchCompileBackend/WeightStreaming + 章根 main.py）是"像 torch.compile 一样编译 nn.Module"的主线；ModelOptimizer/DALI/ONNXRuntime/Paddle/TF-TRT 各 3 件旁线。
- **07-Tool**：Polygraphy 153 件大头（API/Check/Convert/Data/Debug/DebugWorkflow/Inspect/More/MultiDevice/Plugin/Run/Surgeon/Template/TensorRTRTX 子命令全景 + Help.txt 快照，More/ 18 个进阶条目）；OnnxGraphSurgeon 是 `01_create_model.py` 到 `14_fold_exporter_subgraphs.py` 的 14 步图手术教程；NsightSystems 深潜到 nsys sqlite 导出编程分析。
- **08-Advance 与 10-TensorRT-RTX**：`cookbook/08-Advance/ContextParallelism/main.py`（self-attention 序列轴切 2 GPU，DistCollective 集合通信算子直接进 ONNX）、`GreenContext/main.py`（CUDA 12.4+ 单卡切 SM 分区）、`EmptyTensor/main.py`（零体积张量在 Greater→NonZero→Gather 链上的行为）；RTX 章走 tensorrt_rtx 消费卡分支包，`cookbook/10-TensorRT-RTX/00-AllInOne/main.py:19` `import tensorrt_rtx as trt`，缺包 `:21-22` 打印 [SKIP] 并 SystemExit(0)——与 CuteDSLPlugin 同一优雅退出范式。09-TensorRT-LLM 只有 README 占位指向外部仓。

## 6. 黑客松战线：2023 ControlNet 主线、vendored 孤岛与 2022 历史插件

**2023 决赛（L14+L15）**：`Hackathon2023/controlnet/` 把 SD+ControlNet 拆四模块导出——`cldm/cldm.py`（509 行）是核心：`:19` `class ControlledUnetModel(UNetModel)`、`:66` `class ControlNet(nn.Module)`、`:170` `input_hint_block`（hint 注入）、`:306` forward；`cldm/model.py`（29 行）是 OmegaConf 工厂；`cldm/hack.py` 为导出铺路做 monkeypatch——`:16` 替换 `CrossAttention.forward`、`:23` 替换 `FrozenCLIPEmbedder.forward`；`export_onnx.py` 定义四个导出模块 `CLIPNet:25`/`GuidedHintNet:53`/`ControlNet:66`/`Decoder:156`；推理入口两级：`canny2image_TRT.py`（240 行普通路径）与 `infer_cudagraph.py`（CUDA Graph 路径）；另有 11 个 `gradio_*.py` 演示入口。`plugin/` 下 groupNormPlugin 自研插件（groupNormPlugin.cpp/h + groupNormKernel.cu）+ `common/` vendored 的 BERT plugin 公共件；`annotator/` 五类注释器（canny/hed/mlsd/openpose/midas + uniformer 语义分割）。

**vendored 孤岛（L15）**：`annotator/uniformer/` 携带 327 件冻结第三方栈为 ControlNet 供血——mmcv 170 个 .py（runner/parallel/ops 基础设施）、mmseg 100 个 .py（24 种 decode_heads + 十大骨干）、mmcv_custom、configs 45 件实验配置。值得注意：`uniformer/mmcv/__init__.py` 几乎是空壳（仅版权声明，使 mmcv 可脱离 PyTorch 使用）；`mmcv/utils/ext_loader.py` 是全部 mmcv-ops 的动态库入口（惰性编译 _ext）；`mmseg/models/builder.py` 挂 MODELS 主 registry 派生五个视图。冻结版本不随上游演化——这是"黑客松仓库自包含可复现"策略的代价与选择。

**2022 赛道（L16）**：`Hackathon2022/code/` 是 WeNet encoder/decoder 双塔 TRT 化战场——`encoder.py`（201 行）/`decoder.py`（233 行）+ 图手术三代演进 `encoder-surgeonV3/V5/V6.py`（V6 在 `:34` 用 `gs.import_onnx(onnx.shape_inference.infer_shapes(...))` 先做形状推断再手术，`:451` 收官打印）；插件四组 CUDA 实现：`AttentionPlugin/AttentionPlugin.h`（656 行，自注意力+相对位置编码）、`LayerNormPlugin/`（Welford kernel）、`MaskPlugin-1output/` 与 `MaskPlugin-2output/`；`calibrator.py`（142 行）是 IInt8EntropyCalibrator2 校准器（npz 读数据+缓存）；`createFakeIOData.py`/`testEncoderAndDecoder.py` 测试对。`.claude/skills/` 5 个 agent 技能（trt-perf-analysis 21 件含 Netron 报告模板、trt-cpp-runtime-quickstart、trt-onnx-quickstart、trt-strong-typing-migration、trt-torch-quickstart）把教学仓升级为 agent 可协作活文档。

## 7. 测试与工程化基建

- **统一 runner**：`cookbook/tests/run_tests.py` 发现协议三层——目录有 `unit_test.yaml` 则用其八字段（enabled/tags/timeout/env/pre/run/post/clean，加载逻辑 `:77-88` `_load_yaml`）；只有 main.py 则默认 `python3 main.py > log-main.py.log`；`skip_tests.yaml` 与 `.skip_unit_test` 文件双排除通道（`:139` `has_skip = ".skip_unit_test" in filenames` 即整目录禁用）。
- **序列化回归**：`cookbook/tests/NetworkSerialization/` 53 件把 INetworkDefinition 序列化/反序列化当回归测试，`conftest.py:30` 的 `trt_cookbook_tester` fixture 是对拍核心；`test_qdqstructure.py:23` 的 skip 注释——"Pass on TensorRT-<内网地址>, regression on TensorRT-<内网地址>"——是全仓孤本的 TRT 小版本回归记录，版本敏感调试的一手证据。插件往返在 `pluginv2/test_pluginv2.py` 与 `pluginv3/test_pluginv3.py` 三策略参数化。
- **工程化**：`pyproject.toml`+`setup.py` 可编辑安装；pre-commit 钩子（yapf/clang-format/autoflake/codespell）；`build-README.py` 再生成总 README；`build-Copyright.py` 统一补 SPDX Apache-2.0 头。

## 8. 设计决策、已知陷阱与新人路线

**关键设计决策**：① 案例即目录（README+main.py+unit_test.yaml 三件套），可独立运行也可被 runner 编排；② 星号 re-export 让工具函数跨模块搬家零成本（`__init__.py:20-38`）；③ 依赖方向按"轻重"分层（utils_function ← utils_onnx（无 TRT） ← utils_network/engine ← 顶层）；④ 缺依赖一律 [SKIP]+SystemExit(0) 优雅退出而非报错（CuteDSLPlugin:46、RTX AllInOne:21-22）；⑤ 91-OldStuff 世代博物馆（SimpleDemo-TensorRT-6/7/8.0/8.6、DeprecatedLayers、CCLPlugin-TRT7）+ LayerNormPlugin-TRT8 的 V1-V4 CUB 与 OneFlow 五代渐进优化（`testLayerNormPluginCUBV1-V4.py`+`testLayerNormPluginOneFlow.py`）是插件优化教学的活化石。

**已知陷阱（均源码实证）**：① `tests/NetworkSerialization/test_matrixmultiply.py:22` 与 `test_scale.py:22` 类名都叫 `TestActivationLayer`——复制 test_activation.py 模板忘改类名，pytest 仍按文件收集所以不影响运行；② 38 份 .pyi 是 list_api 产物非手写（勿当代码维护），其中 10.16/11.1 起版本目录含 `__init__.pyi`+`tensorrt.pyi` 双件；③ onnx_outliner 与 MiDaS 各有仓内双拷贝（`annotator/midas/` 与 `ldm/modules/midas/` 同构），改动需两边同步或明知只改一份；④ 图谱导览称 2022 赛题为"GPT encoder/decoder"，源码实证是 **WeNet ASR** encoder/decoder（`Hackathon2022/README.md:27`）；⑤ Layer 算子子目录实测 62 个（图谱层摘要的 65 为旧口径）；⑥ trex 编号跳过 02（00/01/03..15 共 15 目录）。

**新人三步路线**：第一周跑通 `01-SimpleDemo/main-cookbook.py` → 对照 `main-numpy.py` 理解裸 API；第二周按 `02-API/Builder → 02-API/Layer/Convolution → 03-Workflow/pyTorch-ONNX-TensorRT` 顺序吃透主数据流；第三周按需分叉——做算子扩展读 05-Plugin 三件套、做部署优化读 04-Feature+07-Tool/trex、做 LLM 读 KVCacheUpdate+08-Advance/ContextParallelism、看赛事实战读 Hackathon2023 主线。全程用 `tests/run_tests.py --case <path>` 单跑任意案例验证环境。
