<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/ncnn · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/faq.en.md](docs/faq.en.md)
- [docs/faq.md](docs/faq.md)
- [docs/how-to-build/how-to-build.md](docs/how-to-build/how-to-build.md)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md](docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.h](src/net.h)
- [src/platform.h.in](src/platform.h.in)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



![ncnn](https://raw.githubusercontent.com/Tencent/ncnn/master/images/256-ncnn.png)

ncnn is a high-performance neural network inference framework optimized for mobile platforms and edge devices. Developed by Tencent, it is designed with a "mobile-first" philosophy, providing a complete pipeline from model conversion to high-speed deployment without third-party dependencies [README.md:9-11](). It runs faster than many other open-source frameworks on mobile CPUs by leveraging architecture-specific SIMD optimizations and Vulkan GPU acceleration [README.md:12,18]().

This page provides a high-level overview of ncnn's architecture, core components, and design philosophy. For detailed information on specific subsystems, see:
- [Platform Support and Build System](#1.1) — Platform matrix and CMake build configuration.
- [Getting Started Guide](#1.2) — Quick start for compilation and basic inference.
- [Core Runtime Architecture](#2) — Detailed look at the `Net` class and inference pipeline.
- [GPU and Vulkan System](#3) — Vulkan-based GPU acceleration and memory management.
- [CPU Layer Implementations](#4) — Architecture-specific CPU optimizations.
- [Model Conversion and Optimization](#6) — PNNX and legacy model converters.

---

## Design Principles

ncnn is built on several key principles that distinguish it from other inference frameworks:

*   **Zero Dependencies**: ncnn has no required third-party dependencies for core functionality [README.md:11](). Features like Vulkan, OpenMP, and Protobuf are optional [CMakeLists.txt:63,81]().
*   **Mobile-First**: Every design decision considers mobile constraints, including limited memory, heterogeneous CPU architectures (ARM big.LITTLE), and thermal throttling [README.md:10,16]().
*   **Cross-Platform**: A single codebase supports over 20 platforms and multiple CPU architectures (x86, ARM, RISC-V, MIPS, LoongArch, PowerPC) through a robust CMake-based build system [docs/how-to-build/how-to-build.md:9-36]().
*   **Progressive Optimization**: Layers implement a hierarchy of optimizations, from scalar C++ fallbacks to SIMD variants (NEON, SSE, AVX, AVX-512, RVV) and Vulkan GPU compute shaders [src/platform.h.in:25-60]().
*   **Flexible Precision**: Native support for FP32, FP16, BF16, and INT8 inference with per-layer precision control via the `Option` class [src/CMakeLists.txt:91-93]().
*   **Modern Conversion Pipeline**: Primary model conversion through **PNNX** (PyTorch Neural Network eXchange), providing graph optimization and operator fusion [README.md:52-55]().

**Sources**: [README.md:9-21](), [src/platform.h.in:1-65](), [CMakeLists.txt:61-94](), [src/CMakeLists.txt:17-45]()

---

## System Architecture

The following diagram shows ncnn's overall system architecture and the relationships between major subsystems:

### High-Level Architecture
```mermaid
graph TB
    subgraph "Model_Conversion"
        PyTorchModel["PyTorch_Models"]
        ONNXModel["ONNX_Models"]
        PNNX["PNNX_Converter"]
        LegacyConv["Legacy_Converters<br/>onnx2ncnn,_caffe2ncnn"]
        ParamBin["Model_Files<br/>.param_+_.bin"]
        ncnnoptimize["ncnnoptimize<br/>Layer_fusion"]
    end
    
    subgraph "Application_Layer"
        App["User_Application"]
        CppAPI["C++_API<br/>Net,_Extractor,_Mat"]
        CAPI["C_API<br/>src/c_api.cpp"]
        PyAPI["Python_API"]
    end
    
    subgraph "Core_Runtime"
        Net["Net_Class<br/>src/net.h:27"]
        Extractor["Extractor_Class<br/>src/net.h:167"]
        Option["Option_Struct<br/>src/option.cpp"]
        LayerRegistry["layer_registry[]<br/>src/layer_registry.h.in"]
        CreateLayer["create_layer()<br/>src/layer.cpp:159"]
    end
    
    subgraph "Layer_Execution"
        Layer["Layer_base<br/>src/layer.h"]
        CPULayer["CPU_Layers<br/>src/layer/"]
        VulkanLayer["Vulkan_Layers<br/>src/layer/vulkan/"]
    end
    
    subgraph "Data_&_Memory"
        Mat["Mat<br/>src/mat.h"]
        VkMat["VkMat<br/>src/gpu.h"]
        PoolAlloc["PoolAllocator<br/>src/c_api.cpp:48"]
    end
    
    PyTorchModel --> PNNX
    ONNXModel --> PNNX
    PNNX --> ParamBin
    LegacyConv --> ParamBin
    ParamBin --> ncnnoptimize
    
    ParamBin --> Net
    App --> CppAPI
    App --> CAPI
    App --> PyAPI
    CppAPI --> Net
    CAPI --> Net
    
    Net --> Option
    Net --> Extractor
    Extractor --> CreateLayer
    CreateLayer --> LayerRegistry
    LayerRegistry --> Layer
    Layer --> CPULayer
    Layer --> VulkanLayer
    
    CPULayer --> Mat
    CPULayer --> PoolAlloc
    VulkanLayer --> VkMat
```

**Architecture Overview**: 
Models are converted into `.param` (network structure) and `.bin` (weights) files. The `Net` class [src/net.h:27]() loads these files and manages the network structure. Inference is performed via an `Extractor` [src/net.h:167](), which executes layers by looking up the `layer_registry` [src/layer_registry.h.in](). Layers operate on `Mat` tensors for CPU or `VkMat` for GPU, using specialized allocators like `PoolAllocator` [src/c_api.cpp:48]() to minimize memory overhead.

**Sources**: [src/net.h:27-220](), [src/CMakeLists.txt:17-45](), [src/c_api.cpp:48-69](), [src/platform.h.in:7-22]()

---

## Core Components and Code Entities

This diagram bridges the conceptual space to concrete code entities within the ncnn repository:

### Code Entity Mapping
```mermaid
graph LR
    subgraph "Network_Management"
        NetClass["Net<br/>src/net.h:27"]
        load_param["load_param()<br/>src/net.h:60"]
        load_model["load_model()<br/>src/net.h:65"]
        Blob["Blob<br/>src/blob.h"]
    end
    
    subgraph "Inference_Session"
        ExtractorClass["Extractor<br/>src/net.h:167"]
        input_fn["input()<br/>src/net.h:203"]
        extract_fn["extract()<br/>src/net.h:209"]
    end
    
    subgraph "Computation"
        LayerBase["Layer<br/>src/layer.h"]
        MatClass["Mat<br/>src/mat.h"]
        OptionClass["Option<br/>src/net.h:37"]
    end
    
    subgraph "Infrastructure"
        CpuInfo["cpu.cpp<br/>src/cpu.cpp"]
        AllocatorBase["Allocator<br/>src/c_api.cpp:22"]
        VkCompute["VkCompute<br/>src/net.h:22"]
    end
    
    NetClass --> load_param
    NetClass --> load_model
    NetClass --> ExtractorClass
    ExtractorClass --> input_fn
    ExtractorClass --> extract_fn
    extract_fn --> LayerBase
    LayerBase --> MatClass
    LayerBase --> OptionClass
    MatClass --> AllocatorBase
    LayerBase --> VkCompute
    LayerBase --> CpuInfo
```

**Component Details**:
*   **Net**: The primary class for model loading and management [src/net.h:27](). It parses network structure and manages the lifecycle of `Layer` and `Blob` objects.
*   **Extractor**: A session-level object created from `Net` [src/net.h:131,167](). It provides the `input()` and `extract()` methods for inference and manages intermediate feature maps.
*   **Mat**: The fundamental CPU tensor structure [src/mat.h](). It supports various pixel formats and element packing (1/4/8) for SIMD efficiency [src/c_api.h:115,124-128]().
*   **Layer**: The base class for all neural network operations [src/layer.h](). Each layer type (e.g., `Convolution`, `ReLU`) inherits from this and implements forward logic [src/layer.cpp:64,80]().
*   **Option**: A centralized configuration struct [src/net.h:37]() that controls thread counts, precision modes, and memory allocation strategies [src/c_api.cpp:142-160]().

**Sources**: [src/net.h:27-220](), [src/c_api.cpp:142-160](), [src/platform.h.in:7-60](), [src/CMakeLists.txt:17-45]()

---

## Inference Execution Flow

The inference process follows a streamlined pipeline from model loading to result extraction:

1.  **Initialization**: The user creates a `Net` instance and configures it via the `opt` member [src/net.h:31,37]().
2.  **Loading**: Network structure is loaded via `load_param()` [src/net.h:60]() and weights via `load_model()` [src/net.h:65]().
3.  **Extraction**: An `Extractor` is created [src/net.h:131](). Input data is provided as a `Mat` [src/net.h:203]().
4.  **Forward Pass**: When `extract()` is called [src/net.h:209](), ncnn executes the required layers in dependency order.
5.  **Optimization**: During execution, ncnn uses runtime CPU detection [src/cpu.cpp:182-246]() to dispatch to the most efficient SIMD implementation (e.g., NEON on ARM or AVX2 on x86).
6.  **Memory Management**: Activation tensors are managed by specialized allocators like `PoolAllocator` [src/c_api.cpp:48]() to minimize fragmentation and allocation overhead.

**Sources**: [src/net.h:27-220](), [src/cpu.cpp:182-246](), [src/c_api.cpp:48-139]()

---

## Platform Support and Build System

ncnn supports an extensive matrix of platforms and architectures. The build system is powered by CMake and provides toolchain files for easy cross-compilation to mobile and embedded targets.

*   **Operating Systems**: Android, iOS, HarmonyOS, Linux, Windows, macOS, WebAssembly [README.md:72-237]().
*   **Architectures**: ARM (v7, v8), x86 (SSE, AVX), RISC-V (RVV), MIPS (MSA), LoongArch (LSX), PowerPC (VSX) [src/platform.h.in:27-57]().
*   **Build System**: CMake-based with specific options for library size reduction (e.g., `NCNN_DISABLE_RTTI`, `NCNN_DISABLE_EXCEPTION`) [CMakeLists.txt:61-101]().

For detailed build instructions and platform-specific notes, see [Platform Support and Build System](#1.1).

**Sources**: [README.md:60-488](), [CMakeLists.txt:1-110](), [docs/how-to-build/how-to-build.md:1-37]()

---

## APIs and Integration

ncnn provides multiple programming interfaces to suit different development environments:

*   **C++ API**: The primary, full-featured interface [src/net.h:27]().
*   **C API**: A wrapper for integration with C projects or languages with FFI support [src/c_api.h:1-130]().
*   **Python API**: Bindings for easy prototyping and use in Python environments [CMakeLists.txt:90]().

For a quick start on integrating ncnn into your project, see the [Getting Started Guide](#1.2).

**Sources**: [src/net.h:27-220](), [src/c_api.h:1-130](), [src/c_api.cpp:6-31]()

---

