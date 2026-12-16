<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · page 1 Overview · fetched 2026-11-17 -->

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

