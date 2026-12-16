# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JP.md](README_JP.md)
- [README_TW.md](README_TW.md)
- [apps/Android/Mnn3dAvatar/README.md](apps/Android/Mnn3dAvatar/README.md)
- [apps/Android/Mnn3dAvatar/README_CN.md](apps/Android/Mnn3dAvatar/README_CN.md)
- [apps/Android/MnnLlmChat/README_TW.md](apps/Android/MnnLlmChat/README_TW.md)
- [apps/Android/MnnLlmChat/app/src/main/res/values-zh-rCN/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values-zh-rCN/strings.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values-zh-rTW/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values-zh-rTW/strings.xml)
- [apps/Android/MnnTaoAvatar/README.md](apps/Android/MnnTaoAvatar/README.md)
- [apps/Android/MnnTaoAvatar/README_CN.md](apps/Android/MnnTaoAvatar/README_CN.md)
- [apps/Android/MnnTaoAvatar/app/src/main/res/values/strings.xml](apps/Android/MnnTaoAvatar/app/src/main/res/values/strings.xml)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)

</details>



This document provides a high-level introduction to MNN (Mobile Neural Network), a lightweight deep learning framework designed for efficient on-device inference and training. It covers the framework's purpose, ecosystem components, and key applications including the specialized LLM and Diffusion runtimes.

For detailed architecture information, see [Architecture Overview](#1.3). For specific features and capabilities, see [Key Features and Capabilities](#1.1). For build instructions and quick start, see [Getting Started](#1.2).

## What is MNN

MNN is a production-grade deep learning inference and training engine optimized for deployment on mobile devices, embedded systems, servers, and personal computers. Developed by Alibaba Group, MNN has been integrated into over 30 production applications including Taobao, Tmall, Youku, and DingTalk, covering more than 70 usage scenarios such as live broadcast, short video processing, search recommendation, interactive marketing, equity distribution, and security risk control.

The framework operates under an Apache 2.0 license and has been published in two major academic conferences: MLSys 2020 (focusing on mobile inference optimization) and OSDI 2022 (as part of the Walle device-cloud collaborative ML system).

**Sources:** [README.md:68-90]()

## Core Purpose and Design Philosophy

MNN addresses three fundamental requirements for on-device deep learning:

1. **Minimal Footprint**: The core inference library (CPU + GPU) is approximately 800KB on Android (armv7a with `c++_shared`) and 12MB on iOS (armv7+arm64 static library). The `MNN_BUILD_MINI` build option can further reduce size by about 25% for models with fixed input sizes.  

2. **Cross-Platform Universality**: A single codebase supports iOS 8.0+, Android 4.3+, Windows, Linux, and embedded POSIX-like devices. It supports major model formats including TensorFlow, Caffe, ONNX, TorchScript, and TFLite.

3. **Production Performance**: Assembly-optimized kernels for ARM and x86 architectures achieve near-peak compute utilization. Fast algorithms include Winograd convolution, Strassen matrix multiplication, and specialized low-precision kernels (int4/int8/fp16/bf16).

**Sources:** [README.md:100-120]()

## System Architecture

The diagram below depicts the high-level architecture of MNN, showing critical components with their corresponding code entities. This bridges the conceptual layers with concrete modules and files.

```mermaid
graph TB
    style arch fill:none,stroke-width:0

    subgraph "Model Conversion Layer"
        TFConverter["tensorflow2MNNNet<br/>(tools/converter/source/tf)"]
        OnnxConverter["onnx2MNNNet<br/>(tools/converter/source/onnx)"]
        CaffeConverter["caffe2MNNNet<br/>(tools/converter/source/caffe)"]
        TorchConverter["torchscripts2MNNNet<br/>(tools/converter/source/torch)"]
        TFLiteConverter["tflite2MNNNet<br/>(tools/converter/source/tflite)"]
    end

    subgraph "Intermediate Representation"
        NetT["NetT (FlatBuffer IR)<br/>(schema/default/MNN.fbs)"]
        MNNModel[".mnn Model File"]
    end

    subgraph "Graph Optimization"
        TemplateMerge["TemplateMerge<br/>(tools/converter/source/optimizer)"]
        PostConverter["PostConverter"]
        GraphOptimize["Graph Optimization Passes"]
    end

    subgraph "Frontend Runtime API"
        Interpreter["Interpreter<br/>(include/MNN/Interpreter.hpp)"]
        Module["Module / Express API<br/>(express/)"]
    end

    subgraph "Execution Backends"
        CPUBackend["CPUBackend<br/>(source/backend/cpu)"]
        MetalBackend["MetalBackend<br/>(source/backend/metal)"]
        OpenCLBackend["OpenCLBackend<br/>(source/backend/opencl)"]
        VulkanBackend["VulkanBackend<br/>(source/backend/vulkan)"]
        CoreMLBackend["CoreMLBackend<br/>(source/backend/coreml)"]
        QNNBackend["QNNBackend<br/>(source/backend/qnn)"]
        CUDABackend["CUDABackend<br/>(source/backend/cuda)"]
    end

    subgraph "Special Runtimes"
        LlmEngine["Llm Engine<br/>(transformers/llm/engine/llm.cpp)"]
        DiffusionEngine["Diffusion Engine<br/>(transformers/diffusion/)"]
    end

    subgraph "Language Bindings"
        PyMNN["PyMNN (Python API)"]
        JNI["Java / Android JNI Interface"]
        SwiftBridge["Swift Bridge for iOS"]
    end

    TFConverter --> NetT
    OnnxConverter --> NetT
    CaffeConverter --> NetT
    TorchConverter --> NetT
    TFLiteConverter --> NetT

    NetT --> TemplateMerge
    TemplateMerge --> PostConverter
    PostConverter --> GraphOptimize
    GraphOptimize --> MNNModel

    MNNModel --> Interpreter
    MNNModel --> Module

    Interpreter --> CPUBackend
    Interpreter --> MetalBackend
    Interpreter --> OpenCLBackend
    Interpreter --> VulkanBackend
    Interpreter --> CoreMLBackend
    Interpreter --> QNNBackend
    Interpreter --> CUDABackend

    Module --> CPUBackend
    Module --> MetalBackend
    Module --> OpenCLBackend

    Module --> LlmEngine
    Module --> DiffusionEngine

    Interpreter --> PyMNN
    Module --> PyMNN
    Interpreter --> JNI
    Module --> JNI
    Interpreter --> SwiftBridge
    Module --> SwiftBridge
```

**Sources:** [README.md:75](), [README_CN.md:18](), [README_JP.md:27]()

### Architecture Components

| Layer                 | Component                          | Purpose                                           | Key Code Location                         |
|-----------------------|----------------------------------|-------------------------------------------------|------------------------------------------|
| Model Import          | Framework Converters              | Convert TensorFlow, ONNX, Caffe, TorchScript, TFLite models into MNN format | `tools/converter/source/`                |
| Intermediate Represent.| FlatBuffer IR (NetT) / .mnn file | Platform-independent graph representation        | `schema/default/MNN.fbs`                 |
| Graph Optimization     | TemplateMerge, PostConverter, GraphOptimize | Graph fusion, operator merging and layout optimizations | `tools/converter/source/optimizer/`     |
| Frontend Runtime APIs  | Interpreter (Static Graphs)       | Static graph model execution                      | `include/MNN/Interpreter.hpp`            |
|                       | Module / Express API              | Dynamic graph computation with control flow      | `express/`                              |
| Execution Backends     | CPUBackend, MetalBackend, OpenCLBackend, VulkanBackend, CoreMLBackend, QNNBackend, CUDABackend | Hardware specific computation engines          | `source/backend/`                        |
| Specialized Runtimes   | Llm Engine, Diffusion Engine     | Large language model and stable diffusion runtimes | `transformers/llm/engine/`, `transformers/diffusion/` |
| Language Bindings      | PyMNN, JNI, Swift Bridge         | Bindings for Python, Java (Android), and Swift (iOS) | `pymnn/`, `jni/`, `swift/`               |

**Sources:** [README_CN.md:107-112]()

## Ecosystem Components

MNN is a full-stack ecosystem covering model conversion, computation, optimization, and runtime deployment.

### Conversion and Optimization Tools

- **MNNConvert** supports importing and converting models from TensorFlow, ONNX, Caffe, TorchScript, and TFLite, enabling support for a wide operator set (178 TF ops, 158 ONNX ops, 52 Caffe ops, 163 TorchScript ops).  
- The conversion pipeline includes graph optimization passes such as operator fusion, operator replacement, layout transformations, and folding constant nodes to improve runtime efficiency.

- **MNN-Compress** implements model size reduction techniques including int2/int4/int8 weight quantization, dynamic quantization, calibration, and support for low memory execution modes.

**Sources:** [README_CN.md:107-108]()

### Computation and Utility Libraries

- **MNN-Express** API supports dynamic graph computation, control flow, and custom operator execution using MNN's computation kernels.

- **MNN-CV** is a lightweight image processing library providing common functions like affine transforms and normalization using MNN’s optimized compute backend.

- **MNN-Train** enables on-device model training targeting mobile and embedded platforms.

**Sources:** [README_CN.md:109-111]()

## Large Language Model Support

MNN-LLM is a specialized runtime built atop MNN for efficient local deployment of large language models.

- It supports popular LLM architectures including Qwen (3.5 and earlier versions), Baichuan, Zhipu, LLAMA, and DeepSeek, enabling local inference on phones, PCs, and embedded devices.
- Features include weight quantization (int4/int8), low-memory modes, KV cache management, speculative decoding, and multimodal input (vision, audio) when built with the omni option.
- The runtime provides a unified API for LLM inference and supports OpenAI-compatible HTTP APIs via the MLS server.
  
**Sources:** [README.md:16-59](), [CMakeLists.txt:77-78]()

## Diffusion Model Support

MNN-Diffusion provides stable diffusion model runtimes optimized for local deployment.

- Supports models including Stable Diffusion 1.x, SD3.5, Sana Diffusion, and Wan Diffusion (text-to-video).
- Implements memory-friendly execution modes and transformer fusion optimizations to lower resource consumption.
- The Sana cartoon-style image editing demo showcases practical usage of diffusion models within MNN.

**Sources:** [README.md:73-74](), [CMakeLists.txt:79]()

## Mobile Applications

MNN powers advanced production mobile applications showcasing its end-to-end AI capabilities.

### MNN Chat and Multimodal Apps

- **MNN Chat App**: Supports multimodal LLM chat features including text-to-text, image-to-text, audio-to-text, and text-to-image generation.
- Available on both iOS and Android platforms, supporting dark mode and models like Qwen 2.5/3 and DeepSeek.
  
### MNN TaoAvatar

- A full multimodal 3D digital human application running completely on-device on Android.
- Integrates ASR (sherpa-mnn), LLM (Qwen2.5-1.5B), TTS (bert-vits2), A2BS (Audio-to-BlendShape), and NNR (Neural Rendering).
- Requires high-performance hardware like Snapdragon 8 Gen 3 with 8GB RAM and at least 5GB free disk space.

**Sources:** [README.md:11-13](), [apps/Android/MnnTaoAvatar/README.md:1-47]()

## Backend Support Matrix

MNN supports multiple hardware backends with varied levels of optimization across architectures and precisions:

| Backend | Architecture      | Normal | FP16 | BF16      | Int8 / Int4 |
|---------|-------------------|--------|------|-----------|-------------|
| **CPU** | Native            | B      | C    | B         | B           |
|         | x86/x64-SSE4.1    | A      | C    | C         | A           |
|         | x86/x64-AVX2      | S      | C    | C         | A           |
|         | x86/x64-AVX512    | S      | C    | C         | S           |
|         | ARMv7a            | S      | S(v8.2) | S       | S           |
|         | ARMv8             | S      | S(v8.2) | S(v8.6) | S           |
| **GPU** | OpenCL            | A      | S    | C         | S           |
|         | Vulkan            | A      | A    | C         | A           |
|         | Metal             | A      | S    | C         | S           |
|         | CUDA              | A      | S    | C         | A           |
| **NPU** | CoreML            | A      | C    | C         | C           |
|         | HIAI              | A      | C    | C         | C           |
|         | NNAPI             | B      | B    | C         | B           |
|         | QNN               | C      | B    | C         | C           |

*Legend:*  
- S: Deeply optimized, production-ready  
- A: Supported with initial optimizations  
- B: Supported but experimental  
- C: Not supported

**Sources:** [README_CN.md:84-100]()

## Performance Characteristics

MNN achieves high performance through:

1. **Hand-optimized SIMD Kernels:** Assembly-level optimizations for ARM Neon and x86 SIMD instructions boost CPU throughput.  
2. **Advanced Algorithms:** Utilizes Winograd algorithms for convolution acceleration and Strassen algorithm for matrix multiplication.  
3. **Low-Precision Compute:** Supports int4/int8 quantized computation with hardware acceleration on ARM v8.2+ (using SDOT) and AVX512 (VNNI).  
4. **Hardware Integration:** Integrates third-party acceleration such as KleidiAI for ARM SME2 and int4/int8 optimizations.

**Sources:** [README_CN.md:62-69](), [source/backend/cpu/arm/CMakeLists.txt:4-55](), [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:35-118]()

## Academic Publications

- **Walle & MNN (OSDI 2022):** Describes MNN's role as the core compute engine in Alibaba's device-cloud collaborative ML system Walle.  
- **MNN (MLSys 2020):** Introduces MNN as a lightweight inference engine optimized for mobile computing.

If you use MNN or Walle in your research or production, please cite as follows:

```text
@inproceedings {proc:osdi22:walle,
    author = {Lv, Chengfei and Niu, Chaoyue and Gu, Renjie and Jiang, Xiaotang and Wang, Zhaode and Liu, Bin and Wu, Ziqi and Yao, Qiulin and Huang, Congyu and Huang, Panos and Huang, Tao and Shu, Hui and Song, Jinde and Zou, Bin and Lan, Peng and Xu, Guohuan and Wu, Fei and Tang, Shaojie and Wu, Fan and Chen, Guihai},
    title = {Walle: An End-to-End, General-Purpose, and Large-Scale Production System for Device-Cloud Collaborative Machine Learning},
    booktitle = {16th USENIX Symposium on Operating Systems Design and Implementation (OSDI 22)},
    year = {2022},
    pages = {249--265},
    url = {https://www.usenix.org/conference/osdi22/presentation/lv},
    publisher = {USENIX Association}
}
```

```text
@inproceedings{alibaba2020mnn,
  author = {Jiang, Xiaotang and Wang, Huan and Chen, Yiliu and Wu, Ziqi and Wang, Lichuan and Zou, Bin and Yang, Yafeng and Cui, Zongyang and Cai, Yu and Yu, Tianhang and Lv, Chengfei and Wu, Zhihua},
  title = {MNN: A Universal and Efficient Inference Engine},
  booktitle = {MLSys},
  year = {2020}
}
```

**Sources:** [README.md:79-90,125-130]()

## Documentation and Resources

- **Official Documentation:** Available at [https://mnn-docs.readthedocs.io](https://mnn-docs.readthedocs.io)  
- **Homepage:** [http://www.mnn.zone](http://www.mnn.zone)  
- **Source Repository:** [https://github.com/alibaba/MNN](https://github.com/alibaba/MNN)  
- **Workbench:** MNN Workbench provides pretrained models, visualized training tools, and easy multi-platform deployment.

For detailed build instructions and platform-specific setup, see [Getting Started](#1.2).

**Sources:** [README.md:3-8]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/stale.yml](.github/stale.yml)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JP.md](README_JP.md)
- [README_TW.md](README_TW.md)
- [apps/Android/Mnn3dAvatar/README.md](apps/Android/Mnn3dAvatar/README.md)
- [apps/Android/Mnn3dAvatar/README_CN.md](apps/Android/Mnn3dAvatar/README_CN.md)
- [apps/Android/MnnLlmChat/README_TW.md](apps/Android/MnnLlmChat/README_TW.md)
- [apps/Android/MnnLlmChat/app/src/main/res/values-zh-rCN/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values-zh-rCN/strings.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values-zh-rTW/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values-zh-rTW/strings.xml)
- [apps/Android/MnnTaoAvatar/README.md](apps/Android/MnnTaoAvatar/README.md)
- [apps/Android/MnnTaoAvatar/README_CN.md](apps/Android/MnnTaoAvatar/README_CN.md)
- [apps/Android/MnnTaoAvatar/app/src/main/res/values/strings.xml](apps/Android/MnnTaoAvatar/app/src/main/res/values/strings.xml)
- [schema/current/CaffeOp_generated.h](schema/current/CaffeOp_generated.h)
- [schema/current/MNN_generated.h](schema/current/MNN_generated.h)
- [schema/current/TFQuantizeOp_generated.h](schema/current/TFQuantizeOp_generated.h)
- [schema/current/Tensor_generated.h](schema/current/Tensor_generated.h)
- [schema/current/TensorflowOp_generated.h](schema/current/TensorflowOp_generated.h)
- [schema/current/Type_generated.h](schema/current/Type_generated.h)
- [schema/current/UserDefine_generated.h](schema/current/UserDefine_generated.h)
- [schema/default/CaffeOp.fbs](schema/default/CaffeOp.fbs)
- [schema/default/MNN.fbs](schema/default/MNN.fbs)
- [schema/default/UserDefine.fbs](schema/default/UserDefine.fbs)
- [source/backend/cpu/CPUEltwise.cpp](source/backend/cpu/CPUEltwise.cpp)
- [source/core/IDSTEncoder.hpp](source/core/IDSTEncoder.hpp)
- [test/CommonOpCreator.hpp](test/CommonOpCreator.hpp)
- [tools/converter/source/common/RemoveParams.cpp](tools/converter/source/common/RemoveParams.cpp)
- [tools/converter/source/common/WeightQuantAndCoding.cpp](tools/converter/source/common/WeightQuantAndCoding.cpp)
- [tools/converter/source/onnx/ROIAlignOnnx.cpp](tools/converter/source/onnx/ROIAlignOnnx.cpp)
- [tools/converter/source/optimizer/postconvert/SplitBlockQuantConvolution.cpp](tools/converter/source/optimizer/postconvert/SplitBlockQuantConvolution.cpp)

</details>



This page describes the core features and capabilities of the MNN inference framework, including platform support, hardware acceleration options, model format compatibility, quantization strategies, and specialized support for large language models (LLMs) and multimodal AI applications.

For information about the overall architecture and design principles, see [Overview](#1). For build configuration details, see [CMake Build Configuration](#4.1). For LLM-specific features, see [Large Language Model Support](#7).

---

## Platform and Deployment Support

MNN is designed for efficient deployment across diverse platforms with minimal dependencies. The framework supports a wide range of target environments through compile-time configuration.

### Supported Platforms

| Platform | Minimum Version | Architecture Support | Static Library Size | Dynamic Library Size |
|----------|----------------|---------------------|---------------------|---------------------|
| **iOS** | 8.0+ | armv7, arm64 | ~12MB (full), ~6.1MB (minimal) | ~2MB overhead |
| **Android** | 4.3+ | armv7a, arm64-v8a | - | ~800KB (core) |
| **Linux** | POSIX-compatible | x86, x64, ARM, AArch64, RISC-V | Variable | Variable |
| **Windows** | - | x86, x64 | Variable | Variable |
| **Embedded** | POSIX interface | ARM-based IoT devices | Configurable | Configurable |

The framework can be built with `MNN_BUILD_MINI` to reduce binary size by approximately 25% for fixed-input models, and supports FP16/INT8 quantization to reduce model size by 50-75%.

**Sources:** [README.md:101-110](), [README_CN.md:46-60](), [README_JP.md:53-64]()

---

## Hardware Acceleration Backends

MNN provides a unified backend abstraction that enables hardware acceleration across CPU, GPU, and NPU devices. Each backend is selectively compiled through CMake options.

### Backend Hierarchy and Code Entities

The diagram below illustrates the relationship between the high-level backend concepts and the specific C++ classes and optimization functions in the codebase.

```mermaid
graph TB
    subgraph Core["Core Logic"]
        Runtime["Runtime"]
        Backend["Backend Interface"]
    end
    
    subgraph CPU["CPU Backend (source/backend/cpu)"]
        CPUBackend["CPUBackend"]
        CPURuntime["CPURuntime"]
        CommonOpt["CommonOptFunction.cpp"]
        
        subgraph CPU_SIMD["SIMD Optimizations"]
            ARM82["Arm82Functions.cpp"]
            AVX512["avx512/PackedFunction.cpp"]
            RVV["CommonOptFunction.cpp (MNN_USE_RVV)"]
        end
    end
    
    subgraph GPU["GPU Backends"]
        OpenCL["OpenCL Backend"]
        Metal["Metal Backend"]
        Vulkan["Vulkan Backend"]
        CUDA["CUDA Backend"]
    end
    
    subgraph NPU["NPU Backends"]
        CoreML["CoreML"]
        HIAI["HIAI"]
        NNAPI["NNAPI"]
        QNN["QNN"]
    end
    
    Runtime --> CPUBackend
    CPUBackend --> CommonOpt
    CommonOpt --> ARM82
    CommonOpt --> AVX512
    CommonOpt --> RVV
    Runtime --> OpenCL
    Runtime --> Metal
    Runtime --> CUDA
    Runtime --> QNN
```

**Sources:** [source/backend/cpu/compute/CommonOptFunction.cpp:1-55](), [source/backend/arm82/Arm82Functions.cpp:1-81](), [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:1-24](), [README_CN.md:84-100]()

---

## Precision and Quantization Support

MNN supports multiple precision formats with hardware-specific optimizations. It includes specialized executors for low-bitwidth operations.

### Quantization Implementation Logic

Quantization is handled both during model conversion and at runtime. For INT8/INT4 operations, MNN uses tiled executors that manage weight reordering and dequantization.

```mermaid
graph LR
    subgraph QuantLogic["Quantization Logic"]
        ConvInt8["ConvInt8TiledExecutor"]
        Reorder["ConvInt8TiledExecutor::reorderWeight"]
        Pack["ConvInt8TiledExecutor::packWeightAndQuantInfo"]
    end

    subgraph CPU_Ops["CPU Optimization Functions"]
        MNNInt8ToInt16["MNNInt8ToInt16"]
        MNNDynamicQuant["MNNDynamicQuantFP32"]
        MNNAsyQuant["MNNAsyQuantFunc_RVV"]
    end

    ConvInt8 --> Reorder
    ConvInt8 --> Pack
    Pack --> CPU_Ops
```

### Precision Support Matrix

| Architecture | FP32 | FP16 | BF16 | INT8/INT4 |
|-------------|------|------|------|-----------|
| **x86/x64-AVX512** | S | C | C | S |
| **ARMv8** | S | S (8.2) | S (8.6) | S |
| **GPU OpenCL** | A | S | C | S |
| **GPU Metal** | A | S | C | S |

**Legend:** S = Support, optimized | A = Support, preliminary | B = Support, no optimization | C = Not supported

**Sources:** [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:23-165](), [source/backend/cpu/compute/CommonOptFunction.cpp:36-55](), [README_CN.md:84-100](), [README_JP.md:87-102]()

---

## Large Language Model (LLM) Support

MNN-LLM is a specialized runtime solution for deploying large models locally on mobile and PC.

### LLM Features and Models
- **Supported Models**: Qwen (including Qwen3.5, Qwen3-VL, Qwen2.5 Omni), Baichuan, Zhipu, LLAMA, DeepSeek R1.
- **Multimodal Support**: Text-to-text, image-to-text, audio-to-text, and text-to-image (Diffusion).
- **Optimization**: Supports KV cache quantization and speculative decoding to improve generation speed.

**Sources:** [README.md:15-73](), [README_CN.md:14-16](), [README_JP.md:11-25]()

---

## Specialized Multimodal Applications

MNN powers complex local AI pipelines through specialized applications like **MNN-TaoAvatar**.

### MNN-TaoAvatar Pipeline
This application implements a full local multimodal pipeline on Android (and soon iOS), running multiple models offline:

| Component | Function | Model Example |
|-----------|----------|---------------|
| **ASR** | Speech Recognition | sherpa-mnn-streaming |
| **LLM** | Conversational AI | Qwen2.5-1.5B |
| **TTS** | Voice Synthesis | bert-vits2-MNN |
| **A2BS** | Audio-to-BlendShape | UniTalker-MNN |
| **NNR** | Neural Rendering | TaoAvatar-NNR-MNN |

### Hardware Requirements for Multimodal
Due to the simultaneous execution of multiple models, high-performance hardware is required:
- **SoC**: Snapdragon 8 Gen 3 or Dimensity 9200 equivalent.
- **RAM**: 8 GB minimum.
- **Storage**: ~5 GB for model files.

**Sources:** [apps/Android/Mnn3dAvatar/README.md:15-47](), [apps/Android/MnnTaoAvatar/README.md:11-43]()

---

## Performance and Optimization Functions

MNN utilizes platform-specific assembly and SIMD instructions to achieve high performance.

### Key Optimization Symbols
- **ARM82**: `MNNPackedMatMulFP16`, `MNNRankOneUpdateFp16`, `MNNDecayRankOneUpdateFp16`.
- **AVX512**: `_AVX512_MNNCopyC4WithStride`, `_AVX512_MNNCountMinMaxValue`.
- **Generic/RVV**: `MNNAbsMaxFP32_RVV`, `MNNDynamicQuantFP32_RVV`.
- **Common**: `MNNReluWithSlope`, `MNNGelu`, `MNNPackC4`, `MNNExp`.

**Sources:** [source/backend/arm82/Arm82Functions.cpp:33-80](), [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:25-45](), [source/backend/cpu/compute/CommonOptFunction.h:51-115]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_lib.sh](build_lib.sh)
- [docs/compile/cmake.md](docs/compile/cmake.md)
- [docs/compile/engine.md](docs/compile/engine.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.rst](docs/index.rst)
- [docs/inference/npu.md](docs/inference/npu.md)
- [docs/intro/about.md](docs/intro/about.md)
- [docs/intro/releases.md](docs/intro/releases.md)
- [docs/perf/README.md](docs/perf/README.md)
- [docs/perf/gemm_speed_benchmark.md](docs/perf/gemm_speed_benchmark.md)
- [docs/perf/gemv_bw_benchmark.md](docs/perf/gemv_bw_benchmark.md)
- [docs/start/demo.md](docs/start/demo.md)
- [docs/start/overall.md](docs/start/overall.md)
- [docs/start/python.md](docs/start/python.md)
- [docs/start/quickstart_cpp.md](docs/start/quickstart_cpp.md)
- [docs/start/quickstart_python.md](docs/start/quickstart_python.md)
- [docs/tools/benchmark.md](docs/tools/benchmark.md)
- [docs/tools/mnncompress.md](docs/tools/mnncompress.md)
- [docs/tools/quant.md](docs/tools/quant.md)
- [docs/tools/visual.md](docs/tools/visual.md)
- [docs/train/expr.md](docs/train/expr.md)
- [package_scripts/android/build.sh](package_scripts/android/build.sh)
- [package_scripts/linux/build_lib.sh](package_scripts/linux/build_lib.sh)
- [source/backend/opencl/CMakeLists.txt](source/backend/opencl/CMakeLists.txt)
- [test/speed/GemvBWTest.cpp](test/speed/GemvBWTest.cpp)
- [tools/cpp/GetMNNInfo.cpp](tools/cpp/GetMNNInfo.cpp)
- [tools/cpp/ModuleBasic.cpp](tools/cpp/ModuleBasic.cpp)
- [tools/script/prue_mnn_ops.py](tools/script/prue_mnn_ops.py)
- [transformers/llm/eval/README.md](transformers/llm/eval/README.md)

</details>



This page provides a quick start guide for building MNN from source, converting models to MNN format, and running basic inference. For detailed information about MNN's capabilities and supported features, see [Key Features and Capabilities](#1.1). For architectural design details, see [Architecture Overview](#1.3).

**Scope**: This guide covers local development and testing. For production deployment on mobile platforms, see [Mobile Applications](#8). For LLM-specific workflows, see [Large Language Model Support](#7).

---

## Prerequisites

Before building MNN, ensure your system meets the following requirements:

| Component | Minimum Version | Notes |
|-----------|----------------|-------|
| CMake | 3.10+ | Required for building [docs/faq.md:14]() |
| GCC | 4.9+ | Required for Linux/Android [docs/faq.md:15]() |
| Protobuf | 3.0+ | Required for model conversion [docs/faq.md:16]() |

**Sources**: [docs/faq.md:13-17]()

---

## Building MNN from Source

### Basic CPU Build

MNN uses CMake for project construction [docs/compile/cmake.md:2](). The simplest build configuration produces a CPU-only inference library:

```bash
git clone https://github.com/alibaba/MNN
cd MNN
mkdir build && cd build
cmake .. && make -j4
```

This generates `libMNN.so` (or `libMNN.dylib` on macOS), which is the core inference library. By default, MNN builds as a shared library (`MNN_BUILD_SHARED_LIBS=ON`) and uses an internal thread pool (`MNN_USE_THREAD_POOL=ON`) [docs/compile/cmake.md:8-12]().

### Build with Model Converter

To convert models from other frameworks (TensorFlow, ONNX, Caffe, TorchScript), you must enable the converter tool:

```bash
cmake -DMNN_BUILD_CONVERTER=ON -DMNN_BUILD_PROTOBUFFER=ON .. && make -j4
```

- `MNN_BUILD_CONVERTER`: Builds the `MNNConvert` tool [docs/compile/cmake.md:18]().
- `MNN_BUILD_PROTOBUFFER`: Uses MNN's bundled Protobuf to avoid system version conflicts [docs/compile/cmake.md:37](), [docs/faq.md:50-52]().

### Build with Hardware Backends

Enable hardware acceleration for specific platforms using CMake macros:

| Macro | Description |
|-------|-------------|
| `MNN_METAL` | Build Metal backend for iOS/macOS [docs/compile/cmake.md:42]() |
| `MNN_OPENCL` | Build OpenCL backend for GPU acceleration [docs/compile/cmake.md:44]() |
| `MNN_VULKAN` | Build Vulkan backend [docs/compile/cmake.md:46]() |
| `MNN_CUDA` | Build CUDA backend for NVIDIA GPUs [docs/compile/cmake.md:53]() |
| `MNN_ARM82` | Build Armv8.2 backend for FP16 support [docs/compile/cmake.md:47]() |

### LLM and Diffusion Support
MNN supports specialized runtimes for Large Language Models and Diffusion:
- `MNN_BUILD_LLM`: Builds the LLM library and demo; automatically enables low-memory mode [docs/compile/cmake.md:103]().
- `MNN_BUILD_DIFFUSION`: Builds the Diffusion demo [docs/compile/cmake.md:105]().

**Sources**: [docs/compile/cmake.md:2-111](), [docs/faq.md:50-52]()

---

## Build Configuration Diagram

The following diagram bridges the build configuration options to the resulting binary entities.

```mermaid
graph TB
    ["MNN Source Code"] --> ["CMake Configuration"]
    
    subgraph "CMake Macros"
        ["MNN_BUILD_CONVERTER=ON"]
        ["MNN_OPENCL=ON"]
        ["MNN_METAL=ON"]
        ["MNN_BUILD_LLM=ON"]
        ["MNN_BUILD_TOOLS=ON"]
    end
    
    subgraph "Build Artifacts"
        LibMNN["libMNN.so<br/>Core Library"]
        MNNConvert["MNNConvert<br/>Model Converter"]
        MNNCL["libMNN_CL.so<br/>OpenCL Backend"]
        MNNLLM["libMNN_LLM.so<br/>LLM Library"]
        ModuleBasic["ModuleBasic.out<br/>Test Tool"]
    end
    
    ["MNN_BUILD_CONVERTER=ON"] --> MNNConvert
    ["MNN_OPENCL=ON"] --> MNNCL
    ["MNN_BUILD_LLM=ON"] --> MNNLLM
    ["MNN_BUILD_TOOLS=ON"] --> ModuleBasic
    ["MNN Source Code"] --> LibMNN
```

**Sources**: [docs/compile/cmake.md:8-103](), [source/backend/opencl/CMakeLists.txt:41-46]()

---

## Model Conversion

The `MNNConvert` tool translates models from external formats into the MNN format.

### Basic Conversion
```bash
# Convert ONNX model
./MNNConvert -f ONNX --modelFile model.onnx --MNNModel model.mnn
```

### Common Conversion Features
- **FP16 Compression**: Reduces model size by storing weights in half-precision [docs/faq.md:117-118]().
- **Weight Quantization**: Use `--weightQuantBits` to quantize weights (e.g., to 8-bit). To accelerate these models, ensure `MNN_LOW_MEMORY` is enabled during build [docs/faq.md:120-124]().
- **Validation**: It is recommended to verify model consistency after conversion [docs/faq.md:114-116]().

**Sources**: [docs/faq.md:3-10](), [docs/faq.md:117-124]()

---

## Running Inference

MNN provides the **Module API** as the primary interface for inference, offering support for dynamic shapes and control flow [docs/faq.md:158-169]().

### Inspecting Models
Use the `GetMNNInfo` tool to view model inputs, outputs, and versioning:
```bash
./GetMNNInfo model.mnn
```
This tool utilizes `Module::load` to extract `Module::Info` including dimension formats and tensor types [tools/cpp/GetMNNInfo.cpp:81-111]().

### Module API Example (C++)
```cpp
#include <MNN/expr/Module.hpp>
#include <MNN/expr/ExprCreator.hpp>

using namespace MNN::Express;

// 1. Load the model
auto net = std::shared_ptr<Module>(Module::load({"input_name"}, {"output_name"}, "model.mnn"));

// 2. Prepare input VARP (Variable Pointer)
auto input = _Input({1, 3, 224, 224}, NCHW, halide_type_of<float>());
float* data = input->writeMap<float>();
// ... fill data ...

// 3. Run inference
auto outputs = net->onForward({input});

// 4. Access output
auto output = outputs[0];
const float* outData = output->readMap<float>();
```

**Sources**: [tools/cpp/ModuleBasic.cpp:160-168](), [tools/cpp/GetMNNInfo.cpp:81-86](), [docs/faq.md:158-169]()

### API Execution Diagram

```mermaid
graph TD
    subgraph "Natural Language Task"
        TaskLoad["Load Model"]
        TaskInput["Setup Inputs"]
        TaskRun["Execute Graph"]
        TaskOutput["Get Results"]
    end

    subgraph "MNN Code Entities"
        M_Load["Module::load()"]
        V_Input["_Input() VARP"]
        M_Forward["Module::onForward()"]
        V_Map["VARP::readMap()"]
        
        TaskLoad --> M_Load
        TaskInput --> V_Input
        TaskRun --> M_Forward
        TaskOutput --> V_Map
    end
```

**Sources**: [tools/cpp/ModuleBasic.cpp:160-168](), [tools/cpp/GetMNNInfo.cpp:81-86]()

---

## Command-Line Tools

MNN includes several utilities for testing and optimization:

| Tool | Purpose |
|------|---------|
| `ModuleBasic` | General-purpose inference tester for `.mnn` models [tools/cpp/ModuleBasic.cpp:106]() |
| `GetMNNInfo` | Prints model metadata, inputs, and required Op types [tools/cpp/GetMNNInfo.cpp:74]() |
| `ppl_eval` | Evaluates LLM perplexity in pure C++ environments [transformers/llm/eval/README.md:52]() |
| `prue_mnn_ops.py` | Prunes the MNN library by removing unused operators to reduce binary size [tools/script/prue_mnn_ops.py:43]() |
| `Netron` | Visualizes MNN model topology [docs/tools/visual.md:5]() |

### Example: Testing with ModuleBasic
```bash
./ModuleBasic.out model.mnn input_data_dir/ [runMask] [forwardType]
```
`ModuleBasic` can compare model outputs against ground truth stored in `.txt` files to verify correctness [tools/cpp/ModuleBasic.cpp:27-86]().

**Sources**: [tools/cpp/ModuleBasic.cpp:106-112](), [tools/cpp/GetMNNInfo.cpp:74-80](), [tools/script/prue_mnn_ops.py:1-46]()

---

## Performance Optimization Tips

- **Low Memory Mode**: Enable `MNN_LOW_MEMORY=ON` to support weight-quantized models with on-the-fly dequantization [docs/compile/cmake.md:100]().
- **KleidiAI Integration**: On ARM platforms, MNN integrates ARM's KleidiAI library (`MNN_KLEIDIAI=ON`) for optimized micro-kernels [docs/compile/cmake.md:106]().
- **Static vs Dynamic**: For fixed-shape models, use `--saveStaticModel` during conversion and `MNN_SKIPBUILD_GEOMETRY=ON` during build to reduce runtime overhead [docs/compile/cmake.md:32]().

**Sources**: [docs/compile/cmake.md:32-106](), [docs/faq.md:120-124]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rd_party/flatbuffers/CMakeLists.txt](3rd_party/flatbuffers/CMakeLists.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [benchmark/benchmark.cpp](benchmark/benchmark.cpp)
- [express/Expr.cpp](express/Expr.cpp)
- [express/RuntimeAttr.hpp](express/RuntimeAttr.hpp)
- [express/Utils.cpp](express/Utils.cpp)
- [express/module/Module.cpp](express/module/Module.cpp)
- [express/module/PipelineModule.cpp](express/module/PipelineModule.cpp)
- [express/module/StaticModule.cpp](express/module/StaticModule.cpp)
- [include/MNN/Interpreter.hpp](include/MNN/Interpreter.hpp)
- [include/MNN/expr/Expr.hpp](include/MNN/expr/Expr.hpp)
- [project/android/updateTest.sh](project/android/updateTest.sh)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/CPUAttention.cpp](source/backend/cpu/CPUAttention.cpp)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/opencl/execution/cl/conv_2d.cl](source/backend/opencl/execution/cl/conv_2d.cl)
- [source/backend/opencl/execution/cl/depthwise_conv2d.cl](source/backend/opencl/execution/cl/depthwise_conv2d.cl)
- [source/backend/opencl/execution/cl/softmax.cl](source/backend/opencl/execution/cl/softmax.cl)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/core/FileLoader.cpp](source/core/FileLoader.cpp)
- [source/core/FileLoader.hpp](source/core/FileLoader.hpp)
- [source/core/Interpreter.cpp](source/core/Interpreter.cpp)
- [source/core/Pipeline.cpp](source/core/Pipeline.cpp)
- [source/core/Pipeline.hpp](source/core/Pipeline.hpp)
- [source/core/Schedule.cpp](source/core/Schedule.cpp)
- [source/core/Schedule.hpp](source/core/Schedule.hpp)
- [source/core/Session.cpp](source/core/Session.cpp)
- [source/core/Session.hpp](source/core/Session.hpp)
- [source/core/Tensor.cpp](source/core/Tensor.cpp)
- [source/core/WrapExecution.hpp](source/core/WrapExecution.hpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [test/expr/MemoryIncrease.cpp](test/expr/MemoryIncrease.cpp)
- [tools/cpp/ExprDebug.hpp](tools/cpp/ExprDebug.hpp)
- [tools/cpp/MNNV2Basic.cpp](tools/cpp/MNNV2Basic.cpp)
- [tools/cpp/timeProfile.cpp](tools/cpp/timeProfile.cpp)
- [transformers/llm/export/utils/lora.py](transformers/llm/export/utils/lora.py)

</details>



This document presents the high-level system architecture of MNN, describing how the core execution engine, backend implementations, and auxiliary systems interact to provide efficient neural network inference. This page focuses on architectural components and their relationships.

## Purpose and Scope

MNN is structured as a layered framework where a hardware-agnostic core engine delegates computation to specialized backends (CPU, GPU, NPU). This architecture enables:

1.  **Hardware abstraction**: Write-once, run-anywhere model execution.
2.  **Modular optimization**: Backend-specific optimizations without changing core logic.
3.  **Extensibility**: New backends and operations can be added independently.
4.  **Resource efficiency**: Fine-grained memory management and threading control.

## Overall System Architecture

MNN's architecture consists of four primary layers: the Core Engine, Backend Layer, Tools & Utilities, and High-Level APIs/Applications.

**MNN System Layers**

```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer"]
        iOSApp["iOS MNNLLMChat<br/>apps/iOS/MNNLLMChat"]
        AndroidApp["Android MnnLlmChat<br/>apps/Android/MnnLlmChat"]
        PythonAPI["PyMNN<br/>pymnn/"]
    end
    
    subgraph HighLevel["High-Level APIs"]
        LlmEngine["Llm Engine<br/>transformers/llm/engine/llm.cpp"]
        DiffusionEngine["Diffusion Engine<br/>transformers/diffusion"]
        ModuleAPI["Module API<br/>express/module/StaticModule.cpp"]
    end
    
    subgraph CoreEngine["Core Engine Layer"]
        InterpreterClass["Interpreter<br/>source/core/Interpreter.cpp"]
        SessionClass["Session<br/>source/core/Session.cpp"]
        PipelineClass["Pipeline<br/>source/core/Pipeline.cpp"]
        TensorClass["Tensor<br/>source/core/Tensor.cpp"]
    end
    
    subgraph BackendLayer["Backend Layer"]
        CPUBackendImpl["CPUBackend<br/>source/backend/cpu/CPUBackend.hpp"]
        OpenCLBackend["OpenCLBackend<br/>source/backend/opencl/"]
        MetalBackend["MetalBackend<br/>source/backend/metal/"]
        QNNBackend["QNNBackend<br/>source/backend/qnn/"]
    end
    
    subgraph ToolsLayer["Tools & Utilities"]
        MNNConvert["MNNConvert<br/>tools/converter"]
        MNNV2Basic["MNNV2Basic<br/>tools/cpp/MNNV2Basic.cpp"]
    end
    
    iOSApp --> LlmEngine
    AndroidApp --> LlmEngine
    PythonAPI --> ModuleAPI
    LlmEngine --> ModuleAPI
    DiffusionEngine --> ModuleAPI
    ModuleAPI --> SessionClass
    SessionClass --> PipelineClass
    PipelineClass --> CPUBackendImpl
    InterpreterClass --> SessionClass
    SessionClass --> TensorClass
    
    MNNConvert -.produces.-> InterpreterClass
```

**Sources:** [source/core/Interpreter.cpp:31-48](), [source/core/Session.cpp:157-185](), [source/core/Pipeline.cpp:168-181](), [express/module/StaticModule.cpp:25-53]()

## Core Execution Components

The core execution engine manages the model execution lifecycle through four primary classes: `Interpreter`, `Session`, `Pipeline`, and `Backend`.

**Core Execution Flow**

```mermaid
graph TB
    subgraph ModelLoading["Model Loading"]
        MNNFile["model.mnn<br/>FlatBuffer"]
        InterpreterClass["Interpreter<br/>source/core/Interpreter.cpp<br/>createFromFile()"]
    end
    
    subgraph Scheduling["Scheduling & Sessions"]
        SessionClass["Session<br/>source/core/Session.cpp"]
        ScheduleConfig["ScheduleConfig<br/>include/MNN/Interpreter.hpp"]
        PipelineClass["Pipeline<br/>source/core/Pipeline.cpp"]
    end
    
    subgraph ExecutionLogic["Execution Logic"]
        PipelineEncode["Pipeline::encode()<br/>Shape compute & Geometry"]
        PipelineAlloc["Pipeline::allocMemory()<br/>Execution creation"]
        PipelineExec["Pipeline::execute()<br/>Backend trigger"]
    end
    
    subgraph BackendAbstraction["Backend Abstraction"]
        RuntimeClass["Runtime<br/>source/core/Backend.hpp"]
        BackendClass["Backend<br/>source/core/Backend.hpp"]
        ExecutionClass["Execution<br/>source/core/Execution.hpp"]
    end
    
    MNNFile --> InterpreterClass
    InterpreterClass --> SessionClass
    SessionClass --> PipelineClass
    PipelineClass --> PipelineEncode
    PipelineEncode --> PipelineAlloc
    PipelineAlloc --> RuntimeClass
    RuntimeClass --> BackendClass
    BackendClass --> ExecutionClass
    PipelineExec --> ExecutionClass
```

### Execution Flow Details
1.  **Model Loading**: `Interpreter::createFromFile` [source/core/Interpreter.cpp:90-99]() uses `FileLoader` to read the FlatBuffer model. It validates the buffer using `OpCommonUtils::checkNet` [source/core/Interpreter.cpp:121]().
2.  **Session Management**: A `Session` is created with `ScheduleConfig` [include/MNN/Interpreter.hpp:23-68](), which defines backend types (e.g., `MNN_FORWARD_CPU`, `MNN_FORWARD_OPENCL`).
3.  **Pipeline Construction**: The `Session` initializes `Pipeline` objects [source/core/Session.cpp:176-181](). Each pipeline represents a segment of the graph assigned to a specific backend.
4.  **Geometry and Shape**: The `Pipeline` performs shape inference and geometry transformations to lower complex ops into primitive `Command` objects [source/core/Pipeline.cpp:168-171]().
5.  **Memory and Execution**: `Pipeline` manages tensor allocation via `_allocTensor` [source/core/Pipeline.cpp:115-127](), which calls `Backend::onAcquireBuffer()`. The execution logic is encapsulated in `Execution` objects created via `Backend::onCreate` [source/core/Backend.hpp:163-164]().

**Sources:** [source/core/Interpreter.cpp:90-141](), [source/core/Session.cpp:157-185](), [source/core/Pipeline.cpp:115-127](), [source/core/Backend.hpp:89-138]()

## Frontend-Backend Separation

MNN maintains a strict separation between the frontend (Express API / Module) and the backend (Hardware execution).

### Express API (Frontend)
The Express API provides a dynamic interface for graph construction. It uses the `Executor` to manage runtimes and execute operations.

*   **VARP**: A smart pointer to a `Variable`, representing a node in the dynamic graph [express/Expr.cpp:72-108]().
*   **Module**: A high-level abstraction (e.g., `StaticModule`) that encapsulates a `Session` and manages weights [express/module/StaticModule.cpp:25-53]().

### Backend System (Runtime)
The backend system is abstracted through `Runtime` and `Backend` interfaces.

*   **Runtime**: Acts as a factory for `Backend` instances. It manages shared resources and hardware-specific configurations like `RuntimeHint` [source/core/Backend.hpp:28-87]().
*   **Backend**: Handles hardware-specific memory allocation and `Execution` creation [source/core/Backend.hpp:89-218]().

**Sources:** [express/Expr.cpp:72-108](), [express/module/StaticModule.cpp:25-53](), [source/core/Backend.hpp:28-87](), [source/core/Backend.hpp:89-218]()

## Memory Management Architecture

MNN uses a sophisticated memory management system to minimize overhead and fragmentation.

| Storage Type | Class/Mechanism | Usage |
| :--- | :--- | :--- |
| **Static** | `Backend::STATIC` | Constant weights (filters, bias) [source/core/Pipeline.cpp:69](). |
| **Dynamic** | `Backend::DYNAMIC` | Intermediate activations; reused across ops [source/core/Pipeline.cpp:74](). |
| **Separate** | `Backend::DYNAMIC_SEPERATE` | Inputs/Outputs or large buffers that shouldn't be reused [source/core/Pipeline.cpp:72](). |
| **Memory Map** | `mmap` | Large model weights loaded via `mmap` to save RAM [source/core/Session.cpp:103-108](). |

**Sources:** [source/core/Pipeline.cpp:65-75](), [source/core/Session.cpp:103-108](), [source/core/Backend.hpp:114-138]()

## Data Flow and Tensor Representation

Tensors in MNN are represented by the `Tensor` class, which abstracts data layout and device memory.

**Natural Language to Code Entity Space: Tensor & Buffer**

```mermaid
graph LR
    subgraph "Natural Language Concept"
        UserTensor["User-facing Tensor"]
        MemBuffer["Memory Buffer"]
        Layout["Data Layout"]
    end
    
    subgraph "Code Entity (MNN)"
        TensorEntity["MNN::Tensor<br/>source/core/Tensor.cpp"]
        HalideBuffer["halide_buffer_t<br/>(Inside Tensor)"]
        Describe["Tensor::InsideDescribe<br/>source/core/TensorUtils.hpp"]
    end
    
    UserTensor --- TensorEntity
    MemBuffer --- HalideBuffer
    Layout --- Describe
    
    TensorEntity --> HalideBuffer
    TensorEntity --> Describe
```

**Key Tensor Functions:**
*   `TensorUtils::getDescribe(tensor)`: Retrieves internal metadata like `dimensionFormat` (NC4HW4, NCHW) [source/core/Pipeline.cpp:66]().
*   `Backend::onAcquireBuffer(tensor, type)`: Allocates physical memory for the tensor [source/core/Pipeline.cpp:123]().
*   `Pipeline::_releaseTensor(tensor)`: Manages reference counting (`useCount`) to trigger memory reuse [source/core/Pipeline.cpp:101-113]().

**Sources:** [source/core/Pipeline.cpp:65-127](), [source/core/Backend.hpp:196-218](), [source/core/Tensor.cpp]()

## Specialized Support: LLMs and Diffusion

MNN includes optimized runtimes for Large Language Models (LLMs) and Diffusion models, leveraging specialized kernels and memory strategies.

*   **Attention Kernels**: `CPUAttention` implements optimized attention mechanisms, including Flash Attention and KV Quantization (Int8, TQ3, TQ4) [source/backend/cpu/CPUAttention.cpp:144-188]().
*   **KV Cache Management**: `StaticModule` supports KV cache sharing by cloning `Attention` executions and managing layer indices [express/module/StaticModule.cpp:138-148]().
*   **Hardware Acceleration**: Integration with ARM SME2 and KleidiAI for accelerated matrix multiplication and convolution [source/backend/cpu/arm/CMakeLists.txt:32-46](), [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:35-119]().

**Sources:** [source/backend/cpu/CPUAttention.cpp:144-188](), [express/module/StaticModule.cpp:138-148](), [source/backend/cpu/arm/CMakeLists.txt:32-46](), [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:35-119]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rd_party/flatbuffers/CMakeLists.txt](3rd_party/flatbuffers/CMakeLists.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [benchmark/benchmark.cpp](benchmark/benchmark.cpp)
- [include/MNN/Interpreter.hpp](include/MNN/Interpreter.hpp)
- [project/android/updateTest.sh](project/android/updateTest.sh)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/opencl/execution/cl/conv_2d.cl](source/backend/opencl/execution/cl/conv_2d.cl)
- [source/backend/opencl/execution/cl/depthwise_conv2d.cl](source/backend/opencl/execution/cl/depthwise_conv2d.cl)
- [source/backend/opencl/execution/cl/softmax.cl](source/backend/opencl/execution/cl/softmax.cl)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/core/FileLoader.cpp](source/core/FileLoader.cpp)
- [source/core/FileLoader.hpp](source/core/FileLoader.hpp)
- [source/core/Interpreter.cpp](source/core/Interpreter.cpp)
- [source/core/Pipeline.cpp](source/core/Pipeline.cpp)
- [source/core/Pipeline.hpp](source/core/Pipeline.hpp)
- [source/core/Schedule.cpp](source/core/Schedule.cpp)
- [source/core/Schedule.hpp](source/core/Schedule.hpp)
- [source/core/Session.cpp](source/core/Session.cpp)
- [source/core/Session.hpp](source/core/Session.hpp)
- [source/core/WrapExecution.hpp](source/core/WrapExecution.hpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [test/expr/MemoryIncrease.cpp](test/expr/MemoryIncrease.cpp)
- [tools/cpp/MNNV2Basic.cpp](tools/cpp/MNNV2Basic.cpp)
- [tools/cpp/timeProfile.cpp](tools/cpp/timeProfile.cpp)

</details>



This page provides a detailed examination of MNN's core architecture, focusing on the fundamental abstractions that enable cross-platform neural network inference. It covers the backend abstraction layer, memory management strategies, and the execution lifecycle that form the foundation of MNN's runtime system.

For details, see [Backend System and Runtime](#2.1), [Tensor Management and Memory Allocation](#2.2), and [Express API and Computation Graphs](#2.3).

---

## Architecture Overview

MNN's core architecture separates concerns into three primary layers: **Runtime**, **Backend**, and **Execution**. The `Interpreter` acts as the primary entry point [include/MNN/Interpreter.hpp:106-121](), managing `Session` objects [source/core/Session.cpp:157-175]() that orchestrate these layers.

MNN uses a "Frontend-Backend" separation where the frontend handles graph construction and geometry decomposition, while the backend handles hardware-specific kernel execution and memory allocation [source/core/Backend.hpp:89-111]().

### System Component Map

```mermaid
graph TB
    subgraph "Interface Layer"
        Interpreter["Interpreter<br/>createFromFile()<br/>createSession()"]
        Session["Session<br/>runSession()<br/>resizeSession()"]
    end

    subgraph "Runtime Layer"
        Runtime["Runtime (abstract)<br/>onCreate()<br/>onGetCompilerType()"]
        RuntimeHint["RuntimeHint<br/>memoryAllocatorType<br/>attentionOption"]
    end
    
    subgraph "Backend Layer"
        Backend["Backend (abstract)<br/>onAcquireBuffer()<br/>onCreate()<br/>onExecuteBegin()"]
        CPUBackend["CPUBackend<br/>(implements Backend)"]
    end
    
    subgraph "Execution Layer"
        Pipeline["Pipeline<br/>Schedule::PipelineInfo"]
        Execution["Execution (abstract)<br/>onResize()<br/>onExecute()"]
        OpResizeCache["OpResizeCache<br/>match()<br/>insert()"]
    end
    
    Interpreter --> Session
    Session --> Runtime
    Session --> Pipeline
    Pipeline --> Backend
    Pipeline --> Execution
    Runtime --> Backend
    Execution --> OpResizeCache
```

**Sources:** [source/core/Interpreter.cpp:90-141](), [source/core/Session.hpp:9-30](), [source/core/Backend.hpp:26-87](), [source/core/Schedule.hpp:30-109]()

---

## Backend System and Runtime

The `Runtime` class manages device-level resources that persist across multiple model sessions. It is responsible for creating `Backend` instances and managing global state like thread pools for CPU execution [source/core/Session.cpp:22-53]().

### Runtime Management
A `Runtime` is created via a `RuntimeFactory` and provides a `RuntimeHint` to configure hardware-specific behavior, such as:
- **Memory Allocation Type**: Defer vs Eager [source/core/Backend.hpp:30]().
- **Hardware Acceleration**: Enabling ARM SME2 or KleidiAI integration [source/core/Backend.hpp:69-75]().
- **KV Cache Limits**: Specifically for LLM inference [source/core/Backend.hpp:48-52]().

### Backend Abstraction
The `Backend` interface abstracts hardware implementation details. Each session can involve multiple backends (e.g., a GPU backend for execution and a CPU backend as a fallback) [source/core/Session.cpp:33-52]().

For details, see [Backend System and Runtime](#2.1).

**Sources:** [source/core/Backend.hpp:26-87](), [source/core/Session.cpp:22-53](), [source/core/Session.cpp:71-127]()

---

## Tensor Management and Memory Allocation

MNN uses the `Tensor` class to represent data, supported by `InsideDescribe` for internal metadata. The framework employs sophisticated memory reuse strategies to minimize the memory footprint during inference.

### Memory Storage Types
Backends manage memory based on the `StorageType` requested:
- `STATIC`: For persistent model weights [source/core/Backend.hpp:121]().
- `DYNAMIC`: Reusable memory for activation tensors [source/core/Backend.hpp:123-128]().
- `DYNAMIC_SEPERATE`: Non-reusable memory that persists until the backend is cleared [source/core/Backend.hpp:135]().

### Memory Allocation Strategies
The `Pipeline` determines the lifecycle of each tensor. Tensors are allocated using `onAcquireBuffer` and released via `onReleaseBuffer` [source/core/Backend.hpp:196-204](). MNN supports advanced features like `mmap` for low-memory weight loading [source/core/Backend.hpp:62-63]().

For details, see [Tensor Management and Memory Allocation](#2.2).

**Sources:** [source/core/Backend.hpp:114-138](), [source/core/Pipeline.cpp:65-113](), [source/core/Session.cpp:103-108]()

---

## Execution Model and Computation Graphs

The execution lifecycle in MNN follows a structured pipeline: **Schedule**, **Resize**, and **Execute**.

### Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant I as Interpreter
    participant S as Session
    participant P as Pipeline
    participant B as Backend
    participant E as Execution

    I->>S: createSession(ScheduleConfig)
    S->>P: createPipeline()
    P->>B: onCreate(Op)
    B-->>E: return Execution*
    I->>S: runSession()
    S->>B: onExecuteBegin()
    S->>E: onExecute()
    S->>B: onExecuteEnd()
```

### Key Execution Components
- **Schedule**: Analyzes the model graph to determine the execution order and backend assignments [source/core/Schedule.cpp:162-187]().
- **Geometry Stage**: (Optional) Decomposes complex ops into basic primitives to simplify backend implementation [source/core/Pipeline.cpp:169-173]().
- **OpResizeCache**: Optimizes performance for dynamic shapes by caching resize results if input dimensions match previous runs [source/core/Schedule.cpp:39-78]().

### Express API
The MNN Express framework provides a higher-level C++ API for dynamic computation graphs, utilizing `VARP` (Variable Pointer) and `Module` abstractions for flexible model building and training.

For details, see [Express API and Computation Graphs](#2.3).

**Sources:** [source/core/Pipeline.cpp:129-166](), [source/core/Schedule.cpp:162-187](), [source/core/Schedule.hpp:30-109](), [include/MNN/Interpreter.hpp:23-68]()

---

## Core Components Summary

| Component | File Path | Role |
|-----------|-----------|------|
| `Interpreter` | [include/MNN/Interpreter.hpp]() | Primary API for model loading and session management. |
| `Session` | [source/core/Session.cpp]() | Orchestrates the execution of a model within a specific context. |
| `Backend` | [source/core/Backend.hpp]() | Abstract interface for hardware-specific execution and memory. |
| `Runtime` | [source/core/Backend.hpp]() | Manages shared resources and creates Backend instances. |
| `Pipeline` | [source/core/Pipeline.cpp]() | Manages the sequence of operator executions. |
| `Schedule` | [source/core/Schedule.cpp]() | Handles graph analysis and backend dispatching. |

**Sources:** [include/MNN/Interpreter.hpp:106-121](), [source/core/Session.cpp:157-175](), [source/core/Backend.hpp:89-111](), [source/core/Pipeline.cpp:168-183]()

---

# Page: Backend System and Runtime

# Backend System and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rd_party/flatbuffers/CMakeLists.txt](3rd_party/flatbuffers/CMakeLists.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [benchmark/benchmark.cpp](benchmark/benchmark.cpp)
- [include/MNN/Interpreter.hpp](include/MNN/Interpreter.hpp)
- [project/android/updateTest.sh](project/android/updateTest.sh)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/CPUBackend.cpp](source/backend/cpu/CPUBackend.cpp)
- [source/backend/cpu/CPUBackend.hpp](source/backend/cpu/CPUBackend.hpp)
- [source/backend/cpu/CPUBinary.cpp](source/backend/cpu/CPUBinary.cpp)
- [source/backend/cpu/CPUBinary.hpp](source/backend/cpu/CPUBinary.hpp)
- [source/backend/cpu/CPUMatMul.cpp](source/backend/cpu/CPUMatMul.cpp)
- [source/backend/cpu/CPUMatMul.hpp](source/backend/cpu/CPUMatMul.hpp)
- [source/backend/cpu/CPURaster.cpp](source/backend/cpu/CPURaster.cpp)
- [source/backend/cpu/CPURaster.hpp](source/backend/cpu/CPURaster.hpp)
- [source/backend/cpu/ThreadPool.cpp](source/backend/cpu/ThreadPool.cpp)
- [source/backend/cpu/ThreadPool.hpp](source/backend/cpu/ThreadPool.hpp)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp)
- [source/backend/opencl/execution/cl/conv_2d.cl](source/backend/opencl/execution/cl/conv_2d.cl)
- [source/backend/opencl/execution/cl/depthwise_conv2d.cl](source/backend/opencl/execution/cl/depthwise_conv2d.cl)
- [source/backend/opencl/execution/cl/softmax.cl](source/backend/opencl/execution/cl/softmax.cl)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/core/Concurrency.h](source/core/Concurrency.h)
- [source/core/FileLoader.cpp](source/core/FileLoader.cpp)
- [source/core/FileLoader.hpp](source/core/FileLoader.hpp)
- [source/core/Interpreter.cpp](source/core/Interpreter.cpp)
- [source/core/Pipeline.cpp](source/core/Pipeline.cpp)
- [source/core/Pipeline.hpp](source/core/Pipeline.hpp)
- [source/core/Schedule.cpp](source/core/Schedule.cpp)
- [source/core/Schedule.hpp](source/core/Schedule.hpp)
- [source/core/Session.cpp](source/core/Session.cpp)
- [source/core/Session.hpp](source/core/Session.hpp)
- [source/core/WrapExecution.hpp](source/core/WrapExecution.hpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [test/core/ThreadPoolTest.cpp](test/core/ThreadPoolTest.cpp)
- [test/expr/MemoryIncrease.cpp](test/expr/MemoryIncrease.cpp)
- [test/speed/MatMulSpeed.cpp](test/speed/MatMulSpeed.cpp)
- [tools/cpp/MNNV2Basic.cpp](tools/cpp/MNNV2Basic.cpp)
- [tools/cpp/timeProfile.cpp](tools/cpp/timeProfile.cpp)

</details>



This document explains MNN's backend abstraction layer, runtime management system, and operation dispatch mechanism. The backend system provides a unified interface for executing neural network operations across different hardware accelerators (CPU, GPU, NPU), while the runtime manages backend lifecycle and resource allocation.

**Scope**: This page covers the core Backend and Runtime abstractions. For specific backend implementations (CPU optimizations, GPU kernels, NPU integration), see [Hardware Backends](#3). For high-level model loading and session management, see [Core Architecture](#2). For tensor memory management details, see [Tensor Management and Memory Allocation](#2.2).

## System Architecture

The following diagram shows the relationship between key components in the backend system:

```mermaid
graph TB
    subgraph "User Layer"
        Interpreter["Interpreter<br/>(source/core/Interpreter.cpp)"]
        Session["Session<br/>(source/core/Session.cpp)"]
    end
    
    subgraph "Abstraction Layer"
        Pipeline["Pipeline<br/>(source/core/Pipeline.cpp)"]
        Backend["Backend<br/>(source/core/Backend.hpp)"]
        Runtime["Runtime<br/>(source/core/Backend.hpp)"]
    end
    
    subgraph "Concrete Implementations"
        CPURuntime["CPURuntime<br/>(source/backend/cpu/CPUBackend.hpp)"]
        CPUBackend["CPUBackend<br/>(source/backend/cpu/CPUBackend.cpp)"]
    end
    
    subgraph "Execution Layer"
        Execution["Execution<br/>(source/core/Execution.hpp)"]
        CPUMatMul["CPUMatMul<br/>(source/backend/cpu/CPUMatMul.cpp)"]
        CPURaster["CPURaster<br/>(source/backend/cpu/CPURaster.cpp)"]
    end
    
    Interpreter --> Session
    Session --> Pipeline
    Pipeline --> Runtime
    Runtime --> Backend
    Backend -.creates.-> Execution
    
    CPURuntime -.implements.-> Runtime
    CPUBackend -.implements.-> Backend
    
    CPUMatMul -.implements.-> Execution
    CPURaster -.implements.-> Execution
    CPUBackend -.creates.-> CPUMatMul
    CPUBackend -.creates.-> CPURaster
```

Sources: [source/core/Backend.hpp:89-152](), [source/backend/cpu/CPUBackend.hpp:27-105](), [source/core/Interpreter.cpp:31-48](), [source/core/Session.cpp:157-182]()

## Backend Abstraction Layer

### Backend Base Class

The `Backend` class provides a hardware-agnostic interface for tensor operations and execution creation. All concrete backends (CPU, Metal, CUDA, OpenCL, etc.) inherit from this base class.

**Key Responsibilities**:

| Responsibility | Methods | Description |
|---------------|---------|-------------|
| Memory Management | `onAcquire`, `onReleaseBuffer`, `onClearBuffer` | Allocate/deallocate tensor memory |
| Tensor Operations | `onCopyBuffer`, `onGetTensorInfo` | Copy data, retrieve device-specific tensor metadata |
| Execution Creation | `onCreate` | Create hardware-specific operation implementations |
| Lifecycle Callbacks | `onExecuteBegin`, `onExecuteEnd`, `onResizeBegin`, `onResizeEnd` | Manage execution phases |

```mermaid
classDiagram
    class Backend {
        <<abstract>>
        +MNNForwardType mType
        +onCreate(inputs, outputs, op) Execution*
        +onAcquire(tensor, storageType) MemObj*
        +onReleaseBuffer(tensor, storageType) bool
        +onClearBuffer() bool
        +onCopyBuffer(srcTensor, dstTensor)
        +onExecuteBegin()
        +onExecuteEnd()
        +onResizeBegin()
        +onResizeEnd() ErrorCode
        +getRuntime() Runtime*
    }
    
    class Backend_Info {
        +MNNForwardType type
        +int numThread
        +int gpuMode
        +BackendConfig* user
        +Mode mode
    }
    
    class Backend_MemObj {
        <<abstract>>
        +chunk() MemChunk
    }
    
    class StorageType {
        <<enumeration>>
        STATIC
        DYNAMIC
        DYNAMIC_SEPERATE
        DYNAMIC_IN_EXECUTION
    }
    
    Backend --> Backend_Info
    Backend --> Backend_MemObj
    Backend --> StorageType
```

Sources: [source/core/Backend.hpp:89-245]()

### Memory Management

Backends manage four types of memory storage:

**Storage Types** [source/core/Backend.hpp:114-138]():

1. **STATIC**: Non-reusable memory for weights and constants.
2. **DYNAMIC**: Reusable memory pool for intermediate tensors.
3. **DYNAMIC_SEPERATE**: Non-reusable temporary memory, typically for constants in sub-graphs.
4. **DYNAMIC_IN_EXECUTION**: Memory allocated during the execution phase itself.

**Memory Object Pattern** [source/core/Backend.hpp:206-211]():

```cpp
class Backend::MemObj : public RefCount {
public:
    virtual MemChunk chunk() { return MemChunk(); }
};
```

Backends return `MemObj` instances from `onAcquire`. The `MemObj` holds a reference to the allocator and automatically frees memory in its destructor via RAII pattern. In the CPU backend, this is implemented as `CPUMemObj` [source/backend/cpu/CPUBackend.hpp:87-105]().

Sources: [source/core/Backend.hpp:114-221](), [source/backend/cpu/CPUBackend.hpp:87-105]()

### Execution Creation

The `onCreate` method is the factory for operation-specific implementations. The CPU backend, for instance, uses a factory pattern to select the best convolution implementation based on parameters and hardware support (e.g., Winograd, Strassen, or KleidiAI) [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:121-168]().

```mermaid
sequenceDiagram
    participant Pipeline
    participant Backend
    participant Creator
    participant Execution
    
    Pipeline->>Backend: onCreate(inputs, outputs, op)
    Backend->>Backend: lookup op type in creator map
    Backend->>Creator: onCreate(inputs, outputs, op, backend)
    Creator->>Execution: new ConcreteExecution()
    Execution-->>Creator: execution instance
    Creator-->>Backend: execution
    Backend-->>Pipeline: execution
```

Sources: [source/backend/cpu/CPUBackend.cpp:720-751](), [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:121-168]()

## Runtime System

### Runtime Base Class

The `Runtime` class manages backend lifecycle, resource allocation, and configuration. Each runtime can create multiple backend instances.

**Key Methods**:

| Method | Purpose |
|--------|---------|
| `onCreate(config, origin)` | Create a new backend instance [source/core/Backend.hpp:332]() |
| `onReset(numberThread, config, full)` | Reconfigure runtime (thread count, precision) [source/core/Backend.hpp:342]() |
| `onGabageCollect(level)` | Release unused resources [source/core/Backend.hpp:348]() |
| `onGetMemoryInMB()` | Report memory usage [source/core/Backend.hpp:354]() |
| `onCheckInfo(info)` | Validate configuration [source/core/Backend.hpp:391]() |
| `onSetCache(buffer, size)` | Set/update kernel cache [source/core/Backend.hpp:366]() |

```mermaid
classDiagram
    class Runtime {
        <<abstract>>
        +RuntimeHint mHint
        +CompilerType onGetCompilerType()
        +onCreate(config, origin) Backend*
        +onReset(numberThread, config, full)
        +onGabageCollect(level)
        +onGetMemoryInMB() float
        +onCheckInfo(info) bool
        +onSetCache(buffer, size) bool
        +onGetCache() pair~void*, size_t~
        +onConcurrencyBegin()
        +onConcurrencyEnd()
    }
    
    class RuntimeHint {
        +int memoryAllocatorType
        +int cpuDecreaseRate
        +int attentionOption
        +int kvcacheSizeLimit
        +string kvcacheDirPath
        +string weightMemoryPath
        +int mmapFileSize
        +vector~int~ cpuIds
        +int divisionRatio
        +bool enableKleidiAI
    }
    
    Runtime --> RuntimeHint
```

Sources: [source/core/Backend.hpp:28-87](), [source/core/Backend.hpp:286-405]()

### RuntimeHint Configuration

The `RuntimeHint` struct [source/core/Backend.hpp:28-87]() provides fine-grained control over runtime behavior, particularly for Large Language Models (LLMs):

- **Memory**: `memoryAllocatorType` (0: Defer, 1: Eager), `mmapFileSize`, and `weightMemoryPath` for managing memory-mapped weights.
- **LLM Specifics**: `attentionOption` (controls quantization and Flash Attention usage), `kvcacheSizeLimit` (moves KV cache to disk if exceeded), and `prefixcacheDirPath` [source/core/Backend.hpp:37-58]().
- **Hardware Optimization**: `enableKleidiAI` for ARM acceleration, `useArmSme2Cores`, and `divisionRatio` for balancing SME and NEON workloads [source/core/Backend.hpp:69-86]().

Sources: [source/core/Backend.hpp:28-87](), [source/core/Session.cpp:71-127]()

## CPURuntime and CPUBackend

### CPURuntime Architecture

The `CPURuntime` manages CPU-specific resources like thread pools and core affinity.

```mermaid
graph TB
    subgraph "CPURuntime"
        StaticAlloc["mStaticAllocator<br/>(EagerBufferAllocator)"]
        DynamicAlloc["mDynamic[]<br/>(SingleBufferWithAllocator)"]
        ThreadPool["mThreadPool<br/>(ThreadPool)"]
        CpuIds["mCpuIds<br/>(CPU core binding)"]
    end
    
    subgraph "CPUBackend"
        DmaInfo["mDmaInfo<br/>(DynamicAllocator)"]
        Cache["mCache<br/>(CPUResizeCache)"]
        CoreFunctions["mCoreFunctions<br/>(SIMD functions)"]
    end
    
    CPURuntime --> StaticAlloc
    CPURuntime --> DynamicAlloc
    CPURuntime --> ThreadPool
    CPURuntime --> CpuIds
    
    CPUBackend --> DmaInfo
    CPUBackend --> Cache
    CPUBackend --> CoreFunctions
    
    DmaInfo -.allocates from.-> DynamicAlloc
```

Sources: [source/backend/cpu/CPUBackend.hpp:27-82](), [source/backend/cpu/CPUBackend.cpp:115-125]()

### Thread Management and Affinity

MNN uses its own `ThreadPool` implementation by default [source/backend/cpu/ThreadPool.cpp:19-33]().

- **CPU Core Binding**: The runtime validates CPU IDs to ensure they belong to the same group (e.g., all big cores) to avoid performance degradation [source/backend/cpu/CPUBackend.cpp:158-173]().
- **Scheduling**: `MNNSetSchedAffinity` is used to bind threads to specific cores during concurrency phases [source/backend/cpu/CPUBackend.cpp:91-114]().
- **Workload Division**: `computeDivideSizes` calculates how to split a task across threads, optionally considering the relative compute rates of different core types [source/backend/cpu/CPUBackend.cpp:54-79]().

Sources: [source/backend/cpu/CPUBackend.cpp:54-114](), [source/backend/cpu/ThreadPool.cpp:45-74]()

## Operation Dispatch and Execution

### Dispatch Mechanism

When a session executes, it iterates through a `Pipeline` containing `UnitInfo` representing commands to be executed on the hardware [source/core/Pipeline.cpp:129-166]().

```mermaid
graph LR
    Op["Op<br/>(MNN_generated.h)"] --> Backend
    Backend["Backend::onCreate"] --> CreatorMap["Creator Map"]
    CreatorMap --> Creator["Creator::onCreate"]
    Creator --> Execution["Concrete Execution<br/>(CPUMatMul, etc.)"]
    Execution --> Execute["Execution::onExecute"]
```

Sources: [source/core/Pipeline.cpp:129-166](), [source/backend/cpu/CPUBackend.cpp:720-751]()

### KleidiAI Integration

MNN integrates ARM's KleidiAI library for optimized kernels on AArch64. The `ConvolutionFloatFactory` checks for KleidiAI support during execution creation, specifically for quantized `Int8` and `Int4` convolutions or SME2-accelerated dense convolutions [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:35-119](). This is enabled via the `MNN_KLEIDIAI` CMake option [source/backend/cpu/arm/CMakeLists.txt:32-38]().

Sources: [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:35-119](), [source/backend/cpu/arm/CMakeLists.txt:32-38]()

## Summary

The MNN Backend System provides a clean separation between:

1. **Backend Abstraction**: Hardware-agnostic interface (`Backend` class) for memory and execution.
2. **Runtime Management**: Lifecycle and configuration (`Runtime` class) with specialized support for LLMs and multi-core CPU scheduling.
3. **Execution Factory**: Dispatching operations to the most efficient hardware implementation, including SIMD, Winograd, or vendor-specific libraries like KleidiAI.
4. **Resource Control**: Sophisticated memory management supporting static, dynamic, and memory-mapped storage.

Sources: [source/core/Backend.hpp:1-459](), [source/backend/cpu/CPUBackend.cpp:1-873](), [source/backend/cpu/CPUBackend.hpp:1-252]()

---

# Page: Tensor Management and Memory Allocation

# Tensor Management and Memory Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [express/Expr.cpp](express/Expr.cpp)
- [express/RuntimeAttr.hpp](express/RuntimeAttr.hpp)
- [express/Utils.cpp](express/Utils.cpp)
- [express/module/Module.cpp](express/module/Module.cpp)
- [express/module/PipelineModule.cpp](express/module/PipelineModule.cpp)
- [express/module/StaticModule.cpp](express/module/StaticModule.cpp)
- [include/MNN/expr/Expr.hpp](include/MNN/expr/Expr.hpp)
- [source/backend/cpu/CPUAttention.cpp](source/backend/cpu/CPUAttention.cpp)
- [source/backend/cpu/compute/ConvolutionPackWinograd.cpp](source/backend/cpu/compute/ConvolutionPackWinograd.cpp)
- [source/backend/opencl/core/BufferPool.cpp](source/backend/opencl/core/BufferPool.cpp)
- [source/backend/opencl/core/BufferPool.hpp](source/backend/opencl/core/BufferPool.hpp)
- [source/backend/opengl/GLBackend.hpp](source/backend/opengl/GLBackend.hpp)
- [source/core/BufferAllocator.cpp](source/core/BufferAllocator.cpp)
- [source/core/BufferAllocator.hpp](source/core/BufferAllocator.hpp)
- [source/core/OpCommonUtils.cpp](source/core/OpCommonUtils.cpp)
- [source/core/OpCommonUtils.hpp](source/core/OpCommonUtils.hpp)
- [source/core/Tensor.cpp](source/core/Tensor.cpp)
- [source/core/TensorUtils.cpp](source/core/TensorUtils.cpp)
- [source/core/TensorUtils.hpp](source/core/TensorUtils.hpp)
- [source/geometry/GeometryComputerUtils.cpp](source/geometry/GeometryComputerUtils.cpp)
- [source/geometry/GeometryComputerUtils.hpp](source/geometry/GeometryComputerUtils.hpp)
- [source/geometry/GeometryReduce.cpp](source/geometry/GeometryReduce.cpp)
- [source/geometry/GeometryReshape.cpp](source/geometry/GeometryReshape.cpp)
- [source/shape/ShapeExpandDims.cpp](source/shape/ShapeExpandDims.cpp)
- [test/core/RegionFuse.cpp](test/core/RegionFuse.cpp)
- [test/expr/ModuleTest.cpp](test/expr/ModuleTest.cpp)
- [test/op/SplitTest.cpp](test/op/SplitTest.cpp)
- [tools/cpp/ExprDebug.hpp](tools/cpp/ExprDebug.hpp)
- [transformers/llm/export/utils/lora.py](transformers/llm/export/utils/lora.py)

</details>



This document describes MNN's tensor memory management system, including representation, allocation strategies, and buffer management across CPU and GPU backends.

## Overview

MNN manages tensor memory through a **two-tier architecture**: a high-level `Tensor` representation and backend-specific allocators. Each backend (`CPUBackend`, `OpenCLBackend`, etc.) implements memory acquisition through buffer allocators that manage pools of reusable memory chunks. Memory is categorized by storage type (static vs. dynamic) and lifecycle (persistent weights vs. temporary activations).

**Key Design Principles:**
- **Lazy allocation**: Memory is typically allocated during `onResize()`, not graph construction [source/backend/cpu/CPUAttention.cpp:144-153]().
- **Pooling and reuse**: `BufferAllocator` implementations recycle memory across tensor lifetimes to minimize system calls [source/core/BufferAllocator.cpp:211-222]().
- **Storage type separation**: Static (weights) and dynamic (activations) use separate allocators defined in the backend [source/core/TensorUtils.hpp:57-77]().
- **Geometric abstraction**: Tensors support virtual regions for zero-copy views, slicing, and fusion [source/core/TensorUtils.cpp:47-60]().

Sources: [source/backend/cpu/CPUAttention.cpp:144-153](), [source/core/BufferAllocator.cpp:211-222](), [source/core/TensorUtils.hpp:57-77](), [source/core/TensorUtils.cpp:47-60]()

---

## Tensor Representation and Geometry

MNN uses a sophisticated tensor representation that separates logical shape from physical memory layout.

### InsideDescribe and NativeInsideDescribe
Every `Tensor` object contains an `InsideDescribe` structure, which holds the backend pointer and a `NativeInsideDescribe`. The latter stores metadata such as dimension format, memory type, and geometric regions.

| Field | Description | Source |
|-------|-------------|--------|
| `dimensionFormat` | NCHW, NHWC, or NC4HW4 | [source/core/TensorUtils.hpp:89]() |
| `memoryType` | `MEMORY_BACKEND`, `MEMORY_HOST`, `MEMORY_VIRTUAL`, or `MEMORY_OUTSIDE` | [source/core/TensorUtils.hpp:57-69]() |
| `regions` | List of `Region` objects for virtual/rasterized tensors | [source/core/TensorUtils.hpp:95]() |
| `usage` | `NORMAL`, `INPUT`, `OUTPUT`, `CONSTANT`, or `TRAINABLE` | [source/core/TensorUtils.hpp:70-77]() |

### Geometric Regions
Tensors can be "virtual," meaning they don't own a contiguous buffer but instead point to regions of other tensors. This is used for operations like `Slice`, `Concat`, and `Transpose` to avoid data copying. The `Region` struct defines a `View` for both source and destination, including offsets and strides [source/core/TensorUtils.hpp:41-50]().

```mermaid
graph TD
    subgraph "Logical Tensor (Virtual)"
        T1["Tensor Object"]
        Des["InsideDescribe"]
        Regs["std::vector<Region>"]
    end
    
    subgraph "Physical Memory"
        Source1["Source Tensor A"]
        Source2["Source Tensor B"]
    end
    
    T1 --> Des
    Des --> Regs
    Regs -->|Region 0| Source1
    Regs -->|Region 1| Source2
    
    style T1 stroke-width:2px
```

MNN also provides a `FuseWrap` utility to match and merge these regions to optimize memory access patterns [source/core/TensorUtils.hpp:190-198]().

Sources: [source/core/TensorUtils.hpp:41-50](), [source/core/TensorUtils.hpp:89-114](), [source/core/TensorUtils.cpp:35-44](), [source/core/TensorUtils.hpp:190-198]()

---

## Memory Allocation Architecture

MNN provides several allocator implementations to handle different lifecycle and hardware requirements.

### Allocator Types

| Class | Strategy | Typical Use Case | Source |
|-------|----------|------------------|--------|
| `EagerBufferAllocator` | Immediate allocation | Static weights, constants | [source/core/BufferAllocator.cpp:201-222]() |
| `DeferBufferAllocator` | Deferred allocation | Dynamic activations (memory optimization) | [source/core/BufferAllocator.hpp:205-220]() |
| `MmapAllocator` | Memory-mapped files | Large LLM weights on disk | [source/core/BufferAllocator.cpp:66-78]() |
| `DefaultAllocator` | Aligned system malloc | Standard CPU heap memory | [source/core/BufferAllocator.cpp:50-58]() |

### Memory Mapping (mmap)
For Large Language Models (LLMs) and Diffusion models, MNN uses `MmapAllocator` to map model files directly into the address space. This allows the OS to manage page-ins/outs, significantly reducing the RAM footprint. It supports syncing via `MNNMmapSync` and file management via `MNNOpenFile`/`MNNCloseFile` [source/core/BufferAllocator.cpp:142-160]().

```mermaid
graph LR
    subgraph "Disk Space"
        ModelFile["model.mnn"]
    end
    
    subgraph "MmapAllocator"
        FileHandle["MNNOpenFile"]
        MapCall["MNNMmapFile"]
    end
    
    subgraph "Process Address Space"
        StaticTensor["Static Tensor Weights"]
    end
    
    ModelFile <..> FileHandle
    FileHandle --> MapCall
    MapCall --> StaticTensor
```

Sources: [source/core/BufferAllocator.cpp:50-160](), [source/core/BufferAllocator.hpp:113-220]()

---

## Buffer Management and Pooling

MNN implements sophisticated pooling to minimize fragmentation and allocation overhead.

### SingleBufferWithAllocator
This class manages a single large contiguous block of memory and sub-allocates chunks from it. It is primarily used for dynamic memory during session execution [source/core/BufferAllocator.hpp:196-204]().

**Allocation Logic:**
1. **Search**: Look for a free chunk in the `mFreeList` that satisfies the size and alignment requirements [source/core/BufferAllocator.cpp:211-222]().
2. **Split**: If a found chunk is significantly larger than requested, it is split into a used portion and a remaining free portion [source/core/BufferAllocator.cpp:183-184]().
3. **Grow**: If no chunk is found, the underlying root allocator is called to provide a new block [source/core/BufferAllocator.cpp:223-230]().

### Thread-Safe Allocation
`EagerBufferAllocator` supports "groups" and "barriers" for multi-threaded backends. Different groups (threads) can allocate from the same allocator without conflicting, provided they stay within their assigned memory regions [source/core/BufferAllocator.hpp:157-168]().

Sources: [source/core/BufferAllocator.hpp:157-168](), [source/core/BufferAllocator.hpp:196-204](), [source/core/BufferAllocator.cpp:211-230]()

---

## Code Entity Mapping

The following diagrams bridge the gap between logical memory concepts and specific code entities in the MNN framework.

### Tensor Memory Ownership
```mermaid
graph BT
    subgraph "Code Entity Space"
        Native["Tensor::InsideDescribe::NativeInsideDescribe"]
        Inside["Tensor::InsideDescribe"]
        T["MNN::Tensor"]
        MemObj["MNN::Backend::MemObj"]
        Chunk["MNN::MemChunk"]
    end

    T -->|"mDescribe"| Inside
    Inside -->|"mContent"| Native
    Inside -->|"mem"| MemObj
    MemObj -->|"chunk"| Chunk
    Native -->|"mSharedMem"| MemObj
```
Sources: [source/core/Tensor.cpp:20-30](), [source/core/TensorUtils.hpp:114-116](), [source/core/TensorUtils.hpp:112]()

### Memory Allocation Data Flow
```mermaid
sequenceDiagram
    participant VAR as "Express::Variable"
    participant EXPR as "Express::Expr"
    participant EXEC as "Express::Executor"
    participant BACK as "MNN::Backend"
    participant ALLOC as "MNN::BufferAllocator"

    VAR->>EXPR: getInfo()
    EXPR->>EXEC: makeCache()
    EXEC->>BACK: onResize()
    BACK->>ALLOC: alloc(size, separate, align)
    ALLOC->>ALLOC: getFromFreeList()
    ALLOC-->>BACK: MemChunk
    BACK-->>EXEC: MemObj
```
Sources: [source/express/Expr.cpp:84-95](), [source/express/Expr.cpp:157-184](), [source/core/BufferAllocator.cpp:201-222]()

---

## Advanced Memory Features

### Layout and Strides
MNN supports multiple data layouts. The `setLinearLayout` function calculates strides based on dimensions and the `NC4HW4` format requirements (where the channel dimension is padded to multiples of 4) [source/core/TensorUtils.cpp:140-152]().

```cpp
// From TensorUtils.cpp:140-152
void TensorUtils::setLinearLayout(Tensor* tensor) {
    auto& buffer = tensor->buffer();
    int size     = 1;
    for (int i = 0; i < buffer.dimensions; ++i) {
        auto index  = buffer.dimensions - i - 1;
        auto extent = buffer.dim[index].extent;
        // Padding for NC4HW4
        if (1 == index && tensor->mDescribe->mContent->dimensionFormat == MNN_DATA_FORMAT_NC4HW4) {
            extent = ROUND_UP(extent, 4);
        }
        buffer.dim[index].stride = size;
        size *= extent;
    }
}
```

### KV Cache Management (LLM Specific)
In Transformer models, the KV Cache is managed as a specialized memory block. The `CPUAttention` implementation handles the masking and quantization of these cached tensors, utilizing modes like `Int8`, `TQ3`, or `TQ4` to reduce memory bandwidth [source/backend/cpu/CPUAttention.cpp:156-181](). For shared KV caches across layers, MNN uses a `kvAttentionRegistry` to clone executions and reuse buffers [source/express/module/StaticModule.cpp:58-148]().

Sources: [source/core/TensorUtils.cpp:140-152](), [source/backend/cpu/CPUAttention.cpp:156-181](), [source/express/module/StaticModule.cpp:58-148]()

---

# Page: Express API and Computation Graphs

# Express API and Computation Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cpp/Module.md](docs/cpp/Module.md)
- [express/Expr.cpp](express/Expr.cpp)
- [express/MathOp.cpp](express/MathOp.cpp)
- [express/NeuralNetWorkOp.cpp](express/NeuralNetWorkOp.cpp)
- [express/RuntimeAttr.hpp](express/RuntimeAttr.hpp)
- [express/Utils.cpp](express/Utils.cpp)
- [express/module/Module.cpp](express/module/Module.cpp)
- [express/module/ModuleInside.hpp](express/module/ModuleInside.hpp)
- [express/module/PipelineModule.cpp](express/module/PipelineModule.cpp)
- [express/module/StaticModule.cpp](express/module/StaticModule.cpp)
- [include/MNN/expr/Expr.hpp](include/MNN/expr/Expr.hpp)
- [include/MNN/expr/MathOp.hpp](include/MNN/expr/MathOp.hpp)
- [include/MNN/expr/Module.hpp](include/MNN/expr/Module.hpp)
- [include/MNN/expr/NeuralNetWorkOp.hpp](include/MNN/expr/NeuralNetWorkOp.hpp)
- [include/MNN/plugin/PluginKernel.hpp](include/MNN/plugin/PluginKernel.hpp)
- [schema/default/TensorflowOp.fbs](schema/default/TensorflowOp.fbs)
- [source/backend/cpu/CPUArgMax.cpp](source/backend/cpu/CPUArgMax.cpp)
- [source/backend/cpu/CPUAttention.cpp](source/backend/cpu/CPUAttention.cpp)
- [source/backend/cpu/CPULinSpace.cpp](source/backend/cpu/CPULinSpace.cpp)
- [source/backend/cpu/CPUPlugin.cpp](source/backend/cpu/CPUPlugin.cpp)
- [source/backend/cpu/CPUTopKV2.cpp](source/backend/cpu/CPUTopKV2.cpp)
- [source/backend/cpu/CPUTopKV2.hpp](source/backend/cpu/CPUTopKV2.hpp)
- [source/backend/cpu/riscv/rvv/MNNExpC8.cpp](source/backend/cpu/riscv/rvv/MNNExpC8.cpp)
- [source/backend/cpu/riscv/rvv/MNNSiLu.cpp](source/backend/cpu/riscv/rvv/MNNSiLu.cpp)
- [source/core/Tensor.cpp](source/core/Tensor.cpp)
- [source/geometry/GeometryOPRegister.cpp](source/geometry/GeometryOPRegister.cpp)
- [source/geometry/GeometryShape.cpp](source/geometry/GeometryShape.cpp)
- [source/geometry/GeometryTopK.cpp](source/geometry/GeometryTopK.cpp)
- [source/shape/ShapeReshape.cpp](source/shape/ShapeReshape.cpp)
- [source/shape/ShapeShape.cpp](source/shape/ShapeShape.cpp)
- [test/expr/ExprResizeTest.cpp](test/expr/ExprResizeTest.cpp)
- [test/expr/ZeroShapeTest.cpp](test/expr/ZeroShapeTest.cpp)
- [test/grad/InterpGradTest.cpp](test/grad/InterpGradTest.cpp)
- [test/op/ArgMaxTest.cpp](test/op/ArgMaxTest.cpp)
- [test/op/CastTest.cpp](test/op/CastTest.cpp)
- [test/op/Conv2DBackPropFilterTest.cpp](test/op/Conv2DBackPropFilterTest.cpp)
- [test/op/CropAndResizeTest.cpp](test/op/CropAndResizeTest.cpp)
- [test/op/DeconvolutionTest.cpp](test/op/DeconvolutionTest.cpp)
- [test/op/LinSpaceTest.cpp](test/op/LinSpaceTest.cpp)
- [test/op/ReshapeTest.cpp](test/op/ReshapeTest.cpp)
- [test/op/ShapeTest.cpp](test/op/ShapeTest.cpp)
- [test/op/UnaryTest.cpp](test/op/UnaryTest.cpp)
- [test/plugin/PluginMatMulImpl.cpp.s](test/plugin/PluginMatMulImpl.cpp.s)
- [tools/converter/source/onnx/ShapeOnnx.cpp](tools/converter/source/onnx/ShapeOnnx.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxNonMaxSuppression.cpp](tools/converter/source/optimizer/onnxextra/OnnxNonMaxSuppression.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxPad.cpp](tools/converter/source/optimizer/onnxextra/OnnxPad.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxTopK.cpp](tools/converter/source/optimizer/onnxextra/OnnxTopK.cpp)
- [tools/converter/source/optimizer/postconvert/AddTensorFormatConverter.cpp](tools/converter/source/optimizer/postconvert/AddTensorFormatConverter.cpp)
- [tools/cpp/ConvertToFullQuant.hpp](tools/cpp/ConvertToFullQuant.hpp)
- [tools/cpp/ExprDebug.hpp](tools/cpp/ExprDebug.hpp)
- [tools/train/source/nn/NN.cpp](tools/train/source/nn/NN.cpp)
- [transformers/llm/export/utils/lora.py](transformers/llm/export/utils/lora.py)

</details>



## Purpose and Scope

The MNN Express API provides a high-level framework for constructing and manipulating dynamic computation graphs. It serves as an abstraction layer above the low-level Interpreter API, offering variable-based graph construction with automatic shape inference, lazy evaluation, and graph optimization capabilities.

**Key distinctions:**
- For low-level static model execution with sessions, see **Backend System and Runtime (2.1)**.
- For model conversion and graph optimization pipelines, see **Model Conversion and Optimization (5)**.
- For specialized Large Language Model (LLM) execution, see **LLM Engine Architecture (7.1)**.

The Express framework is primarily used for:
1.  **Dynamic graph construction** - Building computation graphs programmatically with runtime shape inference.
2.  **Model conversion** - Transforming models from external frameworks (TensorFlow, ONNX, etc.) via graph manipulation.
3.  **Graph optimization** - Applying fusion patterns and transformations before serialization.
4.  **Training and inference** - Supporting both forward and backward computation.

---

## Core Type System

### Variable and Expression Hierarchy

MNN Express uses a handle-based system where `VARP` (Variable Pointer) and `EXPRP` (Expression Pointer) manage the lifecycle of graph entities.

**Entity Association Diagram**
```mermaid
graph TB
    subgraph "Natural Language Space"
        VarLabel["Variable (Handle)"]
        OpLabel["Operation (Node)"]
        InfoLabel["Metadata"]
    end

    subgraph "Code Entity Space"
        VARP["VARP<br/>(shared_ptr&lt;Variable&gt;)"]
        Variable["Variable<br/>(express/Expr.cpp)"]
        EXPRP["EXPRP<br/>(shared_ptr&lt;Expr&gt;)"]
        Expr["Expr<br/>(express/Expr.cpp)"]
        Info["Variable::Info<br/>(include/MNN/expr/Expr.hpp)"]
    end
    
    VarLabel --- VARP
    OpLabel --- Expr
    InfoLabel --- Info

    VARP -->|"dereferences to"| Variable
    Variable -->|"mFrom"| EXPRP
    Variable -->|"mFromIndex"| Expr
    EXPRP -->|"dereferences to"| Expr
    Expr -->|"mInputs<br/>(vector&lt;VARP&gt;)"| Variable
    Expr -->|"mTo<br/>(vector&lt;WeakEXPRP&gt;)"| Expr
    
    Variable -->|"contains"| Info
    
    Op["const Op*<br/>(MNN_generated.h)"]
    Expr -->|"mOp"| Op
    
    Inside["Expr::Inside<br/>(express/Utils.hpp)"]
    Expr -->|"mInside"| Inside
```

**Sources:** [express/Expr.cpp:44-125](), [include/MNN/expr/Expr.hpp:34-108](), [include/MNN/expr/Expr.hpp:189-239](), [express/Utils.cpp:25-40]()

### Expression Input Types

Expressions are categorized by their data source, controlled by `VARP::InputType`:

| Type | Purpose | Tensor Usage | Example Use Case |
| :--- | :--- | :--- | :--- |
| `CONSTANT` | Immutable constant data | `Tensor::InsideDescribe::CONSTANT` | Model weights, bias tensors |
| `INPUT` | Mutable input placeholder | `Tensor::InsideDescribe::INPUT` | Network inputs, dynamic shapes |
| `TRAINABLE` | Learnable parameters | `Tensor::InsideDescribe::TRAINABLE` | Weights updated during training |

**Sources:** [express/Expr.cpp:167-175](), [include/MNN/expr/Expr.hpp:84-88]()

---

## Graph Construction API

### Creating Expressions and Variables

MNN provides factory methods to create variables from raw data, existing tensors, or operations.

```mermaid
graph LR
    A["Expr::create variants"]
    
    A --> B["create(Tensor*, bool own)<br/>From existing tensor"]
    A --> C["create(Variable::Info, void*, InputType, MemoryType)<br/>From raw data"]
    A --> D["create(OpT*, vector&lt;VARP&gt;, outputSize)<br/>From OpT structure"]
    
    B --> B1["Used for: CONSTANT tensors"]
    C --> C1["Used for: INPUT/TRAINABLE"]
    D --> D1["Used for: Neural Network Ops"]
```

**Memory management modes** (for data-based creation):
*   `COPY`: Allocate and copy data - safe but slower.
*   `MOVE`: Take ownership of pointer (must be `MNNMemoryAllocAlign` allocated).
*   `REF`: Reference external memory - `Tensor::InsideDescribe::MEMORY_OUTSIDE`.

**Sources:** [express/Expr.cpp:147-203](), [include/MNN/expr/Expr.hpp:192-204]()

### Neural Network Op Construction

The `NeuralNetWorkOp.cpp` file provides a functional interface for building common layers like Convolution and Pooling.

| Function | Description | Implementation |
| :--- | :--- | :--- |
| `_Input()` | Creates an input placeholder | [express/NeuralNetWorkOp.cpp:54-60]() |
| `_Const()` | Creates a constant variable | [express/NeuralNetWorkOp.cpp:77-83]() |
| `_Conv()` | Creates a Convolution expression | [express/NeuralNetWorkOp.cpp:127-169]() |
| `_InnerProduct()` | Creates fully connected layer | [express/NeuralNetWorkOp.cpp:109-125]() |
| `_TrainableParam()` | Creates a learnable parameter | [express/NeuralNetWorkOp.cpp:99-103]() |

**Sources:** [express/NeuralNetWorkOp.cpp:1-201](), [include/MNN/expr/NeuralNetWorkOp.hpp:1-125]()

---

## Shape Inference and Lazy Evaluation

### Shape Requirement System

The `requireInfo()` mechanism determines when shape information is available. If an expression can be decomposed, it may trigger graph rewrites.

```mermaid
graph TD
    Start["requireInfo() called"]
    
    Start --> CheckDirty{"mInfoDirty?"}
    CheckDirty -->|false| ReturnTrue["return true<br/>(already computed)"]
    CheckDirty -->|true| CheckOp{"mOp == nullptr?"}
    
    CheckOp -->|true| CheckDim["Check for unknown dims<br/>(HasUnknownDim)"]
    CheckDim --> ReturnDimResult["return !HasUnknownDim"]
    
    CheckOp -->|false| ComputeInfo["ExecutorScope::Current()<br/>->computeInfo(this)"]
    ComputeInfo -->|NO_ERROR| MarkClean["mInfoDirty = false<br/>return true"]
    ComputeInfo -->|error| Fail["return false"]
```

**Sources:** [express/Expr.cpp:308-364](), [express/Expr.cpp:35-42]()

### Content Computation and Caching

Variables support lazy content evaluation. When `readMap()` or `writeMap()` is called, the Express framework ensures the graph is executed.

1.  **Cache Creation**: Triggered on first access if `mContentDirty` is true.
2.  **Session Execution**: `ExecutorScope::makeCache` builds an internal session to run the subgraph [express/Expr.cpp:86-88]().
3.  **Synchronization**: `inputTensor->wait(MNN::Tensor::MAP_TENSOR_READ, true)` ensures hardware execution is complete [express/Expr.cpp:106-106]().

**Sources:** [express/Expr.cpp:84-108](), [express/Utils.cpp:170-202]()

---

## Module API

The `Module` class provides a high-level interface built on top of Express, wrapping serialized models or subgraphs for simplified execution.

### Module Structure and Parameters

A `Module` can contain children modules and parameters (trainable `VARP`).

**Module Code Entity Diagram**
```mermaid
graph BT
    subgraph "Implementation Classes"
        NetModule["NetModule<br/>(express/module/Module.cpp)"]
        StaticModule["StaticModule<br/>(express/module/StaticModule.cpp)"]
        PipelineModule["PipelineModule<br/>(express/module/PipelineModule.cpp)"]
        ExprModule["ExprModule<br/>(express/module/PipelineModule.cpp)"]
    end
    
    NetModule --|> Module["Module Interface"]
    StaticModule --|> Module
    PipelineModule --|> Module
    ExprModule --|> Module
    
    Module -->|"mChildren"| Module
    Module -->|"mParameters"| VARP
```

**Key Functions:**
*   `Module::load()`: Reconstructs an Express graph from a FlatBuffer Net and wraps it in a Module [express/module/Module.cpp:155-161]().
*   `Module::forward()`: Simplified execution for single-input models [express/module/Module.cpp:79-81]().
*   `Module::parameters()`: Collects all parameters from the module and its children recursively [express/module/Module.cpp:82-86]().
*   `StaticModule::onClone()`: Supports KV Cache sharing by cloning source Attention executions [express/module/StaticModule.cpp:141-147]().

**Sources:** [express/module/Module.cpp:1-147](), [include/MNN/expr/Module.hpp:1-110](), [express/module/StaticModule.cpp:138-148](), [express/module/PipelineModule.cpp:34-68]()

---

## Transformer and Attention Support

MNN Express includes specialized support for Transformer architectures, including fused Attention operations and KV cache management.

### CPU Attention Implementation
The `CPUAttention` component handles the core logic for the Attention operator on CPU backends, supporting features like Flash Attention and KV quantization.

*   **Masking Logic**: `_maskQK` handles Query-Key product masking for both full context (prefill) and right-aligned decoding stages [source/backend/cpu/CPUAttention.cpp:35-88]().
*   **KV Quantization**: Supports `Int8`, `TQ3`, and `TQ4` quantization modes for Key and Value caches [source/backend/cpu/CPUAttention.cpp:156-184]().
*   **Flash Attention**: Enabled via `attentionOption` hint in the CPU runtime [source/backend/cpu/CPUAttention.cpp:151-152]().

**Sources:** [source/backend/cpu/CPUAttention.cpp:35-184](), [source/backend/cpu/CPUAttention.cpp:146-201]()

---

## Tensor Management in Express

Express variables wrap `MNN::Tensor` objects. Layout conversions (NCHW, NHWC, NC4HW4) are handled via `_Convert` and `_Transpose` ops.

### Dimension Formats and Layout

| Format | Description | Code Symbol |
| :--- | :--- | :--- |
| `NCHW` | Batch-Channel-Height-Width | `MNN_DATA_FORMAT_NCHW` |
| `NHWC` | Batch-Height-Width-Channel | `MNN_DATA_FORMAT_NHWC` |
| `NC4HW4` | MNN's internal packed format | `MNN_DATA_FORMAT_NC4HW4` |

**Sources:** [source/core/Tensor.cpp:32-44](), [express/Utils.cpp:57-62]()

### Data Flow for Output Mapping

When mapping a variable's output to host memory via `Executor::ComputeCache::mapOutput`:
1.  **Backend Sync**: If the tensor is on a device, `backend->onSync` is triggered [express/Utils.cpp:190-190]().
2.  **Memory Allocation**: If not already present, host memory is allocated via `Utils::allocMemoryForHostTensor` [express/Utils.cpp:201-201]().
3.  **Data Copy**: Content is transferred from the internal backend tensor to the destination host tensor.

**Sources:** [express/Utils.cpp:170-202](), [source/core/Tensor.cpp:187-194]()

---

# Page: Hardware Backends

# Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/CPUBackend.cpp](source/backend/cpu/CPUBackend.cpp)
- [source/backend/cpu/CPUBackend.hpp](source/backend/cpu/CPUBackend.hpp)
- [source/backend/cpu/CPUBinary.cpp](source/backend/cpu/CPUBinary.cpp)
- [source/backend/cpu/CPUBinary.hpp](source/backend/cpu/CPUBinary.hpp)
- [source/backend/cpu/CPUMatMul.cpp](source/backend/cpu/CPUMatMul.cpp)
- [source/backend/cpu/CPUMatMul.hpp](source/backend/cpu/CPUMatMul.hpp)
- [source/backend/cpu/CPURaster.cpp](source/backend/cpu/CPURaster.cpp)
- [source/backend/cpu/CPURaster.hpp](source/backend/cpu/CPURaster.hpp)
- [source/backend/cpu/ThreadPool.cpp](source/backend/cpu/ThreadPool.cpp)
- [source/backend/cpu/ThreadPool.hpp](source/backend/cpu/ThreadPool.hpp)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/core/Concurrency.h](source/core/Concurrency.h)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [test/core/ThreadPoolTest.cpp](test/core/ThreadPoolTest.cpp)
- [test/speed/MatMulSpeed.cpp](test/speed/MatMulSpeed.cpp)

</details>



This page documents MNN's multi-backend architecture that enables inference across diverse hardware accelerators including CPUs, GPUs, and NPUs. The abstraction layer allows a single model to execute efficiently on different hardware while maintaining a consistent API.

For details on model conversion and optimization, see [Model Conversion and Optimization](#5). For build configuration options that enable specific backends, see [CMake Build Configuration](#4.1).

---

## Backend Abstraction Layer

MNN implements a factory-based backend system where each hardware target provides a `Runtime` and `Backend` implementation. The `Runtime` manages shared resources (thread pools, memory allocators), while `Backend` handles per-inference-session resources and creates hardware-specific operation implementations.

### Backend System Interface

The core of the hardware abstraction is defined in the `Backend` class, which defines how memory is acquired and how executions are created [source/core/Backend.hpp:89-145]().

| Method | Role |
| :--- | :--- |
| `onCreate` | Factory method to create an `Execution` (kernel) for a specific `Op` [source/core/Backend.hpp:163-164](). |
| `onAcquire` | Allocates hardware-specific memory for a `Tensor` [source/core/Backend.hpp:218](). |
| `onExecuteBegin/End` | Hooks for synchronization and command buffer submission [source/core/Backend.hpp:180-184](). |
| `onResizeEnd` | Called when tensor shapes change to re-allocate or re-tune kernels [source/core/Backend.hpp:175](). |

### System Architecture Diagram

This diagram maps the abstract backend interface to concrete system implementations and their primary internal components.

```mermaid
graph TD
    subgraph "Backend Interface [Backend.hpp]"
        B["Backend"]
        R["Runtime"]
    end

    subgraph "CPU Implementation [CPUBackend.cpp]"
        CPUB["CPUBackend"]
        CPUR["CPURuntime"]
        TP["ThreadPool"]
        CF["CoreFunctions"]
    end

    subgraph "Memory Management"
        BA["BufferAllocator"]
        MO["MemObj"]
    end

    B -- "Inherited by" --> CPUB
    R -- "Inherited by" --> CPUR
    CPUB -- "Uses" --> CF
    CPUR -- "Manages" --> TP
    CPUB -- "Allocates via" --> BA
    BA -- "Returns" --> MO
```

**Sources:** [source/core/Backend.hpp:89-184](), [source/backend/cpu/CPUBackend.hpp:27-106](), [source/backend/cpu/CPUBackend.cpp:46-114]()

---

## CPU Backend

The CPU backend is the primary execution target, supporting extensive optimizations for ARM (NEON, SME2), x86 (SSE, AVX), and RISC-V. It manages thread pools and dispatches to architecture-specific kernels.

For details, see [CPU Backend](#3.1).

### CPU Runtime and Threading
MNN provides its own thread pool implementation by default (`MNN_USE_THREAD_POOL`), though it can be configured to use OpenMP via `MNN_OPENMP` [CMakeLists.txt:48-49](). The `CPURuntime` manages thread affinity to bind tasks to specific cores (e.g., "big" vs "little" cores on mobile) via `_bindCPUCore` and `_validateCpuIds` [source/backend/cpu/CPUBackend.cpp:81-114](), [source/backend/cpu/CPUBackend.cpp:126-205]().

### SIMD and Architecture Optimizations
MNN detects CPU features at runtime to select the best available kernels:
*   **ARM:** Supports NEON, BF16, and **SME2** (Scalable Matrix Extension) for high-performance matrix operations [source/backend/cpu/arm/CMakeLists.txt:40-45]().
*   **KleidiAI:** Integration with ARM's KleidiAI library provides highly optimized INT4/INT8 quantization kernels for LLM acceleration [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:35-81]().
*   **x86:** Supports SSE, AVX2, and AVX512 [CMakeLists.txt:72-73]().

### Convolution Strategies
The CPU backend implements various convolution algorithms via `ConvolutionFloatFactory`:
*   **Winograd:** For 3x3 convolutions to reduce multiplication count.
*   **Strassen:** For large matrix multiplications [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:13-14]().
*   **Tiled:** General purpose optimized implementations like `DenseConvolutionTiledExecutor` [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:158-165]().

**Sources:** [source/backend/cpu/CPURuntime.cpp:206-215](), [source/backend/cpu/arm/CMakeLists.txt:32-55](), [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:121-166](), [source/backend/cpu/ThreadPool.cpp:19-33]()

---

## GPU Backends

GPU backends provide massive parallelism for vision and transformer models. MNN supports Metal, OpenCL, and Vulkan.

For details, see [GPU Backends](#3.2).

### Metal Backend (iOS/macOS)
The Metal backend is optimized for Apple Silicon. It features:
*   **Hardware Matrix Support:** Uses `MNN_METAL_TENSOR` for Metal 4 tensor instructions [CMakeLists.txt:86]().
*   **Precision Control:** Supports specialized float16 and float32 storage paths.
*   **Attention Kernels:** High-performance Flash Attention implementations for transformer-based models.

### OpenCL and Vulkan
*   **OpenCL:** Supports image and buffer memory modes, with auto-tuning for local work group sizes. Can be linked via system library or `dlopen` [CMakeLists.txt:43]().
*   **Vulkan:** Uses compute shaders for cross-platform GPU acceleration.

**Sources:** [CMakeLists.txt:43-86](), [source/core/Backend.hpp:95-100]()

---

## NPU and Specialized Backends

NPU backends delegate computation to dedicated AI hardware, often providing the best performance-per-watt on mobile devices.

For details, see [NPU and Specialized Backends](#3.3).

### Supported NPU Frameworks
*   **Qualcomm QNN:** Targets Snapdragon Hexagon NPUs. MNN supports C++20 for QNN builds on MSVC [CMakeLists.txt:24-28]().
*   **Apple CoreML:** Utilizes the Apple Neural Engine (ANE).
*   **Huawei HIAI:** For Kirin-based NPU acceleration.
*   **Android NNAPI:** A generic interface for various Android-based accelerators.

### Specialized Accelerators
*   **CUDA/TensorRT:** High-performance backends for NVIDIA GPUs.
*   **NeuroPilot:** For MediaTek APU acceleration.

**Sources:** [CMakeLists.txt:24-28](), [source/core/Backend.hpp:95-100]()

---

## Hardware-Software Mapping

The following diagram illustrates how high-level hardware features are mapped to specific code entities and instructions within the MNN codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CPU Thread Affinity"]
        B["ARM SME2 Acceleration"]
        C["LLM Weight Quantization"]
    end

    subgraph "Code Entity Space"
        A --> CPUR["CPURuntime::_bindCPUCore"]
        A --> AFF["MNNSetSchedAffinity"]
        
        B --> SME_DEF["MNN_SME2"]
        B --> SME_ASM["sme2_asm/*.s"]
        
        C --> KAI["KleidiAIConvInt8"]
        C --> LOW_MEM["MNN_LOW_MEMORY"]
    end

    subgraph "Implementation Details"
        CPUR -- "Calls" --> AFF
        SME_DEF -- "Enables" --> SME_ASM
        LOW_MEM -- "Triggers" --> KAI
    end
```

**Sources:** [source/backend/cpu/CPUBackend.cpp:81-114](), [source/backend/cpu/arm/CMakeLists.txt:40-46](), [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:69-81](), [CMakeLists.txt:83-85]()

---

# Page: CPU Backend

# CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/backend/cpu/CPUBackend.cpp](source/backend/cpu/CPUBackend.cpp)
- [source/backend/cpu/CPUBackend.hpp](source/backend/cpu/CPUBackend.hpp)
- [source/backend/cpu/CPUBinary.cpp](source/backend/cpu/CPUBinary.cpp)
- [source/backend/cpu/CPUBinary.hpp](source/backend/cpu/CPUBinary.hpp)
- [source/backend/cpu/CPUMatMul.cpp](source/backend/cpu/CPUMatMul.cpp)
- [source/backend/cpu/CPUMatMul.hpp](source/backend/cpu/CPUMatMul.hpp)
- [source/backend/cpu/CPURaster.cpp](source/backend/cpu/CPURaster.cpp)
- [source/backend/cpu/CPURaster.hpp](source/backend/cpu/CPURaster.hpp)
- [source/backend/cpu/CPURuntime.cpp](source/backend/cpu/CPURuntime.cpp)
- [source/backend/cpu/CPURuntime.hpp](source/backend/cpu/CPURuntime.hpp)
- [source/backend/cpu/ThreadPool.cpp](source/backend/cpu/ThreadPool.cpp)
- [source/backend/cpu/ThreadPool.hpp](source/backend/cpu/ThreadPool.hpp)
- [source/backend/cpu/riscv/rvv/MNNGemmInt8AddBiasScale_16x4_Unit_RVV.cpp](source/backend/cpu/riscv/rvv/MNNGemmInt8AddBiasScale_16x4_Unit_RVV.cpp)
- [source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp)
- [source/core/Concurrency.h](source/core/Concurrency.h)
- [test/core/ThreadPoolTest.cpp](test/core/ThreadPoolTest.cpp)
- [test/speed/MatMulSpeed.cpp](test/speed/MatMulSpeed.cpp)

</details>



The CPU Backend is MNN's default execution backend that implements neural network operations on CPU hardware. It provides thread-parallel execution, SIMD-optimized kernels, and flexible memory management for running models on ARM, x86, RISC-V, and other CPU architectures.

For platform-specific SIMD optimizations, see [ARM Optimizations and KleidiAI Integration](#3.1.2) and [x86/x64 Optimizations](#3.1.3). For specific operator implementations, see [Convolution and Matrix Multiplication](#3.1.4) and [Attention Operations](#3.1.5). For GPU alternatives, see [GPU Backends](#3.2).

## Architecture Overview

The CPU Backend consists of two primary classes: `CPURuntime` manages backend-level resources (thread pools, memory allocators), while `CPUBackend` handles per-session execution and operator creation.

```mermaid
graph TB
    subgraph "Runtime Layer"
        CPURuntime["CPURuntime<br/>source/backend/cpu/CPUBackend.hpp:27"]
        StaticAlloc["mStaticAllocator<br/>EagerBufferAllocator<br/>Weights/Constants"]
        DynamicAlloc["mDynamic[2]<br/>SingleBufferWithAllocator<br/>Activations/Temp"]
        ThreadPoolObj["mThreadPool<br/>ThreadPool*<br/>Worker Threads"]
    end
    
    subgraph "Backend Layer"
        CPUBackend["CPUBackend<br/>source/backend/cpu/CPUBackend.hpp:106"]
        DmaInfo["mDmaInfo<br/>DynamicAllocator<br/>Per-session allocators"]
        Cache["mCache<br/>CPUResizeCache<br/>Tensor format cache"]
        CoreFuncs["mCoreFunctions<br/>CoreFunctions*<br/>SIMD kernels"]
    end
    
    subgraph "Operator Layer"
        OpCreator["Creator*<br/>gCreator map<br/>OpType → Creator"]
        Execution["Execution instances<br/>CPUMatMul/CPUBinary/etc"]
        OpExecution["onResize() → onExecute()"]
    end
    
    CPURuntime -->|onCreate| CPUBackend
    CPURuntime --> StaticAlloc
    CPURuntime --> DynamicAlloc
    CPURuntime --> ThreadPoolObj
    
    CPUBackend --> DmaInfo
    CPUBackend --> Cache
    CPUBackend --> CoreFuncs
    CPUBackend -->|onCreate| OpCreator
    OpCreator -->|creates| Execution
    Execution --> OpExecution
    
    DmaInfo -.->|references| DynamicAlloc
```

**Diagram: CPU Backend Class Hierarchy**

The design separates global resources (managed by `CPURuntime`) from per-session resources (managed by `CPUBackend`), enabling multiple sessions to share thread pools and memory allocators efficiently.

Sources: [source/backend/cpu/CPUBackend.hpp:27-82](), [source/backend/cpu/CPUBackend.hpp:106-206](), [source/backend/cpu/CPUBackend.cpp:222-243](), [source/backend/cpu/CPUBackend.cpp:448-515]()

## CPURuntime: Resource Management

`CPURuntime` is the factory class that manages backend-level resources and creates `CPUBackend` instances. It implements the `Runtime` interface defined in the core architecture.

### Initialization and Configuration

`CPURuntime` initialization occurs through the constructor and `onReset()`:

```mermaid
graph LR
    Constructor["CPURuntime()<br/>source/backend/cpu/CPUBackend.cpp:222"] --> InitAlloc["Initialize<br/>mStaticAllocator<br/>mDynamic[2]"]
    InitAlloc --> SetConfig["Set from<br/>BackendConfig:<br/>precision/power/memory"]
    
    OnReset["onReset()<br/>source/backend/cpu/CPUBackend.cpp:206"] --> ValidateCPU["_validateCpuIds()<br/>source/backend/cpu/CPUBackend.cpp:126"]
    ValidateCPU --> ResetPool["_resetThreadPool()<br/>source/backend/cpu/CPUBackend.cpp:115"]
    ResetPool --> BindCore["_bindCPUCore()<br/>source/backend/cpu/CPUBackend.cpp:81"]
```

**Diagram: CPURuntime Initialization Flow**

Key configuration parameters:
- **Thread count**: Set via `info.numThread` or `onReset()`, clamped to `[1, MAX_THREAD_NUMBER]` (32) [source/backend/cpu/CPUBackend.cpp:33](), [source/backend/cpu/CPUBackend.cpp:117]().
- **Power mode**: `BackendConfig::Power_Low` (little cores), `BackendConfig::Power_High` (big cores) [source/backend/cpu/CPUBackend.cpp:186-204]().
- **Precision mode**: `Precision_Normal` (FP32), `Precision_Low` (FP16 on ARM82), `Precision_Low_BF16` (BF16) [source/backend/cpu/CPUBackend.cpp:210-212]().
- **Memory mode**: `Memory_Normal`, `Memory_Low` (reduce temp buffers) [source/backend/cpu/CPUBackend.cpp:211]().

Sources: [source/backend/cpu/CPUBackend.cpp:222-243](), [source/backend/cpu/CPUBackend.cpp:206-220](), [source/backend/cpu/CPUBackend.cpp:33-117]()

### Thread Pool Management

`CPURuntime` manages thread pools through the `ThreadPool` class when `MNN_USE_THREAD_POOL` is defined:

```mermaid
graph TB
    subgraph "Thread Pool Lifecycle"
        Init["ThreadPool::init()<br/>source/backend/cpu/ThreadPool.cpp:19"]
        Acquire["acquireWorkIndex()<br/>source/backend/cpu/ThreadPool.cpp:92"]
        Active["active()<br/>source/backend/cpu/ThreadPool.cpp:110"]
        Enqueue["enqueue(task, index)<br/>source/backend/cpu/ThreadPool.cpp:121"]
        Deactive["deactive()<br/>source/backend/cpu/ThreadPool.cpp:117"]
        Release["releaseWorkIndex()<br/>source/backend/cpu/ThreadPool.cpp:102"]
    end
    
    subgraph "Runtime Integration"
        ConcurBegin["onConcurrencyBegin()<br/>source/backend/cpu/CPUBackend.cpp:389"]
        ConcurEnd["onConcurrencyEnd()<br/>source/backend/cpu/CPUBackend.cpp:411"]
    end
    
    Init --> Acquire
    Acquire --> Active
    Active --> Enqueue
    Enqueue --> Deactive
    Deactive --> Release
    
    ConcurBegin -.->|calls| Acquire
    ConcurBegin -.->|calls| Active
    ConcurEnd -.->|calls| Deactive
    ConcurEnd -.->|calls| Release
```

**Diagram: Thread Pool Lifecycle**

The thread pool uses a global singleton pattern indexed by CPU mask [source/backend/cpu/ThreadPool.cpp:17-43]():
- **Worker threads**: Created in constructor, run until `mStop` flag set [source/backend/cpu/ThreadPool.cpp:59-72]().
- **Task slots**: Maximum 2 concurrent tasks (`MNN_THREAD_POOL_MAX_TASKS`) [source/backend/cpu/ThreadPool.cpp:15]().
- **Work index**: Acquired per session to reserve a task slot [source/backend/cpu/ThreadPool.cpp:92-101]().
- **Active/deactive**: Reference counting to control worker wake state [source/backend/cpu/ThreadPool.cpp:110-119]().

CPU core binding is performed in `_bindCPUCore()` [source/backend/cpu/CPUBackend.cpp:81-114](), which validates CPU IDs and sets thread affinity via `MNNSetSchedAffinity()` [source/backend/cpu/CPURuntime.cpp:136-160]().

Sources: [source/backend/cpu/ThreadPool.cpp:19-175](), [source/backend/cpu/CPUBackend.cpp:81-125](), [source/backend/cpu/CPUBackend.cpp:389-423](), [source/backend/cpu/CPURuntime.cpp:136-160]()

### Memory Allocator Hierarchy

`CPURuntime` maintains separate allocators for static (persistent) and dynamic (per-execution) memory:

```mermaid
graph TB
    subgraph "Static Memory"
        StaticAlloc["mStaticAllocator<br/>EagerBufferAllocator"]
        StaticRaw["mStaticAllocatorRaw<br/>Backup for clear"]
        StaticMmap["mStaticAllocatorMMap<br/>Disk-backed weights"]
    end
    
    subgraph "Dynamic Memory"
        Dynamic0["mDynamic[0]<br/>Primary dynamic"]
        Dynamic1["mDynamic[1]<br/>Secondary for dual-buffer"]
        DynamicMmap["mDynamicMmap[2]<br/>Mmap for features"]
    end
    
    subgraph "Buffer Selection"
        BufferFunc["buffer(index)<br/>source/backend/cpu/CPUBackend.cpp:260"]
        CreateDynamic["createDynamicBufferAlloctor(index)<br/>source/backend/cpu/CPUBackend.cpp:439"]
    end
    
    StaticAlloc -.->|"Mmap path set"| StaticMmap
    StaticAlloc -.->|"onClearBuffer"| StaticRaw
    Dynamic0 -.->|"Mmap path set"| DynamicMmap
    
    BufferFunc -->|"returns"| Dynamic0
    BufferFunc -->|"returns"| Dynamic1
    BufferFunc -->|"or returns"| DynamicMmap
    
    CreateDynamic -->|"creates"| EagerAlloc["EagerBufferAllocator<br/>Immediate allocation"]
    CreateDynamic -->|"or creates"| DeferAlloc["DeferBufferAllocator<br/>Deferred allocation"]
```

**Diagram: Memory Allocator Architecture**

Allocator types:
- **EagerBufferAllocator**: Allocates immediately, used for static and most dynamic memory [source/backend/cpu/CPUBackend.cpp:224]().
- **DeferBufferAllocator**: Defers allocation until `apply()`, enabled via `Runtime::Allocator_Defer`.
- **Mmap allocators**: Created for disk-backed storage to reduce memory footprint [source/backend/cpu/CPUBackend.cpp:274-305]().

Memory-mapped files reduce memory footprint by ~25% for large models [source/backend/cpu/CPUBackend.cpp:34]():
- **Weight mmap**: `hint().weightMemoryPath` → `mStaticAllocatorMMap` [source/backend/cpu/CPUBackend.cpp:283]().
- **Feature mmap**: `hint().midMemoryPath` → `mDynamicMmap` [source/backend/cpu/CPUBackend.cpp:295]().

Sources: [source/backend/cpu/CPUBackend.cpp:222-243](), [source/backend/cpu/CPUBackend.cpp:260-265](), [source/backend/cpu/CPUBackend.cpp:274-305](), [source/backend/cpu/CPUBackend.cpp:439-447]()

## CPUBackend: Session Execution

`CPUBackend` manages per-session execution, including operator creation, memory allocation, and execution lifecycle.

### Backend Creation and Precision Modes

`CPURuntime::onCreate()` creates specialized `CPUBackend` instances based on precision configuration:

```mermaid
graph TD
    OnCreate["CPURuntime::onCreate()<br/>source/backend/cpu/CPUBackend.cpp:267"] --> CheckArm82["ARM82 FP16?<br/>Precision_Low && supportFp16arith"]
    CheckArm82 -->|Yes| CreateArm82["new Arm82Backend<br/>FP16 arithmetic"]
    CheckArm82 -->|No| CheckBF16["BF16 mode?<br/>Precision_Low_BF16"]
    
    CheckBF16 -->|Yes| CreateBF16["new CPUBackend<br/>mCoreFunctions = BF16Functions"]
    CheckBF16 -->|No| CheckAVX2["AVX2 available?<br/>AVX2Backend::isValid()"]
    
    CheckAVX2 -->|Yes| CreateAVX2["new AVX2Backend<br/>x86 optimizations"]
    CheckAVX2 -->|No| CreateDefault["new CPUBackend<br/>Default path"]
    
    CreateArm82 --> SetFunctions["Set mRelatedFunctions<br/>int8MatmulRelatedFunctions"]
    CreateBF16 --> SetFunctions
    CreateAVX2 --> SetFunctions
    CreateDefault --> SetFunctions
```

**Diagram: Backend Creation Decision Tree**

Backend variants:
- **Arm82Backend**: Uses FP16 instructions when `MNN_USE_ARMV82` is defined [source/backend/cpu/CPUBackend.cpp:30-32]().
- **BF16 Backend**: Uses specialized functions for Brain Float16 operations [source/backend/cpu/CPUBackend.cpp:35-37]().
- **AVX2Backend**: x86/x64 with AVX2 SIMD [source/backend/cpu/CPUBackend.cpp:39-41]().
- **Default CPUBackend**: Fallback with NEON (ARM), SSE/AVX (x86), or RVV (RISC-V).

Sources: [source/backend/cpu/CPUBackend.cpp:267-355](), [source/backend/cpu/CPUBackend.cpp:448-515]()

### Operator Creation Pattern

`CPUBackend` uses the Creator pattern to instantiate operators:

```mermaid
graph LR
    subgraph "Registration"
        RegisterOps["registerCPUOps()"]
        AddCreator["CPUBackend::addCreator()<br/>source/backend/cpu/CPUBackend.cpp:430"]
    end
    
    subgraph "Creation"
        OnCreate["CPUBackend::onCreate()<br/>source/backend/cpu/CPUBackend.cpp:720"]
        FindCreator["gCreator->find(opType)"]
        CallCreate["creator->onCreate(inputs, outputs, op, this)"]
    end
    
    RegisterOps --> AddCreator
    AddCreator -->|"OpType → Creator*"| CreatorMap["gCreator map"]
    
    OnCreate --> FindCreator
    FindCreator --> CreatorMap
    CreatorMap --> CallCreate
    CallCreate --> ExecutionInstance["Execution* instance"]
```

**Diagram: Operator Creator Pattern**

Each operator type registers a creator via the `REGISTER_CPU_OP_CREATOR` macro:
- **Creator interface**: `virtual Execution* onCreate(inputs, outputs, op, backend)` [source/backend/cpu/CPUBackend.hpp:148-152]().
- **Registration**: Static initialization adds creators to the internal map [source/backend/cpu/CPUBackend.cpp:47]().
- **Quantization**: Checks tensor data types to select int8 variants [source/backend/cpu/CPUBackend.cpp:49-52]().

Sources: [source/backend/cpu/CPUBackend.cpp:720-751](), [source/backend/cpu/CPUBackend.hpp:148-152](), [source/backend/cpu/CPUBackend.hpp:154]()

### Execution Lifecycle

Operator execution follows a two-phase lifecycle: resize (graph analysis) and execute (computation):

Key lifecycle methods:
- **onResizeBegin()**: Resets dynamic allocator [source/backend/cpu/CPUBackend.cpp:131]().
- **onAcquire()**: Allocates tensor memory, returns `CPUMemObj` [source/backend/cpu/CPUBackend.cpp:118]().
- **onResizeEnd()**: Computes final memory layout [source/backend/cpu/CPUBackend.cpp:132]().
- **onExecuteBegin()**: Prepares for execution [source/backend/cpu/CPUBackend.cpp:125]().
- **onExecute()**: Operators execute computation, often using thread pool [source/backend/cpu/CPUMatMul.cpp:154-166]().

Sources: [source/backend/cpu/CPUBackend.cpp:118-132](), [source/backend/cpu/CPUMatMul.cpp:154-166]()

## Thread Parallelism and Concurrency

### Concurrency Macros

MNN provides platform-agnostic concurrency macros defined in `core/Concurrency.h`:

- **ThreadPool** (`MNN_USE_THREAD_POOL`): Uses `CPUBackend::enqueue()` [source/backend/cpu/CPUBackend.hpp:179-181]().
- **OpenMP** (Android/Windows): Uses `#pragma omp parallel for` [source/backend/cpu/CPUBackend.cpp:99-103]().

Sources: [source/backend/cpu/CPUBackend.hpp:179-181](), [source/backend/cpu/CPUBackend.cpp:99-103]()

### Multi-threaded Operator Execution

Operators use concurrency macros to parallelize work. Example from `CPUMatMul` [source/backend/cpu/CPUMatMul.cpp:190-291]():

```mermaid
graph TB
    Execute["CPUMatMul::execute()<br/>source/backend/cpu/CPUMatMul.cpp:168"]
    PreFunctions["for (auto& f : mPreFunctions)<br/>MNN_CONCURRENCY_ENQUEUE(f)"]
    PackB["Task: Pack B matrix<br/>MNNPackForMatMul_B"]
    
    MainLoop["MNN_CONCURRENCY_BEGIN(tId, numberThread)<br/>source/backend/cpu/CPUMatMul.cpp:190"]
    TileLoop["for (tx = tId; tx < tileCount; tx += numberThread)<br/>Tile-based parallelism"]
    PackA["Pack A matrix tile<br/>into TA buffer"]
    MatMul["MNNPackedMatMul(TC, TA, TB)<br/>GEMM computation"]
    Unpack["MNNUnpackCUnit(C, TC)<br/>Write result"]
    EndLoop["MNN_CONCURRENCY_END()"]
    
    Execute --> PreFunctions
    PreFunctions --> PackB
    PackB --> MainLoop
    MainLoop --> TileLoop
    TileLoop --> PackA
    PackA --> MatMul
    MatMul --> Unpack
    Unpack --> EndLoop
```

**Diagram: Multi-threaded Matrix Multiplication**

Parallelization strategy:
- **Pre-functions**: Lightweight setup tasks (e.g., B matrix packing) executed serially or with single thread [source/backend/cpu/CPUMatMul.cpp:102-104]().
- **Main loop**: Divides work into tiles, each thread processes `tx = tId, tId + threadNum, ...` [source/backend/cpu/CPUMatMul.cpp:190-200]().
- **Thread-local buffers**: `mTempA`, `mTempC` have `numberThread` instances to avoid contention [source/backend/cpu/CPUMatMul.cpp:191-194]().

The `computeDivideSizes()` method [source/backend/cpu/CPUBackend.cpp:54-79]() supports heterogeneous cores by assigning work proportional to compute capability.

Sources: [source/backend/cpu/CPUMatMul.cpp:168-293](), [source/backend/cpu/CPUBackend.cpp:54-79]()

## Tensor Format Conversion and Raster Operations

### CPURaster: Unified Tensor Manipulation

`CPURaster` handles tensor layout transformations, including format conversion, slicing, and reduction. It handles fast NC4HW4 regions using `executeFaster()` [source/backend/cpu/CPURaster.cpp:106-173]().

Optimizations:
- **Contiguous copy**: Single `memcpy` when no stride [source/backend/cpu/CPURaster.cpp:142-149]().
- **SIMD copy**: `MNN4BitcopyWithStride()` uses vectorized loads/stores [source/backend/cpu/CPURaster.cpp:113]().
- **Transpose optimization**: Uses `MNNTranspose32Bit()` / `MNNTranspose16Bit()` [source/backend/cpu/CPURaster.cpp:52-83]().

Sources: [source/backend/cpu/CPURaster.cpp:52-173]()

## Platform-Specific Optimizations

### CoreFunctions Interface

`CPUBackend` accesses SIMD kernels through the `CoreFunctions` structure:

- **GEMM**: `MNNPackedMatMul` for matrix multiplication [source/backend/cpu/CPUMatMul.cpp:103]().
- **Packing**: `MNNPackForMatMul_B` to transform matrices for cache efficiency [source/backend/cpu/CPUMatMul.cpp:103]().
- **Copy**: `MNN4BitcopyWithStride` for strided memcpy [source/backend/cpu/CPURaster.cpp:113]().

For more details on ARM-specific optimizations, see [ARM Optimizations and KleidiAI Integration](#3.1.2). For x86 optimizations, see [x86/x64 Optimizations](#3.1.3).

Sources: [source/backend/cpu/CPUMatMul.cpp:103](), [source/backend/cpu/CPURaster.cpp:113]()

---

# Page: CPU Runtime and Thread Pool

# CPU Runtime and Thread Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/backend/cpu/CPUBackend.cpp](source/backend/cpu/CPUBackend.cpp)
- [source/backend/cpu/CPUBackend.hpp](source/backend/cpu/CPUBackend.hpp)
- [source/backend/cpu/CPUBinary.cpp](source/backend/cpu/CPUBinary.cpp)
- [source/backend/cpu/CPUBinary.hpp](source/backend/cpu/CPUBinary.hpp)
- [source/backend/cpu/CPUMatMul.cpp](source/backend/cpu/CPUMatMul.cpp)
- [source/backend/cpu/CPUMatMul.hpp](source/backend/cpu/CPUMatMul.hpp)
- [source/backend/cpu/CPURaster.cpp](source/backend/cpu/CPURaster.cpp)
- [source/backend/cpu/CPURaster.hpp](source/backend/cpu/CPURaster.hpp)
- [source/backend/cpu/CPURuntime.cpp](source/backend/cpu/CPURuntime.cpp)
- [source/backend/cpu/CPURuntime.hpp](source/backend/cpu/CPURuntime.hpp)
- [source/backend/cpu/ThreadPool.cpp](source/backend/cpu/ThreadPool.cpp)
- [source/backend/cpu/ThreadPool.hpp](source/backend/cpu/ThreadPool.hpp)
- [source/backend/cpu/riscv/rvv/MNNGemmInt8AddBiasScale_16x4_Unit_RVV.cpp](source/backend/cpu/riscv/rvv/MNNGemmInt8AddBiasScale_16x4_Unit_RVV.cpp)
- [source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp)
- [source/core/Concurrency.h](source/core/Concurrency.h)
- [test/core/ThreadPoolTest.cpp](test/core/ThreadPoolTest.cpp)
- [test/speed/MatMulSpeed.cpp](test/speed/MatMulSpeed.cpp)

</details>



This document describes MNN's CPU runtime infrastructure and thread pool management system. It covers how MNN coordinates parallel execution across multiple CPU cores, manages thread lifecycles, binds threads to specific CPU cores, and divides computational work among worker threads.

For information about CPU-specific SIMD optimizations and instruction sets, see [ARM Optimizations and KleidiAI Integration](#3.1.2) and [x86/x64 Optimizations](#3.1.3). For operator implementations that utilize this threading infrastructure, see [Convolution and Matrix Multiplication](#3.1.4).

## System Architecture

The CPU runtime and threading system consists of three primary components: `CPURuntime` for resource management and configuration, `ThreadPool` for work-stealing parallel execution, and concurrency macros that provide unified interfaces for multi-threading.

### Code Entity Mapping

The following diagram bridges the conceptual architecture to specific classes and files within the MNN codebase.

```mermaid
graph TB
    subgraph "Core Runtime (source/backend/cpu/CPURuntime.hpp)"
        CPURuntime["CPURuntime class<br/>source/backend/cpu/CPUBackend.hpp:27-82"]
        MNNCPUInfo["MNNCPUInfo struct<br/>source/backend/cpu/CPURuntime.hpp:19-35"]
        CPUGroup["CPUGroup struct<br/>source/backend/cpu/CPURuntime.hpp:14-18"]
    end
    
    subgraph "Thread Management (source/backend/cpu/ThreadPool.hpp)"
        ThreadPool["ThreadPool class<br/>source/backend/cpu/ThreadPool.hpp:21-55"]
        TASK["TASK typedef<br/>source/backend/cpu/ThreadPool.hpp:23"]
        mWorkers["mWorkers (std::vector&lt;std::thread&gt;)<br/>source/backend/cpu/ThreadPool.hpp:45"]
    end
    
    subgraph "Backend Integration (source/backend/cpu/CPUBackend.hpp)"
        CPUBackend["CPUBackend class<br/>source/backend/cpu/CPUBackend.hpp:106-206"]
        DynamicAllocator["DynamicAllocator struct<br/>source/backend/cpu/CPUBackend.hpp:29-34"]
    end
    
    subgraph "Concurrency Primitives (source/core/Concurrency.h)"
        MNN_CONCURRENCY_BEGIN["MNN_CONCURRENCY_BEGIN macro<br/>source/core/Concurrency.h:27-32"]
        MNN_CONCURRENCY_ENQUEUE["MNN_CONCURRENCY_ENQUEUE macro<br/>source/core/Concurrency.h:37"]
    end
    
    CPUBackend --> CPURuntime
    CPURuntime --> ThreadPool
    ThreadPool --> mWorkers
    CPUBackend --> MNN_CONCURRENCY_BEGIN
    MNN_CONCURRENCY_BEGIN --> TASK
    TASK --> ThreadPool
```

Sources: [source/backend/cpu/CPUBackend.hpp:27-82](), [source/backend/cpu/CPUBackend.hpp:106-206](), [source/backend/cpu/ThreadPool.hpp:21-55](), [source/core/Concurrency.h:1-79](), [source/backend/cpu/CPURuntime.hpp:14-35]()

## CPURuntime Class

`CPURuntime` is the central resource manager for CPU execution. It manages thread pools, memory allocators, CPU affinity settings, and runtime configuration.

### Key Responsibilities

| Responsibility | Implementation | Location |
|---------------|----------------|----------|
| Thread pool initialization | `_resetThreadPool()` | [source/backend/cpu/CPUBackend.cpp:115-125]() |
| CPU core binding | `_bindCPUCore()` | [source/backend/cpu/CPUBackend.cpp:81-114]() |
| CPU ID validation | `_validateCpuIds()` | [source/backend/cpu/CPUBackend.cpp:126-205]() |
| Runtime Status Query | `onGetRuntimeStatus()` | [source/backend/cpu/CPUBackend.cpp:312-320]() |
| Memory allocation | Static and dynamic allocators | [source/backend/cpu/CPUBackend.cpp:223-243]() |

### Configuration Parameters

```mermaid
graph LR
    subgraph "CPURuntime Configuration"
        ThreadNumber["mThreadNumber<br/>Worker thread count<br/>1 to MAX_THREAD_NUMBER"]
        CpuIds["mCpuIds<br/>CPU core IDs<br/>std::vector&lt;int&gt;"]
        CpuMask["mCpuMask<br/>CPU affinity mask<br/>unsigned long"]
        
        Power["mPower<br/>BackendConfig::Power_Low/Normal/High"]
        Memory["mMemory<br/>BackendConfig::Memory_Low/Normal/High"]
        Precision["mPrecision<br/>BackendConfig::Precision_Normal/Low/Low_BF16"]
    end
    
    ThreadNumber --> Validation["Clamped: 1 to 32<br/>source/backend/cpu/CPUBackend.cpp:33"]
    CpuIds --> CpuMask
    CpuIds --> Validation2["_validateCpuIds()<br/>Ensures same CPU cluster"]
    
    Power --> CpuSelection["CPU Core Selection<br/>Low: Little cores<br/>High: Big cores"]
```

Sources: [source/backend/cpu/CPUBackend.cpp:206-220](), [source/backend/cpu/CPUBackend.cpp:222-243](), [source/backend/cpu/CPUBackend.hpp:58-75]()

## ThreadPool Implementation

`ThreadPool` provides work-stealing parallel execution with dynamic task distribution. The implementation is conditionally compiled when `MNN_USE_THREAD_POOL` is defined.

### Thread Pool Architecture

```mermaid
graph TB
    subgraph "ThreadPool State"
        Inactive["Inactive State<br/>mActiveCount = 0<br/>Workers sleeping"]
        Active["Active State<br/>mActiveCount > 0<br/>Workers polling tasks"]
        Shutdown["Shutdown State<br/>mStop = true<br/>Workers exiting"]
    end
    
    subgraph "Task Management"
        TaskSlot0["Task Slot 0<br/>mTasks[0]<br/>mTaskAvailable[0]"]
        TaskSlot1["Task Slot 1<br/>mTasks[1]<br/>mTaskAvailable[1]"]
        AtomicFlags["Atomic Flags<br/>Per-thread completion"]
    end
    
    subgraph "Worker Threads"
        MainThread["Main Thread<br/>Thread 0<br/>Executes task.first(0)"]
        Worker1["Worker Thread 1<br/>Polls atomic flags"]
        Worker2["Worker Thread 2<br/>Polls atomic flags"]
        WorkerN["Worker Thread N"]
    end
    
    Inactive -->|"active()"| Active
    Active -->|"deactive()"| Inactive
    Active -->|"mStop=true"| Shutdown
    
    Active --> TaskSlot0
    Active --> TaskSlot1
    
    TaskSlot0 --> AtomicFlags
    TaskSlot1 --> AtomicFlags
    
    AtomicFlags --> MainThread
    AtomicFlags --> Worker1
    AtomicFlags --> Worker2
    AtomicFlags --> WorkerN
```

Sources: [source/backend/cpu/ThreadPool.hpp:21-55](), [source/backend/cpu/ThreadPool.cpp:45-90]()

### Task Execution Flow

The `enqueue` and `enqueueInternal` methods handle task distribution. If the work size exceeds the thread count, tasks are distributed in a round-robin fashion using `v += mNumberThread`.

```cpp
// From source/backend/cpu/ThreadPool.cpp:141-149
if (workSize > mNumberThread) {
    tmpTask = new TASK;
    *tmpTask = std::make_pair([workSize, &task, this](int tId) {
        for (int v = tId; v < workSize; v += mNumberThread) {
            task.first(v);
        }
    }, mNumberThread);
    mTasks[index].first = tmpTask;
    workSize = mNumberThread;
}
```

Sources: [source/backend/cpu/ThreadPool.cpp:121-174]()

## CPU Affinity and Core Binding

MNN binds threads to specific CPU cores to maximize cache locality and prevent thread migration. The binding system validates CPU IDs and ensures all threads use cores from the same cluster.

### Core Binding Implementation

Binding occurs in `_bindCPUCore()` using platform-specific APIs. On Linux-based systems, this uses `syscall(__NR_sched_setaffinity, pid, sizeof(mask), &mask)`.

| Function | Purpose | Location |
|----------|---------|----------|
| `MNNGetCurrentPid()` | Gets the current thread ID (TID) via `gettid` or `syscall` | [source/backend/cpu/CPURuntime.cpp:79-94]() |
| `MNNSetSchedAffinity()` | Sets the CPU affinity mask for a specific PID | [source/backend/cpu/CPURuntime.cpp:136-160]() |
| `MNNGetCPUMask()` | Converts a list of CPU IDs into a bitmask | [source/backend/cpu/CPURuntime.cpp:162-179]() |

Sources: [source/backend/cpu/CPURuntime.cpp:79-179](), [source/backend/cpu/CPUBackend.cpp:81-114]()

## Concurrency Patterns

MNN provides unified concurrency macros that abstract different threading backends (ThreadPool, OpenMP, Grand Central Dispatch).

### Concurrency Macro Implementations

The `MNN_CONCURRENCY_BEGIN` macro allows developers to write parallel loops without worrying about the underlying backend.

```cpp
// From source/core/Concurrency.h:27-37
#define MNN_CONCURRENCY_BEGIN(__iter__, __num__)       \
    {                                                  \
        std::pair<std::function<void(int)>, int> task; \
        task.second = __num__;                         \
        task.first  = [&](int __iter__) {

#define MNN_CONCURRENCY_END()                          \
        };                                             \
        auto cpuBn = (CPUBackend*)backend();           \
        cpuBn->enqueue(task);                          \
    }
```

Sources: [source/core/Concurrency.h:14-78]()

## Work Division Strategies

`CPUBackend` implements sophisticated work division algorithms that account for heterogeneous CPU clusters (big.LITTLE architectures).

### Weighted Division Algorithm

The `computeDivideSizes` function calculates chunk boundaries for threads based on their relative compute power.

```mermaid
graph TD
    Start["computeDivideSizes(size, dst, avgDiv)"]
    
    CheckGroups{"mGroupWithComputeRate.size <= 1<br/>OR<br/>avgDiv < mComputeI?"}
    
    AvgDivide["Average Division<br/>length = UP_DIV(size, mThreadNumber)<br/>Equal chunks per thread"]
    
    WeightedDivide["Weighted Division<br/>Based on compute rates"]
    
    LoopGroups["For each CPU group:<br/>currentGroupTotal = size * group.rate<br/>length = UP_DIV(total, group.threads)"]
    
    FillArray["Fill dst[] with cumulative positions"]
    
    End["Return"]
    
    Start --> CheckGroups
    CheckGroups -->|"Yes"| AvgDivide
    CheckGroups -->|"No"| WeightedDivide
    
    AvgDivide --> FillArray
    WeightedDivide --> LoopGroups
    LoopGroups --> FillArray
    FillArray --> End
```

Sources: [source/backend/cpu/CPUBackend.cpp:54-79]()

## Integration with Operations

CPU operations utilize the thread management infrastructure through well-defined patterns. For example, `CPUBinary` and `CPUMatMul` calculate the required thread count based on output tensor size.

### Workload Threshold

Operations check workload size against a constant threshold defined in `Concurrency.h`.

```cpp
// From source/core/Concurrency.h:12
#define LAUNCH_MULTI_THREADS_WORKLOAD 1e+5  // 100,000 operations

// Usage in CPUBinary from source/backend/cpu/CPUBinary.cpp:41-47
const int threads = static_cast<CPUBackend*>(backend())->threadNumber();
if (static_cast<CPUBackend*>(backend())->getTensorSize(outputs[0], false) < LAUNCH_MULTI_THREADS_WORKLOAD) {
    mThreadNum = 1;  // Serial execution
} else {
    mThreadNum = threads;  // Parallel execution
}
```

Sources: [source/core/Concurrency.h:12](), [source/backend/cpu/CPUBinary.cpp:40-47](), [source/backend/cpu/CPUMatMul.cpp:30-60]()

## KleidiAI and SME2 Integration

Modern CPU features like ARM SME2 are integrated into the runtime and convolution factories.

| Feature | Configuration Option | Impact |
|---------|----------------------|--------|
| KleidiAI | `MNN_KLEIDIAI` | Enables optimized kernels for Int4/Int8 on ARM |
| SME2 | `MNN_SME2` | Enables ARM Scalable Matrix Extension 2 support |
| Division Ratio | `RuntimeHint::divisionRatio` | Controls workload balance between SME and NEON cores |

Sources: [source/backend/cpu/CPUBackend.cpp:206-220](), [source/backend/cpu/CPURuntime.hpp:24]()

---

# Page: ARM Optimizations and KleidiAI Integration

# ARM Optimizations and KleidiAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [MNN.podspec](MNN.podspec)
- [cmake/KleidiAI.cmake](cmake/KleidiAI.cmake)
- [cmake/generate_podspec.cmake](cmake/generate_podspec.cmake)
- [docs/tools/podspec.md](docs/tools/podspec.md)
- [project/android/build.gradle](project/android/build.gradle)
- [project/android/gradle/wrapper/gradle-wrapper.properties](project/android/gradle/wrapper/gradle-wrapper.properties)
- [source/backend/arm82/Arm82Backend.cpp](source/backend/arm82/Arm82Backend.cpp)
- [source/backend/arm82/Arm82Backend.hpp](source/backend/arm82/Arm82Backend.hpp)
- [source/backend/arm82/Arm82Binary.cpp](source/backend/arm82/Arm82Binary.cpp)
- [source/backend/arm82/Arm82Binary.hpp](source/backend/arm82/Arm82Binary.hpp)
- [source/backend/arm82/Arm82Functions.cpp](source/backend/arm82/Arm82Functions.cpp)
- [source/backend/arm82/Arm82Vec.hpp](source/backend/arm82/Arm82Vec.hpp)
- [source/backend/arm82/Arm82WinogradOptFunc.cpp](source/backend/arm82/Arm82WinogradOptFunc.cpp)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/arm82/asm/arm32/MNNConvWinoSourceTransformUnit6x6FP16.S](source/backend/arm82/asm/arm32/MNNConvWinoSourceTransformUnit6x6FP16.S)
- [source/backend/arm82/asm/arm64/MNNConvWinoSourceTransformUnit6x6FP16.S](source/backend/arm82/asm/arm64/MNNConvWinoSourceTransformUnit6x6FP16.S)
- [source/backend/cpu/CMakeLists.txt](source/backend/cpu/CMakeLists.txt)
- [source/backend/cpu/CPUConvolutionDepthwise.cpp](source/backend/cpu/CPUConvolutionDepthwise.cpp)
- [source/backend/cpu/CPUDeconvolutionDepthwise.cpp](source/backend/cpu/CPUDeconvolutionDepthwise.cpp)
- [source/backend/cpu/CPUQuanConvolutionDepthwise.cpp](source/backend/cpu/CPUQuanConvolutionDepthwise.cpp)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/bf16/BF16Functions.cpp](source/backend/cpu/bf16/BF16Functions.cpp)
- [source/backend/cpu/bf16/VecHalf.hpp](source/backend/cpu/bf16/VecHalf.hpp)
- [source/backend/cpu/compute/CommonOptFunction.cpp](source/backend/cpu/compute/CommonOptFunction.cpp)
- [source/backend/cpu/compute/CommonOptFunction.h](source/backend/cpu/compute/CommonOptFunction.h)
- [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp](source/backend/cpu/compute/ConvInt8TiledExecutor.cpp)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/Int8FunctionsOpt.cpp](source/backend/cpu/compute/Int8FunctionsOpt.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/cpu/kleidiai/KleidiAIConvInt8.cpp](source/backend/cpu/kleidiai/KleidiAIConvInt8.cpp)
- [source/backend/cpu/kleidiai/KleidiAIConvInt8.hpp](source/backend/cpu/kleidiai/KleidiAIConvInt8.hpp)
- [source/backend/cpu/riscv/CMakeLists.txt](source/backend/cpu/riscv/CMakeLists.txt)
- [source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp](source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp)
- [source/backend/cpu/x86_x64/AVX2Functions.cpp](source/backend/cpu/x86_x64/AVX2Functions.cpp)
- [source/backend/cpu/x86_x64/CMakeLists.txt](source/backend/cpu/x86_x64/CMakeLists.txt)
- [source/backend/cpu/x86_x64/FunctionDispatcher.cpp](source/backend/cpu/x86_x64/FunctionDispatcher.cpp)
- [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/avx/GemmAVX2.cpp](source/backend/cpu/x86_x64/avx/GemmAVX2.cpp)
- [source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp](source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp)
- [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp](source/backend/cpu/x86_x64/avx512/PackedFunction.cpp)
- [source/backend/cpu/x86_x64/sse/FunctionSummary.hpp](source/backend/cpu/x86_x64/sse/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/sse/GemmSSE.cpp](source/backend/cpu/x86_x64/sse/GemmSSE.cpp)
- [source/backend/cpu/x86_x64/sse/MathFunctions.cpp](source/backend/cpu/x86_x64/sse/MathFunctions.cpp)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [test/MNNTestSuite.cpp](test/MNNTestSuite.cpp)
- [test/TestUtils.h](test/TestUtils.h)
- [test/op/ConvolutionTest.cpp](test/op/ConvolutionTest.cpp)
- [test/op/GridSampleTest.cpp](test/op/GridSampleTest.cpp)
- [test/speed/BinarySpeedTest.cpp](test/speed/BinarySpeedTest.cpp)
- [tools/script/convertOnnxTest.py](tools/script/convertOnnxTest.py)
- [tools/script/convertTfTest.py](tools/script/convertTfTest.py)
- [tools/script/llm_upload.py](tools/script/llm_upload.py)
- [tools/script/modelTest.py](tools/script/modelTest.py)

</details>



This document describes MNN's ARM-specific optimizations and integration with the KleidiAI acceleration library. It covers SIMD instruction set support (NEON, ARMv8.2 FP16, DotProd, I8MM, SME2), CPU feature detection, and quantized inference acceleration for INT4/INT8 models.

## Overview

MNN implements multiple tiers of ARM optimizations targeting different processor generations and capabilities:

| Optimization Level | Target ISA | Precision | Key Features |
|-------------------|-----------|-----------|--------------|
| **ARM NEON** | ARMv7/v8 base | FP32 | Basic SIMD, universal ARM support |
| **ARM82** | ARMv8.2-A+ | FP16 | Half-precision compute |
| **DotProd** | ARMv8.2-A+ | INT8 | Dot product instructions |
| **I8MM** | ARMv8.6-A+ | INT8 | INT8 matrix multiplication |
| **SME2** | ARMv9.2-A+ | FP16/INT8 | Scalable Matrix Extension 2 |
| **KleidiAI** | ARMv8.2-A+ | INT4/INT8 | Quantized inference library |

**Sources:** [CMakeLists.txt:82-86](), [source/backend/cpu/arm/CMakeLists.txt:32-50]()

## Build Configuration

### CMake Flags

```cmake
option(MNN_SUPPORT_BF16 "Enable MNN's bf16 op" OFF)
option(MNN_LOW_MEMORY "Build MNN support low memory for weight quant model." OFF)
option(MNN_SME2 "Use Arm sme2 instructions" ON)
```

The build system conditionally compiles ARM optimizations based on target architecture:

```mermaid
graph TB
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        ArmCMake["source/backend/cpu/arm/CMakeLists.txt"]
    end
    
    CMake -->|"MNN_SME2"| ArmCMake
    CMake -->|"MNN_SUPPORT_BF16"| ArmCMake
    
    ArmCMake -->|"armv7"| Arm32["MNNARM32 target"]
    ArmCMake -->|"aarch64"| Arm64["MNNARM64 target"]
    
    Arm32 --> Neon32["arm32/*.S files"]
    Arm32 --> NeonCpp["CommonOptFunctionNeon.cpp"]
    
    Arm64 --> Neon64["arm64/*.S files"]
    Arm64 --> NeonCpp
    Arm64 -->|"MNN_KLEIDIAI"| KaiDownload["cmake/KleidiAI.cmake"]
    Arm64 -->|"MNN_SME2"| Sme2Asm["arm64/sme2_asm/*.S"]
    
    KaiDownload --> KaiSources["MNN_SOURCES_KLEIDIAI"]
```

**Sources:** [CMakeLists.txt:82-86](), [source/backend/cpu/arm/CMakeLists.txt:1-55]()

### Architecture Detection

Platform-specific sources are selected based on `CMAKE_SYSTEM_PROCESSOR`:

- **ARMv7** (`armv7`): 32-bit NEON, optional BF16. [source/backend/cpu/arm/CMakeLists.txt:18-28]()
- **AArch64** (`aarch64`, `arm64`): 64-bit NEON, optional BF16, KleidiAI, and SME2. [source/backend/cpu/arm/CMakeLists.txt:29-55]()

## CPU Feature Detection

### Runtime Feature Identification

At initialization, the framework detects available instruction sets. On AArch64, specific code paths are taken for BF16, Low Memory (Quantization), and SME2.

```mermaid
graph LR
    subgraph "Code Entities"
        CPURuntime["CPURuntime.hpp"]
        RuntimeHint["RuntimeHint struct"]
    end
    
    CPURuntime --> RuntimeHint
    
    RuntimeHint -->|"useArmSme2Cores"| SME2["bool"]
    RuntimeHint -->|"enableKleidiAI"| KAI["bool"]
    RuntimeHint -->|"divisionRatio"| DR["int"]
```

**Sources:** [source/core/Backend.hpp:28-87](), [source/backend/cpu/arm/CMakeLists.txt:29-55]()

## SIMD Instruction Sets

### NEON Optimizations

Base ARM SIMD support for FP32 operations. For ARMv7, it uses assembly in `arm32/*.[sS]`. For AArch64, it uses `arm64/*.[sS]`. Common NEON functions are implemented in `CommonOptFunctionNeon.cpp`.

**Sources:** [source/backend/cpu/arm/CMakeLists.txt:4-7]()

### ARMv8.2 FP16 (ARM82)

Half-precision floating-point support is implemented in the `arm82` directory.

**Key Operations:**
- **Matrix Multiplication**: `MNNPackedMatMulFP16` and `MNNPackedMatMulRemainFP16` provide optimized GEMM kernels for half-precision. [source/backend/arm82/Arm82Functions.cpp:33-37]()
- **SME2 Acceleration**: If SME2 is enabled, FP16 matrix multiplication can use `MNNPackedMatMulRemainFP16_SME2`. [source/backend/arm82/Arm82Functions.cpp:56-58]()
- **Dynamic Quantization**: Functions like `MNNDynamicQuantFP16_Pack8` handle runtime conversion to quantized formats. [source/backend/arm82/Arm82Functions.cpp:45-46]()

### SME2 (Scalable Matrix Extension 2)

ARMv9.2-A streaming mode with scalable vector lengths. MNN supports SME2 assembly in `source/backend/cpu/arm/arm64/sme2_asm/`. SME2 specific functions include `MNNPackedMatMulRemainFP32_SME2` and `MNNSumByAxisLForMatmul_A_SME2`.

**Sources:** [source/backend/cpu/compute/CommonOptFunction.h:41-43](), [source/backend/cpu/compute/Int8FunctionsOpt.cpp:56-57]()

## KleidiAI Integration

### Architecture Overview

KleidiAI provides optimized micro-kernels (ukernels) for quantized inference (INT4/INT8). MNN integrates these via specialized `Execution` classes.

```mermaid
graph TB
    subgraph "MNN Backend Space"
        ConvFactory["ConvolutionFloatFactory.cpp"]
        CPUBackend["CPUBackend"]
    end
    
    subgraph "KleidiAI Integration Space"
        KleidiAIConvInt8["KleidiAIConvInt8"]
        KleidiAIDenseConv["KleidiAIDenseConvolution"]
        KleidiAI_MNN["mnn_kleidiai.cpp"]
    end
    
    subgraph "External Library (ukernels)"
        KAI_LHS["kai_lhs_quant_pack_*.c"]
        KAI_RHS["kai_rhs_pack_*.c"]
        KAI_MatMul["matmul_clamp_*.c"]
    end
    
    ConvFactory -->|"_createKleidiAIUnit"| KleidiAIConvInt8
    ConvFactory -->|"_createKleidiAIUnit"| KleidiAIDenseConv
    
    KleidiAIConvInt8 --> KleidiAI_MNN
    KleidiAIDenseConv --> KleidiAI_MNN
    
    KleidiAI_MNN --> KAI_LHS
    KleidiAI_MNN --> KAI_RHS
    KleidiAI_MNN --> KAI_MatMul
```

**Sources:** [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:35-119](), [cmake/KleidiAI.cmake:97-102]()

### Acceleration Selection

The `_createKleidiAIUnit` function determines if KleidiAI can be used based on the model parameters and hardware:

1. **Low Memory (INT4)**: If `MNN_LOW_MEMORY` is enabled and weights are quantized to INT4, `KleidiAIConvInt8` is initialized. [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:48-81]()
2. **SME2 Dense**: If the CPU supports SME2 and weights are not quantized, `KleidiAIDenseConvolution` is used to leverage SME2 instructions. [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:112-115]()
3. **1x1 Conv Fast Path**: If it's a 1x1 convolution and the CPU supports the required precision (FP16/FP32), `KleidiAIConvolution` is selected. [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:103-110]()

**Sources:** [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:35-118]()

### Build System for KleidiAI

KleidiAI is integrated using a CMake function `download_kleidiai_and_collect_sources` which:
- Downloads version 1.16.0 from GitHub. [cmake/KleidiAI.cmake:32-33]()
- Collects source files for `matmul` and `pack` operations across various precisions (FP32, FP16, INT8). [cmake/KleidiAI.cmake:106-132]()
- Integrates specialized ukernels for `dotprod` and `i8mm` extensions. [cmake/KleidiAI.cmake:134-139]()

**Sources:** [cmake/KleidiAI.cmake:18-142]()

## Quantization Support

### Int8 Tiled Execution

The `ConvInt8TiledExecutor` handles standard INT8 convolutions. It includes logic for weight reordering and packing quantization info (scales/biases).

- **Weight Reorder**: `reorderWeight` transforms weights into a format optimized for SIMD (e.g., `[oc/UNIT, blockNum, ic/SRC_UNIT, UNIT, SRC_UNIT]`). [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:78-150]()
- **Packing**: `packWeightAndQuantInfo` combines weights with their corresponding dequantization parameters. [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:152-162]()

### Dynamic Quantization

MNN supports dynamic quantization of activations to INT8 at runtime.

- **AbsMax Calculation**: `MNNAbsMaxFP32_Pack4/8` finds the maximum absolute value in a block to calculate scales. [source/backend/cpu/compute/CommonOptFunction.h:35-36]()
- **Quantization Scale**: `MNNQuantScaleFP32` computes the `quant_scale` and `dequant_scale` based on the observed range. [source/backend/cpu/compute/CommonOptFunction.h:37]()

## Mixed Execution Strategy

MNN's `RuntimeHint` allows configuring how ARM resources are used:

- **divisionRatio**: Controls the workload division between SME and NEON cores when multiple threads are used (default 41). [source/backend/core/Backend.hpp:79-84]()
- **useArmSme2Cores**: Boolean flag to enable/disable SME2 core usage during multi-threaded execution. [source/backend/core/Backend.hpp:69-70]()
- **enableKleidiAI**: Global toggle for KleidiAI integration, defaults to true if `MNN_DEFAULT_USE_KLEIDIAI` is defined. [source/backend/core/Backend.hpp:71-75]()

**Sources:** [source/backend/core/Backend.hpp:28-87]()

---

# Page: x86/x64 Optimizations

# x86/x64 Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/backend/arm82/Arm82Functions.cpp](source/backend/arm82/Arm82Functions.cpp)
- [source/backend/cpu/CMakeLists.txt](source/backend/cpu/CMakeLists.txt)
- [source/backend/cpu/arm/arm32/MNNGemmInt8AddBiasScale_16x4_Unit.S](source/backend/cpu/arm/arm32/MNNGemmInt8AddBiasScale_16x4_Unit.S)
- [source/backend/cpu/arm/arm64/MNNGemmInt8AddBiasScale_16x4_Unit.S](source/backend/cpu/arm/arm64/MNNGemmInt8AddBiasScale_16x4_Unit.S)
- [source/backend/cpu/compute/CommonOptFunction.cpp](source/backend/cpu/compute/CommonOptFunction.cpp)
- [source/backend/cpu/compute/CommonOptFunction.h](source/backend/cpu/compute/CommonOptFunction.h)
- [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp](source/backend/cpu/compute/ConvInt8TiledExecutor.cpp)
- [source/backend/cpu/compute/Int8FunctionsOpt.cpp](source/backend/cpu/compute/Int8FunctionsOpt.cpp)
- [source/backend/cpu/compute/Int8FunctionsOpt.h](source/backend/cpu/compute/Int8FunctionsOpt.h)
- [source/backend/cpu/riscv/CMakeLists.txt](source/backend/cpu/riscv/CMakeLists.txt)
- [source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp](source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp)
- [source/backend/cpu/x86_x64/AVX2Functions.cpp](source/backend/cpu/x86_x64/AVX2Functions.cpp)
- [source/backend/cpu/x86_x64/CMakeLists.txt](source/backend/cpu/x86_x64/CMakeLists.txt)
- [source/backend/cpu/x86_x64/FunctionDispatcher.cpp](source/backend/cpu/x86_x64/FunctionDispatcher.cpp)
- [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/avx/GemmAVX2.cpp](source/backend/cpu/x86_x64/avx/GemmAVX2.cpp)
- [source/backend/cpu/x86_x64/avx/GemmCommon.cpp](source/backend/cpu/x86_x64/avx/GemmCommon.cpp)
- [source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp](source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp)
- [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp](source/backend/cpu/x86_x64/avx512/PackedFunction.cpp)
- [source/backend/cpu/x86_x64/sse/FunctionSummary.hpp](source/backend/cpu/x86_x64/sse/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/sse/GemmCommon.cpp](source/backend/cpu/x86_x64/sse/GemmCommon.cpp)
- [source/backend/cpu/x86_x64/sse/GemmSSE.cpp](source/backend/cpu/x86_x64/sse/GemmSSE.cpp)
- [source/backend/cpu/x86_x64/sse/MathFunctions.cpp](source/backend/cpu/x86_x64/sse/MathFunctions.cpp)
- [test/TestUtils.h](test/TestUtils.h)
- [test/op/ConvInt8Test.cpp](test/op/ConvInt8Test.cpp)
- [test/op/ConvolutionTest.cpp](test/op/ConvolutionTest.cpp)
- [test/op/GridSampleTest.cpp](test/op/GridSampleTest.cpp)
- [tools/script/llm_upload.py](tools/script/llm_upload.py)

</details>



## Purpose and Scope

This page documents MNN's x86/x64 CPU optimizations, focusing on SIMD instruction sets (SSE, AVX, AVX2, AVX512) and their application to critical operations like matrix multiplication, convolution, and dynamic quantization. These optimizations enable high-performance inference on Intel and AMD processors by leveraging architecture-specific kernels and efficient data layout transformations.

For ARM-specific optimizations including NEON, see [ARM Optimizations and KleidiAI Integration](#3.1.2). For general CPU backend architecture, see [CPU Backend](#3.1). For quantization techniques, see [Quantization Techniques](#5.3).

---

## SIMD Instruction Set Hierarchy

MNN supports multiple levels of x86/x64 SIMD instruction sets, selected at runtime based on CPU capabilities via a dispatcher mechanism. The initialization logic resides in `MNNFunctionInit` and `MNNInt8FunctionInit`.

### Instruction Set Selection Logic

```mermaid
graph TB
    Runtime["MNNFunctionInit()"]
    Detection["libyuv::InitCpuFlags()"]
    Target["_MNNApplyCpuTarget()"]
    
    subgraph "Instruction Set Capability"
        SSE["SSE 4.1 / SSSE3<br/>128-bit Vectors<br/>eP=12, hP=4"]
        AVX2["AVX2<br/>256-bit Vectors<br/>eP=24"]
        FMA["AVX2 + FMA3<br/>Fused Multiply-Add"]
        AVX512["AVX512 (F, DQ, VL, BW)<br/>512-bit Vectors<br/>eP=48"]
    end
    
    subgraph "Function Dispatcher Entities"
        CoreFuncs["MNN::CoreFunctions"]
        Int8Funcs["MNN::Int8CoreFunctions"]
        G_Func["FunctionGroup gFunc"]
    end
    
    Runtime --> Detection
    Detection --> Target
    Target --> SSE
    Target --> AVX2
    Target --> FMA
    Target --> AVX512
    
    SSE --> CoreFuncs
    AVX2 --> G_Func
    FMA --> G_Func
    AVX512 --> CoreFuncs
```

**Sources:** [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:79-121](), [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:169-180]()

### SIMD Characteristics by Instruction Set

| Feature | SSE (SSSE3/4.1) | AVX / AVX2 | AVX512 |
|---------|-----|----------|--------|
| Vector Width | 128-bit | 256-bit | 512-bit |
| FP32 Elements | 4 | 8 | 16 |
| Matrix Tile (eP) | 12 | 24 | 48 |
| Pack Size | 4 | 8 | 16 |
| Header File | `sse/FunctionSummary.hpp` | `avx/FunctionSummary.hpp` | `avx512/FunctionSummary.hpp` |

**Sources:** [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:22-33](), [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:19-22](), [source/backend/cpu/x86_x64/sse/FunctionSummary.hpp:1-15]()

---

## Core Optimization Strategies

### 1. Function Dispatching and Runtime Detection
MNN uses `libyuv::InitCpuFlags()` to detect hardware features at runtime. The `FunctionDispatcher.cpp` assigns function pointers for operations like `MNNPackedMatMul`, `MNNSoftmax`, and `MNNDynamicQuant` based on the highest supported instruction set.

- **SSE Path**: Enabled if `kCpuHasSSSE3` is detected. [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:88-106]()
- **AVX2 Path**: Initialized via `MNN::AVX2Functions::init` if `kCpuHasAVX2` is present. [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:108-119]()

### 2. Register Blocking and Tiling
The framework defines `eP` (elements per tile in E dimension), `lP` (L dimension), and `hP` (H dimension) to optimize cache usage and register pressure.
- For SSE, default parameters are `eP=12`, `lP=1`, `hP=4`. [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:24-26]()
- These parameters are retrieved via `MNNGetMatMulPackMode` to guide the `MNNPackForMatMul_B` and `MNNPackC4ForMatMul_A` functions. [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:74-78]()

### 3. Data Layout Transformation (Packing)
To utilize SIMD effectively, MNN reorders data into architecture-specific "Pack" formats.
- `MNNPackC4`: Standard SSE packing for 4-float vectors. [source/backend/cpu/compute/CommonOptFunction.h:61-62]()
- `MNNPackCUnit`: AVX-specific packing (usually Pack8). [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp:61-61]()
- `MNNPackForMatMul_B`: Reorders the B matrix (weight) for optimal access during GEMM. [source/backend/cpu/x86_x64/sse/FunctionSummary.hpp:65-65]()

---

## Optimized Matrix Multiplication (GEMM)

MNN implements GEMM kernels tailored for each instruction set. The primary entry points are `MNNPackedMatMul` (for main tiles) and `MNNPackedMatMulRemain` (for edge cases).

### GEMM Code Entity Mapping

```mermaid
classDiagram
    class CoreFunctions {
        +MNNPackedMatMul
        +MNNPackedMatMulRemain
        +MNNPackC4ForMatMul_A
        +MNNPackForMatMul_B
    }
    class SSE_Kernels {
        +_SSE_MNNPackedMatMul
        +_SSE_MNNPackedMatMulRemain
        +_SSE_MNNPackC4ForMatMul_A
    }
    class AVX_Kernels {
        +_AVX_MNNPackedMatMul
        +_AVX_MNNPackedMatMulRemain
        +_AVX_MNNPackC4ForMatMul_A
    }
    class AVX512_Kernels {
        +_AVX512_MNNCopyC4WithStride
        +_AVX512_MNNAddC4WithStride
    }
    CoreFunctions <|-- SSE_Kernels : Dispatch
    CoreFunctions <|-- AVX_Kernels : Dispatch
    CoreFunctions <|-- AVX512_Kernels : Dispatch
```

**Sources:** [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:87-106](), [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp:32-35](), [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:25-38]()

---

## Dynamic Quantization and Int8 Optimizations

For Large Language Models and low-power inference, MNN provides optimized paths for dynamic quantization and Int8 execution.

### Dynamic Quantization Pipeline
1. **Min/Max Detection**: `MNNCountMaxMinValue` uses SIMD to find tensor ranges. SSE and AVX512 versions are available. [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:40-71]()
2. **Quantization Info**: `MNNAsyQuantInfo` computes scales and zero-points. [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:133-166]()
3. **Quantization Function**: `MNNDynamicQuant` converts FP32 data to Int8. [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:246-286]()

### Int8 Convolution
`ConvInt8TiledExecutor` manages the execution of Int8 convolutions by reordering weights and using tiled GEMM.
- **Weight Reordering**: `reorderWeight` transforms weights into `[oc/hp, blocknum, ic/lp, hp, lp]` layout. [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:78-150]()
- **Kernel Summer**: `MNNSumWeightInt8` (or RVV/SSE equivalents) calculates kernel sums for asymmetric quantization. [source/backend/cpu/compute/CommonOptFunction.cpp:49-50]()

---

## Summary of Architecture-Specific Kernels

| Operation | SSE Function | AVX/AVX2 Function | AVX512 Function |
|-----------|--------------|-------------------|-----------------|
| Softmax | `_SSE_MNNSoftmax` | `_AVX_MNNSoftmax` | - |
| Gelu | `_SSE_MNNGelu` | `_AVX_MNNGelu` | - |
| Norm (Layer/RMS) | `_SSE_MNNNorm` | `_AVX_MNNNorm` | - |
| Exp | `_SSE_MNNExpC8` | `_AVX_MNNExpC8` | - |
| Int8 GEMM | `_SSE_MNNGemmInt8...` | `_AVX_MNNLineDepthWise...` | `GemmInt8_VNNI.cpp` |

**Sources:** [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:27-32](), [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp:45-72](), [source/backend/cpu/x86_x64/CMakeLists.txt:51-71]()

---

# Page: Convolution and Matrix Multiplication

# Convolution and Matrix Multiplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [express/Utils.hpp](express/Utils.hpp)
- [express/module/IfModule.hpp](express/module/IfModule.hpp)
- [express/module/PipelineModule.hpp](express/module/PipelineModule.hpp)
- [express/module/WhileModule.hpp](express/module/WhileModule.hpp)
- [source/backend/arm82/Arm82Functions.cpp](source/backend/arm82/Arm82Functions.cpp)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/CMakeLists.txt](source/backend/cpu/CMakeLists.txt)
- [source/backend/cpu/CPUConvolution.cpp](source/backend/cpu/CPUConvolution.cpp)
- [source/backend/cpu/CPUDeconvolution.cpp](source/backend/cpu/CPUDeconvolution.cpp)
- [source/backend/cpu/CPUReduction.cpp](source/backend/cpu/CPUReduction.cpp)
- [source/backend/cpu/CPUTensorConvert.cpp](source/backend/cpu/CPUTensorConvert.cpp)
- [source/backend/cpu/CPUTensorConvert.hpp](source/backend/cpu/CPUTensorConvert.hpp)
- [source/backend/cpu/OneDNNConvInt8.cpp](source/backend/cpu/OneDNNConvInt8.cpp)
- [source/backend/cpu/OneDNNConvInt8.hpp](source/backend/cpu/OneDNNConvInt8.hpp)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/CommonOptFunction.cpp](source/backend/cpu/compute/CommonOptFunction.cpp)
- [source/backend/cpu/compute/CommonOptFunction.h](source/backend/cpu/compute/CommonOptFunction.h)
- [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp](source/backend/cpu/compute/ConvInt8TiledExecutor.cpp)
- [source/backend/cpu/compute/ConvInt8TiledExecutor.hpp](source/backend/cpu/compute/ConvInt8TiledExecutor.hpp)
- [source/backend/cpu/compute/ConvInt8Winograd.cpp](source/backend/cpu/compute/ConvInt8Winograd.cpp)
- [source/backend/cpu/compute/ConvInt8Winograd.hpp](source/backend/cpu/compute/ConvInt8Winograd.hpp)
- [source/backend/cpu/compute/ConvOpt.cpp](source/backend/cpu/compute/ConvOpt.cpp)
- [source/backend/cpu/compute/ConvOpt.h](source/backend/cpu/compute/ConvOpt.h)
- [source/backend/cpu/compute/Convolution1x1Strassen.cpp](source/backend/cpu/compute/Convolution1x1Strassen.cpp)
- [source/backend/cpu/compute/Convolution1x1Strassen.hpp](source/backend/cpu/compute/Convolution1x1Strassen.hpp)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/ConvolutionFloatFactory.h](source/backend/cpu/compute/ConvolutionFloatFactory.h)
- [source/backend/cpu/compute/ConvolutionTiledExecutor.cpp](source/backend/cpu/compute/ConvolutionTiledExecutor.cpp)
- [source/backend/cpu/compute/ConvolutionTiledExecutor.hpp](source/backend/cpu/compute/ConvolutionTiledExecutor.hpp)
- [source/backend/cpu/compute/DenseConvolutionTiledExecutor.cpp](source/backend/cpu/compute/DenseConvolutionTiledExecutor.cpp)
- [source/backend/cpu/compute/IdstConvolutionInt8.cpp](source/backend/cpu/compute/IdstConvolutionInt8.cpp)
- [source/backend/cpu/compute/Int8FunctionsOpt.cpp](source/backend/cpu/compute/Int8FunctionsOpt.cpp)
- [source/backend/cpu/compute/SparseConvInt8TiledExecutor.hpp](source/backend/cpu/compute/SparseConvInt8TiledExecutor.hpp)
- [source/backend/cpu/compute/SparseConvolutionTiledExecutor.cpp](source/backend/cpu/compute/SparseConvolutionTiledExecutor.cpp)
- [source/backend/cpu/compute/StrassenMatmulComputor.cpp](source/backend/cpu/compute/StrassenMatmulComputor.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/cpu/riscv/CMakeLists.txt](source/backend/cpu/riscv/CMakeLists.txt)
- [source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp](source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp)
- [source/backend/cpu/x86_x64/AVX2Functions.cpp](source/backend/cpu/x86_x64/AVX2Functions.cpp)
- [source/backend/cpu/x86_x64/CMakeLists.txt](source/backend/cpu/x86_x64/CMakeLists.txt)
- [source/backend/cpu/x86_x64/FunctionDispatcher.cpp](source/backend/cpu/x86_x64/FunctionDispatcher.cpp)
- [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/avx/GemmAVX2.cpp](source/backend/cpu/x86_x64/avx/GemmAVX2.cpp)
- [source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp](source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp)
- [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp](source/backend/cpu/x86_x64/avx512/PackedFunction.cpp)
- [source/backend/cpu/x86_x64/sse/FunctionSummary.hpp](source/backend/cpu/x86_x64/sse/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/sse/GemmSSE.cpp](source/backend/cpu/x86_x64/sse/GemmSSE.cpp)
- [source/backend/cpu/x86_x64/sse/MathFunctions.cpp](source/backend/cpu/x86_x64/sse/MathFunctions.cpp)
- [source/backend/metal/AllShader.cpp](source/backend/metal/AllShader.cpp)
- [source/backend/metal/AllShader.hpp](source/backend/metal/AllShader.hpp)
- [source/backend/metal/MetalOPRegister.mm](source/backend/metal/MetalOPRegister.mm)
- [source/backend/metal/MetalROIAlign.hpp](source/backend/metal/MetalROIAlign.hpp)
- [source/backend/metal/MetalROIAlign.mm](source/backend/metal/MetalROIAlign.mm)
- [source/backend/metal/MetalTopKV2.mm](source/backend/metal/MetalTopKV2.mm)
- [source/backend/metal/ShaderMap.cpp](source/backend/metal/ShaderMap.cpp)
- [source/backend/metal/shader/MetalROIAlign.metal](source/backend/metal/shader/MetalROIAlign.metal)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/core/ConvolutionCommon.hpp](source/core/ConvolutionCommon.hpp)
- [source/core/Execution.hpp](source/core/Execution.hpp)
- [source/geometry/GeometryConvUtils.cpp](source/geometry/GeometryConvUtils.cpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [source/shape/ShapeTensorConvert.cpp](source/shape/ShapeTensorConvert.cpp)
- [test/TestUtils.h](test/TestUtils.h)
- [test/op/ConvolutionTest.cpp](test/op/ConvolutionTest.cpp)
- [test/op/GridSampleTest.cpp](test/op/GridSampleTest.cpp)
- [tools/script/llm_upload.py](tools/script/llm_upload.py)

</details>



## Purpose and Scope

This document describes MNN's CPU backend implementations of convolution and matrix multiplication operations, which are the computational kernels at the heart of neural network inference. It covers:

- **Convolution strategies**: Im2Col transformation, Winograd, Strassen (for 1x1), and direct/tiled execution.
- **Matrix multiplication (GEMM)**: Packing modes, kernel implementations, and parameter structures.
- **Quantized operations**: INT4/INT8 convolution and matrix multiplication with dynamic quantization.
- **Weight management**: Reordering, packing, and sparse weight handling.
- **Architecture-specific optimizations**: NEON, SME2, AVX2, AVX512, SSE, and KleidiAI library integration.

For information about:
- CPU runtime and threading primitives, see [3.1.1]().
- ARM-specific SIMD instructions and KleidiAI setup, see [3.1.2]().
- x86/x64 SIMD optimizations, see [3.1.3]().

---

## Convolution and MatMul System Architecture

MNN transforms convolution operations into matrix multiplications (GEMM). The system supports multiple precision modes (FP32, FP16, BF16, INT8, INT4) and leverages architecture-specific SIMD instructions.

### High-Level Transformation Pipeline

```mermaid
graph TB
    Conv["Convolution Operation<br/>(N,IC,IH,IW) * (OC,IC,KH,KW)"]
    Strategy{{"Select Strategy<br/>ConvolutionFloatFactory.cpp"}}
    Im2Col["Im2Col Transform<br/>GeometryConvUtils::im2Col3d"]
    Winograd["Winograd Transform<br/>ConvolutionWinogradBridge"]
    Strassen["Strassen 1x1<br/>Convolution1x1Strassen"]
    DirectTiled["Direct/Tiled<br/>DenseConvolutionTiledExecutor"]
    
    PackA["Pack Input A<br/>MNNPackC4ForMatMul_A"]
    PackB["Pack Weight B<br/>MNNPackForMatMul_B"]
    
    GEMM["Matrix Multiplication<br/>MNNPackedMatMul"]
    
    PostProc["Post-Processing<br/>QuanPostTreatParameters"]
    
    Output["Output Tensor"]
    
    Conv --> Strategy
    Strategy -->|"General Conv"| Im2Col
    Strategy -->|"3x3, 5x5"| Winograd
    Strategy -->|"1x1 Conv"| Strassen
    Strategy -->|"INT8 Conv"| DirectTiled
    
    Im2Col --> PackA
    Winograd --> PackA
    Strassen --> PackA
    DirectTiled --> PackA
    
    Conv --> PackB
    
    PackA --> GEMM
    PackB --> GEMM
    
    GEMM --> PostProc
    PostProc --> Output
```

**Sources:** [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:121-168](), [source/backend/cpu/compute/Convolution1x1Strassen.cpp:81-140]()

---

## Packing Modes and GEMM Parameters

MNN uses a packed GEMM format where matrices are reorganized into blocks for efficient SIMD processing. The packing parameters define the blocking dimensions.

### Packing Mode Structure

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `eP` | E (output rows) pack size | 12-16 for FP32, 24 for FP16, 16 for INT8 |
| `lP` | L (reduction dim) pack size | 1-8 |
| `hP` | H (output cols) pack size | 4-8 for FP32, 24 for FP16, 64 for SME2 |

```mermaid
graph LR
    subgraph "Matrix A (Activation)"
        A["Shape: (E, L)<br/>E = batch * H * W<br/>L = IC * KH * KW"]
    end
    
    subgraph "Packed A"
        PA["Shape: (E/eP, L/lP, eP, lP)<br/>MNNPackC4ForMatMul_A"]
    end
    
    subgraph "Matrix B (Weight)"
        B["Shape: (H, L)<br/>H = OC<br/>L = IC * KH * KW"]
    end
    
    subgraph "Packed B"
        PB["Shape: (H/hP, L/lP, hP, lP)<br/>MNNPackForMatMul_B"]
    end
    
    subgraph "Matrix C (Output)"
        C["Shape: (E, H)<br/>E = batch * OH * OW<br/>H = OC"]
    end
    
    A --> PA
    B --> PB
    PA --> Compute["MNNPackedMatMul<br/>(C, A, B, params)"]
    PB --> Compute
    Compute --> C
```

**Sources:** [source/backend/cpu/compute/Convolution1x1Strassen.cpp:26-31](), [source/backend/cpu/compute/Convolution1x1Strassen.cpp:83-87](), [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:22-26]()

### GEMM Parameter Array

The `parameter` array passed to GEMM functions encodes dimensions and strides. In `Convolution1x1Strassen`, this is managed via `StrassenMatrixComputor`.

```mermaid
graph TB
    subgraph "parameter[0-6]"
        P0["parameter[0]<br/>aStride (bytes)"]
        P1["parameter[1]<br/>l (reduction dim)"]
        P2["parameter[2]<br/>h (output channels)"]
        P3["parameter[3]<br/>cStride (bytes)"]
        P4["parameter[4]<br/>unused/hRemain"]
        P5["parameter[5]<br/>bExtraStride"]
        P6["parameter[6]<br/>blockId (for multi-block)"]
    end
    
    Usage["Used by:<br/>MNNPackedMatMul<br/>StrassenMatrixComputor::onEncode"]
    
    P0 --> Usage
    P1 --> Usage
    P2 --> Usage
    P3 --> Usage
    P5 --> Usage
    P6 --> Usage
```

**Sources:** [source/backend/cpu/compute/Convolution1x1Strassen.cpp:133-138](), [source/backend/cpu/compute/Int8FunctionsOpt.cpp:21-29]()

---

## Convolution Implementation Strategies

### Im2Col Transformation

Im2Col (Image-to-Column) unfolds input tensor patches into columns. MNN implements optimized versions for different architectures like `MNNGeneralIm2col_Fp32Arm86` and `MNNGeneralIm2col_Fp32Sme2`.

**Sources:** [source/backend/cpu/compute/CommonOptFunction.h:28-30]()

### Winograd Convolution

Winograd algorithm reduces multiplication count for small kernels (3×3, 5×5) by transforming data into frequency domain. MNN utilizes `ConvolutionWinogradBridge` to select appropriate Winograd units.

**Sources:** [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:17-18]()

### Strassen 1×1 Convolution

For 1×1 convolutions, Strassen's matrix multiplication algorithm reduces complexity. MNN's `Convolution1x1Strassen` splits the matrix into units handled by `StrassenMatrixComputor`.

```mermaid
graph TB
    Conv1x1["1x1 Convolution<br/>Convolution1x1Strassen"]
    
    CheckSize{{"Matrix Size E<br/>> threshold?"}}
    
    DirectGEMM["Direct GEMM<br/>StrassenMatrixComputor"]
    
    subgraph "Strassen Recursion"
        Split["Split matrices<br/>into units"]
        Compute7["Compute 7<br/>products"]
        Combine["Combine results"]
    end
    
    Conv1x1 --> CheckSize
    CheckSize -->|"Small"| DirectGEMM
    CheckSize -->|"Large"| Split
    Split --> Compute7
    Compute7 --> Combine
```

**Sources:** [source/backend/cpu/compute/Convolution1x1Strassen.cpp:106-139]()

---

## Matrix Multiplication Infrastructure

### Weight Packing and Resource Management

Weights are packed into architecture-specific layouts during the initialization of the `CPUConvolution::Resource`.

| Function | Purpose |
|----------|---------|
| `MNNPackForMatMul_B` | Packs weights for matrix B to align with SIMD `hP` and `lP` blocks. |
| `reorderWeight` | Specialized reordering for INT8 weights including block-wise grouping. |
| `packWeightAndQuantInfo` | Combines INT8 weights with quantization scales/bias into a single buffer. |

**Sources:** [source/backend/cpu/compute/Convolution1x1Strassen.cpp:55-58](), [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:78-150](), [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:152-162]()

### GEMM Kernel Variants

MNN provides multiple GEMM implementations optimized for different scenarios. These are often declared as `extern "C"` functions for assembly or SIMD-specific linkage.

| Kernel Name | Architecture | Data Type |
|-------------|--------------|-----------|
| `MNNGemmInt8AddBiasScale_16x4_Unit` | ARM/NEON | INT8 |
| `MNNPackedMatMulFP16_SME2` | ARM SME2 | FP16 |
| `_AVX_MNNPackedMatMul` | x86 AVX | FP32 |
| `MNNGemmInt8AddBiasScale_ARMV86_Unit` | ARMv8.6 | INT8 |

**Sources:** [source/backend/cpu/compute/Int8FunctionsOpt.cpp:21-47](), [source/backend/cpu/compute/CommonOptFunction.h:41-43](), [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp:32-33]()

---

## Quantized Operations

### INT8 and INT4 Convolution

MNN supports INT8 and INT4 quantized convolutions through `ConvInt8TiledExecutor` and specialized low-memory paths.

```mermaid
graph TB
    subgraph "ResourceInt8"
        W8["mWeightInt8"]
        Scale["mInputScale"]
        ZP["mInputZeroPoint"]
    end
    
    subgraph "DynamicQuant"
        MNNAbsMax["MNNAbsMaxFP32"]
        MNNQuantScale["MNNQuantScaleFP32"]
        MNNDynamicQuant["MNNDynamicQuantFP32"]
    end
    
    W8 --> ConvInt8["ConvInt8TiledExecutor"]
    Scale --> ConvInt8
    ConvInt8 --> DynamicQuant
```

**Key components:**
- **Dynamic Quantization**: For low-memory modes, inputs are quantized on-the-fly using `MNNDynamicQuantFP32`.
- **Symmetric/Asymmetric**: Controlled via `Convolution2D` parameters, affecting `mInputZeroPoint` and `mOutputZeroPoint`.
- **Weight Summer**: `MNNSumWeightInt8` computes kernel sums for bias correction in asymmetric quantization.

**Sources:** [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:49-76](), [source/backend/cpu/compute/CommonOptFunction.cpp:63-78](), [source/backend/cpu/compute/CommonOptFunction.cpp:49-50]()

---

## Architecture-Specific Implementations

### ARM NEON and SME2

ARM backends utilize NEON for standard SIMD and SME2 for high-throughput matrix operations.

- **SME2**: Enabled via `MNN_SME2`. It uses specialized kernels like `MNNPackedMatMulRemainFP32_SME2` and `MNNSumByAxisLForMatmul_A_SME2`.
- **KleidiAI**: Integrated for ARMv8-A/v9-A to provide optimized INT4/INT8 kernels. `KleidiAI::getInstance()` checks for `sme2` support and selects `AccelType`.

**Sources:** [source/backend/cpu/arm/CMakeLists.txt:40-46](), [source/backend/cpu/compute/CommonOptFunction.h:41-43](), [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:69-81]()

### x86/x64 Implementations

Optimized for SSE, AVX, and AVX512. The `MNNFunctionInit` dispatcher selects kernels like `_SSE_MNNPackedMatMul` or `_AVX_MNNPackedMatMul` based on CPUID.

**Sources:** [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:88-100](), [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:108-118]()

---

## Summary of Implementation Files

| File Path | Role |
|-----------|------|
| `source/backend/cpu/compute/ConvolutionFloatFactory.cpp` | Factory for creating convolution executors (Direct, Winograd, Strassen, KleidiAI). |
| `source/backend/cpu/compute/Convolution1x1Strassen.cpp` | Implementation of Strassen-based 1x1 convolution. |
| `source/backend/cpu/compute/ConvInt8TiledExecutor.cpp` | Executor for INT8 tiled convolution and weight reordering. |
| `source/backend/cpu/compute/Int8FunctionsOpt.cpp` | Dispatcher and generic kernels for INT8 matrix multiplication. |
| `source/backend/cpu/x86_x64/FunctionDispatcher.cpp` | Runtime dispatcher for x86 SIMD optimizations. |
| `source/backend/cpu/compute/CommonOptFunction.cpp` | Common mathematical and quantization utility functions. |

**Sources:** [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:1-33](), [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:1-21](), [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:1-19]()

---

# Page: Attention Operations

# Attention Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [express/Expr.cpp](express/Expr.cpp)
- [express/RuntimeAttr.hpp](express/RuntimeAttr.hpp)
- [express/Utils.cpp](express/Utils.cpp)
- [express/module/Module.cpp](express/module/Module.cpp)
- [express/module/PipelineModule.cpp](express/module/PipelineModule.cpp)
- [express/module/StaticModule.cpp](express/module/StaticModule.cpp)
- [include/MNN/expr/Expr.hpp](include/MNN/expr/Expr.hpp)
- [source/backend/arm82/asm/arm64/MNNRankOneUpdateFp16.S](source/backend/arm82/asm/arm64/MNNRankOneUpdateFp16.S)
- [source/backend/cpu/CPUAttention.cpp](source/backend/cpu/CPUAttention.cpp)
- [source/backend/cpu/CPUAttention.hpp](source/backend/cpu/CPUAttention.hpp)
- [source/backend/cpu/CPUKVCacheManager.cpp](source/backend/cpu/CPUKVCacheManager.cpp)
- [source/backend/cpu/CPUKVCacheManager.hpp](source/backend/cpu/CPUKVCacheManager.hpp)
- [source/backend/cpu/CPULinearAttention.cpp](source/backend/cpu/CPULinearAttention.cpp)
- [source/backend/cpu/CPULinearAttention.hpp](source/backend/cpu/CPULinearAttention.hpp)
- [source/backend/cpu/arm/arm64/MNNRankOneUpdate.S](source/backend/cpu/arm/arm64/MNNRankOneUpdate.S)
- [source/backend/cpu/compute/TurboQuant.hpp](source/backend/cpu/compute/TurboQuant.hpp)
- [source/backend/metal/MetalKVCacheManager.mm](source/backend/metal/MetalKVCacheManager.mm)
- [source/core/KVMeta.hpp](source/core/KVMeta.hpp)
- [source/core/Tensor.cpp](source/core/Tensor.cpp)
- [source/shape/ShapeAttention.cpp](source/shape/ShapeAttention.cpp)
- [test/op/LinearAttentionTest.cpp](test/op/LinearAttentionTest.cpp)
- [test/speed/LinearAttentionSpeed.cpp](test/speed/LinearAttentionSpeed.cpp)
- [tools/cpp/ExprDebug.hpp](tools/cpp/ExprDebug.hpp)
- [transformers/llm/benchmark/llm_nightly.sh](transformers/llm/benchmark/llm_nightly.sh)
- [transformers/llm/engine/demo/rollback_demo.cpp](transformers/llm/engine/demo/rollback_demo.cpp)
- [transformers/llm/engine/tools/CMakeLists.txt](transformers/llm/engine/tools/CMakeLists.txt)
- [transformers/llm/engine/tools/llm_bench.cpp](transformers/llm/engine/tools/llm_bench.cpp)
- [transformers/llm/engine/tools/ppl_eval.cpp](transformers/llm/engine/tools/ppl_eval.cpp)
- [transformers/llm/eval/evaluate_perplexity.py](transformers/llm/eval/evaluate_perplexity.py)
- [transformers/llm/eval/llm_eval.py](transformers/llm/eval/llm_eval.py)
- [transformers/llm/export/utils/lora.py](transformers/llm/export/utils/lora.py)

</details>



## Overview

Attention Operations in MNN provide optimized implementations of the attention mechanism used in transformer models. MNN supports multiple attention variants including standard attention, Flash Attention for memory-efficient computation, and Linear Attention (such as Gated Delta Rule) for efficient long-context processing. These operations are critical for LLM inference and are available across CPU and GPU backends.

For general transformer model export and configuration, see [LLM Model Export Pipeline](#5.4). For KV cache lifecycle management in the LLM runtime, see [KV Cache Management](#7.3).

## Attention Variants

MNN implements four main attention computation strategies on the CPU:

| Variant | Description | Use Case | Memory Pattern |
|---------|-------------|----------|----------------|
| **Standard Attention** | Full $Q \times K^T$ followed by softmax and scores $\times V$ | Small sequences, full context | $O(L^2)$ memory |
| **Flash Attention** | Block-wise computation with online softmax updates | Long sequences, memory-constrained | $O(L \times \text{block\_size})$ |
| **Quantized Attention** | Int8/TQ quantization of K, V tensors [source/backend/cpu/CPUAttention.cpp:156-180]() | Extreme memory constraints | 4x memory reduction |
| **Linear Attention** | Recurrent/Convolutional attention (e.g., Gated Delta Rule) [source/backend/cpu/CPULinearAttention.cpp:88-92]() | Recurrent transformers (Mamba/Sana) | $O(L)$ or $O(1)$ state |

The attention variant is selected at runtime based on the `attentionOption` hint configured in the backend runtime [source/backend/cpu/CPUAttention.cpp:151-153]().

**Diagram: Attention Execution Flow**

```mermaid
graph TB
    Input["Query/Key/Value<br/>Tensors"]
    Config["Runtime Config<br/>attentionOption"]
    
    subgraph "Variant Selection"
        SelectFlash["Check Flash Flag<br/>attentionOption/8==1"]
        SelectQuant["Check Quant Flags<br/>attentionOption%8"]
    end
    
    subgraph "Standard Attention"
        StdQK["Q @ K^T<br/>MNNPackedMatMul"]
        StdMask["Apply Mask<br/>_maskQK"]
        StdSoftmax["Softmax<br/>MNNSoftmax"]
        StdQKV["QK @ V<br/>MNNPackedMatMul"]
    end
    
    subgraph "Flash Attention"
        FlashBlock["Block Loop<br/>mBlockKV chunks"]
        FlashQK["Block Q @ K^T<br/>Per block"]
        FlashSoftmax["Online Softmax<br/>Running max/sum"]
        FlashQKV["Block QK @ V"]
        FlashUpdate["Update Output<br/>MNNFlashAttentionUpdateBlockOutput"]
    end
    
    subgraph "Quantized Path"
        QuantQ["Quantize Q<br/>MNNFloat2Int8"]
        Int8Gemm["Int8 GEMM<br/>Int8GemmKernel"]
        DequantOut["Dequantize Output"]
    end
    
    Input --> Config
    Config --> SelectFlash
    Config --> SelectQuant
    
    SelectFlash -->|"False"| SelectQuant
    SelectFlash -->|"True"| FlashBlock
    
    SelectQuant -->|"Standard"| StdQK
    SelectQuant -->|"Quantized"| QuantQ
    
    StdQK --> StdMask
    StdMask --> StdSoftmax
    StdSoftmax --> StdQKV
    
    FlashBlock --> FlashQK
    FlashQK --> FlashSoftmax
    FlashSoftmax --> FlashQKV
    FlashQKV --> FlashUpdate
    FlashUpdate -->|"Next block"| FlashBlock
    
    QuantQ --> Int8Gemm
    Int8Gemm --> DequantOut
```

Sources: [source/backend/cpu/CPUAttention.cpp:144-188](), [source/backend/cpu/CPUAttention.cpp:32-142]()

## CPU Implementation Architecture

The `CPUAttention` execution class implements the attention operation on the CPU backend with extensive SIMD optimizations.

**Class Structure**

```mermaid
graph TB
    CPUAttention["CPUAttention<br/>Execution"]
    Backend["CPUBackend"]
    KVMgr["CPUKVCacheManager"]
    
    subgraph "Core Functions"
        onResize["onResize()<br/>Memory allocation"]
        onExecute["onExecute()<br/>Compute attention"]
        onClone["onClone()<br/>Session cloning"]
    end
    
    subgraph "Helper Functions"
        maskQK["_maskQK&lt;T&gt;()<br/>Apply causal/custom mask"]
    end
    
    subgraph "Memory Buffers"
        PackQ["mPackQ<br/>Packed query tensor"]
        PackQKV["mPackQKV<br/>Packed output"]
        TempQK["mTempQKBlock<br/>QK scores buffer"]
        RunningMax["mRunningMax<br/>Flash attention state"]
        RunningSum["mRunningSum<br/>Flash attention state"]
    end
    
    CPUAttention --> Backend
    CPUAttention --> KVMgr
    
    CPUAttention --> onResize
    CPUAttention --> onExecute
    CPUAttention --> onClone
    
    onResize --> PackQ
    onResize --> PackQKV
    onResize --> TempQK
    onResize --> RunningMax
    onResize --> RunningSum
    
    onExecute --> maskQK
```

Sources: [source/backend/cpu/CPUAttention.cpp:144-154](), [source/backend/cpu/CPUAttention.cpp:191-205](), [source/backend/cpu/CPUAttention.hpp:1-50]()

### Key Implementation Details

The `onResize()` method [source/backend/cpu/CPUAttention.cpp:144-205]() performs the following initialization:

1.  **Backend Configuration Retrieval**: Queries `CPUBackend` for core function pointers and thread count (`mThreadNum`) [source/backend/cpu/CPUAttention.cpp:145-148]().
2.  **Attention Mode Selection**: Reads `attentionOption` hint to determine Flash Attention (`mUseFlashAttention`) and quantization modes (`mKeyQuantMode`, `mValueQuantMode`) [source/backend/cpu/CPUAttention.cpp:151-160]().
3.  **Quantization Configuration**: Maps `quantMode` (0-6) to specific `KVQuantMode` types like `Int8`, `TQ3`, or `TQ4` [source/backend/cpu/CPUAttention.cpp:161-184]().
4.  **KV Cache Setup**: Configures the `CPUKVCacheManager` with the determined quantization and Flash Attention modes [source/backend/cpu/CPUAttention.cpp:199-199]().

## Masking Support

The `_maskQK` template function [source/backend/cpu/CPUAttention.cpp:33-142]() applies attention masks to QK scores with two distinct behaviors:

**Figure 1: Full Context Masking (Prefill)**
Context: Cross Attention or Prefill stage. The mask tensor dimensions match the logical QK matrix exactly. `mask[row * stride + col]` is applied directly [source/backend/cpu/CPUAttention.cpp:36-54]().

**Figure 2: Decoding Stage Masking (KV Cache Reuse)**
Context: Self-Attention Inference. `gapLen` represents the History KV Cache, which is implicitly visible. The Mask Tensor only covers the current sequence window [source/backend/cpu/CPUAttention.cpp:58-88]().

**Lower Triangular Optimization**: When `isLowerTriangular` is true and keys are quantized, the masking logic is optimized to avoid redundant calculations [source/backend/cpu/CPUAttention.cpp:90-92]().

Sources: [source/backend/cpu/CPUAttention.cpp:33-142]()

## Linear Attention (Gated Delta Rule)

MNN supports linear attention mechanisms like the **Gated Delta Rule** (used in models like Sana) via the `CPULinearAttention` class [source/backend/cpu/CPULinearAttention.cpp:27]().

### State Management
Linear attention maintains persistent states in the `StateCache` [source/backend/cpu/CPULinearAttention.hpp:24-37]():
- `mConvState`: Stores the padding state for 1D convolutions [source/backend/cpu/CPULinearAttention.hpp:25-25]().
- `mRecurrentState`: Stores the recurrent state matrix $S$ of size $[B, H, d_k, d_v]$ [source/backend/cpu/CPULinearAttention.hpp:26-26]().
- **Snapshots**: Captures post-prefix states (`mConvStateSnapshot`, `mRecurrentStateSnapshot`) to support efficient history erasure/rollback [source/backend/cpu/CPULinearAttention.hpp:29-31]().

### Implementation Logic
The `onResize` logic handles state initialization and restoration [source/backend/cpu/CPULinearAttention.cpp:74-150]():
- **Fresh Prefill**: Zeroes out states and invalidates snapshots [source/backend/cpu/CPULinearAttention.cpp:140-147]().
- **Rollback**: Restores states from snapshots if `mMeta->remove > 0` [source/backend/cpu/CPULinearAttention.cpp:123-139]().
- **Prefix Loading**: Supports loading prefix states directly from disk via memory mapping [source/backend/cpu/CPULinearAttention.cpp:112-121]().

Sources: [source/backend/cpu/CPULinearAttention.cpp:74-150](), [source/backend/cpu/CPULinearAttention.hpp:24-37]()

## KV Cache Management

The `CPUKVCacheManager` handles the lifecycle of Key and Value tensors, including memory expansion and disk offloading.

**Cache Management Operations**

| Function | Description |
|----------|-------------|
| `expandKVCacheInMem` | Expands the cache size in RAM and copies old data when sequence length exceeds allocation [source/backend/cpu/CPUKVCacheManager.cpp:20-96](). |
| `moveKVCacheFromMemToDisk` | Moves cache data to memory-mapped files on disk to save RAM [source/backend/cpu/CPUKVCacheManager.cpp:102-142](). |
| `setKVQuantMode` | Configures Int8 or TQ quantization for the cache [source/backend/cpu/CPUAttention.cpp:199-199](). |

**Diagram: Code Entity Space - KV Cache Interaction**

```mermaid
classDiagram
    class CPUAttention {
        -CPUKVCacheManager* mKVCacheManager
        +onExecute(inputs, outputs)
    }
    class CPUKVCacheManager {
        -std::shared_ptr~Tensor~ mPastKey
        -std::shared_ptr~Tensor~ mPastValue
        +expandKVCacheInMem(oldMaxLength)
        +moveKVCacheFromMemToDisk(oldMaxLength)
    }
    class Tensor {
        +host~T~()
        +stride(axis)
    }
    CPUAttention --> CPUKVCacheManager : manages
    CPUKVCacheManager --> Tensor : owns key/value
```

Sources: [source/backend/cpu/CPUKVCacheManager.cpp:20-142](), [source/backend/cpu/CPUAttention.cpp:191-205]()

## Performance and Evaluation

MNN provides tools to benchmark and evaluate attention performance and model accuracy.

### llm_bench
A C++ tool to measure prefill and decode speeds [transformers/llm/engine/tools/llm_bench.cpp:1-67](). It supports configuring `attentionOption` (0-10) to test different variants and quantization schemes [transformers/llm/engine/tools/llm_bench.cpp:81-81]().

### Perplexity Evaluation
The `evaluate_perplexity.py` script measures model quality using Cross Entropy loss [transformers/llm/eval/evaluate_perplexity.py:36-56](). It allows users to toggle `attention_mode` to verify that optimizations like Flash Attention or 8-bit quantization maintain acceptable perplexity [transformers/llm/eval/evaluate_perplexity.py:75-86]().

Sources: [transformers/llm/engine/tools/llm_bench.cpp:25-67](), [transformers/llm/eval/evaluate_perplexity.py:1-90]()

---

# Page: GPU Backends

# GPU Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [express/Executor.cpp](express/Executor.cpp)
- [include/MNN/expr/Executor.hpp](include/MNN/expr/Executor.hpp)
- [source/backend/metal/ConvSimdGroupShader.hpp](source/backend/metal/ConvSimdGroupShader.hpp)
- [source/backend/metal/MetalBackend.hpp](source/backend/metal/MetalBackend.hpp)
- [source/backend/metal/MetalBackend.mm](source/backend/metal/MetalBackend.mm)
- [source/backend/metal/MetalConvolution1x1.mm](source/backend/metal/MetalConvolution1x1.mm)
- [source/backend/opencl/core/MmapPool.cpp](source/backend/opencl/core/MmapPool.cpp)
- [source/backend/opencl/core/MmapPool.hpp](source/backend/opencl/core/MmapPool.hpp)
- [source/backend/opencl/core/OpenCLBackend.cpp](source/backend/opencl/core/OpenCLBackend.cpp)
- [source/backend/opencl/core/OpenCLBackend.hpp](source/backend/opencl/core/OpenCLBackend.hpp)
- [source/backend/opencl/core/OpenCLGemmTune.cpp](source/backend/opencl/core/OpenCLGemmTune.cpp)
- [source/backend/opencl/core/OpenCLRunningUtils.cpp](source/backend/opencl/core/OpenCLRunningUtils.cpp)
- [source/backend/opencl/core/OpenCLRunningUtils.hpp](source/backend/opencl/core/OpenCLRunningUtils.hpp)
- [source/backend/opencl/core/OpenCLTuneHeuristic.hpp](source/backend/opencl/core/OpenCLTuneHeuristic.hpp)
- [source/backend/opencl/core/runtime/OpenCLRuntime.cpp](source/backend/opencl/core/runtime/OpenCLRuntime.cpp)
- [source/backend/opencl/core/runtime/OpenCLRuntime.hpp](source/backend/opencl/core/runtime/OpenCLRuntime.hpp)
- [source/backend/opencl/execution/buffer/AttentionBufExecution.cpp](source/backend/opencl/execution/buffer/AttentionBufExecution.cpp)
- [source/backend/opencl/execution/buffer/AttentionBufExecution.hpp](source/backend/opencl/execution/buffer/AttentionBufExecution.hpp)
- [source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp](source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp)
- [source/backend/opencl/execution/cl/attention_buf.cl](source/backend/opencl/execution/cl/attention_buf.cl)
- [source/backend/opencl/execution/cl/attention_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/attention_buf_mnn_cl.cpp)
- [source/backend/opencl/execution/cl/buffer_convert_quant.cl](source/backend/opencl/execution/cl/buffer_convert_quant.cl)
- [source/backend/opencl/execution/cl/gemm_conv1x1_buf.cl](source/backend/opencl/execution/cl/gemm_conv1x1_buf.cl)
- [source/backend/opencl/execution/cl/gemm_conv1x1_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/gemm_conv1x1_buf_mnn_cl.cpp)
- [source/backend/opencl/execution/cl/gemv_conv1x1_buf.cl](source/backend/opencl/execution/cl/gemv_conv1x1_buf.cl)
- [source/backend/opencl/execution/cl/gemv_conv1x1_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/gemv_conv1x1_buf_mnn_cl.cpp)
- [source/backend/vulkan/CMakeLists.txt](source/backend/vulkan/CMakeLists.txt)
- [source/backend/vulkan/buffer/backend/VulkanBackend.cpp](source/backend/vulkan/buffer/backend/VulkanBackend.cpp)
- [source/backend/vulkan/buffer/backend/VulkanBackend.hpp](source/backend/vulkan/buffer/backend/VulkanBackend.hpp)
- [source/backend/vulkan/buffer/execution/VulkanBasicExecution.cpp](source/backend/vulkan/buffer/execution/VulkanBasicExecution.cpp)
- [source/backend/vulkan/buffer/execution/VulkanBasicExecution.hpp](source/backend/vulkan/buffer/execution/VulkanBasicExecution.hpp)
- [source/backend/vulkan/component/VulkanTimeProfiler.hpp](source/backend/vulkan/component/VulkanTimeProfiler.hpp)
- [source/backend/vulkan/image/backend/VulkanBackend.cpp](source/backend/vulkan/image/backend/VulkanBackend.cpp)
- [source/backend/vulkan/image/backend/VulkanBackend.hpp](source/backend/vulkan/image/backend/VulkanBackend.hpp)
- [source/backend/vulkan/image/execution/VulkanBasicExecution.cpp](source/backend/vulkan/image/execution/VulkanBasicExecution.cpp)
- [source/backend/vulkan/image/execution/VulkanBasicExecution.hpp](source/backend/vulkan/image/execution/VulkanBasicExecution.hpp)
- [source/backend/vulkan/runtime/VulkanRuntime.hpp](source/backend/vulkan/runtime/VulkanRuntime.hpp)
- [source/core/ConvolutionCommon.cpp](source/core/ConvolutionCommon.cpp)

</details>



This page provides an overview of MNN's GPU backend architecture and the common features shared across GPU execution platforms. MNN supports three primary GPU backends: Metal (for iOS/macOS), OpenCL (cross-platform, primarily Android), and Vulkan (cross-platform). Each backend implements the same `Backend` interface but uses platform-specific APIs for shader compilation, memory management, and execution.

For detailed information on individual backends, see: [Metal Backend](#3.2.1), [OpenCL Backend](#3.2.2), and [Vulkan Backend](#3.2.3).

## Backend Architecture

GPU backends in MNN follow a common abstraction pattern that separates hardware-specific implementation from the core execution model.

### GPU System Overview
The following diagram maps the high-level GPU backend components to their respective code entities.

```mermaid
graph TB
    subgraph "Core Interface"
        Backend["Backend Interface<br/>(core/Backend.hpp)"]
    end
    
    subgraph "Metal Implementation (iOS/macOS)"
        MetalBackend["MetalBackend<br/>(backend/metal/MetalBackend.hpp)"]
        MetalRuntime["MetalRuntime<br/>(backend/metal/MetalBackend.hpp)"]
        MNNMetalContext["MNNMetalContext<br/>(backend/metal/MNNMetalContext.h)"]
    end
    
    subgraph "OpenCL Implementation (Android/Generic)"
        OpenCLBackend["OpenCLBackend<br/>(backend/opencl/core/OpenCLBackend.hpp)"]
        CLRuntime["CLRuntime<br/>(backend/opencl/core/OpenCLBackend.hpp)"]
        OpenCLRuntime["OpenCLRuntime<br/>(backend/opencl/core/runtime/OpenCLRuntime.hpp)"]
    end
    
    subgraph "Vulkan Implementation (Cross-Platform)"
        VulkanBackend["VulkanBackend<br/>(backend/vulkan/buffer/backend/VulkanBackend.hpp)"]
        VulkanRuntime["VulkanRuntime<br/>(backend/vulkan/runtime/VulkanRuntime.hpp)"]
        VulkanDevice["VulkanDevice<br/>(backend/vulkan/component/VulkanDevice.hpp)"]
    end
    
    Backend --> MetalBackend
    Backend --> OpenCLBackend
    Backend --> VulkanBackend
    
    MetalBackend --> MetalRuntime
    MetalRuntime --> MNNMetalContext
    
    OpenCLBackend --> CLRuntime
    CLRuntime --> OpenCLRuntime
    
    VulkanBackend --> VulkanRuntime
    VulkanRuntime --> VulkanDevice
```
Sources: [source/backend/metal/MetalBackend.hpp:9-81](), [source/backend/opencl/core/OpenCLBackend.hpp:47-86](), [source/backend/vulkan/buffer/backend/VulkanBackend.hpp:9-30]()

### Backend Interface
All GPU backends implement the abstract `Backend` class interface. Key GPU-specific behaviors include:
*   **Memory Acquisition**: Handled via `onAcquire` which manages device-side allocations [source/backend/opencl/core/OpenCLBackend.hpp:92-92]().
*   **Execution Creation**: Handled via `onCreate` which maps operators to specific GPU kernels [source/backend/opencl/core/OpenCLBackend.cpp:209-209]().
*   **Command Sync**: Handled via `onSync` to ensure data consistency between Host and Device [source/backend/opencl/core/OpenCLBackend.hpp:104-104]().

### Runtime Creation
Each backend has a corresponding `Runtime` class that manages device context, command queues, and memory pools. The runtime is created once and shared across multiple backend instances within a session.

*   **OpenCL**: `CLRuntime` initializes the `OpenCLRuntime` which detects platforms and creates the `cl::Context` [source/backend/opencl/core/OpenCLBackend.cpp:32-57]().
*   **Vulkan**: `VulkanBackend` uses `VulkanRuntime` to manage command pools (`VulkanCommandPool`) and pipeline factories [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:99-117]().
*   **Metal**: `MetalRuntime` manages the `MTLDevice` and shared `MNNMetalContext` for iOS/macOS [source/backend/metal/MetalBackend.mm:49-57]().

## Metal Backend

The Metal backend provides high-performance GPU acceleration for Apple platforms.

### Metal Execution Model
The Metal backend uses a specialized execution model that leverages Simdgroup operations and optimized kernels for LLM and Transformer workloads.

```mermaid
graph LR
    subgraph "Metal Logic"
        MB["MetalBackend"]
        MR["MetalRuntime"]
        MCtx["MNNMetalContext"]
    end
    
    subgraph "Optimized Kernels"
        Conv1x1["MetalConvolution1x1<br/>(MetalConvolution1x1.mm)"]
        SimdShader["ConvSimdGroupShader.hpp"]
    end
    
    subgraph "Metal API"
        MTLQueue["MTLCommandQueue"]
        MTLEncoder["MTLComputeCommandEncoder"]
    end
    
    MB --> MR
    MB --> MCtx
    MB --> Conv1x1
    Conv1x1 --> SimdShader
    MB --> MTLQueue
    MTLQueue --> MTLEncoder
```
Sources: [source/backend/metal/MetalBackend.mm:83-142](), [source/backend/metal/MetalConvolution1x1.mm:79-103](), [source/backend/metal/ConvSimdGroupShader.hpp:11-54]()

### Key Features
*   **Simdgroup Matrix**: Uses `simdgroup_multiply_accumulate` for hardware-accelerated matrix operations on supported Apple Silicon [source/backend/metal/ConvSimdGroupShader.hpp:162-205]().
*   **Weight Quantization**: Supports 2-bit, 3-bit, 4-bit, and 8-bit weight dequantization directly in shaders [source/backend/metal/MetalConvolution1x1.mm:155-163]().
*   **Memory Modes**: Supports `BackendConfig::Memory_Low` to optimize for constrained mobile environments [source/backend/metal/MetalConvolution1x1.mm:29-36]().

For details, see [Metal Backend](#3.2.1).

## OpenCL Backend

The OpenCL backend is the primary choice for Android and cross-platform GPU acceleration.

### Execution Characteristics
*   **Precision Control**: Supports `Precision_High` (FP32) and `Precision_Low` (FP16) modes [source/backend/opencl/core/OpenCLBackend.cpp:48-55]().
*   **Kernel Tuning**: Uses `TuneInfo` and `CLCache` to store and load optimized local work-group sizes (LWS) for specific hardware [source/backend/opencl/core/OpenCLBackend.cpp:87-131]().
*   **Vendor Optimizations**: Specific paths for Qualcomm Adreno (including `cl_recording_qcom`) and ARM Mali (Bifrost/Valhall) architectures [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:139-166]().
*   **LLM Support**: Includes specialized kernels for `Attention` operations and KV cache management [source/backend/opencl/execution/buffer/AttentionBufExecution.cpp:16-32]().

For details, see [OpenCL Backend](#3.2.2).

## Vulkan Backend

The Vulkan backend provides high-performance access with explicit control over resource management.

### Architecture Variants
The Vulkan backend can be built in two modes via `MNN_VULKAN_IMAGE` CMake option [source/backend/vulkan/CMakeLists.txt:1-6]():
1.  **Image Mode**: Uses `VkImage` for tensors, typically faster on mobile GPUs due to texture cache.
2.  **Buffer Mode**: Uses `VkBuffer` for tensors, providing a linear memory model.

### Core Components
*   **Pipeline Management**: `VulkanPipelineFactory` caches `VkPipeline` objects based on shader keys and specialization constants [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:152-160]().
*   **Command Recording**: Supports batch recording of operations to reduce CPU overhead via `MNN_GPU_RECORD_BATCH` [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:101-101]().
*   **Time Profiling**: Integrated `VulkanTimeProfiler` for fine-grained kernel execution measurement [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:110-112]().

For details, see [Vulkan Backend](#3.2.3).

## Summary Table: GPU Backend Capabilities

| Feature | Metal | OpenCL | Vulkan |
| :--- | :--- | :--- | :--- |
| **Platforms** | iOS, macOS | Android, Linux, Windows | Android, Windows, Linux |
| **Precision** | FP32, FP16 | FP32, FP16 | FP32, FP16 |
| **Memory** | Buffer | Buffer, Image | Buffer, Image |
| **Quantization** | 2/3/4/8-bit Weight | 4/8-bit Weight, Int8 | Weight Quantization |
| **LLM Ops** | Simdgroup Matrix | KVCache Manager | Pipeline Recording |

Sources: [source/backend/metal/MetalConvolution1x1.mm:155-163](), [source/backend/opencl/core/OpenCLBackend.cpp:48-55](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:102-102](), [source/backend/opencl/execution/buffer/AttentionBufExecution.cpp:16-20]()

---

# Page: Metal Backend

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/metal-optimize/SKILL.md](skills/metal-optimize/SKILL.md)
- [skills/mnn-mtl-release/SKILL.md](skills/mnn-mtl-release/SKILL.md)
- [skills/opencl-optimize/SKILL.md](skills/opencl-optimize/SKILL.md)
- [skills/vulkan-optimize/SKILL.md](skills/vulkan-optimize/SKILL.md)
- [source/backend/metal/CMakeLists.txt](source/backend/metal/CMakeLists.txt)
- [source/backend/metal/ConvSimdGroupShader.hpp](source/backend/metal/ConvSimdGroupShader.hpp)
- [source/backend/metal/MNNMetalContext.h](source/backend/metal/MNNMetalContext.h)
- [source/backend/metal/MNNMetalContext.mm](source/backend/metal/MNNMetalContext.mm)
- [source/backend/metal/MetalAttention.hpp](source/backend/metal/MetalAttention.hpp)
- [source/backend/metal/MetalAttention.mm](source/backend/metal/MetalAttention.mm)
- [source/backend/metal/MetalAttentionShader.hpp](source/backend/metal/MetalAttentionShader.hpp)
- [source/backend/metal/MetalBackend.hpp](source/backend/metal/MetalBackend.hpp)
- [source/backend/metal/MetalBackend.mm](source/backend/metal/MetalBackend.mm)
- [source/backend/metal/MetalCast.mm](source/backend/metal/MetalCast.mm)
- [source/backend/metal/MetalConvolution.hpp](source/backend/metal/MetalConvolution.hpp)
- [source/backend/metal/MetalConvolution.mm](source/backend/metal/MetalConvolution.mm)
- [source/backend/metal/MetalConvolution1x1.hpp](source/backend/metal/MetalConvolution1x1.hpp)
- [source/backend/metal/MetalConvolution1x1.mm](source/backend/metal/MetalConvolution1x1.mm)
- [source/backend/metal/MetalConvolutionCommon.hpp](source/backend/metal/MetalConvolutionCommon.hpp)
- [source/backend/metal/MetalConvolutionCommon.mm](source/backend/metal/MetalConvolutionCommon.mm)
- [source/backend/metal/MetalConvolutionDepthwise.hpp](source/backend/metal/MetalConvolutionDepthwise.hpp)
- [source/backend/metal/MetalConvolutionDepthwise.mm](source/backend/metal/MetalConvolutionDepthwise.mm)
- [source/backend/metal/MetalConvolutionWinograd.hpp](source/backend/metal/MetalConvolutionWinograd.hpp)
- [source/backend/metal/MetalConvolutionWinograd.mm](source/backend/metal/MetalConvolutionWinograd.mm)
- [source/backend/metal/MetalDeconvolution.hpp](source/backend/metal/MetalDeconvolution.hpp)
- [source/backend/metal/MetalDeconvolution.mm](source/backend/metal/MetalDeconvolution.mm)
- [source/backend/metal/MetalEltwise.hpp](source/backend/metal/MetalEltwise.hpp)
- [source/backend/metal/MetalEltwise.mm](source/backend/metal/MetalEltwise.mm)
- [source/backend/metal/MetalLoop.mm](source/backend/metal/MetalLoop.mm)
- [source/backend/metal/MetalPooling.hpp](source/backend/metal/MetalPooling.hpp)
- [source/backend/metal/MetalPooling.mm](source/backend/metal/MetalPooling.mm)
- [source/backend/metal/MetalRaster.hpp](source/backend/metal/MetalRaster.hpp)
- [source/backend/metal/MetalRaster.mm](source/backend/metal/MetalRaster.mm)
- [source/backend/metal/MetalReduction.hpp](source/backend/metal/MetalReduction.hpp)
- [source/backend/metal/MetalReduction.mm](source/backend/metal/MetalReduction.mm)
- [source/backend/metal/MetalSoftmax.mm](source/backend/metal/MetalSoftmax.mm)
- [source/backend/opencl/execution/cl/buffer_convert_quant.cl](source/backend/opencl/execution/cl/buffer_convert_quant.cl)
- [source/backend/opencl/execution/cl/gemm_conv1x1_buf.cl](source/backend/opencl/execution/cl/gemm_conv1x1_buf.cl)
- [source/backend/opencl/execution/cl/gemm_conv1x1_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/gemm_conv1x1_buf_mnn_cl.cpp)
- [source/backend/opencl/execution/cl/gemv_conv1x1_buf.cl](source/backend/opencl/execution/cl/gemv_conv1x1_buf.cl)
- [source/backend/opencl/execution/cl/gemv_conv1x1_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/gemv_conv1x1_buf_mnn_cl.cpp)
- [source/backend/vulkan/buffer/execution/VulkanLoop.cpp](source/backend/vulkan/buffer/execution/VulkanLoop.cpp)
- [source/backend/vulkan/buffer/execution/VulkanMatMul.cpp](source/backend/vulkan/buffer/execution/VulkanMatMul.cpp)

</details>



## Purpose and Scope

The Metal Backend provides GPU acceleration for MNN on iOS and macOS platforms using Apple's Metal framework. This backend implements a complete execution engine that manages device resources, compiles and caches compute shaders, and executes neural network operations on Apple GPUs. It features specialized optimizations for Large Language Models (LLMs) including Flash Attention, low-bit weight quantization, and support for the Metal 4 Tensor API.

**Sources:** [source/backend/metal/MetalBackend.mm:1-100](), [source/backend/metal/MetalBackend.hpp:1-50]()

## Architecture Overview

```mermaid
graph TB
    subgraph "MNN Core"
        Interpreter["Interpreter"]
        Session["Session"]
        Backend["Backend Interface"]
    end
    
    subgraph "Metal Runtime Layer"
        MetalRuntime["MetalRuntime<br/>Device & Queue Management"]
        Context["MNNMetalContext<br/>Device, Queue, Buffer Pools"]
        StaticAllocator["mStaticAllocator<br/>EagerBufferAllocator"]
        DynamicAllocator["mDynamic<br/>SingleBufferWithAllocator[]"]
    end
    
    subgraph "Metal Backend Layer"
        MetalBackend["MetalBackend<br/>Execution Coordinator"]
        BufferPool["mBufferPool<br/>Dynamic Buffer Allocator"]
        CommandQueue["_commandQueue<br/>MTLCommandQueue"]
        CommandBuffer["_commandBuffer<br/>MTLCommandBuffer"]
        ComputeEncoder["mComputeEncoder<br/>MTLComputeCommandEncoder"]
    end
    
    subgraph "Execution Layer"
        MetalExecution["MetalExecution<br/>Base Execution Class"]
        MetalConv1x1["MetalConvolution1x1"]
        MetalAttention["AttentionBufExecution"]
        MetalLoop["MetalBatchMatMul"]
        MetalBinary["MetalBinary"]
    end
    
    subgraph "Shader Management"
        PipelineCache["mCachePipeine<br/>map<vector<string>, MTLComputePipelineState>"]
        ShaderSources["Shader Source Code<br/>gBasicConvPrefix, gMatMulDivMask, etc."]
        CompileOptions["MTLCompileOptions<br/>Preprocessor Macros"]
    end
    
    Backend --> MetalRuntime
    MetalRuntime --> Context
    MetalRuntime --> StaticAllocator
    MetalRuntime --> DynamicAllocator
    
    MetalRuntime --> MetalBackend
    MetalBackend --> BufferPool
    MetalBackend --> CommandQueue
    MetalBackend --> CommandBuffer
    CommandBuffer --> ComputeEncoder
    
    MetalBackend --> MetalExecution
    MetalExecution --> MetalConv1x1
    MetalExecution --> MetalAttention
    MetalExecution --> MetalLoop
    MetalExecution --> MetalBinary
    
    MetalBackend --> PipelineCache
    PipelineCache --> ShaderSources
    ShaderSources --> CompileOptions
```

The Metal backend operates in three layers: **Runtime** (device/resource management), **Backend** (execution coordination), and **Execution** (operator implementation). The `MetalRuntime` manages the Metal device and allocators, `MetalBackend` coordinates command encoding and buffer management, and individual `Execution` subclasses implement specific operations.

**Sources:** [source/backend/metal/MetalBackend.hpp:28-117](), [source/backend/metal/MetalBackend.mm:83-146]()

## Runtime Management

### MetalRuntime Class

The `MetalRuntime` class manages Metal device resources and provides factory methods for creating backends. It handles hardware capability detection and maintains the global pipeline cache.

```mermaid
graph TB
    MetalRuntime["MetalRuntime"]
    
    subgraph "Device Management"
        mContext["mContext<br/>void* -> MNNMetalContext"]
        mQueue["mQueue<br/>id<MTLCommandQueue>"]
        mUserSync["mUserSync<br/>User-provided Queue"]
    end
    
    subgraph "Memory Allocators"
        mStaticAllocator["mStaticAllocator<br/>shared_ptr<EagerBufferAllocator>"]
        mStaticAllocatorRaw["mStaticAllocatorRaw<br/>Raw Buffer Allocator"]
        mStaticAllocatorMMap["mStaticAllocatorMMap<br/>Memory-Mapped Allocator"]
        mDynamic["mDynamic<br/>vector<SingleBufferWithAllocator>"]
    end
    
    subgraph "Capability Detection"
        mSimdGroupReduce["mSimdGroupReduce<br/>SIMD Group Reduce Support"]
        mSimdGroupMatrix["mSimdGroupMatrix<br/>SIMD Group Matrix Support"]
        mTensorOps["mTensorOps<br/>Metal 4 Tensor API Support"]
    end
    
    subgraph "Pipeline Caching"
        mCachePipeine["mCachePipeine<br/>map<vector<string>, MTLComputePipelineState>"]
        mTunedThreadGroup["mTunedThreadGroup<br/>Tuned Work Group Sizes"]
    end
    
    MetalRuntime --> mContext
    MetalRuntime --> mQueue
    MetalRuntime --> mUserSync
    
    MetalRuntime --> mStaticAllocator
    MetalRuntime --> mStaticAllocatorRaw
    MetalRuntime --> mStaticAllocatorMMap
    MetalRuntime --> mDynamic
    
    MetalRuntime --> mSimdGroupReduce
    MetalRuntime --> mSimdGroupMatrix
    MetalRuntime --> mTensorOps
    
    MetalRuntime --> mCachePipeine
    MetalRuntime --> mTunedThreadGroup
```

Key hardware features detected at runtime:
- **SIMD Group Reduce** (`supportSimdGroupReduce()`): Enables efficient reductions across 32 threads. [source/backend/metal/MetalBackend.hpp:40-42]()
- **SIMD Group Matrix** (`supportSimdGroupMatrix()`): Enables hardware matrix multiplication primitives. [source/backend/metal/MetalBackend.hpp:43-45]()
- **Tensor Operations** (`supportTensorOps()`): Enables the Metal 4 Tensor API. [source/backend/metal/MetalBackend.hpp:46-48]()

### Device Capability Testing

The backend tests for Metal 4 Tensor API support by attempting to compile a dummy kernel using `<metal_tensor>`. If compilation fails, the feature is disabled.

**Sources:** [source/backend/metal/MetalBackend.mm:100-139]()

## Backend Implementation

### MetalBackend Class

The `MetalBackend` class is the primary interface for command encoding and resource allocation during model execution.

| Member | Type | Purpose |
|--------|------|---------|
| `mRuntime` | `const MetalRuntime*` | Reference to runtime for device access. [source/backend/metal/MetalBackend.hpp:184-186]() |
| `_commandQueue` | `id<MTLCommandQueue>` | Queue for command buffer submission. [source/backend/metal/MetalBackend.mm:95-99]() |
| `_commandBuffer` | `id<MTLCommandBuffer>` | Current active command buffer. [source/backend/metal/MetalBackend.mm:140]() |
| `mComputeEncoder` | `id<MTLComputeCommandEncoder>` | Current compute encoder. [source/backend/metal/MetalBackend.hpp:195]() |
| `mBufferPool` | `unique_ptr<BufferAllocator>` | Dynamic buffer allocator for activations. [source/backend/metal/MetalBackend.mm:88]() |

### GPU State Management

On iOS, the backend monitors application state to prevent GPU crashes when the app is backgrounded. It uses `mGPUEnabledSwitch` and notification observers to track `UIApplicationState`.

**Sources:** [source/backend/metal/MetalBackend.mm:148-176]()

## Memory Management

### Buffer Allocation

The Metal backend uses `MetalRuntimeAllocator` to wrap `MTLBuffer` objects. It supports three main allocation types:
1. **Static**: For weights and persistent constants. [source/backend/metal/MetalBackend.hpp:95]()
2. **Dynamic**: For intermediate activations, managed via `EagerBufferAllocator`. [source/backend/metal/MetalBackend.hpp:89]()
3. **MMap**: For memory-mapped model weights. [source/backend/metal/MetalBackend.hpp:97]()

### Tensor Content Retrieval

The `MNNMetalGetTensorContent` function provides access to the underlying `id<MTLBuffer>` and offset for a given MNN Tensor.

**Sources:** [source/backend/metal/MetalBackend.mm:29-39]()

## Shader Compilation and Caching

The backend uses a dictionary-based cache for `MTLComputePipelineState` objects. Shaders are often compiled with preprocessor macros to specialize them for specific data types (`ftype`) or architectural features.

```mermaid
graph TB
    Compile["pipelineWithSourceOption()"]
    Library["newLibraryWithSource:options:error:"]
    Function["newFunctionWithName:"]
    State["newComputePipelineStateWithFunction:error:"]
    
    Compile --> Library
    Library --> Function
    Function --> State
```

**Sources:** [source/backend/metal/MNNMetalContext.mm:145-162]()

## Specialized Kernels

### Convolution 1x1

`MetalConvolution1x1` handles 1x1 convolutions, including low-bit quantized weights (2, 3, 4, 8 bits). It selects between standard GEMM kernels and SIMD-group optimized kernels based on the device capabilities and sequence length.

- **Dequantization**: Can be performed in-shader or as a pre-processing step. [source/backend/metal/MetalConvolution1x1.mm:136-145]()
- **SIMD Group Matrix**: Uses `simdgroup_multiply_accumulate` for high-performance matrix multiplication. [source/backend/metal/ConvSimdGroupShader.hpp:194-199]()

### Attention and KV Cache

`AttentionBufExecution` implements multi-head attention optimized for LLM inference.

- **KV Cache**: Managed by `MetalKVCacheManager`, supporting chunked expansion and alignment. [source/backend/metal/MetalAttention.mm:51-57]()
- **Flash Attention**: Implements tiled softmax and accumulation to reduce memory bandwidth requirements. [source/backend/metal/MetalAttention.hpp:50-51]()
- **Shader Specialization**: Shaders are specialized for `GROUP_SIZE`, `CAUSAL_MASK`, and `SIMD_GROUP_REDUCE`. [source/backend/metal/MetalAttention.mm:161-170]()

**Sources:** [source/backend/metal/MetalAttention.mm:33-59](), [source/backend/metal/MetalAttention.hpp:22-40]()

### Loop and BatchMatMul

The `MetalBatchMatMul` execution (part of `MetalLoop`) uses a templated shader `loop_matmul` to perform matrix multiplications within loop regions. It supports optional bias addition and broadcast strides.

**Sources:** [source/backend/metal/MetalLoop.mm:18-169](), [source/backend/metal/MetalLoop.mm:191-205]()

### Depthwise Convolution

`MetalConvolutionDepthwise` implements depthwise convolutions. It includes specialized kernels for packing weights and biases (`depthwise_weight_pack`, `depthwise_bias_pack`) when weights are dynamic.

**Sources:** [source/backend/metal/MetalConvolutionDepthwise.mm:20-76](), [source/backend/metal/MetalConvolutionDepthwise.mm:109-128]()

## Data Transformation

The backend provides `MetalConvolutionCommon` to handle weight format conversion. It converts standard weights into the `[g][o/4][i/4][h][w][16]` layout optimized for Metal's `float4` and SIMD operations.

**Sources:** [source/backend/metal/MetalConvolutionCommon.mm:58-79](), [source/backend/metal/MetalConvolutionCommon.mm:160-200]()

---

# Page: OpenCL Backend

# OpenCL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [express/Executor.cpp](express/Executor.cpp)
- [express/module/MoEModule.cpp](express/module/MoEModule.cpp)
- [include/MNN/expr/Executor.hpp](include/MNN/expr/Executor.hpp)
- [source/backend/cuda/execution/LinearAttentionExecution.cu](source/backend/cuda/execution/LinearAttentionExecution.cu)
- [source/backend/cuda/execution/LinearAttentionExecution.hpp](source/backend/cuda/execution/LinearAttentionExecution.hpp)
- [source/backend/metal/MetalLinearAttention.hpp](source/backend/metal/MetalLinearAttention.hpp)
- [source/backend/metal/MetalLinearAttention.mm](source/backend/metal/MetalLinearAttention.mm)
- [source/backend/metal/MetalLinearAttentionShader.hpp](source/backend/metal/MetalLinearAttentionShader.hpp)
- [source/backend/opencl/core/MmapPool.cpp](source/backend/opencl/core/MmapPool.cpp)
- [source/backend/opencl/core/MmapPool.hpp](source/backend/opencl/core/MmapPool.hpp)
- [source/backend/opencl/core/OpenCLBackend.cpp](source/backend/opencl/core/OpenCLBackend.cpp)
- [source/backend/opencl/core/OpenCLBackend.hpp](source/backend/opencl/core/OpenCLBackend.hpp)
- [source/backend/opencl/core/OpenCLGemmTune.cpp](source/backend/opencl/core/OpenCLGemmTune.cpp)
- [source/backend/opencl/core/OpenCLRunningUtils.cpp](source/backend/opencl/core/OpenCLRunningUtils.cpp)
- [source/backend/opencl/core/OpenCLRunningUtils.hpp](source/backend/opencl/core/OpenCLRunningUtils.hpp)
- [source/backend/opencl/core/OpenCLTuneHeuristic.hpp](source/backend/opencl/core/OpenCLTuneHeuristic.hpp)
- [source/backend/opencl/core/runtime/OpenCLRuntime.cpp](source/backend/opencl/core/runtime/OpenCLRuntime.cpp)
- [source/backend/opencl/core/runtime/OpenCLRuntime.hpp](source/backend/opencl/core/runtime/OpenCLRuntime.hpp)
- [source/backend/opencl/execution/buffer/AttentionBufExecution.cpp](source/backend/opencl/execution/buffer/AttentionBufExecution.cpp)
- [source/backend/opencl/execution/buffer/AttentionBufExecution.hpp](source/backend/opencl/execution/buffer/AttentionBufExecution.hpp)
- [source/backend/opencl/execution/buffer/ConvBufExecution.cpp](source/backend/opencl/execution/buffer/ConvBufExecution.cpp)
- [source/backend/opencl/execution/buffer/ConvBufExecution.hpp](source/backend/opencl/execution/buffer/ConvBufExecution.hpp)
- [source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp](source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp)
- [source/backend/opencl/execution/buffer/ConvBufWinograd.cpp](source/backend/opencl/execution/buffer/ConvBufWinograd.cpp)
- [source/backend/opencl/execution/buffer/ConvSubgroupBufExecution.cpp](source/backend/opencl/execution/buffer/ConvSubgroupBufExecution.cpp)
- [source/backend/opencl/execution/buffer/DeconvBufExecution.cpp](source/backend/opencl/execution/buffer/DeconvBufExecution.cpp)
- [source/backend/opencl/execution/buffer/DeconvBufExecution.hpp](source/backend/opencl/execution/buffer/DeconvBufExecution.hpp)
- [source/backend/opencl/execution/buffer/DepthwiseConvBufExecution.cpp](source/backend/opencl/execution/buffer/DepthwiseConvBufExecution.cpp)
- [source/backend/opencl/execution/buffer/DepthwiseConvSubgroupBufExecution.cpp](source/backend/opencl/execution/buffer/DepthwiseConvSubgroupBufExecution.cpp)
- [source/backend/opencl/execution/buffer/GroupNormBufExecution.cpp](source/backend/opencl/execution/buffer/GroupNormBufExecution.cpp)
- [source/backend/opencl/execution/buffer/LayerNormBufExecution.cpp](source/backend/opencl/execution/buffer/LayerNormBufExecution.cpp)
- [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp](source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp)
- [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.hpp](source/backend/opencl/execution/buffer/LinearAttentionBufExecution.hpp)
- [source/backend/opencl/execution/buffer/ReluBufExecution.cpp](source/backend/opencl/execution/buffer/ReluBufExecution.cpp)
- [source/backend/opencl/execution/buffer/ScaleBufExecution.cpp](source/backend/opencl/execution/buffer/ScaleBufExecution.cpp)
- [source/backend/opencl/execution/cl/attention_buf.cl](source/backend/opencl/execution/cl/attention_buf.cl)
- [source/backend/opencl/execution/cl/attention_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/attention_buf_mnn_cl.cpp)
- [source/backend/opencl/execution/cl/linear_attention_buf.cl](source/backend/opencl/execution/cl/linear_attention_buf.cl)
- [source/backend/opencl/execution/cl/linear_attention_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/linear_attention_buf_mnn_cl.cpp)
- [source/backend/opencl/execution/cl/opencl_source_map.hpp](source/backend/opencl/execution/cl/opencl_source_map.hpp)
- [source/backend/opencl/execution/cl/unary_buf.cl](source/backend/opencl/execution/cl/unary_buf.cl)
- [source/backend/opencl/execution/cl/unary_buf_mnn_cl.cpp](source/backend/opencl/execution/cl/unary_buf_mnn_cl.cpp)
- [source/backend/opencl/execution/cl/unary_mnn_cl.cpp](source/backend/opencl/execution/cl/unary_mnn_cl.cpp)
- [source/core/ConvolutionCommon.cpp](source/core/ConvolutionCommon.cpp)

</details>



## Purpose and Scope

The OpenCL Backend provides GPU acceleration for MNN using the OpenCL framework. It enables cross-platform GPU execution on devices from various vendors including ARM Mali, Qualcomm Adreno, Intel, and AMD Radeon GPUs. This backend handles device initialization, memory management, kernel compilation, and operation execution on OpenCL-capable hardware.

For CPU backend optimizations, see [3.1](). For other GPU backends (Metal, CUDA), see [3.2.1]() and [3.3]().

## Architecture Overview

The OpenCL backend is structured in three layers: runtime management, backend interface, and operation implementations.

### Core Component Relationships

Title: OpenCL Backend Class Structure
```mermaid
graph TB
    subgraph "MNN Core"
        Runtime["Runtime<br/>(abstract)"]
        Backend["Backend<br/>(abstract)"]
    end
    
    subgraph "OpenCL Runtime Layer"
        CLRuntime["CLRuntime<br/>implements Runtime"]
        OpenCLRuntime["OpenCLRuntime<br/>device management"]
        Context["cl::Context"]
        CommandQueue["cl::CommandQueue"]
        Device["cl::Device"]
    end
    
    subgraph "Backend Layer"
        OpenCLBackend["OpenCLBackend<br/>implements Backend"]
        Creator["OpenCLBackend::Creator<br/>operation factory"]
    end
    
    subgraph "Memory Management"
        ImagePool["ImagePool<br/>cl::Image2D allocator"]
        BufferPool["BufferPool<br/>cl::Buffer allocator"]
        MmapPool["MmapPool<br/>disk-backed memory"]
    end
    
    subgraph "Execution Layer"
        CommonExecution["CommonExecution<br/>base class"]
        ConvBufExecution["ConvBufExecution"]
        AttentionBufExecution["AttentionBufExecution"]
        LinearAttentionBufExecution["LinearAttentionBufExecution"]
    end
    
    Runtime --> CLRuntime
    Backend --> OpenCLBackend
    
    CLRuntime --> OpenCLRuntime
    CLRuntime --> ImagePool
    CLRuntime --> BufferPool
    CLRuntime --> MmapPool
    
    OpenCLRuntime --> Context
    OpenCLRuntime --> CommandQueue
    OpenCLRuntime --> Device
    
    OpenCLBackend --> CLRuntime
    OpenCLBackend --> Creator
    
    Creator --> CommonExecution
    CommonExecution --> ConvBufExecution
    CommonExecution --> AttentionBufExecution
    CommonExecution --> LinearAttentionBufExecution
    
    OpenCLBackend -.uses.-> ImagePool
    OpenCLBackend -.uses.-> BufferPool
```

Sources: [source/backend/opencl/core/OpenCLBackend.hpp:47-159](), [source/backend/opencl/core/runtime/OpenCLRuntime.hpp:84-245]()

### Memory Object Types

The backend supports two primary memory modes, selectable based on hardware capabilities and performance characteristics:

| Memory Mode | OpenCL Type | Format | Use Case | Advantages |
|-------------|-------------|--------|----------|------------|
| **BUFFER** | `cl::Buffer` | `NC4HW4` or `NC16HW16` | General compute, Intel GPUs | Standard memory access, subgroup support |
| **IMAGE** | `cl::Image2D` | 4-channel RGBA | Mali/Adreno GPUs | Texture cache optimization, built-in sampling |

The memory type is determined by `GpuMemObject mMemType` in `OpenCLBackend` [source/backend/opencl/core/OpenCLBackend.hpp:200]() and can be set via `mGpuMode` configuration.

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:430-523]()

## Runtime Initialization

### Device Discovery and Context Creation

Title: OpenCL Runtime Initialization Sequence
```mermaid
sequenceDiagram
    participant App
    participant CLRuntime
    participant OpenCLRuntime
    participant OpenCL as "OpenCL Platform"
    
    App->>CLRuntime: CLRuntime(Backend::Info)
    CLRuntime->>OpenCLRuntime: new OpenCLRuntime(platformId, deviceId)
    OpenCLRuntime->>OpenCL: cl::Platform::get()
    OpenCL-->>OpenCLRuntime: platforms[]
    OpenCLRuntime->>OpenCL: platform.getDevices(GPU)
    OpenCL-->>OpenCLRuntime: gpuDevices[]
    OpenCLRuntime->>OpenCLRuntime: detectGpuType()
    OpenCLRuntime->>OpenCL: new cl::Context(device)
    OpenCL-->>OpenCLRuntime: context
    OpenCLRuntime->>OpenCL: new cl::CommandQueue(context, device)
    OpenCL-->>OpenCLRuntime: commandQueue
    OpenCLRuntime-->>CLRuntime: runtime initialized
    CLRuntime->>CLRuntime: create ImagePool, BufferPool
```

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:51-347]()

### GPU Type Detection

The runtime identifies GPU vendor and architecture to enable platform-specific optimizations:

**Detected GPU Types** (enum `GpuType` at [source/backend/opencl/core/runtime/OpenCLRuntime.hpp:42]()):
- `MALI` - ARM Mali GPUs (Midgard, Bifrost, Valhall architectures)
- `ADRENO` - Qualcomm Adreno GPUs
- `INTEL` - Intel GPUs with subgroup support
- `RADEON` - AMD Radeon GPUs
- `OTHER` - Fallback for unrecognized vendors

**Mali Architecture Detection** [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:87-106]():
```cpp
std::map<std::string, std::pair<MNN::MaliAr, MNN::GpuLevel>> maliArMap {
    {"Mali-G71", {BIFROST, LOW}},
    {"Mali-G76", {BIFROST, MEDIUM}},
    {"Mali-G78", {VALHALL, MEDIUM}},
    {"Mali-G710", {VALHALL, TOP}},
    // ...
};
```

**Adreno Version Detection** [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:139-153]():
- Devices with version >= "730" are marked as `TOP` performance tier [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:150-152]().
- Devices >= "512" support work group attributes for optimization [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:146-148]().

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:136-184]()

## Memory Management Architecture

### Memory Pool Hierarchy

Title: OpenCL Backend Memory Allocation Strategy
```mermaid
graph TB
    subgraph "Static Memory<br/>(model weights)"
        StaticImagePool["mStaticImagePool<br/>shared across backends"]
        StaticBufferPool["mStaticBufferPool<br/>shared across backends"]
        StaticAllocatorMMap["mStaticAllocatorMMap<br/>disk-backed (optional)"]
    end
    
    subgraph "Dynamic Memory<br/>(intermediate tensors)"
        ImagePoolFirst["mImagePoolFirst<br/>allocator 0"]
        BufferPoolFirst["mBufferPoolFirst<br/>allocator 0"]
        ImagePoolSecond["mImagePoolSecond<br/>allocator 1 (optional)"]
        BufferPoolSecond["mBufferPoolSecond<br/>allocator 1 (optional)"]
    end
    
    subgraph "Execution Memory<br/>(temporary buffers)"
        ExecutionBufferPool["mExecutionBufferPool<br/>short-lived allocations"]
    end
    
    OpenCLBackend["OpenCLBackend"]
    
    OpenCLBackend --> StaticImagePool
    OpenCLBackend --> StaticBufferPool
    OpenCLBackend --> StaticAllocatorMMap
    OpenCLBackend --> ImagePoolFirst
    OpenCLBackend --> BufferPoolFirst
    OpenCLBackend --> ImagePoolSecond
    OpenCLBackend --> BufferPoolSecond
    OpenCLBackend --> ExecutionBufferPool
    
    ImagePoolFirst -.current allocator.-> mImagePool["mImagePool<br/>(active pointer)"]
    BufferPoolFirst -.current allocator.-> mBufferPool["mBufferPool<br/>(active pointer)"]
```

Sources: [source/backend/opencl/core/OpenCLBackend.hpp:168-180](), [source/backend/opencl/core/OpenCLBackend.cpp:266-301]()

### Storage Type Classification

The backend uses three storage types for tensor allocation:

1. **STATIC** - Model weights and persistent data
   - Allocated from `mStaticImagePool` or `mStaticBufferPool` [source/backend/opencl/core/OpenCLBackend.cpp:420-428]().
   - Persists throughout session lifetime.
   - Can use `MmapPool` for disk-backed storage [source/backend/opencl/core/OpenCLBackend.cpp:221-236]().

2. **DYNAMIC** - Intermediate tensors that survive across operations.
   - Allocated from `mImagePoolFirst`/`mBufferPoolFirst` or Second pools.
   - Supports dual allocators via `onSelectDynamicAllocator()` [source/backend/opencl/core/OpenCLBackend.cpp:525-544]().

3. **DYNAMIC_IN_EXECUTION** - Temporary buffers within single operation.
   - Allocated from `mExecutionBufferPool`.
   - Recycled immediately after use.

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:415-523]()

### Buffer vs Image Memory Allocation

**Buffer Allocation** (`mMemType == BUFFER`) [source/backend/opencl/core/OpenCLBackend.cpp:431-482]():
- Format: `NC4HW4` with 4-channel alignment.
- Intel subgroup support: `NC16HW16` with 16-channel packing.
- Size calculation includes padding for alignment: `ROUND_UP(H + 3, 4)`, `ROUND_UP(W + 3, 4)`.

**Image Allocation** (`mMemType == IMAGE`) [source/backend/opencl/core/OpenCLBackend.cpp:485-522]():
- Format: `cl::Image2D` with dimensions `(UP_DIV(C, 4) * W, N * H)`.
- Data type selection:
  - `CL_HALF_FLOAT` for FP16 mode.
  - `CL_FLOAT` for high precision mode.
  - `CL_SIGNED_INT8/32` or `CL_UNSIGNED_INT8/32` for integer types.

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:430-523]()

### Memory-Mapped File Support

For large models, the backend supports disk-backed memory via `MmapPool` and `OpenCLMmapAllocator`:

Title: OpenCL MmapPool Implementation
```mermaid
graph LR
    OpenCLMmapAllocator["OpenCLMmapAllocator<br/>manages files"]
    MmapPool["MmapPool<br/>allocates from files"]
    CLRuntime["CLRuntime"]
    OpenCLBackend["OpenCLBackend"]
    
    CLRuntime -->|creates if weightMemoryPath set| MmapPool
    MmapPool -->|uses| OpenCLMmapAllocator
    OpenCLBackend -->|allocates STATIC tensors| MmapPool
    
    MmapPool -->|allocBuffer| OpenCLMmapBufferNode["OpenCLMmapBufferNode<br/>{fileName, offset, size, buffer}"]
    MmapPool -->|allocImage| OpenCLMmapImageNode["OpenCLMmapImageNode<br/>{fileName, offset, size, w, h, type, image}"]
```

Enabled via `RuntimeHint::weightMemoryPath` and `useCachedMmap` [source/backend/opencl/core/OpenCLBackend.cpp:221-236](). `OpenCLMmapAllocator` handles the low-level file mapping via `MNNMmapFile` [source/backend/opencl/core/MmapPool.cpp:44]().

Sources: [source/backend/opencl/core/MmapPool.hpp:24-97](), [source/backend/opencl/core/MmapPool.cpp:13-139](), [source/backend/opencl/core/OpenCLBackend.cpp:221-236]()

## Kernel Compilation and Caching

### Build Options and Precision Modes

The kernel build system supports three precision levels configured via `BackendConfig::PrecisionMode`:

**Precision Mode Mappings** [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:489-495]():

| Mode | Memory Type | Compute Type | Macro Definitions |
|------|-------------|--------------|-------------------|
| `Precision_High` (1) | `float`/`float4` | `float`/`float4` | `-DFLOAT=float -DCOMPUTE_FLOAT=float ...` |
| `Precision_Normal` (0) | `half`/`half4` | `float`/`float4` | `-DFLOAT=half -DCOMPUTE_FLOAT=float ...` |
| `Precision_Low` (2) | `half`/`half4` | `half`/`half4` | `-DFLOAT=half -DCOMPUTE_FLOAT=half ...` |

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:486-625]()

### Kernel Build Pipeline

Title: OpenCL Kernel Build and Caching
```mermaid
sequenceDiagram
    participant Op as "Operation"
    participant Runtime as "OpenCLRuntime"
    participant Cache as "mBuildProgramMap<br/>(program cache)"
    participant KernelPool as "KernelPool<br/>(kernel cache)"
    participant OpenCL as "OpenCL Driver"
    
    Op->>Runtime: buildKernel(programName, kernelName, options)
    Runtime->>Runtime: construct buildOptionsStr<br/>(precision + input/output types)
    Runtime->>Cache: lookup (programName, buildOptionsStr)
    
    alt Cache miss
        Runtime->>Runtime: loadProgram(programName)
        Note over Runtime: Load source from OpenCLProgramMap
        Runtime->>OpenCL: cl::Program(sources)
        Runtime->>OpenCL: program.build(buildOptionsStr)
        OpenCL-->>Runtime: compiled program
        Runtime->>Cache: store ProgramWithKernel
    end
    
    Cache-->>Runtime: program
    Runtime->>KernelPool: lookup kernelName
    
    alt Kernel not in pool
        Runtime->>OpenCL: new cl::Kernel(program, kernelName)
        OpenCL-->>Runtime: kernel
        Runtime->>OpenCL: getWorkGroupInfo(CL_KERNEL_WORK_GROUP_SIZE)
        OpenCL-->>Runtime: maxWorkGroupSize
        Runtime->>KernelPool: create KernelPool with maxWorkGroupSize
    else Kernel in pool
        KernelPool-->>Runtime: reuse kernel from recycle queue
    end
    
    Runtime-->>Op: KernelWrap (RAII wrapper)
```

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:486-669]()

### Kernel Recycling Mechanism

The `KernelWrap` class provides automatic kernel recycling back into the `KernelPool` [source/backend/opencl/core/runtime/OpenCLRuntime.hpp:67-83]():

```cpp
class KernelWrap {
public:
    KernelWrap(std::shared_ptr<cl::Kernel> k, KernelPool* recycle) 
        : mKernel(k), mRecycle(recycle) {}
    
    ~KernelWrap() {
        if (nullptr != mRecycle) {
            mRecycle->recycle.push(mKernel);  // Return to pool
        }
    }
    cl::Kernel& get() { return *mKernel; }
private:
    std::shared_ptr<cl::Kernel> mKernel;
    KernelPool* mRecycle;
};
```

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.hpp:67-83]()

## Operation Execution Flow

### Backend Creation and Configuration

Title: OpenCL Backend Creation and GPU Mode
```mermaid
graph TB
    CLRuntime["CLRuntime::onCreate()"]
    OpenCLBackend["new OpenCLBackend"]
    GpuModeConfig["setGpuMode(gpuMode)"]
    
    CLRuntime --> OpenCLBackend
    OpenCLBackend --> GpuModeConfig
    
    GpuModeConfig --> TuneLevel["mTuneLevel<br/>Wide/Fast/Normal/None"]
    GpuModeConfig --> MemType["mMemType<br/>BUFFER/IMAGE/AUTO"]
    GpuModeConfig --> RecordMode["mUseRecordQueue<br/>Qualcomm optimization"]
    
    subgraph "GPU Mode Bits"
        direction LR
        Bit0["bit 0-1: tune level"]
        Bit2["bit 2-3: memory type"]
        Bit4["bit 4: record mode"]
    end
    
    GpuModeConfig -.decodes.-> Bit0
    GpuModeConfig -.decodes.-> Bit2
    GpuModeConfig -.decodes.-> Bit4
```

**GPU Mode Encoding** [source/backend/opencl/core/OpenCLBackend.cpp:1281-1295]():
- Bits 0-1: Tune level (Wide=0, Fast=1, Normal=2, None=3).
- Bits 2-3: Memory type (Auto=0, Buffer=1, Image=2).
- Bit 4: Record queue mode (0=disabled, 1=enabled).

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:209-240](), [source/backend/opencl/core/OpenCLBackend.cpp:1281-1313]()

### Operation Creation Flow

Operations register creators using the `REGISTER_OPENCL_OP_CREATOR` macro. The backend selects the appropriate creator based on `OpType` and `GpuMemObject` [source/backend/opencl/core/OpenCLBackend.hpp:106-112]().

If no creator is found, the backend marks `mDivideOpRecord=true` to signal a fallback to the CPU [source/backend/opencl/core/OpenCLBackend.cpp:665-671]().

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:568-672](), [source/backend/opencl/core/OpenCLBackend.hpp:106-112]()

## Convolution Operation Implementation

### Convolution Strategy Selection

Title: OpenCL Convolution Strategy Selection
```mermaid
graph TB
    ConvInput["Convolution Operation"]
    
    ConvInput --> CheckConv1x1{"kernel 1x1<br/>stride 1x1<br/>pad 0?"}
    CheckConv1x1 -->|Yes| CheckGemm{"inputChannel > 32<br/>outputChannel > 64?"}
    CheckConv1x1 -->|No| CheckWinograd{"kernel 3x3<br/>stride 1x1<br/>channel >= 32?"}
    
    CheckGemm -->|Yes| ConvGemm["ConvBufExecution<br/>mConvGemmOptLevel=1<br/>GEMM-based 1x1"]
    CheckGemm -->|No| Conv1x1["ConvBufExecution<br/>mConv1x1Opt=true<br/>optimized 1x1"]
    
    CheckWinograd -->|Yes| Winograd["ConvBufWinograd<br/>Winograd F(2,3)<br/>transform-based"]
    CheckWinograd -->|No| CheckSubgroup{"Intel subgroup<br/>support?"}
    
    CheckSubgroup -->|Yes| ConvSubgroup["ConvSubgroupBuf<br/>16-channel SIMD"]
    CheckSubgroup -->|No| ConvGeneral["ConvBufExecution<br/>general convolution"]
```

Sources: [source/backend/opencl/execution/buffer/ConvBufExecution.cpp:186-223]()

### Winograd Convolution

The `ConvBufWinograd` class implements F(2,3) Winograd transform for 3x3 kernels with stride 1 [source/backend/opencl/execution/buffer/ConvBufWinograd.cpp:19-36]().

**Transform Pipeline** [source/backend/opencl/execution/buffer/ConvBufWinograd.cpp:38-71]():
1. Weight transform: `[Co, Ci, 3, 3]` → `[α² * alignN * alignK]` where α=4.
2. Input transform: Image → `mSource` tensor (α² tiles).
3. Batch matrix multiply: `mSource` × weights → `mDest`.
4. Output transform: `mDest` → final output.

Sources: [source/backend/opencl/execution/buffer/ConvBufWinograd.cpp:19-71]()

## Transformer and Attention Optimizations

### KV Cache Management

The `KVCacheCLManager` manages persistent Key and Value buffers for Large Language Models (LLMs) [source/backend/opencl/execution/buffer/AttentionBufExecution.hpp:20-64]().

**Memory Allocation and Expansion** [source/backend/opencl/execution/buffer/AttentionBufExecution.cpp:34-105]():
- KV buffers are allocated as `cl::Buffer` objects.
- When the sequence length exceeds the current capacity, buffers are reallocated with an expansion chunk (default 64) [source/backend/opencl/execution/buffer/AttentionBufExecution.hpp:59]().
- Data is copied from old buffers to new ones using `enqueueMapBuffer` for CPU-side copying [source/backend/opencl/execution/buffer/AttentionBufExecution.cpp:67-97]().

Sources: [source/backend/opencl/execution/buffer/AttentionBufExecution.cpp:16-145](), [source/backend/opencl/execution/buffer/AttentionBufExecution.hpp:20-64]()

### Linear Attention (Recurrent) Support

For linear attention models (e.g., RWKV), the `LinearAttentionBufExecution` manages persistent recurrent states [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp:18-30]().

**State Management** [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp:58-90]():
- `mRecurrentState`: Stores the hidden state of the linear attention mechanism.
- `mConvState`: Stores the sliding window state for Conv1D layers often paired with linear attention.
- States are allocated as `STATIC` buffers to persist across inference steps [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp:62-79]().

Sources: [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.cpp:18-155](), [source/backend/opencl/execution/buffer/LinearAttentionBufExecution.hpp:29-50]()

## Platform-Specific Optimizations

### Qualcomm Adreno Recordable Queues

On Qualcomm devices with `cl_qcom_recordable_queues` extension, command recording reduces CPU overhead [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:287-303]().

**Update Mechanism** [source/backend/opencl/core/OpenCLBackend.cpp:1538-1557]():
```cpp
struct RecordUpdateInfo {
    std::vector<cl_array_arg_qcom> update_kernel_args;  // Dynamic arguments
    std::vector<cl_workgroup_qcom> update_global_size;  // Work sizes
    std::vector<cl_workgroup_qcom> update_local_size;
};
```

Sources: [source/backend/opencl/core/OpenCLBackend.cpp:1427-1574](), [source/backend/opencl/core/OpenCLBackend.hpp:38-46]()

### Intel Subgroup Support

For Intel GPUs, operations use 16-wide subgroups with `NC16HW16` format [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:170-179]().

**Subgroup Detection** [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:171-178]():
```cpp
if (extensions.find("cl_intel_subgroups") != std::string::npos) {
    mSupportedIntelSubgroup = true;
    // ...
}
```

Sources: [source/backend/opencl/core/runtime/OpenCLRuntime.cpp:170-179]()

## Performance Tuning

### Auto-Tuning Mechanism

The `localWS3DDefault` function selects optimal work group sizes by measuring execution time on the device [source/backend/opencl/core/OpenCLRunningUtils.cpp:47-150]().

Title: OpenCL Work Group Size Auto-Tuning
```mermaid
graph TB
    Input["Global work size<br/>Max work group size"]
    
    Input --> TuneCheck{"Tune level?"}
    
    TuneCheck -->|Wide| TestAll["Test all divisors<br/>measure performance<br/>select fastest"]
    TuneCheck -->|Fast/Normal| TestSubset["Test common sizes<br/>8x8, 16x16, etc."]
    TuneCheck -->|None| UseDefault["Use heuristic<br/>based on problem size"]
    
    TestAll --> Cache["Store in tunedLwsMap"]
    TestSubset --> Cache
    UseDefault --> Return["Return local size"]
    Cache --> Return
```

Sources: [source/backend/opencl/core/OpenCLRunningUtils.cpp:47-150](), [source/backend/opencl/core/OpenCLBackend.cpp:1281-1313]()

## Low Memory Mode

For devices with limited memory, quantized convolution reduces weight storage using INT4 or INT8 weights [source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp:16-31]().

**Dequantization Parameters** [source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp:41-145]():
- `mDequantScaleOffsetBuffer`: Stores per-channel or per-block scale and offset.
- `mBlockSize`: Quantization block size for finer granularity.
- Asymmetric quantization support is handled by absorbing bias into the offset [source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp:112-114]().

Sources: [source/backend/opencl/execution/buffer/ConvBufLowMemoryExecution.cpp:16-366]()

---

# Page: Vulkan Backend

# Vulkan Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/backend/vulkan/CMakeLists.txt](source/backend/vulkan/CMakeLists.txt)
- [source/backend/vulkan/buffer/backend/VulkanBackend.cpp](source/backend/vulkan/buffer/backend/VulkanBackend.cpp)
- [source/backend/vulkan/buffer/backend/VulkanBackend.hpp](source/backend/vulkan/buffer/backend/VulkanBackend.hpp)
- [source/backend/vulkan/buffer/compiler/AllShader.cpp](source/backend/vulkan/buffer/compiler/AllShader.cpp)
- [source/backend/vulkan/buffer/compiler/VulkanShaderMap.cpp](source/backend/vulkan/buffer/compiler/VulkanShaderMap.cpp)
- [source/backend/vulkan/buffer/execution/VulkanAttention.cpp](source/backend/vulkan/buffer/execution/VulkanAttention.cpp)
- [source/backend/vulkan/buffer/execution/VulkanAttention.hpp](source/backend/vulkan/buffer/execution/VulkanAttention.hpp)
- [source/backend/vulkan/buffer/execution/VulkanBasicExecution.cpp](source/backend/vulkan/buffer/execution/VulkanBasicExecution.cpp)
- [source/backend/vulkan/buffer/execution/VulkanBasicExecution.hpp](source/backend/vulkan/buffer/execution/VulkanBasicExecution.hpp)
- [source/backend/vulkan/buffer/execution/VulkanConv1x1General.cpp](source/backend/vulkan/buffer/execution/VulkanConv1x1General.cpp)
- [source/backend/vulkan/buffer/execution/VulkanConv1x1General.hpp](source/backend/vulkan/buffer/execution/VulkanConv1x1General.hpp)
- [source/backend/vulkan/buffer/execution/VulkanConvolution.cpp](source/backend/vulkan/buffer/execution/VulkanConvolution.cpp)
- [source/backend/vulkan/buffer/execution/VulkanLinearAttention.cpp](source/backend/vulkan/buffer/execution/VulkanLinearAttention.cpp)
- [source/backend/vulkan/buffer/execution/VulkanLinearAttention.hpp](source/backend/vulkan/buffer/execution/VulkanLinearAttention.hpp)
- [source/backend/vulkan/buffer/execution/glsl/attention_decode_q1_subgroup.comp](source/backend/vulkan/buffer/execution/glsl/attention_decode_q1_subgroup.comp)
- [source/backend/vulkan/buffer/execution/glsl/attention_decode_q1_subgroup_hd128.comp](source/backend/vulkan/buffer/execution/glsl/attention_decode_q1_subgroup_hd128.comp)
- [source/backend/vulkan/buffer/execution/glsl/attention_fused.comp](source/backend/vulkan/buffer/execution/glsl/attention_fused.comp)
- [source/backend/vulkan/buffer/execution/glsl/attention_fused_packed.comp](source/backend/vulkan/buffer/execution/glsl/attention_fused_packed.comp)
- [source/backend/vulkan/buffer/execution/glsl/attention_prefill_kblock_qk.comp](source/backend/vulkan/buffer/execution/glsl/attention_prefill_kblock_qk.comp)
- [source/backend/vulkan/buffer/execution/glsl/attention_prefill_kblock_qk_full.comp](source/backend/vulkan/buffer/execution/glsl/attention_prefill_kblock_qk_full.comp)
- [source/backend/vulkan/buffer/execution/glsl/gemv_dequant_int4_nosubgroup.comp](source/backend/vulkan/buffer/execution/glsl/gemv_dequant_int4_nosubgroup.comp)
- [source/backend/vulkan/buffer/execution/glsl/gemv_dequant_int8_nosubgroup.comp](source/backend/vulkan/buffer/execution/glsl/gemv_dequant_int8_nosubgroup.comp)
- [source/backend/vulkan/buffer/execution/glsl/linear_attn_gated_delta_rule_decode_nosubgroup.comp](source/backend/vulkan/buffer/execution/glsl/linear_attn_gated_delta_rule_decode_nosubgroup.comp)
- [source/backend/vulkan/buffer/execution/glsl/linear_attn_gated_delta_rule_prefill_nosubgroup.comp](source/backend/vulkan/buffer/execution/glsl/linear_attn_gated_delta_rule_prefill_nosubgroup.comp)
- [source/backend/vulkan/buffer/execution/glsl/macro.json](source/backend/vulkan/buffer/execution/glsl/macro.json)
- [source/backend/vulkan/buffer/execution/glsl/matmulunit.comp](source/backend/vulkan/buffer/execution/glsl/matmulunit.comp)
- [source/backend/vulkan/buffer/execution/glsl/matmulunit_HAS_BIAS.comp](source/backend/vulkan/buffer/execution/glsl/matmulunit_HAS_BIAS.comp)
- [source/backend/vulkan/buffer/shaders/AllShader.h](source/backend/vulkan/buffer/shaders/AllShader.h)
- [source/backend/vulkan/component/VulkanDevice.cpp](source/backend/vulkan/component/VulkanDevice.cpp)
- [source/backend/vulkan/component/VulkanDevice.hpp](source/backend/vulkan/component/VulkanDevice.hpp)
- [source/backend/vulkan/component/VulkanTimeProfiler.hpp](source/backend/vulkan/component/VulkanTimeProfiler.hpp)
- [source/backend/vulkan/image/backend/VulkanBackend.cpp](source/backend/vulkan/image/backend/VulkanBackend.cpp)
- [source/backend/vulkan/image/backend/VulkanBackend.hpp](source/backend/vulkan/image/backend/VulkanBackend.hpp)
- [source/backend/vulkan/image/execution/VulkanBasicExecution.cpp](source/backend/vulkan/image/execution/VulkanBasicExecution.cpp)
- [source/backend/vulkan/image/execution/VulkanBasicExecution.hpp](source/backend/vulkan/image/execution/VulkanBasicExecution.hpp)
- [source/backend/vulkan/runtime/VulkanRuntime.hpp](source/backend/vulkan/runtime/VulkanRuntime.hpp)

</details>



The Vulkan Backend provides cross-platform GPU acceleration for MNN using the Vulkan graphics API. It supports both buffer-based and image-based tensor storage modes, offering flexibility for different hardware configurations and use cases. For Metal-specific optimizations on iOS/macOS, see [Metal Backend](#3.2.1). For OpenCL support, see [OpenCL Backend](#3.2.2).

**Sources:** [source/backend/vulkan/CMakeLists.txt:1-55](), [source/backend/vulkan/buffer/backend/VulkanBackend.hpp:9-168]()

## Architecture Overview

The Vulkan backend implements MNN's Backend interface with a dual-mode architecture that can be configured at build time:

```mermaid
graph TB
    subgraph "Backend Interface"
        Backend["Backend<br/>(MNN_FORWARD_VULKAN)"]
    end
    
    subgraph "Build Configuration"
        CMakeOption["MNN_VULKAN_IMAGE option"]
        BufferMode["Buffer Mode<br/>source/backend/vulkan/buffer/"]
        ImageMode["Image Mode<br/>source/backend/vulkan/image/"]
    end
    
    subgraph "Core Components"
        VulkanBackend["VulkanBackend<br/>Backend implementation"]
        VulkanRuntime["VulkanRuntime<br/>Device & resource management"]
        VulkanDevice["VulkanDevice<br/>Device abstraction"]
        VulkanPipelineFactory["VulkanPipelineFactory<br/>Shader compilation"]
    end
    
    subgraph "Execution Layer"
        VulkanBasicExecution["VulkanBasicExecution<br/>Op encoder interface"]
        DirectExecution["VulkanBasicExecutionDirect<br/>Immediate mode"]
        InDirectExecution["VulkanBasicExecutionInDirect<br/>Deferred mode"]
    end
    
    subgraph "Resource Management"
        VulkanCommandPool["VulkanCommandPool<br/>Command buffer allocation"]
        VulkanMemoryPool["VulkanMemoryPool<br/>Memory allocation"]
        BufferAllocator["BufferAllocator<br/>Dynamic memory"]
        VulkanFence["VulkanFence<br/>Synchronization"]
    end
    
    CMakeOption -->|"ON"| ImageMode
    CMakeOption -->|"OFF"| BufferMode
    
    Backend --> VulkanBackend
    VulkanBackend --> VulkanRuntime
    VulkanRuntime --> VulkanDevice
    VulkanRuntime --> VulkanPipelineFactory
    VulkanRuntime --> VulkanCommandPool
    VulkanRuntime --> VulkanMemoryPool
    
    VulkanBackend -->|"onCreate"| VulkanBasicExecution
    VulkanBasicExecution --> DirectExecution
    VulkanBasicExecution --> InDirectExecution
    
    VulkanBackend --> BufferAllocator
    VulkanBackend --> VulkanFence
```

**Sources:** [source/backend/vulkan/CMakeLists.txt:1-6](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:99-121](), [source/backend/vulkan/image/backend/VulkanBackend.cpp:63-77]()

## Buffer Mode vs Image Mode

The Vulkan backend supports two tensor storage strategies, selected at compile time via `MNN_VULKAN_IMAGE`:

| Aspect | Buffer Mode | Image Mode |
|--------|-------------|------------|
| **CMake Flag** | `MNN_VULKAN_IMAGE=OFF` | `MNN_VULKAN_IMAGE=ON` (default) |
| **Source Directory** | `buffer/` | `image/` |
| **Storage Type** | `VkBuffer` with buffer descriptors | `VkImage` with image samplers |
| **Tensor Layout** | Linear buffer layout | NC4HW4 image layout with `VulkanTensor` wrapper |
| **Memory Alignment** | 4-element alignment (UP_DIV(size, 4) * 4) | Image dimension alignment |
| **Use Cases** | Compute-heavy operations, linear access patterns | Conv/pooling operations with spatial locality |
| **FP16 Support** | Explicit conversion via `FLOAT_TO_HALF`/`HALF_TO_FLOAT` | Hardware-accelerated image formats |

**Sources:** [source/backend/vulkan/CMakeLists.txt:1-6](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:219-242](), [source/backend/vulkan/image/backend/VulkanBackend.cpp:103-119]()

## VulkanBackend Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Construction
    Construction --> onResizeBegin: Backend::onResizeBegin()
    
    onResizeBegin --> onCreate: For each Op
    onCreate --> OpExecution: VulkanBasicExecution created
    OpExecution --> onCreate: Next Op
    
    onCreate --> onResizeEnd: All Ops created
    onResizeEnd --> onExecuteBegin: Backend::onExecuteBegin()
    
    onExecuteBegin --> onExecute: VulkanBasicExecutionDirect::onExecute()
    onExecute --> onExecuteBegin: Next Op
    
    onExecuteBegin --> onExecuteEnd: All Ops executed
    onExecuteEnd --> _finish: Submit command buffers
    _finish --> onExecuteBegin: Next iteration
    
    onExecuteEnd --> onClearBuffer: Release dynamic memory
    onClearBuffer --> onResizeBegin: Model resized
    
    onExecuteEnd --> Destruction
    Destruction --> [*]
```

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:162-178](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:244-275]()

### Construction and Initialization

The `VulkanBackend` constructor initializes core resources and determines execution mode. It checks for device features like FP16 support and configures memory allocators.

**Buffer Mode:**
```cpp
VulkanBackend::VulkanBackend(const VulkanRuntime* runtime) : Backend(MNN_FORWARD_VULKAN) {
    mRuntime = runtime;
    mDirect = (mRuntime->mGpuMode & MNNGpuMode::MNN_GPU_RECORD_BATCH) == 0;
    mUseFP16 = (mRuntime->mPrecision != BackendConfig::Precision_High && mRuntime->mDevice->getFP16Support());
    // ... allocator initialization ...
    mFence = std::make_shared<VulkanFence>(dev);
    mCmdBufferForCopy.reset(runtime->mCmdPool->allocBuffer());
}
```

**Image Mode:**
```cpp
VulkanBackend::VulkanBackend(const VulkanRuntime* runtime) : Backend(MNN_FORWARD_VULKAN) {
    mRuntime = runtime;
    mDirect = (mRuntime->mGpuMode & MNNGpuMode::MNN_GPU_RECORD_BATCH) == 0;
    mDynamicMemoryPool.reset(new VulkanMemoryPool(runtime->mMemoryPool.get()));
    mFence = std::make_shared<VulkanFence>(dev);
    if (!mDirect) {
        mCmdBuffer.reset(runtime->mCmdPool->allocBuffer());
    }
    mInitBuffer.reset(runtime->mCmdPool->allocBuffer());
}
```

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:99-118](), [source/backend/vulkan/image/backend/VulkanBackend.cpp:63-77](), [source/backend/vulkan/component/VulkanDevice.cpp:131-152]()

### Memory Acquisition (onAcquire)

The `onAcquire` method allocates GPU memory for tensors based on `StorageType`. In Buffer mode, it uses an `EagerBufferAllocator`, while Image mode uses `VulkanMemoryPool`.

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:105-106](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:219-242](), [source/backend/vulkan/image/backend/VulkanBackend.cpp:178-193]()

### Execution Creation (onCreate)

The `onCreate` method instantiates operator-specific execution objects using a creator map. If `mDirect` is false, it wraps executions in `VulkanBasicExecutionInDirect` for deferred command recording.

```mermaid
graph LR
    onCreate["VulkanBackend::onCreate()"] --> GetCreator["getCreatorMap()->find(op->type())"]
    GetCreator --> CreateExecution["creator->onCreate(inputs, outputs, op, this)"]
    CreateExecution --> VulkanBasicExecution["VulkanBasicExecution*"]
    
    VulkanBasicExecution --> CheckDirect{"mDirect?"}
    CheckDirect -->|"true"| DirectWrapper["new VulkanBasicExecutionDirect(originExecution)"]
    CheckDirect -->|"false"| InDirectWrapper["new VulkanBasicExecutionInDirect(originExecution)"]
    
    DirectWrapper --> Return["Return Execution*"]
    InDirectWrapper --> Return
```

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:244-275](), [source/backend/vulkan/image/backend/VulkanBackend.cpp:201-255]()

## Command Buffer Management

The Vulkan backend uses different command buffer strategies based on the `mDirect` flag.

```mermaid
graph TB
    subgraph "Direct Mode (mDirect=true)"
        DirectResize["VulkanBasicExecutionDirect::onResize()"]
        DirectCmdBegin["mCmdBuffer->begin(0)"]
        DirectEncode["mEncoder->onEncode(inputs, outputs, mCmdBuffer)"]
        DirectCmdEnd["mCmdBuffer->end()"]
        DirectExecute["VulkanBasicExecutionDirect::onExecute()"]
        DirectPush["pushCommand(mCmdBuffer->get())"]
        
        DirectResize --> DirectCmdBegin
        DirectCmdBegin --> DirectEncode
        DirectEncode --> DirectCmdEnd
        DirectExecute --> DirectPush
    end
    
    subgraph "Indirect Mode (mDirect=false)"
        InDirectResize["VulkanBasicExecutionInDirect::onResize()"]
        BackendBegin["VulkanBackend::onResizeBegin()"]
        SharedCmd["acquireIndirectSegmentForRecord()"]
        InDirectEncode["mEncoder->onEncode(inputs, outputs, cmdBuffer)"]
        BackendEnd["VulkanBackend::onResizeEnd()"]
        SealSegment["_sealIndirectSegment()"]
        
        BackendBegin --> SharedCmd
        InDirectResize --> InDirectEncode
        BackendEnd --> SealSegment
    end
```

**Sources:** [source/backend/vulkan/buffer/execution/VulkanBasicExecution.cpp:19-100](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:131-150]()

## Pipeline and Shader Management

Pipelines are managed via the `VulkanPipelineFactory`. Shaders are compiled from GLSL to SPIR-V and stored in `VulkanShaderMap`.

**Sources:** [source/backend/vulkan/buffer/compiler/VulkanShaderMap.cpp:5-52](), [source/backend/vulkan/buffer/shaders/AllShader.h:3-121](), [source/backend/vulkan/buffer/compiler/AllShader.cpp:2-102]()

### Specialization and Macros

Shaders support specialization constants and macro-based variants defined in `macro.json`. This allows the same shader source to be compiled for different configurations (e.g., `RELU`, `RELU6`, `FP16`).

**Sources:** [source/backend/vulkan/buffer/execution/glsl/macro.json:1-329]()

## Auto-Tuning System

The Vulkan backend includes an auto-tuning system to optimize local work group sizes (LWS) for compute shaders. It measures execution time via `getPipelineTime` which uses the `VulkanTimeProfiler`.

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.hpp:87-93](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:497-550]()

## FP16 Support

The Vulkan backend supports FP16 for reduced memory bandwidth. It uses `_VKFloatToHalf` and `_VKHalfToFloat` for host-side conversions and `VK_KHR_SHADER_FLOAT16_INT8_EXTENSION_NAME` for GPU-side execution.

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.hpp:24-40](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:49-71](), [source/backend/vulkan/component/VulkanDevice.cpp:131-152]()

## GPU Time Profiling

When compiled with `ENABLE_VULKAN_TIME_PROFILE`, the backend provides detailed GPU timing via `VulkanTimeProfiler` using `VK_QUERY_TYPE_TIMESTAMP`.

```mermaid
graph LR
    subgraph "Profiling Setup"
        Constructor["VulkanBackend::VulkanBackend()"]
        CreateProfiler["mTimeProfiler = new VulkanTimeProfiler(device)"]
    end
    
    subgraph "Profiling During Execution"
        Resize["VulkanBasicExecution::onResize()"]
        ProfileScope["VulkanTimeProfileScope scope(profiler, cmd, name, Kind::Execution)"]
        WriteStart["vkCmdWriteTimestamp(begin)"]
        Encode["mEncoder->onEncode()"]
        WriteEnd["vkCmdWriteTimestamp(end)"]
    end
    
    Constructor --> CreateProfiler
    Resize --> ProfileScope
    ProfileScope --> WriteStart
    WriteStart --> Encode
    Encode --> WriteEnd
```

**Sources:** [source/backend/vulkan/component/VulkanTimeProfiler.hpp:9-238](), [source/backend/vulkan/buffer/execution/VulkanBasicExecution.cpp:48-57]()

## Host-GPU Data Transfer

Transfer between CPU and GPU is handled via staging buffers (`mHostBuffer`) and command buffers. `_copyBufferToTensor` and `_copyTensorToBuffer` handle the mapping and memory copies.

**Sources:** [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:75-97](), [source/backend/vulkan/buffer/backend/VulkanBackend.cpp:380-473]()

## Build Configuration

The Vulkan backend is configured via CMake options:

| CMake Option | Default | Description |
|--------------|---------|-------------|
| `MNN_VULKAN` | OFF | Enable Vulkan backend |
| `MNN_VULKAN_IMAGE` | ON | Use image-based tensors (vs buffer-based) |
| `MNN_GPU_TIME_PROFILE` | OFF | Enable GPU timestamp profiling |

**Sources:** [source/backend/vulkan/CMakeLists.txt:1-55]()

---

# Page: NPU and Specialized Backends

# NPU and Specialized Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compile/other.md](docs/compile/other.md)
- [pymnn/pip_package/build_deps.py](pymnn/pip_package/build_deps.py)
- [source/backend/cuda/CMakeLists.txt](source/backend/cuda/CMakeLists.txt)
- [source/backend/cuda/SelectCudaComputeArch.cmake](source/backend/cuda/SelectCudaComputeArch.cmake)
- [source/backend/cuda/core/CUDABackend.cpp](source/backend/cuda/core/CUDABackend.cpp)
- [source/backend/cuda/core/runtime/CUDARuntime.cpp](source/backend/cuda/core/runtime/CUDARuntime.cpp)
- [source/backend/cuda/core/runtime/CUDARuntime.hpp](source/backend/cuda/core/runtime/CUDARuntime.hpp)
- [source/backend/cuda/execution/AttentionExecution.cu](source/backend/cuda/execution/AttentionExecution.cu)
- [source/backend/cuda/execution/AttentionExecution.hpp](source/backend/cuda/execution/AttentionExecution.hpp)
- [source/backend/cuda/execution/LayerNormExecution.cu](source/backend/cuda/execution/LayerNormExecution.cu)
- [source/backend/cuda/execution/LoopExecution.cu](source/backend/cuda/execution/LoopExecution.cu)
- [source/backend/cuda/execution/MNNCUDAFunction.cuh](source/backend/cuda/execution/MNNCUDAFunction.cuh)
- [source/backend/cuda/execution/MatMulExecution.cu](source/backend/cuda/execution/MatMulExecution.cu)
- [source/backend/cuda/execution/MatMulExecution.hpp](source/backend/cuda/execution/MatMulExecution.hpp)
- [source/backend/cuda/execution/SoftmaxExecution.cu](source/backend/cuda/execution/SoftmaxExecution.cu)
- [source/backend/cuda/execution/weight_only_quant/ConvFpAIntBExecution.cu](source/backend/cuda/execution/weight_only_quant/ConvFpAIntBExecution.cu)
- [source/backend/hiai/backend/NPUBackend.cpp](source/backend/hiai/backend/NPUBackend.cpp)
- [source/backend/hiai/backend/NPUBackend.hpp](source/backend/hiai/backend/NPUBackend.hpp)
- [source/backend/hiai/execution/NPUActivation.cpp](source/backend/hiai/execution/NPUActivation.cpp)
- [source/backend/hiai/execution/NPUActivation.hpp](source/backend/hiai/execution/NPUActivation.hpp)
- [source/backend/hiai/execution/NPUArgMax.cpp](source/backend/hiai/execution/NPUArgMax.cpp)
- [source/backend/hiai/execution/NPUBinary.cpp](source/backend/hiai/execution/NPUBinary.cpp)
- [source/backend/hiai/execution/NPUBinary.hpp](source/backend/hiai/execution/NPUBinary.hpp)
- [source/backend/hiai/execution/NPUCast.cpp](source/backend/hiai/execution/NPUCast.cpp)
- [source/backend/hiai/execution/NPUCommonExecution.hpp](source/backend/hiai/execution/NPUCommonExecution.hpp)
- [source/backend/hiai/execution/NPUConcat.cpp](source/backend/hiai/execution/NPUConcat.cpp)
- [source/backend/hiai/execution/NPUConvertTensor.cpp](source/backend/hiai/execution/NPUConvertTensor.cpp)
- [source/backend/hiai/execution/NPUConvertTensor.hpp](source/backend/hiai/execution/NPUConvertTensor.hpp)
- [source/backend/musa/core/MusaBackend.cpp](source/backend/musa/core/MusaBackend.cpp)
- [source/backend/qnn/CMakeLists.txt](source/backend/qnn/CMakeLists.txt)
- [source/backend/qnn/backend/QNNBackend.cpp](source/backend/qnn/backend/QNNBackend.cpp)
- [source/backend/qnn/backend/QNNBackend.hpp](source/backend/qnn/backend/QNNBackend.hpp)
- [source/backend/qnn/backend/QNNUtils.cpp](source/backend/qnn/backend/QNNUtils.cpp)
- [source/backend/qnn/backend/QNNUtils.hpp](source/backend/qnn/backend/QNNUtils.hpp)
- [source/backend/qnn/backend/QNNWrapper.cpp](source/backend/qnn/backend/QNNWrapper.cpp)
- [source/backend/qnn/backend/QNNWrapper.hpp](source/backend/qnn/backend/QNNWrapper.hpp)
- [source/backend/qnn/backend/dsprpc_interface.cc](source/backend/qnn/backend/dsprpc_interface.cc)
- [source/backend/qnn/backend/dsprpc_interface.h](source/backend/qnn/backend/dsprpc_interface.h)
- [source/backend/qnn/execution/QNNAttention.cpp](source/backend/qnn/execution/QNNAttention.cpp)
- [source/backend/qnn/execution/QNNBinary.cpp](source/backend/qnn/execution/QNNBinary.cpp)
- [source/backend/qnn/execution/QNNBinary.hpp](source/backend/qnn/execution/QNNBinary.hpp)
- [source/backend/qnn/execution/QNNConvolution.cpp](source/backend/qnn/execution/QNNConvolution.cpp)
- [source/backend/qnn/execution/QNNFlatten.cpp](source/backend/qnn/execution/QNNFlatten.cpp)
- [source/backend/qnn/execution/QNNLayerNorm.cpp](source/backend/qnn/execution/QNNLayerNorm.cpp)
- [source/backend/qnn/execution/QNNTopKV2.cpp](source/backend/qnn/execution/QNNTopKV2.cpp)
- [source/backend/qnn/execution/QNNTopKV2.hpp](source/backend/qnn/execution/QNNTopKV2.hpp)
- [source/backend/tensorrt/backend/TRTBackend.hpp](source/backend/tensorrt/backend/TRTBackend.hpp)
- [source/backend/tensorrt/execution/TRTBinary.cpp](source/backend/tensorrt/execution/TRTBinary.cpp)
- [source/backend/tensorrt/execution/TRTBinary.hpp](source/backend/tensorrt/execution/TRTBinary.hpp)
- [source/backend/tensorrt/execution/plugin/CommonPlugin.cpp](source/backend/tensorrt/execution/plugin/CommonPlugin.cpp)
- [source/backend/tensorrt/execution/plugin/GatherPlugin.cpp](source/backend/tensorrt/execution/plugin/GatherPlugin.cpp)
- [source/backend/tensorrt/execution/plugin/GatherPlugin.cu](source/backend/tensorrt/execution/plugin/GatherPlugin.cu)
- [source/backend/tensorrt/execution/plugin/GatherPlugin.hpp](source/backend/tensorrt/execution/plugin/GatherPlugin.hpp)
- [source/backend/tensorrt/execution/plugin/InterpPlugin.cpp](source/backend/tensorrt/execution/plugin/InterpPlugin.cpp)
- [source/backend/tensorrt/execution/plugin/InterpPlugin.cu](source/backend/tensorrt/execution/plugin/InterpPlugin.cu)
- [source/backend/tensorrt/execution/plugin/InterpPlugin.hpp](source/backend/tensorrt/execution/plugin/InterpPlugin.hpp)
- [source/backend/tensorrt/execution/schema/MNNPlugin.fbs](source/backend/tensorrt/execution/schema/MNNPlugin.fbs)
- [source/backend/vulkan/buffer/execution/VulkanConvolutionImpl.cpp](source/backend/vulkan/buffer/execution/VulkanConvolutionImpl.cpp)
- [source/backend/vulkan/buffer/execution/VulkanDeconvolution.cpp](source/backend/vulkan/buffer/execution/VulkanDeconvolution.cpp)
- [source/backend/vulkan/buffer/execution/VulkanFuse.cpp](source/backend/vulkan/buffer/execution/VulkanFuse.cpp)
- [source/backend/vulkan/buffer/execution/VulkanRaster.cpp](source/backend/vulkan/buffer/execution/VulkanRaster.cpp)
- [source/backend/vulkan/buffer/render/VulkanGaussianRender.cpp](source/backend/vulkan/buffer/render/VulkanGaussianRender.cpp)
- [source/backend/vulkan/component/VulkanCommandPool.cpp](source/backend/vulkan/component/VulkanCommandPool.cpp)
- [source/backend/vulkan/component/VulkanCommandPool.hpp](source/backend/vulkan/component/VulkanCommandPool.hpp)
- [source/geometry/ConvertUtils.cpp](source/geometry/ConvertUtils.cpp)
- [source/geometry/GeometryBatchMatMul.cpp](source/geometry/GeometryBatchMatMul.cpp)
- [tools/cpp/CMakeLists.txt](tools/cpp/CMakeLists.txt)
- [tools/cpp/MNN2QNNModel.cpp](tools/cpp/MNN2QNNModel.cpp)
- [tools/cpp/compilefornpu.cpp](tools/cpp/compilefornpu.cpp)
- [transformers/llm/engine/tools/generateLlmIO.cpp](transformers/llm/engine/tools/generateLlmIO.cpp)
- [transformers/llm/export/npu/generate_llm_qnn.py](transformers/llm/export/npu/generate_llm_qnn.py)
- [transformers/llm/export/utils/eagle.py](transformers/llm/export/utils/eagle.py)
- [transformers/llm/export/utils/mtp.py](transformers/llm/export/utils/mtp.py)

</details>



This document describes MNN's Neural Processing Unit (NPU) and specialized hardware acceleration backends. These backends enable model execution on dedicated AI accelerators found in mobile devices and high-performance computing environments.

---

## Overview

MNN supports multiple specialized backends to leverage hardware accelerators available on different platforms:

- **QNN (Qualcomm)**: Qualcomm Hexagon NPU via QNN SDK (Htp/Dsp).
- **CoreML**: Apple Neural Engine (ANE) on iOS/macOS devices.
- **HIAI**: HiSilicon/Huawei NPU on Kirin chipsets.
- **NNAPI**: Android Neural Networks API for cross-vendor NPU access.
- **CUDA/TensorRT**: NVIDIA GPU acceleration via native kernels and the TensorRT engine.

These backends provide hardware-accelerated inference for models, primarily targeting mobile efficiency (NPU) or high-throughput server execution (CUDA/TRT).

---

## Backend Support Matrix

MNN's specialized backends have varying levels of maturity and precision support:

| Backend | Normal Precision | FP16 | BF16 | Int8 | Platform |
|---------|-----------------|------|------|------|----------|
| QNN     | C (limited)     | B (supported) | C | B (Int8/4) | Qualcomm Snapdragon |
| CoreML  | A (supported)   | C (not supported) | C | C | iOS 11+, macOS |
| HIAI    | A (supported)   | C | C | C | Huawei Kirin |
| NNAPI   | B (experimental) | B | C | B | Android 8.1+ |
| CUDA    | S (Deep Opt)    | S | S | S | NVIDIA GPU |
| TensorRT| A (supported)   | A | C | A | NVIDIA GPU |

**Support Levels:**
- **S**: Deep optimization, recommended for production.
- **A**: Supported with initial optimization.
- **B**: Supported but experimental.
- **C**: Not supported.

Sources: [pymnn/pip_package/build_deps.py:23-34](), [source/backend/cuda/CMakeLists.txt:114-117]()

---

## QNN (Qualcomm) Backend

The QNN backend provides access to Qualcomm's Hexagon NPU. MNN implements this via the QNN SDK, supporting both online execution and offline model conversion.

### Architecture and Data Flow

```mermaid
graph TD
    subgraph "MNN Core"
        Interpreter["Interpreter/Module"]
        QNNBackend["QNNBackend<br/>source/backend/qnn/backend/QNNBackend.cpp"]
    end

    subgraph "QNN Interface Layer"
        QNNUtils["QNNUtils::loadQNNSymbol<br/>source/backend/qnn/backend/QNNUtils.cpp"]
        QNNWrapper["QNNWrapper<br/>source/backend/qnn/backend/QNNWrapper.cpp"]
    end

    subgraph "Qualcomm SDK"
        libQnnHtp["libQnnHtp.so / QnnHtp.dll"]
        libQnnSystem["libQnnSystem.so"]
    end

    subgraph "Hardware"
        HexagonNPU["Hexagon NPU (HTP/DSP)"]
    end

    Interpreter --> QNNBackend
    QNNBackend --> QNNUtils
    QNNBackend --> QNNWrapper
    QNNWrapper --> libQnnHtp
    libQnnHtp --> HexagonNPU
```

### Key Components

- **QNNBackend**: Manages the `QnnContext`, including `backendHandle` and `deviceHandle`. It handles tensor conversion between MNN and QNN formats. [source/backend/qnn/backend/QNNBackend.cpp:27-35]()
- **QNNUtils**: Handles dynamic loading of QNN symbols (e.g., `QnnInterface_getProviders`) from system libraries like `libQnnHtp.so`. [source/backend/qnn/backend/QNNUtils.cpp:52-78]()
- **Operator Implementation**: Operators are created via specialized classes such as `QNNBinary`, `QNNConvolution`, and `QNNAttention`. [source/backend/qnn/backend/QNNUtils.cpp:115-158]()

### LLM Acceleration (NPU)
MNN provides specialized tools for running LLMs on QNN. The `generate_llm_qnn.py` script and `MNN2QNNModel` tool are used to compile MNN models into serialized QNN binaries optimized for specific SOC IDs and DSP architectures (e.g., V73, V75). [transformers/llm/export/npu/generate_llm_qnn.py:168-185](), [tools/cpp/CMakeLists.txt:71-76]()

Sources: [source/backend/qnn/backend/QNNBackend.cpp:40-179](), [source/backend/qnn/backend/QNNUtils.cpp:48-100](), [transformers/llm/export/npu/generate_llm_qnn.py:11-48]()

---

## HIAI Backend

The HIAI backend targets Huawei Kirin NPU hardware using the HIAI Foundation IR.

### Implementation Detail
- **Tensor Management**: HIAI requires specific data formats. MNN provides `tensorConvert` and packing functions (`MNNPackC4`, `NHWC2NCHW`) to bridge MNN's internal layouts with HIAI's expectations. [source/backend/hiai/backend/NPUBackend.cpp:25-111]()
- **Shape Handling**: The backend includes logic to format MNN shapes into the 4D (NCHW) format expected by the HIAI IR. [source/backend/hiai/backend/NPUBackend.hpp:81-147]()

Sources: [source/backend/hiai/backend/NPUBackend.cpp:113-184](), [source/backend/hiai/backend/NPUBackend.hpp:47-80]()

---

## NVIDIA Specialized Backends (CUDA & TensorRT)

### CUDA Backend
The CUDA backend is a native MNN implementation using custom kernels and NVIDIA's CUTLASS library for high-performance GEMM.

- **Precision Support**: Supports `MNN_CUDA_QUANT` (Int8/Int4 weight-only) and `MNN_CUDA_BF16`. [source/backend/cuda/CMakeLists.txt:114-133]()
- **Execution Kernels**: Implements high-performance CUDA kernels for operations like `GENERAL_BATCH_MATMUL` and `PackPadFill`. [source/backend/cuda/execution/MatMulExecution.cu:7-134]()
- **Architecture Tuning**: Supports compute capabilities from SM60 up to SM120 (Blackwell). [source/backend/cuda/CMakeLists.txt:46-81]()

### TensorRT Backend
The TensorRT backend acts as a wrapper around NVIDIA's TensorRT engine.

- **Plugin System**: MNN uses custom plugins (e.g., `GatherPlugin`, `CommonPlugin`) to support operations not natively available in TensorRT. [source/backend/tensorrt/execution/plugin/GatherPlugin.cpp:15-30]()
- **Binary Operations**: Implemented via `TRTBinary`, which maps MNN binary ops to TensorRT layers or custom plugins via `onEncode`. [source/backend/tensorrt/execution/TRTBinary.cpp:15-44]()

Sources: [source/backend/cuda/CMakeLists.txt:1-110](), [source/backend/cuda/execution/MatMulExecution.cu:1-134](), [source/backend/tensorrt/execution/TRTBinary.cpp:15-47]()

---

## Specialized NPU Compilation Tool: `compilefornpu`

MNN includes a utility `compilefornpu` to pre-compile or segment models for specialized NPUs (CoreML, QNN, etc.).

### System Flow: Code Entity Mapping

```mermaid
graph LR
    subgraph "Command Line Input"
        Args["gNPUName (CoreML/QNN)<br/>gMaxKVSize"]
    end

    subgraph "Logic: compilefornpu.cpp"
        InitNet["initConstTensorsNoAlloc"]
        BreakCheck["isBreakOp"]
        Collect["_collectNeededOps"]
    end

    subgraph "MNN Geometry"
        GeoComp["GeometryComputerUtils::shapeComputeAndGeometryTransform"]
    end

    Args --> InitNet
    InitNet --> BreakCheck
    BreakCheck --> Collect
    Collect --> GeoComp
```

- **Logic**: It identifies "Break Ops" (operators like `While`, `If`, or `Unique`) that the NPU cannot handle and segments the graph accordingly. [tools/cpp/compilefornpu.cpp:103-115]()
- **Masking**: It uses `_computeTensorMask` to track inputs and outputs for sub-modules destined for the NPU. [tools/cpp/compilefornpu.cpp:66-86]()

Sources: [tools/cpp/compilefornpu.cpp:24-52](), [tools/cpp/compilefornpu.cpp:117-173]()

---

## Build Configuration

Specialized backends are enabled via CMake flags during the build process:

| CMake Option | Purpose |
|--------------|---------|
| `MNN_QNN` | Enable Qualcomm QNN backend. |
| `MNN_CUDA` | Enable native CUDA backend. |
| `MNN_TENSORRT` | Enable NVIDIA TensorRT backend. |
| `MNN_ARM82` | Enable ARMv8.2 architecture (often used with NPUs). |

Sources: [pymnn/pip_package/build_deps.py:98-128]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build_lib.sh](build_lib.sh)
- [package_scripts/android/build.sh](package_scripts/android/build.sh)
- [package_scripts/linux/build_lib.sh](package_scripts/linux/build_lib.sh)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)

</details>



This document describes MNN's CMake-based build system architecture, configuration options, and compilation workflow. It covers the core library build configuration, backend selection, feature toggles, platform-specific settings, and the model converter build process.

For information about cross-platform compilation procedures and toolchain setup, see [Cross-Platform Compilation](#4.2). For model conversion tool usage, see [MNNConvert Tool](#5.1).

---

## Build System Overview

MNN uses CMake (minimum version 3.6) as its build system [CMakeLists.txt:1](). The root [CMakeLists.txt:1-906]() orchestrates compilation of core libraries, backend modules, and optional components. Build artifacts include `libMNN` (core runtime), backend plugins (when `MNN_SEP_BUILD=ON`), and `MNNConvert` (model converter).

### CMake Target Architecture

```mermaid
graph TB
    subgraph "Root_Configuration"
        RootCMake["CMakeLists.txt"]
        VersionExtract["MNNDefine.h Extraction"]
        MacrosCMake["cmake/macros.cmake"]
    end
    
    subgraph "OBJECT_Libraries"
        MNNCore["MNNCore<br/>source/core/*"]
        MNNCV["MNNCV<br/>source/cv/*"]
        MNNMath["MNNMath<br/>source/math/*"]
        MNNCPU["MNNCPU<br/>source/backend/cpu/"]
    end
    
    subgraph "Backend_Targets"
        MNNMetal["MNNMetal<br/>source/backend/metal/"]
        MNN_CL["MNN_CL<br/>source/backend/opencl/"]
        MNN_Vulkan["MNN_Vulkan<br/>source/backend/vulkan/"]
        MNN_QNN["MNN_QNN<br/>source/backend/qnn/"]
    end
    
    subgraph "Final_Targets"
        LibMNN["MNN<br/>add_library MNN"]
        MNN_LLM["MNN_LLM<br/>if MNN_BUILD_LLM=ON"]
        MNNConvert["MNNConvert<br/>Executable"]
    end
    
    RootCMake --> VersionExtract
    RootCMake --> MNNCore
    RootCMake --> MNNCPU
    
    MNNCore --> LibMNN
    MNNCPU --> LibMNN
    MNNMetal --> LibMNN
    MNN_CL --> LibMNN
    
    LibMNN --> MNN_LLM
    RootCMake --> MNNConvert
```

**Sources:** [CMakeLists.txt:1-20](), [CMakeLists.txt:463-501](), [CMakeLists.txt:848-866]()

CMake OBJECT libraries are used to organize source code. For instance, ARM-specific code is organized into `MNNARM32` or `MNNARM64` object libraries [source/backend/cpu/arm/CMakeLists.txt:20, 46]().

---

## Version Management

MNN's version is defined in `include/MNN/MNNDefine.h` and extracted by CMake at configuration time [CMakeLists.txt:3-10]().

```mermaid
graph LR
    MNNDefine["MNNDefine.h<br/>MNN_VERSION_MAJOR<br/>MNN_VERSION_MINOR"]
    CMakeExtract["CMakeLists.txt<br/>string REGEX MATCH"]
    CMakeVars["MNN_VERSION Variable"]
    ProjectVer["project(MNN VERSION)"]
    
    MNNDefine --> CMakeExtract
    CMakeExtract --> CMakeVars
    CMakeVars --> ProjectVer
```

**Sources:** [CMakeLists.txt:3-20]()

---

## Core Configuration Options

### Build Type Options

| Option | Default | Description |
|--------|---------|-------------|
| `MNN_BUILD_SHARED_LIBS` | `ON` | Build shared library (.so/.dylib/.dll) [CMakeLists.txt:45]() |
| `MNN_SEP_BUILD` | `ON` | Build backends and expression separately [CMakeLists.txt:65]() |
| `MNN_AAPL_FMWK` | `OFF` | Build MNN.framework for Apple platforms [CMakeLists.txt:68]() |
| `MNN_BUILD_MINI` | `OFF` | Enables `MNN_SKIPBUILD_GEOMETRY` and `MNN_REDUCE_SIZE` [CMakeLists.txt:71]() |
| `MNN_REDUCE_SIZE` | `OFF` | Remove uncommon ops to reduce binary size [CMakeLists.txt:56]() |

**Sources:** [CMakeLists.txt:45-71](), [CMakeLists.txt:93-103]()

### Feature Flags

MNN provides granular control over feature inclusion, particularly for Large Language Models (LLM) and specialized optimizations.

| Option | Default | Description |
|--------|---------|-------------|
| `MNN_BUILD_LLM` | `OFF` | Build LLM library; forces `MNN_LOW_MEMORY` [CMakeLists.txt:77, 118]() |
| `MNN_LOW_MEMORY` | `OFF` | Support low memory for weight quant models [CMakeLists.txt:83]() |
| `MNN_SME2` | `ON` | Use Arm SME2 instructions [CMakeLists.txt:85]() |
| `MNN_SUPPORT_BF16` | `OFF` | Enable BFloat16 operations [CMakeLists.txt:82]() |
| `MNN_KLEIDIAI` | `OFF` | Integration with KleidiAI for ARM acceleration [source/backend/cpu/arm/CMakeLists.txt:32]() |

**Sources:** [CMakeLists.txt:77-86](), [CMakeLists.txt:117-125](), [source/backend/cpu/arm/CMakeLists.txt:32-45]()

---

## Platform-Specific Configuration

### ARM Architecture (AArch32 / AArch64)

The ARM build system detects the architecture and enables specific assembly optimizations.

- **AArch64**: Enables SME2 assembly if `MNN_SME2` is set [source/backend/cpu/arm/CMakeLists.txt:40-45](). It also includes low-memory kernels if `MNN_LOW_MEMORY` is enabled [source/backend/cpu/arm/CMakeLists.txt:14-16]().
- **ARM82**: Supports FP16 extensions. The `MNN_Arm82` target is compiled with `-march=armv8.2-a+fp16` [source/backend/arm82/CMakeLists.txt:7, 26]().

### Windows (MSVC)

For Windows, MNN handles MSVC-specific flags, such as runtime library selection (`/MT` vs `/MD`) [CMakeLists.txt:46, 166-189]().

---

## Build Scripts and Automation

MNN provides several wrapper scripts to simplify the build process across different environments.

### Unified Build Script (`build_lib.sh`)

The root `build_lib.sh` is a comprehensive script for building Android, iOS, HarmonyOS, and Python versions of MNN [build_lib.sh:1-5]().

**Key capabilities:**
- **Android**: Requires `--ndk` path [build_lib.sh:151]().
- **HarmonyOS**: Detects OpenHarmony toolchains [build_lib.sh:168-237]().
- **Python**: Supports dependency options like `llm`, `opencl`, and `cuda` [build_lib.sh:53-54]().

### Platform-Specific Package Scripts

Located in `package_scripts/`, these scripts are used for CI and release packaging.
- **Android**: `package_scripts/android/build.sh` builds both `armeabi-v7a` and `arm64-v8a` variants with OpenCL and Vulkan enabled [package_scripts/android/build.sh:23, 25, 52]().
- **Linux**: `package_scripts/linux/build_lib.sh` supports building combinations of Debug/Release and Static/Dynamic libraries [package_scripts/linux/build_lib.sh:80-110]().

**Sources:** [build_lib.sh:1-150](), [package_scripts/android/build.sh:1-78](), [package_scripts/linux/build_lib.sh:1-113]()

---

## Related Pages
- [CMake Build Configuration](#4.1) — Detailed list of all CMake variables and their impact on the binary.
- [Cross-Platform Compilation](#4.2) — Specific instructions for Android, iOS, and embedded Linux.

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/compile/cmake.md](docs/compile/cmake.md)
- [docs/compile/engine.md](docs/compile/engine.md)
- [docs/faq.md](docs/faq.md)
- [docs/inference/npu.md](docs/inference/npu.md)
- [docs/perf/README.md](docs/perf/README.md)
- [docs/perf/gemm_speed_benchmark.md](docs/perf/gemm_speed_benchmark.md)
- [docs/perf/gemv_bw_benchmark.md](docs/perf/gemv_bw_benchmark.md)
- [docs/tools/visual.md](docs/tools/visual.md)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/opencl/CMakeLists.txt](source/backend/opencl/CMakeLists.txt)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [test/speed/GemvBWTest.cpp](test/speed/GemvBWTest.cpp)
- [tools/cpp/GetMNNInfo.cpp](tools/cpp/GetMNNInfo.cpp)
- [tools/cpp/ModuleBasic.cpp](tools/cpp/ModuleBasic.cpp)
- [tools/script/prue_mnn_ops.py](tools/script/prue_mnn_ops.py)
- [transformers/llm/eval/README.md](transformers/llm/eval/README.md)

</details>



## Purpose and Scope

This document describes MNN's CMake-based build system, which orchestrates cross-platform compilation of the inference engine and its components. It details the CMake options for enabling hardware backends, specialized features (LLM, BF16, Quantization), and build variants. The build system is designed to handle a wide range of environments from mobile devices (Android/iOS) to desktop and server hardware (x86/CUDA).

## Build System Overview

MNN uses CMake 3.6+ as its build system, providing a unified configuration interface. The build system automatically detects platform capabilities and enables appropriate optimizations.

### Project Setup and Versioning

The root `CMakeLists.txt` extracts version information from the source code and establishes the project configuration:

[CMakeLists.txt:1-20]()

Version numbers are parsed from `MNN_VERSION_MAJOR`, `MNN_VERSION_MINOR`, and `MNN_VERSION_PATCH` macros defined in `include/MNN/MNNDefine.h`, ensuring the version is maintained in a single source of truth. [CMakeLists.txt:3-10]()

### Build Directory Structure

**CMake Build Tree Organization**

```mermaid
graph TB
    Root["CMakeLists.txt:1-1000<br/>Root Configuration"]
    
    Root --> CoreTargets["Core Object Libraries"]
    CoreTargets --> MNNCore["MNNCore<br/>source/core/*"]
    CoreTargets --> MNNCV["MNNCV<br/>source/cv/*"]
    CoreTargets --> MNNMath["MNNMath<br/>source/math/*"]
    CoreTargets --> MNNTransform["MNNTransform<br/>source/shape/* + source/geometry/*"]
    
    Root --> BackendIncludes["Backend CMakeLists includes"]
    BackendIncludes --> CPUCMake["source/backend/cpu/CMakeLists.txt<br/>MNNCPU + MNNARM32/MNNARM64"]
    BackendIncludes --> MetalCMake["source/backend/metal/CMakeLists.txt<br/>MNNMetal target"]
    
    Root --> ToolsIncludes["Tools CMakeLists includes"]
    ToolsIncludes --> ConverterCMake["tools/converter/CMakeLists.txt<br/>MNNConvert"]
    ToolsIncludes --> CPPToolsCMake["tools/cpp/CMakeLists.txt<br/>Command-line utilities"]
    
    Root --> ComponentIncludes["High-level Component includes"]
    ComponentIncludes --> LLMCMake["transformers/llm/engine/CMakeLists.txt<br/>llm target"]
    
    Root --> FinalLib["Final MNN Library Assembly"]
    FinalLib --> MNNShared["libMNN.so/dylib/dll"]
    FinalLib --> MNNStatic["libMNN.a"]
```

**Build Flow Diagram**

```mermaid
flowchart TD
    Start["cmake .. -DMNN_OPENCL=ON ..."]
    
    Start --> ParseVersion["Extract Version Info<br/>CMakeLists.txt:3-10<br/>from MNNDefine.h"]
    ParseVersion --> ParseOpts["Parse Build Options<br/>Lines 43-88<br/>MNN_OPENCL, MNN_METAL, etc."]
    
    ParseOpts --> BuildCore["Build Core Object Libraries<br/>add_library(... OBJECT)"]
    
    BuildCore --> IncludeCPU["include(source/backend/cpu/CMakeLists.txt)"]
    
    IncludeCPU --> CPUArch{"CMAKE_SYSTEM_PROCESSOR?"}
    
    CPUArch -->|"armv7/aarch64"| ARMBuild["Build ARM kernels<br/>source/backend/cpu/arm/CMakeLists.txt"]
    
    ARMBuild --> CheckGPU{"GPU Backend Options?"} 
    CheckGPU -->|"MNN_METAL=ON"| Metal["include(source/backend/metal/CMakeLists.txt)"]
    
    Metal --> CheckComponents{"Component Options?"}
    CheckComponents -->|"MNN_BUILD_LLM"| IncludeLLM["include(transformers/llm/engine/CMakeLists.txt)"]
    
    IncludeLLM --> LinkFinal["Assemble Final Library"]
    
    LinkFinal --> SepBuild{"MNN_SEP_BUILD?"}
    
    SepBuild -->|"ON"| SharedCore["add_library(MNN SHARED)<br/>Core only<br/>Backends as separate .so"]
    SepBuild -->|"OFF"| Monolithic["add_library(MNN SHARED/STATIC)<br/>All objects linked together"]
```

Sources: [CMakeLists.txt:1-1000](), [source/backend/cpu/arm/CMakeLists.txt:1-63]()

## Core Build Options

MNN provides extensive build options to customize the compilation. These are configured via CMake's `-D` flag.

### Library Type and Build Mode

| Option | Default | Description |
|--------|---------|-------------|
| `MNN_BUILD_SHARED_LIBS` | `ON` | Build shared library (.so/.dylib/.dll) instead of static (.a/.lib) |
| `MNN_SEP_BUILD` | `ON` | Build backends as separate libraries. Requires `MNN_BUILD_SHARED_LIBS=ON` |
| `MNN_AAPL_FMWK` | `OFF` | Build as macOS/iOS framework instead of traditional library |

[CMakeLists.txt:45](), [CMakeLists.txt:65](), [CMakeLists.txt:68]()

The build system enforces compatibility constraints:
- If `MNN_BUILD_SHARED_LIBS` is `OFF`, `MNN_SEP_BUILD` is forced to `OFF`. [CMakeLists.txt:133-136]()
- `MNN_SEP_BUILD` and `MNN_AAPL_FMWK` cannot coexist on Apple platforms. [CMakeLists.txt:137-140]()

### Threading Configuration

| Option | Default | Description |
|--------|---------|-------------|
| `MNN_FORBID_MULTI_THREAD` | `OFF` | Disable all multi-threading support |
| `MNN_USE_THREAD_POOL` | `ON` | Use MNN's custom thread pool implementation |
| `MNN_OPENMP` | `OFF` | Use OpenMP for parallelization (not for iOS/macOS) |

[CMakeLists.txt:47-49]()

### Build Targets

| Option | Default | Description |
|--------|---------|-------------|
| `MNN_BUILD_CONVERTER` | `OFF` | Build MNNConvert tool for model conversion |
| `MNN_BUILD_TOOLS` | `ON` | Build C++ command-line tools (e.g., `ModuleBasic`) |
| `MNN_BUILD_LLM` | `OFF` | Build LLM library based on MNN |
| `MNN_BUILD_DIFFUSION` | `OFF` | Build diffusion demo based on MNN |
| `MNN_BUILD_QUANTOOLS` | `OFF` | Build Quantized Tools |

[CMakeLists.txt:51-55](), [CMakeLists.txt:77-79]()

Sources: [CMakeLists.txt:43-88](), [CMakeLists.txt:133-145](), [docs/compile/cmake.md:1-115]()

## Backend Configuration

Backends are enabled through CMake options prefixed with `MNN_`.

### Backend Selection Options

```mermaid
graph LR
    subgraph "CPU Backends"
        CPUBase["Base CPU<br/>Always Enabled"]
        KleidiAI["MNN_KLEIDIAI<br/>ARM Optimizations"]
        SME2["MNN_SME2<br/>ARM SME2 instructions"]
        RVV["MNN_USE_RVV<br/>RISC-V Vector"]
    end
    
    subgraph "GPU Backends"
        OpenCL["MNN_OPENCL<br/>Cross-platform GPU"]
        Metal["MNN_METAL<br/>Apple Silicon/iOS"]
        Vulkan["MNN_VULKAN<br/>Cross-platform GPU"]
        CUDA["MNN_CUDA<br/>NVIDIA GPUs"]
    end
    
    subgraph "NPU Backends"
        CoreML["MNN_COREML<br/>Apple Neural Engine"]
        QNN["MNN_QNN<br/>Qualcomm QNN"]
        NNAPI["MNN_NNAPI<br/>Android NN API"]
        NPU["MNN_NPU<br/>Huawei HIAI NPU"]
    end
```

**Backend CMake Options**

| Option | Default | Description |
|--------|---------|-------------|
| `MNN_METAL` | `OFF` | Apple Metal GPU acceleration |
| `MNN_OPENCL` | `OFF` | OpenCL GPU backend |
| `MNN_VULKAN` | `OFF` | Vulkan GPU backend |
| `MNN_CUDA` | `OFF` | NVIDIA CUDA backend |
| `MNN_KLEIDIAI` | `ON` | Enable KleidiAI library for ARM acceleration |
| `MNN_SME2` | `ON` | Enable ARM SME2 instructions |
| `MNN_USE_RVV` | `OFF` | Enable RISC-V Vector support |
| `MNN_QNN` | `OFF` | Qualcomm QNN backend |

[docs/compile/cmake.md:42-62](), [docs/compile/cmake.md:106-108]()

### ARM Architecture Handling

The CPU backend for ARM includes optimization layers based on the target architecture. The `source/backend/cpu/arm/CMakeLists.txt` file handles assembly file inclusion for `MNNARM32` and `MNNARM64` targets.

**ARM64 (AArch64) Build Flow:**

```mermaid
graph TB
    AArch64Check{{"CMAKE_SYSTEM_PROCESSOR<br/>matches 'aarch64'?"}}
    
    AArch64Check -->|"Yes"| KleidiAICheck{{"MNN_KLEIDIAI<br/>enabled?"}}
    
    KleidiAICheck -->|"ON"| DownloadKAI["include(cmake/KleidiAI.cmake)<br/>source/backend/cpu/arm/CMakeLists.txt:33"]
    
    DownloadKAI --> KAIDefault{{"MNN_KLEIDIAI_DEFAULT_ON?"}}
    KAIDefault -->|"ON"| SetKAIDefault["add_definitions(-DMNN_DEFAULT_USE_KLEIDIAI)"]
    
    KAIDefault --> SME2Check{{"MNN_SME2<br/>enabled?"}}
    SetKAIDefault --> SME2Check
    
    SME2Check -->|"ON"| AddSME2["add_definitions(-DMNN_SME2)<br/>Glob arm64/sme2_asm/*.S"]
    
    AddSME2 --> BuildTarget64["add_library(MNNARM64 OBJECT)<br/>source/backend/cpu/arm/CMakeLists.txt:46"]
```

Sources: [source/backend/cpu/arm/CMakeLists.txt:1-58](), [CMakeLists.txt:85]()

## Feature Flags and Optimizations

### Feature Configuration Table

| Option | Default | Description |
|--------|---------|-------------|
| `MNN_LOW_MEMORY` | `OFF` | Support low memory mode for weight quant models |
| `MNN_SUPPORT_BF16` | `OFF` | Enable BFloat16 operation support |
| `MNN_REDUCE_SIZE` | `OFF` | Remove uncommon ops to reduce library size |
| `MNN_SUPPORT_TRANSFORMER_FUSE` | `OFF` | Enable transformer fusion optimizations |
| `MNN_USE_SPARSE_COMPUTE` | `ON` | Enable sparse computation optimizations |

[CMakeLists.txt:56](), [CMakeLists.txt:64](), [CMakeLists.txt:82-83](), [CMakeLists.txt:113-115]()

### Optimization Logic

The build system automatically adjusts flags based on high-level feature selection:

- **LLM Support**: Enabling `MNN_BUILD_LLM` forces `MNN_LOW_MEMORY=ON` and `MNN_SUPPORT_TRANSFORMER_FUSE=ON`. [CMakeLists.txt:117-119]()
- **Size Reduction**: Enabling `MNN_REDUCE_SIZE` disables deprecated ops, sparse computation, and quantized extensions. [CMakeLists.txt:98-103]()
- **Minimal Build**: `MNN_BUILD_MINI` enables both `MNN_SKIPBUILD_GEOMETRY` and `MNN_REDUCE_SIZE`. [CMakeLists.txt:93-96]()

### ARM Optimization Implementation

In `source/backend/cpu/arm/CMakeLists.txt`, specific assembly files are added based on feature flags:
- `MNN_SUPPORT_BF16`: Adds `CommonNeonBF16.cpp` and `bf16/*.[sS]`. [source/backend/cpu/arm/CMakeLists.txt:8-12]()
- `MNN_LOW_MEMORY`: Adds `arm64/low_memory/*.[sS]`. [source/backend/cpu/arm/CMakeLists.txt:14-16]()
- `MNN_SME2`: Adds `arm64/sme2_asm/*.[sS]`. [source/backend/cpu/arm/CMakeLists.txt:40-45]()

## Platform-Specific Configuration

### Compiler Standards

- **Default**: C++11 and C99. [CMakeLists.txt:22-27]()
- **Windows + QNN**: Uses C++20. [CMakeLists.txt:24-25]()

### Apple Platforms (Metal)

When `MNN_METAL` is enabled, the build system configures Metal-specific options:
- `MNN_METAL_TENSOR`: Enables Metal4 tensor instructions (default `ON`). [CMakeLists.txt:86]()
- `MNN_METALLIB_SOURCE`: Determines if Metal source is used directly. [docs/compile/cmake.md:79]()

### Windows (MSVC)

Specific link flags are set for Release builds to generate PDB files while maintaining optimization:
- `/DEBUG /OPT:REF /OPT:ICF` for executable and shared linkers. [CMakeLists.txt:150-151]()
- `CMAKE_C_FLAGS_RELEASE` and `CMAKE_CXX_FLAGS_RELEASE` are appended with `/Zi`. [CMakeLists.txt:152-153]()

Sources: [CMakeLists.txt:21-40](), [CMakeLists.txt:141-154](), [docs/compile/cmake.md:1-115]()

## Component Build Integration

### LLM and Diffusion

MNN provides specialized targets for Large Language Models and Diffusion models:

**LLM Build Logic:**
```mermaid
graph TD
    LLM_ON{"MNN_BUILD_LLM?"} -->|Yes| SetLowMem["MNN_LOW_MEMORY = ON"]
    SetLowMem --> SetFuse["MNN_SUPPORT_TRANSFORMER_FUSE = ON"]
    SetFuse --> OmniCheck{"MNN_BUILD_LLM_OMNI?"}
    OmniCheck -->|Yes| SetMultimodal["MNN_BUILD_OPENCV = ON<br/>MNN_BUILD_AUDIO = ON<br/>MNN_IMGCODECS = ON"]
```
[CMakeLists.txt:117-125]()

### Debugging and Evaluation

Debugging and profiling features can be enabled to track memory and performance:
- `MNN_DEBUG_MEMORY`: Enables memory access debugging. [CMakeLists.txt:60]()
- `MNN_DEBUG_TENSOR_SIZE`: Enables tracking of tensor sizes. [CMakeLists.txt:61]()
- `MNN_GPU_TRACE`: Enables GPU-side debugging. [CMakeLists.txt:62]()
- `MNN_EVALUATION`: Builds evaluation tools like `ppl_eval`. [CMakeLists.txt:54](), [transformers/llm/eval/README.md:52-54]()

Sources: [CMakeLists.txt:50-81](), [docs/compile/cmake.md:23-25](), [transformers/llm/eval/README.md:1-62]()

---

# Page: Cross-Platform Compilation

# Cross-Platform Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/internal_pymnn_release.yml](.github/workflows/internal_pymnn_release.yml)
- [.github/workflows/ios.yml](.github/workflows/ios.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/mnn_release.yml](.github/workflows/mnn_release.yml)
- [.github/workflows/pymnn_linux.yml](.github/workflows/pymnn_linux.yml)
- [.github/workflows/pymnn_macos.yml](.github/workflows/pymnn_macos.yml)
- [.github/workflows/pymnn_release.yml](.github/workflows/pymnn_release.yml)
- [.github/workflows/pymnn_windows.yml](.github/workflows/pymnn_windows.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.travis.yml](.travis.yml)
- [MNN.podspec](MNN.podspec)
- [build_lib.sh](build_lib.sh)
- [package_scripts/android/build.sh](package_scripts/android/build.sh)
- [package_scripts/harmony/build.sh](package_scripts/harmony/build.sh)
- [package_scripts/linux/build_lib.sh](package_scripts/linux/build_lib.sh)
- [package_scripts/win/build_lib_release.ps1](package_scripts/win/build_lib_release.ps1)
- [project/android/build.gradle](project/android/build.gradle)
- [project/android/gradle/wrapper/gradle-wrapper.properties](project/android/gradle/wrapper/gradle-wrapper.properties)
- [project/ios/MNN.xcodeproj/project.pbxproj](project/ios/MNN.xcodeproj/project.pbxproj)
- [pymnn/pip_package/pyproject.toml](pymnn/pip_package/pyproject.toml)
- [source/backend/arm82/Arm82Vec.hpp](source/backend/arm82/Arm82Vec.hpp)
- [source/backend/arm82/Arm82WinogradOptFunc.cpp](source/backend/arm82/Arm82WinogradOptFunc.cpp)
- [source/backend/arm82/asm/arm32/MNNConvWinoSourceTransformUnit6x6FP16.S](source/backend/arm82/asm/arm32/MNNConvWinoSourceTransformUnit6x6FP16.S)
- [source/backend/arm82/asm/arm64/MNNConvWinoSourceTransformUnit6x6FP16.S](source/backend/arm82/asm/arm64/MNNConvWinoSourceTransformUnit6x6FP16.S)
- [source/backend/cpu/CPUOPRegister.cpp](source/backend/cpu/CPUOPRegister.cpp)
- [source/backend/cpu/bf16/BF16Functions.cpp](source/backend/cpu/bf16/BF16Functions.cpp)
- [source/backend/cpu/bf16/VecHalf.hpp](source/backend/cpu/bf16/VecHalf.hpp)
- [source/shape/ShapeInterp.cpp](source/shape/ShapeInterp.cpp)
- [source/shape/ShapeRegister.cpp](source/shape/ShapeRegister.cpp)
- [test/expr/ExprResizeComputeTest.cpp](test/expr/ExprResizeComputeTest.cpp)
- [tools/converter/CMakeLists.txt](tools/converter/CMakeLists.txt)
- [tools/converter/source/TestOnnxEinsum.cpp](tools/converter/source/TestOnnxEinsum.cpp)
- [tools/converter/source/TestOnnxResize.cpp](tools/converter/source/TestOnnxResize.cpp)
- [tools/converter/source/onnx/ResizeOnnx.cpp](tools/converter/source/onnx/ResizeOnnx.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxEinsum.cpp](tools/converter/source/optimizer/onnxextra/OnnxEinsum.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxUpsample.cpp](tools/converter/source/optimizer/onnxextra/OnnxUpsample.cpp)
- [transformers/llm/engine/demo/reranker_demo.cpp](transformers/llm/engine/demo/reranker_demo.cpp)

</details>



This document provides guidance for compiling MNN across different target platforms including Android, iOS, HarmonyOS, embedded systems, and various CPU architectures. It details the build system, package scripts, and CI workflows used to maintain cross-platform compatibility.

## Overview

MNN supports cross-compilation for a wide range of platforms and architectures. The framework is designed to be lightweight and dependency-free for core functionality, making it suitable for deployment on resource-constrained devices.

### Supported Platforms and Architectures

| Platform | Minimum Version | Architecture Support | Notes |
|----------|----------------|---------------------|-------|
| **iOS** | 11.0+ | armv7, arm64, x86_64 | Static library support via Podspec |
| **Android** | 4.3+ (API 14) | armv7a, arm64-v8a, x86, x86_64 | Core SO ~800KB (armv7a) |
| **HarmonyOS** | 5.0.0 (API 12) | arm64-v8a | Supported via `build_lib.sh` |
| **Linux** | POSIX-compliant | x86_64, aarch64, riscv64 | Full backend support |
| **Windows** | Win7+ | x86, x64 (AMD64) | MSVC toolchain default |

Sources: [build_lib.sh:16-23](), [.github/workflows/pymnn_release.yml:19-23](), [MNN.podspec:22](), [project/android/build.gradle:24]()

## Unified Build System

MNN provides a unified build script `build_lib.sh` that abstracts platform-specific CMake invocations for Android, iOS, HarmonyOS, and Python bindings.

### Build Script Logic

```mermaid
graph TD
    Start["build_lib.sh"] --> Parse["Parse CLI Arguments"]
    Parse --> Target{"Target Platform?"}
    
    Target -->|"Android"| Android["Check ANDROID_NDK"]
    Target -->|"iOS"| iOS["Check Xcode/Toolchain"]
    Target -->|"Harmony"| Harmony["Find Harmony SDK"]
    Target -->|"Python"| Python["Check Python/Pip"]
    
    Android --> ACmake["cmake -DCMAKE_TOOLCHAIN_FILE=android.toolchain.cmake"]
    iOS --> ICmake["cmake -DCMAKE_TOOLCHAIN_FILE=ios.toolchain.cmake"]
    Harmony --> HCmake["cmake -DCMAKE_TOOLCHAIN_FILE=ohos.toolchain.cmake"]
    Python --> PyBuild["python3 setup.py bdist_wheel"]
    
    ACmake --> AMake["make -j8"]
    ICmake --> IBuild["xcodebuild or make"]
    HCmake --> HMake["make -j8"]
```

Sources: [build_lib.sh:33-78](), [build_lib.sh:81-141](), [build_lib.sh:168-237]()

## Android Cross-Compilation

Android builds require the Android NDK. The build process typically targets `armeabi-v7a` and `arm64-v8a`.

### NDK Configuration via Script
The `build_lib.sh` script verifies the NDK path and configures the environment:
[build_lib.sh:151-165]().

### Gradle Integration
For Android Studio projects, MNN integrates via `externalNativeBuild` using CMake, pointing to the root `CMakeLists.txt`. It defaults to using `c++_shared` STL and enables OpenCL:
[project/android/build.gradle:29-40]().

### CI Workflow
The `android-release` job in GitHub Actions uses NDK `r27c` to support 16KB page sizes (`ANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES`) required for Android 15+:
[.github/workflows/mnn_release.yml:118-138]().

## iOS Cross-Compilation

iOS builds are managed via Xcode project files, CocoaPods, or CMake.

### Xcode Project Structure
The `project/ios/MNN.xcodeproj` contains build phases for various architectures and includes assembly optimizations for ARM, such as:
- `MNNVectorTop1Int32.S` and `MNNVectorTop1Float.S` for vector operations [project/ios/MNN.xcodeproj/project.pbxproj:10-13]().
- `MNNNV21ToBGRAUnit.S` for image processing [project/ios/MNN.xcodeproj/project.pbxproj:31-32]().

### CocoaPods Support
The `MNN.podspec` file allows integration into iOS projects via CocoaPods. It defines ARC requirements for Metal files and lists all core source files for the build:
[MNN.podspec:25-59](), [MNN.podspec:71-125]().

### Build Flags for iOS
The CI workflow for iOS enables specific features like LLM support (`MNN_BUILD_LLM`) and multi-modal capabilities (`MNN_BUILD_LLM_OMNI`):
[.github/workflows/mnn_release.yml:197-200]().

## HarmonyOS (OpenHarmony) Support

MNN supports OpenHarmony 5.0.0 (API 12) and above. The build system automatically detects the OHOS SDK native toolchain:
[build_lib.sh:181-200]().

### CI Release
The `harmony-release` workflow uses the `openharmony-rs/setup-ohos-sdk` action and executes `package_scripts/harmony/build.sh` which enables ARM82, SME2, and BF16 optimizations by default:
[.github/workflows/mnn_release.yml:158-170]().

## Build Configuration for Tools

MNN provides tools like `MNNConvert` for model transformation. These are typically built for the host platform during cross-compilation workflows.

### Converter Build Configuration
The `MNNConvert` tool depends on Protobuf and Flatbuffers. The build system allows using a bundled version of Protobuf:
[tools/converter/CMakeLists.txt:4-13]().

The tool links against various frontend backends (TensorFlow, ONNX, TFLite, Caffe, TorchScript):
[tools/converter/CMakeLists.txt:24-34]().

### Static vs Shared Linking
For `MNNConvert`, the build system supports both static and shared library generation. On Apple platforms, it uses `-Wl,-all_load`, while on GNU/Clang it uses `-Wl,--whole-archive` to ensure all operator registrations are included:
[tools/converter/CMakeLists.txt:53-57]().

## Continuous Integration (CI) Workflows

MNN uses GitHub Actions for automated cross-platform releases.

### Release Matrix
The `mnn_release` workflow handles builds for:
- **Linux**: x64 with OpenCL and Vulkan [.github/workflows/mnn_release.yml:28-42]().
- **Windows**: x64 using MSVC with AVX512 support [.github/workflows/mnn_release.yml:53-69]().
- **macOS**: x64 and ARM82 with Metal and LLM support [.github/workflows/mnn_release.yml:78-96]().
- **Android**: armv7, armv8 with OpenCL and Vulkan [.github/workflows/mnn_release.yml:109-138]().
- **HarmonyOS**: arm64 with SME2/BF16 [.github/workflows/mnn_release.yml:149-170]().

### Python (PyMNN) Release
A separate workflow `pymnn_release.yml` uses `cibuildwheel` to build wheels for:
- Linux (x86_64, aarch64)
- Windows (AMD64)
- macOS (x86_64, arm64)

Sources: [.github/workflows/pymnn_release.yml:12-24](), [.github/workflows/pymnn_release.yml:42-55]()

## Platform-Specific Implementation Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        OHOS["ohos.toolchain.cmake"]
        IOS["ios.toolchain.cmake"]
        NDK["android.toolchain.cmake"]
        MSVC["msvc-dev-cmd"]
        POD["MNN.podspec"]
    end
    
    subgraph "Natural Language Space"
        HarmonyOS["HarmonyOS Build"]
        Apple["iOS/macOS Build"]
        AndroidSys["Android Build"]
        WinSys["Windows Build"]
        CocoaPods["iOS Dependency Management"]
    end
    
    HarmonyOS --- OHOS
    Apple --- IOS
    AndroidSys --- NDK
    WinSys --- MSVC
    CocoaPods --- POD
```

Sources: [build_lib.sh:172-175](), [build_lib.sh:151-165](), [.github/workflows/pymnn_release.yml:32](), [MNN.podspec:7]()

## Summary of Compilation Options

| Option | Purpose | File Reference |
|--------|---------|----------------|
| `MNN_BUILD_CONVERTER` | Enable model conversion tools | [tools/converter/CMakeLists.txt:1]() |
| `MNN_BUILD_TORCH` | Enable TorchScript support in converter | [tools/converter/CMakeLists.txt:3]() |
| `MNN_BUILD_LLM` | Enable LLM engine and low-memory optimizations | [.github/workflows/mnn_release.yml:95]() |
| `MNN_SUPPORT_TRANSFORMER_FUSE` | Enable fusion for transformer layers | [source/shape/ShapeRegister.cpp:119]() |
| `MNN_BUILD_LLM_OMNI` | Enable multi-modal (Vision/Audio) support | [.github/workflows/mnn_release.yml:96]() |

Sources: [tools/converter/CMakeLists.txt:1-3](), [.github/workflows/mnn_release.yml:95-96](), [source/shape/ShapeRegister.cpp:119-126]()

---

# Page: Model Conversion and Optimization

# Model Conversion and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [express/module/WhileModule.cpp](express/module/WhileModule.cpp)
- [tools/converter/include/ConverterScope.hpp](tools/converter/include/ConverterScope.hpp)
- [tools/converter/include/config.hpp](tools/converter/include/config.hpp)
- [tools/converter/source/common/cli.cpp](tools/converter/source/common/cli.cpp)
- [tools/converter/source/onnx/ConstantOnnx.cpp](tools/converter/source/onnx/ConstantOnnx.cpp)
- [tools/converter/source/onnx/generated/onnx.pb.cc](tools/converter/source/onnx/generated/onnx.pb.cc)
- [tools/converter/source/onnx/generated/onnx.pb.h](tools/converter/source/onnx/generated/onnx.pb.h)
- [tools/converter/source/onnx/onnx.proto](tools/converter/source/onnx/onnx.proto)
- [tools/converter/source/onnx/onnxConverter.cpp](tools/converter/source/onnx/onnxConverter.cpp)
- [tools/converter/source/onnx/onnxOpConverter.cpp](tools/converter/source/onnx/onnxOpConverter.cpp)
- [tools/converter/source/onnx/onnxOpConverter.hpp](tools/converter/source/onnx/onnxOpConverter.hpp)
- [tools/converter/source/optimizer/PostConverter.cpp](tools/converter/source/optimizer/PostConverter.cpp)
- [tools/converter/source/optimizer/Program.cpp](tools/converter/source/optimizer/Program.cpp)
- [tools/converter/source/optimizer/Program.hpp](tools/converter/source/optimizer/Program.hpp)
- [tools/converter/source/optimizer/TemplateMerge.cpp](tools/converter/source/optimizer/TemplateMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp](tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.hpp](tools/converter/source/optimizer/onnxextra/OnnxExtraManager.hpp)
- [tools/converter/source/optimizer/onnxextra/OnnxSequenceGRUMerge.cpp](tools/converter/source/optimizer/onnxextra/OnnxSequenceGRUMerge.cpp)
- [tools/converter/source/optimizer/postconvert/ReIndexTensor.cpp](tools/converter/source/optimizer/postconvert/ReIndexTensor.cpp)
- [tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp](tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp)

</details>



This document covers MNN's model conversion and optimization system, which transforms models from external frameworks (TensorFlow, ONNX, Caffe, TorchScript, TFLite) into the optimized MNN format. The conversion pipeline includes framework-specific parsing, multi-stage graph optimization, operator fusion, layout conversion, and quantization. For LLM-specific model export, see [LLM Model Export Pipeline](#5.4). For runtime execution of converted models, see [Core Architecture](#2).

## MNNConvert Tool

MNNConvert is the command-line tool that orchestrates the entire conversion process. It provides a unified interface for converting models from multiple frameworks with extensive configuration options.

### Command-Line Interface

The command-line interface is initialized in `Cli::initializeMNNConvertArgs` [tools/converter/source/common/cli.cpp:142-143](), which populates the `modelConfig` structure used throughout the pipeline.

**CLI to Code Entity Mapping**
```mermaid
graph TB
    CLI["MNNConvert CLI Entry<br/>Cli::initializeMNNConvertArgs"]
    
    subgraph "Input Arguments [cli.cpp:147-343]"
        Framework["--framework<br/>TF/CAFFE/ONNX/TFLITE/TORCH/JSON"]
        ModelFile["--modelFile<br/>Source model path"]
        MNNModel["--MNNModel<br/>Output .mnn path"]
        OptLevel["--optimizeLevel<br/>0: none, 1: safe, 2: aggressive"]
        Quant["--weightQuantBits<br/>2-8 bits weight quantization"]
        FP16["--fp16<br/>Save weights as half_float"]
        Static["--saveStaticModel<br/>Fixed shape model"]
        TransformerFuse["--transformerFuse<br/>Fuse attention ops"]
        DumpPass["--dumpPass<br/>Verbose optimization output"]
    end
    
    subgraph "Configuration Object [config.hpp:15-82]"
        Config["modelConfig"]
        Model["modelConfig::MODEL_SOURCE"]
        Paths["modelFile, prototxtFile, MNNModel"]
        OptConfig["optimizeLevel, optimizePrefer"]
        QuantConfig["weightQuantBits, weightQuantAsymmetric<br/>weightQuantBlock, useHQQ"]
        Flags["forTraining, keepInputFormat<br/>saveStaticModel, transformerFuse"]
    end
    
    CLI --> Framework
    CLI --> ModelFile
    CLI --> MNNModel
    CLI --> OptLevel
    CLI --> Quant
    CLI --> FP16
    CLI --> Static
    CLI --> TransformerFuse
    CLI --> DumpPass
    
    Framework --> Config
    ModelFile --> Config
    MNNModel --> Config
    OptLevel --> Config
    Quant --> Config
    FP16 --> Config
    Static --> Config
    TransformerFuse --> Config
    DumpPass --> Config
    
    Config --> Model
    Config --> Paths
    Config --> OptConfig
    Config --> QuantConfig
    Config --> Flags
```

Sources: [tools/converter/source/common/cli.cpp:142-565](), [tools/converter/include/config.hpp:15-82]()

### Key Configuration Options

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `framework` | String | Source framework: TF, CAFFE, ONNX, TFLITE, TORCH, JSON | Required |
| `modelFile` | String | Path to source model file | Required |
| `MNNModel` | String | Output MNN model path (.mnn) | Required |
| `optimizeLevel` | Integer | 0=none, 1=safe only, 2=aggressive (may break edge cases) | 1 |
| `optimizePrefer` | Integer | 0=normal, 1=smallest size, 2=fastest speed | 0 |
| `weightQuantBits` | Integer | Quantize weights to 2-8 bits (0=disabled) | 0 |
| `weightQuantAsymmetric` | Boolean | Use asymmetric quantization (better accuracy) | true |
| `weightQuantBlock` | Integer | Block size for block-wise quantization (-1=channel-wise) | -1 |
| `hqq` | Boolean | Use HQQ quantization method for improved accuracy | false |
| `fp16` | Boolean | Save Conv/MatMul weights as half_float | false |
| `saveStaticModel` | Boolean | Generate fixed-shape model (smaller via `MNN_BUILD_MINI`) | false |
| `transformerFuse` | Boolean | Fuse transformer ops like multi-head attention | false |
| `keepInputFormat` | Boolean | Keep input tensor format unchanged | true |
| `forTraining` | Boolean | Preserve BatchNorm and Dropout ops for training | false |
| `dumpPass` | Boolean | Enable verbose output showing changes from each optimization pass | false |

Sources: [tools/converter/source/common/cli.cpp:147-343](), [tools/converter/include/config.hpp:15-82]()

## Conversion Pipeline Architecture

The conversion process follows a multi-stage pipeline that transforms framework-specific representations into optimized MNN format.

```mermaid
graph LR
    subgraph "Stage 1: Framework Parsing"
        TF["TensorFlow<br/>.pb files<br/>tensorflow2MNNNet"]
        ONNX["ONNX<br/>.onnx files<br/>onnx2MNNNet"]
        Caffe["Caffe<br/>.caffemodel + .prototxt<br/>caffe2MNNNet"]
        Torch["TorchScript<br/>.pt files<br/>torch2MNNNet"]
        TFLite["TensorFlow Lite<br/>.tflite files<br/>tflite2MNNNet"]
    end
    
    subgraph "Stage 2: MNN NetT IR [MNN_generated.h]"
        NetT["MNN::NetT<br/>FlatBuffer Table"]
        OpList["oplists: vector&lt;OpT&gt;"]
        TensorNames["tensorName: vector&lt;string&gt;"]
        SourceType["sourceType: NetSource"]
    end
    
    subgraph "Stage 3: Optimization [PostConverter.cpp]"
        RunNetPass["RunNetPass<br/>Basic transformations"]
        RunExtraPass["RunExtraPass<br/>Framework-specific patterns"]
        TemplateMerge["TemplateMerge<br/>5 priority levels"]
    end
    
    subgraph "Stage 4: Output Generation"
        Quantize["Weight Quantization<br/>int2/int4/int8"]
        Serialize["FlatBuffer Serialization<br/>writeFb"]
        MNNFile["Output .mnn file"]
    end
    
    TF --> NetT
    ONNX --> NetT
    Caffe --> NetT
    Torch --> NetT
    TFLite --> NetT
    
    NetT --> OpList
    NetT --> TensorNames
    NetT --> SourceType
    
    OpList --> RunNetPass
    TensorNames --> RunNetPass
    SourceType --> RunNetPass
    
    RunNetPass --> RunExtraPass
    RunExtraPass --> TemplateMerge
    TemplateMerge --> Quantize
    Quantize --> Serialize
    Serialize --> MNNFile
```

Sources: [tools/converter/source/common/cli.cpp:673-790](), [tools/converter/source/optimizer/PostConverter.cpp:265-397]()

### Conversion Flow

The conversion orchestrator performs the following steps:

1. **Parse source model** - Framework-specific parsers like `onnx2MNNNet` [tools/converter/source/onnx/onnxConverter.cpp:24-180]() convert the source into a `MNN::NetT` structure. This includes topological sorting of nodes via `OnnxScope::topoSort` [tools/converter/source/onnx/onnxOpConverter.cpp:26-85]().
2. **Run optimization** - `optimizeNet` performs multi-stage transformations. Framework-specific logic is often handled by specialized converters like `OnnxExtraManager` [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp:23-29]().
3. **Quantize weights** - Apply weight quantization if `weightQuantBits > 0` [tools/converter/include/config.hpp:42]().
4. **Write output** - `writeFb` serializes the final `NetT` to a binary `.mnn` file.

Sources: [tools/converter/source/common/cli.cpp:673-790](), [tools/converter/source/onnx/onnxConverter.cpp:24-180](), [tools/converter/source/onnx/onnxOpConverter.cpp:26-85]()

## Graph Optimization Pipeline

The optimization system uses a three-tier architecture: basic passes (`RunNetPass`), framework-specific patterns (`RunExtraPass`), and template merging (`TemplateMerge`).

### Optimization Tier Architecture

```mermaid
graph TB
    Input["MNN::NetT"]
    
    subgraph "Tier 1: RunNetPass [PostConverter.cpp:144]"
        RemoveInplace["RemoveInplace"]
        RemoveUnuseful["RemoveUnusefulOp"]
        RemoveDropout["RemoveDropout"]
        FuseDupOp["FuseDupOp"]
        RemoveInvalidCast["RemoveInvalidCast"]
        TransformIP["TransformInnerProduct"]
    end
    
    subgraph "Tier 2: RunExtraPass [PostConverter.cpp:172]"
        TFExtra["TFExtra<br/>e.g. TFConvolutionMerge"]
        OnnxExtra["OnnxExtra<br/>e.g. OnnxSequenceGRUMerge"]
        CaffeExtra["CaffeExtra"]
    end
    
    subgraph "Tier 3: TemplateMerge [TemplateMerge.cpp]"
        Front["PASS_PRIORITY_FRONT"]
        High["PASS_PRIORITY_HIGH"]
        Middle["PASS_PRIORITY_MIDDLE"]
        Low["PASS_PRIORITY_LOW"]
        Final["PASS_PRIORITY_FINAL"]
    end
    
    Output["Optimized MNN::NetT"]
    
    Input --> RemoveInplace
    RemoveInplace --> TransformIP
    TransformIP --> TFExtra
    TFExtra --> Front
    Front --> High
    High --> Middle
    Middle --> Low
    Low --> Final
    Final --> Output
```

Sources: [tools/converter/source/optimizer/PostConverter.cpp:265-397](), [tools/converter/source/optimizer/TemplateMerge.cpp:119-172]()

### TemplateMerge: Priority-Based Rewriting

`TemplateMerge` at [tools/converter/source/optimizer/TemplateMerge.cpp:119-172]() implements a template-based graph transformation system. It processes transformations across 5 priority levels, ensuring that optimizations like operator fusion do not violate subgraph boundaries via `crossBoundary` checks [tools/converter/source/optimizer/TemplateMerge.cpp:31-107]().

If `dumpPass` is enabled in `modelConfig` [tools/converter/include/config.hpp:81](), the system logs every node change: `[DumpPass] Merge::PassName changed node: NodeName` [tools/converter/source/optimizer/TemplateMerge.cpp:158-160]().

Sources: [tools/converter/source/optimizer/TemplateMerge.cpp:31-172](), [tools/converter/include/config.hpp:81]()

### Framework-Specific Patterns

Framework patterns are often handled by "Extra" managers. For example:
- **TensorFlow**: `TFConvolutionMerge` transforms `Extra` ops into standard `Convolution` ops [tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp:48-120]().
- **ONNX**: `OnnxExtraManager` registers transformations that replace ONNX `Extra` nodes with optimized MNN expressions [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp:43-85]().

Sources: [tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp:48-120](), [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp:43-85]()

## Quantization Techniques

MNN supports several quantization schemes to reduce model size and memory footprint.

| Scheme | Description | Configuration |
|--------|-------------|---------------|
| **Weight Quantization** | Converts float weights to 2-8 bit integers. | `weightQuantBits` [config.hpp:42]() |
| **Asymmetric Quant** | Uses different scales/offsets for positive/negative ranges. | `weightQuantAsymmetric` [config.hpp:43]() |
| **Block-wise Quant** | Quantizes weights in blocks to preserve local variance. | `weightQuantBlock` [config.hpp:44]() |
| **HQQ** | Half-Quadratic Quantization for high-precision low-bit weights. | `useHQQ` [config.hpp:45]() |
| **Calibration** | Uses a calibration table for full int8 inference. | `compressionParamsFile` [config.hpp:50]() |

Quantization information is stored in the `extraTensorDescribe` field of the `NetT` structure [tools/converter/source/optimizer/Program.cpp:72-81]().

Sources: [tools/converter/include/config.hpp:42-50](), [tools/converter/source/optimizer/Program.cpp:72-81]()

## Utility Tools

### Model Information Dump
The `dumpModelInfo` function [tools/converter/source/common/cli.cpp:99-140]() allows users to inspect a converted MNN model's inputs, outputs, version, and metadata without running inference.

### Conversion Verification
If a test directory is provided via `--testDir` [tools/converter/include/config.hpp:66](), MNN will compare the outputs of the converted model against the original framework to ensure correctness within a defined `testThredhold` [tools/converter/include/config.hpp:68]().

Sources: [tools/converter/source/common/cli.cpp:99-140](), [tools/converter/include/config.hpp:66-68]()

---

# Page: MNNConvert Tool

# MNNConvert Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [express/module/WhileModule.cpp](express/module/WhileModule.cpp)
- [source/backend/cpu/CPUCast.cpp](source/backend/cpu/CPUCast.cpp)
- [source/backend/cpu/CPUDepthwiseConvInt8.cpp](source/backend/cpu/CPUDepthwiseConvInt8.cpp)
- [source/shape/ShapeDeconvolution.cpp](source/shape/ShapeDeconvolution.cpp)
- [tools/converter/include/ConverterScope.hpp](tools/converter/include/ConverterScope.hpp)
- [tools/converter/include/config.hpp](tools/converter/include/config.hpp)
- [tools/converter/source/MNNConverter.cpp](tools/converter/source/MNNConverter.cpp)
- [tools/converter/source/common/cli.cpp](tools/converter/source/common/cli.cpp)
- [tools/converter/source/common/writeFb.cpp](tools/converter/source/common/writeFb.cpp)
- [tools/converter/source/onnx/ConstantOnnx.cpp](tools/converter/source/onnx/ConstantOnnx.cpp)
- [tools/converter/source/onnx/generated/onnx.pb.cc](tools/converter/source/onnx/generated/onnx.pb.cc)
- [tools/converter/source/onnx/generated/onnx.pb.h](tools/converter/source/onnx/generated/onnx.pb.h)
- [tools/converter/source/onnx/onnx.proto](tools/converter/source/onnx/onnx.proto)
- [tools/converter/source/onnx/onnxConverter.cpp](tools/converter/source/onnx/onnxConverter.cpp)
- [tools/converter/source/onnx/onnxOpConverter.cpp](tools/converter/source/onnx/onnxOpConverter.cpp)
- [tools/converter/source/onnx/onnxOpConverter.hpp](tools/converter/source/onnx/onnxOpConverter.hpp)
- [tools/converter/source/optimizer/PostConverter.cpp](tools/converter/source/optimizer/PostConverter.cpp)
- [tools/converter/source/optimizer/Program.cpp](tools/converter/source/optimizer/Program.cpp)
- [tools/converter/source/optimizer/Program.hpp](tools/converter/source/optimizer/Program.hpp)
- [tools/converter/source/optimizer/TemplateMerge.cpp](tools/converter/source/optimizer/TemplateMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp](tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.hpp](tools/converter/source/optimizer/onnxextra/OnnxExtraManager.hpp)
- [tools/converter/source/optimizer/onnxextra/OnnxSequenceGRUMerge.cpp](tools/converter/source/optimizer/onnxextra/OnnxSequenceGRUMerge.cpp)
- [tools/converter/source/optimizer/postconvert/ReIndexTensor.cpp](tools/converter/source/optimizer/postconvert/ReIndexTensor.cpp)
- [tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp](tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp)
- [tools/converter/source/optimizer/tflitextra/BinaryActivation.cpp](tools/converter/source/optimizer/tflitextra/BinaryActivation.cpp)
- [tools/converter/source/tflite/BinaryTflite.cpp](tools/converter/source/tflite/BinaryTflite.cpp)
- [tools/converter/source/tflite/BroadCastAdd.cpp](tools/converter/source/tflite/BroadCastAdd.cpp)
- [tools/converter/source/tflite/CastTflite.cpp](tools/converter/source/tflite/CastTflite.cpp)
- [tools/converter/source/tflite/ConvolutionTflite.cpp](tools/converter/source/tflite/ConvolutionTflite.cpp)
- [tools/converter/source/tflite/DepthwiseConv2DTflite.cpp](tools/converter/source/tflite/DepthwiseConv2DTflite.cpp)
- [tools/converter/source/tflite/DequantizeTflite.cpp](tools/converter/source/tflite/DequantizeTflite.cpp)
- [tools/converter/source/tflite/ReductionTflite.cpp](tools/converter/source/tflite/ReductionTflite.cpp)
- [tools/converter/source/tflite/ReshapeTflite.cpp](tools/converter/source/tflite/ReshapeTflite.cpp)
- [tools/converter/source/tflite/TfliteUtils.cpp](tools/converter/source/tflite/TfliteUtils.cpp)
- [tools/converter/source/tflite/TfliteUtils.hpp](tools/converter/source/tflite/TfliteUtils.hpp)
- [tools/converter/source/tflite/liteConverter.cpp](tools/converter/source/tflite/liteConverter.cpp)

</details>



## Purpose and Scope

This document details the `MNNConvert` command-line tool, the primary entry point for importing models from external deep learning frameworks into the MNN ecosystem. It supports TensorFlow, ONNX, Caffe, TorchScript, and TensorFlow Lite. The tool handles framework-specific parsing, constructs an intermediate representation (`MNN::NetT`), applies graph optimizations, and serializes the result into the `.mnn` FlatBuffer format.

For subsequent stages in the pipeline, refer to:
- Graph optimization passes: [5.2]()
- Quantization techniques: [5.3]()
- LLM-specific export: [5.4]()

## Overview: MNNConvert Architecture

The `MNNConvert` tool operates as an orchestration layer that bridges various front-end parsers with a unified optimization and serialization backend. It is primarily implemented in [tools/converter/source/common/cli.cpp]().

**MNNConvert System and Code Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["Input Model File"]
        CLI["Command Line Interface"]
        Parser["Framework Parser"]
        Optimizer["Graph Optimizer"]
        Serializer["FlatBuffer Serializer"]
    end

    subgraph "Code Entity Space"
        modelConfig["class modelConfig<br/>tools/converter/include/config.hpp"]
        CliInit["Cli::initializeMNNConvertArgs()<br/>tools/converter/source/common/cli.cpp"]
        NetT["struct MNN::NetT<br/>MNN_generated.h"]
        onnx2MNN["onnx2MNNNet()<br/>tools/converter/source/onnx/onnxConverter.cpp"]
        tflite2MNN["tflite2MNNNet()<br/>tools/converter/source/tflite/liteConverter.cpp"]
        optimizeNet["optimizeNet()<br/>tools/converter/source/optimizer/PostConverter.cpp"]
        writeFb["writeFb()<br/>tools/converter/source/common/writeFb.cpp"]
    end

    Input -.-> modelConfig
    CLI -.-> CliInit
    Parser -.-> onnx2MNN
    Parser -.-> tflite2MNN
    Optimizer -.-> optimizeNet
    Serializer -.-> writeFb
    
    CliInit --> modelConfig
    modelConfig --> onnx2MNN
    onnx2MNN --> NetT
    NetT --> optimizeNet
    optimizeNet --> writeFb
```

**Sources:** [tools/converter/source/common/cli.cpp:142-790](), [tools/converter/include/config.hpp:15-82](), [tools/converter/source/onnx/onnxConverter.cpp:24-25](), [tools/converter/source/tflite/liteConverter.cpp:188-189]()

## Command-Line Interface and Configuration

The tool uses `cxxopts` to parse arguments into a `modelConfig` structure [tools/converter/source/common/cli.cpp:142-143]().

### Core Configuration: modelConfig
The `modelConfig` class [tools/converter/include/config.hpp:15-82]() defines the behavior of the conversion process:

| Field | Description | Default |
| :--- | :--- | :--- |
| `model` | Source framework (TENSORFLOW, CAFFE, ONNX, TFLITE, TORCH, JSON) | Required |
| `optimizeLevel` | 0: No optimize, 1: Standard, 2: Aggressive | `1` |
| `weightQuantBits` | Bit-width for weight quantization (2-8) | `0` (None) |
| `saveExternalData` | If true, saves weights to a separate `.weight` file | `false` |
| `keepInputFormat` | Preserve input dimension format (NCHW/NHWC) | `true` |
| `targetVersion` | Compatibility version for the generated model | Current MNN Version |
| `dumpPass` | Enable verbose output for each optimization pass | `false` |

**Sources:** [tools/converter/include/config.hpp:15-82](), [tools/converter/source/common/cli.cpp:142-565]()

## Conversion Pipeline and Data Flow

The conversion process follows a linear data flow from raw bytes to an optimized FlatBuffer.

**Conversion Data Flow Diagram**

```mermaid
graph LR
    subgraph "Framework Parsing"
        RawFile["Model File"]
        Parser["onnx2MNNNet / tflite2MNNNet"]
        NetT["MNN::NetT (In-Memory IR)"]
    end

    subgraph "Graph Optimization"
        RunExtraPass["RunExtraPass()<br/>Framework-specific fusions"]
        TemplateMerge["TemplateMerge::onExecute()<br/>General pattern matching"]
        PostTreat["postTreat()<br/>Quantization & Formatting"]
    end

    subgraph "Serialization"
        FBBuilder["flatbuffers::FlatBufferBuilder"]
        MNNFile[".mnn File"]
    end

    RawFile --> Parser
    Parser --> NetT
    NetT --> RunExtraPass
    RunExtraPass --> TemplateMerge
    TemplateMerge --> PostTreat
    PostTreat --> FBBuilder
    FBBuilder --> MNNFile
```

### Stage 1: Framework Parsing
Each framework parser populates an `MNN::NetT` object. 
- **ONNX**: `onnx2MNNNet` performs a topological sort [tools/converter/source/onnx/onnxOpConverter.cpp:26-85]() and iterates through ONNX nodes, calling framework-specific `onnxOpConverter` implementations [tools/converter/source/onnx/onnxConverter.cpp:125-165]().
- **TFLite**: `tflite2MNNNet` parses TFLite subgraphs [tools/converter/source/tflite/liteConverter.cpp:188-193](), converting constants [tools/converter/source/tflite/liteConverter.cpp:72-110]() and mapping operators to MNN equivalents.

### Stage 2: Graph Optimization (PostConverter)
The `PostConverter` logic [tools/converter/source/optimizer/PostConverter.cpp:144-170]() runs a series of "Passes":
1.  **Extra Pass**: Handles framework-specific complex ops (e.g., `TFExtra`, `OnnxExtra`, `TFliteExtra`) [tools/converter/source/optimizer/PostConverter.cpp:172-200]().
2.  **Template Merge**: Uses `TemplateMerge` to find and replace sub-graphs with fused MNN operators [tools/converter/source/optimizer/TemplateMerge.cpp:119-172]().
3.  **SubGraph Handling**: `CompleteSubGraph` recursively optimizes nested control flow or sub-networks [tools/converter/source/optimizer/PostConverter.cpp:49-131]().

### Stage 3: Post-Treatment and Weight Handling
`postTreat()` [tools/converter/source/common/writeFb.cpp:90-176]() prepares the model for final storage:
- **Quantization**: Applies weight quantization if `weightQuantBits > 0` via `WeightQuantAndCoding()` [tools/converter/source/common/writeFb.cpp:41]().
- **External Weights**: If the model exceeds 2GB (checked via `_largeModel`) or `saveExternalData` is set, weights are moved to a `.weight` file [tools/converter/source/common/writeFb.cpp:70-89](), [tools/converter/source/common/writeFb.cpp:109-121]().

**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:144-200](), [tools/converter/source/common/writeFb.cpp:90-176](), [tools/converter/source/optimizer/TemplateMerge.cpp:119-172]()

## Implementation Detail: Framework Parsers

### ONNX Parsing
The ONNX parser uses an `OnnxScope` to manage tensor naming and constant lookup [tools/converter/source/onnx/onnxConverter.cpp:58-63]().
- `onnxOpConverterSuit::search()`: Dispatches specific converters for ONNX types [tools/converter/source/onnx/onnxOpConverter.cpp:170-177]().
- If an operator is not natively supported, it is encapsulated as an `OpType_Extra` with an "ONNX" engine attribute [tools/converter/source/onnx/onnxOpConverter.cpp:87-95]().

### TFLite Parsing
TFLite conversion involves mapping TFLite `BuiltinOperator` types to MNN ops.
- `liteOpConverter`: Base class for TFLite op conversion [tools/converter/source/tflite/liteConverter.cpp:17]().
- `BinaryTflite`: Maps TFLite binary ops (POW, MAX, etc.) to an `Extra` op with a "Tflite" engine [tools/converter/source/tflite/BinaryTflite.cpp:23-66](). These are later transformed during the optimization stage [tools/converter/source/optimizer/tflitextra/BinaryActivation.cpp:18-124]().

**Sources:** [tools/converter/source/onnx/onnxConverter.cpp:24-177](), [tools/converter/source/tflite/liteConverter.cpp:188-204](), [tools/converter/source/tflite/BinaryTflite.cpp:23-66]()

## Utility Features

### Model Info Dump
The tool can inspect existing `.mnn` models using `dumpModelInfo()` [tools/converter/source/common/cli.cpp:99-140](). It loads the model as an `Express::Module` and prints:
- Input/Output names and shapes [tools/converter/source/common/cli.cpp:110-126]().
- Data types (float, int8, etc.) [tools/converter/source/common/cli.cpp:49-85]().
- Model version and metadata [tools/converter/source/common/cli.cpp:127-138]().

### FlatBuffer Serialization
MNNConvert handles the serialization of the `NetT` IR into binary format.
- `writeFb()`: Merges metadata and serializes the net [tools/converter/source/common/writeFb.cpp:177-205]().
- Supports bi-directional conversion between binary FlatBuffers and JSON via `mnn2json` [tools/converter/source/common/cli.cpp:693-700]().

**Sources:** [tools/converter/source/common/cli.cpp:49-140](), [tools/converter/source/common/writeFb.cpp:177-205]()

## Summary of Optimization Passes

The optimization pipeline utilizes the `Program` class to convert `NetT` into a functional graph of `VARP` and `EXPRP` entities for transformation [tools/converter/source/optimizer/Program.cpp:100-159]().

| Pass Name | Description | Source |
| :--- | :--- | :--- |
| `TFExtra` / `OnnxExtra` | Framework-specific op decomposition | [tools/converter/source/optimizer/PostConverter.cpp:181-193]() |
| `TemplateMerge` | Pattern-based fusion (e.g., Conv+Batchnorm+ReLU) | [tools/converter/source/optimizer/TemplateMerge.cpp:119]() |
| `TFConvolutionMerge` | Fuses TensorFlow convolution patterns into MNN Conv ops | [tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp:48-120]() |
| `ReIndexTensor` | Optimizes tensor indexing to remove unused indices | [tools/converter/source/optimizer/postconvert/ReIndexTensor.cpp]() |

**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:144-200](), [tools/converter/source/optimizer/TemplateMerge.cpp:119-172](), [tools/converter/source/optimizer/Program.cpp:100-159]()

---

# Page: Graph Optimization Pipeline

# Graph Optimization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/MNN/MNNDefine.h](include/MNN/MNNDefine.h)
- [pymnn/pip_package/MNN/tools/mnnconvert.py](pymnn/pip_package/MNN/tools/mnnconvert.py)
- [pymnn/pip_package/setup.py](pymnn/pip_package/setup.py)
- [pymnn/src/MNN.cc](pymnn/src/MNN.cc)
- [pymnn/src/MNNTools.cc](pymnn/src/MNNTools.cc)
- [pymnn/src/nn.h](pymnn/src/nn.h)
- [pymnn/src/util.h](pymnn/src/util.h)
- [schema/default/Type.fbs](schema/default/Type.fbs)
- [source/backend/cpu/CPURandomUniform.cpp](source/backend/cpu/CPURandomUniform.cpp)
- [source/core/Macro.h](source/core/Macro.h)
- [source/geometry/GeometryConv3D.cpp](source/geometry/GeometryConv3D.cpp)
- [source/geometry/GeometryCrop.cpp](source/geometry/GeometryCrop.cpp)
- [source/geometry/GeometryStridedSlice.cpp](source/geometry/GeometryStridedSlice.cpp)
- [source/shape/ShapeConvTranspose3D.cpp](source/shape/ShapeConvTranspose3D.cpp)
- [source/shape/ShapeMoments.cpp](source/shape/ShapeMoments.cpp)
- [source/shape/ShapeSliceTf.cpp](source/shape/ShapeSliceTf.cpp)
- [source/shape/ShapeSpaceToBatchND.cpp](source/shape/ShapeSpaceToBatchND.cpp)
- [source/shape/ShapeSpaceToDepth.cpp](source/shape/ShapeSpaceToDepth.cpp)
- [source/shape/ShapeSqueeze.cpp](source/shape/ShapeSqueeze.cpp)
- [source/shape/ShapeStridedSlice.cpp](source/shape/ShapeStridedSlice.cpp)
- [source/shape/ShapeTopKV2.cpp](source/shape/ShapeTopKV2.cpp)
- [source/shape/ShapeTranspose.cpp](source/shape/ShapeTranspose.cpp)
- [tools/converter/include/config.hpp](tools/converter/include/config.hpp)
- [tools/converter/source/caffe/BatchNormalScale.cpp](tools/converter/source/caffe/BatchNormalScale.cpp)
- [tools/converter/source/caffe/InnerProduct.cpp](tools/converter/source/caffe/InnerProduct.cpp)
- [tools/converter/source/common/cli.cpp](tools/converter/source/common/cli.cpp)
- [tools/converter/source/onnx/RangeOnnx.cpp](tools/converter/source/onnx/RangeOnnx.cpp)
- [tools/converter/source/optimizer/PostConverter.cpp](tools/converter/source/optimizer/PostConverter.cpp)
- [tools/converter/source/optimizer/PostTreatUtils.cpp](tools/converter/source/optimizer/PostTreatUtils.cpp)
- [tools/converter/source/optimizer/Program.cpp](tools/converter/source/optimizer/Program.cpp)
- [tools/converter/source/optimizer/Program.hpp](tools/converter/source/optimizer/Program.hpp)
- [tools/converter/source/optimizer/TemplateMerge.cpp](tools/converter/source/optimizer/TemplateMerge.cpp)
- [tools/converter/source/optimizer/TemplateMerge.hpp](tools/converter/source/optimizer/TemplateMerge.hpp)
- [tools/converter/source/optimizer/caffeextra/CaffeExtraManager.cpp](tools/converter/source/optimizer/caffeextra/CaffeExtraManager.cpp)
- [tools/converter/source/optimizer/caffeextra/CaffeExtraManager.hpp](tools/converter/source/optimizer/caffeextra/CaffeExtraManager.hpp)
- [tools/converter/source/optimizer/merge/TensorConverterMerge.cpp](tools/converter/source/optimizer/merge/TensorConverterMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxBatchNormMerge.cpp](tools/converter/source/optimizer/onnxextra/OnnxBatchNormMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxConstantOfShape.cpp](tools/converter/source/optimizer/onnxextra/OnnxConstantOfShape.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxConvolutionMerge.cpp](tools/converter/source/optimizer/onnxextra/OnnxConvolutionMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxLogSoftmax.cpp](tools/converter/source/optimizer/onnxextra/OnnxLogSoftmax.cpp)
- [tools/converter/source/optimizer/postconvert/MergeBNToConvolution.cpp](tools/converter/source/optimizer/postconvert/MergeBNToConvolution.cpp)
- [tools/converter/source/optimizer/postconvert/MergeScaleToConvolution.cpp](tools/converter/source/optimizer/postconvert/MergeScaleToConvolution.cpp)
- [tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp](tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp)
- [tools/converter/source/optimizer/tfextra/TFExtraManager.cpp](tools/converter/source/optimizer/tfextra/TFExtraManager.cpp)
- [tools/converter/source/optimizer/tflitextra/FullConnect.cpp](tools/converter/source/optimizer/tflitextra/FullConnect.cpp)
- [tools/converter/source/optimizer/tflitextra/TFliteExtraManager.cpp](tools/converter/source/optimizer/tflitextra/TFliteExtraManager.cpp)
- [tools/converter/source/optimizer/tflitextra/TFliteExtraManager.hpp](tools/converter/source/optimizer/tflitextra/TFliteExtraManager.hpp)
- [tools/converter/source/tflite/PackTflite.cpp](tools/converter/source/tflite/PackTflite.cpp)
- [tools/converter/source/tflite/PadTflite.cpp](tools/converter/source/tflite/PadTflite.cpp)

</details>



The Graph Optimization Pipeline is MNN's multi-stage graph transformation system that converts model graphs from external frameworks (TensorFlow, ONNX, Caffe, TorchScript, TFLite) into optimized MNN representations. This pipeline performs operator fusion, layout transformations, constant folding, and framework-specific optimizations to reduce model size and improve inference performance.

For model conversion workflows, see [MNNConvert Tool](#5.1). For quantization-specific optimizations, see [Quantization Techniques](#5.3).

---

## Pipeline Architecture

The optimization pipeline operates in three distinct stages on the intermediate `MNN::NetT` (FlatBuffer intermediate representation):

### Optimization Flow Diagram
Title: MNN Optimization Pipeline Stages
```mermaid
graph TB
    Input["NetT from Parser<br/>(framework-specific IR)"]
    
    Stage1["Stage 1: RunNetPass<br/>Basic Cleanup & Normalization"]
    Stage2["Stage 2: RunExtraPass<br/>Framework-Specific Patterns"]
    Stage3["Stage 3: TemplateMerge<br/>5 Priority Levels"]
    Stage4["Stage 4: Post-Merge Passes<br/>Layout & Final Cleanup"]
    
    Output["Optimized NetT"]
    
    Input --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Output
    
    Stage1 -.-> RunNetPass["RunNetPass()<br/>RemoveInplace<br/>FuseDupOp<br/>RemoveDropout"]
    
    Stage2 -.-> Program["Program::create()<br/>Convert to Express VARP"]
    Stage2 -.-> ExtraPass["Framework-specific:<br/>TFExtra / OnnxExtra<br/>CaffeExtra / TorchExtra"]
    
    Stage3 -.-> Priority["PASS_PRIORITY_FRONT<br/>PASS_PRIORITY_HIGH<br/>PASS_PRIORITY_MIDDLE<br/>PASS_PRIORITY_LOW<br/>PASS_PRIORITY_FINAL"]
    
    Stage4 -.-> FormatConv["AddTensorFormatConverter<br/>TransformGroupConvolution<br/>ReIndexTensor"]
```
**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:265-396]()

The core orchestration function `optimizeNetImpl` (internal to `PostConverter`) controls the entire pipeline:

| Stage | Function | Purpose | Input/Output |
|-------|----------|---------|--------------|
| 1 | `RunNetPass` | Basic graph cleanup | `NetT` → `NetT` |
| 2 | `RunExtraPass` | Framework-specific patterns | `NetT` → `NetT` + Express |
| 3 | `RunMergePass` | Iterative pattern matching (5x) | Express → `NetT` |
| 4 | Final passes | Layout conversion, reindexing | `NetT` → `NetT` |

**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:265-397]()

---

## Stage 1: RunNetPass - Basic Cleanup

The initial stage applies simple graph transformations directly on `NetT` without constructing the Express IR. These passes normalize the graph for subsequent optimization.

Title: Stage 1 Sequential Passes
```mermaid
graph LR
    NetT_In["NetT Input"]
    
    subgraph "Sequential Passes"
        Pass1["RemoveInplace<br/>Separate tensors for<br/>in-place operations"]
        Pass2["RemoveUnusefulOp<br/>NoOp, Identity, Seq2Out"]
        Pass3["RemoveDropout<br/>(skip if forTraining=true)"]
        Pass4["FuseDupOp<br/>Merge duplicate operators"]
        Pass5["RemoveInvalidCast<br/>Cast(float->float)"]
        Pass6["TransformInnerProduct<br/>FC → Convolution"]
        Pass7["TransformIm2Seq<br/>Im2Seq → Reshape"]
        Pass8["MoveUnaryOpBeforeReshape<br/>Reshape-Unary → Unary-Reshape"]
    end
    
    NetT_Out["NetT Output"]
    
    NetT_In --> Pass1 --> Pass2 --> Pass3 --> Pass4 --> Pass5 --> Pass6 --> Pass7 --> Pass8 --> NetT_Out
```
**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:281-321]()

The `RunNetPass` function iterates through a list of pass names and applies each registered `PostConverter`:

```cpp
void RunNetPass(const std::vector<std::string>& passes, std::unique_ptr<MNN::NetT>& originNet) {
    auto config = Global<modelConfig>::Get();
    bool dumpPass = config != nullptr && config->dumpPass;
    for (auto pass : passes) {
        auto convert = PostConverter::get(pass);
        if (nullptr == convert) {
            LOG(INFO) << "Can't find pass of " << pass << "\n";
            continue;
        }
        bool valid = convert->onExecute(originNet);
        // ... verbose logging ...
    }
}
```
**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:144-169]()

---

## Stage 2: RunExtraPass - Framework-Specific Optimization

The `RunExtraPass` converts `NetT` to the Express IR (`Program` with `VARP` variables) and applies framework-specific pattern matching using `TemplateMerge`.

Title: Framework-Specific Transformation Dispatch
```mermaid
graph TB
    NetT_In["NetT from Stage 1"]
    
    Program["Program::create()<br/>Convert NetT → Express IR"]
    
    subgraph "Framework Dispatch"
        TF["TFExtra<br/>TensorFlow patterns"]
        ONNX["OnnxExtra<br/>ONNX patterns"]
        Caffe["CaffeExtra<br/>Caffe patterns"]
        Torch["TorchExtra<br/>PyTorch patterns"]
        TFLite["TFliteExtra<br/>TFLite patterns"]
    end
    
    Merge["TemplateMerge::getInstance(pass)<br/>Apply registered patterns"]
    
    Save["Program::save()<br/>Express → NetT"]
    
    NetT_Out["NetT Output"]
    
    NetT_In --> Program
    Program --> TF
    Program --> ONNX
    Program --> Caffe
    Program --> Torch
    Program --> TFLite
    
    TF --> Merge
    ONNX --> Merge
    Caffe --> Merge
    Torch --> Merge
    TFLite --> Merge
    
    Merge --> Save
    Save --> NetT_Out
```
**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:172-219]()

Framework-specific passes handle unique patterns:

| Framework | Pass Name | Example Transformations |
|-----------|-----------|------------------------|
| TensorFlow | `TFExtra` | `ConvolutionTransform`, `ConvolutionDepthwiseTransform` [tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp:48-120]() |
| ONNX | `OnnxExtra` | `OnnxConvolutionTransform` (3D support), `OnnxBatchNormMerge` [tools/converter/source/optimizer/onnxextra/OnnxConvolutionMerge.cpp:135-198]() |
| Caffe | `CaffeExtra` | Caffe-specific layer optimizations [tools/converter/source/optimizer/caffeextra/CaffeExtraManager.cpp:10-15]() |
| TFLite | `TFliteExtra` | `FullConnect` fusion, `PadTflite` patterns [tools/converter/source/optimizer/tflitextra/TFliteExtraManager.cpp:10-15]() |

The framework is auto-detected from `NetT::sourceType`:

```cpp
// From PostConverter.cpp:182-200
switch (originNet->sourceType) {
    case MNN::NetSource_TENSORFLOW:
        pass = "TFExtra";
        break;
    case MNN::NetSource_ONNX:
        pass = "OnnxExtra";
        break;
    // ... other frameworks
}
auto& merge = MNN::Express::TemplateMerge::getInstance(pass);
merge.onExecute(program->outputs(), PASS_PRIORITY_HIGH, updateVars, boundary);
```
**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:182-219]()

---

## Stage 3: TemplateMerge - Iterative Pattern Matching

`TemplateMerge` is the core optimization engine that applies graph transformation patterns across **5 priority levels** (FRONT, HIGH, MIDDLE, LOW, FINAL). Each priority level runs multiple iterations until convergence.

Title: TemplateMerge Priority Levels
```mermaid
graph TB
    Input["Express IR<br/>(VARP graph)"]
    
    subgraph "Priority Levels (Sequential)"
        Front["PASS_PRIORITY_FRONT<br/>Early structural transforms"]
        High["PASS_PRIORITY_HIGH<br/>Operator fusion"]
        Middle["PASS_PRIORITY_MIDDLE<br/>BatchNorm merging<br/>Relu fusion"]
        Low["PASS_PRIORITY_LOW<br/>Format conversion"]
        Final["PASS_PRIORITY_FINAL<br/>Cleanup passes"]
    end
    
    Output["Optimized Express IR"]
    
    Input --> Front --> High --> Middle --> Low --> Final --> Output
    
    Front -.-> FrontLoop["Iterate until<br/>no changes"]
    High -.-> HighLoop["Iterate until<br/>no changes"]
    Middle -.-> MidLoop["Iterate until<br/>no changes"]
    Low -.-> LowLoop["Iterate until<br/>no changes"]
    Final -.-> FinalLoop["Iterate until<br/>no changes"]
```
**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:221-263](), [tools/converter/source/optimizer/TemplateMerge.cpp:119-172]()

### Priority Level Execution

The `TemplateMerge::onExecute` method processes expressions in execution order, applying registered patterns:

```cpp
// From TemplateMerge.cpp:119-172
bool TemplateMerge::onExecute(const std::vector<VARP>& outputs, PassPriority priority, std::map<std::string, VARP>& updateVars, const std::vector<VARP>& boundary) {
    do {
        hasChange = false;
        for (const auto& pass_name : mPriorities.at(priority)) {
            auto& pass = mTemplates.at(pass_name);
            auto execute = splitInBoundary(Variable::getExecuteOrder(outputs), boundary);
            for (int i=0; i<execute.size(); ++i) {
                auto var = execute[i];
                if (pass(var)) {
                    hasChange = true;
                    // ... boundary check logic ...
                }
            }
        }
    } while (hasChange);
    return true;
}
```
**Sources:** [tools/converter/source/optimizer/TemplateMerge.cpp:119-172]()

### Boundary Constraints

The `crossBoundary` check prevents optimizations from propagating across control flow boundaries (If/While subgraphs). This ensures correctness when optimizing models with control flow.

Title: crossBoundary Logic Space
```mermaid
graph LR
    subgraph "Main Graph"
        A["Op A"]
        B["Op B"]
    end
    
    subgraph "While Subgraph (Boundary)"
        C["Op C"]
        D["Op D"]
    end
    
    A --> B
    B -.->|"boundary input"| C
    C --> D
    D -.->|"boundary output"| A
    
    Note["crossBoundary() prevents<br/>merging A-B if it would<br/>affect subgraph boundary"]
```
**Sources:** [tools/converter/source/optimizer/TemplateMerge.cpp:31-107]()

The `crossBoundary` function performs bidirectional graph traversal from both the original expression and the optimized expression, checking if the transformation would affect operations inside subgraph boundaries.

---

## Stage 4: Post-Merge Passes

After TemplateMerge completes all priority levels, final cleanup passes execute.

### Operator Merging Passes (MIDDLE priority)

These passes run between `PASS_PRIORITY_HIGH` and `PASS_PRIORITY_LOW`:

Title: Merging Sequence for Convolution
```mermaid
graph LR
    subgraph "Merging Sequence"
        BN["TransformBatchNormal<br/>BN → Scale<br/>(inference mode)"]
        MergeBN["MergeBNToConvolution<br/>Conv + BN → Conv"]
        MergeScale["MergeScaleToConvolution<br/>Conv + Scale → Conv"]
        MergeRelu["MergeReluToConvolution<br/>Conv + Relu → Conv(fused)"]
        MergeRelu6["MergeRelu6ToConvolution<br/>Conv + Relu6 → Conv(fused)"]
    end
    
    BN --> MergeBN --> MergeScale --> MergeRelu --> MergeRelu6
```
**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:335-371]()

### Layout Conversion (LOW priority)

The `AddTensorFormatConverter` pass inserts `ConvertTensor` operators to handle layout transitions between NCHW, NHWC, and NC4HW4.

Title: AddTensorFormatConverter Internal Logic
```mermaid
graph TB
    subgraph "Format Determination"
        Input["Analyze operators<br/>and their format<br/>requirements"]
        
        Compute["_computeTensorFormat()<br/>Propagate formats through graph"]
        
        Types["Format Categories:<br/>NC4HW4_SINGLE (Conv, Pool)<br/>NC4HW4_FULL (all NC4HW4)<br/>COMPABILIT_FULL (Concat, Slice)<br/>ORIGIN (default)"]
    end
    
    subgraph "Converter Insertion"
        Insert["Insert ConvertTensor<br/>where formats mismatch"]
        
        Example["Conv(NC4HW4) → Reshape(NCHW)<br/>becomes:<br/>Conv(NC4HW4) → Convert → Reshape(NCHW)"]
    end
    
    Input --> Compute
    Compute --> Types
    Types --> Insert
    Insert --> Example
```
**Sources:** [tools/converter/source/optimizer/postconvert/AddTensorFormatConverter.cpp:317-530]() (Reference only, logic described in [tools/converter/source/optimizer/PostConverter.cpp:373]())

### Final Cleanup

Title: Final Post-Conversion Passes
```mermaid
graph LR
    Remove["RemoveCopy<br/>Eliminate Copy ops"]
    Transform["TransformGroupConvolution<br/>GroupConv → Slice+Conv+Concat"]
    Reindex["ReIndexTensor<br/>Compact tensor indices"]
    Alias["ReIndexOnnxIfAlias<br/>Fix ONNX If/Loop aliases"]
    
    Remove --> Transform --> Reindex --> Alias
```
**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:375-394]()

---

## Configuration and Control

The optimization pipeline respects several `modelConfig` flags defined in `config.hpp` [tools/converter/include/config.hpp:15-82]():

| Flag | Effect | Default |
|------|--------|---------|
| `optimizeLevel` | 0=skip, 1=safe, 2=aggressive | 1 |
| `forTraining` | Preserve BatchNorm, Dropout | false |
| `keepInputFormat` | Preserve input tensor layout | true |
| `transformerFuse` | Enable attention fusion | false |
| `dumpPass` | Verbose output per pass | false |
| `convertMatmulToConv` | MatMul → Conv1x1 | true |
| `groupConvNative` | Keep native group conv | false |

**Sources:** [tools/converter/include/config.hpp:15-82]()

### Subgraph Optimization

Models with control flow (If, While) contain nested subgraphs. The pipeline recursively optimizes each subgraph using `CompleteSubGraph` [tools/converter/source/optimizer/PostConverter.cpp:49-131]().

Title: Subgraph Optimization Flow
```mermaid
graph TB
    Main["Main Graph Optimization"]
    
    Detect["Detect If/While ops<br/>with SubGraphProtoT"]
    
    Extract["Extract subgraph<br/>into separate NetT"]
    
    Optimize["RunOptimize()<br/>on subgraph NetT"]
    
    Replace["Replace nodes in<br/>SubGraphProtoT"]
    
    Main --> Detect
    Detect --> Extract
    Extract --> Optimize
    Optimize --> Replace
    Replace --> Main
```
**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:49-131]()

---

## Summary

The Graph Optimization Pipeline transforms external model formats into optimized MNN representations through four sequential stages. It uses `NetT` (FlatBuffer IR) for simple passes and Express IR (`VARP` graphs) for complex pattern matching via `TemplateMerge`. The system supports control flow through recursive subgraph optimization and maintains correctness via `crossBoundary` checks.

**Sources:** [tools/converter/source/optimizer/PostConverter.cpp:265-397](), [tools/converter/source/optimizer/TemplateMerge.cpp:1-203](), [tools/converter/source/common/cli.cpp:142-200]()

---

# Page: Quantization Techniques

# Quantization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/stale.yml](.github/stale.yml)
- [schema/current/CaffeOp_generated.h](schema/current/CaffeOp_generated.h)
- [schema/current/MNN_generated.h](schema/current/MNN_generated.h)
- [schema/current/TFQuantizeOp_generated.h](schema/current/TFQuantizeOp_generated.h)
- [schema/current/Tensor_generated.h](schema/current/Tensor_generated.h)
- [schema/current/TensorflowOp_generated.h](schema/current/TensorflowOp_generated.h)
- [schema/current/Type_generated.h](schema/current/Type_generated.h)
- [schema/current/UserDefine_generated.h](schema/current/UserDefine_generated.h)
- [schema/default/CaffeOp.fbs](schema/default/CaffeOp.fbs)
- [schema/default/MNN.fbs](schema/default/MNN.fbs)
- [schema/default/UserDefine.fbs](schema/default/UserDefine.fbs)
- [source/backend/cpu/CPUEltwise.cpp](source/backend/cpu/CPUEltwise.cpp)
- [source/core/IDSTEncoder.hpp](source/core/IDSTEncoder.hpp)
- [test/CommonOpCreator.hpp](test/CommonOpCreator.hpp)
- [tools/converter/source/common/RemoveParams.cpp](tools/converter/source/common/RemoveParams.cpp)
- [tools/converter/source/common/WeightQuantAndCoding.cpp](tools/converter/source/common/WeightQuantAndCoding.cpp)
- [tools/converter/source/onnx/ROIAlignOnnx.cpp](tools/converter/source/onnx/ROIAlignOnnx.cpp)
- [tools/converter/source/optimizer/postconvert/SplitBlockQuantConvolution.cpp](tools/converter/source/optimizer/postconvert/SplitBlockQuantConvolution.cpp)
- [tools/quantization/CMakeLists.txt](tools/quantization/CMakeLists.txt)
- [tools/quantization/Helper.cpp](tools/quantization/Helper.cpp)
- [tools/quantization/Helper.hpp](tools/quantization/Helper.hpp)
- [tools/quantization/TensorStatistic.cpp](tools/quantization/TensorStatistic.cpp)
- [tools/quantization/TensorStatistic.hpp](tools/quantization/TensorStatistic.hpp)
- [tools/quantization/calibration.cpp](tools/quantization/calibration.cpp)
- [tools/quantization/calibration.hpp](tools/quantization/calibration.hpp)
- [tools/quantization/logkit.h](tools/quantization/logkit.h)
- [tools/quantization/quantizeWeight.cpp](tools/quantization/quantizeWeight.cpp)
- [tools/quantization/quantizeWeight.hpp](tools/quantization/quantizeWeight.hpp)
- [tools/quantization/quantized.cpp](tools/quantization/quantized.cpp)
- [tools/script/analyzeQuantErrors.py](tools/script/analyzeQuantErrors.py)
- [tools/train/CMakeLists.txt](tools/train/CMakeLists.txt)

</details>



This document covers MNN's quantization capabilities for reducing model size and improving inference performance. Quantization converts floating-point weights and activations to lower-precision integer representations (int2, int4, int8). This page focuses on offline weight quantization during model conversion, runtime dynamic quantization, calibration methods, and low-memory execution modes.

For information about converting models with quantization options, see [MNNConvert Tool](). For LLM-specific quantization schemes like AWQ and HQQ, see [LLM Model Export Pipeline]().

---

## Overview

MNN supports multiple quantization strategies that trade precision for memory footprint and computational efficiency:

| Quantization Type | When Applied | Precision | Memory Reduction | Typical Use Case |
|-------------------|--------------|-----------|------------------|------------------|
| **Weight-only (int2/4/8)** | Model conversion | FP32 activations, int weights | 4x-16x | Storage-constrained deployment |
| **Dynamic quantization** | Runtime | FP32→int8 activations, int8 weights | 4x weights + runtime overhead | Balanced speed/accuracy |
| **Static quantization** | Calibration + runtime | int8 activations, int8 weights | 4x full model | Maximum performance |
| **Asymmetric quantization** | Model conversion | Signed/unsigned int | Better for asymmetric distributions | Vision models with ReLU |

### Quantization Pipeline Data Flow

The following diagram illustrates the relationship between offline tools like `Calibration` and the runtime execution entities.

```mermaid
graph TB
    subgraph "Offline_Quantization_(tools/quantization)"
        Calibration["Calibration_Class"]
        TensorStat["TensorStatistic"]
        QuantWeight["quantizeWeight.cpp"]
        NetT["MNN::NetT_(Flatbuffer_Object)"]
        
        Calibration -->|Collects| TensorStat
        TensorStat -->|"Computes_KL/ADMM"| Scales["Scales_&_Zero-Points"]
        QuantWeight -->|Writes| NetT
        Scales --> NetT
    end
    
    subgraph "Runtime_Logic"
        NetT -->|Load| Interpreter["MNN::Interpreter"]
        Interpreter -->|Session| ConvInt8["OpType_ConvInt8"]
        IDST["IDSTQuan_Table"]
    end
    
    NetT -->|Contains| IDST
    IDST -->|Configures| ConvInt8
```

**Diagram: Quantization Pipeline Architecture**

Sources: [tools/quantization/calibration.hpp:39-121](), [tools/quantization/TensorStatistic.hpp:16-51](), [schema/default/CaffeOp.fbs:62-84]()

---

## Weight Quantization (Offline)

### Supported Bit-Widths and Algos

MNN supports weight quantization to int2, int4, and int8. The core logic for weight quantization is handled by the `quantizeWeight` module.

*   **Symmetric Quantization**: Maps range `[-max, max]` to `[-127, 127]`.
*   **Asymmetric Quantization**: Maps `[min, max]` to full integer range, requiring a zero-point.
*   **Quantization Algorithms**: MNN supports `DEFAULT`, `OVERFLOW_AWARE`, and `WINOGRAD_AWARE` algorithms defined in the schema [schema/default/CaffeOp.fbs:86-90]().

### IDST Parameter Storage
Quantized weights are stored in the `IDSTQuan` table within the MNN flatbuffer. This structure survives weight externalization (moving large weights to a separate file) while keeping metadata in the main model.

```cpp
// schema/default/CaffeOp.fbs:62-84
table IDSTQuan {
    buffer:[byte];       // Quantized weight data
    alpha:[float];        // Scales
    // 1->idstQuanInt8, 2->idstSparseQuan, 3->fp16, 4->weightInt8
    type:int;             
    quantScale:float;
    scaleIn:float;
    scaleOut:float;
    aMaxOrBits:int;
    readType:int;
    scaleStorage:ScaleStorageType = FP32;
}
```

Sources: [schema/default/CaffeOp.fbs:62-84](), [tools/quantization/quantizeWeight.hpp:14-25]()

---

## Calibration and Scale Computation

Calibration determines optimal quantization scales for activations by running the model on a representative dataset.

### Calibration Process
The `Calibration` class implements the following flow:
1.  **Range Collection**: Run the model to find the `max(abs(feature_maps))` via `_computeFeatureMapsRange` [tools/quantization/calibration.hpp:112-112]().
2.  **Distribution Collection**: Slice the range into bins (default 2048) and collect histograms via `_collectFeatureMapsDistribution` [tools/quantization/calibration.hpp:56-113]().
3.  **Threshold Search**: Use KL-Divergence or ADMM to find the optimal threshold that minimizes information loss [tools/quantization/calibration.hpp:114-116]().

### Tensor Statistics
The `TensorStatistic` class manages the distribution data for each tensor during calibration.

```mermaid
graph LR
    subgraph "TensorStatistic_Logic_(tools/quantization)"
        UpdateRange["updateRange()"]
        UpdateDist["updateDistribution()"]
        ComputeThresh["_computeThreshold()"]
        KL["_klDivergence()"]
    end
    
    UpdateRange -->|Sets_Bin_Interval| UpdateDist
    UpdateDist -->|Fills_Histogram| ComputeThresh
    ComputeThresh -->|Iterative_KL| KL
```

**Diagram: TensorStatistic Internal Logic**

Sources: [tools/quantization/TensorStatistic.cpp:19-34](), [tools/quantization/TensorStatistic.cpp:120-184](), [tools/quantization/calibration.hpp:81-83]()

---

## Dynamic Quantization (Runtime)

Dynamic quantization quantizes activations at runtime. This is highly effective for Large Language Models (LLMs) and is supported via specific OpTypes like `OpType_DynamicQuant` [schema/default/MNN.fbs:170-170]().

### Execution Flow
1.  **Activation Quantization**: The input tensor is scanned at runtime to find the dynamic range.
2.  **Scale Computation**: A scale is calculated to map the FP32 range to Int8.
3.  **Quantized GEMM**: The engine performs the core computation using integer kernels.
4.  **Dequantization**: The result is scaled back to FP32 using both the dynamic activation scale and the pre-stored weight scale.

Sources: [schema/default/MNN.fbs:170-204](), [schema/current/MNN_generated.h:269-269]()

---

## Low-Memory Execution Modes

MNN provides a low-memory mode where weights are kept in quantized form in memory and only dequantized into registers during computation.

### Weight Externalization
To reduce the memory footprint of the model file itself, MNN supports externalizing weights. The `_RebuildExternalOp` function in `calibration.cpp` handles loading these external weights during the quantization/calibration process [tools/quantization/calibration.cpp:62-72]().

```cpp
// tools/quantization/calibration.cpp:135-151
case OpParameter_Convolution2D:
{
    std::unique_ptr<Convolution2DT> param( origin->main_as_Convolution2D()->UnPack());
    if (param->quanParameter) {
        bool isPTQ = param->quanParameter->scaleIn != 0;
        if (isSparse || isPTQ) {
            external->offset(param->external[0]);
            // Read quantized buffer and alpha from external file
            external->read((char*)param->quanParameter->buffer.data(), param->external[1]);
            external->read((char*)param->quanParameter->alpha.data(), param->external[2]);
        }
    }
}
```

### Memory-Efficient Structures
*   **Sparse Quantization**: MNN supports sparse weights via `SparseCommon` and `IDSTQuan.index` [schema/default/CaffeOp.fbs:49-52, 78]().
*   **Weight-Only Modes**: Only weights are quantized (int4/int8), while activations stay FP32/FP16. This is triggered when `scaleIn` is 0 in the `IDSTQuan` parameter [tools/quantization/calibration.cpp:138-139]().

Sources: [tools/quantization/calibration.cpp:62-160](), [schema/default/CaffeOp.fbs:44-52]()

---

## Implementation Reference

### Key Classes and Functions

| Entity | Role | File |
| :--- | :--- | :--- |
| `Calibration` | Main controller for PTQ (Post Training Quantization) | [tools/quantization/calibration.hpp:39]() |
| `TensorStatistic` | Histogram collection and KL threshold calculation | [tools/quantization/TensorStatistic.hpp:36]() |
| `IDSTQuan` | Flatbuffer schema for quantized parameters | [schema/default/CaffeOp.fbs:62]() |
| `quant_main` | Entry point for the MNN quantization tool | [tools/quantization/calibration.cpp:122]() |
| `Helper::preprocessInput` | Image preprocessing for calibration datasets | [tools/quantization/Helper.cpp:140]() |

### Quantization Configuration Parameters
The quantization tool supports various methods for both weights and features:
*   **Feature Methods**: `EMA`, `KL`, `ADMM` [tools/quantization/Helper.cpp:29]().
*   **Weight Methods**: `MAX_ABS`, `ADMM` [tools/quantization/Helper.cpp:30]().

Sources: [tools/quantization/Helper.cpp:27-30](), [tools/quantization/calibration.cpp:122]()

---

# Page: LLM Model Export Pipeline

# LLM Model Export Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/exec/PoseNames.hpp](demo/exec/PoseNames.hpp)
- [demo/exec/README.md](demo/exec/README.md)
- [demo/exec/multiPose.cpp](demo/exec/multiPose.cpp)
- [docs/transformers/llm.md](docs/transformers/llm.md)
- [docs/transformers/tokenizer.md](docs/transformers/tokenizer.md)
- [pymnn/examples/MNNLlm/llm_example.py](pymnn/examples/MNNLlm/llm_example.py)
- [pymnn/pip_package/MNN/__init__.py](pymnn/pip_package/MNN/__init__.py)
- [pymnn/pip_package/MNN/llm/__init__.py](pymnn/pip_package/MNN/llm/__init__.py)
- [pymnn/src/llm.h](pymnn/src/llm.h)
- [pymnn/test/unit_test.py](pymnn/test/unit_test.py)
- [pymnn/update_mnn_wrapper_assets.sh](pymnn/update_mnn_wrapper_assets.sh)
- [tools/script/gen_unicode_data.py](tools/script/gen_unicode_data.py)
- [transformers/llm/.gitignore](transformers/llm/.gitignore)
- [transformers/llm/engine/CMakeLists.txt](transformers/llm/engine/CMakeLists.txt)
- [transformers/llm/engine/demo/apply_template.cpp](transformers/llm/engine/demo/apply_template.cpp)
- [transformers/llm/engine/demo/tokenizer_demo.cpp](transformers/llm/engine/demo/tokenizer_demo.cpp)
- [transformers/llm/engine/src/diskembedding.cpp](transformers/llm/engine/src/diskembedding.cpp)
- [transformers/llm/engine/src/diskembedding.hpp](transformers/llm/engine/src/diskembedding.hpp)
- [transformers/llm/engine/src/kvmeta.hpp](transformers/llm/engine/src/kvmeta.hpp)
- [transformers/llm/engine/src/sampler.cpp](transformers/llm/engine/src/sampler.cpp)
- [transformers/llm/engine/src/sampler.hpp](transformers/llm/engine/src/sampler.hpp)
- [transformers/llm/engine/src/tokenizer/jinja.hpp](transformers/llm/engine/src/tokenizer/jinja.hpp)
- [transformers/llm/export/llmexport.py](transformers/llm/export/llmexport.py)
- [transformers/llm/export/utils/audio.py](transformers/llm/export/utils/audio.py)
- [transformers/llm/export/utils/config.py](transformers/llm/export/utils/config.py)
- [transformers/llm/export/utils/hqq_quantizer.py](transformers/llm/export/utils/hqq_quantizer.py)
- [transformers/llm/export/utils/mnn_converter.py](transformers/llm/export/utils/mnn_converter.py)
- [transformers/llm/export/utils/model.py](transformers/llm/export/utils/model.py)
- [transformers/llm/export/utils/model_mapper.py](transformers/llm/export/utils/model_mapper.py)
- [transformers/llm/export/utils/omni_quantizer.py](transformers/llm/export/utils/omni_quantizer.py)
- [transformers/llm/export/utils/smooth_quantizer.py](transformers/llm/export/utils/smooth_quantizer.py)
- [transformers/llm/export/utils/tokenizer.py](transformers/llm/export/utils/tokenizer.py)
- [transformers/llm/export/utils/transformers.py](transformers/llm/export/utils/transformers.py)
- [transformers/llm/export/utils/vision.py](transformers/llm/export/utils/vision.py)

</details>



## Purpose and Scope

This page documents the LLM-specific model export pipeline in MNN, which transforms pretrained PyTorch large language models into optimized MNN format. The pipeline handles model architecture adaptation, weight quantization, multimodal component integration, and configuration file generation.

**Related Pages:**
- For general model conversion from other frameworks (TensorFlow, ONNX, Caffe), see [MNNConvert Tool](#5.1)
- For graph-level optimization passes, see [Graph Optimization Pipeline](#5.2)
- For general quantization techniques, see [Quantization Techniques](#5.3)
- For LLM runtime inference, see [LLM Engine Architecture](#7.1)

**Scope:** This page covers the export tooling specific to LLM models, including the `llmexport.py` script, architecture mapping system, quantization integration (AWQ, SmoothQuant, OmniQuant, HQQ), and multimodal support for vision/audio encoders.

---

## Export Pipeline Overview

The LLM export pipeline converts PyTorch models to MNN format through a multi-stage process involving architecture mapping, ONNX intermediate representation, weight quantization, and configuration generation.

### System Data Flow

The following diagram illustrates the flow from a Hugging Face PyTorch model to the final MNN artifacts used by the `Llm` engine.

```mermaid
graph TB
    PyTorch["PyTorch Model<br/>(Hugging Face format)"]
    LlmExporter["LlmExporter<br/>transformers/llm/export/llmexport.py"]
    
    subgraph "Model Loading & Mapping"
        LlmModel["LlmModel.from_pretrained()"]
        ModelMapper["ModelMapper<br/>Architecture Adaptation"]
        Tokenizer["LlmTokenizer<br/>Tokenizer Export"]
    end
    
    subgraph "Quantization (Optional)"
        AWQ["AwqQuantizer"]
        Smooth["SmoothQuantizer"]
        Omni["OmniQuantizer"]
    end
    
    subgraph "ONNX Export"
        UnloadParam["unload_param()<br/>Replace Linear with FakeLinear"]
        ExportOnnx["export_onnx()<br/>torch.onnx.export"]
        OnnxRebuilder["OnnxRebuilder<br/>Load actual weights"]
    end
    
    subgraph "MNN Conversion"
        MNNConverter["MNNConverter"]
        Onnx2Mnn["onnx2mnn()<br/>MNNConvert tool"]
        Mnn2Json["mnn2json()"]
        ApplyGPTQ["apply_gptq()"]
        ApplyLora["export_lora()"]
        Json2Mnn["json2mnn()"]
    end
    
    subgraph "Output Files"
        LlmMnn["llm.mnn"]
        LlmWeight["llm.mnn.weight"]
        Embed["embeddings_bf16.bin"]
        LlmConfig["llm_config.json"]
        RuntimeConfig["config.json"]
        Tokenize["tokenizer.mtok"]
    end
    
    PyTorch --> LlmExporter
    LlmExporter --> LlmModel
    LlmModel --> ModelMapper
    LlmExporter --> Tokenizer
    
    LlmExporter --> AWQ
    LlmExporter --> Smooth
    LlmExporter --> Omni
    
    LlmExporter --> UnloadParam
    UnloadParam --> ExportOnnx
    ExportOnnx --> OnnxRebuilder
    
    OnnxRebuilder --> MNNConverter
    MNNConverter --> Onnx2Mnn
    Onnx2Mnn --> Mnn2Json
    Mnn2Json --> ApplyGPTQ
    Mnn2Json --> ApplyLora
    ApplyGPTQ --> Json2Mnn
    ApplyLora --> Json2Mnn
    
    Json2Mnn --> LlmMnn
    Json2Mnn --> LlmWeight
    LlmExporter --> Embed
    LlmExporter --> LlmConfig
    LlmExporter --> RuntimeConfig
    Tokenizer --> Tokenize
```

**Sources:** [transformers/llm/export/llmexport.py:25-114](), [transformers/llm/export/utils/mnn_converter.py:17-158](), [docs/transformers/llm.md:150-173]()

---

## LlmExporter Class Architecture

The `LlmExporter` class orchestrates the entire export process. It inherits from `torch.nn.Module` to leverage PyTorch's export capabilities.

```mermaid
graph TB
    subgraph "LlmExporter Core Methods"
        Init["__init__(args)<br/>Initialize from args"]
        LoadModel["load_model(model_path)<br/>Load PyTorch model + tokenizer"]
        Response["response(query)<br/>Test inference"]
    end
    
    subgraph "Export Methods"
        ExportOnnx["export_onnx()<br/>Convert to ONNX"]
        ExportEmbed["export_embed()<br/>Export embeddings"]
        ExportConfig["export_config()<br/>Generate configs"]
        ExportMTP["export_mtp()<br/>Multi-token prediction"]
    end
    
    subgraph "Quantization Methods"
        AwqQuant["awq_quant()<br/>AWQ quantization"]
        OmniQuant["omni_quant()<br/>OmniQuant"]
    end
    
    subgraph "Weight Management"
        UnloadParam["unload_param()<br/>Replace Linear→FakeLinear"]
        OnnxLoadParam["onnx_load_param(onnx_path)<br/>Rebuild ONNX with weights"]
    end
    
    Init --> LoadModel
    LoadModel --> AwqQuant
    LoadModel --> OmniQuant
    AwqQuant --> UnloadParam
    OmniQuant --> UnloadParam
    UnloadParam --> ExportOnnx
    ExportOnnx --> OnnxLoadParam
    OnnxLoadParam --> ExportEmbed
    ExportEmbed --> ExportConfig
    ExportConfig --> ExportMTP
    
    Response -.tests.-> LoadModel
```

### Key Logic in LlmExporter
- **Initialization:** Sets up destination paths and quantization parameters based on `args` [transformers/llm/export/llmexport.py:34-52]().
- **Model Loading:** Uses `LlmModel.from_pretrained` to wrap the original Hugging Face model into a structure MNN understands [transformers/llm/export/llmexport.py:54-62]().
- **Jinja Templates:** Automatically extracts or simplifies chat templates for the `jinja.cpp` engine used in MNN's C++ runtime [transformers/llm/export/llmexport.py:97-119]().
- **Weight Unloading:** To handle large models on memory-constrained machines, it replaces `torch.nn.Linear` with `FakeLinear` during the initial ONNX export [transformers/llm/export/llmexport.py:306-334]().

**Sources:** [transformers/llm/export/llmexport.py:25-114](), [transformers/llm/export/utils/custom_op.py:11-30]()

---

## Model Architecture Mapping System

The `ModelMapper` class provides a unified interface to different LLM architectures by defining mapping rules that translate between architecture-specific naming conventions and a standardized format.

### Supported Architecture Families

MNN supports a wide range of architectures by mapping their internal PyTorch attribute names to a common schema [transformers/llm/export/utils/model_mapper.py:27-32]().

| Architecture Family | Examples | Key Mapping Feature |
|-----------|------|-------------|
| **Llama Family** | llama, qwen2, internlm, mobilellm | Uses `default_map` [transformers/llm/export/utils/model_mapper.py:34-39]() |
| **Baichuan** | baichuan-7b, 13b | Maps `W_pack` to QKV [transformers/llm/export/utils/model_mapper.py:41-46]() |
| **Qwen** | qwen-7b, qwen-14b | Maps `c_attn` and `c_proj` [transformers/llm/export/utils/model_mapper.py:105-131]() |
| **Gemma** | gemma-2, gemma-3, gemma-4 | Handles sliding window and dual RoPE [transformers/llm/export/utils/model.py:148-151]() |
| **MoE Models** | qwen3_moe, deepseek-v3 | Maps `gate` and `experts` for Mixture-of-Experts [transformers/llm/export/utils/model_mapper.py:168-191]() |
| **Omni Models** | qwen2_5_omni | Maps `visual`, `audio`, `talker`, and `token2wav` [transformers/llm/export/utils/model_mapper.py:79-103]() |

### Mapping Implementation Details

The mapping is applied at three levels:
1. **Config Level:** Translates hyperparameters like `num_attention_heads` or `rope_theta` [transformers/llm/export/utils/config.py:69-77]().
2. **Model Level:** Identifies the embedding layer, decoder blocks, and final norm [transformers/llm/export/utils/model.py:125-126]().
3. **Layer Level:** Maps specific projections within `Attention` and `MLP` modules [transformers/llm/export/utils/transformers.py:75-76]().

**Sources:** [transformers/llm/export/utils/model_mapper.py:4-747](), [transformers/llm/export/utils/model.py:12-126]()

---

## ONNX Export and Weight Rebuilding

MNN uses a two-step process to generate the model: first exporting a "skeleton" ONNX graph, then populating it with (potentially quantized) weights.

### Weight Unloading Strategy

The `unload_param` function replaces heavy `torch.nn.Linear` layers with `FakeLinear`. This allows `torch.onnx.export` to run without loading gigabytes of weights into the PyTorch computational graph [transformers/llm/export/llmexport.py:306-334]().

### MNNConverter Pipeline

The `MNNConverter` class manages the transition from ONNX to MNN and handles the binary weight file generation.

```mermaid
graph LR
    subgraph "MNNConverter::export()"
        Onnx2Mnn["onnx2mnn()<br/>Convert Graph"]
        Mnn2Json["mnn2json()<br/>Generate JSON"]
        Rebuild["rebuild()<br/>Quantize & Pack Weights"]
        Json2Mnn["json2mnn()<br/>Final MNN Model"]
    end
    
    Onnx["llm.onnx"] --> Onnx2Mnn
    Onnx2Mnn --> Mnn["llm.mnn (temp)"]
    Mnn --> Mnn2Json
    Mnn2Json --> Json["llm.json"]
    Json --> Rebuild
    Rebuild --> WeightFile["llm.mnn.weight"]
    Rebuild --> Json2Mnn
    Json2Mnn --> FinalMnn["llm.mnn"]
```

**Key Functionality:**
- **`onnx2mnn`:** Invokes the `MNNConvert` tool with flags like `--transformerFuse` to enable graph-level optimizations [transformers/llm/export/utils/mnn_converter.py:64-87]().
- **`rebuild`:** Iterates through the model's layers, quantizes the weights, and writes them to an external binary file [transformers/llm/export/utils/mnn_converter.py:157-160]().
- **External Data:** Weights are stored in `llm.mnn.weight` to support memory-mapping (`mmap`) during inference [transformers/llm/export/utils/mnn_converter.py:133-134]().

**Sources:** [transformers/llm/export/utils/mnn_converter.py:17-158](), [transformers/llm/export/utils/torch_utils.py]()

---

## Quantization Schemes

MNN supports several advanced quantization schemes to balance performance and accuracy.

### Quantization Comparison

| Scheme | Implementation Class | Primary Benefit |
|--------|----------------------|-----------------|
| **AWQ** | `AwqQuantizer` | Activation-aware; protects salient weights [transformers/llm/export/utils/awq_quantizer.py]() |
| **SmoothQuant** | `SmoothQuantizer` | Migrates difficulty from activations to weights [transformers/llm/export/utils/smooth_quantizer.py]() |
| **OmniQuant** | `OmniQuantizer` | Learnable quantization parameters [transformers/llm/export/utils/omni_quantizer.py]() |
| **HQQ** | `MNNConverter` flag | Fast, analytical quantization without calibration [transformers/llm/export/utils/mnn_converter.py:83-84]() |

### Weight Packing and Dequantization

Quantized weights are stored as `int4` or `int8`. At runtime, MNN's `DiskEmbedding` or CPU/GPU kernels dequantize these values using stored scales and zero points [transformers/llm/engine/src/diskembedding.cpp:16-32]().

- **Symmetric Quantization:** Uses only a scale factor [transformers/llm/engine/src/diskembedding.cpp:145-160]().
- **Asymmetric Quantization:** Uses both scale and zero point [transformers/llm/engine/src/diskembedding.cpp:130-144]().

**Sources:** [transformers/llm/engine/src/diskembedding.cpp:39-103](), [transformers/llm/export/utils/awq_quantizer.py:15-50]()

---

## Multimodal and Specialized Exports

MNN extends the LLM pipeline to support Vision-Language Models (VLM) and Audio models.

### Vision Encoder Export

The `Vision` class and its subclasses (e.g., `DeepSeekVL`, `InternVLVision`) handle the export of ViT/SigLip encoders [transformers/llm/export/utils/vision.py:12-58]().

- **Image Preprocessing:** Metadata like `image_mean` and `image_norm` are written to the LLM config [transformers/llm/export/utils/vision.py:60-68]().
- **Visual ONNX:** The vision tower is exported as a separate `visual.onnx` file with dynamic axes for image resolution [transformers/llm/export/utils/vision.py:113-123]().

### Omni Model Support

For models like `Qwen2.5-Omni`, the pipeline exports:
1. **Audio Encoder:** Processes raw audio features [transformers/llm/export/utils/audio.py]().
2. **Talker Module:** Generates speech tokens from text [transformers/llm/export/utils/model_mapper.py:97]().

**Sources:** [transformers/llm/export/utils/vision.py:12-123](), [transformers/llm/export/utils/model_mapper.py:79-103]()

---

## Configuration and Metadata Generation

The final step of the pipeline is generating JSON files that guide the `Llm` engine.

### LlmConfig and LLMExportConfig

MNN generates two primary configuration files:
1. **`llm_config.json`:** Contains architecture-specific parameters like `head_dim`, `rope_theta`, and `attention_type` [transformers/llm/export/utils/config.py:10-29]().
2. **`config.json`:** Contains runtime settings such as `backend_type`, `thread_num`, and sampling parameters like `topP` or `temperature` [docs/transformers/llm.md:77-94]().

### Tokenizer Export

The `LlmTokenizer` class extracts vocabulary and special tokens from the Hugging Face tokenizer [transformers/llm/export/utils/tokenizer.py:13-34](). It generates the `.mtok` binary file used by the C++ `Llm` engine [docs/transformers/llm.md:158]().

**Sources:** [transformers/llm/export/utils/config.py:10-122](), [transformers/llm/export/utils/tokenizer.py:5-62](), [docs/transformers/llm.md:150-173]()

---

# Page: Multimodal Model Export

# Multimodal Model Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/exec/PoseNames.hpp](demo/exec/PoseNames.hpp)
- [demo/exec/README.md](demo/exec/README.md)
- [demo/exec/multiPose.cpp](demo/exec/multiPose.cpp)
- [docs/transformers/diffusion.md](docs/transformers/diffusion.md)
- [project/android/build_64.sh](project/android/build_64.sh)
- [transformers/diffusion/README.md](transformers/diffusion/README.md)
- [transformers/diffusion/engine/CMakeLists.txt](transformers/diffusion/engine/CMakeLists.txt)
- [transformers/diffusion/engine/diffusion_demo.cpp](transformers/diffusion/engine/diffusion_demo.cpp)
- [transformers/diffusion/engine/diffusion_sd35_demo.cpp](transformers/diffusion/engine/diffusion_sd35_demo.cpp)
- [transformers/diffusion/engine/include/diffusion/diffusion.hpp](transformers/diffusion/engine/include/diffusion/diffusion.hpp)
- [transformers/diffusion/engine/include/diffusion/diffusion_sd35.hpp](transformers/diffusion/engine/include/diffusion/diffusion_sd35.hpp)
- [transformers/diffusion/engine/include/diffusion/sana_diffusion.hpp](transformers/diffusion/engine/include/diffusion/sana_diffusion.hpp)
- [transformers/diffusion/engine/include/diffusion/stable_diffusion.hpp](transformers/diffusion/engine/include/diffusion/stable_diffusion.hpp)
- [transformers/diffusion/engine/include/diffusion/wan_diffusion.hpp](transformers/diffusion/engine/include/diffusion/wan_diffusion.hpp)
- [transformers/diffusion/engine/sana_diffusion_demo.cpp](transformers/diffusion/engine/sana_diffusion_demo.cpp)
- [transformers/diffusion/engine/src/diffusion.cpp](transformers/diffusion/engine/src/diffusion.cpp)
- [transformers/diffusion/engine/src/diffusion_sd35.cpp](transformers/diffusion/engine/src/diffusion_sd35.cpp)
- [transformers/diffusion/engine/src/sana_diffusion.cpp](transformers/diffusion/engine/src/sana_diffusion.cpp)
- [transformers/diffusion/engine/src/stable_diffusion.cpp](transformers/diffusion/engine/src/stable_diffusion.cpp)
- [transformers/diffusion/engine/src/tokenizer.cpp](transformers/diffusion/engine/src/tokenizer.cpp)
- [transformers/diffusion/engine/src/tokenizer.hpp](transformers/diffusion/engine/src/tokenizer.hpp)
- [transformers/diffusion/engine/src/wan_diffusion.cpp](transformers/diffusion/engine/src/wan_diffusion.cpp)
- [transformers/diffusion/engine/wan_diffusion_demo.cpp](transformers/diffusion/engine/wan_diffusion_demo.cpp)
- [transformers/diffusion/export/onnx_export.py](transformers/diffusion/export/onnx_export.py)
- [transformers/diffusion/export/wan/wan_alignment.py](transformers/diffusion/export/wan/wan_alignment.py)
- [transformers/diffusion/export/wan/wan_convert_mnn.py](transformers/diffusion/export/wan/wan_convert_mnn.py)
- [transformers/diffusion/export/wan/wan_onnx_export.py](transformers/diffusion/export/wan/wan_onnx_export.py)
- [transformers/llm/engine/src/diskembedding.cpp](transformers/llm/engine/src/diskembedding.cpp)
- [transformers/llm/engine/src/diskembedding.hpp](transformers/llm/engine/src/diskembedding.hpp)
- [transformers/llm/engine/src/kvmeta.hpp](transformers/llm/engine/src/kvmeta.hpp)
- [transformers/llm/export/llmexport.py](transformers/llm/export/llmexport.py)
- [transformers/llm/export/utils/audio.py](transformers/llm/export/utils/audio.py)
- [transformers/llm/export/utils/config.py](transformers/llm/export/utils/config.py)
- [transformers/llm/export/utils/hqq_quantizer.py](transformers/llm/export/utils/hqq_quantizer.py)
- [transformers/llm/export/utils/mnn_converter.py](transformers/llm/export/utils/mnn_converter.py)
- [transformers/llm/export/utils/model.py](transformers/llm/export/utils/model.py)
- [transformers/llm/export/utils/model_mapper.py](transformers/llm/export/utils/model_mapper.py)
- [transformers/llm/export/utils/omni_quantizer.py](transformers/llm/export/utils/omni_quantizer.py)
- [transformers/llm/export/utils/smooth_quantizer.py](transformers/llm/export/utils/smooth_quantizer.py)
- [transformers/llm/export/utils/tokenizer.py](transformers/llm/export/utils/tokenizer.py)
- [transformers/llm/export/utils/transformers.py](transformers/llm/export/utils/transformers.py)
- [transformers/llm/export/utils/vision.py](transformers/llm/export/utils/vision.py)

</details>



This page documents the export process for multimodal LLM components—vision encoders, audio encoders, and text-to-speech (talker) modules. These components extend text-only language models to process images, audio, and generate speech output. It also covers the export of Diffusion models for image generation.

For the general LLM export pipeline (text-only models), see [LLM Model Export Pipeline](). For runtime usage of exported multimodal models, see [Multimodal Capabilities]().

---

## Overview

Multimodal LLM export involves three independent component types, each exported as separate ONNX/MNN models:

1. **Vision Encoders** - Process images into embeddings that inject into the LLM token stream.
2. **Audio Encoders** - Convert audio waveforms into embeddings.
3. **Talker (TTS)** - Generate speech from LLM hidden states.

The export pipeline detects these components in the source model architecture and exports each independently with appropriate quantization and optimization settings. Additionally, MNN supports exporting **Diffusion models** (Stable Diffusion, Sana, Wan) as a suite of models (Text Encoder, UNet/DiT/VAE).

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Source Model"
        HFModel["Hugging Face Model<br/>(e.g., Qwen2-VL, Qwen2-Audio)"]
        LangModel["Language Model<br/>blocks, embed, lm_head"]
        VisionTower["Vision Tower<br/>vision_model"]
        AudioTower["Audio Tower<br/>audio_tower"]
        TalkerModel["Talker Model<br/>talker, token2wav"]
    end
    
    subgraph "Export Detection"
        LlmExporter["LlmExporter<br/>llmexport.py"]
        ModelMapper["ModelMapper<br/>get_map()"]
        
        VisionCheck{"visual in<br/>model_map?"}
        AudioCheck{"audio in<br/>model_map?"}
        TalkerCheck{"talker in<br/>model_map?"}
    end
    
    subgraph "Component Export"
        VisionExport["Vision.export()<br/>vision.py"]
        AudioExport["Audio.export()<br/>audio.py"]
        TalkerExport["Talker.export()<br/>talker.py"]
        
        VisionONNX["visual.onnx"]
        AudioONNX["audio.onnx"]
        TalkerONNX["talker.onnx<br/>predit.onnx<br/>dit.onnx<br/>bigvgan.onnx"]
    end
    
    subgraph "Conversion & Config"
        MNNConverter["MNNConverter<br/>onnx2mnn()"]
        ConfigGen["Config Generation<br/>llm_config.json"]
        
        VisionMNN["visual.mnn"]
        AudioMNN["audio.mnn"]
        TalkerMNN["talker.mnn<br/>predit.mnn<br/>dit.mnn<br/>bigvgan.mnn"]
    end
    
    HFModel --> LlmExporter
    LlmExporter --> ModelMapper
    ModelMapper --> VisionCheck
    ModelMapper --> AudioCheck
    ModelMapper --> TalkerCheck
    
    VisionCheck -->|"Yes"| VisionExport
    AudioCheck -->|"Yes"| AudioExport
    TalkerCheck -->|"Yes"| TalkerExport
    
    VisionTower --> VisionExport
    AudioTower --> AudioExport
    TalkerModel --> TalkerExport
    
    VisionExport --> VisionONNX
    AudioExport --> AudioONNX
    TalkerExport --> TalkerONNX
    
    VisionONNX --> MNNConverter
    AudioONNX --> MNNConverter
    TalkerONNX --> MNNConverter
    
    MNNConverter --> VisionMNN
    MNNConverter --> AudioMNN
    MNNConverter --> TalkerMNN
    
    VisionExport --> ConfigGen
    AudioExport --> ConfigGen
    TalkerExport --> ConfigGen
    
    classDef source fill:#f9f9f9
    classDef export fill:#e1f5ff
    classDef convert fill:#fff4e1
    
    class HFModel,LangModel,VisionTower,AudioTower,TalkerModel source
    class LlmExporter,ModelMapper,VisionCheck,AudioCheck,TalkerCheck,VisionExport,AudioExport,TalkerExport export
    class MNNConverter,ConfigGen,VisionMNN,AudioMNN,TalkerMNN convert
```

**Multimodal Export Pipeline Flow**

Sources: [transformers/llm/export/llmexport.py:124-127](), [transformers/llm/export/llmexport.py:474-513](), [transformers/llm/export/utils/model.py:127-128]()

---

## Model Mapper Configuration

The `ModelMapper` class defines architecture-specific paths to multimodal components. Each supported model registers mappings for `'visual'`, `'audio'`, `'talker'`, and `'token2wav'` keys.

### Vision Model Mappings

```mermaid
graph LR
    subgraph "Model Types"
        DeepSeek["deepseek-vl"]
        Qwen2VL["qwen2_vl<br/>qwen2_5_vl"]
        Qwen3VL["qwen3_vl<br/>qwen3_vl_moe"]
        Gemma3["gemma3"]
        InternVL["internvl_chat"]
        MiniCPM["minicpmv"]
    end
    
    subgraph "Weight Paths"
        DeepSeekPath["model.visual:<br/>vision_model"]
        Qwen2Path["model.visual:<br/>model.visual"]
        Qwen3Path["model.visual:<br/>model.visual"]
        Gemma3Path["model.visual:<br/>vision_tower.vision_model<br/>multi_modal_projector"]
        InternVLPath["model.visual:<br/>vision_model<br/>mlp1, select_layer"]
        MiniCPMPath["model.visual:<br/>vpm<br/>resampler"]
    end
    
    subgraph "Vision Classes"
        DeepSeekCls["DeepSeekVL"]
        Qwen2Cls["Qwen2Vision"]
        Qwen3Cls["Qwen3Vision"]
        Gemma3Cls["Gemma3Vision"]
        InternVLCls["InternVLVision"]
        MiniCPMCls["MiniCPMVision"]
    end
    
    DeepSeek --> DeepSeekPath --> DeepSeekCls
    Qwen2VL --> Qwen2Path --> Qwen2Cls
    Qwen3VL --> Qwen3Path --> Qwen3Cls
    Gemma3 --> Gemma3Path --> Gemma3Cls
    InternVL --> InternVLPath --> InternVLCls
    MiniCPM --> MiniCPMPath --> MiniCPMCls
```

**Vision Model Architecture Mappings**

Sources: [transformers/llm/export/utils/model_mapper.py:47-77](), [transformers/llm/export/utils/model_mapper.py:318-350](), [transformers/llm/export/utils/model_mapper.py:557-613](), [transformers/llm/export/utils/model_mapper.py:675-694]()

---

## Vision Export

### Vision Base Class

The `Vision` base class in [transformers/llm/export/utils/vision.py:12-87]() defines the common interface for all visual encoders.

```mermaid
classDiagram
    class Vision {
        +torch.nn.Module visual
        +Embedding embed_
        +LlmTokenizer tokenizer
        +int quant_bit
        +int quant_block
        +bool transformer_fuse
        +bool group_conv_native
        +dict llm_config
        
        +load() void
        +export(onnx_path) str
        +forward(images) Tensor
        +embed(input_ids, images, videos) Tensor
        +str_to_ids(prompt) Tensor
        +deepstacks() Tensor
        +get_config() dict
    }
    
    class DeepSeekVL {
        +aligner
        +vision_model
        +image_size: 1024
        +forward(images) Tensor
    }
    
    class Qwen2Vision {
        +patch_embed
        +blocks: List~Decoder~
        +merger
        +rotary: VisionRotary
        +temporal_patch_size: 2
        +merge_size: 2
        +forward(flatten_patches, position_ids, attention_mask) Tensor
    }
    
    Vision <|-- DeepSeekVL
    Vision <|-- Qwen2Vision
```

**Vision Export Class Hierarchy**

Sources: [transformers/llm/export/utils/vision.py:12-87](), [transformers/llm/export/utils/vision.py:89-128](), [transformers/llm/export/utils/vision.py:255-514]()

### Supported Vision Models

| Model Family | Class | Features |
|--------------|-------|----------|
| DeepSeek-VL | `DeepSeekVL` | Aligner projection [transformers/llm/export/utils/vision.py:89-128]() |
| InternVL-Chat | `InternVLVision` | Pixel shuffle downsampling [transformers/llm/export/utils/vision.py:131-182]() |
| Qwen2-VL | `Qwen2Vision` | 3D RoPE, patch merging [transformers/llm/export/utils/vision.py:255-514]() |
| GLM-OCR | `GlmOcrVision` | Specialized OCR processing [transformers/llm/export/utils/vision.py:35-58]() |

Sources: [transformers/llm/export/utils/vision.py:35-58]()

---

## Audio Export

### Audio Processing Pipeline

Audio models like Qwen2-Audio convert waveforms to log-mel spectrograms before processing through a transformer-based encoder.

```mermaid
graph LR
    subgraph "Input Processing"
        Waveform["Audio Waveform<br/>16kHz sampling"]
        STFT["Short-Time Fourier Transform<br/>n_fft=400, hop_length=160"]
        MelFilter["Mel Filter Bank<br/>128 filters"]
    end
    
    subgraph "Audio Tower"
        Conv1["Conv1D Layer 1"]
        Conv2["Conv1D Layer 2"]
        Encoder["Transformer Blocks"]
    end
    
    Waveform --> STFT
    STFT --> MelFilter
    MelFilter --> Conv1
    Conv1 --> Conv2
    Conv2 --> Encoder
```

**Audio Processing Pipeline**

Sources: [transformers/llm/export/utils/audio.py:112-142]()

### Audio Export Parameters

Audio models are exported with dynamic axes for variable duration:

| Model Type | Quant Bit | Input Names | Dynamic Axes |
|------------|-----------|-------------|--------------|
| `qwen2_audio` | 16 | `input_features` | `input_features: {2: "size"}` |
| `qwen2_5_omni` | 4 | `input_features`, `attention_mask`, `position_ids` | `input_features: {2: "size"}` |

Sources: [transformers/llm/export/utils/audio.py:159-172](), [transformers/llm/export/utils/audio.py:278-295]()

---

## Diffusion Model Export

MNN supports exporting Diffusion models (Stable Diffusion, Sana, Wan) into optimized MNN format. The process typically involves exporting separate components: Text Encoder, UNet/DiT, and VAE.

### Diffusion Export Pipeline

```mermaid
graph TD
    subgraph "Stage 1: HF to ONNX"
        HFPipe["StableDiffusionPipeline"]
        TextONNX["text_encoder/model.onnx"]
        UnetONNX["unet/model.onnx"]
        VaeEncONNX["vae_encoder/model.onnx"]
        VaeDecONNX["vae_decoder/model.onnx"]
    end
    
    subgraph "Stage 2: ONNX to MNN"
        MNNConv["convert_mnn.py"]
        MNNModel["diffusion.mnn suite"]
        Mtok["tokenizer.mtok"]
    end
    
    HFPipe --> TextONNX
    HFPipe --> UnetONNX
    HFPipe --> VaeEncONNX
    HFPipe --> VaeDecONNX
    
    TextONNX --> MNNConv
    UnetONNX --> MNNConv
    VaeEncONNX --> MNNConv
    VaeDecONNX --> MNNConv
    
    MNNConv --> MNNModel
    MNNConv --> Mtok
```

**Diffusion Model Export Flow**

Sources: [transformers/diffusion/export/onnx_export.py:71-178](), [docs/transformers/diffusion.md:17-46]()

### Key Functions and Parameters

*   **`onnx_export`**: Exports CLIP text encoder, UNet, and VAE (Encoder/Decoder) components. [transformers/diffusion/export/onnx_export.py:31-68]()
*   **External Data**: UNet models often exceed 2GB and are exported with `use_external_data_format=True`. [transformers/diffusion/export/onnx_export.py:124-140]()
*   **Transformer Fuse**: A critical optimization for GPU backends (OpenCL/Metal), enabled via `--transformerFuse` during conversion. [docs/transformers/diffusion.md:41-45]()
*   **Tokenizer**: Hugging Face tokenizers are converted to a specialized `mtok` format for the MNN runtime. [docs/transformers/diffusion.md:67-72]()

---

## Quantization and Conversion

Multimodal components support independent quantization settings from the main LLM.

| Parameter | Purpose | Source |
|-----------|---------|--------|
| `--visual_quant_bit` | Quantization bit for vision encoder (default 8) | [transformers/llm/export/llmexport.py:474-496]() |
| `--visual_quant_block` | Block size for vision quantization | [transformers/llm/export/llmexport.py:474-496]() |
| `--transformerFuse` | Fuses LayerNorm/Attention for GPU speedup | [transformers/llm/export/utils/mnn_converter.py:64-87]() |

### MNNConverter Implementation

The `MNNConverter` class handles the execution of the `mnnconvert` tool and subsequent JSON-based model rebuilding for custom optimizations like GPTQ or LoRA splitting.

*   **`onnx2mnn`**: Converts ONNX to MNN with optional transformer fusion and weight quantization. [transformers/llm/export/utils/mnn_converter.py:64-87]()
*   **`rebuild`**: Allows modifying the MNN model structure via JSON manipulation before final conversion back to MNN. [transformers/llm/export/utils/mnn_converter.py:157-159]()

Sources: [transformers/llm/export/utils/mnn_converter.py:17-169]()

---

# Page: Python Bindings (PyMNN)

# Python Bindings (PyMNN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers/llm.md](docs/transformers/llm.md)
- [docs/transformers/tokenizer.md](docs/transformers/tokenizer.md)
- [include/MNN/MNNDefine.h](include/MNN/MNNDefine.h)
- [pymnn/examples/MNNLlm/llm_example.py](pymnn/examples/MNNLlm/llm_example.py)
- [pymnn/pip_package/MNN/__init__.py](pymnn/pip_package/MNN/__init__.py)
- [pymnn/pip_package/MNN/llm/__init__.py](pymnn/pip_package/MNN/llm/__init__.py)
- [pymnn/pip_package/MNN/tools/mnnconvert.py](pymnn/pip_package/MNN/tools/mnnconvert.py)
- [pymnn/pip_package/setup.py](pymnn/pip_package/setup.py)
- [pymnn/src/MNN.cc](pymnn/src/MNN.cc)
- [pymnn/src/MNNTools.cc](pymnn/src/MNNTools.cc)
- [pymnn/src/llm.h](pymnn/src/llm.h)
- [pymnn/src/nn.h](pymnn/src/nn.h)
- [pymnn/src/util.h](pymnn/src/util.h)
- [pymnn/test/unit_test.py](pymnn/test/unit_test.py)
- [pymnn/update_mnn_wrapper_assets.sh](pymnn/update_mnn_wrapper_assets.sh)
- [source/core/Macro.h](source/core/Macro.h)
- [source/shape/ShapeMoments.cpp](source/shape/ShapeMoments.cpp)
- [tools/converter/source/optimizer/TemplateMerge.hpp](tools/converter/source/optimizer/TemplateMerge.hpp)
- [tools/converter/source/optimizer/merge/TensorConverterMerge.cpp](tools/converter/source/optimizer/merge/TensorConverterMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxBatchNormMerge.cpp](tools/converter/source/optimizer/onnxextra/OnnxBatchNormMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxConstantOfShape.cpp](tools/converter/source/optimizer/onnxextra/OnnxConstantOfShape.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxLogSoftmax.cpp](tools/converter/source/optimizer/onnxextra/OnnxLogSoftmax.cpp)
- [tools/script/gen_unicode_data.py](tools/script/gen_unicode_data.py)
- [transformers/llm/.gitignore](transformers/llm/.gitignore)
- [transformers/llm/engine/CMakeLists.txt](transformers/llm/engine/CMakeLists.txt)
- [transformers/llm/engine/demo/apply_template.cpp](transformers/llm/engine/demo/apply_template.cpp)
- [transformers/llm/engine/demo/tokenizer_demo.cpp](transformers/llm/engine/demo/tokenizer_demo.cpp)
- [transformers/llm/engine/src/sampler.cpp](transformers/llm/engine/src/sampler.cpp)
- [transformers/llm/engine/src/sampler.hpp](transformers/llm/engine/src/sampler.hpp)
- [transformers/llm/engine/src/tokenizer/jinja.hpp](transformers/llm/engine/src/tokenizer/jinja.hpp)

</details>



PyMNN provides Python bindings for the MNN inference engine, enabling Python developers to use MNN's model execution, training, and optimization capabilities without writing C++ code. It wraps the core MNN C++ API through Python C extension modules, exposing `Interpreter`, `Session`, `Tensor`, and higher-level APIs for Express (symbolic computation), training, computer vision, audio processing, and LLM inference.

For model conversion to MNN format, see [Model Conversion and Optimization](#5). For LLM-specific Python APIs, see [Large Language Model Support](#7). For the underlying C++ architecture that PyMNN wraps, see [Core Architecture](#2).

## Architecture Overview

PyMNN consists of two primary C extension modules that bridge Python and MNN's C++ implementation:

MNN Python Bridge Architecture
```mermaid
graph TB
    subgraph "Python Layer"
        PythonApp["Python Application<br/>import MNN"]
        MNNInit["MNN.__init__.py<br/>Package Initialization"]
        Submodules["Submodules<br/>expr, nn, optim, data, cv, audio, llm"]
    end
    
    subgraph "C Extension Layer"
        MNNCEngine["_mnncengine.so/.pyd<br/>Core Engine Bindings"]
        MNNTools["_tools.so/.pyd<br/>Converter/Quantization Tools"]
        
        subgraph "MNN.cc - Extension Definition"
            PyInterpreter["PyMNNInterpreter<br/>Python Type"]
            PySession["PyMNNSession<br/>Python Type"]
            PyTensor["PyMNNTensor<br/>Python Type"]
            PyImageProcess["PyMNNCVImageProcess<br/>Python Type"]
            PyLLM["LLM<br/>Python Type"]
        end
    end
    
    subgraph "MNN C++ Layer"
        Interpreter["MNN::Interpreter<br/>Model Loading"]
        Session["MNN::Session<br/>Execution Context"]
        Tensor["MNN::Tensor<br/>Data Container"]
        ImageProcess["CV::ImageProcess<br/>Image Preprocessing"]
        Express["MNN::Express<br/>Dynamic Graphs"]
        Train["MNN::Train<br/>Training API"]
        LlmCpp["MNN::Transformer::Llm<br/>LLM Engine"]
    end
    
    PythonApp --> MNNInit
    MNNInit --> MNNCEngine
    MNNInit --> MNNTools
    MNNInit --> Submodules
    
    MNNCEngine --> PyInterpreter
    MNNCEngine --> PySession
    MNNCEngine --> PyTensor
    MNNCEngine --> PyImageProcess
    MNNCEngine --> PyLLM
    
    PyInterpreter --> Interpreter
    PySession --> Session
    PyTensor --> Tensor
    PyImageProcess --> ImageProcess
    PyLLM --> LlmCpp
    
    MNNCEngine --> Express
    MNNCEngine --> Train
    
    style MNNCEngine fill:none
    style MNNTools fill:none
    style PyInterpreter fill:none
```

**Sources:** [pymnn/src/MNN.cc:1-295](), [pymnn/pip_package/MNN/__init__.py:1-17](), [pymnn/src/llm.h:12-30](), [pymnn/pip_package/setup.py:38-42]()

### Module Organization

PyMNN's functionality is conditionally compiled based on build flags, resulting in different API surfaces:

| Module | Compile Flag | Purpose | C++ Binding |
|--------|--------------|---------|-------------|
| `MNN.Interpreter`, `MNN.Session`, `MNN.Tensor` | Always included | Core inference API | `Interpreter`, `Session`, `Tensor` |
| `MNN.expr` | `PYMNN_EXPR_API` | Symbolic computation (dynamic graphs) | `MNN::Express` |
| `MNN.nn` | `PYMNN_EXPR_API` | Neural network module API | `MNN::Express::Module` |
| `MNN.optim` | `PYMNN_TRAIN_API` | Training optimizers (SGD, ADAM) | `MNN::Train::ParameterOptimizer` |
| `MNN.data` | `PYMNN_TRAIN_API` | Dataset and DataLoader | `MNN::Train::Dataset` |
| `MNN.cv` | `PYMNN_OPENCV_API` | Image processing utilities | `CV::ImageProcess`, `CV::Matrix` |
| `MNN.audio` | `PYMNN_AUDIO_API` | Audio processing utilities | Audio processing functions |
| `MNN.llm` | `PYMNN_LLM_API` | LLM inference wrapper | `MNN::Transformer::Llm` |

For more details on the C++ binding layer and internal type conversions, see [PyMNN Architecture](#6.1).

**Sources:** [pymnn/src/MNN.cc:1-88](), [pymnn/pip_package/setup.py:171-176](), [pymnn/pip_package/setup.py:261-265]()

## Core Python Types

PyMNN defines primary Python types that wrap MNN C++ objects. Each type is implemented as a CPython extension type with custom allocation, deallocation, and method tables.

Association of Python Types to C++ Entities
```mermaid
graph LR
    subgraph "Python Type Definitions (MNN.cc / llm.h)"
        PyMNNInterpreterType["PyMNNInterpreterType<br/>tp_name: MNN.Interpreter"]
        PyMNNSessionType["PyMNNSessionType<br/>tp_name: MNN.Session"]
        PyMNNTensorType["PyMNNTensorType<br/>tp_name: MNN.Tensor"]
        PyLLMType["PyMNNLLM_Type<br/>tp_name: MNN.llm.Llm"]
    end
    
    subgraph "Python Objects (Instances)"
        PyMNNInterpreter["PyMNNInterpreter<br/>modelPath: string*<br/>interpreter: Interpreter*"]
        PyMNNSession["PyMNNSession<br/>modelPath: string*<br/>session: Session*"]
        PyMNNTensor["PyMNNTensor<br/>tensor: Tensor*<br/>owner: int"]
        PyLLM["LLM<br/>llm: MNN::Transformer::Llm*<br/>is_embedding: bool"]
    end
    
    subgraph "MNN C++ Entities"
        CppInterpreter["MNN::Interpreter"]
        CppSession["MNN::Session"]
        CppTensor["MNN::Tensor"]
        CppLlm["MNN::Transformer::Llm"]
    end
    
    PyMNNInterpreterType --> PyMNNInterpreter
    PyMNNSessionType --> PyMNNSession
    PyMNNTensorType --> PyMNNTensor
    PyLLMType --> PyLLM
    
    PyMNNInterpreter --> CppInterpreter
    PyMNNSession --> CppSession
    PyMNNTensor --> CppTensor
    PyLLM --> CppLlm
```

**Sources:** [pymnn/src/MNN.cc:135-167](), [pymnn/src/llm.h:12-30](), [pymnn/src/MNN.cc:256-567]()

### PyMNNInterpreter

Wraps `MNN::Interpreter` for model loading and session creation. The Python object maintains both a pointer to the C++ interpreter and the model file path for caching purposes.

**Key Methods:**
- `createRuntime(configs)` - Create runtime with backend configurations [pymnn/src/MNN.cc:199-199]()
- `createSession(config, rtinfo=None)` - Create execution session with schedule config [pymnn/src/MNN.cc:200-200]()
- `resizeSession(session)` - Adjust tensor shapes and re-allocate memory [pymnn/src/MNN.cc:201-201]()
- `runSession(session)` - Execute inference [pymnn/src/MNN.cc:203-203]()

**Sources:** [pymnn/src/MNN.cc:135-140](), [pymnn/src/MNN.cc:199-223]()

### PyMNNTensor

Wraps `MNN::Tensor` with ownership semantics. Tensors can own their data or view external memory (like NumPy arrays).

**Key Methods:**
- `getData()` - Returns tensor data as Python tuple.
- `fromNumpy(ndarray)` - Copy data from NumPy array.
- `getNumpyData()` - Return tensor data as NumPy array [pymnn/test/unit_test.py:79-82]().

**Sources:** [pymnn/src/MNN.cc:147-152](), [pymnn/test/unit_test.py:77-93]()

### PyMNN LLM Wrapper

PyMNN provides a specialized wrapper for the MNN LLM engine, enabling high-performance LLM inference in Python.

**Key Methods (Llm class):**
- `load()` - Initialize the model from the configuration [pymnn/pip_package/MNN/llm/__init__.py:164-181]().
- `tokenizer_encode(prompt)` - Convert text/multimodal input to tokens [pymnn/pip_package/MNN/llm/__init__.py:201-218]().
- `generate(input_ids)` - Generate response tokens [pymnn/pip_package/MNN/llm/__init__.py:242-259]().
- `response(prompt, stream=False)` - High-level text-to-text generation [pymnn/pip_package/MNN/llm/__init__.py:261-285]().

**Sources:** [pymnn/src/llm.h:40-197](), [pymnn/pip_package/MNN/llm/__init__.py:158-300]()

## Build System and Installation

PyMNN uses a `setup.py` based build system that triggers CMake to compile the underlying C++ libraries.

- **Dependency Management:** The build system can include support for various hardware backends like CUDA, TensorRT, OpenCL, and Vulkan [pymnn/pip_package/setup.py:72-108]().
- **Version Control:** PyMNN versioning is synchronized with the core MNN version defined in `MNNDefine.h` [include/MNN/MNNDefine.h:75-78](), [pymnn/pip_package/setup.py:7-18]().
- **Packaging:** The build produces standard Python wheels for distribution [pymnn/pip_package/setup.py:22-35]().

For detailed instructions on building PyMNN with specific backends and platform configurations, see [PyMNN Build System](#6.2).

**Sources:** [pymnn/pip_package/setup.py:1-184](), [pymnn/update_mnn_wrapper_assets.sh:1-58]()

## Data Type Conversion System

PyMNN implements bidirectional conversion between Python objects and MNN's C++ data types, with special support for NumPy arrays when available [pymnn/pip_package/setup.py:172-173]().

| Halide Type | Helper Function | Python Context |
|-------------|-----------------|----------------|
| `halide_type_float` | `httFloat()` | [pymnn/src/MNN.cc:178-181]() |
| `halide_type_int` | `httInt()` | [pymnn/src/MNN.cc:168-171]() |
| `halide_type_uint8` | `httUint8()` | [pymnn/src/MNN.cc:188-191]() |
| `halide_type_int64` | `httInt64()` | [pymnn/src/MNN.cc:173-176]() |

**Sources:** [pymnn/src/MNN.cc:168-196](), [pymnn/pip_package/setup.py:172-173]()

## Integration with Other MNN Components

PyMNN serves as the Python interface to multiple MNN subsystems:

- **Express API:** Exposes `MNN::Express` for building dynamic computation graphs [pymnn/src/MNN.cc:15-21]().
- **Training API:** Provides access to `MNN::Train` components including optimizers (SGD, ADAM), loss functions, and dataset loaders [pymnn/src/MNN.cc:38-52]().
- **LLM Engine:** Exposes the specialized LLM inference engine for large model execution [pymnn/src/llm.h:1-17]().
- **CV & Audio:** Provides high-level utilities for image and signal processing [pymnn/src/MNN.cc:22-31]().

**Sources:** [pymnn/src/MNN.cc:1-88](), [pymnn/pip_package/MNN/__init__.py:1-17]()

---

# Page: PyMNN Architecture

# PyMNN Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/MNN/MNNDefine.h](include/MNN/MNNDefine.h)
- [pymnn/pip_package/MNN/tools/mnnconvert.py](pymnn/pip_package/MNN/tools/mnnconvert.py)
- [pymnn/pip_package/setup.py](pymnn/pip_package/setup.py)
- [pymnn/src/MNN.cc](pymnn/src/MNN.cc)
- [pymnn/src/MNNTools.cc](pymnn/src/MNNTools.cc)
- [pymnn/src/nn.h](pymnn/src/nn.h)
- [pymnn/src/util.h](pymnn/src/util.h)
- [source/core/Macro.h](source/core/Macro.h)
- [source/shape/ShapeMoments.cpp](source/shape/ShapeMoments.cpp)
- [tools/converter/source/optimizer/TemplateMerge.hpp](tools/converter/source/optimizer/TemplateMerge.hpp)
- [tools/converter/source/optimizer/merge/TensorConverterMerge.cpp](tools/converter/source/optimizer/merge/TensorConverterMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxBatchNormMerge.cpp](tools/converter/source/optimizer/onnxextra/OnnxBatchNormMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxConstantOfShape.cpp](tools/converter/source/optimizer/onnxextra/OnnxConstantOfShape.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxLogSoftmax.cpp](tools/converter/source/optimizer/onnxextra/OnnxLogSoftmax.cpp)

</details>



This document describes the architecture of PyMNN, the Python binding layer for the MNN inference framework. PyMNN exposes MNN's C++ API to Python through a custom C extension module, providing both low-level Interpreter/Session APIs and high-level Express/Module APIs for neural network inference and training.

For information about the core MNN runtime architecture, see [2. Core Architecture](). For building PyMNN specifically, see [6.2 PyMNN Build System]().

---

## Overview

PyMNN consists of three primary components:

1. **C++ Bridge Layer** - Native C extension that wraps MNN C++ classes as Python objects.
2. **Type Conversion System** - Marshalling layer for converting data between Python and C++.
3. **Python API Surface** - High-level Python modules that organize functionality.

The binding layer uses the Python C API directly (not pybind11 or similar frameworks) and supports both Python 2.7+ and Python 3.5+ with conditional compilation for various MNN features.

Sources: [pymnn/src/MNN.cc:1-10](), [pymnn/src/MNNPyBridge.h:1-20]()

---

## PyMNN Module Structure

PyMNN is organized into multiple Python modules backed by two C extension modules. The `_mnncengine` extension provides core inference and training functionality, while `_tools` provides model conversion utilities.

### Module Hierarchy and Feature Flags

The availability of specific modules is controlled by preprocessor macros defined during the build process in `setup.py`.

Title: PyMNN Module Dependency Diagram
```mermaid
graph TB
    subgraph "Python API Modules"
        MNN["MNN (Root Module)"]
        Expr["MNN.expr<br/>(Express API)"]
        NN["MNN.nn<br/>(Neural Network)"]
        CV["MNN.cv<br/>(Computer Vision)"]
        Audio["MNN.audio<br/>(Audio Processing)"]
        Tools["MNN.tools<br/>(Conversion/Quantization)"]
        LLM["MNN.llm<br/>(LLM Support)"]
        
        subgraph "Conditional Training Submodules"
            NNCompress["MNN.nn.compress"]
            NNLoss["MNN.nn.loss"]
            Data["MNN.data"]
            Optim["MNN.optim"]
        end
    end
    
    subgraph "C Extension Modules"
        Engine["_mnncengine<br/>(Core Engine Bindings)"]
        ToolsExt["_tools<br/>(Tool Bindings)"]
    end
    
    subgraph "Feature Flags (setup.py)"
        EXPR_API["PYMNN_EXPR_API"]
        TRAIN_API["PYMNN_TRAIN_API"]
        CV_API["PYMNN_OPENCV_API"]
        AUDIO_API["PYMNN_AUDIO_API"]
        LLM_API["PYMNN_LLM_API"]
        NUMPY["PYMNN_NUMPY_USABLE"]
    end
    
    MNN --> Engine
    Expr --> Engine
    NN --> Engine
    CV --> Engine
    Audio --> Engine
    LLM --> Engine
    Tools --> ToolsExt
    
    NNCompress --> Engine
    NNLoss --> Engine
    Data --> Engine
    Optim --> Engine
    
    EXPR_API -.-> Expr
    EXPR_API -.-> NN
    TRAIN_API -.-> NNCompress
    TRAIN_API -.-> NNLoss
    TRAIN_API -.-> Data
    TRAIN_API -.-> Optim
    CV_API -.-> CV
    AUDIO_API -.-> Audio
    LLM_API -.-> LLM
    NUMPY -.-> Engine
```

Sources: [pymnn/src/MNN.cc:60-88](), [pymnn/pip_package/setup.py:171-184]()

---

## Python Type System

PyMNN exposes primary Python types that wrap MNN C++ classes. These types are defined as C structs that hold pointers to their C++ counterparts.

| Python Type | C++ Type | Purpose | Struct Definition |
|------------|----------|---------|-------------------|
| `MNN.Interpreter` | `MNN::Interpreter*` | Loads and manages MNN models | [pymnn/src/MNN.cc:135-139]() |
| `MNN.Session` | `MNN::Session*` | Execution context for inference | [pymnn/src/MNN.cc:141-145]() |
| `MNN.Tensor` | `MNN::Tensor*` | Multi-dimensional data container | [pymnn/src/MNN.cc:147-152]() |
| `MNN.CVImageProcess` | `CV::ImageProcess*` | Image preprocessing pipeline | [pymnn/src/MNN.cc:154-157]() |
| `MNN.CVMatrix` | `CV::Matrix*` | Transformation matrix for image ops | [pymnn/src/MNN.cc:159-162]() |
| `MNN.nn.Module` | `MNN::Express::Module*` | High-level NN component | [pymnn/src/nn.h:10-10]() |

### PyMNNInterpreter and Caching

The `PyMNNInterpreter` type wraps an `MNN::Interpreter` pointer. To optimize performance, PyMNN uses instance caching via thread-local storage (`MNN_TLSData`). Multiple Python objects referencing the same model path can share the underlying C++ interpreter instance.

Title: Interpreter Object Mapping
```mermaid
graph LR
    subgraph "Python Entity Space"
        PyInterp["PyMNNInterpreter Object"]
        PyPath["Python String (Path)"]
    end
    
    subgraph "C++ Bridge Space"
        TLS["MNN_TLSData"]
        InterpMap["interpreterMap<br/>(std::unordered_map)"]
        NativeInterp["MNN::Interpreter*"]
    end
    
    PyInterp -- "modelPath" --> PyPath
    PyPath -- "Lookup" --> InterpMap
    InterpMap -- "Pointer" --> NativeInterp
    TLS -- "Holds" --> InterpMap
```

Sources: [pymnn/src/MNN.cc:135-140](), [pymnn/src/MNN.cc:90-104](), [pymnn/src/MNN.cc:228-250]()

### PyMNNTensor Lifecycle

The `PyMNNTensor` type manages bidirectional conversion. It uses an `owner` flag:
- `owner == 1`: The Python object owns both the `MNN::Tensor` and the underlying data buffer.
- `owner == 2`: The Python object owns the `MNN::Tensor`, and the tensor itself owns its data.

Sources: [pymnn/src/MNN.cc:147-152](), [pymnn/src/MNN.cc:355-380]()

---

## Type Conversion System

PyMNN implements a comprehensive type conversion layer in `util.h` that handles marshalling between Python objects and C++ data types.

### Data Type Mapping

PyMNN maps Python numeric types and Numpy types to MNN `halide_type_t` or internal `DType` enums used in flatbuffers.

| MNN DType | C++ Type | Python Type | Code Reference |
|-----------|----------|-------------|----------------|
| `DType_FLOAT` | `float` | `float` | [pymnn/src/util.h:202]() |
| `DType_INT32` | `int32_t` | `int` | [pymnn/src/util.h:204]() |
| `DType_UINT8` | `uint8_t` | `int` | [pymnn/src/util.h:205]() |
| `DType_INT64` | `int64_t` | `int` | [pymnn/src/util.h:208]() |

Sources: [pymnn/src/util.h:201-210](), [pymnn/src/util.h:120-130]()

### Tensor Data Marshalling

PyMNN supports three primary paths for data flow:

1. **Numpy Integration**: When `PYMNN_NUMPY_USABLE` is defined, it uses the Numpy C API for efficient data sharing via `PyArray_DATA`.
2. **Recursive Sequences**: For standard Python lists/tuples, it uses `recursive_store` to traverse the Python structure and fill C++ buffers.
3. **Scalar Handling**: Uses `store_scalar` to convert Python numbers to specific C++ primitive types based on the target `dtype`.

Title: Data Marshalling Flow
```mermaid
graph TB
    subgraph "Natural Language Space (Input)"
        PyInput["Python Data Object"]
    end
    
    subgraph "Code Entity Space (Conversion Logic)"
        CheckNumpy["checkString() / PyArray_Check"]
        CheckSeq["PySequence_Check"]
        
        NumpyPath["PyArray_DATA()"]
        SeqPath["recursive_store()"]
        ScalarPath["store_scalar()"]
        
        Target["halide_buffer_t / Tensor Data"]
    end
    
    PyInput --> CheckNumpy
    CheckNumpy -- "Numpy Array" --> NumpyPath
    CheckNumpy -- "List/Tuple" --> CheckSeq
    CheckSeq -- "Sequence" --> SeqPath
    CheckSeq -- "Single Value" --> ScalarPath
    
    NumpyPath --> Target
    SeqPath --> Target
    ScalarPath --> Target
```

Sources: [pymnn/src/util.h:177-200](), [pymnn/src/util.h:120-130](), [pymnn/src/util.h:58-60]()

---

## NN Module and Express API

The `MNN.nn` module wraps the high-level `MNN::Express::Module` API, allowing users to load models as stateful modules that support training and inference.

### Module Loading

The `load_module` function in the bridge layer configures the `Module::Config` and `Module::BackendInfo` before calling `Module::load`.

Sources: [pymnn/src/nn.h:44-79](), [pymnn/src/nn.h:10-30]()

### Execution Flow

When `Module.forward()` or `Module.onForward()` is called in Python, the bridge layer:
1. Converts input Python objects (Tensors or Lists of Tensors) to `VARP` (Variable Pointer) using `toVars`.
2. Calls the native `Module::onForward` or `Module::forward` method.
3. Wraps the resulting `VARP` back into a Python object using `toPyObj`.

Sources: [pymnn/src/nn.h:114-147](), [pymnn/src/nn.h:183-202]()

---

## Build System and Tools

PyMNN is built using `setup.py`, which manages the compilation of the two main C extension modules: `_mnncengine` and `_tools`.

### Extension Modules

- **`_mnncengine`**: The primary engine binding, containing the core MNN runtime, Express API, and training support.
- **`_tools`**: Provides bindings for utility tools.
    - `mnnconvert`: Bridges to `MNN::Cli::convertModel` for model format conversion.
    - `mnnquant`: Bridges to `quant_main` for model quantization.

Sources: [pymnn/src/MNNTools.cc:19-40](), [pymnn/src/MNNTools.cc:42-58](), [pymnn/pip_package/setup.py:171-184]()

### Versioning

The PyMNN version is dynamically extracted from the core MNN header `include/MNN/MNNDefine.h` using the `MNN_VERSION_MAJOR`, `MNN_VERSION_MINOR`, and `MNN_VERSION_PATCH` macros.

Sources: [include/MNN/MNNDefine.h:75-78](), [pymnn/pip_package/setup.py:7-18]()

---

# Page: PyMNN Build System

# PyMNN Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/internal_pymnn_release.yml](.github/workflows/internal_pymnn_release.yml)
- [.github/workflows/ios.yml](.github/workflows/ios.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/mnn_release.yml](.github/workflows/mnn_release.yml)
- [.github/workflows/pymnn_linux.yml](.github/workflows/pymnn_linux.yml)
- [.github/workflows/pymnn_macos.yml](.github/workflows/pymnn_macos.yml)
- [.github/workflows/pymnn_release.yml](.github/workflows/pymnn_release.yml)
- [.github/workflows/pymnn_windows.yml](.github/workflows/pymnn_windows.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [include/MNN/MNNDefine.h](include/MNN/MNNDefine.h)
- [package_scripts/harmony/build.sh](package_scripts/harmony/build.sh)
- [package_scripts/win/build_lib_release.ps1](package_scripts/win/build_lib_release.ps1)
- [pymnn/pip_package/MNN/tools/mnnconvert.py](pymnn/pip_package/MNN/tools/mnnconvert.py)
- [pymnn/pip_package/build_deps.py](pymnn/pip_package/build_deps.py)
- [pymnn/pip_package/pyproject.toml](pymnn/pip_package/pyproject.toml)
- [pymnn/pip_package/setup.py](pymnn/pip_package/setup.py)
- [pymnn/src/MNN.cc](pymnn/src/MNN.cc)
- [pymnn/src/MNNTools.cc](pymnn/src/MNNTools.cc)
- [pymnn/src/nn.h](pymnn/src/nn.h)
- [pymnn/src/util.h](pymnn/src/util.h)
- [source/backend/cuda/CMakeLists.txt](source/backend/cuda/CMakeLists.txt)
- [source/backend/cuda/SelectCudaComputeArch.cmake](source/backend/cuda/SelectCudaComputeArch.cmake)
- [source/backend/cuda/core/runtime/CUDARuntime.cpp](source/backend/cuda/core/runtime/CUDARuntime.cpp)
- [source/backend/cuda/core/runtime/CUDARuntime.hpp](source/backend/cuda/core/runtime/CUDARuntime.hpp)
- [source/backend/cuda/execution/AttentionExecution.cu](source/backend/cuda/execution/AttentionExecution.cu)
- [source/backend/cuda/execution/AttentionExecution.hpp](source/backend/cuda/execution/AttentionExecution.hpp)
- [source/backend/cuda/execution/LayerNormExecution.cu](source/backend/cuda/execution/LayerNormExecution.cu)
- [source/backend/cuda/execution/LoopExecution.cu](source/backend/cuda/execution/LoopExecution.cu)
- [source/backend/cuda/execution/MNNCUDAFunction.cuh](source/backend/cuda/execution/MNNCUDAFunction.cuh)
- [source/backend/cuda/execution/MatMulExecution.cu](source/backend/cuda/execution/MatMulExecution.cu)
- [source/backend/cuda/execution/MatMulExecution.hpp](source/backend/cuda/execution/MatMulExecution.hpp)
- [source/backend/cuda/execution/SoftmaxExecution.cu](source/backend/cuda/execution/SoftmaxExecution.cu)
- [source/backend/cuda/execution/weight_only_quant/ConvFpAIntBExecution.cu](source/backend/cuda/execution/weight_only_quant/ConvFpAIntBExecution.cu)
- [source/core/Macro.h](source/core/Macro.h)
- [source/geometry/GeometryBatchMatMul.cpp](source/geometry/GeometryBatchMatMul.cpp)
- [source/shape/ShapeMoments.cpp](source/shape/ShapeMoments.cpp)
- [tools/converter/source/optimizer/TemplateMerge.hpp](tools/converter/source/optimizer/TemplateMerge.hpp)
- [tools/converter/source/optimizer/merge/TensorConverterMerge.cpp](tools/converter/source/optimizer/merge/TensorConverterMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxBatchNormMerge.cpp](tools/converter/source/optimizer/onnxextra/OnnxBatchNormMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxConstantOfShape.cpp](tools/converter/source/optimizer/onnxextra/OnnxConstantOfShape.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxLogSoftmax.cpp](tools/converter/source/optimizer/onnxextra/OnnxLogSoftmax.cpp)
- [transformers/llm/engine/demo/reranker_demo.cpp](transformers/llm/engine/demo/reranker_demo.cpp)
- [transformers/llm/export/utils/eagle.py](transformers/llm/export/utils/eagle.py)
- [transformers/llm/export/utils/mtp.py](transformers/llm/export/utils/mtp.py)

</details>



This document describes the build system for PyMNN, MNN's Python bindings. It covers the two-stage build process that first compiles C++ libraries via CMake, then builds Python extension modules using `setuptools`. This page focuses on the build mechanics, compilation flags, and packaging.

For information about the PyMNN API structure and usage patterns, see [PyMNN Architecture](#6.1). For general MNN CMake configuration options, see [CMake Build Configuration](#4.1).

---

## Build Process Overview

The PyMNN build follows a two-stage process coordinated by Python scripts and GitHub Actions for automated releases.

```mermaid
graph TB
    User["User Invokes<br/>pip install or cibuildwheel"]
    
    subgraph "Stage 1: C++ Dependencies (build_deps.py)"
        CMake["CMake Configuration"]
        Ninja["Ninja/Make Build"]
        
        LibMNN["libMNN.so/dylib/lib"]
        LibTrain["libMNNTrain.a"]
        LibConvert["libMNNConvertDeps.so/dylib"]
        LibCuda["libMNN_Cuda_Main.so"]
    end
    
    subgraph "Stage 2: Python Extensions (setup.py)"
        Configure["configure_extension_build()"]
        
        subgraph "Extension Compilation"
            EngineExt["_mnncengine Extension"]
            ToolsExt["_tools Extension"]
        end
        
        Wheel["Python Wheel Package"]
    end
    
    User --> CMake
    CMake --> Ninja
    Ninja --> LibMNN
    Ninja --> LibTrain
    Ninja --> LibConvert
    Ninja --> LibCuda
    
    LibMNN --> Configure
    LibTrain --> Configure
    LibConvert --> Configure
    LibCuda --> Configure
    
    Configure --> EngineExt
    Configure --> ToolsExt
    
    EngineExt --> Wheel
    ToolsExt --> Wheel
    
    Wheel --> User
```

**Sources:** [pymnn/pip_package/build_deps.py:74-136](), [pymnn/pip_package/pyproject.toml:1-42]()

---

## Stage 1: C++ Dependencies Build

The first stage is handled by `build_deps.py`, which invokes CMake to build MNN's C++ libraries. It handles platform detection and feature flag mapping.

### Build Configuration and Platform Detection

```mermaid
graph LR
    Script["build_deps.py"]
    
    subgraph "Platform Detection"
        Platform{"platform.system()"}
        Windows["Windows (Ninja)"]
        Darwin["Darwin (Metal)"]
        Linux["Linux (CUDA/TRT)"]
    end
    
    subgraph "Feature Flags"
        TRT["USE_TRT"]
        CUDA["USE_CUDA"]
        OpenCL["USE_OPENCL"]
        Vulkan["USE_VULKAN"]
        LLM["USE_LLM"]
    end
    
    Script --> Platform
    Platform --> Windows
    Platform --> Darwin
    Platform --> Linux
    
    Script --> TRT
    Script --> CUDA
    Script --> OpenCL
    Script --> Vulkan
    Script --> LLM
```

**Sources:** [pymnn/pip_package/build_deps.py:17-60]()

### CMake Options Mapping

The script translates command-line arguments into CMake options:

| Python Argument | CMake Option | Purpose |
|----------------|--------------|---------|
| `trt` | `-DMNN_TENSORRT=ON` | Enable TensorRT backend [pymnn/pip_package/build_deps.py:120]() |
| `cuda` | `-DMNN_CUDA=ON` | Enable CUDA backend [pymnn/pip_package/build_deps.py:125]() |
| `cuda_tune` | `-DMNN_CUDA_TUNE_PARAM=ON` | Enable CUDA auto-tuning [pymnn/pip_package/build_deps.py:127]() |
| `opencl` | `-DMNN_OPENCL=ON` | Enable OpenCL backend [pymnn/pip_package/build_deps.py:101]() |
| `vulkan` | `-DMNN_VULKAN=ON -DMNN_VULKAN_IMAGE=OFF` | Enable Vulkan backend (buffer mode) [pymnn/pip_package/build_deps.py:99]() |
| `llm` | `-DMNN_BUILD_LLM=ON -DMNN_BUILD_LLM_OMNI=ON` | Enable LLM support with transformer fuse and multi-modal [pymnn/pip_package/build_deps.py:107]() |
| `openmp` | `-DMNN_OPENMP=ON -DMNN_USE_THREAD_POOL=OFF` | Use OpenMP instead of thread pool [pymnn/pip_package/build_deps.py:110]() |

**Sources:** [pymnn/pip_package/build_deps.py:95-140]()

---

## Stage 2: Python Extension Modules

The Python packaging is defined in `pyproject.toml` and `setup.py`, executed via `cibuildwheel` for releases.

### cibuildwheel Configuration

The `pyproject.toml` file defines the build requirements and pre-build steps for each platform, ensuring `build_deps.py` runs before the extension is compiled.

| Platform | Before-All Command | Build Target |
|----------|-------------------|--------------|
| macOS | `python3 build_deps.py llm` | `cp*-macosx_*` |
| Linux | `python3 build_deps.py llm` | `cp*-manylinux*` |
| Windows | `python3 build_deps.py llm` | `cp*` |

**Sources:** [pymnn/pip_package/pyproject.toml:11-42]()

### CI/CD Release Workflow

The `pymnn_release.yml` workflow automates wheel building across a matrix of operating systems and architectures.

```mermaid
graph TD
    Trigger["Push Tag / Workflow Dispatch"]
    
    subgraph "Matrix Build (build_wheels)"
        UbuntuX64["Ubuntu x86_64"]
        UbuntuARM["Ubuntu aarch64"]
        WinAMD64["Windows AMD64"]
        MacX64["macOS x86_64"]
        MacARM["macOS arm64"]
    end
    
    subgraph "Build Steps"
        Checkout["Checkout Submodules"]
        CIBW["pypa/cibuildwheel"]
        Artifact["Upload Artifacts"]
    end
    
    Trigger --> UbuntuX64 & UbuntuARM & WinAMD64 & MacX64 & MacARM
    UbuntuX64 --> Checkout --> CIBW --> Artifact
    Artifact --> Publish["pypa/gh-action-pypi-publish"]
```

**Sources:** [.github/workflows/pymnn_release.yml:12-91]()

---

## Hardware Backend Build Logic

### CUDA Backend Build

The CUDA backend involves complex CMake logic to support multiple architectures and integrates the CUTLASS library.

- **Architecture Selection:** Supports architectures from `sm_60` to `sm_120` (Blackwell). Uses `MNN_CUDA_NATIVE_ARCH` to optimize for the local GPU [source/backend/cuda/CMakeLists.txt:39-80]().
- **Dependency Management:** Uses `FetchContent` to download NVIDIA CUTLASS. It selects different versions (v2.9.0 or v4.0.0) based on whether `MNN_SUPPORT_TRANSFORMER_FUSE` is enabled [source/backend/cuda/CMakeLists.txt:139-162]().
- **Source Selection:** Conditionally includes source files for weight-only quantization (`MNN_LOW_MEMORY`) and rendering [source/backend/cuda/CMakeLists.txt:171-180]().

### Backend-Specific Features

| Feature | CMake Definition | File Reference |
|---------|------------------|----------------|
| CUDA Quantization | `ENABLE_CUDA_QUANT` | [source/backend/cuda/CMakeLists.txt:117]() |
| CUDA BF16 | `ENABLE_CUDA_BF16` | [source/backend/cuda/CMakeLists.txt:121]() |
| CUDA Tuning | `ENABLE_CUDA_TUNE_PARAM` | [source/backend/cuda/CMakeLists.txt:129]() |
| Transformer Fuse | `MNN_SUPPORT_TRANSFORMER_FUSE` | [source/backend/cuda/CMakeLists.txt:139]() |

---

## Release Script Infrastructure

MNN maintains specialized shell and PowerShell scripts for platform-specific library packaging, often invoked by the `mnn_release.yml` workflow:

- **Linux:** `package_scripts/linux/build_lib.sh` - Builds CPU, OpenCL, and Vulkan variants [.github/workflows/mnn_release.yml:42]().
- **Windows:** `package_scripts/win/build_lib_release.ps1` - Standard Windows release build [.github/workflows/mnn_release.yml:69]().
- **macOS/iOS:** `package_scripts/mac/buildFrameWork.sh` and `package_scripts/ios/buildiOS.sh` - Enable LLM and Omni features [.github/workflows/mnn_release.yml:94, 198]().
- **Android:** `package_scripts/android/build.sh` - Multi-ABI support with NDK r27c and flexible page sizes [.github/workflows/mnn_release.yml:135-138]().
- **HarmonyOS:** `package_scripts/harmony/build.sh` - Specialized for OpenHarmony SDK [.github/workflows/mnn_release.yml:170]().

**Sources:** [.github/workflows/mnn_release.yml:28-200](), [include/MNN/MNNDefine.h:75-78]()

---

# Page: Large Language Model Support

# Large Language Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers/llm.md](docs/transformers/llm.md)
- [docs/transformers/tokenizer.md](docs/transformers/tokenizer.md)
- [pymnn/examples/MNNLlm/llm_example.py](pymnn/examples/MNNLlm/llm_example.py)
- [pymnn/pip_package/MNN/__init__.py](pymnn/pip_package/MNN/__init__.py)
- [pymnn/pip_package/MNN/llm/__init__.py](pymnn/pip_package/MNN/llm/__init__.py)
- [pymnn/src/llm.h](pymnn/src/llm.h)
- [pymnn/test/unit_test.py](pymnn/test/unit_test.py)
- [pymnn/update_mnn_wrapper_assets.sh](pymnn/update_mnn_wrapper_assets.sh)
- [tools/audio/test/CMakeLists.txt](tools/audio/test/CMakeLists.txt)
- [tools/script/gen_unicode_data.py](tools/script/gen_unicode_data.py)
- [transformers/llm/.gitignore](transformers/llm/.gitignore)
- [transformers/llm/engine/CMakeLists.txt](transformers/llm/engine/CMakeLists.txt)
- [transformers/llm/engine/demo/apply_template.cpp](transformers/llm/engine/demo/apply_template.cpp)
- [transformers/llm/engine/demo/embedding_demo.cpp](transformers/llm/engine/demo/embedding_demo.cpp)
- [transformers/llm/engine/demo/llm_demo.cpp](transformers/llm/engine/demo/llm_demo.cpp)
- [transformers/llm/engine/demo/tokenizer_demo.cpp](transformers/llm/engine/demo/tokenizer_demo.cpp)
- [transformers/llm/engine/include/llm/llm.hpp](transformers/llm/engine/include/llm/llm.hpp)
- [transformers/llm/engine/include/llm/reranker.hpp](transformers/llm/engine/include/llm/reranker.hpp)
- [transformers/llm/engine/src/embedding.cpp](transformers/llm/engine/src/embedding.cpp)
- [transformers/llm/engine/src/llm.cpp](transformers/llm/engine/src/llm.cpp)
- [transformers/llm/engine/src/llmconfig.hpp](transformers/llm/engine/src/llmconfig.hpp)
- [transformers/llm/engine/src/omni.cpp](transformers/llm/engine/src/omni.cpp)
- [transformers/llm/engine/src/omni.hpp](transformers/llm/engine/src/omni.hpp)
- [transformers/llm/engine/src/sampler.cpp](transformers/llm/engine/src/sampler.cpp)
- [transformers/llm/engine/src/sampler.hpp](transformers/llm/engine/src/sampler.hpp)
- [transformers/llm/engine/src/speculative_decoding/eagle.cpp](transformers/llm/engine/src/speculative_decoding/eagle.cpp)
- [transformers/llm/engine/src/speculative_decoding/generate.cpp](transformers/llm/engine/src/speculative_decoding/generate.cpp)
- [transformers/llm/engine/src/speculative_decoding/lookahead.cpp](transformers/llm/engine/src/speculative_decoding/lookahead.cpp)
- [transformers/llm/engine/src/speculative_decoding/mtp.cpp](transformers/llm/engine/src/speculative_decoding/mtp.cpp)
- [transformers/llm/engine/src/tokenizer/jinja.hpp](transformers/llm/engine/src/tokenizer/jinja.hpp)
- [transformers/llm/engine/tools/bench_ttfa.py](transformers/llm/engine/tools/bench_ttfa.py)

</details>



MNN provides comprehensive Large Language Model (LLM) inference capabilities optimized for mobile and edge devices. This system enables efficient execution of transformer-based language models with support for quantization, speculative decoding, multimodal inputs, and KV cache management.

**Scope**: This page covers the LLM inference engine architecture, model loading, generation strategies, and export pipeline. For details on specific sub-topics, see the following child pages:
- [LLM Engine Architecture](#7.1) — Detail the `Llm` class design, backend integration, and execution flow.
- [Model Loading and Configuration](#7.2) — Explain `LlmConfig`, disk embeddings, and runtime setup.
- [KV Cache Management](#7.3) — Detail KV cache lifecycle and prefix caching.
- [Speculative Decoding Strategies](#7.4) — Explain autoregressive, lookahead, MTP, and EAGLE tree drafting.
- [Multimodal Capabilities](#7.5) — Cover vision/audio input processing and embedding injection.
- [Diffusion Model Runtime](#7.6) — Document Stable Diffusion and Sana Diffusion support.

---

## System Architecture

The LLM system is built around the `Llm` class which orchestrates model execution, token generation, and memory management.

### Architecture Overview

```mermaid
graph TB
    subgraph "Core LLM Engine"
        Llm["Llm Class<br/>(llm.hpp:132)"]
        LlmConfig["LlmConfig<br/>(llmconfig.hpp:48)"]
        LlmContext["LlmContext<br/>(llm.hpp:104)"]
    end
    
    subgraph "Input Processing"
        Tokenizer["Tokenizer<br/>(tokenizer.hpp)"]
        DiskEmbedding["DiskEmbedding<br/>(diskembedding.hpp)"]
    end
    
    subgraph "Execution Layer"
        Module["Module<br/>(MNN/expr/Module.hpp)"]
        ModulePool["mModulesPool<br/>(llm.cpp:310)"]
        RuntimeManager["RuntimeManager<br/>(MNN/expr/Executor.hpp)"]
    end
    
    subgraph "Generation Strategies"
        Generation["Generation<br/>(generate.hpp)"]
        ArGeneration["ArGeneration<br/>(Autoregressive)"]
        MtpGeneration["MtpGeneration<br/>(MTP)"]
        EagleGeneration["EagleGeneration<br/>(EAGLE)"]
    end
    
    subgraph "Memory & Cache"
        KVMeta["KVMeta<br/>(kvmeta.hpp)"]
        Sampler["Sampler<br/>(sampler.hpp)"]
    end
    
    Llm --> LlmConfig
    Llm --> LlmContext
    Llm --> Tokenizer
    Llm --> DiskEmbedding
    Llm --> Module
    Llm --> RuntimeManager
    Llm --> Generation
    Llm --> KVMeta
    Llm --> Sampler
    
    Generation --> ArGeneration
    Generation --> MtpGeneration
    Generation --> EagleGeneration
```
**Sources**: [transformers/llm/engine/include/llm/llm.hpp:132-204](), [transformers/llm/engine/src/llm.cpp:33-85](), [transformers/llm/engine/src/llm.cpp:310-323]()

---

## Core Components

### Llm Class
The `Llm` class is the primary interface for LLM inference, providing methods for model loading, configuration, and text generation [transformers/llm/engine/include/llm/llm.hpp:132-204](). It serves as the base for multimodal extensions like `Omni` [transformers/llm/engine/src/llm.cpp:87-96]().

### LlmContext
Maintains generation state and performance metrics such as `prefill_us`, `decode_us`, and `status` (e.g., `RUNNING`, `TIMEOUT`, `INTERNAL_ERROR`) [transformers/llm/engine/include/llm/llm.hpp:92-128](). It also holds the `log_buffer` for capturing framework output [transformers/llm/engine/include/llm/llm.hpp:129-130]().

### Module Pool System
The engine optimizes inference by maintaining a `mModulesPool` of `Module` instances for different sequence lengths and output modes to avoid costly reshapes during prefill and decode stages [transformers/llm/engine/src/llm.cpp:310-323]().

---

## Model Loading and Configuration

The `LlmConfig` class reads parameters from `config.json` and `llm_config.json`, defining hardware backends, thread counts, and memory modes [transformers/llm/engine/src/llmconfig.hpp:48-150]().

**Loading Sequence**:
1. **Runtime Initialization**: Create `RuntimeManager` and set hints for memory allocators (`MEM_ALLOCATOR_TYPE`), attention modes (`ATTENTION_OPTION`), and thread counts [transformers/llm/engine/src/llm.cpp:158-188]().
2. **Tokenizer**: Load vocabulary and apply chat templates using `jinja` configurations [transformers/llm/engine/src/llm.cpp:110-123]().
3. **Module Loading**: Load `llm.mnn` and external weights [transformers/llm/engine/src/llm.cpp:296-308]().
4. **Module Pool**: Populate `mModulesPool` with cloned modules for specific sequence lengths [transformers/llm/engine/src/llm.cpp:310-323]().

For details, see [Model Loading and Configuration](#7.2).

---

## Generation Strategies

MNN supports multiple generation strategies for speed-accuracy tradeoffs.

| Strategy | Logic | Code Entity |
| :--- | :--- | :--- |
| **Autoregressive** | Predicts one token at a time. | `ArGeneration` [transformers/llm/engine/src/speculative_decoding/generate.cpp:41-116]() |
| **MTP** | Multi-Token Prediction using a secondary module. | `MtpGeneration` [transformers/llm/engine/src/speculative_decoding/mtp.cpp:14-121]() |
| **EAGLE** | Tree-based speculation with parallel verification. | `EagleGeneration` [transformers/llm/engine/src/speculative_decoding/eagle.cpp:24-45]() |
| **Lookahead** | N-gram cache matching and verification. | `LookaheadGeneration` [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:17-44]() |

For details, see [Speculative Decoding Strategies](#7.4).

---

## KV Cache Management

The Key-Value (KV) cache stores attention states. `KVMeta` tracks `previous`, `add`, and `remove` operations to manage cache lifecycle [transformers/llm/engine/src/llm.cpp:158-188]().

**Key Features**:
- **Prefix Caching**: Saves and reuses KV cache for system prompts and conversation history [transformers/llm/engine/src/llm.cpp:746-857]().
- **KV Cache Mmap**: Allows the cache to overflow to disk using memory-mapped files via `EXTERNAL_PATH_KVCACHE_DIR` [transformers/llm/engine/src/llm.cpp:176-178]().

For details, see [KV Cache Management](#7.3).

---

## Multimodal and Diffusion Support

### Omni Class
The `Omni` class extends `Llm` to support vision and audio. It manages additional modules like `mVisionModule` and `mAudioModule` [transformers/llm/engine/src/omni.cpp:79-151]().
- **Vision**: Processes images into embeddings via specialized routines like `defaultVisionProcess` or `qwen2VisionProcess` [transformers/llm/engine/src/omni.cpp:172-191]().
- **Audio/Talker**: Integrates TTS and audio processing via the `Talker` class, supporting asynchronous generation pipelines [transformers/llm/engine/src/omni.hpp:73-144]().

### Diffusion Runtime
MNN supports high-performance diffusion models including Stable Diffusion, SD3.5, Sana, and Wan (text-to-video). These runtimes are optimized for low-memory mobile execution with specific memory modes [docs/transformers/llm.md:52-57]().

For details, see [Multimodal Capabilities](#7.5) and [Diffusion Model Runtime](#7.6).

---

## Performance Optimization

### Sampling
The `Sampler` class implements `greedy`, `topK`, `topP`, and `minP` strategies. It can also combine multiple samplers into a `mixed` pipeline [transformers/llm/engine/src/sampler.cpp:52-155]().

### Tuning
The `tuning()` method finds optimal runtime parameters (e.g., `OP_ENCODER_NUMBER`) for specific hardware by testing different candidate values [transformers/llm/engine/src/llm.cpp:369-417]().

### Benchmarking
Tools like `llm_bench` and `llm_demo` allow for performance profiling and TTFA (Time to First Answer) measurements [transformers/llm/engine/demo/llm_demo.cpp:71-164]().

---

## Export Pipeline

The `llmexport.py` tool converts PyTorch models to optimized MNN format.

```mermaid
graph LR
    PT["PyTorch Model"] --> EXP["llmexport.py<br/>(Export Tool)"]
    EXP --> QNT["Quantization<br/>(AWQ/HQQ/Omni)"]
    QNT --> MNN["MNNConvert<br/>(Optimization)"]
    MNN --> OUT["Output Directory<br/>(llm.mnn, weights, config)"]
```
**Sources**: [docs/transformers/llm.md:9-42](), [transformers/llm/export/llmexport.py:25-300]()

For details, see [Model Conversion and Optimization](#5).

---

# Page: LLM Engine Architecture

# LLM Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/modelsettings/ModelSettingsConfigUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/modelsettings/ModelSettingsConfigUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/LlmSession.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/LlmSession.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/ModelConfig.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/ModelConfig.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/SettingsBottomSheetFragment.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/SettingsBottomSheetFragment.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/update/UpdateChecker.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/update/UpdateChecker.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/utils/FileUtils.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/utils/FileUtils.kt)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_settings_sheet.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_settings_sheet.xml)
- [docs/transformers/llm.md](docs/transformers/llm.md)
- [docs/transformers/tokenizer.md](docs/transformers/tokenizer.md)
- [pymnn/examples/MNNLlm/llm_example.py](pymnn/examples/MNNLlm/llm_example.py)
- [pymnn/pip_package/MNN/__init__.py](pymnn/pip_package/MNN/__init__.py)
- [pymnn/pip_package/MNN/llm/__init__.py](pymnn/pip_package/MNN/llm/__init__.py)
- [pymnn/src/llm.h](pymnn/src/llm.h)
- [pymnn/test/unit_test.py](pymnn/test/unit_test.py)
- [pymnn/update_mnn_wrapper_assets.sh](pymnn/update_mnn_wrapper_assets.sh)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/op/PromptCacheTest.cpp](test/op/PromptCacheTest.cpp)
- [tools/audio/test/CMakeLists.txt](tools/audio/test/CMakeLists.txt)
- [tools/script/gen_unicode_data.py](tools/script/gen_unicode_data.py)
- [transformers/llm/.gitignore](transformers/llm/.gitignore)
- [transformers/llm/engine/CMakeLists.txt](transformers/llm/engine/CMakeLists.txt)
- [transformers/llm/engine/app/mls.cpp](transformers/llm/engine/app/mls.cpp)
- [transformers/llm/engine/app/mls_server.cpp](transformers/llm/engine/app/mls_server.cpp)
- [transformers/llm/engine/app/mls_server.hpp](transformers/llm/engine/app/mls_server.hpp)
- [transformers/llm/engine/app/remote_model_downloader.cpp](transformers/llm/engine/app/remote_model_downloader.cpp)
- [transformers/llm/engine/demo/apply_template.cpp](transformers/llm/engine/demo/apply_template.cpp)
- [transformers/llm/engine/demo/embedding_demo.cpp](transformers/llm/engine/demo/embedding_demo.cpp)
- [transformers/llm/engine/demo/llm_demo.cpp](transformers/llm/engine/demo/llm_demo.cpp)
- [transformers/llm/engine/demo/tokenizer_demo.cpp](transformers/llm/engine/demo/tokenizer_demo.cpp)
- [transformers/llm/engine/include/llm/llm.hpp](transformers/llm/engine/include/llm/llm.hpp)
- [transformers/llm/engine/include/llm/reranker.hpp](transformers/llm/engine/include/llm/reranker.hpp)
- [transformers/llm/engine/src/embedding.cpp](transformers/llm/engine/src/embedding.cpp)
- [transformers/llm/engine/src/llm.cpp](transformers/llm/engine/src/llm.cpp)
- [transformers/llm/engine/src/llmconfig.hpp](transformers/llm/engine/src/llmconfig.hpp)
- [transformers/llm/engine/src/omni.cpp](transformers/llm/engine/src/omni.cpp)
- [transformers/llm/engine/src/omni.hpp](transformers/llm/engine/src/omni.hpp)
- [transformers/llm/engine/src/sampler.cpp](transformers/llm/engine/src/sampler.cpp)
- [transformers/llm/engine/src/sampler.hpp](transformers/llm/engine/src/sampler.hpp)
- [transformers/llm/engine/src/speculative_decoding/eagle.cpp](transformers/llm/engine/src/speculative_decoding/eagle.cpp)
- [transformers/llm/engine/src/speculative_decoding/generate.cpp](transformers/llm/engine/src/speculative_decoding/generate.cpp)
- [transformers/llm/engine/src/speculative_decoding/lookahead.cpp](transformers/llm/engine/src/speculative_decoding/lookahead.cpp)
- [transformers/llm/engine/src/speculative_decoding/mtp.cpp](transformers/llm/engine/src/speculative_decoding/mtp.cpp)
- [transformers/llm/engine/src/tokenizer/jinja.hpp](transformers/llm/engine/src/tokenizer/jinja.hpp)
- [transformers/llm/engine/tools/bench_ttfa.py](transformers/llm/engine/tools/bench_ttfa.py)

</details>



## Purpose and Scope

This document describes the architecture of MNN's Large Language Model (LLM) runtime engine, which provides high-performance inference for transformer-based language models. The LLM engine is built on top of MNN's Module API (see [Express API and Computation Graphs](#2.3)) and provides specialized components for autoregressive text generation, KV cache management, speculative decoding, and multimodal processing.

For information about exporting LLM models to MNN format, see [LLM Model Export Pipeline](#5.4). For details on mobile LLM applications, see [iOS LLM Chat Application](#8.1) and [Android LLM Chat Application](#8.2).

## Core Architecture Overview

The LLM engine is centered around the `Llm` class, which orchestrates model loading, inference execution, and text generation. The architecture separates concerns between model execution (forward passes), text processing (tokenization/sampling), and generation strategies.

### Class Hierarchy and Component Relationships

```mermaid
graph TB
    Llm["Llm<br/>transformers/llm/engine/src/llm.cpp"]
    Embedding["Embedding<br/>transformers/llm/engine/src/embedding.cpp"]
    Omni["Omni<br/>transformers/llm/engine/src/omni.cpp"]
    
    subgraph "Core_Components"
        LlmConfig["LlmConfig<br/>llmconfig.hpp"]
        LlmContext["LlmContext<br/>llm.hpp:104-130"]
        KVMeta["KVMeta<br/>kvmeta.hpp"]
    end
    
    subgraph "Processing_Components"
        Tokenizer["Tokenizer<br/>tokenizer.hpp"]
        DiskEmbedding["DiskEmbedding<br/>diskembedding.hpp"]
        Sampler["Sampler<br/>sampler.hpp"]
    end
    
    subgraph "Module_System"
        Module["Module<br/>MNN/expr/Module.hpp"]
        RuntimeManager["RuntimeManager<br/>Express::Executor::RuntimeManager"]
        ModulePool["mModulePool<br/>map&lt;pair&lt;int,bool&gt;, Module&gt;"]
    end
    
    subgraph "Generation_Strategies"
        Generation["Generation<br/>Base class"]
        ArGeneration["ArGeneration<br/>Autoregressive"]
        LookaheadGeneration["LookaheadGeneration<br/>N-gram speculation"]
        MtpGeneration["MtpGeneration<br/>Multi-token prediction"]
        EagleGeneration["EagleGeneration<br/>Tree-based drafting"]
    end
    
    Llm --> LlmConfig
    Llm --> LlmContext
    Llm --> KVMeta
    Llm --> Tokenizer
    Llm --> DiskEmbedding
    Llm --> Sampler
    Llm --> Module
    Llm --> RuntimeManager
    Llm --> ModulePool
    Llm --> Generation
    
    Embedding -.inherits.-> Llm
    Omni -.inherits.-> Llm
    
    Generation <|-- ArGeneration
    Generation <|-- LookaheadGeneration
    Generation <|-- MtpGeneration
    Generation <|-- EagleGeneration
```

**Sources:** [transformers/llm/engine/include/llm/llm.hpp:104-206](), [transformers/llm/engine/src/llm.cpp:33-130]()

### Llm Class Structure

The `Llm` class maintains several key data structures:

| Member | Type | Purpose |
|--------|------|---------|
| `mConfig` | `shared_ptr<LlmConfig>` | Configuration including model paths, backend settings, generation parameters |
| `mContext` | `shared_ptr<LlmContext>` | Runtime state including tokens, timing, generation status |
| `mMeta` | `shared_ptr<KVMeta>` | KV cache metadata for managing memory |
| `mModule` | `shared_ptr<Module>` | Primary MNN module for model inference |
| `mModulePool` | `std::map<std::pair<int, bool>, std::shared_ptr<Module>>` | Pool of cloned modules for different sequence lengths |
| `mRuntimeManager` | `shared_ptr<RuntimeManager>` | Backend runtime configuration and execution |
| `mSampler` | `shared_ptr<Sampler>` | Token sampling logic (greedy, top-p, top-k, etc.) |

**Sources:** [transformers/llm/engine/include/llm/llm.hpp:132-225](), [transformers/llm/engine/src/llm.cpp:1111-1131]()

## Initialization and Loading

### Factory Method and Configuration

The LLM engine uses a factory pattern for instantiation based on model capabilities defined in `llm_config.json`:

```mermaid
graph LR
    createLLM["Llm::createLLM(config_path)"]
    loadConfig["LlmConfig(config_path)"]
    checkType{"is_visual() ||<br/>is_audio() ||<br/>has_talker()?"}
    createOmni["new Omni(config)"]
    createLlm["new Llm(config)"]
    
    createLLM --> loadConfig
    loadConfig --> checkType
    checkType -->|Yes| createOmni
    checkType -->|No| createLlm
```

**Sources:** [transformers/llm/engine/src/llm.cpp:87-96]()

### Load Process

The `load()` method performs initialization in several stages:

```mermaid
graph TB
    load["Llm::load()"]
    initRuntime["initRuntime()<br/>Create backend runtime"]
    loadTokenizer["Load Tokenizer<br/>SentencePiece/Tiktoken"]
    loadEmbedding["DiskEmbedding<br/>On-demand weight loading"]
    loadModule["Module::load()<br/>Load MNN model"]
    setSpeculative["setSpeculativeConfig()<br/>Check speculative support"]
    createStrategy["GenerationStrategyFactory::create()"]
    cloneModules["Clone modules for module pool"]
    
    load --> initRuntime
    initRuntime --> loadTokenizer
    loadTokenizer --> loadEmbedding
    loadEmbedding --> loadModule
    loadModule --> setSpeculative
    setSpeculative --> createStrategy
    createStrategy --> cloneModules
```

**Sources:** [transformers/llm/engine/src/llm.cpp:237-371]()

### Runtime Initialization

The `initRuntime()` method configures the MNN backend based on configuration:

```cpp
// Backend type conversion [transformers/llm/engine/src/llm.cpp:37-53]
static MNNForwardType backend_type_convert(const std::string& type_str) {
    if (type_str == "cpu") return MNN_FORWARD_CPU;
    if (type_str == "metal") return MNN_FORWARD_METAL;
    // ...
}

// Schedule configuration [transformers/llm/engine/src/llm.cpp:167-190]
ScheduleConfig config;
config.type      = backend_type_convert(mConfig->backend_type());
config.numThread = mConfig->thread_num();
// ...
mRuntimeManager.reset(Executor::RuntimeManager::createRuntimeManager(config));
```

The runtime is configured with hints for attention operations, memory management, and KV cache handling via `setRuntimeHint`:

| Hint | Purpose |
|------|---------|
| `ATTENTION_OPTION` | Quantization mode for attention (0=float, 8=legacy, 9/10=optimized) |
| `KVCACHE_INFO` | Pointer to `KVMeta` for cache management |
| `USE_CACHED_MMAP` | Enable cached memory mapping for weights |
| `EXTERNAL_PATH_KVCACHE_DIR` | Directory for KV cache disk storage |
| `EXTERNAL_PATH_PREFIXCACHE_DIR` | Directory for prefix cache storage |

**Sources:** [transformers/llm/engine/src/llm.cpp:158-209]()

### Module Pool Management

The LLM engine maintains a pool of cloned modules optimized for different sequence lengths (chunks) to improve execution efficiency:

```mermaid
graph TB
    ModulePool["mModulePool<br/>map&lt;pair&lt;seqLen, allLogits&gt;, Module&gt;"]
    
    BaseModule["Base Module<br/>Loaded from .mnn file"]
    PrefillModule["Prefill Module<br/>key=(100, false/true)"]
    DecodeModule["Decode Module<br/>key=(1, false)"]
    SpecModule["Speculative Module<br/>key=(draftLength+1, true)"]
    
    BaseModule --> PrefillModule
    BaseModule --> DecodeModule
    BaseModule --> SpecModule
    
    PrefillModule --> ModulePool
    DecodeModule --> ModulePool
    SpecModule --> ModulePool
    
    Note1["Modules share weights<br/>but have independent sessions"]
    Note2["Enables batch size optimization<br/>per sequence length"]
```

**Sources:** [transformers/llm/engine/src/llm.cpp:316-330](), [transformers/llm/engine/src/llm.cpp:453-470]()

## Execution Flow

### Forward Pass Architecture

The forward pass goes through multiple levels of abstraction to handle both prompt prefilling and token decoding:

```mermaid
graph TB
    response["response(string/ChatMessages)"]
    generate["generate(vector&lt;int&gt;)"]
    forwardVec["forwardVec(VARP input_embeds)"]
    forwardRaw["forwardRaw(hiddenState, mask, inputPos)"]
    selectModule["Select from mModulePool<br/>based on seq_len and all_logits"]
    moduleForward["Module::onForward(inputs)"]
    
    response --> generate
    generate --> forwardVec
    forwardVec --> forwardRaw
    forwardRaw --> selectModule
    selectModule --> moduleForward
    
    embedding["embedding(input_ids)<br/>DiskEmbedding"]
    genMask["gen_attention_mask(seq_len)"]
    genPos["gen_position_ids(seq_len)"]
    
    generate --> embedding
    forwardRaw --> genMask
    forwardRaw --> genPos
    
    kvUpdate["KVMeta::sync()<br/>Update cache state"]
    moduleForward --> kvUpdate
```

**Sources:** [transformers/llm/engine/src/llm.cpp:453-555](), [transformers/llm/engine/src/llm.cpp:574-668]()

### Chunked Processing

For long sequences that exceed `mBlockSize`, the input is split into chunks to maintain compatibility with hardware constraints and memory limits:

```mermaid
graph LR
    Input["Input sequence<br/>length = N"]
    Check{"N > mBlockSize?"}
    Split["Split into chunks<br/>size = mBlockSize"]
    ProcessChunks["Process each chunk<br/>via forwardRaw()"]
    SinglePass["Single forward pass"]
    
    Input --> Check
    Check -->|Yes| Split
    Check -->|No| SinglePass
    Split --> ProcessChunks
```

**Sources:** [transformers/llm/engine/src/llm.cpp:581-668]()

## KV Cache Management

### KVMeta Structure

The `KVMeta` structure (defined in `kvmeta.hpp`) tracks KV cache state across forward passes, including previous tokens, tokens to add, and tokens to remove.

The `sync()` method updates the state after a forward pass:

```cpp
// transformers/llm/engine/src/llm.cpp:36-46 (in kvmeta.hpp logic)
void KVMeta::sync() {
    int revertNumber = 0;
    for (int i = 0; i < n_reserve; ++i) {
        revertNumber += reserve[2*i+1];
    }
    previous = previous - remove + add + revertNumber;
    n_reserve = 0;
    reserve = nullptr;
    remove = 0;
    add = 0;
}
```

### Prefix Caching

Prefix caching allows saving and loading KV cache to disk to speed up multi-turn conversations:

```cpp
// transformers/llm/engine/src/llm.cpp:989-1010
bool Llm::setPrefixCacheFile(const std::string& filename, int flag) {
    mPrefixCacheFileName = filename;
    mPrefixCacheMode = true;
    // ...
    return mIsPrefixFileExist;
}
```

**Sources:** [transformers/llm/engine/src/llm.cpp:989-1010](), [transformers/llm/engine/src/llm.cpp:772-885]()

## Generation Strategies

The LLM engine supports multiple text generation strategies through a factory pattern in `generate.cpp`:

```mermaid
graph TB
    Factory["GenerationStrategyFactory::create()"]
    
    CheckSpec{"canSpecDecode(mModule)"}
    CheckType{"config-&gt;speculative_type()"}
    
    ArGen["ArGeneration<br/>Standard autoregressive"]
    LookaheadGen["LookaheadGeneration<br/>N-gram matching"]
    MtpGen["MtpGeneration<br/>Multi-token prediction"]
    EagleGen["EagleGeneration<br/>Tree-based drafting"]
    
    Factory --> CheckSpec
    CheckSpec -->|false| ArGen
    CheckSpec -->|true| CheckType
    CheckType -->|"lookahead"| LookaheadGen
    CheckType -->|"mtp"| MtpGen
    CheckType -->|"eagle"| EagleGen
    CheckType -->|other| ArGen
```

**Sources:** [transformers/llm/engine/src/speculative_decoding/generate.cpp:19-39]()

### Speculative Decoding Strategies

1.  **ArGeneration**: Standard token-by-token generation [transformers/llm/engine/src/speculative_decoding/generate.cpp:41-116]().
2.  **LookaheadGeneration**: Uses n-gram matching from prompt history to draft future tokens [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:46-232]().
3.  **MtpGeneration**: Multi-token prediction using specialized model heads [transformers/llm/engine/src/speculative_decoding/mtp.cpp:18-113]().
4.  **EagleGeneration**: Tree-based drafting where multiple paths are explored and verified in parallel via `TokenTree` [transformers/llm/engine/src/speculative_decoding/eagle.cpp:115-210]().

## Multimodal Extensions

### Omni Class Architecture

The `Omni` class extends `Llm` to support vision and audio inputs, managing additional modules for encoding non-text data:

```mermaid
graph TB
    Omni["Omni<br/>Inherits from Llm"]
    
    subgraph "Additional_Modules"
        VisionModule["mVisionModule<br/>Image encoder"]
        AudioModule["mAudioModule<br/>Audio encoder"]
        Talker["mTalker<br/>TTS generation"]
    end
    
    subgraph "Processing_Pipeline"
        ImageProcess["visionProcess()<br/>Resize/normalize"]
        AudioProcess["audioProcess()<br/>Waveform encoding"]
        EmbedInject["Inject embeddings<br/>at special tokens"]
    end
    
    Omni --> VisionModule
    Omni --> AudioModule
    Omni --> Talker
    
    VisionModule --> ImageProcess
    AudioModule --> AudioProcess
```

**Sources:** [transformers/llm/engine/src/omni.hpp:146-182](), [transformers/llm/engine/src/omni.cpp:59-151]()

### Talker TTS Integration

The `Talker` class provides text-to-speech capabilities using a DiT (Diffusion Transformer) model and a BigVGAN vocoder, supporting asynchronous streaming via `ditWorkerLoop` and `vocoderWorkerLoop`:

```cpp
// transformers/llm/engine/src/omni.cpp:887-892
VARP Talker::token2wav(const std::vector<int>& codec_tokens) {
    auto mel = ditForward(codec_tokens.size(), codec_tokens.data());
    auto wav = bigvganForward(mel);
    return wav;
}
```

**Sources:** [transformers/llm/engine/src/omni.hpp:73-144](), [transformers/llm/engine/src/omni.cpp:750-1002]()

## MLS Server and API

The MNN LLM Server (`mls_server.cpp`) provides an OpenAI-compatible HTTP API for local LLM inference, including support for streaming responses.

| Component | Entity Name | Role |
|-----------|-------------|------|
| Server | `MlsServer` | Handles HTTP requests and lifecycle |
| API Handler | `MlsServer::handleChatCompletion` | Implements OpenAI chat completion spec |
| Streaming | `MlsServer::handleChatCompletionStream` | Supports SSE (Server-Sent Events) |

**Sources:** [transformers/llm/engine/app/mls_server.cpp](), [transformers/llm/engine/app/mls_server.hpp]()

---

# Page: Model Loading and Configuration

# Model Loading and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/exec/PoseNames.hpp](demo/exec/PoseNames.hpp)
- [demo/exec/README.md](demo/exec/README.md)
- [demo/exec/multiPose.cpp](demo/exec/multiPose.cpp)
- [source/core/WrapExecution.cpp](source/core/WrapExecution.cpp)
- [tools/audio/test/CMakeLists.txt](tools/audio/test/CMakeLists.txt)
- [transformers/llm/engine/demo/embedding_demo.cpp](transformers/llm/engine/demo/embedding_demo.cpp)
- [transformers/llm/engine/demo/llm_demo.cpp](transformers/llm/engine/demo/llm_demo.cpp)
- [transformers/llm/engine/include/llm/llm.hpp](transformers/llm/engine/include/llm/llm.hpp)
- [transformers/llm/engine/include/llm/reranker.hpp](transformers/llm/engine/include/llm/reranker.hpp)
- [transformers/llm/engine/src/diskembedding.cpp](transformers/llm/engine/src/diskembedding.cpp)
- [transformers/llm/engine/src/diskembedding.hpp](transformers/llm/engine/src/diskembedding.hpp)
- [transformers/llm/engine/src/embedding.cpp](transformers/llm/engine/src/embedding.cpp)
- [transformers/llm/engine/src/kvmeta.hpp](transformers/llm/engine/src/kvmeta.hpp)
- [transformers/llm/engine/src/llm.cpp](transformers/llm/engine/src/llm.cpp)
- [transformers/llm/engine/src/llmconfig.hpp](transformers/llm/engine/src/llmconfig.hpp)
- [transformers/llm/engine/src/omni.cpp](transformers/llm/engine/src/omni.cpp)
- [transformers/llm/engine/src/omni.hpp](transformers/llm/engine/src/omni.hpp)
- [transformers/llm/engine/src/speculative_decoding/dflash.cpp](transformers/llm/engine/src/speculative_decoding/dflash.cpp)
- [transformers/llm/engine/src/speculative_decoding/eagle.cpp](transformers/llm/engine/src/speculative_decoding/eagle.cpp)
- [transformers/llm/engine/src/speculative_decoding/generate.cpp](transformers/llm/engine/src/speculative_decoding/generate.cpp)
- [transformers/llm/engine/src/speculative_decoding/generate.hpp](transformers/llm/engine/src/speculative_decoding/generate.hpp)
- [transformers/llm/engine/src/speculative_decoding/lookahead.cpp](transformers/llm/engine/src/speculative_decoding/lookahead.cpp)
- [transformers/llm/engine/src/speculative_decoding/mtp.cpp](transformers/llm/engine/src/speculative_decoding/mtp.cpp)
- [transformers/llm/engine/src/tokenizer/tokenizer.cpp](transformers/llm/engine/src/tokenizer/tokenizer.cpp)
- [transformers/llm/engine/src/tokenizer/tokenizer.hpp](transformers/llm/engine/src/tokenizer/tokenizer.hpp)
- [transformers/llm/engine/tools/bench_ttfa.py](transformers/llm/engine/tools/bench_ttfa.py)
- [transformers/llm/export/llmexport.py](transformers/llm/export/llmexport.py)
- [transformers/llm/export/utils/audio.py](transformers/llm/export/utils/audio.py)
- [transformers/llm/export/utils/config.py](transformers/llm/export/utils/config.py)
- [transformers/llm/export/utils/hqq_quantizer.py](transformers/llm/export/utils/hqq_quantizer.py)
- [transformers/llm/export/utils/mnn_converter.py](transformers/llm/export/utils/mnn_converter.py)
- [transformers/llm/export/utils/model.py](transformers/llm/export/utils/model.py)
- [transformers/llm/export/utils/model_mapper.py](transformers/llm/export/utils/model_mapper.py)
- [transformers/llm/export/utils/omni_quantizer.py](transformers/llm/export/utils/omni_quantizer.py)
- [transformers/llm/export/utils/smooth_quantizer.py](transformers/llm/export/utils/smooth_quantizer.py)
- [transformers/llm/export/utils/tokenizer.py](transformers/llm/export/utils/tokenizer.py)
- [transformers/llm/export/utils/transformers.py](transformers/llm/export/utils/transformers.py)
- [transformers/llm/export/utils/vision.py](transformers/llm/export/utils/vision.py)

</details>



This document describes how MNN loads LLM models and their associated configuration files at runtime. It covers the configuration system (`LlmConfig`), model file organization, the loading sequence in `Llm::load()`, runtime/backend initialization, and the disk-based embedding system for memory efficiency.

**Related Pages**: For model export and conversion, see [5.4 LLM Model Export Pipeline](). For the overall LLM engine architecture, see [7.1 LLM Engine Architecture](). For quantization techniques used during export, see [5.3 Quantization Techniques]().

---

## Configuration System Overview

MNN's LLM runtime uses a dual-configuration system consisting of `llm_config.json` (model metadata) and `config.json` (runtime settings). The `LlmConfig` class manages both files and provides typed accessors for all configuration parameters. During export, the `LlmExporter` and `LlmModel` classes bridge the gap between HuggingFace configurations and MNN's runtime format.

```mermaid
graph TB
    subgraph "Configuration Files"
        LlmConfigFile["llm_config.json<br/>(Model Metadata)"]
        RuntimeConfigFile["config.json<br/>(Runtime Settings)"]
        ContextFile["context.json<br/>(Optional Jinja Context)"]
    end
    
    subgraph "LlmConfig Class"
        RapidJsonWrapper["ujson::json<br/>config_"]
        MllmConfig["mllm_config_<br/>(Multimodal Settings)"]
        
        subgraph "Accessor Methods"
            ModelPaths["llm_model()<br/>llm_weight()<br/>tokenizer_file()"]
            BackendConfig["backend_type()<br/>thread_num()<br/>precision()"]
            QuantConfig["is_visual()<br/>is_audio()<br/>has_talker()"]
            AdvancedConfig["reuse_kv()<br/>use_mmap()<br/>kvcache_mmap()"]
        end
    end
    
    subgraph "Usage"
        LlmConstructor["Llm::Llm(config)"]
        LoadMethod["Llm::load()"]
        SetConfig["Llm::set_config(json)"]
    end
    
    LlmConfigFile --> RapidJsonWrapper
    RuntimeConfigFile --> RapidJsonWrapper
    ContextFile --> RapidJsonWrapper
    
    RapidJsonWrapper --> ModelPaths
    RapidJsonWrapper --> BackendConfig
    RapidJsonWrapper --> QuantConfig
    RapidJsonWrapper --> AdvancedConfig
    
    MllmConfig --> BackendConfig
    
    ModelPaths --> LlmConstructor
    BackendConfig --> LoadMethod
    QuantConfig --> LoadMethod
    AdvancedConfig --> SetConfig
```

**Sources**: [transformers/llm/engine/src/llmconfig.hpp:48-99](), [transformers/llm/engine/src/llm.cpp:125-152](), [transformers/llm/export/utils/config.py:10-31]()

---

## Model File Structure

After exporting a model using `llmexport.py`, the following files are generated in the destination directory:

| File | Purpose | Created By | Used At Runtime |
|------|---------|------------|-----------------|
| `llm.mnn` | MNN model graph (FlatBuffer) | `MNNConverter` | Yes - loaded by `Module::load` |
| `llm.mnn.weight` | Quantized model weights (external) | `MNNConverter` | Yes - mapped via `setExternalFile` |
| `llm_config.json` | Model metadata (hidden_size, layer_nums, etc.) | `LlmExporter` | Yes - parsed by `LlmConfig` |
| `config.json` | Runtime configuration (backend, threads, etc.) | `LlmExporter` | Yes - parsed by `LlmConfig` |
| `tokenizer.txt` | Tokenizer vocabulary | `LlmTokenizer` | Yes - loaded by `Tokenizer` |
| `embeddings_bf16.bin` or `embeddings_int*.bin` | Token embeddings | `LlmExporter` | Yes - loaded by `DiskEmbedding` |

**Sources**: [transformers/llm/export/llmexport.py:39-51](), [transformers/llm/engine/src/llmconfig.hpp:101-149]()

---

## Model Loading Sequence

The `Llm::load()` method orchestrates the complete model initialization process. This includes runtime setup, tokenizer loading, embedding initialization, and MNN module creation. For multimodal models, `Omni::load()` extends this by loading visual and audio modules.

```mermaid
graph TB
    CreateLLM["Llm::createLLM(config_path)"]
    Constructor["Llm::Llm(config)"]
    LoadMethod["Llm::load()"]
    
    subgraph "Initialization Steps"
        InitRuntime["initRuntime()<br/>Create RuntimeManager"]
        LoadTokenizer["Tokenizer::createTokenizer()<br/>Load tokenizer.txt"]
        LoadDiskEmbed["DiskEmbedding::DiskEmbedding()<br/>Map embedding file"]
        LoadSampler["Sampler::createSampler()<br/>Sampling strategy"]
        
        LoadModule["Module::load()<br/>Load llm.mnn"]
        SetExternalFile["setExternalFile()<br/>Map llm.mnn.weight"]
        
        LoadMultimodal["Omni::load()<br/>Load Vision/Audio Modules"]
        SetSpecConfig["setSpeculativeConfig()<br/>Check spec decode"]
    end
    
    CreateLLM --> Constructor
    Constructor --> LoadMethod
    
    LoadMethod --> InitRuntime
    InitRuntime --> LoadTokenizer
    LoadTokenizer --> LoadDiskEmbed
    LoadDiskEmbed --> LoadSampler
    
    LoadSampler --> SetExternalFile
    SetExternalFile --> LoadModule
    LoadModule --> LoadMultimodal
    LoadMultimodal --> SetSpecConfig
```

**Key Steps**:

1. **Runtime Initialization**: Creates `RuntimeManager` with backend type, thread count, and backend-specific configurations (power, memory, precision modes) [transformers/llm/engine/src/llm.cpp:189-215]().
2. **Tokenizer Loading**: Instantiates the tokenizer from `tokenizer.txt`. MNN supports specialized templates for models like `gemma4` and `glm_ocr` via Jinja templates [transformers/llm/export/llmexport.py:107-119]().
3. **Disk Embedding**: Creates `DiskEmbedding` object which memory-maps the embedding file. It supports dequantization of `int8` and `int4` formats [transformers/llm/engine/src/diskembedding.cpp:39-60]().
4. **Multimodal Loading**: In `Omni::load()`, additional modules for vision and audio are loaded into a separate `mProcessorRuntimeManager` to isolate execution from the main LLM [transformers/llm/engine/src/omni.cpp:106-166]().

**Sources**: [transformers/llm/engine/src/llm.cpp:87-96](), [transformers/llm/engine/src/omni.cpp:99-169](), [transformers/llm/engine/src/llm.cpp:237-371]()

---

## Runtime and Backend Configuration

### Runtime Hints Configuration

The `setRuntimeHint()` method configures advanced runtime behaviors through `RuntimeManager` hints. This is critical for optimizing attention and memory usage.

| Hint | Configuration Key | Purpose |
|------|-------------------|---------|
| `ATTENTION_OPTION` | `attention_mode` | Attention implementation (e.g., Flash Attention, quantized QKV) [transformers/llm/engine/src/llm.cpp:165-171]() |
| `EXTERNAL_PATH_KVCACHE_DIR`| `kvcache_mmap` | KV cache disk path for memory offloading [transformers/llm/engine/src/llm.cpp:176-178]() |
| `DYNAMIC_QUANT_OPTIONS` | `dynamic_option` | Configuration for dynamic weight quantization [transformers/llm/engine/src/llm.cpp:186]() |
| `USE_CACHED_MMAP` | `use_cached_mmap` | Enable caching for memory-mapped weights [transformers/llm/engine/src/llm.cpp:172-174]() |

**Sources**: [transformers/llm/engine/src/llm.cpp:158-193]()

---

## DiskEmbedding System

The `DiskEmbedding` class enables on-demand loading of token embeddings from disk, reducing runtime memory usage significantly. It handles dequantization of `int8` and `int4` weights on-the-fly.

```mermaid
graph TB
    subgraph "DiskEmbedding Code Entity Mapping"
        C_DiskEmbedding["DiskEmbedding Class"]
        F_embedding["DiskEmbedding::embedding()"]
        F_seek_read["DiskEmbedding::seek_read()"]
        F_q41["q41_dequant_ref()"]
        F_q81["q81_dequant_ref()"]
    end
    
    subgraph "Data Flow"
        InputIDs["input_ids (std::vector<int>)"]
        WeightFile["embedding_file (Disk)"]
        AlphaData["mAlpha (Scales/ZeroPoints)"]
        OutputBuffer["dst (float*)"]
    end
    
    InputIDs --> F_embedding
    WeightFile --> F_seek_read
    F_seek_read --> F_embedding
    AlphaData --> F_embedding
    
    F_embedding --> F_q41
    F_embedding --> F_q81
    F_q41 --> OutputBuffer
    F_q81 --> OutputBuffer
```

### Dequantization Logic
For quantized embeddings, `DiskEmbedding` uses scale and zero-point information (stored in `mAlpha`) to reconstruct float values. It supports both symmetric and asymmetric quantization:
- **Asymmetric (int4)**: Uses `q41_dequant_ref` where `dst = (src - 8) * scale` [transformers/llm/engine/src/diskembedding.cpp:142]().
- **Symmetric (int8)**: Uses `q81_dequant_ref` where `dst = src * scale` [transformers/llm/engine/src/diskembedding.cpp:157]().

**Sources**: [transformers/llm/engine/src/diskembedding.cpp:16-32](), [transformers/llm/engine/src/diskembedding.cpp:117-175]()

---

## Tokenizer Integration

MNN utilizes `LlmTokenizer` (Python) for export and a C++ `Tokenizer` for runtime. The export process captures HuggingFace `chat_template` and converts it to Jinja format for MNN's internal prompt engine.

### Tokenizer Entity Mapping
```mermaid
graph LR
    subgraph "Python Export Space"
        P_Tokenizer["LlmTokenizer (Python)"]
        P_ChatTemplate["apply_chat_template()"]
        P_StopIds["stop_ids list"]
    end
    
    subgraph "C++ Runtime Space"
        C_Tokenizer["Tokenizer Class (C++)"]
        C_Jinja["Llm::setChatTemplate()"]
        C_Decode["Tokenizer::decode()"]
    end
    
    P_ChatTemplate -->|llm_config.json| C_Jinja
    P_StopIds -->|llm_config.json| C_Tokenizer
```

**Key Features**:
- **Stop Token Detection**: Automatically extracts `eos_token_id` and custom stop sequences like `<|eot_id|>` or `<turn|>` [transformers/llm/export/utils/tokenizer.py:14-61]().
- **Jinja Template Support**: Runtime supports setting chat templates and contexts dynamically via `Llm::setChatTemplate()` [transformers/llm/engine/src/llm.cpp:110-123]().

**Sources**: [transformers/llm/export/llmexport.py:97-120](), [transformers/llm/engine/src/llm.cpp:110-123]()

---

## Configuration Reference (LlmConfig)

The `LlmConfig` class in Python handles the mapping of various model architectures to MNN's unified format. It uses a `ModelMapper` to resolve differences in attribute naming.

| Parameter | Source (HF Config) | Description |
|-----------|-------------------|-------------|
| `hidden_size` | `hidden_size` | Main transformer dimension [transformers/llm/export/utils/config.py:14]() |
| `num_attention_heads`| `num_attention_heads` | Number of Q heads [transformers/llm/export/utils/config.py:15]() |
| `rope_theta` | `rope_theta` / `rope_scaling` | Rotary embedding base frequency [transformers/llm/export/utils/config.py:19]() |
| `sliding_window` | `sliding_window` | Sliding window attention size [transformers/llm/export/utils/config.py:21]() |

**Sources**: [transformers/llm/export/utils/config.py:10-122](), [transformers/llm/export/utils/model_mapper.py:10-46]()

---

# Page: KV Cache Management

# KV Cache Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [express/Expr.cpp](express/Expr.cpp)
- [express/RuntimeAttr.hpp](express/RuntimeAttr.hpp)
- [express/Utils.cpp](express/Utils.cpp)
- [express/module/Module.cpp](express/module/Module.cpp)
- [express/module/PipelineModule.cpp](express/module/PipelineModule.cpp)
- [express/module/StaticModule.cpp](express/module/StaticModule.cpp)
- [include/MNN/expr/Expr.hpp](include/MNN/expr/Expr.hpp)
- [source/backend/cpu/CPUAttention.cpp](source/backend/cpu/CPUAttention.cpp)
- [source/backend/cpu/CPUAttention.hpp](source/backend/cpu/CPUAttention.hpp)
- [source/backend/cpu/CPUKVCacheManager.cpp](source/backend/cpu/CPUKVCacheManager.cpp)
- [source/backend/cpu/CPUKVCacheManager.hpp](source/backend/cpu/CPUKVCacheManager.hpp)
- [source/backend/cpu/compute/TurboQuant.hpp](source/backend/cpu/compute/TurboQuant.hpp)
- [source/core/KVMeta.hpp](source/core/KVMeta.hpp)
- [source/core/Tensor.cpp](source/core/Tensor.cpp)
- [tools/audio/test/CMakeLists.txt](tools/audio/test/CMakeLists.txt)
- [tools/cpp/ExprDebug.hpp](tools/cpp/ExprDebug.hpp)
- [transformers/llm/benchmark/llm_nightly.sh](transformers/llm/benchmark/llm_nightly.sh)
- [transformers/llm/engine/demo/embedding_demo.cpp](transformers/llm/engine/demo/embedding_demo.cpp)
- [transformers/llm/engine/demo/llm_demo.cpp](transformers/llm/engine/demo/llm_demo.cpp)
- [transformers/llm/engine/include/llm/llm.hpp](transformers/llm/engine/include/llm/llm.hpp)
- [transformers/llm/engine/include/llm/reranker.hpp](transformers/llm/engine/include/llm/reranker.hpp)
- [transformers/llm/engine/src/embedding.cpp](transformers/llm/engine/src/embedding.cpp)
- [transformers/llm/engine/src/llm.cpp](transformers/llm/engine/src/llm.cpp)
- [transformers/llm/engine/src/llmconfig.hpp](transformers/llm/engine/src/llmconfig.hpp)
- [transformers/llm/engine/src/omni.cpp](transformers/llm/engine/src/omni.cpp)
- [transformers/llm/engine/src/omni.hpp](transformers/llm/engine/src/omni.hpp)
- [transformers/llm/engine/src/speculative_decoding/eagle.cpp](transformers/llm/engine/src/speculative_decoding/eagle.cpp)
- [transformers/llm/engine/src/speculative_decoding/generate.cpp](transformers/llm/engine/src/speculative_decoding/generate.cpp)
- [transformers/llm/engine/src/speculative_decoding/lookahead.cpp](transformers/llm/engine/src/speculative_decoding/lookahead.cpp)
- [transformers/llm/engine/src/speculative_decoding/mtp.cpp](transformers/llm/engine/src/speculative_decoding/mtp.cpp)
- [transformers/llm/engine/tools/CMakeLists.txt](transformers/llm/engine/tools/CMakeLists.txt)
- [transformers/llm/engine/tools/bench_ttfa.py](transformers/llm/engine/tools/bench_ttfa.py)
- [transformers/llm/engine/tools/llm_bench.cpp](transformers/llm/engine/tools/llm_bench.cpp)
- [transformers/llm/engine/tools/ppl_eval.cpp](transformers/llm/engine/tools/ppl_eval.cpp)
- [transformers/llm/eval/evaluate_perplexity.py](transformers/llm/eval/evaluate_perplexity.py)
- [transformers/llm/eval/llm_eval.py](transformers/llm/eval/llm_eval.py)
- [transformers/llm/export/utils/lora.py](transformers/llm/export/utils/lora.py)

</details>



KV Cache Management in MNN's LLM engine controls the lifecycle of key-value attention caches during inference. This system optimizes memory usage and enables conversation context reuse through operations like cache addition, removal, prefix caching, and memory-mapped offloading.

---

## Core Data Structure: KVMeta

The `KVMeta` structure tracks the state of the KV cache across inference steps. It manages cache size changes, removals, and synchronization with the backend.

```mermaid
graph TB
    subgraph "KVMeta Structure [transformers/llm/engine/include/llm/llm.hpp]"
        Previous["previous<br/>(size_t)<br/>Current cache length"]
        Add["add<br/>(size_t)<br/>Tokens to add"]
        Remove["remove<br/>(size_t)<br/>Tokens to remove"]
        Reserve["reserve<br/>(int*)<br/>Indices to preserve"]
        NReserve["n_reserve<br/>(int)<br/>Reserve array size"]
        FileInfo["file_name / file_flag<br/>Prefix cache I/O"]
        LayerInfo["layer_index / layer_nums<br/>Layer tracking"]
    end
    
    Previous -->|"Updated by"| Sync["sync()"]
    Add --> Sync
    Remove --> Sync
    Reserve --> Sync
    
    Sync -->|"Computes new"| NewPrevious["previous' = previous - remove + add + Σreserve"]
    
    FileInfo -->|"Controls"| DiskIO["Disk Cache I/O"]
    LayerInfo -->|"Tracks"| LayerProgress["Per-layer cache state"]
```

**KVMeta Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `previous` | `size_t` | Current total length of cached tokens. |
| `add` | `size_t` | Number of new tokens to add to cache in next forward pass. |
| `remove` | `size_t` | Number of tokens to remove from cache start. |
| `reserve` | `int*` | Array of [start_index, length] pairs to preserve during removal. |
| `n_reserve` | `int` | Number of reserve pairs (array length / 2). |
| `file_name` | `std::string` | Prefix cache file name for save/load operations. |
| `file_flag` | enum | State of prefix cache operation (e.g., `PendingRead`, `PendingWrite`). |
| `layer_index` | `int` | Current layer being processed during execution. |
| `layer_nums` | `int` | Total number of layers in the model. |

**Sources:** [transformers/llm/engine/include/llm/llm.hpp:28-30](), [transformers/llm/engine/src/llm.cpp:158-183]()

---

## Cache Lifecycle Operations

### Memory Expansion and Layout

MNN provides specialized management for KV caches on the CPU backend via `CPUKVCacheManager`. This component handles the physical layout of caches in memory and their migration to disk.

```mermaid
graph TD
    subgraph "CPUKVCacheManager [source/backend/cpu/CPUKVCacheManager.cpp]"
        Expand["expandKVCacheInMem()"]
        ToDisk["moveKVCacheFromMemToDisk()"]
        Layout["Layout Logic"]
    end

    Expand -->|"Key"| NewKey["Tensor::createDevice<int8_t>"]
    Expand -->|"Value"| NewValue["Tensor::createDevice<int8_t>"]
    
    Layout -->|"FlashAttention"| FAMode["[NumHead, UP_DIV(Max, UpperKV), ...]"]
    Layout -->|"Int8 Quant"| QuantMode["[NumHead, HeadDim/hP, Weight+Scale/Bias]"]
    
    ToDisk -->|"mmap"| MapAddr["mMapKeyAddr / mMapValueAddr"]
    ToDisk -->|"Release"| ReleaseMem["onReleaseBuffer(mPastKey)"]
```

**Implementation Details:**
- **Memory Expansion:** When the cache exceeds its current allocation, `expandKVCacheInMem` allocates new tensors and performs a deep copy of existing head data while zero-initializing new space [source/backend/cpu/CPUKVCacheManager.cpp:20-96]().
- **Disk Migration:** To save memory, `moveKVCacheFromMemToDisk` transfers cached data to memory-mapped files and releases the volatile memory buffers [source/backend/cpu/CPUKVCacheManager.cpp:102-145]().
- **Attention Resizing:** The `CPUAttention::onResize` method triggers KV cache manager updates, setting quantization modes (Int8, TQ3, TQ4) based on runtime hints [source/backend/cpu/CPUAttention.cpp:144-199]().

**Sources:** [source/backend/cpu/CPUKVCacheManager.cpp:20-145](), [source/backend/cpu/CPUKVCacheManager.hpp:1-50](), [source/backend/cpu/CPUAttention.cpp:144-199]()

### Setting Cache Operations

The `Llm::setKVCacheInfo()` method configures pending add/remove operations before each forward pass.

```mermaid
sequenceDiagram
    participant App
    participant Llm [transformers/llm/engine/src/llm.cpp]
    participant KVMeta [transformers/llm/engine/include/llm/llm.hpp]
    participant Backend
    
    App-> prisoners Llm: setKVCacheInfo(add, remove, reserve, n_reserve)
    Llm->>KVMeta: mMeta->add = add
    Llm->>KVMeta: mMeta->remove = remove
    
    App-> prisoners Llm: forwardVec(input_embeds)
    Llm-> prisoners Backend: onExecute() [uses mMeta]
    Backend->>KVMeta: Backend reads mMeta->add/remove
    Llm->>KVMeta: sync()
```

**Sources:** [transformers/llm/engine/include/llm/llm.hpp:158](), [transformers/llm/engine/src/llm.cpp:158-183]()

---

## Runtime Configuration

KV cache behavior is configured through `RuntimeHint` before creating the runtime manager.

### Configuration Parameters

| Hint Key | Purpose | Code Pointer |
|----------|---------|--------------|
| `ATTENTION_OPTION` | Controls KV quantization (int8/int4) and Flash Attention modes. | [transformers/llm/engine/src/llm.cpp:168-171]() |
| `EXTERNAL_PATH_KVCACHE_DIR` | Sets directory for memory-mapped KV cache files (`kvcache_mmap`). | [transformers/llm/engine/src/llm.cpp:176-178]() |
| `EXTERNAL_PATH_PREFIXCACHE_DIR` | Sets directory for saving/loading conversation history prefixes. | [transformers/llm/engine/src/llm.cpp:179-180]() |
| `KVCACHE_INFO` | Passes the `KVMeta` pointer to the backend. | [transformers/llm/engine/src/llm.cpp:188]() |

**Sources:** [transformers/llm/engine/src/llm.cpp:158-192](), [transformers/llm/engine/src/llmconfig.hpp:160-164]()

---

## Prefix Caching

Prefix caching saves frequently-used prompt KV caches to disk for fast reuse across multiple inferences (e.g., system prompts or long instruction contexts).

### Implementation Flow
1. **Directory Setup:** The path is set via `rtg->setExternalPath` using `EXTERNAL_PATH_PREFIXCACHE_DIR` [transformers/llm/engine/src/llm.cpp:179-180]().
2. **File Mapping:** The `Llm::setPrefixCacheFile` method configures the filename in `mMeta` for the backend to handle I/O [transformers/llm/engine/include/llm/llm.hpp:161]().
3. **Reuse Logic:** If `reuse_kv` is enabled in `LlmConfig`, the engine attempts to preserve and match the cache against new prompts [transformers/llm/engine/src/llmconfig.hpp:160-162]().

**Sources:** [transformers/llm/engine/src/llm.cpp:179-180](), [transformers/llm/engine/include/llm/llm.hpp:161](), [transformers/llm/engine/src/llmconfig.hpp:160-162]()

---

## Speculative Decoding Integration

Speculative decoding strategies rely heavily on KV cache manipulation to "undo" rejected draft tokens or manage tree-based attention.

### EAGLE Tree Decoding
EAGLE uses a dedicated `mEagleMeta` to manage KV caches during tree-based draft generation.

- **Draft Masking:** EAGLE calculates a mask for the tree structure and applies it to the KV cache during tree forward passes [transformers/llm/engine/src/speculative_decoding/eagle.cpp:47-72]().
- **Position Tracking:** Tree positions are updated using `mTreePosition` to ensure KV indices align with the logical tree depth [transformers/llm/engine/src/speculative_decoding/eagle.cpp:74-79]().
- **Cache Removal:** After verification, EAGLE sets `mEagleMeta->remove` to clear the rejected branches of the token tree [transformers/llm/engine/src/speculative_decoding/eagle.cpp:136-139]().

### Verification Logic
During verification, the `draftVerify` function iterates through draft tokens. If a token is rejected, the KV cache must be "rolled back" by adjusting the `remove` or `add` counts in the next step [transformers/llm/engine/src/speculative_decoding/generate.cpp:118-160]().

**Sources:** [transformers/llm/engine/src/speculative_decoding/eagle.cpp:28-140](), [transformers/llm/engine/src/speculative_decoding/generate.cpp:118-160]()

---

## Memory Optimization Strategies

### Quantization Modes
The `attention_mode` configuration determines how the KV cache is stored:
- **None:** Full precision (Float32/Float16).
- **Int8:** Key and/or Value stored as 8-bit integers with scaling factors [source/backend/cpu/CPUAttention.cpp:156-167]().
- **TQ3/TQ4:** TurboQuant 3-bit or 4-bit quantization for aggressive memory reduction [source/backend/cpu/CPUAttention.cpp:168-181]().

### Attention Sharing
MNN supports sharing KV caches between layers to reduce memory usage in specific architectures. The `StaticModule` handles this by cloning execution contexts while sharing the underlying KV cache tensors [express/module/StaticModule.cpp:142-148]().

**Sources:** [source/backend/cpu/CPUAttention.cpp:156-184](), [express/module/StaticModule.cpp:142-148](), [transformers/llm/engine/src/llm.cpp:131-151]()

---

# Page: Speculative Decoding Strategies

# Speculative Decoding Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/core/WrapExecution.cpp](source/core/WrapExecution.cpp)
- [tools/audio/test/CMakeLists.txt](tools/audio/test/CMakeLists.txt)
- [transformers/llm/engine/demo/embedding_demo.cpp](transformers/llm/engine/demo/embedding_demo.cpp)
- [transformers/llm/engine/demo/llm_demo.cpp](transformers/llm/engine/demo/llm_demo.cpp)
- [transformers/llm/engine/include/llm/llm.hpp](transformers/llm/engine/include/llm/llm.hpp)
- [transformers/llm/engine/include/llm/reranker.hpp](transformers/llm/engine/include/llm/reranker.hpp)
- [transformers/llm/engine/src/embedding.cpp](transformers/llm/engine/src/embedding.cpp)
- [transformers/llm/engine/src/llm.cpp](transformers/llm/engine/src/llm.cpp)
- [transformers/llm/engine/src/llmconfig.hpp](transformers/llm/engine/src/llmconfig.hpp)
- [transformers/llm/engine/src/omni.cpp](transformers/llm/engine/src/omni.cpp)
- [transformers/llm/engine/src/omni.hpp](transformers/llm/engine/src/omni.hpp)
- [transformers/llm/engine/src/speculative_decoding/dflash.cpp](transformers/llm/engine/src/speculative_decoding/dflash.cpp)
- [transformers/llm/engine/src/speculative_decoding/eagle.cpp](transformers/llm/engine/src/speculative_decoding/eagle.cpp)
- [transformers/llm/engine/src/speculative_decoding/generate.cpp](transformers/llm/engine/src/speculative_decoding/generate.cpp)
- [transformers/llm/engine/src/speculative_decoding/generate.hpp](transformers/llm/engine/src/speculative_decoding/generate.hpp)
- [transformers/llm/engine/src/speculative_decoding/lookahead.cpp](transformers/llm/engine/src/speculative_decoding/lookahead.cpp)
- [transformers/llm/engine/src/speculative_decoding/mtp.cpp](transformers/llm/engine/src/speculative_decoding/mtp.cpp)
- [transformers/llm/engine/src/tokenizer/tokenizer.cpp](transformers/llm/engine/src/tokenizer/tokenizer.cpp)
- [transformers/llm/engine/src/tokenizer/tokenizer.hpp](transformers/llm/engine/src/tokenizer/tokenizer.hpp)
- [transformers/llm/engine/tools/bench_ttfa.py](transformers/llm/engine/tools/bench_ttfa.py)

</details>



This page documents MNN's speculative decoding strategies for accelerating Large Language Model (LLM) inference. Speculative decoding reduces latency by predicting multiple tokens in parallel and verifying them in a single forward pass.

For general LLM engine architecture, see [7.1](). For KV cache management used by these strategies, see [7.3](). For model loading and configuration, see [7.2]().

---

## Overview

MNN implements several generation strategies for LLM token generation:

1.  **Autoregressive (AR)** - Standard one-token-at-a-time generation (baseline). [transformers/llm/engine/src/speculative_decoding/generate.cpp:41-43]()
2.  **Lookahead** - N-gram cache-based draft generation. [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:17-44]()
3.  **MTP (Multi-Token Prediction)** - Uses an auxiliary model to predict multiple tokens based on hidden states. [transformers/llm/engine/src/speculative_decoding/mtp.cpp:14-16]()
4.  **EAGLE** - Tree-based speculative decoding with topology-aware verification. [transformers/llm/engine/src/speculative_decoding/eagle.cpp:24-26]()
5.  **DFlash** - Specialized speculative strategy for optimized flash attention paths. [transformers/llm/engine/src/speculative_decoding/generate.cpp:28-29]()

All strategies share a common interface defined by the `Generation` base class and are instantiated through the `GenerationStrategyFactory`. The active strategy is configured via the `speculative_type` parameter in the model configuration JSON. [transformers/llm/engine/src/speculative_decoding/generate.cpp:19-39]()

---

## Architecture Overview

The following diagram bridges the high-level generation concepts to the specific C++ entities in the MNN LLM engine.

**Generation System Architecture**
```mermaid
graph TB
    subgraph "LLM Core"
        Llm["Llm Class<br/>(llm.hpp)"]
        Context["LlmContext<br/>(llm.hpp)"]
        Config["LlmConfig<br/>(llmconfig.hpp)"]
    end
    
    subgraph "Generation Strategy Factory"
        Factory["GenerationStrategyFactory::create()<br/>(generate.cpp)"]
    end
    
    subgraph "Strategy Implementations (generate.hpp)"
        Base["Generation<br/>(abstract base)"]
        AR["ArGeneration"]
        Lookahead["LookaheadGeneration"]
        MTP["MtpGeneration"]
        Eagle["EagleGeneration"]
    end
    
    subgraph "Common Components"
        DraftVerify["draftVerify()<br/>(generate.cpp)"]
        KVMeta["KVMeta<br/>(kvmeta.hpp)"]
        Sampler["Sampler::sample()<br/>(sampler.cpp)"]
    end
    
    Llm --> Factory
    Llm --> Context
    Llm --> Config
    
    Factory --> Base
    Base --> AR
    Base --> Lookahead
    Base --> MTP
    Base --> Eagle
    
    AR --> Context
    Lookahead --> DraftVerify
    MTP --> DraftVerify
    Eagle --> DraftVerify
    
    DraftVerify --> Sampler
    DraftVerify --> KVMeta
```
Sources: [transformers/llm/engine/include/llm/llm.hpp:104-130](), [transformers/llm/engine/src/speculative_decoding/generate.cpp:19-39](), [transformers/llm/engine/src/speculative_decoding/generate.hpp:1-50]()

---

## Strategy Selection and Factory

The `GenerationStrategyFactory` instantiates the appropriate strategy based on configuration and model capabilities.

**Factory Selection Logic**
```mermaid
graph LR
    Config["LlmConfig<br/>speculative_type()"]
    Factory["GenerationStrategyFactory::create()"]
    CanSpec{"canSpecDecode?"}
    
    AR["ArGeneration"]
    Lookahead["LookaheadGeneration"]
    MTP["MtpGeneration"]
    Eagle["EagleGeneration"]
    
    Config --> Factory
    Factory --> CanSpec
    
    CanSpec -->|"false"| AR
    CanSpec -->|"true + 'lookahead'"| Lookahead
    CanSpec -->|"true + 'mtp'"| MTP
    CanSpec -->|"true + 'eagle'"| Eagle
    CanSpec -->|"true + other"| AR
```

**Key Configuration Parameters (LlmConfig):**

| Parameter | Purpose |
| :--- | :--- |
| `speculative_type` | Strategy selection: `"lookahead"`, `"mtp"`, `"eagle"`, `"dflash"`. |
| `draft_predict_length` | Number of draft tokens to predict. |
| `ngram_match_maxlen` | Max N-gram key length for Lookahead matching. |
| `draft_match_strictness` | Strictness level for Lookahead verification (`high`, `medium`, `low`). |
| `eagle_topk` | Branching factor for EAGLE tree generation. |
| `eagle_depth` | Maximum depth for EAGLE tree generation. |

Sources: [transformers/llm/engine/src/speculative_decoding/generate.cpp:19-39](), [transformers/llm/engine/src/llmconfig.hpp:151-174]()

---

## Autoregressive Generation (Baseline)

`ArGeneration` implements the standard sequential token generation. It samples one token, performs a forward pass for that token, and repeats. [transformers/llm/engine/src/speculative_decoding/generate.cpp:44-116]()

**Algorithm Flow:**
1.  **Sample**: Call `mLlm->sample()` to get the current token from the previous output logits. [transformers/llm/engine/src/speculative_decoding/generate.cpp:63]()
2.  **Update History**: Push the token to `history_tokens` and `output_tokens`. [transformers/llm/engine/src/speculative_decoding/generate.cpp:67-68]()
3.  **Check Stop**: Exit if `mLlm->is_stop()` returns true. [transformers/llm/engine/src/speculative_decoding/generate.cpp:70]()
4.  **Forward**: Call `mLlm->forwardVec({mContext->current_token})` to compute next logits. [transformers/llm/engine/src/speculative_decoding/generate.cpp:88]()
5.  **Context Sync**: Update `gen_seq_len` and `all_seq_len` via `mLlm->updateContext()`. [transformers/llm/engine/src/speculative_decoding/generate.cpp:69]()

Sources: [transformers/llm/engine/src/speculative_decoding/generate.cpp:41-116]()

---

## Lookahead Decoding

`LookaheadGeneration` uses an N-gram cache to predict likely token continuations based on historical patterns in the prompt and generated text. [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:17-44]()

### N-gram Cache Mechanism
The implementation supports two selection rules:
*   **FreqxLen**: Selects drafts based on frequency multiplied by sequence length. [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:35]()
*   **FCFS (First-Come-First-Served)**: Selects the first matching sequence found. [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:37]()

**Generation Loop:**
1.  **Search**: `ngram_cache_search` looks for matching n-grams in `history_tokens`. [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:125-127]()
2.  **Verify**: Perform a parallel forward pass for the entire draft sequence using `mLlm->forwardVec(drafts)`. [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:134]()
3.  **Acceptance**: Call `draftVerify` to determine how many tokens match the model's actual predictions. [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:147]()
4.  **Update**: Add the newly generated/accepted tokens to the N-gram cache via `ngram_cache_update`. [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:152-154]()

Sources: [transformers/llm/engine/src/speculative_decoding/lookahead.cpp:1-160](), [transformers/llm/engine/src/speculative_decoding/ngram.hpp]()

---

## Multi-Token Prediction (MTP)

`MtpGeneration` leverages an auxiliary "MTP" model to predict multiple future tokens simultaneously. [transformers/llm/engine/src/speculative_decoding/mtp.cpp:14-16]()

### MTP Execution Flow
1.  **MTP Load**: Loads the specialized MTP module and clones it into `mMtpModulePool` for different sequence lengths. [transformers/llm/engine/src/speculative_decoding/mtp.cpp:18-38]()
2.  **MTP Forward**: Uses `mtpForward` to generate draft tokens using hidden states from the main LLM. [transformers/llm/engine/src/speculative_decoding/mtp.cpp:51-118]()
3.  **Parallel Verification**: The main LLM verifies the draft tokens in one batch using `mLlm->forwardVec(drafts)`. [transformers/llm/engine/src/speculative_decoding/mtp.cpp:185]()
4.  **Cache Sync**: `mMtpMeta` (a `KVMeta` instance) manages the auxiliary KV cache for the MTP model. [transformers/llm/engine/src/speculative_decoding/mtp.cpp:19-20]()

Sources: [transformers/llm/engine/src/speculative_decoding/mtp.cpp:1-198]()

---

## EAGLE Tree Drafting

`EagleGeneration` implements a tree-based speculation strategy where multiple candidate paths are generated and verified. [transformers/llm/engine/src/speculative_decoding/eagle.cpp:24-26]()

### Tree Generation and Verification
EAGLE utilizes two modules: a main eagle model for decoding and an FC module for hidden state transformation. [transformers/llm/engine/src/speculative_decoding/eagle.cpp:32-37]()

**Code-to-Entity Mapping: EAGLE Strategy**
```mermaid
graph TB
    subgraph "EagleGeneration Class Entities"
        EModule["mEagleModules[0]<br/>(Main EAGLE Module)"]
        FCModule["mEagleModules[1]<br/>(FC Hidden Module)"]
        D2T["mD2t<br/>(Draft-to-Tree Map)"]
        TreePos["mTreePosition<br/>(Tree Position IDs)"]
        Meta["mEagleMeta<br/>(KVMeta instance)"]
    end
    
    subgraph "Execution Flow"
        TopKGen["topkGenerate()<br/>(Tree Construction)"]
        EagleFwd["eagleForwardRaw()<br/>(Verification Forward)"]
    end
    
    TopKGen --> FCModule
    TopKGen --> EModule
    TopKGen --> D2T
    
    EagleFwd --> TreePos
    EagleFwd --> Meta
```

**Key Steps:**
1.  **topkGenerate**: Constructs a `TokenTree` by recursively expanding nodes using the EAGLE model. [transformers/llm/engine/src/speculative_decoding/eagle.cpp:115-172]()
2.  **eagleForwardRaw**: Forwards the generated tree tokens through the main LLM using a specialized attention mask from `getMask`. [transformers/llm/engine/src/speculative_decoding/eagle.cpp:81-90]()
3.  **Position Management**: Tree position IDs are managed via `mTreePosition` and `setPosition` to ensure correct RoPE indexing. [transformers/llm/engine/src/speculative_decoding/eagle.cpp:74-79]()

Sources: [transformers/llm/engine/src/speculative_decoding/eagle.cpp:1-180](), [transformers/llm/engine/src/speculative_decoding/tokentree.hpp]()

---

## Common Draft Verification

The `Generation::draftVerify` function is the shared logic used to validate draft tokens against actual model outputs. [transformers/llm/engine/src/speculative_decoding/generate.cpp:118-160]()

**Verification Logic:**
1.  Iterates through draft tokens.
2.  Calculates the logit offset for the current draft position: `sample_offset = logits->getInfo()->size - (drafts.size() - i_dft + 1) * sample_size`. [transformers/llm/engine/src/speculative_decoding/generate.cpp:125-126]()
3.  Samples a token from the model's logits at that position. [transformers/llm/engine/src/speculative_decoding/generate.cpp:127]()
4.  If the sampled token matches the draft, it is accepted. [transformers/llm/engine/src/speculative_decoding/generate.cpp:139-143]()
5.  If a mismatch or stop token is found, verification terminates, and the sampled token becomes the new "current" token. [transformers/llm/engine/src/speculative_decoding/generate.cpp:130-141]()

Sources: [transformers/llm/engine/src/speculative_decoding/generate.cpp:118-160]()

---

# Page: Multimodal Capabilities

# Multimodal Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/exec/PoseNames.hpp](demo/exec/PoseNames.hpp)
- [demo/exec/README.md](demo/exec/README.md)
- [demo/exec/multiPose.cpp](demo/exec/multiPose.cpp)
- [tools/audio/test/CMakeLists.txt](tools/audio/test/CMakeLists.txt)
- [transformers/llm/engine/demo/embedding_demo.cpp](transformers/llm/engine/demo/embedding_demo.cpp)
- [transformers/llm/engine/demo/llm_demo.cpp](transformers/llm/engine/demo/llm_demo.cpp)
- [transformers/llm/engine/include/llm/llm.hpp](transformers/llm/engine/include/llm/llm.hpp)
- [transformers/llm/engine/include/llm/reranker.hpp](transformers/llm/engine/include/llm/reranker.hpp)
- [transformers/llm/engine/src/diskembedding.cpp](transformers/llm/engine/src/diskembedding.cpp)
- [transformers/llm/engine/src/diskembedding.hpp](transformers/llm/engine/src/diskembedding.hpp)
- [transformers/llm/engine/src/embedding.cpp](transformers/llm/engine/src/embedding.cpp)
- [transformers/llm/engine/src/kvmeta.hpp](transformers/llm/engine/src/kvmeta.hpp)
- [transformers/llm/engine/src/llm.cpp](transformers/llm/engine/src/llm.cpp)
- [transformers/llm/engine/src/llmconfig.hpp](transformers/llm/engine/src/llmconfig.hpp)
- [transformers/llm/engine/src/omni.cpp](transformers/llm/engine/src/omni.cpp)
- [transformers/llm/engine/src/omni.hpp](transformers/llm/engine/src/omni.hpp)
- [transformers/llm/engine/src/speculative_decoding/eagle.cpp](transformers/llm/engine/src/speculative_decoding/eagle.cpp)
- [transformers/llm/engine/src/speculative_decoding/generate.cpp](transformers/llm/engine/src/speculative_decoding/generate.cpp)
- [transformers/llm/engine/src/speculative_decoding/lookahead.cpp](transformers/llm/engine/src/speculative_decoding/lookahead.cpp)
- [transformers/llm/engine/src/speculative_decoding/mtp.cpp](transformers/llm/engine/src/speculative_decoding/mtp.cpp)
- [transformers/llm/engine/tools/bench_ttfa.py](transformers/llm/engine/tools/bench_ttfa.py)
- [transformers/llm/export/llmexport.py](transformers/llm/export/llmexport.py)
- [transformers/llm/export/utils/audio.py](transformers/llm/export/utils/audio.py)
- [transformers/llm/export/utils/config.py](transformers/llm/export/utils/config.py)
- [transformers/llm/export/utils/hqq_quantizer.py](transformers/llm/export/utils/hqq_quantizer.py)
- [transformers/llm/export/utils/mnn_converter.py](transformers/llm/export/utils/mnn_converter.py)
- [transformers/llm/export/utils/model.py](transformers/llm/export/utils/model.py)
- [transformers/llm/export/utils/model_mapper.py](transformers/llm/export/utils/model_mapper.py)
- [transformers/llm/export/utils/omni_quantizer.py](transformers/llm/export/utils/omni_quantizer.py)
- [transformers/llm/export/utils/smooth_quantizer.py](transformers/llm/export/utils/smooth_quantizer.py)
- [transformers/llm/export/utils/tokenizer.py](transformers/llm/export/utils/tokenizer.py)
- [transformers/llm/export/utils/transformers.py](transformers/llm/export/utils/transformers.py)
- [transformers/llm/export/utils/vision.py](transformers/llm/export/utils/vision.py)

</details>



MNN's LLM engine provides comprehensive multimodal support for vision, audio, and text-to-speech capabilities through the `Omni` class and `Talker` class. This system enables large language models to process images, audio inputs, and generate speech outputs alongside text generation.

This document covers the architecture and implementation of multimodal features in MNN. For basic LLM capabilities without multimodal support, see [LLM Engine Architecture](7.1). For model export of multimodal components, see [Multimodal Model Export](5.5).

---

## Architecture Overview

The multimodal system extends the base `Llm` class through two specialized classes: `Omni` for handling vision and audio inputs, and `Talker` for text-to-speech generation.

### Class Hierarchy

```mermaid
graph TB
    Llm["Llm<br/>(Base LLM Engine)"]
    Omni["Omni<br/>(Vision + Audio + TTS)"]
    Talker["Talker<br/>(Text-to-Speech)"]
    
    Llm --> Omni
    Llm --> Talker
    Omni -.owns.-> Talker
    
    Llm --> createLLM["Llm::createLLM()<br/>Factory Method"]
    createLLM --> ConfigCheck{"config->is_visual() ||<br/>config->is_audio() ||<br/>config->has_talker()"}
    ConfigCheck -->|Yes| ReturnOmni["return new Omni()"]
    ConfigCheck -->|No| ReturnLlm["return new Llm()"]
```

**Sources:** [transformers/llm/engine/src/llm.cpp:87-96](), [transformers/llm/engine/src/omni.hpp:73-146]()

The factory method `Llm::createLLM()` automatically instantiates the appropriate class based on configuration flags. When vision, audio, or talker capabilities are detected in the config, an `Omni` instance is created instead of the base `Llm` [transformers/llm/engine/src/llm.cpp:90-94]().

### Omni Class Components

```mermaid
graph LR
    subgraph "Omni Class"
        VisionModule["mVisionModule<br/>(Module)"]
        AudioModule["mAudioModule<br/>(Module)"]
        TalkerInstance["mTalker<br/>(shared_ptr&lt;Talker&gt;)"]
        
        VisionEmbeds["mVisionEmbeddings<br/>(vector&lt;VARP&gt;)"]
        AudioEmbeds["mAudioEmbeddings<br/>(vector&lt;VARP&gt;)"]
        
        ExtraArgs["mExtraArgs<br/>(VARPS)"]
        PositionIds["mPositionIds<br/>(MropeInfo)"]
    end
    
    VisionModule -->|produces| VisionEmbeds
    AudioModule -->|produces| AudioEmbeds
    
    VisionEmbeds -->|injected into| Embedding["embedding()"]
    AudioEmbeds -->|injected into| Embedding
    PositionIds -->|for Qwen-VL| GenPositionIds["gen_position_ids()"]
```

**Sources:** [transformers/llm/engine/src/omni.hpp:146-184](), [transformers/llm/engine/src/omni.cpp:79-97]()

---

## Vision Processing Pipeline

MNN supports multiple vision encoder architectures with specialized preprocessing for each model family. The vision processing converts images into embedding sequences that are injected into the LLM's token stream.

### Vision Processing Flow

```mermaid
graph TB
    Input["MultimodalPrompt<br/>{prompt_template,<br/>images, audios}"]
    
    Input --> ParseContent["processImageContent()<br/>Extract image placeholders"]
    ParseContent --> LoadImage["Load Image<br/>(from file/HTTP/VARP)"]
    
    LoadImage --> DetectModel{"Detect Vision<br/>Model Type"}
    
    DetectModel -->|Default| DefaultProcess["defaultVisionProcess()<br/>Simple resize + normalize"]
    DetectModel -->|Qwen2-VL| Qwen2Process["qwen2VisionProcess()<br/>Patch-based with windows"]
    DetectModel -->|SmolVLM| SmolProcess["smolvlmVisionProcess()<br/>Grid split + global"]
    DetectModel -->|MiniCPM-V| MiniCPMProcess["minicpmVisionProcess()<br/>Best-size algorithm"]
    DetectModel -->|Gemma4| Gemma4Process["gemma4VisionProcess()<br/>Aspect-ratio resize + pooling"]
    
    DefaultProcess --> VisionModule["mVisionModule->forward()"]
    Qwen2Process --> VisionModule
    SmolProcess --> VisionModule
    MiniCPMProcess --> VisionModule
    Gemma4Process --> VisionModule
    
    VisionModule --> StoreEmbeds["Store in mVisionEmbeddings"]
    StoreEmbeds --> GenTokens["Generate Vision Token IDs<br/>(mVisionPad, mVisionStart, mVisionEnd)"]
    GenTokens --> Return["Return token_ids"]
```

**Sources:** [transformers/llm/engine/src/omni.cpp:172-601]()

### Vision Model Preprocessing Methods

| Method | Models | Key Features | Implementation |
|--------|--------|--------------|----------------|
| `defaultVisionProcess()` | Generic vision models | Simple resize to fixed size, normalize | [transformers/llm/engine/src/omni.cpp:172-191]() |
| `qwen2VisionProcess()` | Qwen2-VL, Qwen2.5-VL | Patch-based (14x14), temporal merging, window attention masks | [transformers/llm/engine/src/omni.cpp:188-378]() |
| `smolvlmVisionProcess()` | SmolVLM, LFM2-VL | Grid splitting with global image, position encoding | [transformers/llm/engine/src/omni.cpp:380-465]() |
| `minicpmVisionProcess()` | MiniCPM-V | Adaptive best-size selection, reordering patches | [transformers/llm/engine/src/omni.cpp:516-601]() |
| `gemma4VisionProcess()` | Gemma4 | Aspect-ratio preserving resize, patch alignment (48px), pooling | [transformers/llm/engine/src/omni.cpp:193-204]() |

**Sources:** [transformers/llm/engine/src/omni.cpp:172-601]()

### Vision Token Generation

After processing, vision embeddings are converted to special token sequences:

```mermaid
graph LR
    VisionEmbeds["Vision Embeddings<br/>(N x hidden_dim)"]
    
    VisionEmbeds --> InsertStart["Insert mVisionStart token"]
    InsertStart --> PadTokens["Insert N x mVisionPad tokens<br/>(placeholders)"]
    PadTokens --> InsertEnd["Insert mVisionEnd token"]
    
    InsertEnd --> FinalTokens["Final Token Sequence<br/>[start, pad...pad, end]"]
    
    FinalTokens --> Inject["Inject into prompt at<br/>image placeholder position"]
```

**Sources:** [transformers/llm/engine/src/omni.cpp:184-190](), [transformers/llm/engine/src/omni.cpp:374-377]()

Configuration parameters from `llm_config.json`:
- `vision_start`: Token ID for vision sequence start (e.g., 151857)
- `vision_end`: Token ID for vision sequence end (e.g., 151858)
- `vision_pad`: Token ID for vision embeddings (e.g., 151859)
- `image_size`: Base image size (e.g., 448)
- `image_mean`: Normalization mean values
- `image_norm`: Normalization standard deviations

**Sources:** [transformers/llm/engine/src/omni.cpp:80-91]()

---

## Audio Processing Pipeline

Audio inputs are processed similarly to vision inputs, converting audio waveforms into embedding sequences.

### Audio Processing Flow

```mermaid
graph TB
    AudioInput["Audio Input<br/>(file path or VARP waveform)"]
    
    AudioInput --> LoadCheck{"Input Type?"}
    LoadCheck -->|File Path| LoadAudio["Load audio file<br/>AUDIO::load()"]
    LoadCheck -->|VARP| UseWaveform["Use waveform directly"]
    
    LoadAudio --> Waveform["Waveform VARP<br/>(samples)"]
    UseWaveform --> Waveform
    
    Waveform --> CalcDuration["Calculate duration<br/>(samples / sample_rate)"]
    CalcDuration --> UpdateContext["Update context->audio_input_s"]
    
    UpdateContext --> AudioModule["mAudioModule->forward(waveform)"]
    AudioModule --> AudioEmbeds["Audio Embeddings<br/>(seq_len, hidden_dim)"]
    
    AudioEmbeds --> StoreEmbeds["Store in mAudioEmbeddings"]
    StoreEmbeds --> GenTokens["Generate Audio Token IDs<br/>(N x mAudioPad)"]
    
    GenTokens --> Return["Return token_ids"]
```

**Sources:** [transformers/llm/engine/src/omni.cpp:790-829]()

### Audio Token Configuration

Similar to vision, audio embeddings are represented by padding tokens:
- `audio_pad`: Token ID for audio embeddings (e.g., 151646)
- Audio duration tracking via `mContext->audio_input_s` and `mContext->audio_us`

**Sources:** [transformers/llm/engine/src/omni.cpp:92-96](), [transformers/llm/engine/src/omni.cpp:807-811]()

---

## Embedding Injection

Multimodal embeddings are injected into the token stream during the `embedding()` function call, replacing padding tokens with actual embeddings.

### Embedding Injection Process

```mermaid
graph TB
    InputIds["Input Token IDs<br/>(with vision/audio pads)"]
    
    InputIds --> CreateBase["Create base embedding tensor<br/>(seq_len x 1 x hidden_size)"]
    CreateBase --> DiskEmbed["mDiskEmbedding->embedding()<br/>(standard text embeddings)"]
    
    DiskEmbed --> ScanTokens["Scan for special tokens"]
    
    ScanTokens --> CheckVision{"Is mVisionPad?"}
    CheckVision -->|Yes| InjectVision["Replace with embedding from<br/>mVisionEmbeddings[visionIdx++]"]
    CheckVision -->|No| CheckAudio{"Is mAudioPad?"}
    
    CheckAudio -->|Yes| InjectAudio["Replace with embedding from<br/>mAudioEmbeddings[audioIdx++]"]
    CheckAudio -->|No| KeepText["Keep text embedding"]
    
    InjectVision --> NextToken["Process next token"]
    InjectAudio --> NextToken
    KeepText --> NextToken
    
    NextToken --> CheckDone{"All tokens<br/>processed?"}
    CheckDone -->|No| ScanTokens
    CheckDone -->|Yes| FinalEmbed["Final Embedding Tensor<br/>(multimodal sequence)"]
```

**Sources:** [transformers/llm/engine/src/omni.cpp:903-961]()

Implementation details from `Omni::embedding()` [transformers/llm/engine/src/omni.cpp:903-961]():

```cpp
// Scan input_ids and replace padding tokens
for (int i = 0; i < input_ids.size(); i++) {
    if (input_ids[i] == mVisionPad) {
        // Inject vision embedding
        ::memcpy(dst + offset, mVisionEmbeddings[vision_index]->readMap<float>() + vision_offset,
                 hidden_size * sizeof(float));
        vision_offset += hidden_size;
        if (vision_offset >= mVisionEmbeddings[vision_index]->getInfo()->size) {
            vision_index++;
            vision_offset = 0;
        }
    } else if (input_ids[i] == mAudioPad) {
        // Inject audio embedding
        // Similar to vision injection
    } else {
        // Standard text embedding from disk
        offset += hidden_size;
    }
}
```

**Sources:** [transformers/llm/engine/src/omni.cpp:921-957]()

---

## Multi-Resolution Position Embeddings (M-RoPE)

For vision-language models like Qwen-VL, MNN supports multi-resolution Rotary Position Embeddings (M-RoPE) that encode spatial information.

### MropeInfo Structure

```mermaid
graph LR
    MropeInfo["MropeInfo Class"]
    
    MropeInfo --> VectorT["mT<br/>(temporal positions)"]
    MropeInfo --> VectorH["mH<br/>(height positions)"]
    MropeInfo --> VectorW["mW<br/>(width positions)"]
    
    VectorT --> PushBack["push_back(t, h, w)<br/>Add 3D position"]
    VectorH --> PushBack
    VectorW --> PushBack
    
    PushBack --> GenPosIds["gen_position_ids()<br/>Create position_ids tensor"]
    GenPosIds --> Shape["Shape: (3, seq_len)<br/>[t_coords, h_coords, w_coords]"]
```

**Sources:** [transformers/llm/engine/src/omni.hpp:23-61]()

### Position ID Generation

```mermaid
graph TB
    CheckMrope{"config->is_mrope()?"}
    
    CheckMrope -->|Yes| Use3D["position_ids shape: (3, seq_len)"]
    CheckMrope -->|No| Use1D["position_ids shape: (1, seq_len)"]
    
    Use3D --> FillCoords["Fill with mPositionIds data:<br/>row 0: temporal<br/>row 1: height<br/>row 2: width"]
    Use1D --> FillSequential["Fill sequentially:<br/>all_seq_len + i"]
    
    FillCoords --> Return["Return position_ids VARP"]
    FillSequential --> Return
```

**Sources:** [transformers/llm/engine/src/omni.cpp:963-989]()

---

## Text-to-Speech (Talker)

The `Talker` class provides text-to-speech capabilities, generating audio waveforms from text tokens.

### Talker Architecture

```mermaid
graph TB
    subgraph "Talker Class Components"
        PreDit["mPreDit<br/>(Pre-DIT Module)"]
        Dit["mDit<br/>(Diffusion Transformer)"]
        Bigvgan["mBigvgan<br/>(Vocoder)"]
        
        TextBos["mTextBos, mTextEos, mTextPad<br/>(Text special tokens)"]
        CodecBos["mCodecBos, mCodecPad<br/>(Audio codec tokens)"]
        
        MelBuffer["mMelBuffer<br/>(Mel spectrogram buffer)"]
        WaveformBuffer["mWaveformBuffer<br/>(Output waveform)"]
        
        PositionIds["mPositionIds<br/>(MropeInfo for 3D pos)"]
        TalkerEmbeds["mTalkerEmbeds<br/>(Embeddings from LLM)"]
    end
    
    PreDit --> Dit
    Dit --> MelBuffer
    MelBuffer --> Bigvgan
    Bigvgan --> WaveformBuffer
    
    TalkerEmbeds -->|input to| PreDit
    PositionIds -->|used in| Forward["gen_position_ids()"]
```

**Sources:** [transformers/llm/engine/src/omni.hpp:73-144]()

### Talker Generation Pipeline

The talker uses a three-stage pipeline:

1. **Pre-DIT**: Prepares embeddings for diffusion [transformers/llm/engine/src/omni.hpp:109]().
2. **DIT (Diffusion Transformer)**: Generates mel spectrograms from codec tokens with denoising [transformers/llm/engine/src/omni.cpp:1332-1382]().
3. **BigVGAN**: Converts mel spectrograms to audio waveforms [transformers/llm/engine/src/omni.cpp:1384-1398]().

Streaming TTS is supported via an asynchronous worker loop [transformers/llm/engine/src/omni.hpp:124-129](), using independent sessions but shared weights [transformers/llm/engine/src/omni.hpp:141-143]().

**Sources:** [transformers/llm/engine/src/omni.cpp:1262-1576](), [transformers/llm/engine/src/omni.hpp:73-144]()

---

## Forward Pass with Multimodal Inputs

The `Omni::forwardRaw()` method extends the base LLM forward pass to support extra arguments and extract multimodal outputs.

### Forward Pass Flow

```mermaid
graph TB
    ForwardRaw["Omni::forwardRaw(<br/>hiddenState, mask, inputPos,<br/>extraArgs)"]
    
    ForwardRaw --> CheckDeepStack{"Has DeepStack<br/>embeddings?"}
    CheckDeepStack -->|Yes| UseExtraArgs["Use mExtraArgs with<br/>DeepStack embeds"]
    CheckDeepStack -->|No| NoExtra["extraArgs = {}"]
    
    UseExtraArgs --> CallBase["Llm::forwardRaw(<br/>hiddenState, mask,<br/>inputPos, extraArgs)"]
    NoExtra --> CallBase
    
    CallBase --> ModuleForward["Module->onForward()"]
    ModuleForward --> Outputs["outputs = [logits,<br/>talker_embeds?, ...]"]
    
    Outputs --> CheckTalker{"Has talker_embeds<br/>output?"}
    CheckTalker -->|Yes| StoreTalker["Store in mTalkerEmbeds"]
    CheckTalker -->|No| Return["Return outputs"]
    
    StoreTalker --> Return
```

**Sources:** [transformers/llm/engine/src/omni.cpp:1003-1020]()

---

## Configuration and Model Loading

### Model Loading Sequence

```mermaid
graph TB
    LoadCall["Omni::load()"]
    
    LoadCall --> LoadBase["Llm::load()<br/>(base LLM + tokenizer)"]
    LoadBase --> SetupRuntimeMgr["Setup mProcessorRuntimeManager<br/>(separate or shared with LLM)"]
    
    SetupRuntimeMgr --> CheckTalker{"config->has_talker()?"}
    CheckTalker -->|Yes| LoadTalker["Load Talker:<br/>mTalker->load()"]
    CheckTalker -->|No| CheckDeepStack
    
    LoadTalker --> CheckDeepStack{"config->has_deepstack()?"}
    CheckDeepStack -->|Yes| InitDeepStack["Initialize mExtraArgs<br/>with zero tensor"]
    CheckDeepStack -->|No| CheckVision
    
    InitDeepStack --> CheckVision{"config->is_visual()?"}
    CheckVision -->|Yes| LoadVisionModule["Load mVisionModule<br/>from visual_model path"]
    CheckVision -->|No| CheckAudio
    
    LoadVisionModule --> CheckAudio{"config->is_audio()?"}
    CheckAudio -->|Yes| LoadAudioModule["Load mAudioModule<br/>from audio_model path"]
    CheckAudio -->|No| Done["Loading complete"]
    
    LoadAudioModule --> Done
```

**Sources:** [transformers/llm/engine/src/omni.cpp:99-169]()

Multimodal processors can use a separate runtime manager (`mProcessorRuntimeManager`) configured via `mllm_config` in `llm_config.json` [transformers/llm/engine/src/omni.cpp:106-133]().

**Sources:** [transformers/llm/engine/src/omni.cpp:99-169]()

---

# Page: Diffusion Model Runtime

# Diffusion Model Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers/diffusion.md](docs/transformers/diffusion.md)
- [project/android/build_64.sh](project/android/build_64.sh)
- [transformers/diffusion/README.md](transformers/diffusion/README.md)
- [transformers/diffusion/engine/CMakeLists.txt](transformers/diffusion/engine/CMakeLists.txt)
- [transformers/diffusion/engine/diffusion_demo.cpp](transformers/diffusion/engine/diffusion_demo.cpp)
- [transformers/diffusion/engine/diffusion_sd35_demo.cpp](transformers/diffusion/engine/diffusion_sd35_demo.cpp)
- [transformers/diffusion/engine/include/diffusion/diffusion.hpp](transformers/diffusion/engine/include/diffusion/diffusion.hpp)
- [transformers/diffusion/engine/include/diffusion/diffusion_sd35.hpp](transformers/diffusion/engine/include/diffusion/diffusion_sd35.hpp)
- [transformers/diffusion/engine/include/diffusion/sana_diffusion.hpp](transformers/diffusion/engine/include/diffusion/sana_diffusion.hpp)
- [transformers/diffusion/engine/include/diffusion/stable_diffusion.hpp](transformers/diffusion/engine/include/diffusion/stable_diffusion.hpp)
- [transformers/diffusion/engine/include/diffusion/wan_diffusion.hpp](transformers/diffusion/engine/include/diffusion/wan_diffusion.hpp)
- [transformers/diffusion/engine/sana_diffusion_demo.cpp](transformers/diffusion/engine/sana_diffusion_demo.cpp)
- [transformers/diffusion/engine/src/diffusion.cpp](transformers/diffusion/engine/src/diffusion.cpp)
- [transformers/diffusion/engine/src/diffusion_sd35.cpp](transformers/diffusion/engine/src/diffusion_sd35.cpp)
- [transformers/diffusion/engine/src/sana_diffusion.cpp](transformers/diffusion/engine/src/sana_diffusion.cpp)
- [transformers/diffusion/engine/src/stable_diffusion.cpp](transformers/diffusion/engine/src/stable_diffusion.cpp)
- [transformers/diffusion/engine/src/tokenizer.cpp](transformers/diffusion/engine/src/tokenizer.cpp)
- [transformers/diffusion/engine/src/tokenizer.hpp](transformers/diffusion/engine/src/tokenizer.hpp)
- [transformers/diffusion/engine/src/wan_diffusion.cpp](transformers/diffusion/engine/src/wan_diffusion.cpp)
- [transformers/diffusion/engine/wan_diffusion_demo.cpp](transformers/diffusion/engine/wan_diffusion_demo.cpp)
- [transformers/diffusion/export/onnx_export.py](transformers/diffusion/export/onnx_export.py)
- [transformers/diffusion/export/wan/wan_alignment.py](transformers/diffusion/export/wan/wan_alignment.py)
- [transformers/diffusion/export/wan/wan_convert_mnn.py](transformers/diffusion/export/wan/wan_convert_mnn.py)
- [transformers/diffusion/export/wan/wan_onnx_export.py](transformers/diffusion/export/wan/wan_onnx_export.py)

</details>



The MNN Diffusion Model Runtime is a specialized solution for deploying high-performance image and video generation models locally on mobile devices, PCs, and IoT hardware [README.md:1-3](). It supports a variety of architectures including Stable Diffusion v1.5, SD3.5, Sana Diffusion, and Wan2.1 Text-to-Video [transformers/diffusion/engine/include/diffusion/diffusion.hpp:25-31]().

## System Architecture

The Diffusion runtime is built upon the MNN core engine, utilizing the Express API and specialized transformer optimizations [docs/transformers/diffusion.md:41-45](). It decomposes complex diffusion pipelines into discrete executable modules managed by the `Diffusion` base class [transformers/diffusion/engine/include/diffusion/diffusion.hpp:33-77]().

### Component Interaction
The following diagram illustrates the relationship between the natural language input and the code entities responsible for processing it within the diffusion pipeline.

**Diffusion Pipeline: Text to Image**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["Prompt Text"]
    end

    subgraph "Code Entity Space"
        Demo["diffusion_demo.cpp"]
        Tok["MNN::DIFFUSION::MtokTokenizer"]
        SD["MNN::DIFFUSION::StableDiffusion"]
        
        subgraph "Model Components"
            TE["text_encoder.mnn"]
            UNet["unet.mnn"]
            VAE["vae_decoder.mnn"]
        end
    end

    Prompt -->|argv| Demo
    Demo -->|encode| Tok
    Tok -->|input_ids| SD
    SD -->|forwardWithResizeCache| TE
    SD -->|forwardWithResizeCache| UNet
    SD -->|forwardWithResizeCache| VAE
    VAE -->|image| Demo
```
Sources: [transformers/diffusion/engine/src/tokenizer.hpp:23-43](), [transformers/diffusion/engine/src/stable_diffusion.cpp:100-119](), [transformers/diffusion/engine/src/stable_diffusion.cpp:162-184](), [docs/transformers/diffusion.md:64-82]()

## Model Support and Export Pipeline

MNN provides a multi-stage export pipeline to convert HuggingFace models into optimized `.mnn` binaries.

### Supported Model Types
The runtime identifies models via the `DiffusionModelType` enum [transformers/diffusion/engine/include/diffusion/diffusion.hpp:25-31]():
*   `STABLE_DIFFUSION_1_5`: Classic SD v1.5 and ChilloutMix.
*   `STABLE_DIFFUSION_TAIYI_CHINESE`: Optimized for Chinese prompts.
*   `SANA_DIFFUSION`: High-efficiency DiT-based model using LLM as text encoder.
*   `WAN2_1_T2V`: Text-to-Video model (Wan 2.1).

### Export Process
1.  **ONNX Export**: Scripts like `onnx_export.py` extract sub-models (Text Encoder, UNet/Transformer, VAE) from `diffusers` pipelines [transformers/diffusion/export/onnx_export.py:71-84](). For Wan2.1, `wan_onnx_export.py` handles specific video dimensions and frame counts [transformers/diffusion/README.md:228-237]().
2.  **MNN Conversion**: The `convert_mnn.py` tool (or specialized variants like `wan_convert_mnn.py`) applies optimizations:
    *   **Weight Quantization**: `--weightQuantBits=8` reduces model size significantly [docs/transformers/diffusion.md:38-39]().
    *   **Transformer Fusion**: `--transformerFuse` enables operator fusion for OpenCL/Metal backends [docs/transformers/diffusion.md:41-45]().

Sources: [transformers/diffusion/export/onnx_export.py:31-68](), [transformers/diffusion/README.md:193-210](), [docs/transformers/diffusion.md:17-46]()

## Runtime Configuration

### Memory Modes
To handle high memory requirements (often >2GB), the runtime supports three strategies via the `mMemoryMode` member [transformers/diffusion/engine/include/diffusion/diffusion.hpp:81-85]():

| Mode | Name | Behavior | Performance |
| :--- | :--- | :--- | :--- |
| `0` | Saving | Models are initialized only when needed and released immediately. | Slowest (Init overhead) |
| `1` | Performance | All models are fully initialized at startup and cached. | Fastest |
| `2` | Balanced | Partial initialization; balances speed and footprint. | Moderate |

### Tokenization
The runtime uses `MtokTokenizer` which wraps the MNN Transformer Tokenizer [transformers/diffusion/engine/src/tokenizer.hpp:23-43]().
*   **Styles**: Supports `kPair` (BPE) and `kSingle` tokenization styles [transformers/diffusion/engine/src/tokenizer.hpp:25-28]().
*   **Build Requirement**: Requires `-DMNN_BUILD_LLM=ON` to load `tokenizer.mtok` files [transformers/diffusion/engine/src/stable_diffusion.cpp:44-47]().

Sources: [docs/transformers/diffusion.md:69-72](), [transformers/diffusion/engine/src/stable_diffusion.cpp:76-80]()

## Sana Diffusion and Advanced Use Cases

Sana is an efficient DiT (Diffusion Transformer) model optimized for MNN [transformers/diffusion/engine/include/diffusion/sana_diffusion.hpp:7-34]().

### Sana Architecture
1.  **Text Encoder**: Uses **Qwen3-0.6B** instead of CLIP for superior semantic understanding [transformers/diffusion/engine/include/diffusion/sana_diffusion.hpp:11-14]().
2.  **Feature Bridge**: Includes `Connector` and `Projector` modules to map LLM features to the DiT space [transformers/diffusion/engine/include/diffusion/sana_diffusion.hpp:16-19]().
3.  **Image Editing (img2img)**: Supports cartoon-style editing by encoding input images via `vae_encoder` before the diffusion process [transformers/diffusion/engine/include/diffusion/sana_diffusion.hpp:85-86]().

**Sana Execution Pipeline**
```mermaid
graph LR
    subgraph "SanaDiffusion::run"
        Input["Prompt/Image"] --> LLM["Qwen3-0.6B (LLM)"]
        LLM --> Conn["Connector/Projector"]
        Conn --> DiT["Diffusion Transformer"]
        DiT --> VAE["VAE Decoder"]
        VAE --> Output["Final Image"]
    end
    
    subgraph "Entities"
        SanaClass["MNN::DIFFUSION::SanaDiffusion"]
        SanaDemo["sana_diffusion_demo.cpp"]
    end
    
    SanaDemo -->|createDiffusion| SanaClass
    SanaClass -->|load| SanaClass
```
Sources: [transformers/diffusion/engine/include/diffusion/sana_diffusion.hpp:45-79](), [transformers/diffusion/engine/src/sana_diffusion.cpp:1-50](), [transformers/diffusion/README.md:127-141]()

## Video Generation (Wan 2.1)

MNN supports Text-to-Video (T2V) via the `WanDiffusion` class [transformers/diffusion/engine/src/wan_diffusion.cpp:1-10]().
*   **Interface**: Implements `runVideo` to handle temporal frame generation [transformers/diffusion/engine/include/diffusion/diffusion.hpp:70-71]().
*   **Output**: Generates a sequence of frames (e.g., `frame_0000.png`) saved to a specified directory [transformers/diffusion/README.md:195-196]().
*   **Configuration**: Supports adjustable `frames`, `width`, `height`, and `cfgScale` [transformers/diffusion/engine/wan_diffusion_demo.cpp:24-30]().

Sources: [transformers/diffusion/engine/wan_diffusion_demo.cpp:57-61](), [transformers/diffusion/README.md:239-245]()

## Build and Execution

### Compilation Flags
To enable the diffusion runtime, specific CMake flags must be set [docs/transformers/diffusion.md:53-53]():
*   `-DMNN_BUILD_DIFFUSION=ON`: Enables the core diffusion logic.
*   `-DMNN_BUILD_LLM=ON`: Required for tokenizer support.
*   `-DMNN_OPENCL=ON` or `-DMNN_METAL=ON`: Recommended for GPU acceleration.
*   `-DMNN_LOW_MEMORY=ON`: Essential for mobile devices.

### Execution Example
```bash
./diffusion_demo <resource_path> <model_type> <memory_mode> <backend_type> <iteration_num> <random_seed> <output_image_name> <prompt_text>
```
*   **backend_type**: `3` for OpenCL, `6` for Metal, `0` for CPU [transformers/diffusion/README.md:49-49]().
*   **iteration_num**: Recommended `10-20` for SD, while Sana can achieve quality in `5` steps due to distillation [transformers/diffusion/README.md:104-104]().

Sources: [docs/transformers/diffusion.md:48-65](), [project/android/build_64.sh:12-19]()

---

# Page: Mobile Applications

# Mobile Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JP.md](README_JP.md)
- [README_TW.md](README_TW.md)
- [apps/Android/Mnn3dAvatar/README.md](apps/Android/Mnn3dAvatar/README.md)
- [apps/Android/Mnn3dAvatar/README_CN.md](apps/Android/Mnn3dAvatar/README_CN.md)
- [apps/Android/MnnLlmChat/README.md](apps/Android/MnnLlmChat/README.md)
- [apps/Android/MnnLlmChat/README_CN.md](apps/Android/MnnLlmChat/README_CN.md)
- [apps/Android/MnnLlmChat/README_TW.md](apps/Android/MnnLlmChat/README_TW.md)
- [apps/Android/MnnLlmChat/app/build.gradle](apps/Android/MnnLlmChat/app/build.gradle)
- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json](apps/Android/MnnLlmChat/app/src/main/assets/model_market.json)
- [apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt](apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt)
- [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt)
- [apps/Android/MnnLlmChat/app/src/main/res/values-zh-rCN/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values-zh-rCN/strings.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values-zh-rTW/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values-zh-rTW/strings.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml)
- [apps/Android/MnnLlmChat/scripts/release.sh](apps/Android/MnnLlmChat/scripts/release.sh)
- [apps/Android/MnnTaoAvatar/README.md](apps/Android/MnnTaoAvatar/README.md)
- [apps/Android/MnnTaoAvatar/README_CN.md](apps/Android/MnnTaoAvatar/README_CN.md)
- [apps/Android/MnnTaoAvatar/app/src/main/res/values/strings.xml](apps/Android/MnnTaoAvatar/app/src/main/res/values/strings.xml)
- [apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.pbxproj](apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.pbxproj)
- [apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/ThinkResultProcessor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/ThinkResultProcessor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/PerformanceMonitor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/PerformanceMonitor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/UIUpdateOptimizer.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/UIUpdateOptimizer.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.h](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.h)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/LocalModel/bench.txt](apps/iOS/MNNLLMChat/MNNLLMiOS/LocalModel/bench.txt)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Localizable.xcstrings](apps/iOS/MNNLLMChat/MNNLLMiOS/Localizable.xcstrings)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Models/TestInstance.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Models/TestInstance.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Services/BenchmarkService.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Services/BenchmarkService.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/ViewModels/BenchmarkViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/ViewModels/BenchmarkViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Source/ModelSource.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Source/ModelSource.swift)
- [source/backend/opencl/execution/buffer/SoftmaxBufExecution.cpp](source/backend/opencl/execution/buffer/SoftmaxBufExecution.cpp)

</details>



This document provides a high-level overview of the MNN-powered mobile applications for Android and iOS. These applications demonstrate the full capabilities of the MNN engine, including on-device Large Language Model (LLM) inference, multimodal interactions (vision/audio), and 3D digital human rendering.

---

## Application Portfolio

MNN powers several reference applications that showcase different aspects of on-device AI:

| Application | Platform | Primary Features | Core Technologies |
| :--- | :--- | :--- | :--- |
| **MNN Chat** | Android / iOS | Multimodal LLM chat, history management, diffusion | MNN-LLM, MNN-Diffusion, QNN |
| **TaoAvatar** | Android | 3D Digital Human, real-time voice interaction | ASR, LLM, TTS, A2BS, NNR |
| **Sana Edit** | Android / iOS | Cartoon-style photo editing and style transfer | MNN-Diffusion (Sana) |

Sources: [README.md:11-13](), [apps/Android/MnnLlmChat/README.md:11-29](), [apps/Android/Mnn3dAvatar/README.md:15-22]()

---

## MNN Chat Application

The MNN Chat application is a full-featured multimodal interface for interacting with local LLMs. It supports text-to-text, image-to-text (Vision), audio-to-text (ASR), and text-to-image (Diffusion) generation entirely on-device.

### Key Features
*   **Multimodal Support:** Integration of vision models (e.g., Qwen-VL), audio-to-text, and diffusion-based image generation [apps/Android/MnnLlmChat/README.md:22-22]().
*   **Performance:** Achieves prefill speeds up to 8.6x faster than `llama.cpp` on Android [apps/Android/MnnLlmChat/README.md:24-24]().
*   **Privacy:** 100% offline execution ensures complete data privacy with no information uploaded to external servers [apps/Android/MnnLlmChat/README.md:28-28]().
*   **Thinking Mode:** Supports "Thinking" process visualization for models like DeepSeek-R1 or Qwen3.5 [apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml:75-76](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:32-33]().

For detailed documentation, see:
*   [iOS LLM Chat Application](#8.1)
*   [Android LLM Chat Application](#8.2)

---

## TaoAvatar — 3D Digital Human

TaoAvatar is a multimodal application that implements a complete local pipeline for real-time 3D digital human interaction based on the TaoAvatar paper. It integrates multiple MNN-optimized models to provide a seamless "voice-in, avatar-out" experience.

### System Pipeline
The application orchestrates five distinct AI components:
1.  **ASR (Automatic Speech Recognition):** Uses `sherpa-mnn` for low-latency speech-to-text [apps/Android/Mnn3dAvatar/README.md:78-78]().
2.  **LLM (Large Language Model):** Generates conversational responses using models like Qwen2.5-1.5B [apps/Android/Mnn3dAvatar/README.md:74-74]().
3.  **TTS (Text-to-Speech):** Converts text responses into audio using `bert-vits2-MNN` [apps/Android/Mnn3dAvatar/README.md:75-75]().
4.  **A2BS (Audio-to-BlendShape):** Maps audio features to facial blendshapes using `UniTalker-MNN` [apps/Android/Mnn3dAvatar/README.md:76-76]().
5.  **NNR (Neural Rendering):** Renders the final 3D digital human in real-time [apps/Android/Mnn3dAvatar/README.md:77-77]().

For details, see [TaoAvatar — 3D Digital Human Application](#8.3).

---

## Sana Image Editing

The Sana application (MNN-Sana-Edit-V2) provides cartoon-style photo editing based on the Sana diffusion model. It allows users to upload a face image and convert it into a stylized Ghibli-style illustration using localized diffusion runtimes.

### Implementation Details
*   **iOS:** Integrated into the chat view as a specialized session type via `SanaDiffusionSession`. It uses a default prompt for Ghibli-style transfer [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:37-41](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:162-175]().
*   **Android:** Supported as a specific model type with UI strings for face image uploads and anime conversion [apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml:20-20](), [apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml:28-28]().

Sources: [README.md:23-26](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:79-81]()

---

## Technical Architecture Overview

The mobile applications act as a bridge between high-level UI frameworks (SwiftUI/Kotlin) and the low-level C++ MNN engine.

### UI to Code Entity Mapping

```mermaid
graph TD
    subgraph "Android Space"
        CA["ChatActivity.kt"]
        CP["ChatPresenter.kt"]
        LS_K["LlmSession.kt"]
        CIC["ChatInputComponent.kt"]
    end

    subgraph "iOS Space"
        CVM["LLMChatViewModel.swift"]
        CI["LLMChatInteractor.swift"]
        IEW["LLMInferenceEngineWrapper.mm"]
    end

    subgraph "Native C++ Space"
        LS_C["llm_session.cpp"]
        LLM["Llm.hpp"]
    end

    CA --> CP
    CA --> CIC
    CP --> LS_K
    LS_K -- "JNI" --> LS_C
    LS_C --> LLM

    CVM --> CI
    CI --> IEW
    IEW -- "Objective-C++" --> LLM
```

Sources: [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:71-98](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:14-25](), [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:1-20]()

### Multimodal Pipeline Association

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserSpeech["User Voice"]
        UserQuery["Text Query"]
        UserImage["Image Input"]
    end

    subgraph "Code Entity Space"
        ASR["sherpa-mnn (ASR)"]
        LLM_E["LLMInferenceEngineWrapper (LLM)"]
        DIFF["SanaDiffusionSession (Diffusion)"]
        TTS["AudioChunksPlayer (TTS)"]
    end

    UserSpeech --> ASR
    ASR --> UserQuery
    UserQuery --> LLM_E
    UserImage --> LLM_E
    LLM_E --> TTS
    LLM_E --> DIFF
```

Sources: [apps/Android/Mnn3dAvatar/README.md:15-22](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:162-185](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:95-95]()

---

# Page: iOS LLM Chat Application

# iOS LLM Chat Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.pbxproj](apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.pbxproj)
- [apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/ThinkResultProcessor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/ThinkResultProcessor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/PerformanceMonitor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/PerformanceMonitor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/UIUpdateOptimizer.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/UIUpdateOptimizer.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.h](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.h)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/LocalModel/bench.txt](apps/iOS/MNNLLMChat/MNNLLMiOS/LocalModel/bench.txt)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Localizable.xcstrings](apps/iOS/MNNLLMChat/MNNLLMiOS/Localizable.xcstrings)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Models/TestInstance.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Models/TestInstance.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Services/BenchmarkService.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Services/BenchmarkService.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/ViewModels/BenchmarkViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/ViewModels/BenchmarkViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Source/ModelSource.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Source/ModelSource.swift)
- [apps/iOS/MNNLLMChat/README-ZH.md](apps/iOS/MNNLLMChat/README-ZH.md)
- [apps/iOS/MNNLLMChat/README.md](apps/iOS/MNNLLMChat/README.md)
- [apps/iOS/MNNLLMChat/assets/benchmark.jpeg](apps/iOS/MNNLLMChat/assets/benchmark.jpeg)
- [apps/iOS/MNNLLMChat/assets/diffusion.JPG](apps/iOS/MNNLLMChat/assets/diffusion.JPG)
- [apps/iOS/MNNLLMChat/assets/diffusionSettings.PNG](apps/iOS/MNNLLMChat/assets/diffusionSettings.PNG)
- [apps/iOS/MNNLLMChat/assets/downloadSource.PNG](apps/iOS/MNNLLMChat/assets/downloadSource.PNG)
- [apps/iOS/MNNLLMChat/assets/downloadSource_en.PNG](apps/iOS/MNNLLMChat/assets/downloadSource_en.PNG)
- [apps/iOS/MNNLLMChat/assets/fliter.PNG](apps/iOS/MNNLLMChat/assets/fliter.PNG)
- [apps/iOS/MNNLLMChat/assets/localModel.PNG](apps/iOS/MNNLLMChat/assets/localModel.PNG)
- [apps/iOS/MNNLLMChat/assets/modelMarket.PNG](apps/iOS/MNNLLMChat/assets/modelMarket.PNG)
- [apps/iOS/MNNLLMChat/assets/settings.PNG](apps/iOS/MNNLLMChat/assets/settings.PNG)
- [apps/iOS/MNNLLMChat/assets/usemmap.PNG](apps/iOS/MNNLLMChat/assets/usemmap.PNG)
- [apps/iOS/MNNLLMChat/assets/usemmap_en.PNG](apps/iOS/MNNLLMChat/assets/usemmap_en.PNG)
- [source/backend/opencl/execution/buffer/SoftmaxBufExecution.cpp](source/backend/opencl/execution/buffer/SoftmaxBufExecution.cpp)

</details>



## Purpose and Scope

This document describes the iOS MNN Chat application, a native iOS LLM chat client built with SwiftUI that leverages the MNN inference engine for on-device model execution. The application provides model discovery, download management, local inference, multimodal interaction, and conversation history features.

For information about the underlying LLM engine architecture, see [LLM Engine Architecture](#7.1). For details about model export and configuration, see [LLM Model Export Pipeline](#5.4). For the corresponding Android application, see [Android LLM Chat Application](#8.2).

## Application Architecture

The iOS application follows an MVVM (Model-View-ViewModel) architecture implemented in SwiftUI, with a C++ bridge layer connecting to the MNN LLM engine. The application supports bundled local models, models in the `LocalModel` directory, and remote model downloads.

Title: iOS Chat App Architecture
```mermaid
graph TB
    subgraph "SwiftUI Layer"
        MainTabView["MainTabView<br/>(MainTabView.swift)"]
        LocalModelListView["LocalModelListView"]
        ModelListView["ModelListView<br/>(Model Market)"]
        BenchmarkView["BenchmarkView"]
        LLMChatView["LLMChatView<br/>(LLMChatView.swift)"]
        SettingsView["SettingsView"]
    end
    
    subgraph "ViewModel Layer"
        ModelListViewModel["ModelListViewModel"]
        LLMChatViewModel["LLMChatViewModel<br/>(LLMChatViewModel.swift)"]
        BenchmarkViewModel["BenchmarkViewModel<br/>(BenchmarkViewModel.swift)"]
    end
    
    subgraph "Native Bridge"
        LlmWrapper["LLMInferenceEngineWrapper<br/>(LLMInferenceEngineWrapper.mm)"]
        DiffusionSession["DiffusionSession<br/>(DiffusionSession.mm)"]
        SanaDiffusionSession["SanaDiffusionSession<br/>(SanaDiffusionSession.mm)"]
    end
    
    subgraph "MNN Engine"
        LlmCore["MNN::Transformer::Llm<br/>(llm.hpp)"]
        MetalBackend["Metal Backend<br/>(Metal.mm)"]
    end
    
    MainTabView --> LocalModelListView
    MainTabView --> ModelListView
    MainTabView --> BenchmarkView
    MainTabView --> LLMChatView
    
    LocalModelListView --> ModelListViewModel
    ModelListView --> ModelListViewModel
    LLMChatView --> LLMChatViewModel
    BenchmarkView --> BenchmarkViewModel
    
    LLMChatViewModel --> LlmWrapper
    LLMChatViewModel --> DiffusionSession
    LLMChatViewModel --> SanaDiffusionSession
    
    LlmWrapper --> LlmCore
    LlmCore --> MetalBackend
```

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:14-25](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift:14-24](), [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:132-141]()

## View Hierarchy and Navigation

The application implements a tab-based navigation structure. Programmatic navigation is used to transition from model lists to the chat interface.

- **My Model**: Displays locally available and downloaded models.
- **Model Market**: Interface for discovering and downloading remote models from sources like Hugging Face, ModelScope, and Modeler [apps/iOS/MNNLLMChat/README.md:17-21]().
- **Benchmark**: Automated performance testing for prefill speed, decode speed, and memory usage [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/ViewModels/BenchmarkViewModel.swift:16-34]().
- **Side Menu**: Provides access to chat history and global settings [apps/iOS/MNNLLMChat/README.md:40-41]().

For details, see [iOS App Architecture](#8.1.1).

**Sources:** [apps/iOS/MNNLLMChat/README.md:12-41](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Services/BenchmarkService.swift:21-33]()

## Multimodal Capabilities

The application supports diverse input and output modalities, dynamically enabling UI features based on model tags and names.

| Modality | Support Logic | Features |
| :--- | :--- | :--- |
| **Text** | Default | Full Markdown rendering support [apps/iOS/MNNLLMChat/README.md:25](). |
| **Audio** | `isAudioModel` or "audio" tag | Voice-to-text and Omni model voice output via `AudioPlaybackManager` [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift:42-47](). |
| **Image** | `isVisualModel` or "image" tag | Image-to-text via camera or gallery [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift:49-65](). |
| **Video** | "video" tag or Omni models | Video-to-text processing [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift:67-73](). |
| **Diffusion** | `isSanaDiffusionModel` | Style transfer (e.g., Ghibli) and text-to-image [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:162-183](). |

**DeepSeek Think Mode:**
The app includes a `ThinkResultProcessor` to handle models with internal reasoning outputs (e.g., DeepSeek). It parses `<think>` tags and provides a dedicated UI toggle for thinking mode [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift:24-128](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:134-143]().

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift:42-85](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:75-109]()

## Model Management and Discovery

Models are managed through a unified `ModelListManager` and `ModelListViewModel`. The app discovers models from three sources:
1. **Bundled**: Hardcoded in the app bundle [apps/iOS/MNNLLMChat/README.md:135-164]().
2. **LocalModel Folder**: Scanned at runtime for MNN model files [apps/iOS/MNNLLMChat/README.md:137-143]().
3. **Remote**: Fetched from Ali CDN, HuggingFace, or ModelScope [apps/iOS/MNNLLMChat/README.md:17-21]().

For details, see [iOS Model Management](#8.1.2).

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/ViewModels/BenchmarkViewModel.swift:73-95](), [apps/iOS/MNNLLMChat/README.md:135-168]()

## Implementation Details

### C++ Inference Bridge
The `LLMInferenceEngineWrapper` serves as the primary bridge between Swift and the `MNN::Transformer::Llm` C++ API.

Title: Bridge between Swift and C++ Engine
```mermaid
classDiagram
    class LLMInferenceEngineWrapper {
        <<Objective-C++>>
        -MNN::Transformer::Llm* llm
        +initWithModelPath(NSString*)
        +processInput(NSString*, completion)
        +cancelInference()
        +setThinkingModeEnabled(BOOL)
    }
    class LLMChatViewModel {
        <<Swift>>
        -llm: LLMInferenceEngineWrapper
        -sanaDiffusion: SanaDiffusionSession
        +setupLLM(modelPath)
        +sendToLLM(draft)
    }
    LLMChatViewModel --> LLMInferenceEngineWrapper : owns
    LLMInferenceEngineWrapper --> "MNN::Transformer::Llm" : wraps
```

### Model Configuration
The `ModelConfigManager` allows runtime adjustment of inference parameters:
- **Backend**: CPU or Metal (GPU) [apps/iOS/MNNLLMChat/README.md:35]().
- **Precision**: Low, Normal, or High [apps/iOS/MNNLLMChat/README.md:36]().
- **Memory**: `mmap` configuration for reduced RAM footprint [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:96]().
- **Threads**: Thread count for CPU execution [apps/iOS/MNNLLMChat/README.md:37]().

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:94-101](), [apps/iOS/MNNLLMChat/README.md:31-41](), [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:141-163]()

---

# Page: iOS App Architecture

# iOS App Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.pbxproj](apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.pbxproj)
- [apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/ThinkResultProcessor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/ThinkResultProcessor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/PerformanceMonitor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/PerformanceMonitor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/UIUpdateOptimizer.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/UIUpdateOptimizer.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.h](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.h)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/LocalModel/bench.txt](apps/iOS/MNNLLMChat/MNNLLMiOS/LocalModel/bench.txt)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Localizable.xcstrings](apps/iOS/MNNLLMChat/MNNLLMiOS/Localizable.xcstrings)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MNNLLMiOSApp.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MNNLLMiOSApp.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Models/TestInstance.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Models/TestInstance.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Services/BenchmarkService.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Services/BenchmarkService.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/ViewModels/BenchmarkViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/ViewModels/BenchmarkViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/CommonToolbarView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/CommonToolbarView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelRowView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelRowView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelListView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelListView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/ActionButtonsView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/ActionButtonsView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/DownloadedButtonView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/DownloadedButtonView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/DownloadingButtonView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/DownloadingButtonView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/TagChip.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/TagChip.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/TagsView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/TagsView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SearchBar.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SearchBar.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SwipeActionsView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SwipeActionsView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Source/ModelSource.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Source/ModelSource.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Service/Util/ModelUtils.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Service/Util/ModelUtils.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Settings/View/SettingsView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Settings/View/SettingsView.swift)
- [source/backend/opencl/execution/buffer/SoftmaxBufExecution.cpp](source/backend/opencl/execution/buffer/SoftmaxBufExecution.cpp)

</details>



## Purpose and Scope

This document describes the architectural design of the iOS MNNLLMChat application, focusing on its SwiftUI-based structure, MVVM pattern implementation, C++ bridge layer, and navigation system. The application provides a native iOS interface for downloading, managing, and chatting with Large Language Models (LLMs) and Diffusion models powered by MNN's inference engine.

## SwiftUI Application Structure

The iOS application is built entirely using SwiftUI, Apple's declarative UI framework. The architecture follows a component-based design where views are composed of smaller, reusable components organized in a clear hierarchy.

### View Hierarchy

```mermaid
graph TB
    App["App Entry Point<br/>MNNLLMiOSApp"]
    MainTab["MainTabView<br/>Root Coordinator"]
    
    subgraph "Tab 0: My Model"
        LocalList["LocalModelListView"]
        LocalRow["LocalModelRowView"]
    end
    
    subgraph "Tab 1: Model Market"
        MarketList["ModelListView"]
        Toolbar["ToolbarView"]
        ModelRow["ModelRowView"]
    end
    
    subgraph "Tab 2: Benchmark"
        Benchmark["BenchmarkView"]
        SelectionCard["ModelSelectionCard"]
    end
    
    subgraph "Navigation Destinations"
        Chat["LLMChatView"]
        Settings["SettingsView"]
    end
    
    subgraph "Overlay Components"
        SideMenu["SideMenuView<br/>Chat History"]
        CommonToolbar["CommonToolbarView"]
    end
    
    App --> MainTab
    MainTab --> LocalList
    MainTab --> MarketList
    MainTab --> Benchmark
    MainTab --> SideMenu
    
    LocalList --> LocalRow
    LocalList --> CommonToolbar
    
    MarketList --> Toolbar
    MarketList --> ModelRow
    MarketList --> CommonToolbar
    
    MainTab -. "navigateToChat" .-> Chat
    MainTab -. "navigateToSettings" .-> Settings
```

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:34-81](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:132-156](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift:10-57](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelListView.swift:10-61]()

## MVVM Architecture Pattern

The application implements the Model-View-ViewModel (MVVM) architectural pattern to separate concerns and enable testable, maintainable code.

### MVVM Component Relationships

```mermaid
graph TB
    subgraph "Model Layer (C++ / Swift)"
        LLMInferenceEngineWrapper["LLMInferenceEngineWrapper<br/>Objective-C++ Bridge"]
        LlmCpp["MNN::Transformer::Llm<br/>C++ Engine"]
        ModelInfo["ModelInfo<br/>struct Codable"]
        ChatHistory["ChatHistory<br/>struct"]
    end
    
    subgraph "ViewModel Layer (Swift)"
        LLMChatVM["LLMChatViewModel<br/>@Published messages"]
        ModelListVM["ModelListViewModel<br/>Download orchestration"]
    end
    
    subgraph "View Layer (SwiftUI)"
        LLMChatView["LLMChatView<br/>ExyteChat integration"]
        ModelListView["ModelListView<br/>Market UI"]
    end
    
    LLMInferenceEngineWrapper --> LlmCpp
    LLMChatVM --> LLMInferenceEngineWrapper
    LLMChatVM --> DiffusionSession
    LLMChatVM --> SanaDiffusionSession
    LLMChatView --> LLMChatVM
    
    ModelListVM --> ModelClient
    ModelListView --> ModelListVM
```

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:14-27](), [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:132-181](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:12-29]()

### ViewModel Implementation Details

#### LLMChatViewModel
This ViewModel manages the active chat session. It handles model initialization, streaming responses, and multimodal inputs (audio/visual).

- **Inference Engine**: Holds a reference to `LLMInferenceEngineWrapper` for text-based LLMs [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:15]().
- **Diffusion Sessions**: Manages `DiffusionSession` or `SanaDiffusionSession` for image generation and style transfer models [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:16-17]().
- **Streaming State**: Tracks streaming message IDs and their associated `StreamingMessageStateManager` [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:24-25]().
- **Thinking Mode**: Controls the visibility and processing of `<think>` tags for models that support reasoning, such as DeepSeek [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:32-33](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:134-142]().

#### ModelListViewModel
Manages model discovery and downloading.
- **Model Discovery**: Loads models from `ModelIndex.json`, the Bundle root, and the `LocalModel` folder [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:72-134]().
- **Download State**: Tracks progress for multiple concurrent downloads using `downloadProgress` and `currentlyDownloading` publishers [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:21-23]().

## C++ Bridge Layer

MNN is a C++ framework, so the iOS app uses an Objective-C++ bridge to communicate between the Swift UI layer and the C++ runtime.

### LLMInferenceEngineWrapper
The `LLMInferenceEngineWrapper` acts as the primary interface for LLM operations.

- **Initialization**: Creates a `MNN::Transformer::Llm` instance using `Llm::createLLM(config_path)` [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:143]().
- **Response Handling**: Implements a `response` method that accepts inputs (text, history, or multimodal) and streams output to a `std::ostream` or via a callback [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:146-150]().
- **Multimodal Support**: Maps Swift-provided media to `MultimodalPrompt` structures containing `PromptImagePart` and `PromptAudioPart` [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:164-177]().

### Data Flow: Swift to C++

```mermaid
sequenceDiagram
    participant V as LLMChatView (SwiftUI)
    participant VM as LLMChatViewModel (Swift)
    participant W as LLMInferenceEngineWrapper (Obj-C++)
    participant C as MNN::Transformer::Llm (C++)
    
    V->>VM: sendToLLM(draft)
    VM->>W: processInput:withOutput:
    W->>C: response(input_str, &stream)
    C-->>W: Chunk generated
    W-->>VM: Output callback(string)
    VM->>V: Update @Published messages
```

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:144-199](), [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:141-162]()

## Navigation and Flow

The application utilizes a `MainTabView` as the root container, with each tab maintaining its own `NavigationStack`.

### Navigation Flow Logic
1. **Model Discovery**: Users find models in the "Model Market" or "My Model" tabs.
2. **Selection**: Tapping a model row updates the `selectedModel` state in the `ModelListViewModel` [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:85-89]().
3. **Transition**: the `MainTabView` triggers a `navigationDestination` to `LLMChatView` when `navigateToChat` is true [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:143-148]().
4. **Chat Session**: The `LLMChatView` initializes the `LLMChatViewModel`, which in turn triggers the loading of the MNN model via `setupLLM(modelPath:)` [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:144-199]().

### Chat Interactor
The `LLMChatInteractor` bridges the UI's `ExyteChat` message types with the application's internal data structures.
- **Message Processing**: Uses `ThinkResultProcessor` to parse `<think>` tags during streaming [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift:24](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift:112-123]().
- **History Integration**: Generates initial greeting and history messages via `LLMChatData` [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift:182-186]().

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:107-120](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift:18-51](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift:112-128]()

---

# Page: iOS Model Management

# iOS Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Models/LLMChatImage.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Models/LLMChatImage.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/ModelConfigManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/ModelConfigManager.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/ModelSettingsView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/ModelSettingsView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/ParameterSliderView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/ParameterSliderView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Models/ChatHistory.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Models/ChatHistory.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryDatabase.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryDatabase.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryFileManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryFileManager.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryManager.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/DiffusionSession.h](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/DiffusionSession.h)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/DiffusionSession.mm](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/DiffusionSession.mm)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/MetricCard.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/MetricCard.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ModelSelectionCard.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ModelSelectionCard.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/PerformanceMetricView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/PerformanceMetricView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ProgressCard.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ProgressCard.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ResultsCard.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ResultsCard.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/StatusCard.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/StatusCard.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/CommonToolbarView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/CommonToolbarView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelRowView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelRowView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelListView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelListView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SearchBar.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SearchBar.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/TagTranslation/TagTranslationManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/TagTranslation/TagTranslationManager.swift)

</details>



## Purpose and Scope

This document describes the iOS application's model management and download system, which handles model discovery, downloading, persistent storage, and metadata management. The system enables users to browse available models from remote repositories, download them to local storage, and manage their installed models via a specialized local loading mechanism.

The system is designed to handle fully offline operations once models are downloaded, ensuring high privacy for multimodal conversations.

## Architecture Overview

The model management system consists of three main layers: presentation (views), business logic (view models), and persistence (storage managers). The system integrates with the Hub library for ModelScope downloads and maintains local state for model metadata.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Presentation Layer (SwiftUI)"
        MainTabView["MainTabView"]
        ModelListView["ModelListView<br/>(Model Market Tab)"]
        LocalModelListView["LocalModelListView<br/>(My Model Tab)"]
        ModelRowView["ModelRowView"]
    end
    
    subgraph "Business Logic Layer"
        ModelListViewModel["ModelListViewModel<br/>@Published models<br/>@Published downloadProgress<br/>@Published currentlyDownloading"]
        ModelInfo["ModelInfo<br/>modelName, tags, sources<br/>isDownloaded, cachedSize"]
    end
    
    subgraph "Services Layer"
        ModelClient["ModelClient<br/>getModelInfo()<br/>downloadModel()"]
        ModelStorageManager["ModelStorageManager<br/>downloadedModels<br/>lastUsedModels<br/>cachedSizes"]
        FileOperationManager["FileOperationManager<br/>calculateDirectorySize()"]
    end
    
    subgraph "External Dependencies"
        HubApi["HubApi (Hub Library)<br/>ModelScope SDK"]
        BundleResources["Bundle.main<br/>LocalModel folder"]
    end
    
    MainTabView --> ModelListViewModel
    ModelListView --> ModelListViewModel
    LocalModelListView --> ModelListViewModel
    ModelRowView --> ModelListViewModel
    
    ModelListViewModel --> ModelClient
    ModelListViewModel --> ModelStorageManager
    ModelListViewModel --> FileOperationManager
    ModelListViewModel --> ModelInfo
    
    ModelClient --> HubApi
    ModelInfo --> HubApi
    ModelInfo --> BundleResources
    
    ModelStorageManager -.persists to.-> UserDefaults[("UserDefaults")]
```

Sources: [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:10-81](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:12-30](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:10-18]()

## Model Data Structure

### ModelInfo Entity

The `ModelInfo` struct is the core data model representing an LLM or Diffusion model. It contains both static metadata (from remote API) and runtime state [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:11-26]().

**Key Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `modelName` | String | Human-readable model name [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:14]() |
| `tags` | [String] | Classification tags (e.g., "local", "deepThinking") [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:15]() |
| `sources` | [String: String]? | Download sources by key (modelscope, huggingface, local) [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:20]() |
| `isDownloaded` | Bool | Runtime: whether model exists locally [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:24]() |
| `localPath` | String | Computed property resolving actual file system path [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:98]() |

### Model Identity Resolution

```mermaid
graph LR
    subgraph "ModelInfo Identity Resolution"
        Sources["sources dictionary<br/>modelscope: repo/id<br/>huggingface: repo/id<br/>local: local/path"]
        ModelSourceManager["ModelSourceManager<br/>selectedSource"]
        Sources --> IdComputation["id property<br/>computed from selectedSource"]
        ModelSourceManager --> IdComputation
        IdComputation --> UniqueId["Unique model ID<br/>e.g., taobao-mnn/Qwen3-0.6B"]
    end
    
    subgraph "Path Resolution Logic"
        LocalSource["sources[local]"]
        BundleRoot["Bundle.main.resourcePath"]
        HubApi["HubApi.localRepoLocation()"]
        
        LocalSource -->|bundle_root/ prefix| BundleRoot
        LocalSource -->|local/ prefix| LocalModelFolder["LocalModel folder"]
        Sources -->|no local source| HubApi
        
        BundleRoot --> LocalPath["localPath property"]
        LocalModelFolder --> LocalPath
        HubApi --> LocalPath
    end
```

Sources: [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:68-82](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:98-128]()

## Model Discovery and Loading

The system implements a multi-stage discovery process to load models from both remote servers and local app resources.

### Local Model Loading Pipeline

The `ModelListViewModel` attempts to load models from the application bundle using three methods [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:72-134]():

1.  **ModelIndex.json**: The primary method for discovering available local models. `ModelInfo.getAvailableLocalModels()` parses this file to populate the local model list [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:76]().
2.  **Bundle Root (Legacy)**: Checks `Bundle.main.resourcePath` for core model files like `llm.mnn` and `config.json`. If found, it creates a `Qwen3-0.6B-MNN-Built-In` entry [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:91-115]().
3.  **LocalModel Folder**: Scans the `LocalModel` directory for additional model folders. This is the fallback for non-flattened structures and specialized models like Sana Diffusion [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:122-128]().

### Model Discovery Flow

```mermaid
flowchart TD
    Init["ModelListViewModel.init()"]
    Fetch["fetchModels()"]
    
    Remote["ModelClient.shared.getModelInfo()<br/>Fetch from CDN/Market"]
    Local["loadLocalModels()"]
    
    IndexJSON["ModelInfo.getAvailableLocalModels()<br/>Parse ModelIndex.json"]
    BundleScan["Scan Bundle.main.resourcePath<br/>for config.json/llm.mnn"]
    FolderScan["processLocalModelFolder()<br/>Scan /LocalModel/ subdirectory"]
    
    Merge["Merge Model Lists"]
    Sync["syncDownloadStatus()<br/>Check ModelStorageManager"]
    Sort["sortModels()<br/>Priority: Downloading > Pinned > Downloaded"]
    
    Init --> Fetch
    Fetch --> Remote
    Fetch --> Local
    
    Local --> IndexJSON
    Local --> BundleScan
    Local --> FolderScan
    
    Remote --> Merge
    IndexJSON --> Merge
    BundleScan --> Merge
    FolderScan --> Merge
    
    Merge --> Sync
    Sync --> Sort
```

Sources: [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:52-55](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:72-134](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:321-361]()

## Download System

### Progress and State Management

The `ModelListViewModel` manages the download lifecycle for remote models. It enforces a single-download constraint where only one model can be downloaded at a time [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:22-23]().

- **Currently Downloading**: Tracked via `currentlyDownloading` ID [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:23]().
- **Progress Map**: `downloadProgress` dictionary stores `[modelId: Double]` progress values [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:22]().

### Download Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Row as ModelRowView
    participant VM as ModelListViewModel
    participant Client as ModelClient
    participant Store as ModelStorageManager
    
    User->>Row: Tap Download
    Row->>VM: downloadModel(model)
    VM->>VM: Set currentlyDownloading = model.id
    VM->>Client: downloadModel(model, progressHandler)
    
    loop Every Chunk
        Client-->>VM: Update Progress
        VM-->>Row: Refresh UI Progress Bar
    end
    
    Client-->>VM: Completion
    VM->>Store: markModelAsDownloaded(modelName)
    VM->>VM: Update models[index].isDownloaded = true
    VM->>VM: Clear currentlyDownloading
```

Sources: [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowView.swift:101-106](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:388-440](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:58-64]()

## Persistent Storage and Caching

The `ModelStorageManager` singleton acts as the persistence layer, wrapping `UserDefaults` to track model states [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:10-18]().

### Storage Keys and Data

| Storage Key | Data Type | Description |
|-------------|-----------|-------------|
| `com.mnnllm.downloadedModels` | `[String]` | Array of model names successfully downloaded [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:39-46]() |
| `com.mnnllm.lastUsedModels` | `[String: Date]` | Map of model names to their last usage timestamp [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:20-27]() |
| `com.mnnllm.cachedSizes` | `[String: Int64]` | Cached directory sizes to avoid re-calculation [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:77-84]() |

### Model Selection and Navigation

When a model is selected (either from "My Model" or "Model Market"), the `MainTabView` handles the navigation to the `LLMChatView` [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:85-102]().

1.  **Selection**: `viewModel.selectModel(model)` is called from the list view [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift:39]().
2.  **Observation**: `MainTabView` observes `modelListViewModel.selectedModel` [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:85]().
3.  **Navigation**: If the model is downloaded, `navigateToChat` becomes `true`, pushing the `LLMChatView` onto the `NavigationStack` [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:108-120]().

Sources: [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:85-120](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift:36-43](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:365-374]()

---

# Page: Android LLM Chat Application

# Android LLM Chat Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/Android/MnnLlmChat/README.md](apps/Android/MnnLlmChat/README.md)
- [apps/Android/MnnLlmChat/README_CN.md](apps/Android/MnnLlmChat/README_CN.md)
- [apps/Android/MnnLlmChat/app/build.gradle](apps/Android/MnnLlmChat/app/build.gradle)
- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json](apps/Android/MnnLlmChat/app/src/main/assets/model_market.json)
- [apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt](apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt)
- [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt)
- [apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml)
- [apps/Android/MnnLlmChat/assets/image_diffusion_new.jpg](apps/Android/MnnLlmChat/assets/image_diffusion_new.jpg)
- [apps/Android/MnnLlmChat/assets/image_home_new.jpg](apps/Android/MnnLlmChat/assets/image_home_new.jpg)
- [apps/Android/MnnLlmChat/assets/image_image_new.jpg](apps/Android/MnnLlmChat/assets/image_image_new.jpg)
- [apps/Android/MnnLlmChat/assets/image_sound_new.jpg](apps/Android/MnnLlmChat/assets/image_sound_new.jpg)
- [apps/Android/MnnLlmChat/scripts/release.sh](apps/Android/MnnLlmChat/scripts/release.sh)
- [project/android/apps/MnnLlmApp/README.md](project/android/apps/MnnLlmApp/README.md)
- [project/android/apps/MnnLlmApp/README_CN.md](project/android/apps/MnnLlmApp/README_CN.md)
- [tools/cpp/testModelWithDescribe.cpp](tools/cpp/testModelWithDescribe.cpp)
- [transformers/README.md](transformers/README.md)

</details>



This page documents the technical architecture and implementation of the MNN LLM Chat Android application. The app enables on-device inference of large language models (LLMs) with multimodal support, including text, image, and audio interactions. All inference is performed locally for privacy and performance.

## System Overview and Context

The Android LLM Chat app is a mobile client in the MNN ecosystem that demonstrates on-device LLM inference. It leverages the MNN Core Engine and MNN-LLM Runtime for local inference, provides a user interface for chat interactions, and includes an embedded OpenAI-compatible API server for external access. The app integrates with multiple model download services (ModelScope, HuggingFace) and exposes the native MNN LLM engine through both a UI and network API.

### Key Architecture Components

- **MainActivity**: Primary app entry point with tab-based navigation (My Models, Model Market, History, Benchmark) [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:111-142]().
- **ChatActivity**: Chat interface for LLM interactions, supporting text, audio, and diffusion modes [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:71-110]().
- **LlmSession**: JNI bridge and session manager for native MNN inference [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:177-200]().
- **Model Market**: A JSON-driven discovery system for pre-optimized models [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:1-45]().
- **NPU Integration**: Support for hardware acceleration via backends like OpenCL and QNN [apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt:71-87]().

### System Context and Code Entity Mapping

```mermaid
graph TB
    subgraph "AndroidApp_Kotlin_Java"
        MainActivity["MainActivity"]
        ChatActivity["ChatActivity"]
        ChatPresenter["ChatPresenter"]
        LlmSession_J["LlmSession_Java"]
        ModelListManager["ModelListManager"]
    end

    subgraph "NativeLayer_CPP_JNI"
        llm_mnn_jni["llm_mnn_jni.cpp"]
        llm_session_cpp["mls::LlmSession_CPP"]
        MNN_Llm["MNN::Transformer::Llm"]
    end

    subgraph "Hardware_Backends"
        OpenCL["OpenCL_Backend"]
        QNN["Qualcomm_QNN_NPU"]
        CPU["ARM82_CPU_FP16"]
    end

    MainActivity --> ChatActivity
    ChatActivity --> ChatPresenter
    ChatPresenter --> LlmSession_J
    LlmSession_J -- "JNI_Call" --> llm_mnn_jni
    llm_mnn_jni --> llm_session_cpp
    llm_session_cpp --> MNN_Llm
    MNN_Llm --> OpenCL
    MNN_Llm --> QNN
    MNN_Llm --> CPU
    ModelListManager -- "Parse" --> MarketJSON["model_market.json"]
```

Sources: [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt](), [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp](), [apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt](), [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json]()

## Features and Supported Capabilities

The application supports a wide range of multimodal tasks and optimizations:

| Feature | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Multimodal Support** | Text, Image-to-Text, Audio-to-Text, and Text-to-Image (Diffusion) | [apps/Android/MnnLlmChat/README.md:22]() |
| **CPU Optimization** | ARM82 FP16 and LinearAttention paths for high-speed mobile inference | [apps/Android/MnnLlmChat/README.md:77]() |
| **Privacy First** | 100% on-device execution with no data upload | [apps/Android/MnnLlmChat/README.md:28]() |
| **Thinking Mode** | Support for reasoning models like DeepSeek-R1 and Qwen3.5-Think | [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:127-162]() |
| **Real-time Voice** | Real-time audio playback and vision in voice chat | [apps/Android/MnnLlmChat/README.md:91-94]() |

For details on the UI and service layers, see [Android App Architecture](#8.2.1).

Sources: [apps/Android/MnnLlmChat/README.md](), [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp]()

## Model Management and Market

The application features a built-in "Model Market" that allows users to discover and download optimized MNN models directly to their devices.

- **Market Catalog**: Defined in `model_market.json`, containing model metadata, tags (Think, NPU, Vision), and vendor ordering [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:1-45]().
- **Download Sources**: Supports multiple mirrors including HuggingFace and ModelScope [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:58-59]().
- **Storage & MMAP**: Supports `mmap` for faster loading and reduced memory pressure during model initialization [apps/Android/MnnLlmChat/README.md:82]().

For details on model formats and distribution, see [Android Model Management](#8.2.2).

Sources: [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json](), [apps/Android/MnnLlmChat/README.md]()

## Native Inference Engine (mls::LlmSession)

The core inference logic is implemented in C++ and bridged via JNI. The native `mls::LlmSession` manages the lifecycle of the MNN LLM instance and handles multimodal prompt processing.

### Prompt Processing and Execution

```mermaid
graph LR
    Input["Prompt_Text_Media"] --> Processor["mls::PromptProcessor"]
    Processor --> MultimodalPrompt["MultimodalPrompt_Struct"]
    MultimodalPrompt --> LlmExecute["MNN::Transformer::Llm::response"]
    LlmExecute --> AndroidStepping["restoreAndroidSteppingStatusIfNeeded"]
    AndroidStepping --> JNI_Callback["JNI_Progress_Callback"]
```

Key Logic:
- **Stepping Status**: Android uses a stepping status restoration mechanism to handle token generation boundaries in the prebuilt runtime, specifically for handling `<eop>` tokens [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:28-43]().
- **R1 Thinking Logic**: Specialized formatting for reasoning models, including `<think>` tag handling and assistant response cleaning [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:142-162]().
- **Multimodal Entry**: `processMultimodalPrompt` converts text/media inputs into a structured format for the engine [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:165-168]().

Sources: [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp](), [apps/Android/MnnLlmChat/app/src/main/cpp/llm_mn_jni.cpp]()

## Build and Development

The Android application requires Android Studio and a specific NDK version for compilation.

- **NDK Requirement**: `27.2.12479018` is required to support 16KB page sizes for Android 15+ devices [apps/Android/MnnLlmChat/app/build.gradle:62-80]().
- **CMake Flags**: Key flags include `-DMNN_LOW_MEMORY=true`, `-DMNN_BUILD_LLM=true`, and backend flags like `-DMNN_OPENCL=true` [apps/Android/MnnLlmChat/README.md:53]().
- **ABI Support**: Optimized exclusively for `arm64-v8a` [apps/Android/MnnLlmChat/app/build.gradle:107]().

For details on NPU-specific builds and QNN integration, see [QNN Integration and NPU Acceleration](#8.2.3).

Sources: [apps/Android/MnnLlmChat/app/build.gradle](), [apps/Android/MnnLlmChat/README.md]()

## Sub-Pages

- [Android App Architecture](#8.2.1) — Detail Kotlin/Compose UI, JNI bridge, service architecture, and foreground download service
- [Android Model Management](#8.2.2) — Explain model market JSON format, CDN distribution, download manager, and local storage organization
- [QNN Integration and NPU Acceleration](#8.2.3) — Detail Qualcomm QNN module integration, dynamic library loading, and NPU execution for LLMs on Android

---

# Page: Android App Architecture

# Android App Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/Android/MnnLlmChat/README.md](apps/Android/MnnLlmChat/README.md)
- [apps/Android/MnnLlmChat/README_CN.md](apps/Android/MnnLlmChat/README_CN.md)
- [apps/Android/MnnLlmChat/app/build.gradle](apps/Android/MnnLlmChat/app/build.gradle)
- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json](apps/Android/MnnLlmChat/app/src/main/assets/model_market.json)
- [apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt](apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt)
- [apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_jni.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_jni.cpp)
- [apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_session.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_session.cpp)
- [apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_session.h](apps/Android/MnnLlmChat/app/src/main/cpp/diffusion_session.h)
- [apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp)
- [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp)
- [apps/Android/MnnLlmChat/app/src/main/cpp/third_party/nlohmann/json.hpp](apps/Android/MnnLlmChat/app/src/main/cpp/third_party/nlohmann/json.hpp)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/GenerateResultProcessor.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/GenerateResultProcessor.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatViewHolders.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatViewHolders.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/model/ChatDataItem.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/model/ChatDataItem.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/AudioDataListener.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/AudioDataListener.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/ChatService.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/ChatService.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/DiffusionMemoryMode.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/DiffusionMemoryMode.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/DropDownLineView.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/DropDownLineView.kt)
- [apps/Android/MnnLlmChat/app/src/main/res/drawable/baseline_arrow_drop_up_24.xml](apps/Android/MnnLlmChat/app/src/main/res/drawable/baseline_arrow_drop_up_24.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/drawable/bg_filter_chip.xml](apps/Android/MnnLlmChat/app/src/main/res/drawable/bg_filter_chip.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/drawable/ic_arrow_drop_down.xml](apps/Android/MnnLlmChat/app/src/main/res/drawable/ic_arrow_drop_down.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/activity_main.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/activity_main.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/activity_select_text.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/activity_select_text.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_modellist.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_modellist.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/item_holder_assistant.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/item_holder_assistant.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/layout_toolbar_filters_content.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/layout_toolbar_filters_content.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/menu/chat_context_menu_user.xml](apps/Android/MnnLlmChat/app/src/main/res/menu/chat_context_menu_user.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml)
- [apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/android/main/MainActivityClickBindingTest.kt](apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/android/main/MainActivityClickBindingTest.kt)
- [apps/Android/MnnLlmChat/scripts/release.sh](apps/Android/MnnLlmChat/scripts/release.sh)

</details>



## Purpose and Scope

This document describes the technical architecture of the MNN Chat Android application, including its Kotlin/Compose UI layer, JNI bridge, service architecture, and foreground download service. The application provides on-device LLM inference with multimodal support (text, image, audio, video) and hardware acceleration options (CPU, OpenCL, Qualcomm NPU via QNN).

## Application Architecture Overview

The Android application follows a layered architecture with clear separation between presentation, business logic, native execution, and background services:

```mermaid
graph TB
    subgraph "Presentation Layer (Kotlin/Compose)"
        MainActivity["MainActivity<br/>(Entry & Navigation)"]
        ChatActivity["ChatActivity<br/>(Chat UI)"]
        ChatListComponent["ChatListComponent<br/>(RecyclerView Management)"]
        VoiceChatFragment["VoiceChatFragment<br/>(Multimodal Interface)"]
    end
    
    subgraph "Business Logic Layer"
        ChatPresenter["ChatPresenter<br/>(LLM Orchestration)"]
        GenerateResultProcessor["GenerateResultProcessor<br/>(Stream Parsing)"]
        ModelListManager["ModelListManager<br/>(Local Inventory)"]
        ModelRepository["ModelRepository<br/>(Market Data)"]
    end
    
    subgraph "Service & Data Layer"
        DownloadForegroundService["DownloadForegroundService<br/>(Foreground Sync)"]
        ChatDataManager["ChatDataManager<br/>(SQLite/History)"]
        ChatService["ChatService<br/>(Session Provider)"]
    end
    
    subgraph "Native Integration Layer (JNI/C++)"
        JNILayer["llm_mnn_jni.cpp<br/>(JNI Bridge)"]
        LlmSessionNative["mls::LlmSession<br/>(C++ Wrapper)"]
        QnnModule["QnnModule<br/>(NPU Library Loader)"]
    end
    
    subgraph "MNN Core Engine"
        LlmEngine["MNN::Transformer::Llm"]
        Backends["Backends<br/>(CPU/OpenCL/QNN)"]
    end
    
    MainActivity --> ChatPresenter
    ChatActivity --> ChatPresenter
    ChatPresenter --> ChatService
    ChatPresenter --> JNILayer
    JNILayer --> LlmSessionNative
    LlmSessionNative --> LlmEngine
    LlmEngine --> Backends
```

**Sources:** [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:71-98](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt:34-45](), [apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp:78-141](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:67-85]()

## Presentation Layer: Activity and Navigation

The application utilizes a hybrid of traditional Activities and Fragments with a focus on component-based UI management.

### MainActivity and Navigation
`MainActivity` serves as the primary container using a `FullScreenDrawerLayout` and `BottomTabBar` ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:69-84]()). It coordinates several key fragments:
*   **ModelMarketFragment**: Displays models available for download from CDN/ModelScope/HuggingFace ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:40-41]()).
*   **ModelListFragment**: Manages locally downloaded models ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:39-39]()).
*   **ChatHistoryFragment**: Provides access to previous sessions stored in the local database ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:37-37]()).

### ChatActivity Lifecycle
`ChatActivity` is the dedicated interface for active inference. It initializes the UI and native sessions in a specific sequence:
1.  **onCreate**: Extracts `modelId` and `modelName` from intent ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:118-123]()).
2.  **setupView**: Configures `ChatInputComponent` and `ChatListComponent` ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:144-169]()).
3.  **setupSession**: Invokes `ChatPresenter.createSession()` to prepare the inference engine ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:140-140]()).

**Sources:** [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:67-122](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:111-142]()

## Business Logic and Service Architecture

### ChatPresenter and Session Management
The `ChatPresenter` acts as the controller for LLM orchestration. It handles the transition between different model types:
*   **Diffusion/Sana**: Uses `ChatService.provide().createSession()` for image generation models ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt:114-118]()).
*   **LLM**: Uses `ServiceLocator.getLlmRuntimeController().ensureSession()` to manage text/multimodal LLM sessions, supporting session reuse to prevent redundant reloads ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt:120-133]()).

### Model Market and Download Service
The application uses a `model_market.json` asset to define the remote model catalog, including metadata like `vendor`, `size_gb`, and download `sources` ([apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:46-65]()).
*   **ModelDownloadManager**: Orchestrates downloads from HuggingFace or ModelScope ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:32-33]()).
*   **Foreground Service**: A background service (declared as `dataSync` in the manifest) ensures large model files (multi-GB) continue downloading even if the UI is backgrounded.

**Sources:** [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatPresenter.kt:88-139](), [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:1-65]()

## JNI Bridge and Native Layer

The bridge between Kotlin and the C++ MNN LLM engine is implemented in `llm_mnn_jni.cpp` and `llm_session.cpp`.

### Native Session Lifecycle
1.  **initNative**: Creates a `mls::LlmSession` on the heap. It takes the model directory, history, and configuration JSON ([apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp:91-141]()).
2.  **submitNative**: Forwards the user prompt to the native `Response()` method. It manages a `progressListener` to stream tokens back to the JVM ([apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp:144-162]()).

### Android Stepping Logic
Due to the use of a prebuilt `libMNN.so`, the native layer includes a specialized `restoreAndroidSteppingStatusIfNeeded` function. This manually resets the `LlmStatus` to `RUNNING` if the engine reports completion after a single token step, ensuring the generator can continue for multiple turns in the Android environment ([apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:28-43]()).

```mermaid
graph LR
    subgraph "Code Entity Space"
        K_LlmSession["LlmSession.kt"]
        J_Bridge["llm_mnn_jni.cpp"]
        C_Session["mls::LlmSession"]
        C_Llm["MNN::Transformer::Llm"]
    end
    
    K_LlmSession -- "initNative()" --> J_Bridge
    J_Bridge -- "new mls::LlmSession()" --> C_Session
    C_Session -- "Llm::create()" --> C_Llm
    K_LlmSession -- "submitNative()" --> J_Bridge
    J_Bridge -- "LlmSession::Response()" --> C_Session
```

**Sources:** [apps/Android/MnnLlmChat/app/src/main/cpp/llm_mnn_jni.cpp:91-162](), [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:28-115]()

## Hardware Acceleration: QNN Integration

The application integrates Qualcomm's QNN (Qualcomm AI Stack) for NPU acceleration.
*   **QnnModule**: Detects the SoC model (e.g., SM8650) and maps it to the appropriate Hexagon architecture (e.g., V75) ([apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/MainActivity.kt:58-58]()).
*   **Dynamic Loading**: QNN libraries are loaded dynamically at runtime.
*   **Build Configuration**: The app is built with `MNN_OPENCL=true` and `MNN_ARM82=true` to provide fallback and complementary acceleration paths ([apps/Android/MnnLlmChat/README.md:53-53]()).

## Build System and Page Size Support
The Android app supports the 16KB page size requirement for Android 15+ devices.
*   **CMake**: Configured with `-DANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON` ([apps/Android/MnnLlmChat/app/build.gradle:79-81]()).
*   **Linker Flags**: Uses `-Wl,-z,max-page-size=16384` for native libraries ([apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt:43-43]()).

**Sources:** [apps/Android/MnnLlmChat/app/build.gradle:79-81](), [apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt:42-44](), [apps/Android/MnnLlmChat/README.md:53-55]()

---

# Page: Android Model Management

# Android Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/Android/MnnLlmChat/README.md](apps/Android/MnnLlmChat/README.md)
- [apps/Android/MnnLlmChat/README_CN.md](apps/Android/MnnLlmChat/README_CN.md)
- [apps/Android/MnnLlmChat/app/build.gradle](apps/Android/MnnLlmChat/app/build.gradle)
- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/api/ApiSettingsUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/api/ApiSettingsUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/modelsettings/ModelSettingsConfigUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/modelsettings/ModelSettingsConfigUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/main/AndroidManifest.xml](apps/Android/MnnLlmChat/app/src/main/AndroidManifest.xml)
- [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json](apps/Android/MnnLlmChat/app/src/main/assets/model_market.json)
- [apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt](apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt)
- [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/MnnLlmApplication.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/MnnLlmApplication.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/LlmSession.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/LlmSession.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/FilterComponent.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/FilterComponent.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettings.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettings.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelUtils.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelUtils.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListAdapter.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListAdapter.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListFragment.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListFragment.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListItemUiState.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListItemUiState.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListManager.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListManager.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelmarket/ModelMarketViewModel.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelmarket/ModelMarketViewModel.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/ModelConfig.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/ModelConfig.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/SettingsBottomSheetFragment.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/SettingsBottomSheetFragment.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/update/UpdateChecker.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/update/UpdateChecker.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/utils/FileUtils.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/utils/FileUtils.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/manager/ApiServiceActionReceiver.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/manager/ApiServiceActionReceiver.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/application/Routing.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/application/Routing.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/models/OpenAiChatResponseModels.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/models/OpenAiChatResponseModels.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/routes/ChatRoutes.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/routes/ChatRoutes.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/routes/ModelsRoutes.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/routes/ModelsRoutes.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/utils/MessageTransformer.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/utils/MessageTransformer.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/runtime/DefaultLlmRuntimeController.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/runtime/DefaultLlmRuntimeController.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/runtime/RuntimeSessionReusePolicy.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/runtime/RuntimeSessionReusePolicy.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/service/ApiRuntimeSessionStartPolicy.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/service/ApiRuntimeSessionStartPolicy.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/service/ApiServiceCoordinator.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/service/ApiServiceCoordinator.kt)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_settings_sheet.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_settings_sheet.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values/arrays.xml](apps/Android/MnnLlmChat/app/src/main/res/values/arrays.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/xml/main_settings_prefs.xml](apps/Android/MnnLlmChat/app/src/main/res/xml/main_settings_prefs.xml)
- [apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/android/modelist/ModelListFragmentBottomPaddingTest.kt](apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/android/modelist/ModelListFragmentBottomPaddingTest.kt)
- [apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/network/utils/MessageTransformerTest.kt](apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/network/utils/MessageTransformerTest.kt)
- [apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/runtime/RuntimeSessionReusePolicyTest.kt](apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/runtime/RuntimeSessionReusePolicyTest.kt)
- [apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/service/ApiRuntimeSessionStartPolicyTest.kt](apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/service/ApiRuntimeSessionStartPolicyTest.kt)
- [apps/Android/MnnLlmChat/scripts/release.sh](apps/Android/MnnLlmChat/scripts/release.sh)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/op/PromptCacheTest.cpp](test/op/PromptCacheTest.cpp)
- [transformers/llm/engine/app/mls.cpp](transformers/llm/engine/app/mls.cpp)
- [transformers/llm/engine/app/mls_server.cpp](transformers/llm/engine/app/mls_server.cpp)
- [transformers/llm/engine/app/mls_server.hpp](transformers/llm/engine/app/mls_server.hpp)
- [transformers/llm/engine/app/remote_model_downloader.cpp](transformers/llm/engine/app/remote_model_downloader.cpp)

</details>



This document describes the model management subsystem in the Android MNN LLM Chat application. This system handles fetching model metadata via a centralized JSON market, orchestrating multi-source downloads, managing local storage organization, and handling persistent model configurations.

---

## Model Market and Metadata

The application uses a centralized JSON-based model market to discover and categorize available LLM, Diffusion, and Multimodal models.

### Market JSON Format
The market metadata is defined in `model_market.json`. It includes versioning, vendor ordering, and a comprehensive list of models with their respective sources and hardware requirements.

**Key Structure Fields**:
- `version`: String version used to trigger updates [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:2]().
- `tagTranslations`: Localization mapping for tags like "Vision", "Think", "ImageGen" [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:3-13]().
- `quickFilterTags`: Defines the UI filter chips (e.g., NPU, Video, Audio) [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:14-23]().
- `models`: An array of model objects containing metadata [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:46]().
  - `modelName`: Unique identifier for the model [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:48]().
  - `sources`: Mapping of providers (HuggingFace, ModelScope) to repository paths [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:57-60]().
  - `min_app_version`: Minimum app version required to run the model [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:61]().
  - `file_size`: Total size in bytes for download progress calculation [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:64]().

### Repository Management Flow
The `ModelRepository` manages the lifecycle of this metadata. The application supports "hot updates" where a remote model list can be fetched to display new models without requiring a full APK update [apps/Android/MnnLlmChat/README_CN.md:182]().

Sources: [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:1-120](), [apps/Android/MnnLlmChat/README_CN.md:182-183]()

---

## Download Manager and Distribution

MNN Android uses a robust download system designed to handle multi-gigabyte model files over unstable mobile networks.

### Distribution Sources
The app supports three primary distribution channels, configurable in `MainSettingsFragment` [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:99-139]():
1. **HuggingFace**: Global distribution via `taobao-mnn` organization [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:58]().
2. **ModelScope**: Optimized for users in mainland China via the `MNN` organization [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:59]().
3. **Modelers**: An alternative source for specific model types [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:105]().
4. **Local/ADB**: Support for side-loading models via `adb push` to the device storage [apps/Android/MnnLlmChat/README_CN.md:208]().

### Download Architecture
The system utilizes a foreground service to ensure downloads are not interrupted by the Android system's memory management or background limitations.

```mermaid
graph TB
    subgraph "UI Space (Kotlin)"
        MIF["ModelListFragment"] -- "starts" --> MIC["ModelItemHolder"]
        MIC -- "triggers" --> MDM["ModelDownloadManager"]
    end

    subgraph "Service Space (Android)"
        MDM -- "binds" --> DFS["DownloadForegroundService"]
        DFS -- "manages" --> ADM["Android DownloadManager"]
    end

    subgraph "Storage Space"
        ADM -- "writes to" --> LSO["Local Storage Organization"]
        LSO -- "notifies" --> DP["DownloadPersistentData"]
    end

    DP -- "updates" --> MIC
    
    style DFS stroke-dasharray: 5 5
```

**Key Entities**:
- `ModelDownloadManager`: Singleton that provides an API for checking download status and starting/pausing tasks [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:47]().
- `DownloadInfo`: Data class containing `DownloadState` (DOWNLOADING, PAUSED, COMPLETED, FAILED) and byte-level progress [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:15-16]().
- `DownloadForegroundService`: Handles the `FOREGROUND_SERVICE_DATA_SYNC` type to maintain network activity [apps/Android/MnnLlmChat/app/src/main/AndroidManifest.xml:57-58]().

Sources: [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:47-48](), [apps/Android/MnnLlmChat/app/src/main/AndroidManifest.xml:56-58](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:99-139]()

---

## Local Storage and Organization

Once downloaded, models are organized in a specific directory structure to facilitate the engine's loading process.

### Directory Structure
Models are typically stored in the app's files directory. The system includes a `StorageManagementActivity` to help users manage the significant disk space required by LLMs [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:148-152]().

```text
/data/user/0/com.alibaba.mnnllm.android/files/
└── models/
    └── qwen-7b-mnn/
        ├── config.json          # Model runtime configuration
        ├── extra_config.json    # User-specific overrides (threads, precision)
        ├── model.mnn            # MNN Computation Graph
        ├── model.mnn.weight     # Quantized weights
        └── tokenizer.txt        # Vocabulary for text processing
```

### Configuration and Session Management
The application uses a configuration system that distinguishes between the base model settings and user-defined runtime parameters.

- **Config Merging**: The `LlmSession` constructor in C++ takes `config` and `extra_config` JSON objects [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:177-178]().
- **Mmap Support**: To reduce memory pressure, the app supports memory-mapping weights via `use_mmap` settings [apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml:96]().
- **Cleanup**: `ModelDeletionHelper` is used to remove model files and clear associated `mmap` caches when a user deletes a model [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:150-165]().

Sources: [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:170-185](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:150-165](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:148-152]()

---

## Code Entity Association

The following diagram bridges the high-level management concepts to specific classes and files in the repository.

```mermaid
classDiagram
    class ModelItemHolder {
        +bind(ModelItemWrapper)
        +updateProgress(DownloadInfo)
        -render(ModelListItemUiState)
    }
    class ModelDownloadManager {
        <<Singleton>>
        +getInstance(Context)
        +startDownload(ModelItem)
        +getDownloadInfo(String modelId)
    }
    class MainSettingsFragment {
        +setupDownloadProvider()
        +setupStorageManagement()
    }
    class LlmSession {
        +LlmSession(String path, Json config)
        +Reset()
    }

    ModelItemHolder ..> ModelDownloadManager : uses to check status
    ModelDownloadManager ..> DownloadForegroundService : orchestrates
    MainSettingsFragment ..> ModelRepository : clears on provider change
    LlmSession ..> LlmNative : JNI Call
    
    %% File associations
    ModelItemHolder -- "ModelItemHolder.kt"
    ModelDownloadManager -- "ModelDownloadManager.java"
    MainSettingsFragment -- "MainSettingsFragment.kt"
    LlmSession -- "llm_session.cpp"
```

**Key Interactions**:
1. **Provider Switching**: When the download provider is changed (e.g., from HuggingFace to ModelScope), `ModelRepository.clear()` is called to force a metadata refresh [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:134]().
2. **UI Updates**: `ModelItemHolder` renders the UI state (title, tags, status) based on the `ModelListItemUiStateFactory` [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:78-84]().
3. **Session Loading**: `ChatActivity` initiates the model loading sequence via `setupSession()` [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:140]().

Sources: [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:71-107](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:122-137](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:111-142]()

---

# Page: QNN Integration and NPU Acceleration

# QNN Integration and NPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compile/other.md](docs/compile/other.md)
- [source/backend/qnn/CMakeLists.txt](source/backend/qnn/CMakeLists.txt)
- [source/backend/qnn/backend/QNNBackend.cpp](source/backend/qnn/backend/QNNBackend.cpp)
- [source/backend/qnn/backend/QNNBackend.hpp](source/backend/qnn/backend/QNNBackend.hpp)
- [source/backend/qnn/backend/QNNUtils.cpp](source/backend/qnn/backend/QNNUtils.cpp)
- [source/backend/qnn/backend/QNNUtils.hpp](source/backend/qnn/backend/QNNUtils.hpp)
- [source/backend/qnn/backend/QNNWrapper.cpp](source/backend/qnn/backend/QNNWrapper.cpp)
- [source/backend/qnn/backend/QNNWrapper.hpp](source/backend/qnn/backend/QNNWrapper.hpp)
- [source/backend/qnn/backend/dsprpc_interface.cc](source/backend/qnn/backend/dsprpc_interface.cc)
- [source/backend/qnn/backend/dsprpc_interface.h](source/backend/qnn/backend/dsprpc_interface.h)
- [source/backend/qnn/execution/QNNAttention.cpp](source/backend/qnn/execution/QNNAttention.cpp)
- [source/backend/qnn/execution/QNNBinary.cpp](source/backend/qnn/execution/QNNBinary.cpp)
- [source/backend/qnn/execution/QNNBinary.hpp](source/backend/qnn/execution/QNNBinary.hpp)
- [source/backend/qnn/execution/QNNConvolution.cpp](source/backend/qnn/execution/QNNConvolution.cpp)
- [source/backend/qnn/execution/QNNFlatten.cpp](source/backend/qnn/execution/QNNFlatten.cpp)
- [source/backend/qnn/execution/QNNLayerNorm.cpp](source/backend/qnn/execution/QNNLayerNorm.cpp)
- [source/backend/qnn/execution/QNNTopKV2.cpp](source/backend/qnn/execution/QNNTopKV2.cpp)
- [source/backend/qnn/execution/QNNTopKV2.hpp](source/backend/qnn/execution/QNNTopKV2.hpp)
- [tools/cpp/CMakeLists.txt](tools/cpp/CMakeLists.txt)
- [tools/cpp/MNN2QNNModel.cpp](tools/cpp/MNN2QNNModel.cpp)
- [tools/cpp/compilefornpu.cpp](tools/cpp/compilefornpu.cpp)
- [transformers/llm/engine/tools/generateLlmIO.cpp](transformers/llm/engine/tools/generateLlmIO.cpp)
- [transformers/llm/export/npu/generate_llm_qnn.py](transformers/llm/export/npu/generate_llm_qnn.py)

</details>



This document describes the Qualcomm Neural Network (QNN) SDK integration in the MNN Android ecosystem, enabling hardware-accelerated inference on Qualcomm Snapdragon NPUs (Neural Processing Units). The integration covers dynamic library loading, device-specific Hexagon DSP architecture mapping, and native backend implementation for executing Large Language Models (LLMs).

---

## Overview and Purpose

The QNN integration enables MNN to execute models on Qualcomm's dedicated NPU hardware. This offloads computation from the CPU/GPU to the specialized Hexagon DSP, providing significant performance gains for LLM prefill and decoding stages.

- **Hardware Acceleration**: Direct execution on Qualcomm Hexagon DSP cores using the HTP (Hexagon Tensor Processor) backend.
- **Dynamic Library Loading**: On-demand loading of Qualcomm proprietary libraries (`libQnnHtp.so`, `libQnnSystem.so`) to ensure compatibility with different DSP versions (V68-V79).
- **LLM Optimization**: Integration with MNN's transformer engine to support quantized LLM execution on NPU via specialized operator conversion and graph fusion.

**Sources**: [source/backend/qnn/backend/QNNBackend.cpp:24-35](), [source/backend/qnn/backend/QNNUtils.cpp:69-96]()

---

## QNN SDK Architecture and Device Mapping

### Hexagon Architecture Mapping

MNN maps specific Qualcomm System-on-Chip (SOC) models to their respective Hexagon DSP architecture versions. This mapping is critical for the `MNN2QNNModel` tool and the runtime initialization to ensure the correct instruction set is targeted.

| SOC Model | Hexagon Version | Typical Device |
|-----------|----------------|----------------|
| SM8750    | V79            | Snapdragon 8 Elite |
| SM8650    | V75            | Snapdragon 8 Gen 3 |
| SM8550    | V73            | Snapdragon 8 Gen 2 |
| SM8450    | V69            | Snapdragon 8 Gen 1 |
| SM8350    | V68            | Snapdragon 888     |

**Sources**: [tools/cpp/MNN2QNNModel.cpp:158-161](), [source/backend/qnn/backend/QNNBackend.cpp:101-127]()

### System Architecture

The following diagram illustrates the bridge between MNN's native code and the Qualcomm hardware abstraction layer.

**QNN System Bridge Diagram**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserRequest["User wants NPU Acceleration"]
    end

    subgraph "Code Entity Space (MNN Native)"
        QNNBackend["class QNNBackend"]
        QnnContext["struct QnnContext"]
        loadQNNSymbol["loadQNNSymbol()"]
        registerQNNOps["registerQNNOps()"]
    end

    subgraph "Qualcomm SDK Space (External)"
        libQnnHtp["libQnnHtp.so"]
        libQnnSystem["libQnnSystem.so"]
        QnnInterface["QnnInterface_getProviders"]
    end

    subgraph "Hardware Space"
        HexagonDSP["Qualcomm Hexagon DSP (HTP)"]
    end

    UserRequest --> QNNBackend
    QNNBackend --> QnnContext
    QnnContext --> loadQNNSymbol
    loadQNNSymbol -- "dlopen/dlsym" --> libQnnHtp
    loadQNNSymbol -- "dlopen/dlsym" --> libQnnSystem
    QNNBackend -- "Online Mode" --> registerQNNOps
    libQnnHtp --> QnnInterface
    QnnInterface --> HexagonDSP
```

**Sources**: [source/backend/qnn/backend/QNNBackend.cpp:27-37](), [source/backend/qnn/backend/QNNUtils.cpp:52-100](), [source/backend/qnn/backend/QNNUtils.cpp:115-158]()

---

## Native Implementation Details

### Library Loading and Symbol Resolution

MNN uses dynamic loading (`dlopen`/`dlsym`) to interface with QNN libraries. This is implemented in `loadQNNSymbol` to avoid hard dependencies at compile time.

1. **Symbol Resolution**: MNN searches for `QnnInterface_getProviders` in `libQnnHtp.so`. If `MNN_WITH_PLUGIN` is defined, it also loads `QnnSystemInterface_getProviders` from `libQnnSystem.so`.
2. **Platform Handling**: On Windows, it looks for `QnnHtp.dll` using `LoadLibraryA` and `GetProcAddress`.

**Sources**: [source/backend/qnn/backend/QNNUtils.cpp:52-100]()

### Backend Initialization Flow

The `createQnnContext` function initializes the QNN environment:

1. **Interface Acquisition**: Calls `QnnInterface_getProviders` to get the API function table (`QNN_INTERFACE_VER_TYPE`).
2. **Log Creation**: Initializes `qnnInterface.logCreate` with `QNN_LOG_LEVEL_ERROR`.
3. **Backend Creation**: Calls `qnnInterface.backendCreate` to initialize the HTP backend.
4. **Device Creation**: Calls `qnnInterface.deviceCreate` and `deviceGetPlatformInfo` to query `dspArch` and `socId`.

**Sources**: [source/backend/qnn/backend/QNNBackend.cpp:40-132]()

---

## Execution and Data Flow

The data flow between MNN Tensors and QNN NPU buffers involves layout conversion (typically to NHWC) and data type casting (e.g., Float32 to Float16/Int8).

**QNN Execution Data Flow**
```mermaid
sequenceDiagram
    participant MNN as MNN Runtime
    participant QB as QNNBackend
    participant QOP as QNNBinary/QNNConv
    participant NPU as Hexagon DSP

    MNN->>QB: onResize(inputs, outputs)
    QB->>QOP: onEncode(inputs, outputs)
    QOP->>QB: addNodeToGraph()
    MNN->>QB: onExecute()
    QB->>QB: QnnFloatToHalf (if FP16 mode)
    QB->>NPU: qnnInterface.graphExecute()
    NPU-->>QB: Computation Done
    QB->>QB: QnnHalfToFloat (Copy to MNN Tensor)
    QB-->>MNN: Execution Finished
```

**Key Execution Components**:
- **Operator Encoding**: `onEncode` in classes like `QNNBinary` handles broadcasting and scalar optimizations before adding nodes to the QNN graph. [source/backend/qnn/execution/QNNBinary.cpp:23-44]()
- **Data Conversion**: `QnnFloatToHalf` and `QnnHalfToFloat` handle FP32/FP16 conversions using `half.hpp` or ARMv8.2 instructions. [source/backend/qnn/backend/QNNUtils.cpp:24-44]()
- **Layout Management**: `getNHWCShape` converts MNN shapes to NHWC format required by the HTP backend. [source/backend/qnn/backend/QNNUtils.cpp:187-205]()

**Sources**: [source/backend/qnn/backend/QNNBackend.cpp:9-24](), [source/backend/qnn/backend/QNNUtils.cpp:24-44](), [source/backend/qnn/execution/QNNBinary.cpp:46-109]()

---

## LLM Integration and Tooling

### NPU Model Pipeline
For Large Language Models, MNN utilizes a specialized pipeline to convert and optimize models for the NPU.

1. **`generateIO`**: Generates reference input/output pairs for the LLM modules (prefill and decode) to validate NPU conversion. [transformers/llm/engine/tools/generateLlmIO.cpp:18-38]()
2. **`MNN2QNNModel`**: Compiles the MNN model into a QNN context binary. It generates `context_config.json` and `htp_backend_extensions.json` to configure VTCM memory (typically 8MB) and HVX threads (typically 4). [tools/cpp/MNN2QNNModel.cpp:23-62]()
3. **`compilefornpu`**: Analyzes the MNN graph and identifies subgraphs that can be offloaded to NPU, handling "break ops" like control flow or unsupported Attention variants. [tools/cpp/compilefornpu.cpp:103-115]()

### Python Export Logic
The `generate_llm_qnn.py` script automates the creation of QNN-ready LLMs by:
- Defining input shapes for `input_ids`, `attention_mask`, and `position_ids`.
- Handling specific logic for Qwen2.5/3.5 and VL models.
- Invoking `MNN2QNNModel` with the correct SOC ID and DSP architecture.

**Sources**: [transformers/llm/export/npu/generate_llm_qnn.py:19-77](), [transformers/llm/export/npu/generate_llm_qnn.py:168-177]()

---

## Build Configuration

To enable QNN support, the following CMake options are provided:

- `MNN_QNN`: Main toggle for the QNN backend. [source/backend/qnn/CMakeLists.txt:5]()
- `MNN_QNN_CONVERT_MODE`: Compiles the `MNN2QNNModel` tool and conversion logic. [source/backend/qnn/CMakeLists.txt:21-24]()
- `MNN_QNN_ONLINE_FINALIZE`: Enables online graph construction and op registration within the backend. [source/backend/qnn/CMakeLists.txt:36-38]()
- `QNN_SDK_ROOT`: Path to the Qualcomm QNN SDK headers and libraries. [source/backend/qnn/CMakeLists.txt:14-19]()

**Sources**: [source/backend/qnn/CMakeLists.txt:1-44](), [tools/cpp/CMakeLists.txt:71-76]()

---

# Page: TaoAvatar — 3D Digital Human Application

# TaoAvatar — 3D Digital Human Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JP.md](README_JP.md)
- [README_TW.md](README_TW.md)
- [apps/Android/Mnn3dAvatar/README.md](apps/Android/Mnn3dAvatar/README.md)
- [apps/Android/Mnn3dAvatar/README_CN.md](apps/Android/Mnn3dAvatar/README_CN.md)
- [apps/Android/MnnLlmChat/README_TW.md](apps/Android/MnnLlmChat/README_TW.md)
- [apps/Android/MnnLlmChat/app/src/main/res/values-zh-rCN/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values-zh-rCN/strings.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values-zh-rTW/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values-zh-rTW/strings.xml)
- [apps/Android/MnnLlmChat/assets/image_diffusion_new.jpg](apps/Android/MnnLlmChat/assets/image_diffusion_new.jpg)
- [apps/Android/MnnLlmChat/assets/image_home_new.jpg](apps/Android/MnnLlmChat/assets/image_home_new.jpg)
- [apps/Android/MnnLlmChat/assets/image_image_new.jpg](apps/Android/MnnLlmChat/assets/image_image_new.jpg)
- [apps/Android/MnnLlmChat/assets/image_sound_new.jpg](apps/Android/MnnLlmChat/assets/image_sound_new.jpg)
- [apps/Android/MnnTaoAvatar/README.md](apps/Android/MnnTaoAvatar/README.md)
- [apps/Android/MnnTaoAvatar/README_CN.md](apps/Android/MnnTaoAvatar/README_CN.md)
- [apps/Android/MnnTaoAvatar/app/src/main/res/values/strings.xml](apps/Android/MnnTaoAvatar/app/src/main/res/values/strings.xml)
- [project/android/apps/MnnLlmApp/README.md](project/android/apps/MnnLlmApp/README.md)
- [project/android/apps/MnnLlmApp/README_CN.md](project/android/apps/MnnLlmApp/README_CN.md)
- [tools/cpp/testModelWithDescribe.cpp](tools/cpp/testModelWithDescribe.cpp)
- [transformers/README.md](transformers/README.md)

</details>



The **MnnTaoAvatar** (also referred to as **TaoAvatar**) is a full-featured Android application that demonstrates a complete local multimodal pipeline for 3D digital humans. Based on the TaoAvatar research (arXiv:2503.17032v1), the application integrates multiple AI models to provide real-time interaction without requiring internet connectivity [apps/Android/MnnTaoAvatar/README.md:11-15]().

## Overview and Purpose

TaoAvatar serves as a reference implementation for complex, multi-model AI systems on mobile devices. It bridges the gap between natural language processing and visual 3D expression by executing five distinct model categories locally on the device [apps/Android/MnnTaoAvatar/README.md:13-17]():
*   **ASR (Automatic Speech Recognition):** Converts user voice input to text.
*   **LLM (Large Language Model):** Processes text and generates conversational responses.
*   **TTS (Text-to-Speech):** Synthesizes natural-sounding voice from LLM output.
*   **A2BS (Audio-to-BlendShape):** Generates 3D facial animation parameters (BlendShapes) from audio.
*   **NNR (Neural Rendering):** Renders the final high-fidelity 3D avatar frames in real-time.

Sources: [apps/Android/MnnTaoAvatar/README.md:11-22](), [README.md:32-35]()

## System Architecture and Data Flow

The TaoAvatar pipeline is designed for low-latency, privacy-focused interaction. The data flow begins with audio capture and terminates with the display of a neurally-rendered 3D human.

### Multimodal Pipeline Flow

The following diagram illustrates the "Natural Language Space" (Voice/Text) to "Code Entity Space" (MNN Models/Engines) transition.

**TaoAvatar Interaction Pipeline**
```mermaid
graph TD
    subgraph "Input Layer"
        "UserVoice"["User Voice Input"]
    end

    subgraph "Natural Language Processing"
        "SherpaASR"["ASR: sherpa-mnn-streaming"]
        "QwenLLM"["LLM: Qwen2.5-1.5B-MNN"]
    end

    subgraph "Synthesis and Animation"
        "MnnTTS"["TTS: bert-vits2-MNN / Supertonic"]
        "UniTalker"["A2BS: UniTalker-MNN"]
    end

    subgraph "Visual Rendering"
        "NNREngine"["NNR: TaoAvatar-NNR-MNN"]
        "Display"["Android Surface View"]
    end

    "UserVoice" --> "SherpaASR"
    "SherpaASR" -- "Text String" --> "QwenLLM"
    "QwenLLM" -- "Response Text" --> "MnnTTS"
    "MnnTTS" -- "Audio Buffer" --> "UniTalker"
    "MnnTTS" -- "Audio Output" --> "Display"
    "UniTalker" -- "BlendShape Coefficients" --> "NNREngine"
    "NNREngine" -- "Pixel Buffer" --> "Display"
```
Sources: [apps/Android/MnnTaoAvatar/README.md:15-31](), [apps/Android/MnnTaoAvatar/README.md:75-83](), [apps/Android/MnnTaoAvatar/README.md:67-70]()

## Key Model Components

TaoAvatar relies on specialized MNN-optimized models to maintain real-time performance on mobile hardware. Recent updates have introduced support for Supertonic TTS to improve voice quality [apps/Android/MnnTaoAvatar/README.md:67-69]().

| Component | Model Implementation | Purpose |
| :--- | :--- | :--- |
| **ASR** | `sherpa-mnn-streaming-zipformer` | Real-time bilingual (ZH/EN) speech recognition [apps/Android/MnnTaoAvatar/README.md:83]() |
| **LLM** | `Qwen2.5-1.5B MNN` | Core reasoning and conversation engine [apps/Android/MnnTaoAvatar/README.md:79]() |
| **TTS** | `bert-vits2-MNN` / `Supertonic` | High-quality voice synthesis [apps/Android/MnnTaoAvatar/README.md:68-80]() |
| **A2BS** | `UniTalker-MNN` | Maps audio features to facial BlendShapes [apps/Android/MnnTaoAvatar/README.md:81]() |
| **NNR** | `TaoAvatar-NNR-MNN` | Neural rendering for expressive 3D visuals [apps/Android/MnnTaoAvatar/README.md:82]() |

Sources: [apps/Android/MnnTaoAvatar/README.md:75-83](), [apps/Android/MnnTaoAvatar/README_CN.md:58-63](), [apps/Android/MnnTaoAvatar/README.md:67-70]()

## Technical Implementation Details

### Model Execution and Resource Management
The application requires high-performance hardware due to the concurrent execution of multiple heavy neural networks.

*   **Memory Management:** The app requires at least **8 GB RAM** to host the LLM, TTS, and Rendering models simultaneously [apps/Android/MnnTaoAvatar/README.md:45]().
*   **Hardware Acceleration:** It leverages MNN's CPU and GPU backends, specifically optimized for **Snapdragon 8 Gen 3** or **Dimensity 9200** class SoCs [apps/Android/MnnTaoAvatar/README.md:39-44]().
*   **Offline Execution:** All models are stored locally (~5 GB disk space), ensuring 100% privacy as no data is uploaded to external servers [apps/Android/MnnTaoAvatar/README.md:28-46]().

### Code-to-System Mapping
The following diagram maps the logical application features to the specific model assets and engine components within the MNN ecosystem.

**TaoAvatar Code Entity Mapping**
```mermaid
graph LR
    subgraph "MNN App Assets"
        "ModelFiles"["/sdcard/MnnTaoAvatar/models/"]
        "ConfigJSON"["config.json"]
    end

    subgraph "MNN Runtime Engines"
        "LlmEngine"["Llm Class (transformers/llm)"]
        "TtsModule"["mnn_tts Engine"]
        "A2BSModule"["UniTalker Inference"]
        "RenderKernel"["NNR Shader/Kernel"]
    end

    "ModelFiles" --> "LlmEngine"
    "ModelFiles" --> "TtsModule"
    "ModelFiles" --> "A2BSModule"
    "ConfigJSON" --> "LlmEngine"
    "TtsModule" -- "PCM Data" --> "A2BSModule"
    "A2BSModule" -- "BS Weights" --> "RenderKernel"
```
Sources: [apps/Android/MnnTaoAvatar/README.md:15-35](), [transformers/README.md:31-38](), [README_CN.md:107-111]()

## Requirements and Deployment

### Hardware Requirements
*   **Architecture:** ARM64 [apps/Android/MnnTaoAvatar/README.md:47]().
*   **SoC:** Flagship grade (Snapdragon 8 Gen 3 or equivalent) [apps/Android/MnnTaoAvatar/README.md:43]().
*   **Storage:** 5 GB free disk space [apps/Android/MnnTaoAvatar/README.md:46]().

### Build Process
The project is built using Gradle within Android Studio.
1.  Clone the MNN repository [apps/Android/MnnTaoAvatar/README.md:57]().
2.  Navigate to the application directory: `apps/Android/MnnTaoAvatar` [apps/Android/MnnTaoAvatar/README.md:58]().
3.  Deploy to a connected device using `./gradlew installDebug` [apps/Android/MnnTaoAvatar/README.md:63-67]().

Sources: [apps/Android/MnnTaoAvatar/README.md:37-68]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compile/cmake.md](docs/compile/cmake.md)
- [docs/compile/engine.md](docs/compile/engine.md)
- [docs/faq.md](docs/faq.md)
- [docs/inference/npu.md](docs/inference/npu.md)
- [docs/perf/README.md](docs/perf/README.md)
- [docs/perf/gemm_speed_benchmark.md](docs/perf/gemm_speed_benchmark.md)
- [docs/perf/gemv_bw_benchmark.md](docs/perf/gemv_bw_benchmark.md)
- [docs/tools/visual.md](docs/tools/visual.md)
- [project/android/build_32.sh](project/android/build_32.sh)
- [project/android/build_32_stl_shared.sh](project/android/build_32_stl_shared.sh)
- [source/backend/cpu/CPUEltwiseInt8.cpp](source/backend/cpu/CPUEltwiseInt8.cpp)
- [source/backend/opencl/CMakeLists.txt](source/backend/opencl/CMakeLists.txt)
- [test/MNNTestSuite.h](test/MNNTestSuite.h)
- [test/main.cpp](test/main.cpp)
- [test/sharedmem/AhardWareBufferTest.cpp](test/sharedmem/AhardWareBufferTest.cpp)
- [test/speed/GemvBWTest.cpp](test/speed/GemvBWTest.cpp)
- [tools/cpp/GetMNNInfo.cpp](tools/cpp/GetMNNInfo.cpp)
- [tools/cpp/GpuInterTest.cpp](tools/cpp/GpuInterTest.cpp)
- [tools/cpp/ModuleBasic.cpp](tools/cpp/ModuleBasic.cpp)
- [tools/cpp/backendTest.cpp](tools/cpp/backendTest.cpp)
- [tools/cpp/revertMNNModel.cpp](tools/cpp/revertMNNModel.cpp)
- [tools/cpp/testModel.cpp](tools/cpp/testModel.cpp)
- [tools/script/prue_mnn_ops.py](tools/script/prue_mnn_ops.py)
- [transformers/llm/engine/app/llm_benchmark.cpp](transformers/llm/engine/app/llm_benchmark.cpp)
- [transformers/llm/eval/README.md](transformers/llm/eval/README.md)

</details>



This section documents the development, debugging, and optimization tools available in the MNN ecosystem. These utilities assist with model validation, performance profiling, library customization, and troubleshooting common deployment issues.

For details on model conversion workflows, see [Model Conversion and Optimization](#5). For backend-specific configuration, see [Hardware Backends](#3). For LLM-specific tools, see [Large Language Model Support](#7).

---

## Development and Debugging Tools

MNN provides command-line utilities and scripts for inspecting models, validating correctness, pruning unused operators, and visualizing model structure. For a deep dive into these techniques, see [Development and Debugging Tools](#9.1).

### GetMNNInfo - Model Inspector

`GetMNNInfo` extracts metadata and operator lists from MNN models without executing inference. This tool is essential for understanding model structure and generating operator lists for library pruning.

#### Usage
```bash
./GetMNNInfo model.mnn
```

#### Output Information
- **Model Metadata**: Default dimension format, input/output names, shapes, and types [tools/cpp/GetMNNInfo.cpp:87-105]().
- **Version & BizCode**: Model version string and business logic identifier [tools/cpp/GetMNNInfo.cpp:107-114]().
- **Operator List**: Scans the model's FlatBuffer (including subgraphs) to extract all operator types, which are then appended to `op.txt` [tools/cpp/GetMNNInfo.cpp:122-162]().

**Sources:** [tools/cpp/GetMNNInfo.cpp:1-166]()

### Netron Visualization

MNN models can be visualized using Netron, which has official MNN format support. Netron displays graph topology, tensor shapes, operator attributes, and weight values [docs/tools/visual.md:1-11]().

- **Desktop**: Supports macOS, Linux, and Windows [docs/tools/visual.md:13-16]().
- **Python**: `pip install netron` followed by `netron.start('model.mnn')` [docs/tools/visual.md:17, 29]().

**Sources:** [docs/tools/visual.md:1-32]()

### Operator Pruning Script

The `prue_mnn_ops.py` script removes unused operators from MNN's source code to reduce binary size for mobile or embedded deployments [tools/script/prue_mnn_ops.py:1-127]().

1. **Extract**: Use `GetMNNInfo` to generate `op.txt` [tools/cpp/GetMNNInfo.cpp:122-162]().
2. **Prune**: Run `python3 tools/script/prue_mnn_ops.py op.txt ${MNN_ROOT}` [tools/script/prue_mnn_ops.py:45]().
3. **Rebuild**: Compile MNN with modified registries in `CPUOPRegister.cpp`, `MetalOPRegister.mm`, and `ShapeRegister.cpp` [tools/script/prue_mnn_ops.py:5-11]().

**Sources:** [tools/script/prue_mnn_ops.py:1-127](), [docs/faq.md:321-342]()

### ModuleBasic - Model Validation Tool

`ModuleBasic` is the primary tool for validating model correctness against reference outputs using the Module API [tools/cpp/ModuleBasic.cpp:1-536]().

- **Validation**: Compares model outputs against `.txt` or `.mnn` reference data, reporting relative error rates and checking for NaN/Inf values [tools/cpp/ModuleBasic.cpp:27-86]().
- **Debug Features**: Controlled via `runMask` bit flags, including tensor dumping (bit 1), statistics (bit 2), and time tracing (bit 4) [tools/cpp/ModuleBasic.cpp:125-139, 215-230]().

**Sources:** [tools/cpp/ModuleBasic.cpp:1-536]()

---

## Performance Optimization and Profiling

MNN provides profiling tools and optimization strategies to maximize inference performance across hardware backends. For detailed optimization guides, see [Performance Optimization and Profiling](#9.2).

### Benchmark and Evaluation Tools

MNN includes specialized benchmarking tools for standard inference and Large Language Models (LLMs).

- **Inference Benchmark**: `MNN_BUILD_BENCHMARK` builds performance testing tools that report latency statistics [docs/compile/cmake.md:68]().
- **LLM Evaluation**: Tools like `llm_bench` and `ppl_eval` measure token generation speed and model perplexity [transformers/llm/eval/README.md:1-62]().
- **Microbenchmarks**: Specialized tests for GEMM and GEMV bandwidth help identify hardware bottlenecks [docs/perf/README.md:1-13]().

### Profiling and Tuning

- **Time Tracing**: Enable with `MNN_OPEN_TIME_TRACE` to get per-operator timing breakdowns [tools/cpp/ModuleBasic.cpp:14]().
- **Memory Optimization**: Use `MNN_LOW_MEMORY` and `BackendConfig::Memory_Low` to enable weight-quantized execution and reduced RAM footprint [docs/compile/cmake.md:100](), [docs/faq.md:120-124]().
- **Hardware Acceleration**: Support for CPU core affinity, GPU auto-tuning (OpenCL/Vulkan), and ARM KleidiAI integration [docs/compile/cmake.md:106-107](), [test/main.cpp:69-73]().

**Sources:** [docs/compile/cmake.md:1-115](), [transformers/llm/eval/README.md:1-62](), [docs/perf/README.md:1-13]()

---

## MNNCLI and MLS Server

The MNN ecosystem includes command-line management tools and a specialized Large Language Model (LLM) server. For details, see [MNNCLI and MLS Server](#9.3).

- **MNNCLI**: A unified command-line tool for model management, conversion, and deployment.
- **MLS (MNN LLM Server)**: Provides local LLM inference via HTTP APIs compatible with OpenAI and Anthropic formats. It leverages the MNN LLM Engine for optimized local execution.

---

## Frequently Asked Questions

Common issues regarding compilation, model conversion, and runtime errors are documented in the FAQ. For solutions to common problems, see [Frequently Asked Questions](#9.4).

- **Compilation**: Handling Protobuf version conflicts and CMake environment issues [docs/faq.md:34-79]().
- **Conversion**: Troubleshooting "NOT_SUPPORTED_OP" and result inconsistencies [docs/faq.md:103-116]().
- **Runtime**: Solving "compute shape error" and layout conversion (NC4HW4) issues [docs/faq.md:138-179]().

**Sources:** [docs/faq.md:1-411]()

---

## Tooling System Overview

The following diagram illustrates how MNN tools bridge the gap between high-level models and hardware-optimized binaries.

### MNN Tooling Ecosystem Architecture
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["Developer / Researcher"]
        Task1["Inspect Model Structure"]
        Task2["Validate Results"]
        Task3["Optimize Binary Size"]
    end

    subgraph "Code_Entity_Space"
        MNN_Model[/"model.mnn"/]
        
        subgraph "Inspection_Layer"
            GetMNNInfo["GetMNNInfo.cpp"]
            Netron["Netron (JS/Python)"]
        end
        
        subgraph "Execution_Layer"
            ModuleBasic["ModuleBasic.cpp"]
            TestModel["testModel.cpp"]
        end
        
        subgraph "Optimization_Layer"
            PruneScript["prue_mnn_ops.py"]
            RegCPU["CPUOPRegister.cpp"]
            RegMetal["MetalOPRegister.mm"]
        end
    end

    User --> Task1
    User --> Task2
    User --> Task3

    Task1 --> GetMNNInfo
    Task1 --> Netron
    Task2 --> ModuleBasic
    Task2 --> TestModel
    Task3 --> PruneScript

    GetMNNInfo --> MNN_Model
    ModuleBasic --> MNN_Model
    PruneScript --> RegCPU
    PruneScript --> RegMetal
```
**Sources:** [tools/cpp/GetMNNInfo.cpp](), [tools/cpp/ModuleBasic.cpp](), [tools/script/prue_mnn_ops.py](), [tools/cpp/testModel.cpp]()

### Performance Diagnostic Flow
```mermaid
graph LR
    subgraph "Performance_Profiling_Flow"
        Start["Run Inference"]
        Trace["MNN_OPEN_TIME_TRACE"]
        Stats["_initTensorStatic()"]
        
        subgraph "Metrics"
            Latency["Avg/Min/Max Latency"]
            OpBreakdown["Per-Op Time Trace"]
            MemUsage["Memory Mode"]
        end
        
        Start --> Trace
        Trace --> Stats
        Stats --> Latency
        Stats --> OpBreakdown
        Stats --> MemUsage
    end
```
**Sources:** [tools/cpp/ModuleBasic.cpp:14, 132, 540-586](), [test/main.cpp:27-56]()

---

# Page: Development and Debugging Tools

# Development and Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compile/cmake.md](docs/compile/cmake.md)
- [docs/compile/engine.md](docs/compile/engine.md)
- [docs/faq.md](docs/faq.md)
- [docs/inference/npu.md](docs/inference/npu.md)
- [docs/perf/README.md](docs/perf/README.md)
- [docs/perf/gemm_speed_benchmark.md](docs/perf/gemm_speed_benchmark.md)
- [docs/perf/gemv_bw_benchmark.md](docs/perf/gemv_bw_benchmark.md)
- [docs/tools/visual.md](docs/tools/visual.md)
- [project/android/build_32.sh](project/android/build_32.sh)
- [project/android/build_32_stl_shared.sh](project/android/build_32_stl_shared.sh)
- [source/backend/cpu/CPUEltwiseInt8.cpp](source/backend/cpu/CPUEltwiseInt8.cpp)
- [source/backend/opencl/CMakeLists.txt](source/backend/opencl/CMakeLists.txt)
- [test/MNNTestSuite.h](test/MNNTestSuite.h)
- [test/main.cpp](test/main.cpp)
- [test/sharedmem/AhardWareBufferTest.cpp](test/sharedmem/AhardWareBufferTest.cpp)
- [test/speed/GemvBWTest.cpp](test/speed/GemvBWTest.cpp)
- [tools/cpp/GetMNNInfo.cpp](tools/cpp/GetMNNInfo.cpp)
- [tools/cpp/GpuInterTest.cpp](tools/cpp/GpuInterTest.cpp)
- [tools/cpp/ModuleBasic.cpp](tools/cpp/ModuleBasic.cpp)
- [tools/cpp/backendTest.cpp](tools/cpp/backendTest.cpp)
- [tools/cpp/revertMNNModel.cpp](tools/cpp/revertMNNModel.cpp)
- [tools/cpp/testModel.cpp](tools/cpp/testModel.cpp)
- [tools/script/prue_mnn_ops.py](tools/script/prue_mnn_ops.py)
- [transformers/llm/engine/app/llm_benchmark.cpp](transformers/llm/engine/app/llm_benchmark.cpp)
- [transformers/llm/eval/README.md](transformers/llm/eval/README.md)

</details>



This document covers the development and debugging tools available in the MNN ecosystem. These tools enable developers to inspect models, verify conversion correctness, prune library size, visualize model structure, and debug inference issues. For model conversion functionality, see section 5.1. For performance profiling and optimization, see section 9.2.

The tools documented here include:
- **GetMNNInfo**: Model inspection and operator list extraction.
- **prue_mnn_ops.py**: Library size reduction through operator pruning.
- **Netron**: Model visualization.
- **Test scripts**: Model conversion correctness verification.
- **ModuleBasic**: Runtime debugging with configurable debug modes.
- **Evaluation tools**: LLM-specific evaluation utilities.

---

## Tool Ecosystem Overview

The following diagram illustrates the relationship between the various development tools and the code entities they interact with.

**MNN Development Toolchain Map**
```mermaid
graph TB
    subgraph "Model Inspection"
        GetMNNInfo["GetMNNInfo<br/>tools/cpp/GetMNNInfo.cpp"]
        ModelInfo["Model Info Output<br/>Inputs/Outputs/Version"]
        OpList["Operator List<br/>op.txt"]
    end
    
    subgraph "Library Pruning"
        OpListFile["op.txt<br/>Required Operators"]
        PruneScript["prue_mnn_ops.py<br/>tools/script/prue_mnn_ops.py"]
        RegisterFiles["Register Files<br/>CPUOPRegister.cpp<br/>GeometryOPRegister.cpp"]
        PrunedLib["Pruned MNN Library<br/>Reduced Size"]
    end
    
    subgraph "Visualization"
        MNNModel["MNN Model<br/>.mnn file"]
        Netron["Netron Visualizer<br/>docs/tools/visual.md"]
        VisualOutput["Interactive Graph<br/>Operator Details"]
    end
    
    subgraph "Verification"
        OrigModel["Original Model<br/>ONNX/TF/Torch"]
        TestModel["testModel<br/>tools/cpp/testModel.cpp"]
        MNNModel2["Converted MNN Model"]
        VerifyResult["Verification Result<br/>correctness check"]
    end
    
    subgraph "Runtime Debugging"
        ModuleBasic["ModuleBasic<br/>tools/cpp/ModuleBasic.cpp"]
        DebugFlags["Debug Flags<br/>runMask bits"]
        DebugOutput["Debug Output<br/>Tensor Dumps<br/>Time Traces"]
    end
    
    subgraph "LLM Evaluation"
        LLMModel["LLM Config<br/>config.json"]
        PplEval["ppl_eval<br/>transformers/llm/eval/"]
        EvalScripts["Python Eval Scripts<br/>evaluate_perplexity.py"]
        Metrics["Evaluation Metrics<br/>PPL/Accuracy"]
    end
    
    GetMNNInfo --> ModelInfo
    GetMNNInfo --> OpList
    
    OpList --> OpListFile
    OpListFile --> PruneScript
    PruneScript --> RegisterFiles
    RegisterFiles --> PrunedLib
    
    MNNModel --> Netron
    Netron --> VisualOutput
    
    OrigModel --> TestModel
    TestModel --> MNNModel2
    TestModel --> VerifyResult
    
    ModuleBasic --> DebugFlags
    DebugFlags --> DebugOutput
    
    LLMModel --> PplEval
    LLMModel --> EvalScripts
    PplEval --> Metrics
    EvalScripts --> Metrics
```
Sources: [tools/cpp/GetMNNInfo.cpp:1-167](), [tools/script/prue_mnn_ops.py:1-127](), [docs/tools/visual.md:1-32](), [tools/cpp/ModuleBasic.cpp:1-106](), [transformers/llm/eval/README.md:1-62](), [tools/cpp/testModel.cpp:61-218]()

---

## Model Inspection with GetMNNInfo

The `GetMNNInfo` tool extracts comprehensive information from MNN models including input/output specifications, operator types, and model metadata. It also generates an operator list file used for library pruning.

### Output Information
The tool displays:
- **Default dimension format**: NCHW, NHWC, or NC4HW4 [tools/cpp/GetMNNInfo.cpp:88]().
- **Input tensors**: Name, dimension format, shape, and data type [tools/cpp/GetMNNInfo.cpp:90-102]().
- **Output tensors**: Names [tools/cpp/GetMNNInfo.cpp:103-106]().
- **Model version**: MNN version string [tools/cpp/GetMNNInfo.cpp:107-111]().
- **Metadata**: Key-value pairs stored in model [tools/cpp/GetMNNInfo.cpp:115-121]().
- **Operator list**: Appended to an `op.txt` file for use in pruning [tools/cpp/GetMNNInfo.cpp:157-163]().

### Key Implementation Details
The tool uses `Module::load` to retrieve structured information about inputs and outputs [tools/cpp/GetMNNInfo.cpp:81-86](). For operator extraction, it uses `Interpreter::createFromFile` to access the raw FlatBuffer, then traverses the main `oplists` and all `subgraphs` to collect unique operator types via `EnumNameOpType` [tools/cpp/GetMNNInfo.cpp:138-154]().

Sources: [tools/cpp/GetMNNInfo.cpp:74-165]()

---

## Library Pruning with prue_mnn_ops.py

The `prue_mnn_ops.py` script reduces MNN library size by removing unused operator registrations.

### Workflow
1. **Generate Operator List**: Run `GetMNNInfo` on models to generate `op.txt`.
2. **Run Pruning Script**: `python3 tools/script/prue_mnn_ops.py op.txt ${MNN_ROOT}`.
3. **Rebuild**: Recompile MNN.

### Files Modified
The script modifies registration files by filtering out `OpType` entries not present in the provided list:
- `source/backend/cpu/CPUOPRegister.cpp` [tools/script/prue_mnn_ops.py:6-6]().
- `source/backend/metal/MetalOPRegister.mm` [tools/script/prue_mnn_ops.py:7-7]().
- `source/shape/ShapeRegister.cpp` [tools/script/prue_mnn_ops.py:11-11]().
- `source/geometry/GeometryOPRegister.cpp` [tools/script/prue_mnn_ops.py:92-92]().

### Default Operators
Certain operators are always retained for runtime stability, including `OpType_Cast`, `OpType_Raster`, `OpType_While`, and quantization converters like `OpType_FloatToInt8` [tools/script/prue_mnn_ops.py:48-55]().

Sources: [tools/script/prue_mnn_ops.py:1-127]()

---

## Model Visualization with Netron

MNN officially maintains `Netron` support for visualizing `.mnn` models.

| Feature | Description |
| :--- | :--- |
| **Topology Display** | Shows graph connections and operator flow [docs/tools/visual.md:10](). |
| **Operator Details** | Displays `Operator`, `Input`, and `Output` content [docs/tools/visual.md:10](). |
| **Weight Inspection** | Displays structured `weight`, `scale`, and `bias` data [docs/tools/visual.md:11](). |
| **Persistence** | Supports saving visualized graphs as images [docs/tools/visual.md:9](). |

Sources: [docs/tools/visual.md:1-32]()

---

## Runtime Debugging with ModuleBasic

`ModuleBasic` is a comprehensive tool for runtime debugging and benchmarking using the Express Module API.

### Debug Modes (runMask)
The `runMask` argument controls various debugging behaviors [tools/cpp/ModuleBasic.cpp:126-134]():
- **Bit 0 (1)**: Enables tensor dumping via `_initDebug()` [tools/cpp/ModuleBasic.cpp:129]().
- **Bit 1 (2)**: Enables tensor statistics via `_initTensorStatic()` [tools/cpp/ModuleBasic.cpp:132]().
- **Bit 7 (128)**: Loads `input.mnn` and `output.mnn` directly instead of using JSON [tools/cpp/ModuleBasic.cpp:139-142]().

### Implementation Logic
`ModuleBasic` loads models using `Module::load` [tools/cpp/ModuleBasic.cpp:106-112](). It can parse input shapes and values from a JSON file [tools/cpp/ModuleBasic.cpp:158-191](). During execution, it supports time tracing via `MNN_OPEN_TIME_TRACE` and `AutoTime` to measure operator latency [tools/cpp/ModuleBasic.cpp:14-15]().

Sources: [tools/cpp/ModuleBasic.cpp:1-191]()

---

## Model Correctness: testModel

The `testModel.cpp` utility verifies inference correctness by comparing MNN outputs against expected results provided in text files.

**Verification Data Flow**
```mermaid
graph LR
    ModelPath["modelPath<br/>argv[1]"]
    GivenName["givenName<br/>argv[2]"]
    ExpectName["expectName<br/>argv[3]"]
    
    LoadModel["Interpreter::createFromFile"]
    CreateSession["net->createSession"]
    
    MapInput["inputTensor->map<br/>MAP_TENSOR_WRITE"]
    RunSession["net->runSession"]
    
    Compare["TensorUtils::compareTensors"]
    
    ModelPath --> LoadModel
    LoadModel --> CreateSession
    GivenName --> MapInput
    MapInput --> RunSession
    RunSession --> Compare
    ExpectName --> Compare
```
Sources: [tools/cpp/testModel.cpp:61-218]()

### Key Functions
- **createTensor**: Reads values from a text file and populates a `MNN::Tensor` [tools/cpp/testModel.cpp:44-59]().
- **compareTensors**: Performs element-wise comparison between the output and the expected tensor using a specified `tolerance` [tools/cpp/testModel.cpp:192]().

Sources: [tools/cpp/testModel.cpp:1-218]()

---

## LLM Evaluation Tools

Specialized tools exist for evaluating Large Language Models (LLMs) within the MNN framework.

### Evaluation Scripts
- **evaluate_perplexity.py**: Calculates the Perplexity (PPL) of a language model to measure generation quality [transformers/llm/eval/README.md:18-20]().
- **ppl_eval**: A C++ implementation for calculating PPL, suitable for environments without Python [transformers/llm/eval/README.md:52-54]().
- **evaluate_chat_ceval.py**: Evaluates models on the CEval (Chinese Education Evaluation) dataset [transformers/llm/eval/README.md:7-9]().
- **llm_eval.py**: Provides general evaluation tasks using the `lm_eval` library [transformers/llm/eval/README.md:29-31]().

Sources: [transformers/llm/eval/README.md:1-62]()

---

## Debugging Techniques

### Common Issues and Solutions
- **Shape Errors**: If `compute shape error` occurs, developers can define `MNN_DEBUG_TENSOR_SIZE` in `source/shape/SizeComputer.cpp` to print per-layer shape information during inference [docs/faq.md:173-178]().
- **Intermediate Results**: To inspect internal tensors, add the tensor names to `config.saveTensors` in the `Interpreter` API or include them in the `outputNames` list when using the `Module` API [docs/faq.md:190-198]().
- **Android Logging**: By default, MNN uses `printf`. For App integration, use `-DMNN_USE_LOGCAT=ON` to route logs to `adb logcat` [docs/faq.md:180-182]().
- **Memory Debugging**: Use the `MNN_DEBUG_MEMORY` CMake macro to enable memory debugging during runtime [docs/compile/cmake.md:23]().

Sources: [docs/faq.md:1-230](), [docs/compile/cmake.md:23]()

---

# Page: Performance Optimization and Profiling

# Performance Optimization and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compile/cmake.md](docs/compile/cmake.md)
- [docs/compile/engine.md](docs/compile/engine.md)
- [docs/faq.md](docs/faq.md)
- [docs/inference/npu.md](docs/inference/npu.md)
- [docs/perf/README.md](docs/perf/README.md)
- [docs/perf/gemm_speed_benchmark.md](docs/perf/gemm_speed_benchmark.md)
- [docs/perf/gemv_bw_benchmark.md](docs/perf/gemv_bw_benchmark.md)
- [docs/tools/visual.md](docs/tools/visual.md)
- [source/backend/cpu/CPUAttention.hpp](source/backend/cpu/CPUAttention.hpp)
- [source/backend/cpu/CPUBackend.cpp](source/backend/cpu/CPUBackend.cpp)
- [source/backend/cpu/CPUBackend.hpp](source/backend/cpu/CPUBackend.hpp)
- [source/backend/cpu/CPUBinary.cpp](source/backend/cpu/CPUBinary.cpp)
- [source/backend/cpu/CPUBinary.hpp](source/backend/cpu/CPUBinary.hpp)
- [source/backend/cpu/CPUKVCacheManager.cpp](source/backend/cpu/CPUKVCacheManager.cpp)
- [source/backend/cpu/CPUKVCacheManager.hpp](source/backend/cpu/CPUKVCacheManager.hpp)
- [source/backend/cpu/CPUMatMul.cpp](source/backend/cpu/CPUMatMul.cpp)
- [source/backend/cpu/CPUMatMul.hpp](source/backend/cpu/CPUMatMul.hpp)
- [source/backend/cpu/CPURaster.cpp](source/backend/cpu/CPURaster.cpp)
- [source/backend/cpu/CPURaster.hpp](source/backend/cpu/CPURaster.hpp)
- [source/backend/cpu/ThreadPool.cpp](source/backend/cpu/ThreadPool.cpp)
- [source/backend/cpu/ThreadPool.hpp](source/backend/cpu/ThreadPool.hpp)
- [source/backend/cpu/compute/TurboQuant.hpp](source/backend/cpu/compute/TurboQuant.hpp)
- [source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp)
- [source/backend/opencl/CMakeLists.txt](source/backend/opencl/CMakeLists.txt)
- [source/core/Concurrency.h](source/core/Concurrency.h)
- [source/core/KVMeta.hpp](source/core/KVMeta.hpp)
- [test/core/ThreadPoolTest.cpp](test/core/ThreadPoolTest.cpp)
- [test/speed/GemvBWTest.cpp](test/speed/GemvBWTest.cpp)
- [test/speed/MatMulSpeed.cpp](test/speed/MatMulSpeed.cpp)
- [tools/cpp/GetMNNInfo.cpp](tools/cpp/GetMNNInfo.cpp)
- [tools/cpp/ModuleBasic.cpp](tools/cpp/ModuleBasic.cpp)
- [tools/script/prue_mnn_ops.py](tools/script/prue_mnn_ops.py)
- [transformers/llm/benchmark/llm_nightly.sh](transformers/llm/benchmark/llm_nightly.sh)
- [transformers/llm/engine/tools/CMakeLists.txt](transformers/llm/engine/tools/CMakeLists.txt)
- [transformers/llm/engine/tools/llm_bench.cpp](transformers/llm/engine/tools/llm_bench.cpp)
- [transformers/llm/engine/tools/ppl_eval.cpp](transformers/llm/engine/tools/ppl_eval.cpp)
- [transformers/llm/eval/README.md](transformers/llm/eval/README.md)
- [transformers/llm/eval/evaluate_perplexity.py](transformers/llm/eval/evaluate_perplexity.py)
- [transformers/llm/eval/llm_eval.py](transformers/llm/eval/llm_eval.py)

</details>



This document covers tools and techniques for profiling MNN models, identifying performance bottlenecks, and applying optimization strategies. For model conversion options, see [Model Conversion and Optimization](#5). For backend-specific implementation details, see [Hardware Backends](#3).

---

## Overview

MNN provides several tools for performance analysis and optimization:

| Tool Category | Tools | Primary Use Case |
|--------------|-------|------------------|
| **Profiling** | `ModuleBasic`, `llm_bench`, time trace | Identify bottlenecks, measure latency |
| **Benchmarking** | `benchmark.out`, `ppl_eval`, `evaluate_perplexity.py` | Compare configurations, regression testing |
| **Model Analysis** | `GetMNNInfo`, Netron visualization | Inspect operators, validate conversion |
| **Optimization** | Operator pruning, quantization, thread tuning | Reduce size, memory, latency |

**Profiling Workflow**:

```mermaid
graph LR
    Model["MNN Model"] --> Inspect["GetMNNInfo<br/>List operators"]
    Inspect --> Profile["ModuleBasic / llm_bench<br/>Time trace"]
    Profile --> Identify["Identify<br/>Bottlenecks"]
    Identify --> Optimize["Apply<br/>Optimizations"]
    Optimize --> Benchmark["Benchmark<br/>Verify gains"]
    Benchmark --> Deploy["Deploy"]
    
    Optimize -.-> Prune["Operator<br/>Pruning"]
    Optimize -.-> Quant["Quantization"]
    Optimize -.-> Thread["Thread<br/>Tuning"]
```

Sources: [tools/cpp/ModuleBasic.cpp:1-106](), [tools/cpp/GetMNNInfo.cpp:1-167]()

---

## Profiling Tools

### ModuleBasic - Primary Benchmarking Tool

`ModuleBasic.out` is the main command-line tool for profiling and benchmarking MNN models using the `Module` API.

**Diagram: ModuleBasic Execution Flow**:

```mermaid
graph TB
    Start["ModuleBasic.out"] --> LoadInput["Load input.json<br/>or input.mnn"]
    LoadInput --> CreateModule["MNN::Express::Module::load()"]
    CreateModule --> FirstRun["First Run:<br/>Correctness Check"]
    FirstRun --> Benchmark{runLoops > 0?}
    
    Benchmark -->|Yes| Loop["Run Inference<br/>runLoops times"]
    Benchmark -->|No| End["Exit"]
    
    Loop --> Measure["Measure:<br/>min/avg/max time"]
    Measure --> TimeTrace{runMask & 4?}
    
    TimeTrace -->|Yes| Dump["Dump Per-Op<br/>Time Trace"]
    TimeTrace -->|No| End
    
    Dump --> End
```

**Key Parameters**:
- `runMask`: Bitwise flags for profiling. `1` for debug, `2` for tensor static, `4` enables `MNN_OPEN_TIME_TRACE` logic [tools/cpp/ModuleBasic.cpp:125-134]().
- `precision|memory`: Encoded integer to set `BackendConfig` precision and memory modes [tools/cpp/ModuleBasic.cpp:109]().
- `enableKleidiAI`: Boolean to toggle `CPU_ENABLE_KLEIDIAI` hint [tools/cpp/ModuleBasic.cpp:109]().

Sources: [tools/cpp/ModuleBasic.cpp:106-200](), [source/backend/cpu/CPUBackend.cpp:206-214]()

### llm_bench - Specialized LLM Profiling

For Large Language Models, `llm_bench` provides token-level performance metrics (Prefill vs. Decode speeds).

**Diagram: LLM Benchmarking Entities**:

```mermaid
graph TD
    Bench["llm_bench.cpp"] --> Engine["Llm Class<br/>(transformers/llm/llm.hpp)"]
    Engine --> KVCache["CPUKVCacheManager<br/>(source/backend/cpu/CPUKVCacheManager.cpp)"]
    
    Bench --> Metrics["TestInstance Struct"]
    Metrics --> P["prefillUs"]
    Metrics --> D["decodeUs"]
    Metrics --> T["tps (Tokens/Sec)"]
```

**Implementation Details**:
- **Runtime Parameters**: Configures `backends`, `threads`, `precision`, and `memory` modes [transformers/llm/engine/tools/llm_bench.cpp:25-37]().
- **SME2 Optimization**: Allows tuning the `divisionRatioSme2Neon` for ARMv9 devices [transformers/llm/engine/tools/llm_bench.cpp:34]().
- **KV Cache Profiling**: Tracks `kvCache` usage and performance [transformers/llm/engine/tools/llm_bench.cpp:44]().

Sources: [transformers/llm/engine/tools/llm_bench.cpp:25-67](), [transformers/llm/engine/tools/llm_bench.cpp:166-187]()

### Time Trace API

For programmatic profiling, MNN uses a global time trace infrastructure enabled by `#define MNN_OPEN_TIME_TRACE`.

**Usage in Code**:
```cpp
#define MNN_OPEN_TIME_TRACE
#include <MNN/AutoTime.hpp>

// Records scope duration automatically
{
    AUTOTIME; 
    // code to measure
}
```
Sources: [tools/cpp/ModuleBasic.cpp:14-15](), [transformers/llm/engine/tools/llm_bench.cpp:20-21]()

---

## Benchmarking & Evaluation

### Perplexity Evaluation (PPL)

Perplexity is used to measure LLM accuracy. MNN provides `ppl_eval.cpp` and `evaluate_perplexity.py`.

**Data Flow in evaluate_perplexity.py**:
1. Load model with `mnnllm.create()` and set `all_logits: True` [transformers/llm/eval/evaluate_perplexity.py:11-13]().
2. Load dataset and encode text into `input_ids` [transformers/llm/eval/evaluate_perplexity.py:19-28]().
3. Slice input tokens into chunks and run `model.forward(chunk_ids)` to get `logits` [transformers/llm/eval/evaluate_perplexity.py:37-41]().
4. Compute `CrossEntropyLoss` between `logits` and shifted `target_ids` [transformers/llm/eval/evaluate_perplexity.py:46-49]().
5. Calculate final PPL as `torch.exp(mean(nlls))` [transformers/llm/eval/evaluate_perplexity.py:56]().

Sources: [transformers/llm/eval/evaluate_perplexity.py:9-57](), [transformers/llm/engine/tools/ppl_eval.cpp:1-128]()

---

## Optimization Strategies

### CPU Threading and Affinity

MNN uses a custom `ThreadPool` for parallel execution.

**Implementation Details**:
- **CPU Affinity**: `CPURuntime::_bindCPUCore()` uses `MNNSetSchedAffinity` to lock threads to specific cores (Big/Little clusters) [source/backend/cpu/CPUBackend.cpp:81-114]().
- **Workload Division**: `CPUBackend::computeDivideSizes()` calculates task distribution based on thread number and compute rates [source/backend/cpu/CPUBackend.cpp:54-79]().
- **Concurrency**: `MNN_CONCURRENCY_ENQUEUE` is used in operators like `CPUBinary` and `CPUMatMul` to dispatch tasks to the `ThreadPool` [source/backend/cpu/CPUBinary.cpp:104](), [source/backend/cpu/CPUMatMul.cpp:174]().

Sources: [source/backend/cpu/CPUBackend.cpp:54-125](), [source/backend/cpu/ThreadPool.cpp:45-74](), [source/backend/cpu/CPUBackend.hpp:176-182]()

### KV Cache Management

Performance in long-context LLM inference is optimized via `CPUKVCacheManager`.

**Memory vs. Disk**:
- **Expansion**: `expandKVCacheInMem()` reallocates and copies KV tensors when context length exceeds current buffer [source/backend/cpu/CPUKVCacheManager.cpp:20-96]().
- **Disk Offloading**: `moveKVCacheFromMemToDisk()` migrates cache to memory-mapped files to save RAM [source/backend/cpu/CPUKVCacheManager.cpp:102-146]().

**Quantization**:
- Supports `Int8` quantization for Key/Value tensors to reduce memory bandwidth [source/backend/cpu/CPUKVCacheManager.cpp:52-73]().
- Integrates with `FlashAttention` for optimized memory access [source/backend/cpu/CPUKVCacheManager.cpp:42-50]().

Sources: [source/backend/cpu/CPUKVCacheManager.cpp:20-146](), [source/backend/cpu/CPUKVCacheManager.hpp:1-100]()

### Compile-Time Flags

| Macro | Description | Default |
|-------|-------------|---------|
| `MNN_OPENMP` | Use OpenMP thread pool instead of MNN internal pool | `OFF` |
| `MNN_USE_THREAD_POOL` | Enable MNN internal thread pool | `ON` |
| `MNN_ARM82` | Enable ARMv8.2 FP16 support | `ON` |
| `MNN_KLEIDIAI` | Integrate ARM KleidiAI acceleration library | `ON` |
| `MNN_LOW_MEMORY` | Enable low memory mode (weight quantization) | `OFF` |
| `MNN_GPU_TIME_PROFILE` | Enable per-kernel profiling for OpenCL/Vulkan | `OFF` |

Sources: [docs/compile/cmake.md:1-111]()

---

## Troubleshooting Performance

### Common Performance Issues

1. **Layout Conversion Overhead**:
   - **Issue**: `NC4HW4` to `NCHW` conversions in `CPURaster` can be slow [source/backend/cpu/CPURaster.cpp:106-172]().
   - **Solution**: Use `Module` API and `_Convert` to minimize unnecessary layout changes [docs/faq.md:158-172]().

2. **Thread Contention**:
   - **Issue**: Mixing Little and Big cores leads to performance degradation [source/backend/cpu/CPUBackend.cpp:164-172]().
   - **Solution**: Use `BackendConfig::Power_High` to restrict execution to big core groups [source/backend/cpu/CPUBackend.cpp:190-200]().

3. **Memory Allocation Latency**:
   - **Issue**: Frequent dynamic allocation during `onResize` [source/backend/cpu/CPUBackend.hpp:29-34]().
   - **Solution**: Use `EagerBufferAllocator` and static memory management where possible [source/backend/cpu/CPUBackend.hpp:57-82]().

4. **Quantization Slowness**:
   - **Issue**: Quantized models can be slower than float if hardware doesn't support SIMD for that bit-depth [docs/faq.md:6-8]().
   - **Solution**: Ensure `MNN_ARM82` or `MNN_AVX512_VNNI` is enabled for hardware acceleration [docs/compile/cmake.md:47, 75]().

Sources: [docs/faq.md:1-230](), [source/backend/cpu/CPUBackend.cpp:164-204]()

---

# Page: MNNCLI and MLS Server

# MNNCLI and MLS Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/modelsettings/ModelSettingsConfigUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/modelsettings/ModelSettingsConfigUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/LlmSession.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/LlmSession.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/ModelConfig.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/ModelConfig.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/SettingsBottomSheetFragment.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/SettingsBottomSheetFragment.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/update/UpdateChecker.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/update/UpdateChecker.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/utils/FileUtils.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/utils/FileUtils.kt)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_settings_sheet.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_settings_sheet.xml)
- [apps/mnncli/AGENTS.md](apps/mnncli/AGENTS.md)
- [apps/mnncli/CMakeLists.txt](apps/mnncli/CMakeLists.txt)
- [apps/mnncli/README.md](apps/mnncli/README.md)
- [apps/mnncli/build.sh](apps/mnncli/build.sh)
- [apps/mnncli/include/mnncli_config.hpp](apps/mnncli/include/mnncli_config.hpp)
- [apps/mnncli/include/mnncli_server.hpp](apps/mnncli/include/mnncli_server.hpp)
- [apps/mnncli/include/model_repository.hpp](apps/mnncli/include/model_repository.hpp)
- [apps/mnncli/src/mnncli.cpp](apps/mnncli/src/mnncli.cpp)
- [apps/mnncli/src/model_repository.cpp](apps/mnncli/src/model_repository.cpp)
- [apps/mnncli/src/model_runner.cpp](apps/mnncli/src/model_runner.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/op/PromptCacheTest.cpp](test/op/PromptCacheTest.cpp)
- [transformers/llm/engine/app/mls.cpp](transformers/llm/engine/app/mls.cpp)
- [transformers/llm/engine/app/mls_server.cpp](transformers/llm/engine/app/mls_server.cpp)
- [transformers/llm/engine/app/mls_server.hpp](transformers/llm/engine/app/mls_server.hpp)
- [transformers/llm/engine/app/remote_model_downloader.cpp](transformers/llm/engine/app/remote_model_downloader.cpp)

</details>



The MNN ecosystem provides two primary interfaces for local Large Language Model (LLM) interaction and deployment: **mnncli**, a high-level command-line tool for model management and execution, and **MLS (MNN LLM Server)**, a dedicated inference server providing standardized HTTP API endpoints.

## 1. MNNCLI: Unified Command-Line Interface

`mnncli` is a comprehensive tool designed for the end-to-end lifecycle of local LLMs, including discovery, downloading, execution, and benchmarking.

### 1.1 Architecture and Command Dispatching
The tool utilizes a command-pattern architecture. The `CommandLineInterface` class acts as the entry point, delegating tasks to specific `CommandHandler` implementations via a `CommandDispatcher` [apps/mnncli/src/mnncli.cpp:39-93]().

| Component | Responsibility | Source |
| :--- | :--- | :--- |
| `CommandParser` | Parses CLI arguments against a `CommandSpec`. | [apps/mnncli/src/mnncli.cpp:63-79]() |
| `CommandDispatcher` | Routes parsed commands to the appropriate registered handler. | [apps/mnncli/src/mnncli.cpp:62-88]() |
| `ModelRunner` | High-level wrapper for the `Llm` engine to handle inference and performance metrics. | [apps/mnncli/src/model_runner.cpp:28-64]() |
| `ModelRepository` | Manages local model storage and metadata. | [apps/mnncli/include/model_repository.hpp:1-20]() |

### 1.2 Core Functionalities
`mnncli` supports several operational modes:
*   **Model Management**: `list`, `search`, `download`, and `delete` commands interface with remote repositories (Hugging Face/ModelScope) and local storage [apps/mnncli/src/mnncli.cpp:149-159]().
*   **Inference**: The `run` command supports interactive chat, single prompts, or file-based batch processing [apps/mnncli/src/mnncli.cpp:155]() [apps/mnncli/src/handlers/run_command_handler.cpp:1-20]().
*   **Benchmarking**: The `benchmark` command evaluates prefill and decode speeds (tokens/sec) [apps/mnncli/src/mnncli.cpp:157]() [apps/mnncli/src/llm_benchmark.cpp:1-50]().
*   **Serving**: The `serve` command launches the MLS server [apps/mnncli/src/mnncli.cpp:156]().

### 1.3 Build Configuration
The build process is managed via a two-stage script (`build.sh`):
1.  **Stage 1**: Compiles the MNN static library with LLM and hardware acceleration (Metal/OpenCL) enabled [apps/mnncli/build.sh:25-78]().
2.  **Stage 2**: Compiles the `mnncli` executable, linking it against the static MNN library and OpenSSL for secure downloads [apps/mnncli/build.sh:90-119]().

**Sources:** [apps/mnncli/src/mnncli.cpp:39-140](), [apps/mnncli/build.sh:1-149](), [apps/mnncli/README.md:1-127]()

---

## 2. MLS (MNN LLM Server)

The MLS Server provides a production-ready HTTP interface for local LLM inference. It is designed to be a drop-in replacement for cloud providers by implementing widely-used API standards.

### 2.1 API Compatibility
MLS supports three major interfaces:
1.  **OpenAI-Compatible**: Implements `/v1/chat/completions` for both streaming (Server-Sent Events) and non-streaming responses [transformers/llm/engine/app/mls_server.cpp:175-191]().
2.  **Anthropic-Compatible**: Implements `/v1/messages` to support Claude-style integrations [apps/mnncli/README.md:93-114]().
3.  **Direct Web UI**: Serves a built-in HTML/JavaScript frontend at the root `/` path for immediate testing in a browser [transformers/llm/engine/app/mls_server.cpp:161-164]().

### 2.2 Internal Data Flow
The server uses `cpp-httplib` for networking and `jsonhpp/json.hpp` for payload parsing [transformers/llm/engine/app/mls_server.hpp:8-10](). It bridges asynchronous HTTP requests to the synchronous MNN `Llm::response` calls using a thread-safe mutex `llm_mutex_` and custom stream buffers [transformers/llm/engine/app/mls_server.cpp:107-108]().

#### System Entity Mapping: API to Engine
The following diagram illustrates how external HTTP requests are translated into MNN Engine operations.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace(HTTP/API)"
        "POST_/chat/completions"["POST /chat/completions"]
        "JSON_Payload"["JSON Payload (messages)"]
    end

    subgraph "CodeEntitySpace(MLS/MNN)"
        "MlsServer"["class mls::MlsServer"]
        "LlmStreamBuffer"["class mls::LlmStreamBuffer"]
        "Utf8StreamProcessor"["class mls::Utf8StreamProcessor"]
        "MNN_Llm"["class MNN::Transformer::Llm"]
        "Response_Method"["Llm::response()"]
    end

    "POST_/chat/completions" --> "MlsServer"
    "JSON_Payload" -- "FromJson()" --> "MlsServer"
    "MlsServer" -- "lock_guard(llm_mutex_)" --> "Response_Method"
    "Response_Method" -- "std::ostream" --> "LlmStreamBuffer"
    "LlmStreamBuffer" -- "callback_" --> "Utf8StreamProcessor"
    "Utf8StreamProcessor" -- "on_partial" --> "POST_/chat/completions"
```
**Sources:** [transformers/llm/engine/app/mls_server.cpp:81-145](), [transformers/llm/engine/app/mls_server.hpp:13-63](), [apps/mnncli/README.md:67-114]()

### 2.3 Streaming Implementation
Streaming is achieved through `LlmStreamBuffer`, which inherits from `std::streambuf` [transformers/llm/engine/app/mls_server.hpp:13-14](). It overrides `xsputn` to capture character fragments emitted by the LLM during generation [transformers/llm/engine/app/mls_server.hpp:19-24](). These fragments are passed to a `Utf8StreamProcessor` to ensure multi-byte UTF-8 characters are correctly reconstructed before being sent over the network as SSE data [transformers/llm/engine/app/mls_server.hpp:30-51]().

### 2.4 Specialized Model Handling: DeepSeek-R1
MLS includes specific logic for DeepSeek-R1 models. It detects the model type via the config path using `IsR1()` [transformers/llm/engine/app/mls.cpp:159-163](). When detected, it applies a `ConvertToR1` transformation to the prompt [transformers/llm/engine/app/mls_server.cpp:108](). This transformation strips `<think>` tags from assistant history using `getR1AssistantString` and injects R1-specific tokens like `<|User|>` and `<|Assistant|>` [transformers/llm/engine/app/mls_server.cpp:47-79]().

**Sources:** [transformers/llm/engine/app/mls_server.cpp:13-109](), [transformers/llm/engine/app/mls.cpp:159-192]()

---

## 3. Implementation Details

### 3.1 Session Management and Loading
In the Android application, `LlmSession` manages the lifecycle of the LLM engine. It handles model loading, file merging for split model files via `FileSplitter`, and native initialization [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/LlmSession.kt:57-120]().

### 3.2 System Interaction Overview
The following diagram maps the interaction between the CLI/Server components and the underlying MNN Hardware Backends.

```mermaid
sequenceDiagram
    participant U as "User (CLI/HTTP)"
    participant C as "mnncli / MlsServer"
    participant E as "MNN::Transformer::Llm"
    participant B as "Backend (Metal/OpenCL/CPU)"

    U->>C: "Command/Request (run/serve)"
    C->>E: "createLLM(config_path)"
    E->>E: "load()"
    C->>E: "response(prompts)"
    loop Token Generation
        E->>B: "Execute Graph (Forward)"
        B-->>E: "Logits"
        E->>E: "Sample Token"
        E-->>C: "Stream Output (LlmStreamBuffer)"
        C-->>U: "SSE / Stdout"
    end
```

### 3.3 Build Options and Dependencies
The `mnncli` build links against `mnn_model_downloader` and optionally `libyuv` for Android [apps/mnncli/CMakeLists.txt:79-80, 49-56](). It embeds `model_market.json` directly into the binary as a C array to provide a default repository of available models [apps/mnncli/CMakeLists.txt:59-76]().

**Sources:** [apps/mnncli/CMakeLists.txt:1-160](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/LlmSession.kt:57-120](), [transformers/llm/engine/app/mls.cpp:26-43]()

---

# Page: Frequently Asked Questions

# Frequently Asked Questions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compile/cmake.md](docs/compile/cmake.md)
- [docs/compile/engine.md](docs/compile/engine.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.rst](docs/index.rst)
- [docs/inference/npu.md](docs/inference/npu.md)
- [docs/intro/about.md](docs/intro/about.md)
- [docs/intro/releases.md](docs/intro/releases.md)
- [docs/perf/README.md](docs/perf/README.md)
- [docs/perf/gemm_speed_benchmark.md](docs/perf/gemm_speed_benchmark.md)
- [docs/perf/gemv_bw_benchmark.md](docs/perf/gemv_bw_benchmark.md)
- [docs/start/demo.md](docs/start/demo.md)
- [docs/start/overall.md](docs/start/overall.md)
- [docs/start/python.md](docs/start/python.md)
- [docs/start/quickstart_cpp.md](docs/start/quickstart_cpp.md)
- [docs/start/quickstart_python.md](docs/start/quickstart_python.md)
- [docs/tools/benchmark.md](docs/tools/benchmark.md)
- [docs/tools/mnncompress.md](docs/tools/mnncompress.md)
- [docs/tools/quant.md](docs/tools/quant.md)
- [docs/tools/visual.md](docs/tools/visual.md)
- [docs/train/expr.md](docs/train/expr.md)
- [source/backend/opencl/CMakeLists.txt](source/backend/opencl/CMakeLists.txt)
- [test/speed/GemvBWTest.cpp](test/speed/GemvBWTest.cpp)
- [tools/cpp/GetMNNInfo.cpp](tools/cpp/GetMNNInfo.cpp)
- [tools/cpp/ModuleBasic.cpp](tools/cpp/ModuleBasic.cpp)
- [tools/script/prue_mnn_ops.py](tools/script/prue_mnn_ops.py)
- [transformers/llm/eval/README.md](transformers/llm/eval/README.md)

</details>



This document provides solutions to common issues encountered when building, converting, and running MNN models. It covers compilation errors, model conversion problems, backend configuration, runtime issues, and performance troubleshooting.

For general development and debugging tools, see **9.1 Development and Debugging Tools**. For performance profiling and optimization strategies, see **9.2 Performance Optimization and Profiling**.

---

## Build and Compilation Issues

### Environment Requirements

**Minimum versions required:**
- CMake: 3.10+
- GCC: 4.9+
- Protobuf: 3.0+ (if building converter with `-DMNN_BUILD_CONVERTER=ON`)

**Important:** After updating GCC, always re-run CMake to ensure proper detection of the new compiler [docs/faq.md:13-18]().

### Schema Generation Errors

**Problem:** Running `schema/generate.sh` fails with:
```
*** building flatc ***
CMake Error: Could not find CMAKE_ROOT !!!
```

**Solution 1:** Install extra CMake modules:
```bash
sudo apt install extra-cmake-modules
```

**Solution 2:** Set `CMAKE_ROOT` manually:
```bash
export CMAKE_ROOT=/path/to/where_cmake_installed
```

**Note:** After modifying any `.fbs` files in `schema/`, you must re-run `schema/generate.sh` to regenerate FlatBuffer headers [docs/faq.md:20-32]().

### Protobuf Not Found

**Triggered by:**
- Building MNN converter with `-DMNN_BUILD_CONVERTER=ON`
- Running `tools/script/get_model.sh`

**Error messages:**
```
Could NOT find Protobuf (missing: Protobuf_INCLUDE_DIR)
```
or
```
Unrecognized syntax identifier "proto3". This parser only recognizes "proto2".
```

**Solution 1 (Recommended):** Use MNN's bundled Protobuf:
```bash
cmake .. -DMNN_BUILD_PROTOBUFFER=ON
```
If you have previous build artifacts, clean the build directory first to avoid header/library version mismatches [docs/faq.md:50-52]().

**Solution 2:** Install system Protobuf. For multiple Protobuf installations causing conflicts, check `which protoc` and update `.bashrc` or reinstall completely [docs/faq.md:54-79]().

### Using MNN as Static Library

MNN relies on self-registration functions and is typically used as a shared library. When linking MNN as a static library, you must use whole-archive linking options to ensure all registration code is included [docs/faq.md:81-82]():

| Compiler/Platform | Linker Flag |
|-------------------|-------------|
| GCC/Linux | `-Wl,--whole-archive MNN -Wl,--no-whole-archive` |
| macOS/Xcode | `-Wl,-force_load MNN` |
| Windows/MSVC | `/WHOLEARCHIVE:MNN` |

Sources: [docs/faq.md:13-86](), [docs/compile/cmake.md:8-12]().

---

## Model Conversion Issues

### Common Conversion Workflow Issues

```mermaid
graph TB
    Model["Original Model<br/>(TF/ONNX/Caffe/Torch/TFLite)"]
    MNNConvert["MNNConvert Tool"]
    
    subgraph "Common Issues"
        UnsupportedOp["Unsupported Operator<br/>NOT_SUPPORTED_OP error"]
        BinaryError["Binary Op Type Error<br/>input0 type != input1 type"]
        ReshapeError["Reshape Error<br/>during graph optimization"]
        InconsistentResult["Inconsistent Results<br/>vs original framework"]
    end
    
    subgraph "Solutions"
        ConvertFormat["Convert to better<br/>supported format<br/>(TF pb or ONNX)"]
        IgnoreWarning["Safe to ignore<br/>if model converts"]
        VerifyScript["Use testMNNFromOnnx.py<br/>testMNNFromTf.py<br/>testMNNFromTorch.py"]
        CustomOp["Implement custom op<br/>see contribute/op.md"]
    end
    
    MNNSuccess["MNN Model (.mnn)"]
    
    Model --> MNNConvert
    MNNConvert --> UnsupportedOp
    MNNConvert --> BinaryError
    MNNConvert --> ReshapeError
    MNNConvert --> InconsistentResult
    
    UnsupportedOp --> ConvertFormat
    UnsupportedOp --> CustomOp
    BinaryError --> IgnoreWarning
    ReshapeError --> IgnoreWarning
    InconsistentResult --> VerifyScript
    
    ConvertFormat --> MNNConvert
    IgnoreWarning --> MNNSuccess
    VerifyScript --> MNNSuccess
```

Sources: [docs/faq.md:89-115]().

### Binary Operator Type Error

**Error:** `Error for binary op: input0's type != input1's type`.

**Cause:** This occurs during shape computation in graph optimization passes. For models with control flow (e.g., `If`, `While` ops), subgraph inputs have unknown types and are assumed to be `float`, which can cause type mismatches in binary operations [docs/faq.md:90-95]().

**Resolution:** This error **does not affect** actual model execution. Check if conversion completes with "convert success" message [docs/faq.md:96-97]().

### Unsupported Operators

**Error:** `opConverter ==> MNN Converter NOT_SUPPORTED_OP: [ ANY_OP_NAME ]`.

**Solutions:**
1. **Convert to better-supported format:** For TFLite/Caffe models, convert to TensorFlow pb or ONNX first [docs/faq.md:110]().
2. **Implement custom operator:** See [docs/contribute/op.md]() [docs/faq.md:112]().

### FP16 and Weight Quantization

**Issue:** Converting with `--fp16` flag doesn't improve speed.
**Explanation:** The `--fp16` flag only compresses weights for storage. For runtime acceleration, enable `MNN_ARM82` and set `precision = low` [docs/faq.md:117-118]().

**Issue:** How to enable acceleration after converting with `--weightQuantBits`?
**Solution:** Use dynamic quantization by compiling with `MNN_LOW_MEMORY=ON` and setting `memory = low` during model loading [docs/faq.md:120-123]().

Sources: [docs/faq.md:89-123](), [docs/compile/cmake.md:47-49](), [docs/compile/cmake.md:100-100]().

---

## Runtime and Inference Issues

### Execution Error Diagnosis Flow

```mermaid
graph TB
    RuntimeError["Runtime Error / Crash"]
    
    TestTool["Run testMNNFromOnnx.py<br/>or equivalent"]
    
    TestPass["Test passes?"]
    TestFail["Test fails"]
    
    CheckAPI["Check API usage"]
    CheckLayout["Check input layout"]
    CheckDataType["Check data types"]
    
    SessionAPI["Using Session API?"]
    
    CheckConditions["Check model conditions:<br/>1. All shapes computable from inputs<br/>2. No control flow ops"]
    
    UseModuleAPI["Switch to Module API<br/>see ModuleBasic.cpp"]
    
    LayoutIssue["Layout mismatch:<br/>Create host Tensor<br/>use copyFromHostTensor"]
    
    TypeIssue["Type mismatch:<br/>int64 → int32_t<br/>double → float"]
    
    ReportBug["MNN internal issue<br/>Submit GitHub issue"]
    
    RuntimeError --> TestTool
    TestTool --> TestPass
    
    TestPass -->|Yes| CheckAPI
    TestPass -->|No| ReportBug
    
    CheckAPI --> SessionAPI
    SessionAPI -->|Yes| CheckConditions
    CheckConditions -->|Violates| UseModuleAPI
    CheckConditions -->|OK| CheckLayout
    
    SessionAPI -->|No| CheckLayout
    CheckLayout --> LayoutIssue
    CheckLayout --> CheckDataType
    CheckDataType --> TypeIssue
```

Sources: [docs/faq.md:129-238](), [tools/cpp/ModuleBasic.cpp:106-153]().

### Compute Shape Error

**Error:** `compute shape error for XXX`.

**Possible causes:**
1. **Incorrect input shape:** Ensure dimensions match model expectations [docs/faq.md:175]().
2. **Missing resize operations:** Initial shapes are set at `createSession`. If the input size changes, you must call `resizeTensor` and `resizeSession` [docs/faq.md:176]().
3. **Debug shape computation:** Enable `#define MNN_DEBUG_TENSOR_SIZE` in `source/shape/SizeComputer.cpp` to see per-layer shape information [docs/faq.md:178]().

### Tensor ElementSize Mismatch

**Issue:** `Tensor::elementSize()` doesn't match the product of dimensions.
**Explanation:** MNN uses **NC4HW4** layout internally for CV operators. The channel dimension is aligned up to multiples of 4 [docs/faq.md:138-139]().

**Solution:** Use host tensors with explicit layout (e.g., `Tensor::TENSORFLOW` for NHWC) and use `copyFromHostTensor`/`copyToHostTensor` to handle layout conversion automatically [docs/faq.md:141-156]().

Sources: [docs/faq.md:129-178](), [tools/cpp/GetMNNInfo.cpp:61-73]().

---

## Backend-Specific Issues

### OpenCL and Vulkan Backend Not Found

**Error:** `Can't Find type=3 backend`.
**Cause:** OpenCL/Vulkan use static variable self-registration. On Linux with lazy loading, backend shared libraries (`MNN_CL.so`) aren't initialized automatically [docs/faq.md:208-209]().

**Solutions:**
1. Compile with `MNN_SEP_BUILD=OFF` to merge backends into the main MNN library [docs/faq.md:211]().
2. Manually call `dlopen("libMNN_CL.so")` in your code [docs/faq.md:212]().
3. On Windows, ensure `/WHOLEARCHIVE:MNN` is used [docs/faq.md:204]().

### GPU Memory and Performance

**Problem:** Slow `copyToHostTensor` on GPU.
**Explanation:** GPU backends execute asynchronously. Synchronization occurs during the copy call, meaning the reported time includes the actual GPU computation time, not just the data transfer [docs/faq.md:274-282]().

**Problem:** GPU Slower Than CPU.
**Cause:** Common for small models where overhead exceeds parallelism gains, or on older hardware where CPU SIMD (NEON) is highly optimized [docs/faq.md:283-292]().

Sources: [docs/faq.md:200-292](), [source/backend/opencl/CMakeLists.txt:41-51]().

---

## Model Optimization and Security

### Reducing MNN Library Size

```mermaid
graph LR
    LibSize["Reduce MNN Size"]
    
    StaticShape["Static Shape Model<br/>MNN_BUILD_MINI=ON"]
    OpPruning["Operator Pruning<br/>prue_mnn_ops.py"]
    
    GetInfo["./GetMNNInfo model1.mnn<br/>./GetMNNInfo model2.mnn<br/>..."]
    OpList["Generates op.txt<br/>with operator list"]
    Prune["python3 prue_mnn_ops.py<br/>op.txt ${MNN_ROOT}"]
    
    Modified["Modifies register files:<br/>CPUOPRegister.cpp<br/>GeometryOPRegister.cpp<br/>ShapeRegister.cpp"]
    
    Rebuild["Rebuild MNN library"]
    SmallerLib["Smaller MNN binary"]
    
    LibSize --> StaticShape
    LibSize --> OpPruning
    
    StaticShape --> Rebuild
    
    OpPruning --> GetInfo
    GetInfo --> OpList
    OpList --> Prune
    Prune --> Modified
    Modified --> Rebuild
    
    Rebuild --> SmallerLib
```

**Method 1: Static Shape Model**
Compile with `MNN_BUILD_MINI=ON` to remove shape/geometry computation code [docs/faq.md:321-322](). This macro sets `MNN_SKIPBUILD_GEOMETRY` and `MNN_REDUCE_SIZE` to `ON` [docs/compile/cmake.md:33-33]().

**Method 2: Operator Pruning**
1. Extract operator lists using `GetMNNInfo` [tools/cpp/GetMNNInfo.cpp:122-164]().
2. Run `prue_mnn_ops.py` to modify registration files like `source/backend/cpu/CPUOPRegister.cpp` and `source/shape/ShapeRegister.cpp` [tools/script/prue_mnn_ops.py:5-11]().
3. Rebuild MNN.

### Model Encryption
MNN suggests a "private schema" approach. By reordering `OpType` in `MNN.fbs` and re-generating headers with `schema/generate.sh`, you create a custom model format that standard MNN libraries cannot parse [docs/faq.md:311-319]().

Sources: [docs/faq.md:311-341](), [tools/cpp/GetMNNInfo.cpp:1-167](), [tools/script/prue_mnn_ops.py:1-127](), [docs/compile/cmake.md:22-22]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/stale.yml](.github/stale.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JP.md](README_JP.md)
- [README_TW.md](README_TW.md)
- [apps/Android/Mnn3dAvatar/README.md](apps/Android/Mnn3dAvatar/README.md)
- [apps/Android/Mnn3dAvatar/README_CN.md](apps/Android/Mnn3dAvatar/README_CN.md)
- [apps/Android/MnnLlmChat/README_TW.md](apps/Android/MnnLlmChat/README_TW.md)
- [apps/Android/MnnLlmChat/app/src/main/res/values-zh-rCN/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values-zh-rCN/strings.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values-zh-rTW/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values-zh-rTW/strings.xml)
- [apps/Android/MnnTaoAvatar/README.md](apps/Android/MnnTaoAvatar/README.md)
- [apps/Android/MnnTaoAvatar/README_CN.md](apps/Android/MnnTaoAvatar/README_CN.md)
- [apps/Android/MnnTaoAvatar/app/src/main/res/values/strings.xml](apps/Android/MnnTaoAvatar/app/src/main/res/values/strings.xml)
- [schema/current/CaffeOp_generated.h](schema/current/CaffeOp_generated.h)
- [schema/current/MNN_generated.h](schema/current/MNN_generated.h)
- [schema/current/TFQuantizeOp_generated.h](schema/current/TFQuantizeOp_generated.h)
- [schema/current/Tensor_generated.h](schema/current/Tensor_generated.h)
- [schema/current/TensorflowOp_generated.h](schema/current/TensorflowOp_generated.h)
- [schema/current/Type_generated.h](schema/current/Type_generated.h)
- [schema/current/UserDefine_generated.h](schema/current/UserDefine_generated.h)
- [schema/default/CaffeOp.fbs](schema/default/CaffeOp.fbs)
- [schema/default/MNN.fbs](schema/default/MNN.fbs)
- [schema/default/UserDefine.fbs](schema/default/UserDefine.fbs)
- [source/backend/arm82/Arm82Functions.cpp](source/backend/arm82/Arm82Functions.cpp)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/CMakeLists.txt](source/backend/cpu/CMakeLists.txt)
- [source/backend/cpu/CPUEltwise.cpp](source/backend/cpu/CPUEltwise.cpp)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/CommonOptFunction.cpp](source/backend/cpu/compute/CommonOptFunction.cpp)
- [source/backend/cpu/compute/CommonOptFunction.h](source/backend/cpu/compute/CommonOptFunction.h)
- [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp](source/backend/cpu/compute/ConvInt8TiledExecutor.cpp)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/Int8FunctionsOpt.cpp](source/backend/cpu/compute/Int8FunctionsOpt.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/cpu/riscv/CMakeLists.txt](source/backend/cpu/riscv/CMakeLists.txt)
- [source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp](source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp)
- [source/backend/cpu/x86_x64/AVX2Functions.cpp](source/backend/cpu/x86_x64/AVX2Functions.cpp)
- [source/backend/cpu/x86_x64/CMakeLists.txt](source/backend/cpu/x86_x64/CMakeLists.txt)
- [source/backend/cpu/x86_x64/FunctionDispatcher.cpp](source/backend/cpu/x86_x64/FunctionDispatcher.cpp)
- [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/avx/GemmAVX2.cpp](source/backend/cpu/x86_x64/avx/GemmAVX2.cpp)
- [source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp](source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp)
- [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp](source/backend/cpu/x86_x64/avx512/PackedFunction.cpp)
- [source/backend/cpu/x86_x64/sse/FunctionSummary.hpp](source/backend/cpu/x86_x64/sse/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/sse/GemmSSE.cpp](source/backend/cpu/x86_x64/sse/GemmSSE.cpp)
- [source/backend/cpu/x86_x64/sse/MathFunctions.cpp](source/backend/cpu/x86_x64/sse/MathFunctions.cpp)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/core/IDSTEncoder.hpp](source/core/IDSTEncoder.hpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [test/CommonOpCreator.hpp](test/CommonOpCreator.hpp)
- [test/TestUtils.h](test/TestUtils.h)
- [test/op/ConvolutionTest.cpp](test/op/ConvolutionTest.cpp)
- [test/op/GridSampleTest.cpp](test/op/GridSampleTest.cpp)
- [tools/audio/test/CMakeLists.txt](tools/audio/test/CMakeLists.txt)
- [tools/converter/source/common/RemoveParams.cpp](tools/converter/source/common/RemoveParams.cpp)
- [tools/converter/source/common/WeightQuantAndCoding.cpp](tools/converter/source/common/WeightQuantAndCoding.cpp)
- [tools/converter/source/onnx/ROIAlignOnnx.cpp](tools/converter/source/onnx/ROIAlignOnnx.cpp)
- [tools/converter/source/optimizer/postconvert/SplitBlockQuantConvolution.cpp](tools/converter/source/optimizer/postconvert/SplitBlockQuantConvolution.cpp)
- [tools/script/llm_upload.py](tools/script/llm_upload.py)
- [transformers/llm/engine/demo/embedding_demo.cpp](transformers/llm/engine/demo/embedding_demo.cpp)
- [transformers/llm/engine/demo/llm_demo.cpp](transformers/llm/engine/demo/llm_demo.cpp)
- [transformers/llm/engine/include/llm/llm.hpp](transformers/llm/engine/include/llm/llm.hpp)
- [transformers/llm/engine/include/llm/reranker.hpp](transformers/llm/engine/include/llm/reranker.hpp)
- [transformers/llm/engine/src/embedding.cpp](transformers/llm/engine/src/embedding.cpp)
- [transformers/llm/engine/src/llm.cpp](transformers/llm/engine/src/llm.cpp)
- [transformers/llm/engine/src/llmconfig.hpp](transformers/llm/engine/src/llmconfig.hpp)
- [transformers/llm/engine/src/omni.cpp](transformers/llm/engine/src/omni.cpp)
- [transformers/llm/engine/src/omni.hpp](transformers/llm/engine/src/omni.hpp)
- [transformers/llm/engine/src/speculative_decoding/eagle.cpp](transformers/llm/engine/src/speculative_decoding/eagle.cpp)
- [transformers/llm/engine/src/speculative_decoding/generate.cpp](transformers/llm/engine/src/speculative_decoding/generate.cpp)
- [transformers/llm/engine/src/speculative_decoding/lookahead.cpp](transformers/llm/engine/src/speculative_decoding/lookahead.cpp)
- [transformers/llm/engine/src/speculative_decoding/mtp.cpp](transformers/llm/engine/src/speculative_decoding/mtp.cpp)
- [transformers/llm/engine/tools/bench_ttfa.py](transformers/llm/engine/tools/bench_ttfa.py)

</details>



This page provides definitions for codebase-specific terminology, hardware-specific abbreviations, and domain concepts used throughout the MNN framework. It serves as a technical reference for onboarding engineers to navigate the implementation details across CPU, GPU, and NPU backends, as well as the Large Language Model (LLM) ecosystem.

## 1. Core Runtime Concepts

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Backend** | Abstract interface representing a hardware execution unit (CPU, Metal, OpenCL, etc.). | [source/core/Backend.hpp:89-111]() |
| **Interpreter** | The main entry point for model loading and session management. | [source/core/Backend.hpp:159-160]() |
| **RuntimeManager** | Manages shared resources, backends, and hints for multiple execution modules. | [transformers/llm/engine/src/llm.cpp:158-193]() |
| **VARP** | A "Variable Pointer" used in the Express API to represent a node in the computation graph. | [transformers/llm/engine/src/llm.cpp:55-58]() |
| **Module** | A high-level abstraction for a neural network component, supporting loading and forward execution. | [transformers/llm/engine/src/omni.cpp:145-152]() |

### Code Entity Space: Execution Flow
The following diagram illustrates how natural language concepts of "Execution" map to specific C++ classes in the MNN core.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["Model Execution"]
    end

    subgraph "Code Entity Space"
        A --> B["Interpreter"]
        B -- "creates" --> C["Session"]
        C -- "uses" --> D["Backend"]
        D -- "creates" --> E["Execution"]
        E -- "implements" --> F["ConvInt8TiledExecutor"]
    end

    B["Interpreter (source/core/Interpreter.cpp)"]
    C["Session (source/core/Session.cpp)"]
    D["Backend (source/core/Backend.hpp)"]
    E["Execution (source/core/Execution.hpp)"]
    F["ConvInt8TiledExecutor (source/backend/cpu/compute/ConvInt8TiledExecutor.cpp)"]
```
Sources: [source/core/Backend.hpp:89-111](), [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:23-30](), [source/core/Backend.hpp:163-164]()

---

## 2. Hardware and Optimization Jargon

### 2.1 CPU Backend Specifics
*   **SME2 (Scalable Matrix Extension 2):** An ARMv9.2-a extension for high-performance matrix operations. MNN utilizes `MNN_SME2` macros to enable optimized assembly kernels and runtime dispatch.
    *   Citations: [CMakeLists.txt:85-85](), [source/backend/cpu/arm/CMakeLists.txt:40-45](), [source/backend/cpu/compute/CommonOptFunction.h:41-43]()
*   **NEON:** The SIMD (Single Instruction Multiple Data) architecture for ARM processors. MNN uses NEON for most CPU-based optimizations including float and BF16 operations.
    *   Citations: [source/backend/cpu/arm/CMakeLists.txt:50-50](), [source/backend/cpu/compute/CommonOptFunction.cpp:93-106]()
*   **Winograd:** A convolution optimization algorithm that reduces multiplications. Implementation details are found in WinogradOpt functions.
    *   Citations: [source/backend/cpu/compute/CommonOptFunction.cpp:11-11](), [README_CN.md:67-67]()
*   **KleidiAI:** A library integrated for ARM CPUs to accelerate int4/int8 operations.
    *   Citations: [source/backend/cpu/arm/CMakeLists.txt:32-38](), [source/core/Backend.hpp:71-75]()

### 2.2 Quantization Terminology
*   **Symmetric Quantization:** Quantization where the zero point is fixed to 0. MNN checks for this in the `Convolution2D` schema.
    *   Citations: [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:51-53]()
*   **Dynamic Quantization:** Quantization performed during runtime based on actual data ranges. Enabled via `DYNAMIC_QUANT_OPTIONS` hint.
    *   Citations: [transformers/llm/engine/src/llm.cpp:186-186](), [source/backend/cpu/compute/CommonOptFunction.cpp:31-35]()
*   **Low Memory (Weight Quantization):** A mode where weights are kept in low-bit formats (int4/int8) and dequantized on-the-fly during GEMM to save memory.
    *   Citations: [CMakeLists.txt:83-83](), [CMakeLists.txt:89-91]()

---

## 3. LLM and Multimodal Concepts

*   **KV Cache:** Key-Value Cache used to store previous token states. MNN supports external paths for KV cache mapping to disk.
    *   Citations: [transformers/llm/engine/src/llm.cpp:177-178](), [transformers/llm/engine/include/llm/llm.hpp:158-158]()
*   **Prefill vs. Decode:** Prefill processes the initial prompt; Decode generates subsequent tokens.
    *   Citations: [transformers/llm/engine/include/llm/llm.hpp:134-137]()
*   **Omni:** MNN's multimodal engine class handling vision and audio integration.
    *   Citations: [transformers/llm/engine/src/llm.cpp:90-91](), [transformers/llm/engine/src/omni.cpp:79-97]()
*   **Speculative Decoding:** Accelerating inference using draft strategies like Eagle or Lookahead.
    *   Citations: [transformers/llm/engine/src/llm.cpp:26-26]()

### Code Entity Space: Multimodal Processing
This diagram shows the relationship between input types and the code modules responsible for processing them within the `Omni` framework.

```mermaid
graph LR
    subgraph "Input Space"
        IMG["Image Input"]
        AUD["Audio Input"]
    end

    subgraph "Processing Space (Omni class)"
        IMG --> VMOD["mVisionModule"]
        AUD --> AMOD["mAudioModule"]
        VMOD -- "outputs" --> EMB["Embedding VARP"]
        AMOD -- "outputs" --> EMB
    end

    subgraph "LLM Core"
        EMB --> LLMF["Llm::forward"]
    end

    VMOD["mVisionModule (std::unique_ptr<Module>)"]
    AMOD["mAudioModule (std::unique_ptr<Module>)"]
    LLMF["Llm::forward (transformers/llm/engine/src/llm.cpp)"]
```
Sources: [transformers/llm/engine/src/omni.cpp:155-166](), [transformers/llm/engine/src/llm.cpp:154-156]()

---

## 4. Build and Conversion Flags

| Flag | Purpose | Source |
| :--- | :--- | :--- |
| `MNN_LOW_MEMORY` | Enables optimizations for weight-quantized models (LLM/Diffusion). | [CMakeLists.txt:83-83]() |
| `MNN_SEP_BUILD` | Builds backends and expression separately for shared libraries. | [CMakeLists.txt:65-65]() |
| `MNN_BUILD_LLM` | Compiles the MNN-LLM library and associated transformer logic. | [CMakeLists.txt:77-77]() |
| `MNN_SME2` | Enables ARM SME2 instruction support for AArch64. | [CMakeLists.txt:85-85]() |
| `MNN_SUPPORT_BF16` | Enables BFloat16 operator support. | [CMakeLists.txt:82-82]() |

Sources: [CMakeLists.txt:43-88]()

---

## 5. Mobile Application Components

*   **TaoAvatar:** A 3D Digital Human application integrating local ASR, LLM, TTS, and Neural Rendering (NNR).
    *   Citations: [README.md:12-12](), [README_CN.md:32-35]()
*   **Walle:** The end-to-end device-cloud collaborative system published in OSDI'22 using MNN.
    *   Citations: [README.md:77-82](), [README_CN.md:20-20]()
*   **MNN-Diffusion:** Specialized runtime for Stable Diffusion, supporting Sana and text-to-video (Wan).
    *   Citations: [README.md:73-73](), [README.md:13-13]()

Sources: [README.md:1-90](), [README_CN.md:1-130]()