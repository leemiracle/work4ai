<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · page 1 Overview · fetched 2026-11-19 -->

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

