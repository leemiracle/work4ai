<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · page 10 Glossary · fetched 2026-11-17 -->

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