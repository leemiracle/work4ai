<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · page 2 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [doc/docs_en/images/yolox_dla_out.jpg](doc/docs_en/images/yolox_dla_out.jpg)
- [doc/docs_en/index.rst](doc/docs_en/index.rst)
- [doc/docs_en/source_compile/compile_ohos.md](doc/docs_en/source_compile/compile_ohos.md)
- [doc/docs_en/source_compile/compile_vulkan.md](doc/docs_en/source_compile/compile_vulkan.md)
- [doc/docs_en/source_compile/demo_videocapture.md](doc/docs_en/source_compile/demo_videocapture.md)
- [doc/docs_zh/quick_start/apt-get-install_user_manual.md](doc/docs_zh/quick_start/apt-get-install_user_manual.md)
- [doc/docs_zh/source_compile/dla_opendla.md](doc/docs_zh/source_compile/dla_opendla.md)
- [examples/README.md](examples/README.md)
- [examples/README_EN.md](examples/README_EN.md)
- [source/device/cpu/op/layernorm/layernorm_ref.c](source/device/cpu/op/layernorm/layernorm_ref.c)
- [source/device/tensorrt/op/trt_eltwise.cc](source/device/tensorrt/op/trt_eltwise.cc)
- [source/device/tensorrt/op/trt_fc.cc](source/device/tensorrt/op/trt_fc.cc)
- [source/device/tensorrt/op/trt_reduction.cc](source/device/tensorrt/op/trt_reduction.cc)
- [source/device/tensorrt/op/trt_resize.cc](source/device/tensorrt/op/trt_resize.cc)
- [source/device/tensorrt/op/trt_squeeze.cc](source/device/tensorrt/op/trt_squeeze.cc)
- [source/device/tensorrt/op/trt_tanh.cc](source/device/tensorrt/op/trt_tanh.cc)
- [source/device/tensorrt/trt_define.h](source/device/tensorrt/trt_define.h)
- [source/device/tensorrt/trt_dump.cc](source/device/tensorrt/trt_dump.cc)
- [source/device/tensorrt/trt_dump.hpp](source/device/tensorrt/trt_dump.hpp)
- [source/device/tensorrt/trt_executor.cc](source/device/tensorrt/trt_executor.cc)
- [source/device/tensorrt/trt_executor.hpp](source/device/tensorrt/trt_executor.hpp)
- [source/device/tensorrt/trt_limit.hpp](source/device/tensorrt/trt_limit.hpp)
- [source/device/tim-vx/op/timvx_gelu.cc](source/device/tim-vx/op/timvx_gelu.cc)
- [source/device/tim-vx/op/timvx_layernorm.cc](source/device/tim-vx/op/timvx_layernorm.cc)
- [source/device/tim-vx/timvx_executor.cc](source/device/tim-vx/timvx_executor.cc)
- [source/device/tim-vx/timvx_executor.hpp](source/device/tim-vx/timvx_executor.hpp)
- [source/device/tim-vx/timvx_limit.hpp](source/device/tim-vx/timvx_limit.hpp)
- [source/operator/op.h](source/operator/op.h)
- [source/operator/op_name.h](source/operator/op_name.h)
- [source/operator/prototype/layernorm.c](source/operator/prototype/layernorm.c)
- [source/operator/prototype/layernorm_param.h](source/operator/prototype/layernorm_param.h)
- [source/serializer/tmfile/op/tm2_layernorm.c](source/serializer/tmfile/op/tm2_layernorm.c)
- [source/serializer/tmfile/tm2_format.h](source/serializer/tmfile/tm2_format.h)

</details>



This page describes the core architecture of Tengine, a lightweight inference framework designed for efficient deployment of deep learning models on embedded and edge devices. Tengine employs a modular design that separates the frontend and backend components, enabling cross-platform deployment across diverse hardware targets while maintaining a unified API.

## Overview

Tengine is organized as a layered architecture with clear separation between high-level API, core framework functionality, and hardware-specific implementations. The design prioritizes lightweight operation, cross-platform compatibility, and efficient execution on resource-constrained devices.

```mermaid
graph TD
    subgraph "Frontend"
        A["Application"] --> B["Tengine API"]
    end
    
    subgraph "Core Framework"
        B --> C["Scheduler"]
        C --> D["Graph Management"]
        D --> E["Operators"]
        C --> F["Device Abstraction"]
    end
    
    subgraph "Backend"
        F --> G1["CPU Backend"]
        F --> G2["TIM-VX Backend"]
        F --> G3["TensorRT Backend"]
        F --> G4["Vulkan Backend"]
        F --> G5["Other Backends"]
    end
    
    subgraph "Model Handling"
        H["Model File (.tmfile)"] --> I["Serializer"]
        I --> D
        
        J["Source Models"] --> K["Convert Tools"]
        K --> H
        
        L["FP32 Models"] --> M["Quantization Tools"]
        M --> N["INT8/UINT8 Models"]
        N --> H
    end
```

The core code of Tengine consists of 4 main modules:

1. **Scheduler**: The central component orchestrating execution of neural networks, managing computational graphs, hardware resources, and model execution
2. **Device**: Backend implementation of neural network operators, supporting various hardware platforms
3. **Operator**: Frontend module for operator registration and initialization
4. **Serializer**: Model parser for interpreting binary model formats

Sources: [README.md:19-27](). [README_EN.md:24-30]()

## Core Components

### Scheduler

The scheduler is the brain of the Tengine framework, responsible for:
- Coordinating the execution of neural network models
- Managing computational graphs (NNIR)
- Allocating hardware resources
- Orchestrating model serialization and execution

The scheduler determines the optimal execution strategy for each operator, dispatching them to appropriate hardware backends based on capabilities and availability.

### Device Abstraction

The device abstraction layer provides a unified interface for multiple hardware backends, enabling Tengine to run on different computing platforms seamlessly.

```mermaid
graph TD
    A["Device Backend Interface"] -->|Implements| B1["CPU Backend"]
    A -->|Implements| B2["TIM-VX Backend"]
    A -->|Implements| B3["TensorRT Backend"]
    A -->|Implements| B4["Vulkan Backend"]
    A -->|Implements| B5["Other Backends..."]
    
    B1 -->|Supports| C1["x86"]
    B1 -->|Supports| C2["ARM"]
    
    B2 -->|Targets| D1["VeriSilicon NPU"]
    B3 -->|Targets| D2["NVIDIA GPU"]
    B4 -->|Targets| D3["Cross-platform GPU"]
    
    subgraph "Backend Implementation"
        B2 -->|Creates| E1["TIM-VX Context"]
        E1 -->|Creates| E2["TIM-VX Graph"]
        E2 -->|Adds| E3["TIM-VX Operations"]
        E3 -->|Binds| E4["TIM-VX Tensors"]
    end
```

#### TIM-VX Backend

The TIM-VX backend targets VeriSilicon's neural network accelerators through the TIM-VX API. It provides:
- Hardware-accelerated neural network execution
- Support for quantized operations
- Model caching for faster initialization
- Tensor management and operation mapping

The execution process involves:
1. Creating a TIM-VX context and graph
2. Mapping Tengine tensors to TIM-VX tensors
3. Translating Tengine operators to TIM-VX operations
4. Executing the graph on the NPU

Sources: [source/device/tim-vx/timvx_executor.hpp:98-161](). [source/device/tim-vx/timvx_executor.cc:39-609](). [source/device/tim-vx/timvx_limit.hpp:31-136]()

#### TensorRT Backend

The TensorRT backend enables acceleration on NVIDIA GPUs through NVIDIA's TensorRT library. It offers:
- GPU-accelerated neural network execution
- Support for FP32, FP16, and INT8 precision
- Dynamic optimization of neural network graphs
- CUDA-based tensor operations

The backend implementation handles:
1. Converting Tengine graphs to TensorRT networks
2. Mapping tensor formats and data types
3. Optimizing networks for GPU execution
4. Managing GPU memory and execution contexts

Sources: [source/device/tensorrt/trt_executor.hpp:45-120](). [source/device/tensorrt/trt_executor.cc:40-695](). [source/device/tensorrt/trt_limit.hpp:49-174]()

### Operator Module

The operator module defines the interface and implementation of neural network operations. Key functions include:
- Registering operators in the framework
- Initializing operator parameters
- Defining operator behavior and computation
- Providing shape inference capabilities

Tengine supports a comprehensive set of neural network operations, including convolution, pooling, activation functions, and more specialized operations.

```mermaid
graph LR
    A["Operator Interface"] -->|implements| B1["Convolution"]
    A -->|implements| B2["Pooling"]
    A -->|implements| B3["Activation Functions"]
    A -->|implements| B4["Element-wise Operations"]
    A -->|implements| B5["Other Operations..."]
    
    subgraph "Operator Implementation"
        B1 -->|contains| C1["Parameter Definition"]
        B1 -->|contains| C2["Shape Inference"]
        B1 -->|contains| C3["Initialization"]
        B1 -->|contains| C4["Execution"]
    end
```

Each operator in Tengine is defined by:
1. A unique identifier and name
2. Parameter memory structure
3. Shape inference function
4. Backend-specific implementations

Sources: [source/operator/op.h:38-144](). [source/operator/op_name.h:27-130]()

### Serializer Module

The serializer module is responsible for handling model loading and parsing. Its main functions include:
- Parsing binary model formats (.tmfile)
- Converting model parameters to internal representations
- Creating tensor objects for model weights and activations
- Building computational graphs from model definitions

The serializer supports Tengine's own model format (TMFile) which is a compact binary representation optimized for embedded deployment.

```mermaid
flowchart LR
    A["TMFile (.tmfile)"] -->|read by| B["Serializer"]
    B -->|creates| C["Computational Graph"]
    C -->|contains| D1["Tensors"]
    C -->|contains| D2["Nodes"]
    C -->|contains| D3["Operators"]
    C -->|contains| D4["Subgraphs"]
    
    subgraph "TMFile Format"
        E["TM2_Header"] -->|points to| F["TM2_Model"]
        F -->|contains| G["TM2_Subgraph"]
        G -->|contains| H1["TM2_Node"]
        G -->|contains| H2["TM2_Tensor"]
        G -->|contains| H3["TM2_Buffer"]
        H1 -->|has| I["TM2_Operator"]
    end
```

The TMFile format includes headers, model definitions, subgraphs, nodes, tensors, and buffers, organized in a structured binary format for efficient loading and execution.

Sources: [source/serializer/tmfile/tm2_format.h:35-264]()

## Execution Flow

The execution flow in Tengine involves several stages from model loading to inference:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as Tengine API
    participant Sched as Scheduler
    participant Graph as Graph Manager
    participant Dev as Device Backend
    
    App->>API: Load model (.tmfile)
    API->>Sched: Initialize scheduler
    Sched->>Graph: Create computational graph
    
    App->>API: Set input tensor data
    API->>Graph: Update input tensors
    
    App->>API: Run inference
    API->>Sched: Schedule execution
    Sched->>Graph: Optimize graph
    Sched->>Graph: Partition into subgraphs
    
    loop For each subgraph
        Sched->>Dev: Dispatch subgraph
        Dev->>Dev: PreRun (prepare execution)
        Dev->>Dev: Run (execute operations)
        Dev->>Dev: PostRun (cleanup)
    end
    
    Graph->>API: Return results
    API->>App: Provide output tensors
```

The execution involves:
1. **Model Loading**: Parsing the model file and creating the computational graph
2. **Graph Optimization**: Fusing operations, eliminating redundant computations
3. **Graph Partitioning**: Dividing the graph into subgraphs for different backends
4. **Execution**: Running each subgraph on the appropriate hardware backend
5. **Result Collection**: Gathering outputs and providing them to the application

Sources: [source/device/tim-vx/timvx_executor.cc:242-609](), [source/device/tensorrt/trt_executor.cc:117-381]()

## Model Conversion and Quantization

Tengine provides a model conversion pipeline to support models from various deep learning frameworks:

```mermaid
flowchart LR
    A1["ONNX Model"] --> B1["onnx2tengine"]
    A2["Caffe Model"] --> B2["caffe2tengine"]
    A3["TensorFlow Model"] --> B3["tf2tengine"]
    A4["Other Frameworks"] --> B4["xxx2tengine"]
    
    B1 & B2 & B3 & B4 --> C["IR Graph"]
    
    C --> D["Graph Optimizer"]
    D --> E["Optimized IR Graph"]
    
    E --> F1["FP32 .tmfile"]
    
    E --> G["Quantization Tool"]
    G --> F2["INT8 .tmfile"]
    G --> F3["UINT8 .tmfile"]
```

The conversion process:
1. Converting models from different frameworks to Tengine's internal representation
2. Optimizing the graph structure
3. Generating the compact TMFile format
4. Optional quantization to lower precision for faster execution on edge devices

Quantization reduces model size and improves inference speed by converting floating-point weights and activations to lower precision integer formats, with minimal accuracy loss.

Sources: [README.md:46-63](), [README_EN.md:53-62]()

## Hardware Acceleration Strategy

Tengine employs a flexible hardware acceleration strategy, leveraging various backend implementations for different hardware targets:

```mermaid
graph TD
    A["Tengine Framework"] --> B["Device Backend Interface"]
    
    B -->|"CPU (ARM/x86)"| C1["Multi-threaded Execution"]
    B -->|"NPU (TIM-VX)"| C2["Hardware-specific Acceleration"]
    B -->|"GPU (TensorRT)"| C3["CUDA-based Acceleration"]
    B -->|"GPU (Vulkan)"| C4["Cross-platform GPU Acceleration"]
    
    C1 --> D1["SIMD Optimization"]
    C1 --> D2["Thread Pool Management"]
    
    C2 --> E1["Direct Hardware Mapping"]
    C2 --> E2["Specialized Operation Implementation"]
    
    C3 --> F1["GPU Kernel Optimization"]
    C3 --> F2["Mixed Precision Execution"]
    
    C4 --> G1["Vulkan Compute Shaders"]
    C4 --> G2["Cross-device Compatibility"]
```

The hardware acceleration approach varies by backend:
- **CPU Backend**: Leverages multi-threading and SIMD instructions
- **TIM-VX Backend**: Directly maps to VeriSilicon NPU hardware
- **TensorRT Backend**: Utilizes NVIDIA's GPU acceleration and optimization
- **Vulkan Backend**: Provides cross-platform GPU acceleration

Each backend implements operator-specific optimizations suited to the underlying hardware architecture.

Sources: [source/device/tim-vx/timvx_executor.cc:242-381](), [source/device/tensorrt/trt_executor.cc:117-405]()

## Supported Operations

Tengine supports a comprehensive set of neural network operations, with varying support across different hardware backends:

| Operation | CPU | TIM-VX | TensorRT | Description |
|-----------|-----|--------|----------|-------------|
| Convolution | ✅ | ✅ | ✅ | 2D convolution with various options |
| BatchNorm | ✅ | ✅ | ✅ | Batch normalization |
| Pooling | ✅ | ✅ | ✅ | Max/Avg/Global pooling |
| ReLU/ReLU6 | ✅ | ✅ | ✅ | Rectified Linear Unit activation |
| Eltwise | ✅ | ✅ | ✅ | Element-wise operations (add, mul, etc.) |
| Concat | ✅ | ✅ | ✅ | Concatenation along specified axis |
| Split | ✅ | ✅ | ✅ | Splitting tensor along specified axis |
| Reshape | ✅ | ✅ | ✅ | Reshaping tensor dimensions |
| Fully Connected | ✅ | ✅ | ✅ | Matrix multiplication with bias addition |
| Softmax | ✅ | ✅ | ✅ | Softmax normalization |
| LSTM/GRU | ✅ | ❌ | ✅* | Recurrent network operations |
| LayerNorm | ✅ | ✅ | ❌ | Layer normalization |
| GELU | ✅ | ✅ | ❌ | Gaussian Error Linear Unit activation |

*With specific TensorRT version requirements

Backend-specific operation support is defined in the respective limit files for each backend.

Sources: [source/device/tim-vx/timvx_limit.hpp:31-136](), [source/device/tensorrt/trt_limit.hpp:49-174]()

## Application Integration

Tengine provides a simple and consistent API for application integration, supporting various usage patterns:

```mermaid
sequenceDiagram
    participant App as Application
    participant Tengine as Tengine Framework
    
    App->>Tengine: init_tengine()
    App->>Tengine: load_model(model_file)
    App->>Tengine: create_runtime_graph(model)
    
    App->>Tengine: set_graph_input_tensor(graph, data)
    App->>Tengine: prerun_graph(graph)
    
    loop Inference
        App->>Tengine: run_graph(graph)
        Tengine->>App: Return results
    end
    
    App->>Tengine: postrun_graph(graph)
    App->>Tengine: destroy_graph(graph)
    App->>Tengine: release_tengine()
```

Applications interact with Tengine through a C API that abstracts the underlying complexity, providing a simple interface for model loading, inference execution, and result retrieval.

The API allows applications to:
- Load models from various sources
- Configure execution parameters
- Run inference across different hardware targets
- Access inference results efficiently

Sources: [examples/tm_classification.c](), [examples/tm_yolov5s.cpp]()

## Summary

Tengine's architecture is designed for lightweight, efficient neural network inference on embedded and edge devices. The modular approach with clear separation between frontend and hardware backends enables:

1. **Cross-platform Deployment**: Run models on CPU, GPU, NPU with the same API
2. **Optimized Performance**: Hardware-specific acceleration for each supported platform
3. **Flexible Model Support**: Convert and run models from major deep learning frameworks
4. **Resource Efficiency**: Operate within the constraints of embedded devices

This architecture makes Tengine particularly well-suited for AIoT applications where computational resources are limited but efficient neural network inference is required.

---

