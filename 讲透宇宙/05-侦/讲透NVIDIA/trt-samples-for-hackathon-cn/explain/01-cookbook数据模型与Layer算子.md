# 01 — cookbook 数据模型与 Layer 算子全谱

## 角色定位
`cookbook/` 的编号章节是全仓教学主体，而"数据模型"的双中枢是 `tensorrt_cookbook` 共享包（Python）与 `include/cookbookHelper.cuh`（C++）。`02-API` 章 227 件覆盖 TRT 全部核心对象与 62 个 Layer 算子子目录，是图谱 L03 层、也是全仓最大单章。

## 内部结构
包入口 `cookbook/tensorrt_cookbook/__init__.py:20-38` 用星号 re-export 聚合 12 个 utils 模块；`:26-29` 对 `utils_private` 做 try/except——该模块依赖 TRT 非公开 plan 序列化布局，有意不入库；`:42` 设置 `TRT_COOKBOOK_PATH` 环境变量。类中枢在 `utils_class.py`（15 类）：`CookbookLogger:33`/`CookbookProfiler:51`/`CookbookErrorRecorder:105`/`CookbookGpuAllocator:178`/`CookbookOutputAllocator:290` 诊断与内存件，加 `TRTWrapperV1:425`→`TRTWrapperDDS:644`→`TRTWrapperShapeInput:762`→`TRTWrapperV2:891`→`TRTWrapperV2Torch:1005` 封装家族。工具面在 `utils_cookbook.py`：`cookbook_path:70` 路径解析、`case_mark:534` 案例装饰器；`utils_network.py` 的 `build_mnist_network_trt:33`/`print_network:223`/`export_network_as_onnx:286`/`layer_dynamic_cast:517` 是网络操作四件套。

Layer 子目录从 Convolution/MatrixMultiply/Elementwise 基础算子到 QDQStructure/NMS/TopK 检测系，再到 TRT11 新算子：`cookbook/02-API/Layer/MoE/main.py:23` 的 `case_api_minimal` 用 selected_experts_for_tokens+scores_for_selected_experts 双输入演示专家路由（`:36-37` add_input）；`cookbook/02-API/Layer/KVCacheUpdate/main.py:36` 调 `add_kv_cache_update(cache, update, write_indices, trt.KVCacheMode.LINEAR)`，`:45` 提示需新版 TRT+强类型网络，`:71` set_tensor_address 绑 cache_out，`:75/:86` 分 simple/write_offset 两 case。

## 外部连接
所有编号章节 main.py 都 import 本包（如 `cookbook/05-Plugin/BasicExample/main.py:22`）；C++ 侧等价基座 `cookbook/include/cookbookHelper.cuh`（224 行）提供 `CHECK:47` 宏、`CEIL_DIVIDE:61`/`ALIGN_TO:62`、`WHERE_AM_I:199`；`include/cnpy.h`（321 行）支撑 .npy 数据互通。测试侧 `cookbook/tests/run_tests.py:139` 靠 `.skip_unit_test` 文件感知目录级禁用。

## 数据流
单一主循环贯穿全章：Builder→Network（`cookbook/02-API/Builder/main.py` 逐成员演示）→OptimizationProfile→序列化（`02-API/HostMemory/main.py` 演示 IHostMemory 字节流）→Runtime→ExecutionContext。`cookbook/01-SimpleDemo` 用四个平行入口展示同一网络的不同封装层级：`main-numpy.py` 裸 API、`main.cpp` C++ 裸 API、`main-pytorch.py`、`main-cookbook.py`（TRTWrapperV1）。

## 设计决策
① 星号 re-export 使函数跨模块搬家零破坏（CLAUDE.md 明文决策）；② 依赖方向分层：`utils_onnx.py` 零 import tensorrt（grep 实证 0 条）、`utils_function.py` 只依赖 numpy/torch；③ 每个算子子目录=README+main.py+unit_test.yaml 三件套，可独立运行也可被 runner 编排；④ MoE/KVCacheUpdate 直接对齐 TRT11 的 LLM 推理新特性，教学与产品前沿同步。

## 新人提示
先跑 `01-SimpleDemo/main-cookbook.py` 再对照 `main-numpy.py` 看封装剥掉后是什么；读 Layer 章时按"基础算子→QDQStructure→MoE/KVCacheUpdate"的顺序演进感最强；`tests/run_tests.py --case 02-API/Layer/Cast` 可单跑任意算子验证环境。注意 `02-API/Layer/History.md` 记录了算子集演化史，是理解"哪些算子被组合替代"的入口。
