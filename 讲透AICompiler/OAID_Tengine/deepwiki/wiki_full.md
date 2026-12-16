# Page: Overview

# Overview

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

</details>



Tengine is a lightweight, highly efficient, and cross-platform deep learning inference framework developed by OPEN AI LAB. Designed specifically for AIoT (Artificial Intelligence of Things) applications, Tengine enables fast and efficient deployment of neural network models on resource-constrained embedded devices while maintaining compatibility across diverse hardware platforms.

This page provides a comprehensive overview of the Tengine framework, including its architecture, core components, and key features. For specific implementation details on model conversion, see [Model Conversion](#3), for hardware-specific backends, see [Device Backends](#2.1), and for quantization tools, see [Quantization](#4).

## Purpose and Key Features

Tengine addresses the challenges of deploying deep learning models on embedded and edge devices through several distinctive features:

- **Lightweight Design**: Core implementation in C language with minimal dependencies
- **Cross-Platform Compatibility**: Support for x86, ARM, MIPS, and other architectures
- **Hardware Acceleration**: Multiple backends for CPU, GPU, NPU, and other computing units
- **Performance Optimization**: Quantization (INT8/UINT8) for improved inference speed
- **Front-end/Back-end Separation**: Clean abstraction for easier porting to new hardware
- **Unified API**: Consistent programming interface across different hardware platforms

Sources: [README.md:17-20](), [README_EN.md:18-21]()

## Architecture Overview

Tengine follows a modular architecture with clear separation between frontend and backend components, allowing efficient execution of neural networks across different hardware platforms.

```mermaid
flowchart TB
    subgraph "Applications"
        A["Example Applications"]
    end
    
    subgraph "Tengine Framework"
        B["Tengine API"]
        
        subgraph "Core Components"
            C["Scheduler"]
            D["Graph Management"]
            E["Operators (Frontend)"]
            F["Device Abstraction"]
            S["Serializer"]
        end
        
        subgraph "Device Backends"
            G1["CPU Backend"]
            G2["TIM-VX Backend"]
            G3["TensorRT Backend"]
            G4["Vulkan Backend"]
            G5["ACL Backend"]
            G6["OpenDLA Backend"]
        end
    end
    
    subgraph "Model Conversion"
        H["Convert Tools"]
        I["Quantization Tools"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> F
    D --> E
    F --> G1 & G2 & G3 & G4 & G5 & G6
    S --> D
    H --> S
    I --> H
```

Sources: [README.md:21-26](), [README_EN.md:24-29](), [README.md:31]()

## Core Components

Tengine's architecture consists of four primary modules:

| Component | Description | Source Location |
|-----------|-------------|----------------|
| **Device** | Backend implementations for various hardware platforms (CPU, GPU, NPU) | `source/device` |
| **Scheduler** | Core engine that manages NNIR, computation graphs, hardware resources, and execution | `source/scheduler` |
| **Operator** | Frontend implementation of neural network operators | `source/operator` |
| **Serializer** | Parses and decodes model files (tmfile format) | `source/serializer` |

Sources: [README.md:21-26](), [README_EN.md:24-29]()

### Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "Tengine API"
    participant Graph as "Graph Manager"
    participant Sched as "Scheduler"
    participant Device as "Device Backend"
    
    App->>API: Load model (tmfile)
    API->>Graph: Parse model
    App->>API: Create context (CPU/TIM-VX/TensorRT/etc.)
    App->>API: Set input tensor
    App->>API: Run inference
    API->>Sched: Schedule operators
    Sched->>Device: Execute operations
    Device->>Sched: Return results
    Sched->>API: Process outputs
    API->>App: Return inference results
```

Sources: [examples/README.md:98-102](), [examples/README_EN.md:103-107]()

## Model Processing Pipeline

Tengine provides a complete pipeline for deep learning model deployment, from model conversion to optimized inference.

### Model Conversion Workflow

```mermaid
flowchart LR
    subgraph "Source Models"
        A1["ONNX"]
        A2["TensorFlow"]
        A3["Caffe"]
        A4["Darknet"]
        A5["NCNN"]
        A6["TFLite"]
        A7["MXNet"]
    end
    
    subgraph "Convert Tools"
        B1["onnx2tengine"]
        B2["tf2tengine"]
        B3["caffe2tengine"]
        B4["darknet2tengine"]
        B5["ncnn2tengine"]
        B6["tflite2tengine"]
        B7["mxnet2tengine"]
    end
    
    subgraph "Internal Representation"
        C["IR Graph"]
        D["Graph Optimizer"]
        E["Optimized IR"]
    end
    
    subgraph "Model Formats"
        F1["FP32 .tmfile"]
        F2["INT8 .tmfile"]
        F3["UINT8 .tmfile"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    A6 --> B6
    A7 --> B7
    
    B1 & B2 & B3 & B4 & B5 & B6 & B7 --> C
    C --> D
    D --> E
    E --> F1
    E --> F2
    E --> F3
```

Sources: [README.md:52-59](), [README_EN.md:55-57]()

### Quantization Support

Tengine supports model quantization to improve inference performance on resource-constrained devices:

- **FP32**: Standard floating-point precision models
- **INT8**: 8-bit integer quantization for improved performance with minimal accuracy loss
- **UINT8**: Unsigned 8-bit integer quantization

The quantization tools can convert FP32 models to INT8/UINT8 formats for optimized deployment.

Sources: [README.md:63](), [examples/README.md:63-64](), [examples/README_EN.md:63-64]()

## Hardware Backend Support

Tengine provides a flexible device abstraction layer that enables execution on various hardware platforms:

```mermaid
flowchart TD
    A["Tengine Device Abstraction"]
    
    A --> B1["CPU Backend"]
    A --> B2["GPU Backends"]
    A --> B3["NPU Backends"]
    A --> B4["Other Backends"]
    
    B1 --> C1["x86 (SSE/AVX)"]
    B1 --> C2["ARM (NEON)"]
    B1 --> C3["MIPS"]
    
    B2 --> D1["TensorRT"]
    B2 --> D2["Vulkan"]
    B2 --> D3["CUDA"]
    B2 --> D4["OpenCL"]
    
    B3 --> E1["TIM-VX"]
    B3 --> E2["ACL"]
    
    B4 --> F1["OpenDLA"]
    B4 --> F2["Custom Backends"]
```

Sources: [README.md:23](), [README_EN.md:26](), [README.md:70-72](), [README_EN.md:65-66]()

### TIM-VX Backend

Tengine integrates with TIM-VX (Tensor Interface Module for Vision acceleration), which provides acceleration for VeriSilicon NPUs. This backend is particularly useful for edge AI applications requiring high performance with low power consumption.

Sources: [README.md:71](), [README_EN.md:65]()

### AutoKernel Plugin

The AutoKernel plugin allows for automatic optimization of operators, which can then be deployed to Tengine with minimal effort. This enables better performance through specialized implementations of key operations.

Sources: [README.md:75](), [README_EN.md:69]()

## Supported Applications

Tengine supports a wide range of deep learning applications, as demonstrated by its example applications:

| Application Type | Supported Models |
|------------------|------------------|
| Classification | MobileNet, ResNet, EfficientNet |
| Object Detection | YOLOv3/v4/v5, SSD, RetinaFace, SCRFD, NanoDet, EfficientDet, YOLOX |
| Segmentation | U-Net, Yolact, PaddleSeg |
| Pose Estimation | OpenPose, HRNet |
| Face Recognition | MobileFaceNet, Landmark |
| OCR | CRNN |

Sources: [examples/README.md:6-22](), [examples/README_EN.md:7-23]()

## Deployment Options

Tengine provides multiple deployment options to suit different use cases:

- **Native Library**: Direct integration with applications via C API
- **Container Deployment**: Integration with SuperEdge for containerized edge computing
- **Cross-Platform**: Support for Android, Linux, and OHOS (HarmonyOS)

Sources: [README.md:77-81](), [README_EN.md:71-73](), [doc/docs_en/source_compile/compile_ohos.md]()

## Model Zoo

Tengine maintains a model zoo containing pre-converted models ready for deployment, available from:

- Baidu Netdisk: [Link provided in documentation]
- Google Drive: [Link provided in documentation]

Models are provided in the `.tmfile` format, Tengine's optimized model format.

Sources: [README.md:46-48](), [README_EN.md:48-50]()

## Summary

Tengine provides a comprehensive solution for deploying deep learning models on embedded and edge devices, with a focus on performance, flexibility, and ease of use. Its modular architecture, support for multiple hardware backends, and optimization capabilities make it well-suited for a wide range of AIoT applications.

---

# Page: Architecture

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

# Page: Device Backends

# Device Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tm_classification_acl.c](examples/tm_classification_acl.c)
- [examples/tm_classification_cuda.cpp](examples/tm_classification_cuda.cpp)
- [examples/tm_classification_trt.cpp](examples/tm_classification_trt.cpp)
- [examples/tm_mobilenet_ssd_acl.c](examples/tm_mobilenet_ssd_acl.c)
- [examples/tm_nanodet_m_timvx.cpp](examples/tm_nanodet_m_timvx.cpp)
- [examples/tm_scrfd_trt_fp16.cpp](examples/tm_scrfd_trt_fp16.cpp)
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



The Device Backends system in Tengine provides hardware abstraction to enable model inference across different hardware platforms, including CPUs, GPUs, NPUs, and other accelerators. This page documents the architecture, implementation, and usage of the device backend framework that allows Tengine to efficiently utilize various hardware targets.

For information about specific model conversion tools that produce optimized models for these backends, see [Model Conversion](#3).

## Device Backend Architecture

The Device Backend architecture in Tengine follows a plugin-based design pattern that enables the framework to run neural network models across diverse hardware platforms while maintaining a unified API for applications. Each backend implements hardware-specific versions of tensor operations while conforming to a standardized interface.

```mermaid
flowchart TB
    subgraph "Application Layer"
        App["User Application"]
    end
    
    subgraph "Tengine Framework"
        API["Tengine API"]
        Scheduler["Scheduler"]
        GraphMgmt["Graph Management"]
        
        subgraph "Device Abstraction Layer"
            DeviceInterface["Device Interface"]
            Context["Context Management"]
        end
    end
    
    subgraph "Device Backends"
        CPU["CPU Backend"]
        TIMVX["TIM-VX Backend\n(VeriSilicon NPU)"]
        TRT["TensorRT Backend\n(NVIDIA GPU)"]
        ACL["ACL Backend\n(ARM Compute Library)"]
        CUDA["CUDA Backend"]
        Vulkan["Vulkan Backend"]
    end
    
    App --> API
    API --> Scheduler
    Scheduler --> GraphMgmt
    Scheduler --> DeviceInterface
    Context --> DeviceInterface
    
    DeviceInterface --> CPU
    DeviceInterface --> TIMVX
    DeviceInterface --> TRT
    DeviceInterface --> ACL
    DeviceInterface --> CUDA
    DeviceInterface --> Vulkan
```

Sources: 
- [source/device/tim-vx/timvx_executor.hpp](source/device/tim-vx/timvx_executor.hpp)
- [source/device/tensorrt/trt_executor.hpp](source/device/tensorrt/trt_executor.hpp)

## Backend Initialization and Execution Flow

The diagram below illustrates how a model is executed using a specific hardware backend in Tengine:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as Tengine API
    participant Context as Context Manager
    participant Graph as Graph Manager
    participant Scheduler as Scheduler
    participant Backend as Device Backend
    
    App->>API: init_tengine()
    App->>Context: create_context("backend_name", 1)
    App->>Context: add_context_device(context, "DEVICE_NAME")
    App->>Graph: create_graph(context, "tengine", model_file)
    
    App->>Graph: set_tensor_shape()
    App->>Graph: set_tensor_buffer()
    
    App->>Graph: prerun_graph_multithread()
    Graph->>Scheduler: Partition graph into subgraphs
    Scheduler->>Backend: VXEnginePreRun() / PreRun()
    Backend->>Backend: Create backend objects
    Backend->>Backend: Build computation graph
    
    App->>Graph: run_graph()
    Graph->>Backend: VXEngineRun() / Run()
    Backend->>Backend: Execute on hardware
    Backend-->>App: Return results
    
    App->>Graph: postrun_graph()
    App->>Graph: destroy_graph()
    App->>API: release_tengine()
```

Sources:
- [source/device/tim-vx/timvx_executor.cc:384-609](source/device/tim-vx/timvx_executor.cc:384-609)
- [source/device/tensorrt/trt_executor.cc:523-743](source/device/tensorrt/trt_executor.cc:523-743)

## Available Backends

Tengine currently supports multiple hardware backends, each implemented as a plugin with specific capabilities and optimization strategies.

### CPU Backend

The CPU backend is the default and most portable backend in Tengine. It supports all operators and runs on any CPU. It's included by default and does not require special configuration.

### TIM-VX Backend

The TIM-VX backend targets VeriSilicon NPUs through the TIM-VX (Tensor Interface Module for Vision Acceleration) API.

Key features:
- Optimized for VeriSilicon NPU architectures
- Support for FP32, FP16, INT8 and UINT8 precision
- Efficient tensor memory management
- Model caching for faster initialization

The backend implementation is defined by the `VXEngine` class:

```cpp
class VXEngine
{
public:
    // Core methods
    int VXEnginePreRun(struct subgraph* subgraph);
    int VXEngineRun(struct subgraph* subgraph);
    void VXEnginePostRun();

private:
    // TIM-VX objects
    std::shared_ptr<tim::vx::Context> context;
    std::shared_ptr<tim::vx::Graph> graph;
    std::shared_ptr<tim::vx::Operation> ops;
    
    // Tensor mappings
    dict_irt2vxt vx_tensor_map;
    dict_irt2vxo vx_node_map;
    
    // Helper methods
    int Build(struct subgraph* subgraph);
    int VXTensorMap(struct graph* ir_graph, int ir_tensor_idx, int spec_type);
    
    // Operation implementation methods
    bool AddConvolutionNode(struct node* ir_node);
    bool AddPoolingNode(struct node* ir_node);
    // ... more operations
};
```

Sources:
- [source/device/tim-vx/timvx_executor.hpp:98-161](source/device/tim-vx/timvx_executor.hpp:98-161)
- [source/device/tim-vx/timvx_executor.cc:39-161](source/device/tim-vx/timvx_executor.cc:39-161)

### TensorRT Backend

The TensorRT backend leverages NVIDIA's TensorRT for accelerated inference on NVIDIA GPUs.

Key features:
- High-performance execution on NVIDIA GPUs
- Support for FP32, FP16, and INT8 precision modes
- CUDA graph optimization
- Support for DLA (Deep Learning Accelerator) on capable platforms

The backend implementation is defined by the `TensorRTEngine` class:

```cpp
class TensorRTEngine
{
public:
    // Core methods
    int PreRun(struct subgraph* subgraph, struct trt_option* opt);
    int Run(struct subgraph* subgraph);
    int PoseRun(struct subgraph* subgraph);
    void SetOption(trt_opt_t* opt);

private:
    // TensorRT objects
    nvinfer1::IBuilder* builder;
    nvinfer1::INetworkDefinition* network;
    nvinfer1::IBuilderConfig* config;
    nvinfer1::ICudaEngine* engine;
    nvinfer1::IExecutionContext* context;
    
    // Tensor mappings
    std::map<uint16_t, nvinfer1::ITensor*> tensor_real_map;
    std::map<uint16_t, uint16_t> tensor_swap_map;
    std::map<uint16_t, nvinfer1::ILayer*> layer_map;
    
    // Configuration
    trt_opt_t option;
    nvinfer1::DataType precision;
    
    // Helper methods
    int Build(struct subgraph* subgraph);
    bool AddTensor(struct graph* ir_graph, struct tensor* ir_tensor);
    
    // Operation implementation methods
    bool AddConvolutionNode(struct graph* ir_graph, struct node* node);
    bool AddPoolingNode(struct graph* ir_graph, struct node* node);
    // ... more operations
};
```

Sources:
- [source/device/tensorrt/trt_executor.hpp:45-120](source/device/tensorrt/trt_executor.hpp:45-120)
- [source/device/tensorrt/trt_executor.cc:80-143](source/device/tensorrt/trt_executor.cc:80-143)

### Other Backends

Tengine also supports several other backends:

1. **ACL (ARM Compute Library) Backend**:
   - Optimized for ARM Mali GPUs and Cortex CPUs
   - Provides acceleration for mobile and embedded devices
   
2. **CUDA Backend**:
   - Direct CUDA implementation for NVIDIA GPUs
   - Alternative to TensorRT for more flexibility

3. **Vulkan Backend**:
   - Cross-platform GPU acceleration using Vulkan API
   - Works on various GPU vendors

Sources:
- [examples/tm_classification_acl.c:63-177](examples/tm_classification_acl.c:63-177)
- [examples/tm_classification_cuda.cpp:63-77](examples/tm_classification_cuda.cpp:63-77)

## Backend Registration and Operation Support

Each backend implements a specific set of operators from Tengine's unified operator list. The supported operators are defined in header files for each backend.

### TIM-VX Supported Operations

```mermaid
graph LR
    subgraph "TIM-VX Operator Support"
        TengineIR["Tengine IR Graph"] --> OpMap["Operation Mapping"]
        OpMap --> TIMVXOP["TIM-VX Operation"]
        TIMVXOP --> TIMVXE["TIM-VX Execution"]
    end
    
    subgraph "Supported Operations"
        Conv["Convolution"]
        Pool["Pooling"]
        Concat["Concat"]
        Eltwise["Eltwise"]
        FC["FullyConnected"]
        BatchNorm["BatchNorm"]
        Activation["Activation Functions"]
    end
    
    OpMap --> Conv & Pool & Concat & Eltwise & FC & BatchNorm & Activation
```

The TIM-VX backend supports a wide range of operators including:

| Operator Type | Supported |
|---------------|-----------|
| Convolution   | ✓ |
| Deconvolution | ✓ |
| Pooling       | ✓ |
| Fully Connected | ✓ |
| BatchNorm     | ✓ |
| Concat        | ✓ |
| Eltwise       | ✓ |
| ReLU/ReLU6    | ✓ |
| Sigmoid       | ✓ |
| Tanh          | ✓ |
| Softmax       | ✓ |
| Reshape       | ✓ |
| Transpose     | ✓ |
| GELU          | ✓ |
| LayerNorm     | ✓ |

Sources:
- [source/device/tim-vx/timvx_limit.hpp:31-137](source/device/tim-vx/timvx_limit.hpp:31-137)
- [source/device/tim-vx/timvx_executor.cc:242-380](source/device/tim-vx/timvx_executor.cc:242-380)

### TensorRT Supported Operations

TensorRT backend supports a different set of operations, with the support level depending on the TensorRT version:

| Operator Type | Supported | Minimum TensorRT Version |
|---------------|-----------|--------------------------|
| Convolution   | ✓ | 5.0 |
| Pooling       | ✓ | 5.0 |
| Fully Connected | ✓ | 5.0 |
| Concat        | ✓ | 5.0 |
| Eltwise       | ✓ | 5.0 |
| ReLU/ReLU6    | ✓ | 5.0 |
| Softmax       | ✓ | 5.0 |
| Reshape       | ✓ | 5.0 |
| Slice         | ✓ | 6.0 |
| Resize        | ✓ | 6.0 |
| Clip          | ✓ | 6.0 |
| RELU1         | ✓ | 6.0 |

Sources:
- [source/device/tensorrt/trt_limit.hpp:49-174](source/device/tensorrt/trt_limit.hpp:49-174)
- [source/device/tensorrt/trt_executor.cc:117-402](source/device/tensorrt/trt_executor.cc:117-402)

## Backend Configuration and Selection

To use a specific backend in Tengine, you need to:

1. Create a context for the backend
2. Set the backend-specific options
3. Create a graph using that context
4. Run the model on the selected backend

### TIM-VX Backend Configuration Example

```cpp
// Initialize Tengine
init_tengine();

// Create TIM-VX context
context_t timvx_context = create_context("timvx", 1);
int rtt = add_context_device(timvx_context, "TIMVX");
if (0 > rtt) {
    fprintf(stderr, "Add context device TIM-VX failed.\n");
    return -1;
}

// Create graph with TIM-VX context
graph_t graph = create_graph(timvx_context, "tengine", model_file);
```

### TensorRT Backend Configuration Example

```cpp
// Initialize Tengine
init_tengine();

// Create TensorRT context with options
trt_option trt_opt = {0};
trt_opt.dev_name = "TensorRT";
trt_opt.dla_index = 0;
trt_opt.gpu_index = 0;
trt_opt.precision = TENGINE_DT_FP16;
context_t trt_context = create_context("trt", 1);
int rtt = set_context_device(trt_context, "TensorRT", &trt_opt, sizeof(trt_opt));
if (0 > rtt) {
    fprintf(stderr, "Add context device TensorRT failed.\n");
    return -1;
}

// Create graph with TensorRT context
graph_t graph = create_graph(trt_context, "tengine", model_file);
```

Sources:
- [examples/tm_scrfd_trt_fp16.cpp:414-434](examples/tm_scrfd_trt_fp16.cpp:414-434)
- [examples/tm_classification_trt.cpp:62-73](examples/tm_classification_trt.cpp:62-73)

## Model Execution Flow

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> CreateContext
    CreateContext --> CreateGraph
    CreateGraph --> SetInputTensors
    SetInputTensors --> PreRun
    
    state PreRun {
        [*] --> BuildBackendGraph
        BuildBackendGraph --> CompileGraph
        CompileGraph --> AllocateResources
        AllocateResources --> [*]
    }
    
    PreRun --> Run
    
    state Run {
        [*] --> CopyInputToDevice
        CopyInputToDevice --> ExecuteOperations
        ExecuteOperations --> CopyOutputFromDevice
        CopyOutputFromDevice --> [*]
    }
    
    Run --> PostRun
    PostRun --> ReleaseResources
    ReleaseResources --> [*]
```

### TIM-VX Execution Process

The TIM-VX backend execution process involves:

1. **PreRun Stage**:
   - Converting Tengine tensors to TIM-VX tensors
   - Building the TIM-VX computation graph
   - Optionally caching the compiled model for faster loading

2. **Run Stage**:
   - Copying input data to TIM-VX tensors
   - Executing the TIM-VX graph
   - Copying output data from TIM-VX tensors back to Tengine tensors

3. **PostRun Stage**:
   - Cleaning up resources

Sources:
- [source/device/tim-vx/timvx_executor.cc:384-609](source/device/tim-vx/timvx_executor.cc:384-609)
- [source/device/tim-vx/timvx_executor.cc:611-694](source/device/tim-vx/timvx_executor.cc:611-694)

### TensorRT Execution Process

The TensorRT backend execution process involves:

1. **PreRun Stage**:
   - Creating TensorRT builder, network, and config objects
   - Setting precision and optimization profiles
   - Building the TensorRT engine
   - Allocating CUDA memory for inputs and outputs

2. **Run Stage**:
   - Copying input data to GPU memory
   - Executing the TensorRT engine
   - Copying output data from GPU memory back to host

3. **PostRun Stage**:
   - Freeing memory resources
   - Destroying TensorRT objects

Sources:
- [source/device/tensorrt/trt_executor.cc:523-743](source/device/tensorrt/trt_executor.cc:523-743)
- [source/device/tensorrt/trt_executor.cc:746-800](source/device/tensorrt/trt_executor.cc:746-800)

## Operation Mapping

Each backend implements a mechanism to map Tengine operators to backend-specific operations. This typically involves:

1. Adding tensor mapping between Tengine and backend tensors
2. Converting operator parameters to backend-specific format
3. Creating and configuring backend operation nodes
4. Building the backend computation graph

### TIM-VX Operator Mapping Example (Convolution)

The TIM-VX backend maps Tengine's convolution operator to TIM-VX's convolution operation:

```cpp
bool VXEngine::AddConvolutionNode(struct node* ir_node)
{
    // Get tensors and parameters
    struct graph* ir_graph = ir_node->graph;
    struct tensor* input_tensor = get_ir_graph_tensor(ir_graph, ir_node->input_tensors[0]);
    struct tensor* weight_tensor = get_ir_graph_tensor(ir_graph, ir_node->input_tensors[1]);
    struct tensor* output_tensor = get_ir_graph_tensor(ir_graph, ir_node->output_tensors[0]);
    struct conv_param* param = (struct conv_param*)ir_node->op.param_mem;
    
    // Map parameters to TIM-VX format
    tim::vx::PadType pad_type = tim::vx::PadType::AUTO;
    tim::vx::DataLayout layout = tim::vx::DataLayout::WHCN;
    
    // Create TIM-VX operation
    auto conv = graph->CreateOperation<tim::vx::ops::Conv2d>(
        param->output_channel, 
        {param->kernel_h, param->kernel_w},
        {param->stride_h, param->stride_w},
        {param->pad_h0, param->pad_h1, param->pad_w0, param->pad_w1},
        {param->dilation_h, param->dilation_w},
        param->group, 
        pad_type, 
        layout, 
        tim::vx::DataLayout::WHCI
    );
    
    // Bind inputs and outputs
    std::vector<std::shared_ptr<tim::vx::Tensor>> conv_in_tensor;
    conv_in_tensor.push_back(this->vx_tensor_map[input_tensor->index]);
    conv_in_tensor.push_back(this->vx_tensor_map[weight_tensor->index]);
    
    if(ir_node->input_num > 2)
    {
        struct tensor* bias_tensor = get_ir_graph_tensor(ir_graph, ir_node->input_tensors[2]);
        conv_in_tensor.push_back(this->vx_tensor_map[bias_tensor->index]);
    }
    
    (*conv).BindInputs(conv_in_tensor);
    (*conv).BindOutputs({this->vx_tensor_map[output_tensor->index]});
    
    return true;
}
```

### TensorRT Operator Mapping Example (Convolution)

The TensorRT backend maps Tengine's convolution operator to TensorRT's convolution layers:

```cpp
bool TensorRTEngine::AddConvolutionNode(struct graph* ir_graph, struct node* node)
{
    // Get tensors and parameters
    struct tensor* input_tensor = get_ir_graph_tensor(ir_graph, node->input_tensors[0]);
    struct tensor* output_tensor = get_ir_graph_tensor(ir_graph, node->output_tensors[0]);
    struct conv_param* param = (struct conv_param*)node->op.param_mem;
    
    // Create weights and configure parameters
    nvinfer1::Weights kernel{nvinfer1::DataType::kFLOAT, nullptr, 0};
    nvinfer1::Weights bias{nvinfer1::DataType::kFLOAT, nullptr, 0};
    
    // Fill weight and bias data
    
    // Create TensorRT convolution layer
    nvinfer1::IConvolutionLayer* layer;
    if(param->group > 1)
    {
        // Create grouped convolution
        layer = this->network->addConvolutionNd(*trt_tensor, param->output_channel, 
                                              nvinfer1::DimsHW(param->kernel_h, param->kernel_w), 
                                              kernel, bias);
    }
    else
    {
        // Create standard convolution
        layer = this->network->addConvolutionNd(*trt_tensor, param->output_channel, 
                                              nvinfer1::DimsHW(param->kernel_h, param->kernel_w), 
                                              kernel, bias);
    }
    
    // Configure layer parameters
    layer->setStride(nvinfer1::DimsHW(param->stride_h, param->stride_w));
    layer->setPadding(nvinfer1::DimsHW(param->pad_h0, param->pad_w0));
    layer->setDilation(nvinfer1::DimsHW(param->dilation_h, param->dilation_w));
    layer->setName(node->name);
    
    // Store layer and handle activation if needed
    
    return true;
}
```

Sources:
- TIM-VX operator implementations in `source/device/tim-vx/op/` directory
- TensorRT operator implementations in `source/device/tensorrt/op/` directory

## Advanced Features

### Model Caching (TIM-VX)

The TIM-VX backend supports model caching to speed up initialization:

```cpp
// Check for cached model
std::string cache_file_name = "tm_" + graph_name_field + "_" + subgraph_name_field + ".tmcache";
std::string full_cache_file_path;

const char *env_cache_path = getenv(TE_MODEL_CACHE_PATH);
if (nullptr != env_cache_path)
{
    full_cache_file_path = std::string(env_cache_path) + "/" + full_cache_file_path;
}
else
{
    full_cache_file_path = "./" + cache_file_name;
}

// If cache exists, load it
if (cache_exists) {
    // Load cached binary
    auto nbg_node = this->graph->CreateOperation<tim::vx::ops::NBG>(nbg_buffer.data(), 
                                                                   subgraph_input_count, 
                                                                   subgraph_output_count);
    // Bind inputs and outputs
}
else {
    // Build and cache the model
    size_t bin_size = -1;
    auto ret = graph->CompileToBinary(nullptr, &bin_size);
    // Save binary to cache file
}
```

Sources:
- [source/device/tim-vx/timvx_executor.cc:388-595](source/device/tim-vx/timvx_executor.cc:388-595)

### Precision Control (TensorRT)

The TensorRT backend supports different precision modes:

```cpp
// Set precision mode
nvinfer1::DataType type{ nvinfer1::DataType::kFLOAT };
if (0 != get_type(opt->precision, type))
{
    fprintf(stderr, "Tengine: Target precision(%d) is not supported.\n", opt->precision);
    return -1;
}

switch (type)
{
    case nvinfer1::DataType::kFLOAT:
        // Use TF32 if available (Ampere+)
        if (this->builder->platformHasTf32())
        {
            this->config->setFlag(nvinfer1::BuilderFlag::kTF32);
            this->precision = nvinfer1::DataType::kFLOAT;
        }
        break;
    case nvinfer1::DataType::kHALF:
        // Use FP16 if available
        if (this->builder->platformHasFastFp16())
        {
            this->config->setFlag(nvinfer1::BuilderFlag::kFP16);
            this->precision = nvinfer1::DataType::kHALF;
        }
        break;
    case nvinfer1::DataType::kINT8:
        // Use INT8 if available and model has quantization parameters
        if (this->builder->platformHasFastInt8())
        {
            if (input has quant params)
            {
                this->config->setFlag(nvinfer1::BuilderFlag::kINT8);
                this->config->setInt8Calibrator(nullptr);
                this->precision = nvinfer1::DataType::kINT8;
            }
        }
        break;
}
```

Sources:
- [source/device/tensorrt/trt_executor.cc:569-632](source/device/tensorrt/trt_executor.cc:569-632)

## Usage Examples

### Using TIM-VX Backend

```cpp
#include "tengine/c_api.h"

int main()
{
    // Initialize Tengine
    init_tengine();
    
    // Create TIM-VX context
    context_t timvx_context = create_context("timvx", 1);
    add_context_device(timvx_context, "TIMVX");
    
    // Create graph with TIM-VX context
    graph_t graph = create_graph(timvx_context, "tengine", model_file);
    
    // Set input tensors
    tensor_t input_tensor = get_graph_input_tensor(graph, 0, 0);
    set_tensor_shape(input_tensor, dims, 4);
    set_tensor_buffer(input_tensor, input_data, input_size);
    
    // Run inference
    prerun_graph_multithread(graph, opt);
    run_graph(graph, 1);
    
    // Get output
    tensor_t output_tensor = get_graph_output_tensor(graph, 0, 0);
    float* output_data = (float*)get_tensor_buffer(output_tensor);
    
    // Cleanup
    postrun_graph(graph);
    destroy_graph(graph);
    release_tengine();
    
    return 0;
}
```

### Using TensorRT Backend

```cpp
#include "tengine/c_api.h"

int main()
{
    // Initialize Tengine
    init_tengine();
    
    // Create and configure TensorRT context
    trt_option trt_opt = {0};
    trt_opt.dev_name = "TensorRT";
    trt_opt.dla_index = 0;
    trt_opt.gpu_index = 0;
    trt_opt.precision = TENGINE_DT_FP16;
    
    context_t trt_context = create_context("trt", 1);
    set_context_device(trt_context, "TensorRT", &trt_opt, sizeof(trt_opt));
    
    // Create graph with TensorRT context
    graph_t graph = create_graph(trt_context, "tengine", model_file);
    
    // Set input tensors
    tensor_t input_tensor = get_graph_input_tensor(graph, 0, 0);
    set_tensor_shape(input_tensor, dims, 4);
    set_tensor_buffer(input_tensor, input_data, input_size);
    
    // Run inference
    prerun_graph_multithread(graph, opt);
    run_graph(graph, 1);
    
    // Get output
    tensor_t output_tensor = get_graph_output_tensor(graph, 0, 0);
    float* output_data = (float*)get_tensor_buffer(output_tensor);
    
    // Cleanup
    postrun_graph(graph);
    destroy_graph(graph);
    release_tengine();
    
    return 0;
}
```

Sources:
- [examples/tm_classification_trt.cpp:44-156](examples/tm_classification_trt.cpp:44-156)
- [examples/tm_scrfd_trt_fp16.cpp:401-485](examples/tm_scrfd_trt_fp16.cpp:401-485)

## Summary

Device Backends in Tengine provide a flexible system for executing neural network models on various hardware platforms. The system features:

1. **Unified API**: Consistent interface regardless of the target hardware
2. **Pluggable Architecture**: Easy to add new hardware backends
3. **Mixed Precision Support**: FP32, FP16, INT8, and UINT8 precision across different backends
4. **Performance Optimization**: Hardware-specific optimizations for each backend
5. **Operator Mapping**: Automatic mapping from Tengine operators to backend operations

When developing applications with Tengine, choose the appropriate backend based on the available hardware and performance requirements. For best results, ensure your model uses operators supported by your target backend.

---

# Page: TIM-VX Backend

# TIM-VX Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/libraries/pthread.cmake](cmake/libraries/pthread.cmake)
- [doc/docs_en/source_compile/compile_visual_studio.md](doc/docs_en/source_compile/compile_visual_studio.md)
- [doc/docs_en/user_guides/visual_tool.md](doc/docs_en/user_guides/visual_tool.md)
- [doc/docs_zh/source_compile/compile_timvx.md](doc/docs_zh/source_compile/compile_timvx.md)
- [examples/tm_classification_timvx.c](examples/tm_classification_timvx.c)
- [examples/tm_hrnet.cpp](examples/tm_hrnet.cpp)
- [examples/tm_hrnet_timvx.cpp](examples/tm_hrnet_timvx.cpp)
- [examples/tm_landmark_timvx.cpp](examples/tm_landmark_timvx.cpp)
- [source/device/common/compiler_fp16.h](source/device/common/compiler_fp16.h)
- [source/device/cpu/op/depthtospace/depthtospace_ref.c](source/device/cpu/op/depthtospace/depthtospace_ref.c)
- [source/device/cpu/op/layernorm/layernorm_ref.c](source/device/cpu/op/layernorm/layernorm_ref.c)
- [source/device/tim-vx/CMakeLists.txt](source/device/tim-vx/CMakeLists.txt)
- [source/device/tim-vx/op/timvx_convolution.cc](source/device/tim-vx/op/timvx_convolution.cc)
- [source/device/tim-vx/op/timvx_deconv.cc](source/device/tim-vx/op/timvx_deconv.cc)
- [source/device/tim-vx/op/timvx_eltwise.cc](source/device/tim-vx/op/timvx_eltwise.cc)
- [source/device/tim-vx/op/timvx_gelu.cc](source/device/tim-vx/op/timvx_gelu.cc)
- [source/device/tim-vx/op/timvx_interp.cc](source/device/tim-vx/op/timvx_interp.cc)
- [source/device/tim-vx/op/timvx_layernorm.cc](source/device/tim-vx/op/timvx_layernorm.cc)
- [source/device/tim-vx/op/timvx_pooling.cc](source/device/tim-vx/op/timvx_pooling.cc)
- [source/device/tim-vx/op/timvx_resize.cc](source/device/tim-vx/op/timvx_resize.cc)
- [source/device/tim-vx/op/timvx_scale.cc](source/device/tim-vx/op/timvx_scale.cc)
- [source/device/tim-vx/op/timvx_split.cc](source/device/tim-vx/op/timvx_split.cc)
- [source/device/tim-vx/timvx_define.h.in](source/device/tim-vx/timvx_define.h.in)
- [source/device/tim-vx/timvx_dump.h](source/device/tim-vx/timvx_dump.h)
- [source/device/tim-vx/timvx_executor.cc](source/device/tim-vx/timvx_executor.cc)
- [source/device/tim-vx/timvx_executor.hpp](source/device/tim-vx/timvx_executor.hpp)
- [source/device/tim-vx/timvx_limit.hpp](source/device/tim-vx/timvx_limit.hpp)
- [source/device/vulkan/layer/innerproduct_vulkan.hpp](source/device/vulkan/layer/innerproduct_vulkan.hpp)
- [source/operator/op.h](source/operator/op.h)
- [source/operator/op_name.h](source/operator/op_name.h)
- [source/operator/prototype/layernorm.c](source/operator/prototype/layernorm.c)
- [source/operator/prototype/layernorm_param.h](source/operator/prototype/layernorm_param.h)
- [source/serializer/tmfile/op/tm2_layernorm.c](source/serializer/tmfile/op/tm2_layernorm.c)
- [source/serializer/tmfile/tm2_format.h](source/serializer/tmfile/tm2_format.h)
- [tools/align_tool/align_with_onnx.py](tools/align_tool/align_with_onnx.py)
- [tools/align_tool/mnist.onnx](tools/align_tool/mnist.onnx)
- [tools/align_tool/mnist.tmfile](tools/align_tool/mnist.tmfile)
- [tools/align_tool/readme.md](tools/align_tool/readme.md)
- [tools/align_tool/requirements.txt](tools/align_tool/requirements.txt)
- [tools/convert_tool/ncnn/ncnn2tengine.cpp](tools/convert_tool/ncnn/ncnn2tengine.cpp)

</details>



## Introduction

The TIM-VX backend in Tengine provides hardware acceleration for neural network models on VeriSilicon's Vivante NPU hardware. This backend integrates [TIM-VX](https://github.com/VeriSilicon/TIM-VX) (Tensor Interface Module for OpenVX), which is VeriSilicon's OpenVX extension module for neural network operations.

The TIM-VX backend enables Tengine to efficiently run neural network models on various SoCs that contain Vivante NPUs, providing significant performance and power efficiency advantages compared to CPU-only execution.

Sources: [doc/docs_zh/source_compile/compile_timvx.md:4-11](). [source/device/tim-vx/timvx_executor.hpp:25-161]()

## Supported Hardware Platforms

The TIM-VX backend supports various SoCs from different manufacturers, including:

| Manufacturer | Supported SoCs |
|--------------|----------------|
| Amlogic      | A311D, S905D3, C305X, C308X |
| Rockchip     | RV1109, RV1126 |
| NXP          | i.MX 8M Plus |
| JLQ          | JA308, JA310, JA312 |

Examples of development boards supporting these SoCs include Khadas VIM3 (A311D), Khadas VIM3L (S905D3), and EAIS-750E (A311D).

Sources: [doc/docs_zh/source_compile/compile_timvx.md:7-12](), [doc/docs_zh/source_compile/compile_timvx.md:569-573]()

## Architecture Overview

The TIM-VX backend serves as a bridge between Tengine's internal representation (IR) and VeriSilicon's TIM-VX library. It translates Tengine's graph representation into a format that can be executed on Vivante NPUs.

```mermaid
flowchart TD
    subgraph "Tengine Framework"
        A["Application Code"] --> B["Tengine API"]
        B --> C["Scheduler"]
        C --> D["Device Abstraction"]
        D --> E["TIM-VX Backend"]
    end
    
    subgraph "TIM-VX Library"
        E --> F["VXEngine"]
        F --> G["TIM-VX Context"]
        G --> H["TIM-VX Graph"]
        H --> I["TIM-VX Operations"]
    end
    
    subgraph "Hardware"
        I --> J["Vivante NPU"]
    end
    
    K["IR Graph"] --> E
    L["Quantized Model (.tmfile)"] --> K
```

The TIM-VX backend consists of several key components:

1. **VXEngine**: Central class that manages TIM-VX context, graph, operations, and execution
2. **TIM-VX Tensor Mapping**: Maps between Tengine tensors and TIM-VX tensors
3. **Operator Implementation**: Implementation of neural network operators using TIM-VX operations
4. **Execution Flow Management**: Handles preprocessing, building, execution, and cleanup

Sources: [source/device/tim-vx/timvx_executor.hpp:98-160](), [source/device/tim-vx/timvx_executor.cc:39-45]()

## TIM-VX Backend Components

### VXEngine Class

The `VXEngine` class is the core of the TIM-VX backend. It manages:

1. TIM-VX context and graph objects
2. Mapping between Tengine IR tensors and TIM-VX tensors
3. Building and executing the computational graph
4. Operator implementations

```mermaid
classDiagram
    class VXEngine {
        +context: std::shared_ptr<tim::vx::Context>
        +graph: std::shared_ptr<tim::vx::Graph>
        +ops: std::shared_ptr<tim::vx::Operation>
        +nbg_buffer: std::vector<char>
        -vx_tensor_map: dict_irt2vxt
        -vx_node_map: dict_irt2vxo
        +VXEngine()
        +VXTensorMap(graph, tensor_idx, spec_type)
        +Build(subgraph)
        +VXEnginePreRun(subgraph)
        +VXEngineRun(subgraph)
        +VXEnginePostRun()
        +AddXxxNode(node) methods
    }
```

Sources: [source/device/tim-vx/timvx_executor.hpp:98-161](), [source/device/tim-vx/timvx_executor.cc:39-45](), [source/device/tim-vx/timvx_executor.cc:242-381]()

### Tensor Mapping

The TIM-VX backend maps Tengine IR tensors to TIM-VX tensors through the `VXTensorMap` method. This mapping considers:

- Tensor data type (FP32, FP16, INT8, UINT8, INT32)
- Tensor dimensions
- Tensor quantization parameters
- Tensor attributes (INPUT, OUTPUT, CONSTANT, TRANSIENT)

Sources: [source/device/tim-vx/timvx_executor.cc:46-240]()

### Operator Support

The TIM-VX backend supports a wide range of neural network operators. The supported operators include:

| Category | Operators |
|----------|-----------|
| Convolution | Convolution, Deconvolution, DepthwiseConvolution |
| Pooling | MaxPool, AvgPool |
| Activations | ReLU, ReLU6, Sigmoid, Tanh, PReLU, ELU, HardSwish |
| Normalization | BatchNorm, InstanceNorm, LayerNorm, L2Normalization |
| Element-wise | Add, Subtract, Multiply, Sum |
| Tensor Operations | Concat, Split, Reshape, Resize, Transpose, Slice |
| Others | Softmax, FullyConnected, GELU, Crop, Interp, Pad |

Sources: [source/device/tim-vx/timvx_limit.hpp:31-137](), [source/device/tim-vx/timvx_executor.cc:242-381]()

## Execution Flow

The TIM-VX backend follows a specific execution flow to run neural networks on Vivante NPUs. This flow consists of four main stages:

```mermaid
sequenceDiagram
    participant App as Application
    participant Tengine as Tengine Core
    participant TIM-VX as TIM-VX Backend
    participant NPU as Vivante NPU
    
    App->>Tengine: Load model (.tmfile)
    App->>Tengine: Set options (UINT8 mode)
    App->>Tengine: Create graph
    Tengine->>TIM-VX: Prerun graph
    
    TIM-VX->>TIM-VX: Map Tengine tensors to TIM-VX tensors
    TIM-VX->>TIM-VX: Build computational graph
    
    alt Model Cache Enabled
        TIM-VX->>TIM-VX: Check for cached model
        alt Cache Found
            TIM-VX->>TIM-VX: Load cached model
        else No Cache
            TIM-VX->>TIM-VX: Compile model
            TIM-VX->>TIM-VX: Save compiled model to cache
        end
    else Model Cache Disabled
        TIM-VX->>TIM-VX: Compile model
    end
    
    App->>Tengine: Run inference
    Tengine->>TIM-VX: Execute graph
    
    TIM-VX->>TIM-VX: Copy input data to NPU
    TIM-VX->>NPU: Run execution
    NPU->>TIM-VX: Return results
    TIM-VX->>TIM-VX: Copy output data to CPU
    
    TIM-VX->>Tengine: Return results
    Tengine->>App: Return results
    
    App->>Tengine: Release graph
    Tengine->>TIM-VX: Postrun cleanup
```

### 1. Preprocessing (VXEnginePreRun)

This stage prepares the model for execution:
- Maps Tengine IR tensors to TIM-VX tensors
- Handles input and output tensor setup
- Configures tensor attributes and quantization parameters

Sources: [source/device/tim-vx/timvx_executor.cc:384-609]()

### 2. Building (Build)

The build stage constructs the computational graph:
- Creates TIM-VX operations for each Tengine IR node
- Connects operations through tensors
- Sets operation parameters

Sources: [source/device/tim-vx/timvx_executor.cc:242-381]()

### 3. Execution (VXEngineRun)

The execution stage runs the model on the NPU:
- Copies input data from CPU to NPU
- Executes the compiled graph
- Copies output data from NPU to CPU

Sources: [source/device/tim-vx/timvx_executor.cc:611-694]()

### 4. Post-processing (VXEnginePostRun)

This stage handles cleanup after execution.

Sources: [source/device/tim-vx/timvx_executor.cc:696-700]()

## Model Caching

The TIM-VX backend supports model caching to improve inference performance for subsequent runs. When enabled, the compiled model is saved to a cache file and loaded directly on subsequent runs, skipping the compilation step.

To enable model caching, set the `TENGINE_ENABLE_MODEL_CACHE` CMake option to `ON` during build.

```
cmake -DTENGINE_ENABLE_TIM_VX=ON -DTENGINE_ENABLE_MODEL_CACHE=ON ..
```

Sources: [source/device/tim-vx/CMakeLists.txt:32-35](), [source/device/tim-vx/timvx_executor.cc:388-596]()

## Quantization Requirement

The TIM-VX backend works optimally with quantized models (UINT8). To use the TIM-VX backend, models should be quantized from FP32 to UINT8 using Tengine's quantization tools.

Example code showing UINT8 mode configuration:

```c
struct options opt;
opt.num_thread = num_thread;
opt.cluster = TENGINE_CLUSTER_ALL;
opt.precision = TENGINE_MODE_UINT8;  // Set UINT8 precision mode
opt.affinity = 0;
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:396-406](), [examples/tm_classification_timvx.c]()

## Operator Implementation Example: Convolution

The TIM-VX backend implements each operator by mapping Tengine's operator parameters to TIM-VX operation parameters. For example, the convolution operator is implemented as follows:

1. Extract parameters from Tengine IR node
2. Configure padding type based on padding parameters
3. Create appropriate TIM-VX operation (Conv2d or GroupedConv2d)
4. Set operation parameters (kernel size, stride, dilation, padding)
5. Handle activation fusion if needed
6. Bind input and output tensors

Sources: [source/device/tim-vx/op/timvx_convolution.cc:34-219]()

## Building with TIM-VX Backend

To build Tengine with TIM-VX backend support, follow these steps:

1. Clone TIM-VX repository and checkout the supported version
   ```bash
   git clone https://github.com/VeriSilicon/TIM-VX.git
   cd TIM-VX
   git checkout 68b5acb
   ```

2. Clone Tengine repository
   ```bash
   git clone https://github.com/OAID/Tengine.git tengine-lite
   cd tengine-lite
   ```

3. Copy TIM-VX source to Tengine
   ```bash
   cp -rf ../TIM-VX/include ./source/device/tim-vx/
   cp -rf ../TIM-VX/src ./source/device/tim-vx/
   ```

4. Prepare 3rdparty dependencies (platform specific)

5. Build Tengine with TIM-VX support
   ```bash
   mkdir build && cd build
   cmake -DTENGINE_ENABLE_TIM_VX=ON ..
   make -j$(nproc) && make install
   ```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:26-67](), [doc/docs_zh/source_compile/compile_timvx.md:198-231]()

## TIM-VX Example Usage

Here's an example of running a classification model with the TIM-VX backend:

```c
int main(int argc, char* argv[])
{
    // Set runtime options
    struct options opt;
    opt.num_thread = num_thread;
    opt.cluster = TENGINE_CLUSTER_ALL;
    opt.precision = TENGINE_MODE_UINT8;  // Use UINT8 precision for TIM-VX
    opt.affinity = 0;

    // Initialize tengine
    init_tengine();

    // Create graph and load model
    graph_t graph = create_graph(NULL, "tengine", model_file);
    
    // Set runtime options
    if (set_graph_options(graph, opt) < 0)
    {
        fprintf(stderr, "Set options failed\n");
        return -1;
    }

    // Prerun graph
    if (prerun_graph(graph) < 0)
    {
        fprintf(stderr, "Prerun graph failed\n");
        return -1;
    }

    // Prepare input data...

    // Run graph
    if (run_graph(graph, 1) < 0)
    {
        fprintf(stderr, "Run graph failed\n");
        return -1;
    }

    // Process results...

    // Clean up
    release_graph_tensor(input_tensor);
    release_graph_tensor(output_tensor);
    postrun_graph(graph);
    destroy_graph(graph);
    release_tengine();

    return 0;
}
```

Sources: [examples/tm_classification_timvx.c]()

## Troubleshooting and FAQs

### Common Issues

1. **NPU Driver Version Mismatch**: Ensure that the installed NPU driver version meets the minimum requirements (Linux: 6.4.3.p0.286725, Android: 6.4.3.279124+1).

2. **Library Not Found**: Ensure that the TIM-VX dependency libraries (libCLC.so, libGAL.so, libOpenVX.so, etc.) are properly installed and accessible.

3. **Model Compatibility**: The TIM-VX backend works optimally with UINT8 quantized models. Ensure your model is properly quantized.

4. **Android App Execution**: For Android APK execution, ensure NPU user-mode drivers are properly allowed in `/vendor/etc/public.libraries.txt`.

Sources: [doc/docs_zh/source_compile/compile_timvx.md:436-578]()

## Conclusion

The TIM-VX backend provides an efficient way to execute neural network models on VeriSilicon Vivante NPUs. By integrating with TIM-VX, Tengine enables high-performance inference on a variety of SoCs from manufacturers like Amlogic, Rockchip, NXP, and JLQ. The backend supports a wide range of operators and provides features like model caching to optimize performance.

To get the best performance with the TIM-VX backend, it's recommended to:
1. Use quantized models (UINT8)
2. Enable model caching for repeated inference
3. Ensure compatibility with supported NPU hardware

---

# Page: TensorRT Backend

# TensorRT Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



This page documents the TensorRT backend for the Tengine framework. The TensorRT backend enables Tengine to leverage NVIDIA's TensorRT engine for optimized deep learning inference on NVIDIA GPUs. This backend translates Tengine's internal representation (IR) graph to TensorRT's optimized execution engine, enabling accelerated inference with various precision modes including FP32, FP16, and INT8.

## Architecture Overview

The TensorRT backend in Tengine functions as a bridge between Tengine's graph representation and NVIDIA's TensorRT engine. 

```mermaid
graph TD
    subgraph "Tengine Framework"
        A["Tengine API"] --> B["Graph Management"]
        B --> C["Scheduler"]
        C --> D["Device Abstraction"]
        D --> E["TensorRT Backend"]
    end
    
    subgraph "TensorRT Backend Components"
        E --> F["TensorRTEngine"]
        F --> G["TensorRT Builder"]
        F --> H["TensorRT Network"]
        F --> I["TensorRT Config"]
        G & H & I --> J["TensorRT Engine"]
        J --> K["TensorRT Context"]
        
        F --> L["Operator Converters"]
        L --> L1["Conv"] & L2["Pool"] & L3["FC"] & L4["..."]
    end
    
    subgraph "Hardware"
        K --> M["NVIDIA GPU Execution"]
    end
```

The main components of the TensorRT backend are:

1. **TensorRTEngine**: The core class that manages the conversion from Tengine's IR to TensorRT and handles execution
2. **Operator Converters**: Functions that translate each supported Tengine operator to its TensorRT equivalent
3. **Memory Management**: Handles data transfer between host memory and GPU memory

Sources: [source/device/tensorrt/trt_executor.hpp:45-120](), [source/device/tensorrt/trt_executor.cc:80-91]()

## Execution Flow

The TensorRT backend follows this execution flow:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Tengine as "Tengine Core"
    participant TRTEngine as "TensorRTEngine"
    participant TRT as "TensorRT APIs"
    participant GPU as "NVIDIA GPU"
    
    App->>Tengine: Load model
    App->>Tengine: Set device to "TensorRT"
    App->>Tengine: Set options (GPU index, precision)
    Tengine->>TRTEngine: PreRun(subgraph, options)
    
    TRTEngine->>TRTEngine: Build TensorRT network
    Note over TRTEngine: Convert operators to TensorRT layers
    TRTEngine->>TRT: Create builder, network, config
    TRTEngine->>TRT: Set precision mode
    TRTEngine->>TRT: Build TensorRT engine
    TRTEngine->>GPU: Allocate GPU memory
    
    App->>Tengine: Run inference
    Tengine->>TRTEngine: Run(subgraph)
    TRTEngine->>GPU: Copy input data to GPU
    GPU->>GPU: Execute inference
    GPU->>TRTEngine: Copy output data to host
    TRTEngine->>Tengine: Return results
    
    App->>Tengine: Release resources
    Tengine->>TRTEngine: PoseRun(subgraph)
    TRTEngine->>TRT: Destroy TensorRT objects
    TRTEngine->>GPU: Free GPU memory
```

The execution is divided into three main phases:

1. **PreRun**: Builds the TensorRT engine from the Tengine subgraph
2. **Run**: Executes inference using the built TensorRT engine
3. **PoseRun**: Cleans up resources

Sources: [source/device/tensorrt/trt_executor.cc:523-743](), [source/device/tensorrt/trt_executor.cc:746-800](), [source/device/tensorrt/trt_executor.cc:803-815]()

## Code Structure and Data Flow

The TensorRT backend is implemented with a class-based architecture where `TensorRTEngine` serves as the central component:

```mermaid
classDiagram
    class TensorRTEngine {
        -tensor_real_map: map<uint16_t, ITensor*>
        -tensor_swap_map: map<uint16_t, uint16_t>
        -layer_map: map<uint16_t, ILayer*>
        -io_tensors: vector<void*>
        -precision: DataType
        -option: trt_opt_t
        +PreRun(subgraph*, options*): int
        +Run(subgraph*): int
        +PoseRun(subgraph*): int
        +SetOption(options*): void
        -Build(subgraph*): int
        -AddXxxNode(graph*, node*): bool
    }
    
    class trt_option {
        +dev_name: char*
        +gpu_index: int
        +dla_index: int
        +precision: int
    }
    
    TensorRTEngine --> trt_option
```

During the build process, Tengine IR nodes are converted to TensorRT layers:

```mermaid
graph TD
    A["Tengine IR Graph"] --> B["TensorRTEngine::Build"]
    B --> C["Process Input Tensors"]
    C --> D["Convert IR Nodes to TensorRT Layers"]
    D --> E["Mark Output Tensors"]
    E --> F["TensorRT Network"]
    F --> G["TensorRT Engine"]
    
    subgraph "Node Conversion"
        H["IR Node (e.g., CONV)"] --> I["AddConvolutionNode"]
        I --> J["network->addConvolution"]
        J --> K["TensorRT Convolution Layer"]
    end
```

Sources: [source/device/tensorrt/trt_executor.hpp:64-75](), [source/device/tensorrt/trt_executor.hpp:84-112](), [source/device/tensorrt/trt_executor.cc:117-425]()

## Configuration Options

The TensorRT backend can be configured through the `trt_option` structure:

| Option | Type | Description |
|--------|------|-------------|
| dev_name | char* | Device name (always "TensorRT") |
| gpu_index | int | Index of the GPU to use (for multi-GPU systems) |
| dla_index | int | Index of the NVIDIA Deep Learning Accelerator (DLA) to use |
| precision | int | Computation precision (FP32, FP16, INT8) |

The precision can be set to:
- `TENGINE_DT_FP32`: 32-bit floating point (default)
- `TENGINE_DT_FP16`: 16-bit floating point (requires GPU with FP16 support)
- `TENGINE_DT_INT8`: 8-bit integer (requires quantized model)

Sources: [source/device/tensorrt/trt_define.h:35-41](), [source/device/tensorrt/trt_executor.cc:818-871]()

## Supported Operations

The TensorRT backend supports a wide range of operations, with support varying by TensorRT version:

```mermaid
graph TD
    A["TensorRT Backend Operators"] --> B["Core Operators"]
    A --> C["TensorRT 6+ Operators"]
    A --> D["TensorRT 7+ Operators"]
    
    B --> B1["CONV"] & B2["POOL"] & B3["FC"]
    B --> B4["RELU"] & B5["TANH"] & B6["BATCHNORM"]
    B --> B7["CONCAT"] & B8["ELTWISE"] & B9["FLATTEN"]
    
    C --> C1["CLIP"] & C2["RESIZE"] & C3["SLICE"] & C4["RELU1"]
    
    D --> D1["Advanced operators"]
```

The full list of supported operators can be found in `trt_limit.hpp`. The TensorRT backend implements conversion functions for each supported operator, such as:

- AddConvolutionNode
- AddPoolingNode
- AddFullyConnectedNode
- AddReLUNode
- AddConcatNode
- AddEltwiseLayer
- and many more

Sources: [source/device/tensorrt/trt_limit.hpp:49-174](), [source/device/tensorrt/trt_executor.cc:153-402]()

## Advanced Features

### Precision Modes

The TensorRT backend supports different precision modes:

1. **FP32**: Full precision floating point (default)
2. **FP16**: Half precision floating point (requires GPU with FP16 support)
3. **INT8**: 8-bit integer quantization (requires model with quantization parameters)
4. **TF32**: TensorFloat-32 (on Ampere architecture GPUs)

During `PreRun`, the TensorRT backend checks hardware support and sets the appropriate precision flags:

```mermaid
graph TD
    A["TensorRTEngine::PreRun"] --> B["Check hardware support"]
    B --> C{"Selected precision?"}
    
    C -->|"FP32"| D["Check TF32 support"]
    D -->|"Yes"| E["Enable TF32"]
    D -->|"No"| F["Use FP32"]
    
    C -->|"FP16"| G["Check FP16 support"]
    G -->|"Yes"| H["Enable FP16"]
    G -->|"No"| I["Fallback to FP32"]
    
    C -->|"INT8"| J["Check INT8 support"]
    J -->|"Yes"| K["Check quant params"]
    K -->|"Yes"| L["Enable INT8"]
    K -->|"No"| M["Fallback to FP32"]
    J -->|"No"| N["Fallback to FP32"]
```

Sources: [source/device/tensorrt/trt_executor.cc:576-632]()

### DLA Support

The TensorRT backend also supports NVIDIA's Deep Learning Accelerator (DLA), which is available on certain platforms like Jetson Xavier. DLA can be enabled by setting the `dla_index` option to the appropriate DLA core.

Sources: [source/device/tensorrt/trt_executor.cc:637-642]()

## Example Implementation: Eltwise Operation

Let's look at how the TensorRT backend implements the Eltwise operation as an example of operator conversion:

```mermaid
graph TD
    A["Tengine IR Eltwise Node"] --> B["TensorRTEngine::AddEltwiseLayer"]
    B --> C["Get input tensors"]
    C --> D["Map Tengine operation type to TensorRT"]
    D --> E["Create TensorRT ElementWise layer"]
    E --> F["Set layer name and save in layer_map"]
    F --> G["Set output tensor mapping"]
```

For each operation type (SUM, PROD, SUB, etc.), the Tengine operation type is mapped to the corresponding TensorRT operation type:

| Tengine Type | TensorRT Type |
|--------------|---------------|
| ELT_PROD | ElementWiseOperation::kPROD |
| ELT_SUM | ElementWiseOperation::kSUM |
| ELT_SUB | ElementWiseOperation::kSUB |
| ELT_MAX | ElementWiseOperation::kMAX |
| ELT_DIV | ElementWiseOperation::kDIV |
| ELT_POW | ElementWiseOperation::kPOW |

Sources: [source/device/tensorrt/op/trt_eltwise.cc:34-251]()

## Limitations and Considerations

1. **Operation Support**: Not all Tengine operations are supported in TensorRT. Unsupported operations will cause the backend to fail.

2. **Precision Requirements**: 
   - FP16 requires a GPU with FP16 support (e.g., Volta, Turing, or Ampere architecture)
   - INT8 requires a model with quantization parameters

3. **TensorRT Version Compatibility**: Different versions of TensorRT support different operations. The code includes version checks to handle this.

4. **GPU Memory**: TensorRT requires GPU memory for both the model and the input/output tensors. Insufficient memory will cause failures.

## Internal Debugging

The TensorRT backend includes debugging functionality to dump subgraph information during execution:

```cpp
void dump_sub_graph_trt(struct subgraph* sub_graph)
```

This function prints information about the subgraph, including nodes, input tensors, and output tensors.

Sources: [source/device/tensorrt/trt_dump.cc:1-39](), [source/device/tensorrt/trt_dump.hpp:1-9]()

## System Requirements

- NVIDIA GPU with CUDA support
- TensorRT 5.0 or higher (with higher versions providing more operation support)
- For FP16: GPU with FP16 support (Volta, Turing, or Ampere architecture)
- For INT8: Model with quantization parameters

The TensorRT backend checks for TensorRT version compatibility during compilation and will fail if the version is too old:

```cpp
#if NV_TENSORRT_MAJOR < 5
#error "Tengine: The minimum supported version of TensorRT is 5.\n"
#endif
```

Sources: [source/device/tensorrt/trt_limit.hpp:45-47]()

---

# Page: Other Backends

# Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [benchmark/CMakeLists.txt](benchmark/CMakeLists.txt)
- [examples/tm_classification_acl.c](examples/tm_classification_acl.c)
- [examples/tm_classification_cuda.cpp](examples/tm_classification_cuda.cpp)
- [examples/tm_classification_trt.cpp](examples/tm_classification_trt.cpp)
- [examples/tm_mobilenet_ssd_acl.c](examples/tm_mobilenet_ssd_acl.c)
- [examples/tm_nanodet_m_timvx.cpp](examples/tm_nanodet_m_timvx.cpp)
- [examples/tm_scrfd_trt_fp16.cpp](examples/tm_scrfd_trt_fp16.cpp)
- [source/device/vulkan/CMakeLists.txt](source/device/vulkan/CMakeLists.txt)

</details>



This page documents the additional hardware acceleration backends supported by Tengine beyond the primary TIM-VX and TensorRT backends. These backends enable Tengine to leverage different hardware acceleration platforms for optimal performance across various devices and use cases.

For detailed information about TIM-VX backend, see [TIM-VX Backend](#2.1.1).
For detailed information about TensorRT backend, see [TensorRT Backend](#2.1.2).

## Backend Architecture Overview

Tengine's device abstraction layer enables inference execution across multiple hardware platforms through a unified API. The following diagram illustrates how the various backends fit into the Tengine architecture:

```mermaid
flowchart TD
    A["Application"] --> B["Tengine API"]
    B --> C["Scheduler"]
    C --> D["Graph Management"]
    C --> E["Device Interface"]
    
    E --> F1["ACL Backend"]
    E --> F2["CUDA Backend"]
    E --> F3["Vulkan Backend"]
    E --> F4["OpenCL Backend"]
    E --> F5["OpenDLA Backend"]
    E --> F6["NNIE Backend"]
    E --> F7["LibTorch Backend"]
    
    G["Model File (.tmfile)"] --> H["Serializer"]
    H --> D
```

Sources: [CMakeLists.txt:75-83]()

## Supported Backends

The following table provides an overview of the additional backend options available in Tengine:

| Backend | Hardware Target | Provider | Build Option | Application |
|---------|-----------------|----------|--------------|-------------|
| ACL | ARM CPUs and Mali GPUs | ARM | TENGINE_ENABLE_ACL | Mobile/embedded ARM devices |
| CUDA | NVIDIA GPUs | NVIDIA | TENGINE_ENABLE_CUDA | Workstations/servers with NVIDIA GPUs |
| Vulkan | Cross-platform GPUs | Khronos Group | TENGINE_ENABLE_VULKAN | Devices with Vulkan-capable GPUs |
| OpenCL | Cross-platform accelerators | Khronos Group | TENGINE_ENABLE_OPENCL | Various GPU platforms |
| OpenDLA | OpenDLA hardware | NVIDIA | TENGINE_ENABLE_OPENDLA | Devices with OpenDLA IP |
| NNIE | HiSilicon SoCs | HiSilicon | TENGINE_ENABLE_NNIE | HiSilicon surveillance hardware |
| LibTorch | Various (CPU, CUDA) | PyTorch | TENGINE_ENABLE_TORCH | Research, PyTorch integration |

Sources: [CMakeLists.txt:75-83]()

## ARM Compute Library (ACL) Backend

The ARM Compute Library is an open-source library optimized for ARM CPUs and GPUs (Mali) that provides highly optimized implementations of common computer vision and machine learning algorithms.

### Enabling ACL Backend

To enable the ACL backend, set the following CMake option during build configuration:

```
cmake -DTENGINE_ENABLE_ACL=ON ..
```

Sources: [CMakeLists.txt:75]()

### Using ACL Backend

The following code demonstrates how to use the ACL backend:

```c
/* Initialize Tengine */
init_tengine();

/* Create ARM ACL backend */
context_t acl_context = create_context("acl", 1);
int rtt = add_context_device(acl_context, "ACL");
if (0 > rtt) {
    fprintf(stderr, "add_context_device ACL DEVICE failed.\n");
    return -1;
}

/* Create graph using ACL backend */
graph_t graph = create_graph(acl_context, "tengine", model_file);
```

Sources: [examples/tm_classification_acl.c:62-72](), [examples/tm_mobilenet_ssd_acl.c:171-181]()

## NVIDIA CUDA Backend

CUDA is NVIDIA's parallel computing platform and API for general-purpose processing on NVIDIA GPUs.

### Enabling CUDA Backend

To enable the CUDA backend, use the following CMake option:

```
cmake -DTENGINE_ENABLE_CUDA=ON ..
```

Sources: [CMakeLists.txt:76]()

### Using CUDA Backend

The following code shows how to use the CUDA backend:

```cpp
/* Initialize Tengine */
init_tengine();

/* Create NVIDIA CUDA backend */
context_t cuda_context = create_context("cuda", 1);
int rtt = add_context_device(cuda_context, "CUDA");
if (0 > rtt) {
    fprintf(stderr, "add_context_device NV CUDA DEVICE failed.\n");
    return -1;
}

/* Create graph using CUDA backend */
graph_t graph = create_graph(cuda_context, "tengine", model_file);
```

Sources: [examples/tm_classification_cuda.cpp:62-72]()

## Vulkan Backend

Vulkan is a cross-platform, low-overhead graphics and compute API developed by the Khronos Group. Tengine leverages Vulkan's compute capabilities for neural network acceleration on a wide range of GPU hardware.

### Enabling Vulkan Backend

To enable the Vulkan backend, use the following CMake option:

```
cmake -DTENGINE_ENABLE_VULKAN=ON ..
```

Sources: [CMakeLists.txt:83]()

### Vulkan Implementation Details

The Vulkan backend in Tengine implements various neural network operations as compute shaders, including:

- Convolution and Depthwise Convolution
- Pooling
- Inner Product (fully connected)
- Basic math operations (Eltwise)
- Activations (ReLU)
- Softmax
- Shape operations (Flatten, Reshape, Permute)
- Concat

```mermaid
flowchart TD
    A["Vulkan Backend"] --> B["Shader Compilation"]
    B --> C["Layer Registry"]
    C --> D["Vulkan Pipeline Creation"]
    
    E["Operation Definition"] --> F1["Convolution"]
    E --> F2["Pooling"]
    E --> F3["ReLU"]
    E --> F4["Softmax"]
    E --> F5["...Other Ops"]
    
    F1 & F2 & F3 & F4 & F5 --> G["Shader Templates"]
    G --> B
```

Sources: [source/device/vulkan/CMakeLists.txt:86-102]()

## Other Hardware Backends

### OpenCL

OpenCL (Open Computing Language) is an open standard for cross-platform, parallel programming of diverse processors found in personal computers, servers, mobile devices, and embedded platforms.

To enable OpenCL support:

```
cmake -DTENGINE_ENABLE_OPENCL=ON ..
```

Sources: [CMakeLists.txt:77]()

### OpenDLA

OpenDLA (Deep Learning Accelerator) is an open-source project providing hardware and software to accelerate deep learning inference. It's particularly relevant for embedded and edge computing applications.

To enable OpenDLA support:

```
cmake -DTENGINE_ENABLE_OPENDLA=ON ..
```

Sources: [CMakeLists.txt:78]()

### HiSilicon NNIE

NNIE (Neural Network Inference Engine) is HiSilicon's dedicated neural processor used in various surveillance and edge AI solutions.

To enable NNIE support:

```
cmake -DTENGINE_ENABLE_NNIE=ON ..
```

Sources: [CMakeLists.txt:82]()

### LibTorch

LibTorch is the C++ frontend of PyTorch. This backend allows integration with the PyTorch ecosystem.

To enable LibTorch support:

```
cmake -DTENGINE_ENABLE_TORCH=ON ..
```

Sources: [CMakeLists.txt:81]()

## Backend Usage Workflow

The following sequence diagram illustrates the typical workflow for using any of the hardware backends in Tengine:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as Tengine API
    participant Backend as Hardware Backend
    
    App->>API: init_tengine()
    App->>API: create_context(backend_name, 1)
    App->>API: add_context_device(context, device_name)
    App->>API: create_graph(context, "tengine", model_file)
    App->>API: get_graph_input_tensor(graph, 0, 0)
    App->>API: set_tensor_shape(input_tensor, dims, 4)
    App->>API: set_tensor_buffer(input_tensor, input_data, size)
    App->>API: prerun_graph_multithread(graph, options)
    
    loop Inference
        App->>API: run_graph(graph, 1)
        API->>Backend: Execute computation
        Backend->>API: Return results
    end
    
    App->>API: get_graph_output_tensor(graph, 0, 0)
    App->>API: postrun_graph(graph)
    App->>API: destroy_graph(graph)
    App->>API: release_tengine()
```

Sources: [examples/tm_classification_acl.c:104-153](), [examples/tm_classification_trt.cpp:104-153]()

## Example: TensorRT Backend with FP16 Precision

The TensorRT backend can be configured with specific options, as demonstrated in this example for FP16 precision:

```cpp
/* create NVIDIA TensorRT backend */
trt_option trt_opt = {0};
trt_opt.dev_name = "TensorRT";
trt_opt.dla_index = 0;
trt_opt.gpu_index = 0;
trt_opt.precision = TENGINE_DT_FP16;
context_t trt_context = create_context("trt", 1);
int rtt = set_context_device(trt_context, "TensorRT", &trt_opt, sizeof(trt_opt));
```

Sources: [examples/tm_scrfd_trt_fp16.cpp:419-430]()

## Example: TIM-VX Backend

The TIM-VX backend is specifically designed for VeriSilicon NPUs and can be used as follows:

```cpp
/* create VeriSilicon TIM-VX backend */
context_t timvx_context = create_context("timvx", 1);
int rtt = set_context_device(timvx_context, "TIMVX", nullptr, 0);
if (0 > rtt) {
    fprintf(stderr, "add_context_device VSI DEVICE failed.\n");
    return -1;
}

/* create graph using TIM-VX backend */
graph_t graph = create_graph(timvx_context, "tengine", model_file);
```

Sources: [examples/tm_nanodet_m_timvx.cpp:487-496]()

## Summary

Tengine provides extensive hardware acceleration support through various backends, enabling efficient inference across a wide range of devices and platforms. By abstracting the hardware-specific details behind a unified API, Tengine allows applications to target different acceleration hardware with minimal code changes.

Each backend is designed to leverage the specific strengths of its target hardware, allowing applications to achieve optimal performance for their deployment scenarios. The modular design enables easy addition of new backends as hardware capabilities evolve.

---

# Page: Model Conversion

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/defines.h.in](source/defines.h.in)
- [source/device/cpu/op/eltwise/eltwise_ref.c](source/device/cpu/op/eltwise/eltwise_ref.c)
- [source/device/cpu/op/hardsigmoid/hardsigmoid_ref.c](source/device/cpu/op/hardsigmoid/hardsigmoid_ref.c)
- [source/graph/graph.c](source/graph/graph.c)
- [source/graph/node.c](source/graph/node.c)
- [source/graph/node.h](source/graph/node.h)
- [source/graph/subgraph.h](source/graph/subgraph.h)
- [source/graph/tensor.c](source/graph/tensor.c)
- [source/graph/tensor.h](source/graph/tensor.h)
- [source/module/module.h](source/module/module.h)
- [tools/convert_tool/CMakeLists.txt](tools/convert_tool/CMakeLists.txt)
- [tools/convert_tool/caffe/caffe2tengine.hpp](tools/convert_tool/caffe/caffe2tengine.hpp)
- [tools/convert_tool/convert_tool.cpp](tools/convert_tool/convert_tool.cpp)
- [tools/convert_tool/darknet/darknet2tengine.cpp](tools/convert_tool/darknet/darknet2tengine.cpp)
- [tools/convert_tool/darknet/darknet2tengine.hpp](tools/convert_tool/darknet/darknet2tengine.hpp)
- [tools/convert_tool/darknet/te_darknet.hpp](tools/convert_tool/darknet/te_darknet.hpp)
- [tools/convert_tool/ncnn/ncnn2tengine.hpp](tools/convert_tool/ncnn/ncnn2tengine.hpp)
- [tools/convert_tool/onnx/onnx2tengine.cpp](tools/convert_tool/onnx/onnx2tengine.cpp)
- [tools/convert_tool/tensorflow/tf2tengine.cpp](tools/convert_tool/tensorflow/tf2tengine.cpp)
- [tools/convert_tool/tensorflow/tf2tengine.hpp](tools/convert_tool/tensorflow/tf2tengine.hpp)
- [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp](tools/convert_tool/utils/graph_optimizer/graph_opt.cpp)
- [tools/convert_tool/utils/graph_optimizer/graph_opt.hpp](tools/convert_tool/utils/graph_optimizer/graph_opt.hpp)
- [tools/save_graph/op_include.h](tools/save_graph/op_include.h)
- [tools/save_graph/tm2_op_save.cpp](tools/save_graph/tm2_op_save.cpp)

</details>



The Model Conversion module in Tengine is responsible for translating models from various deep learning frameworks into Tengine's internal representation for efficient inference. This page documents the architecture, workflow, and usage of the model conversion system.

## Purpose and Scope

The primary purpose of the Model Conversion module is to:

1. Import models from popular deep learning frameworks
2. Transform them into Tengine's internal representation (IR)
3. Apply optimizations to improve performance
4. Save the models as Tengine's native format (.tmfile)

Tengine currently supports conversion from the following frameworks:
- ONNX
- Caffe
- TensorFlow
- TensorFlow Lite
- Darknet
- NCNN
- MXNet

For information about how to quantize models after conversion, see [Quantization](#4).

## Architecture Overview

The Model Conversion system follows a modular architecture with specialized components for each supported framework.

### Model Conversion Workflow

```mermaid
flowchart TD
    A["Source Model\n(ONNX/Caffe/TF/etc.)"] --> B["Convert Tool"]
    B --> C["Format-specific Serializer"]
    C --> D["Load Source Model"]
    D --> E["Create IR Graph"]
    E --> F["Set Graph Inputs"]
    F --> G["Convert Operations & Tensors"]
    G --> H["Set Graph Outputs"]
    H --> I["Optimize Graph"]
    I --> J["Save as Tengine Model (.tmfile)"]
```

Sources: [tools/convert_tool/convert_tool.cpp:60-239](), [tools/convert_tool/onnx/onnx2tengine.cpp:901-950]()

### Serializer Architecture

```mermaid
flowchart TD
    A["Convert Tool"] --> B["Serializer Interface"]
    B --> C1["ONNX\nSerializer"]
    B --> C2["Caffe\nSerializer"]
    B --> C3["TensorFlow\nSerializer"]
    B --> C4["MXNet\nSerializer"]
    B --> C5["Darknet\nSerializer"]
    B --> C6["NCNN\nSerializer"]
    B --> C7["TFLite\nSerializer"]
    
    C1 -.-> D1["op_load_map"]
    C2 -.-> D2["op_load_map"]
    C3 -.-> D3["op_load_map"]
    C4 -.-> D4["op_load_map"]
    C5 -.-> D5["op_load_map"]
    C6 -.-> D6["op_load_map"]
    C7 -.-> D7["op_load_map"]
    
    C1 --> E["IR Graph"]
    C2 --> E
    C3 --> E
    C4 --> E
    C5 --> E
    C6 --> E
    C7 --> E
    
    E --> F["Graph Optimizer"]
    F --> G["Optimized IR Graph"]
    G --> H["Tengine Model (.tmfile)"]
```

Sources: [tools/convert_tool/convert_tool.cpp:174-239](), [tools/convert_tool/onnx/onnx2tengine.hpp:26-67](), [tools/convert_tool/tensorflow/tf2tengine.hpp:224-255]()

## IR Graph Structure

The Intermediate Representation (IR) Graph is the central data structure used during the conversion process.

```mermaid
flowchart TD
    A["IR Graph (ir_graph_t)"] --> B1["Nodes (ir_node_t)"]
    A --> B2["Tensors (ir_tensor_t)"]
    A --> B3["Subgraphs (ir_subgraph_t)"]
    
    B1 --> C1["Operation (op)"]
    B1 --> C2["Input Tensors"]
    B1 --> C3["Output Tensors"]
    
    B2 --> D1["Shape"]
    B2 --> D2["Data Type"]
    B2 --> D3["Data"]
    B2 --> D4["Producer Node"]
    B2 --> D5["Consumer Nodes"]
    
    B3 --> E1["Node List"]
    B3 --> E2["Input Tensors"]
    B3 --> E3["Output Tensors"]
```

Sources: [source/graph/node.h:43-62](), [source/graph/tensor.h:40-67](), [source/graph/subgraph.h:37-59]()

## Conversion Process

The model conversion process follows these steps:

1. **Loading the source model**: Each serializer implements methods to read and parse model files in their respective formats.
2. **Creating the IR Graph**: A graph structure is created to represent the model.
3. **Setting graph inputs**: Input tensors are defined based on the source model.
4. **Converting operations and tensors**: Operations from the source model are mapped to Tengine operations.
5. **Setting graph outputs**: Output tensors are defined.
6. **Optimizing the graph**: Various optimizations are applied to improve performance.
7. **Saving the model**: The converted model is saved in Tengine's native format.

### Loading the Source Model

Each serializer implements specialized methods to load and parse its specific model format.

| Format     | Load Method Example                                      |
|------------|----------------------------------------------------------|
| ONNX       | `load_model_file(std::string model_file, onnx::ModelProto& model)` |
| Caffe      | `load_text_file(std::string model_file, te_caffe::NetParameter& caffe_net)` |
| TensorFlow | `load_binary_file(std::string model_file)` |
| Darknet    | `load_weight_file(ir_graph_t* graph, const char* weight_file, list* sections)` |

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:124-168](), [tools/convert_tool/tensorflow/tf2tengine.cpp:167-194]()

### Creating the IR Graph

An IR graph is created to represent the model structure:

```cpp
ir_graph_t* ir_graph = create_ir_graph((struct context*)context);
```

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:932-937]()

### Converting Operations and Tensors

Operations from the source model are mapped to Tengine operations using operation mapping tables. Each serializer maintains an `op_load_map` that maps source operations to Tengine operations.

For example, in the ONNX serializer:

```cpp
op_load_map["Conv"] = std::make_pair(OP_CONV, load_conv);
op_load_map["Relu"] = std::make_pair(OP_RELU, load_relu);
// More mappings...
```

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:622-704]()

### Graph Optimization

After conversion, the graph is optimized to improve performance. Optimizations include:

1. Fusing operations (e.g., Conv + ReLU)
2. Eliminating redundant operations
3. Transforming operations for better performance

```mermaid
flowchart TD
    A["IR Graph"] --> B["Graph Optimizer"]
    B --> C1["Fuse Conv + ReLU"]
    B --> C2["Fuse BN + Scale"]
    B --> C3["Replace Operations"]
    B --> C4["Delete Redundant Nodes"]
    
    C1 & C2 & C3 & C4 --> D["Optimized IR Graph"]
```

Sources: [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp:624-675](), [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp:716-732]()

## Serializers

Each serializer follows a similar pattern with specialized methods for its format:

### Common Serializer Interface

All serializers implement:
1. A conversion method (e.g., `onnx2tengine`, `caffe2tengine`)
2. A model loading method
3. Methods to set up graph inputs and outputs
4. Methods to convert operations and tensors

### Format-Specific Serializers

1. **ONNX Serializer**: Converts ONNX models (.onnx)
   - `onnx2tengine(std::string model_file)`
   - Uses Google Protocol Buffers to parse the ONNX model

2. **Caffe Serializer**: Converts Caffe models (.prototxt + .caffemodel)
   - `caffe2tengine(std::string model_file, std::string proto_file)`
   - Supports both binary and text prototxt formats

3. **TensorFlow Serializer**: Converts TensorFlow models (.pb)
   - `tensorflow2tengine(std::string model_file)`
   - Handles TensorFlow's complex operation patterns

4. **Darknet Serializer**: Converts Darknet models (.cfg + .weights)
   - `darknet2tengine(std::string model_file, std::string proto_file)`
   - Specialized for YOLO and other Darknet architectures

5. **NCNN Serializer**: Converts NCNN models (.param + .bin)
   - `ncnn2tengine(std::string params_file, std::string bin_file)`

6. **TFLite Serializer**: Converts TensorFlow Lite models (.tflite)
   - `tflite2tengine(std::string model_file)`

7. **MXNet Serializer**: Converts MXNet models (.params + .json)
   - `mxnet2tengine(std::string model_file, std::string proto_file)`

Sources: [tools/convert_tool/convert_tool.cpp:174-211](), [tools/convert_tool/onnx/onnx2tengine.hpp:26-67](), [tools/convert_tool/caffe/caffe2tengine.hpp:61-85]()

## Command-line Tool

The `convert_tool` utility provides a command-line interface for model conversion.

### Usage

```
./convert_tool -f <format> -m <model_file> [-p <proto_file>] -o <output_file>
```

### Options

| Option | Description                                                       |
|--------|-------------------------------------------------------------------|
| `-f`   | Input format (onnx, caffe, tensorflow, mxnet, darknet, ncnn, tflite) |
| `-p`   | Network structure file (needed for caffe, mxnet, darknet, ncnn)   |
| `-m`   | Network parameter file                                            |
| `-o`   | Output Tengine model file (.tmfile)                               |
| `-h`   | Show help information                                             |

### Examples

```bash
# Convert ONNX model
./convert_tool -f onnx -m mobilenet.onnx -o mobilenet.tmfile

# Convert Caffe model
./convert_tool -f caffe -p mobilenet.prototxt -m mobilenet.caffemodel -o mobilenet.tmfile

# Convert MXNet model
./convert_tool -f mxnet -p mobilenet.params -m mobilenet.json -o mobilenet.tmfile

# Convert Darknet model
./convert_tool -f darknet -p yolov3.cfg -m yolov3.weights -o yolov3.tmfile
```

Sources: [tools/convert_tool/convert_tool.cpp:45-61](), [tools/convert_tool/convert_tool.cpp:73-97]()

## Model Format Support

The following table summarizes the supported model formats and their corresponding files:

| Format     | Structure File      | Parameter File        | Input Flag |
|------------|---------------------|------------------------|------------|
| ONNX       | -                   | .onnx                  | `-m`       |
| Caffe      | .prototxt           | .caffemodel            | `-p -m`    |
| TensorFlow | -                   | .pb                    | `-m`       |
| TFLite     | -                   | .tflite                | `-m`       |
| MXNet      | .json               | .params                | `-p -m`    |
| Darknet    | .cfg                | .weights               | `-p -m`    |
| NCNN       | .param              | .bin                   | `-p -m`    |

Sources: [tools/convert_tool/convert_tool.cpp:104-129]()

## Internal Model Representation

During conversion, models are translated into Tengine's internal representation with the following components:

| Component  | Description                                            | C Structure      |
|------------|--------------------------------------------------------|------------------|
| Graph      | The entire model structure                             | `ir_graph_t`     |
| Node       | Operation node (e.g., Conv, Relu)                      | `ir_node_t`      |
| Tensor     | Data flowing between nodes                             | `ir_tensor_t`    |
| Operator   | Operation implementation                               | `op` in `ir_node_t` |
| Subgraph   | Sub-network that can be executed independently         | `ir_subgraph_t`  |

Sources: [source/graph/node.h:43-62](), [source/graph/tensor.h:40-67](), [source/graph/subgraph.h:37-59]()

## Graph Optimization

After conversion, the graph undergoes optimization to improve performance. The main optimizations include:

1. **Operation Fusion**: Combining operations (e.g., Conv + ReLU → Conv with ReLU activation)
   ```cpp
   // Example: Fusing Conv + ReLU
   struct conv_param* conv_param = (struct conv_param*)conv_node->op.param_mem;
   if (relu_node->op.type == OP_RELU)
       conv_param->activation = 0;
   if (relu_node->op.type == OP_RELU6)
       conv_param->activation = 6;
   ```

2. **BatchNorm Fusion**: Folding BatchNorm operations into Conv or FC layers
   ```cpp
   // Fusing BatchNorm into Conv weights and biases
   weight_bn(graph, conv_node, mean, var, gamma, beta, eps, rescale_factor, bias_tensor);
   ```

3. **Operation Transformation**: Replacing operations with more efficient equivalents
   ```cpp
   // Example: Converting Reduce to AvgPool
   if (change_node_op(node, OP_POOL) < 0)
   {
       return -1;
   }
   struct pool_param* pool_param = (struct pool_param*)node->op.param_mem;
   pool_param->global = 1;
   pool_param->pool_method = POOL_AVG;
   ```

Sources: [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp:624-675](), [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp:716-732](), [tools/convert_tool/onnx/onnx2tengine.cpp:843-882]()

## Design Considerations

The model conversion system is designed with the following considerations:

1. **Modularity**: Each format has its dedicated serializer, making it easy to add support for new formats.

2. **Extensibility**: The operation mapping system allows for easy addition of new operations.

3. **Optimization**: Built-in graph optimization improves model performance without manual intervention.

4. **Portability**: Converted models can be deployed across all platforms supported by Tengine.

Sources: [tools/convert_tool/CMakeLists.txt:19-127](), [tools/convert_tool/convert_tool.cpp:104-129]()

---

# Page: ONNX Conversion

# ONNX Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/defines.h.in](source/defines.h.in)
- [source/device/cpu/op/eltwise/eltwise_ref.c](source/device/cpu/op/eltwise/eltwise_ref.c)
- [source/device/cpu/op/hardsigmoid/hardsigmoid_ref.c](source/device/cpu/op/hardsigmoid/hardsigmoid_ref.c)
- [tools/convert_tool/darknet/darknet2tengine.cpp](tools/convert_tool/darknet/darknet2tengine.cpp)
- [tools/convert_tool/darknet/darknet2tengine.hpp](tools/convert_tool/darknet/darknet2tengine.hpp)
- [tools/convert_tool/darknet/te_darknet.hpp](tools/convert_tool/darknet/te_darknet.hpp)
- [tools/convert_tool/onnx/onnx2tengine.cpp](tools/convert_tool/onnx/onnx2tengine.cpp)
- [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp](tools/convert_tool/utils/graph_optimizer/graph_opt.cpp)
- [tools/convert_tool/utils/graph_optimizer/graph_opt.hpp](tools/convert_tool/utils/graph_optimizer/graph_opt.hpp)
- [tools/save_graph/op_include.h](tools/save_graph/op_include.h)
- [tools/save_graph/tm2_op_save.cpp](tools/save_graph/tm2_op_save.cpp)

</details>



This page documents the ONNX conversion process in Tengine, providing information about how ONNX models are converted to Tengine's internal representation. Tengine supports importing ONNX models for inference and deployment on various hardware platforms.

## Purpose and Overview

The ONNX conversion module in Tengine enables users to convert Open Neural Network Exchange (ONNX) format models to Tengine's internal representation. This allows you to leverage models trained in frameworks like PyTorch, TensorFlow (via ONNX export), and other ML frameworks that support ONNX export.

The conversion process transforms an ONNX model into Tengine's IR (Intermediate Representation) graph, which can then be optimized, serialized to a `.tmfile`, or quantized for better performance on edge devices.

## ONNX Conversion Architecture

### Overview of the ONNX to Tengine Conversion Process

```mermaid
flowchart LR
    A["ONNX Model (.onnx)"] --> B["onnx_serializer::onnx2tengine"]
    B --> C["Tengine IR Graph"]
    C --> D["Graph Optimizer"]
    D --> E["Optimized IR Graph"]
    E --> F1["FP32 .tmfile"]
    E --> G["Quantization Tool"]
    G --> F2["INT8 .tmfile"]
    G --> F3["UINT8 .tmfile"]
```

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:927-950]()

The ONNX conversion in Tengine is handled by the `onnx_serializer` class, which implements methods for parsing ONNX model files and converting them to Tengine's IR graph structure. The serializer loads the ONNX model using Google Protobuf and then translates it into Tengine's internal representation.

Key components in the conversion process include:
- ONNX model parsing using the Protobuf library
- Conversion of ONNX operators to Tengine operators
- Handling of weights and tensor data
- Graph structure creation and node connection
- Post-conversion optimizations

## Conversion Process Flow

### Detailed Steps in ONNX to Tengine Conversion

```mermaid
flowchart TD
    A["ONNX Model (.onnx)"] --> B["load_model_file
    Parse ONNX Protobuf"]
    B --> C["load_initializer_tensor
    Convert weights & biases"]
    C --> D["load_constant_tensor
    Handle constant nodes"]
    D --> E["set_graph_input
    Create input nodes"]
    E --> F["load_graph_node
    Convert ONNX operators"]
    F --> G["set_graph_output
    Configure output nodes"]
    G --> H["optimize_graph
    Apply optimizations"]
    H --> I["Tengine IR Graph"]
```

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:901-925]()

The conversion follows these sequential steps:

1. **Loading the ONNX Model** (`load_model_file`): 
   - Parses the ONNX model file using Google Protobuf
   - Extracts the graph structure, operators, and metadata
   - Gets the ONNX opset version for compatibility
   
   Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:124-169]()

2. **Converting Initializers** (`load_initializer_tensor`): 
   - Processes ONNX initializers (weights, biases)
   - Creates Tengine tensors with `TENSOR_TYPE_CONST` type
   - Copies tensor data with appropriate data type conversion
   
   Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:442-578]()

3. **Handling Constant Nodes** (`load_constant_tensor`): 
   - Processes constant nodes in the ONNX graph
   - Creates Tengine tensors for constants
   - Sets up tensor shapes and copies data
   
   Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:296-440]()

4. **Setting up Input Nodes** (`set_graph_input`): 
   - Creates input nodes in the Tengine graph
   - Sets up input tensor shapes
   - Marks tensors as `TENSOR_TYPE_INPUT`
   
   Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:580-619]()

5. **Converting Graph Nodes** (`load_graph_node`): 
   - Processes each ONNX node and creates corresponding Tengine nodes
   - Maps ONNX operators to Tengine operators
   - Sets up connections between nodes using tensors
   
   Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:621-704]()

6. **Setting up Output Nodes** (`set_graph_output`): 
   - Identifies output nodes based on ONNX model outputs
   - Configures output tensors and their shapes
   
   Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:706-745]()

7. **Graph Optimization** (`optimize_graph`): 
   - Applies various optimizations to the converted graph
   - Performs shape inference
   - Handles special operator patterns
   
   Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:884-899]()

## Supported ONNX Operations

### ONNX to Tengine Operator Mapping

```mermaid
flowchart LR
    subgraph "ONNX Operators"
        O1["Conv"] 
        O2["Relu"]
        O3["BatchNormalization"]
        O4["MaxPool"]
        O5["GlobalAveragePool"]
        O6["Add/Sub/Mul/Div"]
    end
    
    subgraph "Tengine Operators"
        T1["OP_CONV"]
        T2["OP_RELU"]
        T3["OP_BATCHNORM"]
        T4["OP_POOL (pool_method=0)"]
        T5["OP_POOL (global=1)"]
        T6["OP_ELTWISE"]
    end
    
    O1 --> T1
    O2 --> T2
    O3 --> T3
    O4 --> T4
    O5 --> T5
    O6 --> T6
```

The ONNX conversion module supports a wide range of ONNX operators. The conversion process maps ONNX operators to their Tengine equivalents. 

Some of the key supported operators include:

| ONNX Operator | Tengine Operator | Notes |
|---------------|------------------|-------|
| Conv | OP_CONV | Convolution operation |
| Relu | OP_RELU | ReLU activation |
| BatchNormalization | OP_BATCHNORM | Batch normalization |
| MaxPool | OP_POOL | With pool_method=0 |
| AveragePool | OP_POOL | With pool_method=1 |
| GlobalAveragePool | OP_POOL | With global=1 |
| Add/Sub/Mul/Div | OP_ELTWISE | Element-wise operations |
| Reshape | OP_RESHAPE | Reshaping tensor dimensions |
| Softmax | OP_SOFTMAX | Softmax activation |
| Transpose | OP_TRANSPOSE | Permuting tensor dimensions |
| Concat | OP_CONCAT | Tensor concatenation |
| Gemm | OP_GEMM | General matrix multiplication |
| Flatten | OP_FLATTEN | Flattening tensor dimensions |

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp](), [source/device/cpu/op/eltwise/eltwise_ref.c]()

## Supported Data Types

The ONNX conversion module supports converting tensors with various data types:

| ONNX Data Type | Tengine Data Type | Numeric Code |
|----------------|-------------------|--------------|
| FLOAT (1) | TENGINE_DT_FP32 | Floating point (32-bit) |
| UINT8 (2) | TENGINE_DT_UINT8 | Unsigned integer (8-bit) |
| INT8 (3) | TENGINE_DT_INT8 | Signed integer (8-bit) |
| INT16 (5) | TENGINE_DT_INT16 | Signed integer (16-bit) |
| INT32 (6) | TENGINE_DT_INT32 | Signed integer (32-bit) |
| INT64 (7) | TENGINE_DT_INT32 | Mapped to 32-bit integer |
| FLOAT16 (10) | TENGINE_DT_FP16 | Half precision floating point (16-bit) |

The data type conversion is handled in the `get_onnx_tensor_data_type` function.

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:73-104]()

## Optimization Techniques

After the initial conversion, the Tengine ONNX converter applies several optimizations to improve the performance of the converted model:

1. **Shape Inference** (`infer_ir_graph_shape`): 
   - Propagates tensor shapes throughout the graph
   - Ensures all tensors have proper dimensions for execution

2. **Special Pattern Handling**:
   - **Old-style Softmax Handling** (`deal_old_softmax`):
     - Handles different versions of Softmax operators
     - Adds reshape operations for compatibility with older ONNX opsets
   
   - **Reduction to AvgPool Conversion** (`reduce2avgpool`):
     - Converts certain reduction operations to average pooling for better performance
     - Optimized for specific reduction patterns

3. **Graph Structure Optimizations**:
   - Optimizes memory usage by properly managing tensor connections
   - Removes unnecessary intermediate tensors and operations

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:747-899](), [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp]()

## API Usage

The ONNX conversion can be done programmatically using the `onnx_serializer::onnx2tengine` function:

```cpp
// Convert ONNX model to Tengine graph
graph_t graph = onnx_serializer().onnx2tengine(onnx_model_path);

// Use the converted graph
if (graph != NULL) {
    // Perform inference or further processing
    // ...
    
    // When done, destroy the graph
    destroy_graph(graph);
}
```

This function takes the path to an ONNX model file and returns a Tengine graph that can be used for inference or further processing.

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:927-950]()

## Post-Conversion Steps

After converting an ONNX model to Tengine's IR graph, you can:

1. **Optimize the Graph**: 
   - Apply additional optimizations using the graph optimizer
   - Fuse operations for better performance

2. **Serialize to .tmfile**: 
   - Save the model in Tengine's format for later use
   - Use the serialized model for deployment

3. **Quantize the Model**: 
   - Convert the model to INT8/UINT8 format for better performance on edge devices
   - Apply post-training quantization

4. **Run Inference**: 
   - Use the graph directly for inference
   - Deploy on supported hardware backends

The framework architecture is designed to make these steps straightforward, with a unified API for model execution across different hardware backends.

## Troubleshooting

### Common Issues

| Issue | Description | Solution |
|-------|-------------|----------|
| Unsupported Operators | ONNX model contains operators not supported by Tengine | Check error message for specific operator; consider simplifying model or using a supported alternative |
| Version Compatibility | ONNX opset version incompatibility | Check opset version in error message; try converting model to compatible ONNX version |
| Memory Issues | Conversion fails due to memory constraints | Ensure sufficient memory or try splitting model |
| Shape Inference Failure | Graph optimization cannot infer shapes | Check model for dynamic shapes or unsupported operations |

### Debugging Tips

1. Check the error messages for specific information about conversion failures
2. Use `set_log_level()` to enable more verbose logging (see [tools/convert_tool/onnx/onnx2tengine.cpp:886]())
3. Validate your ONNX model with external tools before conversion
4. Try converting to a specific ONNX opset version if you encounter compatibility issues
5. For operator-specific issues, check the supported operators list and implementation details

## Internal Implementation Details

The ONNX conversion is implemented in the `onnx_serializer` class, which provides methods for parsing and converting ONNX models. The main conversion logic resides in the `onnx2tengine` function, which orchestrates the entire process.

The conversion relies on Google Protobuf for parsing ONNX files and uses Tengine's internal API for creating and manipulating graphs, nodes, and tensors.

For each ONNX operator, there is a corresponding loading function that handles the conversion to Tengine's representation. These functions are registered in a map and invoked during the graph node loading process.

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp]()

---

# Page: Model Optimization

# Model Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tm_mobilenet_ssd_uint8_timvx.cpp](examples/tm_mobilenet_ssd_uint8_timvx.cpp)
- [tools/optimize/README.md](tools/optimize/README.md)
- [tools/optimize/yolov3-opt.py](tools/optimize/yolov3-opt.py)
- [tools/optimize/yolov5s-opt.py](tools/optimize/yolov5s-opt.py)

</details>



## Purpose and Scope

This document describes the model optimization techniques and tools available in the Tengine framework for improving neural network inference performance on edge devices. The optimizations discussed here focus on reducing computational complexity, memory usage, and inference latency without significantly impacting model accuracy. 

For information about converting models from other frameworks to Tengine format, see [Model Conversion](#3). For details on quantization techniques to further optimize model performance, see [Quantization](#4).

## Optimization Overview

Model optimization in Tengine aims to streamline neural network models by removing redundant operations, fusing compatible operations, and simplifying the computational graph. These optimizations are particularly important for edge AI deployments where computational resources are limited.

```mermaid
flowchart TD
    A["Original Model (.onnx)"] --> B["Model Optimization"]
    B --> C["Redundant Node Removal"]
    B --> D["Operation Fusion"]
    B --> E["Graph Simplification"]
    C & D & E --> F["Optimized Model"]
    F --> G["Serialization (.tmfile)"]
    F --> H["Quantization"]
    H --> I["Quantized Model (.tmfile)"]
    G & I --> J["Tengine Runtime"]
```

Sources: [tools/optimize/yolov5s-opt.py](), [tools/optimize/yolov3-opt.py]()

## Key Optimization Techniques

Tengine provides several optimization techniques to improve model performance:

### 1. Redundant Node Removal

This technique identifies and removes nodes that are not necessary for inference, such as:
- Data preprocessing nodes (e.g., Focus layers in YOLOv5)
- Postprocessing nodes (e.g., detection layers in object detection models)
- Debug or training-specific operations

```mermaid
flowchart LR
    subgraph "Before Optimization"
        A1["Input"] --> B1["Preprocessing\n(Focus Layer)"]
        B1 --> C1["Core Network"]
        C1 --> D1["Postprocessing\n(Detection Layer)"]
        D1 --> E1["Output"]
    end
    
    subgraph "After Optimization"
        A2["Input"] --> C2["Core Network"]
        C2 --> E2["Output"]
    end
```

Sources: [tools/optimize/yolov5s-opt.py:98-109](), [tools/optimize/yolov3-opt.py:71-93]()

### 2. Operation Fusion

This technique combines multiple consecutive operations that can be executed as a single optimized operation:
- Fusing activation functions with preceding operations
- Combining element-wise operations
- Merging convolution with batch normalization

```mermaid
flowchart LR
    subgraph "Before Fusion"
        A1["Input"] --> B1["Add"]
        B1 --> C1["Clip"]
        C1 --> D1["Div"]
        D1 --> E1["Mul"]
        E1 --> F1["Output"]
    end
    
    subgraph "After Fusion"
        A2["Input"] --> B2["HardSwish"]
        B2 --> C2["Output"]
    end
```

Sources: [tools/optimize/yolov5s-opt.py:112-171]()

### 3. Graph Simplification

This technique simplifies the overall computational graph by:
- Removing unused tensors
- Optimizing memory allocation
- Restructuring the execution pipeline

Sources: [tools/optimize/yolov5s-opt.py:220-262](), [tools/optimize/yolov3-opt.py:134-152]()

## Optimization Tools

Tengine provides specific optimization tools for popular model architectures:

### YOLOv5 Optimization Tool

The YOLOv5 optimizer (`yolov5s-opt.py`) performs the following optimizations:

1. Removes the Focus nodes used in preprocessing
2. Removes YOLO detection nodes used in postprocessing
3. Fuses activation functions (Sigmoid+Mul → HardSwish)
4. Fuses multiple operations (Add+Clip+Div+Mul → HardSwish)
5. Updates input/output tensors

```mermaid
sequenceDiagram
    participant User
    participant Optimizer as "YOLOv5 Optimizer"
    participant ONNX as "ONNX Runtime"
    
    User->>Optimizer: Input YOLOv5 ONNX model
    Optimizer->>ONNX: Load and simplify model
    Optimizer->>Optimizer: Identify nodes to remove
    Optimizer->>Optimizer: Cut Focus and Detection nodes
    Optimizer->>Optimizer: Fuse operations (Sigmoid+Mul→HardSwish)
    Optimizer->>Optimizer: Fuse operations (Add+Clip+Div+Mul→HardSwish)
    Optimizer->>Optimizer: Update I/O tensors
    Optimizer->>User: Return optimized ONNX model
```

Sources: [tools/optimize/yolov5s-opt.py](), [tools/optimize/README.md:1-37]()

### YOLOv3 Optimization Tool

The YOLOv3 optimizer (`yolov3-opt.py`) performs similar optimizations:

1. Simplifies the original model structure
2. Removes redundant output nodes
3. Updates input and output nodes

Sources: [tools/optimize/yolov3-opt.py]()

## Optimization Workflow

The typical optimization workflow in Tengine consists of the following steps:

```mermaid
flowchart TD
    A["Source Model\n(PyTorch/TensorFlow/etc.)"] --> B["Export to ONNX"]
    B --> C["Apply Optimization Tool"]
    C --> D["Optimized ONNX Model"]
    D --> E["Convert to Tengine Format (.tmfile)"]
    E --> F["Optional: Quantization"]
    F --> G["Inference with Tengine Runtime"]
    
    subgraph "Optimization Process Details"
        C1["Load Original Model"] --> C2["Simplify Graph Structure"]
        C2 --> C3["Remove Unnecessary Nodes"]
        C3 --> C4["Perform Operation Fusion"]
        C4 --> C5["Update I/O Tensors"]
        C5 --> C6["Save Optimized Model"]
    end
    
    C --- C1
```

Sources: [tools/optimize/yolov5s-opt.py:199-266](), [tools/optimize/yolov3-opt.py:117-154]()

## Usage Examples

### YOLOv5s Optimization

To optimize a YOLOv5s model, follow these steps:

1. Install the required dependencies:
```bash
pip install onnx onnx-simplifier
```

2. Export the PyTorch model to ONNX format using the official script:
```bash
python models/export.py --weights yolov5s.pt --simplify
```

3. Run the optimization tool:
```bash
python3 yolov5s-opt.py --input yolov5s.onnx --output yolov5s-opt.onnx --in_tensor 167 --out_tensor 397,458,519
```

Parameters explained:
- `--input`: Path to the input ONNX model
- `--output`: Path to save the optimized ONNX model
- `--in_tensor`: Name of the input tensor
- `--out_tensor`: Names of the output tensors (comma-separated)

Sources: [tools/optimize/README.md:40-73](), [tools/optimize/yolov5s-opt.py:48-59]()

### YOLOv3 Optimization

To optimize YOLOv3 models:

```bash
# YOLOv3
python3 yolov3-opt.py --input yolov3.onnx --output yolov3-opt.onnx --cut "Sigmoid_189,Sigmoid_238,Sigmoid_287"

# YOLOv3-SPP
python3 yolov3-opt.py --input yolov3-spp.onnx --output yolov3-spp-opt.onnx --cut "Sigmoid_195,Sigmoid_244,Sigmoid_293"

# YOLOv3-Tiny
python3 yolov3-opt.py --input yolov3-tiny.onnx --output yolov3-tiny-opt.onnx --cut "Sigmoid_62,Sigmoid_111"
```

Parameters explained:
- `--input`: Path to the input ONNX model
- `--output`: Path to save the optimized ONNX model
- `--cut`: Names of the nodes to cut from the model (comma-separated)

Sources: [tools/optimize/yolov3-opt.py:36-38]()

## Integration with Tengine Runtime

After optimization, the model can be converted to the Tengine format (.tmfile) and used for inference. The optimized model is particularly efficient when using hardware acceleration backends like TIM-VX.

```mermaid
flowchart LR
    A["Optimized ONNX Model"] --> B["Convert to .tmfile"]
    B --> C["Load Model in Tengine"]
    C --> D["Create Context\n(CPU/TIM-VX/TensorRT)"]
    D --> E["Set Input Data"]
    E --> F["Run Inference"]
    F --> G["Process Results"]
    
    subgraph "Tengine Runtime"
        C
        D
        E
        F
    end
```

Sources: [examples/tm_mobilenet_ssd_uint8_timvx.cpp:179-290]()

## Performance Benefits

The optimization techniques described above can lead to significant performance improvements:

| Optimization Technique | Potential Benefits |
|------------------------|-------------------|
| Redundant Node Removal | Reduced memory usage, lower initialization time |
| Operation Fusion | Fewer memory accesses, better cache utilization |
| Graph Simplification | Lower computational overhead, improved parallelism |

These optimizations are particularly effective when combined with quantization (see [Quantization](#4)) and when targeting specialized hardware accelerators through Tengine's backend architecture (see [Device Backends](#2.1)).

## Compatibility Considerations

When optimizing models, consider the following:

1. Ensure that the optimization doesn't affect the model's functionality
2. Verify that the optimized model produces correct results
3. Check compatibility with the target hardware backend
4. Preserve any operations required by your specific use case

Sources: [tools/optimize/README.md](), [tools/optimize/yolov5s-opt.py](), [tools/optimize/yolov3-opt.py]()

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tm_nanodet_plus.cpp](examples/tm_nanodet_plus.cpp)
- [tools/quantize/CMakeLists.txt](tools/quantize/CMakeLists.txt)
- [tools/quantize/README.md](tools/quantize/README.md)
- [tools/quantize/algorithm/quant_dfq.cpp](tools/quantize/algorithm/quant_dfq.cpp)
- [tools/quantize/algorithm/quant_eq.cpp](tools/quantize/algorithm/quant_eq.cpp)
- [tools/quantize/quant_save_graph.cpp](tools/quantize/quant_save_graph.cpp)
- [tools/quantize/quant_save_graph.hpp](tools/quantize/quant_save_graph.hpp)
- [tools/quantize/quant_tool.hpp](tools/quantize/quant_tool.hpp)
- [tools/quantize/quant_tool_int8.cpp](tools/quantize/quant_tool_int8.cpp)
- [tools/quantize/quant_tool_uint8.cpp](tools/quantize/quant_tool_uint8.cpp)
- [tools/quantize/quant_tool_uint8_perchannel.cpp](tools/quantize/quant_tool_uint8_perchannel.cpp)
- [tools/quantize/quant_utils.cpp](tools/quantize/quant_utils.cpp)
- [tools/quantize/quant_utils.hpp](tools/quantize/quant_utils.hpp)

</details>



Tengine's quantization module provides post-training quantization (PTQ) tools to convert floating-point (FP32) models into fixed-point integer models (INT8/UINT8) for improved inference performance on resource-constrained devices. This page documents the quantization process, available algorithms, and the tools provided for model quantization in Tengine.

## Quantization Overview

Quantization in Tengine converts floating-point values to integer representations with corresponding scale factors and zero points, significantly reducing model size and accelerating inference while maintaining acceptable accuracy.

```mermaid
flowchart TD
    A["FP32 Model (.tmfile)"] --> B["Quantization Tool"]
    B --> |"Calibration Images"| C["Calibration Process"]
    C --> D["Generate Quantization Parameters<br>(Scale & Zero Points)"]
    D --> E["Quantize Weights & Activations"]
    E --> F["INT8/UINT8 Model (.tmfile)"]
    
    G["Hardware Acceleration"] <-.-> F
    H["Lower Memory Footprint"] <-.-> F
    I["Faster Inference"] <-.-> F
```
Sources: [tools/quantize/quant_tool_int8.cpp](), [tools/quantize/quant_tool_uint8.cpp](), [tools/quantize/quant_save_graph.cpp]()

## Supported Quantization Methods

Tengine supports two primary quantization methods:

| Method | Description | Data Type | Symmetry | Granularity | Implementation |
|--------|-------------|-----------|----------|-------------|----------------|
| Symmetric per-channel | Uses the same scale for positive and negative values with zero-point=0 | INT8 (-127 to 127) | Symmetric | Per-channel for weights | [tools/quantize/quant_tool_int8.cpp]() |
| Asymmetric per-layer | Uses different scales with non-zero zero-point to handle asymmetric distributions | UINT8 (0 to 255) | Asymmetric | Per-layer | [tools/quantize/quant_tool_uint8.cpp]() |
| Asymmetric per-channel | Similar to asymmetric per-layer but applies different scales for each channel | UINT8 (0 to 255) | Asymmetric | Per-channel | [tools/quantize/quant_tool_uint8_perchannel.cpp]() |

Sources: [tools/quantize/README.md:34-69](), [tools/quantize/README.md:150-159]()

## Quantization Algorithms

Tengine supports multiple calibration algorithms to determine optimal quantization parameters:

```mermaid
flowchart TD
    A["Quantization Algorithms"] --> B["MIN-MAX (Default)"]
    A --> C["KL Divergence"]
    A --> D["ACIQ"]
    A --> E["DFQ (Data-Free)"]
    
    B --> F["Find absolute min/max<br>across calibration set"]
    C --> G["Minimize KL divergence<br>between original and<br>quantized distributions"]
    D --> H["Analytical clipping for<br>quantization optimization"]
    E --> I["Quantize without<br>calibration data"]
    
    F --> J["scale = max(abs(min), abs(max)) / 127"]
    G --> K["Threshold determination<br>through distribution analysis"]
    H --> L["Gaussian modeling for<br>clipping threshold"]
    I --> M["Use statistical properties<br>of weights"]
```
Sources: [tools/quantize/quant_tool_int8.cpp:396-435](), [tools/quantize/quant_tool_uint8.cpp:348-455](), [tools/quantize/algorithm/quant_dfq.cpp]()

### MIN-MAX Algorithm

The default and simplest approach that uses the minimum and maximum values observed in the activation tensors during calibration to compute the scale factors:

- For INT8 (symmetric): `scale = max(abs(min_val), abs(max_val)) / 127`
- For UINT8 (asymmetric): `scale = (max_val - min_val) / 255`, `zero_point = -min_val / scale`

Sources: [tools/quantize/quant_tool_int8.cpp:396-435](), [tools/quantize/quant_tool_uint8.cpp:402-455]()

### KL Divergence Algorithm

Minimizes the Kullback-Leibler divergence between the original floating-point distribution and the quantized distribution:

1. Creates histograms of activation values from calibration data
2. Searches for optimal quantization thresholds that minimize information loss
3. Results in better accuracy than MIN-MAX, especially for asymmetric distributions

Sources: [tools/quantize/quant_tool_int8.cpp:223-349](), [tools/quantize/quant_tool_uint8.cpp:218-348](), [tools/quantize/quant_utils.cpp:420-442]()

### ACIQ Algorithm

Analytical Clipping for Quantization (ACIQ) determines optimal clipping thresholds based on a Gaussian assumption of the weight and activation distributions:

```
threshold = compute_aciq_gaussian_clip(absmax, element_number, bitwidth)
scale = threshold / 127.0 (for INT8)
scale = 2 * threshold / 255.0 (for UINT8)
```

Sources: [tools/quantize/quant_tool_int8.cpp:351-395](), [tools/quantize/quant_tool_uint8.cpp:349-397]()

### Data-Free Quantization (DFQ)

Performs quantization without requiring a calibration dataset by analyzing the model's weights and recalibrating them to compensate for quantization error:

- Particularly useful for layers in sequence (convolution, batch normalization, etc.)
- Rescales weights to minimize the error introduced by quantization

Sources: [tools/quantize/algorithm/quant_dfq.cpp]()

## Quantization Process

The quantization workflow consists of the following steps:

```mermaid
sequenceDiagram
    participant User
    participant Tool as "Quantization Tool"
    participant FP32 as "FP32 Model"
    participant Calib as "Calibration Dataset"
    participant Scale as "Calibration Table"
    participant INT8 as "INT8/UINT8 Model"
    
    User->>Tool: Execute with model, dataset, and parameters
    Tool->>FP32: Load model
    Tool->>Calib: Load calibration images
    
    loop For each calibration image
        Tool->>FP32: Run inference
        FP32-->>Tool: Collect activation values
    end
    
    Tool->>Tool: Calculate scales & zero points
    Tool->>Scale: Save calibration table
    
    Tool->>FP32: Load model again
    Tool->>Scale: Load calibration table
    Tool->>Tool: Quantize weights & activations
    Tool->>INT8: Save quantized model
    
    INT8-->>User: Quantized model ready
```
Sources: [tools/quantize/quant_tool_int8.cpp:89-464](), [tools/quantize/quant_save_graph.cpp:82-353](), [tools/quantize/quant_save_graph.cpp:355-675]()

### Step 1: Load FP32 Model and Prepare Calibration Data

The first step loads the floating-point model and prepares the calibration dataset (usually 500-1000 images).

### Step 2: Calibration

During calibration, the tool:
1. Runs inference on each calibration image
2. Collects statistics about activation values
3. Computes quantization parameters (scales and zero points)

### Step 3: Generate Calibration Table

The calibration process generates a scale file (e.g., `table_minmax.scale`, `table_kl.scale`, or `table_aciq.scale`) containing scales and zero points for each tensor.

### Step 4: Quantize Model

Finally, the tool:
1. Loads the original model again
2. Applies the calibration table to quantize weights and activations
3. Saves the quantized model to a new .tmfile

## Implementation Details

### Activation Quantization

For activation tensors (input and variable tensors), the quantization is performed either per-layer or per-channel depending on the chosen method:

```cpp
// INT8 (Symmetric) Quantization
activation_value_int8 = round(activation_value_fp32 / scale)
// Clip to [-127, 127]
activation_value_int8 = max(-127, min(127, activation_value_int8))

// UINT8 (Asymmetric) Quantization
activation_value_uint8 = round(activation_value_fp32 / scale) + zero_point
// Clip to [0, 255]
activation_value_uint8 = max(0, min(255, activation_value_uint8))
```

Sources: [tools/quantize/quant_tool_int8.cpp:216-219](), [tools/quantize/quant_tool_uint8.cpp:211-214]()

### Weight Quantization

Weight tensors are typically quantized per-channel, especially for convolutional layers:

```cpp
// INT8 (Symmetric) Weight Quantization
for (int channel = 0; channel < channel_num; channel++) {
    scale = max(abs(min_val), abs(max_val)) / 127.0
    for (int i = 0; i < weight_per_channel; i++) {
        int8_weight = round(fp32_weight / scale)
        int8_weight = max(-127, min(127, int8_weight))
    }
}

// UINT8 (Asymmetric) Weight Quantization
scale = (max_val - min_val) / 255.0
zero_point = round(-min_val / scale)
for (int i = 0; i < weight_num; i++) {
    uint8_weight = round(fp32_weight / scale) + zero_point
    uint8_weight = max(0, min(255, uint8_weight))
}
```

Sources: [tools/quantize/quant_save_graph.cpp:491-564](), [tools/quantize/quant_save_graph.cpp:224-277]()

### Bias Quantization

Bias tensors are quantized to INT32 to accommodate the increased range needed after multiplying quantized weights and activations:

```cpp
bias_scale = input_scale * weight_scale
bias_int32 = round(bias_fp32 / bias_scale)
```

Sources: [tools/quantize/quant_save_graph.cpp:566-611](), [tools/quantize/quant_save_graph.cpp:277-306]()

### Special Layer Handling

Some layer types receive special handling during quantization:

1. **Softmax** - Always uses `scale = 1/127` (INT8) or `scale = 1/255` (UINT8)
2. **Pass-through layers** - Layers like ReLU, Max Pooling, Flatten, Reshape, etc. inherit the scale of their inputs for inplace optimization
3. **Elementwise operations** - Special handling to ensure consistent quantization across input tensors

Sources: [tools/quantize/quant_save_graph.cpp:136-203](), [tools/quantize/quant_save_graph.cpp:409-476]()

## Quantization Tools Usage

Tengine provides command-line tools for model quantization:

### INT8 Quantization Tool

```
./quant_tool_int8 -m ./mobilenet_fp32.tmfile -i ./dataset -o ./mobilenet_int8.tmfile -g 3,224,224 -w 104.007,116.669,122.679 -s 0.017,0.017,0.017
```

### UINT8 Quantization Tool

```
./quant_tool_uint8 -m ./mobilenet_fp32.tmfile -i ./dataset -o ./mobilenet_uint8.tmfile -g 3,224,224 -w 104.007,116.669,122.679 -s 0.017,0.017,0.017
```

### Command-Line Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| -m | Input model path (FP32 .tmfile) | Required |
| -i | Calibration images folder | Required |
| -o | Output model path (INT8/UINT8 .tmfile) | Required |
| -a | Algorithm (0:MIN-MAX, 1:KL, 2:ACIQ, 3:DFQ) | 0 |
| -g | Input dimensions (Channel,Height,Width) | 3,224,224 |
| -w | Mean values for preprocessing | 104.0,117.0,123.0 |
| -s | Scale values for preprocessing | 1.0,1.0,1.0 |
| -b | BGR to RGB conversion (0:OFF, 1:ON) | 1 |
| -c | Center crop (0:OFF, 1:ON) | 0 |
| -y | Letterbox dimensions (rows,cols) | 0,0 |
| -k | Focus for YOLOv5 (0:OFF, 1:ON) | 0 |
| -t | Number of threads | 1 |
| -f | Custom calibration scale file | Generated if not provided |
| -z | Evaluate quantization accuracy (0:OFF, 1:ON) | 0 |

Sources: [tools/quantize/README.md:46-71](), [tools/quantize/README.md:162-187]()

## Using Quantized Models

After quantization, the INT8/UINT8 models can be used in your application with the appropriate runtime mode. Tengine provides examples for both INT8 and UINT8 inference:

### INT8 Mode

```cpp
context_t context = create_context("ctx", 1);
int ret = set_context_device(context, "INT8", -1, -1);
// Load INT8 model and run inference
```

### UINT8 Mode

```cpp
context_t context = create_context("ctx", 1);
int ret = set_context_device(context, "UINT8", -1, -1);
// Load UINT8 model and run inference
```

Quantized models typically offer 2-4x speedup on supported hardware with a small accuracy trade-off (usually <1% for classification models).

Sources: [tools/quantize/README.md:42-43](), [tools/quantize/README.md:158-159]()

## System Integration

The quantization tools are integrated with the broader Tengine system as follows:

```mermaid
flowchart TB
    A["Model Conversion (Section 3)"] --> B["FP32 Model (.tmfile)"]
    B --> C["Quantization (Section 4)"]
    C --> D["INT8/UINT8 Model (.tmfile)"]
    D --> E["Tengine Runtime (Device Backends)"]
    
    F["CPU Backend"] --> E
    G["TensorRT Backend"] --> E
    H["TIM-VX Backend"] --> E
    I["Other Backends"] --> E
    
    J["Inference Applications"] --> E
```
Sources: [tools/quantize/CMakeLists.txt](), [tools/quantize/quant_tool.hpp]()

## Building Quantization Tools

The quantization tools are built alongside Tengine using the following CMake option:

```bash
cmake -DTENGINE_BUILD_QUANT_TOOL=ON ..
make
```

This builds the following tools:
- `quant_tool_int8`: For symmetric per-channel INT8 quantization
- `quant_tool_uint8`: For asymmetric per-layer UINT8 quantization
- `quant_tool_uint8_perchannel`: For asymmetric per-channel UINT8 quantization

Note that the quantization tools can only be built on x86 systems but the resulting quantized models can run on any supported platform.

Sources: [tools/quantize/CMakeLists.txt:27-69]()

## Common Issues and Tips

1. **Calibration Dataset**: Use a representative dataset of 500-1000 images for calibration.
2. **Accuracy Loss**: If experiencing significant accuracy loss, try:
   - Using the KL divergence algorithm instead of MIN-MAX
   - Increasing the calibration dataset size
   - Fine-tuning the model after quantization
3. **Special Layers**: Some layer types like Softmax have special handling and fixed scales.
4. **Hardware Support**: Not all hardware supports INT8/UINT8 acceleration; check your platform's capabilities.

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/tm_crnn.cpp](examples/tm_crnn.cpp)
- [examples/tm_efficientdet.c](examples/tm_efficientdet.c)
- [examples/tm_yolov3.cpp](examples/tm_yolov3.cpp)
- [examples/tm_yolov3_tiny.cpp](examples/tm_yolov3_tiny.cpp)
- [examples/tm_yolov3_tiny_uint8.cpp](examples/tm_yolov3_tiny_uint8.cpp)
- [examples/tm_yolov3_uint8.cpp](examples/tm_yolov3_uint8.cpp)
- [examples/tm_yolov4.cpp](examples/tm_yolov4.cpp)
- [examples/tm_yolov4_tiny.cpp](examples/tm_yolov4_tiny.cpp)
- [examples/tm_yolov4_tiny_timvx.cpp](examples/tm_yolov4_tiny_timvx.cpp)
- [examples/tm_yolov4_tiny_uint8.cpp](examples/tm_yolov4_tiny_uint8.cpp)
- [examples/tm_yolov4_uint8.cpp](examples/tm_yolov4_uint8.cpp)
- [source/device/tim-vx/op/timvx_mish.cc](source/device/tim-vx/op/timvx_mish.cc)
- [source/device/tim-vx/op/timvx_slice.cc](source/device/tim-vx/op/timvx_slice.cc)

</details>



This page provides an overview of the example applications included in the Tengine framework. These examples demonstrate how to use Tengine's API for various computer vision and deep learning tasks on different hardware backends.

## Purpose and Scope

The Tengine examples serve multiple purposes:
- Demonstrate the correct API usage for building Tengine applications
- Provide ready-to-use implementations for common deep learning tasks
- Show how to leverage different hardware backends (CPU, GPU, NPU)
- Illustrate techniques for optimized inference (FP32, INT8, UINT8 quantization)

For information about model conversion tools, see [Model Conversion](#3). For quantization techniques, see [Quantization](#4).

## Example Categories Overview

The Tengine framework includes examples for various AI tasks, organized into the following categories:

```mermaid
flowchart TD
    A["Tengine Examples"] --> B["Classification"]
    A --> C["Object Detection"]
    A --> D["Face Analysis"]
    A --> E["Pose Estimation"]
    A --> F["OCR/Text Recognition"]
    A --> G["Segmentation"]
    A --> H["Hardware-specific Examples"]
    
    C --> C1["YOLO Family"]
    C --> C2["MobileNet SSD"]
    C --> C3["EfficientDet"]
    C --> C4["NanoDet"]
    
    D --> D1["RetinaFace"]
    D --> D2["UltraFace"]
    D --> D3["Landmark"]
    D --> D4["MobileFaceNet"]
    
    H --> H1["TIM-VX (NPU)"]
    H --> H2["TensorRT (NVIDIA)"]
    H --> H3["ACL (ARM)"]
    H --> H4["Vulkan"]
    H --> H5["OpenCL"]
```

Sources: [examples/CMakeLists.txt:21-101](). [examples/CMakeLists.txt:108-164]()

## Common Example Workflow

All examples follow a similar workflow pattern for inference, with minor variations based on the specific task and model architecture.

```mermaid
sequenceDiagram
    participant App as "Example Application"
    participant API as "Tengine API"
    participant Graph as "Inference Graph"
    participant Backend as "Hardware Backend"
    
    App->>App: Parse command line arguments
    App->>API: init_tengine()
    Note over App,API: Initialize the framework
    
    App->>API: create_graph(model_file)
    Note over App,API: Load model from .tmfile
    
    App->>API: get_graph_input_tensor(graph, 0, 0)
    App->>API: set_tensor_shape(input_tensor, dims, 4)
    App->>API: set_tensor_buffer(input_tensor, input_data, size)
    Note over App,API: Prepare input tensor
    
    App->>App: Preprocess image data
    Note over App: Convert image to the required format
    
    App->>API: prerun_graph_multithread(graph, options)
    Note over API,Graph: Set up execution resources
    
    App->>API: run_graph(graph, 1)
    API->>Graph: Execute model inference
    Graph->>Backend: Dispatch operations
    Backend->>Graph: Return results
    
    App->>API: get_graph_output_tensor(graph, idx, 0)
    Note over App,API: Retrieve output tensor
    
    App->>App: Postprocess results
    Note over App: Task-specific processing (NMS, etc.)
    
    App->>App: Visualize or output results
    
    App->>API: postrun_graph(graph)
    App->>API: destroy_graph(graph)
    App->>API: release_tengine()
    Note over App,API: Clean up resources
```

Sources: [examples/tm_yolov4_tiny.cpp:298-503](), [examples/tm_classification.c:116-270]()

## Key Example Applications

### Classification Examples

Classification examples demonstrate how to identify the main subject in an image using pre-trained networks like ResNet, MobileNet, and others.

| Example File | Description | Precision Variants |
|--------------|-------------|-------------------|
| tm_classification.c | Basic image classification | FP32 |
| tm_classification_int8.c | Quantized classification | INT8 |
| tm_classification_uint8.c | Quantized classification | UINT8 |
| tm_classification_fp16.c | Half-precision classification | FP16 |
| cpp_tm_classification.cpp | C++ API example | FP32 |

Sources: [examples/CMakeLists.txt:52-59](), [examples/CMakeLists.txt:104-105]()

### Object Detection Examples

Object detection examples show how to detect and localize multiple objects in an image with bounding boxes.

#### YOLO Family

The YOLO (You Only Look Once) family models are popular for real-time object detection.

| Example File | Model Variant | Precision | Hardware-specific Versions |
|--------------|---------------|-----------|---------------------------|
| tm_yolov3.cpp | YOLOv3 | FP32 | OpenCL |
| tm_yolov3_tiny.cpp | YOLOv3-Tiny | FP32, INT8, UINT8 | OpenDLA, TIM-VX |
| tm_yolov4.cpp | YOLOv4 | FP32, UINT8 | - |
| tm_yolov4_tiny.cpp | YOLOv4-Tiny | FP32, UINT8 | TIM-VX |
| tm_yolov5.cpp | YOLOv5 | FP32 | TIM-VX |
| tm_yolox.cpp | YOLOX | FP32, INT8 | OpenDLA, TIM-VX |

Below is a common workflow used in YOLO examples:

```mermaid
flowchart TD
    A["Input Image"] --> B["Preprocess\nResize to 416x416\nNormalize"]
    B --> C["Run Inference\nYOLO Network"]
    C --> D["Feature Maps\n(multiple scales)"]
    D --> E["Generate Proposals\nfrom Feature Maps"]
    E --> F["Apply NMS\n(Non-Maximum Suppression)"]
    F --> G["Draw Bounding Boxes\nwith Class Labels"]
    
    subgraph "Generate_Proposals"
        E1["For each grid cell"] --> E2["For each anchor"]
        E2 --> E3["Calculate confidence scores"]
        E3 --> E4["Filter by threshold"]
        E4 --> E5["Decode box coordinates"]
    end
    
    subgraph "NMS"
        F1["Sort boxes by confidence"] --> F2["Keep highest score box"]
        F2 --> F3["Remove overlapping boxes\nwith IoU > threshold"]
        F3 --> F4["Repeat until no boxes left"]
    end
```

Sources: [examples/tm_yolov4_tiny.cpp:137-296](), [examples/tm_yolov3.cpp:136-297]()

#### Other Object Detectors

| Example File | Model | Features |
|--------------|-------|----------|
| tm_efficientdet.c | EfficientDet | Balanced accuracy/speed |
| tm_mobilenet_ssd.c | MobileNet SSD | Lightweight CNN-based detector |
| tm_nanodet_m.cpp | NanoDet | Lightweight anchor-free detector |
| tm_picodet.cpp | PicoDet | Mobile-friendly detector |

Sources: [examples/tm_efficientdet.c:138-246](), [examples/CMakeLists.txt:59-70]()

### Segmentation Examples

Segmentation examples demonstrate pixel-level classification for tasks like semantic segmentation and instance segmentation.

| Example File | Model | Task Type |
|--------------|-------|-----------|
| tm_unet.cpp | UNet | Medical image segmentation |
| tm_segformer.cpp | SegFormer | Semantic segmentation |
| tm_seghuman.cpp | Human segmentation | Portrait segmentation |
| tm_solov2.cpp | SOLOv2 | Instance segmentation |
| tm_yolact.cpp | YOLACT | Instance segmentation |

Sources: [examples/CMakeLists.txt:147-148](), [examples/CMakeLists.txt:155-157]()

### Face Analysis Examples

Examples for face detection, recognition, and facial landmark detection.

| Example File | Description |
|--------------|-------------|
| tm_retinaface.cpp | Face detection with RetinaFace |
| tm_landmark.cpp | Facial landmark detection |
| tm_ultraface.cpp | Lightweight face detection |
| tm_mobilefacenet.cpp | Face recognition with MobileFaceNet |
| tm_scrfd.cpp | Face detection with SCRFD |

Sources: [examples/CMakeLists.txt:64-68](), [examples/CMakeLists.txt:154]()

### Pose Estimation Examples

Examples demonstrating human pose and hand pose estimation.

| Example File | Model | Description |
|--------------|-------|-------------|
| tm_openpose.cpp | OpenPose | Multi-person pose estimation |
| tm_alphapose.cpp | AlphaPose | Top-down pose estimation |
| tm_hrnet.cpp | HRNet | High-resolution network for pose |
| tm_movenet.cpp | MoveNet | Single-person pose tracking |
| tm_handpose.cpp | HandPose | Hand keypoint detection |

Sources: [examples/CMakeLists.txt:130-161]()

### OCR and Text Recognition Examples

Examples for optical character recognition and text detection.

| Example File | Description |
|--------------|-------------|
| tm_crnn.cpp | Convolutional Recurrent Neural Network for text recognition |

Example workflow for CRNN text recognition:

```mermaid
flowchart LR
    A["Input Image"] --> B["Preprocess\nResize to 32x277"]
    B --> C["CRNN Inference"]
    C --> D["Output Tensor\n70x5530 scores"]
    D --> E["Process_CRNN_Result\nDecoding"]
    E --> F["Character Sequence"]
    
    subgraph "CRNN_Architecture"
        C1["Convolutional\nFeature Extraction"] --> C2["Recurrent Network\n(BiLSTM)"]
        C2 --> C3["Transcription\nLayer (CTC)"]
    end
```

Sources: [examples/tm_crnn.cpp:92-136]()

## Hardware Backend Examples

Tengine supports various hardware backends for accelerated inference. Each backend has specific examples demonstrating its usage.

| Backend | Example Files | Hardware Target |
|---------|---------------|-----------------|
| TIM-VX | tm_classification_timvx.c, tm_yolov5s_timvx.cpp | VeriSilicon NPUs |
| TensorRT | tm_classification_trt.cpp, tm_scrfd_trt_fp16.cpp | NVIDIA GPUs |
| ACL | tm_classification_acl.c, tm_mobilenet_ssd_acl.c | ARM Compute Library |
| CUDA | tm_classification_cuda.cpp | NVIDIA GPUs |
| Vulkan | tm_classification_vulkan.c | Cross-platform GPUs |
| OpenDLA | tm_classification_opendla.c | NVIDIA Jetson Xavier |

The backend-specific examples follow the same general workflow but include backend-specific initialization code:

```mermaid
flowchart TD
    A["Initialize Tengine"] --> B["Create Specific Backend Context"]
    B --> C["Set Context Device"]
    C --> D["Create Graph with Backend Context"]
    D --> E["Standard Inference Pipeline"]
    
    subgraph "Backend_Context_Creation"
        B1["TIM-VX: create_context('timvx', 1)"] 
        B2["TensorRT: create_context('tensorrt', 1)"]
        B3["ACL: create_context('acl', 1)"]
        B4["CUDA: create_context('cuda', 1)"]
        B5["Vulkan: create_context('vulkan', 1)"]
    end
```

Sources: [examples/tm_yolov4_tiny_timvx.cpp:376-401](), [examples/CMakeLists.txt:74-101]()

## Quantization Examples

Tengine provides examples with different quantization precision to demonstrate the trade-offs between performance and accuracy.

| Precision | Example | Description |
|-----------|---------|-------------|
| FP32 | tm_classification.c | Full precision floating point |
| FP16 | tm_classification_fp16.c | Half precision floating point (ARM-specific) |
| INT8 | tm_classification_int8.c | 8-bit integer quantization |
| UINT8 | tm_classification_uint8.c | Unsigned 8-bit integer quantization |

The quantized examples include additional steps for data preparation:

```mermaid
flowchart TD
    A["Input Image"] --> B["Preprocess Image"]
    B --> C["Quantize Input Data"]
    C --> D["Run Inference"]
    D --> E["Dequantize Output Data"]
    E --> F["Post-process Results"]
    
    subgraph "Quantization_Process"
        C1["Get Quantization Parameters\n(scale, zero_point)"] --> C2["Apply Quantization Formula:\nuint8 = round(fp32/scale) + zero_point"]
        C2 --> C3["Clip to Range [0,255]"]
    end
    
    subgraph "Dequantization_Process"
        E1["Get Quantization Parameters\nfor Output Tensor"] --> E2["Apply Dequantization Formula:\nfp32 = (uint8 - zero_point) * scale"]
    end
```

Sources: [examples/tm_yolov4_tiny_uint8.cpp:137-175](), [examples/tm_yolov4_tiny_uint8.cpp:450-487]()

## Running Examples

All examples follow a similar command-line interface:

```
./tm_<model_name> -m <model_file> -i <image_file> [-r repeat_count] [-t thread_count]
```

Additional options may exist for specific examples. The examples are built using CMake and can be enabled or disabled based on dependencies.

Sources: [examples/tm_yolov4_tiny.cpp:290-306](), [examples/tm_crnn.cpp:138-142]()

## Example Code Structure

The typical structure of a Tengine example includes the following components:

1. **Header and include files** - Common headers and Tengine API
2. **Utility structures and functions** - Task-specific helper functions
3. **Input data preparation** - Image loading and preprocessing
4. **Tengine initialization and model loading**
5. **Input tensor setup**
6. **Model execution**
7. **Output processing** - Task-specific post-processing
8. **Visualization** - Display or save results
9. **Resource cleanup**

This structure can be seen across all examples, with variations specific to the task and model being demonstrated.

Sources: [examples/tm_yolov4_tiny.cpp:298-504](), [examples/tm_efficientdet.c:297-334]()

---

# Page: Object Detection Examples

# Object Detection Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/tm_crnn.cpp](examples/tm_crnn.cpp)
- [examples/tm_efficientdet.c](examples/tm_efficientdet.c)
- [examples/tm_landmark.cpp](examples/tm_landmark.cpp)
- [examples/tm_landmark_uint8.cpp](examples/tm_landmark_uint8.cpp)
- [examples/tm_mobilenet_ssd.c](examples/tm_mobilenet_ssd.c)
- [examples/tm_mobilenet_ssd_uint8.cpp](examples/tm_mobilenet_ssd_uint8.cpp)
- [examples/tm_retinaface.cpp](examples/tm_retinaface.cpp)
- [examples/tm_ultraface.cpp](examples/tm_ultraface.cpp)
- [examples/tm_unet.cpp](examples/tm_unet.cpp)
- [examples/tm_yolofastest.cpp](examples/tm_yolofastest.cpp)
- [examples/tm_yolov3.cpp](examples/tm_yolov3.cpp)
- [examples/tm_yolov3_tiny.cpp](examples/tm_yolov3_tiny.cpp)
- [examples/tm_yolov3_tiny_uint8.cpp](examples/tm_yolov3_tiny_uint8.cpp)
- [examples/tm_yolov3_uint8.cpp](examples/tm_yolov3_uint8.cpp)
- [examples/tm_yolov4.cpp](examples/tm_yolov4.cpp)
- [examples/tm_yolov4_tiny.cpp](examples/tm_yolov4_tiny.cpp)
- [examples/tm_yolov4_tiny_timvx.cpp](examples/tm_yolov4_tiny_timvx.cpp)
- [examples/tm_yolov4_tiny_uint8.cpp](examples/tm_yolov4_tiny_uint8.cpp)
- [examples/tm_yolov4_uint8.cpp](examples/tm_yolov4_uint8.cpp)
- [examples/tm_yolov5s.cpp](examples/tm_yolov5s.cpp)
- [examples/tm_yolov5s_timvx.cpp](examples/tm_yolov5s_timvx.cpp)
- [source/device/tim-vx/op/timvx_mish.cc](source/device/tim-vx/op/timvx_mish.cc)
- [source/device/tim-vx/op/timvx_slice.cc](source/device/tim-vx/op/timvx_slice.cc)
- [source/optimizer/split.c](source/optimizer/split.c)
- [tests/op/test_timvx_op_convolution_depthwise.cpp](tests/op/test_timvx_op_convolution_depthwise.cpp)
- [tests/op/test_timvx_op_deconv_depthwise.cpp](tests/op/test_timvx_op_deconv_depthwise.cpp)

</details>



This page documents the object detection examples provided with Tengine, showcasing how to use Tengine for various object detection models across different hardware and precision settings. For classification examples, see the documentation on classification.

## Overview of Tengine Object Detection Examples

Tengine provides a comprehensive set of object detection examples implementing popular detection models with support for different precisions (FP32, INT8, UINT8) and hardware backends (CPU, TIM-VX, TensorRT, etc.). These examples demonstrate how to load models, process inputs, run inference, and interpret detection results.

The following table summarizes the object detection examples available in Tengine:

| Model Family | Examples | Precision Options | Backend Options |
|--------------|----------|-------------------|-----------------|
| YOLO | YOLOv3, YOLOv3 Tiny, YOLOv4, YOLOv4 Tiny, YOLOv5, YOLOX, YOLOFastest | FP32, INT8, UINT8 | CPU, TIM-VX, OpenCL, OpenDLA |
| SSD | MobileNet-SSD | FP32, UINT8 | CPU, ACL |
| Face Detection | RetinaFace, UltraFace, SCRFD | FP32 | CPU, TIM-VX, TensorRT |
| Other | EfficientDet, NanoDet | FP32, UINT8 | CPU |

Sources: [examples/CMakeLists.txt:57-171]()

## Common Structure of Object Detection Examples

All object detection examples in Tengine follow a similar pattern, which is demonstrated in the workflow diagram below:

```mermaid
flowchart TD
    A["Parse command line arguments\n(model, image, threads, etc.)"] --> B
    B["Initialize Tengine runtime"] --> C
    C["Create graph and load model"] --> D
    D["Prepare input tensor\n(set shape, allocate buffer)"] --> E
    E["Preprocess input image\n(resize, normalize, letterbox)"] --> F
    F["Prerun graph with options\n(threads, precision, etc.)"] --> G
    G["Run inference"] --> H
    H["Post-process results\n(model-specific)"] --> I
    I["Visualize and output detections"]
    
    subgraph "Post-processing"
        H1["Parse output tensors"] --> H2
        H2["Generate proposals/boxes"] --> H3
        H3["Apply NMS"] --> H4
        H4["Map to original image coordinates"]
    end
```

Each example accepts common command line arguments for specifying the model file, input image, repeat count for benchmarking, and thread count for parallelism:

```
[Usage]:  [-h]
    [-m model_file] [-i image_file] [-r repeat_count] [-t thread_count]
```

Sources: [examples/tm_yolov4_tiny.cpp:290-295](), [examples/tm_yolov5s.cpp:256-261](), [examples/tm_retinaface.cpp:368-370]()

## YOLO Family Examples

The YOLO (You Only Look Once) family is well-represented in Tengine examples, with implementations for multiple versions including YOLOv3, YOLOv4, YOLOv5, YOLOX, and YOLOFastest.

### YOLO Detection Pipeline

```mermaid
flowchart TD
    A["Input Image"] --> B["Preprocessing\n(resize, normalize, letterbox)"]
    B --> C["Network Forward Pass"]
    C --> D1["Feature Map 1\n(small objects)"]
    C --> D2["Feature Map 2\n(medium objects)"]
    C --> D3["Feature Map 3\n(large objects)"]
    
    D1 --> E["Generate Proposals\n(anchor-based)"]
    D2 --> E
    D3 --> E
    
    E --> F["Filter by Confidence Threshold"]
    F --> G["Apply NMS"]
    G --> H["Convert to Original Coordinates"]
    H --> I["Display Results"]
```

### YOLOv5 Example

The YOLOv5 example demonstrates how to use the YOLOv5 model with Tengine. Here's a typical workflow:

1. **Preprocessing**: Includes letterboxing to maintain aspect ratio and normalizing pixel values
2. **Inference**: The model processes the input and outputs detection feature maps
3. **Post-processing**: Includes proposal generation, confidence filtering, NMS, and coordinate adjustment

```mermaid
classDiagram
    class YOLOv5Processing {
        +letterbox_resize(img)
        +normalize(img, mean, scale)
        +focus_processing(img) "YOLOv5 specific"
        +generate_proposals(feat_map, anchors, stride)
        +nms_sorted_bboxes(proposals, threshold)
        +adjust_boxes(boxes, letterbox_info)
    }
    
    class Object {
        +cv::Rect_<float> rect
        +int label
        +float prob
    }
    
    YOLOv5Processing -- Object
```

The key functions for handling YOLOv5 inference are:

- `get_input_data_focus()` or `get_input_data_nofocus()`: Preprocesses the input image
- `generate_proposals()`: Parses feature maps to create detection candidates
- `nms_sorted_bboxes()`: Applies non-maximum suppression
- `draw_objects()`: Visualizes detection results

Sources: [examples/tm_yolov5s.cpp:263-337](), [examples/tm_yolov5s.cpp:140-207]()

### YOLOv4 Tiny Example

The YOLOv4 Tiny example demonstrates a lighter YOLO model variant. Its key difference from the full YOLOv4 is:

- Fewer layers, resulting in faster inference but potentially lower accuracy
- Two output feature maps instead of three, focusing on medium and large objects

Sources: [examples/tm_yolov4_tiny.cpp:168-241](), [examples/tm_yolov4_tiny.cpp:297-448]()

### YOLO with Quantization

The quantized YOLO examples (UINT8/INT8) follow the same overall structure but include additional steps for quantization and dequantization:

1. **Input quantization**: Converting FP32 input to UINT8 using scale and zero point
2. **Output dequantization**: Converting UINT8 output back to FP32 for post-processing

Example from YOLOv4 Tiny UINT8:

```cpp
// Quantize input data
get_input_data_yolov4_uint8(image_file, input_data.data(), img_h, img_w, mean, scale, input_scale, input_zero_point);

// After inference, dequantize output data
float p16_scale = 0.f;
float p32_scale = 0.f;
int p16_zero_point = 0;
int p32_zero_point = 0;

get_tensor_quant_param(p16_output, &p16_scale, &p16_zero_point, 1);
get_tensor_quant_param(p32_output, &p32_scale, &p32_zero_point, 1);

// Dequantize UINT8 to FP32
for (int c = 0; c < p16_count; c++) {
    p16_data[c] = ((float)p16_data_u8[c] - (float)p16_zero_point) * p16_scale;
}
```

Sources: [examples/tm_yolov4_tiny_uint8.cpp:137-174](), [examples/tm_yolov5s_timvx.cpp:263-337]()

## MobileNet-SSD Examples

The MobileNet-SSD examples demonstrate object detection using Single Shot MultiBox Detector (SSD) with MobileNet as the backbone network.

### MobileNet-SSD Detection Pipeline

```mermaid
flowchart TD
    A["Input Image"] --> B["Preprocessing\n(resize, normalize)"]
    B --> C["Network Forward Pass"]
    C --> D["SSD Output Tensor\n(batch, num_boxes, class+coordinates)"]
    D --> E["Parse Detection Results"]
    E --> F["Filter by Confidence Threshold"]
    F --> G["Convert to Original Coordinates"]
    G --> H["Display Results"]
```

The MobileNet-SSD example has a simpler post-processing flow compared to YOLO models since the network directly outputs detection results in a structured format.

Sources: [examples/tm_mobilenet_ssd.c](), [examples/tm_mobilenet_ssd_uint8.cpp]()

## Face Detection Examples

Tengine provides specialized face detection examples through models like RetinaFace and UltraFace.

### RetinaFace Example

RetinaFace is a face detection model that also predicts facial landmarks. The key components include:

1. **Preprocessing**: Standard resizing and normalization
2. **Inference**: The model outputs detection boxes, confidence scores, and landmark coordinates
3. **Post-processing**: Includes proposal generation, confidence filtering, and NMS

```mermaid
classDiagram
    class RetinaFaceProcessing {
        +generate_anchors(base_size, ratios, scales)
        +generate_proposals(anchors, feat_stride, score_blob, bbox_blob, landmark_blob)
        +nms_sorted_boxes(face_objects, threshold)
        +draw_target(boxes, landmarks, img)
    }
    
    class Face2f {
        +float score
        +Rect2f rect
        +Point2f landmark[5]
    }
    
    RetinaFaceProcessing -- Face2f
```

RetinaFace outputs multiple feature maps at different strides (8, 16, 32), which are processed to generate face proposals with landmarks.

Sources: [examples/tm_retinaface.cpp:224-258](), [examples/tm_retinaface.cpp:260-346]()

### UltraFace Example

UltraFace is a lightweight face detection model optimized for mobile and edge devices. Its key components are similar to RetinaFace but without landmark prediction.

Sources: [examples/tm_ultraface.cpp]()

## EfficientDet Example

The EfficientDet example demonstrates Google's EfficientDet model for object detection. It features a different architecture with:

1. **EfficientNet backbone**: For feature extraction
2. **BiFPN feature network**: For multi-scale feature fusion
3. **Anchor-based detection head**: For generating predictions

The post-processing includes:
- Generating anchor points based on pyramid levels
- Decoding box predictions relative to anchors
- Applying NMS to filter redundant detections

Sources: [examples/tm_efficientdet.c:137-138](), [examples/tm_efficientdet.c:185-201]()

## Hardware Acceleration Examples

Tengine provides examples demonstrating how to use various hardware backends for accelerated inference.

### TIM-VX Backend Examples

The TIM-VX backend examples show how to use VeriSilicon's NPU for accelerating object detection. Key additions to the standard flow include:

```cpp
// Create VeriSilicon TIM-VX backend
context_t timvx_context = create_context("timvx", 1);
int rtt = set_context_device(timvx_context, "TIMVX", nullptr, 0);

// Create graph with TIM-VX context
graph_t graph = create_graph(timvx_context, "tengine", model_file);
```

TIM-VX backed examples typically use quantized models (UINT8/INT8) for optimal performance on NPU hardware.

Sources: [examples/tm_yolov5s_timvx.cpp:488-498](), [examples/tm_yolov4_tiny_timvx.cpp:383-398]()

## Using the Object Detection Examples

To use any of the object detection examples, follow these general steps:

1. **Compile Tengine with examples enabled**
2. **Convert your model to Tengine format (.tmfile)**
3. **Run the appropriate example for your model**:

```bash
# For YOLOv5
./tm_yolov5s -m yolov5s.tmfile -i dog.jpg

# For quantized models with TIM-VX
./tm_yolov5s_timvx -m yolov5s_uint8.tmfile -i dog.jpg

# For MobileNet-SSD
./tm_mobilenet_ssd -m mobilenet_ssd.tmfile -i car.jpg
```

Most examples will output detection results to the console and save visualization results as images.

## Common Data Structures

Most object detection examples use similar data structures to represent detection results:

```cpp
// For YOLO and similar models
struct Object {
    cv::Rect_<float> rect;  // Bounding box coordinates
    int label;              // Class index
    float prob;             // Confidence score
};

// For face detection models
struct Face2f {
    float score;            // Confidence score
    Rect2f rect;            // Bounding box coordinates
    Point2f landmark[5];    // Facial landmarks (for RetinaFace)
};
```

Sources: [examples/tm_yolov5s.cpp:42-48](), [examples/tm_retinaface.cpp:107-112]()

## Summary

Tengine's object detection examples provide a comprehensive set of implementations for popular detection models. By following these examples, you can:

1. Implement object detection with various models (YOLO, SSD, RetinaFace, etc.)
2. Use different precision levels (FP32, INT8, UINT8) for different accuracy/performance tradeoffs
3. Leverage hardware acceleration through different backends (CPU, TIM-VX, TensorRT, etc.)

These examples serve as practical starting points for building your own object detection applications with Tengine.

---

# Page: TIM-VX Examples

# TIM-VX Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tm_yolov5s.cpp](examples/tm_yolov5s.cpp)
- [examples/tm_yolov5s_timvx.cpp](examples/tm_yolov5s_timvx.cpp)
- [source/optimizer/split.c](source/optimizer/split.c)
- [tests/op/test_timvx_op_convolution_depthwise.cpp](tests/op/test_timvx_op_convolution_depthwise.cpp)
- [tests/op/test_timvx_op_deconv_depthwise.cpp](tests/op/test_timvx_op_deconv_depthwise.cpp)

</details>



This document provides an overview and guide to the TIM-VX examples available in the Tengine framework. TIM-VX is a hardware abstraction layer for VeriSilicon Neural Processing Units (NPUs), enabling Tengine to leverage hardware acceleration on supported devices.

For information on other backend examples, refer to the respective sections in the [Examples](#5) documentation.

## TIM-VX Backend Overview

TIM-VX (Tensor Interface Module for Vision Acceleration) is one of the device backends in Tengine that provides hardware acceleration for neural network inference on VeriSilicon NPUs. This backend is particularly optimized for edge AI applications, offering significant performance and power efficiency improvements compared to CPU execution.

```mermaid
flowchart TD
    subgraph "Tengine Framework"
        A["Application Level"] --> B["Tengine API"]
        B --> C["Scheduler"]
        C --> D1["Graph Management"]
        C --> D2["Device Abstraction"]
        
        D2 --> E1["CPU Backend"]
        D2 --> E2["TIM-VX Backend"]
        D2 --> E3["TensorRT/Other Backends"]
        
        E2 --> F1["VSI-NPU"]
        E2 --> F2["TIM-VX Executor"]
        F2 --> G["Operation Implementations"]
    end
    
    H["Example Applications"] --> A
```

Sources: [examples/tm_yolov5s_timvx.cpp:20-26](), [examples/tm_yolov5s_timvx.cpp:488-495]()

## Key Features of TIM-VX Examples

The TIM-VX examples demonstrate how to:

1. Initialize and configure the TIM-VX backend
2. Create a hardware-accelerated execution context
3. Run quantized models (primarily UINT8) on VeriSilicon NPUs
4. Handle pre- and post-processing appropriate for the accelerated model

TIM-VX examples typically have the following advantages over CPU-based execution:

- Faster inference speed
- Lower power consumption
- Support for quantized operations
- Optimized memory access patterns

## YOLOv5s TIM-VX Example

The main TIM-VX example included in Tengine is the YOLOv5s object detection model. This example demonstrates how to run the YOLOv5s model on VeriSilicon NPUs with UINT8 quantization.

### Execution Flow

```mermaid
sequenceDiagram
    participant App as "YOLOv5s Example"
    participant Tengine as "Tengine API"
    participant TIMVX as "TIM-VX Backend"
    participant NPU as "VeriSilicon NPU"
    
    App->>Tengine: Initialize Tengine
    App->>Tengine: Create TIM-VX context
    Note over Tengine,TIMVX: set_context_device("TIMVX")
    App->>Tengine: Load YOLOv5 model (.tmfile)
    App->>Tengine: Set input tensor (UINT8)
    App->>Tengine: Preprocess input image
    Note over App: Letterbox & Quantize
    App->>Tengine: Run inference
    Tengine->>TIMVX: Execute model
    TIMVX->>NPU: Hardware acceleration
    NPU->>TIMVX: Return results
    TIMVX->>Tengine: Process outputs
    Tengine->>App: Return results
    App->>App: Post-process (NMS, etc.)
    App->>App: Draw detection results
```

Sources: [examples/tm_yolov5s_timvx.cpp:408-691]()

### Key Implementation Steps

#### 1. Initialize Tengine and Create TIM-VX Context

```c
/* initialize tengine */
if (init_tengine() != 0)
{
    fprintf(stderr, "Initial tengine failed.\n");
    return -1;
}

/* create VeriSilicon TIM-VX backend */
context_t timvx_context = create_context("timvx", 1);
int rtt = set_context_device(timvx_context, "TIMVX", nullptr, 0);
```

The example creates a specific TIM-VX context and sets it as the active device context for graph execution. This is a crucial step that differentiates TIM-VX examples from regular CPU examples.

Sources: [examples/tm_yolov5s_timvx.cpp:481-495]()

#### 2. Create and Configure the Graph

```c
/* create graph, load tengine model xxx.tmfile */
graph_t graph = create_graph(timvx_context, "tengine", model_file);

/* set runtime options */
struct options opt;
opt.num_thread = num_thread;
opt.cluster = TENGINE_CLUSTER_ALL;
opt.precision = TENGINE_MODE_UINT8;
opt.affinity = 0;
```

The graph is created with the TIM-VX context and configured to use UINT8 precision for quantized execution on the NPU.

Sources: [examples/tm_yolov5s_timvx.cpp:473-503]()

#### 3. Prepare Input Data with Quantization

```c
/* prepare process input data, set the data mem to input tensor */
float input_scale = 0.f;
int input_zero_point = 0;
get_tensor_quant_param(input_tensor, &input_scale, &input_zero_point, 1);

get_input_data_focus_uint8(image_file, input_data.data(), letterbox_rows, letterbox_cols, mean, scale, input_scale, input_zero_point);
```

The input image is processed, including letterboxing and focus operations (a YOLOv5-specific feature), and then quantized to UINT8 format using the model's quantization parameters.

Sources: [examples/tm_yolov5s_timvx.cpp:539-548](), [examples/tm_yolov5s_timvx.cpp:262-344]()

#### 4. Run Inference and Measure Performance

```c
/* run graph */
double min_time = DBL_MAX;
double max_time = DBL_MIN;
double total_time = 0.;
for (int i = 0; i < repeat_count; i++)
{
    double start = get_current_time();
    if (run_graph(graph, 1) < 0)
    {
        fprintf(stderr, "Run graph failed\n");
        return -1;
    }
    double end = get_current_time();
    double cur = end - start;
    total_time += cur;
    min_time = std::min(min_time, cur);
    max_time = std::max(max_time, cur);
}
```

The graph is executed multiple times to measure average, minimum, and maximum inference times.

Sources: [examples/tm_yolov5s_timvx.cpp:550-571]()

#### 5. Process Results with Dequantization

```c
/* dequant output data */
float p8_scale = 0.f;
float p16_scale = 0.f;
float p32_scale = 0.f;
int p8_zero_point = 0;
int p16_zero_point = 0;
int p32_zero_point = 0;

get_tensor_quant_param(p8_output, &p8_scale, &p8_zero_point, 1);
get_tensor_quant_param(p16_output, &p16_scale, &p16_zero_point, 1);
get_tensor_quant_param(p32_output, &p32_scale, &p32_zero_point, 1);

// Dequantize each output tensor
for (int c = 0; c < p8_count; c++)
{
    p8_data[c] = ((float)p8_data_u8[c] - (float)p8_zero_point) * p8_scale;
}
```

The quantized outputs from the NPU are dequantized back to floating-point values for further processing.

Sources: [examples/tm_yolov5s_timvx.cpp:580-617]()

#### 6. Post-Processing for Object Detection

The example performs standard YOLOv5 post-processing steps including:
- Generating proposals from the model outputs
- Non-maximum suppression (NMS) to filter overlapping boxes
- Drawing the detection results on the image

Sources: [examples/tm_yolov5s_timvx.cpp:619-690]()

### Key Differences from CPU Implementation

The table below highlights the primary differences between the TIM-VX and CPU implementations of the YOLOv5s example:

| Feature | TIM-VX Implementation | CPU Implementation |
|---------|------------------------|-------------------|
| Context Creation | Creates a TIM-VX context | Uses default context |
| Precision | UINT8 quantized execution | FP32 execution |
| Input Processing | Quantized input data | FP32 input data |
| Output Processing | Requires dequantization | Direct use of FP32 outputs |
| Performance | Optimized for NPU hardware | CPU-bound execution |

Sources: [examples/tm_yolov5s_timvx.cpp:488-495](), [examples/tm_yolov5s.cpp:474-476]()

## Operator Support in TIM-VX

TIM-VX supports a range of neural network operators optimized for execution on VeriSilicon NPUs. The examples and tests demonstrate the use of these operators in practical applications.

### Supported Operators

```mermaid
graph TD
    A["TIM-VX Operator Support"] --> B1["Convolution Operators"]
    A --> B2["Pooling Operators"]
    A --> B3["Activation Operators"]
    A --> B4["Element-wise Operators"]
    A --> B5["Other Operators"]
    
    B1 --> C1["Convolution"]
    B1 --> C2["Depthwise Convolution"]
    B1 --> C3["Deconvolution"]
    
    B2 --> D1["Max Pool"]
    B2 --> D2["Avg Pool"]
    
    B3 --> E1["ReLU/ReLU6"]
    B3 --> E2["Sigmoid"]
    
    B4 --> F1["Add"]
    B4 --> F2["Multiply"]
    
    B5 --> G1["Concat"]
    B5 --> G2["Reshape"]
    B5 --> G3["Fully Connected"]
```

Sources: [tests/op/test_timvx_op_convolution_depthwise.cpp:33-95](), [tests/op/test_timvx_op_deconv_depthwise.cpp:33-96]()

### Quantized Operation Example: Depthwise Convolution

The TIM-VX backend implements quantized versions of neural network operators, such as depthwise convolution. These quantized operators follow this general flow:

1. Input and weights are quantized to UINT8
2. Computation is performed in fixed-point arithmetic on the NPU
3. Results are dequantized back to floating-point if needed

For example, in the depthwise convolution test, the operation is configured as:

```c
conv_param->kernel_h = 3;
conv_param->kernel_w = 3;
conv_param->stride_h = 1;
conv_param->stride_w = 1;
conv_param->pad_h0 = 1;
conv_param->pad_h1 = 1;
conv_param->pad_w0 = 1;
conv_param->pad_w1 = 1;
conv_param->dilation_h = 1;
conv_param->dilation_w = 1;
conv_param->input_channel = 1;
conv_param->output_channel = 2;
conv_param->group = 2;  // This makes it a depthwise convolution
```

Sources: [tests/op/test_timvx_op_convolution_depthwise.cpp:77-92]()

## Running TIM-VX Examples

To run the TIM-VX examples, you need:

1. Hardware with a supported VeriSilicon NPU
2. The TIM-VX library installed and configured
3. A properly quantized model (.tmfile format)

### Example Command Line Usage

```
./tm_yolov5s_timvx -m yolov5s.tmfile -i input_image.jpg -r 1 -t 1
```

Where:
- `-m`: Path to the model file
- `-i`: Path to the input image
- `-r`: Repeat count for performance testing
- `-t`: Thread count

Sources: [examples/tm_yolov5s_timvx.cpp:255-260](), [examples/tm_yolov5s_timvx.cpp:424-446]()

## Best Practices for TIM-VX Usage

1. **Model Quantization**: For best performance, models should be properly quantized to UINT8 using Tengine's quantization tools.

2. **Context Creation**: Always create and set the TIM-VX context explicitly before creating the graph.

3. **Memory Management**: Be mindful of memory usage and tensor layouts when working with NPUs.

4. **Error Handling**: Check return values from TIM-VX context creation and operations to handle hardware compatibility issues.

5. **Performance Measurement**: Use the built-in timing functionality to measure and optimize performance.

6. **Input Preprocessing**: Pay special attention to the quantization parameters during input preprocessing to ensure accuracy.

Sources: [examples/tm_yolov5s_timvx.cpp:488-495](), [examples/tm_yolov5s_timvx.cpp:550-571]()

## Conclusion

The TIM-VX examples in Tengine demonstrate how to effectively leverage VeriSilicon NPUs for accelerated neural network inference. By following the patterns demonstrated in these examples, developers can create efficient, hardware-accelerated applications for edge AI scenarios.

The YOLOv5s example serves as a comprehensive reference for implementing object detection applications using the TIM-VX backend, showcasing all necessary steps from context creation to quantized execution and result processing.

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [benchmark/CMakeLists.txt](benchmark/CMakeLists.txt)
- [doc/docs_en/source_compile/compile_visual_studio.md](doc/docs_en/source_compile/compile_visual_studio.md)
- [doc/docs_en/user_guides/visual_tool.md](doc/docs_en/user_guides/visual_tool.md)
- [doc/docs_zh/source_compile/compile_timvx.md](doc/docs_zh/source_compile/compile_timvx.md)
- [source/device/cpu/op/depthtospace/depthtospace_ref.c](source/device/cpu/op/depthtospace/depthtospace_ref.c)
- [source/device/vulkan/CMakeLists.txt](source/device/vulkan/CMakeLists.txt)
- [source/device/vulkan/layer/innerproduct_vulkan.hpp](source/device/vulkan/layer/innerproduct_vulkan.hpp)
- [tools/align_tool/align_with_onnx.py](tools/align_tool/align_with_onnx.py)
- [tools/align_tool/mnist.onnx](tools/align_tool/mnist.onnx)
- [tools/align_tool/mnist.tmfile](tools/align_tool/mnist.tmfile)
- [tools/align_tool/readme.md](tools/align_tool/readme.md)
- [tools/align_tool/requirements.txt](tools/align_tool/requirements.txt)
- [tools/convert_tool/ncnn/ncnn2tengine.cpp](tools/convert_tool/ncnn/ncnn2tengine.cpp)

</details>



This document provides comprehensive instructions for building Tengine from source and deploying it across various platforms and hardware backends. It covers the build system configuration, platform-specific compilation procedures, and deployment methods for both desktop and embedded environments.

For information about model conversion from other frameworks, see [Model Conversion](#3), and for quantization tools to optimize model performance, see [Quantization](#4).

## 1. Build System Overview

Tengine uses CMake as its build system. The project structure and build process can be represented as follows:

```mermaid
flowchart TD
    A["CMakeLists.txt"] --> B["Configure Build Options"]
    B --> C["Generate Makefiles/Project Files"]
    C --> D["Compile Source Code"]
    D --> E["Install Libraries and Headers"]
    
    B --> B1["Module Options"]
    B --> B2["Backend Options"]
    B --> B3["Architecture Options"]
    B --> B4["Debug Options"]
    
    B1 --> B1a["TENGINE_BUILD_BENCHMARK"]
    B1 --> B1b["TENGINE_BUILD_EXAMPLES"]
    B1 --> B1c["TENGINE_BUILD_TESTS"]
    B1 --> B1d["TENGINE_BUILD_CPP_API"]
    
    B2 --> B2a["TENGINE_ENABLE_TIM_VX"]
    B2 --> B2b["TENGINE_ENABLE_CUDA"]
    B2 --> B2c["TENGINE_ENABLE_TENSORRT"]
    B2 --> B2d["TENGINE_ENABLE_VULKAN"]
    B2 --> B2e["...Other Backends"]
    
    B3 --> B3a["TENGINE_ARCH_X86_AVX"]
    B3 --> B3b["TENGINE_ARCH_ARM_82"]
    
    B4 --> B4a["TENGINE_DEBUG_DATA"]
    B4 --> B4b["TENGINE_DEBUG_TIME"]
```

Sources: [CMakeLists.txt:52-95]()

### 1.1 Main CMake Options

| Option Category | Description | Examples |
|-----------------|-------------|----------|
| Module Options | Controls which components to build | `TENGINE_BUILD_BENCHMARK`, `TENGINE_BUILD_EXAMPLES` |
| Backend Options | Enables hardware acceleration backends | `TENGINE_ENABLE_TIM_VX`, `TENGINE_ENABLE_CUDA` |
| Architecture Options | Optimizations for specific CPU architectures | `TENGINE_ARCH_X86_AVX`, `TENGINE_ARCH_ARM_82` |
| Debug Options | Controls debug information | `TENGINE_DEBUG_DATA`, `TENGINE_DEBUG_TIME` |

Sources: [CMakeLists.txt:52-95]()

## 2. Basic Build Instructions

### 2.1 Linux Build

```bash
git clone https://github.com/OAID/Tengine.git
cd Tengine
mkdir build && cd build
cmake ..
make -j$(nproc)
make install
```

The build process creates `libtengine-lite.so` which can be linked to your applications.

### 2.2 Windows Build (Visual Studio)

Prerequisites:
- CMake >= 3.13
- Visual Studio 2017 or 2019
- For CUDA or TensorRT backend, CMake >= 3.18

```bash
set PATH=X:/your/cmake/bin;%PATH%

cd /d X:/your/downloaded/Tengine
md build
cd build
cmake.exe -G "Visual Studio 15 2017 Win64" -DTENGINE_OPENMP=OFF -DTENGINE_BUILD_EXAMPLES=OFF ..
cmake.exe --build . --parallel %NUMBER_OF_PROCESSORS%
cmake.exe --build . --target install
```

Sources: [doc/docs_en/source_compile/compile_visual_studio.md:1-37]()

### 2.3 Android Build

```bash
export ANDROID_NDK=<your-ndk-root-dir>
cd Tengine
mkdir build && cd build
cmake -DCMAKE_TOOLCHAIN_FILE=$ANDROID_NDK/build/cmake/android.toolchain.cmake -DANDROID_ABI="armeabi-v7a" -DANDROID_ARM_NEON=ON -DANDROID_PLATFORM=android-25 ..
make -j$(nproc)
make install
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:373-381]()

## 3. Building with Hardware Backends

```mermaid
flowchart TD
    A["Tengine Core"] --> B["Device Abstraction Layer"]
    B --> C1["CPU Backend"]
    B --> C2["TIM-VX Backend"]
    B --> C3["TensorRT Backend"]
    B --> C4["Vulkan Backend"]
    B --> C5["Other Backends"]
    
    C1 --> D1a["x86"]
    C1 --> D1b["ARM"]
    
    C2 --> D2a["VeriSilicon NPU"]
    C2 --> D2b["Amlogic A311D/S905D3"]
    C2 --> D2c["Rockchip RV1109/RV1126"]
    C2 --> D2d["NXP i.MX 8M Plus"]
    
    C3 --> D3a["NVIDIA GPU"]
    
    C4 --> D4a["Cross-platform GPU"]
```

### 3.1 TIM-VX Backend (for VeriSilicon NPU)

TIM-VX is VeriSilicon's Tensor Interface Module for OpenVX. Tengine-Lite supports TIM-VX integration for utilizing NPU acceleration on platforms with VeriSilicon Vivante NPU hardware.

**Supported platforms:**
- Amlogic A311D / S905D3, C305X / C308X
- Rockchip RV1109 / RV1126
- NXP i.MX 8M Plus
- JLQ JA308 / JA310 / JA312

**Build steps:**

1. Download TIM-VX repository:
```bash
git clone https://github.com/VeriSilicon/TIM-VX.git
cd TIM-VX
git checkout 68b5acb
```

2. Download Tengine-Lite:
```bash
git clone https://github.com/OAID/Tengine.git tengine-lite
cd tengine-lite
```

3. Copy TIM-VX source files:
```bash
cp -rf ../TIM-VX/include ./source/device/tim-vx/
cp -rf ../TIM-VX/src ./source/device/tim-vx/
```

4. Prepare 3rdparty dependencies:
```bash
mkdir -p ./3rdparty/tim-vx/include
mkdir -p ./3rdparty/tim-vx/lib/x86_64
cp -rf ../TIM-VX/prebuilt-sdk/x86_64_linux/include/* ./3rdparty/tim-vx/include/
cp -rf ../TIM-VX/prebuilt-sdk/x86_64_linux/lib/* ./3rdparty/tim-vx/lib/x86_64/
```

5. Build Tengine with TIM-VX:
```bash
mkdir build && cd build
cmake -DTENGINE_ENABLE_TIM_VX=ON ..
make -j$(nproc) && make install
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:13-85](), [doc/docs_zh/source_compile/compile_timvx.md:260-289]()

### 3.2 Vulkan Backend

Tengine supports the Vulkan backend for GPU acceleration, which requires:
- Vulkan SDK
- glslangValidator

1. Configure and build:
```bash
mkdir build && cd build
cmake -DTENGINE_ENABLE_VULKAN=ON ..
make -j$(nproc)
make install
```

Sources: [source/device/vulkan/CMakeLists.txt:1-175]()

### 3.3 TensorRT Backend

For NVIDIA GPU acceleration with TensorRT:

```bash
mkdir build && cd build
cmake -DTENGINE_ENABLE_TENSORRT=ON ..
make -j$(nproc)
make install
```

Sources: [CMakeLists.txt:79-80]()

## 4. Building Tools and Examples

### 4.1 Benchmark Tool

The benchmark tool measures the performance of Tengine on specific hardware.

```bash
mkdir build && cd build
cmake -DTENGINE_BUILD_BENCHMARK=ON ..
make -j$(nproc)
```

After building, the benchmark tool can be found at `build/benchmark/tm_benchmark`.

Sources: [benchmark/CMakeLists.txt:1-53]()

### 4.2 Examples

```bash
mkdir build && cd build
cmake -DTENGINE_BUILD_EXAMPLES=ON ..
make -j$(nproc)
```

Examples demonstrate how to use Tengine for various computer vision tasks (classification, detection, etc.).

Sources: [CMakeLists.txt:127-129]()

### 4.3 Model Conversion Tool

To build the model conversion tool:

```bash
mkdir build && cd build
cmake -DTENGINE_BUILD_CONVERT_TOOL=ON ..
make -j$(nproc)
```

This tool can convert models from other frameworks (ONNX, TensorFlow, Caffe, etc.) to Tengine format.

Sources: [CMakeLists.txt:143-145](), [tools/convert_tool/ncnn/ncnn2tengine.cpp:1-612]()

### 4.4 Quantization Tool

The quantization tool converts FP32 models to INT8/UINT8 for better performance on edge devices.

```bash
mkdir build && cd build
cmake -DTENGINE_BUILD_QUANT_TOOL=ON ..
make -j$(nproc)
```

Sources: [CMakeLists.txt:139-141]()

## 5. Cross-Compilation

### 5.1 ARM Linux (Khadas VIM3/VIM3L)

For cross-compiling to ARM devices like Khadas VIM3:

```bash
wget -c http://releases.linaro.org/components/toolchain/binaries/7.3-2018.05/aarch64-linux-gnu/gcc-linaro-7.3.1-2018.05-x86_64_aarch64-linux-gnu.tar.xz
tar xf gcc-linaro-7.3.1-2018.05-x86_64_aarch64-linux-gnu.tar.xz

cd tengine-lite
mkdir build && cd build
cmake -DTENGINE_ENABLE_TIM_VX=ON -DCMAKE_SYSTEM_NAME=Linux -DCMAKE_SYSTEM_PROCESSOR=aarch64 -DCMAKE_C_COMPILER=`pwd`/../../gcc-linaro-7.3.1-2018.05-x86_64_aarch64-linux-gnu/bin/aarch64-linux-gnu-gcc -DCMAKE_CXX_COMPILER=`pwd`/../../gcc-linaro-7.3.1-2018.05-x86_64_aarch64-linux-gnu/bin/aarch64-linux-gnu-g++ ..
make -j$(nproc) && make install
```

Alternatively, if your system has aarch64-linux-gnu compilers:

```bash
cmake -DTENGINE_ENABLE_TIM_VX=ON -DCMAKE_TOOLCHAIN_FILE=../toolchains/aarch64-linux-gnu.toolchain.cmake ..
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:154-172]()

### 5.2 Rockchip RV1109/RV1126

For Rockchip RV1109/RV1126 platforms:

```bash
# Set cross-compiler path
export PATH=<cross_tool_chain>/bin:$PATH

cd tengine-lite
mkdir build && cd build
cmake -DCMAKE_TOOLCHAIN_FILE=../toolchains/arm-linux-gnueabihf.toolchain.cmake -DTENGINE_ENABLE_TIM_VX=ON -DTENGINE_OPENMP=OFF ..
make -j$(nproc) && make install
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:327-341]()

## 6. Deployment

### 6.1 C/C++ Application Integration

After building Tengine, you can integrate it into your C/C++ applications:

```cpp
#include "tengine/c_api.h"

int main()
{
    // Initialize tengine
    init_tengine();

    // Load model
    graph_t graph = create_graph(NULL, "tengine", "your_model.tmfile");

    // Set input data
    tensor_t input_tensor = get_graph_input_tensor(graph, 0, 0);
    set_tensor_shape(input_tensor, dims, 4);
    set_tensor_buffer(input_tensor, input_data, input_size);

    // Run inference
    prerun_graph(graph);
    run_graph(graph, 1);

    // Get output
    tensor_t output_tensor = get_graph_output_tensor(graph, 0, 0);
    float* output_data = (float*)get_tensor_buffer(output_tensor);

    // Process results
    // ...

    // Release resources
    postrun_graph(graph);
    destroy_graph(graph);
    release_tengine();

    return 0;
}
```

Compile your application with:

```bash
gcc -o app app.c -I/path/to/tengine/include -L/path/to/tengine/lib -ltengine-lite
```

### 6.2 Using Quantized Models

TIM-VX NPU backend requires uint8 quantized models. To set uint8 inference mode:

```cpp
struct options opt;
opt.num_thread = num_thread;
opt.cluster = TENGINE_CLUSTER_ALL;
opt.precision = TENGINE_MODE_UINT8;
opt.affinity = 0;
```

The quantization tool converts FP32 models to uint8:

```bash
./quant_tool_uint8 -m original_fp32.tmfile -o quantized_uint8.tmfile
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:396-429]()

### 6.3 Model Alignment and Validation

Tengine provides the `align_tool` for validating model outputs against other frameworks like ONNX:

1. Install dependencies:
```bash
cd Tengine/tools/align_tool
pip install -r requirements.txt
```

2. Install pytengine (Python binding for Tengine):
```bash
cd Tengine/pytengine
python3 setup.py install
```

3. Run the alignment tool:
```bash
python align_with_onnx.py --m model.onnx --tm model.tmfile --a --s
```

This tool compares layer-by-layer outputs between Tengine and ONNX, helping diagnose precision issues.

Sources: [tools/align_tool/readme.md:1-81](), [tools/align_tool/align_with_onnx.py:1-339]()

## 7. Common Issues and Troubleshooting

### 7.1 NPU Driver Issues

For TIM-VX backend, you may encounter issues with the NPU driver (galcore.ko). To check if the driver is loaded:

```bash
lsmod | grep galcore
```

To check the driver version:

```bash
dmesg | grep Galcore
```

If you need to replace the driver:

```bash
sudo rmmod galcore
sudo insmod galcore.ko
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:438-496]()

### 7.2 Library Dependencies

For TIM-VX backend, when running examples, you may need to set the LD_LIBRARY_PATH:

```bash
export LD_LIBRARY_PATH=/path/to/tengine/3rdparty/tim-vx/lib/platform${LD_LIBRARY_PATH:+:${LD_LIBRARY_PATH}}
```

Sources: [doc/docs_zh/source_compile/compile_timvx.md:148-151]()

### 7.3 Android APK Integration Issues

When integrating Tengine into Android APKs, you may need to add the NPU driver libraries to the permitted list in `/vendor/etc/public.libraries.txt`.

Sources: [doc/docs_zh/source_compile/compile_timvx.md:541-566]()

## 8. Summary

This document covered the building and deployment processes for Tengine across various platforms and with different hardware acceleration backends. The key steps include:

1. Setting up the build environment
2. Configuring CMake with appropriate options
3. Building the library and tools
4. Cross-compiling for target platforms
5. Integrating Tengine into applications
6. Troubleshooting common issues

For model conversion tools, see [Model Conversion](#3), and for quantization tools, see [Quantization](#4).

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/models/test_model_classification.cpp](tests/models/test_model_classification.cpp)
- [tests/models/test_model_yolofastest.cpp](tests/models/test_model_yolofastest.cpp)
- [tests/models/test_model_yolov3.cpp](tests/models/test_model_yolov3.cpp)
- [tests/models/test_trt_model_classification.cpp](tests/models/test_trt_model_classification.cpp)
- [tests/op/test_onnx_op_batchnorm_epsilon.cpp](tests/op/test_onnx_op_batchnorm_epsilon.cpp)
- [tests/op/test_onnx_op_batchnorm_example.cpp](tests/op/test_onnx_op_batchnorm_example.cpp)
- [tests/test.sh](tests/test.sh)
- [tests/test_arm32.sh](tests/test_arm32.sh)
- [tests/test_arm64.sh](tests/test_arm64.sh)
- [tests/test_arm64_trt.sh](tests/test_arm64_trt.sh)

</details>



This page documents the comprehensive testing framework used for validating the Tengine inference engine. The testing framework ensures correct functionality across different operators, models, and hardware backends.

## Overview

The Tengine testing framework consists of multiple test suites designed to validate different aspects of the system:

1. **Operator Tests** - Verify individual operators across different backends
2. **Model Tests** - Validate complete model inference pipelines
3. **Backend-specific Tests** - Test hardware-specific implementations (TIM-VX, TensorRT, etc.)
4. **Cross-platform Tests** - Ensure functionality across different architectures (x86, ARM32, ARM64)

```mermaid
flowchart TD
    subgraph "Tengine Testing Framework"
        A["Test Build System (CMake)"] --> B["Operator Tests"]
        A --> C["Model Tests"]
        A --> D["Cross-platform Tests"]
        
        B --> B1["CPU Operator Tests"]
        B --> B2["TIM-VX Operator Tests"]
        B --> B3["TensorRT Operator Tests"]
        B --> B4["ONNX Operator Tests"]
        
        C --> C1["Classification Models"]
        C --> C2["Object Detection Models"]
        C --> C3["Segmentation Models"]
        C --> C4["Pose Estimation Models"]
        
        D --> D1["x86 Tests"]
        D --> D2["ARM32 Tests"]
        D --> D3["ARM64 Tests"]
    end
```

Sources: [tests/CMakeLists.txt:1-300]()

## Test Organization

The testing system is primarily managed through CMake, which defines test functions, compilation rules, and dependencies. Tests are organized by type (operator vs. model) and by target backend (CPU, TIM-VX, TensorRT, etc.).

### Directory Structure

```
tests/
├── CMakeLists.txt        # Main test configuration
├── common/               # Common testing utilities
│   ├── tengine_operations.c
│   └── util/             # Utility functions
├── models/               # Model test implementations
│   ├── test_model_classification.cpp
│   ├── test_model_yolov3.cpp
│   └── ...
├── op/                   # Operator test implementations
│   ├── test_onnx_op_*.cpp
│   ├── test_timvx_op_*.cpp
│   └── ...
├── test.sh               # Test execution script
├── test_arm32.sh         # ARM32-specific test script
├── test_arm64.sh         # ARM64-specific test script
└── test_arm64_trt.sh     # ARM64 TensorRT test script
```

Sources: [tests/CMakeLists.txt:1-300](), [tests/test.sh:1-46]()

## Test Execution Flow

The following diagram illustrates the general flow of a Tengine test:

```mermaid
sequenceDiagram
    participant Test as "Test Program"
    participant Tengine as "Tengine Runtime"
    participant Reference as "Reference Data"
    
    Test->>Tengine: init_tengine()
    Test->>Tengine: create_graph()
    Test->>Tengine: get_graph_input_tensor()
    Test->>Tengine: set_tensor_shape()
    Test->>Tengine: set_tensor_buffer()
    Test->>Tengine: prerun_graph_multithread()
    
    alt Operator Test
        Test->>Test: Load test input from .pb file
    else Model Test
        Test->>Test: Load input data from .bin file
    end
    
    Test->>Tengine: run_graph()
    Tengine->>Test: Return execution results
    
    Test->>Reference: Load reference data
    Test->>Test: Compare with reference (float_mismatch())
    
    Test->>Tengine: postrun_graph()
    Test->>Tengine: destroy_graph()
    Test->>Tengine: release_tengine()
    
    Test->>Test: Return test result (pass/fail)
```

Sources: [tests/models/test_model_classification.cpp:80-286](), [tests/op/test_onnx_op_batchnorm_example.cpp:36-225]()

## Operator Tests

Operator tests verify the correctness of individual operations (like convolution, pooling, activation functions) across different backends. Each test loads predefined inputs, executes the operation, and compares the output with a reference result.

### Backend-Specific Operator Tests

Tengine tests operators across multiple hardware backends:

```mermaid
flowchart LR
    subgraph "Operator Tests"
        OP["Operator Tests"] --> OP1["OpenDLA Tests"]
        OP --> OP2["TIM-VX Tests"]
        OP --> OP3["TensorRT Tests"]
        OP --> OP4["Torch Tests"]
        OP --> OP5["ONNX Tests"]
        
        OP1 --> OD1["test_opendla_op_concat"]
        OP1 --> OD2["test_opendla_op_convolution"]
        OP1 --> OD3["..."]
        
        OP2 --> TV1["test_timvx_op_clip"]
        OP2 --> TV2["test_timvx_op_convolution"]
        OP2 --> TV3["..."]
        
        OP3 --> TR1["test_tensorrt_op_clip"]
        OP3 --> TR2["test_tensorrt_op_concat"]
        OP3 --> TR3["..."]
        
        OP5 --> ON1["test_onnx_op_abs"]
        OP5 --> ON2["test_onnx_op_add"]
        OP5 --> ON3["..."]
    end
```

Sources: [tests/CMakeLists.txt:7-187](), [tests/CMakeLists.txt:190-300]()

### ONNX Operator Tests

ONNX (Open Neural Network Exchange) operator tests are a special category that uses the ONNX model format to validate operator implementations against standard reference outputs. These tests ensure compatibility with models converted from other frameworks.

The ONNX tests:
1. Parse `.pb` files containing input and expected output data
2. Execute the operator using Tengine's runtime
3. Compare the results against the reference

Sources: [tests/op/test_onnx_op_batchnorm_example.cpp:25-225](), [tests/op/test_onnx_op_batchnorm_epsilon.cpp:25-226]()

## Model Tests

Model tests validate entire neural network models by running inference and comparing the results with reference outputs. These tests ensure that complex models work correctly end-to-end.

### Model Types

The testing framework includes tests for a variety of model architectures:

| Category | Models |
|----------|--------|
| Classification | MobileNet, ResNet50, Inception, ShuffleNet, etc. |
| Object Detection | YOLOv3/v4/v5, MobileNet-SSD, EfficientDet, NanoDet, etc. |
| Face Detection/Recognition | RetinaFace, UltraFace, MobileFaceNet |
| Pose Estimation | OpenPose, AlphaPose, HRNet |
| OCR | CRNN |
| Segmentation | YOLACT, U-Net |

Sources: [tests/test.sh:5-34](), [tests/CMakeLists.txt:303-342]()

### Model Test Implementation

Model tests follow a common pattern:

1. Load the model file (`.tmfile`)
2. Set input tensor shape and allocate buffer
3. Preprocess input data 
4. Run inference
5. Validate outputs against reference data

```mermaid
flowchart TD
    subgraph "Model Test Flow"
        A["Load Model (.tmfile)"] --> B["Set Input Tensor Shape"]
        B --> C["Allocate Input/Output Buffers"]
        C --> D["Load Test Input Data (.bin)"]
        D --> E["Run Inference"]
        E --> F["Load Reference Output (.bin)"]
        F --> G["Compare Results"]
        G --> H{"Match?"}
        H -->|"Yes"| I["Test Passed"]
        H -->|"No"| J["Test Failed"]
    end
```

Sources: [tests/models/test_model_classification.cpp:80-286](), [tests/models/test_model_yolov3.cpp:52-194]()

## Cross-Platform Testing

Tengine is designed to run on various platforms, so the testing framework includes scripts for testing on different architectures.

### Platform-Specific Test Scripts

- **test.sh** - Main test script for the host platform
- **test_arm32.sh** - Tests ARM 32-bit using QEMU emulation
- **test_arm64.sh** - Tests ARM 64-bit using QEMU emulation
- **test_arm64_trt.sh** - Tests ARM 64-bit with TensorRT backend

These scripts run a series of model tests with specific parameters for each model:

```bash
# Example from test.sh
"./tests/test_model_classification -m squeezenet -i images/cat.jpg -g 227,227 -w 104.007,116.669,122.679 -s 1,1,1"
```

Sources: [tests/test.sh:1-46](), [tests/test_arm32.sh:1-26](), [tests/test_arm64.sh:1-28](), [tests/test_arm64_trt.sh:1-31]()

## CMake Test Integration

The testing framework is fully integrated with CMake's testing utilities. Each test is registered with `add_test()`, allowing tests to be run through CTest.

### Test Function Templates

The CMake configuration defines function templates for different types of tests:

```mermaid
flowchart TD
    subgraph "CMake Test Functions"
        A["Testing Functions"] --> B["tengine_opendla_op_test()"]
        A --> C["tengine_timvx_op_test()"]
        A --> D["tengine_tensorrt_op_test()"]
        A --> E["tengine_torch_op_test()"]
        A --> F["tengine_onnx_op_test()"]
        A --> G["TENGINE_MODEL_TEST()"]
        A --> H["TENGINE_TIMVX_MODEL_TEST()"]
    end
```

Each function template:
1. Creates an executable from source files
2. Links with the Tengine library
3. Sets include directories
4. Adds compiler options if needed
5. Registers the test with CTest using `add_test()`

Sources: [tests/CMakeLists.txt:7-39](), [tests/CMakeLists.txt:46-103](), [tests/CMakeLists.txt:129-159](), [tests/CMakeLists.txt:162-187](), [tests/CMakeLists.txt:190-300](), [tests/CMakeLists.txt:303-339]()

## Validation Methodology

All tests use a common validation approach that compares the test output with reference data:

```cpp
int float_mismatch(float* current, float* reference, int size)
{
    for (int i = 0; i < size; i++)
    {
        float tmp = fabs(current[i]) - fabs(reference[i]);
        if (fabs(tmp) > 0.001)
        {
            fprintf(stderr, "test failed, index:%d, a:%f, b:%f\n", i, current[i], reference[i]);
            return -1;
        }
    }
    fprintf(stderr, "test pass\n");
    return 0;
}
```

The reference data is typically stored in binary files (`.bin`) for model tests or in Protocol Buffer files (`.pb`) for ONNX operator tests.

Sources: [tests/models/test_model_classification.cpp:51-66](), [tests/models/test_model_yolov3.cpp:36-50](), [tests/models/test_model_yolofastest.cpp:45-58]()

## Adding New Tests

To add a new test to the Tengine testing framework:

1. For **operator tests**:
   - Create a new source file in the `tests/op/` directory
   - Add the test to the appropriate section in `tests/CMakeLists.txt`

2. For **model tests**:
   - Add a new source file in the `tests/models/` directory
   - Add the test to `tests/CMakeLists.txt` using the `TENGINE_MODEL_TEST()` function
   - Add the test command to the appropriate test script

3. Generate reference data:
   - For model tests, run the model with known inputs and save the outputs as binary files
   - For ONNX operator tests, use the ONNX reference implementation to generate expected outputs

## Conclusion

The Tengine testing framework provides comprehensive validation of operators, models, and backends across different platforms. It ensures that the Tengine inference engine maintains correctness and compatibility as development progresses.

The modular design of the testing system makes it easy to add new tests as new operators, models, or hardware backends are supported. The integration with CMake and CTest provides a standardized way to build, run, and report test results.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Delivery (CI/CD) pipeline implemented for the Tengine framework. It covers the automated build, test, and code quality processes that ensure the reliability and stability of the codebase across multiple platforms and hardware configurations. For information about the testing framework itself, see [Testing Framework](#7), and for benchmarking methodology, see [Benchmarking](#9).

## Overview of CI/CD Infrastructure

Tengine employs GitHub Actions as its primary CI/CD platform. The pipeline consists of a series of workflows that automatically execute when code changes are pushed to the repository or when pull requests are created.

```mermaid
flowchart TD
    A["Git Push/PR to 'tengine-lite' branch"] --> B{"Trigger Workflows"}
    B --> C["Build and Test Workflow"]
    B --> D["CodeQL Analysis"]
    B --> E["Code Format Check"]
    
    C --> F1["Cross-Platform Builds"]
    C --> F2["Backend-Specific Builds"]
    C --> F3["Tools Builds"]
    
    F1 --> G1["Android Builds"]
    F1 --> G2["Linux Builds"]
    F1 --> G3["Windows Builds"]
    
    G1 --> H1["ARMv7"]
    G1 --> H2["ARMv8"]
    
    G2 --> I1["ARMv7"]
    G2 --> I2["ARMv8"]
    G2 --> I3["MIPS"]
    G2 --> I4["x64 (GCC)"]
    G2 --> I5["x64 (Clang)"]
    
    G3 --> J1["x86 (VS2017)"]
    G3 --> J2["x86 (VS2019)"]
    G3 --> J3["x64 (VS2017)"]
    G3 --> J4["x64 (VS2019)"]
    
    F2 --> K1["TIM-VX (x64)"]
    F2 --> K2["TIM-VX (AArch64)"]
    
    F3 --> L1["Model Conversion Tool"]
    F3 --> L2["Quantization Tool"]
```

Sources: [.github/workflows/build-and-test.yml:3-16](), [.github/workflows/codeql-analysis.yml:8-17](), [.github/workflows/code-format.yml:3]()

## Build and Test Workflow

The primary workflow is defined in `build-and-test.yml`, which handles building Tengine across various platforms and architectures. This workflow is triggered on pushes to the `tengine-lite` branch and on pull requests targeting this branch, excluding documentation changes.

### Supported Platforms and Architectures

| Platform | Architectures | Compiler/Toolchain | Job Name |
|----------|---------------|-------------------|----------|
| Android | ARMv7 | NDK | android-armv7-cpu |
| Android | ARMv8 | NDK | android-armv8-cpu |
| Linux | ARMv7 | GCC | linux-armv7-cpu-gcc |
| Linux | ARMv8 | GCC | linux-armv8-cpu-gcc |
| Linux | MIPS64el | GCC | linux-gcc-mipsisa64r6el |
| Linux | x64 | GCC | linux-x64-cpu-gcc |
| Linux | x64 | Clang | linux-x64-cpu-clang |
| Windows | x86 | VS2017 | windows-x86-cpu-vs2017 |
| Windows | x86 | VS2019 | windows-x86-cpu-vs2019 |
| Windows | x64 | VS2017 | windows-x64-cpu-vs2017 |
| Windows | x64 | VS2019 | windows-x64-cpu-vs2019 |

Sources: [.github/workflows/build-and-test.yml:19-188]()

### Hardware Backend-Specific Builds

The workflow includes specialized jobs for building with hardware acceleration backends:

| Backend | Platform | Job Name |
|---------|----------|----------|
| TIM-VX | Linux x64 | linux-x64-timvx-gcc |
| TIM-VX | Linux AArch64 | linux-aarch64-timvx-gcc |

Sources: [.github/workflows/build-and-test.yml:191-231]()

### Tool Builds

Dedicated jobs build the conversion and quantization tools:

| Tool | Job Name |
|------|----------|
| Model Conversion | linux-x64-cpu-tools-convert |
| Quantization | linux-x64-cpu-tools-quant |

Sources: [.github/workflows/build-and-test.yml:265-289]()

## Build Process

Each build job follows a similar pattern, with platform-specific configuration and dependencies:

```mermaid
sequenceDiagram
    participant G as "GitHub Actions Runner"
    participant C as "Checkout Action"
    participant D as "Dependencies"
    participant CM as "CMake Configure"
    participant B as "Build Process"
    
    G->>C: Checkout repository
    alt Platform-specific dependencies
        G->>D: Install toolchain (e.g., ARM GCC)
        G->>D: Setup QEMU (for ARM/MIPS)
        G->>D: Install libraries (OpenCV, Protobuf)
        G->>D: Setup TIM-VX dependencies
    end
    G->>CM: Configure with CMake (platform flags)
    G->>B: Build with specified parallelism
    Note over B: Default is 2 parallel jobs (j2)
```

Sources: [.github/workflows/build-and-test.yml:19-289]()

## Platform-Specific Build Configurations

### Cross-Compilation Setup

For ARM and MIPS architectures, the workflow uses QEMU for emulation and installs appropriate cross-compilers:

```mermaid
flowchart TD
    A["linux-armv7/armv8/mips Build"] --> B{"Cache QEMU?"}
    B -- "No cache hit" --> C["Clone QEMU repository"]
    C --> D["Configure and build QEMU"]
    D --> E["Install to workspace"]
    B -- "Cache hit" --> F["Use cached QEMU"]
    E --> G["Install cross-compiler"]
    F --> G
    G --> H["CMake with toolchain file"]
    H --> I["Build project"]
```

Sources: [.github/workflows/build-and-test.yml:44-106](), [.github/workflows/build-and-test.yml:116-144]()

### TIM-VX Backend Setup

For TIM-VX backend builds, the workflow clones the TIM-VX repository and sets up the necessary libraries:

```mermaid
flowchart TD
    A["TIM-VX Build"] --> B["Clone TIM-VX repository"]
    B --> C["Copy include files to Tengine"]
    C --> D["Copy library files to Tengine"]
    D --> E["Copy source files to device/tim-vx"]
    E --> F["Configure CMake with TIM-VX flag"]
    F --> G["Build project"]
```

Sources: [.github/workflows/build-and-test.yml:191-231]()

## Code Quality Workflows

### CodeQL Analysis

The CodeQL workflow analyzes the C++ code for security vulnerabilities and code quality issues:

```mermaid
flowchart LR
    A["CodeQL Workflow"] --> B["Checkout repository"]
    B --> C["Initialize CodeQL"]
    C --> D["Autobuild project"]
    D --> E["Perform static analysis"]
    E --> F["Upload results to GitHub"]
```

Sources: [.github/workflows/codeql-analysis.yml:20-77]()

### Code Formatting

The code format workflow ensures consistent code styling across the codebase:

```mermaid
flowchart LR
    A["Code Format Workflow"] --> B["Checkout repository"]
    B --> C["Install clang-format-12"]
    C --> D["Run formatting script"]
    D --> E["Auto-commit formatting changes"]
```

Sources: [.github/workflows/code-format.yml:6-22]()

## Build Flags and Configuration Options

The CI/CD pipeline uses various CMake flags to enable or disable specific features based on the build target:

| Flag | Purpose | Used In |
|------|---------|---------|
| DTENGINE_BUILD_TESTS | Enable test suite building | linux-armv7-cpu-gcc, linux-armv8-cpu-gcc, linux-x64-cpu-clang, linux-aarch64-timvx-gcc |
| DTENGINE_ENABLE_TIM_VX | Enable TIM-VX backend | linux-x64-timvx-gcc, linux-aarch64-timvx-gcc |
| DTENGINE_BUILD_EXAMPLES | Control example building | Disabled in many builds to speed up CI |
| DTENGINE_OPENMP | Control OpenMP support | Disabled in Windows VS2017 builds |
| DTENGINE_BUILD_CONVERT_TOOL | Enable model conversion tools | linux-x64-cpu-tools-convert |
| DTENGINE_BUILD_QUANT_TOOL | Enable quantization tools | linux-x64-cpu-tools-quant |

Sources: [.github/workflows/build-and-test.yml:69](), [.github/workflows/build-and-test.yml:104](), [.github/workflows/build-and-test.yml:142](), [.github/workflows/build-and-test.yml:154](), [.github/workflows/build-and-test.yml:165](), [.github/workflows/build-and-test.yml:176](), [.github/workflows/build-and-test.yml:187](), [.github/workflows/build-and-test.yml:212](), [.github/workflows/build-and-test.yml:229](), [.github/workflows/build-and-test.yml:260](), [.github/workflows/build-and-test.yml:274](), [.github/workflows/build-and-test.yml:287]()

## Workflow Execution Flow

The following diagram illustrates the execution flow for a pull request to the `tengine-lite` branch:

```mermaid
sequenceDiagram
    actor D as "Developer"
    participant G as "GitHub"
    participant A as "GitHub Actions"
    participant R as "Repository"
    
    D->>G: Create Pull Request
    G->>A: Trigger CI Workflows
    
    par Build and Test
        A->>R: Checkout code
        A->>A: Run build-and-test workflow
        A->>G: Report build status
    and CodeQL Analysis
        A->>R: Checkout code
        A->>A: Initialize CodeQL
        A->>A: Build and analyze
        A->>G: Report analysis results
    and Code Format
        A->>R: Checkout code
        A->>A: Run formatting check
        A->>A: Auto-commit format fixes
        A->>G: Report formatting status
    end
    
    G->>D: Display workflow results
    alt All checks pass
        D->>G: Ready for review
    else Any check fails
        D->>R: Fix issues
        D->>G: Update Pull Request
        G->>A: Re-trigger workflows
    end
```

Sources: [.github/workflows/build-and-test.yml:3-16](), [.github/workflows/codeql-analysis.yml:8-17](), [.github/workflows/code-format.yml:3]()

## Path-Ignore Configuration

The CI workflows are configured to ignore certain file changes to avoid unnecessary builds:

| Workflow | Ignored Paths |
|----------|---------------|
| build-and-test | doc/*, README.md, README_EN.md |
| codeql-analysis | *.md |
| code-format | None (runs on all changes) |

Sources: [.github/workflows/build-and-test.yml:6-10](), [.github/workflows/codeql-analysis.yml:11](), [.github/workflows/code-format.yml:3]()

## CI/CD and Development Workflow Integration

The CI/CD pipeline integrates with the development workflow as follows:

1. **Pull Request Validation**:
   - When a PR is created, all workflows run to validate the changes
   - Failed checks block merging to maintain code quality
   - Code formatting issues are automatically fixed

2. **Branch Protection**:
   - The `tengine-lite` branch is protected to require passing CI checks
   - This ensures that only code that builds correctly on all platforms is merged

3. **Scheduled Runs**:
   - The CodeQL analysis also runs weekly (Thursday at 20:00 UTC) to catch newly discovered vulnerabilities

Sources: [.github/workflows/codeql-analysis.yml:16-17]()

## Resource Optimization

To optimize CI resources and execution time, various strategies are employed:

1. **Parallelism Control**: Most build jobs use `-j 2` to limit parallel compilation
2. **Caching**: QEMU installations are cached to speed up cross-compilation setups
3. **Previous Run Cancellation**: Some jobs use the cancel-workflow-action to stop redundant builds
4. **Selective Testing**: Some builds disable examples or tests to reduce build time

Sources: [.github/workflows/build-and-test.yml:26](), [.github/workflows/build-and-test.yml:44-48](), [.github/workflows/build-and-test.yml:112-113]()

## Special Build Environments

Most jobs run on standard GitHub-hosted runners, but there is one exception:

| Job | Runner | Purpose |
|-----|--------|---------|
| linux-aarch64-timvx-gcc | vim3 | Tests on actual AArch64 hardware with TIM-VX |

This custom runner allows testing on real hardware with the TIM-VX backend, providing more accurate validation than emulated environments.

Sources: [.github/workflows/build-and-test.yml:218]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/README.md](benchmark/README.md)
- [doc/docs_en/benchmark/benchmark_tools.md](doc/docs_en/benchmark/benchmark_tools.md)
- [doc/docs_zh/benchmark/benchmark_tools.md](doc/docs_zh/benchmark/benchmark_tools.md)
- [doc/docs_zh/user_guides/visual_tool.md](doc/docs_zh/user_guides/visual_tool.md)
- [examples/common/tengine_operations.h](examples/common/tengine_operations.h)
- [examples/tm_efficientdet_uint8.c](examples/tm_efficientdet_uint8.c)
- [examples/tm_mobilefacenet.cpp](examples/tm_mobilefacenet.cpp)
- [examples/tm_mobilefacenet_uint8.cpp](examples/tm_mobilefacenet_uint8.cpp)
- [examples/tm_openpose.cpp](examples/tm_openpose.cpp)
- [examples/tm_yolov5.cpp](examples/tm_yolov5.cpp)

</details>



## Purpose and Scope

The benchmarking system in Tengine provides a standardized way to evaluate the performance of neural network models across different hardware platforms. It focuses specifically on measuring inference speed, allowing developers to compare model execution times across different hardware configurations, threading options, and precision modes. This information is essential for optimizing deployments in resource-constrained edge devices.

This page covers the official benchmarking tools provided with Tengine, how to use them, and how to interpret their results. For information about model quantization which can significantly impact benchmarking results, see the [Quantization](#4) page.

## Overview of the Benchmarking Process

The Tengine benchmarking process typically follows this workflow:

```mermaid
flowchart TD
    A["Original Model\n(ONNX, Caffe, TF, etc.)"] --> B["Convert to Benchmark .tmfile\nwith TM_FOR_BENCHMARK=1"]
    B --> C["tm_benchmark Tool"]
    D["Hardware Settings\n(threads, affinity, precision)"] --> C
    C --> E["Performance Metrics Report\n(min/max/avg execution times)"]
```

Sources: [benchmark/README.md:3-23](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

## Preparing Models for Benchmarking

While complete model files (with weights) can be used for benchmarking, Tengine provides a way to create specialized benchmark-only model files that contain just the network structure without parameters. These files are smaller and faster to transfer, making them ideal for benchmarking purposes.

To create benchmark-specific model files:

1. Set the environment variable before model conversion:
   ```bash
   export TM_FOR_BENCHMARK=1
   ```

2. Use the Tengine conversion tools to create a benchmark .tmfile:
   ```bash
   ./convert_tm_tool -f caffe -p mobilenet_v1.prototxt -m mobilenet_v1.caffemodel -o mobilenet_v1_benchmark.tmfile
   ```

Several pre-converted benchmark models are available in the `benchmark/models` directory for immediate testing.

Sources: [benchmark/README.md:3-21](https://github.com/OAID/Tengine/blob/main/benchmark/README.md), [doc/docs_en/benchmark/benchmark_tools.md:1-21](https://github.com/OAID/Tengine/blob/main/doc/docs_en/benchmark/benchmark_tools.md)

## The tm_benchmark Tool

The main benchmarking tool in Tengine is `tm_benchmark`, which is compiled as part of the Tengine build process and located at `build/install/bin/tm_benchmark`.

### Architecture of the Benchmark Tool

```mermaid
flowchart TD
    A["tm_benchmark"] --> B["Create Graph from .tmfile"]
    B --> C["Set Hardware Options\n(threads, affinity, precision)"]
    C --> D["Prerun Graph"]
    D --> E["Run Inference Loop\n(repeat_count times)"]
    E --> F["Measure Min/Max/Avg\nExecution Times"]
    F --> G["Report Performance Metrics"]
```

Sources: [benchmark/README.md:25-47](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

### Command Line Options

| Option | Description |
|--------|-------------|
| `-h` | Display help information |
| `-r repeat_count` | Number of times to repeat inference (default: 1) |
| `-t thread_count` | Number of threads to use (default: 1) |
| `-p cpu_affinity` | CPU affinity setting (0:auto, 1:big, 2:middle, 3:little) |
| `-s net` | Select specific network to benchmark |

Sources: [benchmark/README.md:42-47](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

### Example Usage

```bash
# Run with 5 repeats, 4 threads, on big cores
./tm_benchmark -r 5 -t 4 -p 1
```

Sources: [benchmark/README.md:49-56](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

## Example Output and Interpretation

The benchmark tool outputs the following information:
- Tengine library version
- Configuration settings (loop count, thread count, CPU affinity)
- For each model:
  - Minimum execution time (ms)
  - Maximum execution time (ms)
  - Average execution time (ms)

Example output:

```
loop_counts = 5
num_threads = 4
power       = 1
tengine-lite library version: 1.0-dev
     squeezenet_v1.1  min =   22.10 ms   max =   22.33 ms   avg =   22.24 ms
         mobilenetv1  min =   32.07 ms   max =   32.68 ms   avg =   32.49 ms
         mobilenetv2  min =   40.16 ms   max =   40.59 ms   avg =   40.32 ms
...
```

Sources: [benchmark/README.md:180-198](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

## Performance Optimization Factors

### Thread Count

Thread count controls how many CPU threads are used for parallel computation. It can be set with the `-t` option. Increasing thread count often improves performance until it matches the number of available CPU cores:

```mermaid
flowchart LR
    A["Single Thread"] --> B["Multiple Threads"]
    B --> C["Optimal Thread Count\n(matches hardware cores)"]
    
    subgraph "Performance Improvement"
    direction LR
    D["Lower Latency"] --- E["Higher Throughput"]
    end
```

Sources: [benchmark/README.md:90-110](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

### CPU Affinity

CPU affinity controls which CPU cores are used for execution. This is especially important for heterogeneous architectures like big.LITTLE:

- `0`: Auto selection (system decides)
- `1`: Use big cores (high performance, higher power)
- `2`: Use middle cores (when available)
- `3`: Use little cores (power efficient, lower performance)

Sources: [benchmark/README.md:199-241](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

### Precision Modes

Tengine supports different precision modes for inference:

- `FP32`: Full precision floating point (default)
- `UINT8`: 8-bit quantized integers (higher performance, some accuracy loss)

When benchmarking quantized models, the precision mode should be set accordingly in the application code using the `opt.precision` parameter:

```c
opt.precision = TENGINE_MODE_UINT8;
```

Sources: [examples/tm_mobilefacenet_uint8.cpp:50-55](https://github.com/OAID/Tengine/blob/main/examples/tm_mobilefacenet_uint8.cpp), [examples/tm_efficientdet_uint8.c:236-238](https://github.com/OAID/Tengine/blob/main/examples/tm_efficientdet_uint8.c)

## Benchmarking Results Analysis

### Impact of Hardware Configuration

The table below shows how performance varies across different hardware platforms for the same model (MobileNetV1):

| Platform | CPU Configuration | 1 Thread | Max Threads |
|----------|------------------|----------|-------------|
| Khadas VIM3 | Cortex-A73 2.2GHz x 4 + A53 1.8GHz x 2 | 104.26 ms | 32.49 ms (4 threads) |
| Raspberry Pi 4B | Cortex-A72 1.5GHz x 4 | 126.30 ms | 54.84 ms (4 threads) |
| Raspberry Pi 3B | Cortex-A53 1.2GHz x 4 | 364.92 ms | 123.29 ms (4 threads) |
| Loongson-3A4000 | 1.8GHz x 4 | 180.75 ms | 61.13 ms (4 threads) |

Sources: [benchmark/README.md:154-198](https://github.com/OAID/Tengine/blob/main/benchmark/README.md), [benchmark/README.md:316-358](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

### Comparing Model Architectures

Different model architectures have different computational characteristics. The benchmark tool tests a variety of common models to provide a comprehensive performance profile:

| Model | Description | Typical Use Case |
|-------|-------------|------------------|
| squeezenet_v1.1 | Small model with fire modules | Resource-constrained classification |
| mobilenetv1/v2/v3 | Efficient models using depthwise convolutions | Mobile vision applications |
| shufflenetv2 | Uses channel shuffle operations | Mobile vision applications |
| resnet18/50 | Residual networks of different depths | Higher accuracy classification |
| googlenet, inceptionv3 | Networks with inception modules | High-accuracy classification |
| vgg16 | Large model with many parameters | High-accuracy classification |
| mssd, retinaface, yolov3_tiny | Object detection models | Localization and detection |
| mobilefacenets | Face recognition model | Face identification/verification |

Sources: [benchmark/README.md:65-89](https://github.com/OAID/Tengine/blob/main/benchmark/README.md)

## Implementing Custom Benchmarking

You can implement custom benchmarking in your applications using the same approach as the benchmark tool. Here's a typical pattern:

```c
// Measure inference time
double min_time = DBL_MAX;
double max_time = -DBL_MAX;
double total_time = 0.;

for (int i = 0; i < repeat_count; i++)
{
    double start = get_current_time();
    if (run_graph(graph, 1) < 0)
    {
        fprintf(stderr, "Run graph failed\n");
        return -1;
    }
    double end = get_current_time();
    double cur = end - start;
    total_time += cur;
    min_time = std::min(min_time, cur);
    max_time = std::max(max_time, cur);
}

fprintf(stderr, "Repeat %d times, thread %d, avg time %.2f ms, max_time %.2f ms, min_time %.2f ms\n",
        repeat_count, num_thread, total_time / repeat_count, max_time, min_time);
```

Sources: [examples/tm_yolov5.cpp:385-404](https://github.com/OAID/Tengine/blob/main/examples/tm_yolov5.cpp), [examples/tm_openpose.cpp:225-245](https://github.com/OAID/Tengine/blob/main/examples/tm_openpose.cpp)

## Benchmarking Integration in the CI/CD Pipeline

Tengine incorporates benchmarking into its continuous integration and delivery pipeline to ensure performance regressions are caught early. The process typically includes:

```mermaid
flowchart TD
    A["Code Changes"] --> B["Automated Build"]
    B --> C["Functional Tests"]
    C --> D["Performance Benchmarks"]
    D --> E["Compare with Baseline"]
    E -->|Performance Regression| F["Alert Developers"]
    E -->|Performance Acceptable| G["Approve Changes"]
```

Sources: Based on the architecture diagram provided in the input.

## Conclusion

The Tengine benchmarking system provides developers with a standardized way to measure and compare neural network inference performance across different hardware platforms, threading configurations, and precision modes. By understanding these benchmarking tools and results, developers can make informed decisions about model selection, optimization, and deployment for their specific use cases.