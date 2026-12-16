# Page: Overview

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

# Page: Repository Layout and Development Workflow

# 1.1. Repository Layout and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/1espt/PipelineAutobaseliningConfig.yml](.config/1espt/PipelineAutobaseliningConfig.yml)
- [.config/guardian/.gdnbaselines](.config/guardian/.gdnbaselines)
- [.config/tsaoptions.json](.config/tsaoptions.json)
- [.github/workflows/clang-format-lint.yml](.github/workflows/clang-format-lint.yml)
- [.lintrunner.toml](.lintrunner.toml)
- [VERSION_INFO](VERSION_INFO)
- [benchmark/python/benchmark_multimodal.py](benchmark/python/benchmark_multimodal.py)
- [cgmanifests/generate_cgmanifest.py](cgmanifests/generate_cgmanifest.py)
- [cgmanifests/generated/cgmanifest.json](cgmanifests/generated/cgmanifest.json)
- [cgmanifests/print_submodule_info.py](cgmanifests/print_submodule_info.py)
- [examples/c/src/model_mm.cpp](examples/c/src/model_mm.cpp)
- [examples/csharp/ModelChat/ModelChat.csproj](examples/csharp/ModelChat/ModelChat.csproj)
- [examples/csharp/ModelChat/Program.cs](examples/csharp/ModelChat/Program.cs)
- [examples/csharp/ModelMM/ModelMM.csproj](examples/csharp/ModelMM/ModelMM.csproj)
- [examples/csharp/ModelMM/Program.cs](examples/csharp/ModelMM/Program.cs)
- [examples/csharp/NemotronSpeech/NemotronSpeech.csproj](examples/csharp/NemotronSpeech/NemotronSpeech.csproj)
- [examples/python/whisper.py](examples/python/whisper.py)
- [examples/python/winml.py](examples/python/winml.py)

</details>



This page details the directory structure of the ONNX Runtime GenAI repository and outlines the standard development workflow. Understanding the repository layout helps in locating relevant code, while the workflow ensures consistent code quality and compliance.

## Repository Layout

The ONNX Runtime GenAI repository is organized into several top-level directories, each serving a specific purpose.

### `src/`
This directory contains the core source code for the ONNX Runtime GenAI library. It is further subdivided by language bindings and core components.
Sources: [src/](())

### `test/`
The `test/` directory houses all unit and integration tests for the project. This includes C++ gtest suites and Python tests.
Sources: [test/](())

### `examples/`
This directory provides example usage of the ONNX Runtime GenAI library across different programming languages.
*   **`examples/python/`**: Contains Python examples, such as `whisper.py` [examples/python/whisper.py:1-129]() for speech-to-text and `benchmark_multimodal.py` [benchmark/python/benchmark_multimodal.py:1-398]() for performance evaluation.
*   **`examples/csharp/`**: Includes C# examples like `ModelChat.csproj` [examples/csharp/ModelChat/ModelChat.csproj:1-29]() and `ModelMM.csproj` [examples/csharp/ModelMM/ModelMM.csproj:1-21]() demonstrating chat and multimodal functionalities.
*   **`examples/c/`**: Contains C examples, such as `model_mm.cpp` [examples/c/src/model_mm.cpp]() for multimodal processing.
Sources: [examples/](())

### `benchmark/`
This directory contains scripts and tools for benchmarking the performance of ONNX Runtime GenAI models. For instance, `benchmark_multimodal.py` [benchmark/python/benchmark_multimodal.py:1-398]() is used for end-to-end benchmarking of multimodal pipelines.
Sources: [benchmark/](())

### `cmake/`
The `cmake/` directory holds CMake build system configuration files, including dependency definitions in `deps.txt` [cgmanifests/generate_cgmanifest.py:122]().
Sources: [cmake/](())

### `tools/`
This directory contains various utility scripts and tools used in the development process, such as CI build scripts.
Sources: [tools/](())

### `.pipelines/`
This directory defines the Continuous Integration/Continuous Deployment (CI/CD) pipelines using Azure DevOps. These pipelines automate building, testing, and releasing the library across various platforms.
Sources: [.pipelines/](())

### `.github/workflows/`
This directory contains GitHub Actions workflows, such as `clang-format-lint.yml` [.github/workflows/clang-format-lint.yml:1-34]() for enforcing code formatting standards.
Sources: [.github/workflows/](())

### `cgmanifests/`
This directory manages component governance manifests. The `generate_cgmanifest.py` script [cgmanifests/generate_cgmanifest.py:1-159]() is used to generate `cgmanifest.json` [cgmanifests/generated/cgmanifest.json]() by scanning dependencies, including Git submodules and entries in `cmake/deps.txt`.
Sources: [cgmanifests/](())

### `.config/`
This directory contains configuration files for various compliance and security tools, such as Guardian baselines (`.gdnbaselines` [.config/guardian/.gdnbaselines:1-46]()) and 1ES Pipeline Autobaselining (`PipelineAutobaseliningConfig.yml` [.config/1espt/PipelineAutobaseliningConfig.yml:1-43]()).
Sources: [.config/](())

### Repository Structure Diagram

The following diagram illustrates the high-level directory structure and their primary functions:

```mermaid
graph TD
    A[ONNX Runtime GenAI Repository] --> B[src/ "Core Source Code"]
    A --> C[test/ "Unit & Integration Tests"]
    A --> D[examples/ "Usage Examples"]
    A --> E[benchmark/ "Performance Benchmarking"]
    A --> F[cmake/ "CMake Build System"]
    A --> G[tools/ "Development Utilities"]
    A --> H[.pipelines/ "Azure DevOps CI/CD"]
    A --> I[.github/workflows/ "GitHub Actions"]
    A --> J[cgmanifests/ "Component Governance"]
    A --> K[.config/ "Compliance & Security Configs"]

    D --> D1[examples/python/]
    D --> D2[examples/csharp/]
    D --> D3[examples/c/]

    J --> J1[cgmanifests/generate_cgmanifest.py]
    J --> J2[cgmanifests/generated/cgmanifest.json]

    K --> K1[.config/guardian/.gdnbaselines]
    K --> K2[.config/1espt/PipelineAutobaseliningConfig.yml]
    K --> K3[.config/tsaoptions.json]

    I --> I1[.github/workflows/clang-format-lint.yml]
```
Sources: [src/](()), [test/](()), [examples/](()), [benchmark/](()), [cmake/](()), [tools/](()), [.pipelines/](()), [.github/workflows/](()), [cgmanifests/](()), [.config/](())

## Development Workflow

The development workflow for ONNX Runtime GenAI emphasizes code quality, consistency, and compliance.

### Documentation

Developers should refer to `docs/DEVELOPMENT.md` for detailed guidelines on contributing to the project. This document typically covers setup, coding standards, and submission processes.
Sources: [docs/DEVELOPMENT.md]()

### Linting and Formatting

Code quality and consistency are enforced using linting and formatting tools:
*   **`clang-format`**: For C++ code, `clang-format` is used to automatically format the code according to predefined style guidelines. The `.github/workflows/clang-format-lint.yml` [.github/workflows/clang-format-lint.yml:1-34]() GitHub Action runs `clang-format` checks on pull requests and pushes to `main` and `rel-*` branches. The `lintrunner.toml` [.lintrunner.toml:93-117]() configuration defines how `clang-format` is invoked.
*   **`ruff`**: For Python code, `ruff` is used for both linting and formatting. The `lintrunner.toml` [.lintrunner.toml:29-91]() file configures `ruff` checks and formatting.

Developers can run `lintrunner -a` to format local changes or `lintrunner -a --all-files` to format all files.
Sources: [.github/workflows/clang-format-lint.yml:1-34](), [.lintrunner.toml:1-128]()

### Versioning

The project's version is managed in the `VERSION_INFO` file [VERSION_INFO:1](). This file contains a single line specifying the current version, for example, `0.16.0-dev`. This version string is used during the build and release processes.
Sources: [VERSION_INFO:1]()

### Compliance and Component Governance

The repository integrates with Microsoft's compliance and security tools:
*   **Component Governance Manifests (`cgmanifests/`)**: The `cgmanifests/generate_cgmanifest.py` script [cgmanifests/generate_cgmanifest.py:1-159]() automatically generates `cgmanifest.json` [cgmanifests/generated/cgmanifest.json]() by identifying all third-party dependencies, including Git submodules and dependencies listed in `cmake/deps.txt` [cgmanifests/generate_cgmanifest.py:122](). This manifest is crucial for tracking and managing open-source software licenses and security vulnerabilities.
*   **Guardian Baselines (`.config/guardian/.gdnbaselines`)**: This file [.config/guardian/.gdnbaselines:1-46]() contains baselines for security scan results, allowing certain findings to be acknowledged and tracked with expiration dates.
*   **1ES Pipeline Autobaselining (`.config/1espt/PipelineAutobaseliningConfig.yml`)**: This configuration [.config/1espt/PipelineAutobaseliningConfig.yml:1-43]() integrates with the 1ES Pipeline Templates for automated baselining of various security and quality checks (e.g., CredScan, Policheck, BinSkim, SpotBugs).
*   **TSA Options (`.config/tsaoptions.json`)**: This file [.config/tsaoptions.json:1-9]() configures the Threat Modeling and Security Analysis (TSA) process, specifying notification aliases, area paths, and project details.

### Compliance Workflow Diagram

```mermaid
graph TD
    A[Developer Commits Code] --> B{CI/CD Pipeline Triggered}
    B --> C[Linting & Formatting Checks]
    C -- "Pass" --> D[Build Process]
    C -- "Fail" --> E[Developer Fixes Code]
    D --> F[Dependency Scanning]
    F --> F1[cgmanifests/generate_cgmanifest.py]
    F1 --> F2[cmake/deps.txt]
    F1 --> F3[Git Submodules]
    F --> G[Generate cgmanifest.json]
    G --> H[Security & Compliance Scans]
    H --> H1[Guardian Baselines .gdnbaselines]
    H --> H2[1ES Autobaselining PipelineAutobaseliningConfig.yml]
    H --> H3[TSA Options .tsaoptions.json]
    H -- "Pass" --> I[Tests Execution]
    H -- "Fail" --> E
    I -- "Pass" --> J[Release / Deployment]
    I -- "Fail" --> E
```
Sources: [.github/workflows/clang-format-lint.yml:1-34](), [.lintrunner.toml:1-128](), [cgmanifests/generate_cgmanifest.py:1-159](), [cgmanifests/generated/cgmanifest.json](), [cmake/deps.txt](), [cgmanifests/print_submodule_info.py](), [.config/guardian/.gdnbaselines:1-46](), [.config/1espt/PipelineAutobaseliningConfig.yml:1-43](), [.config/tsaoptions.json:1-9]()

---

# Page: Core Utilities and Primitives

# Core Utilities and Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/model_package.md](docs/model_package.md)
- [src/filesystem.h](src/filesystem.h)
- [src/json.cpp](src/json.cpp)
- [src/json.h](src/json.h)
- [src/models/model_package.cpp](src/models/model_package.cpp)
- [src/models/model_package.h](src/models/model_package.h)
- [src/models/onnxruntime_api.h](src/models/onnxruntime_api.h)
- [src/models/onnxruntime_inline.h](src/models/onnxruntime_inline.h)
- [src/smartptrs.h](src/smartptrs.h)
- [src/span.h](src/span.h)

</details>



This page details the fundamental, low-level utilities and primitives used throughout the ONNX Runtime GenAI codebase. These components provide essential functionalities such as memory management, data representation, JSON parsing, filesystem operations, and interaction with the ONNX Runtime C API. Understanding these core utilities is crucial for comprehending the underlying mechanisms of the generative AI inference engine.

## Smart Pointers and DeviceSpan

The codebase utilizes custom smart pointers and a `DeviceSpan` structure for efficient and safe memory management, especially when dealing with device-specific memory.

### `DeviceBuffer`

The `DeviceBuffer` [src/smartptrs.h:33-55]() is an abstract interface representing a block of memory on a device (e.g., CPU, CUDA, DirectML). It provides virtual methods for memory allocation, copying data between device and CPU, and zeroing out device memory.

```cpp
struct DeviceBuffer : std::enable_shared_from_this<DeviceBuffer> {
  virtual ~DeviceBuffer() {}
  virtual const char* GetType() const = 0;
  virtual void AllocateCpu() = 0;
  virtual void CopyDeviceToCpu() = 0;
  virtual void CopyCpuToDevice() = 0;
  virtual void CopyFrom(size_t begin_dest, DeviceBuffer& source, size_t begin_source, size_t size_in_bytes) = 0;
  virtual void Zero() = 0;
  virtual void CopyFromCpu(const void* source, size_t size_in_bytes) {
    assert(size_in_bytes == size_in_bytes_);
    AllocateCpu();
    std::memcpy(p_cpu_, source, size_in_bytes);
    CopyCpuToDevice();
  }

  uint8_t* p_device_{};
  uint8_t* p_cpu_{};
  size_t size_in_bytes_{};
};
```
Sources:
- [src/smartptrs.h:33-55]()

### `DeviceSpan<T>`

`DeviceSpan<T>` [src/smartptrs.h:59-114]() is a key abstraction that acts like a `std::span` but for device memory. It wraps a `std::shared_ptr<DeviceBuffer>` [src/smartptrs.h:110]() and provides utilities for interacting with CPU memory. It is designed to be passed by value and is the primary way to use `DeviceBuffer` instances.

**Key Features:**
*   **Memory Access:** Provides `Span()` [src/smartptrs.h:76]() for device-accessible memory and `CpuSpan()` [src/smartptrs.h:79]() for CPU-accessible memory.
*   **Data Transfer:** `CopyDeviceToCpu()` [src/smartptrs.h:85]() and `CopyCpuToDevice()` [src/smartptrs.h:90]() facilitate data movement between device and host.
*   **Subspan Creation:** `subspan()` [src/smartptrs.h:70]() allows creating views into portions of the underlying `DeviceBuffer`.
*   **Zeroing Memory:** `Zero()` [src/smartptrs.h:99]() sets the device memory to zero.

```cpp
template <typename T>
struct DeviceSpan {
  // ... constructors and methods ...

  // Return the device accessible memory. Should only be done in device specific code, as it's not CPU accessible
  std::span<T> Span() { return std::span<T>{reinterpret_cast<T*>(p_device_memory_->p_device_) + begin_, length_}; }

  // Return the CPU accessible memory, allocating if necessary
  std::span<T> CpuSpan() {
    p_device_memory_->AllocateCpu();
    return std::span<T>{reinterpret_cast<T*>(p_device_memory_->p_cpu_) + begin_, length_};
  }

  // Copy device memory to CPU memory and return the CPU accessible memory
  std::span<T> CopyDeviceToCpu() {
    p_device_memory_->CopyDeviceToCpu();
    return std::span<T>{reinterpret_cast<T*>(p_device_memory_->p_cpu_) + begin_, length_};
  }

  // Copy CPU memory to device memory
  void CopyCpuToDevice() { p_device_memory_->CopyCpuToDevice(); }

  // ... other methods ...

private:
  std::shared_ptr<DeviceBuffer> p_device_memory_;
  size_t begin_{}, length_{};
};
```

### `std::span` Backport

For compatibility with C++17, a backport of `std::span` is provided in `src/span.h` [src/span.h:4-97](). This ensures that the `std::span` functionality is available even when the compiler does not fully support C++20.

Sources:
- [src/smartptrs.h:33-55]()
- [src/smartptrs.h:59-114]()
- [src/smartptrs.h:70]()
- [src/smartptrs.h:76]()
- [src/smartptrs.h:79]()
- [src/smartptrs.h:85]()
- [src/smartptrs.h:90]()
- [src/smartptrs.h:99]()
- [src/smartptrs.h:110]()
- [src/span.h:4-97]()

## JSON Parsing

The codebase includes a lightweight, custom JSON parser implemented in `src/json.cpp` [src/json.cpp:1-285]() and declared in `src/json.h` [src/json.h:1-39](). This parser is designed to be efficient and flexible, allowing for custom handling of JSON elements.

### `JSON::Element`

The `JSON::Element` [src/json.h:28-35]() struct is the core interface for handling JSON parsing events. Users implement this interface to define how different JSON values, objects, and arrays are processed.

```cpp
struct Element {
  virtual void OnComplete(bool empty) {}
  virtual void OnValue(std::string_view name, Value value) { throw unknown_value_error{}; }
  virtual Element& OnArray(std::string_view name) { throw unknown_value_error{}; }
  virtual Element& OnObject(std::string_view name) { throw unknown_value_error{}; }
};
```

### `JSON::Parse`

The `JSON::Parse` [src/json.h:37]() function initiates the parsing process. It takes a `JSON::Element` instance (typically the root element) and a `std::string_view` of the JSON document.

```cpp
void Parse(Element& element, std::string_view document);
```

### Error Handling

The parser includes custom exception types like `unknown_value_error` [src/json.h:11]() and `type_mismatch` [src/json.h:12-14]() for robust error reporting. The `TranslateException` [src/json.h:38]() function converts these into more descriptive `std::runtime_error` messages, including line and index information.

#### JSON Parsing Flow
```mermaid
graph TD
    A["JSON::Parse(Element&, string_view)"] --> B{"Initialize JSON parser state"};
    B --> C{"Parse_Value(root_element, {})"};
    C -- "If '{'" --> D{"Parse_Object(element)"};
    C -- "If '['" --> E{"Parse_Array(element)"};
    C -- "If '\"'" --> F{"Parse_String()"};
    C -- "If 't' (true)" --> G{"element.OnValue(name, true)"};
    C -- "If 'f' (false)" --> H{"element.OnValue(name, false)"};
    C -- "If 'n' (null)" --> I{"element.OnValue(name, nullptr)"};
    C -- "If digit or '-'" --> J{"Parse_Number()"};
    D --> K{"element.OnObject(name)"};
    E --> L{"element.OnArray(name)"};
    F --> M{"element.OnValue(name, string_value)"};
    J --> N{"element.OnValue(name, number_value)"};
    K --> D;
    L --> E;
    M --> C;
    N --> C;
    C --> P{"element.OnComplete(false)"};
    P --> Q{"Return"};
    C -- "Error" --> R{"TranslateException(name)"};
    R --> S{"Throw std::runtime_error"};

    subgraph "JSON::Element Callbacks"
        K -- "Returns new Element" --> D;
        L -- "Returns new Element" --> E;
        M -- "Calls OnValue" --> C;
        N -- "Calls OnValue" --> C;
        P -- "Calls OnComplete" --> Q;
    end
```
Sources:
- [src/json.cpp:1-285]()
- [src/json.h:1-39]()
- [src/json.h:11]()
- [src/json.h:12-14]()
- [src/json.h:28-35]()
- [src/json.h:37]()
- [src/json.h:38]()

## Filesystem Helpers

The `fs::path` [src/filesystem.h:34-210]() class in `src/filesystem.h` provides a cross-platform abstraction for filesystem paths. It handles differences between Windows (UTF-16 paths, `\` separator) and Unix-like systems (UTF-8 paths, `/` separator).

**Key Features:**
*   **Path Construction:** Can be constructed from `std::string` or `std::wstring` (on Windows) [src/filesystem.h:37-45]().
*   **Platform-Specific Separator:** `fs::path::separator` [src/filesystem.h:48-52]() provides the correct path separator for the current OS.
*   **File Operations:** `open()` [src/filesystem.h:56-63]() and `open_for_write()` [src/filesystem.h:65-72]() methods return `std::ifstream` and `std::ofstream` respectively, handling character encoding differences.
*   **Path Manipulation:** `join()` [src/filesystem.h:78]() and `operator/` [src/filesystem.h:81-84]() for concatenating paths, `parent_path()` [src/filesystem.h:138-144]() for getting the parent directory.
*   **Path Information:** `is_directory()` [src/filesystem.h:100-111](), `exists()` [src/filesystem.h:113-120](), and `is_relative()` [src/filesystem.h:122-136]() provide information about the path.
*   **Absolute Path Resolution:** The `fs::absolute()` [src/filesystem.h:218-235]() function converts a relative path to an absolute one.

```cpp
class path {
 public:
  path() = default;
  path(const std::string& path) : path_(path) {
#ifdef _WIN32
    wpath_ = to_wstring();
#endif
  };

  // ... other constructors and methods ...

  static constexpr char separator =
#ifdef _WIN32
      '\\';
#else
      '/';
#endif

  std::ifstream open(ios_base::openmode mode = ios_base::in) const { /* ... */ }
  std::ofstream open_for_write(ios_base::openmode mode = ios_base::out) const { /* ... */ }

  const std::string& string() const { return path_; }
  path join(const std::string& path) const { return path_ + separator + path; }
  path operator/(const std::string& path) const { return join(path); }
  path parent_path() const { /* ... */ }

  bool is_directory() const { /* ... */ }
  bool exists() const { /* ... */ }
  bool is_relative() const { /* ... */ }

private:
  std::string path_;
#ifdef _WIN32
  std::wstring wpath_;
  std::wstring to_wstring() const { /* ... */ }
  static std::string to_utf8(const std::wstring& wpath) { /* ... */ }
#endif
};

inline path absolute(const path& p) { /* ... */ }
```
Sources:
- [src/filesystem.h:34-210]()
- [src/filesystem.h:37-45]()
- [src/filesystem.h:48-52]()
- [src/filesystem.h:56-63]()
- [src/filesystem.h:65-72]()
- [src/filesystem.h:78]()
- [src/filesystem.h:81-84]()
- [src/filesystem.h:100-111]()
- [src/filesystem.h:113-120]()
- [src/filesystem.h:122-136]()
- [src/filesystem.h:138-144]()
- [src/filesystem.h:218-235]()

## Model Packages

ONNX Runtime GenAI supports loading models from ONNX Runtime *model packages*, which allow bundling multiple build variants of a model (e.g., for different hardware or execution providers) into a single directory. This enables ONNX Runtime to select the optimal variant at load time.

### Package Structure

A model package is identified by a top-level `manifest.json` [docs/model_package.md:13]() and the absence of a `genai_config.json` at the root [src/models/model_package.cpp:71-81](). Each variant resides in its own subdirectory and contains a `genai_config.json` [docs/model_package.md:16]() specific to that variant. Shared assets like tokenizers can be stored in a content-addressed `shared_assets/sha256-<hex>/` directory [docs/model_package.md:33-36]() and referenced using the `sha256:` scheme [docs/model_package.md:85-86]().

```
my-model.ortpackage/
├── manifest.json
├── openvino-1/
│   ├── genai_config.json
│   ├── model.onnx
│   └── model.onnx.data
├── openvino-2/
│   ├── genai_config.json
│   ├── model.onnx
│   └── model.onnx.data
└── shared_assets/
    └── sha256-<hex>/
        ├── tokenizer.json
        └── processor_config.json
```

### `IsModelPackage`

The `Generators::IsModelPackage` [src/models/model_package.h:15]() function determines if a given path points to a model package. It checks for the presence of `manifest.json` and the absence of `genai_config.json` at the root.

### `PackageLoadResult` and `OpenAndSelectVariant`

The `Generators::PackageLoadResult` [src/models/model_package.h:18-24]() struct holds information about the loaded package, including the root path, the selected variant's directory, and the `OrtModelPackageContext`.

The `Generators::OpenAndSelectVariant` [src/models/model_package.h:28-31]() function opens a model package and selects the most suitable variant. If an `explicit_ep` is provided, it attempts to load that specific execution provider. Otherwise, it auto-detects the EP based on the variants declared in the manifest. This function ensures that the package contains exactly one component [src/models/model_package.cpp:90-103]().

#### Model Package Loading Flow
```mermaid
graph TD
    A[Start: Load Model] --> B{Is path a Model Package?};
    B -- Yes --> C[Call Generators::OpenAndSelectVariant];
    B -- No --> D[Load as Flat Model Directory];

    C --> C1{Create OrtModelPackageContext};
    C1 --> C2{Get Component Names};
    C2 -- "Multiple components" --> C3[Error: Exactly one component required];
    C2 -- "Single component 'model'" --> C4{Determine Execution Provider (EP)};

    C4 -- "explicit_ep provided" --> C5[Use explicit_ep];
    C4 -- "No explicit_ep" --> C6{Collect EPs from all variants};
    C6 -- "Zero EPs" --> C7[Error: No EP declared];
    C6 -- "Multiple EPs" --> C8[Error: Ambiguous EPs, specify explicitly];
    C6 -- "Single EP" --> C9[Use auto-detected EP];

    C5 --> C10[Build OrtSessionOptions with selected EP];
    C9 --> C10;
    C10 --> C11[Create OrtModelPackageOptions];
    C11 --> C12[Select Component with OrtModelPackageContext::SelectComponent];
    C12 --> C13[Return PackageLoadResult];
    C13 --> E[Continue Model Loading with variant_dir and context];
```
Sources:
- [docs/model_package.md:13]()
- [docs/model_package.md:16]()
- [docs/model_package.md:33-36]()
- [docs/model_package.md:85-86]()
- [src/models/model_package.cpp:71-81]()
- [src/models/model_package.cpp:90-103]()
- [src/models/model_package.h:15]()
- [src/models/model_package.h:18-24]()
- [src/models/model_package.h:28-31]()

## ONNX Runtime C API Wrappers

The `Ort` namespace in `src/models/onnxruntime_api.h` [src/models/onnxruntime_api.h:1-1646]() and `src/models/onnxruntime_inline.h` [src/models/onnxruntime_inline.h:1-1660]() provides a C++ header-only wrapper around the ONNX Runtime C API. This wrapper transforms opaque C types into C++ objects with methods and destructors, enabling more idiomatic C++ usage with `std::unique_ptr` for ownership management and exceptions for error handling.

### Core Principles

*   **Header-Only:** The wrapper is entirely defined in headers, simplifying integration.
*   **C++ Idioms:** Uses `std::unique_ptr` for automatic resource management and throws `Ort::Exception` [src/models/onnxruntime_inline.h:23-25]() on errors, replacing C-style status codes.
*   **Opaque Type Wrapping:** C opaque types (e.g., `OrtSession`, `OrtEnv`) are redefined as C++ structs with static `Create` methods and overloaded `operator delete` [src/models/onnxruntime_api.h:35]() to manage their lifecycle.

### `Ort::api` and `Ort::InitApi`

The global `Ort::api` [src/models/onnxruntime_api.h:148]() pointer holds the ONNX Runtime C API function table. It **must** be initialized by calling `Ort::InitApi()` before any other `Ort` C++ wrapper functions are used.

### `Ort::ThrowOnError`

This utility function [src/models/onnxruntime_inline.h:14-18]() checks the `OrtStatus*` returned by C API calls and throws an `Ort::Exception` if an error occurred.

```cpp
inline void ThrowOnError(OrtStatus* ort_status) {
  if (ort_status) {
    throw Exception(std::unique_ptr<OrtStatus>{ort_status});
  }
}
```

### `Ort::TypeToTensorType`

A set of `inline constexpr` variable templates [src/models/onnxruntime_inline.h:67-94]() that map C++ types (e.g., `float`, `int32_t`) to their corresponding `ONNXTensorElementDataType` values. This simplifies tensor creation and type checking.

```cpp
template <typename T>
inline constexpr ONNXTensorElementDataType TypeToTensorType = T::Unsupported_Type;

template <>
inline constexpr ONNXTensorElementDataType TypeToTensorType<float> = ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT;
// ... other type specializations ...
```

### `Ort::SizeOf`

This function [src/models/onnxruntime_inline.h:96-132]() returns the size in bytes of a given `ONNXTensorElementDataType`.

### Model Package API Integration

The wrapper conditionally includes `onnxruntime_experimental_c_api.h` [src/models/onnxruntime_api.h:81]() and defines `ORT_GENAI_HAS_MODEL_PACKAGE` [src/models/onnxruntime_api.h:93-96]() to enable support for the experimental ONNX Runtime Model Package API (available from ORT API version 28). This allows the `OrtModelPackageContext` and `OrtModelPackageOptions` wrappers to be used.

#### ONNX Runtime C API Wrapper Architecture
```mermaid
graph TD
    A["ONNX Runtime C API (onnxruntime_c_api.h)"] --> B["Ort::api (Global Function Table)"];

    subgraph "C++ Wrapper (Ort Namespace)"
        C["Ort::InitApi()"] --> B;
        D["Ort::ThrowOnError(OrtStatus*)"] --> E["Ort::Exception"];
        F["OrtSession (C++ struct)"] --> G["Ort::api->ReleaseSession()"];
        H["OrtEnv (C++ struct)"] --> I["Ort::api->ReleaseEnv()"];
        J["OrtValue (C++ struct)"] --> K["Ort::api->ReleaseValue()"];
        L["Ort::TypeToTensorType<T>"] --> M["ONNXTensorElementDataType"];
        N["Ort::SizeOf(ONNXTensorElementDataType)"];
        O["OrtModelPackageContext (C++ struct)"] --> P["Ort::api->ReleaseModelPackageContext()"];
        Q["OrtModelPackageOptions (C++ struct)"] --> R["Ort::api->ReleaseModelPackageOptions()"];
    end

    B --> F;
    B --> H;
    B --> J;
    B --> O;
    B --> Q;

    F -- "Calls C API methods" --> B;
    H -- "Calls C API methods" --> B;
    J -- "Calls C API methods" --> B;
    O -- "Calls C API methods" --> B;
    Q -- "Calls C API methods" --> B;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#fcc,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
    style O fill:#bbf,stroke:#333,stroke-width:2px
    style P fill:#ccf,stroke:#333,stroke-width:2px
    style Q fill:#bbf,stroke:#333,stroke-width:2px
    style R fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [src/models/onnxruntime_api.h:1-1646]()
- [src/models/onnxruntime_api.h:35]()
- [src/models/onnxruntime_api.h:81]()
- [src/models/onnxruntime_api.h:93-96]()
- [src/models/onnxruntime_api.h:148]()
- [src/models/onnxruntime_inline.h:1-1660]()
- [src/models/onnxruntime_inline.h:14-18]()
- [src/models/onnxruntime_inline.h:23-25]()
- [src/models/onnxruntime_inline.h:67-94]()
- [src/models/onnxruntime_inline.h:96-132]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)
- [src/models/model.cpp](src/models/model.cpp)
- [src/models/model.h](src/models/model.h)
- [src/models/onnxruntime_api.h](src/models/onnxruntime_api.h)
- [src/models/onnxruntime_inline.h](src/models/onnxruntime_inline.h)

</details>



This page describes the high-level architecture of the ONNX Runtime GenAI system, explaining the core components and their interactions. For details about specific implementations of model types, see [Model Types](#2.4). For build instructions, see [Build System](#3).

## Overview of the Architecture

ONNX Runtime GenAI is designed with a layered architecture optimized for efficient large language model inference. The system provides a C++ implementation at its core with C API bindings that enable language-specific interfaces for Python, C#, and other languages.

```mermaid
graph TD
    subgraph "Core_Components"
        config["Config"] --> model["Model"]
        model --> state["State"]
        model --> tokenizer["Tokenizer"]
        model --> multimodal["MultiModalProcessor"]
        
        generatorParams["GeneratorParams"] --> generator["Generator"]
        model --> generator
        
        generator --> search["Search"]
        search --> greedy["GreedySearch_Cpu"]
        search --> beam["BeamSearch_Cpu"]
        
        state --> inputIds["DefaultInputIDs"]
        state --> posInputs["PositionInputs"]
        state --> kvCache["KeyValueCache"]
        state --> logits["Logits"]
    end
    
    subgraph "Device_Abstraction"
        deviceInterface["DeviceInterface"]
        deviceInterface --> cpuDevice["CPU"]
        deviceInterface --> cudaDevice["CUDA"]
        deviceInterface --> dmlDevice["DirectML"]
        deviceInterface --> webgpuDevice["WebGPU"]
        deviceInterface --> qnnDevice["QNN"]
        deviceInterface --> openvinoDevice["OpenVINO"]
    end
    
    subgraph "API_Layer"
        generator --> capi["C_API"]
        capi --> pythonBinding["Python"]
        capi --> csharpBinding["C#"]
    end
    
    config --> deviceInterface
    search --> deviceInterface
    state --> deviceInterface
```

Sources:
- [src/models/model.h:131-136]()
- [src/models/model.h:153-178]()
- [src/models/model.cpp:26-46]()
- [src/config.h:16-18]()
- [src/config.cpp:1-157]()
- [src/models/onnxruntime_api.h:143-149]()
- [src/models/onnxruntime_inline.h:134-141]()

## Execution Flow

The following diagram illustrates the typical flow of text generation, bridging high-level concepts to specific code entities.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant M as "Model"
    participant T as "Tokenizer"
    participant GP as "GeneratorParams"
    participant G as "Generator"
    participant S as "Search"
    participant St as "State"
    participant KV as "CombinedKeyValueCache"
    
    App->>M: CreateModel(config_path)
    App->>T: CreateTokenizer()
    App->>GP: GeneratorParams(model)
    App->>GP: SetSearchOption()
    App->>G: Generator(model, params)
    
    App->>T: tokens = Encode(prompt)
    App->>G: AppendTokens(tokens)
    G->>S: AppendNextTokensToSequences()
    S->>St: Update input_ids and positions
    
    loop Until Generator.IsDone()
        App->>G: GenerateNextToken()
        G->>St: Run(total_length, next_tokens)
        St->>KV: Update(beam_indices, total_length)
        St->>M: Run(session)
        M-->>St: outputs_ (logits)
        St-->>G: GetLogits()
        G->>S: SetLogits(logits)
        G->>S: SelectTop()
        S-->>G: next_tokens
    end
    
    App->>G: GetSequence(index)
    G-->>App: TokenSequences
    App->>T: Decode(tokens)
    T-->>App: string
```

Sources:
- [src/models/model.cpp:84-181]()
- [src/models/model.h:25-29]()

## Core Components

### Configuration System
The configuration system manages model and generation parameters via `genai_config.json`. For details, see [Configuration System](#2.2).
- **`Config`**: Loads model types, tokenizer directories, and default search parameters [src/config.h:16-18](). It also handles JSON overlay mechanisms and path resolution for model packages [src/config.h:112-120]().
- **`SessionOptions`**: Maps configuration to `OrtSessionOptions` [src/config.cpp:72-86]().

Sources:
- [src/config.h:16-18]()
- [src/config.h:112-120]()
- [src/config.cpp:72-86]()

### Model and State Management
The `Model` class is the central component that manages ONNX sessions and creates execution states. For details, see [Model and State Management](#2.1).
- **`Model`**: Abstract base class for different architectures (LLaMA, Phi, GPT) [src/models/model.h:131-136](). It manages the ONNX Runtime sessions and shared initializers [src/models/model.h:149-152]().
- **`State`**: Manages the IO binding and session execution for a single generation run [src/models/model.h:27-73](). It handles input/output tensors, run options, and graph capture [src/models/model.cpp:84-181]().
- **`SessionInfo`**: Introspects the ONNX model to determine input/output types and shapes [src/models/model.h:108-129]().

Sources:
- [src/models/model.h:27-73]()
- [src/models/model.h:108-129]()
- [src/models/model.h:131-136]()
- [src/models/model.h:149-152]()
- [src/models/model.cpp:84-181]()

### Generator System
The `Generator` class coordinates the iterative generation process.
- **`Generator`**: Orchestrates `State` and `Search` [src/generator/generators.h]().
- **`GeneratorParams`**: Holds runtime settings like `max_length`, `top_k`, and `batch_size` [src/generator/generators.h]().

Sources:
- [src/generator/generators.h]()

### Search Algorithms
The `Search` classes implement token selection strategies. For details, see [Search Algorithms](#2.3).
- **`GreedySearch_Cpu`**: Implements greedy token selection and sampling (Top-K/Top-P) [src/search.h]().
- **`BeamSearch_Cpu`**: Implements beam search using a `BeamSearchScorer` [src/search.h]().

Sources:
- [src/search.h]()

### KV Cache and Tensor State
Efficient inference relies on managing the Key-Value cache across iterations. For details, see [KV Cache and Tensor State](#2.5).
- **`DefaultKeyValueCache`**: Standard KV cache management [src/models/kv_cache.h]().
- **`CombinedKeyValueCache`**: Optimized for models with combined KV tensors [src/models/kv_cache.h]().
- **`Logits`**: Manages slicing and casting of model output logits [src/models/logits.h]().

Sources:
- [src/models/kv_cache.h]()
- [src/models/logits.h]()

### Multi-Modal Processing
For vision and audio models, the `MultiModalProcessor` handles non-text inputs. For details, see [Multi-Modal Processing](#2.6).
- **`MultiModalProcessor`**: Coordinates image/audio processors and tokenizers [src/models/model.h:137-139]().

Sources:
- [src/models/model.h:137-139]()

### Engine and Batch Scheduling
The `Engine` subsystem handles concurrent requests and dynamic batching. For details, see [Engine and Batch Scheduling](#2.7).
- **`Engine`**: High-level interface for request scheduling and execution [src/engine/engine.h]().

Sources:
- [src/engine/engine.h]()

## Device Abstraction

The system supports multiple hardware backends through the `DeviceInterface`. The `Model` class holds pointers to `DeviceInterface` instances for managing device-specific operations [src/models/model.h:153-155]().

| Device Type | Implementation Reference |
|---|---|
| **CPU** | Default |
| **CUDA** | [src/ep/cuda/interface.h]() |
| **DirectML** | [src/ep/dml/interface.h]() |
| **QNN** | [src/ep/qnn/interface.h]() |
| **OpenVINO** | [src/ep/openvino/interface.h]() |
| **WebGPU** | [src/ep/webgpu/interface.h]() |
| **RyzenAI** | [src/ep/ryzenai/interface.h]() |

Sources:
- [src/models/model.h:153-155]()
- [src/models/model.cpp:42-45]()

## Summary

The ONNX Runtime GenAI architecture is a high-performance framework that bridges the gap between raw ONNX models and generative AI applications. By abstracting model state, search logic, and device-specific optimizations, it provides a consistent API for state-of-the-art LLM inference across platforms.

---

# Page: Model and State Management

# Model and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)
- [src/models/model.cpp](src/models/model.cpp)
- [src/models/model.h](src/models/model.h)
- [src/models/session_options.cpp](src/models/session_options.cpp)

</details>



This page details how ONNX Runtime GenAI manages models and their internal state during inference. It explains the core classes responsible for loading models, managing model state, and coordinating the inference pipeline through the `Generator` lifecycle.

## Overview

The ONNX Runtime GenAI library provides efficient inference for generative AI models by maintaining state across multiple inference steps. Understanding how models and their state are managed is crucial for efficient text generation, especially when generating long sequences.

### Core Architecture Components

The following diagram bridges the natural language concepts of the generation pipeline to the specific C++ entities found in the codebase.

**Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ML["Model Loading"]
        SM["State Management"]
        GP["Generation Pipeline"]
        DA["Device Abstraction"]
    end

    subgraph "Code Entity Space"
        ML --> CreateModel["CreateModel()"]
        CreateModel --> ModelClass["class Model"]
        
        SM --> StateClass["class State"]
        StateClass --> OrtValue["OrtValue (Tensors)"]
        
        GP --> Generator["class Generator"]
        Generator --> AppendTokens["AppendTokens()"]
        Generator --> GenNext["GenerateNextToken()"]
        Generator --> IsDone["IsDone()"]
        
        DA --> DevInt["interface DeviceInterface"]
        DevInt --> CPUDev["class CPUDevice"]
        DevInt --> CUDADev["class CudaDevice"]
    end
```
Sources: [src/generator/generators.h:100-146](), [src/models/model.h:153-178](), [src/generator/generators.cpp:182-183]()

## Model Class Hierarchy

The `Model` is the central class that manages model loading, configuration, and inference session creation. It functions as a base class with specialized implementations for different model architectures.

```mermaid
classDiagram
    class Model {
        +std::unique_ptr<Config> config_
        +std::unique_ptr<OrtSessionOptions> session_options_
        +DeviceInterface* p_device_
        +DeviceInterface* p_device_inputs_
        +DeviceInterface* p_device_kvcache_
        +Model(std::unique_ptr<Config> config)
        +CreateState(DeviceSpan~int32_t~ sequence_lengths, const GeneratorParams& params) State*
        +CreateTokenizer() Tokenizer*
        +CreateMultiModalProcessor() MultiModalProcessor*
    }
    
    class DecoderOnly_Model {
        +DecoderOnly_Model(std::unique_ptr<Config> config, OrtEnv& ort_env)
        +CreateState() State*
    }
    
    class Gpt_Model {
        +Gpt_Model(std::unique_ptr<Config> config, OrtEnv& ort_env)
        +CreateState() State*
    }
    
    class MultiModalLanguageModel {
        +MultiModalLanguageModel(std::unique_ptr<Config> config, OrtEnv& ort_env)
    }
    
    Model <|-- DecoderOnly_Model
    Model <|-- Gpt_Model
    Model <|-- MultiModalLanguageModel
    Model <|-- Whisper_Model
    Model <|-- DecoderOnlyPipelineModel
```
Sources: [src/models/model.h:153-178](), [src/models/model.cpp:649-678]()

### Model Creation Flow

Models are created using `CreateModel` factory functions that select the appropriate model type based on the `model.type` field in `genai_config.json`.

```mermaid
sequenceDiagram
    participant App as Application
    participant Factory as CreateModel()
    participant Config as Config
    participant Model as Model Subclass
    
    App->>Factory: CreateModel(ort_env, config_path)
    Factory->>Config: std::make_unique<Config>(config_path)
    Factory->>Factory: Determine model type (e.g., "llama", "gpt2")
    alt type is "gpt2"
        Factory->>Model: std::make_shared<Gpt_Model>
    else type is "llama"/"phi"/"gemma"
        Factory->>Model: std::make_shared<DecoderOnly_Model>
    else type is "whisper"
        Factory->>Model: std::make_shared<Whisper_Model>
    end
    Factory-->>App: shared_ptr<Model>
```
Sources: [src/models/model.cpp:649-678](), [src/generator/generators.cpp:182-183]()

## State Management

The `State` class manages the model's internal state during inference, including inputs, outputs, key-value cache, and position information. It coordinates the execution of the underlying `OrtSession`.

### State Lifecycle and Implementation
The `State` class provides a virtual `Run` method that specialized models implement to handle their specific tensor logic.

| Function | Description |
| :--- | :--- |
| `State::Run()` | Internal wrapper around `OrtSession::Run`. Handles graph capture and logging. [src/models/model.cpp:95-144]() |
| `State::GetInput()` | Retrieves an `OrtValue` pointer for a named input. [src/models/model.h:59]() |
| `State::ClearIO()` | Clears all input/output name and tensor vectors. [src/models/model.h:62]() |
| `State::SetRunOption()` | Applies `OrtRunOptions` like `terminate_session` or `enable_profiling`. [src/models/model.cpp:183-200]() |

### Extra Inputs and Preset Trivial Models
The system supports `ExtraInputs` to inject tensors not standard to the generation loop. It also includes a `PresetExtraInputs` registry for "Trivial Model" patterns, such as handling `num_logits_to_keep` or aliasing `onnx::Neg_` prefixes.
Sources: [src/models/model.h:67](), [src/models/model.cpp:183-200]()

## Generator Lifecycle

The `Generator` class is the high-level coordinator that owns the `State` and `Search` algorithms.

**Generator Logic Flow**
```mermaid
graph LR
    subgraph "Initialization"
        Init["Generator()"] --> LoadState["state_ = model.CreateState()"]
        LoadState --> LoadSearch["search_ = CreateSearch()"]
    end

    subgraph "Execution Loop"
        Append["AppendTokens()"] --> GenNext["GenerateNextToken()"]
        GenNext --> ComputeLogits["state_.Run()"]
        ComputeLogits --> SearchStep["search_.SelectNextToken()"]
        SearchStep --> IsDone["IsDone()?"]
    end
```
Sources: [src/generator/generators.cpp:366-487](), [src/generator/generators.h:100-146]()

### Key Methods
- **`AppendTokens(input_ids)`**: Initialized the generator with prompt tokens. [src/generator/generators.cpp:388-403]()
- **`GenerateNextToken()`**: The core heartbeat. It calls `state_->Run()` to get logits and then the search algorithm to pick the next token. [src/generator/generators.cpp:405-438]()
- **`IsDone()`**: Returns true if all sequences in the batch have hit an EOS token or the max length is reached. [src/generator/generators.cpp:376-378]()

## Device and Memory Handling

The `Model` class manages three distinct device pointers to handle hybrid execution:
1. **`p_device_`**: Primary device for model execution (e.g., CUDA, DML). [src/models/model.h:153]()
2. **`p_device_inputs_`**: Device for initial inputs (often CPU). [src/models/model.h:154]()
3. **`p_device_logits_`**: Device for scoring logic. [src/models/model.h:155]()

### Memory Copying
When transferring data between devices that cannot directly peer, the system uses `CopyThroughCpu` as a fallback.
Sources: [src/generator/generators.cpp:132-142](), [src/models/model.h:153-155]()

## Summary of Data Flow

```mermaid
sequenceDiagram
    participant G as Generator
    participant S as State
    participant ORT as OrtSession
    
    G->>S: Run(total_length, next_tokens)
    S->>S: Update Input Names/Values
    S->>S: Handle Graph Capture (gpu_graph_id)
    S->>ORT: Run(run_options, inputs, outputs)
    ORT-->>S: Output Tensors (Logits, KV Cache)
    S-->>G: Logits (DeviceSpan)
    G->>G: Search::SelectNextToken(logits)
```
Sources: [src/models/model.cpp:95-144](), [src/generator/generators.cpp:405-438]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/model_package.md](docs/model_package.md)
- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)
- [src/filesystem.h](src/filesystem.h)
- [src/json.cpp](src/json.cpp)
- [src/json.h](src/json.h)
- [src/models/model.cpp](src/models/model.cpp)
- [src/models/model.h](src/models/model.h)
- [src/models/model_package.cpp](src/models/model_package.cpp)
- [src/models/model_package.h](src/models/model_package.h)

</details>



The Configuration System in ONNX Runtime GenAI provides a flexible framework for customizing model behavior, inference settings, and runtime options. It manages the lifecycle of settings from the `genai_config.json` file, applying them to model loading, session initialization, and generation logic.

## Configuration Overview

The system is centered around the `Config` class, which parses JSON configurations and manages metadata for the model's architecture, search parameters, and hardware-specific session options.

### Natural Language to Code Entity Space: Configuration Flow

This diagram bridges high-level configuration concepts to the specific C++ classes and files that implement them.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        JSON["genai_config.json File"]
        Overlay["Runtime JSON String"]
        Defaults["Built-in Defaults"]
    end

    subgraph "Code Entity Space"
        Parser["JSON::Parse() in src/json.cpp"]
        ConfigObj["Generators::Config in src/config.h"]
        ModelConfig["Generators::Config::Model"]
        SearchConfig["Generators::Config::Search"]
        SessionConfig["Generators::Config::SessionOptions"]
    end

    JSON --> Parser
    Overlay --> Parser
    Parser --> ConfigObj
    Defaults -.-> ConfigObj

    ConfigObj --> ModelConfig
    ConfigObj --> SearchConfig
    ConfigObj --> SessionConfig
```

**Sources:** [src/config.h:16-110](), [src/config.cpp:1-148](), [src/json.cpp:34-37]()

## Configuration Structure

The `Config` struct is the primary container for all settings. It is organized into three main functional areas:

1.  **Model Configuration**: Defines the model type (e.g., `llama`, `phi3`), token IDs (`bos`, `eos`, `pad`), and component-specific metadata for decoders, encoders, and multi-modal processors.
2.  **Search Configuration**: Parameters for the generation algorithm, such as `top_p`, `temperature`, and `num_beams`.
3.  **Session Options**: Hardware-level settings for ONNX Runtime, including thread counts, memory arenas, and Execution Provider (EP) specific options.

### Core Configuration Classes

```mermaid
classDiagram
    class Config {
        +fs::path config_path
        +Model model
        +Search search
        +SessionOptions session_options
        +package_resolver
    }

    class Model {
        +string type
        +int vocab_size
        +int context_length
        +vector~int~ eos_token_id
        +Decoder decoder
        +Vision vision
        +Speech speech
        +Mtp mtp
    }

    class SessionOptions {
        +optional~int~ intra_op_num_threads
        +optional~GraphOptimizationLevel~ graph_optimization_level
        +vector~ProviderOptions~ provider_options
        +vector~NamedString~ config_entries
    }

    class ProviderOptions {
        +string name
        +vector~pair~string,string~~ options
        +DeviceFilteringOptions device_filtering_options
    }

    Config *-- Model
    Config *-- SessionOptions
    SessionOptions *-- ProviderOptions
```

**Sources:** [src/config.h:16-110](), [src/config.h:112-120]()

## Configuration Loading and Overlays

The `Config` constructor handles the merging of the base `genai_config.json` with an optional `json_overlay` string. This allows applications to override file-based settings at runtime without modifying the physical file.

- **Path Resolution**: The `package_resolver` function handles relative paths within the configuration directory. It supports `sha256:` URIs for content-addressed shared assets when loading from a model package [src/config.h:115-120]().
- **JSON Parsing**: The system uses a custom event-based JSON parser defined in `src/json.h` [src/json.h:28-35]().

**Sources:** [src/config.cpp:1-148](), [src/json.cpp:34-37]()

## Model and Pipeline Configuration

The `Model` struct defines how the ONNX models are loaded and mapped. For complex models, the system supports a **Pipeline** mechanism where a single logical model is composed of multiple ONNX files.

### Pipeline Model Structure
A `PipelineModel` defines a sub-component within the generation loop. For example, a `decoder_only_pipeline` might separate the prompt processing from the token generation phase.

| Field | Description |
| :--- | :--- |
| `model_id` | Unique identifier for the sub-model. |
| `filename` | The `.onnx` file to load. |
| `run_on_prompt` | Whether this model executes during the initial prompt encoding. |
| `run_on_token_gen` | Whether this model executes during auto-regressive decoding. |

**Sources:** [src/config.h:168-176]()

The configuration system also supports the creation of MTP (Multi-Token Prediction) decoder configurations. The `CreateMtpDecoderConfig` function projects a main model's configuration to create a specialized configuration for an MTP decoder, inheriting session and run options while adjusting model inputs/outputs and layer types for the MTP's single-layer full-attention graph [src/config.cpp:90-148]().

## Execution Provider (EP) Options

The configuration system allows deep customization of hardware backends through `ProviderOptions`. This includes support for:
- **CUDA**: `enable_cuda_graph`, `cudnn_conv_algo_search`.
- **DirectML (DML)**: `enable_graph_capture`.
- **QNN**: Backend-specific HTP configurations.
- **Device Filtering**: Selecting specific hardware by `vendor_id` or `device_id`.

### Natural Language to Code Entity Space: EP Dispatch

This diagram shows how a provider name in JSON is dispatched to specific C++ initialization logic.

```mermaid
flowchart LR
    subgraph "JSON Definition"
        J["genai_config.json: 'provider_options': [{'cuda': {...}}]"]
    end

    subgraph "Dispatch Logic (src/config.cpp)"
        Normalize["NormalizeProviderName()"]
        Table["SetProviderSessionOptions() Dispatch Table"]
    end

    subgraph "Provider Implementations"
        CUDA["CUDA::AppendExecutionProvider()"]
        DML["DML::AppendExecutionProvider()"]
        QNN["QNN::AppendExecutionProvider()"]
    end

    J --> Normalize
    Normalize --> Table
    Table -- "match 'cuda'" --> CUDA
    Table -- "match 'dml'" --> DML
    Table -- "match 'qnn'" --> QNN
```

**Sources:** [src/config.cpp:151-157](), [src/models/model.cpp:42-46]()

## Default Values and Input Mapping

The system provides a comprehensive set of default input/output names in `Config::Defaults` [src/config.h:21-110](). These defaults allow models to work out-of-the-box if they follow standard naming conventions (e.g., `input_ids`, `attention_mask`, `logits`).

### Key Defaults
- **Inputs**: `InputIdsName`, `PositionIdsName`, `AttentionMaskName`.
- **KV Cache**: `PastKeyName`, `PresentKeyName`.
- **Multi-modal**: `PixelValuesName`, `ImageSizesName`, `AudioFeaturesName`.

If a model uses non-standard names, the `Config::Model::Decoder::inputs` and `outputs` maps in `genai_config.json` override these defaults.

**Sources:** [src/config.h:21-110]()

## Runtime Options and State Management

While `Config` handles static settings, the `State` class (and its `SetRunOption` method) manages options that can change during the generation loop.

- **Graph Capture**: The `use_graph_capture` flag in `GeneratorParams` (derived from `Config`) triggers the generation of unique `gpu_graph_id` entries for `OrtRunOptions` [src/models/model.cpp:90-107]().
- **Profiling**: The `enable_profiling` option can be toggled via `State::SetRunOption` to generate ORT execution traces [src/models/model.cpp:197-200]().
- **Termination**: The `terminate_session` key allows external callers to safely stop an ongoing generation [src/models/model.cpp:184-196]().

**Sources:** [src/models/model.cpp:84-107](), [src/models/model.cpp:131-200](), [src/models/model.h:65-66]()

---

# Page: Search Algorithms

# Search Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/beam_search_scorer.cpp](src/beam_search_scorer.cpp)
- [src/beam_search_scorer.h](src/beam_search_scorer.h)
- [src/search.cpp](src/search.cpp)
- [src/search.h](src/search.h)

</details>



This document describes the search algorithms implemented in the ONNX Runtime GenAI library for text generation. Search algorithms are responsible for selecting the next token during the generative inference process based on model logits and various selection strategies.

For details on model and state management, see [Model and State Management](2.1). For information about supported model types, see [Model Types](2.4).

## Overview of Search Algorithms

The ONNX Runtime GenAI library implements two primary search algorithms for text generation:

1.  **Greedy Search**: Always selects the token with the highest probability at each step.
2.  **Beam Search**: Maintains multiple candidate sequences (beams) to find optimal sequences.

Additionally, the library supports various sampling strategies that can be applied to modify token selection:

*   **Top-K Sampling**: Samples from the K most likely tokens.
*   **Top-P (Nucleus) Sampling**: Samples from the smallest set of tokens whose cumulative probability exceeds P.
*   **Temperature Sampling**: Adjusts the probability distribution sharpness.

```mermaid
graph TD
    subgraph "Search Algorithm Hierarchy"
        Search["Generators::Search"]
        Search_Cpu["Generators::Search_Cpu"]
        Search_Cuda["Generators::Search_Cuda"]
        GreedySearch_Cpu["Generators::GreedySearch_Cpu"]
        BeamSearch_Cpu["Generators::BeamSearch_Cpu"]
        GreedySearch_Cuda["Generators::GreedySearch_Cuda"]
        BeamSearch_Cuda["Generators::BeamSearch_Cuda"]
        
        Search --> Search_Cpu
        Search --> Search_Cuda
        Search_Cpu --> GreedySearch_Cpu
        Search_Cpu --> BeamSearch_Cpu
        Search_Cuda --> GreedySearch_Cuda
        Search_Cuda --> BeamSearch_Cuda
    end
```
Sources: [src/search.h:31-32](), [src/search.h:163-164]()

## Search System Architecture

The search subsystem is built on a class hierarchy that enables different search algorithms and device implementations. The base `Search` class defines the interface, while CPU and CUDA specific implementations provide the functionality.

```mermaid
classDiagram
    class Search {
        <<Interface>>
        +GetNextTokens() DeviceSpan~int32_t~
        +GetLogits() DeviceSpan~float~
        +SetLogits(logits) void
        +SelectTop() void
        +SampleTopK(k, temperature) void
        +SampleTopP(p, temperature) void
        +ApplyMinLength(min_length) void
        +ApplyRepetitionPenalty(penalty) void
        +IsDone() bool
        +SaveStateForTransaction() void
        +RestoreStateForTransaction() void
        +CommitStateForTransaction() void
    }
    
    class Search_Cpu {
        #cpu_device_ DeviceInterface&
        #next_token_scores_ DeviceSpan~float~
        #sequence_lengths_ DeviceSpan~int32_t~
        #done_ bool
    }

    class Search_Cuda {
        #eos_seen_ gpu_span~bool~
        #next_token_scores_ DeviceSpan~float~
        #done_cpu_ cuda_host_unique_ptr~bool~
    }
    
    class GreedySearch_Cpu {
        +SelectTop() void
        -next_tokens_ptr_ DeviceSpan~int32_t~
        -next_tokens_ cpu_span~int32_t~
        -eos_seen_ cpu_span~bool~
        -not_done_count_ int
    }
    
    class BeamSearch_Cpu {
        +SelectTop() void
        -beam_scorer_ unique_ptr~BeamSearchScorer~
        -next_tokens_buffer_ unique_ptr~int32_t[]~
        -next_tokens_ span~int32_t~
    }
    
    Search <|-- Search_Cpu
    Search <|-- Search_Cuda
    Search_Cpu <|-- GreedySearch_Cpu
    Search_Cpu <|-- BeamSearch_Cpu
    Search_Cuda <|-- GreedySearch_Cuda
    Search_Cuda <|-- BeamSearch_Cuda
```
Sources: [src/search.h:31-160](), [src/search.h:163-164](), [src/search.cpp:12-18](), [src/search.cpp:20-28](), [src/search.cpp:30-37]()

## Greedy Search and Sampling

Greedy search selects the token with the highest probability. When `do_sample` is enabled in `GeneratorParams`, the search switches to sampling strategies.

### Implementation (CPU)

The `GreedySearch_Cpu` class implements greedy selection and sampling:

*   `SelectTop()`: Uses `ArgMax` on logits for each batch item [src/search.cpp:222-236]().
*   `SampleTopK()`: Uses `std::partial_sort` to find the top K candidates before sampling [src/search.cpp:238-256]().
*   `SampleTopP()`: Performs a full sort of the vocabulary to compute the cumulative distribution function (CDF) [src/search.cpp:258-287]().

### Implementation (CUDA)

For CUDA, sampling is optimized using specialized kernels:

*   `FusedSamplingKernel`: A monolithic approach for Top-P sampling on a pre-selected set of Top-K candidates. It uses shared memory to minimize kernel launch overhead [src/cuda/cuda_sampling.cu:85-165]().
*   `SamplingData`: Manages GPU buffers for prefix sums and `curandState` for random number generation [src/cuda/cuda_sampling.cu:29-80]().

## Beam Search

Beam search maintains `num_beams` candidate sequences. At each step, it expands each beam by the top `2 * num_beams` tokens, resulting in `2 * num_beams` candidates per batch.

### BeamSearchScorer

The `BeamSearchScorer` (and its CUDA counterpart `BeamSearchScorer_Cuda`) manages the lifecycle of these beams.

| Function | Role |
| :--- | :--- |
| `Process()` | Updates beam scores and tokens; handles EOS tokens by adding completed sequences to `BeamHypotheses` [src/beam_search_scorer.cpp:84-171](). |
| `Finalize()` | Selects the best `num_return_sequences` from the completed hypotheses [src/beam_search_scorer.cpp:173-202](). |
| `BeamHypotheses::Add()` | Adds a candidate sequence to the top-scoring set for a specific batch item [src/beam_search_scorer.cpp:19-39](). |

Sources: [src/beam_search_scorer.cpp:11-202](), [src/beam_search_scorer.h:14-36]()

### CUDA Performance Optimizations

Beam search on GPU uses several high-performance kernels:
*   `DispatchBlockwiseSoftmaxForward`: Fused kernel for log-softmax normalization [src/cuda/search_cuda.cpp:98-99]().
*   `BeamSearchTopK`: A two-stage Top-K selection process to handle large vocabulary sizes efficiently [src/cuda/search_cuda.cpp:122-134]().
*   `LaunchAddProbsKernel`: Adds the previous beam scores to the current token scores in parallel [src/cuda/search_cuda.cpp:110-111]().

## Generation Strategies and Constraints

### Repetition Penalty

Reduces the probability of tokens already present in the generated sequence.
*   **CPU**: Uses a `std::vector<bool>` as a frequency map (cleared in $O(seq\_len)$) to apply the penalty [src/search.h:125](), [src/search.cpp:408-431]().
*   **CUDA**: Implemented via `Processors_Cuda::RepetitionPenalty` which modifies logits directly in GPU memory [src/cuda/search_cuda.h:107]().

### Min-Length Constraint

Prevents the selection of the `eos_token_id` until the sequence reaches a minimum length by setting its logit to `std::numeric_limits<float>::lowest()` [src/search.cpp:396-406]().

### Temperature

Scales the logits before softmax: $logits = logits / temperature$.
*   A temperature $< 1.0$ makes the distribution "sharper" (more deterministic).
*   A temperature $> 1.0$ makes it "flatter" (more random).
Implemented in `Softmax` functions [src/softmax.h:5-43]() and fused sampling kernels [src/cuda/cuda_sampling.cu:105-107]().

## Data Flow Diagram

The following diagram associates natural language concepts with code entities across the search lifecycle.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Prompt Tokens"]
        Strategy["Generation Strategy (Top-P, Penalty, Min-Length, Temperature)"]
        Result["Generated Text"]
    end

    subgraph "Code Entity Space"
        Params["Generators::GeneratorParams"]
        Sequences["Generators::Sequences"]
        Scorer["Generators::BeamSearchScorer"]
        SearchObj["Generators::Search_Cpu / Search_Cuda"]
        Logits["DeviceSpan<float> next_token_scores_"]
        NextTokens["DeviceSpan<int32_t> next_tokens_"]
    end

    Input --> Params
    Strategy --> Params
    Params --> SearchObj
    SearchObj -- "SetLogits()" --> Logits
    Logits -- "ApplyMinLength(), ApplyRepetitionPenalty()" --> Logits
    Logits -- "SelectTop() / SampleTopKTopP()" --> NextTokens
    NextTokens -- "AppendTokens()" --> Sequences
    SearchObj --> Scorer
    Scorer -- "Process()" --> NextTokens
    Sequences --> Result
```
Sources: [src/search.h:31-160](), [src/sequences.h:10-40](), [src/beam_search_scorer.h:10-50](), [src/search.cpp:56-59](), [src/search.cpp:396-431](), [src/search.cpp:222-287]()

## Performance and Benchmarking

The library includes extensive benchmarking for sampling algorithms in `test/sampling_benchmark.cpp`. It measures latency for `TopP`, `TopK`, and `TopKTopP` across different batch and vocabulary sizes [test/sampling_benchmark.cpp:30-55]().

Optimizations include:
*   **Ping-Pong Buffers**: Used in `TopkData` for intermediate scores and indices during CUDA sorting [src/cuda/cuda_topk.cu:59-63]().
*   **CUB Integration**: Leverages `cub::DeviceSegmentedRadixSort` for high-throughput sorting on NVIDIA GPUs [src/cuda/cuda_topk.cu:4-51]().
*   **Memory Alignment**: All GPU buffers are aligned to `kGpuBufferAlignment` to ensure coalesced access [src/cuda/cuda_topk.cu:55-74]().

Sources: [test/sampling_benchmark.cpp:110-178](), [src/cuda/cuda_topk.cu:27-135]()

---

# Page: Model Types

# Model Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/nemotron_speech.py](examples/python/nemotron_speech.py)
- [src/models/decoder_only.cpp](src/models/decoder_only.cpp)
- [src/models/decoder_only.h](src/models/decoder_only.h)
- [src/models/decoder_only_pipeline.cpp](src/models/decoder_only_pipeline.cpp)
- [src/models/decoder_only_pipeline.h](src/models/decoder_only_pipeline.h)
- [src/models/gpt.cpp](src/models/gpt.cpp)
- [src/models/gpt.h](src/models/gpt.h)
- [src/models/marian.cpp](src/models/marian.cpp)
- [src/models/marian.h](src/models/marian.h)
- [src/models/nemotron_speech.cpp](src/models/nemotron_speech.cpp)
- [src/models/nemotron_speech.h](src/models/nemotron_speech.h)
- [src/models/parakeet.cpp](src/models/parakeet.cpp)
- [src/models/parakeet.h](src/models/parakeet.h)
- [src/models/qwen_vl_model.cpp](src/models/qwen_vl_model.cpp)
- [src/models/qwen_vl_model.h](src/models/qwen_vl_model.h)
- [src/models/qwen_vl_vision.cpp](src/models/qwen_vl_vision.cpp)
- [src/models/qwen_vl_vision.h](src/models/qwen_vl_vision.h)
- [src/models/whisper.cpp](src/models/whisper.cpp)
- [src/models/whisper.h](src/models/whisper.h)
- [test/cpp/audio_speech_validation_test.cpp](test/cpp/audio_speech_validation_test.cpp)
- [test/cpp/engine/dynamic_batching_config_tests.cpp](test/cpp/engine/dynamic_batching_config_tests.cpp)
- [test/cpp/model_tests.cpp](test/cpp/model_tests.cpp)
- [test/models/hf-internal-testing/tiny-qwen35-legacy-cuda/decoder.onnx](test/models/hf-internal-testing/tiny-qwen35-legacy-cuda/decoder.onnx)
- [test/models/hf-internal-testing/tiny-qwen35-legacy-cuda/genai_config.json](test/models/hf-internal-testing/tiny-qwen35-legacy-cuda/genai_config.json)

</details>



This document provides a detailed technical overview of the different model types supported by ONNX Runtime GenAI. It covers the architectural implementations, data flow, and key C++ classes for decoder-only, encoder-decoder (Whisper, Marian), multi-modal (Vision/Speech), RNNT (Nemotron), and pipeline models.

## Model Architecture Class Hierarchy

All model implementations derive from a common base class `Model`, which manages the configuration and the ONNX Runtime environment. Each model type provides a specialized `State` class to handle its specific inference loop.

### Core Class Structure

Title: Model and State Relationship
```mermaid
classDiagram
    class Model {
        <<Abstract>>
        +unique_ptr~Config~ config_
        +unique_ptr~OrtSessionOptions~ session_options_
        +CreateState(sequence_lengths, params)* State
        +GetDeviceInterface() DeviceInterface
    }
    class State {
        <<Abstract>>
        +Run(total_length, next_tokens, next_indices)* DeviceSpan~float~
        +UpdateInputsOutputs(next_tokens, beam_indices, total_length)*
    }
    Model <|-- DecoderOnly_Model
    Model <|-- WhisperModel
    Model <|-- MarianModel
    Model <|-- DecoderOnlyPipelineModel
    Model <|-- NemotronSpeechModel
    Model <|-- Qwen2_5_VL_PipelineModel

    State <|-- DecoderOnly_State
    State <|-- WhisperState
    State <|-- MarianState
    State <|-- DecoderOnlyPipelineState
    State <|-- NemotronSpeechState
    State <|-- Qwen2_5_VL_PipelineState
```
Sources: [src/models/model.h:131-165](), [src/models/decoder_only.h:12-18](), [src/models/whisper.h:29-38](), [src/models/marian.h:29-33](), [src/models/nemotron_speech.h:128-145](), [src/models/decoder_only_pipeline.h:21-32](), [src/models/qwen_vl_model.h:20-26]()

---

## 1. Decoder-Only Models
Used for standard LLMs (LLaMA, Phi, Mistral, GPT-2). These models use a single `OrtSession` for the decoder.

### Implementation Details
- **Classes**: `DecoderOnly_Model` and `DecoderOnly_State`.
- **Session**: `session_decoder_` holds the ONNX session for the decoder model [src/models/decoder_only.cpp:7-8]().
- **Chunking**: Supports context-phase chunking via `RunWithChunking` to process long prompts in smaller segments, reducing peak memory [src/models/decoder_only.cpp:85-114]().
- **Sliding Window**: Implements sliding window attention by clamping `position_length` and `kv_cache_length` based on `config_->model.decoder.sliding_window` [src/models/decoder_only.cpp:152-153]().
- **Recurrent State**: Manages recurrent states for models that use them, with methods like `SnapshotState`, `RewindTo`, and `CropToAccepted` for speculative decoding scenarios [src/models/decoder_only.h:30-34]().

Sources: [src/models/decoder_only.cpp:5-52](), [src/models/decoder_only.h:20-43]()

### GPT-Specific Decoder-Only Model
The `Gpt_Model` and `Gpt_State` classes provide a specific implementation for GPT-style decoder-only models.
- It uses `CombinedKeyValueCache` for KV cache management [src/models/gpt.h:35]().
- `DefaultPositionInputs` handles position IDs and attention masks [src/models/gpt.h:36]().

Sources: [src/models/gpt.cpp:6-14](), [src/models/gpt.h:11-17]()

---

## 2. Encoder-Decoder Models

### Whisper
Whisper uses a specialized architecture to handle audio input followed by autoregressive text generation.

#### Data Flow and Components
- **Encoder**: Processes audio features into hidden states using `session_encoder_` [src/models/whisper.cpp:14]().
- **Decoder**: Uses cross-attention to attend to encoder hidden states while generating tokens via `session_decoder_` [src/models/whisper.cpp:15]().
- **Cross Cache**: The encoder output is stored in a `CrossCache` and reused across all decoder steps [src/models/whisper.h:128]().
- **State Management**: `WhisperState` orchestrates the `AudioEncoderState` and `WhisperDecoderState` [src/models/whisper.h:127-129]().

Title: Whisper Inference Data Flow
```mermaid
flowchart TD
    subgraph "WhisperState::Run"
        direction TB
        audio["Audio Features (ExtraInput)"] --> AudioEncoderState_SetExtraInputs["AudioEncoderState::SetExtraInputs"]
        AudioEncoderState_SetExtraInputs --> AudioFeatures_Add["AudioFeatures::Add"]
        AudioFeatures_Add --> AudioEncoderState_Run["AudioEncoderState::Run(session_encoder_)"]
        AudioEncoderState_Run --> hidden_states_output["Encoder Hidden States (OrtValue)"]
        hidden_states_output --> CrossCache_AddOutputs["CrossCache::AddOutputs"]
        
        CrossCache_AddOutputs --> WhisperDecoderState_AddCrossCache["WhisperDecoderState::AddCrossCache"]
        input_ids_initial["Initial Input IDs"] --> WhisperDecoderState_Add["WhisperDecoderState::input_ids_.Add()"]
        WhisperDecoderState_Add --> WhisperDecoderState_Run["WhisperDecoderState::Run(session_decoder_)"]
        kv_cache["Self KV Cache"] <--> WhisperDecoderState_Run
        
        WhisperDecoderState_Run --> logits["Logits"]
    end
```
Sources: [src/models/whisper.cpp:29-50](), [src/models/whisper.cpp:52-113](), [src/models/whisper.h:40-61](), [src/models/whisper.h:63-103](), [src/models/whisper.h:105-141]()

### Marian
Marian models are encoder-decoder models primarily used for machine translation.

#### Data Flow and Components
- **Encoder**: `session_encoder_` processes the source language input [src/models/marian.cpp:13]().
- **Decoder**: `session_decoder_` generates the target language output, conditioned on the encoder's output [src/models/marian.cpp:14]().
- **State Management**: `MarianState` manages the `encoder_input_ids_`, `encoder_attention_mask_`, `input_ids_`, `attention_mask_`, and `logits_` for both encoder and decoder [src/models/marian.cpp:33-36]().
- **Input Handling**: `MarianInputIDs` handles the specific input ID requirements, including type casting between `int32_t` and `int64_t` [src/models/marian.cpp:73-117]().
- **Logits Processing**: `MarianLogits` handles the output logits, including potential `float16` to `float32` conversion [src/models/marian.cpp:20-25](), [src/models/marian.cpp:38-54]().

Title: Marian Inference Data Flow
```mermaid
flowchart TD
    subgraph "MarianState::Run (First Run)"
        direction TB
        source_tokens["Source Tokens (next_tokens)"] --> MarianInputIDs_Add["encoder_input_ids_.Add()"]
        source_tokens --> EncoderAttentionMask_Add["encoder_attention_mask_.Add()"]
        MarianInputIDs_Add --> Encoder_Run["State::Run(session_encoder_)"]
        EncoderAttentionMask_Add --> Encoder_Run
        Encoder_Run --> encoder_outputs["Encoder Outputs"]
        encoder_outputs --> MarianState_UpdateInputsOutputs["MarianState::UpdateInputsOutputs"]
    end

    subgraph "MarianState::Run (Subsequent Runs)"
        direction TB
        prev_tokens["Previous Tokens (next_tokens)"] --> MarianInputIDs_Update["input_ids_.Update()"]
        MarianInputIDs_Update --> Decoder_Run["State::Run(session_decoder_)"]
        encoder_outputs_from_first_run["Encoder Outputs (from first run)"] --> Decoder_Run
        Decoder_Run --> MarianLogits_Get["logits_.Get()"]
        MarianLogits_Get --> next_token_selection["Select Next Token"]
    end
```
Sources: [src/models/marian.cpp:8-18](), [src/models/marian.cpp:31-36](), [src/models/marian.cpp:119-150]()

---

## 3. Multi-Modal Models
These models (e.g., Qwen2.5-VL) combine vision/speech encoders with a language decoder.

### Qwen2.5-VL Pipeline
A hybrid that uses the `DecoderOnlyPipelineModel` infrastructure but injects vision embeddings via `OnStageComplete` hooks [src/models/qwen_vl_model.cpp:153-160]().
- **`Qwen2_5_VL_PipelineModel`**: Inherits from `DecoderOnlyPipelineModel` and initializes a `QwenVisionPipeline` if vision stages are defined in the config [src/models/qwen_vl_model.cpp:11-51]().
- **`Qwen2_5_VL_PipelineState`**: Overrides `SetExtraInputs` to process `pixel_values` and `image_grid_thw` using the `QwenVisionPipeline` [src/models/qwen_vl_model.cpp:64-151]().
- **`OnStageComplete`**: After the first pipeline stage (embeddings) completes, `InjectVisionEmbeddings` is called to insert the processed image features into the `ortvalue_store_` [src/models/qwen_vl_model.cpp:153-160]().

Sources: [src/models/qwen_vl_model.cpp:11-51](), [src/models/qwen_vl_model.cpp:58-151](), [src/models/qwen_vl_model.cpp:153-160]()

---

## 4. Speech/RNNT Models (Nemotron)
Nemotron Speech uses a Transducer (RNNT) architecture rather than a standard Transformer decoder.

### Architecture
- **Encoder**: Conformer-based audio encoder (`session_encoder_`) with complex caching for streaming (`NemotronEncoderCache`) [src/models/nemotron_speech.h:135](). `NemotronEncoderSubState` manages its execution [src/models/nemotron_speech.h:148-184]().
- **Decoder (Prediction Network)**: An LSTM (`session_decoder_`) that processes the previously generated token [src/models/nemotron_speech.h:136](). `NemotronPredictionSubState` manages its execution [src/models/nemotron_speech.h:187-196]().
- **Joiner**: A small network (`session_joiner_`) that combines encoder and decoder outputs to produce logits [src/models/nemotron_speech.h:137](). `NemotronJoinerSubState` manages its execution [src/models/nemotron_speech.h:199-208]().
- **`NemotronConfig`**: Stores all model-specific parameters parsed from the `Config` object [src/models/nemotron_speech.h:42-103]().
- **`NemotronSpeechState`**: Orchestrates the three sub-states (`NemotronEncoderSubState`, `NemotronPredictionSubState`, `NemotronJoinerSubState`) to perform the RNNT decoding loop [src/models/nemotron_speech.h:211-271]().

Title: Nemotron RNNT Step Logic
```mermaid
flowchart LR
    subgraph "NemotronSpeechState::Run"
        direction TB
        audio_features["Audio Features (Mel Spectrogram)"] --> NemotronEncoderSubState_SetMelInput["NemotronEncoderSubState::SetMelInput"]
        NemotronEncoderSubState_SetMelInput --> NemotronEncoderSubState_Run["NemotronEncoderSubState::Run(session_encoder_)"]
        NemotronEncoderSubState_Run --> encoder_outputs["Encoder Outputs"]
        NemotronEncoderSubState_Run --> encoder_cache_next["Encoder Cache (Next)"]

        last_token["Last Emitted Token"] --> NemotronPredictionSubState_Run["NemotronPredictionSubState::Run(session_decoder_)"]
        NemotronPredictionSubState_Run --> decoder_outputs["Decoder Outputs (LSTM)"]
        NemotronPredictionSubState_Run --> decoder_lstm_state_next["Decoder LSTM State (Next)"]

        encoder_outputs --> NemotronJoinerSubState_Run["NemotronJoinerSubState::Run(session_joiner_)"]
        decoder_outputs --> NemotronJoinerSubState_Run
        NemotronJoinerSubState_Run --> logits["Logits"]
        logits --> NemotronArgMax["NemotronArgMax (Greedy Search)"]
        NemotronArgMax --> new_token["New Token"]
    end
```
Sources: [src/models/nemotron_speech.cpp:135-180](), [src/models/nemotron_speech.h:111-131](), [src/models/nemotron_speech.h:148-162](), [src/models/nemotron_speech.h:187-196]()

---

## 5. Pipeline Models
Pipeline models allow splitting a single model architecture across multiple ONNX files or even different execution providers.

### Decoder-Only Pipeline
- **`DecoderOnlyPipelineModel`**: Manages a vector of `OrtSession` objects, one for each stage in the pipeline [src/models/decoder_only_pipeline.cpp:14-15]().
- **`IntermediatePipelineState`**: Represents a single stage (a subset of layers) in the pipeline. It has its own `State` and `Run` method [src/models/decoder_only_pipeline.h:34-54]().
- **`DecoderOnlyPipelineState`**: Orchestrates the execution of multiple `IntermediatePipelineState` objects.
- **Data Pass-through**: Uses an `ortvalue_store_` to pass tensors between stages [src/models/decoder_only_pipeline.h:80]().
- **Asynchronous KV Updates**: Supports `do_key_value_cache_partial_update_` using a `WorkerThread` to update the KV cache in the background while the next pipeline stage runs [src/models/decoder_only_pipeline.h:104-105](). This is managed by `PartialKeyValueCacheUpdateRecord` [src/models/decoder_only_pipeline.h:92-95]().

Title: Decoder-Only Pipeline Data Flow
```mermaid
flowchart TD
    subgraph "DecoderOnlyPipelineState::RunPipeline"
        direction LR
        input_ids["Input IDs"] --> Stage1["IntermediatePipelineState::Run (Session 1)"]
        position_inputs["Position Inputs"] --> Stage1
        kv_cache_in["KV Cache (Input)"] --> Stage1
        recurrent_state_in["Recurrent State (Input)"] --> Stage1
        
        Stage1 -- "Outputs (e.g., hidden states, partial KV cache)" --> ortvalue_store["ortvalue_store_"]
        ortvalue_store --> Stage2["IntermediatePipelineState::Run (Session 2)"]
        
        StageN_1["IntermediatePipelineState::Run (Session N-1)"] -- "Outputs" --> ortvalue_store
        ortvalue_store --> StageN["IntermediatePipelineState::Run (Session N)"]
        
        StageN -- "Logits" --> logits_out["Logits"]
        StageN -- "Updated KV Cache" --> kv_cache_out["KV Cache (Output)"]
        StageN -- "Updated Recurrent State" --> recurrent_state_out["Recurrent State (Output)"]
    end
```
Sources: [src/models/decoder_only_pipeline.cpp:12-26](), [src/models/decoder_only_pipeline.cpp:113-138](), [src/models/decoder_only_pipeline.h:21-32](), [src/models/decoder_only_pipeline.h:34-54](), [src/models/decoder_only_pipeline.h:56-109]()

---

## Model Selection Logic
The function `CreateModel` in `src/models/model.cpp` acts as the factory for these types, parsing the `genai_config.json`.

| Config `model_type` | Class Created |
| :--- | :--- |
| `gpt2` | `Gpt_Model` |
| `llama`, `phi`, `gemma`, etc. | `DecoderOnly_Model` |
| `whisper` | `WhisperModel` |
| `marian` | `MarianModel` |
| `nemotron_speech` | `NemotronSpeechModel` |
| `qwen_vl` | `Qwen2_5_VL_PipelineModel` |
| `decoder-pipeline` | `DecoderOnlyPipelineModel` |

Sources: [src/models/model.cpp:649-678]()

---

# Page: KV Cache and Tensor State

# KV Cache and Tensor State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)
- [src/models/model.cpp](src/models/model.cpp)
- [src/models/model.h](src/models/model.h)
- [src/models/model_state_manifest.cpp](src/models/model_state_manifest.cpp)
- [src/models/model_state_manifest.h](src/models/model_state_manifest.h)
- [test/models/engine/synthetic-paged/decoder.onnx](test/models/engine/synthetic-paged/decoder.onnx)
- [test/models/engine/synthetic-paged/genai_config.json](test/models/engine/synthetic-paged/genai_config.json)
- [test/python/builder/test_decoder_state_groups.py](test/python/builder/test_decoder_state_groups.py)
- [test/python/builder/test_paged_windowed_kv_cache.py](test/python/builder/test_paged_windowed_kv_cache.py)
- [test/python/builder/test_windowed_kv_cache.py](test/python/builder/test_windowed_kv_cache.py)
- [test/python/create/create_synthetic_paged_model.py](test/python/create/create_synthetic_paged_model.py)
- [test/python/test_onnxruntime_genai_engine.py](test/python/test_onnxruntime_genai_engine.py)

</details>



The KV Cache and Tensor State subsystem is responsible for managing the lifecycle of tensors that persist across inference steps. This includes the Key-Value (KV) cache for attention mechanisms, position identifiers, attention masks, and internal states for hybrid or recurrent models. The system optimizes memory usage through buffer sharing and supports specialized behaviors like windowed processing for hardware with static shape constraints.

## Architecture Overview

The state management is centered around the `Generators::State` class, which holds a collection of state objects. Each object manages a specific set of model inputs and outputs.

### Entity Relationship: State Management
This diagram illustrates how the `State` class orchestrates different stateful components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Inference State"]
        B["KV Cache Subsystem"]
        C["Position Logic"]
        D["Logit Handling"]
        E["Recurrent State"]
    end

    subgraph "Code Entity Space"
        State["Generators::State"]
        KV["Generators::KeyValueCache"]
        Pos["Generators::PositionInputs"]
        Logits["Generators::Logits"]
        Rec["Generators::RecurrentState"]
        
        State --> KV
        State --> Pos
        State --> Logits
        State --> Rec
    end

    A --- State
    B --- KV
    C --- Pos
    D --- Logits
    E --- Rec
```
**Sources:** [src/models/kv_cache.h:10-29](), [src/models/position_inputs.h:5-10](), [src/models/logits.h:7-17](), [src/models/recurrent_state.h:12-20]()

---

## KV Cache Subsystem

The `KeyValueCache` interface defines the contract for managing attention history. Different implementations handle various model architectures and execution provider (EP) requirements.

### Key Implementations

| Class | Purpose | Key Files |
| :--- | :--- | :--- |
| `DefaultKeyValueCache` | Standard dynamic KV cache for decoder-only models. Supports buffer sharing and per-layer head dimensions. | [src/models/kv_cache.cpp:188-255]() |
| `CombinedKeyValueCache` | Stores Keys and Values in a single tensor. Often used when the ONNX model expects a 5D tensor `[2, B, H, S, D]`. | [src/models/kv_cache.cpp:14-35]() |
| `ModelManagedKeyValueCache` | A NO-OP variant for "stateful" models (e.g., OpenVINO, QNN) where the session internally manages the cache. | [src/models/kv_cache.cpp:329-335]() |
| `LFM2Cache` | Specialized for Liquid Foundation Models; interleaves attention KV cache with fixed-size convolution states. | [src/models/kv_cache.cpp:342-378]() |
| `CrossCache` | Static cache for encoder-decoder models (e.g., Whisper). Computed once during the encoder step and reused. | [src/models/kv_cache.cpp:286-302]()

### Data Flow: KV Cache Update
During each generation step, the `Update` function transitions the "present" output of the current run to the "past" input of the next run.

```mermaid
sequenceDiagram
    participant S as Generators::State
    participant KVC as DefaultKeyValueCache
    participant ORT as ONNX Runtime Session

    Note over KVC: Iteration N
    KVC->>S: Add() - Register Past/Present names
    S->>ORT: Run()
    ORT-->>S: Return Present Tensors
    S->>KVC: Update(beam_indices, total_length)
    alt beam_search
        KVC->>KVC: PickPastState() - Reorder by beam_indices
    else greedy
        KVC->>KVC: pasts_ = std::move(presents_)
    end
    KVC->>S: Update inputs_ for Iteration N+1
```
**Sources:** [src/models/kv_cache.cpp:49-70](), [src/models/kv_cache.cpp:117-141](), [src/models/kv_cache.h:74-76]()

### Buffer Sharing and Optimization
For CUDA and NvTensorRtRtx providers, `DefaultKeyValueCache` can enable `past_present_share_buffer_` [src/models/kv_cache.h:93](). This allows the model to write new KV values directly into a pre-allocated buffer, avoiding expensive copies and memory reallocations between steps.

---

## Position Inputs and Attention Masks

`PositionInputs` manage the `position_ids` and `attention_mask` tensors required by most transformer architectures.

### DefaultPositionInputs
The `DefaultPositionInputs` class handles standard 1D position IDs and binary attention masks. 
- **Rewind Support**: The `RewindTo` function allows the generator to discard tokens (e.g., during speculative decoding or tool calling) by resetting the internal position counter [src/models/position_inputs.cpp:157-171]().
- **Static Masks**: For EPs like DML or NvTensorRtRtx, the system can use static mask handling to optimize graph capture [src/models/position_inputs.h:41-45]().

### Qwen2VL 3D Positions
Multimodal models like Qwen2-VL require 3D Rotary Position Embeddings (mRoPE). `Qwen2VLPositionInputs` calculates distinct temporal, height, and width positions based on image/video grid information [src/models/position_inputs.h:111-118]().
- **Logic**: Uses `image_grid_thw` and `video_grid_thw` to calculate `rope_deltas` [src/models/position_inputs.cpp:23-44]().

**Sources:** [src/models/position_inputs.cpp:79-118](), [src/models/position_inputs.h:118-178]()

---

## Recurrent State for Hybrid Models

Hybrid models (e.g., Jamba, Nemotron) interleave attention layers with Recurrent or Convolutional layers (SSM). These models require persistent states that are not indexed by sequence length.

### RecurrentState Class
The `RecurrentState` class auto-discovers these layers by scanning for `conv_state` and `recurrent_state` inputs in the ONNX model [src/models/recurrent_state.cpp:31-47]().
- **Buffer Aliasing**: Unlike KV caches which grow, recurrent states are fixed-size. The system aliases the input and output buffers (`share_buffers_`) for EPs that support it, ensuring stable memory addresses for graph replay [src/models/recurrent_state.cpp:97-103]().
- **Discovery**: It derives recurrent name templates from the KV templates (e.g., replacing `.key` with `.conv_state`) [src/models/recurrent_state.cpp:18-27]().

**Sources:** [src/models/recurrent_state.h:12-47](), [src/models/recurrent_state.cpp:12-125]()

---

## Logit Slicing and Sizing

The `Logits` class manages the raw output from the model.

- **Trimmed Prefill**: Some models (OpenVINO stateful or pruned models) are optimized to only return the logits for the *last* token during the prefill phase. The `trimmed_prefill_logits_` flag indicates this behavior [src/models/logits.cpp:20-31]().
- **Logit Slicing**: If a model returns logits for the entire sequence during prefill, the `Get()` method slices the tensor to extract only the last token's logits for the sampling step [src/models/logits.cpp:39-67]().
- **Type Conversion**: The class handles automatic casting from `Float16` or `BFloat16` to `Float32` if the search algorithm requires high-precision logits [src/models/logits.cpp:73-76]().

**Sources:** [src/models/logits.h:7-40](), [src/models/logits.cpp:12-82]()

---

## Windowed Processing

For hardware with strict memory or static shape limits (e.g., certain NPU configurations), the system provides `WindowedInputIDs` and `WindowedPositionInputs`.

- **Mechanism**: Instead of processing a long prompt in one pass, these classes chunk the input into fixed-size windows (defined by `sliding_window.window_size` in `genai_config.json`) [src/models/input_ids.cpp:106-125]().
- **State Maintenance**: The KV cache is updated incrementally as each window is processed, allowing the model to "warm up" its state before beginning token generation [src/models/input_ids.h:46-52]().

**Sources:** [src/models/input_ids.cpp:106-145](), [src/models/position_inputs.h:78-110]()

---

## ModelStateManifest

The `ModelStateManifest` class [src/models/model_state_manifest.h:23-41]() is a crucial component for validating and interpreting the model's state management configuration. It parses the `state_groups` section of the `genai_config.json` [src/config.h:115-116]() to understand how different layers manage their persistent state.

### State Group Kinds

The `genai_config.json` can define various `StateGroupKind`s [src/models/model_state_manifest.cpp:16-18]():

-   `PagedKeyValue`: Represents a paged KV cache, where key and value tensors are managed in blocks. This is common for modern LLMs.
-   `FixedConv`: Represents a fixed-size convolutional state.
-   `FixedRecurrent`: Represents a fixed-size recurrent state.

### Configuration and Validation

The `ModelStateManifest` performs several validation steps:

1.  **Config Validation**: `ModelStateManifest::ValidateConfig` [src/models/model_state_manifest.h:27]() ensures that the `state_groups` configuration in `genai_config.json` is well-formed. This includes checking for:
    *   Correct `kind` values.
    *   Valid `layer_ids` for each group.
    *   Properly formatted input/output name templates (e.g., `past_key_values.%d.key`) [src/models/model_state_manifest.cpp:80-99]().
    *   Consistency in state update configurations (`state_update_active`, `state_update_capture_count`, `state_update_conv_value`, `state_update_recurrent_capsule`) [src/config.h:34-37]().

2.  **Dynamic Engine Compatibility**: `ModelStateManifest::ValidateDynamicEngineCompatibility` [src/models/model_state_manifest.h:28]() checks if the model's state configuration is compatible with the dynamic batching engine. For example, paged KV caches require specific input/output names like `block_table`, `cumulative_sequence_lengths`, `past_sequence_lengths`, and `attention_metadata` [src/config.h:44-47]().

3.  **Session Validation**: `ModelStateManifest::ValidateSession` [src/models/model_state_manifest.h:29]() verifies that the actual ONNX model's inputs and outputs match the declared `state_groups`. This involves checking:
    *   Existence of all required input and output tensors for each layer in each state group.
    *   Compatibility of data types and shapes between corresponding past and present tensors [src/models/model_state_manifest.cpp:142-157]().
    *   Specific geometry requirements for paged KV caches (e.g., rank 4 tensors) [src/models/model_state_manifest.cpp:160-178]().

### Example `genai_config.json` for Paged KV Cache

The following snippet from a synthetic paged model demonstrates how `state_groups` are defined:

```json
{
  "model": {
    "decoder": {
      "inputs": {
        "input_ids": "input_ids",
        "block_table": "block_table",
        "cumulative_sequence_lengths": "cumulative_sequence_lengths",
        "past_sequence_lengths": "past_sequence_lengths",
        "attention_metadata": "attention_metadata",
        "past_key_names": "past_key_values.%d.key",
        "past_value_names": "past_key_values.%d.value"
      },
      "outputs": {
        "logits": "logits",
        "hidden_states": "hidden_states",
        "present_key_names": "present.%d.key",
        "present_value_names": "present.%d.value"
      },
      "state_groups": [
        {
          "kind": "paged_kv",
          "layer_ids": [
            1,
            4
          ]
        }
      ]
    }
  },
  "engine": {
    "dynamic_batching": {
      "block_size": 4,
      "num_blocks": 128,
      "max_batch_size": 8
    }
  }
}
```
This configuration indicates that layers 1 and 4 of the decoder use a paged KV cache. The `engine.dynamic_batching` section provides parameters for the paged attention mechanism, such as `block_size` and `num_blocks` [test/models/engine/synthetic-paged/genai_config.json:35-43](), [test/models/engine/synthetic-paged/genai_config.json:50-54]().

### Entity Relationship: ModelStateManifest
This diagram illustrates the role of `ModelStateManifest` in validating the model's state configuration against the ONNX session.

```mermaid
graph TD
    subgraph "Configuration & Model Definition"
        Config["genai_config.json"]
        DecoderConfig["Config::Model::Decoder"]
        StateGroup["Config::Model::Decoder::StateGroup"]
    end

    subgraph "Runtime & Validation"
        ModelStateManifest["Generators::ModelStateManifest"]
        ModelStateMetadata["Generators::ModelStateMetadata (abstract)"]
        SessionInfo["Generators::SessionInfo (implements ModelStateMetadata)"]
        OrtSession["OrtSession"]
    end

    Config --> DecoderConfig
    DecoderConfig --> StateGroup
    ModelStateManifest -- "Parses & Validates" --> DecoderConfig
    ModelStateManifest -- "Validates against" --> ModelStateMetadata
    SessionInfo -- "Provides metadata from" --> OrtSession
    ModelStateMetadata <|-- SessionInfo

    style Config fill:#f9f,stroke:#333,stroke-width:2px
    style DecoderConfig fill:#f9f,stroke:#333,stroke-width:2px
    style StateGroup fill:#f9f,stroke:#333,stroke-width:2px
    style ModelStateManifest fill:#bbf,stroke:#333,stroke-width:2px
    style ModelStateMetadata fill:#bbf,stroke:#333,stroke-width:2px
    style SessionInfo fill:#bbf,stroke:#333,stroke-width:2px
    style OrtSession fill:#ccf,stroke:#333,stroke-width:2px
```
**Sources:** [src/models/model_state_manifest.h:23-41](), [src/models/model_state_manifest.cpp:12-125](), [src/config.h:115-116](), [src/models/model.h:108-129]()

---

## Windowed KV Cache

The windowed KV cache is a specialized optimization for paged attention models, particularly useful for hardware with limited memory or static shape requirements. It allows certain layers to use a fixed-size "ring" buffer for their KV cache instead of a continuously growing one.

### Mechanism

-   **Sliding Window Layers**: In models with a `sliding_window` parameter (e.g., Qwen2), some attention layers are designated as "sliding attention" layers [test/python/builder/test_paged_windowed_kv_cache.py:73](). These layers only need to access KV states within a specific window size (e.g., the last 4096 tokens).
-   **Ring Buffer Allocation**: For these sliding attention layers, instead of allocating a KV cache that can grow up to the `context_length`, a smaller ring buffer of blocks is allocated. The size of this ring buffer is determined by the `window_size` and `block_size` [test/python/builder/test_paged_windowed_kv_cache.py:10-12]().
-   **Block Table Mapping**: The `block_table_windowed` input [src/config.h:45]() is used to map logical positions to physical cache slots within this ring buffer. Position `p` maps to slot `p mod (ring_blocks * block_size)` [test/python/builder/test_paged_windowed_kv_cache.py:10-12]().
-   **`num_blocks_windowed`**: The symbolic dimension `num_blocks_windowed` is used for the KV cache shape of these layers, indicating the reduced number of blocks required [test/python/builder/test_paged_windowed_kv_cache.py:166-182]().

### Configuration

The `genai_config.json` specifies whether a model uses a windowed KV cache and its parameters:

-   `model.decoder.sliding_window`: Defines the window size for sliding attention layers.
-   `model.decoder.state_groups`: The `paged_kv` state groups for sliding attention layers will implicitly use the windowed mechanism if configured.
-   `engine.dynamic_batching.block_size`: The size of each KV cache block.

### Builder Logic

The model builder (`src/python/py/models/builders/base.py`) handles the logic for enabling and configuring the windowed KV cache:

-   `Model.make_context_length_init`: Determines if the model has windowed paged layers based on `use_paged_attention` and `sliding_window` settings [test/python/builder/test_paged_windowed_kv_cache.py:68-97]().
-   `Model.is_windowed_paged_layer`: Identifies which specific layers are sliding attention layers and should use the windowed cache [test/python/builder/test_paged_windowed_kv_cache.py:101-134]().
-   `Model.make_key_value_cache_shape`: Adjusts the symbolic shape of the KV cache for windowed layers to use `num_blocks_windowed` [test/python/builder/test_paged_windowed_kv_cache.py:166-182]().

**Sources:** [test/python/builder/test_paged_windowed_kv_cache.py:1-184](), [src/config.h:45]()

---

# Page: Multi-Modal Processing

# Multi-Modal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/common.py](examples/python/common.py)
- [examples/python/nemotron_speech.py](examples/python/nemotron_speech.py)
- [src/models/decoder_only_pipeline.cpp](src/models/decoder_only_pipeline.cpp)
- [src/models/decoder_only_pipeline.h](src/models/decoder_only_pipeline.h)
- [src/models/multi_modal.cpp](src/models/multi_modal.cpp)
- [src/models/multi_modal.h](src/models/multi_modal.h)
- [src/models/nemotron_speech.cpp](src/models/nemotron_speech.cpp)
- [src/models/nemotron_speech.h](src/models/nemotron_speech.h)
- [src/models/parakeet.cpp](src/models/parakeet.cpp)
- [src/models/parakeet.h](src/models/parakeet.h)
- [src/models/qwen_vl_model.cpp](src/models/qwen_vl_model.cpp)
- [src/models/qwen_vl_model.h](src/models/qwen_vl_model.h)
- [src/models/qwen_vl_vision.cpp](src/models/qwen_vl_vision.cpp)
- [src/models/qwen_vl_vision.h](src/models/qwen_vl_vision.h)
- [test/cpp/audio_speech_validation_test.cpp](test/cpp/audio_speech_validation_test.cpp)
- [test/cpp/engine/dynamic_batching_config_tests.cpp](test/cpp/engine/dynamic_batching_config_tests.cpp)
- [test/cpp/model_tests.cpp](test/cpp/model_tests.cpp)
- [test/models/hf-internal-testing/tiny-qwen35-legacy-cuda/decoder.onnx](test/models/hf-internal-testing/tiny-qwen35-legacy-cuda/decoder.onnx)
- [test/models/hf-internal-testing/tiny-qwen35-legacy-cuda/genai_config.json](test/models/hf-internal-testing/tiny-qwen35-legacy-cuda/genai_config.json)
- [test/python/create/create_decoder_input_ids_test_models.py](test/python/create/create_decoder_input_ids_test_models.py)
- [test/python/models/test_decoder_state_input_ids.py](test/python/models/test_decoder_state_input_ids.py)

</details>



The multi-modal processing pipeline in ONNX Runtime GenAI enables models to consume non-textual inputs—such as images and audio—alongside text prompts. This is achieved through a specialized processing layer that converts raw signals into high-dimensional feature tensors compatible with the model's embedding space.

## MultiModalProcessor Pipeline

The `MultiModalProcessor` is the central interface for handling vision-language and audio-language tasks. It orchestrates the transformation of raw data (via `Images` or `Audios` objects) into `NamedTensors` that are then consumed by the `Generator`.

### Data Flow Overview

1.  **Input Loading**: Raw data is loaded into memory using `LoadImages` or `LoadAudios` [src/models/processor.cpp:9-52]().
2.  **Feature Extraction**: The processor uses `onnxruntime-extensions` (via `OrtxCreateProcessor` or `OrtxCreateSpeechFeatureExtractor`) to perform operations like resizing, normalization, or Mel-spectrogram extraction [src/models/phi_multimodal_processor.cpp:108-126]().
3.  **Prompt Expansion**: Special tokens in the text prompt (e.g., `<|image|>`, `<|audio|>`) are expanded into sequences of "soft tokens" that represent the spatial or temporal features of the input [src/models/gemma4_multimodal_processor.cpp:98-145]().
4.  **Tensor Mapping**: The resulting features and expanded `input_ids` are mapped to the specific input names required by the model's ONNX graph [src/models/phi_multimodal_processor.cpp:110-115]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level multi-modal concepts map to specific classes and functions in the codebase.

**Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Image/Audio Input"]
        B["Text Prompt"]
        C["Feature Extraction"]
    end

    subgraph "Code Entity Space"
        A --> D["Payload (struct)"]
        B --> D
        D --> E["MultiModalProcessor::Process()"]
        E --> F["ort_extensions::OrtxImagePreProcess"]
        E --> G["Generators::Tokenizer::Encode"]
        F --> H["NamedTensors (container)"]
        G --> H
        H --> I["Generator::SetInputs()"]
    end
```
Sources: [src/models/processor.h:40-70](), [src/models/phi_multimodal_processor.cpp:139-160](), [src/models/gemma_image_processor.cpp:90-118]()

---

## Image Processors

Vision-language models use specific image processors to handle different architectural requirements, such as spatial merging or special token padding.

### Supported Architectures

| Processor | Key Characteristics | Source |
| :--- | :--- | :--- |
| `PhiMultiModalProcessor` | Supports interleaved Vision and Speech; uses `<|endoftext10|>` and `<|endoftext11|>` for special tokens. | [src/models/phi_multimodal_processor.cpp:52-61]() |
| `GemmaImageProcessor` | Expands `boi_token` into 256 soft tokens; generates `token_type_ids` to distinguish vision embeddings. | [src/models/gemma_image_processor.cpp:16-19]() |
| `QwenImageProcessor` | Implements dynamic grid dimensions (THW); calculates image pad tokens based on `(t * h * w) / (merge_size^2)`. | [src/models/qwen2_5_vl_image_processor.cpp:77-85]() |
| `Mistral3ImageProcessor` | Specialized for Mistral vision architectures. | [src/models/mistral3_image_processor.h:11-15]() |

### Implementation Detail: Qwen2.5-VL Grid Processing
Qwen2.5-VL requires a complex mapping of image dimensions to tokens. The `ProcessImagePrompt` function replaces `<|vision_start|>` with a calculated number of `<|image_pad|>` tokens based on the `image_grid_thw` tensor [src/models/qwen2_5_vl_image_processor.cpp:115-152]().

The `Qwen2_5_VL_PipelineModel` [src/models/qwen_vl_model.h:16-19]() and `Qwen2_5_VL_PipelineState` [src/models/qwen_vl_model.h:21-24]() classes manage the execution of the Qwen vision pipeline. This pipeline consists of three ONNX sessions: `patch_embed_session_`, `vision_attn_session_`, and `patch_merger_session_` [src/models/qwen_vl_vision.h:29-31](). The `QwenVisionPipeline::Run` method orchestrates the execution of these sessions, handling input tensor creation, shape adjustments, and output buffering [src/models/qwen_vl_vision.cpp:83-137](). It also includes logic for window reordering based on `image_grid_thw` [src/models/qwen_vl_vision.cpp:88-99]().

The `Qwen2_5_VL_PipelineState::SetExtraInputs` method extracts `pixel_values` and `image_grid_thw` from the `extra_inputs` and passes them to the `QwenVisionPipeline::Run` method. It also handles type conversion of `pixel_values` to `float32` if necessary [src/models/qwen_vl_model.cpp:64-100](). After the vision pipeline runs, the resulting image features are stored in `image_features_buffer_` and wrapped in an `OrtValue` [src/models/qwen_vl_model.cpp:135-148](). The `OnStageComplete` method then injects these vision embeddings into the first stage of the decoder pipeline [src/models/qwen_vl_model.cpp:153-160]().

Sources: [src/models/qwen2_5_vl_image_processor.cpp:51-165](), [src/models/gemma_image_processor.cpp:13-77](), [src/models/qwen_vl_model.cpp:1-214](), [src/models/qwen_vl_vision.cpp:1-327](), [src/models/qwen_vl_model.h:1-30](), [src/models/qwen_vl_vision.h:1-37]()

---

## Audio and Speech Processing

The library supports both batch audio processing (e.g., Whisper) and low-latency streaming ASR (e.g., Nemotron).

### Whisper Processing
The `WhisperProcessor` uses `OrtxFeatureExtraction` to generate Mel-spectrogram features from raw audio buffers [src/models/whisper_processor.cpp:27-31](). It then pairs these features with encoded prompts or task tokens (like `<|startoftranscript|>`) [src/models/whisper_processor.cpp:41-50]().

### Nemotron Streaming ASR
Nemotron models utilize a Transducer-based architecture (RNNT) consisting of an Encoder, a Prediction Network (Decoder), and a Joiner.

**Nemotron Code-Space Architecture**
```mermaid
graph LR
    subgraph "NemotronSpeechModel"
        A["session_encoder_"]
        B["session_decoder_"]
        C["session_joiner_"]
    end

    subgraph "NemotronSpeechState"
        D["NemotronEncoderSubState"]
        E["NemotronPredictionSubState"]
        F["NemotronJoinerSubState"]
    end

    A --- D
    B --- E
    C --- F
    D --> G["NemotronEncoderCache"]
    E --> H["NemotronDecoderState"]
```
Sources: [src/models/nemotron_speech.h:96-112](), [src/models/nemotron_speech.h:195-216]()

The `NemotronSpeechModel` [src/models/nemotron_speech.h:128-145]() encapsulates the three ONNX sessions for the encoder, decoder, and joiner. It also holds the `NemotronConfig` [src/models/nemotron_speech.h:43-103]() which stores various model parameters and I/O names. The `NemotronSpeechModel::CreateState` method creates a `NemotronSpeechState` [src/models/nemotron_speech.h:218-221]() which manages the sub-states for each part of the RNNT model: `NemotronEncoderSubState` [src/models/nemotron_speech.h:147-184](), `NemotronPredictionSubState` [src/models/nemotron_speech.h:186-196](), and `NemotronJoinerSubState` [src/models/nemotron_speech.h:198-208]().

The `NemotronEncoderCache` [src/models/nemotron_speech.h:108-116]() and `NemotronDecoderState` [src/models/nemotron_speech.h:118-126]() structs manage the recurrent state for the encoder and decoder, respectively. These caches are initialized and reset by the `NemotronEncoderCache::Initialize` [src/models/nemotron_speech.cpp:130-151]() and `NemotronDecoderState::Initialize` [src/models/nemotron_speech.cpp:156-169]() methods.

The `StreamingProcessor` provides a high-level API for this, managing audio chunking and Voice Activity Detection (VAD) [examples/python/nemotron_speech.py:148-160]().

**Key Functions:**
*   `StreamingProcessor::process(chunk)`: Accepts a raw audio chunk and returns model inputs if enough audio has accumulated [examples/python/nemotron_speech.py:181-185]().
*   `StreamingProcessor::flush()`: Forces processing of remaining audio in the buffer [examples/python/nemotron_speech.py:190-193]().

Sources: [src/models/nemotron_speech.cpp:135-200](), [examples/python/nemotron_speech.py:133-195](), [src/models/nemotron_speech.h:1-271]()

---

## Multi-Modal Feature Management

The `MultiModalFeatures` and `Embeddings` classes manage the lifecycle of tensors as they move between different model components (e.g., from a Vision Encoder to a Language Decoder).

### Feature Buffering and Reuse
To optimize memory, the system uses a "buffer reuse" pattern. If a pipeline contains an `EmbeddingModel` followed by a `TextModel`, the output buffer of the former is directly linked to the input of the latter [src/models/embeddings.cpp:28-45]().

*   `ReuseEmbeddingsBuffer`: Shares an `OrtValue` pointer between an input and an output slot [src/models/embeddings.cpp:58-66]().
*   `MultiModalFeatures::Update`: Handles scenarios where image/audio features are only present during the prompt phase and must be cleared for subsequent token generation steps [src/models/multi_modal_features.cpp:61-69]().

### Memory Placement
The `DeviceFor` utility ensures that feature tensors are placed on the correct hardware device (CPU vs. GPU). If an Execution Provider (EP) places an output on the CPU, the system uses a `DeviceInterface` to wrap and manage that memory before passing it to the next session [src/models/nemotron_speech.cpp:21-24]().

Sources: [src/models/embeddings.cpp:10-66](), [src/models/multi_modal_features.cpp:9-44](), [src/models/multi_modal_features.cpp:71-79](), [src/models/nemotron_speech.cpp:17-25]()

---

# Page: Engine and Batch Scheduling

# Engine and Batch Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engine_c_api_spec.md](docs/engine_c_api_spec.md)
- [docs/paged_attention_engine.md](docs/paged_attention_engine.md)
- [src/engine/admission.h](src/engine/admission.h)
- [src/engine/block.cpp](src/engine/block.cpp)
- [src/engine/block.h](src/engine/block.h)
- [src/engine/cache_manager.cpp](src/engine/cache_manager.cpp)
- [src/engine/cache_manager.h](src/engine/cache_manager.h)
- [src/engine/decoders/decoder.h](src/engine/decoders/decoder.h)
- [src/engine/decoders/hybrid_decoder_io.h](src/engine/decoders/hybrid_decoder_io.h)
- [src/engine/decoders/simple_decoder.cpp](src/engine/decoders/simple_decoder.cpp)
- [src/engine/decoders/simple_decoder.h](src/engine/decoders/simple_decoder.h)
- [src/engine/decoders/varlen_decoder_io.cpp](src/engine/decoders/varlen_decoder_io.cpp)
- [src/engine/decoders/varlen_decoder_io.h](src/engine/decoders/varlen_decoder_io.h)
- [src/engine/engine.cpp](src/engine/engine.cpp)
- [src/engine/engine.h](src/engine/engine.h)
- [src/engine/engine_invariants.cpp](src/engine/engine_invariants.cpp)
- [src/engine/engine_invariants.h](src/engine/engine_invariants.h)
- [src/engine/fixed_state_pool.cpp](src/engine/fixed_state_pool.cpp)
- [src/engine/fixed_state_pool.h](src/engine/fixed_state_pool.h)
- [src/engine/model_executor.cpp](src/engine/model_executor.cpp)
- [src/engine/model_executor.h](src/engine/model_executor.h)
- [src/engine/paged_cache_reservation.cpp](src/engine/paged_cache_reservation.cpp)
- [src/engine/paged_cache_reservation.h](src/engine/paged_cache_reservation.h)
- [src/engine/paged_key_value_cache.cpp](src/engine/paged_key_value_cache.cpp)
- [src/engine/paged_key_value_cache.h](src/engine/paged_key_value_cache.h)
- [src/engine/request.cpp](src/engine/request.cpp)
- [src/engine/request.h](src/engine/request.h)
- [src/engine/scheduled_requests.cpp](src/engine/scheduled_requests.cpp)
- [src/engine/scheduled_requests.h](src/engine/scheduled_requests.h)
- [src/engine/scheduler.cpp](src/engine/scheduler.cpp)
- [src/engine/scheduler.h](src/engine/scheduler.h)
- [src/engine/step_plan.h](src/engine/step_plan.h)
- [src/ep/cuda/interface.cpp](src/ep/cuda/interface.cpp)
- [test/cpp/engine/block_pool_tests.cpp](test/cpp/engine/block_pool_tests.cpp)
- [test/cpp/engine/engine_invariants_tests.cpp](test/cpp/engine/engine_invariants_tests.cpp)
- [test/cpp/engine/engine_run_tests.cpp](test/cpp/engine/engine_run_tests.cpp)
- [test/cpp/engine/engine_test_doubles.h](test/cpp/engine/engine_test_doubles.h)
- [test/cpp/engine/fixed_state_pool_tests.cpp](test/cpp/engine/fixed_state_pool_tests.cpp)
- [test/cpp/engine/paged_cache_reservation_tests.cpp](test/cpp/engine/paged_cache_reservation_tests.cpp)
- [test/cpp/engine/request_lifecycle_tests.cpp](test/cpp/engine/request_lifecycle_tests.cpp)
- [test/cpp/engine/scheduler_contract_tests.cpp](test/cpp/engine/scheduler_contract_tests.cpp)

</details>



The **Engine** subsystem in ONNX Runtime GenAI provides the infrastructure for high-performance, server-side concurrent request handling. It orchestrates the lifecycle of multiple requests through dynamic batching, paged Key-Value (KV) cache management, and optimized model execution.

## 1. Architecture Overview

The `Engine` can use either static batching or dynamic batching. This document focuses on the dynamic path, which provides continuous batching and uses the paged KV cache [docs/paged_attention_engine.md:9-10](). The dynamic path manages paged KV decoder state together with per-request search and sampler state. When the decoder manifest also declares `fixed_conv` or `fixed_recurrent` state groups, `PagedCacheManager` owns a `FixedStatePool` and reserves, stages, and commits its per-request slots inside the same transaction as the paged blocks [docs/paged_attention_engine.md:11-15]().

### Key Components

| Responsibility | Main files |
| :--- | :--- |
| Top-level orchestration and transaction handling | `engine.h`, `engine.cpp` |
| Request lifecycle and per-request search state | `request.h`, `request.cpp` |
| Batch planning and request admission | `scheduler.h`, `scheduler.cpp`, `decode_first_scheduler_policy.*` |
| KV-cache capacity planning and ownership | `cache_manager.h`, `cache_manager.cpp`, `paged_key_value_cache.h`, `paged_key_value_cache.cpp` |
| Speculative cache reservation | `paged_cache_reservation.h`, `paged_cache_reservation.cpp` |
| Fixed recurrent and convolutional state slots | `fixed_state_pool.h`, `fixed_state_pool.cpp` |
| Packed model inputs and logits selection | `decoders/varlen_decoder_io.h`, `decoders/varlen_decoder_io.cpp` |
| Model execution boundary | `model_executor.h`, `model_executor.cpp`, `decoders/simple_decoder.cpp` |
| Batched token sampling | `scheduled_requests.h`, `scheduled_requests.cpp` |
| Planned work and transaction outcomes | `step_plan.h` |
| State consistency checks | `engine_invariants.h`, `engine_invariants.cpp` |

**Sources:** [docs/paged_attention_engine.md:34-49]()

### System Data Flow

The following diagram illustrates the flow from a user request to the internal code entities.

**Request Lifecycle and Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        User["User Request (Prompt)"]
    end

    subgraph "Engine Subsystem (Code Entity Space)"
        OgaEngine["OgaEngine (C-API)"]
        EngineClass["Generators::Engine (src/engine/engine.h)"]
        OgaRequest["OgaRequest (C-API)"]
        RequestClass["Generators::Request (src/engine/request.h)"]
        
        Scheduler["Generators::Scheduler (src/engine/scheduler.h)"]
        CacheMgr["Generators::CacheManager (src/engine/cache_manager.h)"]
        ModelExec["Generators::ModelExecutor (src/engine/model_executor.h)"]
        Model["Generators::Model"]
    end

    User -->|"OgaEngineCreateRequest"| OgaEngine
    OgaEngine -->|"Creates"| EngineClass
    EngineClass -->|"Creates"| RequestClass
    RequestClass -->|"BeginTurn()"| EngineClass
    EngineClass -->|"Run()"| Scheduler
    Scheduler -->|"Plans Batch"| CacheMgr
    CacheMgr -->|"Reserves KV Blocks"| ModelExec
    ModelExec -->|"Executes Model"| Model
    Model -->|"Returns Logits"| ModelExec
    ModelExec -->|"Samples Tokens"| EngineClass
    EngineClass -->|"Publishes Events"| User
```
**Sources:** [src/engine/engine.h:148-151](), [src/engine/request.h:156-157](), [src/engine/engine.h:164-164](), [docs/paged_attention_engine.md:60-80]()

## 2. Request Management

The `Request` class (`src/engine/request.h`) encapsulates all information necessary for a single generation sequence. This includes input tokens, generated tokens, and specific search parameters (e.g., `max_length`, `top_p`). Each `Request` is bound to a `Model` and a session token limit [src/engine/request.h:134-138]().

### Request Lifecycle

A `Request` progresses through several states:
- **Unassigned**: Initial state, awaiting its first turn [src/engine/request.cpp:153-153]().
- **Queued**: The request has been submitted and is waiting to be scheduled.
- **Active**: The request is part of the current batch being processed.
- **Completed**: The request has finished generation (e.g., reached `max_length`, generated an EOS token, or matched a stop string).
- **Canceled**: The request was explicitly canceled.

The `Engine` strongly retains the `Request` until cleanup runs at the next serialized Engine boundary [docs/paged_attention_engine.md:30-32]().

### Request Options and Turn Options

- `RequestOptions` (`src/engine/request.h:35-39`): Defines session-level parameters, primarily `max_session_tokens`, which is the total tokens (prompt + generated) the request may ever reach.
- `TurnOptions` (`src/engine/request.h:43-71`): Defines per-turn generation policy, including `max_generated_tokens`, `min_generated_tokens`, sampling parameters (`do_sample`, `temperature`, `top_p`, `top_k`), `repetition_penalty`, `no_repeat_ngram_size`, `seed`, and `stop_strings`. These options are not sticky; unset fields mean "use the model-configured default for this turn" [src/engine/request.h:44-46]().

### Request/Turn/Step Lifecycle for Continuous Batching

The `Engine` operates on a transactional step model. A single dynamic engine step involves:
1. **Drain pending Engine events**: Up to caller capacity.
2. **Plan a runnable batch**: `Scheduler` determines which requests can make progress.
3. **Reserve state**: `CacheManager` reserves paged and fixed decoder state.
4. **Preflight event publication bookkeeping**.
5. **Checkpoint request and sampler state**.
6. **Pack request tokens**: Into one variable-length model input.
7. **Run the ONNX decoder once**.
8. **Sample and stage one result per request**.
9. **Commit search state, cache state, and request bookkeeping**.
10. **Write committed events**: Up to caller capacity and retain overflow.

This step is transactional before publication. Planning, reservation, execution, and fixed-state preparation do not change committed state; recoverable failure restores request/search state and releases all reservations [docs/paged_attention_engine.md:60-80]().

## 3. Scheduler and Dynamic Batching

The `Scheduler` (`src/engine/scheduler.h`) is responsible for continuous batching. It builds a new batch from requests that can make progress at that moment, rather than creating one fixed batch and running it until every sequence is finished [docs/paged_attention_engine.md:51-53]().

### Dynamic Batching Selection

Dynamic batching is enabled when `model->config_->engine.dynamic_batching` is present [docs/paged_attention_engine.md:97-97](). In this case:
- `CacheManager::Create()` returns `PagedCacheManager`.
- `PagedCacheManager::SupportsDynamicBatching()` returns `true`.
- `Scheduler::Create()` returns `DynamicBatchScheduler`.
- `SimpleDecoder` uses `VarlenDecoderIO`.
- `Engine::Run(output)` calls `RunDynamic()` when no retained events exist.

Dynamic batching limits scheduled rows with `max_batch_size` and limits the total query tokens in one model run with `max_scheduled_tokens` [docs/paged_attention_engine.md:99-107]().

### `DynamicBatchScheduler`

The `DynamicBatchScheduler` (`src/engine/scheduler.cpp:140-141`) manages the pool of requests and interacts with the `CacheManager` to plan and reserve resources for each step. It throws a `std::logic_error` if `Schedule()` is called directly, as dynamic batching requires transactional step planning [src/engine/scheduler.cpp:166-168]().

### `StaticBatchScheduler`

For models not configured with dynamic batching, the `StaticBatchScheduler` (`src/engine/scheduler.cpp:46-47`) is used. This scheduler allocates and advances a batch as a unit and does not use the transactional flow of dynamic batching [docs/paged_attention_engine.md:109-110](). It rejects models with `search.chunk_size` as it cannot resume a half-written prompt [src/engine/scheduler.cpp:50-58]().

## 4. Paged KV Cache and CacheManager

The paged KV cache makes continuous batching practical. A request does not need one large contiguous cache allocation sized for its maximum sequence length. Instead, it owns a block table that points to smaller physical KV-cache blocks. Blocks are added as the sequence grows and returned to the pool when the request leaves the engine [docs/paged_attention_engine.md:55-58]().

### `CacheManager`

The `CacheManager` (`src/engine/cache_manager.h`) is an abstract interface for managing KV cache resources.
- `CacheManager::Create()`: Factory method to create either a `PagedCacheManager` or `StaticCacheManager` based on model configuration [src/engine/cache_manager.h:56-58]().
- `SupportsDynamicBatching()`: Indicates if the manager supports dynamic batching [src/engine/cache_manager.h:81-81]().
- `MaxBatchSize()`: Returns the maximum batch size supported [src/engine/cache_manager.h:83-83]().
- `BlockTableColumns()`: Returns the number of columns in the block table the model will see this step [src/engine/cache_manager.h:91-94]().
- `MaxQueryTokensPerRequest()`: Maximum query tokens one request can contribute to a step [src/engine/cache_manager.h:96-98]().
- `MaxDraftTokensPerStep()`: Speculative draft tokens one request may attach to a decode step [src/engine/cache_manager.h:100-103]().
- `PlanStepResources()`: Selects active and pending requests whose immediate cache growth fits the current step [src/engine/cache_manager.h:115-117]().
- `ReserveStep()`: Creates a `CacheStepReservation` for the planned step [src/engine/cache_manager.h:123-125]().

### `PagedKeyValueCache`

The `PagedKeyValueCache` (`src/engine/paged_key_value_cache.h`) manages a paged key-value cache for models that use the PagedAttention operator.
- **Block Allocation**: The cache is divided into blocks, each containing a fixed number of slots. Each slot holds the key and value vectors for a single token across all attention heads [src/engine/paged_key_value_cache.h:60-63]().
- **Memory Management**: Blocks are allocated on a device and shared across multiple requests. It supports adding/removing requests and appending tokens [src/engine/paged_key_value_cache.h:64-83]().
- **Block Tables**: Provides methods to retrieve the block tables for requests, which map logical sequence positions to physical block IDs [src/engine/paged_key_value_cache.h:101-124]().
- **Windowed Layers**: Supports windowed KV cache layers where the cache is a ring sized to the sliding window [src/engine/paged_key_value_cache.cpp:73-98]().

### `CacheStepReservation`

The `CacheStepReservation` (`src/engine/cache_manager.h:17-41`) is an abstract interface for reserving cache resources for a single step.
- `CompositeCacheStepReservation` (`src/engine/cache_manager.cpp:29-164`): A concrete implementation that handles reservations for both paged KV cache and fixed state pools. It plans and reserves both up front, validates them, stages fallible fixed device work, and then publishes both at an infallible boundary [src/engine/cache_manager.cpp:18-26]().

### Block Pool and Reservations

The `PagedCacheReservation` (`src/engine/paged_cache_reservation.h`) manages the reservation of blocks from the `BlockPool` (`src/engine/block.h`). It ensures that enough blocks are available for new requests or for existing requests to grow their sequences.

The `FixedStatePool` (`src/engine/fixed_state_pool.h`) manages fixed recurrent and convolutional state slots for models that declare `fixed_conv` or `fixed_recurrent` state groups [docs/paged_attention_engine.md:11-15]().

## 5. Model Execution Lifecycle

The `ModelExecutor` (`src/engine/model_executor.h`) manages the interaction with the underlying `Model` and `State` objects. Each "Step" in the Engine represents one iteration of the generation loop across the entire batch.

### Decoder IO Variants

The `VarlenDecoderIO` (`src/engine/decoders/varlen_decoder_io.h`) is used by `SimpleDecoder` when dynamic batching is enabled [docs/paged_attention_engine.md:102-102](). It handles packing request tokens into a single variable-length model input.
- `GetAttentionMetadataForPlan()`: Computes attention metadata (e.g., `max_query_len_bound`, `max_kv_len_bound`) for the current step plan [src/engine/decoders/varlen_decoder_io.cpp:65-76]().
- `PackAttentionMetadata()`: Packs the attention metadata into an array for model input [src/engine/decoders/varlen_decoder_io.cpp:123-128]().
- `VarlenGraphBuffers`: Manages buffers for input IDs, cumulative sequence lengths, past sequence lengths, and logits for graph capture [src/engine/decoders/varlen_decoder_io.cpp:131-158]().

### The Step Process

The `Engine::Run()` method orchestrates the dynamic batching process [src/engine/engine.h:164-164]().

```mermaid
sequenceDiagram
    participant E as Engine (src/engine/engine.cpp)
    participant S as Scheduler (src/engine/scheduler.cpp)
    participant CM as CacheManager (src/engine/cache_manager.cpp)
    participant ME as ModelExecutor (src/engine/model_executor.cpp)
    participant SR as ScheduledRequests (src/engine/scheduled_requests.cpp)
    participant M as Model (src/models/model.h)
    participant VDI as VarlenDecoderIO (src/engine/decoders/varlen_decoder_io.cpp)

    E->>E: RunDynamic()
    E->>S: PlanStep(step_plan)
    S->>CM: PlanStepResources(step_plan)
    CM-->>S: StepPlanningResult
    S->>CM: ReserveStep(step_plan)
    CM-->>S: CacheStepReservation
    S->>E: StepPlan
    E->>ME: Execute(step_plan, cache_reservation)
    ME->>VDI: PrepareInputs(step_plan, cache_reservation)
    VDI->>M: GetInputTensor(name)
    M-->>VDI: Input Tensors
    VDI->>ME: Packed Inputs
    ME->>M: Run(packed_inputs)
    M-->>ME: Logits
    ME->>SR: GenerateNextTokens(logits)
    SR->>SR: ResolveSampleArgs()
    SR->>SR: TryDeviceArgmaxPerRow() / TryDeviceTopKScoresPerRow()
    SR->>SR: BuildTargetSelection()
    SR->>SR: SampleToken()
    SR-->>ME: Sampled Tokens
    ME->>CM: Commit(cache_reservation)
    CM->>CM: ValidateCommit()
    CM->>CM: PrepareCommit()
    CM->>CM: CommitValidated()
    ME->>E: StepResults
    E->>E: PublishEvents()
```
**Sources:**
- `Engine::RunDynamic()`: [src/engine/engine.cpp:1030-1030]()
- `Scheduler::PlanStep()`: [src/engine/scheduler.h:40-40]()
- `CacheManager::PlanStepResources()`: [src/engine/cache_manager.h:115-117]()
- `CacheManager::ReserveStep()`: [src/engine/cache_manager.h:123-125]()
- `ModelExecutor::Execute()`: [src/engine/model_executor.h:30-30]()
- `VarlenDecoderIO::PrepareInputs()`: [src/engine/decoders/varlen_decoder_io.h:141]()
- `Model::Run()`: [src/models/model.h:161-161]()
- `ScheduledRequests::GenerateNextTokens()`: [src/engine/scheduled_requests.h:30-30]()
- `ScheduledRequests::ResolveSampleArgs()`: [src/engine/scheduled_requests.cpp:20-32]()
- `ScheduledRequests::TryDeviceArgmaxPerRow()`: [src/engine/scheduled_requests.cpp:39-55]()
- `ScheduledRequests::TryDeviceTopKScoresPerRow()`: [src/engine/scheduled_requests.cpp:65-86]()
- `ScheduledRequests::BuildTargetSelection()`: [src/engine/scheduled_requests.cpp:89-137]()
- `CacheStepReservation::Commit()`: [src/engine/cache_manager.h:38-38]()
- `CacheStepReservation::ValidateCommit()`: [src/engine/cache_manager.h:37-37]()
- `CacheStepReservation::PrepareCommit()`: [src/engine/cache_manager.h:37-37]()
- `CompositeCacheStepReservation::CommitValidated()`: [src/engine/cache_manager.cpp:154-154]()

## 6. C API Integration

The Engine and Request are exposed via opaque handles in the C API to facilitate integration with other languages (Python, C#, Java).

| C-API Entity | Internal Class | Description |
| :--- | :--- | :--- |
| `OgaEngine` | `Generators::Engine` | Manages the background execution and request queue. |
| `OgaRequest` | `Generators::Request` | Opaque handle to a single generation task. |

**Code Bridge Example:**
In `src/ort_genai_c.cpp`, the types are mapped as follows:
- `struct OgaEngine : Generators::Engine, OgaAbstract {};` [src/ort_genai_c.cpp:75-75]()
- `struct OgaRequest : Generators::Request, OgaAbstract {};` [src/ort_genai_c.cpp:76-76]()

**Sources:** [src/ort_genai_c.cpp:75-76](), [src/ort_genai_c.h:80-81]()

---

# Page: Decoding Strategies and Speculative Decoding

# Decoding Strategies and Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SpeculativeDecoding.md](docs/SpeculativeDecoding.md)
- [docs/SpeculativeDecodingArchitecture.md](docs/SpeculativeDecodingArchitecture.md)
- [docs/speculative_decoding.md](docs/speculative_decoding.md)
- [examples/python/qwen-3.6-mtp.md](examples/python/qwen-3.6-mtp.md)
- [src/dflash2_drafter.cpp](src/dflash2_drafter.cpp)
- [src/dflash2_drafter.h](src/dflash2_drafter.h)
- [src/python/py/models/builders/block_drafter.py](src/python/py/models/builders/block_drafter.py)
- [src/python/py/models/builders/dflash2.py](src/python/py/models/builders/dflash2.py)
- [src/python/py/models/builders/dspark.py](src/python/py/models/builders/dspark.py)
- [src/python/py/models/loaders/qwen.py](src/python/py/models/loaders/qwen.py)
- [test/cpp/dflash2_config_test.cpp](test/cpp/dflash2_config_test.cpp)
- [test/cpp/engine/paged_key_value_cache_tests.cpp](test/cpp/engine/paged_key_value_cache_tests.cpp)
- [test/cpp/engine/stop_string_engine_tests.cpp](test/cpp/engine/stop_string_engine_tests.cpp)
- [test/python/builder/test_qwen_dflash2_export.py](test/python/builder/test_qwen_dflash2_export.py)
- [test/python/builder/test_qwen_dspark_export.py](test/python/builder/test_qwen_dspark_export.py)
- [test/python/builder/test_qwen_mtp_head_quant.py](test/python/builder/test_qwen_mtp_head_quant.py)
- [test/python/builder/test_qwen_vl.py](test/python/builder/test_qwen_vl.py)

</details>



This page details the various decoding strategies implemented in ONNX Runtime GenAI, with a particular focus on speculative decoding techniques. It covers the abstraction of decoding strategies, the specifics of speculative sampling and statistics, Multi-Token Prediction (MTP) self-speculation, and the DFlash2/DSpark drafters.

## Decoding Strategy Abstraction

The core of token generation in ONNX Runtime GenAI is managed by `DecodingStrategy` [src/decoding/decoding_strategy.h](). This abstraction allows for different methods of generating the next token(s) while maintaining a consistent interface for the `Generator` [src/generator/generators.h]() class.

The `MakeDecodingStrategy` function [docs/speculative_decoding.md:82-84]() in `src/decoding/decoding_strategy.cpp` selects the appropriate strategy based on the model configuration:
*   `TransducerDecodingStrategy`: Used for transducer models.
*   `BaseSpeculativeStrategy`: Employed when `config.model.draft` is present, indicating a draft model for speculative decoding.
*   `StandardDecodingStrategy`: The default strategy for standard autoregressive decoding.

The `DecodingStrategy` interface provides methods such as `Step`, `Reset`, `GetStats`, `PrepareForAppend`, `TryGetExternalLogits`, and `PrepareForSetLogits`. The `Generator::GenerateNextToken` method calls `Step` once per user-visible token, making the underlying decoding strategy transparent to the caller [docs/speculative_decoding.md:90-92]().

Sources:
*   [src/decoding/decoding_strategy.h]()
*   [src/decoding/decoding_strategy.cpp]()
*   [src/generator/generators.h]()
*   [docs/speculative_decoding.md]()

## Speculative Decoding Overview

Speculative decoding is a technique to accelerate autoregressive inference by proposing multiple tokens at once and verifying them with the main model. This amortizes the cost of a full model pass over several tokens.

The process involves three main steps [docs/speculative_decoding.md:25-30]():
1.  **Draft**: A cheaper mechanism (e.g., a smaller draft model or n-gram lookup) proposes `K` candidate tokens.
2.  **Verify**: The main ("target") model runs a single forward pass over the prompt concatenated with the proposed tokens. This yields `K+1` logit rows.
3.  **Accept**: The longest prefix of proposed tokens that the target model agrees with is accepted. Additionally, one "bonus" token from the last accepted row is also accepted.

If `a` drafts are accepted, the round emits `a + 1` tokens for the cost of roughly one target model forward pass [docs/speculative_decoding.md:31-32](). The correctness of the output sequence is guaranteed by the verification process, not by the quality of the draft, which only impacts speed.

### Acceptance Rules

Speculative decoding supports both greedy and sampling acceptance rules [docs/speculative_decoding.md:53-76]():

*   **Greedy**: If `do_sample=false` or `temperature == 0`, a draft token `d_i` is accepted if `d_i == argmax(p_i)`, where `p_i` are the target model's logits for that position.
*   **Sampling**: If `do_sample=true` and `temperature > 0`, the Leviathan/Chen rejection test is used. A draft `d_i` is accepted with probability `min(1, p_target(d_i) / p_draft(d_i))`. If a rejection occurs at position `a`, a new token is drawn from the normalized residual distribution `max(0, p_a(x) - q_a(x))`. If all drafts are accepted, a bonus token is drawn from `p_K`. Both `p_i` and `q_i` are truncated distributions (applying `top_k`, `top_p`, `temperature`).

### Shared Building Blocks

Several components are shared across different speculative decoding implementations [docs/speculative_decoding.md:40-51]():

| Component                 | File                                     | Role                                                                                             |
| :------------------------ | :--------------------------------------- | :----------------------------------------------------------------------------------------------- |
| `SampledCategorical`      | [src/sampling_distribution.h]()          | Represents a sparse truncated distribution (kept IDs + renormalized probabilities).              |
| `ComputeSampledCategorical` | [src/sampling_distribution.h]()          | Builds the top-k / top-p / temperature truncated distribution.                                   |
| `FindNucleus`             | [src/sampling_distribution.h]()          | Adaptive partial-sort nucleus search with a log-space tail bound.                                |
| `LogitsPenaltyProcessor`  | [src/sampling_distribution.h]()          | Applies min-length, repetition penalty, and no-repeat-ngram to logits.                           |
| `ComputeAcceptProb`       | [src/decoding/speculative_sampling.h]()  | Calculates `min(1, p_target / p_draft)`.                                                         |
| `GetSparseTokenProbability` | [src/decoding/speculative_sampling.h]()  | O(K) probability lookup in a sparse distribution.                                                |
| `SampleSparseToken`       | [src/decoding/speculative_sampling.h]()  | Draws from a sparse categorical distribution.                                                    |
| `SampleCorrectionToken`   | [src/decoding/speculative_sampling.h]()  | Draws from the normalized residual `max(0, p - q)`.                                              |
| `ComputeTargetTokenSelection` | [src/decoding/speculative_sampling.h]()  | Handles penalties and greedy argmax or truncated sampling for a target row.                      |
| `SpeculativeStats`        | [src/decoding/speculative_stats.h]()     | Collects counters, timings, and derived rates for speculative decoding.                          |

Sources:
*   [docs/speculative_decoding.md]()
*   [src/sampling_distribution.h]()
*   [src/decoding/speculative_sampling.h]()
*   [src/decoding/speculative_stats.h]()

## Draft-Model Speculative Decoding

This method uses a separate, smaller ONNX model (the "draft model") to propose tokens, which are then verified by the main ("target") model.

### Configuration

Draft-model speculative decoding is enabled by adding a `model.draft` section to `genai_config.json` [docs/speculative_decoding.md:101-106](). This section has the same fields as the main `decoder` configuration, including `filename`, `session_options`, `run_options`, and input/output specifications. The `speculative.max_draft_tokens` parameter sets the maximum number of tokens `K` the draft model will propose in a single step.

```json
{
  "model": {
    "decoder": { "filename": "model.onnx", "...": "..." },
    "draft":   { "filename": "draft.onnx", "...": "..." }
  },
  "speculative": { "max_draft_tokens": 4 }
}
```

### Round Structure

The `SpeculativeDecodingStrategy` [src/decoding/speculative_decoding_strategy.h]() manages the state machine for a speculative decoding round. It relies on two virtual methods implemented by `BaseSpeculativeStrategy` [docs/speculative_decoding.md:117-123]():
*   `Proposal Propose(Generator&, int K, int seed_length)`: Runs the draft model `K` times, applies penalties, and returns the proposed tokens and their sparse probabilities (in sampling mode).
*   `void Advance(Generator&, const Proposal&, int n_direct, int32_t final_token, int seed_length)`: Synchronizes the draft model's KV cache with the actually committed tokens.

The `Step` method orchestrates the round [docs/speculative_decoding.md:127-134]():
*   If the round is idle, `RunRound()` is called, which performs the `Propose` -> target `verify` -> `accept` sequence and buffers the accepted tokens.
*   Otherwise, `DrainOne()` emits one buffered token.

The `RoundState::Phase` transitions through `kIdle -> kDraining -> kFinalizing -> kIdle`, with `kReconcilePending` for interrupted rounds.

Sources:
*   [docs/speculative_decoding.md]()
*   [src/decoding/speculative_decoding_strategy.h]()
*   [src/config.h]()

## N-gram Lookup Decoding

N-gram decoding is another speculative strategy that does not require a separate draft model. Instead, it proposes tokens based on repeated patterns in the committed history. This is particularly effective for repetitive or structured text.

This strategy is chosen when `speculative.ngram_size` is configured in `GeneratorParams` [docs/SpeculativeDecoding.md:83-91](). Key options include:
*   `ngram_size`: The size of the n-gram to look up.
*   `max_draft_tokens`: Maximum number of tokens to propose.
*   `ngram_chained_lookup`: If true, allows chaining multiple n-gram matches.
*   `min_adaptive_k`: Minimum adaptive proposal width.
*   `cooldown`: Controls cooldown behavior after rejections.

Sources:
*   [docs/SpeculativeDecoding.md]()

## Multi-Token Prediction (MTP) Self-Speculation

MTP self-speculative decoding is a specialized form of speculative decoding where the main model itself generates the draft tokens. This is achieved by exporting an additional decoder layer alongside the main model, which drafts from the main model's own last hidden state [docs/speculative_decoding.md:9-11]().

### Qwen3.6 MTP Implementation

For Qwen3.6 models, the MTP head is integrated into the model builder. The `QwenMTPModel` [src/python/py/models/loaders/qwen.py:14-130]() class handles loading the MTP head weights, either from ModelOpt checkpoints or safetensors.

The MTP head is typically a single decoder layer (`Qwen3_5MoeDecoderLayer` or `Qwen3_5DecoderLayer`) [src/python/py/models/loaders/qwen.py:95-101]() that takes the main model's hidden states as input and produces draft tokens.

The `test_qwen_mtp_head_quant.py` [test/python/builder/test_qwen_mtp_head_quant.py]() tests demonstrate how the MTP model's quantization can be resolved independently from the main model. The `make_mtp_init` method in the Qwen builders [test/python/builder/test_qwen_mtp_head_quant.py:103]() ensures that `include_hidden_states` is set to `True` for the main decoder when an MTP head is declared, allowing the main model to output the necessary hidden states for the MTP head.

```mermaid
graph TD
    A[Qwen3.6 Model Builder] --> B{MTP Head Declared?};
    B -- Yes --> C[Main Decoder Configuration];
    C --> D{Set "include_hidden_states": true};
    B -- No --> E[Main Decoder Configuration (no hidden states)];
    C --> F[MTP Head Configuration];
    F --> G[Load MTP Head Weights];
    G --> H[MTP Head ONNX Model];
    D --> I[Main Decoder ONNX Model (with hidden states output)];
    I & H --> J[Combined Model for MTP Self-Speculation];
```
**Diagram: Qwen3.6 MTP Model Building Process**

Sources:
*   [docs/speculative_decoding.md]()
*   [src/python/py/models/loaders/qwen.py]()
*   [test/python/builder/test_qwen_mtp_head_quant.py]()

## DFlash2 and DSpark Drafters

DFlash2 and DSpark are specific implementations of block drafters, which are specialized draft models designed to predict a block of tokens in a single pass. They are configured via `model.dflash2` or `model.dspark` in `genai_config.json`.

### DFlash2 Drafter

The `DFlash2Builder` [src/python/py/models/builders/dflash2.py:46]() class is responsible for building the DFlash2 ONNX model. DFlash2 is a block drafter that predicts a block of tokens and keeps the top `selector_top_k` candidates at each position. A low-rank selector scores edges between consecutive positions to trace a coherent path through the lattice [src/python/py/models/builders/dflash2.py:8-11]().

Key characteristics of DFlash2 [src/python/py/models/builders/dflash2.py:15-30]():
*   **Cross-attention over target hidden states**: The draft layers do not run over the context directly. Instead, context K/V is projected from the target-derived auxiliary hidden states.
*   **Non-causal attention**: The query block attends to itself bidirectionally.
*   **Two-tap dynamic grouped convolutions**: Around attention and the MLP, with coefficients predicted per token and resetting at each block boundary.

The drafter checkpoint does not include embedding or LM head; these are taken from the target model and folded back using `share_external_initializers` [src/python/py/models/builders/dflash2.py:28-31]().

The `Dflash2Model` [src/dflash2_drafter.h:38]() struct hosts a DFlash2 session. It borrows `Model` for session options, shared initializers, and device interfaces but does not produce a `State`. The `CreateDflash2Config` function [src/dflash2_drafter.h:48]() validates the configuration for a DFlash2 drafter.

The `Dflash2Drafter` [src/dflash2_drafter.h:70]() struct runs the block drafter for one engine step. It ingests the target's auxiliary hidden states, converts them into K/V pairs for its own paged cache, and performs attention over a block of `block_size` query rows.

```mermaid
graph TD
    A[Target Model] --> B{Auxiliary Hidden States};
    B --> C[DFlash2 Drafter];
    C --> D[Paged KV Cache];
    D --> E[Attention Mechanism];
    E --> F[Draft Candidates & Scores];
    F --> G[Host-side Lattice Walk];
    G --> H[Proposed Tokens];
    H --> I[Target Model (Verification)];
    I --> J[Accepted Tokens];
```
**Diagram: DFlash2 Drafter Data Flow**

Sources:
*   [src/python/py/models/builders/dflash2.py]()
*   [src/dflash2_drafter.h]()
*   [src/dflash2_drafter.cpp]()
*   [test/cpp/dflash2_config_test.cpp]()
*   [test/python/builder/test_qwen_dflash2_export.py]()

### DSpark Drafter

DSpark is another block drafter, similar to DFlash2, but with some differences in its prediction mechanism. While DFlash2 uses an anchor row plus one mask row per draft, DSpark predicts from every row [src/dflash2_drafter.h:63-64]().

The `DSparkBuilder` [src/python/py/models/builders/dspark.py]() class handles the construction of DSpark models. The configuration for DSpark is also part of `genai_config.json`, under `model.dspark`.

A key constraint is that DFlash2 and DSpark are mutually exclusive; a model cannot configure both `model.dflash2` and `model.dspark` [src/dflash2_drafter.cpp:122-125](), [test/python/builder/test_qwen_dspark_export.py:81-84]().

Sources:
*   [src/python/py/models/builders/dspark.py]()
*   [src/dflash2_drafter.cpp]()
*   [test/python/builder/test_qwen_dspark_export.py]()

## Engine Caller-Supplied Proposals

The `Engine` subsystem provides a lower-level interface for caller-supplied greedy drafts, distinct from the automatic `Generator` strategies [docs/SpeculativeDecoding.md:17-19](). This means the application is responsible for generating the draft tokens and attaching them to an individual `Request` for the next `Engine` step.

The `OgaEngineMaxDraftTokensPerProposal` and `OgaRequestSetDraftTokens` C APIs (and their C++ wrappers) are used for this purpose [docs/SpeculativeDecoding.md:121-123]().

Key characteristics of caller-supplied proposals [docs/SpeculativeDecoding.md:126-137]():
*   The application owns proposal generation.
*   The `Request` must have completed prefill and be ready to decode.
*   Verification is greedy, accepting the longest prefix matching the target model's argmax rows.
*   Guidance and logits penalties are not supported for requests with proposals.
*   The proposal applies to the current turn's next committed decode operation.
*   One verification run can publish multiple token events: accepted drafts followed by a target replacement or bonus token.

`max_draft_tokens_per_proposal()` returns the per-request capability limit, which can be zero if the model or cache cannot support partial speculative prefixes [docs/SpeculativeDecoding.md:140-143]().

Sources:
*   [docs/SpeculativeDecoding.md]()
*   [test/cpp/engine/stop_string_engine_tests.cpp]()
*   [test/cpp/engine/paged_key_value_cache_tests.cpp]()

## Cross-References

For more detailed information on speculative decoding, refer to the following documents:
*   `docs/speculative_decoding.md`
*   `docs/SpeculativeDecodingArchitecture.md`

These documents provide further insights into the architecture and implementation details of speculative decoding within ONNX Runtime GenAI.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.bat](build.bat)
- [build.py](build.py)
- [build.sh](build.sh)
- [cmake/global_variables.cmake](cmake/global_variables.cmake)
- [cmake/options.cmake](cmake/options.cmake)
- [src/python/CMakeLists.txt](src/python/CMakeLists.txt)
- [src/python/__init__.py.in](src/python/__init__.py.in)
- [src/python/py/_dll_directory.py](src/python/py/_dll_directory.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/python/builder/test_build_metadata.py](test/python/builder/test_build_metadata.py)

</details>



The ONNX Runtime GenAI build system manages the compilation, testing, and packaging of the library across multiple platforms and configurations. This page documents the architecture of the build system, available build options, and how to use it to build the project from source.

## Build System Architecture

The build system consists of three primary components:

1.  **CMake Configuration**: Core build files that define targets, dependencies, and hardware-specific compilation flags [CMakeLists.txt:1-13](), [cmake/options.cmake:1-26]().
2.  **Python Build Driver**: A command-line interface (`build.py`) that orchestrates the update, build, and test phases [build.py:39-51]().
3.  **CI/CD Integration**: Workflows for multi-platform builds, packaging, and compliance (e.g., BinSkim, PoliCheck).

### Component Diagram: Build Driver to CMake Entity Mapping

This diagram illustrates how the `build.py` command-line arguments map to internal CMake targets and configuration logic.

```mermaid
flowchart TD
    subgraph "Natural Language Space (CLI)"
        arg_cuda["--use_cuda"]
        arg_dml["--use_dml"]
        arg_trt["--use_trt_rtx"]
        arg_py["--skip_wheel (default: OFF)"]
        arg_cs["--build_csharp"]
        arg_java["--build_java"]
    end

    subgraph "Code Entity Space (CMake)"
        opt_cuda["USE_CUDA (options.cmake)"]
        opt_dml["USE_DML (options.cmake)"]
        opt_trt["USE_TRT_RTX (options.cmake)"]
        tgt_genai["onnxruntime-genai (Shared Lib)"]
        tgt_py["python (pybind11_add_module)"]
        tgt_tests["unit_tests (Executable)"]
        tgt_wheel["PyPackageBuild (Custom Target)"]
    end

    arg_cuda --> opt_cuda
    arg_dml --> opt_dml
    arg_trt --> opt_trt
    
    opt_cuda --> tgt_genai
    opt_dml --> tgt_genai
    
    arg_py --> tgt_py
    tgt_py --> tgt_wheel
    arg_cs --> tgt_genai
    arg_java --> tgt_genai
    
    tgt_genai --> tgt_tests
```

Sources: [build.py:125-152](), [cmake/options.cmake:1-26](), [CMakeLists.txt:158-168](), [src/python/CMakeLists.txt:8-17](), [test/CMakeLists.txt:8-21]()

## Build Options

The build system provides a variety of options to customize hardware acceleration and language bindings. These are primarily defined in `cmake/options.cmake` [cmake/options.cmake:1-26]().

### Hardware Acceleration Options

| Option | Description | File Reference |
| :--- | :--- | :--- |
| `USE_CUDA` | Build with NVIDIA CUDA support | [cmake/options.cmake:4]() |
| `USE_TRT_RTX` | Build with TensorRT-RTX support | [cmake/options.cmake:5]() |
| `USE_DML` | Build with DirectML support (Windows) | [cmake/options.cmake:6]() |
| `USE_WINML` | Build with WinML support | [cmake/options.cmake:7]() |
| `USE_WEBGPU` | Build with WebGPU support | [CMakeLists.txt:83-86]() |

### Security and Compliance
On Windows, the build system enforces several security standards via MSVC compiler and linker flags to pass BinSkim checks, including:
*   **Stack Protection**: `/GS` [CMakeLists.txt:32-34]()
*   **Control Flow Guard**: `/guard:cf` [CMakeLists.txt:36-39]()
*   **Spectre Mitigations**: `/Qspectre` [CMakeLists.txt:32-34]()
*   **CET Shadow Stack**: `/CETCOMPAT` [CMakeLists.txt:32-34]()

Sources: [CMakeLists.txt:32-34]()

## Building from Source

The primary tool for building is `build.py` (or the `build.sh`/`build.bat` wrappers) [build.sh:7-7](), [build.bat:8-8]().

### Build Phases
The driver supports three distinct phases [build.py:39-51]():
1.  **Update (`--update`)**: Runs CMake to generate build files and resolve dependencies [build.py:75]().
2.  **Build (`--build`)**: Compiles the C++ core and enabled bindings [build.py:76]().
3.  **Test (`--test`)**: Runs unit tests [build.py:77]().

For detailed platform-specific instructions, hardware flags, and cross-compilation (Android, iOS), see [Building from Source](#3.1).

## Python Wheel Construction

The Python API is built as a `pybind11` module named `onnxruntime_genai` [src/python/CMakeLists.txt:110]() [src/python/CMakeLists.txt:119](). The build system dynamically determines the package name based on the hardware provider (e.g., `onnxruntime-genai-cuda`) and manages dependencies on the corresponding `onnxruntime` flavor [src/python/CMakeLists.txt:143-153](). The `_dll_directory.py` module handles loading ONNX Runtime and CUDA DLLs on Windows and Linux to ensure dependencies are met at runtime [src/python/py/_dll_directory.py:23-88]().

### Wheel Packaging Flow

```mermaid
graph LR
    subgraph "Compilation"
        cpp_lib["onnxruntime-genai.so/dll"]
        py_ext["onnxruntime_genai.pyd/so"]
    end

    subgraph "Packaging (setup.py)"
        wheel_dir["WHEEL_FILES_DIR"]
        audit["auditwheel (Linux only)"]
    end

    cpp_lib --> wheel_dir
    py_ext --> wheel_dir
    wheel_dir --> audit
    audit --> final_whl["Final .whl"]
```

Sources: [src/python/CMakeLists.txt:26-56](), [src/python/CMakeLists.txt:82-107](), [src/python/CMakeLists.txt:130-155]()

## CI/CD and Release Pipeline

The project utilizes multi-platform CI/CD workflows to ensure code quality and automate releases.
*   **GitHub Actions**: Used for Linux, Windows, macOS, Android, and iOS builds.
*   **Azure DevOps**: Handles NuGet and PyPI publishing, including code signing (ESRP).

For details on the automation infrastructure, see [CI/CD and Release Pipeline](#3.2).

## Testing System

The C++ unit tests are defined in the `test/` directory and compiled into a `unit_tests` executable [test/CMakeLists.txt:8-13]().
*   **CUDA Tests**: Specifically enabled if `USE_CUDA` is set, including kernel-level tests [test/CMakeLists.txt:5-6]().
*   **Model Tests**: Tests can be filtered or enabled for specific models like Phi-2 or Qwen-2.5 [cmake/options.cmake:19-20]() [cmake/options.cmake:20-21]().

Sources: [test/CMakeLists.txt:1-70](), [cmake/options.cmake:18-21]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.bat](build.bat)
- [build.py](build.py)
- [build.sh](build.sh)
- [cmake/check_cuda.cmake](cmake/check_cuda.cmake)
- [cmake/check_dml.cmake](cmake/check_dml.cmake)
- [cmake/external/onnxruntime_external_deps.cmake](cmake/external/onnxruntime_external_deps.cmake)
- [cmake/global_variables.cmake](cmake/global_variables.cmake)
- [cmake/options.cmake](cmake/options.cmake)
- [cmake/ortlib.cmake](cmake/ortlib.cmake)
- [src/python/CMakeLists.txt](src/python/CMakeLists.txt)
- [src/python/__init__.py.in](src/python/__init__.py.in)
- [src/python/package_description.md](src/python/package_description.md)
- [src/python/py/_dll_directory.py](src/python/py/_dll_directory.py)
- [src/python/setup.py.in](src/python/setup.py.in)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/python/builder/test_build_metadata.py](test/python/builder/test_build_metadata.py)
- [tools/python/util/dependency_resolver.py](tools/python/util/dependency_resolver.py)

</details>



This document provides detailed instructions for building ONNX Runtime GenAI from source code. It covers the prerequisites, build system architecture, hardware-specific flags, and platform-specific build instructions including Python wheel construction and cross-platform support.

## Prerequisites

Before building ONNX Runtime GenAI, ensure you have the following prerequisites installed:

- **CMake**: Version 3.26 or higher (version 3.28 or higher for macOS with xcframework support) [CMakeLists.txt:4-9]()
- **C++ Compiler** with C++17 support:
  - GCC 11 or higher on Linux [CMakeLists.txt:18-20]()
  - MSVC on Windows [CMakeLists.txt:28]()
  - Clang on macOS [CMakeLists.txt:4]()
- **Python 3.7** or higher (if building Python bindings)
- **CUDA Toolkit** (if building with CUDA or TensorRT-RTX support) [cmake/check_cuda.cmake:4]()
- **DirectML SDK** (if building with DirectML support) [cmake/check_dml.cmake:1]()

### Platform-Specific Requirements

**Windows**:
- Visual Studio 2022 or 2026 [build.py:134-136]()
- Windows 10 or higher (required for features like Control Flow Guard and Spectre mitigations) [CMakeLists.txt:36-62]()

**Linux**:
- GCC 11 or higher [CMakeLists.txt:18-20]()
- `auditwheel` (if building manylinux compatible Python wheels) [src/python/CMakeLists.txt:180-191]()

Sources: [CMakeLists.txt:4-20](), [build.py:134-136](), [src/python/CMakeLists.txt:180-191]()

## Build System Architecture

ONNX Runtime GenAI uses a CMake-based build system driven by a Python script (`build.py`). This script handles dependency resolution, environment validation, and phase execution (Update, Build, Test, Package).

### Build Phase Data Flow

The following diagram illustrates how `build.py` orchestrates the build process from natural language CLI flags to internal CMake entities.

**Build Driver Orchestration**
```mermaid
graph TD
    CLI["build.py CLI"] -- "--update" --> CMakeGen["CMake Generation (Update Phase)"]
    CLI -- "--build" --> CMakeBuild["CMake Build Phase"]
    CLI -- "--test" --> CTest["CTest / Unit Tests"]
    CLI -- "--package" --> Wheel["Python Wheel / C# NuGet"]

    subgraph "Code Entities"
        CMakeGen --> Opts["cmake/options.cmake"]
        CMakeGen --> Globals["cmake/global_variables.cmake"]
        CMakeBuild --> LibGenai["onnxruntime-genai (Shared Lib)"]
        CMakeBuild --> LibCuda["onnxruntime-genai-cuda (if USE_CUDA)"]
        Wheel --> PyCMake["src/python/CMakeLists.txt"]
        CTest --> UnitTests["test/unit_tests (Executable)"]
    end

    LibGenai -- "target_link_libraries" --> ORT["onnxruntime.dll/so"]
    PyCMake -- "pybind11_add_module" --> PyMod["onnxruntime_genai (Python Extension)"]
```
Sources: [build.py:39-51](), [CMakeLists.txt:13-17](), [src/python/CMakeLists.txt:8-11](), [test/CMakeLists.txt:8-13]()

## Build Options and Hardware Flags

The build system exposes several hardware-specific flags via `cmake/options.cmake`. These can be toggled via `build.py` CLI arguments.

### Hardware Acceleration Flags

| build.py Flag | CMake Option | Description |
| :--- | :--- | :--- |
| `--use_cuda` | `USE_CUDA` | Enables NVIDIA CUDA support for high-performance GPU inference. [cmake/options.cmake:4]() |
| `--use_dml` | `USE_DML` | Enables DirectML support for Windows/DirectX 12 hardware. [cmake/options.cmake:6]() |
| `--use_trt_rtx` | `USE_TRT_RTX` | Enables NVIDIA TensorRT-RTX optimizations. [cmake/options.cmake:5]() |
| `--use_winml` | `USE_WINML` | Enables Windows Machine Learning (WinML) support. [cmake/options.cmake:7]() |
| `--use_guidance` | `USE_GUIDANCE` | Enables constrained generation via Guidance/llguidance. [cmake/options.cmake:8]() |

### Security and Optimization Flags (MSVC)
On Windows, the build system enforces strict security standards:
- **Control Flow Guard**: Enabled via `/guard:cf` [CMakeLists.txt:37-39]().
- **Spectre Mitigations**: Enabled via `/Qspectre` [CMakeLists.txt:59-62]().
- **CET Shadow Stack**: Enabled via `/CETCOMPAT` for x64/x86 [CMakeLists.txt:49-53]().

Sources: [cmake/options.cmake:4-8](), [CMakeLists.txt:37-62](), [build.py:152-165]()

## Python Wheel Construction

The Python wheel is constructed through a post-build process defined in `src/python/CMakeLists.txt`. It utilizes `pybind11` to bridge C++ and Python.

### Python Build Lifecycle
1. **Module Creation**: `pybind11_add_module` creates the `onnxruntime_genai` binary [src/python/CMakeLists.txt:110]().
2. **Setup Configuration**: `setup.py.in` is configured with version and dependency info [src/python/CMakeLists.txt:130-154]().
3. **Dependency Mapping**: The `_onnxruntime_dependency` function in `setup.py` ensures the correct `onnxruntime` flavor (e.g., `onnxruntime-gpu` for CUDA builds) is listed as a requirement [src/python/setup.py.in:26-44]().
4. **Packaging**: On Linux, `auditwheel` is used to bundle shared libraries and ensure manylinux compliance [src/python/CMakeLists.txt:180-191]().

**Python Packaging Data Flow**
```mermaid
graph LR
    Source["src/python/*.cpp"] -- "pybind11_add_module(python)" --> Bin["onnxruntime_genai.so/pyd"]
    LibGenai["onnxruntime-genai.dll/so"] -- "POST_BUILD Copy" --> WheelDir["${CMAKE_BINARY_DIR}/wheel"]
    SetupIn["src/python/setup.py.in"] -- "configure_file" --> SetupPy["wheel/setup.py"]
    
    subgraph "Wheel Assembly"
        WheelDir --> Pip["pip wheel"]
        Pip --> FinalWheel["onnxruntime_genai-*.whl"]
    end
```
Sources: [src/python/CMakeLists.txt:110-154](), [src/python/setup.py.in:26-72]()

## Cross-Platform and Mobile Support

The build system supports cross-compilation for Android, iOS, and macOS (including Catalyst).

### Android Build
Triggered via `--android`. It requires `ANDROID_HOME` and `ANDROID_NDK_PATH`.
- **ABI Support**: `arm64-v8a`, `armeabi-v7a`, `x86`, `x86_64` [build.py:178-182]().
- **Library Handling**: Shared libraries are kept disconnected on Android to allow integration via separate AARs [cmake/global_variables.cmake:111-112]().

### iOS and macOS
- **XCFramework**: CMake version 3.28+ is required for `xcframework` support [CMakeLists.txt:4-6]().
- **Mac Catalyst**: Specific flags like `-Wno-overriding-t-option` are applied to handle Catalyst's unique target environment [CMakeLists.txt:59-64]()
- **Architectures**: Supports `arm64` and `x64` via `CMAKE_OSX_ARCHITECTURES` [cmake/ortlib.cmake:83-87]().

Sources: [build.py:178-182](), [CMakeLists.txt:4-6, 59-64](), [cmake/global_variables.cmake:111-112](), [cmake/ortlib.cmake:83-87]()

## Building with build.py

The `build.py` script is the recommended entry point for all builds.

### Common Build Commands

**CPU Build (Default)**
```bash
python build.py --config RelWithDebInfo --build
```

**CUDA Build (Windows/Linux)**
```bash
python build.py --use_cuda --cuda_home /usr/local/cuda --build
```

**DirectML Build (Windows)**
```bash
python build.py --use_dml --build
```

**Android ARM64 Build**
```bash
python build.py --android --android_abi arm64-v8a --android_api 27 --build
```

### Build Directory Structure
The build system organizes outputs by platform and configuration:
- Default: `build/<target_platform>/<config>` [build.py:62-64]()
- Python Wheel: `build/<platform>/<config>/wheel/` [src/python/CMakeLists.txt:130-131]()

Sources: [build.py:58-182](), [src/python/CMakeLists.txt:130-131]()

## Manual CMake Presets

For developers using IDEs like Visual Studio or VS Code, the repository provides `CMakePresets.json` and platform-specific presets.

- **Windows**: `cmake/presets/CMakeWinConfigPresets.json` defines presets like `windows_cuda_default` which pre-configures `CMAKE_CUDA_ARCHITECTURES` for modern NVIDIA GPUs (60, 70, 75, 80, 86, 89, 90, 100, 120) [cmake/presets/CMakeWinConfigPresets.json:22-29]().
- **Linux**: Presets are available for both GCC and Clang [cmake/presets/CMakeLinuxGccConfigPresets.json](), [cmake/presets/CMakeLinuxClangConfigPresets.json]().

Sources: [cmake/presets/CMakeWinConfigPresets.json:22-29](), [CMakePresets.json]()

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android-build.yml](.github/workflows/android-build.yml)
- [.github/workflows/ios-build.yml](.github/workflows/ios-build.yml)
- [.github/workflows/linux-cpu-arm64-build.yml](.github/workflows/linux-cpu-arm64-build.yml)
- [.github/workflows/linux-cpu-x64-build.yml](.github/workflows/linux-cpu-x64-build.yml)
- [.github/workflows/linux-cpu-x64-nightly-build.yml](.github/workflows/linux-cpu-x64-nightly-build.yml)
- [.github/workflows/linux-gpu-x64-build.yml](.github/workflows/linux-gpu-x64-build.yml)
- [.github/workflows/win-cpu-arm64-build.yml](.github/workflows/win-cpu-arm64-build.yml)
- [.github/workflows/win-cpu-x64-build.yml](.github/workflows/win-cpu-x64-build.yml)
- [.github/workflows/win-cuda-x64-build.yml](.github/workflows/win-cuda-x64-build.yml)
- [.github/workflows/win-directml-x64-build.yml](.github/workflows/win-directml-x64-build.yml)
- [.github/workflows/win-webgpu-x64-build.yml](.github/workflows/win-webgpu-x64-build.yml)
- [.github/workflows/win-winml-x64-build.yml](.github/workflows/win-winml-x64-build.yml)
- [.pipelines/codeql.yaml](.pipelines/codeql.yaml)
- [.pipelines/lotus-feed-variables.yml](.pipelines/lotus-feed-variables.yml)
- [.pipelines/mac-cpu-arm64-build.yml](.pipelines/mac-cpu-arm64-build.yml)
- [.pipelines/stages/jobs/core-build-job.yml](.pipelines/stages/jobs/core-build-job.yml)
- [.pipelines/stages/jobs/sdk-csharp-job.yml](.pipelines/stages/jobs/sdk-csharp-job.yml)
- [.pipelines/stages/jobs/sdk-python-job.yml](.pipelines/stages/jobs/sdk-python-job.yml)
- [.pipelines/stages/jobs/steps/compliant-and-cleanup-step.yml](.pipelines/stages/jobs/steps/compliant-and-cleanup-step.yml)
- [.pipelines/stages/jobs/steps/compliant/esrp_nuget.yml](.pipelines/stages/jobs/steps/compliant/esrp_nuget.yml)
- [.pipelines/stages/jobs/steps/compliant/win-esrp-dll-step.yml](.pipelines/stages/jobs/steps/compliant/win-esrp-dll-step.yml)
- [.pipelines/stages/jobs/steps/core-linux-step.yml](.pipelines/stages/jobs/steps/core-linux-step.yml)
- [.pipelines/stages/jobs/steps/core-win-step.yml](.pipelines/stages/jobs/steps/core-win-step.yml)
- [.pipelines/stages/jobs/steps/utils/pull-manylinux-image.yml](.pipelines/stages/jobs/steps/utils/pull-manylinux-image.yml)
- [.pipelines/stages/sdk-python-stage.yml](.pipelines/stages/sdk-python-stage.yml)
- [cmake/nuget.cmake](cmake/nuget.cmake)
- [cmake/package.cmake](cmake/package.cmake)
- [src/java/src/test/android/app/build.gradle](src/java/src/test/android/app/build.gradle)
- [tools/ci_build/get_docker_image.py](tools/ci_build/get_docker_image.py)
- [tools/ci_build/github/apple/build_apple_framework.py](tools/ci_build/github/apple/build_apple_framework.py)
- [tools/ci_build/github/apple/default_full_ios_framework_build_settings.json](tools/ci_build/github/apple/default_full_ios_framework_build_settings.json)
- [tools/ci_build/github/linux/docker/manylinux/Dockerfile.manylinux2_28_cpu_aarch64](tools/ci_build/github/linux/docker/manylinux/Dockerfile.manylinux2_28_cpu_aarch64)
- [tools/ci_build/github/linux/docker/manylinux/scripts/install_deps.sh](tools/ci_build/github/linux/docker/manylinux/scripts/install_deps.sh)
- [tools/nuget/generate_nuspec_for_custom_nuget.py](tools/nuget/generate_nuspec_for_custom_nuget.py)
- [tools/python/util/__init__.py](tools/python/util/__init__.py)
- [tools/python/util/android.py](tools/python/util/android.py)
- [tools/python/util/logger.py](tools/python/util/logger.py)
- [tools/python/util/platform_helpers.py](tools/python/util/platform_helpers.py)
- [tools/python/util/run.py](tools/python/util/run.py)

</details>



This document details the Continuous Integration (CI), Continuous Delivery (CD), and release processes for the ONNX Runtime GenAI project. It explains the build workflows, testing strategies, packaging mechanisms, and release procedures used to ensure the reliability and quality of the project.

For information about building the project from source, see [3.1 Building from Source]().

## CI/CD Architecture Overview

The ONNX Runtime GenAI project uses a combination of GitHub Actions for CI (builds and tests) and Azure Pipelines for CD (packaging and publishing). The CI/CD process is designed to support multiple platforms, hardware architectures, and execution providers.

### Workflow Integration Diagram

```mermaid
flowchart TD
    subgraph "GitHub Actions (CI & Nightly)"
        W_CPU["win-cpu-x64-build.yml"]
        W_CUDA["win-cuda-x64-build.yml"]
        W_DML["win-directml-x64-build.yml"]
        W_WEBGPU["win-webgpu-x64-build.yml"]
        W_ARM["win-cpu-arm64-build.yml"]
        L_CPU["linux-cpu-x64-build.yml"]
        L_GPU["linux-gpu-x64-build.yml"]
        L_ARM["linux-cpu-arm64-build.yml"]
        IOS["ios-build.yml"]
        ANDROID["android-build.yml"]
        NIGHTLY["Nightly Build (cron)"]
    end

    subgraph "Azure DevOps Pipelines (CD/Release)"
        NUGET_PIPE[".pipelines/nuget-publishing.yml"]
        PYPI_PIPE[".pipelines/pypl-publishing.yml"]
        ANDROID_PIPE[".pipelines/android-publishing.yml"]
        APPLE_PIPE[".pipelines/macos-ios-cocoapods-publishing.yml"]
    end

    subgraph "Release Stages"
        CAPI_STAGE["capi-packaging-stage.yml"]
        NUGET_STAGE["nuget-packaging-stage.yml"]
        PY_STAGE["py-packaging-stage.yml"]
        VAL_STAGE["Validation Stage"]
    end

    W_CPU & W_CUDA & W_DML & W_WEBGPU & W_ARM & L_CPU & L_GPU & L_ARM & IOS & ANDROID --> CAPI_STAGE
    CAPI_STAGE --> NUGET_STAGE
    CAPI_STAGE --> PY_STAGE
    NUGET_STAGE --> VAL_STAGE
    PY_STAGE --> VAL_STAGE
    
    NUGET_PIPE --> CAPI_STAGE
    PYPI_PIPE --> PY_STAGE
```
Sources: [.github/workflows/linux-cpu-x64-build.yml:1-11](), [.github/workflows/win-cpu-x64-build.yml:1-12](), [.pipelines/nuget-publishing.yml:131-150](), [.pipelines/pypl-publishing.yml:114-135](), [.github/workflows/win-webgpu-x64-build.yml:1-9](), [.github/workflows/win-cpu-arm64-build.yml:1-9](), [.github/workflows/android-build.yml:1-9]()

## Continuous Integration with GitHub Actions

GitHub Actions workflows handle the build and test processes across multiple platforms. These workflows are triggered on pull requests, pushes to `main` or `rel-*` branches, or manual dispatch.

### Build Matrix and Platforms

The project utilizes specialized runners for different hardware requirements:

| Operating System | Architecture | Execution Provider | Runner/Pool | Workflow File |
|------------------|--------------|-------------------|-------------|---------------|
| Windows | x64 | CPU | `onnxruntime-genai-Win2022-CPU` | [.github/workflows/win-cpu-x64-build.yml]() |
| Windows | x64 | CUDA 12.8 | `onnxruntime-genai-Win2022-GPU-A10` | [.github/workflows/win-cuda-x64-build.yml]() |
| Windows | x64 | DirectML | `onnxruntime-genai-Win2022-GPU-A10` | [.github/workflows/win-directml-x64-build.yml]() |
| Windows | x64 | WebGPU | `onnxruntime-genai-Win2022-GPU-A10` | [.github/workflows/win-webgpu-x64-build.yml]() |
| Windows | ARM64 | CPU | `onnxruntime-genai-win11-arm64-cpu2` | [.github/workflows/win-cpu-arm64-build.yml]() |
| Linux | x64 | CPU | `onnxruntime-genai-Ubuntu2204-AMD-CPU` | [.github/workflows/linux-cpu-x64-build.yml]() |
| Linux | x64 | CUDA 12.8 | `onnxruntime-genai-Ubuntu2204-A10` | [.github/workflows/linux-gpu-x64-build.yml]() |
| Linux | ARM64 | CPU | `onnxruntime-genai-Ubuntu2004-ARM-CPU` | [.github/workflows/linux-cpu-arm64-build.yml]() |
| Android | x64 | CPU | `onnxruntime-genai-Ubuntu2204-AMD-CPU` | [.github/workflows/android-build.yml]() |
| iOS | ARM64 | CPU | `macos-14` | [.github/workflows/ios-build.yml]() |

Sources: [.github/workflows/linux-cpu-x64-build.yml:21](), [.github/workflows/linux-gpu-x64-build.yml:31](), [.github/workflows/win-cpu-x64-build.yml:22](), [.github/workflows/win-cuda-x64-build.yml:32](), [.github/workflows/win-cpu-arm64-build.yml:22](), [.github/workflows/win-directml-x64-build.yml:31](), [.github/workflows/win-webgpu-x64-build.yml:29](), [.github/workflows/linux-cpu-arm64-build.yml:22](), [.github/workflows/android-build.yml:20](), [.github/workflows/ios-build.yml:20]()

### CI Workflow Execution Flow

The typical workflow logic for a platform build includes:

1.  **Environment Setup**: Installs Python, .NET 8.0.x, Java 17/21, and Rust 1.86.0.
    *   For Linux CPU x64: Python 3.11.x, .NET 8.0.x, Java 17, Gradle 8.6, Rust 1.86.0, Vcpkg, CMake. [linux-cpu-x64-build.yml:28-67]()
    *   For Windows CPU x64: Python 3.11.x, .NET 8.0.x, Java 17, Gradle 8.6, Rust 1.86.0, Vcpkg, CMake, Visual Studio 2022. [win-cpu-x64-build.yml:32-74]()
    *   For Windows CPU ARM64: Python 3.12, Java 21, Gradle 8.6, Rust 1.86.0, LLVM. [win-cpu-arm64-build.yml:33-82]()
    *   For Android: Java 17, Gradle 8.6, Android SDK/NDK, Rust 1.86.0. [android-build.yml:32-92]()
2.  **ORT Dependency**: Fetches the latest ONNX Runtime Nightly version via REST API and downloads the NuGet package for headers/libraries.
    *   For Linux CPU x64: Downloads `Microsoft.ML.OnnxRuntime` version `1.26.0` (build-time) and `1.28.0` (runtime) from specified NuGet sources. [linux-cpu-x64-build.yml:68-72]()
    *   For Windows CPU x64: Downloads `Microsoft.ML.OnnxRuntime` nightly version from `ORT_NIGHTLY_REST_API`. [win-cpu-x64-build.yml:75-81]()
    *   For Windows CUDA x64: Downloads `Microsoft.ML.OnnxRuntime.Gpu.Linux` (build-time), `microsoft.ml.onnxruntime` (runtime), and `Microsoft.ML.OnnxRuntime.EP.Cuda12.linux-x64` (EP) from Azure DevOps feeds. [linux-gpu-x64-build.yml:79-89]()
    *   For Windows WebGPU x64: Downloads `Microsoft.ML.OnnxRuntime` and `Microsoft.ML.OnnxRuntime.EP.WebGpu` from `ORT_NIGHTLY_FEED`. [win-webgpu-x64-build.yml:55-69]()
3.  **Compilation**:
    *   Configures CMake with presets (e.g., `linux_gcc_cpu_release` or `windows_x64_cuda_release`).
    *   Builds the core C++ library and the `PyPackageBuild` target for Python wheels.
    *   Example for Linux CPU x64: `python3 build.py --config Release --build_dir build/cpu --cmake_generator Ninja --build_java --ort_home "$GITHUB_WORKSPACE/ort-build" --use_guidance --update --build --skip_examples`. [linux-cpu-x64-build.yml:96-111]()
    *   Example for Windows CUDA x64: `python build.py --config Release --build_dir $env:buildRoot --parallel --build_java --use_cuda --cuda_home "${{ env.cuda_dir }}\v${{ env.cuda_version }}" --use_guidance --update --build --skip_examples`. [win-cuda-x64-build.yml:117-139]()
    *   Example for Linux CPU ARM64: Uses Docker to run `build.py`. [linux-cpu-arm64-build.yml:84-105]()
4.  **Verification & Testing**:
    *   **C Examples**: Compiles examples in `examples/c` using the built artifacts. [linux-cpu-x64-build.yml:113-127]()
    *   **Python**: Installs the generated `.whl` and runs `test_onnxruntime_genai.py`. [linux-cpu-x64-build.yml:129-150]()
    *   **C#**: Runs `dotnet test` targeting the native build output directory. [linux-cpu-x64-build.yml:151-156]()
    *   **Java**: Executes `ctest` in the `src/java` build directory. [linux-cpu-x64-build.yml:138-144]()
    *   **Android**: Runs tests on an Android emulator. [android-build.yml:110-114]()

### Build Optimizations
The Windows CUDA build utilizes `sccache` to speed up C/C++ compilation. The cache is stored and restored using GitHub Actions cache providers. [win-cuda-x64-build.yml:89-97]()

## Continuous Delivery and Release Pipelines

Azure Pipelines handle the production-grade packaging, code signing, and publishing. These pipelines extend the **1ES (One Engineering System)** templates for compliance.

### Azure DevOps Pipeline Stages

The release process is divided into modular stages:

1.  **CAPI Packaging Stage**: Builds the raw native binaries for all supported OS/Arch combinations.
2.  **NuGet Packaging Stage**: Consumes CAPI artifacts to create the managed `.nupkg` files.
3.  **Python Packaging Stage**: Builds `manylinux` and Windows wheels for multiple Python versions (3.10 through 3.13).
4.  **Validation Stage**: Performs post-packaging validation to ensure the distributed artifacts function correctly.

### Release Data Flow (Code Entity Space)

```mermaid
graph LR
    subgraph "Build Phase"
        BUILD_PY["build.py"]
        CMAKE_PRESET["CMakePresets.json"]
        CMAKE_PACKAGE["cmake/package.cmake"]
    end

    subgraph "Packaging Phase"
        CAPI_JOB[".pipelines/stages/jobs/capi-packaging-job.yml"]
        NUGET_JOB[".pipelines/stages/jobs/nuget-packaging-job.yml"]
        PY_JOB[".pipelines/stages/jobs/sdk-python-job.yml"]
        GEN_NUSPEC["tools/nuget/generate_nuspec_for_custom_nuget.py"]
        BUILD_APPLE_FRAMEWORK["tools/ci_build/github/apple/build_apple_framework.py"]
    end

    subgraph "Compliance"
        ESRP[".pipelines/stages/jobs/steps/compliant/win-esrp-dll-step.yml"]
        ESRP_NUGET[".pipelines/stages/jobs/steps/compliant/esrp_nuget.yml"]
        POLI["policheck_exclusions.xml"]
        GOV["component-governance-component-detection-step.yml"]
        CODEQL[".pipelines/codeql.yaml"]
    end

    BUILD_PY -- "uses" --> CMAKE_PRESET
    BUILD_PY -- "generates packages via" --> CMAKE_PACKAGE
    CAPI_JOB -- "calls" --> BUILD_PY
    NUGET_JOB -- "depends on" --> CAPI_JOB
    NUGET_JOB -- "calls" --> GEN_NUSPEC
    PY_JOB -- "depends on" --> CAPI_JOB
    CAPI_JOB -- "includes" --> ESRP
    NUGET_JOB -- "includes" --> ESRP_NUGET
    CAPI_JOB -- "uses" --> POLI
    CAPI_JOB -- "uses" --> GOV
    CODEQL -- "scans" --> BUILD_PY
    BUILD_APPLE_FRAMEWORK -- "used by" --> CAPI_JOB
```
Sources: [.pipelines/stages/jobs/nuget-packaging-job.yml:72-120](), [.pipelines/stages/jobs/capi-packaging-job.yml](), [tools/nuget/generate_nuspec_for_custom_nuget.py](), [.pipelines/nuget-publishing.yml:142-146](), [cmake/package.cmake:1-166](), [.pipelines/stages/jobs/sdk-python-job.yml](), [.pipelines/stages/jobs/steps/compliant/win-esrp-dll-step.yml](), [.pipelines/stages/jobs/steps/compliant/esrp_nuget.yml](), [.pipelines/codeql.yaml](), [tools/ci_build/github/apple/build_apple_framework.py]()

## Packaging and Distribution

### NuGet Packages
The project produces several specialized NuGet packages based on the Execution Provider (EP):
*   `Microsoft.ML.OnnxRuntimeGenAI` (CPU)
*   `Microsoft.ML.OnnxRuntimeGenAI.Cuda` (CUDA)
*   `Microsoft.ML.OnnxRuntimeGenAI.DirectML` (DirectML)
*   `Microsoft.ML.OnnxRuntimeGenAI.WinML` (WinML)

The `nuget-packaging-job.yml` downloads artifacts from previous CAPI jobs (e.g., `onnxruntime-genai-win-cpu-x64-capi`) and packages them using `generate_nuspec_for_custom_nuget.py`. [tools/nuget/generate_nuspec_for_custom_nuget.py]()

### Python Wheels
Python packaging involves building for `manylinux2_28` on Linux and standard MSVC on Windows.
*   **Linux**: Uses Docker containers (e.g., `Dockerfile.manylinux2_28_cuda_12.8` [tools/ci_build/github/linux/docker/manylinux/Dockerfile.manylinux2_28_cuda_12.8](), `Dockerfile.manylinux2_28_cpu_aarch64` [tools/ci_build/github/linux/docker/manylinux/Dockerfile.manylinux2_28_cpu_aarch64]()) to ensure binary compatibility across distributions. The `get_docker_image.py` script [tools/ci_build/get_docker_image.py]() is used to manage these images.
*   **Versions**: Supports Python 3.10, 3.11, 3.12, and 3.13.

### Mobile Packaging
*   **Android**: The `android-publishing.yml` pipeline generates `.aar` files containing the Java API and native libraries for `arm64-v8a` and `x86_64`. [src/java/src/test/android/app/build.gradle]()
*   **iOS/macOS**: The `macos-ios-cocoapods-publishing.yml` creates XCFrameworks for distribution via CocoaPods. The `build_apple_framework.py` script [tools/ci_build/github/apple/build_apple_framework.py]() is central to this process, using configuration from `default_full_ios_framework_build_settings.json` [tools/ci_build/github/apple/default_full_ios_framework_build_settings.json](). The `cmake/package.cmake` [cmake/package.cmake:168-182]() handles the `Info.plist` generation for the framework.

## Compliance and Security

The pipeline integrates Microsoft's security tooling to ensure production readiness:

*   **PoliCheck**: Scans for sensitive terms and compliance issues using `policheck_exclusions.xml`.
*   **ESRP Signing**: Windows DLLs and NuGet packages are signed using the Electronic Software Release Process. This is handled by steps like `win-esrp-dll-step.yml` [.pipelines/stages/jobs/steps/compliant/win-esrp-dll-step.yml]() and `esrp_nuget.yml` [.pipelines/stages/jobs/steps/compliant/esrp_nuget.yml]().
*   **BinSkim**: Scans compiled binaries for security vulnerabilities and ensures modern compiler protections are enabled.
*   **CodeQL**: Static analysis is performed during CI builds to detect potential security flaws. The `codeql.yaml` [.pipelines/codeql.yaml]() workflow initializes CodeQL analysis.
*   **TSA (Trustworthy Systems Analysis)**: Automated security bug filing via `tsaoptions.json`.

Sources: [.pipelines/nuget-publishing.yml:142-150](), [.github/workflows/win-cpu-x64-build.yml:91-95]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ignore](.ignore)
- [.pipelines/stages/jobs/integration-build-job.yml](.pipelines/stages/jobs/integration-build-job.yml)
- [.pipelines/stages/jobs/integration-test-job.yml](.pipelines/stages/jobs/integration-test-job.yml)
- [.pipelines/stages/jobs/steps/integration-fetch-models-step.yml](.pipelines/stages/jobs/steps/integration-fetch-models-step.yml)
- [.pipelines/stages/jobs/steps/integration-pytest-step.yml](.pipelines/stages/jobs/steps/integration-pytest-step.yml)
- [test/cpp/c_api_tests.cpp](test/cpp/c_api_tests.cpp)
- [test/cpp/engine/engine_test_helpers.h](test/cpp/engine/engine_test_helpers.h)
- [test/cpp/engine/model_state_manifest_tests.cpp](test/cpp/engine/model_state_manifest_tests.cpp)
- [test/models/engine/synthetic-composite/decoder.onnx](test/models/engine/synthetic-composite/decoder.onnx)
- [test/models/engine/synthetic-composite/genai_config.json](test/models/engine/synthetic-composite/genai_config.json)
- [test/models/engine/synthetic-hybrid/decoder.onnx](test/models/engine/synthetic-hybrid/decoder.onnx)
- [test/models/engine/synthetic-hybrid/genai_config.json](test/models/engine/synthetic-hybrid/genai_config.json)
- [test/python/_test_utils.py](test/python/_test_utils.py)
- [test/python/builder/test_gqa_attributes.py](test/python/builder/test_gqa_attributes.py)
- [test/python/builder/test_kv_cache_calibration.py](test/python/builder/test_kv_cache_calibration.py)
- [test/python/builder/test_qmoe_weights.py](test/python/builder/test_qmoe_weights.py)
- [test/python/builder/test_quantized_kv_cache.py](test/python/builder/test_quantized_kv_cache.py)
- [test/python/conftest.py](test/python/conftest.py)
- [test/python/cpu/ort/requirements.txt](test/python/cpu/ort/requirements.txt)
- [test/python/cpu/torch/requirements.txt](test/python/cpu/torch/requirements.txt)
- [test/python/create/create_synthetic_composite_model.py](test/python/create/create_synthetic_composite_model.py)
- [test/python/create/create_synthetic_hybrid_model.py](test/python/create/create_synthetic_hybrid_model.py)
- [test/python/cuda/ort/requirements.txt](test/python/cuda/ort/requirements.txt)
- [test/python/cuda/torch/requirements.txt](test/python/cuda/torch/requirements.txt)
- [test/python/directml/ort/requirements.txt](test/python/directml/ort/requirements.txt)
- [test/python/directml/torch/requirements.txt](test/python/directml/torch/requirements.txt)
- [test/python/integration/README.md](test/python/integration/README.md)
- [test/python/integration/__init__.py](test/python/integration/__init__.py)
- [test/python/integration/check_models_in_sync.py](test/python/integration/check_models_in_sync.py)
- [test/python/integration/conftest.py](test/python/integration/conftest.py)
- [test/python/integration/models.py](test/python/integration/models.py)
- [test/python/integration/resolver.py](test/python/integration/resolver.py)
- [test/python/integration/test_integration_text.py](test/python/integration/test_integration_text.py)
- [test/python/macos/ort/requirements.txt](test/python/macos/ort/requirements.txt)
- [test/python/macos/torch/requirements.txt](test/python/macos/torch/requirements.txt)
- [test/python/requirements.txt](test/python/requirements.txt)
- [test/python/test_onnxruntime_genai.py](test/python/test_onnxruntime_genai.py)
- [test/python/test_onnxruntime_genai_e2e.py](test/python/test_onnxruntime_genai_e2e.py)
- [test/python/webgpu/torch/requirements.txt](test/python/webgpu/torch/requirements.txt)

</details>



This page documents the testing infrastructure for ONNX Runtime GenAI, covering the various test suites, harnesses, and supporting assets. The testing framework ensures the correctness, performance, and compatibility of the codebase across different execution providers and model configurations.

## C++ GTest Suites

The C++ test suites are built using the Google Test framework and are located primarily in the `test/cpp` directory. These tests focus on the core C++ logic, including the ONNX Runtime GenAI C API, internal engine components, and utility functions.

### `test/cpp`

This directory contains unit tests for various C++ components. Examples include:
*   **C API Tests**: `test/cpp/c_api_tests.cpp` contains tests for the public C API (`ort_genai_c.h`), ensuring correct function calls, memory management, and expected behavior of `OgaModel`, `OgaGenerator`, `OgaTokenizer`, etc.
*   **Core Utilities**: Tests for `src/smartptrs.h`, `src/span.h`, and other foundational C++ utilities.

Sources:
*   [test/cpp/c_api_tests.cpp]()

### `test/cpp/engine`

This subdirectory is dedicated to testing the `Engine` subsystem, which handles server-side concurrent request processing.
*   **Engine Test Helpers**: `test/cpp/engine/engine_test_helpers.h` provides common utilities and fixtures for engine-related tests.
*   **Model State Manifest Tests**: `test/cpp/engine/model_state_manifest_tests.cpp` verifies the functionality of the `ModelStateManifest`, which manages the state of models within the engine.

Sources:
*   [test/cpp/engine/engine_test_helpers.h]()
*   [test/cpp/engine/model_state_manifest_tests.cpp]()

## Python Tests

The Python test suite, located in `test/python`, covers the Python API, model builders, and end-to-end integration scenarios. It leverages `pytest` for test discovery and execution.

### `test/python`

This directory contains general Python tests, including:
*   **API Tests**: `test/python/test_onnxruntime_genai.py` orchestrates the execution of `test_onnxruntime_genai_api.py`, which contains unit tests for the Python API bindings.
*   **End-to-End Tests**: `test/python/test_onnxruntime_genai_e2e.py` performs end-to-end validation of model loading and generation for various models and execution providers. It includes tests for graph-capture models and specific functionalities like Whisper transcription and tool calling.
    *   The `run_model` function [test/python/test_onnxruntime_genai_e2e.py:20-41]() tests basic model generation with batching.
    *   `run_graph_capture_model` [test/python/test_onnxruntime_genai_e2e.py:43-67]() validates models compiled with graph capture optimizations.
    *   `run_whisper` [test/python/test_onnxruntime_genai_e2e.py:69-122]() tests the Whisper model's transcription capabilities across different precisions and EPs.
    *   `run_tool_calling` [test/python/test_onnxruntime_genai_e2e.py:124-191]() verifies tool calling functionality, including the use of `special_tokens.py` to mark tool call tokens.
*   **Test Utilities**: `test/python/_test_utils.py` provides helper functions such as `is_next_token_argmax_batch_dependent` [test/python/_test_utils.py:26-66]() and `is_greedy_argmax_batch_dependent` [test/python/_test_utils.py:70-83]() for probing model behavior, `assert_cross_shape_output_compatible` [test/python/_test_utils.py:85-131]() for output comparison, and `register_plugin_ep` [test/python/_test_utils.py:147-150]() for registering plugin execution providers.
*   **Requirements Files**: Per-EP `requirements.txt` files (e.g., `test/python/cuda/ort/requirements.txt`, `test/python/directml/torch/requirements.txt`) specify the necessary Python packages for testing with specific execution providers and frameworks.

Sources:
*   [test/python/test_onnxruntime_genai_e2e.py:20-41]()
*   [test/python/test_onnxruntime_genai_e2e.py:43-67]()
*   [test/python/test_onnxruntime_genai_e2e.py:69-122]()
*   [test/python/test_onnxruntime_genai_e2e.py:124-191]()
*   [test/python/_test_utils.py:26-66]()
*   [test/python/_test_utils.py:70-83]()
*   [test/python/_test_utils.py:85-131]()
*   [test/python/_test_utils.py:147-150]()
*   [test/python/cuda/ort/requirements.txt]()
*   [test/python/directml/torch/requirements.txt]()
*   [test/python/test_onnxruntime_genai.py:21-35]()
*   [test/python/test_onnxruntime_genai.py:38-51]()
*   [test/python/test_onnxruntime_genai.py:54-69]()

### Builder Tests

The `test/python/builder` directory contains tests for the model builder system. These tests ensure that models are correctly converted to ONNX format, and that quantization and other optimizations are applied as expected.
*   **GQA Attributes**: `test/python/builder/test_gqa_attributes.py` verifies the correct handling of Grouped Query Attention (GQA) attributes, including fused QK norm and quantized KV cache settings, across different execution providers. For example, `test_cpu_does_not_enable_fused_qk_norm_gqa_by_default` [test/python/builder/test_gqa_attributes.py:71-73]() checks EP-specific behavior.
*   **Quantized KV Cache**: `test/python/builder/test_quantized_kv_cache.py` provides extensive unit tests for the quantized KV cache feature, covering validation of `kv_cache_quant_scheme` [test/python/builder/test_quantized_kv_cache.py:87-139](), `make_kv_cache_init` [test/python/builder/test_quantized_kv_cache.py:142-174](), and scale initializers.
*   **QMoE Weights**: `test/python/builder/test_qmoe_weights.py` tests the quantization of Mixture-of-Experts (MoE) model weights.
*   **KV Cache Calibration**: `test/python/builder/test_kv_cache_calibration.py` focuses on the calibration process for quantized KV caches.

Sources:
*   [test/python/builder/test_gqa_attributes.py:71-73]()
*   [test/python/builder/test_quantized_kv_cache.py:87-139]()
*   [test/python/builder/test_quantized_kv_cache.py:142-174]()

### Integration Tests

The `test/python/integration` directory houses integration tests that verify the interaction between different components and the overall system behavior with real models.
*   **Text Integration Tests**: `test/python/integration/test_integration_text.py` contains tests for text generation models, ensuring they produce expected outputs.
*   **Model Resolver**: `test/python/integration/resolver.py` helps in locating and managing test models.
*   **Model Definitions**: `test/python/integration/models.py` defines the various models used in integration tests, including their configurations and expected behaviors.
*   **Model Sync Check**: `test/python/integration/check_models_in_sync.py` ensures that the model definitions and actual model assets are consistent.

Sources:
*   [test/python/integration/test_integration_text.py]()
*   [test/python/integration/resolver.py]()
*   [test/python/integration/models.py]()
*   [test/python/integration/check_models_in_sync.py]()

### Python Test Execution Flow

The main Python test entry point is `test/python/test_onnxruntime_genai.py`. This script parses arguments, determines available execution providers, downloads necessary models, and then executes the API, builder, and E2E tests.

```mermaid
graph TD
    A[test/python/test_onnxruntime_genai.py] --> B{Parse Arguments & Detect EPs}
    B --> C{Download Models for EPs}
    C --> D[run_onnxruntime_genai_api_tests]
    D --> E[test_onnxruntime_genai_api.py]
    D --> F[test/python/builder/*]
    D --> G[test/python/models/*]
    C --> H{If --e2e flag is set}
    H --> I[run_onnxruntime_genai_e2e_tests]
    I --> J[test_onnxruntime_genai_e2e.py]
    H --> K[run_graph_capture_models]
    K --> J
    J --> L[Whisper E2E Test]
    J --> M[Tool Calling E2E Test]
    J --> N[Basic Model Generation]
    J --> O[Graph Capture Model Validation]

    subgraph "Python Test Modules"
        E
        F
        G
        J
    end

    subgraph "Helper Functions (_test_utils.py)"
        P[is_next_token_argmax_batch_dependent]
        Q[is_greedy_argmax_batch_dependent]
        R[assert_cross_shape_output_compatible]
        S[register_plugin_ep]
    end

    J --> P
    J --> Q
    J --> R
    A --> S
```
**Diagram: Python Test Execution Flow**

Sources:
*   [test/python/test_onnxruntime_genai.py]()
*   [test/python/_test_utils.py]()

## Synthetic Model Generators

The `test/python/create` directory contains scripts for generating synthetic models. These models are simplified versions designed to test specific functionalities or architectural patterns without the overhead of large, real-world models.

*   **Synthetic Hybrid Model**: `test/python/create/create_synthetic_hybrid_model.py` generates a synthetic hybrid model. This model is used for testing scenarios involving both encoder and decoder components or specific state management patterns.
    *   The generated model assets are typically found in `test/models/engine/synthetic-hybrid/`, including `decoder.onnx` [test/models/engine/synthetic-hybrid/decoder.onnx]() and `genai_config.json` [test/models/engine/synthetic-hybrid/genai_config.json]().
*   **Synthetic Composite Model**: `test/python/create/create_synthetic_composite_model.py` creates a synthetic composite model, often used to test pipeline models or complex model compositions.
    *   Its assets are located in `test/models/engine/synthetic-composite/`, with `decoder.onnx` [test/models/engine/synthetic-composite/decoder.onnx]() and `genai_config.json` [test/models/engine/synthetic-composite/genai_config.json]().

These synthetic models are crucial for isolating and testing specific features of the ONNX Runtime GenAI engine, especially in the context of the `Engine` subsystem.

Sources:
*   [test/python/create/create_synthetic_hybrid_model.py]()
*   [test/models/engine/synthetic-hybrid/genai_config.json]()
*   [test/models/engine/synthetic-hybrid/decoder.onnx]()
*   [test/python/create/create_synthetic_composite_model.py]()
*   [test/models/engine/synthetic-composite/genai_config.json]()
*   [test/models/engine/synthetic-composite/decoder.onnx]()

## Per-EP Requirements Files

To manage dependencies for different execution providers (EPs), the `test/python` directory contains subdirectories for each EP (e.g., `cpu`, `cuda`, `directml`, `webgpu`, `macos`). Within these, `requirements.txt` files specify the Python packages required for testing with that particular EP.

For example:
*   `test/python/cpu/ort/requirements.txt` specifies `onnxruntime` for CPU.
*   `test/python/cuda/ort/requirements.txt` specifies `onnxruntime` for CUDA [test/python/cuda/ort/requirements.txt:1]().
*   `test/python/directml/torch/requirements.txt` specifies `torch` for DirectML [test/python/directml/torch/requirements.txt:2]().
*   `test/python/macos/ort/requirements.txt` specifies `onnxruntime` for macOS [test/python/macos/ort/requirements.txt:1]().
*   `test/python/macos/torch/requirements.txt` specifies `torch` for macOS [test/python/macos/torch/requirements.txt:2]().
*   `test/python/webgpu/torch/requirements.txt` would contain `torch` dependencies for WebGPU.

The main `test/python/requirements.txt` [test/python/requirements.txt]() lists common dependencies like `pytest`, `numpy`, `onnx`, and `transformers`.

Sources:
*   [test/python/requirements.txt]()
*   [test/python/cpu/ort/requirements.txt]()
*   [test/python/cuda/ort/requirements.txt:1]()
*   [test/python/directml/torch/requirements.txt:2]()
*   [test/python/macos/ort/requirements.txt:1]()
*   [test/python/macos/torch/requirements.txt:2]()
*   [test/python/webgpu/torch/requirements.txt]()

## Test Model Assets

The `test/models` directory stores various model assets used by the test infrastructure. These include:
*   **Synthetic Models**: As mentioned above, models generated by `test/python/create` scripts are stored here.
*   **Pre-built Models**: For integration tests, pre-built ONNX models (often quantized) are downloaded or generated and placed in this directory structure, organized by model name, precision, and execution provider (e.g., `test/models/qwen-2.5-0.5b/int4/cpu`).
*   **Configuration Files**: `genai_config.json` files accompany these models, defining their specific configurations for ONNX Runtime GenAI.

These model assets are critical for running realistic tests and ensuring compatibility with various model types and configurations.

## CI/CD Integration

The testing infrastructure is tightly integrated with the CI/CD pipeline, defined in `.pipelines/`.
*   **Integration Test Job**: `.pipelines/stages/jobs/integration-test-job.yml` defines the Azure DevOps job for running integration tests. This job is parameterized by architecture, execution provider, operating system, and model.
    *   It downloads the Python wheel artifact, fetches models using `integration-fetch-models-step.yml`, and then executes `pytest` using `integration-pytest-step.yml`.
    *   The job dynamically determines the build pool based on the OS and EP (e.g., `onnxruntime-ado-ubuntu-A10-NV32` for CUDA on Linux [.pipelines/stages/jobs/integration-test-job.yml:27-27](), `onnxruntime-Win2022-GPU-A10` for CUDA/WebGPU on Windows [.pipelines/stages/jobs/integration-test-job.yml:32-32]()).
    *   It also handles downloading CUDA runtime for Windows CUDA tests [.pipelines/stages/jobs/integration-test-job.yml:75-87]().

```mermaid
graph TD
    A[CI/CD Pipeline] --> B[.pipelines/stages/jobs/integration-test-job.yml]
    B --> C{Parameters: arch, ep, os, model, py_dot_ver}
    C --> D[Download Python Wheel Artifact]
    C --> E[integration-fetch-models-step.yml]
    E --> F[Download Test Models]
    F --> G[test/models/]
    C --> H[integration-pytest-step.yml]
    H --> I[Install Python Dependencies]
    H --> J[Run pytest]
    J --> K[test/python/test_onnxruntime_genai.py]
    K --> L[test/python/test_onnxruntime_genai_e2e.py]
    K --> M[test/python/builder/*]
    K --> N[test/python/integration/*]
    K --> O[test/python/create/*]

    subgraph "Test Execution"
        I
        J
        K
        L
        M
        N
        O
    end
```
**Diagram: CI/CD Integration Test Flow**

Sources:
*   [.pipelines/stages/jobs/integration-test-job.yml]()
*   [.pipelines/stages/jobs/integration-test-job.yml:27-27]()
*   [.pipelines/stages/jobs/integration-test-job.yml:32-32]()
*   [.pipelines/stages/jobs/integration-test-job.yml:75-87]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/csharp/NativeMethods.cs](src/csharp/NativeMethods.cs)
- [src/ort_genai.h](src/ort_genai.h)
- [src/ort_genai_c.cpp](src/ort_genai_c.cpp)
- [src/ort_genai_c.h](src/ort_genai_c.h)
- [src/python/python.cpp](src/python/python.cpp)
- [test/csharp/TestOnnxRuntimeGenAIAPI.cs](test/csharp/TestOnnxRuntimeGenAIAPI.cs)
- [test/python/test_onnxruntime_genai_api.py](test/python/test_onnxruntime_genai_api.py)

</details>





This document provides a comprehensive reference of the ONNX Runtime GenAI API across multiple language bindings. It covers the tiered architecture, core components, and how to use them across C, C++, Python, C#, Java, and Objective-C.

## API Architecture Overview

The ONNX Runtime GenAI API follows a tiered design to ensure stability, performance, and easy binding to multiple languages. The core logic is implemented in C++, exposed via a stable C API, and then wrapped in higher-level language-specific bindings.

```mermaid
graph TD
    subgraph "Native Core"
        core["C++ Internal Implementation"]
    end

    subgraph "Tier 1: Stable Bridge"
        c_api["C API (ort_genai_c.h)"]
    end

    subgraph "Tier 2: Wrappers"
        cpp_raii["C++ RAII (ort_genai.h)"]
        py_bind["Python (pybind11)"]
        cs_bind["C# (P/Invoke)"]
        java_bind["Java (JNI)"]
        objc_bind["Objective-C"]
    end

    core --> c_api
    c_api --> cpp_raii
    c_api --> py_bind
    c_api --> cs_bind
    c_api --> java_bind
    c_api --> objc_bind

    style core stroke-dasharray: 5 5
```
Sources: [src/ort_genai_c.h:1-83](), [src/ort_genai.h:17-20](), [src/python/python.cpp:3-8](), [src/csharp/NativeMethods.cs:28-108]()

## Core Components and Relationships

The API is centered around a few primary entities that manage the lifecycle of a generative AI inference session.

```mermaid
classDiagram
    class OgaConfig {
        +AppendProvider(name)
        +SetProviderOption(name, value)
    }
    class OgaModel {
        +Create(config)
    }
    class OgaTokenizer {
        +Encode(text)
        +Decode(tokens)
    }
    class OgaGeneratorParams {
        +SetSearchOption(key, value)
    }
    class OgaGenerator {
        +AppendTokens(tokens)
        +GenerateNextToken()
        +IsDone()
    }
    
    OgaConfig --> OgaModel : initializes
    OgaModel --> OgaTokenizer : creates
    OgaModel --> OgaGeneratorParams : creates
    OgaModel --> OgaGenerator : executes on
    OgaGeneratorParams --> OgaGenerator : configures
```
Sources: [src/ort_genai_c.h:62-82](), [src/ort_genai.h:159-460]()

### Global Lifecycle
The library requires explicit initialization and shutdown to manage ONNX Runtime globals safely.
*   **C API**: `OgaShutdown()` must be called before process exit [src/ort_genai_c.h:149-149]().
*   **C++ API**: Handled by the `OgaHandle` RAII wrapper [src/ort_genai.h:671-683]().
*   **C# API**: Managed via the `OgaHandle` `IDisposable` class [src/csharp/NativeMethods.cs:165-166]().

## Tiered API Reference

### 4.1 C/C++ API
The C API (`ort_genai_c.h`) is the source of truth for all external bindings. It uses opaque handles (e.g., `OgaModel*`) and returns `OgaResult*` for error handling [src/ort_genai_c.cpp:93-119](). The C++ API (`ort_genai.h`) is a header-only RAII wrapper that converts C-style errors into C++ exceptions [src/ort_genai.h:65-69]().

For details, see [C/C++ API](#4.1).

### 4.2 Python API
The Python binding is implemented using `pybind11` [src/python/python.cpp:3-5](). it provides seamless integration with NumPy arrays for input tokens and logits [src/python/python.cpp:161-175](). It also supports advanced features like the constrained generation interface (Guidance).

For details, see [Python API](#4.2).

### 4.3 C# API
The C# API uses P/Invoke to call into the native library via the `NativeMethods` class [src/csharp/NativeMethods.cs:11-21](). It provides high-level classes like `Generator`, `Model`, and `Tokenizer` that implement `IDisposable` [src/csharp/NativeMethods.cs:99-99](). It also includes an `OnnxRuntimeGenAIChatClient` for integration with `Microsoft.Extensions.AI`.

For details, see [C# API](#4.3).

### 4.4 Java API
The Java API provides JNI-based bindings primarily targeting Android and server-side Java applications. It mirrors the core classes (`Model`, `Tokenizer`, `Generator`) and provides a `SimpleGenAI` helper for rapid prototyping.

For details, see [Java API](#4.4).

### 4.5 Objective-C API
The Objective-C API provides a native wrapper for Apple platforms (iOS/macOS). It wraps the C API into Objective-C classes (e.g., `OGAModel`, `OGAGenerator`) and is typically distributed as an XCFramework.

For details, see [Objective-C API](#4.5).

## Search Options Reference

All language bindings allow configuring the generation process through `GeneratorParams`. Common options include:

| Option | Type | Description |
| :--- | :--- | :--- |
| `max_length` | int | Maximum tokens to generate |
| `do_sample` | bool | Enable sampling (Top-P/Top-K) |
| `temperature` | float | Soften probability distribution |
| `top_p` | float | Nucleus sampling threshold |
| `top_k` | int | Sample from top K tokens |

Sources: [src/ort_genai_c.h:296-320](), [src/python/python.cpp:181-200](), [src/csharp/NativeMethods.cs:101-105]()

## Multi-Modal Support
The API supports Vision-Language and Audio-Language models through the `MultiModalProcessor`.
*   **C++**: `OgaMultiModalProcessor::Create(*model)` [src/ort_genai.h:553-557]().
*   **Python**: `og.MultiModalProcessor(model)` [src/python/python.cpp:440-460]().
*   **C#**: `new MultiModalProcessor(model)` [src/csharp/NativeMethods.cs:390-390]()

Sources: [src/ort_genai_c.h:730-770](), [src/ort_genai.h:553-610]()

---

# Page: C/C++ API

# C/C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engine_c_api_spec.md](docs/engine_c_api_spec.md)
- [docs/paged_attention_engine.md](docs/paged_attention_engine.md)
- [src/csharp/NativeMethods.cs](src/csharp/NativeMethods.cs)
- [src/engine/engine.cpp](src/engine/engine.cpp)
- [src/engine/engine.h](src/engine/engine.h)
- [src/engine/request.cpp](src/engine/request.cpp)
- [src/engine/request.h](src/engine/request.h)
- [src/engine/scheduled_requests.cpp](src/engine/scheduled_requests.cpp)
- [src/engine/scheduled_requests.h](src/engine/scheduled_requests.h)
- [src/ort_genai.h](src/ort_genai.h)
- [src/ort_genai_c.cpp](src/ort_genai_c.cpp)
- [src/ort_genai_c.h](src/ort_genai_c.h)
- [src/python/python.cpp](src/python/python.cpp)
- [test/cpp/c_api_tests.cpp](test/cpp/c_api_tests.cpp)
- [test/cpp/engine/engine_run_tests.cpp](test/cpp/engine/engine_run_tests.cpp)
- [test/cpp/engine/engine_test_doubles.h](test/cpp/engine/engine_test_doubles.h)
- [test/cpp/engine/request_lifecycle_tests.cpp](test/cpp/engine/request_lifecycle_tests.cpp)
- [test/csharp/TestOnnxRuntimeGenAIAPI.cs](test/csharp/TestOnnxRuntimeGenAIAPI.cs)
- [test/python/test_onnxruntime_genai_api.py](test/python/test_onnxruntime_genai_api.py)

</details>



This document provides a comprehensive overview of the ONNX Runtime GenAI C and C++ APIs. It covers the API structure, core components, usage patterns, and memory management. The C API provides a stable ABI for interfacing with the library, while the C++ API offers a modern, resource-safe wrapper around the C API.

For information about higher-level language bindings, see [Python API](#4.2) and [C# API](#4.3).

## Overview

The ONNX Runtime GenAI C/C++ API enables developers to integrate large language models (LLMs) and other generative AI models directly into C/C++ applications. The API is designed with the following principles:

1.  **Stability**: The C API provides a stable ABI that won't change across minor versions.
2.  **Safety**: The C++ API provides RAII-based resource management.
3.  **Performance**: Direct access to the inference engine without additional language overhead.
4.  **Flexibility**: Support for various model types, execution providers, and generation strategies.

### API Architecture Diagram

The following diagram illustrates the relationship between the low-level C API and the C++ RAII wrapper, as well as their connection to the internal implementation.

**Natural Language to Code Entity Bridge: API Layers**
```mermaid
graph TD
    subgraph "Public API Space"
        c_api["C API (ort_genai_c.h)"]
        cpp_api["C++ API (ort_genai.h)"]
        
        cpp_api -- "Wraps" --> c_api
    end
    
    subgraph "Internal Implementation Space"
        oga_abstract["OgaAbstract (src/ort_genai_c.cpp)"]
        gen_impl["Generators Namespace (src/generator/generators.h)"]
        model_impl["Generators::Model (src/models/model.h)"]
        
        c_api -- "Casts to" --> oga_abstract
        oga_abstract -- "Inherits from" --> gen_impl
        gen_impl -- "Uses" --> model_impl
    end
    
    subgraph "Application Space"
        c_apps["C Applications"]
        cpp_apps["C++ Applications"]
        
        c_apps -- "Calls Oga*" --> c_api
        cpp_apps -- "Uses OgaModel::Create" --> cpp_api
    end
```
Sources: [src/ort_genai_c.h:36-102](), [src/ort_genai.h:17-42](), [src/ort_genai_c.cpp:73-119]()

## API Structure

The API is organized into several key components that manage the lifecycle of a generative AI request, from configuration to token generation.

**Natural Language to Code Entity Bridge: Component Interaction**
```mermaid
graph LR
    subgraph "Model Management"
        config["OgaConfig (OgaCreateConfig)"]
        model["OgaModel (OgaCreateModel)"]
        settings["OgaRuntimeSettings (OgaCreateRuntimeSettings)"]
        
        config --> model
        settings --> model
    end
    
    subgraph "Text Generation"
        gen_params["OgaGeneratorParams (OgaCreateGeneratorParams)"]
        generator["OgaGenerator (OgaCreateGenerator)"]
        sequences["OgaSequences (OgaCreateSequences)"]
        
        model --> gen_params
        gen_params --> generator
        model --> generator
        sequences --> generator
    end
    
    subgraph "Tokenization"
        tokenizer["OgaTokenizer (OgaCreateTokenizer)"]
        tok_stream["OgaTokenizerStream (OgaCreateTokenizerStream)"]
        
        model --> tokenizer
        tokenizer --> tok_stream
    end
    
    subgraph "Engine & Request (Server Scenario)"
        engine["OgaEngine (OgaCreateEngine)"]
        request["OgaRequest (OgaCreateRequest)"]
        req_options["OgaRequestOptions (OgaCreateRequestOptions)"]
        turn_options["OgaTurnOptions (OgaCreateTurnOptions)"]
        
        model --> engine
        engine --> request
        req_options --> request
        turn_options --> request
    end
```
Sources: [src/ort_genai_c.h:62-88](), [src/ort_genai.h:159-452](), [src/ort_genai_c.cpp:94-119]()

## C API

The C API is defined in `ort_genai_c.h` and provides a stable ABI. All functions follow a consistent pattern:

1.  Functions that can fail return an `OgaResult*`.
2.  Objects are created via `OgaCreate*` and destroyed via `OgaDestroy*`.
3.  The API uses `OGA_API_CALL` for platform-specific calling conventions [src/ort_genai_c.h:25-34]().

### Core Data Types

The C API uses opaque handles. Internally, these handles are defined as structs that inherit from internal C++ implementation types and an `OgaAbstract` base to prevent accidental value copying [src/ort_genai_c.cpp:73-119]().

| Type | Description | Internal Base (src/ort_genai_c.cpp) |
| :--- | :--- | :--- |
| `OgaModel` | Represents a loaded model | `Generators::Model` |
| `OgaGenerator` | The stateful generation engine | `Generators::Generator` |
| `OgaTokenizer` | Text to token conversion | `Generators::Tokenizer` |
| `OgaConfig` | Model and session configuration | `Generators::Config` |
| `OgaEngine` | Server-side batching engine | `Generators::Engine` |
| `OgaRequest` | Individual request for the Engine | `Generators::Request` |
| `OgaTensor` | N-dimensional data wrapper | `Generators::Tensor` |
| `OgaRequestOptions` | Options for creating an `OgaRequest` | `Generators::RequestOptions` |
| `OgaTurnOptions` | Options for a single turn of generation within an `OgaRequest` | `Generators::TurnOptions` |
| `OgaEngineEvent` | Event generated by the `OgaEngine` | `Generators::EngineEvent` |
| `OgaEngineEventBuffer` | Buffer for `OgaEngineEvent`s | `Generators::EngineEventBuffer` |

Sources: [src/ort_genai_c.h:62-88](), [src/ort_genai_c.cpp:94-119]()

### Error Handling and Lifecycle

The `OgaResult` type captures exception messages from the internal C++ core and exposes them via `OgaResultGetError` [src/ort_genai_c.cpp:103]().

**Global Lifecycle**: Callers must invoke `OgaShutdown()` before process exit to release GenAI-owned ONNX Runtime globals. Failure to do so may result in crashes during static destruction [src/ort_genai_c.h:149]().

Sources: [src/ort_genai_c.h:149](), [src/ort_genai_c.cpp:39-40]()

## C++ API

The C++ API in `ort_genai.h` is a zero-cost RAII wrapper. It uses `std::unique_ptr` with custom deleters that call the corresponding C API `OgaDestroy*` functions [src/ort_genai.h:19-42]().

### Resource Management Pattern

C++ classes use the `OgaAbstract` struct to delete default constructors and copy assignments, ensuring objects are only handled via pointers [src/ort_genai.h:49-53]().

```cpp
struct OgaModel : OgaAbstract {
  static std::unique_ptr<OgaModel> Create(const char* config_path) {
    OgaModel* p;
    OgaCheckResult(OgaCreateModel(config_path, &p)); // Converts OgaResult to exception
    return std::unique_ptr<OgaModel>(p);
  }
  static void operator delete(void* p) { OgaDestroyModel(reinterpret_cast<OgaModel*>(p)); }
};
```
Sources: [src/ort_genai.h:214-214]()

### Exception Mapping

The `OgaCheckResult` inline function converts non-null `OgaResult*` pointers into `std::runtime_error` exceptions, automatically cleaning up the result object [src/ort_genai.h:61-66]().

## Core Workflows

### Text Generation Workflow

The generation process is driven by the `OgaGenerator` (or `Generator` in C++).

1.  **Initialize**: Load `OgaModel` and `OgaTokenizer`.
2.  **Params**: Create `OgaGeneratorParams` from the model and set options (e.g., `max_length`).
3.  **Generator**: Create the `OgaGenerator`.
4.  **Loop**: Call `AppendTokenSequences` then loop `GenerateNextToken` until `IsDone` returns true.

Sources: [src/ort_genai.h:21-42](), [test/python/test_onnxruntime_genai_api.py:171-189]()

### Engine and Request Workflow

For server-side scenarios requiring continuous batching and concurrent request handling, the `OgaEngine` and `OgaRequest` objects are used.

1.  **Create Engine**: Instantiate `OgaEngine` from an `OgaModel`.
2.  **Create Request**: Create `OgaRequest` objects using `OgaEngineCreateRequest`. `OgaRequestOptions` can be used to set session-level parameters like `max_session_tokens`.
3.  **Begin Turn**: For each request, call `OgaRequestBeginTurn` with input tokens and `OgaTurnOptions` to specify turn-specific generation parameters (e.g., `max_generated_tokens`, `temperature`, `stop_strings`).
4.  **Run Engine**: Repeatedly call `OgaEngineRun` to process pending requests and generate tokens. Events are returned in an `OgaEngineEventBuffer`.
5.  **Process Events**: Iterate through the `OgaEngineEventBuffer` to retrieve generated tokens, turn completion status, and any errors.
6.  **Cancel/Close**: Use `OgaRequestCancelTurn` to stop a specific turn or `OgaEngineClose` to shut down the engine.

**Engine and Request Interaction**
```mermaid
graph TD
    A[OgaModel] --> B{OgaEngineCreate};
    B --> C[OgaEngine];
    C --> D{OgaEngineCreateRequest};
    D --> E[OgaRequest];
    E --> F{OgaRequestBeginTurn};
    F --> G[OgaEngineRun];
    G -- "Returns OgaEngineEventBuffer" --> H[Process Events];
    H -- "Generated Tokens, Finish Reasons" --> I[Application Logic];
    I -- "Continue or Cancel" --> F;
    I -- "Request Done" --> J[OgaRequestDestroy];
    C -- "Engine Shutdown" --> K[OgaEngineClose];
```
Sources: [docs/paged_attention_engine.md:13-20](), [src/engine/engine.h:148-164](), [src/engine/request.h:156-157](), [src/ort_genai_c.h:1020-1030](), [src/ort_genai_c.h:1040-1050]()

### Multi-Modal Processing

For Vision or Audio models, the `OgaMultiModalProcessor` is used to convert raw inputs (images/audio) into the `OgaNamedTensors` required by the model's embeddings layer.

```cpp
auto processor = OgaMultiModalProcessor::Create(*model);
auto images = OgaImages::Load("image.jpg");
auto named_tensors = processor->ProcessImages("Describe this image:", *images);
params->SetInputs(*named_tensors);
```
Sources: [src/ort_genai.h:510-527](), [src/ort_genai_c.h:682-690]()

## Memory and Device Abstraction

The API supports various hardware via the `DeviceInterface`. Internally, memory is managed through `DeviceBuffer` and `DeviceSpan<T>` [src/smartptrs.h:26-44]().

- **GpuMemory**: Managed via `cudaMalloc` and `cudaFreeHost` for CUDA-enabled builds [src/ort_genai_c.cpp:12-12]().
- **QnnMemory**: Uses shared memory allocators for NPU/GPU backends on Qualcomm platforms.

Sources: [src/smartptrs.h:92-103](), [src/ort_genai_c.cpp:12-12]()

## API Reference Summary

### Configuration and Model
| Function (C) | Method (C++) | Purpose |
| :--- | :--- | :--- |
| `OgaCreateConfig` | `OgaConfig::Create` | Loads `genai_config.json` |
| `OgaConfigAppendProvider` | `AppendProvider` | Adds EPs (e.g., "cuda", "dml") |
| `OgaCreateModel` | `OgaModel::Create` | Instantiates the model and session |

Sources: [src/ort_genai_c.h:219-250](), [src/ort_genai.h:159-214]()

### Tokenizer
| Function (C) | Method (C++) | Purpose |
| :--- | :--- | :--- |
| `OgaTokenizerEncode` | `Encode` | String to `OgaSequences` |
| `OgaTokenizerDecode` | `Decode` | Tokens to String |
| `OgaCreateTokenizerStream` | `OgaTokenizerStream::Create` | For incremental decoding |

Sources: [src/ort_genai_c.h:474-530](), [src/ort_genai.h:259-336]()

### Generator and Search
| Function (C) | Method (C++) | Purpose |
| :--- | :--- | :--- |
| `OgaGeneratorParamsSetSearchNumber` | `SetSearchOption` | Set params like `temperature` |
| `OgaGenerator_GenerateNextToken` | `GenerateNextToken` | Single step of inference |
| `OgaGenerator_IsDone` | `IsDone` | Check EOS or length limits |

Sources: [src/ort_genai_c.h:281-449](), [src/ort_genai.h:338-452]()

### Engine and Request
| Function (C) | Method (C++) | Purpose |
| :--- | :--- | :--- |
| `OgaCreateEngine` | `OgaEngine::Create` | Creates a new engine instance |
| `OgaEngineCreateRequest` | `OgaEngine::CreateRequest` | Creates a new request for the engine |
| `OgaRequestBeginTurn` | `OgaRequest::BeginTurn` | Starts a new generation turn for a request |
| `OgaEngineRun` | `OgaEngine::Run` | Executes a step of the engine, processing requests |
| `OgaEngineEventBufferGetEvent` | `OgaEngineEventBuffer::GetEvent` | Retrieves an event from the buffer |
| `OgaRequestCancelTurn` | `OgaRequest::CancelTurn` | Cancels an ongoing turn for a request |
| `OgaEngineClose` | `OgaEngine::Close` | Shuts down the engine and releases resources |

Sources: [src/ort_genai_c.h:1020-1030](), [src/ort_genai_c.h:1040-1050](), [src/ort_genai_c.h:1060-1070](), [src/ort_genai_c.h:1080-1090](), [src/ort_genai_c.h:1100-1110](), [src/ort_genai_c.h:1120-1130](), [src/ort_genai_c.h:1140-1150]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/csharp/NativeMethods.cs](src/csharp/NativeMethods.cs)
- [src/ort_genai.h](src/ort_genai.h)
- [src/ort_genai_c.cpp](src/ort_genai_c.cpp)
- [src/ort_genai_c.h](src/ort_genai_c.h)
- [src/python/package_description.md](src/python/package_description.md)
- [src/python/python.cpp](src/python/python.cpp)
- [src/python/setup.py.in](src/python/setup.py.in)
- [test/csharp/TestOnnxRuntimeGenAIAPI.cs](test/csharp/TestOnnxRuntimeGenAIAPI.cs)
- [test/python/_test_utils.py](test/python/_test_utils.py)
- [test/python/conftest.py](test/python/conftest.py)
- [test/python/test_onnxruntime_genai.py](test/python/test_onnxruntime_genai.py)
- [test/python/test_onnxruntime_genai_api.py](test/python/test_onnxruntime_genai_api.py)
- [test/python/test_onnxruntime_genai_e2e.py](test/python/test_onnxruntime_genai_e2e.py)

</details>



The Python API provides a high-level interface to the ONNX Runtime GenAI library, enabling you to load models, tokenize text, generate sequences, and process multimodal inputs. This document covers the key components and usage patterns of the Python API. For information about the C/C++ API, see [C/C++ API](#4.1).

## Overview

The Python API is implemented as a pybind11 wrapper around the C++ core library. It provides a pythonic interface to the underlying functionality while maintaining high performance through direct binding to the native implementation.

```mermaid
graph TD
    subgraph "ONNX Runtime GenAI Python API Structure"
        py_user["Python User Code"] --> python_api["onnxruntime_genai Python Module"]
        python_api --> pybind11["pybind11 Bindings"]
        pybind11 --> cpp_api["C/C++ Core Library"]
        cpp_api --> ort["ONNX Runtime"]
    end
```

Sources: [src/python/python.cpp:3-12](), [src/ort_genai.h:17-20]()

## Installation

The Python API is available through several PyPI packages, targeting different hardware backends:

| Package | Description |
|---------|-------------|
| `onnxruntime-genai` | Base package for CPU inference |
| `onnxruntime-genai-cuda` | Package with CUDA support for NVIDIA GPUs |
| `onnxruntime-genai-directml` | Package with DirectML support for Windows GPUs |
| `onnxruntime-genai-trt-rtx` | Package with TensorRT-RTX support for NVIDIA GPUs |
| `onnxruntime-genai-winml` | Package with WinML support for Windows devices |

Sources: [src/python/setup.py.in:23-41]()

## Core Components

### Class Hierarchy

The Python API exposes several key classes that mirror the underlying C++ implementation. The `PyGeneratorParams` and `PyGenerator` classes act as the primary interfaces for configuring and executing model inference.

```mermaid
graph TD
    subgraph "Core Python API Classes (Natural Language to Code Space)"
        "Configuration Object" --> PyConfig["og.Config"]
        "Model Instance" --> PyModel["og.Model"]
        "Tokenization Engine" --> PyTokenizer["og.Tokenizer"]
        "Search Parameters" --> PyGeneratorParams["og.GeneratorParams"]
        "Inference Loop" --> PyGenerator["og.Generator"]
        "Multi-Modal Processor" --> PyMultiModalProcessor["og.MultiModalProcessor"]
        "Engine for Batching" --> PyEngine["og.Engine"]
        "Engine Request" --> PyRequest["og.Request"]
        "Engine Request Options" --> PyRequestOptions["og.RequestOptions"]
        "Engine Turn Options" --> PyTurnOptions["og.TurnOptions"]
        "Engine Event Buffer" --> PyEngineEventBuffer["og.EngineEventBuffer"]
        
        PyConfig --> PyModel
        PyModel --> PyTokenizer
        PyModel --> PyGeneratorParams
        PyModel --> PyMultiModalProcessor
        PyGeneratorParams --> PyGenerator
        PyEngine --> PyRequest
        PyRequestOptions --> PyRequest
        PyTurnOptions --> PyRequest
        PyEngine --> PyEngineEventBuffer
    end
```

Sources: [src/python/python.cpp:174-180](), [src/python/python.cpp:370-384](), [src/python/python.cpp:398-405](), [src/python/python.cpp:440-447](), [src/python/python.cpp:450-457](), [src/python/python.cpp:460-467]()

### Configuration and Model Loading

The starting point for using the API is to load a model. The `Config` class allows customizing execution providers and other runtime options before loading the `Model`.

```python
import onnxruntime_genai as og

# Direct model loading with default config
model = og.Model("path/to/model_directory")

# Or with custom configuration
config = og.Config("path/to/model_directory")
config.clear_providers()
config.append_provider("cuda")
config.set_provider_option("cuda", "device_id", "0")
model = og.Model(config)
```

Sources: [src/python/python.cpp:370-374](), [src/python/python.cpp:376-382](), [test/python/test_onnxruntime_genai_api.py:49-58]()

### Text Generation Workflow

The typical text generation workflow involves setting search options via `GeneratorParams` and executing the loop via `Generator`.

```mermaid
sequenceDiagram
    participant Application
    participant Model as "og.Model"
    participant Tokenizer as "og.Tokenizer"
    participant GeneratorParams as "og.GeneratorParams"
    participant Generator as "og.Generator"
    
    Application->>Model: model = og.Model("path/to/model")
    Application->>Tokenizer: tokenizer = og.Tokenizer(model)
    Application->>GeneratorParams: params = og.GeneratorParams(model)
    Application->>GeneratorParams: params.set_search_options(max_length=100, ...)
    Application->>Generator: generator = og.Generator(model, params)
    
    Application->>Tokenizer: tokens = tokenizer.encode("prompt text")
    Application->>Generator: generator.append_tokens(tokens)
    
    loop Until generator.is_done()
        Application->>Generator: generator.generate_next_token()
    end
    
    Application->>Generator: sequence = generator.get_sequence(0)
    Application->>Tokenizer: text = tokenizer.decode(sequence)
```

Sources: [test/python/test_onnxruntime_genai_api.py:149-185](), [src/ort_genai.h:21-42]()

## API Reference

### Model and Config Classes

The `Model` class represents a loaded ONNX model. The `Config` class handles the `genai_config.json` and provider-specific overlays.

- `og.Config(path)`: Creates a configuration object from a directory [src/python/python.cpp:370-374]().
- `og.Model(config)`: Loads the model using the provided config or path [src/python/python.cpp:376-382]().
- `config.overlay(json_string)`: Overlays JSON configuration [src/ort_genai.h:183-185]().

### Tokenizer and MultiModalProcessor

- `og.Tokenizer(model)`: Creates a tokenizer associated with the model [src/python/python.cpp:347-350]().
- `tokenizer.encode(text)`: Converts string to `np.array` of token IDs [src/python/python.cpp:352-354]().
- `og.MultiModalProcessor(model)`: Handles Vision/Audio inputs [src/python/python.cpp:398-405]().
- `processor.decode(sequence)`: Decodes tokens back to text, supporting multi-modal models [src/python/python.cpp:430-432]().

### Generator and GeneratorParams

- `og.GeneratorParams(model)`: Creates parameters for generation [src/python/python.cpp:174-180]().
- `params.set_search_options(**kwargs)`: Sets options like `max_length`, `top_p`, `temperature` [src/python/python.cpp:181-208]().
- `og.Generator(model, params)`: Initializes the generation state [src/python/python.cpp:384-387]().
- `generator.generate_next_token()`: Computes logits and selects the next token [src/python/python.cpp:390-392]().
- `generator.get_logits()`: Returns the current logits as a NumPy array for manual manipulation [src/python/python.cpp:394-396]().

### Engine API

The `Engine` API provides server-side batching capabilities for concurrent requests.

- `og.Engine(config)`: Creates an engine instance from a configuration [src/python/python.cpp:440-447]().
- `og.Request(engine, request_options, turn_options)`: Creates a request for the engine [src/python/python.cpp:450-457]().
- `og.RequestOptions()`: Options for a request, such as `max_sequence_length` [src/ort_genai_c.h:1600-1601]().
- `og.TurnOptions()`: Options for a single turn of generation, such as `max_generated_tokens` [src/ort_genai_c.h:1620-1621]().
- `engine.add_request(request)`: Adds a request to the engine's queue [src/python/python.cpp:460-467]().
- `engine.decode_next_batch()`: Processes the next batch of requests [src/python/python.cpp:470-472]().
- `engine.get_events()`: Retrieves events from the engine's event buffer [src/python/python.cpp:474-476]().

Sources: [src/ort_genai_c.h:111-119](), [src/ort_genai_c.h:1600-1601](), [src/ort_genai_c.h:1620-1621](), [src/python/python.cpp:440-476]()

## NumPy and Float16 Integration

The Python API uses pybind11's NumPy integration to bridge data between Python and C++. It includes a specialized `npy_format_descriptor` for `Ort::Float16_t` to support `float16` tensors natively.

```mermaid
graph LR
    subgraph "Data Conversion Layer"
        NP["NumPy Array (float16/int32)"] -- "ToOgaTensor()" --> OGA["OgaTensor (C++)"]
        OGA -- "ToPython()" --> NP
        
        T_TYPE["ONNXTensorElementDataType"] -- "ToNumpyType()" --> NP_DTYPE["np.dtype"]
        NP_DTYPE -- "ToTensorType()" --> T_TYPE
    end
```

Sources: [src/python/python.cpp:13-29](), [src/python/python.cpp:52-81](), [src/python/python.cpp:127-145]()

## Constrained Generation (Guidance)

The Python API supports constrained generation using the Guidance (LLGuidance) interface. This allows forcing the model to follow a specific JSON schema, regex, or Lark grammar.

- **Types Supported**: `json_schema`, `regex`, `lark_grammar` [src/ort_genai_c.cpp:15-15]().
- **Implementation**: The `ConstrainedLogitsProcessor` computes a bitmask of allowed tokens for the next step [src/ort_genai_c.cpp:15-15]().
- **Usage**: Pass `guidance_type` and `guidance_data` to `set_search_options` in `GeneratorParams`.

Sources: [src/ort_genai_c.cpp:15-15](), [src/ort_genai.h:10-10]()

## Hardware Acceleration Availability

Users can query available execution providers through global module functions:

- `og.is_cuda_available()`
- `og.is_dml_available()`
- `og.is_rocm_available()`
- `og.is_openvino_available()`
- `og.is_webgpu_available()`

Sources: [src/python/python.cpp:481-489](), [test/python/test_onnxruntime_genai_api.py:28-42]()

## Logging and Callbacks

The API allows redirecting internal C++ logs to Python callbacks or files.

```python
def my_callback(msg):
    print(f"GenAI Log: {msg}")

og.set_log_callback(my_callback)
og.set_log_options(enabled=True, generate_next_token=True)
```

Sources: [src/python/python.cpp:264-273](), [test/python/test_onnxruntime_genai_api.py:60-68]()

---

# Page: C# API

# C# API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuget/MANAGED_PACKAGE.md](nuget/MANAGED_PACKAGE.md)
- [nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec](nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec)
- [nuget/PACKAGE.md](nuget/PACKAGE.md)
- [src/csharp/Adapters.cs](src/csharp/Adapters.cs)
- [src/csharp/Audios.cs](src/csharp/Audios.cs)
- [src/csharp/Config.cs](src/csharp/Config.cs)
- [src/csharp/Exceptions.cs](src/csharp/Exceptions.cs)
- [src/csharp/Generator.cs](src/csharp/Generator.cs)
- [src/csharp/GeneratorParams.cs](src/csharp/GeneratorParams.cs)
- [src/csharp/Images.cs](src/csharp/Images.cs)
- [src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj](src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj)
- [src/csharp/Model.cs](src/csharp/Model.cs)
- [src/csharp/MultiModalProcessor.cs](src/csharp/MultiModalProcessor.cs)
- [src/csharp/OnnxRuntimeGenAIChatClient.cs](src/csharp/OnnxRuntimeGenAIChatClient.cs)
- [src/csharp/OnnxRuntimeGenAIChatClientOptions.cs](src/csharp/OnnxRuntimeGenAIChatClientOptions.cs)
- [src/csharp/Result.cs](src/csharp/Result.cs)
- [src/csharp/Sequences.cs](src/csharp/Sequences.cs)
- [src/csharp/Tensor.cs](src/csharp/Tensor.cs)
- [src/csharp/Tokenizer.cs](src/csharp/Tokenizer.cs)
- [src/csharp/TokenizerStream.cs](src/csharp/TokenizerStream.cs)
- [src/csharp/Utils.cs](src/csharp/Utils.cs)
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java](src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java)
- [src/java/src/main/native/ai_onnxruntime_genai_Tokenizer.cpp](src/java/src/main/native/ai_onnxruntime_genai_Tokenizer.cpp)
- [src/java/src/test/java/ai/onnxruntime/genai/TokenizerTest.java](src/java/src/test/java/ai/onnxruntime/genai/TokenizerTest.java)
- [src/objectivec/include/ort_genai_objc.h](src/objectivec/include/ort_genai_objc.h)
- [src/objectivec/oga_tokenizer.mm](src/objectivec/oga_tokenizer.mm)
- [src/objectivec/test/ort_genai_api_test.mm](src/objectivec/test/ort_genai_api_test.mm)
- [test/csharp/Microsoft.ML.OnnxRuntimeGenAI.Tests.csproj](test/csharp/Microsoft.ML.OnnxRuntimeGenAI.Tests.csproj)
- [tools/nuget/generate_nuspec_for_native_nuget.py](tools/nuget/generate_nuspec_for_native_nuget.py)

</details>



The C# API for ONNX Runtime GenAI provides a managed wrapper around the native implementation, enabling .NET applications to leverage generative AI models with a consistent, idiomatic interface. This page documents the C# bindings, their integration with `Microsoft.Extensions.AI`, and provides guidance on common usage patterns.

## Architecture Overview

The C# API is designed with a resource management pattern that wraps the underlying native objects with managed classes that implement `IDisposable` [src/csharp/Model.cs:9-12](). The API is structured to follow a logical workflow from model loading to text generation, with clear separation of concerns between configuration, tokenization, and generation.

```mermaid
graph TD
    subgraph "C# API (Microsoft.ML.OnnxRuntimeGenAI)"
        model["Model"]
        config["Config"]
        tokenizer["Tokenizer"]
        generator["Generator"]
        genParams["GeneratorParams"]
        tokenizerStream["TokenizerStream"]
        sequences["Sequences"]
        tensor["Tensor"]
        multimodal["MultiModalProcessor"]
        adapters["Adapters"]
        chatClient["OnnxRuntimeGenAIChatClient"]
        ogaHandle["OgaHandle"]
    end
    
    subgraph "Native Layer (P/Invoke)"
        native["NativeMethods (onnxruntime-genai.dll)"]
    end
    
    subgraph "External Integration"
        msExtAI["Microsoft.Extensions.AI.Abstractions"]
    end
    
    config --> model
    model --> tokenizer
    model --> generator
    model --> multimodal
    model --> adapters
    
    genParams --> generator
    tokenizer --> tokenizerStream
    tokenizer --> sequences
    
    chatClient --> model
    chatClient --> tokenizer
    chatClient --> generator
    chatClient --> genParams
    
    model --> native
    tokenizer --> native
    generator --> native
    genParams --> native
    tokenizerStream --> native
    sequences --> native
    tensor --> native
    multimodal --> native
    adapters --> native
    ogaHandle --> native
    
    msExtAI --> chatClient
```

Sources: 
- [src/csharp/Model.cs:9-24]()
- [src/csharp/Tokenizer.cs:9-18]()
- [src/csharp/Generator.cs:8-16]()
- [src/csharp/GeneratorParams.cs:11-18]()
- [src/csharp/OnnxRuntimeGenAIChatClient.cs:19-35]()
- [src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj:121-123]()
- [src/csharp/Utils.cs:9-14]()

## Core Components

### Model and Configuration

The foundation of the API starts with loading and configuring a model. Models can be initialized directly from a path or via a `Config` object for advanced provider settings [src/csharp/Model.cs:14-22]().

```mermaid
classDiagram
    class Model {
        +Model(string modelPath)
        +Model(Config config)
        +string GetModelType()
        +Dispose()
    }
    
    class Config {
        +Config(string modelPath)
        +ClearProviders()
        +AppendProvider(string providerName)
        +SetProviderOption(string provider, string option, string value)
        +Dispose()
    }
    
    Config --> Model : used by
```

Sources:
- [src/csharp/Model.cs:9-38]()
- [src/csharp/Config.cs:9-12]()

### Tokenization

Text processing is handled through the `Tokenizer` and related classes. It supports batch encoding, chat templates, and streaming token-by-token decoding [src/csharp/Tokenizer.cs:19-149]().

```mermaid
classDiagram
    class Tokenizer {
        +Tokenizer(Model model)
        +Tokenizer(Config config)
        +Tokenizer(string modelPath)
        +Sequences EncodeBatch(string[] strings)
        +string[] DecodeBatch(Sequences sequences)
        +Sequences Encode(string str)
        +string Decode(ReadOnlySpan<int> sequence)
        +string ApplyChatTemplate(string template_str, string messages, string tools, bool add_generation_prompt)
        +int GetBosTokenId()
        +ReadOnlySpan<int> GetEosTokenIds()
        +int GetPadTokenId()
        +int GetBotTokenId()
        +int GetEotTokenId()
        +int GetBorTokenId()
        +int GetEorTokenId()
        +TokenizerStream CreateStream()
        +void UpdateOptions(Dictionary<string, string> options)
        +Dispose()
    }
    
    class TokenizerStream {
        +string Decode(int token)
        +Dispose()
    }
    
    class Sequences {
        +ulong NumSequences
        +void Append(int token, ulong sequenceIndex)
        +ReadOnlySpan<int> this[ulong sequenceIndex]
        +Dispose()
    }
    
    Tokenizer --> TokenizerStream : creates
    Tokenizer --> Sequences : produces
```

Sources:
- [src/csharp/Tokenizer.cs:9-193]()
- [src/csharp/TokenizerStream.cs:8-15]()
- [src/csharp/Sequences.cs:8-72]()
- [src/java/src/test/java/ai/onnxruntime/genai/TokenizerTest.java:24-36]()
- [src/java/src/test/java/ai/onnxruntime/genai/TokenizerTest.java:40-47]()
- [src/java/src/test/java/ai/onnxruntime/genai/TokenizerTest.java:53-57]()
- [src/java/src/test/java/ai/onnxruntime/genai/TokenizerTest.java:63-73]()
- [src/java/src/test/java/ai/onnxruntime/genai/TokenizerTest.java:78-82]()
- [src/java/src/test/java/ai/onnxruntime/genai/TokenizerTest.java:87-125]()
- [src/java/src/test/java/ai/onnxruntime/genai/TokenizerTest.java:130-140]()
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:10-42]()
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:51-69]()
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:78-84]()
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:93-102]()
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:110-116]()
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:124-130]()
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:138-144]()
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:152-158]()
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:166-172]()
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:180-186]()
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:194-200]()
- [src/objectivec/include/ort_genai_objc.h:146-177]()
- [src/objectivec/include/ort_genai_objc.h:184-188]()
- [src/objectivec/include/ort_genai_objc.h:191-195]()
- [src/objectivec/include/ort_genai_objc.h:198-202]()
- [src/objectivec/include/ort_genai_objc.h:203-207]()
- [src/objectivec/include/ort_genai_objc.h:210-214]()

### Text Generation

The generation of text is managed through the `Generator` and `GeneratorParams` classes. The `Generator` maintains the state of the KV cache and search progress [src/csharp/Generator.cs:13-166]().

```mermaid
classDiagram
    class Generator {
        +Generator(Model model, GeneratorParams generatorParams)
        +bool IsDone()
        +void SetModelInput(string name, Tensor value)
        +void SetInputs(NamedTensors namedTensors)
        +void AppendTokens(ReadOnlySpan<int> inputIDs)
        +void AppendTokenSequences(Sequences sequences)
        +ulong TokenCount()
        +void GenerateNextToken()
        +void RewindTo(ulong newLength)
        +ReadOnlySpan<int> GetNextTokens()
        +ReadOnlySpan<int> GetSequence(ulong index)
        +SpeculativeStats GetSpeculativeStats()
        +Tensor GetInput(string inputName)
        +Tensor GetOutput(string outputName)
        +void SetActiveAdapter(Adapters adapters, string adapterName)
        +void SetRuntimeOption(string key, string value)
        +Dispose()
    }
    
    class GeneratorParams {
        +GeneratorParams(Model model)
        +void SetSearchOption(string searchOption, double value)
        +void SetSearchOption(string searchOption, bool value)
        +double GetSearchNumber(string searchOption)
        +bool GetSearchBool(string searchOption)
        +void SetGuidance(string type, string data, bool enableFFTokens)
        +void SetSpeculativeNumber(string name, double value)
        +double GetSpeculativeNumber(string name)
        +void SetSpeculativeBool(string name, bool value)
        +bool GetSpeculativeBool(string name)
        +Dispose()
    }
    
    class Tensor {
        +Tensor(IntPtr data, Int64[] shape, ElementType type)
        +ElementType Type()
        +Int64[] Shape()
        +ReadOnlySpan<T> GetData<T>()
        +Dispose()
    }
    
    GeneratorParams --> Generator : configures
```

Sources:
- [src/csharp/Generator.cs:8-176]()
- [src/csharp/GeneratorParams.cs:11-111]()
- [src/csharp/Tensor.cs:11-120]()
- [src/objectivec/include/ort_genai_objc.h:29-32]()

## Integration with Microsoft.Extensions.AI

The C# API provides a high-level integration with the `Microsoft.Extensions.AI` ecosystem via `OnnxRuntimeGenAIChatClient` [src/csharp/OnnxRuntimeGenAIChatClient.cs:19](). This allows the model to be used with standard .NET AI abstractions.

```mermaid
classDiagram
    class IChatClient {
        <<interface>>
        +Task<ChatResponse> GetResponseAsync(...)
        +IAsyncEnumerable<ChatResponseUpdate> GetStreamingResponseAsync(...)
    }
    
    class OnnxRuntimeGenAIChatClient {
        +OnnxRuntimeGenAIChatClient(string modelPath, OnnxRuntimeGenAIChatClientOptions? options)
        +OnnxRuntimeGenAIChatClient(Model model, bool ownsModel, OnnxRuntimeGenAIChatClientOptions? options)
        +OnnxRuntimeGenAIChatClient(Config config, bool ownsConfig, OnnxRuntimeGenAIChatClientOptions? options)
        +Dispose()
    }
    
    class OnnxRuntimeGenAIChatClientOptions {
        +IList<string>? StopSequences
        +Func<IEnumerable<ChatMessage>, ChatOptions?, string>? PromptFormatter
        +bool EnableCaching
    }
    
    IChatClient <|.. OnnxRuntimeGenAIChatClient : implements
    OnnxRuntimeGenAIChatClientOptions --> OnnxRuntimeGenAIChatClient : configures
```

Sources:
- [src/csharp/OnnxRuntimeGenAIChatClient.cs:19-142]()
- [src/csharp/OnnxRuntimeGenAIChatClientOptions.cs:10-25]()

## Text Generation Workflow

The typical workflow for generating text with the C# API follows these steps:

```mermaid
sequenceDiagram
    participant App as Application
    participant OgaHandle as OgaHandle
    participant M as Model
    participant T as Tokenizer
    participant TS as TokenizerStream
    participant GP as GeneratorParams
    participant G as Generator
    
    App->>OgaHandle: new OgaHandle()
    App->>M: new Model(modelPath)
    App->>T: new Tokenizer(model)
    App->>TS: T.CreateStream()
    App->>GP: new GeneratorParams(model)
    
    App->>GP: SetSearchOption("max_length", 512)
    
    App->>T: var sequences = Encode($"<|user|>{prompt}<|end|><|assistant|>")
    App->>G: new Generator(model, generatorParams)
    App->>G: AppendTokenSequences(sequences)
    
    loop Until G.IsDone()
        App->>G: GenerateNextToken()
        App->>G: GetSequence(0)
        App->>TS: Decode(lastToken)
        App->>App: Display decoded token
    end
    App->>OgaHandle: Dispose()
```

Sources:
- [nuget/PACKAGE.md:19-50]()
- [src/csharp/Generator.cs:18-61]()
- [src/csharp/Utils.cs:21-26]()

## NuGet Packaging and Managed/Unmanaged Split

The project uses a split package strategy to manage the lifecycle of managed code and native binaries independently.

- **Microsoft.ML.OnnxRuntimeGenAI.Managed**: Contains only the C# assemblies (`Microsoft.ML.OnnxRuntimeGenAI.dll`) and is platform-agnostic [nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec:4-8]().
- **Native Packages**: (e.g., CUDA, DirectML) Contain the platform-specific native libraries like `onnxruntime-genai.dll` or `libonnxruntime-genai.so`.

The C# project file targets multiple frameworks including `net8.0`, `netstandard2.0`, and mobile targets like `net9.0-android` and `net9.0-ios` [src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj:1-13]().

```mermaid
graph TD
    subgraph "NuGet Packages"
        Managed["Microsoft.ML.OnnxRuntimeGenAI.Managed"]
        NativeWinX64["Microsoft.ML.OnnxRuntimeGenAI.DirectML.win-x64"]
        NativeLinuxX64["Microsoft.ML.OnnxRuntimeGenAI.CPU.linux-x64"]
        NativeAndroid["Microsoft.ML.OnnxRuntimeGenAI.CPU.android"]
        NativeiOS["Microsoft.ML.OnnxRuntimeGenAI.CPU.ios"]
    end

    subgraph "C# Project (src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj)"
        ManagedAssembly["Microsoft.ML.OnnxRuntimeGenAI.dll"]
        TargetFrameworks["net8.0; netstandard2.0; net9.0-android; net9.0-ios; net9.0-maccatalyst"]
    end

    subgraph "Native Build Output"
        WinDLL["onnxruntime-genai.dll (Windows)"]
        LinuxSO["libonnxruntime-genai.so (Linux)"]
        AndroidAAR["onnxruntime-genai.aar (Android)"]
        iOSXCFramework["onnxruntime-genai.xcframework.zip (iOS)"]
    end

    Managed --> ManagedAssembly
    ManagedAssembly --> TargetFrameworks

    NativeWinX64 --> WinDLL
    NativeLinuxX64 --> LinuxSO
    NativeAndroid --> AndroidAAR
    NativeiOS --> iOSXCFramework

    Managed -- depends on --> NativeWinX64
    Managed -- depends on --> NativeLinuxX64
    Managed -- depends on --> NativeAndroid
    Managed -- depends on --> NativeiOS
    
    style Managed fill:#f9f,stroke:#333,stroke-width:2px
    style NativeWinX64 fill:#ccf,stroke:#333,stroke-width:2px
    style NativeLinuxX64 fill:#ccf,stroke:#333,stroke-width:2px
    style NativeAndroid fill:#ccf,stroke:#333,stroke-width:2px
    style NativeiOS fill:#ccf,stroke:#333,stroke-width:2px
```

Sources:
- [nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec:4-8]()
- [src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj:1-13]()
- [tools/nuget/generate_nuspec_for_native_nuget.py:139-156]()
- [nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec:38-52]()

## Multi-modal and Special Features

### Images and Audio
The API supports multi-modal inputs via `Images` and `Audios` classes, which can load data from files or memory buffers [src/csharp/Images.cs:21-50](). These are processed using the `MultiModalProcessor` [src/csharp/MultiModalProcessor.cs:9]().

### Adapters
LoRA adapters can be dynamically loaded and swapped during generation using the `Adapters` class and `Generator.SetActiveAdapter` [src/csharp/Adapters.cs:9-14](), [src/csharp/Generator.cs:126-131]().

### Guidance
Constrained generation (e.g., JSON schema or regex) is supported via the `SetGuidance` method on `GeneratorParams` [src/csharp/GeneratorParams.cs:32-35]().

## Platform Support

| Platform | Target Framework | Architecture |
|----------|------------------|--------------|
| Windows/Linux/macOS | `net8.0`, `netstandard2.0` | x64, Arm64 |
| Android | `net9.0-android` | Arm64 |
| iOS / Mac Catalyst | `net9.0-ios`, `net9.0-maccatalyst` | Arm64 |

Sources:
- [src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj:4-13]()
- [nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec:16-30]()

## Error Handling

Native errors are intercepted and thrown as managed exceptions. The `Result.VerifySuccess` method checks the native `OgaResult` and throws an `OnnxRuntimeGenAIException` if an error occurred [src/csharp/Result.cs:10-18](), [src/csharp/Exceptions.cs:8-12]().

Sources:
- [src/csharp/Result.cs:10-18]()
- [src/csharp/Exceptions.cs:8-12]()

---

# Page: Java API

# Java API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/java/AndroidBuild.md](src/java/AndroidBuild.md)
- [src/java/CMakeLists.txt](src/java/CMakeLists.txt)
- [src/java/Debugging.md](src/java/Debugging.md)
- [src/java/UpdatingJavaBindings.md](src/java/UpdatingJavaBindings.md)
- [src/java/build-android.gradle](src/java/build-android.gradle)
- [src/java/build.gradle](src/java/build.gradle)
- [src/java/src/main/java/ai/onnxruntime/genai/Adapters.java](src/java/src/main/java/ai/onnxruntime/genai/Adapters.java)
- [src/java/src/main/java/ai/onnxruntime/genai/GenAI.java](src/java/src/main/java/ai/onnxruntime/genai/GenAI.java)
- [src/java/src/main/java/ai/onnxruntime/genai/Generator.java](src/java/src/main/java/ai/onnxruntime/genai/Generator.java)
- [src/java/src/main/java/ai/onnxruntime/genai/GeneratorParams.java](src/java/src/main/java/ai/onnxruntime/genai/GeneratorParams.java)
- [src/java/src/main/java/ai/onnxruntime/genai/Images.java](src/java/src/main/java/ai/onnxruntime/genai/Images.java)
- [src/java/src/main/java/ai/onnxruntime/genai/Model.java](src/java/src/main/java/ai/onnxruntime/genai/Model.java)
- [src/java/src/main/java/ai/onnxruntime/genai/MultiModalProcessor.java](src/java/src/main/java/ai/onnxruntime/genai/MultiModalProcessor.java)
- [src/java/src/main/java/ai/onnxruntime/genai/NamedTensors.java](src/java/src/main/java/ai/onnxruntime/genai/NamedTensors.java)
- [src/java/src/main/java/ai/onnxruntime/genai/SimpleGenAI.java](src/java/src/main/java/ai/onnxruntime/genai/SimpleGenAI.java)
- [src/java/src/main/java/ai/onnxruntime/genai/Tensor.java](src/java/src/main/java/ai/onnxruntime/genai/Tensor.java)
- [src/java/src/main/native/ai_onnxruntime_genai_GenAI.cpp](src/java/src/main/native/ai_onnxruntime_genai_GenAI.cpp)
- [src/java/src/main/native/ai_onnxruntime_genai_Generator.cpp](src/java/src/main/native/ai_onnxruntime_genai_Generator.cpp)
- [src/java/src/main/native/ai_onnxruntime_genai_GeneratorParams.cpp](src/java/src/main/native/ai_onnxruntime_genai_GeneratorParams.cpp)
- [src/java/src/main/native/ai_onnxruntime_genai_Images.cpp](src/java/src/main/native/ai_onnxruntime_genai_Images.cpp)
- [src/java/src/main/native/ai_onnxruntime_genai_Model.cpp](src/java/src/main/native/ai_onnxruntime_genai_Model.cpp)
- [src/java/src/main/native/ai_onnxruntime_genai_MultiModalProcessor.cpp](src/java/src/main/native/ai_onnxruntime_genai_MultiModalProcessor.cpp)
- [src/java/src/main/native/ai_onnxruntime_genai_NamedTensors.cpp](src/java/src/main/native/ai_onnxruntime_genai_NamedTensors.cpp)
- [src/java/src/main/native/ai_onnxruntime_genai_Sequences.cpp](src/java/src/main/native/ai_onnxruntime_genai_Sequences.cpp)
- [src/java/src/main/native/ai_onnxruntime_genai_Tensor.cpp](src/java/src/main/native/ai_onnxruntime_genai_Tensor.cpp)
- [src/java/src/main/native/ai_onnxruntime_genai_TokenizerStream.cpp](src/java/src/main/native/ai_onnxruntime_genai_TokenizerStream.cpp)
- [src/java/src/main/native/utils.h](src/java/src/main/native/utils.h)
- [src/java/src/test/android/app/src/androidTest/java/ai/onnxruntime_genai/example/javavalidator/SimpleTest.kt](src/java/src/test/android/app/src/androidTest/java/ai/onnxruntime_genai/example/javavalidator/SimpleTest.kt)
- [src/java/src/test/java/ai/onnxruntime/genai/GenerationTest.java](src/java/src/test/java/ai/onnxruntime/genai/GenerationTest.java)
- [src/java/src/test/java/ai/onnxruntime/genai/GeneratorParamsTest.java](src/java/src/test/java/ai/onnxruntime/genai/GeneratorParamsTest.java)
- [src/java/src/test/java/ai/onnxruntime/genai/MultiModalProcessorTest.java](src/java/src/test/java/ai/onnxruntime/genai/MultiModalProcessorTest.java)
- [src/java/src/test/java/ai/onnxruntime/genai/TensorTest.java](src/java/src/test/java/ai/onnxruntime/genai/TensorTest.java)
- [src/java/src/test/java/ai/onnxruntime/genai/TestUtils.java](src/java/src/test/java/ai/onnxruntime/genai/TestUtils.java)
- [src/java/windows-unittests.cmake](src/java/windows-unittests.cmake)

</details>



The Java API for ONNX Runtime GenAI provides high-level managed bindings to the underlying C++ generative AI engine. It enables Java and Android developers to run LLMs (Large Language Models) and Multi-modal models (Vision-Language) with minimal overhead, leveraging JNI (Java Native Interface) to bridge to the core `onnxruntime-genai` native libraries.

## Core API Components

The Java API is organized into several key classes that mirror the core C++ architecture, providing a lifecycle-managed interface for model inference.

### Generation Lifecycle
The primary entry point for text generation is the `Generator` class, which manages the iterative token generation process.

| Class | Purpose | Source |
| :--- | :--- | :--- |
| `Model` | Loads and manages the ONNX model and its execution provider state. | [src/java/src/main/java/ai/onnxruntime/genai/Model.java:1]() |
| `GeneratorParams` | Configures search options like `max_length`, `temperature`, and `top_p`. | [src/java/src/main/java/ai/onnxruntime/genai/GeneratorParams.java:13-124]() |
| `Generator` | The main execution object that handles `appendTokens` and `generateNextToken`. | [src/java/src/main/java/ai/onnxruntime/genai/Generator.java:18-213]() |
| `Tokenizer` | Encodes text strings into token IDs and decodes IDs back to text. | [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java:1]() |
| `TokenizerStream` | A helper for streaming decoding, allowing partial text retrieval during generation. | [src/java/src/main/java/ai/onnxruntime/genai/TokenizerStream.java:1]() |

### Data Flow: Text Generation
The following diagram illustrates the relationship between Java entities and the underlying C API handles during a standard generation loop.

**Java-to-Native Entity Mapping**
```mermaid
graph TD
    subgraph "Java Space (JVM)"
        JModel["Model"]
        JParams["GeneratorParams"]
        JGen["Generator"]
        JTok["Tokenizer"]
        JSimple["SimpleGenAI"]
    end

    subgraph "Native Space (C API)"
        OModel["OgaModel*"]
        OParams["OgaGeneratorParams*"]
        OGen["OgaGenerator*"]
        OTok["OgaTokenizer*"]
    end

    JModel -- "nativeHandle" --> OModel
    JParams -- "nativeHandle" --> OParams
    JGen -- "nativeHandle" --> OGen
    JTok -- "nativeHandle" --> OTok
    
    JSimple -- "wraps" --> JModel
    JSimple -- "wraps" --> JTok
    
    JGen -- "calls OgaCreateGenerator" --> OGen
    JGen -- "iterates" --> JNext["generateNextToken()"]
    JNext -- "calls" --> OGenNext["OgaGenerator_GenerateNextToken"]
```
*Sources: [src/java/src/main/java/ai/onnxruntime/genai/Generator.java:18-38](), [src/java/src/main/native/ai_onnxruntime_genai_Generator.cpp:12-21](), [src/java/src/main/java/ai/onnxruntime/genai/SimpleGenAI.java:27-40]()*

## Multi-Modal Processing
For vision-language models (e.g., Phi-3-V), the API provides the `MultiModalProcessor` and `Images` classes to handle non-text inputs.

*   **`MultiModalProcessor`**: Wraps the native `OgaMultiModalProcessor` to process combined text and image prompts [src/java/src/main/java/ai/onnxruntime/genai/MultiModalProcessor.java:1]().
*   **`Images`**: Loads image files from disk into a format suitable for the processor [src/java/src/main/java/ai/onnxruntime/genai/Images.java:1]().
*   **`NamedTensors`**: Acts as a container for the processed multi-modal embeddings passed to the `Generator` [src/java/src/main/java/ai/onnxruntime/genai/NamedTensors.java:1]().

**Multi-Modal Data Flow**
```mermaid
sequenceDiagram
    participant App as Java Application
    participant MMP as MultiModalProcessor
    participant IMG as Images
    participant GEN as Generator
    
    App->>IMG: new Images("path/to/image.png")
    App->>MMP: processImages("<|image_1|> prompt", Images)
    MMP->>App: return NamedTensors
    App->>GEN: setInputs(NamedTensors)
    loop until isDone
        App->>GEN: generateNextToken()
    end
```
*Sources: [src/java/src/test/java/ai/onnxruntime/genai/MultiModalProcessorTest.java:17-31](), [src/java/src/main/java/ai/onnxruntime/genai/Generator.java:89-99]()*

## SimpleGenAI Helper
The `SimpleGenAI` class is a high-level utility designed to simplify the boilerplate of setting up a model and tokenizer. It provides a `generate` method that handles the tokenization, generation loop, and optional streaming callbacks in a single call [src/java/src/main/java/ai/onnxruntime/genai/SimpleGenAI.java:27-131]().

## Build and Packaging

### Gradle Configuration
The project uses Gradle to manage Java compilation and JNI header generation.
*   **Target Compatibility**: The library targets Java 8 for broad compatibility, including older Android environments [src/java/build.gradle:82-85]().
*   **JNI Header Generation**: The `compileJava` task is configured to output C++ headers to `${project.buildDir}/headers/` [src/java/build.gradle:125-127]().
*   **Native Dependencies**: The build script pulls the corresponding `onnxruntime` (CPU or GPU) as a dependency [src/java/build.gradle:197-198]().

### Native Library Loading
The `GenAI` class manages the extraction and loading of shared libraries (`.so`, `.dll`, or `.dylib`).
1.  It identifies the OS and Architecture (e.g., `win-x64`, `linux-aarch64`) [src/java/src/main/java/ai/onnxruntime/genai/GenAI.java:95-128]().
2.  It extracts the native libraries from the JAR/AAR resources to a temporary directory [src/java/src/main/java/ai/onnxruntime/genai/GenAI.java:60-71]().
3.  It loads libraries in order: `onnxruntime` -> `onnxruntime-genai` -> `onnxruntime-genai-jni` [src/java/src/main/java/ai/onnxruntime/genai/GenAI.java:65-67]().

### Android AAR Packaging
For mobile deployment, the `CMakeLists.txt` and `build-android.gradle` facilitate creating an Android Archive (AAR).
*   Native libraries are placed in the standard Android ABI directories (e.g., `jni/arm64-v8a/`) [src/java/CMakeLists.txt:161-167]().
*   Headers are included in the AAR to allow other native Android libraries to link against the GenAI C API [src/java/CMakeLists.txt:153-155]().

## Implementation Details

### JNI Bridge
Every Java class in the `ai.onnxruntime.genai` package that wraps a native resource follows a consistent pattern:
*   A `private long nativeHandle` stores the C pointer [src/java/src/main/java/ai/onnxruntime/genai/Generator.java:19]().
*   The constructor calls a `private native` method to initialize the handle [src/java/src/main/java/ai/onnxruntime/genai/Generator.java:37]().
*   The `close()` method (from `AutoCloseable`) calls a native `destroy` function to prevent memory leaks [src/java/src/main/java/ai/onnxruntime/genai/Generator.java:207-212]().

### Tensor Handling
The `Tensor` class wraps native memory buffers. It requires `ByteBuffer.allocateDirect()` to ensure that the memory is accessible to the native C++ code without copying [src/java/src/main/java/ai/onnxruntime/genai/Tensor.java:67-72]().

*Sources: [src/java/src/main/java/ai/onnxruntime/genai/Tensor.java:11-143](), [src/java/src/main/native/ai_onnxruntime_genai_Tensor.cpp:1-40]()*

---

# Page: Objective-C API

# Objective-C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pipelines/stages/jobs/android-java-api-aar.yml](.pipelines/stages/jobs/android-java-api-aar.yml)
- [.pipelines/stages/jobs/steps/capi-appleframework-step.yml](.pipelines/stages/jobs/steps/capi-appleframework-step.yml)
- [src/csharp/Tokenizer.cs](src/csharp/Tokenizer.cs)
- [src/java/src/main/java/ai/onnxruntime/genai/Config.java](src/java/src/main/java/ai/onnxruntime/genai/Config.java)
- [src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java](src/java/src/main/java/ai/onnxruntime/genai/Tokenizer.java)
- [src/java/src/main/native/ai_onnxruntime_genai_Config.cpp](src/java/src/main/native/ai_onnxruntime_genai_Config.cpp)
- [src/java/src/main/native/ai_onnxruntime_genai_Tokenizer.cpp](src/java/src/main/native/ai_onnxruntime_genai_Tokenizer.cpp)
- [src/java/src/test/java/ai/onnxruntime/genai/TokenizerTest.java](src/java/src/test/java/ai/onnxruntime/genai/TokenizerTest.java)
- [src/objectivec/include/ort_genai_objc.h](src/objectivec/include/ort_genai_objc.h)
- [src/objectivec/oga_config.mm](src/objectivec/oga_config.mm)
- [src/objectivec/oga_internal.h](src/objectivec/oga_internal.h)
- [src/objectivec/oga_model.mm](src/objectivec/oga_model.mm)
- [src/objectivec/oga_tokenizer.mm](src/objectivec/oga_tokenizer.mm)
- [src/objectivec/test/ort_genai_api_test.mm](src/objectivec/test/ort_genai_api_test.mm)

</details>



The Objective-C API provides a native wrapper for Apple platforms (iOS and macOS), enabling seamless integration of ONNX Runtime GenAI into Swift and Objective-C applications. It follows a thin-wrapper pattern over the C++ RAII API, providing automatic resource management via ARC (Automatic Reference Counting) and standard Foundation types.

## Architecture Overview

The Objective-C layer acts as a bridge between the high-performance C++ core and Apple's application environment. It encapsulates `std::unique_ptr` references to native GenAI objects within Objective-C classes.

### Data Flow and Entity Mapping
The following diagram illustrates how Natural Language processing requests flow through the Objective-C entities into the core C++ engine.

**Figure 1: Objective-C to C++ Entity Mapping**
```mermaid
graph TD
    subgraph "Objective-C Space (Foundation/Cocoa)"
        A["NSString (Prompt)"] --> B["OGATokenizer"]
        B --> C["OGASequences"]
        C --> D["OGAGeneratorParams"]
        E["OGAModel"] --> F["OGAGenerator"]
        D --> F
        F --> G["OGATensor (Logits/Output)"]
    end

    subgraph "C++ Core Space (ort_genai.h)"
        B -.-> B1["OgaTokenizer"]
        C -.-> C1["OgaSequences"]
        E -.-> E1["OgaModel"]
        F -.-> F1["OgaGenerator"]
        D -.-> D1["OgaGeneratorParams"]
    end

    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style E1 stroke-dasharray: 5 5
    style F1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
```
Sources: [src/objectivec/include/ort_genai_objc.h:8-22](), [src/objectivec/oga_internal.h:10-76]()

## Core Classes

### OGAModel and OGAConfig
`OGAModel` is the entry point for loading generative AI models. It can be initialized directly with a path or via an `OGAConfig` object for advanced provider configuration.

| Class | Purpose | Key Methods |
| :--- | :--- | :--- |
| `OGAConfig` | Manages hardware execution providers (EPs) and JSON overlays. | `initWithPath:`, `appendProvider:`, `overlay:` |
| `OGAModel` | Loads and holds the ONNX model graph and weights. | `initWithPath:`, `initWithConfig:` |

Sources: [src/objectivec/include/ort_genai_objc.h:53-131](), [src/objectivec/oga_config.mm:12-54](), [src/objectivec/oga_model.mm:12-34]()

### Tokenization and Streaming
`OGATokenizer` handles the conversion between strings and token IDs. For real-time UI updates, `OGATokenizerStream` provides incremental decoding.

*   **`OGATokenizer`**: Encodes text into `OGASequences` and decodes token arrays back to `NSString`. It also provides methods to retrieve special token IDs like BOS, EOS, PAD, BOT, EOT, BOR, and EOR. [src/objectivec/include/ort_genai_objc.h:136-210]()
*   **`OGATokenizerStream`**: Decodes tokens one-by-one, managing the internal state required to handle multi-byte character boundaries in UTF-8. [src/objectivec/include/ort_genai_objc.h:197-218]()

**Figure 2: Tokenizer Operations**
```mermaid
graph TD
    A["NSString (Input Text)"] --> B["OGATokenizer.encode:error:"]
    B --> C["OGASequences (Token IDs)"]
    C --> D["OGATokenizer.decode:length:error:"]
    D --> E["NSString (Decoded Text)"]

    subgraph "Special Token IDs"
        F["OGATokenizer.getBosTokenId:"]
        G["OGATokenizer.getEosTokenIds:"]
        H["OGATokenizer.getPadTokenId:"]
        I["OGATokenizer.getBotTokenId:"]
        J["OGATokenizer.getEotTokenId:"]
        K["OGATokenizer.getBorTokenId:"]
        L["OGATokenizer.getEorTokenId:"]
    end

    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/objectivec/include/ort_genai_objc.h:180-210](), [src/objectivec/oga_tokenizer.mm:53-130]()

### Generator and Tensors
The generation loop is managed by `OGAGenerator`. It utilizes `OGAGeneratorParams` to set search options like `max_length`, `temperature`, or `top_p`.

**Figure 3: Generation Execution Flow**
```mermaid
sequenceDiagram
    participant App as "iOS/macOS App"
    participant G as "OGAGenerator"
    participant P as "OGAGeneratorParams"
    participant M as "OGAModel"

    App->>P: "initWithModel:model"
    App->>P: "setSearchOption:doubleValue: (max_length)"
    App->>G: "initWithModel:params:"
    loop "Until IsDone"
        App->>G: "generateNextToken:"
        G->>M: "Run Inference (C++)"
        App->>G: "getOutput: (logits)"
    end
```
Sources: [src/objectivec/test/ort_genai_api_test.mm:73-148](), [src/objectivec/include/ort_genai_objc.h:220-250]()

## Internal Implementation details

The Objective-C classes use a private header `oga_internal.h` to expose the underlying C++ pointers to other classes within the framework while keeping them hidden from the public API.

*   **Error Handling**: Most methods return a `BOOL` or `nullable` instance and take an `NSError**` parameter. Internally, C++ exceptions are caught using macros like `OGA_OBJC_API_IMPL_CATCH_RETURNING_BOOL(error)` and converted to `NSError` objects. [src/objectivec/oga_config.mm:24-30](), [src/objectivec/oga_internal.h:5]()
*   **Resource Management**: Classes like `OGAModel` and `OGAConfig` hold a `std::unique_ptr` to their respective C++ counterparts (e.g., `std::unique_ptr<OgaModel> _model`). These are automatically deallocated when the Objective-C object is deallocated. [src/objectivec/oga_model.mm:8-10]()

## Packaging and Integration

The Objective-C API is packaged as an **XCFramework**, supporting both iOS and macOS (Apple Silicon and Intel).

### Build and Distribution
The project provides scripts and CI pipelines to automate the creation of these artifacts:
1.  **XCFramework Generation**: The script `build_apple_framework.py` compiles the C++ core and the Objective-C wrapper into a unified `.xcframework`. [.pipelines/stages/jobs/steps/capi-appleframework-step.yml:24-35]()
2.  **CocoaPods Support**: The pipeline generates two distinct Pods:
    *   `onnxruntime-genai-c`: The low-level C API.
    *   `onnxruntime-genai-objc`: The high-level Objective-C wrapper. `[.pipelines/stages/jobs/macos-ios-cocoapods-packaging-job.yml:15-16]()`

### Integration Example
```objectivec
// Initialize model and tokenizer
OGAModel* model = [[OGAModel alloc] initWithPath:path error:&error];
OGATokenizer* tokenizer = [[OGATokenizer alloc] initWithModel:model error:&error];

// Prepare input
OGASequences* sequences = [tokenizer encode:@"Hello, AI!" error:&error];
OGAGeneratorParams* params = [[OGAGeneratorParams alloc] initWithModel:model error:&error];
[params setInputSequences:sequences error:&error];

// Generate
OGASequences* output = [model generate:params error:&error];
NSString* result = [tokenizer decode:[output sequenceDataAtIndex:0] 
                              length:[output sequenceCountAtIndex:0] 
                               error:&error];
```
Sources: [src/objectivec/include/ort_genai_objc.h:8-22]()

## Sources:
*   .pipelines/stages/jobs/steps/capi-appleframework-step.yml
*   .pipelines/stages/jobs/macos-ios-cocoapods-packaging-job.yml
*   src/objectivec/include/ort_genai_objc.h
*   src/objectivec/oga_internal.h
*   src/objectivec/oga_model.mm
*   src/objectivec/oga_config.mm
*   src/objectivec/oga_tokenizer.mm
*   src/objectivec/test/ort_genai_api_test.mm

---

# Page: Model Builder and Quantization

# Model Builder and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/py/models/README.md](src/python/py/models/README.md)
- [src/python/py/models/builder.py](src/python/py/models/builder.py)
- [src/python/py/models/builders/base.py](src/python/py/models/builders/base.py)
- [src/python/py/models/builders/gptoss.py](src/python/py/models/builders/gptoss.py)
- [src/python/py/models/builders/qwen.py](src/python/py/models/builders/qwen.py)
- [test/python/builder/test_mixed_precision_config.py](test/python/builder/test_mixed_precision_config.py)
- [test/python/builder/test_precision.py](test/python/builder/test_precision.py)

</details>



The Model Builder is a core component of ONNX Runtime GenAI that enables quick creation of optimized and quantized ONNX models ready for inference. This document explains how to use the Model Builder to convert models from various formats (PyTorch, GGUF) to ONNX, apply quantization techniques, and produce deployment-ready models with all necessary configuration files.

## Introduction

The Model Builder significantly accelerates the traditional pipeline of converting models to ONNX format, optimizing them, and applying quantization. It aims to produce production-ready ONNX models within minutes that work seamlessly with ONNX Runtime GenAI.

### Model Builder in ONNX Runtime GenAI Architecture

The Model Builder acts as the bridge between the "Natural Language Space" (Hugging Face models, PyTorch weights) and the "Code Entity Space" (ONNX graphs, `genai_config.json`).

Title: Model Builder Architecture Overview
```mermaid
graph TD
    subgraph "Model Loading & Creation"
        model_builder["builder.py CLI"]
        onnx_models["ONNX IR Graph"]
        quantization["Quantization (MatMulNBitsQuantizer)"]
    end

    subgraph "Core Engine (C++)"
        model["Generators::Model"]
        search["Generators::Search"]
        kv_cache["Generators::KeyValueCache"]
        config["Generators::Config"]
    end

    subgraph "Language Bindings"
        python["Python (onnxruntime_genai)"]
        csharp["C# (Microsoft.ML.OnnxRuntimeGenAI)"]
        c_api["C API (ort_genai_c.h)"]
    end

    model_builder --> quantization
    model_builder --> onnx_models
    quantization --> onnx_models
    onnx_models --> model
    model --> search
    model --> kv_cache
    config --> model
    model --> c_api
    c_api --> python
    c_api --> csharp
```

Sources: [src/python/py/models/README.md:1-20](), [src/python/py/models/builder.py:9-54]()

## Model Builder Core Components

The Model Builder is implemented as a set of Python classes that handle different aspects of model conversion and optimization. The core logic resides in `src/python/py/models/builders/base.py` and is extended by model-specific subclasses.

Title: Model Builder Class Hierarchy
```mermaid
classDiagram
    class Model {
        +__init__(config, io_dtype, onnx_dtype, ep, cache_dir, extra_options)
        +make_genai_config()
        +save_model(out_dir)
        +to_nbits(model)
        +make_inputs_and_outputs()
        +make_layer(layer_id, layer)
        +make_attention(layer_id, attention, root_input)
    }

    class QuantizedModel {
        +__init__(quant_type, input_path, ...)
        +unpack(module)
        +repack(module)
        +dequant_weight(module)
        +pack_ort_format(module, intweight)
    }

    class GGUFModel {
        +__init__(input_path, ...)
        +from_pretrained(model_type, input_path)
    }

    Model <|-- LlamaModel
    Model <|-- PhiModel
    Model <|-- QwenModel
    Model <|-- WhisperModel
    QuantizedModel <|-- AWQModel
    QuantizedModel <|-- GPTQModel
```

Sources: [src/python/py/models/builders/base.py:44-156](), [src/python/py/models/quantization.py:10-15](), [src/python/py/models/builders/qwen.py:22-25]()

### Model Builder Workflow

The `create_model` function in `builder.py` orchestrates the conversion process.

Title: Model Conversion Sequence
```mermaid
sequenceDiagram
    participant User as User (CLI)
    participant Script as builder.py:create_model
    participant ModelClass as builders/base.py:Model
    participant Quantizer as onnxruntime.quantization.matmul_nbits_quantizer.MatMulNBitsQuantizer
    participant OutputDir as Output Directory

    User->>Script: Run with -m, -p, -e args
    Script->>ModelClass: __init__(config, io_dtype, ...)
    ModelClass->>ModelClass: make_inputs_and_outputs()
    ModelClass->>ModelClass: make_layer() (Iterate num_layers)

    alt precision == "int4" or "int8"
        ModelClass->>Quantizer: MatMulNBitsQuantizer.quantize()
        Quantizer->>ModelClass: Return Quantized Graph
    end

    ModelClass->>OutputDir: save_model() (model.onnx)
    ModelClass->>OutputDir: make_genai_config() (genai_config.json)
    ModelClass->>OutputDir: save_processing() (tokenizer.json)
    Script->>User: Success
```

Sources: [src/python/py/models/builder.py:178-198](), [src/python/py/models/builders/base.py:20-26]()

## Supported Model Architectures

The Model Builder supports a wide range of architectures, each handled by a specialized subclass that overrides methods like `make_layer`, `make_attention`, or `make_moe` to match the original PyTorch implementation.

For details, see [Supported Model Architectures](#5.1).

| Architecture | Class Name | Notable Features |
|--------------|------------|------------------|
| LLaMA | `LlamaModel` | Standard decoder-only transformer |
| Phi-3 | `Phi3MiniModel` | Support for LongRoPE and Vision (`Phi3VModel`) |
| Qwen | `QwenModel`, `Qwen35Model` | Support for 3D MRoPE in `Qwen25VLTextModel`, linear attention, MTP |
| Whisper | `WhisperModel` | Encoder-decoder for speech-to-text |
| HunYuan | `HunyuanDenseV1Model` | QK norm applied after RoPE |
| InternLM2 | `InternLM2Model` | Supports various attention types |
| GPT-OSS | `GPTOSSModel` | Supports MoE with decomposed subgraphs |
| Granite | `GraniteModel`, `GraniteMoEHybridModel` | Supports MoE and hybrid architectures |

Sources: [src/python/py/models/builder.py:20-53](), [src/python/py/models/builders/qwen.py:117-142](), [src/python/py/models/builders/gptoss.py:51-56]()

## Using the Model Builder

The Model Builder is primarily used via the command line. It can download models directly from Hugging Face or process local directories.

### Basic Usage

```bash
# Convert Phi-3 to INT4 for CPU
python -m onnxruntime_genai.models.builder -m microsoft/Phi-3-mini-4k-instruct -o ./phi3-int4 -p int4 -e cpu
```

### Configuration Options (`--extra_options`)

The builder supports fine-grained control over the export via `extra_options`. These options can influence quantization, graph optimizations, and model behavior.

| Option | File Reference | Description |
|--------|----------------|-------------|
| `filename` | [src/python/py/models/builders/base.py:124]() | Custom ONNX filename (default: `model.onnx`) |
| `num_hidden_layers` | [src/python/py/models/builders/base.py:88-93]() | Truncate model for testing |
| `adapter_path` | [src/python/py/models/builder.py:106-115]() | Path to LoRA adapters to merge |
| `use_qdq` | [src/python/py/models/builder.py:147]() | Enable Quantize-Dequantize patterns (for TensorRT) |
| `state_window` | [src/python/py/models/builder.py:168-175]() | Recurrent state window size for models like Qwen3.5 |
| `state_update_capacity` | [src/python/py/models/builder.py:177-191]() | Per-token state transitions for compact state updates |
| `mtp_quant_config` | [src/python/py/models/builder.py:193-198]() | Quantization configuration for MTP models |
| `matmul_mixed_precision` | [test/python/builder/test_mixed_precision_config.py:6-7]() | Decouples MatMul groups from quant types for mixed precision |

Sources: [src/python/py/models/builder.py:134-198](), [src/python/py/models/builders/base.py:123-126]()

## Quantization Techniques

The Model Builder provides built-in support for various quantization formats to reduce model size and improve performance on target hardware.

For details, see [Quantization Techniques](#5.2).

### Quantization Workflow
1.  **Direct Quantization**: Converting a floating-point model to `int4` or `int8` using `RTN` (Round-to-Nearest) or `K-Quant` algorithms. This is handled by `onnxruntime.quantization.matmul_nbits_quantizer.MatMulNBitsQuantizer` [src/python/py/models/builders/base.py:20-26]().
2.  **Quantized Input Support**: Unpacking existing `AWQ` or `GPTQ` models and repacking them into the ONNX Runtime `MatMulNBits` format.
3.  **GGUF Support**: Loading `GGUF` files and converting them to ONNX while preserving quantization where possible.

The `QuantConfig` class [src/python/py/models/quantization.py:10-15]() and `KV_CACHE_QUANT_SCHEMES` [src/python/py/models/builder.py:55]() define the available quantization schemes and configurations.

Sources: [src/python/py/models/quantization.py:10-15](), [src/python/py/models/builder.py:55](), [src/python/py/models/builders/base.py:20-26]()

## Output Format: `genai_config.json`

The Model Builder produces a `genai_config.json` file that is required by the ONNX Runtime GenAI engine to load the model. This file includes:
-   **Model Metadata**: Architecture type, vocab size, and hidden dimensions.
-   **Search Parameters**: Default `top_k`, `top_p`, and `temperature`.
-   **EP Configuration**: Execution provider-specific options (e.g., CUDA graph settings).

Sources: [src/python/py/models/builders/base.py:105-117](), [src/python/py/models/README.md:18-24]()

---

# Page: Supported Model Architectures

# Supported Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/instructions/python-model-builder.instructions.md](.github/instructions/python-model-builder.instructions.md)
- [src/python/py/models/README.md](src/python/py/models/README.md)
- [src/python/py/models/builder.py](src/python/py/models/builder.py)
- [src/python/py/models/builders/base.py](src/python/py/models/builders/base.py)
- [src/python/py/models/builders/block_drafter.py](src/python/py/models/builders/block_drafter.py)
- [src/python/py/models/builders/chatglm.py](src/python/py/models/builders/chatglm.py)
- [src/python/py/models/builders/dflash2.py](src/python/py/models/builders/dflash2.py)
- [src/python/py/models/builders/dspark.py](src/python/py/models/builders/dspark.py)
- [src/python/py/models/builders/gemma.py](src/python/py/models/builders/gemma.py)
- [src/python/py/models/builders/gptoss.py](src/python/py/models/builders/gptoss.py)
- [src/python/py/models/builders/granite.py](src/python/py/models/builders/granite.py)
- [src/python/py/models/builders/hunyuan.py](src/python/py/models/builders/hunyuan.py)
- [src/python/py/models/builders/llama.py](src/python/py/models/builders/llama.py)
- [src/python/py/models/builders/nemotron.py](src/python/py/models/builders/nemotron.py)
- [src/python/py/models/builders/phi.py](src/python/py/models/builders/phi.py)
- [src/python/py/models/builders/qwen.py](src/python/py/models/builders/qwen.py)
- [test/models/hf-internal-testing/tiny-qwen35-cuda/decoder.onnx](test/models/hf-internal-testing/tiny-qwen35-cuda/decoder.onnx)
- [test/python/builder/test_hunyuan.py](test/python/builder/test_hunyuan.py)
- [test/python/builder/test_mixed_precision_config.py](test/python/builder/test_mixed_precision_config.py)
- [test/python/builder/test_precision.py](test/python/builder/test_precision.py)
- [test/python/builder/test_quant_config.py](test/python/builder/test_quant_config.py)
- [test/python/builder/test_qwen_dflash2_export.py](test/python/builder/test_qwen_dflash2_export.py)
- [test/python/builder/test_qwen_dspark_export.py](test/python/builder/test_qwen_dspark_export.py)
- [test/python/builder/test_qwen_mtp_export.py](test/python/builder/test_qwen_mtp_export.py)
- [test/python/create/create_gqa_model.py](test/python/create/create_gqa_model.py)
- [test/python/models/test_quantized_model.py](test/python/models/test_quantized_model.py)
- [test/python/models/test_qwen_2_5_vl.py](test/python/models/test_qwen_2_5_vl.py)
- [test/python/models/test_qwen_3_5_text_only.py](test/python/models/test_qwen_3_5_text_only.py)
- [test/python/models/test_yarn_rope_parity.py](test/python/models/test_yarn_rope_parity.py)

</details>



The ONNX Runtime GenAI builder system is designed to convert and optimize a wide variety of generative AI models into high-performance ONNX models. It provides a specialized class hierarchy for different model families, allowing for architecture-specific optimizations such as operator fusion (e.g., GroupQueryAttention), RoPE scaling, and KV cache management.

## Architecture Overview

The builder system uses a factory pattern to instantiate the appropriate model builder based on the `architectures` field in the model's Hugging Face configuration [src/python/py/models/builder.py:201-220](). The base `Model` class provides common infrastructure for ONNX graph construction, while subclasses handle specific architectural nuances like unique LayerNorm placements or custom Rotary Embedding logic.

### Model Class Hierarchy

The following diagram illustrates how the builder system maps Natural Language Space (Hugging Face architecture names) to Code Entity Space (Python builder classes).

**Architecture Mapping Diagram**
```mermaid
graph TD
    subgraph "Hugging Face Architectures"
        HF_Llama["LlamaForCausalLM"]
        HF_Phi3["Phi3ForCausalLM"]
        HF_Whisper["WhisperForConditionalGeneration"]
        HF_Qwen2["Qwen2ForCausalLM"]
        HF_Gemma["GemmaForCausalLM"]
        HF_Mistral["MistralForCausalLM"]
        HF_GPTOSS["GPTNeoXForCausalLM"]
        HF_Ernie["ErnieForCausalLM"]
        HF_InternLM2["InternLM2ForCausalLM"]
        HF_ChatGLM["ChatGLMForCausalLM"]
        HF_Granite["GraniteForCausalLM"]
        HF_Hunyuan["HunyuanForCausalLM"]
        HF_Qwen35["Qwen3_5ForConditionalGeneration"]
        HF_Qwen35MoE["Qwen3_5MoeForConditionalGeneration"]
        HF_Qwen3VL["Qwen3VLForConditionalGeneration"]
        HF_Qwen25VL["Qwen2_5_VLForConditionalGeneration"]
        HF_VideoChat["VideoChatFlashQwenModel"]
        HF_Gemma2["Gemma2ForCausalLM"]
        HF_Gemma3["Gemma3ForConditionalGeneration"]
        HF_Phi3MiniLongRoPE["Phi3MiniLongRoPEModel"]
        HF_Phi3MoELongRoPE["Phi3MoELongRoPEModel"]
        HF_Phi3SmallLongRoPE["Phi3SmallLongRoPEModel"]
        HF_Phi3Small["Phi3SmallModel"]
        HF_Phi3V["Phi3VModel"]
        HF_Phi4MM["Phi4MMModel"]
        HF_Mistral3["Mistral3TextModel"]
        HF_GraniteMoE["GraniteMoEHybridModel"]
        HF_Nemotron["NemotronModel"]
        HF_OLMo["OLMoModel"]
        HF_SmolLM3["SmolLM3Model"]
        HF_LFM2["LFM2Model"]
    end

    subgraph "Builder Classes (src/python/py/models/builders/)"
        B_Base["Model (base.py)"]
        B_Llama["LlamaModel (llama.py)"]
        B_Phi["PhiModel (phi.py)"]
        B_Phi3Mini["Phi3MiniModel (phi.py)"]
        B_Phi3V["Phi3VModel (phi.py)"]
        B_Phi3MiniLongRoPE["Phi3MiniLongRoPEModel (phi.py)"]
        B_Phi3MoELongRoPE["Phi3MoELongRoPEModel (phi.py)"]
        B_Phi3SmallLongRoPE["Phi3SmallLongRoPEModel (phi.py)"]
        B_Phi3Small["Phi3SmallModel (phi.py)"]
        B_Phi4MM["Phi4MMModel (phi.py)"]
        B_Whisper["WhisperModel (whisper.py)"]
        B_Qwen["QwenModel (qwen.py)"]
        B_Qwen3["Qwen3Model (qwen.py)"]
        B_Qwen35["Qwen35Model (qwen.py)"]
        B_Qwen35MoE["Qwen35MoEModel (qwen.py)"]
        B_Qwen3VL["Qwen3VLTextModel (qwen.py)"]
        B_Qwen25VL["Qwen25VLTextModel (qwen.py)"]
        B_VideoChat["VideoChatFlashQwenModel (qwen.py)"]
        B_Gemma["GemmaModel (gemma.py)"]
        B_Gemma2["Gemma2Model (gemma.py)"]
        B_Gemma3["Gemma3Model (gemma.py)"]
        B_Mistral["MistralModel (mistral.py)"]
        B_Mistral3["Mistral3TextModel (mistral.py)"]
        B_GPTOSS["GPTOSSModel (gptoss.py)"]
        B_Ernie["ErnieModel (ernie.py)"]
        B_InternLM2["InternLM2Model (internlm.py)"]
        B_ChatGLM["ChatGLMModel (chatglm.py)"]
        B_Granite["GraniteModel (granite.py)"]
        B_GraniteMoE["GraniteMoEHybridModel (granite.py)"]
        B_Hunyuan["HunyuanDenseV1Model (hunyuan.py)"]
        B_Nemotron["NemotronModel (nemotron.py)"]
        B_OLMo["OLMoModel (olmo.py)"]
        B_SmolLM3["SmolLM3Model (smol.py)"]
        B_LFM2["LFM2Model (lfm2.py)"]
        B_DFlash2["DFlash2Builder (dflash2.py)"]
        B_DSpark["DSparkBuilder (dspark.py)"]
        B_BlockDrafter["BlockDrafterBuilder (block_drafter.py)"]
    end

    HF_Llama --> B_Llama
    HF_Phi3 --> B_Phi3Mini
    HF_Phi3MiniLongRoPE --> B_Phi3MiniLongRoPE
    HF_Phi3MoELongRoPE --> B_Phi3MoELongRoPE
    HF_Phi3SmallLongRoPE --> B_Phi3SmallLongRoPE
    HF_Phi3Small --> B_Phi3Small
    HF_Phi3V --> B_Phi3V
    HF_Phi4MM --> B_Phi4MM
    HF_Whisper --> B_Whisper
    HF_Qwen2 --> B_Qwen
    HF_Qwen35 --> B_Qwen35
    HF_Qwen35MoE --> B_Qwen35MoE
    HF_Qwen3VL --> B_Qwen3VL
    HF_Qwen25VL --> B_Qwen25VL
    HF_VideoChat --> B_VideoChat
    HF_Gemma --> B_Gemma
    HF_Gemma2 --> B_Gemma2
    HF_Gemma3 --> B_Gemma3
    HF_Mistral --> B_Mistral
    HF_Mistral3 --> B_Mistral3
    HF_GPTOSS --> B_GPTOSS
    HF_Ernie --> B_Ernie
    HF_InternLM2 --> B_InternLM2
    HF_ChatGLM --> B_ChatGLM
    HF_Granite --> B_Granite
    HF_GraniteMoE --> B_GraniteMoE
    HF_Hunyuan --> B_Hunyuan
    HF_Nemotron --> B_Nemotron
    HF_OLMo --> B_OLMo
    HF_SmolLM3 --> B_SmolLM3
    HF_LFM2 --> B_LFM2

    B_Llama -- inherits --> B_Base
    B_Phi -- inherits --> B_Base
    B_Phi3Mini -- inherits --> B_Phi
    B_Phi3V -- inherits --> B_Phi
    B_Phi3MiniLongRoPE -- inherits --> B_Phi
    B_Phi3MoELongRoPE -- inherits --> B_Phi
    B_Phi3SmallLongRoPE -- inherits --> B_Phi
    B_Phi3Small -- inherits --> B_Phi
    B_Phi4MM -- inherits --> B_Phi
    B_Whisper -- inherits --> B_Base
    B_Qwen -- inherits --> B_Base
    B_Qwen3 -- inherits --> B_Qwen
    B_Qwen35 -- inherits --> B_Base
    B_Qwen35MoE -- inherits --> B_Qwen35
    B_Qwen3VL -- inherits --> B_Qwen25VL
    B_Qwen25VL -- inherits --> B_Base
    B_VideoChat -- inherits --> B_Qwen
    B_Gemma -- inherits --> B_Base
    B_Gemma2 -- inherits --> B_Gemma
    B_Gemma3 -- inherits --> B_Gemma
    B_Mistral -- inherits --> B_Base
    B_Mistral3 -- inherits --> B_Mistral
    B_GPTOSS -- inherits --> B_Base
    B_Ernie -- inherits --> B_Mistral
    B_InternLM2 -- inherits --> B_Base
    B_ChatGLM -- inherits --> B_Base
    B_Granite -- inherits --> B_Base
    B_GraniteMoE -- inherits --> B_Granite
    B_Hunyuan -- inherits --> B_Base
    B_Nemotron -- inherits --> B_Base
    B_OLMo -- inherits --> B_Base
    B_SmolLM3 -- inherits --> B_Base
    B_LFM2 -- inherits --> B_Base
    B_DFlash2 -- inherits --> B_BlockDrafter
    B_DSpark -- inherits --> B_BlockDrafter
    B_BlockDrafter -- inherits --> B_Base
```
Sources: [src/python/py/models/builder.py:20-54](), [src/python/py/models/builders/base.py:36-37]()

---

## Detailed Model Support

### LLaMA & Mistral Families
These are primary decoder-only architectures. The `LlamaModel` and `MistralModel` classes implement standard optimizations like `GroupQueryAttention` and `RMSNorm`.

*   **Llama**: Supports Llama-2, Llama-3, and variants [src/python/py/models/builder.py:32]().
*   **Mistral**: Inherits from Llama-style logic but handles specific sliding window attention configurations [src/python/py/models/builder.py:33-34](). `Mistral3TextModel` is also supported [src/python/py/models/builder.py:33]().
*   **Ernie**: Inherits from `MistralModel` but uses interleaved rotary position embeddings and a `compression_ratio` for RoPE scaling [src/python/py/models/builder.py:22]().

### Phi Family
Microsoft's Phi models have several specialized subclasses to handle different versions and features:
*   **PhiModel**: Base class for Phi models [src/python/py/models/builder.py:45]().
*   **Phi3MiniModel**: Optimized for the small-footprint Phi-3 Mini [src/python/py/models/builder.py:39]().
*   **Phi3VModel**: Supports vision-language capabilities [src/python/py/models/builder.py:43]().
*   **LongRoPE Variants**: Classes like `Phi3MiniLongRoPEModel`, `Phi3MoELongRoPEModel`, and `Phi3SmallLongRoPEModel` handle extended context windows through specialized RoPE scaling [src/python/py/models/builder.py:38,40,41]().
*   **Phi4MMModel**: Supports Phi-4 Multi-Modal capabilities [src/python/py/models/builder.py:44]().

### Gemma Family
Google's Gemma models are supported with specific builders:
*   **GemmaModel**: Base class for Gemma models [src/python/py/models/builder.py:25]().
*   **Gemma2Model**: Supports Gemma 2 architecture [src/python/py/models/builder.py:23]().
*   **Gemma3Model**: Supports Gemma 3 architecture [src/python/py/models/builder.py:24]().

### Qwen Family
The Qwen family includes both text-only and vision-language models, as well as MoE and MTP variants:
*   **QwenModel**: Standard decoder-only implementation [src/python/py/models/builder.py:49]().
*   **Qwen3Model**: Supports Qwen 3 architecture [src/python/py/models/builder.py:46]().
*   **Qwen35Model**: Supports Qwen 3.5 architecture, including linear attention and GatedDeltaNet [src/python/py/models/builder.py:54](), [src/python/py/models/builders/qwen.py:116-132]().
*   **Qwen35MoEModel**: Supports Qwen 3.5 Mixture-of-Experts models [src/python/py/models/builder.py:54]().
*   **Qwen25VLTextModel**: A specialized builder for vision-language models that forces LayerNorm and RoPE computations to `float32` for parity with Hugging Face [src/python/py/models/builders/qwen.py:41-51](). It also implements 3D `position_ids` for multi-modal RoPE (MRoPE) [src/python/py/models/builders/qwen.py:63-65]().
*   **Qwen3VLTextModel**: Supports Qwen 3 VL architecture, inheriting from `Qwen25VLTextModel` and adding QK normalization and Interleaved MRotaryEmbedding layout [src/python/py/models/builder.py:47](), [src/python/py/models/builders/qwen.py:70-85]().
*   **VideoChatFlashQwenModel**: Supports VideoChat Flash Qwen models, loading the standard Qwen2 backbone [src/python/py/models/builder.py:51](), [src/python/py/models/builders/qwen.py:101-113]().

### Whisper (Speech-to-Text)
Unlike decoder-only models, `WhisperModel` manages a dual-graph system:
1.  **WhisperEncoder**: Processes audio features through a series of Convolution and Gelu layers.
2.  **WhisperDecoder**: Standard transformer decoder that interacts with the encoder's hidden states.
Sources: [src/python/py/models/builder.py:52]()

### Other Architectures
*   **GPT-OSS**: Supports various open-source GPT models, including MoE implementations [src/python/py/models/builder.py:26](), [src/python/py/models/builders/gptoss.py:12-23]().
*   **InternLM2**: Supports InternLM2 models [src/python/py/models/builder.py:31]().
*   **ChatGLM**: Supports ChatGLM models [src/python/py/models/builder.py:21]().
*   **Granite**: Supports Granite models [src/python/py/models/builder.py:27]().
*   **GraniteMoEHybridModel**: Supports Granite Mixture-of-Experts hybrid models [src/python/py/models/builder.py:28]().
*   **HunyuanDenseV1Model**: Supports Tencent's HunYuanDenseV1 models, featuring QK norm after RoPE and Dynamic NTK-alpha RoPE scaling [src/python/py/models/builder.py:29](), [src/python/py/models/builders/hunyuan.py:13-47]().
*   **Nemotron**: Supports Nemotron models [src/python/py/models/builder.py:35]().
*   **OLMo**: Supports AMD OLMo models [src/python/py/models/builder.py:36]().
*   **SmolLM3**: Supports SmolLM3 models [src/python/py/models/builder.py:50]().
*   **LFM2**: Supports LFM2 models [src/python/py/models/builder.py:32]().

### Drafter Builders
The builder system also supports specialized drafter models for speculative decoding:
*   **BlockDrafterBuilder**: Base class for block drafters [src/python/py/models/builders/block_drafter.py]().
*   **DFlash2Builder**: Implements DFlash 2 block-diffusion drafters. These models predict a block of tokens, keep top-k candidates, and use a low-rank selector to trace a coherent path. Key features include cross-attention over target hidden states, non-causal attention, and two-tap dynamic grouped convolutions [src/python/py/models/builders/dflash2.py:6-27]().
*   **DSparkBuilder**: Implements DSpark block drafters. These models also predict a block of tokens and use a Markov rank to select candidates [src/python/py/models/builders/dspark.py]().

The following diagram illustrates the relationship between the drafter builders:

**Drafter Builder Hierarchy**
```mermaid
graph TD
    B_Base["Model (base.py)"]
    B_BlockDrafter["BlockDrafterBuilder (block_drafter.py)"]
    B_DFlash2["DFlash2Builder (dflash2.py)"]
    B_DSpark["DSparkBuilder (dspark.py)"]

    B_BlockDrafter -- inherits --> B_Base
    B_DFlash2 -- inherits --> B_BlockDrafter
    B_DSpark -- inherits --> B_BlockDrafter
```
Sources: [src/python/py/models/builders/block_drafter.py](), [src/python/py/models/builders/dflash2.py:46](), [src/python/py/models/builders/dspark.py:46]()

---

## Technical Implementation Details

### The Build Process
The `create_model` function in `builder.py` is the entry point. It coordinates configuration loading, precision setting, and graph generation.

**Data Flow in create_model**
```mermaid
sequenceDiagram
    participant CLI as builder.py (main)
    participant Factory as create_model
    participant Config as AutoConfig (Transformers)
    participant B as Model Builder Class

    CLI->>Factory: model_name, precision, ep
    Factory->>Config: from_pretrained()
    Config-->>Factory: config object
    Factory->>B: __init__(config, io_dtype, ...)
    B->>B: make_inputs_and_outputs()
    B->>B: make_graph()
    B-->>Factory: ONNX IR Model
    Factory->>Factory: Save model.onnx & genai_config.json
```
Sources: [src/python/py/models/builder.py:178-220](), [src/python/py/models/builders/base.py:127-142]()

### Key Customization Mechanisms
*   **RoPE Scaling**: Handled via `rope_attrs`. For example, `HunyuanDenseV1Model` bakes the Dynamic NTK-alpha scaling directly into a static `rope_theta` to maintain ONNX compatibility [src/python/py/models/builders/hunyuan.py:27-46]().
*   **MoE (Mixture of Experts)**: `GPTOSSModel` and others implement `make_moe_fused` for EPs that support it (CUDA, WebGPU) and `make_moe_decomposed` for others [src/python/py/models/builders/gptoss.py:74-80]().
*   **QK Norm**: Architectures like `Hunyuan` require applying RoPE *before* LayerNorm on Query/Key tensors, which is handled by overriding `make_attention_qk_rope_and_norm` [src/python/py/models/builders/hunyuan.py:66-69]().
*   **MTP (Multi-Token Prediction)**: Qwen 3.5 models support MTP, which involves a separate `mtp.onnx` model for self-speculation. The `Qwen35MoEModel` handles the generation of this model and sharing initializers with the main decoder [test/python/builder/test_qwen_mtp_export.py:40-46](), [test/python/builder/test_qwen_mtp_export.py:50-62]().
*   **Linear Attention**: Qwen 3.5 models can use `linear_attention` or `gated_delta_net` operators, which require specific CUDA EP and unwindowed recurrent state configurations [src/python/py/models/builders/qwen.py:116-132]().

### Summary Support Matrix
| Architecture | Builder Class | Notable Feature |
| :--- | :--- | :--- |
| **Llama** | `LlamaModel` | Standard GQA/RMSNorm |
| **Gemma** | `GemmaModel`, `Gemma2Model`, `Gemma3Model` | Specific head dimension logic |
| **Phi** | `PhiModel`, `Phi3MiniModel`, `Phi3VModel`, `Phi3MiniLongRoPEModel`, `Phi3MoELongRoPEModel`, `Phi3SmallLongRoPEModel`, `Phi3SmallModel`, `Phi4MMModel` | LongRoPE support, vision-language |
| **Qwen** | `QwenModel`, `Qwen3Model`, `Qwen35Model`, `Qwen35MoEModel`, `Qwen25VLTextModel`, `Qwen3VLTextModel`, `VideoChatFlashQwenModel` | 3D Position IDs (MRoPE), QK Norm, MoE, MTP, Linear Attention |
| **Whisper** | `WhisperModel` | Encoder-Decoder split |
| **GPT-OSS** | `GPTOSSModel` | MoE support |
| **Ernie** | `ErnieModel` | Interleaved RoPE, compression ratio |
| **InternLM2** | `InternLM2Model` | |
| **ChatGLM** | `ChatGLMModel` | |
| **Granite** | `GraniteModel`, `GraniteMoEHybridModel` | MoE support |
| **Hunyuan** | `HunyuanDenseV1Model` | RoPE-then-Norm ordering, Dynamic NTK-alpha RoPE |
| **Nemotron** | `NemotronModel` | |
| **OLMo** | `OLMoModel` | |
| **SmolLM3** | `SmolLM3Model` | |
| **LFM2** | `LFM2Model` | Hybrid attention/conv state |
| **Drafters** | `DFlash2Builder`, `DSparkBuilder` | Speculative decoding, block-diffusion |

Sources: [src/python/py/models/builder.py:20-54](), [src/python/py/models/builders/base.py:36-80]()

---

# Page: Quantization Techniques

# Quantization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmake/deps.txt](cmake/deps.txt)
- [examples/python/qwen-3.6-mtp.py](examples/python/qwen-3.6-mtp.py)
- [src/models/model_type.h](src/models/model_type.h)
- [src/python/py/models/builders/__init__.py](src/python/py/models/builders/__init__.py)
- [src/python/py/models/loaders/LOADERS.md](src/python/py/models/loaders/LOADERS.md)
- [src/python/py/models/loaders/base.py](src/python/py/models/loaders/base.py)
- [src/python/py/models/loaders/modelopt.py](src/python/py/models/loaders/modelopt.py)
- [src/python/py/models/loaders/quant-auto.md](src/python/py/models/loaders/quant-auto.md)
- [src/python/py/models/loaders/quant_auto.py](src/python/py/models/loaders/quant_auto.py)
- [src/python/py/models/loaders/quant_model.py](src/python/py/models/loaders/quant_model.py)
- [test/python/builder/test_gqa_attributes.py](test/python/builder/test_gqa_attributes.py)
- [test/python/builder/test_kv_cache_calibration.py](test/python/builder/test_kv_cache_calibration.py)
- [test/python/builder/test_qmoe_weights.py](test/python/builder/test_qmoe_weights.py)
- [test/python/builder/test_quantized_kv_cache.py](test/python/builder/test_quantized_kv_cache.py)
- [test/python/builder/test_qwen_fp8_linear_attn.py](test/python/builder/test_qwen_fp8_linear_attn.py)
- [test/python/builder/test_qwen_nvfp4_validation.py](test/python/builder/test_qwen_nvfp4_validation.py)
- [test/python/builder/test_tied_embeddings.py](test/python/builder/test_tied_embeddings.py)
- [test/python/models/test_modelopt_loader.py](test/python/models/test_modelopt_loader.py)
- [test/python/models/test_nvfp4_repack.py](test/python/models/test_nvfp4_repack.py)

</details>



The ONNX Runtime GenAI model builder provides a comprehensive suite of quantization techniques designed to reduce model size and improve inference performance while maintaining accuracy. These techniques are primarily implemented within the `builders` subsystem, leveraging `onnxruntime.quantization` and specialized logic for repacking weights from various sources like Hugging Face (PyTorch), AutoGPTQ, AutoAWQ, and GGUF.

## INT4 Weight-Only Quantization

INT4 quantization is the primary method for compressing Large Language Models (LLMs) in this repository. It reduces the weight precision to 4 bits while keeping activations in higher precision (typically FP16 or BF16).

### Quantization Algorithms
The builder supports several algorithms for generating INT4 weights:

| Algorithm | Description | Code Reference |
| :--- | :--- | :--- |
| **RTN** | Round-to-Nearest. A simple and fast quantization method. | [test/python/builder/test_tied_embeddings.py:132-132]() |
| **K-Quant** | A more advanced quantization scheme often used for high-accuracy 4-bit weights. | [test/python/builder/test_tied_embeddings.py:134-134]() |
| **AWQ** | Activation-aware Weight Quantization. The builder can load pre-quantized AWQ models. | [src/python/py/models/loaders/quant_model.py:8-8]() |

### Implementation Flow
The `Model` class in `base.py` manages the quantization process during the ONNX graph construction. It uses `MatMulNBitsQuantizer` to transform `MatMul` operations into quantized versions.

```mermaid
graph TD
    subgraph "Quantization Data Flow"
    A["PyTorch Weights (HF/Disk)"] --> B["QuantizedModel / GGUFModel"]
    B --> C["Weight Unpacking"]
    C --> D["Repacking into ORT Format"]
    D --> E["MatMulNBitsQuantizer"]
    E --> F["ONNX MatMulNBits Node"]
    end
    
    subgraph "Code Entities"
    B_Entity["QuantModel class"]
    E_Entity["MatMulNBitsQuantizer"]
    end

    B --- B_Entity
    E --- E_Entity
```
*Sources: [test/python/builder/test_tied_embeddings.py:131-134](), [src/python/py/models/loaders/quant_model.py:16-36](), [test/python/builder/test_qmoe_weights.py:62-66]() *

## NVFP4 and FP8 Quantization

ONNX Runtime GenAI supports NVIDIA's FP4 (NVFP4) and FP8 quantization schemes, particularly for models targeting CUDA execution providers. These formats offer further memory and performance benefits.

### NVFP4
NVFP4 is a 4-bit floating-point format. The builder handles the specific packing and scaling required for NVFP4 weights.
*   **Weight Packing**: NVFP4 weights are typically packed into `uint8` tensors, where each byte contains two 4-bit values. The builder includes logic to repack these from Model Optimizer's K-packed layout to QMoE's N-packed layout for the ORT CUDA QMoE kernel [test/python/models/test_nvfp4_repack.py:16-21]().
*   **Scaling**: NVFP4 uses block scales (FP8) and a global scale (FP32) for dequantization [test/python/models/test_nvfp4_repack.py:9-11]().
*   **Validation**: The `make_matmul_block_quantized_nvfp4_weight` function validates that the input weight is in the correct packed `uint8` format [test/python/builder/test_qwen_nvfp4_validation.py:27-31]().

### FP8
FP8 (specifically `float8_e4m3fn`) is an 8-bit floating-point format.
*   **Weight-Only vs. Calibrated**: For linear attention projections, FP8 is typically weight-only, meaning only the weights are quantized. For self-attention, calibrated input scales are preserved [test/python/builder/test_qwen_fp8_linear_attn.py:28-38](), [test/python/builder/test_qwen_fp8_linear_attn.py:42-51]().
*   **Validation**: The `make_matmul_block_quantized_fp8_weight` function ensures the weight is `float8_e4m3fn` [test/python/builder/test_qwen_nvfp4_validation.py:19-23]().

```mermaid
graph TD
    A[Model Optimizer / Compressed Tensors] --> B{NVFP4 / FP8 Weights}
    B -- NVFP4 --> C[Packed uint8 weights]
    B -- FP8 --> D[float8_e4m3fn weights]
    C --> E[Block Scales (FP8)]
    C --> F[Global Scale (FP32)]
    D --> G[Weight Scale (FP8)]
    E & F & G --> H[Model.make_matmul_block_quantized_nvfp4_weight / Model.make_matmul_block_quantized_fp8_weight]
    H --> I[ONNX MatMulNBits / MatMulFloat8]
```
*Sources: [test/python/models/test_nvfp4_repack.py:9-11](), [test/python/builder/test_qwen_fp8_linear_attn.py:28-38](), [test/python/builder/test_qwen_fp8_linear_attn.py:42-51](), [test/python/builder/test_qwen_nvfp4_validation.py:19-23](), [test/python/builder/test_qwen_nvfp4_validation.py:27-31]()*

## QDQ Patterns for TensorRT

For the `NvTensorRtRtx` (TensorRT) execution provider, the builder utilizes **QDQ (Quantize-Dequantize)** patterns. When the execution provider is set to `NvTensorRtRtx`, the builder automatically enables the `use_qdq` flag.

*   **Logic**: If `execution_provider == "NvTensorRtRtx"`, the builder sets `extra_options["use_qdq"] = True`.
*   **Purpose**: This allows TensorRT to identify quantization boundaries and optimize the kernels for RTX hardware.

## GGUF and ModelOpt/quant-auto Loaders

The builder integrates with various external quantization formats through specialized loaders.

### GGUF Model Loading
The `GGUFModel` class allows the builder to ingest models in the GGUF format (popularized by llama.cpp). It mimics the interface of a Hugging Face PyTorch model so that the existing conversion logic can be reused.

### ModelOpt and QuantAuto Loaders
The `QuantModel` class acts as a dispatcher for different quantized model formats.
*   `ModeloptModel`: Handles models quantized using Microsoft's Model Optimizer, including `compressed-tensors` format [src/python/py/models/loaders/quant_model.py:33-33]().
*   `QuantAutoModel`: A generic loader for automatically detecting and loading various quantization formats [src/python/py/models/loaders/quant_model.py:35-35]().

```mermaid
graph TD
    A[Quantized Checkpoint] --> B{QuantModel.from_pretrained()}
    B -- "quant_type='modelopt' or 'compressed-tensors'" --> C[ModeloptModel]
    B -- "quant_type='quant_auto'" --> D[QuantAutoModel]
    B -- "quant_type='awq'" --> E[AWQModel]
    B -- "quant_type='gptq'" --> F[GPTQModel]
    B -- "quant_type='olive'" --> G[OliveModel]
    B -- "quant_type='quark'" --> H[QuarkModel]
    C & D & E & F & G & H --> I[Standardized Quantized Tensors]
```
*Sources: [src/python/py/models/loaders/quant_model.py:16-36](), [src/python/py/models/loaders/modelopt.py](), [src/python/py/models/loaders/quant_auto.py]() *

## Quantized KV Cache

The KV cache (Key-Value cache) can also be quantized to reduce memory footprint, which is crucial for long sequence generation.

### Supported Schemes
The `kv_cache_quant_scheme` option allows specifying the quantization for the KV cache.
*   `none`: No quantization.
*   `int8_per_tensor`, `int8_per_channel`: 8-bit integer quantization.
*   `int4_per_tensor`, `int4_per_channel`: 4-bit integer quantization.
*   `fp8_per_tensor`, `fp8_per_channel`: 8-bit floating-point quantization.

### Implementation Details
*   **Validation**: The `check_extra_options` function validates the `kv_cache_quant_scheme` and ensures it's supported by the chosen execution provider (currently CPU and CUDA only) [test/python/builder/test_quantized_kv_cache.py:103-105](), [test/python/builder/test_quantized_kv_cache.py:127-129]().
*   **Attributes**: The `make_kv_cache_init` function sets the `quant_scheme`, `quant_mode`, and `bit_width` attributes for the KV cache [test/python/builder/test_quantized_kv_cache.py:163-174]().
*   **Scale Initializers**: `make_kv_cache_scale_initializers` creates the necessary scale initializers (per-tensor or per-channel) based on the chosen scheme [test/python/builder/test_kv_cache_calibration.py:10-10]().
*   **GQA Integration**: The `make_group_query_attention` function wires these scale inputs and quantization attributes onto the `GroupQueryAttention` node [test/python/builder/test_gqa_attributes.py:116-129]().

```mermaid
graph TD
    A[Model Builder] --> B{kv_cache_quant_scheme option}
    B -- "int4/int8/fp8_per_tensor/channel" --> C[Model.make_kv_cache_init()]
    C --> D[KV Cache Attributes: quant_scheme, quant_mode, bit_width]
    C --> E[Model.make_kv_cache_scale_initializers()]
    E --> F[K/V Scale Initializers]
    D & F --> G[Model.make_group_query_attention()]
    G --> H[GroupQueryAttention ONNX Node with Quant Attributes and Scale Inputs]
```
*Sources: [test/python/builder/test_quantized_kv_cache.py:91-101](), [test/python/builder/test_quantized_kv_cache.py:103-105](), [test/python/builder/test_quantized_kv_cache.py:127-129](), [test/python/builder/test_quantized_kv_cache.py:163-174](), [test/python/builder/test_gqa_attributes.py:116-129](), [test/python/builder/test_kv_cache_calibration.py:10-10]()*

## The QuantizedModel Class

The `QuantModel` (and its helper `QuantizedTensorModule`) is a critical abstraction for handling models already quantized by external tools like AutoGPTQ or Quark. It provides logic to unpack these weights and repack them into the standard format expected by ONNX Runtime.

### Data Structure for Quantized Weights
The `QuantizedTensorModule` stores the necessary components for a quantized linear layer:
*   `qweight`: The packed 4-bit weights [src/python/py/models/loaders/base.py:100-100]().
*   `scales`: The quantization scales [src/python/py/models/loaders/base.py:101-101]().
*   `qzeros`: The zero points [src/python/py/models/loaders/base.py:102-102]().
*   `g_idx`: The group index for group-wise quantization [src/python/py/models/loaders/base.py:103-103]().

### Mixture of Experts (MoE) Quantization
For MoE models (like Mixtral or Phi-3-MoE), the `QuantizedExperts` class manages the quantization of multiple expert layers, supporting specialized formats like **QMoE** with 8-bit quantization options [test/python/builder/test_qmoe_weights.py:110-111]().

```mermaid
classDiagram
    class QuantModel {
        +from_pretrained(quant_type, **kwargs)
    }
    class QuantizedTensorModule {
        +qweight: Tensor
        +scales: Tensor
        +qzeros: Tensor
        +g_idx: Tensor
        +bits: int
        +group_size: int
    }
    class QuantizedExperts {
        +fc1_weights: Tensor
        +fc2_weights: Tensor
        +add_expert()
    }
    QuantModel *-- QuantizedTensorModule
    QuantModel *-- QuantizedExperts
```
*Sources: [src/python/py/models/loaders/quant_model.py:16-36](), [src/python/py/models/loaders/base.py:99-106](), [test/python/builder/test_qmoe_weights.py:110-111]()*

## Quantization Options

Users can customize the quantization process via `extra_options` passed to the builder:

| Option | Description |
| :--- | :--- |
| `int4_block_size` | Size of the quantization block (e.g., 32, 64, 128). |
| `int4_is_symmetric` | Whether to use symmetric quantization (True/False). |
| `int4_op_types_to_quantize` | Specific ONNX ops to target (default: `MatMul`). |
| `int4_nodes_to_exclude` | List of node names to skip during quantization. |
| `use_8bits_moe` | Enables 8-bit quantization specifically for MoE experts. |

*Sources: [test/python/builder/test_tied_embeddings.py:58-61]()*

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/python/README](benchmark/python/README)
- [docs/RuntimeOptions.md](docs/RuntimeOptions.md)
- [examples/c/.gitignore](examples/c/.gitignore)
- [examples/c/CMakeLists.txt](examples/c/CMakeLists.txt)
- [examples/c/README.md](examples/c/README.md)
- [examples/c/src/whisper.cpp](examples/c/src/whisper.cpp)
- [examples/csharp/README.md](examples/csharp/README.md)
- [examples/python/README.md](examples/python/README.md)

</details>



This page provides an overview of the practical examples and tutorials available in the ONNX Runtime GenAI repository. These examples demonstrate how to use the library across different programming languages (Python, C#, and C/C++) for various use cases including text generation, question answering, chat applications, and multimodal scenarios.

## Overview of Examples

ONNX Runtime GenAI includes example applications that demonstrate how to use the library effectively with popular models like Phi, Llama, Qwen, and Whisper. These examples cover a range of scenarios from simple text generation to complex multimodal interactions with vision and audio models.

### Natural Language to Code Entity Mapping
The following diagram bridges conceptual user actions to the specific code entities and files that implement them across the examples.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        chat["'Maintain a conversation'"]
        qa["'Ask a single question'"]
        batch["'Process multiple prompts'"]
        mm["'Analyze images/audio'"]
        speech["'Transcribe speech'"]
    end
    
    subgraph "Code Entity Space"
        chat_impl["model-chat.py / ModelChat.csproj / model_chat.cpp"]
        qa_impl["model-qa.py / model_qa.cpp"]
        batch_impl["model-generate.py"]
        mm_impl["model-mm.py / ModelMM.csproj / model_mm.cpp"]
        speech_impl["whisper.py / nemotron_speech.py / whisper.cpp / nemotron_speech.cpp"]
        
        common["common.py / Common.cs / common.cpp"]
        api["ort_genai.Model / ort_genai.Generator"]
    end
    
    chat --> chat_impl
    qa --> qa_impl
    batch --> batch_impl
    mm --> mm_impl
    speech --> speech_impl
    
    chat_impl & qa_impl & batch_impl & mm_impl & speech_impl -.-> common
    common -.-> api
```
Sources: [examples/python/model-qa.py](), [examples/python/model-chat.py](), [examples/python/model-generate.py](), [examples/python/model-mm.py](), [examples/c/src/whisper.cpp](), [examples/csharp/README.md](), [examples/c/src/nemotron_speech.cpp](), [examples/python/nemotron_speech.py]()

## Typical Workflow

Most examples follow a common workflow pattern, regardless of programming language, centered around the `og.Generator` lifecycle.

```mermaid
sequenceDiagram
    participant User
    participant App as "Application"
    participant Model as "ort_genai.Model"
    participant Tokenizer as "ort_genai.Tokenizer"
    participant Params as "ort_genai.GeneratorParams"
    participant Generator as "ort_genai.Generator"
    
    User->>App: Input prompt
    App->>Model: Create(model_path)
    App->>Tokenizer: Create(Model)
    App->>Params: Create(Model)
    App->>Params: SetSearchOption(...)
    App->>Generator: Create(Model, Params)
    App->>Tokenizer: Encode(text)
    App->>Generator: SetInputs(inputs)
    
    loop !Generator.IsDone()
        Generator->>Generator: GenerateNextToken()
        Generator->>App: Get
        App->>User: Decode & Stream
    end
```
Sources: [examples/python/model-qa.py:32-139](), [examples/python/model-chat.py:22-138](), [examples/python/model-generate.py:35-77](), [examples/c/src/whisper.cpp:51-63]()

## Python Examples

Python examples serve as the primary reference for feature implementation, including advanced features like **Guidance** and **Tool Calling**.

*   **Question Answering (`model-qa.py`)**: Demonstrates a single interaction loop without history preservation. [examples/python/model-qa.py:71-163]().
*   **Chat Application (`model-chat.py`)**: Implements multi-turn conversations by maintaining the `ort_genai.Generator` state and utilizing `generator.rewind_to()` for history management. [examples/python/model-chat.py:89-153]().
*   **Multimodal (`model-mm.py`)**: Uses the `MultiModalProcessor` to handle interleaved text, images, and audio. [examples/python/model-mm.py:47-133]().
*   **Batch Generation (`model-generate.py`)**: Showcases `tokenizer.encode_batch()` and simultaneous sequence generation. [examples/python/model-generate.py:55-83]().
*   **Speech Examples (`whisper.py`, `nemotron_speech.py`)**: Demonstrate audio transcription using `ort_genai.MultiModalProcessor` for Whisper and Nemotron Speech models.
*   **Engine Examples (`engine/`)**: Illustrate continuous batching and tool calling with the `ort_genai.Engine` API. [examples/python/engine/tool-calling.py]()

For details, see [Python Examples](#6.1).

## C# Examples

The C# examples are organized into distinct projects within the `examples/csharp` directory, focusing on .NET integration.

*   **ModelChat & ModelMM**: Managed implementations of the chat and multimodal workflows. [examples/csharp/README.md:20-32]().
*   **NemotronSpeech**: Demonstrates streaming speech transcription with the Nemotron Speech model.
*   **AI Integration**: Demonstrates the `OnnxRuntimeGenAIChatClient` which integrates with `Microsoft.Extensions.AI` for standardized AI service consumption in C#.
*   **Tool Calling**: Provides examples for JSON Schema and Lark Grammar constraints via `GeneratorParams`. [examples/csharp/README.md:79-87]().

For details, see [C# Examples](#6.2).

## C++ Examples

C++ examples provide the highest performance and lowest-level access, demonstrating both the C++ RAII wrapper (`ort_genai.h`) and the raw C API (`ort_genai_c.h`).

*   **Build System**: Uses a unified `CMakeLists.txt` that handles dependencies like `nlohmann_json` and `CLI11`. [examples/c/CMakeLists.txt:6-22]().
*   **Core Examples (`model_qa.cpp`, `model_chat.cpp`, `model_mm.cpp`)**: Implement question answering, chat, and multimodal interactions. [examples/c/README.md:67-101]()
*   **Speech Processing (`whisper.cpp`, `nemotron_speech.cpp`)**: Detailed implementations for Whisper and Nemotron Speech (streaming ASR). [examples/c/src/whisper.cpp:13-75]().
*   **Runtime Control**: Demonstrates dynamic features like `terminate_session` to abort generation mid-loop. [docs/RuntimeOptions.md:5-16]().

For details, see [C++ Examples](#6.3).

## Cross-Language Feature Support

| Feature | Python | C# | C++ |
| :--- | :---: | :---: | :---: |
| **Streaming Output** | Yes | Yes | Yes |
| **Multimodal (Vision/Audio)** | Yes | Yes | Yes |
| **Tool Calling / Guidance** | Yes | Yes | Yes |
| **Batching** | Yes | Yes | Yes |
| **Runtime Profiling** | Yes | Yes | Yes |
| **Nemotron Speech** | Yes | Yes | Yes |

Sources: [examples/python/common.py:13-23](), [docs/RuntimeOptions.md:17-39](), [examples/c/README.md:103-118](), [examples/csharp/README.md:72-87](), [examples/python/nemotron_speech.py](), [examples/c/src/nemotron_speech.cpp]()

---

# Page: Python Examples

# Python Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/tsaoptions.json](.config/tsaoptions.json)
- [.lintrunner.toml](.lintrunner.toml)
- [benchmark/python/README](benchmark/python/README)
- [benchmark/python/benchmark_e2e.py](benchmark/python/benchmark_e2e.py)
- [benchmark/python/benchmark_engine_guidance.py](benchmark/python/benchmark_engine_guidance.py)
- [benchmark/python/benchmark_multimodal.py](benchmark/python/benchmark_multimodal.py)
- [cgmanifests/generate_cgmanifest.py](cgmanifests/generate_cgmanifest.py)
- [cgmanifests/generated/cgmanifest.json](cgmanifests/generated/cgmanifest.json)
- [cgmanifests/print_submodule_info.py](cgmanifests/print_submodule_info.py)
- [docs/RuntimeOptions.md](docs/RuntimeOptions.md)
- [examples/c/.gitignore](examples/c/.gitignore)
- [examples/c/CMakeLists.txt](examples/c/CMakeLists.txt)
- [examples/c/README.md](examples/c/README.md)
- [examples/c/src/whisper.cpp](examples/c/src/whisper.cpp)
- [examples/csharp/README.md](examples/csharp/README.md)
- [examples/python/README.md](examples/python/README.md)
- [examples/python/engine/continuous-batching.py](examples/python/engine/continuous-batching.py)
- [examples/python/engine/model-qa.py](examples/python/engine/model-qa.py)
- [examples/python/engine/tool-calling.py](examples/python/engine/tool-calling.py)
- [examples/python/model-chat.py](examples/python/model-chat.py)
- [examples/python/model-generate.py](examples/python/model-generate.py)
- [examples/python/model-mm.py](examples/python/model-mm.py)
- [examples/python/model-qa.py](examples/python/model-qa.py)
- [examples/python/whisper.py](examples/python/whisper.py)
- [examples/python/winml.py](examples/python/winml.py)

</details>



This page documents the Python examples provided in the ONNX Runtime GenAI repository. These examples demonstrate how to use the Python API for text generation, question answering, multi-modal processing, and speech tasks using various models with ONNX Runtime.

## Overview of Python Examples

The repository includes several Python examples that demonstrate different use cases:

| Example | Description |
|---------|-------------|
| `model-qa.py` | Question-answering with various LLMs, including tool-calling support. |
| `model-chat.py` | Multi-turn chat interactions with stateful memory and rewind capability. |
| `model-generate.py` | Basic text generation with batch processing support. |
| `model-mm.py` | Multi-modal processing for vision-language and audio-language models. |
| `whisper.py` | Automatic Speech Recognition (ASR) using Whisper models. |
| `nemotron_speech.py` | Streaming ASR using Nemotron Speech models. |
| `engine/continuous-batching.py` | Demonstrates continuous batching with the `og.Engine` for concurrent requests. |
| `engine/tool-calling.py` | Illustrates tool calling with the `og.Engine` and guidance. |
| `common.py` | Utility framework for model configuration, EP registration, and chat templates. |

Sources: [examples/python/model-qa.py:1-20](), [examples/python/model-chat.py:1-11](), [examples/python/model-generate.py:1-11](), [examples/python/model-mm.py:1-23](), [examples/python/whisper.py:1-12](), [examples/python/engine/continuous-batching.py:1-12](), [examples/python/engine/tool-calling.py:1-14]()

## Text Generation Workflow

The general workflow for text generation using ONNX Runtime GenAI's Python API follows this pattern:

```mermaid
sequenceDiagram
    participant "User/Script" as user
    participant "og.Config" as config
    participant "og.Model" as model
    participant "og.Tokenizer" as tokenizer
    participant "og.GeneratorParams" as params
    participant "og.Generator" as generator
    
    user->>config: Create og.Config(model_path)
    user->>model: Create og.Model(config)
    model->>tokenizer: Create og.Tokenizer(model)
    user->>params: Create og.GeneratorParams(model)
    user->>params: set_search_options(**options)
    user->>generator: Create og.Generator(model, params)
    user->>tokenizer: encode(prompt)
    tokenizer->>generator: append_tokens(input_tokens)
    
    loop Generation
        generator->>generator: generate_next_token()
        generator->>user: get_next_tokens()
        user->>tokenizer: decode(new_token)
    end
```

Sources: [examples/python/model-qa.py:32-137](), [examples/python/model-generate.py:35-83]()

## Multi-Modal Processing

The `model-mm.py` example demonstrates how to process multiple inputs (text, images, and audio) using the `og.MultiModalProcessor`.

### Multi-Modal Data Flow

```mermaid
graph TD
    subgraph "Inputs"
        text_in["User Text Prompt"]
        image_in["Image Files"]
        audio_in["Audio Files"]
    end

    subgraph "Processor Logic"
        processor["og.MultiModalProcessor"]
        model_mm["og.Model"]
    end

    subgraph "Generator Execution"
        gen_params["og.GeneratorParams"]
        gen_mm["og.Generator"]
    end

    text_in --> processor
    image_in --> processor
    audio_in --> processor
    model_mm --> processor
    
    processor --> processed_inputs["NamedTensors (inputs)"]
    processed_inputs --> gen_mm
    
    gen_params --> gen_mm
    gen_mm --> output_tokens["Generated Tokens"]
```

In `model-mm.py`, the `og.MultiModalProcessor` is created via `model.create_multimodal_processor()` [examples/python/model-mm.py:47](). It takes the combined prompt and media data to produce the inputs for the generator [examples/python/model-mm.py:132]().

Sources: [examples/python/model-mm.py:34-133]()

## Utility Framework (`common.py`)

The `common.py` script provides a shared infrastructure used across most Python examples to handle repetitive tasks like configuration management and template application.

### Key Functions

*   **`get_config`**: Loads `og.Config` and handles Execution Provider (EP) registration and search option overlays [examples/python/common.py:53-99]().
*   **`apply_chat_template`**: Formats messages into a model-specific string using `tokenizer.apply_chat_template` and optional Jinja templates [examples/python/common.py:133-156]().
*   **`register_ep`**: Manages the registration of hardware-specific libraries (e.g., CUDA, DirectML) [examples/python/common.py:26-51]().
*   **`get_guidance`**: Integrates with the guidance/tool-calling subsystem for constrained generation [examples/python/model-qa.py:55-62]().

Sources: [examples/python/common.py:1-187]()

## Interactive Chat and Rewind

The `model-chat.py` script supports stateful multi-turn conversations. A significant feature is the `rewind_to` capability, which allows the generator to "forget" recent turns while retaining the system prompt context.

```python
# Rewind the generator to the system prompt. This will erase all the chat history with the model.
if args.rewind:
    generator.rewind_to(system_prompt_length)
```

This uses the `generator.rewind_to(length)` method to reset the internal KV cache and token state to a specific point in the sequence.

Sources: [examples/python/model-chat.py:173-175]()

## Speech Recognition (Whisper and Nemotron Speech)

The `whisper.py` script provides a specialized implementation for ASR using Whisper models. It uses `og.Audios.open()` to load audio files and a `decoder_prompt_tokens` sequence to guide the transcription process.

### Whisper Transcription Loop
1.  **Audio Loading**: `og.Audios.open(*audio_paths)` [examples/python/whisper.py:50]().
2.  **Input Processing**: The processor handles the audio and a transcription prompt (e.g., `<|startoftranscript|><|en|><|transcribe|><|notimestamps|>`) [examples/python/whisper.py:54-56]().
3.  **Beam Search**: Whisper typically uses beam search, configured via `num_beams` in `GeneratorParams` [examples/python/whisper.py:61]().

The `nemotron_speech.py` example demonstrates streaming ASR with Nemotron Speech models. This involves continuous processing of audio chunks.

Sources: [examples/python/whisper.py:23-83]()

## Engine Examples (Continuous Batching and Tool Calling)

The `engine/` directory contains examples showcasing advanced features of the `og.Engine` for server-side concurrent request handling.

### Continuous Batching

The `engine/continuous-batching.py` example demonstrates how to use the `og.Engine` to process multiple requests concurrently, optimizing throughput by continuously batching requests. This is crucial for high-performance inference servers.

### Tool Calling with `og.Engine`

The `engine/tool-calling.py` script illustrates a complete tool-calling round trip using the `og.Engine`. It shows how to:
1.  Define tools using JSON.
2.  Apply chat templates to incorporate tool definitions into the prompt.
3.  Use `og.TurnOptions` to set guidance (e.g., `lark_grammar`) for constraining the model's output to a tool call format [examples/python/engine/tool-calling.py:128-134]().
4.  Parse the tool call from the model's output [examples/python/engine/tool-calling.py:59-72]().
5.  Execute the tool (simulated in the example) and feed the result back to the model for a continuation turn [examples/python/engine/tool-calling.py:150-154]().

The example uses `TOOL_CALL_START` and `TOOL_CALL_END` tokens to delimit tool calls in the generated output [examples/python/engine/tool-calling.py:15-16]().

#### Tool Calling Data Flow

```mermaid
sequenceDiagram
    participant "Client" as client
    participant "og.Engine" as engine
    participant "og.Request" as request
    participant "og.Tokenizer" as tokenizer
    participant "Tool Executor" as tool_executor

    client->>engine: Create og.Engine(model)
    client->>tokenizer: Create og.Tokenizer(model)
    client->>request: Create og.Request(options)
    client->>tokenizer: apply_chat_template(messages, tools)
    client->>request: begin_turn(prompt_tokens, tool_call_turn_options)
    
    loop Engine Run
        client->>engine: run(event_buffer)
        engine-->>client: og.EngineEvent (TOKEN)
    end
    client->>client: Collect tool call output
    client->>tool_executor: parse_tool_call(output)
    tool_executor-->>client: tool_result
    
    client->>tokenizer: encode(tool_result_fragment)
    client->>request: begin_turn(continuation_tokens, continuation_turn_options)
    
    loop Engine Run
        client->>engine: run(event_buffer)
        engine-->>client: og.EngineEvent (TOKEN)
    end
    client->>client: Collect final answer
    client->>request: close()
```

Sources: [examples/python/engine/tool-calling.py:1-169](), [benchmark/python/benchmark_engine_guidance.py:1-246]()

## Performance and Benchmarking

The `benchmark/python/benchmark_e2e.py` and `benchmark/python/benchmark_multimodal.py` scripts provide end-to-end metrics for various pipelines. They monitor:
*   **Memory Usage**: Tracks peak CPU/GPU memory during generation [benchmark/python/benchmark_e2e.py:44-75](), [benchmark/python/benchmark_multimodal.py:40-72]().
*   **Throughput**: Calculates Time to First Token (TTFT) and tokens per second (tps) [benchmark/python/benchmark_e2e.py:128-135](), [benchmark/python/benchmark_multimodal.py:83-89]().
*   **Latency**: Measures processing latency, prompt latency, and sampling latency [benchmark/python/benchmark_e2e.py:120-127](), [benchmark/python/benchmark_multimodal.py:80-82]().

The `benchmark/python/benchmark_engine_guidance.py` script specifically benchmarks the performance impact of guidance (constrained decoding) within the `og.Engine`. It compares guided and unguided requests to measure setup latency, time to first token, inter-token latency, decode throughput, and schema compliance [benchmark/python/benchmark_engine_guidance.py:1-246]().

Sources: [benchmark/python/benchmark_e2e.py:1-182](), [benchmark/python/benchmark_multimodal.py:1-202](), [benchmark/python/benchmark_engine_guidance.py:1-246]()

---

# Page: C# Examples

# C# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION_INFO](VERSION_INFO)
- [examples/c/src/model_mm.cpp](examples/c/src/model_mm.cpp)
- [examples/csharp/Common/Common.cs](examples/csharp/Common/Common.cs)
- [examples/csharp/ModelChat/ModelChat.csproj](examples/csharp/ModelChat/ModelChat.csproj)
- [examples/csharp/ModelChat/Program.cs](examples/csharp/ModelChat/Program.cs)
- [examples/csharp/ModelMM/ModelMM.csproj](examples/csharp/ModelMM/ModelMM.csproj)
- [examples/csharp/ModelMM/Program.cs](examples/csharp/ModelMM/Program.cs)
- [examples/csharp/NemotronSpeech/NemotronSpeech.csproj](examples/csharp/NemotronSpeech/NemotronSpeech.csproj)
- [nuget/MANAGED_PACKAGE.md](nuget/MANAGED_PACKAGE.md)
- [nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec](nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec)
- [nuget/PACKAGE.md](nuget/PACKAGE.md)
- [src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj](src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj)
- [src/csharp/OnnxRuntimeGenAIChatClient.cs](src/csharp/OnnxRuntimeGenAIChatClient.cs)
- [src/csharp/OnnxRuntimeGenAIChatClientOptions.cs](src/csharp/OnnxRuntimeGenAIChatClientOptions.cs)
- [test/csharp/Microsoft.ML.OnnxRuntimeGenAI.Tests.csproj](test/csharp/Microsoft.ML.OnnxRuntimeGenAI.Tests.csproj)
- [test/models/multimodal-decoder-no-input-ids/dummy_embedding.onnx](test/models/multimodal-decoder-no-input-ids/dummy_embedding.onnx)
- [test/models/multimodal-decoder-no-input-ids/dummy_text.onnx](test/models/multimodal-decoder-no-input-ids/dummy_text.onnx)
- [test/models/multimodal-decoder-with-input-ids/dummy_embedding.onnx](test/models/multimodal-decoder-with-input-ids/dummy_embedding.onnx)
- [test/models/multimodal-decoder-with-input-ids/dummy_text.onnx](test/models/multimodal-decoder-with-input-ids/dummy_text.onnx)
- [tools/nuget/generate_nuspec_for_native_nuget.py](tools/nuget/generate_nuspec_for_native_nuget.py)

</details>



This document provides a technical walkthrough of the C# examples and integration patterns available in the ONNX Runtime GenAI repository. It covers the core generation loop, multi-modal processing, speech transcription, and the integration with `Microsoft.Extensions.AI`.

## Overview

The C# API provides a managed wrapper around the native ONNX Runtime GenAI library, enabling high-performance generative AI inference in .NET applications. It supports text-only models (e.g., Llama, Phi, Gemma), multi-modal vision-language models (e.g., Phi-3-vision, Qwen2.5-VL), and audio-language models (e.g., Nemotron Speech).

```mermaid
graph TD
    subgraph "Managed Space (.NET)"
        App["C# Application"]
        Client["OnnxRuntimeGenAIChatClient"]
        ModelManaged["Microsoft.ML.OnnxRuntimeGenAI.Model"]
        GeneratorManaged["Microsoft.ML.OnnxRuntimeGenAI.Generator"]
        TokenizerManaged["Microsoft.ML.OnnxRuntimeGenAI.Tokenizer"]

        App -- "Uses" --> Client
        Client -- "Manages" --> ModelManaged
        Client -- "Manages" --> GeneratorManaged
        Client -- "Manages" --> TokenizerManaged

        Client -- "Implements" --> IChatClient["Microsoft.Extensions.AI.IChatClient"]
    end

    subgraph "Native Space (C++)"
        ModelNative["OgaModel (C API)"]
        GeneratorNative["OgaGenerator (C API)"]
        TokenizerNative["OgaTokenizer (C API)"]
        InferenceEngine["ONNX Runtime Inference Engine"]
        SearchAlgorithms["Generation Search Algorithms"]
        TokenizersNative["SentencePiece / HuggingFace Tokenizers"]

        ModelManaged -- "P/Invoke" --> ModelNative
        GeneratorManaged -- "P/Invoke" --> GeneratorNative
        TokenizerManaged -- "P/Invoke" --> TokenizerNative

        ModelNative --> InferenceEngine
        GeneratorNative --> SearchAlgorithms
        TokenizerNative --> TokenizersNative
    end

    subgraph "Example Projects"
        ModelChatProject["examples/csharp/ModelChat"]
        ModelMMProject["examples/csharp/ModelMM"]
        NemotronSpeechProject["examples/csharp/NemotronSpeech"]
        CommonHelper["examples/csharp/Common/Common.cs"]

        ModelChatProject -- "Uses" --> ModelManaged
        ModelMMProject -- "Uses" --> ModelManaged
        NemotronSpeechProject -- "Uses" --> GeneratorManaged
        ModelChatProject -- "Includes" --> CommonHelper
        ModelMMProject -- "Includes" --> CommonHelper
        NemotronSpeechProject -- "Includes" --> CommonHelper
    end
```
Sources: [src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj:1-125](), [src/csharp/OnnxRuntimeGenAIChatClient.cs:18-35](), [nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec:38-51](), [examples/csharp/ModelChat/ModelChat.csproj:1-29](), [examples/csharp/ModelMM/ModelMM.csproj:1-21](), [examples/csharp/NemotronSpeech/NemotronSpeech.csproj:1-22](), [examples/csharp/Common/Common.cs:1-1098]()

## Core Example Projects

### ModelChat (Text Generation)
The `ModelChat` project demonstrates a multi-turn conversation loop using decoder-only models. It uses the `Generator` class to manage state across turns.

**Key Implementation Details:**
- **Initialization**: Loads the model via `new Model(modelPath)` [src/csharp/OnnxRuntimeGenAIChatClient.cs:54-54](). The `Config` class can also be used to load a model, allowing for more detailed configuration [src/csharp/OnnxRuntimeGenAIChatClient.cs:105-106]().
- **Encoding**: Converts text to tokens using `Tokenizer.Encode()` [src/csharp/OnnxRuntimeGenAIChatClient.cs:155-155]().
- **Generation Loop**: Uses `generator.GenerateNextToken()` and `generator.IsDone()` to stream results [nuget/PACKAGE.md:45-49]().
- **Common Helper**: The `Common.cs` utility provides functions like `Common.GetConfig()` to load model configurations and `Common.SetSearchOptions()` to apply generation parameters [examples/csharp/Common/Common.cs:76-122](), [examples/csharp/Common/Common.cs:134-160]().

Sources: [examples/csharp/ModelChat/ModelChat.csproj:1-29](), [examples/csharp/ModelChat/Program.cs](), [nuget/PACKAGE.md:31-50]()

### ModelMM (Multi-Modal)
The `ModelMM` project handles models that accept both text and images (Vision-Language Models).
- **Images**: Passed via path or raw data.
- **Processing**: Uses the `MultiModalProcessor` (native-backed) to handle image embedding and prompt templating. The `Common.ApplyChatTemplate()` function in `Common.cs` is used to format the prompt, which can include image tokens [examples/csharp/Common/Common.cs:163-165]().

Sources: [examples/csharp/ModelMM/ModelMM.csproj:1-21](), [examples/csharp/ModelMM/Program.cs](), [examples/c/src/model_mm.cpp]()

### NemotronSpeech (Audio)
This example demonstrates streaming Automatic Speech Recognition (ASR) using Nemotron models. It utilizes the `SetRuntimeOption` API to configure language-specific transcription at runtime. The `NAudio` NuGet package is used for audio processing [examples/csharp/NemotronSpeech/NemotronSpeech.csproj:13-13]().

```csharp
// Example of setting language for Nemotron Speech
using var generator = new Generator(model, generatorParams);
generator.SetRuntimeOption("lang_id", "9");  // Set to German (ID 9)
```
Sources: [examples/csharp/NemotronSpeech/NemotronSpeech.csproj:1-22]()

## Microsoft.Extensions.AI Integration

The `OnnxRuntimeGenAIChatClient` class bridges ONNX Runtime GenAI with the standard .NET AI abstractions, specifically implementing the `IChatClient` interface from `Microsoft.Extensions.AI.Abstractions` [src/csharp/OnnxRuntimeGenAIChatClient.cs:19-19](), [nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec:16-18]().

### Architecture and Data Flow

```mermaid
sequenceDiagram
    participant App as ".NET Application"
    participant Client as "OnnxRuntimeGenAIChatClient"
    participant ModelManaged as "Microsoft.ML.OnnxRuntimeGenAI.Model"
    participant TokenizerManaged as "Microsoft.ML.OnnxRuntimeGenAI.Tokenizer"
    participant GeneratorManaged as "Microsoft.ML.OnnxRuntimeGenAI.Generator"
    participant CachedGen as "CachedGenerator (Internal)"

    App->>Client: GetStreamingResponseAsync(messages, options)
    activate Client
    Client->>Client: _options?.PromptFormatter or FormatPromptDefault(messages)
    Client->>TokenizerManaged: Encode(formattedPrompt)
    TokenizerManaged-->>Client: Sequences (tokens)

    alt Cached Generator Available and Matches ConversationId
        Client->>CachedGen: Interlocked.Exchange(_cachedGenerator, null)
        Client->>CachedGen: AppendTokenSequences(newTokens)
    else New Generator or Mismatched ConversationId
        Client->>ModelManaged: new Generator(model, generatorParams)
        Client->>GeneratorManaged: AppendTokenSequences(initialTokens)
    end

    loop Generation Loop
        Client->>GeneratorManaged: GenerateNextToken()
        GeneratorManaged-->>Client: Token ID
        Client->>TokenizerManaged: Decode(token ID)
        TokenizerManaged-->>Client: Decoded Text
        Client-->>App: ChatResponseUpdate (yield return)
        alt Generator.IsDone()
            break Loop
        end
    end
    Client->>Client: Cache Generator if EnableCaching is true
    deactivate Client
```
Sources: [src/csharp/OnnxRuntimeGenAIChatClient.cs:140-170](), [src/csharp/OnnxRuntimeGenAIChatClient.cs:234-250](), [src/csharp/OnnxRuntimeGenAIChatClient.cs:151-153](), [src/csharp/OnnxRuntimeGenAIChatClient.cs:155-155]()

### Key Classes

| Class | Role |
|---|---|
| `OnnxRuntimeGenAIChatClient` | Implements `IChatClient`. Manages the lifecycle of `Model`, `Tokenizer`, and `Generator` instances. Provides methods for synchronous and asynchronous chat responses. [src/csharp/OnnxRuntimeGenAIChatClient.cs:19-19]() |
| `OnnxRuntimeGenAIChatClientOptions` | Configuration options for `OnnxRuntimeGenAIChatClient`, including `StopSequences`, `PromptFormatter` delegate, and `EnableCaching`. [src/csharp/OnnxRuntimeGenAIChatClientOptions.cs:12-12]() |
| `CachedGenerator` | An internal helper class within `OnnxRuntimeGenAIChatClient` that wraps a `Generator` instance and its associated `ConversationId` for caching purposes. [src/csharp/OnnxRuntimeGenAIChatClient.cs:38-38]() |

### Implementation of Caching
To optimize multi-turn chat, the client can cache the `Generator` object (and thus the KV cache). This is controlled by `OnnxRuntimeGenAIChatClientOptions.EnableCaching` [src/csharp/OnnxRuntimeGenAIChatClientOptions.cs:71-71](). If the `ConversationId` in `ChatOptions` matches the cached generator, the client appends new tokens to the existing state instead of re-processing the entire prompt [src/csharp/OnnxRuntimeGenAIChatClient.cs:161-170](). The `_cachedGenerator` field is used with `Interlocked.Exchange` for thread-safe access to the cached generator [src/csharp/OnnxRuntimeGenAIChatClient.cs:161-161]().

## Build and Setup

### NuGet Packages
The C# bindings are split into managed and native packages to support various hardware backends.

- **Managed**: `Microsoft.ML.OnnxRuntimeGenAI.Managed` (contains the DLLs for `net8.0`, `netstandard2.0`, `net9.0-android`, etc.) [nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec:38-51](). This package depends on `Microsoft.Extensions.AI.Abstractions` [nuget/Microsoft.ML.OnnxRuntimeGenAI.Managed.nuspec:16-18]().
- **Native**: Backend-specific packages (e.g., `Microsoft.ML.OnnxRuntimeGenAI.Cuda`, `Microsoft.ML.OnnxRuntimeGenAI.DirectML`). These native packages are generated using the `tools/nuget/generate_nuspec_for_native_nuget.py` script [tools/nuget/generate_nuspec_for_native_nuget.py:13-19](). They include the native libraries (`.dll`, `.so`, `.dylib`) for specific runtimes [tools/nuget/generate_nuspec_for_native_nuget.py:141-155]().

The versioning for these packages is derived from the `VERSION_INFO` file [VERSION_INFO:1-1](), which is read during the build process [src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj:56-69]().

### Project Configuration
The examples use conditional logic in `.csproj` files to switch between execution providers (EPs) based on the build configuration:

```xml
<ItemGroup>
    <PackageReference Include="Microsoft.ML.OnnxRuntimeGenAI" Version="0.14.1" Condition=" '$(Configuration)' == 'Debug' OR '$(Configuration)' == 'Release' " />
    <PackageReference Include="Microsoft.ML.OnnxRuntimeGenAI.Cuda" Version="0.14.1" Condition=" '$(Configuration)' == 'Debug_Cuda' OR '$(Configuration)' == 'Release_Cuda' " />
</ItemGroup>
```
Sources: [examples/csharp/ModelChat/ModelChat.csproj:11-13](), [src/csharp/Microsoft.ML.OnnxRuntimeGenAI.csproj:1-125]()

## Usage Patterns

### Tool Calling (Constrained Generation)
C# examples support tool calling via JSON Schema or Lark Grammar. This is configured through `GeneratorParams`. The `Common.SetSearchOptions()` method can be used to apply these parameters [examples/csharp/Common/Common.cs:134-160]().

```powershell
# Running ModelChat with JSON Schema for tool calls
.\ModelChat.exe -m {model_path} -e cuda --response_format json_schema --tools_file tools.json --tool_output
```
Sources: [examples/csharp/Common/Common.cs:134-160]()

### Runtime Options
The `SetRuntimeOption` method allows dynamic control over the generation process without recreating the generator.

- **Termination**: `generator.SetRuntimeOption("terminate_session", "1")`
- **Profiling**: `generator.SetRuntimeOption("enable_profiling", "1")`
- **Language ID**: Used for multilingual speech models.

The `Common.RegisterEP()` function demonstrates how to register execution provider libraries dynamically at runtime [examples/csharp/Common/Common.cs:38-64]().

Sources: [examples/csharp/Common/Common.cs:38-64]()

---

# Page: C++ Examples

# C++ Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/python/README](benchmark/python/README)
- [docs/RuntimeOptions.md](docs/RuntimeOptions.md)
- [examples/c/.gitignore](examples/c/.gitignore)
- [examples/c/CMakeLists.txt](examples/c/CMakeLists.txt)
- [examples/c/README.md](examples/c/README.md)
- [examples/c/src/common.cpp](examples/c/src/common.cpp)
- [examples/c/src/common.h](examples/c/src/common.h)
- [examples/c/src/model_chat.cpp](examples/c/src/model_chat.cpp)
- [examples/c/src/model_qa.cpp](examples/c/src/model_qa.cpp)
- [examples/c/src/whisper.cpp](examples/c/src/whisper.cpp)
- [examples/csharp/README.md](examples/csharp/README.md)
- [examples/python/README.md](examples/python/README.md)

</details>



This page documents the C++ examples provided with the ONNX Runtime GenAI library, demonstrating how to use the C++ API for low-level integration. These examples showcase practical implementations for text generation, multimodal processing with vision, and speech recognition capabilities.

For Python examples, see [Python Examples](#6.1), and for C# examples, see [C# Examples](#6.2).

## Overview

The C++ examples demonstrate how to use ONNX Runtime GenAI's C++ API for different scenarios:

1.  **model_qa.cpp**: Question-answering with streaming output and performance timing [examples/c/src/model_qa.cpp:1-165]().
2.  **model_chat.cpp**: Continuous multi-turn conversation (continuous decoding) [examples/c/src/model_chat.cpp:1-190]().
3.  **model_mm.cpp**: Processing images with multimodal models [examples/c/CMakeLists.txt:130-135]().
4.  **whisper.cpp**: Speech-to-text transcription using the Whisper model [examples/c/src/whisper.cpp:1-175]().
5.  **nemotron_speech.cpp**: Streaming speech-to-text for Nemotron models [examples/c/CMakeLists.txt:144-148]().

## Example Architecture and Flow

The C++ examples follow a standardized pipeline: model initialization, parameter configuration, input processing, and a generation loop.

### Generation Sequence Diagram

Title: Sequence of Generative Inference in C++ Examples
```mermaid
sequenceDiagram
    participant App as "C++ Application (main)"
    participant Common as "common.cpp (GetConfig)"
    participant Model as "OgaModel"
    participant Tokenizer as "OgaTokenizer"
    participant Params as "OgaGeneratorParams"
    participant Generator as "OgaGenerator"
    
    App->>Common: GetConfig(model_path, ep)
    Common-->>App: config
    App->>Model: Create(config)
    App->>Tokenizer: Create(model)
    App->>Params: Create(model)
    App->>App: SetSearchOptions(params, args)
    
    App->>Generator: Create(model, params)
    App->>Tokenizer: Encode(prompt, sequences)
    App->>Generator: AppendTokenSequences(sequences)
    
    loop Until IsDone()
        App->>Generator: GenerateNextToken()
        Generator-->>App: New token
        App->>Generator: GetNextTokens()
        App->>Tokenizer: Decode(token)
    end
```
Sources: [examples/c/src/model_qa.cpp:40-146](), [examples/c/src/common.cpp:263-280]()

### Natural Language to Code Entity Mapping

Title: Mapping User Concepts to C++ API Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt"]
        B["System Instructions"]
        C["Search Strategy (Greedy/Beam)"]
        D["Model Weights & Config"]
    end

    subgraph "Code Entity Space"
        E["OgaTokenizer::Encode()"]
        F["ApplyChatTemplate()"]
        G["OgaGeneratorParams::SetSearchOption()"]
        H["OgaModel::Create()"]
        I["OgaConfig"]
    end

    A --> F
    B --> F
    F --> E
    C --> G
    D --> I
    I --> H
```
Sources: [examples/c/src/model_qa.cpp:42-128](), [examples/c/src/common.cpp:263-280]()

## Core Components

### The `common.cpp` Utility
Most C++ examples rely on `common.cpp` for boilerplate tasks:
*   **Argument Parsing**: Uses `CLI11` to parse `batch_size`, `max_length`, `temperature`, and execution providers [examples/c/src/common.cpp:163-185]().
*   **Config Management**: `GetConfig` handles model path and EP-specific options like `enable_cuda_graph` [examples/c/src/common.cpp:263-280]().
*   **Timing**: The `Timing` class measures "Time to First Token" (TTFT) and "Tokens Per Second" (TPS) [examples/c/src/common.cpp:8-41]().
*   **Guidance**: Handles JSON schema and Lark grammar for constrained decoding [examples/c/src/common.cpp:54-134]().

### Signal Handling and Termination
Examples like `model_qa.cpp` and `model_chat.cpp` implement `TerminateGeneration` using `SIGINT`. This calls `SetRuntimeOption("terminate_session", "1")` on the active `OgaGenerator` to stop generation gracefully when the user presses Ctrl+C [examples/c/src/model_qa.cpp:19-24](), [examples/c/src/model_chat.cpp:20-26]().

## Specialized Examples

### Multimodal Processing (Vision and Audio)
The `whisper.cpp` and `model_mm.cpp` examples use `OgaMultiModalProcessor`.
*   **Audio**: Whisper uses `processor->ProcessAudios(prompts, audios.get())` to generate input tensors from audio files [examples/c/src/whisper.cpp:48]().
*   **Vision**: Multimodal models load images via `OgaImages::Load()` and process them alongside text prompts [examples/c/src/common.h:236-241]().

### Nemotron Speech
The `nemotron_speech.cpp` example demonstrates a streaming ASR (Automatic Speech Recognition) pipeline. It utilizes a specific runtime option `lang_id` to set the transcription language for multilingual models [docs/RuntimeOptions.md:40-47]().

## Build System (CMake)

The examples are built using a unified `CMakeLists.txt` that fetches dependencies like `nlohmann_json` and `CLI11` [examples/c/CMakeLists.txt:6-22]().

### Build Setup
The build system expects the ONNX Runtime and GenAI libraries to be present in `include` and `lib` directories within the `examples/c` folder [examples/c/CMakeLists.txt:51-62]().

| Variable | Default Path |
| :--- | :--- |
| `ORT_INCLUDE_DIR` | `examples/c/include` |
| `OGA_INCLUDE_DIR` | `examples/c/include` |
| `ORT_LIB_DIR` | `examples/c/lib` |
| `OGA_LIB_DIR` | `examples/c/lib` |

### Compilation Commands
To build the Chat and QA examples:
```bash
cmake -S . -B build -DMODEL_QA=ON -DMODEL_CHAT=ON
cmake --build build --config Debug
```
Sources: [examples/c/README.md:40-43](), [examples/c/CMakeLists.txt:24-29]()

## Execution Provider Support
The examples allow overriding the default execution provider via the `-e` flag. Supported providers include:
*   `cpu`
*   `cuda`
*   `dml` (DirectML)
*   `qnn` (Qualcomm AI Engine)
*   `trt-rtx` (NVIDIA TensorRT-RTX)

Sources: [examples/c/README.md:19-34](), [examples/c/src/common.cpp:263-280]()

## Runtime Options
The C++ API allows dynamic control over the generation process via `SetRuntimeOption`.
*   **terminate_session**: Stops or restarts generation [docs/RuntimeOptions.md:5-16]().
*   **enable_profiling**: Dynamically enables ONNX Runtime profiling for specific tokens [docs/RuntimeOptions.md:17-29]().
*   **lang_id**: Sets the language for Nemotron speech models [docs/RuntimeOptions.md:40-47]().

Sources: [docs/RuntimeOptions.md:1-82]()

---

# Page: Model-Specific Tutorials

# Model-Specific Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/speculative_decoding.md](docs/speculative_decoding.md)
- [examples/python/awq-quantized-model.md](examples/python/awq-quantized-model.md)
- [examples/python/awq-quantized-model.py](examples/python/awq-quantized-model.py)
- [examples/python/gemma-3-vision-tutorial.md](examples/python/gemma-3-vision-tutorial.md)
- [examples/python/phi-3-tutorial.md](examples/python/phi-3-tutorial.md)
- [examples/python/phi-3-vision.md](examples/python/phi-3-vision.md)
- [examples/python/phi-3.5-vision.md](examples/python/phi-3.5-vision.md)
- [examples/python/phi-4-multi-modal.md](examples/python/phi-4-multi-modal.md)
- [examples/python/qwen-3.6-mtp.md](examples/python/qwen-3.6-mtp.md)
- [src/python/py/models/loaders/qwen.py](src/python/py/models/loaders/qwen.py)
- [test/python/builder/test_qwen_mtp_head_quant.py](test/python/builder/test_qwen_mtp_head_quant.py)
- [test/python/builder/test_qwen_vl.py](test/python/builder/test_qwen_vl.py)

</details>



This page provides detailed walkthroughs and tutorials for running specific models with ONNX Runtime GenAI. It covers various model types, including large language models (LLMs) like Phi-3, multimodal models such as Phi-3 Vision, Phi-4 Multimodal, and Gemma-3 Vision, as well as advanced techniques like AWQ quantization and Qwen3.6 MTP speculative decoding. Each section guides users through the setup, model conversion (where applicable), and execution steps for these models.

## Phi-3 Models (Mini, Small, Medium, Vision)

The Phi-3 family of models, including mini, small, medium, and vision variants, are supported by ONNX Runtime GenAI. These models are available in various context lengths (4K/8K short context and 128K long context). The long context versions can handle longer prompts but require more memory.

The ONNX models for Phi-3 are hosted on Hugging Face [here](https://huggingface.co/collections/microsoft/phi-3-6626e15e9585a200d2d761e3)(). This tutorial focuses on the Phi-3 mini short context model, but the steps can be adapted for other Phi-3 models by changing the model name.

### Setup

1.  **Install Git Large File Storage (LFS)**: Hugging Face uses `git` for version control. To download the ONNX models, `git lfs` must be installed.
    *   Windows: `winget install -e --id GitHub.GitLFS`
    *   Linux: `apt-get install git-lfs`
    *   MacOS: `brew install git-lfs`
    Then run `git lfs install`.
2.  **Install HuggingFace CLI**:
    ```bash
    pip install huggingface-hub[cli]
    ```

### Running Phi-3 with Different Execution Providers

The following sections detail how to run Phi-3 models on DirectML, NVIDIA CUDA, and CPU. Only one package and model is required based on your hardware.

#### Run with DirectML

1.  **Download the model**:
    ```bash
    huggingface-cli download microsoft/Phi-3-mini-4k-instruct-onnx --include directml/* --local-dir .
    ```
    This downloads the model into a `directml` folder.
2.  **Install ONNX Runtime GenAI**:
    ```bash
    pip install onnxruntime-genai-directml
    ```
3.  **Run the model**: Use the `model-qa.py` example script.
    ```bash
    curl https://raw.githubusercontent.com/microsoft/onnxruntime-genai/main/examples/python/common.py -o common.py
    curl https://raw.githubusercontent.com/microsoft/onnxruntime-genai/main/examples/python/model-qa.py -o model-qa.py
    python model-qa.py -m directml\directml-int4-awq-block-128 -e dml
    ```
    The script will load the model and prompt for input, streaming the output.
    Sources: [examples/python/phi-3-tutorial.md:49-90]()

#### Run with NVIDIA CUDA

1.  **Download the model**:
    ```bash
    huggingface-cli download microsoft/Phi-3-mini-4k-instruct-onnx --include cuda/cuda-int4-rtn-block-32/* --local-dir .
    ```
    This downloads the model into a `cuda` folder.
2.  **Install ONNX Runtime GenAI**:
    ```bash
    pip install onnxruntime-genai-cuda
    ```
3.  **Run the model**: Use the `model-qa.py` example script.
    ```bash
    curl https://raw.githubusercontent.com/microsoft/onnxruntime-genai/main/examples/python/common.py -o common.py
    curl https://raw.githubusercontent.com/microsoft/onnxruntime-genai/main/examples/python/model-qa.py -o model-qa.py
    python model-qa.py -m cuda/cuda-int4-rtn-block-32 -e cuda
    ```
    The script will load the model and prompt for input, streaming the output.
    Sources: [examples/python/phi-3-tutorial.md:91-124]()

#### Run on CPU

1.  **Download the model**:
    ```bash
    huggingface-cli download microsoft/Phi-3-mini-4k-instruct-onnx --include cpu_and_mobile/cpu-int4-rtn-block-32-acc-level-4/* --local-dir .
    ```
    This downloads the model into a `cpu_and_mobile` folder.
2.  **Install ONNX Runtime GenAI**:
    ```bash
    pip install onnxruntime-genai
    ```
3.  **Run the model**: Use the `model-qa.py` example script.
    ```bash
    curl https://raw.githubusercontent.com/microsoft/onnxruntime-genai/main/examples/python/common.py -o common.py
    curl https://raw.githubusercontent.com/microsoft/onnxruntime-genai/main/examples/python/model-qa.py -o model-qa.py
    python model-qa.py -m cpu_and_mobile/cpu-int4-rtn-block-32-acc-level-4 -e cpu
    ```
    The script will load the model and prompt for input, streaming the output.
    Sources: [examples/python/phi-3-tutorial.md:125-162]()

Sources: [examples/python/phi-3-tutorial.md:1-162]()

## Phi-3 Vision and Phi-3.5 Vision

Phi-3 Vision and Phi-3.5 Vision are multimodal models that require special handling for export to ONNX. Each internal component of these models needs to be converted into a separate ONNX model. This involves modifying some of the original PyTorch modeling files.

### Prerequisites

Ensure the following Python packages are installed:
*   `huggingface_hub[cli]`
*   `numpy`
*   `onnx`
*   `onnxruntime-genai` (specific to your target EP: `onnxruntime-genai`, `onnxruntime-genai-cuda`, or `onnxruntime-genai-directml`)
*   `pillow`
*   `requests`
*   `torch` (install with CUDA if targeting CUDA/DirectML)
*   `torchvision`
*   `transformers`

### Prepare Local Workspace

1.  **Download original PyTorch modeling files**:
    ```bash
    # For Phi-3 Vision
    mkdir -p phi3-vision-128k-instruct/pytorch
    cd phi3-vision-128k-instruct/pytorch
    huggingface-cli download microsoft/Phi-3-vision-128k-instruct --local-dir .

    # For Phi-3.5 Vision
    mkdir -p phi3.5-vision-instruct/pytorch
    cd phi3.5-vision-instruct/pytorch
    huggingface-cli download microsoft/Phi-3.5-vision-instruct --local-dir .
    ```
2.  **Download modified PyTorch modeling files**: These modified files are necessary for ONNX export.
    ```bash
    # For Phi-3 Vision
    cd ..
    huggingface-cli download microsoft/Phi-3-vision-128k-instruct-onnx --include onnx/* --local-dir .

    # For Phi-3.5 Vision
    cd ..
    huggingface-cli download microsoft/Phi-3.5-vision-instruct-onnx --include onnx/* --local-dir .
    ```
3.  **Replace original files with modified ones**: This step replaces `config.json`, `modeling_phi3_v.py`, and potentially `image_embedding_phi3_v_for_onnx.py` (for Phi-3 Vision) with versions suitable for ONNX export. The `builder.py` script is also moved to the root directory.
    Sources: [examples/python/phi-3-vision.md:65-78](), [examples/python/phi-3.5-vision.md:65-77]()

### Build ONNX Components

Use the `builder.py` script to build INT4 ONNX models for your target execution provider and precision.

```bash
# Build INT4 components with FP32 inputs/outputs for CPU
python3 builder.py --input ./pytorch --output ./cpu --precision fp32 --execution_provider cpu

# Build INT4 components with FP16 inputs/outputs for CUDA
python3 builder.py --input ./pytorch --output ./cuda --precision fp16 --execution_provider cuda

# Build INT4 components with FP16 inputs/outputs for DirectML
python3 builder.py --input ./pytorch --output ./dml --precision fp16 --execution_provider dml
```
Sources: [examples/python/phi-3-vision.md:88-101](), [examples/python/phi-3.5-vision.md:86-99]()

### Build `genai_config.json` and `processor_config.json`

These configuration files are crucial for ONNX Runtime GenAI. It is recommended to copy existing examples from the Hugging Face repositories and modify them as needed.
*   Example `genai_config.json` for Phi-3 Vision: [here](https://huggingface.co/microsoft/Phi-3-vision-128k-instruct-onnx/blob/main/cpu_and_mobile/cpu-int4-rtn-block-32-acc-level-4/genai_config.json)()
*   Example `processor_config.json` for Phi-3 Vision: [here](https://huggingface.co/microsoft/Phi-3-vision-128k-instruct-onnx/blob/main/cpu_and_mobile/cpu-int4-rtn-block-32-acc-level-4/processor_config.json)()
*   Example `genai_config.json` for Phi-3.5 Vision: [here](https://huggingface.co/microsoft/Phi-3.5-vision-instruct-onnx/blob/main/cpu_and_mobile/cpu-int4-rtn-block-32-acc-level-4/genai_config.json)()
*   Example `processor_config.json` for Phi-3.5 Vision: [here](https://huggingface.co/microsoft/Phi-3.5-vision-instruct-onnx/blob/main/cpu_and_mobile/cpu-int4-rtn-block-32-acc-level-4/processor_config.json)()
Sources: [examples/python/phi-3-vision.md:104-106](), [examples/python/phi-3.5-vision.md:101-103]()

### Run Phi-3 Vision / Phi-3.5 Vision ONNX Models

Use the `model-mm.py` example script to run the multimodal models.
```bash
# For CUDA
python model-mm.py -m ./phi3-vision-128k-instruct/cuda -e cuda

# For DirectML
python model-mm.py -m ./phi3-vision-128k-instruct/dml -e dml
```
Sources: [examples/python/phi-3-vision.md:109-121](), [examples/python/phi-3.5-vision.md:106-118]()

Sources: [examples/python/phi-3-vision.md:1-121](), [examples/python/phi-3.5-vision.md:1-118]()

## Phi-4 Multimodal

Phi-4 Multimodal is another complex multimodal model requiring similar steps to Phi-3 Vision for ONNX export.

### Prerequisites

Ensure the following Python packages are installed. Note the specific nightly versions required for `onnxruntime`, `torch`, and `torchaudio`, and `torchvision`.
*   `backoff`
*   `huggingface_hub[cli]`
*   `numpy` (version < 2.0.0)
*   `onnx`
*   `onnxruntime` (nightly) and `onnxruntime-genai` (stable)
*   `onnxscript`
*   `peft`
*   `pillow`
*   `requests`
*   `scipy`
*   `soundfile`
*   `torch` (nightly, with CUDA if applicable)
*   `torchaudio` (nightly, with CUDA if applicable)
*   `torchvision` (nightly, with CUDA if applicable)
*   `transformers`
Sources: [examples/python/phi-4-multi-modal.md:10-95]()

### Prepare Local Workspace

1.  **Download original PyTorch modeling files**:
    ```bash
    mkdir -p phi4-multi-modal/pytorch
    cd phi4-multi-modal/pytorch
    huggingface-cli download microsoft/Phi-4-multimodal-instruct --local-dir .
    ```
2.  **Download modified PyTorch modeling files**:
    ```bash
    cd ..
    huggingface-cli download microsoft/Phi-4-multimodal-instruct-onnx --include onnx/* --local-dir .
    ```
3.  **Replace original files with modified ones**: This involves replacing `config.json`, `modeling_phi4mm.py`, `speech_conformer_encoder.py`, `vision_siglip_navit.py`, and `processing_phi4mm.py`. The `builder.py` script is also moved.
    Sources: [examples/python/phi-4-multi-modal.md:106-149]()

### Build ONNX Components

Use the `builder.py` script to build INT4 ONNX models.

```bash
# Build INT4 components with FP32 inputs/outputs for CPU
python3 builder.py --input ./pytorch --output ./cpu --precision fp32 --execution_provider cpu

# Build INT4 components with FP16 inputs/outputs for CUDA
python3 builder.py --input ./pytorch --output ./cuda --precision fp16 --execution_provider cuda

# Build INT4 components with FP16 inputs/outputs for DirectML
python3 builder.py --input ./pytorch --output ./dml --precision fp16 --execution_provider dml
```
Sources: [examples/python/phi-4-multi-modal.md:157-168]()

### Build `genai_config.json` and `processor_config.json`

Similar to Phi-3 Vision, these JSON files need to be created or adapted manually. Refer to existing examples for guidance.

### Run Phi-4 Multimodal ONNX Models

The `model-mm.py` example script can be used to run the Phi-4 Multimodal model.

Sources: [examples/python/phi-4-multi-modal.md:1-198]()

## Gemma-3 Vision

Gemma-3 Vision is another multimodal model supported by ONNX Runtime GenAI. The process for building and running it is similar to other multimodal models.

### Prerequisites

Ensure the following Python packages are installed. Note the specific nightly versions required for `onnxruntime` and `onnxscript`, and `torch` version >= 2.7.0.
*   `huggingface_hub[cli]`
*   `numpy` (version < 2.0.0)
*   `onnx`
*   `onnxruntime` (nightly) and `onnxruntime-genai` (nightly)
*   `onnxscript` (nightly)
*   `pillow`
*   `requests`
*   `torch` (version >= 2.7.0, with CUDA if applicable)
*   `torchvision`
*   `transformers`
Sources: [examples/python/gemma-3-vision-tutorial.md:10-65]()

### Prepare Local Workspace

1.  **Download original PyTorch modeling files**: Choose the desired parameter size (`4b`, `12b`, `27b`).
    ```bash
    mkdir -p gemma3-vision-it/pytorch
    cd gemma3-vision-it/pytorch
    huggingface-cli download google/gemma-3-{}-it --local-dir .
    ```
2.  **Download modified PyTorch modeling files**:
    ```bash
    cd ..
    huggingface-cli download onnxruntime/Gemma-3-ONNX --include onnx/* --local-dir .
    ```
3.  **Replace original files with modified ones**: This involves `config.json`, `configuration_gemma3.py`, and `modeling_gemma3.py`. The `builder.py` script is also moved.
    Sources: [examples/python/gemma-3-vision-tutorial.md:97-113]()

### Build ONNX Components

Use the `builder.py` script to build INT4 ONNX models. BF16 precision is also an option for CUDA.

```bash
# Build INT4 components with FP32 inputs/outputs for CPU
python3 builder.py --input ./pytorch --output ./cpu --precision fp32 --execution_provider cpu

# Build INT4 components with FP16 inputs/outputs for CUDA
python3 builder.py --input ./pytorch --output ./cuda --precision fp16 --execution_provider cuda

# Build INT4 components with BF16 inputs/outputs for CUDA
python3 builder.py --input ./pytorch --output ./cuda --precision bf16 --execution_provider cuda

# Build INT4 components with FP16 inputs/outputs for DirectML
python3 builder.py --input ./pytorch --output ./dml --precision fp16 --execution_provider dml
```
Sources: [examples/python/gemma-3-vision-tutorial.md:121-139]()

### Build `genai_config.json` and `processor_config.json`

Similar to other multimodal models, these JSON files need to be created or adapted manually. Refer to existing examples for guidance.
*   Example `genai_config.json` for Gemma-3 Vision: [here](https://huggingface.co/onnxruntime/Gemma-3-ONNX/blob/main/gemma-3-4b-it/cpu_and_mobile/cpu-int4-rtn-block-32-acc-level-4/genai_config.json)()
*   Example `processor_config.json` for Gemma-3 Vision: [here](https://huggingface.co/onnxruntime/Gemma-3-ONNX/blob/main/gemma-3-4b-it/cpu_and_mobile/cpu-int4-rtn-block-32-acc-level-4/processor_config.json)()
Sources: [examples/python/gemma-3-vision-tutorial.md:141-144]()

### Run Gemma-3 Vision ONNX Models

The `model-mm.py` example script can be used to run the Gemma-3 Vision model.

Sources: [examples/python/gemma-3-vision-tutorial.md:1-163]()

## AWQ Quantized Models

Activation-aware Weight Quantization (AWQ) is a technique that quantizes model weights while preserving accuracy by identifying and protecting the most salient weights. This tutorial demonstrates how to apply AWQ quantization to a PyTorch model and then convert it to an optimized ONNX model for use with ONNX Runtime GenAI.

### Introduction to AWQ

AWQ works by identifying the top 1% most salient weights that are most important for maintaining accuracy and quantizing the remaining 99% of weights. This leads to less accuracy loss from quantization compared to many other quantization techniques. For more on AWQ, see [here](https://arxiv.org/abs/2306.00978)().
Sources: [examples/python/awq-quantized-model.md:12-15]()

### Steps

1.  **Download your PyTorch model**: Use Hugging Face's `from_pretrained` and `save_pretrained` methods to download and save the base PyTorch model.
    ```python
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import os

    model_name = "microsoft/Phi-3-mini-4k-instruct"
    cache_dir = os.path.join(".", "cache_dir")
    output_dir = os.path.join(".", "phi3-mini-4k-instruct")

    tokenizer = AutoTokenizer.from_pretrained(model_name, cache_dir=cache_dir)
    model = AutoModelForCausalLM.from_pretrained(model_name, cache_dir=cache_dir)

    tokenizer.save_pretrained(output_dir)
    model.save_pretrained(output_dir)
    ```
    Sources: [examples/python/awq-quantized-model.md:23-36]()
2.  **Install AutoAWQ**: It is recommended to install AutoAWQ from source to ensure compatibility with your CUDA version.
    ```bash
    git clone https://github.com/casper-hansen/AutoAWQ
    cd AutoAWQ
    pip install -e .
    ```
    Sources: [examples/python/awq-quantized-model.md:43-46]()
3.  **Install ONNX Runtime GenAI**: Install the appropriate package for your target hardware (CPU, CUDA, or DirectML).
    ```bash
    # CPU
    pip install onnxruntime-genai

    # CUDA
    pip install onnxruntime-genai-cuda

    # DirectML
    pip install onnxruntime-genai-directml
    ```
    Sources: [examples/python/awq-quantized-model.md:55-67]()
4.  **Run example script**: The `awq-quantized-model.py` script performs the quantization and ONNX conversion.
    ```bash
    curl https://raw.githubusercontent.com/microsoft/onnxruntime-genai/main/examples/python/awq-quantized-model.py -o awq-quantized-model.py
    python awq-quantized-model.py --model_path /path/to/pytorch/model/ --quant_path /path/to/quantized/pytorch/model/ --output_path /path/to/quantized/onnx/model/ --execution_provider [dml|cuda]
    ```
    The script will then load and run the quantized ONNX model, streaming output.
    Sources: [examples/python/awq-quantized-model.md:76-87]()

### Implementation Details

The `awq-quantized-model.py` script uses `AutoAWQForCausalLM` from the `awq` library to load and quantize the PyTorch model. The `quantize_model` function defines a `quant_config` (e.g., `{"zero_point": True, "q_group_size": 128, "w_bit": 4, "version": "GEMM"}`) and then calls `model.quantize()` and `model.save_quantized()`.
After quantization, `create_model` from `onnxruntime_genai.models.builder` is used to convert the quantized PyTorch model to an ONNX model. The `run_model` function then loads this ONNX model using `og.Model` and `og.Tokenizer` and performs text generation.
Sources: [examples/python/awq-quantized-model.py:65-78](), [examples/python/awq-quantized-model.py:83-94](), [examples/python/awq-quantized-model.py:141-164]()

#### Diagram: AWQ Quantization and ONNX Export Workflow
```mermaid
graph TD
    A[PyTorch Model (e.g., Phi-3-mini-4k-instruct)] --> B{AutoAWQForCausalLM.from_pretrained};
    B --> C{model.quantize(tokenizer, quant_config)};
    C --> D{model.save_quantized(quant_path)};
    D --> E[AWQ Quantized PyTorch Model];
    E --> F{create_model(quant_path, output_path, ...)}
    F --> G[Optimized & Quantized ONNX Model];
    G --> H{og.Model(output_path)};
    H --> I{og.Generator(model, params)};
    I --> J[Text Generation];

    subgraph "awq-quantized-model.py"
        B
        C
        D
        F
        H
        I
        J
    end
```
Sources: [examples/python/awq-quantized-model.py:68-78](), [examples/python/awq-quantized-model.py:141-164]()

Sources: [examples/python/awq-quantized-model.md:1-95](), [examples/python/awq-quantized-model.py:1-176]()

## Qwen3.6 MTP Speculative Decoding

Qwen3.6 models feature a built-in Multi-Token Prediction (MTP) head, which enables self-speculative decoding to accelerate text generation. This section explains how ONNX Runtime GenAI leverages this MTP head.

### What MTP is and Why it Helps

Traditional autoregressive decoding produces one token per model forward pass, which can be memory-bandwidth bound. Qwen3.6's MTP head is a small, extra decoder layer trained to predict the *next-next* token from the main model's current hidden state. This allows for:
1.  **Drafting**: A cheap MTP head proposes one speculative token `d`.
2.  **Verification**: The main model runs once on `[t, d]`, yielding `K+1` logit rows for roughly the cost of one decode step.
3.  **Acceptance**: If `d` matches the token the main model would have produced, it's accepted.

This process is **lossless**, meaning the generated text is identical to greedy decoding. When a draft is accepted, the step effectively yields two tokens (plus a third "free" prediction) for the cost of one main forward pass, significantly increasing throughput. The Qwen3.6 MTP head has a high greedy acceptance rate, around 88-96%.
Sources: [examples/python/qwen-3.6-mtp.md:20-38]()

### The MTP Head Architecture

The MTP head is a standard DeepSeek/Qwen-style MTP module. It consists of:
*   An `fc` layer and `pre_fc_norm_embedding` / `pre_fc_norm_hidden` layers that concatenate and process the main model's post-final-norm hidden state (`h_i`) and the embedding of the token just produced by the main model (`t_{i+1}`).
*   A `MtpDecoderLayer` (one full-attention + MoE layer).
*   An `lm_head` that predicts `t_{i+2}` from the normalized output of the `MtpDecoderLayer`.

The MTP layer requires rotary embeddings and a small KV cache but has no recurrent state. It reuses the main model's token embedding and `lm_head`.
Sources: [examples/python/qwen-3.6-mtp.md:41-57]()

#### Diagram: Qwen3.6 MTP Head Architecture
```mermaid
graph TD
    A[Main Model Output: h_i (hidden state)] --> B{pre_fc_norm_hidden};
    C[Main Model Output: t_i+1 (token)] --> D{embed(t_i+1)};
    D --> E{pre_fc_norm_embedding};
    B --> F[Concat];
    E --> F;
    F --> G{fc};
    G --> H[MtpDecoderLayer];
    H --> I{mtp.norm};
    I --> J{lm_head};
    J --> K[Predicted t_i+2 (speculative token)];
```
Sources: [examples/python/qwen-3.6-mtp.md:41-57]()

### Exporting the Model

When `mtp_num_hidden_layers` is declared in the model configuration, the ONNX Runtime GenAI model builder emits the MTP head as a separate `mtp.onnx` file. The main model (`model.onnx`) is also modified to expose its hidden state as a graph output.

```bash
python -m onnxruntime_genai.models.builder \
    -i <path-to-qwen3.6-hf-checkpoint> \
    -o <output-dir> \
    -p fp16 -e cuda
```
This command produces:
*   `model.onnx` (+ `.data`): The main decoder with a `hidden_states` graph output.
*   `mtp.onnx` (+ `.data`): The MTP head.
*   `genai_config.json`: Contains an `mtp` section and the decoder's `hidden_states` output.

To run without MTP, simply remove the `model.mtp` section from `genai_config.json`. The `Qwen35MTPHead` class in `src/python/py/models/builders/qwen.py` is responsible for building the MTP head.
Sources: [examples/python/qwen-3.6-mtp.md:61-87](), [src/python/py/models/loaders/qwen.py:15-130]()

### `genai_config.json` Layout

The `genai_config.json` file includes an `mtp` section alongside the `decoder` section. This `mtp` section specifies the `filename` of the MTP ONNX model, `num_hidden_layers`, and maps input/output names for the MTP head, including `hidden_states` from the main model.
Sources: [examples/python/qwen-3.6-mtp.md:93-127]()

### Runtime: The Draft / Verify Loop

Qwen3.6 MTP uses a **unified single-graph, next-N** approach. It employs a shared single-stream KV cache, serial execution of the base model then MTP, a flat speculation chain, and partial rollback on rejection.
The `generate_next_token()` call in the `Generator` transparently handles the speculative decoding. A speculative round can commit multiple tokens internally, which are then queued and drained on subsequent calls.
Sources: [examples/python/qwen-3.6-mtp.md:138-148]()

#### Diagram: Qwen3.6 MTP Speculative Decoding Runtime Flow
```mermaid
graph TD
    A[Generator.GenerateNextToken()] --> B{Is round idle?};
    B -- Yes --> C[RunRound()];
    C --> D[Propose (MTP Head)];
    D --> E[Target Verify (Main Model)];
    E --> F[Accept/Reject Drafts];
    F -- Accepted --> G[Buffer Tokens];
    B -- No / Accepted --> H[DrainOne() from buffer];
    H --> I[Emit one token];
    I --> J{Is generation done?};
    J -- No --> A;
    J -- Yes --> K[End Generation];
```
Sources: [examples/python/qwen-3.6-mtp.md:128-134]()

### API Additions

The `Config::Model::Mtp` struct and its JSON parsing are defined in [src/config.h]() and [src/config.cpp](), mirroring the `Encoder`/`Decoder` pattern.
Sources: [examples/python/qwen-3.6-mtp.md:129-130]()

Sources: [examples/python/qwen-3.6-mtp.md:1-332](), [src/python/py/models/loaders/qwen.py:1-130](), [test/python/builder/test_qwen_mtp_head_quant.py:1-365](), [test/python/builder/test_qwen_vl.py:1-968](), [docs/speculative_decoding.md:1-474]()

## WinML Usage

WinML (Windows Machine Learning) is an execution provider that allows ONNX Runtime GenAI models to run efficiently on Windows devices, leveraging hardware acceleration. While not a model-specific tutorial in itself, the Phi-3 tutorial provides an example of running models with DirectML, which is a key component of WinML for GPU acceleration on Windows.

To use WinML, you would typically target the DirectML execution provider. The steps are similar to those outlined in the "Run with DirectML" section for Phi-3 models:
1.  **Download a DirectML-compatible ONNX model**: Ensure the model includes `directml/*` in its Hugging Face repository.
2.  **Install `onnxruntime-genai-directml`**: This package provides the necessary bindings and DirectML execution provider.
3.  **Run your model**: Use a Python script (like `model-qa.py`) and specify `-e dml` to use the DirectML execution provider.

This setup allows ONNX Runtime GenAI to utilize the DirectML API for accelerated inference on compatible Windows hardware.
Sources: [examples/python/phi-3-tutorial.md:49-90]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [benchmark/c/main.cpp](benchmark/c/main.cpp)
- [benchmark/c/options.cpp](benchmark/c/options.cpp)
- [benchmark/c/options.h](benchmark/c/options.h)
- [benchmark/c/resource_utils.h](benchmark/c/resource_utils.h)
- [benchmark/c/windows/resource_utils.cpp](benchmark/c/windows/resource_utils.cpp)
- [src/config_utils.cpp](src/config_utils.cpp)
- [src/config_utils.h](src/config_utils.h)

</details>



This page explains the performance optimization techniques available in ONNX Runtime GenAI. It covers hardware acceleration, memory management, graph optimization, input processing, and benchmarking to achieve maximum throughput and minimal latency during text generation.

## Hardware Acceleration

ONNX Runtime GenAI supports multiple execution providers (EPs) to accelerate inference on different hardware.

```mermaid
graph TD
    subgraph "Device Abstraction Architecture"
        App["Application"] --> Generator["Generator"]
        Generator --> Model["Model"]
        Model --> Config["Config"]
        Config --> ProviderOptions["Provider Options"]
        Model --> DeviceInterface["DeviceInterface"]
        DeviceInterface --> |"CPU"| CPU["CPUInterface"]
        DeviceInterface --> |"GPU"| CUDA["CUDAInterface"]
        DeviceInterface --> |"DirectML"| DML["DMLInterface"]
        DeviceInterface --> |"WebGPU"| WebGPU["WebGPUInterface"]
        DeviceInterface --> |"QNN"| QNN["QNNInterface"]
        DeviceInterface --> |"OpenVINO"| OpenVINO["OpenVINOInterface"]

        Model --> OrtSession["ORT Session"]
        Model --> |"Device-specific"| Allocator["Device Allocator"]
    end
```

Sources: [src/generators.h:110-110](), [src/models/model.h:100-100]()

### Execution Provider Selection

Execution providers can be selected and configured via the `genai_config.json` or through runtime overlays. The `SetProviderSessionOptions` function configures the right execution provider based on config options. For detailed information on specific EPs and their optimization flags, see [Execution Providers](#7.3).

```mermaid
flowchart LR
    subgraph "EP Configuration Flow"
        Config["Config JSON"] --> ParseConfig["Parse Config"]
        ParseConfig --> SetProvider["SetProviderSessionOptions()"]
        SetProvider --> CheckDevice["CPU/CUDA/DML/etc."]
        CheckDevice --> SetOptions["Set Provider Options"]
        SetOptions --> CreateSession["Create ORT Session"]
    end
```

Sources: [src/config.h:100-100]()

### Device Memory Management

Device memory is managed through the `DeviceInterface` abstraction. The code initializes device allocators lazily and ensures they persist for the lifetime of the application using a global lifecycle management pattern.

Sources: [.github/copilot-instructions.md:73-78]()

## KV Cache Optimization

Key-Value (KV) cache management is critical for performance in generative models. The system offers multiple KV cache strategies including `DefaultKeyValueCache`, `WindowedKeyValueCache`, and `ModelManagedKeyValueCache` for EPs like OpenVINO.

### Memory Sharing Optimization

The `past_present_share_buffer` optimization allocates a single buffer for both past and present key-value states, reducing memory usage and avoiding copying. This is particularly effective for greedy search (beam size 1).

### Windowed KV Cache

For long sequences, a windowed approach is implemented to limit memory usage by only keeping the most recent tokens' cached keys and values, enabling processing of sequences longer than the maximum context length.

### KV Cache Quantization

The KV cache can be quantized to reduce memory footprint and potentially improve performance. The `GetKvCacheQuantizationBits` function in `src/config_utils.h` retrieves the configured quantization bit-width (0, 4, or 8 bits) from the session options for a given execution provider. This allows for provider-specific KV cache quantization settings.

Sources: [src/config_utils.h:15-17](), [src/config_utils.cpp:19-57]()

## Graph Optimization

### Graph Capture

Graph capture (CUDA Graphs or DML Graphs) is a technique used to optimize the execution graph for repeated operations by reducing CPU launch overhead. It is enabled in the `State` class using a unique `graph_id_`.

```cpp
// src/models/model.cpp:24-86
if (params_->use_graph_capture) {
  std::random_device rd;
  std::mt19937 gen(rd());
  std::uniform_int_distribution<> dis(1, INT_MAX);
  graph_id_ = std::to_string(dis(gen));
}
```

### Session Options Optimization

Session options are tuned to optimize thread utilization and memory patterns. By default, the system limits intra-op threads to a maximum of 16 to prevent over-subscription on high-core systems.

## Continuous Generation and Decoding

Continuous text generation requires optimizations to minimize overhead between generations. The `Generator` class maintains state to avoid recomputing logits when they are already available from a previous step.

For advanced scenarios involving structured output, the system uses a `constrained_logits_processor`. For details, see [Constrained Decoding and Guidance](#7.4).

## Benchmarking and Debugging

To verify performance gains, the repository provides comprehensive benchmarking scripts and C++ tools. These tools measure Time To First Token (TTFT), token generation throughput, and peak memory consumption.

| Tool | Language | Purpose |
|---|---|---|
| `benchmark_e2e.py` | Python | End-to-end throughput and latency measurement |
| `model_benchmark` | C++ | Low-level performance profiling with generator reuse |

For detailed instructions on running benchmarks and interpreting metrics, see [Benchmarking](#7.1). For diagnosing performance bottlenecks or numerical issues, see [Debugging and Logging](#7.2).

### C++ Benchmark Tool (`benchmark/c/main.cpp`)

The C++ benchmark tool (`benchmark/c/main.cpp`) provides fine-grained control over benchmarking parameters, including prompt length, generation length, batch size, and the number of repetitions. It also supports profiling of prefill and generation phases using ONNX Runtime's profiling capabilities.

```mermaid
graph TD
    A[benchmark::Options] --> B{ParseOptionsFromCommandLine}
    B --> C{RunBenchmark}
    C --> D[OgaModel::Create]
    C --> E[OgaTokenizer::Create]
    C --> F[OgaGenerator::Create]
    F --> G[OgaGenerator::GenerateNextToken]
    G --> H[Timing Class]
    H --> I[ComputeStats]
    I --> J[WritePerTokenStats]
    I --> K[WriteE2EStats]
    C --> L[ScopedProfilingRuntimeOption]
    L --> M[OgaGenerator::SetRuntimeOption]
```
Sources: [benchmark/c/main.cpp:162-191](), [benchmark/c/main.cpp:32-49](), [benchmark/c/main.cpp:89-123](), [benchmark/c/main.cpp:125-137](), [benchmark/c/main.cpp:139-148](), [benchmark/c/main.cpp:51-78]()

The `benchmark::Options` struct [benchmark/c/options.h:14-37]() defines various parameters for the benchmark, such as `model_path`, `execution_provider`, `batch_size`, `num_tokens_to_generate`, and profiling flags (`profile_prefill`, `profile_generation`). These options are parsed from the command line by `ParseOptionsFromCommandLine` [benchmark/c/options.h:39-39]().

The `Timing` class [benchmark/c/main.cpp:32-49]() is used to measure the duration of operations, and `ComputeStats` [benchmark/c/main.cpp:89-123]() calculates statistics like average, standard deviation, and percentiles (p50, p90, p99) from these measurements. The `ScopedProfilingRuntimeOption` class [benchmark/c/main.cpp:51-78]() temporarily enables ONNX Runtime profiling for specific phases of the benchmark.

### Memory Monitoring

The C++ benchmark tool also includes utilities for monitoring memory usage. On Windows, `GetPeakWorkingSetSizeInBytes` [benchmark/c/resource_utils.h:10-10]() and `GetGpuMemoryUsage` [benchmark/c/resource_utils.h:14-20]() can be used to track peak working set size and GPU memory usage, respectively.

Sources: [benchmark/c/resource_utils.h:10-10](), [benchmark/c/windows/resource_utils.cpp:18-25](), [benchmark/c/resource_utils.h:14-20](), [benchmark/c/windows/resource_utils.cpp:27-79]()

### Logging and Value Stats
The logging system in `src/logging.cpp` allows for tracking `value_stats`, which provides min/max/mean/stddev for tensors to help identify numerical instabilities that might affect performance or accuracy.

## Best Practices for Performance

1.  **Generator Reuse**: In C++, use `OgaGenerator::RewindTo(0)` or the `--reuse_generator` flag in benchmarks to avoid reallocating KV caches.
2.  **Execution Provider Tuning**: Use `NvTensorRtRtx` for NVIDIA GPUs to leverage TensorRT optimizations.
3.  **Precision**: Use INT4 or FP16 models where possible to reduce memory bandwidth bottlenecks.
4.  **Monitoring**: Use the `BenchmarkRecord` format to export results for historical performance tracking.

Sources: [benchmark/c/options.cpp:58-60](), [benchmark/c/main.cpp:166-186]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.pipelines/integration-tests.yml](.pipelines/integration-tests.yml)
- [.pipelines/stages/integration-stage.yml](.pipelines/stages/integration-stage.yml)
- [.pipelines/stages/jobs/integration-engine-benchmark-job.yml](.pipelines/stages/jobs/integration-engine-benchmark-job.yml)
- [benchmark/c/main.cpp](benchmark/c/main.cpp)
- [benchmark/c/options.cpp](benchmark/c/options.cpp)
- [benchmark/c/options.h](benchmark/c/options.h)
- [benchmark/c/resource_utils.h](benchmark/c/resource_utils.h)
- [benchmark/c/windows/resource_utils.cpp](benchmark/c/windows/resource_utils.cpp)
- [benchmark/engine/CMakeLists.txt](benchmark/engine/CMakeLists.txt)
- [benchmark/engine/README.md](benchmark/engine/README.md)
- [benchmark/engine/configs/config.json](benchmark/engine/configs/config.json)
- [benchmark/engine/configs/decode-baseline.json](benchmark/engine/configs/decode-baseline.json)
- [benchmark/engine/configs/smoke-test.json](benchmark/engine/configs/smoke-test.json)
- [benchmark/engine/data/ruler/prompts.json](benchmark/engine/data/ruler/prompts.json)
- [benchmark/engine/docs/benchmark-design.md](benchmark/engine/docs/benchmark-design.md)
- [benchmark/engine/docs/benchmark-requirements.md](benchmark/engine/docs/benchmark-requirements.md)
- [benchmark/engine/run.py](benchmark/engine/run.py)
- [benchmark/engine/scenario_dispatcher.cpp](benchmark/engine/scenario_dispatcher.cpp)
- [benchmark/engine/scenarios/capacity_pressure.cpp](benchmark/engine/scenarios/capacity_pressure.cpp)
- [benchmark/engine/scenarios/continuation.cpp](benchmark/engine/scenarios/continuation.cpp)
- [benchmark/engine/scenarios/decode_baseline.cpp](benchmark/engine/scenarios/decode_baseline.cpp)
- [benchmark/engine/scenarios/long_prefill.cpp](benchmark/engine/scenarios/long_prefill.cpp)
- [benchmark/engine/scenarios/mixed_workload.cpp](benchmark/engine/scenarios/mixed_workload.cpp)
- [benchmark/engine/scenarios/scenario_base.cpp](benchmark/engine/scenarios/scenario_base.cpp)
- [benchmark/engine/scenarios/utils.cpp](benchmark/engine/scenarios/utils.cpp)
- [benchmark/engine/scenarios/utils.h](benchmark/engine/scenarios/utils.h)
- [benchmark/python/benchmark_e2e.py](benchmark/python/benchmark_e2e.py)
- [benchmark/python/toolcalling/README.md](benchmark/python/toolcalling/README.md)
- [benchmark/python/toolcalling/benchmark_toolcalling.py](benchmark/python/toolcalling/benchmark_toolcalling.py)
- [benchmark/python/toolcalling/toolcall_cases.json](benchmark/python/toolcalling/toolcall_cases.json)
- [benchmark/python/toolcalling/toolcall_parsing.py](benchmark/python/toolcalling/toolcall_parsing.py)
- [examples/python/model-chat.py](examples/python/model-chat.py)
- [examples/python/model-generate.py](examples/python/model-generate.py)
- [examples/python/model-mm.py](examples/python/model-mm.py)
- [examples/python/model-qa.py](examples/python/model-qa.py)
- [src/config_utils.cpp](src/config_utils.cpp)
- [src/config_utils.h](src/config_utils.h)
- [test/tool-definitions/toolcalling.json](test/tool-definitions/toolcalling.json)

</details>



This page documents how to benchmark models using ONNX Runtime GenAI and how to interpret the results. The benchmarking utilities provide ways to measure performance metrics such as throughput, latency, and memory usage across different model configurations and workloads.

For information about debugging and logging capabilities, see [Debugging and Logging](7.2).

## Overview

The ONNX Runtime GenAI repository includes benchmarking tools that allow you to measure the performance of generative AI models. These tools are designed to evaluate real-world performance characteristics for different model types, configurations, and hardware.

The benchmarking system supports:
- Text-only LLM benchmarking (Python and C++)
- Multi-modal model benchmarking (text, images, audio)
- Various execution providers (CPU, CUDA, DirectML, NvTensorRtRtx)
- Customizable prompt lengths and generation lengths
- Batch processing scenarios
- Memory usage tracking (Peak Working Set and GPU VRAM)
- Performance optimizations like Generator reuse via `RewindTo(0)`

```mermaid
flowchart TD
    subgraph "Benchmarking Tools"
        e2e_py["benchmark_e2e.py (Python)"]
        multi_py["benchmark_multimodal.py (Python)"]
        bench_cpp["model_benchmark (C++)"]
        engine_bench["engine_benchmark (C++)"]
        tool_calling_bench["benchmark_toolcalling.py (Python)"]
    end

    subgraph "Core Components"
        oga_model["OgaModel / og.Model"]
        oga_gen["OgaGenerator / og.Generator"]
        oga_cfg["OgaConfig / og.Config"]
        oga_engine["OgaEngine / og.Engine"]
        oga_tokenizer["OgaTokenizer / og.Tokenizer"]
        oga_multimodal_processor["og.MultiModalProcessor"]
    end

    e2e_py --> oga_model
    e2e_py --> oga_tokenizer
    e2e_py --> oga_gen

    multi_py --> oga_model
    multi_py --> oga_tokenizer
    multi_py --> oga_multimodal_processor
    multi_py --> oga_gen

    bench_cpp --> oga_model
    bench_cpp --> oga_tokenizer
    bench_cpp --> oga_gen

    engine_bench --> oga_engine
    engine_bench --> oga_model
    engine_bench --> oga_tokenizer

    tool_calling_bench --> oga_model
    tool_calling_bench --> oga_tokenizer
    tool_calling_bench --> oga_gen

    oga_cfg -- "Overlay (JSON)" --> oga_model
    oga_model --> oga_gen
    oga_model --> oga_tokenizer
    oga_model --> oga_multimodal_processor
    oga_model --> oga_engine
```
The diagram above illustrates the relationship between the benchmarking tools and the core ONNX Runtime GenAI components they interact with.

Sources: [benchmark/python/benchmark_e2e.py:7-14](), [benchmark/python/benchmark_multimodal.py:7-14](), [benchmark/c/main.cpp:130-151](), [benchmark/engine/run.py](), [benchmark/python/toolcalling/benchmark_toolcalling.py](), [benchmark/engine/scenarios/utils.h:106-113]()

## Key Performance Metrics

The benchmarking tools measure several key performance metrics:

1.  **Time to First Token (TTFT)**: Measured as Prompt Processing Latency.
2.  **Tokenization Performance**:
    - Throughput (tokens per second)
    - Latency (milliseconds) [benchmark/python/benchmark_e2e.py:177-178]()
3.  **Prompt Processing Performance**:
    - Throughput (tps)
    - Latency (ms) [benchmark/python/benchmark_e2e.py:179-180]()
4.  **Token Generation Performance**:
    - Throughput (tps)
    - Latency (ms per token) [benchmark/python/benchmark_e2e.py:181-182]()
5.  **Sampling Performance**:
    - Overhead of selecting the next token from logits [benchmark/python/benchmark_e2e.py:183-184]()
6.  **Overall Performance**:
    - Wall clock throughput and total time [benchmark/python/benchmark_e2e.py:185-186]()
7.  **Memory Usage**:
    - **Peak CPU memory**: Measured via `psutil` in Python or `getrusage` in C++ [benchmark/python/benchmark_e2e.py:66-73](), [benchmark/c/windows/resource_utils.cpp:14-27]()
    - **Peak GPU memory**: Measured via `nvidia-smi` queries [benchmark/python/benchmark_e2e.py:42-62]()

Sources: [benchmark/python/benchmark_e2e.py:107-122](), [benchmark/c/main.cpp:93-116]()

## C++ Benchmarking Tool

The C++ benchmark (`model_benchmark`) is a high-performance utility located in `benchmark/c/`. It is particularly useful for measuring core engine latency without Python overhead.

### Implementation Details
The tool uses `OgaConfig::Overlay` to dynamically adjust model settings, such as `batch_size` for specific execution providers like `NvTensorRtRtx` [benchmark/c/main.cpp:133-146]().

It supports **Generator Reuse**:
- When `--reuse_generator` is enabled, a single `OgaGenerator` is created once.
- In each iteration, `generator->RewindTo(0)` is called to reset the state (including KV cache) without reallocating memory [benchmark/c/main.cpp:185-187]().

### Usage
```bash
./model_benchmark -i <model_path> -e <provider> -b <batch_size> -l <prompt_len> -g <gen_len> --reuse_generator
```

| Option | Description |
|---|---|
| `-i, --input_folder` | Path to ONNX model directory to benchmark, compatible with onnxruntime-genai. [benchmark/c/options.cpp:30-31]() |
| `-e, --execution_provider` | Execution provider to use. Valid values are: `cpu`, `cuda`, `dml`, `NvTensorRtRtx`, `AMDGPU`. [benchmark/c/options.cpp:32-33]() |
| `-l, --prompt_length` | Number of tokens in the generated prompt. [benchmark/c/options.cpp:37-38]() |
| `--reuse_generator` | Reuse a single generator via `RewindTo(0)` instead of creating a new one per iteration. [benchmark/c/options.cpp:58-60]() |
| `--use_random_tokens` | Use random token IDs in `[0, 99]` per position instead of generating or encoding a text prompt. [benchmark/c/options.cpp:43-46]() |
| `-g, --generation_length` | Number of tokens to generate. [benchmark/c/options.cpp:49-50]() |
| `-r, --repetitions` | Number of times to repeat the benchmark. [benchmark/c/options.cpp:51-52]() |
| `-w, --warmup` | Number of warmup runs before benchmarking. [benchmark/c/options.cpp:53-54]() |
| `-ml, --max_length` | Max sequence length (prompt + output). Overrides `genai_config.json`. [benchmark/c/options.cpp:55-57]() |
| `--profile_prefill` | Enable ORT profiling for the prefill phase on the middle benchmark iteration. [benchmark/c/options.cpp:61-62]() |
| `--profile_generation` | Enable ORT profiling for the token generation phase on the middle benchmark iteration. [benchmark/c/options.cpp:64-66]() |
| `-v, --verbose` | Show more informational output. [benchmark/c/options.cpp:69-70]() |
| `-h, --help` | Show this help message and exit. [benchmark/c/options.cpp:71-72]()

Sources: [benchmark/c/main.cpp:118-128](), [benchmark/c/options.cpp:28-64](), [benchmark/c/options.h:14-26]()

## Python End-to-End Benchmarking

The `benchmark_e2e.py` script is the primary tool for evaluating text models. It automates the measurement of the entire pipeline from tokenization to final output.

### Data Export: BenchmarkRecord
The script exports data using the `BenchmarkRecord` class, which captures model metadata, hardware configuration, and performance metrics into a standardized JSON format [benchmark/python/benchmark_e2e.py:140-174]().

### Execution Flow
```mermaid
sequenceDiagram
    participant User
    participant Script as benchmark_e2e.py
    participant Monitor as MemoryMonitorThread
    participant OGA as ONNX Runtime GenAI

    User->>Script: Run benchmark_e2e.py
    Script->>Monitor: Start Thread (monitor_gpu_memory/monitor_cpu_memory)
    loop Repetitions
        Script->>OGA: Create og.Model
        Script->>OGA: Create og.Tokenizer
        Script->>OGA: Create og.GeneratorParams
        Script->>OGA: Create og.Generator
        Script->>OGA: append_tokens(prompt)
        Note over Script, OGA: Measure TTFT (Time to First Token)
        loop Generation Length
            Script->>OGA: generate_next_token()
            Note over Script, OGA: Measure Token Generation Latency
        end
        Script->>OGA: Delete Generator
    end
    Script->>Monitor: Stop Monitoring
    Script->>User: Save BenchmarkRecord (JSON)
```
The diagram above illustrates the high-level execution flow of the `benchmark_e2e.py` script.

Sources: [benchmark/python/benchmark_e2e.py:178-208](), [benchmark/python/benchmark_e2e.py:26-26]()

## Multi-Modal Benchmarking

The `benchmark_multimodal.py` script handles models requiring non-text inputs (images/audio). It uses the `MultiModalProcessor` to prepare inputs [examples/python/model-mm.py]().

### Multi-Modal Logic
The script supports specific prompt patterns for models like `phi4mm` and `whisper` [examples/python/model-mm.py](). It measures "Processing Latency" which includes the time taken by the vision/audio encoders before the first text token is generated [examples/python/model-mm.py]().

Sources: [examples/python/model-mm.py]()

## Tool-Calling Benchmarks

The `benchmark_toolcalling.py` script in `benchmark/python/toolcalling/` is designed to benchmark models that support tool calling. It evaluates the performance of models in generating structured outputs for function calls.

### Configuration
The benchmark uses `toolcall_cases.json` to define various tool-calling scenarios, including different tool definitions and expected outputs [benchmark/python/toolcalling/toolcall_cases.json](). The `toolcall_parsing.py` module provides utilities for parsing and validating the generated tool calls [benchmark/python/toolcalling/toolcall_parsing.py]().

### Usage
The script takes a model path and an execution provider, similar to `benchmark_e2e.py`. It iterates through predefined tool-calling cases and measures the time taken for the model to generate the tool call output.

Sources: [benchmark/python/toolcalling/benchmark_toolcalling.py](), [benchmark/python/toolcalling/toolcall_cases.json](), [benchmark/python/toolcalling/toolcall_parsing.py]()

## Engine Benchmark Harness

The `benchmark/engine/` directory contains a C++ benchmark harness for the `OgaEngine` (continuous batching) API. This harness is designed for server-side scenarios and measures performance under concurrent request loads.

### Scenarios
The harness supports various scenarios defined in `benchmark/engine/scenarios/`:
- `decode_baseline`: Measures baseline decoding performance for a fixed prompt length and generation length [benchmark/engine/scenarios/decode_baseline.cpp]().
- `capacity_pressure`: Evaluates performance under varying load to test the engine's capacity management [benchmark/engine/scenarios/capacity_pressure.cpp]().
- `continuation`: Benchmarks scenarios where requests are continued from previous turns [benchmark/engine/scenarios/continuation.cpp]().
- `long_prefill`: Focuses on the performance of processing long initial prompts [benchmark/engine/scenarios/long_prefill.cpp]().
- `mixed_workload`: Simulates a mix of different request types and lengths [benchmark/engine/scenarios/mixed_workload.cpp]().

Each scenario inherits from `ScenarioBase` [benchmark/engine/scenarios/scenario_base.h]() and implements the `Execute` method to define its specific benchmarking logic [benchmark/engine/scenarios/scenario_base.cpp:57]().

### Configuration
The benchmark harness uses JSON configuration files (e.g., `configs/smoke-test.json`, `configs/decode-baseline.json`, `configs/config.json`) to define test parameters such as model path, execution provider, concurrency, prompt length, and generation tokens [benchmark/engine/configs/smoke-test.json](), [benchmark/engine/configs/decode-baseline.json](), [benchmark/engine/configs/config.json]().

The `ScenarioConfig` struct holds these parameters [benchmark/engine/scenarios/utils.h:31-41]().

### Execution
The `run.py` script in `benchmark/engine/` orchestrates the execution of the C++ engine benchmark. It can run multiple scenarios defined in a configuration file and collect results. The `engine_benchmark` executable is built via `CMakeLists.txt` [benchmark/engine/CMakeLists.txt:31]().

### Metrics
The engine benchmark collects detailed metrics per request, including:
- `ttft_ms`: Time to first token in milliseconds.
- `inter_token_latency_ms`: Latency between subsequent tokens.
- `peak_device_memory_mb`: Peak device memory usage.
- `steady_state_device_memory_mb`: Steady-state device memory usage.

These metrics are aggregated and reported, including percentiles (p5, p50, p95) for TTFT and inter-token latency [benchmark/engine/scenarios/scenario_base.cpp:81-83]().

```mermaid
flowchart TD
    User[User] --> run_py["run.py (Python)"]
    run_py --> ConfigFile[Config JSON (e.g., config.json)]
    ConfigFile --> ScenarioConfig[ScenarioConfig]

    run_py -- "Launches" --> engine_benchmark_exe["engine_benchmark (C++ Executable)"]

    engine_benchmark_exe --> ScenarioDispatcher[ScenarioDispatcher]
    ScenarioDispatcher -- "Creates Scenario" --> DecodeBaseline[DecodeBaselineScenario]
    ScenarioDispatcher -- "Creates Scenario" --> CapacityPressure[CapacityPressureScenario]
    ScenarioDispatcher -- "Creates Scenario" --> Continuation[ContinuationScenario]
    ScenarioDispatcher -- "Creates Scenario" --> LongPrefill[LongPrefillScenario]
    ScenarioDispatcher -- "Creates Scenario" --> MixedWorkload[MixedWorkloadScenario]

    DecodeBaseline --> EngineResources[EngineResources]
    CapacityPressure --> EngineResources
    Continuation --> EngineResources
    LongPrefill --> EngineResources
    MixedWorkload --> EngineResources

    EngineResources --> OgaEngine[OgaEngine]
    EngineResources --> OgaModel[OgaModel]
    EngineResources --> OgaTokenizer[OgaTokenizer]

    OgaEngine -- "Processes Requests" --> RequestMetrics[RequestMetrics]
    RequestMetrics --> ScenarioExecutionOutput[ScenarioExecutionOutput]

    ScenarioExecutionOutput --> run_py -- "Reports" --> Results[Aggregated Results (JSON)]

    subgraph Memory Monitoring
        MemorySampler[MemorySampler]
        MemorySampler -- "Samples" --> PeakDeviceBytes[Peak Device Memory]
        MemorySampler -- "Samples" --> SteadyStateDeviceBytes[Steady State Device Memory]
    end

    EngineResources --> MemorySampler
```
The diagram above illustrates the architecture of the engine benchmark harness, showing how `run.py` orchestrates the C++ executable, which then dispatches to specific scenarios that interact with the `OgaEngine` and collect metrics.

Sources: [benchmark/engine/run.py](), [benchmark/engine/scenarios/utils.h:31-41](), [benchmark/engine/scenarios/scenario_base.cpp:57](), [benchmark/engine/scenarios/decode_baseline.cpp](), [benchmark/engine/scenarios/capacity_pressure.cpp](), [benchmark/engine/scenarios/continuation.cpp](), [benchmark/engine/scenarios/long_prefill.cpp](), [benchmark/engine/scenarios/mixed_workload.cpp](), [benchmark/engine/scenarios/scenario_base.cpp:81-83](), [benchmark/engine/scenarios/utils.h:49-68](), [benchmark/engine/CMakeLists.txt:31]()

## Implementation: Memory Monitoring

Memory monitoring is implemented using background threads to capture peak usage during the inference loop.

- **GPU**: The script executes `nvidia-smi --query-gpu=memory.used` every 100ms [benchmark/python/benchmark_e2e.py:42-62]().
- **CPU**: The script uses `psutil.virtual_memory().used` [benchmark/python/benchmark_e2e.py:66-73]().
- **C++ Peak**: The C++ tool uses `getrusage` (POSIX) or `GetProcessMemoryInfo` (Windows) to find the Maximum Resident Set Size (RSS) [benchmark/c/windows/resource_utils.cpp:14-27]() and `MemorySampler` for device memory [benchmark/engine/scenarios/utils.h:76-103]().

Sources: [benchmark/python/benchmark_e2e.py:29-32](), [benchmark/c/resource_utils.h:1-12](), [benchmark/engine/scenarios/utils.h:76-103]()

## Config Overlays in Benchmarking

Benchmarking often requires overriding `genai_config.json` without modifying the file on disk. The system uses a JSON overlay mechanism.

In C++, this is handled via `OgaConfig::Overlay()`:
```cpp
auto config = OgaConfig::Create(opts.model_path.c_str());
std::string batch_size_overlay = R"({"search": {"batch_size": )" + std::to_string(opts.batch_size) + "}}";
config->Overlay(batch_size_overlay.c_str());
model = OgaModel::Create(*config);
```
[benchmark/c/main.cpp:135-146]()

This is also used internally for provider-specific settings, such as passing `dawnProcTable` for WebGPU [src/config_utils.cpp:10-41]().

Sources: [benchmark/c/main.cpp:133-149](), [src/config_utils.cpp:10-41]()

---

# Page: Debugging and Logging

# Debugging and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/python/README](benchmark/python/README)
- [docs/RuntimeOptions.md](docs/RuntimeOptions.md)
- [examples/c/.gitignore](examples/c/.gitignore)
- [examples/c/CMakeLists.txt](examples/c/CMakeLists.txt)
- [examples/c/README.md](examples/c/README.md)
- [examples/c/src/whisper.cpp](examples/c/src/whisper.cpp)
- [examples/csharp/README.md](examples/csharp/README.md)
- [examples/python/README.md](examples/python/README.md)
- [src/logging.cpp](src/logging.cpp)
- [src/logging.h](src/logging.h)
- [src/models/debugging.cpp](src/models/debugging.cpp)
- [src/models/debugging.h](src/models/debugging.h)
- [src/models/utils.cpp](src/models/utils.cpp)
- [src/models/utils.h](src/models/utils.h)

</details>



This page documents the debugging and logging capabilities available in the ONNX Runtime GenAI library. These tools help developers troubleshoot issues, monitor model execution, and gain insights into the internal workings of the generation process.

For information about performance benchmarking, see [Benchmarking](#7.1).

## Logging System Overview

The ONNX Runtime GenAI library includes a flexible logging system that can be configured to output different levels of information during execution. Logging is managed through a global configuration structure with boolean flags for different types of log entries.

```mermaid
flowchart TD
    subgraph "Logging Components"
        config["g_log (LogItems)"]
        functions["Log() Functions"]
        output["Log Output"]
    end
    
    subgraph "Log Configuration"
        SetLogBool["SetLogBool(name, value)"]
        SetLogString["SetLogString(name, value)"]
        SetLogCallback["SetLogCallback(fn)"]
    end
    
    subgraph "Log Categories"
        general["General Messages"]
        warning["Warning Messages"]
        tensor_info["Tensor Information"]
        model_execution["Model Execution"]
    end
    
    app["Application Code"] --> SetLogBool
    app --> SetLogString
    app --> SetLogCallback
    
    SetLogBool --> config
    SetLogString --> config
    SetLogCallback --> config
    
    config --> functions
    functions --> output
    
    general --> functions
    warning --> functions
    tensor_info --> functions
    model_execution --> functions
```

Sources: [src/logging.h:12-52](), [src/logging.cpp:12-12]()

### Log Configuration Options

The logging system provides a global `LogItems` structure named `g_log` that contains boolean flags to control different aspects of logging.

| Option | Default | Description |
|--------|---------|-------------|
| `enabled` | `false` | Global on/off switch for all logging. [src/logging.h:35]() |
| `ansi_tags` | `true` | Use ANSI color codes for better readability. [src/logging.h:36]() |
| `warning` | `true` | Warning messages for potential issues. [src/logging.h:37]() |
| `generate_next_token` | `false` | Log information when generating the next token. [src/logging.h:40]() |
| `append_next_tokens` | `false` | Log when tokens are appended. [src/logging.h:41]() |
| `hit_eos` | `false` | Log when end-of-sequence token is reached (CPU, non-beam search only). [src/logging.h:42]() |
| `hit_max_length` | `false` | Log when maximum sequence length is reached. [src/logging.h:43]() |
| `model_input_values` | `false` | Dump input tensor shapes and values before model runs. [src/logging.h:44]() |
| `model_output_shapes` | `false` | Dump output tensor shapes before model runs. [src/logging.h:45]() |
| `model_output_values` | `false` | Dump output tensor values after model runs. [src/logging.h:46]() |
| `model_logits` | `false` | Dump model output logits. [src/logging.h:47]() |
| `ort_lib` | `false` | Log ONNX Runtime library loading and API calls. [src/logging.h:48]() |
| `value_stats` | `true` | When logging float values, also dump some basic stats about the values (min, max, mean, std dev, and if there are any NaN or Inf values). [src/logging.h:49]() |

Sources: [src/logging.h:33-50]()

### Enabling and Configuring Logging

Logging can be enabled and configured through the `SetLogBool`, `SetLogString`, and `SetLogCallback` functions. The system supports output to `std::cerr`, a file, or a custom user-provided callback.

```mermaid
sequenceDiagram
    participant App as Application
    participant Log as Logging System
    participant Out as Output (cerr/File/Callback)
    
    App->>Log: SetLogBool("enabled", true)
    Note over Log: g_log.enabled = true
    
    App->>Log: SetLogString("filename", "log.txt")
    Note over Log: gp_logfile = ofstream("log.txt")
    
    App->>Log: SetLogCallback(my_fn)
    Note over Log: gp_callback = my_fn (disables file logging)
    
    App->>Log: Log("category", "message")
    Log->>Out: Format and write log entry
```

Sources: [src/logging.cpp:39-103](), [src/logging.h:29-31]()

To enable logging and configure specific options:

```cpp
// Enable global logging
Generators::SetLogBool("enabled", true); // [src/logging.cpp:49]()

// Enable specific log categories
Generators::SetLogBool("model_input_values", true); // [src/logging.cpp:63]()

// Log to a file instead of console
Generators::SetLogString("filename", "path/to/logfile.txt"); // [src/logging.cpp:80]()

// Or use a custom callback
Generators::SetLogCallback([](const char* str, size_t len) { /* ... */ }); // [src/logging.cpp:95]()
```

## Tensor Debugging Features

The debugging system provides utilities to inspect tensors and their values during model execution. These tools are especially useful for understanding model behavior and diagnosing issues with input/output tensors.

```mermaid
flowchart LR
    subgraph "Debugging Utility (src/models/debugging.cpp)"
        DumpTensor["DumpTensor(const Model&, std::ostream&, OrtValue*, bool)"]
        DumpTensors["DumpTensors(const Model&, std::ostream&, OrtValue**, const char**, size_t, bool)"]
        DumpValues["DumpValues(ONNXTensorElementDataType, const void*, size_t)"]
        Stats["Stats (struct)"]
    end
    
    subgraph "Tensor Information Extraction"
        shape["OrtValue::GetTensorTypeAndShapeInfo()->GetShape()"]
        type["OrtValue::GetTensorTypeAndShapeInfo()->GetElementType()"]
        location["OrtValue::GetTensorMemoryInfo()->GetDeviceType()"]
        values["OrtValue::GetTensorRawData()"]
    end
    
    subgraph "Value Statistics"
        min["min / min_index"]
        max["max / max_index"]
        mean["Mean()"]
        stddev["StdDev()"]
        nonfinite["found_non_finite / non_finite_count"]
    end
    
    DumpTensor --> shape
    DumpTensor --> type
    DumpTensor --> location
    DumpTensor --> values
    
    DumpValues --> Stats
    
    Stats --> min
    Stats --> max
    Stats --> mean
    Stats --> stddev
    Stats --> nonfinite
```

Sources: [src/models/debugging.h:5-16](), [src/models/debugging.cpp:142-187]()

### Tensor Value Statistics

When examining tensor values, the `Stats` structure calculates and displays statistics to help identify potential issues. It supports `float`, `double`, `Float16`, and `BFloat16` types.

| Statistic | Implementation |
|-----------|-------------|
| Minimum Value | `min` and `min_index`. [src/models/debugging.cpp:13-14]() |
| Maximum Value | `max` and `max_index`. [src/models/debugging.cpp:15-16]() |
| Mean | `Mean()` calculation. [src/models/debugging.cpp:61-63]() |
| Standard Deviation | `StdDev()` via `Variance()`. [src/models/debugging.cpp:65-71]() |
| Non-Finite Detection | Detects `NaN` or `Inf` via `std::isfinite`. [src/models/debugging.cpp:49-57]() |

Sources: [src/models/debugging.cpp:12-72]()

### Tensor Inspection Process

The `DumpTensor` function handles cross-device memory management. If a tensor is on the GPU, it uses the model's device interface to wrap and copy memory back to the CPU before dumping.

```mermaid
sequenceDiagram
    participant Model as Model (src/models/model.h)
    participant DumpTensor as DumpTensor()
    participant Device as DeviceInterface
    participant DumpValues as DumpValues()
    
    DumpTensor->>DumpTensor: GetTensorTypeAndShapeInfo()
    
    alt OrtMemoryInfoDeviceType_CPU
        DumpTensor->>DumpValues: value->GetTensorRawData()
    else OrtMemoryInfoDeviceType_GPU
        DumpTensor->>Device: WrapMemory(GPU_Pointer) [src/models/debugging.cpp:171]()
        Device->>DumpTensor: CopyDeviceToCpu() [src/models/debugging.cpp:172]()
        DumpTensor->>DumpValues: CPU Buffer
    end
    
    alt g_log.value_stats enabled
        DumpValues->>DumpValues: Calculate Stats [src/models/debugging.cpp:117-139]()
    end
```

Sources: [src/models/debugging.cpp:142-180](), [src/models/utils.cpp:8-11]()

## Runtime Options

The `SetRuntimeOption` API allows dynamic control over certain runtime behaviors, which can be useful for debugging and profiling.

### Terminate Session

The `terminate_session` option allows for the termination of the current generation session. This is useful for scenarios where generation needs to be stopped prematurely, for example, due to user intervention or resource limits.

- **Key**: `"terminate_session"` [docs/RuntimeOptions.md:13]()
- **Accepted Values**: `"0"` (continue/restart), `"1"` (terminate) [docs/RuntimeOptions.md:15]()

When set to `"1"`, the session will throw an exception, which the user application must handle. Setting it back to `"0"` allows recovery. An example of its usage can be found in `examples/c/src/phi3_terminate.cpp`.

### Enable Profiling

The `enable_profiling` option provides dynamic control over ONNX Runtime profiling. Unlike the session-level profiling configured in `genai_config.json`, this runtime option can be toggled during generation.

- **Key**: `"enable_profiling"` [docs/RuntimeOptions.md:27]()
- **Accepted Values**: `"0"` (disable), `"1"` (enable with default prefix "onnxruntime_run_profile"), or a custom string (enable with custom file prefix). [docs/RuntimeOptions.md:29]()

When enabled, each subsequent token generation will produce profiling data saved to a separate JSON file. This is particularly useful for profiling specific portions of the generation process.

### Language ID (Nemotron Speech)

For multilingual Nemotron speech models, the `lang_id` runtime option allows setting the language for transcription on a per-generator basis.

- **Key**: `"lang_id"` [docs/RuntimeOptions.md:47]()
- **Accepted Values**: A string representation of an integer language ID. [docs/RuntimeOptions.md:49]()

This enables a single loaded model to serve generators in different languages concurrently. An example in Python:
```python
generator = og.Generator(model, params)
generator.set_runtime_option("lang_id", "9")  # German
```
Sources: [docs/RuntimeOptions.md:71-74]()

## Performance Tracing

The library includes a tracing system that produces Chrome tracing format logs, which can be viewed in the Perfetto UI. This is enabled via the `ORTGENAI_ENABLE_TRACING` CMake option.

- **Tracing Interface**: The `Tracer` class manages a `TraceSink` (specifically `FileTraceSink`). [src/tracing.h:27-46]()
- **RAII Tracing**: The `DurationTrace` class provides a scoped timer that calls `BeginDuration` and `EndDuration` automatically. [src/tracing.h:52-74]()
- **Configuration**: The trace file path is set via the `ORTGENAI_TRACE_FILE_PATH` environment variable, defaulting to `ortgenai_trace.log`. [src/tracing.cpp:88-95]()

Sources: [src/tracing.cpp:24-86](), [src/tracing.h:1-11]()

## Environment Variable Configuration

The `env_utils.cpp` provides utilities to read configuration from the environment, supporting both string and boolean parsing.

| Variable (Example) | Purpose |
|--------------------|---------|
| `ORTGENAI_TRACE_FILE_PATH` | Path for performance trace logs. [src/tracing.cpp:89]() |
| User-defined | Any boolean flag can be parsed from "1"/"true" or "0"/"false". [src/models/env_utils.cpp:43-55]() |

On Windows, the system uses `GetEnvironmentVariableA` instead of `getenv` for better reliability. [src/models/env_utils.cpp:14-36]()

## Practical Debugging Techniques

### 1. Inspecting Model Input/Output Tensors
Enable global logging and tensor inspection to see exactly what is being passed to ONNX Runtime:
```cpp
Generators::SetLogBool("enabled", true);
Generators::SetLogBool("model_input_values", true);
Generators::SetLogBool("model_output_values", true);
```
Sources: [src/logging.h:44-46]()

### 2. Identifying Numerical Issues
To detect numerical instabilities like "exploding gradients" or `NaN` values in logits:
```cpp
Generators::SetLogBool("enabled", true);
Generators::SetLogBool("value_stats", true); // [src/logging.h:49]()
Generators::SetLogBool("model_logits", true); // [src/logging.h:47]()
```

### 3. Log Format and Coloring
The system uses ANSI SGR escape codes. [src/logging.h:55-78]().
- **Warnings**: Yellow background (`Bg_Yellow`). [src/logging.cpp:130]()
- **General**: Blue background (`Bg_Blue`). [src/logging.cpp:130]()
- **Non-Finite**: Red background (`Bg_Red`) in stats dump. [src/models/debugging.cpp:32]()

Sources: [src/logging.cpp:105-134](), [src/models/debugging.cpp:26-34]()

## Best Practices

1. **Selective Logging**: Enable specific flags (e.g., `model_logits`) rather than all values to avoid performance degradation and log bloat. [src/logging.h:47]()
2. **Device Awareness**: `DumpTensor` handles GPU-to-CPU copies automatically, but be aware this is a synchronous, slow operation. [src/models/debugging.cpp:168-175]()
3. **Use Perfetto**: For performance bottlenecks, compile with `ENABLE_TRACING=ON` and use the `DurationTrace` RAII wrapper. [src/tracing.h:4-9]()
4. **FP16/BF16 Debugging**: Use `Float16ToFloat32` and `BFloat16ToFloat32` utilities provided in `utils.cpp` for manual inspection of half-precision tensors. [src/models/utils.cpp:79-86]()

Sources: [src/logging.h:33-50](), [src/models/debugging.cpp:12-72](), [src/tracing.h:52-74]()

---

# Page: Execution Providers

# Execution Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/check_cuda.cmake](cmake/check_cuda.cmake)
- [cmake/check_dml.cmake](cmake/check_dml.cmake)
- [cmake/ortlib.cmake](cmake/ortlib.cmake)
- [docs/model_package.md](docs/model_package.md)
- [src/engine/scheduler.h](src/engine/scheduler.h)
- [src/ep/cuda/interface.cpp](src/ep/cuda/interface.cpp)
- [src/filesystem.h](src/filesystem.h)
- [src/models/model_package.cpp](src/models/model_package.cpp)
- [src/models/model_package.h](src/models/model_package.h)
- [src/models/session_options.cpp](src/models/session_options.cpp)

</details>



ONNX Runtime GenAI leverages the ONNX Runtime (ORT) Execution Provider (EP) architecture to accelerate generative AI workloads across a diverse range of hardware. The library provides a unified interface, `DeviceInterface`, which abstracts hardware-specific operations such as memory allocation, search algorithm execution (greedy vs. beam), and specialized kernel launches (e.g., KV cache reordering or position ID updates).

## Device Abstraction Layer

The core of the hardware abstraction is defined in `src/smartptrs.h`. Every supported hardware backend implements the `DeviceInterface` and `DeviceBuffer` classes to manage its specific lifecycle and memory requirements.

### DeviceInterface and DeviceBuffer
The `DeviceInterface` acts as a factory and controller for hardware-specific operations. It manages the `Ort::Allocator` and provides methods for creating search strategies that run natively on the target device.

| Entity | Description | File Pointer |
| :--- | :--- | :--- |
| `DeviceType` | Enum defining supported backends (CPU, CUDA, DML, WEBGPU, QNN, OpenVINO, etc.) | [src/smartptrs.h:92-103]() |
| `DeviceInterface` | Abstract base class for hardware backends | [src/smartptrs.h:105-143]() |
| `DeviceBuffer` | Abstract interface for device-resident memory blocks | [src/smartptrs.h:26-39]() |
| `DeviceSpan<T>` | A `std::span`-like wrapper for device memory with CPU synchronization utilities | [src/smartptrs.h:44-90]() |

### Data Flow: CPU-Device Synchronization
The `DeviceSpan` utility facilitates data movement between the host (CPU) and the accelerator.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Request Data Sync"]
    end

    subgraph "Code Entity Space (src/smartptrs.h)"
        B["DeviceSpan::CopyDeviceToCpu()"]
        C["DeviceBuffer::CopyDeviceToCpu()"]
        D["DeviceSpan::CopyCpuToDevice()"]
        E["DeviceBuffer::CopyCpuToDevice()"]
        
        B --> C
        D --> E
    end

    A --> B
    C -- "Hardware Specific Implementation" --> F["cudaMemcpy / D3D12 Copy"]
```
Sources: [src/smartptrs.h:66-72](), [src/ep/cuda/interface.cpp:50-59](), [src/ep/webgpu/interface.cpp:44-85]()

---

## Supported Execution Providers

The `SetProviderSessionOptions` function [src/models/session_options.cpp:139-144]() is responsible for configuring ONNX Runtime session options based on the requested execution providers and their specific options. It uses a dispatch table to call provider-specific `AppendExecutionProvider` functions. If a provider is not in the dispatch table, it attempts to append it using the ONNX Runtime V2 (plugin) or V1 (legacy) API paths [src/models/session_options.cpp:104-137]().

```mermaid
graph TD
    A[User Request] --> B{SetProviderSessionOptions};
    B --> C{Is Provider in Dispatch Table?};
    C -- Yes --> D[Call Provider-Specific AppendExecutionProviderFn];
    C -- No --> E{Attempt AppendExecutionProvider_V2 (Plugin API)};
    E -- Success --> F[Provider Added];
    E -- Failure --> G{Attempt AppendExecutionProvider (V1 API)};
    G -- Success --> F;
    G -- Failure --> H[Error: Provider Not Found/Supported];

    subgraph Provider-Specific Append Functions
        D -- CUDA --> D_CUDA[AppendExecutionProvider_CUDA];
        D -- DirectML --> D_DML[AppendExecutionProvider_DML];
        D -- QNN --> D_QNN[AppendExecutionProvider_QNN];
        D -- OpenVINO --> D_OV[AppendExecutionProvider_OpenVINO];
        D -- WebGPU --> D_WGPU[AppendExecutionProvider_WebGPU];
        D -- RyzenAI --> D_RAI[AppendExecutionProvider_RyzenAI];
        D -- VitisAI --> D_VAI[AppendExecutionProvider_VitisAI];
        D -- AMDGPU --> D_AMDGPU[AppendExecutionProvider_AMDGPU];
        D -- NvTensorRtRtx --> D_TRT[AppendExecutionProvider_NvTensorRtRtx];
        D -- WinML --> D_WINML[AppendExecutionProvider_WinML];
    end
```
Sources: [src/models/session_options.cpp:139-144](), [src/models/session_options.cpp:104-137]()

### CUDA (NVIDIA GPUs)
The CUDA implementation provides high-performance kernels for LLM-specific tasks. It uses an internal stream holder to manage asynchronous execution.
*   **Build Configuration:** CUDA support is enabled via the `USE_CUDA` CMake option. The `cmake/check_cuda.cmake` script configures CUDA compiler flags and includes necessary source files from `src/ep/cuda/` [cmake/check_cuda.cmake:4-74]().
*   **Kernels:** Implements specialized CUDA kernels for `UpdatePositionIds`, `UpdateAttentionMask`, and `ReorderPastStates` (crucial for beam search) [src/ep/cuda/kernels.h:9-34]().
*   **Memory:** `GpuMemory` handles `cudaMalloc` via the ORT allocator and supports pinned host memory (`cudaHostAlloc`) for faster transfers [src/ep/cuda/interface.cpp:38-49]().
*   **Search:** Native CUDA implementations for `GreedySearch_Cuda` and `BeamSearch_Cuda` [src/ep/cuda/interface.cpp:101-107]().
*   **Sampler State Pool:** Manages `curandState` objects for batched sampling, dynamically resizing the pool as needed [src/ep/cuda/interface.cpp:145-196]().

Sources: [cmake/check_cuda.cmake:4-74](), [src/ep/cuda/kernels.h:9-34](), [src/ep/cuda/interface.cpp:38-49](), [src/ep/cuda/interface.cpp:101-107](), [src/ep/cuda/interface.cpp:145-196]()

### DirectML (Windows/DirectX 12)
DirectML (DML) provides hardware-agnostic acceleration on Windows via DX12.
*   **Build Configuration:** DML support is enabled via the `USE_DML` CMake option. The `cmake/check_dml.cmake` script adds compile definitions and includes source files from `src/ep/dml/` [cmake/check_dml.cmake:3-12]().
*   **Adapter Selection:** DML enumerates adapters by performance preference, filtering out software/WARP adapters unless specified [src/ep/dml/dml_helpers.cpp:13-55]().
*   **Agility SDK:** Uses the DirectX 12 Agility SDK (version 614+) for advanced features [src/ep/dml/dml_helpers.cpp:136-145]().
*   **Graph Capture:** Supports reusable command lists via `DmlReusedCommandListState` to reduce CPU overhead during the generation loop [src/ep/dml/dml_helpers.h:11-23]().

Sources: [cmake/check_dml.cmake:3-12](), [src/ep/dml/dml_helpers.cpp:13-55](), [src/ep/dml/dml_helpers.cpp:136-145](), [src/ep/dml/dml_helpers.h:11-23]()

### QNN (Qualcomm AI Stack)
The QNN provider supports Qualcomm Snapdragon NPUs (HTP) and GPUs.
*   **Stateful Models:** Supports "Genie" models where the KV cache is managed internally by the QNN EP rather than the GenAI runtime [src/ep/qnn/interface.cpp:126-143]().
*   **Shared Memory:** Configures backend-specific allocators (HTP shared memory vs. DX12 shared memory) via session options [src/ep/qnn/interface.cpp:74-107]().

Sources: [src/ep/qnn/interface.cpp:126-143](), [src/ep/qnn/interface.cpp:74-107]()

### OpenVINO (Intel)
The OpenVINO provider is used for Intel CPUs, GPUs, and NPUs.
*   **Stateful Support:** Detects if `enable_causallm` is set in provider options, allowing the EP to manage the KV cache state internally [src/ep/openvino/interface.cpp:49-67]().

Sources: [src/ep/openvino/interface.cpp:49-67]()

### WebGPU
Designed for web and cross-platform environments, the WebGPU interface maps `DeviceBuffer` to `WGPUBuffer` handles.
*   **Synchronization:** Since WebGPU handles are opaque, it often falls back to `CopyThroughCpu` for non-zero offset copies [src/ep/webgpu/interface.cpp:87-128]().
*   **Integration:** Wraps `OrtValue` around WebGPU handles to interface with the ORT WebGPU EP [src/ep/webgpu/interface.cpp:54-63]().

Sources: [src/ep/webgpu/interface.cpp:87-128](), [src/ep/webgpu/interface.cpp:54-63]()

### RyzenAI / VitisAI (AMD)
The RyzenAI provider targets AMD NPUs.
*   **Dynamic Loading:** The GenAI runtime dynamically loads the RyzenAI EP library (`onnxruntime_providers_ryzenai.dll`) from the environment path or adjacent directories [src/ep/ryzenai/interface.cpp:63-121]().
*   **Custom Ops:** Automatically registers custom operator libraries required for NPU optimized models [src/ep/ryzenai/interface.cpp:164-165]().

Sources: [src/ep/ryzenai/interface.cpp:63-121](), [src/ep/ryzenai/interface.cpp:164-165]()

### AMDGPU
The AMDGPU provider targets AMD GPUs.
*   **Dynamic Loading:** Similar to RyzenAI, the AMDGPU EP library (`onnxruntime_providers_rocm.dll` or `.so`) is dynamically loaded [src/ep/amdgpu/interface.cpp:63-121]().
*   **Custom Ops:** Registers custom operator libraries for AMDGPU optimized models [src/ep/amdgpu/interface.cpp:164-165]().

Sources: [src/ep/amdgpu/interface.cpp:63-121](), [src/ep/amdgpu/interface.cpp:164-165]()

### NvTensorRtRtx
This provider integrates NVIDIA's TensorRT and RTX capabilities.
*   **Dynamic Loading:** The `onnxruntime_providers_tensorrt.dll` or `.so` is dynamically loaded [src/ep/nvtensorrtrtx/interface.cpp:63-121]().
*   **Custom Ops:** Registers custom operator libraries for TensorRT/RTX optimized models [src/ep/nvtensorrtrtx/interface.cpp:164-165]().

Sources: [src/ep/nvtensorrtrtx/interface.cpp:63-121](), [src/ep/nvtensorrtrtx/interface.cpp:164-165]()

### WinML
The WinML provider leverages the Windows Machine Learning platform.
*   **Build Configuration:** WinML support is enabled via the `USE_WINML` CMake option. The `cmake/ortlib.cmake` script handles downloading the `Microsoft.Windows.AI.MachineLearning` NuGet package and configuring include/library paths [cmake/ortlib.cmake:4-57]().
*   **ORT Home Override:** When `USE_WINML` is enabled, the `ORT_HOME` variable is overridden to point to the WinML SDK installation, ensuring the correct ONNX Runtime binaries are used [cmake/ortlib.cmake:42-44]().

Sources: [cmake/ortlib.cmake:4-57](), [cmake/ortlib.cmake:42-44]()

---

## Model Package System

To support multi-EP deployment (e.g., shipping a single model package that can run on CUDA, DML, or CPU), ONNX Runtime GenAI uses a model packaging system. This system allows bundling multiple build *variants* of the same model, targeting different hardware or compiled with different EP flags. ONNX Runtime then selects the best-matching variant at load time [docs/model_package.md:1-6]().

A model package is identified by a top-level `manifest.json` and the absence of a top-level `genai_config.json` [src/models/model_package.cpp:60-81](). The package contains a single component (by convention named `model`) with multiple variants. Each variant has its own directory containing a `genai_config.json` and per-variant assets [docs/model_package.md:13-18](). Shared assets like tokenizer files can be stored in content-addressed `shared_assets/sha256-<hex>/` directories and referenced using a `sha256:` URI scheme [docs/model_package.md:81-94]().

The `OpenAndSelectVariant` function [src/models/model_package.h:28-30]() is responsible for opening a model package and selecting the appropriate variant. If an explicit EP is not provided, it auto-detects the EP from the variants, requiring exactly one EP across all variants for successful auto-detection [src/models/model_package.cpp:105-130]().

```mermaid
classDiagram
    class OrtModelPackageContext {
        +Create(path)
        +GetComponentNames()
        +GetVariantNames(component_name)
        +GetVariantEpName(component_name, variant_name)
        +SelectComponent(component_name, pkg_opts)
    }
    class OrtSessionOptions {
        +Create()
        +AppendExecutionProvider_V2(...)
        +AppendExecutionProvider(...)
    }
    class Config {
        +model.decoder.session_options.providers
        +model.decoder.session_options.provider_options
    }
    class PackageLoadResult {
        +fs::path package_root
        +fs::path variant_dir
        +std::shared_ptr<OrtModelPackageContext> context
    }

    OrtModelPackageContext --> OrtSessionOptions : "BuildSelectionSessionOptions uses"
    OrtSessionOptions --> Config : "SetProviderSessionOptions configures with"
    OrtModelPackageContext --|> PackageLoadResult : "OpenAndSelectVariant returns"
    PackageLoadResult ..> fs::path : "contains paths"
    Config ..> OrtSessionOptions : "configures"

    note for OrtModelPackageContext "Manages package manifest and variant metadata"
    note for OrtSessionOptions "Configured for EP selection"
    note for Config "Temporary config for EP setup"
    note for PackageLoadResult "Result of package loading and variant selection"

    OrtModelPackageContext "1" -- "1" Config : "used to build session options for variant selection"
    OrtModelPackageContext "1" -- "1" OrtSessionOptions : "used to build session options for variant selection"
```
Sources: [src/models/model_package.h](), [src/models/model_package.cpp:60-81](), [docs/model_package.md:1-6](), [docs/model_package.md:13-18](), [docs/model_package.md:81-94](), [src/models/model_package.h:28-30](), [src/models/model_package.cpp:105-130]()

---

## Provider-Specific Logic in Kernels

Hardware backends must implement specific logic for the generation loop. For example, updating position IDs varies significantly between CPU and GPU.

### Example: CUDA Position ID Update
In CUDA, this is performed via a global kernel launch to avoid CPU-GPU roundtrips.

```cpp
// src/ep/cuda/model_kernels.cu
template <typename T>
__global__ void UpdatePositionIds(T* positions, int batch_beam_size) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i < batch_beam_size)
    positions[i]++;
}
```
Sources: [src/ep/cuda/model_kernels.cu:16-21](), [src/ep/cuda/interface.cpp:134-140]()

### Example: DML Reusable Command Lists
DML optimizes the generation loop by recording the execution commands once and re-executing them with updated bindings for each token.
Sources: [src/ep/dml/dml_helpers.cpp:153-158](), [src/ep/dml/dml_helpers.h:42-51]()

---

## Summary of Device Capabilities

| Provider | Search Implementation | KV Cache Management | Graph Capture |
| :--- | :--- | :--- | :--- |
| **CUDA** | Native CUDA Kernels | GenAI Managed | ORT CUDA Graph |
| **DML** | CPU-driven | GenAI Managed | Reusable Command Lists |
| **QNN** | CPU-driven | EP Managed (Optional) | EP Internal |
| **OpenVINO**| CPU-driven | EP Managed (Optional) | EP Internal |
| **WebGPU** | CPU-driven | GenAI Managed | N/A |
| **RyzenAI** | CPU-driven | GenAI Managed | Custom Ops |
| **AMDGPU** | CPU-driven | GenAI Managed | Custom Ops |
| **NvTensorRtRtx** | CPU-driven | GenAI Managed | Custom Ops |
| **WinML** | CPU-driven | GenAI Managed | N/A |

Sources: [src/ep/cuda/interface.cpp:101-107](), [src/ep/qnn/interface.cpp:64-65](), [src/ep/openvino/interface.cpp:36-37](), [src/ep/ryzenai/interface.cpp:186-187](), [src/ep/amdgpu/interface.cpp:186-187](), [src/ep/nvtensorrtrtx/interface.cpp:186-187]()

---

# Page: Constrained Decoding and Guidance

# Constrained Decoding and Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/python/benchmark_engine_guidance.py](benchmark/python/benchmark_engine_guidance.py)
- [docs/ConstrainedDecoding.md](docs/ConstrainedDecoding.md)
- [examples/python/engine/continuous-batching.py](examples/python/engine/continuous-batching.py)
- [examples/python/engine/model-qa.py](examples/python/engine/model-qa.py)
- [examples/python/engine/tool-calling.py](examples/python/engine/tool-calling.py)
- [src/constrained_logits_processor.cpp](src/constrained_logits_processor.cpp)
- [src/constrained_logits_processor.h](src/constrained_logits_processor.h)
- [test/cpp/engine/guidance_cache_tests.cpp](test/cpp/engine/guidance_cache_tests.cpp)
- [test/cpp/engine/guidance_processor_tests.cpp](test/cpp/engine/guidance_processor_tests.cpp)

</details>



The Constrained Decoding subsystem in ONNX Runtime GenAI provides a mechanism to enforce structural requirements on the output of Large Language Models (LLMs). By integrating the `llguidance` library, the engine can restrict the model's output to follow specific formats such as JSON schemas, regular expressions, or complex context-free grammars (Lark).

## Subsystem Overview

Constrained decoding is implemented as a specialized logit processor that intercepts the model's output distribution before sampling. It masks out tokens that would violate the defined constraints, ensuring that every token generated by the model contributes to a valid final string according to the provided specification.

### Guidance Architecture
The following diagram illustrates the data flow from a high-level request to the low-level logit masking.

**Constrained Generation Data Flow**
```mermaid
graph TD
    subgraph "Application Layer"
        A["GeneratorParams::SetGuidance()"] --> B["Generator"]
        A --> C["TurnOptions::SetGuidance()"]
        C --> D["Engine Request"]
    end

    subgraph "Core Engine (Generators Namespace)"
        B --> E["GuidanceLogitsProcessor"]
        D --> E
        E --> F["LlgTokenizer"]
        E --> G["LlgConstraint"]
    end

    subgraph "External Library (LLGuidance)"
        F --> H["llg_new_tokenizer()"]
        G --> I["llg_new_constraint_json()"]
        G --> J["llg_new_constraint_regex()"]
        G --> K["llg_new_constraint_lark()"]
        E -- "Compute Mask" --> L["llg_compute_mask()"]
    end

    subgraph "Logit Processing"
        L -- "Bitmask" --> M["Apply Mask to Logits"]
        M --> N["Next Token Selection"]
    end
```
**Sources:** [src/constrained_logits_processor.cpp:20](), [src/constrained_logits_processor.cpp:27](), [src/constrained_logits_processor.cpp:63-64](), [src/constrained_logits_processor.cpp:101-102](), [src/constrained_logits_processor.cpp:111-113]()

## Supported Constraints

The system supports three primary guidance types, configured via `GeneratorParams` or `TurnOptions`:

| Guidance Type | Description | Usage Example |
| :--- | :--- | :--- |
| `json_schema` | Enforces output to match a specific JSON structure. | Pydantic models or Tool Call schemas. |
| `regex` | Restricts output to a regular expression pattern. | Dates, IDs, or specific keywords. |
| `lark_grammar` | Context-free grammar for complex hierarchical structures. | Custom DSLs or code snippets. |

These types are defined by `kSupportedGuidanceTypes` [src/constrained_logits_processor.cpp:36-38](). The `ValidateGuidanceRequest()` function checks if a requested guidance type is supported and if both `guidance_type` and `guidance_data` are provided together [src/constrained_logits_processor.cpp:55-69]().

**Sources:** [src/constrained_logits_processor.cpp:36-38](), [src/constrained_logits_processor.cpp:55-69]()

## Key Implementation Details

### The `ConstrainedLogitsProcessor` Interface
The `ConstrainedLogitsProcessor` is an abstract base class defining the interface for applying constraints to logits [src/constrained_logits_processor.h:28-60](). Key methods include:
*   `CommitTokens(std::span<int32_t> tokens)`: Updates the internal state of the constraint system with the selected tokens [src/constrained_logits_processor.h:35-37]().
*   `ProcessLogits(DeviceSpan<float> logits)`: Applies token-level masking to the logits, setting invalid tokens to `-inf` [src/constrained_logits_processor.h:39-41]().
*   `GetReadyMask()`: Returns a host-resident mask row for batched application by the scheduler [src/constrained_logits_processor.h:44-46]().
*   `AllowsOnlyTokens(size_t index, std::span<const int> tokens)`: Checks if the ready mask permits only a specific set of tokens [src/constrained_logits_processor.h:48-50]().
*   `Reset()`: Resets the constraints, used after rewinding [src/constrained_logits_processor.h:53-55]().
*   `GetFFTokens(size_t index)`: Returns force-forward tokens [src/constrained_logits_processor.h:57-59]().
*   `Clone()`: Creates an independent grammar cursor at the current state, used for speculative decoding [src/constrained_logits_processor.h:61-63]().

### The `GuidanceLogitsProcessor` Class
The `GuidanceLogitsProcessor` is the concrete implementation of `ConstrainedLogitsProcessor` when `USE_GUIDANCE` is enabled [src/constrained_logits_processor.h:63](). It is the central entity for constrained generation.

*   **Initialization**: It reads the `tokenizer.json` from the model directory to sync the internal `llguidance` tokenizer with the model's vocabulary [src/constrained_logits_processor.h:65-71](), specifically looking for `kDefaultVocabFile` ("tokenizer.json") [src/constrained_logits_processor.h:65]().
*   **Tokenization Bridge**: It uses a `TokenizeData` struct and `GuidanceTokenizerAsset` to bridge the `llguidance` tokenizer with the GenAI `Tokenizer` [src/constrained_logits_processor.cpp:95-107](). The `tokenize_partial()` static method is used to tokenize input tokens with a special prefix (`kTokenizePrefixStr`) to get stable token IDs [src/constrained_logits_processor.h:82-84]().
*   **Mask Computation**: In each generation step, `ComputeMask()` is called to synchronously compute the mask, or `EnsureMaskScheduled()` and `EnsureMaskReady()` are used for asynchronous mask computation [src/constrained_logits_processor.h:109-111](). This function communicates with the underlying constraint engine to retrieve a bitmask of allowed tokens for the current position. The `ScheduleGuidanceMaskComputation()` function can schedule parallel mask jobs for multiple processors [src/constrained_logits_processor.h:136-138]().

### Guidance Caching
To optimize performance, `GuidanceLogitsProcessor` leverages a model-local cache for `llguidance` assets.
*   **Cache Structure**: The `GuidanceCacheState` struct manages the cache, storing `GrammarEntry` objects which contain a `std::shared_future` for the `GuidanceGrammarAsset` [src/constrained_logits_processor.cpp:121-140]().
*   **LRU Eviction**: The cache uses a Least Recently Used (LRU) eviction policy, with a maximum of `kMaxCachedGrammars` (64) grammars and `kMaxCachedGrammarKeyBytes` (16 MiB) of cache-key data [src/constrained_logits_processor.cpp:74-75](). `EvictLeastRecentlyUsedGrammar()` handles the eviction logic [src/constrained_logits_processor.cpp:144-149]().
*   **Concurrency**: The cache handles concurrent requests for the same grammar by single-flighting the compilation process, ensuring that the grammar is compiled only once even if multiple requests ask for it simultaneously [test/cpp/engine/guidance_cache_tests.cpp:114-146]().
*   **Stats**: `GetGuidanceCacheStats()` provides insights into cache performance, including hits, misses, and compilation times [src/constrained_logits_processor.h:140-148]().

**Guidance Cache Architecture**
```mermaid
graph TD
    A[("Model")] --> B["GuidanceCacheState"]
    B -- "Mutex-protected access" --> C["GrammarEntry (Map<string, GrammarEntry>)"]
    C -- "LRU List" --> D["std::list<string>"]
    C -- "Shared Future" --> E["std::shared_future<shared_ptr<const GuidanceGrammarAsset>>"]
    E --> F["GuidanceGrammarAsset"]
    F -- "Shared Pointer" --> G["GuidanceTokenizerAsset"]
    F -- "Shared Pointer" --> H["LlgConstraint (initial_constraint)"]
    G -- "Shared Pointer" --> I["Tokenizer"]
    G -- "Shared Pointer" --> J["TokenizeData"]
    G -- "Shared Pointer" --> K["LlgTokenizer"]

    subgraph "GuidanceGrammarAsset"
        H
        G
    end

    subgraph "GuidanceTokenizerAsset"
        I
        J
        K
    end
```
**Sources:** [src/constrained_logits_processor.cpp:111-119](), [src/constrained_logits_processor.cpp:121-140](), [src/constrained_logits_processor.cpp:144-149](), [src/constrained_logits_processor.h:140-148]()

### Force-Forward Tokens
A unique optimization in the guidance subsystem is the support for "force-forward" tokens. When the grammar dictates that only a specific sequence of characters is valid (e.g., the `" : "` in a JSON object), the processor can identify these ahead of time.

*   **Behavior**: If `ff_tokens_ok` is enabled, the processor can return multiple tokens that must be appended to the sequence, bypassing the model's inference for those specific tokens.
*   **Requirements**: Currently, force-forwarding is restricted to `batch_size == 1` and `num_beams == 1`.

### `tokenizer.json` Requirements
For successful constrained decoding, the `tokenizer.json` must be correctly configured:
1.  **Vocab Consistency**: The `vocab_size` in `genai_config.json` must match the actual number of tokens in `tokenizer.json`.
2.  **Special Tokens**: For tool calling or function calling, start and end tags (e.g., `<|tool_call|>`) must be marked as special tokens in the tokenizer configuration. For example, Phi-4 mini uses `<|tool_call|>` and `<|/tool_call|>` tokens, which need their `special` attribute set to `true` in `tokenizer.json`.

**Sources:** [docs/ConstrainedDecoding.md:10-11]()

## Tool and Function Calling Integration

Constrained decoding is heavily utilized for Tool Calling. The system can dynamically generate a JSON schema from a list of tool definitions and apply it as a guidance constraint.

**Tool Call Flow**
```mermaid
graph LR
    A["User Prompt"] --> B["Tokenizer::apply_chat_template()"]
    B --> C["TurnOptions::SetGuidance('lark_grammar', grammar)"]
    C --> D["Engine::begin_turn()"]
    D --> E["GuidanceLogitsProcessor"]
    E -- "Enforce Grammar" --> F["Model Output: <tool_call> { 'name': '...', 'arguments': {...} } </tool_call>"]
    F --> G["parse_tool_call()"]
    G --> H["Execute Tool (e.g., call_weather_tool())"]
    H --> I["Tool Result"]
    I --> J["Tokenizer::encode(tool_result_fragment())"]
    J --> K["TurnOptions::ClearGuidance()"]
    K --> L["Engine::begin_turn()"]
    L --> M["Final Assistant Answer"]
```
**Sources:** [examples/python/engine/tool-calling.py:129-135](), [examples/python/engine/tool-calling.py:137](), [examples/python/engine/tool-calling.py:145-146]()

## Usage in Python API

To use guidance, parameters must be set on the `GeneratorParams` object (for the classic `Generator`) or `TurnOptions` (for the `Engine`).

```python
import onnxruntime_genai as og
import json

# Assuming 'model' is an initialized og.Model object
# and 'tokenizer' is an initialized og.Tokenizer object

# Example 1: Enforcing a JSON response using JSON schema
params = og.GeneratorParams(model)
json_schema = json.dumps({
    "type": "object",
    "properties": {"answer": {"type": "string"}},
    "required": ["answer"]
})
params.set_guidance("json_schema", json_schema)

generator = og.Generator(model, params)
# ... use generator for constrained generation ...

# Example 2: Enforcing a JSON response using Lark grammar with the Engine
# (This example uses a simplified schema for brevity)
engine = og.Engine(model)
request_options = og.RequestOptions()
request = engine.create_request(options=request_options)

turn_options = og.TurnOptions(request)
turn_options.set_do_sample(False) # Often used with constrained decoding for deterministic output

# A simple Lark grammar for a JSON object with a string 'city' and integer 'temperature_f'
lark_grammar = """
    start: %json {"city": STRING, "temperature_f": NUMBER}
    STRING: /"[^"]*"/
    NUMBER: /[0-9]+/
"""
turn_options.set_guidance("lark_grammar", lark_grammar)

prompt_tokens = tokenizer.encode("Tell me the weather in Seattle:")
request.begin_turn(np.asarray(prompt_tokens, dtype=np.int32), turn_options)

# ... generation loop with engine ...
# The output will be constrained by the Lark grammar
```
**Sources:** [examples/python/engine/benchmark_engine_guidance.py:129-130](), [examples/python/engine/model-qa.py:50-52](), [examples/python/engine/continuous-batching.py:81-83]()

## Technical Limitations
*   **Build Requirement**: Guidance is only available if ONNX Runtime GenAI is built with `USE_GUIDANCE=ON`. Builds without this flag will reject guidance requests with an error [src/constrained_logits_processor.cpp:48-51]().
*   **Beam Search**: Guidance is primarily optimized for greedy search and sampling. Using guidance with `num_beams > 1` disables certain optimizations like force-forwarding.
*   **Performance**: There is a small overhead per step to compute the bitmask, which scales with the complexity of the grammar and the size of the vocabulary.

**Sources:** [src/constrained_logits_processor.cpp:48-51]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmake/deps.txt](cmake/deps.txt)
- [docs/engine_c_api_spec.md](docs/engine_c_api_spec.md)
- [docs/paged_attention_engine.md](docs/paged_attention_engine.md)
- [examples/python/qwen-3.6-mtp.py](examples/python/qwen-3.6-mtp.py)
- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)
- [src/engine/engine.cpp](src/engine/engine.cpp)
- [src/engine/engine.h](src/engine/engine.h)
- [src/engine/request.cpp](src/engine/request.cpp)
- [src/engine/request.h](src/engine/request.h)
- [src/engine/scheduled_requests.cpp](src/engine/scheduled_requests.cpp)
- [src/engine/scheduled_requests.h](src/engine/scheduled_requests.h)
- [src/models/model.cpp](src/models/model.cpp)
- [src/models/model.h](src/models/model.h)
- [src/models/model_type.h](src/models/model_type.h)
- [src/python/py/models/README.md](src/python/py/models/README.md)
- [src/python/py/models/builder.py](src/python/py/models/builder.py)
- [src/python/py/models/builders/__init__.py](src/python/py/models/builders/__init__.py)
- [src/python/py/models/builders/base.py](src/python/py/models/builders/base.py)
- [src/python/py/models/builders/gptoss.py](src/python/py/models/builders/gptoss.py)
- [src/python/py/models/builders/qwen.py](src/python/py/models/builders/qwen.py)
- [src/python/py/models/loaders/modelopt.py](src/python/py/models/loaders/modelopt.py)
- [test/cpp/engine/engine_run_tests.cpp](test/cpp/engine/engine_run_tests.cpp)
- [test/cpp/engine/engine_test_doubles.h](test/cpp/engine/engine_test_doubles.h)
- [test/cpp/engine/request_lifecycle_tests.cpp](test/cpp/engine/request_lifecycle_tests.cpp)
- [test/python/builder/test_mixed_precision_config.py](test/python/builder/test_mixed_precision_config.py)
- [test/python/builder/test_precision.py](test/python/builder/test_precision.py)
- [test/python/builder/test_qwen_fp8_linear_attn.py](test/python/builder/test_qwen_fp8_linear_attn.py)
- [test/python/builder/test_qwen_nvfp4_validation.py](test/python/builder/test_qwen_nvfp4_validation.py)

</details>





This glossary provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the ONNX Runtime GenAI repository.

## Core Domain Concepts

### Generative AI Loop
The high-level iterative process of generating text or multimodal content. It involves taking input tokens, running them through a model to produce logits, sampling a new token, and appending it back to the input for the next iteration until an End-of-Stream (EOS) condition is met.
*   **Implementation**: Managed by the `Generator` class and its `GenerateNextToken()` method.
*   **Sources**: [README.md:9-13]()

### KV Cache (Key-Value Cache)
A performance optimization for transformer models that stores the "Key" and "Value" tensors of previous tokens in the self-attention layers. This prevents redundant computations during incremental decoding.
*   **Implementation**: Defined in `src/models/kv_cache.h` and implemented across various cache types like `DefaultKeyValueCache`.
*   **Sources**: [src/models/model.h:21-25]()

### Logits Processing
The transformation of raw model output scores (logits) into a probability distribution. This includes applying penalties (repetition), temperature scaling, and constraints (Top-K/Top-P).
*   **Implementation**: Handled in `src/models/logits.cpp` and `src/search.cpp`.
*   **Sources**: [src/engine/engine.cpp:6-7]()

### Paged Attention Engine
A system for managing KV cache memory and scheduling requests in a continuous batching manner. It allows requests to enter and leave the active batch independently, optimizing GPU utilization.
*   **Implementation**: Core components are in `src/engine/` including `Engine`, `Scheduler`, `CacheManager`, and `ModelExecutor`.
*   **Sources**: [docs/paged_attention_engine.md:1-10]()

#### Paged KV Cache
A memory management technique used by the Paged Attention Engine where the KV cache is divided into fixed-size blocks. Requests own a "block table" that maps logical sequence positions to physical blocks, allowing for flexible memory allocation and sharing.
*   **Implementation**: `PagedKeyValueCache` in `src/engine/paged_key_value_cache.h`.
*   **Sources**: [docs/paged_attention_engine.md:55-57]()

#### Continuous Batching
A scheduling strategy where the engine dynamically forms new batches for each step, allowing requests to be added or removed independently. This contrasts with static batching, where a fixed batch runs until all sequences are complete.
*   **Implementation**: `DynamicBatchScheduler` in `src/engine/scheduler.h`.
*   **Sources**: [docs/paged_attention_engine.md:51-54]()

---

## Codebase-Specific Terms

### OGA (ONNX GenAI API)
The prefix used for the C API and internal handle types to distinguish them from standard ONNX Runtime (ORT) types.
*   **Code Pointers**: `OgaModel`, `OgaGenerator`, `OgaTokenizer`.
*   **Sources**: [docs/engine_c_api_spec.md:20-33]()

### State
An object that encapsulates the runtime execution context for a single generation request, including input/output tensors, OrtRunOptions, and graph capture identifiers.
*   **Class**: `Generators::State`
*   **Sources**: [src/models/model.cpp:84-93](), [src/models/model.h:25-26]()

### Model Builder
A Python-based subsystem used to convert Hugging Face models into optimized ONNX models compatible with this library. It handles quantization and configuration generation.
*   **Entry Point**: `src/python/py/models/builder.py`
*   **Sources**: [src/python/py/models/README.md:1-2](), [src/python/py/models/builder.py:10-11]()

### Guidance / Constrained Decoding
A feature that allows forcing the model output to follow a specific grammar (e.g., JSON or Regex) using the `llguidance` library.
*   **Implementation**: `ConstrainedLogitsProcessor`.
*   **Sources**: [cmake/deps.txt:19-20](), [src/engine/engine.cpp:7]()

### MTP (Multi-Token Prediction)
A speculative decoding technique, often used with Qwen models, where a small, fast "drafter" model predicts multiple tokens ahead, which are then verified by the larger "main" model.
*   **Implementation**: `MTPModel` in `src/python/py/models/builders/mtp.py`, `CreateMtpDecoderConfig` in [src/config.cpp:90-148]().
*   **Sources**: [src/python/py/models/README.md:33](), [src/config.cpp:90-148]()

### Drafter
A smaller, faster model used in speculative decoding to propose a sequence of tokens that the main model then verifies. Examples include DFlash2 and DSpark.
*   **Implementation**: `DFlash2Drafter` and `DSparkDrafter` classes.
*   **Sources**: [src/python/py/models/README.md:27-28]()

---

## Code Entity Space Mapping

The following diagrams bridge the gap between high-level concepts and specific code entities.

### Generator Lifecycle and Data Flow
This diagram maps the logical generation steps to the C++ classes and methods that execute them.

```mermaid
graph TD
    subgraph "Natural Language / User Intent"
        Prompt["User Prompt (String)"]
    end

    subgraph "Code Entity Space (C++)"
        OgaTokenizer["OgaTokenizer::Encode()"]
        OgaGenerator["OgaGenerator::AppendTokens()"]
        StateRun["State::Run()"]
        Search["Search::SelectNextToken()"]
        KVCacheUpdate["KV_Cache::Update()"]
    end

    Prompt --> OgaTokenizer
    OgaTokenizer -->|"Token IDs"| OgaGenerator
    OgaGenerator -->|"Inference"| StateRun
    StateRun -->|"Logits"| Search
    Search -->|"Next Token"| KVCacheUpdate
    KVCacheUpdate -->|"Loop Back"| OgaGenerator
```
**Sources**: [src/models/model.h:25-26](), [src/models/model.cpp:84-93](), [README.md:73-85]()

### Configuration and Model Initialization
This diagram shows how JSON configuration files are transformed into internal C++ structures.

```mermaid
graph LR
    subgraph "Filesystem"
        JSON["genai_config.json"]
    end

    subgraph "Code Entity Space"
        ConfigClass["Generators::Config"]
        ModelClass["Generators::Model"]
        SessionOptions["OrtSessionOptions"]
        NormalizeProvider["NormalizeProviderName()"]
    end

    JSON --> ConfigClass
    ConfigClass -->|"Model Architecture"| ModelClass
    ConfigClass -->|"EP Settings"| NormalizeProvider
    NormalizeProvider --> SessionOptions
    SessionOptions -->|"Session Creation"| ModelClass
```
**Sources**: [src/config.h:16-110](), [src/config.cpp:151-157](), [src/models/model.h:149-151]()

### Model Builder Process
This diagram illustrates the flow from a Hugging Face model to an ONNX Runtime GenAI optimized model.

```mermaid
graph TD
    subgraph "Hugging Face Ecosystem"
        HFModel["Hugging Face Model (PyTorch)"]
        HFConfig["AutoConfig.from_pretrained()"]
        HFTokenizer["AutoTokenizer.from_pretrained()"]
    end

    subgraph "ONNX Runtime GenAI Builder (Python)"
        BuilderScript["builder.py"]
        BaseModelClass["builders.Model"]
        QuantConfig["quantization.QuantConfig"]
        ONNXGraph["onnx_ir.Graph"]
        ONNXModel["onnx_ir.Model"]
    end

    HFModel --> BuilderScript
    HFConfig --> BuilderScript
    HFTokenizer --> BuilderScript
    BuilderScript -->|"Loads config & tokenizer"| BaseModelClass
    BaseModelClass -->|"Applies quantization"| QuantConfig
    BaseModelClass -->|"Constructs ONNX graph"| ONNXGraph
    ONNXGraph --> ONNXModel
    ONNXModel -->|"Saves to disk"| OptimizedONNX["Optimized ONNX Model (.onnx)"]
    OptimizedONNX --> ConfigJSON["genai_config.json"]
```
**Sources**: [src/python/py/models/builder.py:93-123](), [src/python/py/models/builders/base.py:44-137](), [src/python/py/models/README.md:1-2]()

---

## Technical Terms Table

| Term | Description | Relevant Code |
| :--- | :--- | :--- |
| **EP** | Execution Provider (e.g., CUDA, DML, QNN). Hardware-specific backend for ORT. | `NormalizeProviderName()` in [src/config.cpp:151]() |
| **Logit Slicing** | Extracting specific indices from the logit tensor, often used in multi-modal models. | `Config::Defaults::LogitsName` in [src/config.h:29]() |
| **Graph Capture** | CUDA/WebGPU optimization that records GPU command sequences to reduce CPU overhead. | `State::GraphIdForLength()` in [src/models/model.cpp:95-107]() |
| **Indirection Buffer** | A buffer used in Beam Search to map logical sequences to physical KV cache slots. | `Config::Defaults::CacheIndirectionName` in [src/config.h:73]() |
| **Past Key Values** | The internal name for the KV Cache tensors in the ONNX model graph. | `Config::Defaults::PastKeyName` in [src/config.h:21]() |
| **State Window** | A configuration for recurrent/convolutional states, defining the number of retained per-position states. Used in models like Qwen3.5/3.8. | `Model::context_length_attrs["state_window"]` in [src/python/py/models/builders/base.py:57]() |
| **State Update Capacity** | The maximum number of token state transitions that can be compactly recorded by a single forward pass, particularly for recurrent states. | `Model::context_length_attrs["state_update_capacity"]` in [src/python/py/models/builders/base.py:59]() |
| **Windowed KV Cache** | A bounded KV cache used for sliding-attention layers, where only a recent window of KV pairs is retained. | `Model::context_length_attrs["window_kv_cache"]` in [src/python/py/models/builders/base.py:60]() |

**Sources**: [src/config.h:16-86](), [src/models/model.cpp:95-107](), [src/config.cpp:151-157](), [src/python/py/models/builders/base.py:57-61]()