<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/onnxruntime-genai · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmake/deps.txt](cmake/deps.txt)
- [examples/python/qwen-3.6-mtp.py](examples/python/qwen-3.6-mtp.py)
- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)
- [src/models/model.cpp](src/models/model.cpp)
- [src/models/model.h](src/models/model.h)
- [src/models/model_type.h](src/models/model_type.h)
- [src/python/py/models/builders/__init__.py](src/python/py/models/builders/__init__.py)
- [src/python/py/models/loaders/modelopt.py](src/python/py/models/loaders/modelopt.py)
- [test/python/builder/test_qwen_fp8_linear_attn.py](test/python/builder/test_qwen_fp8_linear_attn.py)
- [test/python/builder/test_qwen_nvfp4_validation.py](test/python/builder/test_qwen_nvfp4_validation.py)

</details>



ONNX Runtime GenAI is a specialized runtime built on top of ONNX Runtime that provides a high-performance, easy-to-use system for running generative AI models. The library focuses on inference rather than training, implementing the complete generative AI loop including pre-processing, inference, post-processing, and key features like KV cache management, search algorithms, and sampling strategies [README.md:9-11]().

This page provides a general overview of the ONNX Runtime GenAI repository structure, core components, and how they work together.

## Purpose and Scope

ONNX Runtime GenAI enables efficient on-device inferencing of large language models (LLMs) and other generative AI models. The library implements:

- **Generative AI Loop**: Orchestrates the iterative process of token generation [README.md:11-12]().
- **Search & Sampling**: Implements Greedy, Top-K, and Top-P (nucleus) sampling [src/generators.h:139-143]().
- **KV Cache Management**: Optimizes transformer inference by caching previous states [README.md:11-12]().
- **Multimodal Support**: Handles vision (images) and audio inputs alongside text [src/models/model.h:117-121]().
- **Hardware Acceleration**: Targets CPU, CUDA, DirectML, NvTensorRtRtx (TRT-RTX), OpenVINO, QNN, and WebGPU [README.md:23]()

For a detailed breakdown of the repository's structure and development workflow, see [Repository Layout and Development Workflow](#1.1).

Sources: [README.md:9-25](), [src/generators.h:139-143](), [src/models/model.h:117-121]()

## System Architecture

The ONNX Runtime GenAI system is structured around a layered architecture with a C++ core and language-specific bindings. It relies on the `OrtEnv` and global state managed by `OrtGlobals` [src/generators.cpp:65-75]().

### High-Level Architecture

```mermaid
graph TD
    subgraph "API Layer"
        c_api["C API (ort_genai_c.h)"]
        lang_bindings["Language Bindings (Python, C#, Java, Obj-C)"]
        c_api --> lang_bindings
    end
    
    subgraph "Core Runtime (Generators Namespace)"
        model["Model (model.h)"]
        generator["Generator (generators.h)"]
        search["Search (search.h)"]
        state["State (model.h)"]
        tokenizer["Tokenizer (ortx_tokenizer.h)"]
        
        model --> generator
        generator --> search
        generator --> state
        model --> tokenizer
    end
    
    subgraph "Hardware Abstraction"
        device_int["DeviceInterface"]
        cuda["CUDA Interface"]
        dml["DML Interface"]
        cpu["CPU Interface"]
        
        device_int --> cuda
        device_int --> dml
        device_int --> cpu
    end
    
    c_api --> model
    Core Runtime --> device_int
```

Sources: [src/generators.h:40-146](), [src/generators.cpp:144-163](), [src/models/model.h:153-176]()

### Core Components Association

This diagram maps the logical generative process to specific C++ classes and their relationships.

```mermaid
graph LR
    subgraph "Natural Language Space"
        prompt["User Prompt"]
        output["Generated Text"]
    end

    subgraph "Code Entity Space"
        direction TB
        T["Generators::Tokenizer"]
        M["Generators::Model"]
        GP["Generators::GeneratorParams"]
        G["Generators::Generator"]
        S["Generators::State"]
        SCH["Generators::Search"]

        prompt --> T
        T -- "Encode()" --> GP
        M -- "CreateState()" --> S
        GP -- "Constructor" --> G
        G -- "GenerateNextToken()" --> SCH
        SCH -- "Run()" --> S
        S -- "Logits" --> SCH
        G -- "GetSequence()" --> T
        T -- "Decode()" --> output
    end
```

Sources: [src/generators.h:100-146](), [src/models/model.h:90-115](), [src/models/model.h:153-161]()

## Core Components

### Model
The `Generators::Model` class is an abstract base representing a loaded generative AI model [src/models/model.h:153](). It holds the `Config` [src/models/model.h:171](), manages `OrtSessionOptions` [src/models/model.h:172](), and acts as a factory for `State` objects [src/models/model.h:161]().

### Generator
The `Generators::Generator` class encapsulates the high-level generation logic [src/generators.h:100](). It maintains a `State` object for the model-specific KV cache and inference execution [src/generators.h:120](), and a `Search` object for token selection [src/generators.h:121]().

### State
`Generators::State` is the bridge to ONNX Runtime's `OrtSession::Run` [src/models/model.cpp:95-139](). It manages `OrtValue` inputs and outputs, handles device-specific memory (e.g., via `DeviceSpan`), and triggers the actual model execution [src/models/model.h:27-73]().

### Tokenizer
The `Generators::Tokenizer` wraps `OrtxTokenizer` from ONNX Runtime Extensions [src/models/model.h:109](). It provides `Encode` and `Decode` methods to translate between strings and token IDs [src/models/model.h:96-97]().

For more details on these core components and their interactions, see [Core Architecture](#2). For shared low-level utilities, see [Core Utilities and Primitives](#1.2).

Sources: [src/models/model.h:27-176](), [src/generators.h:100-146](), [src/models/model.cpp:95-139]()

## Text Generation Flow

The generative process follows a specific lifecycle managed by the `Generator` class.

```mermaid
sequenceDiagram
    participant App as Application
    participant G as Generator
    participant S as State
    participant SCH as Search
    participant ORT as ONNX Runtime Session

    App->>G: AppendTokens(input_ids)
    G->>S: Run(context_phase)
    S->>ORT: session.Run()
    ORT-->>S: Logits
    G->>SCH: Select Next Token
    
    loop while not G.IsDone()
        App->>G: GenerateNextToken()
        G->>S: Run(generation_phase)
        S->>ORT: session.Run()
        ORT-->>S: Logits
        G->>SCH: Apply Sampling/Search
        SCH-->>G: next_token
    end
```

Sources: [src/generators.h:100-146](), [src/models/model.cpp:95-139](), [README.md:79-84]()

## Model Builder and Quantization

The `builder.py` script and its associated Python infrastructure provide the tooling to convert Hugging Face models into the format required by the runtime [src/python/py/models/builder.py:9-11]().

- **Supported Architectures**: Includes a wide range of models such as LLaMA, Phi, Gemma, Qwen, Mistral, GPT-OSS, Whisper, and more [src/python/py/models/builders/__init__.py:50-89]().
- **Precision Support**: Supports `int4`, `int8`, `fp16`, `fp32`, and `bf16` [src/python/py/models/builder.py:148-175]().
- **Quantization**: Implements RTN (Round-to-Nearest) and K-Quant weight-only quantization, as well as NVFP4/FP8 [src/python/py/models/loaders/modelopt.py:18-24](), [test/python/builder/test_qwen_fp8_linear_attn.py:28-33](), [test/python/builder/test_qwen_nvfp4_validation.py:25-30]().
- **EP Optimizations**: Generates specific model variants for `cuda`, `dml`, `webgpu`, and `trt-rtx` [src/python/py/models/builders/base.py:105-117]().

For more information on model conversion and quantization, see [Model Builder and Quantization](#5).

Sources: [src/python/py/models/builder.py:148-175](), [src/python/py/models/builders/base.py:20-117](), [src/python/py/models/builders/__init__.py:50-89](), [src/python/py/models/loaders/modelopt.py:18-24](), [test/python/builder/test_qwen_fp8_linear_attn.py:28-33](), [test/python/builder/test_qwen_nvfp4_validation.py:25-30]()

## Build System

The project uses a CMake-based build system with a `build.py` driver script [build.py:38](). External dependencies are managed via `cmake/deps.txt` [cmake/deps.txt:1-12]().

- **Compiler Requirements**: Requires GCC 11+ on Linux [CMakeLists.txt:18-20]().
- **Security Features**: Enables `/GS` (stack protection), Control Flow Guard (`/guard:cf`), and Spectre mitigations on MSVC [CMakeLists.txt:28-62]().
- **Language Bindings**: Supports building bindings for C#, Java, and Python [build.py:86-93]().

For detailed build instructions, see [Building from Source](#3.1).

Sources: [build.py:38-93](), [CMakeLists.txt:18-62](), [cmake/deps.txt:1-12]()

## Supported Model Types

ONNX Runtime GenAI supports a variety of generative AI model types, categorized by their primary modality and architecture.

- **Large Language Models (LLM)**: Decoder-only models like Llama, Phi, Gemma, Qwen, Mistral, Nemotron, and others [src/models/model_type.h:18-22]().
- **Vision-Language Models (VLM)**: Models that process both visual and textual input, such as Fara, Gemma3, Mistral3, and Qwen-VL variants [src/models/model_type.h:24-27]().
- **Audio-Language Models (ALM)**: Models like Whisper that handle audio input for tasks like speech-to-text [src/models/model_type.h:29-32]().
- **Multi-Modal Models (MMM)**: Broader multimodal models like Gemma4 and Phi4MM [src/models/model_type.h:37-40]().
- **Pipeline Models**: Models composed of multiple stages, such as `decoder-pipeline` [src/models/model_type.h:42-45]().
- **Recurrent Neural Network Transducer (RNNT) Models**: Models like Nemotron Speech that use a transducer architecture, bypassing the standard search/logits pipeline [src/models/model_type.h:48-52]().

Some models, like the Qwen-VL family, have specific requirements such as 3D mRoPE position IDs [src/models/model_type.h:65-68](). The Liquid Foundation Model 2 (LFM2) uses a hybrid attention/convolutional architecture with a convolutional state cache [src/models/model_type.h:76-79]().

For more details on specific model types and their implementations, see [Model Types](#2.4).

Sources: [src/models/model_type.h:18-79]()

## Support Matrix

| Category | Supported Features |
| :--- | :--- |
| **Architectures** | AMD OLMo, ChatGLM, DeepSeek, ERNIE 4.5, Fara, Gemma, gpt-oss, Granite, Granite MoE Hybrid, HunYuan Dense V1, InternLM2, Llama, Mistral, Nemotron, Phi (language + vision), Qwen (language + vision), SmolLM3, Whisper [README.md:19]() |
| **APIs** | Python, C#, C/C++, Java, Objective-C [README.md:20]() |
| **Hardware** | CPU, CUDA, DirectML, NvTensorRtRtx (TRT-RTX), OpenVINO, QNN, WebGPU [README.md:23]() |
| **Features** | Multi-LoRA, Continuous decoding, Constrained decoding, Speculative decoding [README.md:24](), [examples/python/qwen-3.6-mtp.py:6-29]() |

Sources: [README.md:17-25](), [examples/python/qwen-3.6-mtp.py:6-29]()

---

