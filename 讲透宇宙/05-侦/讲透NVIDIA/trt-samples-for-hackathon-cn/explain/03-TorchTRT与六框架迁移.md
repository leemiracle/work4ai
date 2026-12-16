# 03 — Torch-TensorRT 主线与六框架迁移

## 角色定位
两条路线把既有模型接进 TRT（图谱 L04+L07）：**通用迁移线**（`cookbook/03-Workflow`，44 件）走"框架导出 ONNX → parse 进 TRT"，覆盖 PyTorch/TensorFlow2/PaddlePaddle/OneFlow/MindSpore/JAX 六框架；**框架内嵌线**（`cookbook/06-DLFrameworkTRT/Torch-TensorRT`，13 子目录 39 件）像 torch.compile 一样把 nn.Module 直接编译为引擎，绕过 ONNX 落盘。

## 内部结构
基线样例 `cookbook/03-Workflow/pyTorch-ONNX-TensorRT/main.py`：`:21` 从 tensorrt_cookbook 取 parse_onnx/TRTWrapperV1，`:35` `TRTWrapperV1()`，`:36` `parse_onnx((onnx_file_int8qat if b_int8_qat else onnx_file), ...)` 一行切换 FP32/INT8-QAT 两版模型。直连路径 `pyTorch-TensorRT/main.py` 从 .npz 权重手工建网绕过 ONNX；LLM 专线 `pyTorch-KVCache-ONNX-TensorRT/main.py:22` 文档注释直指痛点——"gpt2-medium 的解码图有 99 个 I/O 张量"，`:27` 注明技术源自 `99-Todo/chatglm-6b.md` 的手写管线。JAX 线 `JAX-ONNX-TensorRT/main.py:23-24` 文件头带 numpy StringDType/StrDType 新旧 API 桥接补丁；TF2 线经 subprocess 调 tf2onnx CLI。

Torch-TRT 章根 `cookbook/06-DLFrameworkTRT/Torch-TensorRT/main.py:23` `import torch_tensorrt`，`:24` 再从 tensorrt_cookbook 取 cookbook_path，`:76` `torch_tensorrt.compile(...)`，`:79` `inputs=[torch_tensorrt.Input(shape=INPUT_SHAPE, dtype=torch.float32)]`——这四行就是内嵌线的最小骨架。C++ 部署对照在 `cookbook/03-Workflow/pyTorch-ONNX-TensorRT/C++/main.cpp`（链接 nvonnxparser）；通用线的 torch 数据面封装是 `utils_class.py` 的 `TRTWrapperV2Torch:1005`。13 个深潜子目录各占一个专题：DynamicShapes（三种声明变长方式不可互换）、EngineCaching（按子图哈希复用引擎）、CudaGraphs（录制回放省 launch）、WeightStreaming、DistributedInference（数据并行；tensor parallel 路径标注 blocked）、ConverterOverloading（GeLU 自定义 lowering：STANDARD 只追加不生效、HIGH 才覆盖）、CustomKernelPlugin（Triton kernel 无 converter 时图被切成 engine/torch/engine 三段）、MixedPrecisionAutocast/MutableModule/Refit/SaveLoad/TorchCompileBackend。

## 外部连接
`utils_workflow.py:80` 的 `check_torch_operator` 是迁移预检工具：把一个算子过 torch→ONNX→ONNX-Runtime→Polygraphy→TRT 五段流水报告断在哪级，`cookbook/07-Tool/CheckTorchOperator/main.py` 是其 CLI 化样例；旁线 `ModelOptimizer/main.py`（NVIDIA 官方量化压缩前处理）、`DALI-TensorRT/main.py`（GPU 数据管线零回 host）、ONNXRuntime/Paddle/TF-TRT 各 3 件；`99-Todo/chatglm-6b.md` 是 LLM 方向未竟规划的留档。

## 数据流
通用线：框架模型 → torch.onnx.export/tf2onnx/jax2tf → .onnx → parse_onnx → INetworkDefinition → build；内嵌线：nn.Module → torch_tensorrt.compile（Dynamo 前端切子图）→ 可回退段（torch）+ 引擎段混合执行。两条线在 `.so`/`.plan` 产物层面汇合到 07-Tool 的 trtexec/Polygraphy 工具链；如 `cookbook/07-Tool/OnnxVisualization/90-Research/04-APIChoice/prepare_input.py` 所示，对比实验的 .onnx 也一律由代码现场生成。

## 设计决策
① PyTorch 主线+五框架各一例——覆盖面与维护成本平衡；② KVCache 专线把"IO 爆炸"这一 LLM 迁移特有矛盾独立成章而非塞进通用样例；③ Torch-TRT 深潜目录一题一件，实测数字（如 CudaGraphs 四组 shape 从 1.01x 到更高收益）写进样例输出；④ JAX 补丁放文件头而非依赖锁——保证旧 numpy 环境可跑。

## 新人提示
按 `pyTorch-ONNX-TensorRT` → `pyTorch-TensorRT`（对比有无 ONNX 环节）→ Torch-TensorRT 章根 main.py 的顺序建立两条线的心智；迁移前先用 CheckTorchOperator 探路；DynamicShapes 的三种声明方式务必读完再选型（不可互换）；跑 Torch-TRT 前核对 torch/torch_tensorrt/tensorrt-cu13 版本三角（.claude/skills/trt-torch-quickstart 里有官方 pin 表）。
