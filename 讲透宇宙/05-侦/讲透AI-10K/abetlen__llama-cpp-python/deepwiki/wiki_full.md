# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [examples/colab/notebook.ipynb](examples/colab/notebook.ipynb)
- [llama_cpp/__init__.py](llama_cpp/__init__.py)

</details>



## Purpose and Scope

`llama-cpp-python` provides Python bindings for the [llama.cpp](https://github.com/ggerganov/llama.cpp) library, enabling efficient large language model inference in Python applications. This package wraps the C++ implementation of `llama.cpp` and exposes it through multiple interfaces: a low-level `ctypes` API for direct C library access, a high-level Python API through the `Llama` class, and an OpenAI-compatible web server for HTTP-based interaction.

This page describes the overall system architecture, core components, and how they interrelate.

Sources: [README.md:5-28](), [llama_cpp/__init__.py:1-4](), [llama_cpp/llama.py:55-56]()

## System Architecture

`llama-cpp-python` implements a layered architecture that separates concerns and provides multiple interaction patterns. Recent updates have further modularized the system, including enhanced support for multimodal models and server-side multi-token prediction (MTP).

### Architectural Layers

```mermaid
graph TB
    subgraph "Layer1UserApplications[User Applications]"
        App1["Python Scripts"]
        App2["CLI Tools"]
        App3["HTTP Clients"]
    end
    
    subgraph "Layer2HighLevelAPI[High-Level API]"
        Llama["Llama class<br/>llama_cpp/llama.py"]
        Methods["__call__()<br/>create_completion()<br/>create_chat_completion()<br/>create_embedding()"]
    end
    
    subgraph "Layer3SupportSystems[Support Systems]"
        ChatFormat["LlamaChatFormat<br/>llama_chat_format.py"]
        Grammar["LlamaGrammar<br/>llama_grammar.py"]
        Cache["LlamaCache/LlamaRAMCache<br/>LlamaDiskCache<br/>llama_cache.py"]
        Tokenizer["LlamaTokenizer<br/>llama_tokenizer.py"]
        MTMD["MTMD (Multi-Task Multi-Domain)<br/>llama_chat_format.py"]
    end
    
    subgraph "Layer4Webserver[Web Server (Optional)]"
        FastAPI["FastAPI app<br/>llama_cpp/server/app.py"]
        Proxy["LlamaProxy<br/>llama_cpp/server/app.py"]
        Routes["/v1/completions<br/>/v1/chat/completions<br/>/v1/embeddings<br/>/v1/responses"]
    end
    
    subgraph "Layer5InternalWrappers[Internal Wrappers]"
        Model["LlamaModel<br/>_internals.py"]
        Context["LlamaContext<br/>_internals.py"]
        Batch["LlamaBatch<br/>_internals.py"]
        Sampler["LlamaSampler<br/>_internals.py"]
    end
    
    subgraph "Layer6CBindings[C Bindings]"
        CTypes["ctypes interface<br/>llama_cpp/llama_cpp.py"]
        Functions["llama_model_load_from_file()<br/>llama_decode()<br/>llama_sampler_sample()"]
    end
    
    subgraph "Layer7NativeImplementation[Native Implementation]"
        Vendor["vendor/llama.cpp/<br/>libllama.so/dylib/dll"]
        GGML["ggml backends<br/>CPU/CUDA/Metal/Vulkan/ROCm"]
    end
    
    App1 --> Llama
    App2 --> Llama
    App3 --> FastAPI
    
    Llama --> Methods
    Methods --> Model
    Methods --> ChatFormat
    Methods --> Grammar
    Methods --> Cache
    Methods --> Tokenizer
    
    FastAPI --> Proxy
    Proxy --> Llama
    FastAPI --> Routes
    
    Model --> CTypes
    Context --> CTypes
    Batch --> CTypes
    Sampler --> CTypes
    
    CTypes --> Functions
    Functions --> Vendor
    Vendor --> GGML
```
Sources: [llama_cpp/llama.py:55-60](), [llama_cpp/_internals.py](), [llama_cpp/llama_cpp.py](), [README.md:15-28](), [CHANGELOG.md:35-50]()

**Layer descriptions:**

| Layer | Component | File Path | Purpose |
|-------|-----------|-----------|---------|
| 1 | User Applications | N/A | Python scripts, CLI tools, HTTP clients using the library |
| 2 | High-Level API | [llama_cpp/llama.py:55-122]() | `Llama` class providing managed interface for model interaction |
| 3 | Support Systems | [llama_cpp/llama_chat_format.py](), [llama_cpp/llama_grammar.py](), [llama_cpp/llama_cache.py]() | Specialized components for chat formatting, grammar constraints, caching, and multimodal (MTMD) processing |
| 4 | Web Server | [llama_cpp/server/app.py]() | FastAPI-based HTTP server with OpenAI-compatible endpoints, including new `/v1/responses` support |
| 5 | Internal Wrappers | [llama_cpp/_internals.py]() | `LlamaModel`, `LlamaContext`, `LlamaBatch`, `LlamaSampler` - thin object-oriented wrappers |
| 6 | C Bindings | [llama_cpp/llama_cpp.py]() | `ctypes` foreign function interface to C library |
| 7 | Native Implementation | `vendor/llama.cpp/` | Compiled C++ library (`llama.cpp`) with GGML backends |

Sources: [llama_cpp/llama.py:55-60](), [llama_cpp/_internals.py](), [llama_cpp/llama_cpp.py](), [README.md:15-28](), [CHANGELOG.md:35-50]()

### Data Flow During Text Generation

The following diagram illustrates the flow from a natural language prompt to the low-level C++ execution.

```mermaid
sequenceDiagram
    participant User as "User (Natural Language)"
    participant Llama as "Llama Class (llama.py)"
    participant Context as "LlamaContext (_internals.py)"
    participant Sampler as "LlamaSampler (_internals.py)"
    participant Bindings as "llama_cpp.py (ctypes)"
    participant Native as "libllama (C++)"
    
    User->>Llama: create_completion("The quick brown fox...")
    Llama->>Llama: tokenize(prompt)
    Note over Llama: Converts String to List[int]
    
    loop Token Generation
        Llama->>Context: decode(LlamaBatch)
        Context->>Bindings: llama_decode()
        Bindings->>Native: [C Function Call]
        Native-->>Bindings: status
        
        Llama->>Sampler: sample(idx)
        Sampler->>Bindings: llama_sampler_sample()
        Bindings->>Native: [C Function Call]
        Native-->>Bindings: token_id (int)
        
        Llama->>Llama: detokenize([token_id])
        Note over Llama: Converts int to bytes/str
    end
    
    Llama-->>User: "jumps over the lazy dog"
```
Sources: [llama_cpp/llama.py:129-133](), [llama_cpp/llama.py:42-43](), [llama_cpp/_internals.py](), [llama_cpp/llama_cpp.py]()

## Core Components

### The Llama Class

The `Llama` class in [llama_cpp/llama.py:55-122]() serves as the primary user-facing interface. It initializes and manages the model lifecycle, exposing methods for text generation, chat completion, and embeddings. Recent versions have added `flash_attn` and `attention_type` support for non-causal embedding models.

**Key initialization parameters** (from [llama_cpp/llama.py:60-121]()):

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `model_path` | `str` | Path to GGUF model file | Required |
| `n_gpu_layers` | `int` | Number of layers to offload to GPU (-ngl) | `0` |
| `n_ctx` | `int` | Text context window size | `512` |
| `n_batch` | `int` | Maximum batch size for prompt processing | `512` |
| `chat_format` | `Optional[str]` | Chat template format (e.g., `"llama-2"`, `"chatml"`) | `None` |
| `flash_attn` | `bool` | Enable Flash Attention if supported | `False` |
| `verbose` | `bool` | Print diagnostic information to stderr | `True` |

Sources: [llama_cpp/llama.py:55-122](), [llama_cpp/llama.py:150-182](), [CHANGELOG.md:117-118]()

### Internal Wrappers

The internal wrapper classes in `llama_cpp/_internals.py` provide object-oriented interfaces to specific subsystems of `llama.cpp`. These wrappers handle the complexity of the C API memory management.

| Class | Wraps | Primary Responsibilities |
|-------|-------|-------------------------|
| `LlamaModel` | `llama_model*` | Model loading, metadata access, and LoRA management |
| `LlamaContext` | `llama_context*` | KV cache management and token evaluation (decoding) |
| `LlamaBatch` | `llama_batch` | Efficient batch preparation for multi-token processing |
| `LlamaSampler` | `llama_sampler*` | Managing the sampling chain (Temperature, Top-P, etc.) |

Sources: [llama_cpp/_internals.py](), [llama_cpp/llama.py:50]()

### C Bindings Layer

The file [llama_cpp/llama_cpp.py]() contains the complete `ctypes` binding to the `llama.cpp` C API. This includes:

- **Function declarations**: Python signatures matching C API (e.g., `llama_decode`, `llama_sampler_sample`).
- **Structure definitions**: `ctypes.Structure` subclasses mirroring C structs (e.g., `llama_context_params`).
- **Enum constants**: Integer constants for configuration (e.g., `LLAMA_SPLIT_MODE_LAYER`).

Sources: [llama_cpp/llama_cpp.py](), [llama_cpp/llama.py:42]()

## Package Structure

```mermaid
graph TB
    subgraph "llama_cpp package"
        Init["__init__.py<br/>Exports Llama class"]
        
        subgraph "Core modules"
            LlamaModule["llama.py<br/>High-level API"]
            Bindings["llama_cpp.py<br/>ctypes Bindings"]
            Internals["_internals.py<br/>C++ Wrappers"]
        end
        
        subgraph "Support modules"
            ChatFormat["llama_chat_format.py<br/>Chat Templates & Multimodal"]
            Grammar["llama_grammar.py<br/>GBNF Constraints"]
            Cache["llama_cache.py<br/>KV Caching"]
            Tokenizer["llama_tokenizer.py<br/>Tokenization"]
        end
    end
    
    Init --> LlamaModule
    Init --> Bindings
    LlamaModule --> Internals
    LlamaModule --> ChatFormat
    LlamaModule --> Grammar
    LlamaModule --> Cache
    LlamaModule --> Tokenizer
    Internals --> Bindings
```
Sources: [llama_cpp/__init__.py:1-4](), [llama_cpp/llama.py:33-43]()

## Entry Points

1. **Direct Python API**: Instantiating `Llama` in a script [llama_cpp/llama.py:128-133]().
2. **Web Server**: Running the FastAPI server for OpenAI-compatible REST access [README.md:23-27]().
3. **Low-Level API**: Importing `llama_cpp.llama_cpp` for direct access to the C library functions [llama_cpp/llama.py:42]().
4. **Multimodal Handlers**: Specialized handlers like `Gemma4ChatHandler` for vision and multi-task models [examples/colab/notebook.ipynb:51-61]().

Sources: [README.md:18-28](), [llama_cpp/llama.py:125-148](), [CHANGELOG.md:54-55]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/colab/notebook.ipynb](examples/colab/notebook.ipynb)

</details>



This page guides users through the installation of `llama-cpp-python`, covering standard pip installation, hardware acceleration backends, and platform-specific configurations. As this package provides Python bindings for the `llama.cpp` library, the installation process typically involves compiling native C++ code to match your hardware capabilities.

## Installation Overview

The installation process is managed by `scikit-build-core` [pyproject.toml:1-3](), which handles the bridge between Python's `pip` and the `CMake` build system used by the underlying `llama.cpp` vendor code [pyproject.toml:65-72]().

### Basic Installation

For a standard CPU-only installation on systems with a C compiler (gcc, clang, or Visual Studio) [README.md:33-39]():

```bash
pip install llama-cpp-python
```

This command triggers a local build of the `llama.cpp` shared libraries which are then installed alongside the Python package [README.md:41-47]().

### Pre-built Wheels

To avoid local compilation, pre-built wheels are available for common configurations via custom extra index URLs:

*   **CPU**: `https://abetlen.github.io/llama-cpp-python/whl/cpu` [README.md:51-58]()
*   **CUDA**: Support for versions 11.8 through 13.2 on Python 3.10+ [README.md:124-152]()
*   **Metal**: Support for MacOS 11.0+ [README.md:165-175]()
*   **ROCm/HIP**: Support for Linux (ROCm) and Windows (HIP Radeon) [README.md:188-202]()

For details, see [Basic Installation](#2.1).

## Hardware Acceleration

To leverage GPU or specialized CPU instructions, you must pass configuration flags to `CMake` during installation. This is done via the `CMAKE_ARGS` environment variable or the `-C` (`--config-settings`) flag in `pip` [README.md:60-66]().

### Acceleration Backends to Code Mapping

The following diagram maps hardware acceleration requirements to the specific `GGML` build flags and internal shared library targets defined in the build system.

```mermaid
graph TD
    subgraph "Hardware Backend"
        NVIDIA["NVIDIA GPU"]
        APPLE["Apple Silicon"]
        AMD["AMD GPU"]
        INTEL["Intel GPU/CPU"]
        GENERIC["Generic CPU"]
    end

    subgraph "Build Flags (CMAKE_ARGS)"
        D_CUDA["-DGGML_CUDA=on"]
        D_METAL["-DGGML_METAL=on"]
        D_HIP["-DGGML_HIP=on"]
        D_SYCL["-DGGML_SYCL=on"]
        D_BLAS["-DGGML_BLAS=ON"]
    end

    subgraph "Native Targets (llama.cpp)"
        T_CUDA["ggml-cuda"]
        T_METAL["ggml-metal"]
        T_HIP["ggml-hip"]
        T_SYCL["ggml-sycl"]
        T_BLAS["ggml-blas"]
    end

    NVIDIA --> D_CUDA --> T_CUDA
    APPLE --> D_METAL --> T_METAL
    AMD --> D_HIP --> T_HIP
    INTEL --> D_SYCL --> T_SYCL
    GENERIC --> D_BLAS --> T_BLAS
```

Sources: [README.md:101-217](), [docker/cuda_simple/Dockerfile:24](), [docker/openblas_simple/Dockerfile:15]()

For details on configuring these backends, see [Hardware Acceleration](#2.2).

## Building from Source

Developers or users requiring highly specific optimizations (e.g., `-DGGML_NATIVE=on`) should build from source. The repository utilizes `scikit-build-core` to manage the compilation of the `llama_cpp` package [pyproject.toml:65-66]().

### Development Environment Setup

The project defines several optional dependency groups in `pyproject.toml` [pyproject.toml:33-62]():
*   **server**: Requirements for the FastAPI-based OpenAI compatible server (`uvicorn`, `fastapi`, `pydantic-settings`) [pyproject.toml:34-41]().
*   **test**: Requirements for running the `pytest` suite [pyproject.toml:42-51]().
*   **dev**: Linting (`ruff`), deployment (`twine`), and documentation (`mkdocs`) tools [pyproject.toml:52-60]().

### Build System Flow

This diagram illustrates how the Python installation request flows into the native build system and identifies key configuration entities.

```mermaid
sequenceDiagram
    participant U as User/Developer
    participant P as "pip / pyproject.toml"
    participant S as "scikit-build-core"
    participant C as "CMake (Internal)"
    participant V as "vendor/llama.cpp"

    U->>P: pip install .[all]
    P->>S: Load build-backend [pyproject.toml:3]
    S->>C: Execute CMake configure [pyproject.toml:68-69]
    C->>V: Compile C++ source [README.md:47]
    V-->>C: Define 'llama' & 'ggml' targets
    C-->>S: Build shared libraries
    S-->>U: Install into llama_cpp/ package [pyproject.toml:66]
```

Sources: [pyproject.toml:1-3](), [pyproject.toml:65-72](), [README.md:41-47]()

For details, see [Building from Source](#2.3).

## Docker Deployment

Official Dockerfiles are provided for various environments, ensuring consistent setups for both CPU and GPU workloads.

*   **Simple/CPU**: Uses `python:3-slim-bookworm` and installs `libopenblas-dev` [docker/simple/Dockerfile:1-17]().
*   **CUDA**: Based on `nvidia/cuda` images, setting `GGML_CUDA=1` and `CMAKE_ARGS="-DGGML_CUDA=on"` [docker/cuda_simple/Dockerfile:1-24]().
*   **OpenBLAS**: Specialized image for optimized CPU inference [docker/openblas_simple/Dockerfile:1-15]().

For details, see [Docker Deployment](#2.4).

## Platform-Specific Considerations

*   **Windows**: Requires a C compiler like Visual Studio or MinGW [README.md:38](). Specific environment variable syntax is required for PowerShell (e.g., `$env:CMAKE_ARGS`) [README.md:75-79]().
*   **MacOS**: Requires Xcode command line tools [README.md:39](). Metal support is enabled via `GGML_METAL=on` [docs/install/macos.md:33]().
*   **Linux**: Requires `gcc` or `clang` and standard build tools like `ninja-build` [README.md:37](), [docker/simple/Dockerfile:12-16]().

Sources: [README.md:33-40](), [README.md:70-79](), [docs/install/macos.md:5-15]()

---

# Page: Basic Installation

# Basic Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/colab/notebook.ipynb](examples/colab/notebook.ipynb)
- [pyproject.toml](pyproject.toml)
- [tests/test_llama.py](tests/test_llama.py)

</details>



## Purpose and Scope

This page covers the standard installation process for `llama-cpp-python`, including prerequisites, basic `pip` installation, and pre-built wheel options. It focuses on getting the package installed and operational for typical usage scenarios.

For hardware acceleration setup (CUDA, Metal, OpenBLAS), see **2.2 Hardware Acceleration**. For custom builds and development setup, see **2.3 Building from Source**.

Sources: [README.md:31-60](), [pyproject.toml:1-30]()

---

## Prerequisites

The following requirements must be met before installing `llama-cpp-python`:

| Requirement | Details |
|-------------|---------|
| **Python Version** | Python 3.8 or higher [pyproject.toml:20-29]() |
| **C Compiler** | Platform-specific compiler for building native code [README.md:36-39]() |
| **CMake** | Version 3.21 or higher required for the build system [pyproject.toml:69]() |

### Platform-Specific Compiler Requirements

**Linux**
- `gcc` or `clang` compiler [README.md:37]()
- Standard build tools (`make`, `cmake`)

**Windows**
- Visual Studio (with C++ build tools) or MinGW [README.md:38]()

**macOS**
- Xcode Command Line Tools [README.md:39]()

Sources: [README.md:33-39](), [pyproject.toml:20-29](), [pyproject.toml:69]()

---

## Standard Installation

### Basic Installation Command

The simplest installation method builds `llama.cpp` from source during the `pip` install process:

```bash
pip install llama-cpp-python
```

This command performs the following operations:
1. Downloads the `llama-cpp-python` source distribution.
2. Invokes `scikit-build-core` as the build backend [pyproject.toml:1-3]().
3. Compiles the native `llama.cpp` library (located in `vendor/llama.cpp/`) using CMake [pyproject.toml:71]().
4. Installs Python bindings and the compiled shared library.

Sources: [README.md:41-47](), [pyproject.toml:1-3](), [pyproject.toml:71]()

### Installation Flow

The following diagram illustrates the data flow from the `pip` command to a functional Python environment, mapping CLI actions to the underlying build entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserCmd["'pip install llama-cpp-python'"]
    end

    subgraph "CodeEntitySpace"
        PyProject["pyproject.toml"]
        SBcore["scikit-build-core"]
        CMakeLists["CMakeLists.txt"]
        VendorSource["vendor/llama.cpp/"]
        Wheel["Python Wheel (.whl)"]
        SitePackages["site-packages/llama_cpp"]
    end

    UserCmd --> PyProject
    PyProject --> SBcore
    SBcore --> CMakeLists
    CMakeLists --> VendorSource
    VendorSource --> Wheel
    Wheel --> SitePackages
```

**Installation Flow: Mapping CLI commands to build system entities**

Sources: [pyproject.toml:1-3](), [pyproject.toml:65-71](), [README.md:41-47]()

### Verbose Installation

For troubleshooting build issues, enable verbose output to see the full CMake build log:

```bash
pip install llama-cpp-python --verbose
```

This displays compiler detection, build flags, and compilation progress [README.md:49]().

Sources: [README.md:49]()

---

## Pre-built Wheels

Pre-built wheels provide faster installation by including pre-compiled binaries, bypassing the need for a local C compiler for standard setups.

### CPU-Only Wheels

Install a pre-built wheel with basic CPU support:

```bash
pip install llama-cpp-python \
  --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
```

Sources: [README.md:51-58]()

### Hardware-Accelerated Wheels

Pre-built wheels are available for specific acceleration backends, provided the system meets Python and driver version requirements. 

| Backend | Python Versions | OS/Driver Requirements | Index URL Suffix |
|---------|----------------|------------------------|------------------|
| **CUDA 11.8 - 13.2** | 3.10, 3.11, 3.12 | NVIDIA GPU (CC 6.0+) [README.md:126-131]() | `whl/cu118` to `whl/cu132` |
| **Metal** | 3.10, 3.11, 3.12 | macOS 11.0+ [README.md:167-170]() | `whl/metal` |
| **ROCm / HIP** | - | Linux (ROCm 7.2) or Windows (Radeon) [README.md:190-202]() | `whl/rocm72` or `whl/hip-radeon` |

For example, to install a CUDA 12.1 wheel:
```bash
pip install llama-cpp-python \
  --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cu121
```

Sources: [README.md:124-153](), [README.md:165-176](), [README.md:188-204]()

---

## Package Structure and Dependencies

### Internal Component Mapping

The following diagram bridges the high-level package concepts to the specific files and external dependencies defined in the configuration.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserScript["Python User Script"]
    end

    subgraph "CodeEntitySpace"
        LlamaClass["Llama Class (llama_cpp/llama.py)"]
        LowLevel["ctypes Bindings (llama_cpp/_internals.py)"]
        SharedLib["Native Lib (libllama)"]
        NumpyDep["numpy >= 1.20.0"]
        TypingDep["typing-extensions >= 4.5.0"]
        DiskcacheDep["diskcache >= 5.6.1"]
        JinjaDep["jinja2 >= 2.11.3"]
    end

    UserScript --> LlamaClass
    LlamaClass --> LowLevel
    LowLevel --> SharedLib
    LlamaClass -.-> NumpyDep
    LlamaClass -.-> DiskcacheDep
    LlamaClass -.-> JinjaDep
    LlamaClass -.-> TypingDep
```

**Dependency Map: Relationship between core classes and project dependencies**

Sources: [pyproject.toml:14-19](), [pyproject.toml:66]()

### Core Dependencies

The following packages are automatically installed [pyproject.toml:14-19]():

*   `typing-extensions`: Cross-version type hint support.
*   `numpy`: Used for logit and embedding array handling.
*   `diskcache`: Powers the persistent prompt cache.
*   `jinja2`: Used for rendering chat templates.

### Optional Extras

Users can install additional feature sets using the following syntax [pyproject.toml:33-63]():

```bash
# Example: Install with server and test dependencies
pip install llama-cpp-python[server,test]
```

| Extra | Key Dependencies | Purpose |
|-------|------------------|---------|
| `[server]` | `fastapi`, `uvicorn`, `pydantic-settings` | OpenAI-compatible web server [pyproject.toml:34-41]() |
| `[test]` | `pytest`, `httpx`, `huggingface-hub` | Local testing suite [pyproject.toml:42-51]() |
| `[dev]` | `ruff`, `mkdocs`, `twine` | Development and documentation tools [pyproject.toml:52-60]() |
| `[all]` | Includes all above | Complete feature set [pyproject.toml:61-63]() |

Sources: [pyproject.toml:33-63]()

---

## Verification

### Basic Import and Version Check

Verify the installation and the metadata provider [pyproject.toml:73-75]() by checking the version:

```python
import llama_cpp

# Check the dynamic version string [tests/test_llama.py:19-20]
print(f"Version: {llama_cpp.__version__}")

# Check if the low-level C library is bound [tests/test_llama.py:27]
from llama_cpp import Llama
llm = Llama(model_path="path/to/model.gguf", vocab_only=True)
print("C library bound and model loaded successfully.")
```

### Environment Consistency

Ensure the Python environment matches the intended architecture, especially on macOS [README.md:39]():

```bash
# Check Python architecture
python3 -c "import platform; print(platform.machine(), platform.architecture())"
```

Sources: [pyproject.toml:73-75](), [tests/test_llama.py:19-27](), [README.md:39]()

---

# Page: Hardware Acceleration

# Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/colab/notebook.ipynb](examples/colab/notebook.ipynb)

</details>



This page explains the various hardware acceleration options available in `llama-cpp-python`, how to enable them during installation using `CMAKE_ARGS`, and how the build system integrates these backends. Hardware acceleration leverages specialized instruction sets (AVX, NEON) or processors (NVIDIA GPUs, Apple Silicon) to accelerate the tensor operations defined in the underlying `ggml` library.

## Hardware Acceleration Overview

`llama-cpp-python` supports multiple hardware acceleration backends through the `ggml` tensor library. Each option has specific hardware requirements and is enabled by passing specific definitions to the CMake build system.

```mermaid
flowchart TD
    subgraph "Hardware Acceleration Options"
        direction LR
        subgraph "CPU Optimizations"
            openblas["OpenBLAS"]
            blis["BLIS"]
        end
        
        subgraph "GPU Acceleration"
            cuda["CUDA - NVIDIA GPUs"]
            metal["Metal - Apple GPUs"]
            hip["HIP/ROCm - AMD GPUs"]
            vulkan["Vulkan - Cross-platform"]
            sycl["SYCL - Intel GPUs"]
            kompute["Kompute"]
        end
        
        subgraph "Other"
            rpc["RPC"]
        end
    end
```

Sources: [README.md:101-217](), [Makefile:33-56]()

## Hardware Acceleration Architecture

The following diagram shows how hardware acceleration integrates with the `llama-cpp-python` architecture. The Python layer communicates via `ctypes` to the native `libllama` and `libggml` shared libraries. Depending on the build configuration, `libggml` links against specialized backend modules.

```mermaid
graph TD
    subgraph "Python Layer"
        py_app["Python Application"]
        llama_class["Llama Class [llama_cpp/llama.py]"]
        server["Server [llama_cpp/server/app.py]"]
    end
    
    subgraph "C/C++ Binding Layer"
        llama_cpp_py["llama_cpp.py [llama_cpp/llama_cpp.py]\n(ctypes bindings)"]
    end
    
    subgraph "Native Libraries"
        libllama["libllama.so/dll/dylib"]
        libggml["libggml.so/dll/dylib"]
    end
    
    subgraph "Hardware Acceleration Modules"
        ggml_base["ggml-base"]
        ggml_cpu["ggml-cpu"]
        ggml_blas["ggml-blas\n(OpenBLAS/BLIS)"]
        ggml_cuda["ggml-cuda\n(NVIDIA GPUs)"]
        ggml_metal["ggml-metal\n(Apple GPUs)"]
        ggml_hip["ggml-hip\n(AMD GPUs)"]
        ggml_vulkan["ggml-vulkan\n(Cross-platform)"]
        ggml_sycl["ggml-sycl\n(Intel GPUs)"]
    end
    
    py_app --> llama_class
    py_app --> server
    server --> llama_class
    llama_class --> llama_cpp_py
    llama_cpp_py --> libllama
    libllama --> libggml
    
    libggml --> ggml_base
    ggml_base --> ggml_cpu
    ggml_base --> ggml_blas
    ggml_base --> ggml_cuda
    ggml_base --> ggml_metal
    ggml_base --> ggml_hip
    ggml_base --> ggml_vulkan
    ggml_base --> ggml_sycl
```

Sources: [CMakeLists.txt:142-158](), [llama_cpp/llama_cpp.py:1-50]()

## Installation Configuration

To enable hardware acceleration, you must specify build parameters during installation. These are passed to `scikit-build-core` via the `CMAKE_ARGS` environment variable or the `-C cmake.args` CLI flag.

### Using Environment Variables

```bash
# Linux and Mac (OpenBLAS example)
CMAKE_ARGS="-DGGML_BLAS=ON -DGGML_BLAS_VENDOR=OpenBLAS" pip install llama-cpp-python

# Windows (PowerShell)
$env:CMAKE_ARGS = "-DGGML_BLAS=ON -DGGML_BLAS_VENDOR=OpenBLAS"
pip install llama-cpp-python
```

### Using CLI Arguments

```bash
pip install llama-cpp-python -C cmake.args="-DGGML_BLAS=ON;-DGGML_BLAS_VENDOR=OpenBLAS"
```

Sources: [README.md:60-99]()

## Build Process with Hardware Acceleration

The build system uses `CMakeLists.txt` to detect the environment and apply the requested acceleration flags. It uses the `llama_cpp_python_install_target` function to ensure libraries are placed correctly for `ctypes` to find them.

```mermaid
flowchart TD
    start["pip install llama-cpp-python"] --> check{"CMAKE_ARGS\nspecified?"}
    
    check -- "No" --> default["Build with default\nCPU-only settings"]
    check -- "Yes" --> custom["Build with custom\nhardware acceleration"]
    
    custom --> cmake["CMake configures build\nwith acceleration flags"]
    default --> cmake_default["CMake configures build\nwith default settings"]
    
    cmake --> build_cpp["Compile llama.cpp\nwith acceleration support"]
    
    build_cpp --> install_target["llama_cpp_python_install_target()"]
    install_target --> lib_dest["Install to llama_cpp/lib/"]
    
    lib_dest --> end["Ready for use with\nhardware acceleration"]
```

Sources: [CMakeLists.txt:8-54](), [CMakeLists.txt:56-100]()

## Supported Backends

### CUDA (NVIDIA GPUs)
Leverages NVIDIA GPUs for high-performance inference.

*   **Build Command**: `CMAKE_ARGS="-DGGML_CUDA=on" pip install llama-cpp-python`
*   **Pre-built Wheels**: Available for CUDA 11.8 through 13.2 on Python 3.10-3.12.
    *   Example: `pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cu121`

Sources: [README.md:116-154](), [Makefile:33-34]()

### Metal (Apple Silicon)
Optimized for Apple M-series chips. The build system automatically enables Metal on Apple platforms unless explicitly disabled.

*   **Build Command**: `CMAKE_ARGS="-DGGML_METAL=on" pip install llama-cpp-python`
*   **Automatic Logic**: `CMakeLists.txt` sets `GGML_METAL="ON"` and `GGML_METAL_EMBED_LIBRARY="ON"` when `APPLE` is detected.

Sources: [README.md:156-177](), [CMakeLists.txt:103-131](), [Makefile:42-43]()

### OpenBLAS / BLIS (CPU)
Accelerates linear algebra operations on the CPU.

*   **OpenBLAS**: `CMAKE_ARGS="-DGGML_BLAS=ON -DGGML_BLAS_VENDOR=OpenBLAS" pip install llama-cpp-python`
*   **BLIS**: `CMAKE_ARGS="-DGGML_BLAS=on -DGGML_BLAS_VENDOR=FLAME" pip install llama-cpp-python`

Sources: [README.md:105-113](), [Makefile:36-40]()

### Other Backends
| Backend | Hardware | CMAKE_ARGS |
| :--- | :--- | :--- |
| **HIP (ROCm)** | AMD GPUs | `-DGGML_HIP=on` |
| **Vulkan** | Cross-platform GPU | `-DGGML_VULKAN=on` |
| **SYCL** | Intel GPUs | `-DGGML_SYCL=on` |
| **RPC** | Remote Inference | `-DGGML_RPC=on` |

Sources: [README.md:179-217](), [Makefile:45-55]()

## Multimodal Acceleration (llava)

The project includes support for multimodal models via the `llava` shared library.

*   **Build Logic**: Controlled by the `LLAVA_BUILD` option (default `ON`).
*   **Implementation**: `llava_shared` is compiled and installed into `llama_cpp/lib/`.
*   **GPU Support**: If `LLAMA_CUDA` or `LLAMA_METAL` is detected, the build system adds corresponding compile definitions to the `llava` target.

Sources: [CMakeLists.txt:6](), [CMakeLists.txt:180-213]()

## Performance and Troubleshooting

### Apple Silicon Architecture Mismatch
If building for Intel on an Apple Silicon Mac, or vice versa, specify the architecture in CMake:
```bash
CMAKE_ARGS="-DCMAKE_OSX_ARCHITECTURES=arm64 -DGGML_METAL=on" pip install llama-cpp-python
```
Sources: [CMakeLists.txt:112-126]()

### Windows CUDA DLL Handling
On Windows, the build system includes a workaround to ensure `TARGET_RUNTIME_DLLS` for `llama` and `ggml` are installed alongside the Python package to avoid missing dependency errors at runtime.

Sources: [CMakeLists.txt:161-178]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)

</details>



## Purpose and Scope

This page documents the complete build process for developers who need custom configurations, want to contribute to the codebase, or require builds that differ from pre-built PyPI wheels. Building from source grants full control over compilation flags, backend acceleration selection, and debugging symbols. 

For standard package installation, refer to **2.1 Basic Installation**. For hardware acceleration setup via environment flags, see **2.2 Hardware Acceleration**. For architectural details of the build system itself, see **9 Build System**.

Sources: [CONTRIBUTING.md:1-40](), [CMakeLists.txt:1-6]()

---

## Prerequisites

Building `llama-cpp-python` from source requires standard C/C++ compilation tools, CMake, and Git for submodule management [CONTRIBUTING.md:30]().

**Required Tools and Versions:**

| Tool | Linux | Windows | MacOS |
|------|-------|---------|-------|
| Python | 3.8+ [CONTRIBUTING.md:30]() | 3.8+ [CONTRIBUTING.md:30]() | 3.8+ [CONTRIBUTING.md:30]() |
| C/C++ Compiler | `gcc` / `g++` | Visual Studio / MinGW | Xcode Command Line Tools [CONTRIBUTING.md:30]() |
| CMake | 3.21+ [CONTRIBUTING.md:30]() | 3.21+ [CONTRIBUTING.md:30]() | 3.21+ [CONTRIBUTING.md:30]() |
| Git | Required [CONTRIBUTING.md:30]() | Required [CONTRIBUTING.md:30]() | Required [CONTRIBUTING.md:30]() |

Sources: [CONTRIBUTING.md:28-40]()

---

## Repository Structure and Cloning

The repository embeds upstream `llama.cpp` as a Git submodule located at `vendor/llama.cpp` [.gitmodules:1-3](). 

### Cloning with Submodules

To clone the repository with all native dependencies initialized, run:

```bash
git clone --recurse-submodules https://github.com/abetlen/llama-cpp-python.git
cd llama-cpp-python
```

If the repository was cloned without submodules, initialize them manually using the `Makefile` or Git command line:

```bash
git submodule update --init --recursive
```

Sources: [.gitmodules:1-3](), [Makefile:1-4](), [CONTRIBUTING.md:34]()

### Code Entity Mapping Diagram

The following diagram bridges natural language components to the actual code entities and files involved in building from source:

```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Python Build Configuration"]
        B["Native Build Instructions"]
        C["Convenience Build Targets"]
        D["Upstream C++ Engine"]
    end

    subgraph "Code Entity Space"
        E["pyproject.toml"]
        F["CMakeLists.txt"]
        G["Makefile"]
        H["vendor/llama.cpp"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
*Figure 1: Mapping build concepts to repository code entities.*

Sources: [.gitmodules:1-3](), [CMakeLists.txt:1-6](), [Makefile:1-10]()

---

## Build Process Overview

The build pipeline bridges Python's `scikit-build-core` infrastructure with native CMake compilation targeting the vendored C++ codebase [CMakeLists.txt:1-140]().

```mermaid
graph LR
    A["pip install -e ." -->|Invokes| B["scikit-build-core"]
    B -->|Reads| C["pyproject.toml"]
    C -->|Triggers| D["CMakeLists.txt"]
    D -->|Executes| E["add_subdirectory(vendor/llama.cpp)"]
    E -->|Compiles| F["llama_cpp_python_install_target"]
    F -->|Copies Binaries| G["llama_cpp/lib/"]
```
*Figure 2: Execution flow of the native build process.*

Sources: [CMakeLists.txt:1-54](), [CMakeLists.txt:134-142](), [Makefile:12-13]()

---

## Basic Build from Source

### Local Development Setup

From a fresh checkout, set up a virtual environment and perform an editable installation:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
make deps
make build
```

The `make build` target invokes an editable pip installation with verbose logging [Makefile:12-13]().

Sources: [CONTRIBUTING.md:31-40](), [Makefile:8-13]()

### Build Artifacts and Target Binaries

The native compilation produces shared libraries that are copied into `llama_cpp/lib/` [CMakeLists.txt:20-28]():

| Target Name | Description | Source Reference |
|-------------|-------------|------------------|
| `llama` | Core `llama.cpp` library | [CMakeLists.txt:137-142]() |
| `ggml` | GGML tensor runtime | [CMakeLists.txt:143]() |
| `ggml-cuda` | NVIDIA CUDA backend | [CMakeLists.txt:151]() |
| `ggml-metal` | Apple Metal backend | [CMakeLists.txt:154]() |
| `ggml-blas` | OpenBLAS backend | [CMakeLists.txt:148]() |

Sources: [CMakeLists.txt:137-158]()

---

## Build Configuration Options

### Acceleration Backends via `CMAKE_ARGS`

Hardware acceleration is configured by passing CMake flags through the `CMAKE_ARGS` environment variable [Makefile:33-56]().

```bash
# NVIDIA CUDA
CMAKE_ARGS="-DGGML_CUDA=on" python3 -m pip install --verbose -e .

# Apple Metal
CMAKE_ARGS="-DGGML_METAL=on" python3 -m pip install --verbose -e .

# OpenBLAS
CMAKE_ARGS="-DGGML_BLAS=ON -DGGML_BLAS_VENDOR=OpenBLAS" python3 -m pip install --verbose -e .
```

Alternatively, use shortcuts defined in the `Makefile` [Makefile:33-55]():

- `make build.cuda` [Makefile:33-35]()
- `make build.metal` [Makefile:42-44]()
- `make build.openblas` [Makefile:36-38]()
- `make build.vulkan` [Makefile:45-47]()
- `make build.sycl` [Makefile:51-53]()
- `make build.rpc` [Makefile:54-56]()

Sources: [Makefile:33-56]()

---

## Advanced Build Configurations

### Debug Builds and Sanitizers

Developers can compile with debug symbols or memory sanitizers using dedicated `Makefile` recipes [Makefile:15-32]().

```bash
# Build with debug symbols and no optimization
make build.debug

# Build with AddressSanitizer enabled
make build.debug.extra
```

These targets configure `CMAKE_BUILD_TYPE=Debug` along with explicit compiler flags `-ggdb -O0` and `-fsanitize=address` [Makefile:15-32]().

Sources: [Makefile:15-32]()

---

## Platform-Specific Build Notes

### MacOS and Metal Support

On Apple platforms, CMake automatically queries the host architecture via `uname -m` if `CMAKE_OSX_ARCHITECTURES` is unset [CMakeLists.txt:103-116](). For Intel architectures (`x86_64`), vector instructions (`AVX`, `AVX2`, `FMA`, `F16C`) are explicitly disabled [CMakeLists.txt:120-126](). For Apple Silicon, Metal and library embedding are enabled by default [CMakeLists.txt:129-130]().

Sources: [CMakeLists.txt:103-131]()

### Windows and DLL Management

On Windows platforms, the build script handles runtime dependencies by copying required DLLs using target runtime properties via `CMAKE_CURRENT_SOURCE_DIR` and `SKBUILD_PLATLIB_DIR` [CMakeLists.txt:161-178](), ensuring symbol export for the `llama` target [CMakeLists.txt:136-140]().

Sources: [CMakeLists.txt:136-140](), [CMakeLists.txt:161-178]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-docker.yaml](.github/workflows/build-docker.yaml)
- [docker/cuda_simple/Dockerfile](docker/cuda_simple/Dockerfile)
- [docker/open_llama/Dockerfile](docker/open_llama/Dockerfile)
- [docker/open_llama/build.sh](docker/open_llama/build.sh)
- [docker/open_llama/hug_model.py](docker/open_llama/hug_model.py)
- [docker/open_llama/start.sh](docker/open_llama/start.sh)
- [docker/open_llama/start_server.sh](docker/open_llama/start_server.sh)
- [docker/openblas_simple/Dockerfile](docker/openblas_simple/Dockerfile)
- [docker/simple/Dockerfile](docker/simple/Dockerfile)
- [docs/install/macos.md](docs/install/macos.md)

</details>



`llama-cpp-python` provides several Docker configurations to facilitate deployment across different hardware environments. These images package the Python bindings, the `llama-cpp-python` server component, and the necessary native dependencies (like OpenBLAS or CUDA) into a reproducible containerized environment.

### Available Image Variants

The repository maintains multiple Dockerfile strategies depending on whether the model is bundled within the image or mounted at runtime, and which hardware acceleration backend is required.

| Variant | Purpose | Backend | Source |
|:---|:---|:---|:---|
| **Simple (Generic)** | Multi-platform (amd64/arm64) base image | Configurable via `CMAKE_ARGS` | [docker/simple/Dockerfile:1-40]() |
| **OpenBLAS Simple** | CPU-only optimized execution | OpenBLAS | [docker/openblas_simple/Dockerfile:1-18]() |
| **CUDA Simple** | NVIDIA GPU acceleration | CUDA (CuBLAS) | [docker/cuda_simple/Dockerfile:1-27]() |
| **Open-Llama-in-a-box** | Pre-bundled model deployment | OpenBLAS or CUDA | [docker/open_llama/Dockerfile:1-53]() |

### Core Docker Implementation Flow

The Docker build process typically follows a standard sequence: installing system-level build tools, configuring environment variables for `llama.cpp` compilation, and installing the Python package with specific `CMAKE_ARGS`.

#### Docker Build and Runtime Data Flow

"Natural Language Space" to "Code Entity Space" mapping:

```mermaid
graph TD
    subgraph "Host System"
        A["Model File (.gguf)"] -- "Volume Mount" --> B["/var/model/"]
        C["Environment Variables"] -- "ENV" --> D["llama-cpp-python Server"]
    end

    subgraph "Docker Container"
        D --> E["python3 -m llama_cpp.server"]
        E --> F["Llama Class (High-Level API)"]
        F --> G["ctypes Bindings"]
        G --> H["libllama.so / libggml.so"]
    end

    subgraph "Build Phase"
        I["CMAKE_ARGS"] -- "defines" --> J["Native Compilation"]
        J --> H
    end
```
Sources: [docker/simple/Dockerfile:30-40](), [docker/cuda_simple/Dockerfile:24-27]()

### CPU-Only Deployment (OpenBLAS)

For environments without GPU access, the OpenBLAS variant provides optimized CPU execution. The build utilizes `libopenblas-dev` and instructs the compiler to enable BLAS support [docker/openblas_simple/Dockerfile:9-15]().

**Key Configuration:**
- **System Dependencies:** `libopenblas-dev`, `ninja-build`, `build-essential`, `pkg-config` [docker/openblas_simple/Dockerfile:9-11]()
- **Compilation Flag:** `-DGGML_BLAS=ON -DGGML_BLAS_VENDOR=OpenBLAS` [docker/openblas_simple/Dockerfile:15]()

**Usage Example:**
```bash
docker build -t openblas_simple ./docker/openblas_simple
docker run -e MODEL=/var/model/model.gguf -v /path/to/models:/var/model openblas_simple
```
Sources: [docker/openblas_simple/Dockerfile:1-18]()

### GPU-Accelerated Deployment (CUDA)

The CUDA variant uses the `nvidia/cuda` base image and requires the NVIDIA Container Toolkit on the host [docker/cuda_simple/Dockerfile:1-2]().

**Key Configuration:**
- **Base Image:** `nvidia/cuda:${CUDA_IMAGE}` (defaults to `12.5.0-devel-ubuntu22.04`) [docker/cuda_simple/Dockerfile:1-2]()
- **Build Variables:** `CUDA_DOCKER_ARCH=all` and `GGML_CUDA=1` [docker/cuda_simple/Dockerfile:17-18]()
- **Compilation Flag:** `-DGGML_CUDA=on` [docker/cuda_simple/Dockerfile:24]()

**Deployment Logic:**
The container entrypoint defaults to running the `python3 -m llama_cpp.server` module [docker/cuda_simple/Dockerfile:27](). Users must pass `--gpus all` to the Docker runtime to expose the hardware.

Sources: [docker/cuda_simple/Dockerfile:1-27]()

### Bundled Model Variants ("In-a-box")

The `open_llama` variant demonstrates how to create a "portable" model container where the model weights are baked into the image layers.

```mermaid
graph LR
    subgraph "Image Layers"
        Base["python:3-slim-bookworm"]
        Deps["Build Tools & BLAS/CUDA"]
        Pkg["llama-cpp-python"]
        Weights["/app/model.bin (COPY)"]
    end
    
    Weights --> Start["start_server.sh"]
    Start --> Server["python3 -B -m llama_cpp.server --model /app/model.bin"]
```

**Implementation Details:**
- **Conditional Build:** The `Dockerfile` uses shell logic within `RUN` to detect if the base image is CPU-based or CUDA-based, applying the correct `CMAKE_ARGS` dynamically [docker/open_llama/Dockerfile:22-30]().
- **Model Inclusion:** The model is expected at the build context root as `model.bin` and is copied to `/app/model.bin` [docker/open_llama/Dockerfile:40]().
- **Runtime Script:** Executed via `/app/start_server.sh` which sets `ulimit -l unlimited` for memory locking (`mlock`) support before invoking `python3 -B -m llama_cpp.server` [docker/open_llama/start_server.sh:1-11]().

Sources: [docker/open_llama/Dockerfile:1-53](), [docker/open_llama/start_server.sh:1-11]()

### CI/CD and Image Distribution

Official images are built and pushed to the GitHub Container Registry (`ghcr.io`) via GitHub Actions [release workflow:.github/workflows/build-docker.yaml:1-60]().

**Build Workflow (`build-docker.yaml`):**
- **Platforms:** Supports `linux/amd64` and `linux/arm64` via QEMU and Buildx [.github/workflows/build-docker.yaml:28-49]().
- **Context:** Uses `docker/simple/Dockerfile` as the primary distribution image [.github/workflows/build-docker.yaml:45-46]().
- **Tags:** Images are tagged with both `:latest` and the specific git tag or branch name [.github/workflows/build-docker.yaml:19-26,50-52]().

Sources: [.github/workflows/build-docker.yaml:1-59]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/colab/notebook.ipynb](examples/colab/notebook.ipynb)

</details>



This page provides a high-level introduction to getting started with `llama-cpp-python`, covering basic usage patterns, model loading strategies, and a tour of available examples. 

**Scope**: This is a parent page offering a broad overview. For concrete code snippets, see [Quick Start Examples](#3.1). For advanced configurations when fetching models, see [Model Loading](#3.2). For practical demonstrations, see [Example Scripts and Notebooks](#3.3).

---

## Core Architecture and Flow

The high-level Python API revolves around the `Llama` class defined in `llama_cpp/llama.py`, which manages model states, contexts, and sampling mechanisms under the hood.

Title: "Llama Class High-Level Architecture"
```mermaid
graph TB
    User["User Code"]
    Llama["LlamaClass<br/>(llama_cpp/llama.py)"]
    
    subgraph "Core Methods"
        Init["__init__()<br/>Load model"]
        Call["__call__()<br/>Simple completion"]
        Completion["create_completion()<br/>Text generation"]
        Chat["create_chat_completion()<br/>Conversation"]
    end
    
    subgraph "Internal Components"
        Model["LlamaModel<br/>Model weights"]
        Context["LlamaContext<br/>KV cache & context"]
        Sampler["LlamaSampler<br/>Token selection"]
    end
    
    User --> Llama
    Llama --> Init
    Llama --> Call
    Llama --> Completion
    Llama --> Chat
    
    Init --> Model
    Init --> Context
    Call --> Sampler
    Completion --> Sampler
```
Sources: [llama_cpp/llama.py:55-148](), [README.md:15-28]()

---

## User Tasks and Code Entities

To bridge high-level user workflows with concrete implementation details, common text generation and model loading tasks map directly onto specific class methods within the codebase.

Title: "Mapping User Tasks to Code Entities"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TaskLoad["Load Model From HuggingFace"]
        TaskText["Generate Text Completion"]
        TaskChat["Run Multi-turn Chat"]
    end

    subgraph "CodeEntitySpace"
        LoadFunc["Llama.from_pretrained()<br/>llama_cpp/llama.py"]
        CallFunc["Llama.__call__()<br/>llama_cpp/llama.py"]
        ChatFunc["Llama.create_chat_completion()<br/>llama_cpp/llama.py"]
    end

    TaskLoad --> LoadFunc
    TaskText --> CallFunc
    TaskChat --> ChatFunc
```
Sources: [llama_cpp/llama.py:60-147](), [examples/colab/notebook.ipynb:63-71]()

---

## Quick Start Examples

To begin generating text or running interactive sessions, users instantiate the `Llama` class and invoke it either directly via `__call__()` or through `create_completion()` and `create_chat_completion()`. These methods handle prompt tokenization, token evaluation through the context, sampling, and detokenization [llama_cpp/llama.py:125-148]().

For simple usage patterns, standard prompts, streaming responses, and chat completions, see [Quick Start Examples](#3.1).

Sources: [llama_cpp/llama.py:125-148](), [README.md:15-28]()

---

## Model Loading

Models can be loaded from local GGUF files or fetched directly from the HuggingFace Hub using `Llama.from_pretrained()` [examples/colab/notebook.ipynb:63-71](). Configuration flags allow users to control hardware offloading via `n_gpu_layers`, context window lengths via `n_ctx`, memory mapping via `use_mmap`, and multimodal attachments [llama_cpp/llama.py:60-122]().

For comprehensive details on loading parameters, local file paths, HuggingFace integration, and environment settings, see [Model Loading](#3.2).

Sources: [llama_cpp/llama.py:60-122](), [examples/colab/notebook.ipynb:53-71]()

---

## Example Scripts and Notebooks

The repository provides a rich set of reference examples inside the `examples/` directory [examples/colab/notebook.ipynb:1-131](). These include Google Colab notebooks (such as multimodal chat demos), high-level API scripts, low-level API demos, integration templates for tools like LangChain and LlamaIndex, Gradio web UIs, and server configurations [README.md:20-28]().

For a guided tour of the examples directory and integration patterns, see [Example Scripts and Notebooks](#3.3).

Sources: [README.md:20-28](), [examples/colab/notebook.ipynb:1-131]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/colab/notebook.ipynb](examples/colab/notebook.ipynb)
- [examples/high_level_api/high_level_api_embedding.py](examples/high_level_api/high_level_api_embedding.py)
- [examples/high_level_api/high_level_api_inference.py](examples/high_level_api/high_level_api_inference.py)
- [examples/high_level_api/high_level_api_streaming.py](examples/high_level_api/high_level_api_streaming.py)
- [examples/high_level_api/langchain_custom_llm.py](examples/high_level_api/langchain_custom_llm.py)

</details>



This page provides simple, practical examples to get you started with `llama-cpp-python`. These examples demonstrate the most common use cases: loading models from local files or HuggingFace, generating text completions, streaming results, and creating embeddings.

## Basic Text Completion

The simplest way to use `llama-cpp-python` is to instantiate the `Llama` class and call it with a prompt string [README.md:19-20](). The library provides a high-level Python API for text completion that is OpenAI-compatible in structure [README.md:19-20]().

### Using the Callable Interface

```python
from llama_cpp import Llama

# Load the model
llm = Llama(model_path="./models/7B/llama-model.gguf")

# Generate text by calling the model directly
output = llm(
    "Question: What are the names of the planets in the solar system? Answer: ",
    max_tokens=48,
    stop=["Q:", "\n"],
    echo=True
)

print(output)
```

**Sources:** [examples/high_level_api/high_level_api_inference.py:4-17](), [README.md:18-20]()

### Response Format

The response is returned as a dictionary following the OpenAI completion schema [examples/high_level_api/high_level_api_inference.py:19-19]():

```json
{
  "id": "cmpl-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "object": "text_completion",
  "created": 1679561337,
  "model": "./models/7B/llama-model.gguf",
  "choices": [
    {
      "text": "Question: What are the names of the planets in the solar system? Answer: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, and Neptune.",
      "index": 0,
      "logprobs": null,
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 14,
    "completion_tokens": 28,
    "total_tokens": 42
  }
}
```

### Natural Language to Code Entity Space: Completion Bridge

```mermaid
graph TD
    UserQuery["User Natural Language Prompt"] --> LlamaCall["Llama.__call__()"]
    LlamaCall --> TokenizeCode["Llama.tokenize()"]
    TokenizeCode --> EvalCode["Llama.eval()"]
    EvalCode --> SampleCode["LlamaSampler"]
    SampleCode --> ResultDict["OpenAI-Compatible Completion Dict"]

    subgraph "Natural Language Space"
        UserQuery
        ResultDict
    end

    subgraph "Code Entity Space"
        LlamaCall
        TokenizeCode
        EvalCode
        SampleCode
    end
```

**Diagram: Bridging natural language prompts to code execution paths in the Llama class.**

**Sources:** [examples/high_level_api/high_level_api_inference.py:10-17](), [README.md:18-20]()

## Chat Completion and Model Pulling

You can load models directly from the HuggingFace Hub using `from_pretrained` and use the `create_chat_completion` method for structured dialogue [examples/hf_pull/main.py:5-15](), [examples/colab/notebook.ipynb:63-91]().

```python
import llama_cpp

# Load model directly from HuggingFace Hub
llm = llama_cpp.Llama.from_pretrained(
    repo_id="lmstudio-community/Qwen3.5-0.8B-GGUF",
    filename="*Q8_0.gguf",
    verbose=False
)

# Chat completion
response = llm.create_chat_completion(
    messages=[{"role": "user", "content": "What is the capital of France?"}]
)
print(response["choices"][0]["message"]["content"])
```

**Sources:** [examples/colab/notebook.ipynb:63-91](), [README.md:18-20]()

## Streaming Completions

For long generations, you can stream tokens as they are produced by setting `stream=True`. This returns an iterator of completion chunks [examples/high_level_api/high_level_api_streaming.py:12-17]().

```python
from llama_cpp import Llama

llm = Llama(model_path="./models/7B/llama-model.gguf")

stream = llm(
    "Question: What are the names of the planets in the solar system? Answer: ",
    max_tokens=48,
    stop=["Q:", "\n"],
    stream=True,
)

for output in stream:
    print(output["choices"][0]["text"], end="", flush=True)
```

**Sources:** [examples/high_level_api/high_level_api_streaming.py:4-20](), [README.md:18-20]()

### Streaming Data Flow

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant Llama as "Llama Class"
    participant GGML as "llama.cpp (C API)"
    
    App->>Llama: "create_completion(prompt, stream=True)"
    Llama->>GGML: "llama_decode()"
    
    loop Token Generation
        GGML-->>Llama: "next_token_id"
        Llama->>Llama: "_token_to_piece()"
        Llama-->>App: "yield chunk (JSON)"
    end
    
    Note over App, GGML: Stream ends on stop sequence or max_tokens
```

**Diagram: Streaming token generation flow from Python to the underlying C++ library.**

**Sources:** [examples/high_level_api/high_level_api_streaming.py:12-20](), [README.md:18-20]()

## Generating Embeddings

To generate embeddings, initialize the `Llama` class with `embedding=True` [examples/high_level_api/high_level_api_embedding.py:9-11](). This allows the model to process the prompt and return a vector representation [examples/high_level_api/high_level_api_embedding.py:9-11]().

```python
from llama_cpp import Llama

# Load model in embedding mode
llm = Llama(model_path="./models/7B/ggml-model.bin", embedding=True)

# Create embedding for a string
embedding = llm.create_embedding("Hello world!")
print(embedding)
```

**Sources:** [examples/high_level_api/high_level_api_embedding.py:3-11]()

### Embedding Pipeline

```mermaid
graph LR
    Input["Input Text"] --> LlamaObj["Llama(model_path, embedding=True)"]
    LlamaObj --> Tokenize["Llama.tokenize()"]
    Tokenize --> Eval["Llama.eval()"]
    Eval --> GetEmb["Llama.embeddings()"]
    GetEmb --> Output["Vector Array"]

    subgraph "llama_cpp High-Level API"
    LlamaObj
    Tokenize
    Eval
    GetEmb
    end
```

**Diagram: Pipeline for converting text to semantic embeddings using the Llama class.**

**Sources:** [examples/high_level_api/high_level_api_embedding.py:9-11]()

## Multimodal Capabilities

`llama-cpp-python` supports multimodal models (e.g., vision) using specialized chat handlers [examples/colab/notebook.ipynb:57-71]().

```python
from llama_cpp import Llama
from llama_cpp.llama_chat_format import Gemma4ChatHandler

chat_handler = Gemma4ChatHandler.from_pretrained(
    repo_id="ggml-org/gemma-4-12B-it-GGUF",
    filename="mmproj-gemma-4-12B-it-Q8_0.gguf"
)

llm = Llama.from_pretrained(
    repo_id="ggml-org/gemma-4-12B-it-GGUF",
    filename="gemma-4-12B-it-Q4_K_M.gguf",
    chat_handler=chat_handler,
    n_gpu_layers=-1 # Use GPU
)

response = llm.create_chat_completion(
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Describe this image."},
            {"type": "image_url", "image_url": {"url": "https://example.com/image.jpg"}}
        ]
    }]
)
```

**Sources:** [examples/colab/notebook.ipynb:50-127]()

## Integration with LangChain

`llama-cpp-python` is compatible with LangChain [README.md:21-22](). You can wrap the `Llama` class in a custom `LLM` provider [examples/high_level_api/langchain_custom_llm.py:9-30]().

```python
from llama_cpp import Llama
from langchain.llms.base import LLM
from typing import Optional, List, Any

class LlamaLLM(LLM):
    model_path: str
    llm: Llama

    def __init__(self, model_path: str, **kwargs: Any):
        llm = Llama(model_path=model_path)
        super().__init__(model_path=model_path, llm=llm, **kwargs)

    def _call(self, prompt: str, stop: Optional[List[str]] = None) -> str:
        response = self.llm(prompt, stop=stop or [])
        return response["choices"][0]["text"]

    @property
    def _llm_type(self) -> str:
        return "llama-cpp-python"
```

**Sources:** [examples/high_level_api/langchain_custom_llm.py:4-42](), [README.md:21-22]()

### Natural Language to Code Entity Space: LangChain Integration Bridge

```mermaid
graph TD
    LangChainPrompt["LangChain PromptTemplate"] --> LlamaLLMCall["LlamaLLM._call()"]
    LlamaLLMCall --> LlamaInstance["Llama.__call__()"]
    LlamaInstance --> CppBackend["llama.cpp C Backend"]
    CppBackend --> TextOutput["Generated Text String"]

    subgraph "Natural Language Space"
        LangChainPrompt
        TextOutput
    end

    subgraph "Code Entity Space"
        LlamaLLMCall
        LlamaInstance
        CppBackend
    end
```

**Diagram: Bridging LangChain prompts to the underlying Llama implementation.**

**Sources:** [examples/high_level_api/langchain_custom_llm.py:9-25]()

## Hardware Acceleration

To speed up inference, you can offload layers to the GPU during initialization. This requires that the package was installed with the appropriate `CMAKE_ARGS` [README.md:62-65]().

| Backend | Installation Command | Llama Parameter |
| :--- | :--- | :--- |
| **CUDA** | `CMAKE_ARGS="-DGGML_CUDA=on" pip install llama-cpp-python` | `n_gpu_layers=N` |
| **Metal** | `CMAKE_ARGS="-DGGML_METAL=on" pip install llama-cpp-python` | `n_gpu_layers=-1` |
| **OpenBLAS** | `CMAKE_ARGS="-DGGML_BLAS=ON -DGGML_BLAS_VENDOR=OpenBLAS" pip install llama-cpp-python` | N/A (CPU) |

**Sources:** [README.md:60-173](), [examples/colab/notebook.ipynb:67-67]()

## Running the OpenAI Compatible Server

The package includes a FastAPI-based server that mimics the OpenAI API [README.md:23-27]().

```bash
# Install server dependencies
pip install 'llama-cpp-python[server]'

# Start the server
python -m llama_cpp.server --model models/7B/llama-model.gguf
```

**Sources:** [README.md:23-27]()

---

# Page: Model Loading

# Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gradio_chat/local.py](examples/gradio_chat/local.py)
- [examples/gradio_chat/server.py](examples/gradio_chat/server.py)
- [examples/hf_pull/main.py](examples/hf_pull/main.py)
- [examples/high_level_api/high_level_api_infill.py](examples/high_level_api/high_level_api_infill.py)
- [llama_cpp/llama.py](llama_cpp/llama.py)

</details>



This page documents how to load models into `llama-cpp-python`, including local file loading, downloading from HuggingFace Hub, and configuring model parameters during initialization.

For detailed information about all initialization parameters and their effects, see [Initialization and Configuration](#4.1).

---

## Overview

Models in `llama-cpp-python` must be in the **GGUF** file format. The `Llama` class provides two primary methods for loading models:

1.  **Local Loading**: Load a model from a file path on your system using the `Llama()` constructor [llama_cpp/llama.py:60-122]().
2.  **Remote Loading**: Download and load a model from HuggingFace Hub using `Llama.from_pretrained()` [llama_cpp/llama.py:1255-1290]().

Both methods initialize the same underlying components but differ in how they obtain the model file.

Sources: [llama_cpp/llama.py:55-122](), [llama_cpp/llama.py:1255-1290]()

---

## Model Initialization Flow

The following diagram illustrates the transition from the Python High-Level API to the internal C-style structures and `llama.cpp` backend functions.

### Natural Language to Code Entity Space: Initialization

```mermaid
sequenceDiagram
    participant User
    participant Llama as "Llama Class (llama.py)"
    participant Internals as "_internals.py"
    participant Backend as "llama_cpp.py (C-Bindings)"
    
    User->>Llama: "Llama(model_path, n_gpu_layers, ...)"
    
    Note over Llama: "Check model_path exists"
    Llama->>Llama: "os.path.exists(model_path)"
    
    alt Backend not initialized
        Llama->>Backend: "llama_backend_init()"
    end
    
    Note over Llama: "Prepare model_params"
    Llama->>Backend: "llama_model_default_params()"
    Llama->>Llama: "Apply n_gpu_layers, use_mmap, etc."
    
    Note over Llama: "Load Model Weights"
    Llama->>Internals: "LlamaModel(model_path, params)"
    Internals->>Backend: "llama_load_model_from_file()"
    Backend-->>Internals: "llama_model_p (Pointer)"
    
    Note over Llama: "Create Inference Context"
    Llama->>Internals: "LlamaContext(model, context_params)"
    Internals->>Backend: "llama_new_context_with_model()"
    Backend-->>Internals: "llama_context_p (Pointer)"
    
    Note over Llama: "Initialize Token Batch"
    Llama->>Internals: "LlamaBatch(n_tokens, embd, n_seq_max)"
    Internals->>Backend: "llama_batch_init()"
    
    Llama-->>User: "Llama Instance Ready"
```

**Initialization Sequence**: The `Llama` class orchestrates a multi-stage process. It ensures the `llama.cpp` backend is initialized once per process [llama_cpp/llama.py:204-207](). It then creates three core internal components: `LlamaModel` (manages weights), `LlamaContext` (manages the KV cache and inference state), and `LlamaBatch` (manages token processing) [llama_cpp/llama.py:372-412]().

Sources: [llama_cpp/llama.py:58-412](), [llama_cpp/llama.py:204-207](), [llama_cpp/llama.py:372-412]()

---

## Loading from Local Files

The standard way to load a model is by providing a path to a local GGUF file.

```python
from llama_cpp import Llama

llm = Llama(
    model_path="path/to/model.gguf",
    n_gpu_layers=-1, # Offload all layers to GPU
    n_ctx=2048       # Set context window
)
```

### Path Validation
The constructor validates that the model file exists before attempting to load it. If the path is invalid, a `ValueError` is raised [llama_cpp/llama.py:369-370]().

Sources: [llama_cpp/llama.py:60-62](), [llama_cpp/llama.py:369-370]()

---

## Loading from HuggingFace Hub

The `from_pretrained` class method downloads models directly from HuggingFace Hub. This requires the `huggingface-hub` package.

### Basic Usage
```python
from llama_cpp import Llama

llm = Llama.from_pretrained(
    repo_id="lmstudio-community/Qwen3.5-0.8B-GGUF",
    filename="*Q8_0.gguf",
    verbose=False
)
```

The `filename` parameter supports glob patterns, allowing you to select specific quantization levels [llama_cpp/llama.py:1255-1290]().

### Multimodal Loading
For vision-language models, `from_pretrained` can be used in conjunction with chat handlers to load both the LLM and the vision projector (mmproj) file [examples/hf_pull/main.py:1-12]().

```python
import llama_cpp
import llama_cpp.llama_tokenizer

llama = llama_cpp.Llama.from_pretrained(
    repo_id="lmstudio-community/Qwen3.5-0.8B-GGUF",
    filename="*Q8_0.gguf",
    tokenizer=llama_cpp.llama_tokenizer.LlamaHFTokenizer.from_pretrained(
        "Qwen/Qwen3.5-0.8B"
    ),
    verbose=False,
)
```

Sources: [llama_cpp/llama.py:1255-1290](), [examples/hf_pull/main.py:1-12]()

---

## Model Configuration Parameters

### GPU and Multi-GPU Configuration

The following diagram maps high-level GPU parameters to the internal splitting strategies used by the `llama.cpp` backend.

```mermaid
graph LR
    subgraph "Python Parameters (Llama.__init__)"
        ngl["n_gpu_layers"]
        sm["split_mode"]
        ts["tensor_split"]
    end

    subgraph "Internal C-Types (llama_model_params)"
        n_layers["n_gpu_layers (int32)"]
        split_m["split_mode (enum)"]
        tensor_s["tensor_split (float*)"]
    end

    ngl --> n_layers
    sm --> split_m
    ts --> tensor_s

    subgraph "Execution Logic"
        direction TB
        L0["LLAMA_SPLIT_MODE_NONE (Single GPU)"]
        L1["LLAMA_SPLIT_MODE_LAYER (Distribute by layers)"]
        L2["LLAMA_SPLIT_MODE_ROW (Distribute by rows)"]
    end

    split_m --> L0
    split_m --> L1
    split_m --> L2
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_gpu_layers` | `int` | `0` | Number of layers to offload to GPU. `-1` offloads all [llama_cpp/llama.py:65](). |
| `split_mode` | `int` | `LAYER` | Strategy for splitting across GPUs (None, Layer, Row) [llama_cpp/llama.py:66](). |
| `tensor_split` | `List[float]` | `None` | Fraction of model to put on each GPU [llama_cpp/llama.py:68](). |

Sources: [llama_cpp/llama.py:65-68](), [llama_cpp/llama.py:226-243]()

### Context and Memory Management

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_ctx` | `int` | `512` | Text context window size (0 = from model) [llama_cpp/llama.py:75](). |
| `n_batch` | `int` | `512` | Logical batch size for prompt processing [llama_cpp/llama.py:76](). |
| `n_ubatch` | `int` | `512` | Physical batch size [llama_cpp/llama.py:77](). |
| `use_mmap` | `bool` | `True` | Use memory-mapped files for faster loading [llama_cpp/llama.py:70](). |
| `use_mlock` | `bool` | `False` | Lock model in RAM to prevent swapping [llama_cpp/llama.py:71](). |

Sources: [llama_cpp/llama.py:70-77](), [llama_cpp/llama.py:156-162]()

---

## Advanced Loading Features

### KV Overrides
The `kv_overrides` dictionary allows users to manually change model metadata (e.g., context length) during the loading phase [llama_cpp/llama.py:72](). These are converted into a C-array of `llama_model_kv_override` structs [llama_cpp/llama.py:248-300]().

### LoRA Adapters
LoRA (Low-Rank Adaptation) can be applied to a base model using `lora_path`.
- `lora_path`: Path to the LoRA adapter file [llama_cpp/llama.py:104]().
- `lora_scale`: Scaling factor for the adapter [llama_cpp/llama.py:103]().
- `lora_base`: Optional path to a base model if the adapter was trained against a different version [llama_cpp/llama.py:102]().

### Threading
- `n_threads`: Threads used for generation [llama_cpp/llama.py:78]().
- `n_threads_batch`: Threads used for prompt batch processing [llama_cpp/llama.py:79]().

Sources: [llama_cpp/llama.py:72](), [llama_cpp/llama.py:78-79](), [llama_cpp/llama.py:102-104](), [llama_cpp/llama.py:248-300](), [llama_cpp/llama.py:414-439]()

---

## Implementation Details

### Metadata Extraction
Once the model is loaded via `LlamaModel`, the `Llama` class extracts GGUF metadata. This is used to automatically determine the correct `chat_format` if one is specified in the model file [llama_cpp/llama.py:491-538]().

### Backend Lifecycle
The `llama_backend_init` function is called exactly once when the first `Llama` instance is created [llama_cpp/llama.py:58]() [llama_cpp/llama.py:204-207](). If `numa` is enabled, `llama_numa_init` is called with the specified strategy [llama_cpp/llama.py:209-220]().

Sources: [llama_cpp/llama.py:58](), [llama_cpp/llama.py:204-220](), [llama_cpp/llama.py:491-538]()

---

# Page: Example Scripts and Notebooks

# Example Scripts and Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/batch-processing/server.py](examples/batch-processing/server.py)
- [examples/high_level_api/fastapi_server.py](examples/high_level_api/fastapi_server.py)
- [examples/low_level_api/common.py](examples/low_level_api/common.py)
- [examples/low_level_api/low_level_api_chat_cpp.py](examples/low_level_api/low_level_api_chat_cpp.py)
- [examples/low_level_api/low_level_api_llama_cpp.py](examples/low_level_api/low_level_api_llama_cpp.py)
- [examples/low_level_api/readme/low_level_api_llama_cpp.md](examples/low_level_api/readme/low_level_api_llama_cpp.md)
- [examples/low_level_api/util.py](examples/low_level_api/util.py)
- [examples/notebooks/Batching.ipynb](examples/notebooks/Batching.ipynb)
- [examples/notebooks/Clients.ipynb](examples/notebooks/Clients.ipynb)
- [examples/ray/README.md](examples/ray/README.md)
- [examples/ray/llm.py](examples/ray/llm.py)
- [examples/ray/requirements.txt](examples/ray/requirements.txt)

</details>



## Purpose and Scope
This page provides a comprehensive technical tour of the `examples/` directory in `llama-cpp-python`. It covers high-level API server scripts, low-level `ctypes` direct binding demonstrations mimicking `llama.cpp`'s native binaries, third-party framework integrations (Ray Serve), Jupyter notebooks for batching and client usage (such as LangChain and OpenAI client compatibility), and configuration utilities.

---

## 1. Directory Structure and Overview
The `examples/` directory is organized into distinct subdirectories catering to different layers of abstraction and deployment paradigms:

| Directory / Path | Role & Abstraction Level | Key Files |
| :--- | :--- | :--- |
| `examples/high_level_api/` | FastAPI web server wrappers | `fastapi_server.py` `[examples/high_level_api/fastapi_server.py:1-38]()` |
| `examples/low_level_api/` | Direct ctypes bindings & CLI ports | `low_level_api_llama_cpp.py` `[examples/low_level_api/low_level_api_llama_cpp.py:1-136]`, `low_level_api_chat_cpp.py` `[examples/low_level_api/low_level_api_chat_cpp.py:1-185]`, `common.py` `[examples/low_level_api/common.py:1-241]`, `util.py` `[examples/low_level_api/util.py:1-101]()` |
| `examples/ray/` | Distributed LLM serving via Ray Serve | `llm.py` `[examples/ray/llm.py:1-22]`, `README.md` `[examples/ray/README.md:1-19]()` |
| `examples/notebooks/` | Interactive Jupyter notebooks | `Batching.ipynb` `[examples/notebooks/Batching.ipynb:1-132]`, `Clients.ipynb` `[examples/notebooks/Clients.ipynb:1-106]()` |
| `examples/batch-processing/` | Single-file micro-server experiments | `server.py` `[examples/batch-processing/server.py:1-31]()` |

Sources: `[examples/high_level_api/fastapi_server.py:1-39]`, `[examples/low_level_api/low_level_api_llama_cpp.py:1-136]`, `[examples/low_level_api/low_level_api_chat_cpp.py:1-185]`, `[examples/low_level_api/common.py:1-241]`, `[examples/low_level_api/util.py:1-102]`, `[examples/ray/llm.py:1-22]`, `[examples/ray/README.md:1-20]`, `[examples/notebooks/Batching.ipynb:1-132]`, `[examples/notebooks/Clients.ipynb:1-107]`, `[examples/batch-processing/server.py:1-31]()`

---

## 2. High-Level API and Server Scripts
High-level example scripts expose model capabilities using lightweight wrappers around the FastAPI application factory provided in `llama_cpp.server.app`.

### FastAPI Server Wrapper
The `fastapi_server.py` script initializes a Uvicorn ASGI server hosting the OpenAI-compatible HTTP endpoints by importing `create_app` from `llama_cpp.server.app` `[examples/high_level_api/fastapi_server.py:1-38]()`.

```python
import os
import uvicorn
from llama_cpp.server.app import create_app

if __name__ == "__main__":
    app = create_app()
    uvicorn.run(
        app, host=os.getenv("HOST", "localhost"), port=int(os.getenv("PORT", 8000))
    )
```
*(Cited from `[examples/high_level_api/fastapi_server.py:28-38]()`)*

Sources: `[examples/high_level_api/fastapi_server.py:1-38]()`

---

## 3. Low-Level API Demos and Ctypes Wrappers
For developers requiring granular control over tokenization, evaluation loops, memory management, and sampling chains, the `examples/low_level_api/` directory ports native `llama.cpp` C examples (`main.cpp`, `common.cpp`) into Python using direct `ctypes` bindings.

### Low-Level Inference Script (`low_level_api_llama_cpp.py`)
This script demonstrates the end-to-end lifecycle of loading a GGUF model, setting up context parameters, tokenizing prompts, running evaluation (`llama_eval`), sampling tokens, and converting IDs back to text (`llama_token_to_piece`) `[examples/low_level_api/low_level_api_llama_cpp.py:1-135]()`.

```mermaid
title "Low-Level Inference Execution Flow"

graph TD
    A["llama_backend_init"] --> B["llama_model_load_from_file"]
    B --> C["llama_init_from_model"]
    C --> D["llama_tokenize"]
    D --> E["llama_eval"]
    E --> F["llama_get_logits"]
    F --> G["llama_sample_top_k / top_p / temperature"]
    G --> H["llama_sample_token"]
    H --> I["llama_token_to_piece"]
    I --> J["llama_free & llama_model_free"]
```
Sources: `[examples/low_level_api/low_level_api_llama_cpp.py:1-135]()`

### Configuration and Interactive CLI (`low_level_api_chat_cpp.py` & `common.py`)
`common.py` defines the `GptParams` dataclass and command-line argument parser `gpt_params_parse` mirroring upstream `llama.cpp` parameters (`seed`, `n_threads`, `n_predict`, `n_ctx`, temperature, repeat penalties, Mirostat settings) `[examples/low_level_api/common.py:1-241]()`. 

`low_level_api_chat_cpp.py` consumes `GptParams` inside the `LLaMAInteract` class to manage interactive terminal chat sessions, prompt prefixes, lora adapters, session state loading (`llama_state_load_file`), and custom token filtering buffers `[examples/low_level_api/low_level_api_chat_cpp.py:1-185]()`. Additionally, `util.py` provides stream-filtering helper classes like `IterSearch` and ring-buffer utilities via `Circle` `[examples/low_level_api/util.py:1-101]()`.

Sources: `[examples/low_level_api/low_level_api_chat_cpp.py:1-185]`, `[examples/low_level_api/common.py:1-241]`, `[examples/low_level_api/util.py:1-101]()`

---

## 4. Distributed Serving and Framework Integrations
The `examples/ray/` directory demonstrates how to scale `llama-cpp-python` across distributed infrastructure using Ray Serve `[examples/ray/README.md:1-19]()`.

### Ray Serve Deployment Architecture
The `llm.py` script defines a Ray Serve deployment class `LlamaDeployment` wrapping the high-level `Llama` class `[examples/ray/llm.py:1-21]()`.

```mermaid
title "Ray Serve Deployment Architecture"

graph TD
    A["HTTP_Client"] -->|"POST Request / JSON Prompt"| B["Ray_Serve_Application"]
    B -->|"llm_builder(args)"| C["LlamaDeployment"]
    C -->|"__init__(model_path)"| D["Llama Class Instance"]
    C -->|"__call__(http_request)"| D
    D -->|"Model Generation"| E["GGUF Model Execution"]
```
Sources: `[examples/ray/llm.py:1-22]`, `[examples/ray/README.md:1-19]()`

The deployment is bound and run via `llm_builder` `[examples/ray/llm.py:20-21]()`:
```python
@serve.deployment
class LlamaDeployment:
    def __init__(self, model_path: str):
        self._llm = Llama(model_path=model_path)

    async def __call__(self, http_request: Request) -> Dict:
        input_json = await http_request.json()
        prompt = input_json["prompt"]
        max_tokens = input_json.get("max_tokens", 64)
        return self._llm(prompt, max_tokens=max_tokens)

def llm_builder(args: Dict[str, str]) -> Application:
    return LlamaDeployment.bind(args["model_path"])
```
*(Cited from `[examples/ray/llm.py:8-21]()`)*

Sources: `[examples/ray/llm.py:1-22]`, `[examples/ray/README.md:1-19]()`

---

## 5. Jupyter Notebooks
Interactive notebooks in `examples/notebooks/` document low-level operations and client compatibility:
- **`Batching.ipynb`**: Demonstrates initializing GGUF models with GPU offloading (`n_gpu_layers`), vocabulary extraction (`llama_model_get_vocab`), and manual batch evaluation sequences `[examples/notebooks/Batching.ipynb:1-132]()`.
- **`Clients.ipynb`**: Shows how to connect standard Python clients—specifically the OpenAI Python SDK and LangChain's `OpenAI` wrapper—to a local `llama-cpp-python` HTTP server instance by configuring `openai.api_base` and environment variables `[examples/notebooks/Clients.ipynb:1-106]()`.

Sources: `[examples/notebooks/Batching.ipynb:1-132]`, `[examples/notebooks/Clients.ipynb:1-106]()`

---

# Page: High-Level API (Llama Class)

# High-Level API (Llama Class)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/llama.py](llama_cpp/llama.py)

</details>



The high-level API centers around the `Llama` class, which provides a user-friendly Pythonic interface for interacting with GGUF models [llama_cpp/llama.py:55-57](). It abstracts the complexities of the underlying C++ library, managing memory, batching, and sampling through a simplified set of methods for text generation, chat, and embeddings.

For details about the low-level C++ bindings, see [Low-Level APIs](#8).

## Overview of the Llama Class

The `Llama` class serves as the primary entry point for the library. It encapsulates the model weights, the inference context, and the sampling chain required to generate text.

```mermaid
graph TD
    subgraph "User Code"
        UserApp["Python Application"]
    end

    subgraph "High-Level API [llama_cpp/llama.py]"
        Llama["class Llama"]
        
        TextGen["Text Generation
        create_completion()
        __call__()"]
        
        ChatGen["Chat Generation
        create_chat_completion()"]
        
        EmbedGen["Embeddings
        create_embedding()
        embed()"]
        
        TokenOps["Token Operations
        tokenize()
        detokenize()"]
        
        StateManage["State Management
        save_state()
        load_state()"]
    end

    subgraph "Internal Components [llama_cpp/_internals.py]"
        LlamaModel["LlamaModel"]
        LlamaContext["LlamaContext"]
        LlamaBatch["LlamaBatch"]
        LlamaSampler["LlamaSampler"]
    end

    subgraph "Low-Level API [llama_cpp/llama_cpp.py]"
        llama_cpp_c["C Bindings Layer"]
    end

    UserApp --> Llama
    Llama --> TextGen
    Llama --> ChatGen
    Llama --> EmbedGen
    Llama --> TokenOps
    Llama --> StateManage
    
    TextGen --> LlamaModel
    TextGen --> LlamaContext
    TextGen --> LlamaBatch
    TextGen --> LlamaSampler
    
    ChatGen --> TextGen
    EmbedGen --> LlamaContext
    TokenOps --> LlamaModel
    StateManage --> LlamaContext
    
    LlamaModel --> llama_cpp_c
    LlamaContext --> llama_cpp_c
    LlamaBatch --> llama_cpp_c
    LlamaSampler --> llama_cpp_c
```

Sources: [llama_cpp/llama.py:55-57](), [llama_cpp/_internals.py:1-100]()

## Initialization and Configuration

The `Llama` constructor is used to load a model and configure the inference environment [llama_cpp/llama.py:60-122](). It supports parameters for GPU offloading (`n_gpu_layers`), context size (`n_ctx`), and threading. It also allows for specialized configurations like `flash_attn` and `kv_overrides`.

For a full list of parameters and their effects, see [Initialization and Configuration](#4.1).

```python
from llama_cpp import Llama

llm = Llama(
    model_path="path/to/model.gguf",
    n_gpu_layers=-1,         # Offload all layers to GPU
    n_ctx=2048,              # Context window size
    flash_attn=True,         # Enable Flash Attention
    verbose=False            # Disable logging to stderr
)
```

Sources: [llama_cpp/llama.py:60-122]()

## Text Completion

The `create_completion` method and the `__call__` shorthand provide an OpenAI-compatible interface for raw text generation. This includes support for streaming responses via generators and logit returns for probability analysis.

For details on generation modes and streaming, see [Text Completion](#4.2).

```python
# Non-streaming
response = llm("Question: What is 2+2? Answer:", max_tokens=32)

# Streaming
for chunk in llm("The story begins...", stream=True):
    print(chunk['choices'][0]['text'])
```

Sources: [llama_cpp/llama.py:1-2520]()

## Chat Completion

The `create_chat_completion` method manages structured conversations using a list of message objects. It automatically applies the correct template (e.g., Llama-2, ChatML) based on the model's metadata or a provided `chat_format` or `chat_handler` [llama_cpp/llama.py:108-109]().

For more on chat formats and vision model support, see [Chat Completion](#4.3).

```python
response = llm.create_chat_completion(
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Explain quantum physics."}
    ]
)
```

Sources: [llama_cpp/llama.py:108-109](), [llama_cpp/llama.py:1-2520]()

## Embeddings Generation

The `Llama` class can generate vector embeddings for input text via `create_embedding` or the batched `embed` method, provided the model was initialized with `embedding=True` [llama_cpp/llama.py:93-93](). This is essential for semantic search and retrieval tasks.

For details on embedding dimensions and normalization, see [Embeddings Generation](#4.4).

Sources: [llama_cpp/llama.py:93-93](), [llama_cpp/llama.py:1-2520]()

## Sampling and Generation Parameters

Generation behavior is controlled by a variety of sampling parameters including `temperature`, `top_p`, `top_k`, and `repeat_penalty`. The library uses a sophisticated sampling chain architecture, represented internally by `LlamaSampler`, to apply these constraints [_internals.py]().

For a deep dive into the sampling logic, see [Sampling and Generation Parameters](#4.5).

```mermaid
flowchart TD
    start["Input Logits"] --> temp["Temperature Scaling"]
    temp --> topk["Top-K Filtering"]
    topk --> topp["Top-P (Nucleus)"]
    topp --> minp["Min-P Filtering"]
    minp --> grammar["Grammar Constraint (GBNF)"]
    grammar --> sample["Final Token Sample"]
```

Sources: [llama_cpp/llama.py:1-2520](), [llama_cpp/_internals.py:1-100]()

## State Management and Caching

The `Llama` class provides methods to save and load the internal state of the KV cache and RNG. It supports multiple caching backends including `LlamaRAMCache` and `LlamaDiskCache` to optimize repeated prompts [llama_cpp/llama.py:35-40]().

For details on persistent and RAM-based caching, see [State Management and Caching](#4.6).

```python
# Save the current state of the model
state = llm.save_state()

# Restore the state later to skip prompt processing
llm.load_state(state)
```

Sources: [llama_cpp/llama.py:35-40](), [llama_cpp/llama.py:1-2520]()

## Llama Class Entity Map

This diagram maps high-level methods to the internal code entities they manipulate.

```mermaid
graph LR
    subgraph "Public API [Llama]"
        init["__init__"]
        comp["create_completion"]
        chat["create_chat_completion"]
        emb["create_embedding"]
    end

    subgraph "Internal State [_internals]"
        model["LlamaModel"]
        ctx["LlamaContext"]
        batch["LlamaBatch"]
        sampler["LlamaSampler"]
    end

    subgraph "External Logic"
        handler["LlamaChatCompletionHandler"]
        cache["BaseLlamaCache"]
        grammar["LlamaGrammar"]
    end

    init --> model
    init --> ctx
    comp --> batch
    comp --> ctx
    comp --> sampler
    chat --> handler
    emb --> ctx
    ctx --> cache
    comp --> grammar
```

Sources: [llama_cpp/llama.py:55-122](), [llama_cpp/llama.py:109-109](), [llama_cpp/llama.py:35-40](), [llama_cpp/_internals.py:1-100]()

---

# Page: Initialization and Configuration

# Initialization and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/llama.py](llama_cpp/llama.py)

</details>



This page documents the initialization and configuration of the `Llama` class, the primary high-level interface for loading and interacting with llama.cpp models in Python. This covers the constructor parameters, their purposes, and the initialization sequence that occurs when creating a new model instance.

## Purpose and Scope

The `Llama` class initialization handles:
- Loading GGUF model files from disk via `llama_model_load_from_file` [llama_cpp/llama.py:246-247]()
- Configuring GPU offloading and multi-GPU splitting [llama_cpp/llama.py:226-243]()
- Setting context window size and batch processing parameters [llama_cpp/llama.py:302-358]()
- Configuring RoPE scaling and attention mechanisms [llama_cpp/llama.py:328-348]()
- Loading LoRA adapters [llama_cpp/llama.py:416-439]()
- Initializing tokenizers and chat formatters [llama_cpp/llama.py:490-545]()

All configuration occurs through the `__init__` method parameters. Once initialized, most settings cannot be changed without creating a new instance.

Sources: [llama_cpp/llama.py:60-546]()

## Initialization Overview

The `Llama` class constructor orchestrates a multi-step initialization process that bridges Python configuration to the underlying llama.cpp C library:

```mermaid
flowchart TD
    Start["Llama.__init__()"] --> BackendInit["Backend Initialization"]
    BackendInit --> NUMA["NUMA Configuration"]
    NUMA --> ModelParams["Configure llama_model_params"]
    ModelParams --> ContextParams["Configure llama_context_params"]
    ContextParams --> LoadModel["Load Model via LlamaModel"]
    LoadModel --> CreateContext["Create Context via LlamaContext"]
    CreateContext --> CreateBatch["Create Batch via LlamaBatch"]
    CreateBatch --> LoRACheck{"LoRA Adapter<br/>Specified?"}
    LoRACheck -->|Yes| InitLoRA["Initialize LoRA Adapter"]
    LoRACheck -->|No| ChatFormat["Initialize Chat Format"]
    InitLoRA --> ChatFormat
    ChatFormat --> TokenizerInit["Initialize Tokenizer"]
    TokenizerInit --> MetadataLoad["Load Model Metadata"]
    MetadataLoad --> Ready["Model Ready"]
```

Sources: [llama_cpp/llama.py:60-546]()

## Parameter Categories

The `Llama` constructor accepts over 40 parameters organized into logical categories. Each category maps to a specific aspect of model configuration:

### Model Parameters

These parameters control how the model file is loaded and distributed across hardware:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_path` | `str` | *required* | Path to the GGUF model file |
| `n_gpu_layers` | `int` | `0` | Number of layers to offload to GPU (-1 = all layers) |
| `split_mode` | `int` | `LLAMA_SPLIT_MODE_LAYER` | How to split model across GPUs |
| `main_gpu` | `int` | `0` | Primary GPU for single-GPU or split operations |
| `tensor_split` | `Optional[List[float]]` | `None` | Proportion of model to offload to each GPU |
| `vocab_only` | `bool` | `False` | Load only vocabulary, no weights |
| `use_mmap` | `bool` | `True` | Use memory mapping if possible |
| `use_mlock` | `bool` | `False` | Force system to keep model in RAM |
| `kv_overrides` | `Optional[Dict]` | `None` | Override model metadata key-value pairs |

Sources: [llama_cpp/llama.py:64-72]()

### Context Parameters

These parameters configure the inference context, including context window size and threading:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `seed` | `int` | `LLAMA_DEFAULT_SEED` | RNG seed for sampling (-1 = random) |
| `n_ctx` | `int` | `512` | Text context window (0 = from model) |
| `n_batch` | `int` | `512` | Maximum batch size for prompt processing |
| `n_ubatch` | `int` | `512` | Physical batch size |
| `n_threads` | `Optional[int]` | CPU count / 2 | Threads for single-token generation |
| `n_threads_batch` | `Optional[int]` | CPU count | Threads for batch processing |
| `rope_scaling_type` | `Optional[int]` | `UNSPECIFIED` | RoPE scaling strategy |
| `pooling_type` | `int` | `UNSPECIFIED` | Pooling type for embeddings |
| `rope_freq_base` | `float` | `0.0` | RoPE base frequency (0 = from model) |
| `rope_freq_scale` | `float` | `0.0` | RoPE frequency scaling (0 = from model) |
| `logits_all` | `bool` | `False` | Return logits for all tokens |
| `embedding` | `bool` | `False` | Enable embedding mode |
| `offload_kqv` | `bool` | `True` | Offload K, Q, V operations to GPU |
| `flash_attn` | `bool` | `False` | Use flash attention |

Sources: [llama_cpp/llama.py:73-96]()

### YaRN RoPE Parameters

Extended context via YaRN (Yet another RoPE extensioN) requires these specialized parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `yarn_ext_factor` | `float` | `-1.0` | YaRN extrapolation mix factor (negative = from model) |
| `yarn_attn_factor` | `float` | `1.0` | YaRN magnitude scaling factor |
| `yarn_beta_fast` | `float` | `32.0` | YaRN low correction dimension |
| `yarn_beta_slow` | `float` | `1.0` | YaRN high correction dimension |
| `yarn_orig_ctx` | `int` | `0` | YaRN original context size |

Sources: [llama_cpp/llama.py:86-91]()

### Advanced Context Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `op_offload` | `Optional[bool]` | `None` | Offload host tensor operations to device |
| `swa_full` | `Optional[bool]` | `None` | Use full-size SWA cache |
| `type_k` | `Optional[int]` | `None` | KV cache data type for K |
| `type_v` | `Optional[int]` | `None` | KV cache data type for V |
| `no_perf` | `bool` | `False` | Disable performance timing measurements |
| `last_n_tokens_size` | `int` | `64` | Size of last_n_tokens buffer for penalties |

Sources: [llama_cpp/llama.py:95-100](), [llama_cpp/llama.py:115-116]()

### LoRA Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lora_base` | `Optional[str]` | `None` | Base model path for LoRA application |
| `lora_scale` | `float` | `1.0` | LoRA scaling factor |
| `lora_path` | `Optional[str]` | `None` | Path to LoRA adapter file |

Sources: [llama_cpp/llama.py:102-104]()

### Backend Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `numa` | `Union[bool, int]` | `False` | NUMA strategy (bool or `GGML_NUMA_STRATEGY_*`) |

Sources: [llama_cpp/llama.py:106]()

### Chat Format Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `chat_format` | `Optional[str]` | `None` | Chat format name (e.g., "llama-2", "chatml") |
| `chat_handler` | `Optional[LlamaChatCompletionHandler]` | `None` | Custom chat completion handler |

Sources: [llama_cpp/llama.py:108-109]()

### Specialized Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `draft_model` | `Optional[LlamaDraftModel]` | `None` | Draft model for speculative decoding |
| `tokenizer` | `Optional[BaseLlamaTokenizer]` | `None` | Override default tokenizer |
| `spm_infill` | `bool` | `False` | Use Suffix/Prefix/Middle infill pattern |
| `verbose` | `bool` | `True` | Print verbose output to stderr |

Sources: [llama_cpp/llama.py:111-119]()

## Detailed Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Llama
    participant Backend as llama_backend_init
    participant ModelParams as llama_model_params
    participant ContextParams as llama_context_params
    participant LlamaModel as internals.LlamaModel
    participant LlamaContext as internals.LlamaContext
    participant LlamaBatch as internals.LlamaBatch

    User->>Llama: __init__(model_path, ...)
    Llama->>Llama: set_verbose(verbose)
    
    alt Backend Not Initialized
        Llama->>Backend: llama_backend_init()
        Note over Backend: One-time global initialization
    end
    
    alt NUMA Enabled
        Llama->>Backend: llama_numa_init(numa_strategy)
    end
    
    Llama->>ModelParams: llama_model_default_params()
    Llama->>Llama: Set n_gpu_layers, split_mode, etc.
    Llama->>Llama: Configure tensor_split array
    Llama->>Llama: Configure kv_overrides array
    
    Llama->>LlamaModel: LlamaModel(path, params)
    Note over LlamaModel: Loads model from disk<br/>via llama_model_load_from_file
    
    alt n_ctx == 0
        Llama->>LlamaModel: n_ctx_train()
        Note over Llama: Use model's training context size
    end
    
    Llama->>ContextParams: llama_context_default_params()
    Llama->>Llama: Set n_ctx, n_batch, n_threads, etc.
    Llama->>Llama: Set rope_*, yarn_* parameters
    Llama->>Llama: Set type_k, type_v for KV cache
    
    Llama->>LlamaContext: LlamaContext(model, params)
    Note over LlamaContext: Creates inference context<br/>via llama_init_from_model
    
    Llama->>LlamaBatch: LlamaBatch(n_tokens, embd, n_seq_max)
    Note over LlamaBatch: Allocates batch buffer<br/>via llama_batch_init
    
    alt LoRA Specified
        Llama->>Backend: llama_adapter_lora_init(model, lora_path)
        Llama->>LlamaContext: llama_set_adapter_lora(ctx, adapter, scale)
    end
    
    Llama->>Llama: Initialize chat format handlers
    Llama->>Llama: Load model metadata
    Llama->>User: Return initialized Llama instance
```

Sources: [llama_cpp/llama.py:199-546]()

## Parameter-to-C-Structure Mapping

The Python parameters are translated into C structures that the underlying llama.cpp library expects:

```mermaid
graph LR
    subgraph "Python Parameters"
        PyModelParams["n_gpu_layers<br/>split_mode<br/>main_gpu<br/>tensor_split<br/>vocab_only<br/>use_mmap<br/>use_mlock<br/>kv_overrides"]
        PyContextParams["seed<br/>n_ctx<br/>n_batch<br/>n_ubatch<br/>n_threads<br/>rope_*<br/>yarn_*<br/>embeddings<br/>offload_kqv<br/>flash_attn<br/>type_k<br/>type_v"]
    end
    
    subgraph "C Structures"
        ModelParams["llama_model_params<br/>(llama_cpp.py)"]
        ContextParams["llama_context_params<br/>(llama_cpp.py)"]
    end
    
    subgraph "C API Calls"
        ModelLoad["llama_model_load_from_file()"]
        ContextInit["llama_init_from_model()"]
    end
    
    PyModelParams --> ModelParams
    PyContextParams --> ContextParams
    
    ModelParams --> ModelLoad
    ContextParams --> ContextInit
    
    ModelLoad --> Model["llama_model_p"]
    Model --> ContextInit
    ContextInit --> Context["llama_context_p"]
```

Sources: [llama_cpp/llama.py:224-246](), [llama_cpp/llama.py:310-358](), [llama_cpp/_internals.py:32-67]()

## Backend Initialization

The backend initialization occurs once per process and is guarded by a class-level flag `__backend_initialized` [llama_cpp/llama.py:58]():

```mermaid
flowchart TD
    Init["Llama.__init__()"] --> CheckFlag{"__backend_initialized<br/>== False?"}
    CheckFlag -->|Yes| Suppress["suppress_stdout_stderr(disable=verbose)"]
    CheckFlag -->|No| NUMA
    Suppress --> BackendInit["llama_backend_init()"]
    BackendInit --> SetFlag["__backend_initialized = True"]
    SetFlag --> NUMA["NUMA Configuration"]
    NUMA --> CheckNUMA{"numa !=<br/>DISABLED?"}
    CheckNUMA -->|Yes| NUMAInit["llama_numa_init(numa_strategy)"]
    CheckNUMA -->|No| Continue
    NUMAInit --> Continue["Continue Initialization"]
```

The `llama_backend_init()` function initializes the GGML computation backend and hardware detection [llama_cpp/llama.py:204-210]().

Sources: [llama_cpp/llama.py:204-220]()

## GPU Offloading Configuration

GPU offloading is controlled by several interconnected parameters:

```mermaid
graph TD
    NGPULayers["n_gpu_layers"] --> CheckValue{"Value?"}
    CheckValue -->|"-1"| AllLayers["0x7FFFFFFF<br/>(INT32_MAX)<br/>All layers offloaded"]
    CheckValue -->|">= 0"| SpecificLayers["Specific number<br/>of layers"]
    
    AllLayers --> SplitMode
    SpecificLayers --> SplitMode
    
    SplitMode["split_mode"] --> CheckMode{"Mode?"}
    CheckMode -->|"NONE"| SingleGPU["main_gpu used<br/>for entire model"]
    CheckMode -->|"LAYER"| LayerSplit["Layers split across GPUs<br/>main_gpu ignored"]
    CheckMode -->|"ROW"| RowSplit["Tensor parallelism<br/>main_gpu for small tensors"]
    
    LayerSplit --> TensorSplit
    RowSplit --> TensorSplit
    
    TensorSplit["tensor_split"] --> CheckTensor{"Specified?"}
    CheckTensor -->|"Yes"| CustomSplit["Custom proportion<br/>per GPU"]
    CheckTensor -->|"None"| EvenSplit["Even distribution"]
```

The `n_gpu_layers` parameter specifies how many transformer layers to offload to GPU. Setting it to `-1` automatically offloads all layers using `0x7FFFFFFF` [llama_cpp/llama.py:226-228]().

Sources: [llama_cpp/llama.py:226-243]()

## Key-Value Override System

The `kv_overrides` parameter allows runtime modification of model metadata:

```mermaid
flowchart TD
    KVDict["kv_overrides: Dict"] --> CheckNull{"Is None?"}
    CheckNull -->|Yes| Skip["Skip override setup"]
    CheckNull -->|No| CreateArray["Create llama_model_kv_override array<br/>size = len(kv_overrides) + 1"]
    
    CreateArray --> Loop["For each key, value in dict"]
    Loop --> SetKey["override.key = key.encode('utf-8')"]
    SetKey --> CheckType{"Value type?"}
    
    CheckType -->|"bool"| SetBool["tag = LLAMA_KV_OVERRIDE_TYPE_BOOL<br/>value.val_bool = v"]
    CheckType -->|"int"| SetInt["tag = LLAMA_KV_OVERRIDE_TYPE_INT<br/>value.val_i64 = v"]
    CheckType -->|"float"| SetFloat["tag = LLAMA_KV_OVERRIDE_TYPE_FLOAT<br/>value.val_f64 = v"]
    CheckType -->|"str"| SetStr["tag = LLAMA_KV_OVERRIDE_TYPE_STR<br/>value.val_str = v"]
    
    SetBool --> NextItem
    SetInt --> NextItem
    SetFloat --> NextItem
    SetStr --> NextItem
    
    NextItem["Next item"] --> CheckDone{"More items?"}
    CheckDone -->|Yes| Loop
    CheckDone -->|No| Sentinel["Set sentinel element<br/>array[-1].key = b'\\0'"]
    Sentinel --> Assign["model_params.kv_overrides = array"]
```

Sources: [llama_cpp/llama.py:248-300]()

## Model and Context Creation

The internal wrappers in `_internals.py` provide resource management for C structures:

```mermaid
graph TB
    subgraph "Python Wrapper Layer"
        LlamaClass["Llama Class"]
        Stack["contextlib.ExitStack"]
    end
    
    subgraph "Internal Wrapper Layer"
        LlamaModel["internals.LlamaModel"]
        LlamaContext["internals.LlamaContext"]
        LlamaBatch["internals.LlamaBatch"]
    end
    
    subgraph "C Pointer Layer"
        ModelPtr["llama_model_p"]
        ContextPtr["llama_context_p"]
        BatchStruct["llama_batch"]
    end
    
    LlamaClass --> Stack
    Stack --> LlamaModel
    Stack --> LlamaContext
    Stack --> LlamaBatch
    
    LlamaModel --> ModelPtr
    LlamaContext --> ContextPtr
    LlamaBatch --> BatchStruct
    
    LlamaContext -.->|"Requires"| ModelPtr
```

The `ExitStack` ensures proper cleanup when the `Llama` instance is destroyed, automatically freeing weights and context state via `LlamaModel.close()` and `LlamaContext.close()` [llama_cpp/_internals.py:78-84]().

Sources: [llama_cpp/llama.py:200](), [llama_cpp/llama.py:372-412](), [llama_cpp/_internals.py:32-113]()

## Threading Configuration

Thread counts are configured with intelligent defaults:

| Parameter | Default Logic | Purpose |
|-----------|--------------|---------|
| `n_threads` | `max(multiprocessing.cpu_count() // 2, 1)` | Single-token generation threads |
| `n_threads_batch` | `multiprocessing.cpu_count()` | Batch processing threads |

The separation allows optimizing for two distinct workloads: single-token generation and batch processing [llama_cpp/llama.py:303-308]().

Sources: [llama_cpp/llama.py:303-308]()

## Context Window Management

Context size follows a precedence hierarchy:

```mermaid
flowchart TD
    Start["n_ctx parameter"] --> CheckZero{"n_ctx == 0?"}
    CheckZero -->|Yes| GetTraining["n_ctx = model.n_ctx_train()"]
    CheckZero -->|No| UseProvided["Use provided n_ctx"]
    
    GetTraining --> ValidateBatch
    UseProvided --> ValidateBatch
    
    ValidateBatch["n_batch = min(n_ctx, n_batch)"] --> ValidateUbatch
    ValidateUbatch["n_ubatch = min(n_batch, n_ubatch)"] --> SetParams
    
    SetParams["context_params.n_ctx = n_ctx<br/>context_params.n_batch = n_batch<br/>context_params.n_ubatch = n_ubatch"]
```

**Key constraints:**
- `n_ubatch <= n_batch <= n_ctx` [llama_cpp/llama.py:388-391]()
- If `n_ctx = 0`, use model's training context size from `n_ctx_train()` [llama_cpp/llama.py:302]()

Sources: [llama_cpp/llama.py:302](), [llama_cpp/llama.py:386-391](), [llama_cpp/_internals.py:95-96]()

## LoRA Adapter Integration

When a LoRA adapter is specified, it's loaded and attached to the context:

```mermaid
sequenceDiagram
    participant Llama
    participant API as llama_cpp
    participant Adapter as llama_adapter_lora_p
    participant Context as llama_context_p
    
    Llama->>API: llama_adapter_lora_init(model, lora_path)
    API-->>Llama: adapter pointer
    
    alt Adapter is None
        Llama->>Llama: raise RuntimeError("Failed to initialize LoRA")
    end
    
    Llama->>Llama: Register free_lora_adapter() with ExitStack
    
    Llama->>API: llama_set_adapter_lora(ctx, adapter, lora_scale)
    
    alt Failed to Set
        Llama->>Llama: raise RuntimeError("Failed to set LoRA adapter")
    end
```

Sources: [llama_cpp/llama.py:416-439]()

## Chat Format Auto-Detection

Chat formats are initialized through a multi-step detection process, checking model metadata for templates [llama_cpp/llama.py:490-545]().

Sources: [llama_cpp/llama.py:490-545]()

## Token Management Initialization

Several token-related attributes are cached during initialization, including BOS, EOS, and newline tokens from the `LlamaModel` wrapper [llama_cpp/llama.py:452-464]().

Arrays for storing evaluation state are pre-allocated:
```python
self.input_ids: npt.NDArray[np.intc] = np.ndarray((n_ctx,), dtype=np.intc)
self.scores: npt.NDArray[np.single] = np.ndarray(
    (n_ctx if logits_all else n_batch, self._n_vocab), 
    dtype=np.single
)
```
[llama_cpp/llama.py:461-464]()

Sources: [llama_cpp/llama.py:452-464](), [llama_cpp/_internals.py:131-144]()

## Validation and Error Handling

The initialization performs several validation checks, ensuring the model path exists and that C-level structures are initialized correctly [llama_cpp/llama.py:369-370](), [llama_cpp/_internals.py:50-59]().

Sources: [llama_cpp/llama.py:369-370](), [llama_cpp/llama.py:421-439](), [llama_cpp/_internals.py:50-59]()

## Resource Cleanup

The `Llama` class uses `contextlib.ExitStack` for automatic resource management:

```mermaid
graph TD
    ExitStack["contextlib.ExitStack"] --> ModelClosing["contextlib.closing(LlamaModel)"]
    ExitStack --> ContextClosing["contextlib.closing(LlamaContext)"]
    ExitStack --> BatchClosing["contextlib.closing(LlamaBatch)"]
    ExitStack --> LoRACallback["callback(free_lora_adapter)"]
    
    ModelClosing --> ModelFree["llama_model_free()"]
    ContextClosing --> ContextFree["llama_free()"]
    BatchClosing --> BatchFree["llama_batch_free()"]
    LoRACallback --> LoRAFree["llama_adapter_lora_free()"]
```

When `Llama.__del__()` is called, the `ExitStack` is closed, triggering the cleanup of all registered resources [llama_cpp/llama.py:200](), [llama_cpp/llama.py:2204-2209]().

Sources: [llama_cpp/llama.py:200](), [llama_cpp/llama.py:372-432](), [llama_cpp/llama.py:2204-2209](), [llama_cpp/_internals.py:70-84]()

---

# Page: Text Completion

# Text Completion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/Multimodal.ipynb](examples/notebooks/Multimodal.ipynb)
- [examples/notebooks/OpenHermesFunctionCalling.ipynb](examples/notebooks/OpenHermesFunctionCalling.ipynb)
- [llama_cpp/llama.py](llama_cpp/llama.py)
- [llama_cpp/llama_types.py](llama_cpp/llama_types.py)

</details>



## Purpose and Scope

This page documents the text completion API provided by the `Llama` class for generating text from prompts. Text completion takes a string or token sequence as input and generates a continuation. For structured chat-based interactions, see [Chat Completion](#4.3). For generating embeddings, see [Embeddings Generation](#4.4). For details on sampling parameters, see [Sampling and Generation Parameters](#4.5).

Sources: [llama_cpp/llama.py:1743-1838](), [llama_cpp/llama.py:1840-1930]()

## Core Methods

The text completion system provides two primary interfaces implemented in `llama_cpp/llama.py`:

| Method | Description | Code Location |
|--------|-------------|---------------|
| `create_completion()` | Main API for text generation with full parameter control | [llama_cpp/llama.py:1743-1838]() |
| `__call__()` | Convenience method that delegates to `create_completion()` | [llama_cpp/llama.py:1840-1930]() |
| `_create_completion()` | Internal implementation handling the generation logic | [llama_cpp/llama.py:1123-1741]() |

Both methods accept the same parameters and return responses in OpenAI-compatible format defined in `llama_types.py`. The `__call__()` method allows using a `Llama` instance as a callable object:

```python
llm = Llama(model_path="model.gguf")
response = llm("The quick brown fox")  # Uses __call__
# Equivalent to:
response = llm.create_completion("The quick brown fox")
```

Sources: [llama_cpp/llama.py:1743-1930](), [llama_cpp/llama_types.py:58-65]()

## Text Completion Pipeline

The complete flow from prompt to response involves multiple stages coordinated by `_create_completion()`.

```mermaid
sequenceDiagram
    participant User
    participant "Llama.create_completion" as LCC
    participant "Llama._create_completion" as LICC
    participant "Llama.tokenize" as LT
    participant "LlamaCache" as LC
    participant "Llama.generate" as LG
    participant "Llama.eval" as LE
    participant "Llama.sample" as LS
    participant "Llama.detokenize" as LD

    User->>LCC: "prompt, parameters"
    LCC->>LICC: "delegate"
    
    LICC->>LT: "prompt text"
    LT-->>LICC: "prompt_tokens"
    
    LICC->>LC: "check cache[prompt_tokens]"
    alt Cache Hit
        LC-->>LICC: "load cached state"
    end
    
    LICC->>LG: "prompt_tokens, sampling params"
    
    loop Until max_tokens or stop condition
        LG->>LE: "batch of tokens"
        LE-->>LG: "updates context"
        LG->>LS: "logits from context"
        LS-->>LG: "next_token"
        
        LG->>LD: "completion_tokens"
        LD-->>LG: "text_chunk"
        
        alt Streaming Mode
            LG-->>LICC: "yield chunk"
            LICC-->>User: "stream response"
        end
        
        alt Stop Sequence Detected
            LG->>LG: "break loop"
        end
    end
    
    LICC->>LC: "save state"
    LICC->>LD: "final completion_tokens"
    LD-->>LICC: "completion_text"
    LICC-->>User: "final response"
```

**Text Completion Execution Flow**

Sources: [llama_cpp/llama.py:1123-1741](), [llama_cpp/llama.py:822-960](), [llama_cpp/llama.py:634-669](), [llama_cpp/llama.py:760-820]()

## Input Processing

### Tokenization

The `_create_completion()` method processes the prompt into tokens before generation begins. It handles both string and pre-tokenized inputs:

- **String prompts**: Tokenized via `self.tokenize()` with special token handling [llama_cpp/llama.py:1163-1164]()
- **Token list prompts**: Used directly, allowing manual control over tokenization [llama_cpp/llama.py:1165-1166]()

The method constructs a complete token sequence including special tokens:

```mermaid
graph LR
    A["bos_tokens<br/>(BOS/CLS)"]
    B["prefix_tokens<br/>(prompt content)"]
    C["suffix_tokens<br/>(for infill)"]
    D["middle_tokens<br/>(infill marker)"]
    E["eos_tokens<br/>(EOS/SEP)"]
    F["prompt_tokens<br/>(final sequence)"]
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    style F stroke-width:4px
```

**Token Sequence Construction**

Special considerations at [llama_cpp/llama.py:1163-1233]():
- **Infill mode**: When `suffix` is provided, tokens are arranged as prefix + suffix + middle (or suffix + prefix + middle if `self.spm_infill` is True) [llama_cpp/llama.py:1193-1233]()
- **BOS/EOS tokens**: Automatically added based on model metadata (`add_bos_token`, `add_eos_token`) [llama_cpp/llama.py:576-612]()
- **Space prefix**: Tokenizer may add leading space based on `tokenizer.ggml.add_space_prefix` metadata [llama_cpp/llama.py:588-591]()

Sources: [llama_cpp/llama.py:1163-1233](), [llama_cpp/llama.py:576-612]()

### Context Window Management

Before generation, the method validates token counts against context limits:

```python
# At lines 1272-1286
if len(prompt_tokens) >= self._n_ctx:
    raise ValueError("Requested tokens exceed context window")

if max_tokens is None or max_tokens <= 0:
    max_tokens = self._n_ctx - len(prompt_tokens)

max_tokens = (
    max_tokens
    if max_tokens + len(prompt_tokens) < self._n_ctx
    else (self._n_ctx - len(prompt_tokens))
)
```

Sources: [llama_cpp/llama.py:1272-1286]()

### Cache Lookup

The system checks `self.cache` for prefix matches to avoid redundant computation:

```python
# At lines 1298-1313
if self.cache:
    try:
        cache_item = self.cache[prompt_tokens]
        cache_prefix_len = Llama.longest_token_prefix(
            cache_item.input_ids.tolist(), prompt_tokens
        )
        eval_prefix_len = Llama.longest_token_prefix(
            self._input_ids.tolist(), prompt_tokens
        )
        if cache_prefix_len > eval_prefix_len:
            self.load_state(cache_item)
    except KeyError:
        pass  # Cache miss
```

Sources: [llama_cpp/llama.py:1298-1313](), [llama_cpp/llama.py:2230-2237]()

## Generation Pipeline

The `generate()` method orchestrates the token-by-token generation process.

```mermaid
graph TB
    A["Llama.generate()<br/>Entry"]
    B["Initialize sampler<br/>_init_sampler()"]
    C["Check KV cache<br/>prefix match"]
    D{"Reset<br/>needed?"}
    E["Llama.reset()<br/>Clear state"]
    F["Llama.eval(tokens)<br/>Process batch"]
    G["Llama.sample(idx)<br/>Get next token"]
    H["yield token"]
    I{"Stopping<br/>condition?"}
    J{"Draft model<br/>enabled?"}
    K["LlamaDraftModel()<br/>Speculative tokens"]
    L["End"]
    
    A --> B
    B --> C
    C --> D
    D -->|Yes| E
    D -->|No| F
    E --> F
    F --> G
    G --> H
    H --> I
    I -->|Continue| J
    J -->|Yes| K
    J -->|No| F
    K --> F
    I -->|Stop| L
    
    style B stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```

**Token Generation Loop**

Sources: [llama_cpp/llama.py:822-960]()

### KV Cache Prefix Optimization

At the start of generation, the method checks for prefix matches with cached tokens:

```python
# At lines 883-899
if reset and self.n_tokens > 0:
    longest_prefix = 0
    for a, b in zip(self._input_ids, tokens[:-1]):
        if a == b:
            longest_prefix += 1
        else:
            break
    if longest_prefix > 0:
        reset = False
        tokens = tokens[longest_prefix:]
        self.n_tokens = longest_prefix
```

Sources: [llama_cpp/llama.py:883-899]()

### Token Evaluation

The `eval()` method processes tokens through the model in batches:

```mermaid
graph LR
    A["tokens<br/>(input sequence)"]
    B["Clear KV cache<br/>for positions"]
    C["Split into<br/>n_batch chunks"]
    D["LlamaBatch<br/>set_batch()"]
    E["LlamaContext<br/>decode()"]
    F["Save tokens<br/>to input_ids"]
    G["Save logits<br/>to scores"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    
    style D stroke-width:2px
    style E stroke-width:2px
```

**Token Evaluation Process**

Key operations at [llama_cpp/llama.py:634-669]():
1. **KV cache management**: Clears positions from `n_tokens` onwards via `llama_cpp.llama_kv_cache_seq_rm` [llama_cpp/llama.py:642]()
2. **Batch processing**: Splits tokens into chunks of size `self.n_batch` [llama_cpp/llama.py:646-651]()
3. **Context update**: Calls `self._ctx.decode(self._batch)` to evaluate [llama_cpp/llama.py:656]()
4. **State saving**: Updates `self.input_ids` and optionally `self.scores` [llama_cpp/llama.py:658-669]()

Sources: [llama_cpp/llama.py:634-669]()

### Token Sampling

The `sample()` method selects the next token using the configured sampling strategy:

```python
# At lines 760-820
def sample(self, top_k, top_p, min_p, typical_p, temp, 
           repeat_penalty, frequency_penalty, presence_penalty,
           tfs_z, mirostat_mode, mirostat_tau, mirostat_eta,
           penalize_nl, logits_processor, grammar, idx):
    if self._sampler is None:
        self._sampler = self._init_sampler(...)
    ridx = idx - self.n_tokens if idx is not None else -1
    token = self._sampler.sample(self._ctx, ridx)
    return token
```

Sources: [llama_cpp/llama.py:760-820](), [llama_cpp/llama.py:671-758]()

### Speculative Decoding

When `self.draft_model` is configured, the generator uses speculative decoding to improve throughput:

```python
# At lines 951-960
if self.draft_model is not None:
    self.input_ids[self.n_tokens : self.n_tokens + len(tokens)] = tokens
    draft_tokens = self.draft_model(
        self.input_ids[: self.n_tokens + len(tokens)]
    )
    tokens.extend(
        draft_tokens.astype(int)[
            : self._n_ctx - self.n_tokens - len(tokens)
        ]
    )
```

Sources: [llama_cpp/llama.py:951-960](), [llama_cpp/llama.py:45]()

## Output Processing

### Detokenization

The `_create_completion()` method converts generated tokens back to text incrementally:

```mermaid
graph TB
    A["completion_tokens<br/>(accumulated)"]
    B["Llama.detokenize()<br/>with prev_tokens"]
    C["Check for<br/>multibyte UTF-8"]
    D{"Incomplete<br/>character?"}
    E["Buffer token"]
    F["Check<br/>stop sequences"]
    G{"Stop found<br/>in text?"}
    H["Truncate at stop"]
    I["Yield/return text"]
    
    A --> B
    B --> C
    C --> D
    D -->|Yes| E
    D -->|No| F
    E --> A
    F --> G
    G -->|Yes| H
    G -->|No| I
    H --> I
```

**Text Detokenization and Stop Detection**

Sources: [llama_cpp/llama.py:1341-1368](), [llama_cpp/llama.py:594-612]()

### Streaming vs Non-Streaming

The `stream` parameter controls output behavior:

| Mode | Behavior | Implementation |
|------|----------|----------------|
| `stream=False` | Returns single `CreateCompletionResponse` | Collects all tokens, yields one final response at [llama_cpp/llama.py:1723-1741]() |
| `stream=True` | Returns iterator of `CreateCompletionStreamResponse` | Yields incremental chunks at [llama_cpp/llama.py:1369-1508]() and [llama_cpp/llama.py:1524-1634]() |

Sources: [llama_cpp/llama.py:1369-1641]()

### Response Structure

Both streaming and non-streaming modes return OpenAI-compatible response objects as defined in `llama_types.py`:

```python
{
    "id": completion_id,           # "cmpl-{uuid}"
    "object": "text_completion",
    "created": created,            # Unix timestamp
    "model": model_name,
    "choices": [{
        "text": text_str,
        "index": 0,
        "logprobs": logprobs_or_none,  # Optional CompletionLogprobs
        "finish_reason": finish_reason  # "length" | "stop"
    }],
    "usage": {
        "prompt_tokens": len(prompt_tokens),
        "completion_tokens": len(completion_tokens),
        "total_tokens": len(prompt_tokens) + len(completion_tokens)
    }
}
```

Sources: [llama_cpp/llama.py:1723-1741](), [llama_cpp/llama_types.py:38-65]()

## Parameters

### Core Parameters

```mermaid
graph TB
    subgraph "Input"
        A["prompt<br/>(str or List[int])"]
        B["suffix<br/>(Optional[str])"]
        C["max_tokens<br/>(Optional[int])"]
    end
    
    subgraph "Sampling"
        D["temperature<br/>(float)"]
        E["top_k<br/>(int)"]
        F["top_p<br/>(float)"]
        G["min_p<br/>(float)"]
        H["typical_p<br/>(float)"]
        I["repeat_penalty<br/>(float)"]
        J["frequency_penalty<br/>(float)"]
        K["presence_penalty<br/>(float)"]
    end
    
    subgraph "Control"
        L["stream<br/>(bool)"]
        M["stop<br/>(List[str])"]
        N["seed<br/>(Optional[int])"]
        O["echo<br/>(bool)"]
    end
    
    subgraph "Advanced"
        P["grammar<br/>(LlamaGrammar)"]
        Q["logits_processor<br/>(LogitsProcessorList)"]
        R["stopping_criteria<br/>(StoppingCriteriaList)"]
        S["logprobs<br/>(Optional[int])"]
        T["logit_bias<br/>(Dict[int,float])"]
    end
```

**Parameter Categories**

Key parameters defined at [llama_cpp/llama.py:1743-1769]():
- **`prompt`**: Input text or token sequence
- **`max_tokens`**: Maximum tokens to generate (default: 16, unlimited if `None` or `<= 0`)
- **`temperature`**: Sampling randomness (0.0 = greedy, higher = more random)
- **`stream`**: Enable incremental response streaming
- **`stop`**: List of strings that halt generation when encountered
- **`echo`**: Include prompt in the response text

Sources: [llama_cpp/llama.py:1743-1769](), [llama_cpp/llama.py:1840-1866]()

### Sampling Parameters

Sampling parameters control probability shaping (`top_k`, `top_p`, `min_p`), repetition penalty (`repeat_penalty`), and Mirostat configuration (`mirostat_mode`). See [Sampling and Generation Parameters](#4.5) for details.

Sources: [llama_cpp/llama.py:671-758]()

## Advanced Features

### Infill Completion

Infill mode generates text to fill a gap between prefix and suffix:

```python
llm.create_completion(
    prompt="def calculate_sum(a, b):\n    ",
    suffix="\n    return result",
    max_tokens=50
)
```

Token arrangement at [llama_cpp/llama.py:1193-1233]():
- Standard: `[BOS] prefix [SUFFIX] suffix [MIDDLE] ... [EOS]`
- SPM infill (`self.spm_infill=True`): `[BOS] suffix prefix [MIDDLE] ... [EOS]`

Sources: [llama_cpp/llama.py:1163-1233]()

### Log Probabilities

When `logprobs` is set to a positive integer, the response includes probability information for generated tokens. Requires `logits_all=True` during initialization [llama_cpp/llama.py:1293-1296](). Computed via `Llama.logits_to_logprobs()` at [llama_cpp/llama.py:2211-2227]().

Sources: [llama_cpp/llama.py:1293-1296](), [llama_cpp/llama.py:1656-1721](), [llama_cpp/llama.py:2211-2227]()

### Stop Sequences

The `stop` parameter accepts string(s) that halt generation when detected [llama_cpp/llama.py:1288-1291](). Truncates text at the first occurrence and sets `finish_reason` to `"stop"` [llama_cpp/llama.py:1362-1367]().

Sources: [llama_cpp/llama.py:1288-1291](), [llama_cpp/llama.py:1362-1367](), [llama_cpp/llama.py:1380-1386]()

### Grammar-Constrained Generation

The `grammar` parameter accepts a `LlamaGrammar` object to constrain output to a specific format (e.g., JSON schema) [llama_cpp/llama.py:1768](), [llama_cpp/llama_grammar.py:1-25]().

Sources: [llama_cpp/llama.py:1768](), [llama_cpp/llama.py:671-758](), [llama_cpp/llama_grammar.py:1-25]()

### Custom Logits Processing & Stopping Criteria

Custom `logits_processor` and `stopping_criteria` allow callable lists to modify score distributions and govern early stopping conditions [llama_cpp/llama.py:2385-2406]().

Sources: [llama_cpp/llama.py:2385-2406](), [llama_cpp/llama.py:691-711](), [llama_cpp/llama.py:936-939]()

## Caching

```mermaid
graph LR
    A["Start<br/>Llama._create_completion"]
    B["Cache Lookup<br/>self.cache[tokens]"]
    C{"Cache<br/>hit?"}
    D["Load State<br/>Llama.load_state()"]
    E["Llama.generate()<br/>Completion"]
    F["Cache Save<br/>self.cache[tokens]"]
    G["Return<br/>Response"]
    
    A --> B
    B --> C
    C -->|Yes| D
    C -->|No| E
    D --> E
    E --> F
    F --> G
```

**Cache Usage in Text Completion**

Sources: [llama_cpp/llama.py:1298-1313](), [llama_cpp/llama.py:1635-1646](), [llama_cpp/llama_cache.py:1-40]()

## Error Handling

| Error | Condition | Line |
|-------|-----------|------|
| `ValueError` | Prompt tokens exceed context window | [llama_cpp/llama.py:1273-1275]() |
| `ValueError` | `logprobs` requested but `logits_all=False` | [llama_cpp/llama.py:1293-1296]() |
| `RuntimeWarning` | Duplicate BOS tokens detected in prompt | [llama_cpp/llama.py:1241-1245]() |

Sources: [llama_cpp/llama.py:1241-1296]()

## Usage Examples

```python
from llama_cpp import Llama

llm = Llama(model_path="model.gguf")

# Simple completion
response = llm("Once upon a time", max_tokens=100)
print(response["choices"][0]["text"])

# Streaming generation
stream = llm.create_completion(
    prompt="Write a poem about AI",
    max_tokens=200,
    stream=True
)
for chunk in stream:
    print(chunk["choices"][0]["text"], end="", flush=True)
```

Sources: [llama_cpp/llama.py:1743-1838]()

---

# Page: Chat Completion

# Chat Completion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/llama.py](llama_cpp/llama.py)
- [llama_cpp/llama_chat_format.py](llama_cpp/llama_chat_format.py)

</details>



## Purpose and Scope

This document describes the chat completion functionality in `llama-cpp-python`, which provides a conversation-based interface for interacting with language models using structured message histories. The `create_chat_completion` method transforms a sequence of messages (with roles like `system`, `user`, `assistant`, `tool`) into appropriately formatted prompts that the underlying model can process based on its specific training template.

For information about text completion without conversation structure, see [Text Completion](4.2). For details on function calling and tool use within chat completions, see [Function Calling](5.3). For multimodal chat with vision models, see [Multimodal Models](5.2).

Sources: [llama_cpp/llama.py:1932-2033](), [llama_cpp/llama_chat_format.py:61-110]()

## Overview

The chat completion system operates as a high-level abstraction over the completion API. It performs the following sequence:
1. Accepts a list of messages with roles.
2. Resolves an appropriate `LlamaChatCompletionHandler` based on the `chat_format` parameter or model metadata.
3. The handler uses a `ChatFormatter` to convert structured messages into a model-specific prompt string.
4. The handler invokes `create_completion` on the `Llama` instance with the formatted prompt.
5. The raw text completion is converted back into an OpenAI-compatible `ChatCompletion` or `ChatCompletionChunk` object.

### Data Flow: Natural Language to Code Entities

The following diagram bridges the conceptual conversation space with the specific code entities in the `llama-cpp-python` library.

**Chat Completion Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserMsg["'What is the capital of France?'"]
        SystemMsg["'You are a helpful assistant.'"]
    end

    subgraph "CodeEntitySpacellama_cppllama.py"
        LlamaClass["class Llama"]
        CCC["Llama.create_chat_completion()"]
        CC["Llama.create_completion()"]
    end

    subgraph "FormattingLogicllama_cppllama_chat_format.py"
        Registry["LlamaChatCompletionHandlerRegistry"]
        Handler["LlamaChatCompletionHandler (Protocol)"]
        Formatter["ChatFormatter (Protocol)"]
        Jinja["Jinja2ChatFormatter"]
    end

    UserMsg & SystemMsg -->|"List[ChatCompletionRequestMessage]"| CCC
    CCC -->|"lookup"| Registry
    Registry -->|"returns"| Handler
    Handler -->|"calls"| Formatter
    Formatter -.->|"renders"| Jinja
    Formatter -->|"returns ChatFormatterResponse"| CC
    CC -->|"generates tokens"| CCC
```

Sources: [llama_cpp/llama.py:1932-2033](), [llama_cpp/llama_chat_format.py:117-153](), [llama_cpp/llama_chat_format.py:555-701]()

## Basic Usage

### Simple Chat Completion
The `create_chat_completion` method is the primary entry point for structured conversations.

```python
from llama_cpp import Llama

llm = Llama(
    model_path="path/to/model.gguf",
    chat_format="llama-3"  # Explicitly set or auto-detected
)

response = llm.create_chat_completion(
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What is the capital of France?"}
    ]
)

print(response["choices"][0]["message"]["content"])
```

### Streaming Chat Completion
Setting `stream=True` returns a generator yielding `CreateChatCompletionStreamResponse` chunks.

```python
stream = llm.create_chat_completion(
    messages=[{"role": "user", "content": "Tell me a story."}],
    stream=True
)

for chunk in stream:
    delta = chunk["choices"][0]["delta"]
    if "content" in delta:
        print(delta["content"], end="", flush=True)
```

Sources: [llama_cpp/llama.py:1932-2033](), [llama_cpp/llama_types.py:110-164]()

## Message Structure

Messages follow the OpenAI chat completion format defined in `llama_cpp/llama_types.py`.

| Role | Purpose | Type |
|------|---------|------|
| `system` | Sets behavior/context | `ChatCompletionRequestSystemMessage` |
| `user` | User input/questions | `ChatCompletionRequestUserMessage` |
| `assistant` | Model responses | `ChatCompletionRequestAssistantMessage` |
| `tool` | Tool call results | `ChatCompletionRequestToolMessage` |
| `function` | Legacy function results | `ChatCompletionRequestFunctionMessage` |

Sources: [llama_cpp/llama_types.py:204-257]()

## Architecture and Implementation

### Handler Resolution
When `create_chat_completion` is called, the library must determine how to format the messages.

1. **Explicit Handler**: If a `chat_handler` was passed to the `Llama` constructor [llama_cpp/llama.py:109](), it is used directly.
2. **Metadata Detection**: If no handler is provided, it looks at `self.chat_format` [llama_cpp/llama.py:108]().
3. **Registry Lookup**: It queries the `LlamaChatCompletionHandlerRegistry` [llama_cpp/llama_chat_format.py:117-153]() to find a handler matching the format name.

### Formatting Logic
The core of the formatting logic resides in `llama_cpp/llama_chat_format.py`.

**Formatting Data Flow**
```mermaid
graph LR
    subgraph "PromptConstruction"
        M["messages"] --> H["Handler"]
        H -->|"uses"| F["Formatter"]
        F -->|"returns"| CFR["ChatFormatterResponse"]
    end

    subgraph "ChatFormatterResponsellama_cppllama_chat_format.py168-179"
        CFR --> P["prompt: str"]
        CFR --> S["stop: Union[str, List[str]]"]
        CFR --> SC["stopping_criteria: Optional[StoppingCriteriaList]"]
    end
```

Sources: [llama_cpp/llama_chat_format.py:168-179](), [llama_cpp/llama_chat_format.py:555-701]()

### Jinja2 Templates
Many modern models (like Llama 3 or Mistral) provide a `tokenizer.chat_template` in their GGUF metadata. `llama-cpp-python` uses `Jinja2ChatFormatter` to render these templates.

```python
# Internal representation of a Jinja2 template for ChatML
CHATML_CHAT_TEMPLATE = "{% for message in messages %}{{'<|im_start|>' + message['role'] + '\n' + message['content'] + '<|im_end|>' + '\n'}}{% endfor %}{% if add_generation_prompt %}{{ '<|im_start|>assistant\n' }}{% endif %}"
```

Sources: [llama_cpp/llama_chat_format.py:44-47](), [llama_cpp/llama_chat_format.py:195-268]()

## Built-in Chat Formats

The library includes pre-registered formats for major model families in `llama_cpp/llama_chat_format.py`:

| Format Name | Source / Style | File Reference |
|-------------|----------------|----------------|
| `llama-2` | `[INST] <<SYS>>...` | [llama_cpp/llama_chat_format.py:990-1014]() |
| `llama-3` | `<|start_header_id|>...` | [llama_cpp/llama_chat_format.py:57-58]() |
| `chatml` | `<|im_start|>...` | [llama_cpp/llama_chat_format.py:44-46]() |
| `mistral-instruct` | `[INST] ... [/INST]` | [llama_cpp/llama_chat_format.py:49-51]() |
| `gemma` | `<start_of_turn>...` | [llama_cpp/llama_chat_format.py:1239-1262]() |

Sources: [llama_cpp/llama_chat_format.py:977-1395]()

## Parameter Reference

The `create_chat_completion` method [llama_cpp/llama.py:1932-2033]() supports a wide range of parameters:

### Core Parameters
- `messages`: List of message objects.
- `max_tokens`: The maximum number of tokens to generate.
- `stream`: Whether to stream the response.
- `stop`: Custom stop sequences.

### Sampling Parameters
These parameters control the token selection process:
- `temperature`: Higher values (e.g., 0.8) make output more random.
- `top_p`: Nucleus sampling.
- `top_k`: Limits vocabulary to top K tokens.
- `min_p`: Minimum probability relative to the most likely token.
- `repeat_penalty`: Prevents the model from repeating the same text.

### Tool and Function Parameters
- `tools`: A list of tools the model may call.
- `tool_choice`: Controls which tool is used.
- `response_format`: Used for constrained output (e.g., `{"type": "json_object"}`).

Sources: [llama_cpp/llama.py:1932-1996](), [llama_cpp/llama_chat_format.py:69-106]()

## Constrained Output (JSON Mode)

When `response_format={"type": "json_object"}` is passed, the chat handler attempts to enforce JSON structure using `LlamaGrammar`.

1. If a `schema` is provided in `response_format`, `LlamaGrammar.from_json_schema` is called to generate a GBNF grammar [llama_cpp/llama_chat_format.py:617-620]().
2. The generated grammar is passed to the underlying `create_completion` call to constrain the sampler.

Sources: [llama_cpp/llama_chat_format.py:617-620](), [llama_cpp/llama_chat_format.py:941-971]()

## Response Conversion

The text generated by the core engine is converted into chat-specific types:
- `_convert_text_completion_to_chat`: For non-streaming responses [llama_cpp/llama_chat_format.py:295-317]().
- `_convert_text_completion_chunks_to_chat`: For streaming responses [llama_cpp/llama_chat_format.py:319-359]().

These functions wrap the raw `text` into a `ChatCompletionResponseMessage` and update the `object` field to `chat.completion` or `chat.completion.chunk`.

Sources: [llama_cpp/llama_chat_format.py:295-376](), [llama_cpp/llama_types.py:110-164]()

---

# Page: Embeddings Generation

# Embeddings Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/llama.py](llama_cpp/llama.py)

</details>



This page documents the embedding generation functionality in `llama-cpp-python`, which allows you to convert text into numerical vector representations for semantic search, similarity tasks, and other embedding-based applications. For text generation capabilities, see [4.2 Text Completion](). For chat-based interactions, see [4.3 Chat Completion]().

## Purpose and Scope

The embedding generation system provides methods to extract dense vector representations from text using the underlying `llama.cpp` model. The system supports:

- Single and batch text embedding.
- Multiple pooling strategies (sequence-level or token-level).
- Optional L2 normalization.
- Automatic truncation and batch management.
- OpenAI-compatible API responses.

Sources: [llama_cpp/llama.py:60-121](), [llama_cpp/llama.py:962-1121]()

## Initialization Requirements

To use embedding generation, the `Llama` class must be instantiated with the `embedding` parameter set to `True` [llama_cpp/llama.py:93](). Additionally, the `pooling_type` parameter controls how embeddings are aggregated [llama_cpp/llama.py:83]().

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `embedding` | `bool` | `False` | Must be `True` to enable embedding generation [llama_cpp/llama.py:93]() |
| `pooling_type` | `int` | `LLAMA_POOLING_TYPE_UNSPECIFIED` | Controls how token embeddings are pooled [llama_cpp/llama.py:83]() |
| `n_ctx` | `int` | `512` | Maximum context size for input tokens [llama_cpp/llama.py:75]() |
| `n_batch` | `int` | `512` | Prompt processing maximum batch size [llama_cpp/llama.py:76]() |

The `pooling_type` parameter accepts values from the `llama_cpp.LLAMA_POOLING_TYPE_*` enum:

- `LLAMA_POOLING_TYPE_NONE`: Returns embeddings for each token individually (3D output).
- `LLAMA_POOLING_TYPE_MEAN`: Returns mean-pooled embedding per sequence (2D output).
- `LLAMA_POOLING_TYPE_CLS`: Returns CLS token embedding per sequence (2D output).
- `LLAMA_POOLING_TYPE_UNSPECIFIED`: Uses model's default pooling strategy.

Sources: [llama_cpp/llama.py:60-121](), [llama_cpp/llama.py:1020-1023]()

### Initialization Diagram

```mermaid
graph TB
    subgraph Initialization
        Init["Llama.__init__"]
        EmbedParam["embedding=True"]
        PoolParam["pooling_type"]
    end
    
    subgraph Validation_Logic
        Check["Runtime_Check_in_Llama_embed"]
        Error["RuntimeError"]
    end
    
    subgraph Public_API
        Embed["Llama.embed"]
        CreateEmbed["Llama.create_embedding"]
    end
    
    Init --> EmbedParam
    Init --> PoolParam
    
    Embed --> Check
    CreateEmbed --> Check
    Check -->|"embedding is False"| Error
    Check -->|"embedding is True"| Embed
```

**Diagram: Initialization Requirements for Embedding Generation**

Sources: [llama_cpp/llama.py:93](), [llama_cpp/llama.py:1024-1027]()

## Core Embedding Methods

The system provides two methods for generating embeddings: `embed()` for direct embedding extraction and `create_embedding()` for OpenAI-compatible responses.

### embed() Method

The `embed()` method is the low-level interface that returns raw embedding vectors [llama_cpp/llama.py:1002-1007]().

**Method Signature:**
```python
def embed(
    self,
    input: Union[str, List[str]],
    normalize: bool = False,
    truncate: bool = True,
    return_count: bool = False,
)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input` | `str` or `List[str]` | Required | Text string(s) to embed. |
| `normalize` | `bool` | `False` | Apply L2 normalization to embeddings. |
| `truncate` | `bool` | `True` | Truncate tokens exceeding `n_batch`. |
| `return_count` | `bool` | `False` | Return token count alongside embeddings. |

**Return Types:**

The return type depends on `pooling_type` and input format:

- **With `LLAMA_POOLING_TYPE_NONE`:** Returns `List[List[List[float]]]` for multiple inputs or `List[List[float]]` for single input (token-level embeddings) [llama_cpp/llama.py:1049-1060]().
- **With other pooling types:** Returns `List[List[float]]` for multiple inputs or `List[float]` for single input (sequence-level embeddings) [llama_cpp/llama.py:1062-1069]().
- **With `return_count=True`:** Returns `Tuple[embeddings, int]` where the integer is the total token count [llama_cpp/llama.py:1120-1121]().

Sources: [llama_cpp/llama.py:1002-1121]()

### create_embedding() Method

The `create_embedding()` method provides an OpenAI-compatible API response format [llama_cpp/llama.py:962-967]().

**Method Signature:**
```python
def create_embedding(
    self, 
    input: Union[str, List[str]], 
    model: Optional[str] = None
) -> CreateEmbeddingResponse
```

Sources: [llama_cpp/llama.py:962-1000]()

## Embedding Generation Pipeline

```mermaid
sequenceDiagram
    participant User as "User"
    participant CreateEmbed as "Llama.create_embedding"
    participant Embed as "Llama.embed"
    participant Batch as "LlamaBatch"
    participant Context as "LlamaContext"
    participant LLAMA as "llama_cpp (C API)"
    
    User->>CreateEmbed: "input text(s)"
    CreateEmbed->>Embed: "forward call"
    
    Embed->>Embed: "validate self.embedding=True"
    
    alt "embedding=False"
        Embed-->>User: "RuntimeError"
    end
    
    Embed->>Batch: "reset()"
    
    loop "For each input text"
        Embed->>Embed: "tokenize(text)"
        
        alt "tokens > n_batch and truncate=True"
            Embed->>Embed: "truncate to n_batch"
        end
        
        alt "batch full"
            Embed->>Context: "llama_kv_self_clear()"
            Embed->>LLAMA: "llama_decode(batch)"
            Embed->>LLAMA: "llama_get_embeddings/_seq()"
            Embed->>Batch: "reset()"
        end
        
        Embed->>Batch: "add_sequence(tokens)"
    end
    
    Embed->>LLAMA: "llama_decode(batch)"
    Embed->>LLAMA: "llama_get_embeddings/_seq()"
    
    alt "normalize=True"
        Embed->>Embed: "internals.normalize_embedding()"
    end
    
    Embed->>Context: "llama_kv_self_clear()"
    
    Embed-->>CreateEmbed: "embeddings"
    CreateEmbed-->>User: "CreateEmbeddingResponse"
```

**Diagram: Embedding Generation Sequence**

Sources: [llama_cpp/llama.py:962-1000](), [llama_cpp/llama.py:1002-1121]()

## Pooling Strategies

The `pooling_type` determines how token embeddings are aggregated into sequence embeddings. This logic is handled during the decoding loop.

```mermaid
graph TB
    subgraph Token_Embeddings
        TokenEmbed["TokenEmbeddings_[n_tokens_x_n_embd]"]
    end
    
    subgraph Pooling_Type_Decision
        PoolType["self.pooling_type"]
    end
    
    subgraph LLAMA_POOLING_TYPE_NONE
        NoneGet["llama_get_embeddings"]
        NoneLoop["Iterate_through_tokens"]
        NoneOutput["List[List[float]]"]
    end
    
    subgraph Sequence_Pooling
        SeqGet["llama_get_embeddings_seq"]
        SeqOutput["List[float]"]
    end
    
    TokenEmbed --> PoolType
    
    PoolType -->|"NONE"| NoneGet
    NoneGet --> NoneLoop
    NoneLoop --> NoneOutput
    
    PoolType -->|"MEAN/CLS/etc"| SeqGet
    SeqGet --> SeqOutput
```

**Diagram: Pooling Strategy Flow**

Sources: [llama_cpp/llama.py:1020-1023](), [llama_cpp/llama.py:1049-1069]()

### Implementation Details

**For `LLAMA_POOLING_TYPE_NONE`:**
The system iterates through the pointer returned by `llama_get_embeddings` for each token position [llama_cpp/llama.py:1049-1056]().

**For other pooling types:**
The system uses `llama_get_embeddings_seq` to retrieve the pooled vector for a specific sequence ID [llama_cpp/llama.py:1062-1066]().

Sources: [llama_cpp/llama.py:1049-1069]()

## Batch Processing

The embedding system manages batching to handle multiple inputs and long sequences efficiently using an internal `LlamaBatch` [llama_cpp/llama.py:1071-1108]().

### Batch Management Logic

1. **Tokenization**: Input is converted to tokens. If `truncate=True` and tokens exceed `n_batch`, they are sliced [llama_cpp/llama.py:1082-1086]().
2. **Capacity Check**: If adding the current sequence would exceed `n_batch`, the current batch is processed (decoded) and cleared before adding the new sequence [llama_cpp/llama.py:1092-1096]().
3. **Sequence Addition**: Tokens are added to the batch via `batch.add_sequence` [llama_cpp/llama.py:1098-1101]().
4. **Final Decode**: Any remaining sequences in the batch are decoded after the loop finishes [llama_cpp/llama.py:1108]().

Sources: [llama_cpp/llama.py:1078-1108]()

## Normalization

When `normalize=True`, embeddings are L2-normalized using `llama_cpp._internals.normalize_embedding` [llama_cpp/llama.py:1057-1060](), [llama_cpp/llama.py:1067-1068]().

L2 normalization ensures that all embedding vectors have unit length, which is critical for similarity calculations where magnitude should not influence the result.

Sources: [llama_cpp/llama.py:1057-1068]()

## Code Entity Relationships

```mermaid
graph TB
    subgraph High_Level_API
        LlamaClass["Llama (llama_cpp/llama.py)"]
        CreateEmbed["Llama.create_embedding"]
        Embed["Llama.embed"]
    end
    
    subgraph Internal_State
        LlamaBatch["LlamaBatch (llama_cpp/_internals.py)"]
        LlamaContext["LlamaContext (llama_cpp/_internals.py)"]
        Tokenizer["LlamaTokenizer (llama_cpp/llama_tokenizer.py)"]
    end
    
    subgraph C_API_Bindings
        LLAMA_C["llama_cpp/llama_cpp.py"]
        Decode["llama_decode"]
        GetEmbed["llama_get_embeddings"]
        GetEmbedSeq["llama_get_embeddings_seq"]
        KVClear["llama_kv_self_clear"]
    end
    
    LlamaClass --> CreateEmbed
    CreateEmbed --> Embed
    
    Embed --> Tokenizer
    Embed --> LlamaBatch
    Embed --> LlamaContext
    
    LlamaBatch --> LLAMA_C
    LlamaContext --> LLAMA_C
    
    Embed --> Decode
    Embed --> GetEmbed
    Embed --> GetEmbedSeq
    Embed --> KVClear
```

**Diagram: Code Entity Dependencies for Embedding Generation**

Sources: [llama_cpp/llama.py:962-1121](), [llama_cpp/llama.py:41-42](), [llama_cpp/llama.py:50]()

## Performance and State Management

### Context Clearing
The KV cache is cleared before and after each batch using `llama_cpp.llama_kv_self_clear()` [llama_cpp/llama.py:1044](), [llama_cpp/llama.py:1115](). This ensures that the embedding generation for one sequence does not interfere with another via the attention mechanism.

### Performance Timing
If `verbose=True`, the system tracks performance:
- `llama_cpp.llama_perf_context_reset()` is called before processing [llama_cpp/llama.py:1030]().
- `llama_cpp.llama_perf_context_print()` is called after all sequences are embedded [llama_cpp/llama.py:1111]().

### Error Handling
- **RuntimeError**: Raised if `embed()` is called but the model was not initialized with `embedding=True` [llama_cpp/llama.py:1025-1027]().
- **ValueError**: Raised if a single input's token count exceeds `n_batch` and `truncate=False` [llama_cpp/llama.py:1088-1090]().

Sources: [llama_cpp/llama.py:1024-1121]()

---

# Page: Sampling and Generation Parameters

# Sampling and Generation Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/_internals.py](llama_cpp/_internals.py)
- [llama_cpp/llama.py](llama_cpp/llama.py)

</details>



This page documents the sampling and generation parameters available in `llama-cpp-python`, which control how the model selects tokens during text generation. These parameters affect the randomness, diversity, and coherence of generated text.

**Scope:** This page covers the parameters passed to text generation methods (`create_completion`, `generate`, `sample`) that control token selection behavior. For information about model initialization parameters, see [4.1 Initialization and Configuration](). For grammar-based constrained generation, see [6.1 Grammar-Based Generation]().

## Sampling Architecture Overview

Token sampling in `llama-cpp-python` uses a **sampler chain** architecture, where multiple sampling operations are applied sequentially to transform the raw logits into a probability distribution from which the next token is selected. This is primarily managed by the `LlamaSampler` class and `_init_sampler` logic implemented in `llama_cpp/_internals.py` [llama_cpp/_internals.py:644-856]() and `llama_cpp/llama.py` [llama_cpp/llama.py:671-758]().

### Sampler Chain Flow

The following diagram illustrates the sequence of operations within a standard sampling chain as constructed by the `_init_sampler` method of the `Llama` class.

```mermaid
graph TB
    RawLogits["RawLogits<br/>(llama_get_logits)"]
    CustomProc["CustomLogitsProcessors<br/>(logits_processor)"]
    PenaltySamp["PenaltySampler<br/>(llama_sampler_init_penalties)"]
    GrammarSamp["GrammarSampler<br/>(llama_sampler_init_grammar)"]
    FilterSamp["FilteringSamplers<br/>(top_k, top_p, min_p, typical_p)"]
    TempSamp["TemperatureScaling<br/>(llama_sampler_init_temp)"]
    DistSamp["DistributionSampler<br/>(llama_sampler_init_dist)"]
    SelectedToken["SelectedToken<br/>(llama_sampler_sample)"]
    
    RawLogits --> CustomProc
    CustomProc --> PenaltySamp
    PenaltySamp --> GrammarSamp
    GrammarSamp --> FilterSamp
    FilterSamp --> TempSamp
    TempSamp --> DistSamp
    DistSamp --> SelectedToken
    
    MirostatSamp["MirostatSampler<br/>(llama_sampler_init_mirostat)"]
    GreedySamp["GreedySampler<br/>(llama_sampler_init_greedy)"]
    SoftmaxSamp["SoftmaxSampler<br/>(llama_sampler_init_softmax)"]
    
    RawLogits -.->|"mirostat_mode=1,2"| MirostatSamp
    MirostatSamp --> SelectedToken
    RawLogits -.->|"temp=0.0"| GreedySamp
    GreedySamp --> SelectedToken
    RawLogits -.->|"temp<0.0"| SoftmaxSamp
    SoftmaxSamp --> SelectedToken
```

**Sources:** [llama_cpp/llama.py:671-758](), [llama_cpp/_internals.py:644-856]()

The sampler chain is constructed in `_init_sampler` [llama_cpp/llama.py:671-758]() and consists of multiple sequential stages:

1.  **Logits Preprocessing:** Custom `logits_processor` callables and repetition penalties are applied.
2.  **Grammar Filtering:** If a `LlamaGrammar` is provided, invalid token indices are masked via `llama_sampler_init_grammar` [llama_cpp/_internals.py:707-711]().
3.  **Probability Filtering:** Strategies like `top_k`, `top_p`, and `min_p` reduce the candidate token pool [llama_cpp/_internals.py:679-693]().
4.  **Temperature Scaling:** Adjusts the distribution sharpness via `llama_sampler_init_temp` [llama_cpp/_internals.py:674-676]().
5.  **Token Selection:** The final token is sampled using distribution or greedy samplers [llama_cpp/_internals.py:667-672]().

Sources: [llama_cpp/llama.py:671-758](), [llama_cpp/_internals.py:644-856]()

---

## Core Sampling Parameters

These parameters control the fundamental behavior of token selection within completion methods [llama_cpp/llama.py:1123-1149]().

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `temperature` | float | 0.8 | -1.0 to ∞ | Controls randomness. Higher = more random, 0 = greedy, <0 = special mode. |
| `top_k` | int | 40 | 0 to n_vocab | Keeps only top-k most likely tokens. 0 = disabled. |
| `top_p` | float | 0.95 | 0.0 to 1.0 | Nucleus sampling: keeps tokens with cumulative probability ≤ top_p. |
| `min_p` | float | 0.05 | 0.0 to 1.0 | Keeps tokens with probability ≥ min_p × max_probability. |
| `typical_p` | float | 1.0 | 0.0 to 1.0 | Locally typical sampling. 1.0 = disabled. |

Sources: [llama_cpp/llama.py:1123-1149](), [llama_cpp/_internals.py:538-563]()

### Temperature and Mode Selection

The `temperature` value determines which specific `LlamaSampler` chain branch is initialized in `_init_sampler` [llama_cpp/llama.py:728-757]().

```mermaid
graph LR
    TempCheck["temperature"]
    
    NegTemp["temp < 0.0"]
    ZeroTemp["temp = 0.0"]
    PosTemp["temp > 0.0"]
    
    SoftmaxNode["add_softmax<br/>add_dist"]
    GreedyNode["add_greedy"]
    FilterChain["FilteringChain<br/>add_temp<br/>add_dist"]
    
    TempCheck --> NegTemp
    TempCheck --> ZeroTemp
    TempCheck --> PosTemp
    
    NegTemp --> SoftmaxNode
    ZeroTemp --> GreedyNode
    PosTemp --> FilterChain
```

-   **temp > 0:** Standard sampling with scaled logits via `llama_sampler_init_temp` [llama_cpp/_internals.py:674-676]().
-   **temp = 0:** Greedy sampling via `llama_sampler_init_greedy` [llama_cpp/_internals.py:667-669]().
-   **temp < 0:** Applies softmax normalization followed by distribution sampling without temperature scaling [llama_cpp/llama.py:754-757]().

Sources: [llama_cpp/llama.py:728-757](), [llama_cpp/_internals.py:667-676]()

### Filtering Strategies

-   **Top-K:** Restricts the candidate pool to the $K$ most likely tokens [llama_cpp/_internals.py:679-681]().
-   **Top-P (Nucleus):** Selects the smallest set of tokens whose cumulative probability exceeds `top_p` [llama_cpp/_internals.py:683-685]().
-   **Min-P:** Filters tokens based on a relative threshold compared to the most likely token probability [llama_cpp/_internals.py:687-689]().
-   **Typical Sampling:** Filters tokens based on their information content (entropy) [llama_cpp/_internals.py:691-693]().

Sources: [llama_cpp/_internals.py:679-693]()

---

## Penalty Parameters

Penalties discourage repetition by modifying token logits based on the `last_n_tokens_size` history buffer [llama_cpp/llama.py:100]().

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `repeat_penalty` | float | 1.1 | 0.0 to ∞ | Multiplicative penalty for tokens present in context. |
| `frequency_penalty` | float | 0.0 | -2.0 to 2.0 | Additive penalty proportional to token occurrence count. |
| `presence_penalty` | float | 0.0 | -2.0 to 2.0 | Additive penalty if token appears at least once in context. |

Sources: [llama_cpp/llama.py:713-723](), [llama_cpp/_internals.py:751-764]()

### Penalty Application Logic

Penalties are bound to the sampler chain via `llama_sampler_init_penalties` [llama_cpp/_internals.py:751-764]().

```mermaid
graph TB
    ContextHistory["LastNTokensBuffer<br/>(last_n_tokens_size)"]
    
    RepeatPenalty["RepeatPenalty<br/>(multiplicative)"]
    FreqPenalty["FrequencyPenalty<br/>(additive)"]
    PresPenalty["PresencePenalty<br/>(additive)"]
    
    ModifiedLogits["ModifiedLogits"]
    
    ContextHistory --> RepeatPenalty
    ContextHistory --> FreqPenalty
    ContextHistory --> PresPenalty
    
    RepeatPenalty --> ModifiedLogits
    FreqPenalty --> ModifiedLogits
    PresPenalty --> ModifiedLogits
    
    Formula1["logit = logit / repeat_penalty"]
    Formula2["logit = logit - (count * freq_penalty)"]
    Formula3["logit = logit - presence_penalty"]
    
    RepeatPenalty -.-> Formula1
    FreqPenalty -.-> Formula2
    PresPenalty -.-> Formula3
```

Sources: [llama_cpp/_internals.py:751-764]()

---

## Advanced Sampling Methods

### Mirostat Sampling

Mirostat is an adaptive algorithm that maintains text perplexity around a target value `mirostat_tau` [llama_cpp/llama.py:734-748]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mirostat_mode` | int | 0 | 0 = off, 1 = Mirostat v1, 2 = Mirostat v2. |
| `mirostat_tau` | float | 5.0 | Target perplexity. |
| `mirostat_eta` | float | 0.1 | Learning rate for adaptation. |

When enabled via `mirostat_mode`, it replaces the standard filtering chain with `llama_sampler_init_mirostat` [llama_cpp/llama.py:734-748]().

Sources: [llama_cpp/llama.py:734-748]()

### XTC and DRY Sampling

-   **XTC (eXclude Top Choices):** Temporarily excludes top tokens to force diversity via `llama_sampler_init_xtc` [llama_cpp/_internals.py:703-705]().
-   **DRY (Don't Repeat Yourself):** Penalizes sequence repetition rather than single tokens [llama_cpp/_internals.py:766-791](). It uses parameters like `dry_multiplier`, `dry_base`, and `dry_allowed_length`.

Sources: [llama_cpp/_internals.py:703-791]()

---

## Custom Sampling Implementation

### Logits Processors

Users can provide a list of `logits_processor` callables to completion methods [llama_cpp/llama.py:1146](). These are integrated into the sampler chain via custom wrapper callbacks [llama_cpp/llama.py:686-711]().

```python
# Signature for LogitsProcessor
Callable[[npt.NDArray[np.intc], npt.NDArray[np.single]], npt.NDArray[np.single]]
```

### Logit Bias

The `logit_bias` parameter [llama_cpp/llama.py:1145]() allows manual adjustment of specific token logit values. It is implemented via specialized C API sampler initializers [llama_cpp/_internals.py:793-809]().

Sources: [llama_cpp/llama.py:1145-1146](), [llama_cpp/_internals.py:793-809]()

---

## Code Entity Mapping: Sampling Chain

The following diagram maps the high-level Python sampling wrapper methods to their underlying `llama_cpp` C-binding functions.

```mermaid
graph LR
    subgraph "PythonLlamaSampler"
        P1["add_greedy<br/>(_internals.py)"]
        P2["add_temp<br/>(_internals.py)"]
        P3["add_top_k<br/>(_internals.py)"]
        P4["add_penalties<br/>(_internals.py)"]
        P5["add_grammar<br/>(_internals.py)"]
    end

    subgraph "CAPIFFI (llama_cpp.py)"
        C1["llama_sampler_init_greedy"]
        C2["llama_sampler_init_temp"]
        C3["llama_sampler_init_top_k"]
        C4["llama_sampler_init_penalties"]
        C5["llama_sampler_init_grammar"]
    end

    P1 --> C1
    P2 --> C2
    P3 --> C3
    P4 --> C4
    P5 --> C5
```

Sources: [llama_cpp/_internals.py:667-764](), [llama_cpp/llama_cpp.py:143-231]()

---

## Generation and Stopping

The `generate` method [llama_cpp/llama.py:822-961]() manages the iterative execution loop:
1.  Evaluating prompt tokens against the context.
2.  Initializing the sampler chain via `_init_sampler` [llama_cpp/llama.py:671-758]().
3.  Sampling a token using `self._sampler.sample` [llama_cpp/llama.py:863]().
4.  Checking stopping criteria and stop strings [llama_cpp/llama.py:936-939]().
5.  Updating the KV cache and internal input state.

Sources: [llama_cpp/llama.py:671-961](), [llama_cpp/_internals.py:829-840]()

---

# Page: State Management and Caching

# State Management and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/_logger.py](llama_cpp/_logger.py)
- [llama_cpp/llama.py](llama_cpp/llama.py)
- [llama_cpp/llama_cache.py](llama_cpp/llama_cache.py)
- [llama_cpp/llama_grammar.py](llama_cpp/llama_grammar.py)
- [llama_cpp/llama_tokenizer.py](llama_cpp/llama_tokenizer.py)
- [tests/test_llama_grammar.py](tests/test_llama_grammar.py)

</details>



This document covers state management and caching mechanisms in the `Llama` class. These features optimize inference performance by avoiding redundant computation when processing similar or related prompts.

**Scope:** This page focuses on internal state tracking (`n_tokens`, `input_ids`, `scores`), KV cache prefix matching, state persistence methods (`save_state`, `load_state`), and cache implementations (`LlamaRAMCache`, `LlamaDiskCache`). For information about sampling state and parameters, see [Sampling and Generation Parameters](4.5). For context parameters like `n_ctx` and batch processing, see [Initialization and Configuration](4.1).

---

## State Tracking Components

The `Llama` class maintains internal state that tracks the model's current evaluation context. This state consists of token history, logits, and metadata about how many tokens have been processed.

### Core State Attributes

```mermaid
graph TB
    subgraph "Llama Class State Tracking [llama_cpp/llama.py]"
        A["n_tokens: int<br/>Current token count"]
        B["input_ids: NDArray[np.intc]<br/>Token history array<br/>Shape: (n_ctx,)"]
        C["scores: NDArray[np.single]<br/>Logits history<br/>Shape: (n_ctx|n_batch, n_vocab)"]
        D["_ctx: LlamaContext<br/>Native context wrapper"]
        E["cache: Optional[BaseLlamaCache]<br/>External cache instance"]
    end
    
    subgraph "Properties / Methods"
        F["_input_ids<br/>Returns input_ids[:n_tokens]"]
        G["_scores<br/>Returns scores[:n_tokens, :]"]
        H["eval_tokens<br/>Returns deque of tokens"]
        I["eval_logits<br/>Returns deque of logits"]
    end
    
    A --> F
    B --> F
    A --> G
    C --> G
    F --> H
    G --> I
    D --> J["KV cache in native memory"]
```

**Sources:**
- [llama_cpp/llama.py:460-464]()
- [llama_cpp/llama.py:558-574]()

The `n_tokens` counter tracks how many tokens have been processed. The `input_ids` array stores the token sequence, while `scores` stores the corresponding logits. The actual key-value cache resides in native memory managed by `LlamaContext` [llama_cpp/llama.py:460-464]().

### State Reset and Clearing

```mermaid
graph LR
    A["reset() [llama_cpp/llama.py]"] --> B["Set self.n_tokens = 0"]
    C["eval(tokens) [llama_cpp/llama.py]"] --> D["self._ctx.kv_cache_seq_rm(-1, self.n_tokens, -1)"]
    D --> E["Clear KV cache from n_tokens onwards"]
```

**Sources:**
- [llama_cpp/llama.py:630-632]()
- [llama_cpp/llama.py:640]()

The `reset()` method zeros the token counter but does not clear the native KV cache [llama_cpp/llama.py:630-632](). Cache clearing happens in `eval()` before processing new tokens, using `_ctx.kv_cache_seq_rm()` to remove cache entries from the current position onward [llama_cpp/llama.py:640]().

---

## KV Cache Prefix Matching

When generating text, the `Llama` class automatically detects when a new prompt shares a prefix with the previously evaluated sequence. This allows reusing cached computations instead of re-evaluating the shared prefix.

### Prefix Match Detection Algorithm

```mermaid
sequenceDiagram
    participant User
    participant generate as "generate() [llama_cpp/llama.py]"
    participant State as "self._input_ids"
    participant KVCache as "Native KV Cache"
    
    User->>generate: generate(tokens, reset=True)
    
    alt n_tokens > 0 and reset=True
        generate->>State: Compare tokens with _input_ids
        Note over generate,State: Find longest_prefix where<br/>tokens[i] == _input_ids[i]
        
        alt longest_prefix > 0
            generate->>generate: Set reset=False
            generate->>generate: tokens = tokens[longest_prefix:]
            generate->>generate: n_tokens = longest_prefix
            Note over generate: Skip prefix evaluation,<br/>reuse existing KV cache
        end
    end
    
    generate->>KVCache: Evaluate remaining tokens
```

**Sources:**
- [llama_cpp/llama.py:882-899]()

The prefix matching logic in `generate()` compares incoming tokens against `_input_ids` [llama_cpp/llama.py:882-899]():

| Condition | Action | Benefit |
|-----------|--------|---------|
| `longest_prefix > 0` | Skip prefix evaluation, adjust `n_tokens` | Avoids redundant computation |
| `longest_prefix == 0` | Full reset and evaluation | Necessary for unrelated prompts |
| `reset == False` | Append to existing state | Continues previous generation |

This optimization is particularly effective for:
- Chat applications where each turn extends the conversation history.
- Few-shot prompting with a fixed prefix.
- Iterative refinement of prompts.

---

## State Persistence

The `Llama` class provides methods to save and restore the complete model state, including the KV cache. This enables advanced use cases like state checkpointing and branching.

### LlamaState Object

```mermaid
graph TB
    subgraph "LlamaState Structure [llama_cpp/llama.py]"
        A["llama_state: bytes<br/>Serialized native state"]
        B["llama_state_size: int<br/>Size in bytes"]
        C["input_ids: NDArray<br/>Token sequence"]
        D["scores: NDArray<br/>Logits history"]
        E["n_tokens: int<br/>Token count"]
    end
    
    A --> F["Native KV cache data"]
    C --> G["Python-side token tracking"]
    D --> H["Python-side logits"]
```

**Sources:**
- [llama_cpp/llama.py:535-555]()

### Save and Load Flow

The state includes both Python-managed arrays (`input_ids`, `scores`) and native memory (KV cache). The native portion is serialized using native llama.cpp state functions wrapped in `LlamaContext`.

**Sources:**
- [llama_cpp/llama.py:1269-1411]()
- [tests/test_llama.py:217-243]()

---

## Cache Implementations

The library provides two cache implementations in `llama_cache.py` that store `LlamaState` objects for reuse across multiple inference calls. Caches use token sequences as keys and implement prefix matching to find the longest applicable cached state.

### Cache Class Hierarchy

```mermaid
classDiagram
    class BaseLlamaCache {
        <<abstract>>
        +capacity_bytes: int
        +cache_size: int*
        +_find_longest_prefix_key(key)*
        +__getitem__(key)*
        +__contains__(key)*
        +__setitem__(key, value)*
    }
    
    class LlamaRAMCache {
        +cache_state: OrderedDict
        +cache_size: int
        +_find_longest_prefix_key(key)
        +__getitem__(key)
        +__contains__(key)
        +__setitem__(key, value)
    }
    
    class LlamaDiskCache {
        +cache: diskcache.Cache
        +cache_dir: str
        +cache_size: int
        +_find_longest_prefix_key(key)
        +__getitem__(key)
        +__contains__(key)
        +__setitem__(key, value)
    }
    
    BaseLlamaCache <|-- LlamaRAMCache
    BaseLlamaCache <|-- LlamaDiskCache
    
    LlamaRAMCache --> "OrderedDict~Tuple[int], LlamaState~" : stores
    LlamaDiskCache --> "diskcache.Cache" : uses
```

**Sources:**
- [llama_cpp/llama_cache.py:17-47]()
- [llama_cpp/llama_cache.py:49-101]()
- [llama_cpp/llama_cache.py:104-155]()

### LlamaRAMCache

In-memory cache using Python's `OrderedDict`. Implements LRU eviction when capacity is exceeded.

| Feature | Implementation |
|---------|----------------|
| Storage | `OrderedDict[Tuple[int, ...], LlamaState]` [llama_cpp/llama_cache.py:55]() |
| Capacity | Configurable bytes, default `2 << 30` (2 GiB) [llama_cpp/llama_cache.py:52]() |
| Eviction | LRU - removes oldest when over capacity [llama_cpp/llama_cache.py:96-97]() |
| Prefix Match | Iterates all keys, finds longest common prefix [llama_cpp/llama_cache.py:63-77]() |

**Sources:**
- [llama_cpp/llama_cache.py:49-98]()
- [llama_cpp/llama.py:614-620]()

### LlamaDiskCache

Persistent cache using the `diskcache` library. States survive process restarts.

| Feature | Implementation |
|---------|----------------|
| Storage | `diskcache.Cache` (SQLite-backed) [llama_cpp/llama_cache.py:111]() |
| Capacity | Configurable bytes, default `2 << 30` (2 GiB) [llama_cpp/llama_cache.py:108]() |
| Eviction | Manual iteration and deletion when over capacity [llama_cpp/llama_cache.py:152-154]() |
| Prefix Match | Iterates all keys using `cache.iterkeys()` [llama_cpp/llama_cache.py:123-128]() |
| Location | `.cache/llama_cache` by default [llama_cpp/llama_cache.py:108]() |

**Sources:**
- [llama_cpp/llama_cache.py:104-155]()

### Prefix Matching in Caches

Both cache implementations use `_find_longest_prefix_key()` to match partial prompts:

```mermaid
graph TB
    A["cache[new_tokens]"] --> B["_find_longest_prefix_key(new_tokens)"]
    B --> C["Iterate all cached keys"]
    C --> D["For each key: Llama.longest_token_prefix(key, new_tokens)"]
    D --> E["Track key with longest prefix"]
    E --> F["Return best_key or None"]
    F --> G["Load state from best_key"]
    G --> H["Continue evaluation from prefix_len"]
```

**Sources:**
- [llama_cpp/llama_cache.py:63-77]()
- [llama_cpp/llama_cache.py:117-128]()

The `longest_token_prefix()` static method (referenced in [llama_cpp/llama_cache.py:70]()) compares two token sequences element-by-element and returns the length of the matching prefix. This allows the cache to return a state even when the exact key doesn't exist, as long as a prefix matches.

---

## Usage Patterns

### Basic State Management

```python
from llama_cpp import Llama

llm = Llama(model_path="model.gguf", n_ctx=2048)

# Initial generation
response1 = llm("Once upon a time")

# State is maintained in llm.n_tokens, llm.input_ids
# Next call with shared prefix will reuse KV cache

# Explicit reset
llm.reset()  # Clears n_tokens to 0
```

**Sources:**
- [llama_cpp/llama.py:630-632]()
- [llama_cpp/llama.py:882-899]()

### RAM Cache Setup

```python
from llama_cpp import Llama, LlamaRAMCache

# Create cache with 1 GiB capacity
cache = LlamaRAMCache(capacity_bytes=1024 * 1024 * 1024)

llm = Llama(model_path="model.gguf")
llm.set_cache(cache)

# First call with this prompt evaluates fully
llm("System prompt: You are a helpful assistant.")

# Subsequent calls with same/similar prefix reuse cached state
llm("System prompt: You are a helpful assistant. User: Hello")
```

**Sources:**
- [llama_cpp/llama.py:614-620]()
- [llama_cpp/llama_cache.py:49-98]()

---

## Performance Considerations

| Scenario | Optimization Strategy |
|----------|----------------------|
| Chat applications | Enable prefix matching via `reset=True` (default) in `generate()` [llama_cpp/llama.py:882-899]() |
| Repeated system prompts | Use `LlamaRAMCache` to avoid re-evaluation [llama_cpp/llama_cache.py:49]() |
| Development/testing | Use `LlamaDiskCache` for cross-session persistence [llama_cpp/llama_cache.py:104]() |
| Memory-constrained | Reduce `capacity_bytes` or use `LlamaDiskCache` [llama_cpp/llama_cache.py:20]() |

**Key Performance Notes:**

- **Prefix matching** happens automatically in `generate()` when `reset=True` and `n_tokens > 0` [llama_cpp/llama.py:882-899]().
- **Cache lookup** is O(n) where n = number of cached states (iterates to find longest prefix) [llama_cpp/llama_cache.py:73-77]().
- **LlamaRAMCache** is faster but volatile; **LlamaDiskCache** is persistent but slower.
- State size depends on `n_ctx` and model architecture (includes full KV cache).

**Sources:**
- [llama_cpp/llama.py:882-899]()
- [llama_cpp/llama_cache.py:63-77]()
- [llama_cpp/llama_cache.py:117-128]()

---

# Page: Chat System

# Chat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/llama_chat_format.py](llama_cpp/llama_chat_format.py)

</details>



## Purpose and Scope

The Chat System provides a flexible architecture for formatting conversation messages and generating chat completions with various model-specific formats. This system handles:

- **Message formatting**: Converting OpenAI-style chat messages into model-specific prompt formats using templates or dedicated logic [llama_cpp/llama_chat_format.py:166-191]().
- **Chat completion handlers**: End-to-end processing of chat requests with sampling parameters and streaming support [llama_cpp/llama_chat_format.py:61-109]().
- **Multimodal support**: Integration of vision models for processing images alongside text through specialized multimodal handlers [llama_cpp/llama_chat_format.py:2659-2709]().
- **Function calling**: Structured output generation for tool use and function calls, often leveraging grammar-constrained generation [llama_cpp/llama_chat_format.py:1401-1430]().

For text generation details, see [High-Level API (Llama Class)](#4). For grammar-based structured output, see [Grammar-Based Generation](#6.1). For server-side chat endpoint implementation, see [API Endpoints](#7.2).

Sources: [llama_cpp/llama_chat_format.py:61-191](), [llama_cpp/llama_chat_format.py:1401-1430](), [llama_cpp/llama_chat_format.py:2659-2709]()

## Architecture Overview

The chat system uses a two-layer architecture separating formatting logic from completion logic. It bridges the gap between structured conversation messages and the raw prompt strings required by the underlying model.

### System Mapping: Logic to Code Entities

```mermaid
graph TB
    subgraph "Handler Layer (Code Entity Space)"
        Handler["LlamaChatCompletionHandler"]
        Registry["LlamaChatCompletionHandlerRegistry"]
        HandlerFn["chat_formatter_to_chat_completion_handler"]
    end
    
    subgraph "Formatter Layer (Natural Language Space to Prompt)"
        Formatter["ChatFormatter"]
        Jinja2["Jinja2ChatFormatter"]
        Response["ChatFormatterResponse"]
    end
    
    subgraph "Specialized Implementations"
        Llava["Llava15ChatHandler"]
        FuncV3["functionary_v3_chat_handler"]
        ChatML["format_chatml"]
        Llama3["format_llama3"]
    end
    
    Registry -->|"stores"| Handler
    HandlerFn -->|"returns"| Handler
    Formatter -->|"called by"| HandlerFn
    Jinja2 -.->|"implements"| Formatter
    ChatML -.->|"implements"| Formatter
    
    Llava -.->|"implements"| Handler
    FuncV3 -.->|"implements"| Handler
    
    Formatter -->|"produces"| Response
```

Sources: [llama_cpp/llama_chat_format.py:61-110](), [llama_cpp/llama_chat_format.py:116-153](), [llama_cpp/llama_chat_format.py:180-192](), [llama_cpp/llama_chat_format.py:2659-2665]()

### Key Components

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| `LlamaChatCompletionHandler` | Protocol | Defines interface for complete chat processing (messages in, completion out) | [llama_cpp/llama_chat_format.py:61-109]() |
| `ChatFormatter` | Protocol | Defines interface for converting messages to raw prompt strings | [llama_cpp/llama_chat_format.py:180-191]() |
| `LlamaChatCompletionHandlerRegistry` | Singleton | Central registry for all chat handlers, accessed via `get_chat_completion_handler` | [llama_cpp/llama_chat_format.py:116-146]() |
| `Jinja2ChatFormatter` | Class | Uses Jinja2 templates (often from GGUF metadata) for message formatting | [llama_cpp/llama_chat_format.py:194-266]() |
| `ChatFormatterResponse` | Dataclass | Stores the resulting raw `prompt` and `stop` tokens from a formatter | [llama_cpp/llama_chat_format.py:166-177]() |

Sources: [llama_cpp/llama_chat_format.py:61-266]()

## Chat Formats and Handlers

The system separates the logic of how a message is turned into a string (`ChatFormatter`) from how that string is processed by the model (`LlamaChatCompletionHandler`). 

- **Chat Handlers**: These are high-level functions registered in the `LlamaChatCompletionHandlerRegistry`. They handle the entire lifecycle of a request, including calling the model's completion method [llama_cpp/llama_chat_format.py:116-146]().
- **Chat Formatters**: These convert a list of `ChatCompletionRequestMessage` into a `ChatFormatterResponse` containing the raw prompt and stop tokens [llama_cpp/llama_chat_format.py:166-191]().
- **Jinja2 Support**: The `Jinja2ChatFormatter` allows using standard chat templates (like those from HuggingFace) directly. It handles template variables like `bos_token`, `eos_token`, and `add_generation_prompt` [llama_cpp/llama_chat_format.py:194-266]().

For details, see [Chat Formats and Handlers](#5.1).

Sources: [llama_cpp/llama_chat_format.py:61-266](), [llama_cpp/llama_chat_format.py:794-810]()

## Multimodal Models

The system provides specialized handlers for vision-language models (VLM). These handlers process `image_url` content types within chat messages and manage the interaction between vision encoders and the language model.

### Multimodal Processing Workflow

```mermaid
graph LR
    subgraph "Input Processing"
        Msg["ChatCompletionRequestMessage"]
        Img["ImageDataOrURL"]
    end

    subgraph "Multimodal Handlers"
        Handler["Llava15ChatHandler"]
        Clip["clip_model_load"]
    end

    subgraph "Execution"
        Embed["llava_image_embed_make_with_bytes"]
        Eval["llama_cpp_llama_decode"]
    end

    Msg --> Handler
    Img --> Handler
    Handler --> Clip
    Handler --> Embed
    Embed --> Eval
```

- **Llava Integration**: The `Llava15ChatHandler` uses the `clip_model_load` and image embedding functions to process visual data before interleaving it with text tokens [llama_cpp/llama_chat_format.py:2659-3028]().
- **Supported Models**: Specialized handlers exist for `Llava`, `Moondream`, `NanoLlava`, `MiniCPM`, and `Qwen2-VL` [llama_cpp/llama_chat_format.py:3172-3520]().

For details, see [Multimodal Models](#5.2).

Sources: [llama_cpp/llama_chat_format.py:2659-3520](), [llama_cpp/llama_chat_format.py:3031-3041]()

## Function Calling

Function calling allows models to generate structured JSON matching a specific tool schema. This is often implemented via specialized handlers that modify the prompt or apply grammars.

- **Schema Conversion**: Tools defined in OpenAI format are converted into internal representations for the model [llama_cpp/llama_chat_format.py:1482-1514]().
- **Grammar-Constrained Handlers**: Handlers like `chatml_function_calling` use `LlamaGrammar` to ensure the model's output strictly follows the JSON schema of the requested tools [llama_cpp/llama_chat_format.py:3522-3962]().
- **Native Tool Support**: Support for models with native function calling capabilities, such as `functionary` (v1, v2, and v3) [llama_cpp/llama_chat_format.py:1759-2657]().

For details, see [Function Calling](#5.3).

Sources: [llama_cpp/llama_chat_format.py:1401-2657](), [llama_cpp/llama_chat_format.py:3522-3962]()

---

# Page: Chat Formats and Handlers

# Chat Formats and Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/_utils.py](llama_cpp/_utils.py)
- [llama_cpp/llama_chat_format.py](llama_cpp/llama_chat_format.py)
- [tests/test_llama_chat_format.py](tests/test_llama_chat_format.py)

</details>



The chat format system converts structured chat messages (OpenAI-compatible message arrays) into model-specific prompt strings. Different models require different conversation formats (Llama-2, ChatML, Mistral-Instruct, etc.), and the handler registry provides a unified interface for managing these formats.

For multimodal chat handlers that process images, see [5.2](). For specialized tool-use handlers, see [5.3]().

## Architecture Overview

The system uses a Singleton registry (`LlamaChatCompletionHandlerRegistry`) to map format names to handler implementations. Handlers implement the `LlamaChatCompletionHandler` protocol and delegate message formatting to `ChatFormatter` implementations.

**Handler Registration Flow (Code Entity Space Bridge)**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserRegistration["User registers a custom chat format"]
        HandlerRetrieval["Client requests chat completion with format name"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Decorators["@register_chat_format(name) \n [llama_cpp/llama_chat_format.py:155-160]()"]
        RegistrySingleton["LlamaChatCompletionHandlerRegistry \n [llama_cpp/llama_chat_format.py:116-148]()"]
        HandlerProtocol["LlamaChatCompletionHandler \n [llama_cpp/llama_chat_format.py:61-110]()"]
        LookupFunc["get_chat_completion_handler(name) \n [llama_cpp/llama_chat_format.py:149-152]()"]
    end

    UserRegistration --> Decorators
    Decorators --> RegistrySingleton
    RegistrySingleton --> HandlerProtocol
    HandlerRetrieval --> LookupFunc
    LookupFunc --> RegistrySingleton
```

Sources:
- [llama_cpp/llama_chat_format.py:62-110]() `LlamaChatCompletionHandler` protocol
- [llama_cpp/llama_chat_format.py:117-149]() `LlamaChatCompletionHandlerRegistry` Singleton class
- [llama_cpp/llama_chat_format.py:180-191]() `ChatFormatter` protocol
- [llama_cpp/llama_chat_format.py:155-160]() `register_chat_format()` decorator
- [llama_cpp/llama_chat_format.py:555-701]() `chat_formatter_to_chat_completion_handler()` wrapper

## Core Components

### Protocol Hierarchy

```mermaid
classDiagram
    class LlamaChatCompletionHandler {
        <<Protocol>>
        +__call__(llama, messages, **kwargs)
    }
    
    class ChatFormatter {
        <<Protocol>>
        +__call__(messages, **kwargs)
    }
    
    class ChatFormatterResponse {
        <<dataclass>>
        +prompt: str
        +stop: Optional[Union[str, List[str]]]
        +added_special: bool
    }
    
    class Jinja2ChatFormatter {
        +template: str
        +eos_token: str
        +bos_token: str
        +__call__(messages, **kwargs)
    }
    
    class LlamaChatCompletionHandlerRegistry {
        <<Singleton>>
        +_chat_handlers: Dict
        +register_chat_completion_handler(name, handler)
        +get_chat_completion_handler_by_name(name)
    }
    
    ChatFormatter --> ChatFormatterResponse : "returns"
    Jinja2ChatFormatter ..|> ChatFormatter : "implements"
    LlamaChatCompletionHandlerRegistry --> LlamaChatCompletionHandler : "stores"
```

Sources:
- [llama_cpp/llama_chat_format.py:62-110]() `LlamaChatCompletionHandler` protocol
- [llama_cpp/llama_chat_format.py:180-191]() `ChatFormatter` protocol
- [llama_cpp/llama_chat_format.py:167-178]() `ChatFormatterResponse` dataclass
- [llama_cpp/llama_chat_format.py:194-266]() `Jinja2ChatFormatter` class
- [llama_cpp/llama_chat_format.py:117-149]() `LlamaChatCompletionHandlerRegistry` Singleton

### LlamaChatCompletionHandler Protocol

All chat handlers must implement this protocol, accepting a `Llama` instance, message list, and generation parameters:

```python
def __call__(
    self,
    *,
    llama: llama.Llama,
    messages: List[llama_types.ChatCompletionRequestMessage],
    # ... OpenAI and llama.cpp parameters
) -> Union[
    llama_types.CreateChatCompletionResponse,
    Iterator[llama_types.CreateChatCompletionStreamResponse],
]: ...
```

Sources:
- [llama_cpp/llama_chat_format.py:62-110]() Full protocol definition with all parameters

### ChatFormatter Protocol

A simpler protocol focused purely on message-to-prompt conversion:

```python
def __call__(
    self,
    *,
    messages: List[llama_types.ChatCompletionRequestMessage],
    **kwargs: Any,
) -> ChatFormatterResponse: ...
```

Sources:
- [llama_cpp/llama_chat_format.py:180-191]() `ChatFormatter` protocol
- [llama_cpp/llama_chat_format.py:167-178]() `ChatFormatterResponse` dataclass

### Jinja2ChatFormatter Implementation

Uses Jinja2 templates (often from HuggingFace `tokenizer_config.json` or GGUF metadata) to format messages. The environment is an `ImmutableSandboxedEnvironment` for security [llama_cpp/llama_chat_format.py:27](). Templates have access to `messages`, `eos_token`, `bos_token`, `add_generation_prompt`, and utility functions like `strftime_now()` [llama_cpp/llama_chat_format.py:218-220]().

Sources:
- [llama_cpp/llama_chat_format.py:194-266]() `Jinja2ChatFormatter` implementation
- [llama_cpp/llama_chat_format.py:27]() Use of `ImmutableSandboxedEnvironment`
- [llama_cpp/llama_chat_format.py:218-220]() `strftime_now()` utility

## Message Processing Flow

**Chat Completion Request Processing (Code Entity Space Bridge)**

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant LlamaCreate as "Llama.create_chat_completion() \n [llama_cpp/llama.py]"
    participant HandlerRegistry as "LlamaChatCompletionHandlerRegistry \n [llama_cpp/llama_chat_format.py:116-148]"
    participant Handler as "LlamaChatCompletionHandler"
    participant Formatter as "ChatFormatter"
    participant Tokenize as "Llama.tokenize()"
    participant Complete as "Llama.create_completion()"

    Client->>LlamaCreate: "Invoke chat completion request"
    LlamaCreate->>HandlerRegistry: "get_chat_completion_handler(format_name)"
    HandlerRegistry-->>LlamaCreate: "Return handler instance"
    LlamaCreate->>Handler: "__call__(llama=self, messages=messages)"
    Handler->>Formatter: "__call__(messages=messages)"
    Formatter-->>Handler: "ChatFormatterResponse(prompt, stop)"
    Handler->>Tokenize: "Encode prompt string to tokens"
    Tokenize-->>Handler: "List[int] tokens"
    Handler->>Complete: "create_completion(prompt=tokens)"
    Complete-->>Handler: "CreateCompletionResponse"
    Handler-->>LlamaCreate: "CreateChatCompletionResponse"
    LlamaCreate-->>Client: "Return response to client"
```

Sources:
- [llama_cpp/llama_chat_format.py:555-701]() `chat_formatter_to_chat_completion_handler()` wrapper logic
- [llama_cpp/llama_chat_format.py:596-607]() Formatter call and tokenization
- [llama_cpp/llama_chat_format.py:669-693]() Execution of `create_completion()`
- [llama_cpp/llama_chat_format.py:294-375]() `_convert_completion_to_chat()` implementation

## Built-in Chat Formats

The following table lists common built-in formats registered in `LlamaChatCompletionHandlerRegistry`.

| Format Name | Template Constant / Source | Description |
|-------------|----------------------------|-------------|
| `chatml` | `CHATML_CHAT_TEMPLATE` [llama_cpp/llama_chat_format.py:43]() | OpenAI ChatML style format using `<|im_start|>` and `<|im_end|>` tags. |
| `llama-3` | `LLAMA3_INSTRUCT_CHAT_TEMPLATE` [llama_cpp/llama_chat_format.py:56]() | Meta Llama 3 instruct format with header IDs and eot tokens. |
| `mistral-instruct` | `MISTRAL_INSTRUCT_CHAT_TEMPLATE` [llama_cpp/llama_chat_format.py:48]() | Mistral instruct format using `[INST]` markers. |
| `mixtral-instruct` | `MIXTRAL_INSTRUCT_CHAT_TEMPLATE` [llama_cpp/llama_chat_format.py:53]() | Mixtral instruct format variant. |

Sources:
- [llama_cpp/llama_chat_format.py:43-57]() Template string constants
- [llama_cpp/llama_chat_format.py:1283-1318]() Registration and formatting functions

## Automated Format Detection

The system can automatically detect the appropriate chat format from model metadata using `guess_chat_format_from_gguf_metadata()`. This function compares the `tokenizer.chat_template` string against known templates.

Sources:
- [llama_cpp/llama_chat_format.py:794-810]() `guess_chat_format_from_gguf_metadata()`

## Custom Format Registration

Users can register custom formats using the `@register_chat_format` decorator or `register_chat_completion_handler()`. This is useful for new model architectures or specific fine-tunes.

```python
from llama_cpp.llama_chat_format import register_chat_format, ChatFormatterResponse

@register_chat_format("my-custom-format")
def my_formatter(messages, **kwargs):
    prompt = "..." 
    return ChatFormatterResponse(prompt=prompt, stop=["<end>"])
```

Sources:
- [llama_cpp/llama_chat_format.py:155-160]() `register_chat_format()` decorator
- [llama_cpp/llama_chat_format.py:119-129]() `register_chat_completion_handler()` method

---

# Page: Multimodal Models

# Multimodal Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/_ctypes_extensions.py](llama_cpp/_ctypes_extensions.py)
- [llama_cpp/_ggml.py](llama_cpp/_ggml.py)
- [llama_cpp/llama_chat_format.py](llama_cpp/llama_chat_format.py)
- [llama_cpp/llava_cpp.py](llama_cpp/llava_cpp.py)
- [llama_cpp/mtmd_cpp.py](llama_cpp/mtmd_cpp.py)

</details>



This document covers multimodal chat handlers that enable vision models to process images alongside text. These handlers extend the base chat completion system documented in page 5.1 with specialized image processing capabilities using the `llava` and `mtmd` (Multi-Task Multi-Domain) shared libraries.

## Overview

Multimodal support in `llama-cpp-python` is implemented through specialized `LlamaChatCompletionHandler` classes that integrate vision encoders (CLIP models) with language models. Each handler corresponds to a specific model architecture and manages the image-to-token conversion process.

### Supported Multimodal Handlers

| Handler Class | Chat Format Name | Model Architecture |
|--------------|------------------|-------------------|
| `Llava15ChatHandler` | `llava-1-5` | LLaVA 1.5 (7B/13B) |
| `Llava16ChatHandler` | `llava-1-6` | LLaVA 1.6 (7B/13B/34B) |
| `ObsidianChatHandler` | `obsidian` | Obsidian vision model |
| `MoondreamChatHandler` | `moondream` | Moondream 2 |
| `NanoLlavaChatHandler` | `nanollava` | NanoLLaVA |
| `Llama3VisionAlpha` | `llama-3-vision-alpha` | Llama 3 Vision (experimental) |
| `MiniCPMv26ChatHandler` | `minicpm-v-2.6` | MiniCPM-V 2.6 |
| `Qwen2VLCHatHandler` | `qwen2-vl` | Qwen 2 Vision-Language |

Each handler is typically instantiated with a `clip_model_path` parameter pointing to the vision encoder model file (e.g., `mmproj-model-f16.gguf`).

**Sources:** [llama_cpp/llama_chat_format.py:62-110](), [llama_cpp/llama_chat_format.py:117-148]()

## Architecture

Multimodal handlers are specialized implementations of the `LlamaChatCompletionHandler` protocol [llama_cpp/llama_chat_format.py:62-110]() that intercept image content in messages and convert it to embeddings or tokens before passing them to the language model.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Chat Request Flow"
        messages["messages: List[ChatCompletionRequestMessage]"]
        handler["MultimodalChatHandler<br/>e.g., Llava15ChatHandler"]
    end
    
    subgraph "Native Multimodal Libraries"
        llava_lib["libllava.so / .dll<br/>(Llava 1.5/1.6)"]
        mtmd_lib["libmtmd.so / .dll<br/>(MiniCPM / Qwen)"]
    end
    
    subgraph "Language Model"
        llama["Llama instance"]
        create_completion["create_completion()"]
    end
    
    messages -->|"extract image data"| handler
    handler -->|"llava_image_embed_make_*"| llava_lib
    handler -->|"mtmd_tokenize()"| mtmd_lib
    llava_lib -->|"image embeddings"| handler
    mtmd_lib -->|"image tokens"| handler
    handler -->|"combined prompt/tokens"| create_completion
    create_completion --> llama
```

The system bridges Python logic to native C++ vision processing via two primary binding layers: `llava_cpp.py` for standard LLaVA models and `mtmd_cpp.py` for more recent multi-modal architectures.

**Sources:** [llama_cpp/llava_cpp.py:37-48](), [llama_cpp/mtmd_cpp.py:44-55]()

## Multimodal Handler Implementation

### Handler Registry and Lookup

Multimodal handlers are registered in the `LlamaChatCompletionHandlerRegistry` [llama_cpp/llama_chat_format.py:117-148](). When a user specifies a `chat_format` like `llava-1-5`, the registry provides the corresponding handler instance.

```mermaid
graph LR
    subgraph "Registry Lookup"
        name["'llava-1-5'"]
        registry["LlamaChatCompletionHandlerRegistry"]
        handler_obj["Llava15ChatHandler instance"]
    end
    
    subgraph "Initialization"
        clip_path["clip_model_path"]
        llama_init["Llama(chat_handler=handler_obj)"]
    end
    
    name --> registry
    registry --> handler_obj
    clip_path -->|"init"| handler_obj
    handler_obj --> llama_init
```

**Sources:** [llama_cpp/llama_chat_format.py:120-130](), [llama_cpp/llama_chat_format.py:150-153]()

### Native Bindings: LLAVA vs MTMD

#### 1. LLAVA Bindings (`llava_cpp.py`)
Used for LLaVA 1.5 and 1.6. It manages a `clip_ctx` [llama_cpp/llava_cpp.py:56-57]() and produces `llava_image_embed` structures [llama_cpp/llava_cpp.py:64-69]().

| Function | Role |
|----------|------|
| `clip_model_load` | Loads the vision encoder (mmproj) [llama_cpp/llava_cpp.py:145-148]() |
| `llava_image_embed_make_with_bytes` | Converts raw image bytes to embeddings [llama_cpp/llava_cpp.py:84-96]() |
| `llava_eval_image_embed` | Evaluates embeddings into the Llama context [llama_cpp/llava_cpp.py:118-135]() |
| `clip_free` | Releases memory for the CLIP context [llama_cpp/llava_cpp.py:152-153]() |

#### 2. MTMD Bindings (`mtmd_cpp.py`)
The Multi-Task Multi-Domain subsystem is used for newer models like MiniCPM-V 2.6 and Qwen2-VL. It uses a "chunk" based approach where text and images are interleaved.

| Function | Role |
|----------|------|
| `mtmd_init_from_file` | Initializes multimodal context from projector [llama_cpp/mtmd_cpp.py:253-265]() |
| `mtmd_bitmap_init` | Prepares image data for tokenization [llama_cpp/mtmd_cpp.py:198-206]() |
| `mtmd_tokenize` | Converts text and bitmaps into input chunks [llama_cpp/mtmd_cpp.py:247-250]() |
| `mtmd_batch_make` | Creates a batch for processing multimodal chunks [llama_cpp/mtmd_cpp.py:285-289]() |

**Sources:** [llama_cpp/llava_cpp.py:51-154](), [llama_cpp/mtmd_cpp.py:58-290]()

## MTMD Subsystem Details

The MTMD system uses opaque pointers for context management:
- `mtmd_context_p`: Main context handle [llama_cpp/mtmd_cpp.py:62-63]().
- `mtmd_bitmap_p`: Handle for image/media bitmaps [llama_cpp/mtmd_cpp.py:65-66]().
- `mtmd_input_chunks_p`: Container for interleaved text and media [llama_cpp/mtmd_cpp.py:77-78]().

It supports various input types via `MTMD_INPUT_CHUNK_TYPE_TEXT`, `MTMD_INPUT_CHUNK_TYPE_IMAGE`, and `MTMD_INPUT_CHUNK_TYPE_AUDIO` [llama_cpp/mtmd_cpp.py:84-86]().

The `mtmd_context_params` structure [llama_cpp/mtmd_cpp.py:108-148]() defines parameters for initializing the MTMD context, including GPU usage, thread count, and markers for media. Notably, `image_marker` is deprecated in favor of `media_marker` for multimodal prompt placeholders.

The `mtmd_input_text` structure [llama_cpp/mtmd_cpp.py:151-165]() is used to pass text content to the `mtmd_tokenize` function. The `mtmd_input_part` structure [llama_cpp/mtmd_cpp.py:173-183]() represents a single part of a multimodal input, which can be either text or a bitmap.

The `mtmd_caps` structure [llama_cpp/mtmd_cpp.py:202-211]() indicates the capabilities of an `mmproj` file, specifically whether it supports vision (`inp_vision`) or audio (`inp_audio`) inputs.

**Sources:** [llama_cpp/mtmd_cpp.py:61-86](), [llama_cpp/mtmd_cpp.py:108-148](), [llama_cpp/mtmd_cpp.py:151-165](), [llama_cpp/mtmd_cpp.py:173-183](), [llama_cpp/mtmd_cpp.py:202-211]()

## Data Flow: Image to Completion

```mermaid
sequenceDiagram
    participant P as Python (LlamaChatCompletionHandler)
    participant C as C++ (libllava / libmtmd)
    participant L as llama.cpp (Core)

    P->>P: Parse messages for image_url
    P->>C: Load image bytes into native memory (llava_image_embed_make_with_bytes)
    Note over C: Image processing (CLIP)
    C->>P: Return image embeddings (llava_image_embed)
    P->>L: llama_tokenize(text prompt)
    P->>L: Interleave image tokens/embeddings (llava_eval_image_embed)
    P->>L: llama_decode()
    L->>P: Generated text tokens
    P->>P: Return ChatCompletion response
```

**Sources:** [llama_cpp/llava_cpp.py:84-96](), [llama_cpp/llava_cpp.py:118-135](), [llama_cpp/mtmd_cpp.py:247-265]()

---

# Page: Function Calling

# Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/server.md](docs/server.md)
- [examples/notebooks/Functions.ipynb](examples/notebooks/Functions.ipynb)
- [llama_cpp/llama_chat_format.py](llama_cpp/llama_chat_format.py)

</details>



This page documents the function calling (tool use) capabilities in `llama-cpp-python`. Function calling allows language models to generate structured outputs that represent calls to external functions or tools, enabling integration with APIs, databases, and other systems.

For general chat completion functionality, see [Chat Completion](#4.3). For grammar-based constrained generation, see [Grammar-Based Generation](#6.1).

## Overview

Function calling enables models to:
- **Generate structured function calls** from natural language requests.
- **Validate function arguments** against JSON schemas using grammar constraints.
- **Support multiple tools** with automatic or user-specified tool selection.
- **Maintain OpenAI API compatibility** for seamless integration with existing tools.

The system provides both generic function calling support (via any chat formatter) and specialized handlers optimized for specific model formats like Functionary and ChatML-based models.

Sources: [llama_cpp/llama_chat_format.py:61-109](), [llama_cpp/llama_chat_format.py:378-553]()

## Architecture Overview

"Natural Language Space" to "Code Entity Space" mapping:

| Concept | Code Entity |
| :--- | :--- |
| **Handler Registry** | `LlamaChatCompletionHandlerRegistry` [llama_cpp/llama_chat_format.py:116-147]() |
| **Tool Definition** | `ChatCompletionTool` [llama_cpp/llama_types.py]() |
| **Grammar Engine** | `LlamaGrammar` [llama_cpp/llama_grammar.py]() |
| **Response Converter** | `_convert_completion_to_chat_function` [llama_cpp/llama_chat_format.py:378-425]() |

**Function Calling Pipeline**

```mermaid
graph TB
    subgraph "InputLayer" ["Input Layer"]
        A["User Messages"]
        B["ChatCompletionTool Definitions<br/>(JSON Schema)"]
        C["tool_choice Parameter"]
    end
    
    subgraph "HandlerSelection" ["Handler Selection"]
        D["LlamaChatCompletionHandler"]
        E["Generic Handlers<br/>(Jinja2ChatFormatter)"]
        F["functionary Handler"]
        G["functionary-v1/v2 Handler"]
        H["chatml-function-calling Handler"]
    end
    
    subgraph "ProcessingLayer" ["Processing Layer"]
        I["_convert_functions_to_schema<br/>Generate TypeScript Schema"]
        J["chat_formatter_to_chat_completion_handler"]
        K["LlamaGrammar.from_json_schema<br/>Constrain Parameters"]
    end
    
    subgraph "GenerationLayer" ["Generation Layer"]
        L["Llama.create_completion<br/>With Grammar"]
        M["Token Sampling<br/>Constrained by Schema"]
    end
    
    subgraph "OutputLayer" ["Output Layer"]
        N["_convert_completion_to_chat_function"]
        O["ChatCompletion Response<br/>with tool_calls"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    D --> F
    D --> G
    D --> H
    
    E --> J
    F --> I
    G --> I
    H --> J
    
    J --> K
    I --> K
    
    K --> L
    L --> M
    M --> N
    N --> O
```

**Architecture Flow**

The function calling system operates through a pipeline that transforms function definitions into constrained generation:

1.  **Handler Selection**: The appropriate `LlamaChatCompletionHandler` is selected via `get_chat_completion_handler` based on the `chat_format` parameter [llama_cpp/llama_chat_format.py:149-152]().
2.  **Schema Processing**: Function definitions are converted to TypeScript-style schemas (for Functionary) or processed directly (for generic handlers).
3.  **Grammar Generation**: JSON schemas are converted to GBNF grammars via `LlamaGrammar.from_json_schema` [llama_cpp/llama_chat_format.py:659-667]().
4.  **Constrained Generation**: The model generates tokens constrained by the grammar.
5.  **Response Formatting**: The completion is converted to OpenAI-compatible tool call format via `_convert_completion_to_chat_function` [llama_cpp/llama_chat_format.py:378-425]().

Sources: [llama_cpp/llama_chat_format.py:555-701](), [llama_cpp/llama_chat_format.py:1401-1757]()

## Function and Tool API

### OpenAI-Compatible Parameters

Function calling handlers accept both legacy `functions` and modern `tools` parameters:

| Parameter | Type | Description |
| :---------- | :--- | :---------- |
| `functions` | `List[ChatCompletionFunction]` | Legacy function definitions (deprecated). |
| `function_call` | `str | dict` | Legacy function selection: "auto", "none", or `{"name": "function_name"}`. |
| `tools` | `List[ChatCompletionTool]` | Modern tool definitions with `type: "function"`. |
| `tool_choice` | `str | dict` | Tool selection: "auto", "none", or `{"type": "function", "function": {"name": "..."}}`. |

The system automatically converts legacy `functions` to `tools` format internally in `chat_formatter_to_chat_completion_handler` [llama_cpp/llama_chat_format.py:622-644]().

### Function Definition Format

Functions are defined using JSON Schema for parameter validation. The `parameters` field must follow the JSON Schema specification [llama_cpp/llama_chat_format.py:646-667]().

Sources: [llama_cpp/llama_chat_format.py:622-667](), [docs/server.md:81-98]()

## Generic Function Calling Support

The `chat_formatter_to_chat_completion_handler` function adds function calling support to any `ChatFormatter`.

**Generic Function Calling Flow**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Handler as "chat_completion_handler"
    participant Formatter as "ChatFormatter"
    participant Grammar as "LlamaGrammar"
    participant Llama as "Llama.create_completion"
    
    User->>Handler: messages, tools, tool_choice
    Handler->>Handler: Convert functions to tools
    Handler->>Handler: Convert function_call to tool_choice
    
    alt tool_choice is dict (specific tool)
        Handler->>Grammar: from_json_schema(tool.parameters)
        Handler->>Formatter: Format messages
        Formatter-->>Handler: prompt
        Handler->>Llama: create_completion(prompt, grammar)
        Llama-->>Handler: completion
        Handler->>Handler: _convert_completion_to_chat_function
        Handler-->>User: ChatCompletion with tool_calls
    else tool_choice is "auto" or None
        Handler->>Formatter: Format messages
        Formatter-->>Handler: prompt
        Handler->>Llama: create_completion(prompt)
        Llama-->>Handler: completion
        Handler->>Handler: _convert_completion_to_chat
        Handler-->>User: ChatCompletion
    end
```

**Key Implementation Details**

-   **Grammar Creation**: When a specific tool is chosen, the function's JSON schema is converted to a GBNF grammar to constrain output [llama_cpp/llama_chat_format.py:659-667]().
-   **Fallback Handling**: If schema parsing fails, it falls back to a generic `JSON_GBNF` grammar [llama_cpp/llama_chat_format.py:662-667]().
-   **Streaming Support**: Function calls can be streamed by converting text completion chunks to chat completion chunks via `_stream_response_to_function_stream` [llama_cpp/llama_chat_format.py:427-552]().

Sources: [llama_cpp/llama_chat_format.py:555-701](), [llama_cpp/llama_chat_format.py:378-552]()

## Specialized Function Calling Handlers

### Functionary Handler

The `functionary` handler implements the Functionary model format, which uses TypeScript-style function schemas.

**TypeScript Schema Format**

Functionary converts JSON schemas to TypeScript-style definitions via `generate_schema_from_functions` [llama_cpp/llama_chat_format.py:1482-1514]().

**Message Format**

Messages are prepared using `prepare_messages_for_inference` [llama_cpp/llama_chat_format.py:1516-1601]():
-   System messages include the function schema.
-   User messages: `user:\n</s>content</s>\n`.
-   Function calls: `assistant to=functions.function_name:\n{arguments}</s>\n`.

Sources: [llama_cpp/llama_chat_format.py:1401-1757]()

### Functionary-v1/v2 Handler

The `functionary-v1` and `functionary-v2` handlers support different versions of the Functionary model with distinct token formats [llama_cpp/llama_chat_format.py:1759-2657]().

**v2 Auto Mode Generation Flow**:

```mermaid
stateDiagram-v2
    [*] --> GenerateFunctionName: "Auto mode"
    GenerateFunctionName --> CheckFunctionName: "Stop at <|content|>"
    
    CheckFunctionName --> GenerateContent: "function_name == 'all'"
    CheckFunctionName --> GenerateFunctionArgs: "function_name != 'all'"
    
    GenerateContent --> CheckContinue: "Stop at <|recipient|> or <|stop|>"
    CheckContinue --> GenerateFunctionName: "Contains <|from|>assistant"
    CheckContinue --> [*]: "No continuation"
    
    GenerateFunctionArgs --> CheckNextCall: "Stop at <|recipient|> or <|stop|>"
    CheckNextCall --> GenerateFunctionName: "Contains <|from|>assistant"
    CheckNextCall --> [*]: "No continuation"
```

Sources: [llama_cpp/llama_chat_format.py:1791-1810](), [llama_cpp/llama_chat_format.py:2075-2460]()

### ChatML Function Calling Handler

The `chatml-function-calling` handler implements function calling using the ChatML format with custom function syntax [llama_cpp/llama_chat_format.py:3522-3963]().

**Three Generation Modes**

1.  **Mode 1 (None)**: Normal message generation.
2.  **Mode 2 (Specific Tool)**: Constrained generation for `functions.{tool_name}:{args}`.
3.  **Mode 3 (Auto)**: Automatic selection between `message:` and `functions.{name}:`.

Sources: [llama_cpp/llama_chat_format.py:3556-3606](), [llama_cpp/llama_chat_format.py:3814-3890]()

## Grammar-Based Parameter Validation

All function calling handlers use grammar-based constrained generation to ensure valid function arguments.

```mermaid
graph LR
    A["JSON Schema"]
    B["llama_grammar.json_schema_to_gbnf"]
    C["GBNF Grammar Rules"]
    D["LlamaGrammar Instance"]
    E["Llama.create_completion"]
    F["Constrained Token Sampling"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

The system converts JSON schemas to GBNF grammars via `LlamaGrammar.from_json_schema` [llama_cpp/llama_chat_format.py:659-667]().

Sources: [llama_cpp/llama_chat_format.py:659-667](), [llama_cpp/llama_chat_format.py:1667-1692]()

## Response Format

### ChatCompletion with Tool Calls

Function calling responses follow the OpenAI format with a `tool_calls` array. Each tool call includes an `id`, `type` ("function"), and a `function` object containing `name` and `arguments` [llama_cpp/llama_chat_format.py:391-422]().

### Legacy Function Call Format

For backward compatibility, responses also include the deprecated `function_call` field [llama_cpp/llama_chat_format.py:1725-1756]().

Sources: [llama_cpp/llama_chat_format.py:391-422](), [llama_cpp/llama_chat_format.py:1725-1756]()

## Streaming Function Calls

Streaming is implemented by converting text completion chunks to chat completion chunks via `_stream_response_to_function_stream` [llama_cpp/llama_chat_format.py:427-552]().

**Functionary-v2 Streaming Implementation**

The v2 handler implements advanced streaming that can handle both content and function calls in a single response, using a buffer to detect multi-character stop sequences like `<|from|>assistant` [llama_cpp/llama_chat_format.py:2075-2460]().

Sources: [llama_cpp/llama_chat_format.py:2075-2194](), [llama_cpp/llama_chat_format.py:2279-2339]()

## Multimodal Function Calling

Multimodal handlers (e.g., `Llava15ChatHandler`) support function calling by processing image embeddings before generating the constrained completion [llama_cpp/llama_chat_format.py:2767-3028]().

1.  **Tokenize**: Text and images are tokenized.
2.  **Evaluate**: Image embeddings are processed.
3.  **Constrain**: The final completion is constrained by the tool schema grammar [llama_cpp/llama_chat_format.py:2947-2996]().

Sources: [llama_cpp/llama_chat_format.py:2767-3028](), [llama_cpp/llama_chat_format.py:2947-2996]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/_logger.py](llama_cpp/_logger.py)
- [llama_cpp/llama_cache.py](llama_cpp/llama_cache.py)
- [llama_cpp/llama_grammar.py](llama_cpp/llama_grammar.py)
- [llama_cpp/llama_tokenizer.py](llama_cpp/llama_tokenizer.py)
- [tests/test_llama_grammar.py](tests/test_llama_grammar.py)

</details>



This page covers advanced capabilities in `llama-cpp-python` for specialized use cases. These features enable constrained text generation, custom tokenization strategies, and performance optimization through speculative decoding.

For basic model loading and text generation, see [Getting Started](#3). For chat-specific features like function calling, see [Function Calling](#5.3).

---

## Grammar-Based Generation

Grammar-based generation enables constrained output by forcing the model to generate text that conforms to a formal grammar specification. This is essential for structured output like JSON, XML, or domain-specific languages.

### LlamaGrammar Class

The `LlamaGrammar` class represents a formal grammar specification in GBNF (GGML BNF) format. It can be constructed from a grammar string, loaded from a file, or automatically generated from a JSON schema.

**Construction Methods:**

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `from_string(grammar: str)` | Create grammar from GBNF string | [llama_cpp/llama_grammar.py:25-26]() |
| `from_file(file: Union[str, Path])` | Load grammar from file | [llama_cpp/llama_grammar.py:29-43]() |
| `from_json_schema(json_schema: str)` | Generate from JSON schema | [llama_cpp/llama_grammar.py:46-47]() |

Sources: [llama_cpp/llama_grammar.py:19-48]()

### GBNF Format

GBNF (GGML Backus-Naur Form) is a variant of BNF used by `llama.cpp` for grammar specification. Rules define production patterns that the model must follow during generation.

**Built-in Grammars:**

The library includes pre-defined grammars for common use cases:

- `JSON_GBNF`: Standard JSON objects [llama_cpp/llama_grammar.py:200-226]()
- `JSON_ARR_GBNF`: JSON arrays with constrained whitespace [llama_cpp/llama_grammar.py:162-197]()
- `ARITHMETIC_GBNF`: Mathematical expressions [llama_cpp/llama_grammar.py:52-59]()
- `C_GBNF`: C programming language subset [llama_cpp/llama_grammar.py:61-104]()
- `LIST_GBNF`: Markdown-style lists [llama_cpp/llama_grammar.py:228-233]()

Sources: [llama_cpp/llama_grammar.py:52-234]()

### Grammar System Architecture

```mermaid
graph TB
    subgraph "Grammar_Sources"
        A["GBNF_String"]
        B["GBNF_File"]
        C["JSON_Schema"]
    end
    
    subgraph "LlamaGrammar_Class_[llama_cpp/llama_grammar.py]"
        D["from_string()"]
        E["from_file()"]
        F["from_json_schema()"]
        G["_grammar_string"]
    end
    
    subgraph "Conversion_Logic"
        H["json_schema_to_gbnf()"]
    end
    
    subgraph "Generation_Integration"
        J["Llama.create_completion(grammar=...)"]
        K["Llama.create_chat_completion(grammar=...)"]
    end
    
    A --> D
    B --> E
    C --> F
    
    F --> H
    H --> G
    D --> G
    E --> G
    
    G --> J
    G --> K
```

Sources: [llama_cpp/llama_grammar.py:19-48](), [llama_cpp/llama.py:1225-1225](), [llama_cpp/llama.py:1396-1396]()

For more details on implementation and JSON schema conversion, see [Grammar-Based Generation](#6.1).

---

## Custom Tokenization

Tokenization converts text to token IDs and vice versa. `llama-cpp-python` supports custom tokenizers through an abstract base class, enabling integration with HuggingFace tokenizers or custom implementations.

### Tokenizer Architecture

```mermaid
graph TB
    subgraph "Abstract_Interface"
        A["BaseLlamaTokenizer_[llama_cpp/llama_tokenizer.py]"]
        B["tokenize()"]
        C["detokenize()"]
    end
    
    subgraph "Implementations"
        D["LlamaTokenizer_[llama_cpp/llama_tokenizer.py]"]
        E["LlamaHFTokenizer_[llama_cpp/llama_tokenizer.py]"]
    end
    
    subgraph "Internal_Dependencies"
        F["llama_cpp.Llama._model"]
        G["transformers.AutoTokenizer"]
    end
    
    A --> B
    A --> C
    
    D -- "wraps" --> F
    E -- "wraps" --> G
    
    D -. "implements" .-> A
    E -. "implements" .-> A
```

Sources: [llama_cpp/llama_tokenizer.py:14-120]()

### LlamaTokenizer (Default)

The default tokenizer uses `llama.cpp`'s native tokenization by wrapping the internal model object.

**Key Methods:**
- `tokenize(text, add_bos, special)`: Calls internal model tokenization [llama_cpp/llama_tokenizer.py:49-52]()
- `detokenize(tokens, prev_tokens, special)`: Calls internal model detokenization [llama_cpp/llama_tokenizer.py:54-60]()

### LlamaHFTokenizer (HuggingFace)

`LlamaHFTokenizer` wraps HuggingFace `transformers` tokenizers. This is useful when the GGUF model's internal vocabulary needs to be supplemented or replaced by a specific HF tokenizer configuration.

- **Initialization**: `from_pretrained(pretrained_model_name_or_path)` [llama_cpp/llama_tokenizer.py:109-120]()
- **Requirement**: Requires the `transformers` library [llama_cpp/llama_tokenizer.py:111-116]()

For more details on implementation and custom usage, see [Custom Tokenization](#6.2).

---

## Speculative Decoding

Speculative decoding accelerates text generation by using a smaller, faster "draft" model to predict multiple tokens ahead. The main model then validates these predictions in parallel.

### LlamaDraftModel and Prompt Lookup

The library supports speculative decoding via the `draft_model` parameter in the `Llama` class [llama_cpp/llama.py:111]().

**Prompt Lookup Decoding:**
This technique finds candidate tokens by looking for n-gram matches within the existing prompt or history.

- **Draft Model Integration**: The `Llama` class accepts an optional `LlamaDraftModel` during initialization [llama_cpp/llama.py:111]().

For more details on setting up draft models and performance tuning, see [Speculative Decoding](#6.3).

---

## State and Cache Management

Managing the internal state and caching mechanisms is critical for high-performance specialized deployments.

- **LlamaRAMCache**: Stores model state in memory using an `OrderedDict` to manage capacity [llama_cpp/llama_cache.py:49-57]().
- **LlamaDiskCache**: Uses `diskcache` to persist model states to disk, allowing for large-scale prefix caching [llama_cpp/llama_cache.py:104-111]().
- **Prefix Matching**: Both cache types use `_find_longest_prefix_key` to optimize prompt reuse by finding the longest shared token sequence [llama_cpp/llama_cache.py:63-77](), [llama_cpp/llama_cache.py:117-128]().

Sources: [llama_cpp/llama_cache.py:17-155]()

---

# Page: Grammar-Based Generation

# Grammar-Based Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/Guidance.ipynb](examples/notebooks/Guidance.ipynb)
- [llama_cpp/_logger.py](llama_cpp/_logger.py)
- [llama_cpp/llama_cache.py](llama_cpp/llama_cache.py)
- [llama_cpp/llama_grammar.py](llama_cpp/llama_grammar.py)
- [llama_cpp/llama_tokenizer.py](llama_cpp/llama_tokenizer.py)
- [tests/test_llama_grammar.py](tests/test_llama_grammar.py)

</details>



This document explains the grammar system in `llama-cpp-python`, which allows you to constrain model outputs to follow specific formats using GBNF (GGML BNF) rules. This system is essential for ensuring that generated text adheres to structural requirements, such as valid JSON, specific code syntax, or custom domain-specific languages.

## Overview

The grammar constraint system uses Graydon's Backus-Naur Form (GBNF) to restrict the model's vocabulary during each sampling step. This ensures the model only produces tokens that conform to the specified grammar, effectively eliminating syntax errors in structured outputs.

### Architecture and Data Flow

The following diagram illustrates how natural language requirements (schemas or strings) are transformed into code entities that guide the sampling process.

**Grammar Transformation Flow**
```mermaid
flowchart TD
    subgraph "Natural Language & Schema Space"
        UserSchema["JSON Schema (dict/str)"]
        RawGBNF["GBNF String/File"]
    end

    subgraph "Code Entity Space: llama_cpp/llama_grammar.py"
        LlamaGrammar["class LlamaGrammar"]
        JS2GBNF["json_schema_to_gbnf()"]
        BuiltIn["Built-in Constants: JSON_GBNF, ARITHMETIC_GBNF, etc."]
    end

    subgraph "Code Entity Space: llama_cpp/_internals.py"
        LlamaModel["class LlamaModel"]
    end

    subgraph "Code Entity Space: llama_cpp/llama.py"
        Llama["class Llama"]
        LlamaSampler["class LlamaSampler"]
        LlamaGenerate["Llama.generate()"]
    end

    UserSchema -- "LlamaGrammar.from_json_schema()" --> JS2GBNF
    JS2GBNF --> LlamaGrammar
    RawGBNF -- "LlamaGrammar.from_string()" --> LlamaGrammar
    BuiltIn --> LlamaGrammar

    LlamaGrammar -- "passed as grammar arg" --> LlamaGenerate
    LlamaGenerate -- "initializes" --> LlamaSampler
    LlamaSampler -- "applies constraints via" --> LlamaModel
```
Sources: [llama_cpp/llama_grammar.py:19-47](), [llama_cpp/llama.py:724](), [llama_cpp/llama.py:885-886](), [llama_cpp/_internals.py:32-34]().

## The LlamaGrammar Class

The `LlamaGrammar` class [llama_cpp/llama_grammar.py:19-23]() is the primary interface for managing constraints. It acts as a container for the grammar rules used by the underlying `llama.cpp` engine.

### Initialization Methods

| Method | Description |
|:---|:---|
| `from_string(grammar: str)` | Creates a grammar from a raw GBNF string. [llama_cpp/llama_grammar.py:25-26]() |
| `from_file(file: Union[str, Path])` | Loads GBNF rules from a local filesystem path. [llama_cpp/llama_grammar.py:29-43]() |
| `from_json_schema(json_schema: str)` | Converts a JSON schema string into GBNF and initializes the class. [llama_cpp/llama_grammar.py:46-47]() |

Sources: [llama_cpp/llama_grammar.py:24-49]().

## GBNF Format and Built-in Grammars

GBNF is a variant of BNF used by `llama.cpp`. The library provides several pre-defined grammar strings in `llama_cpp/llama_grammar.py`:

*   **`JSON_GBNF`**: Constrains output to a valid JSON object [llama_cpp/llama_grammar.py:200-226]().
*   **`JSON_ARR_GBNF`**: Specifically for JSON arrays, often used in list generation [llama_cpp/llama_grammar.py:162-197]().
*   **`ARITHMETIC_GBNF`**: For mathematical expressions like `(1 + 2) = 3` [llama_cpp/llama_grammar.py:52-59]().
*   **`C_GBNF`**: Basic C programming language syntax including declarations and loops [llama_cpp/llama_grammar.py:61-104]().
*   **`LIST_GBNF`**: Markdown-style bulleted lists [llama_cpp/llama_grammar.py:228-233]().
*   **`CHESS_GBNF`**: Specifically for chess move notation or related objects [llama_cpp/llama_grammar.py:106-132]().

## JSON Schema to GBNF Conversion

The library includes a sophisticated converter that translates standard JSON Schema into GBNF rules. This allows developers to use familiar tools like `pydantic` or standard JSON definitions to control model output.

**Conversion Logic Mapping**
```mermaid
flowchart LR
    subgraph "JSON Schema Input"
        Type["'type': 'object'"]
        Req["'required': ['name']"]
        Enum["'enum': ['A', 'B']"]
    end

    subgraph "llama_cpp/llama_grammar.py Logic"
        Converter["class SchemaConverter"]
        Visit["_visit()"]
        BuildRep["_build_repetition()"]
    end

    subgraph "GBNF Output"
        Rule1["root ::= object"]
        Rule2["object ::= '{' ... '}'"]
        Rule3["item ::= 'A' | 'B'"]
    end

    Type --> Converter
    Req --> Visit
    Enum --> Visit
    Visit --> BuildRep
    BuildRep --> Rule1
    BuildRep --> Rule2
    BuildRep --> Rule3
```
Sources: [llama_cpp/llama_grammar.py:235-378](), [llama_cpp/llama_grammar.py:380-942]().

### Implementation Details
*   **`SchemaConverter`**: The internal class responsible for traversing the schema tree [llama_cpp/llama_grammar.py:380]().
*   **`SPACE_RULE`**: A constant `" "?` used to prevent the model from generating excessive whitespace, which can degrade performance [llama_cpp/llama_grammar.py:242]().
*   **Reference Resolution**: The converter can handle `$ref` pointers within schemas to support recursive or shared definitions [llama_cpp/llama_grammar.py:446-455]().

## Constrained Generation in Practice

To apply a grammar, pass the `LlamaGrammar` instance to the `grammar` parameter in high-level API calls.

### Using with `create_completion`
When calling `create_completion`, the grammar is passed down to the sampling chain.

```python
from llama_cpp import Llama
from llama_cpp.llama_grammar import LlamaGrammar, JSON_GBNF

llm = Llama(model_path="path/to/model.gguf")
grammar = LlamaGrammar.from_string(JSON_GBNF)

response = llm.create_completion(
    "Convert this user profile to JSON: name is John, age 30",
    grammar=grammar
)
```
Sources: [llama_cpp/llama.py:839](), [llama_cpp/llama.py:885]().

### Integration with LlamaSampler and LlamaModel
During the generation loop in `Llama.generate`, the `LlamaSampler` uses the grammar to mask out invalid tokens.

1.  The `Llama` class initializes a `LlamaSampler` [llama_cpp/llama.py:724]().
2.  The `LlamaModel` class [llama_cpp/_internals.py:32]() handles the low-level model loading and vocabulary access via `llama_cpp.llama_model_load_from_file` [llama_cpp/_internals.py:57-59]().
3.  If a `grammar` is provided, it is associated with the sampling context during the call to `create_completion` or `generate` [llama_cpp/llama.py:885-886]().
4.  For every token generated, the `llama.cpp` core evaluates the current state of the grammar parser and restricts the available vocabulary.

Sources: [llama_cpp/llama.py:885-886](), [llama_cpp/llama.py:928](), [llama_cpp/_internals.py:32-70]().

## Summary of Key Components

| Component | File Path | Role |
|:---|:---|:---|
| `LlamaGrammar` | `llama_cpp/llama_grammar.py` | Python wrapper for GBNF data. [llama_cpp/llama_grammar.py:19]() |
| `json_schema_to_gbnf` | `llama_cpp/llama_grammar.py` | Utility function for schema conversion. [llama_cpp/llama_grammar.py:944]() |
| `Llama.generate` | `llama_cpp/llama.py` | The generator loop that accepts grammar constraints. [llama_cpp/llama.py:858]() |
| `LlamaModel` | `llama_cpp/_internals.py` | Wrapper for the underlying C++ model and vocab. [llama_cpp/_internals.py:32]() |

Sources: [llama_cpp/llama_grammar.py:19-21](), [llama_cpp/llama_grammar.py:944](), [llama_cpp/llama.py:724](), [llama_cpp/llama.py:858](), [llama_cpp/_internals.py:32]().

---

# Page: Custom Tokenization

# Custom Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/_logger.py](llama_cpp/_logger.py)
- [llama_cpp/llama_cache.py](llama_cpp/llama_cache.py)
- [llama_cpp/llama_grammar.py](llama_cpp/llama_grammar.py)
- [llama_cpp/llama_tokenizer.py](llama_cpp/llama_tokenizer.py)
- [tests/test_llama_grammar.py](tests/test_llama_grammar.py)

</details>



## Purpose and Scope

This document covers the tokenization system in `llama-cpp-python`, which provides interfaces for converting text to token sequences and vice versa. The tokenization layer abstracts the process of encoding text into model-compatible token IDs and decoding tokens back into human-readable text.

This page documents the `BaseLlamaTokenizer` interface [llama_cpp/llama_tokenizer.py:14-43](), the two built-in tokenizer implementations (`LlamaTokenizer` and `LlamaHFTokenizer`) [llama_cpp/llama_tokenizer.py:45-120](), and how to implement custom tokenizers for specialized use cases.

---

## Tokenization System Architecture

The tokenization system in `llama-cpp-python` provides a pluggable architecture that allows users to swap between different tokenization backends while maintaining a consistent interface via the `BaseLlamaTokenizer` abstract base class [llama_cpp/llama_tokenizer.py:14-14]().

### Class Hierarchy

```mermaid
classDiagram
    class BaseLlamaTokenizer {
        <<abstract>>
        +tokenize(text: bytes, add_bos: bool, special: bool) List[int]
        +detokenize(tokens: List[int], prev_tokens: Optional[List[int]], special: bool) bytes
    }
    
    class LlamaTokenizer {
        -_model: LlamaModel
        +tokenize(text: bytes, add_bos: bool, special: bool) List[int]
        +detokenize(tokens: List[int], prev_tokens: Optional[List[int]], special: bool) bytes
        +encode(text: str, add_bos: bool, special: bool) List[int]
        +decode(tokens: List[int]) str
        +from_ggml_file(path: str) LlamaTokenizer
    }
    
    class LlamaHFTokenizer {
        -hf_tokenizer: Any
        +tokenize(text: bytes, add_bos: bool, special: bool) List[int]
        +detokenize(tokens: List[int], prev_tokens: Optional[List[int]], special: bool) bytes
        +from_pretrained(model_name: str) LlamaHFTokenizer
    }
    
    BaseLlamaTokenizer <|-- LlamaTokenizer
    BaseLlamaTokenizer <|-- LlamaHFTokenizer
```

**Sources:** [llama_cpp/llama_tokenizer.py:14-120]()

### Natural Language to Code Entity Mapping

This diagram illustrates how text strings from the user space are processed through the code entities within the tokenization layer.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InputText["'Hello World' (String)"]
        OutputText["'Hello World' (String)"]
    end

    subgraph "CodeEntitySpace"
        LlamaClass["Llama Class (llama_cpp/llama.py)"]
        Tokenizer["BaseLlamaTokenizer (llama_cpp/llama_tokenizer.py)"]
        Encode["LlamaTokenizer.encode()"]
        Decode["LlamaTokenizer.decode()"]
        NativeTokenize["LlamaModel.tokenize()"]
        NativeDetokenize["LlamaModel.detokenize()"]
    end

    InputText --> LlamaClass
    LlamaClass --> Encode
    Encode --> NativeTokenize
    NativeTokenize -->|"Returns List[int]"| LlamaClass
    
    LlamaClass --> Decode
    Decode --> NativeDetokenize
    NativeDetokenize -->|"Returns bytes"| Decode
    Decode --> OutputText
```

**Sources:** [llama_cpp/llama_tokenizer.py:45-75]()

---

## BaseLlamaTokenizer Interface

The `BaseLlamaTokenizer` abstract base class [llama_cpp/llama_tokenizer.py:14-43]() defines the minimal interface that all tokenizers must implement. This abstraction allows the high-level `Llama` class to accept a `tokenizer` override during initialization.

### Required Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `tokenize` | `text: bytes`, `add_bos: bool`, `special: bool` | `List[int]` | Convert UTF-8 encoded bytes to token IDs [llama_cpp/llama_tokenizer.py:16-26]() |
| `detokenize` | `tokens: List[int]`, `prev_tokens: Optional[List[int]]`, `special: bool` | `bytes` | Convert token IDs back to UTF-8 bytes [llama_cpp/llama_tokenizer.py:28-42]() |

### Key Design Considerations

*   **Byte-Level Interface**: Both `tokenize` and `detokenize` operate on `bytes` to ensure proper handling of UTF-8 encoding edge cases and compatibility with the underlying `llama.cpp` library [llama_cpp/llama_tokenizer.py:22-34]().
*   **Offset Mapping**: The `prev_tokens` parameter in `detokenize` [llama_cpp/llama_tokenizer.py:32-32]() enables offset-based decoding. This is particularly critical for `LlamaHFTokenizer` to handle token boundaries that don't align with character boundaries during streaming [llama_cpp/llama_tokenizer.py:95-102]().

**Sources:** [llama_cpp/llama_tokenizer.py:14-43](), [llama_cpp/llama_tokenizer.py:95-102]()

---

## Built-in Tokenizer Implementations

### LlamaTokenizer

The `LlamaTokenizer` class [llama_cpp/llama_tokenizer.py:45-75]() uses the tokenization logic embedded within the GGUF model file. It delegates calls to the internal `_model` (an instance of `LlamaModel`) [llama_cpp/llama_tokenizer.py:47-52]().

**Implementation Details:**
*   **Delegation**: `tokenize` and `detokenize` directly call the underlying model's native methods [llama_cpp/llama_tokenizer.py:52-60]().
*   **Convenience Wrappers**: Provides `encode()` for `str` to `List[int]` and `decode()` for `List[int]` to `str`, handling UTF-8 conversion internally [llama_cpp/llama_tokenizer.py:62-70]().
*   **Vocab-Only Loading**: The `from_ggml_file` class method allows loading just the vocabulary from a GGUF file by setting `vocab_only=True` in the `Llama` constructor [llama_cpp/llama_tokenizer.py:73-74]().

**Sources:** [llama_cpp/llama_tokenizer.py:45-75]()

### LlamaHFTokenizer

The `LlamaHFTokenizer` class [llama_cpp/llama_tokenizer.py:77-120]() integrates with HuggingFace's `transformers` library. This is useful for models that require specific HuggingFace tokenizers not fully captured by the GGUF format.

```mermaid
sequenceDiagram
    participant User
    participant HF_Tok as "LlamaHFTokenizer"
    participant AutoTok as "transformers.AutoTokenizer"

    User->>HF_Tok: from_pretrained("model_name")
    HF_Tok->>AutoTok: from_pretrained()
    AutoTok-->>HF_Tok: Returns hf_tokenizer
    
    Note over User,HF_Tok: Detokenization with Context
    User->>HF_Tok: detokenize(tokens, prev_tokens)
    HF_Tok->>HF_Tok: Decode (prev_tokens + tokens)
    HF_Tok->>HF_Tok: Decode (prev_tokens)
    HF_Tok-->>User: Return suffix (new text only)
```

**Key Features:**
*   **Dependency**: Requires `transformers` library [llama_cpp/llama_tokenizer.py:111-116]().
*   **Special Token Handling**: Maps the `special` flag to HuggingFace's `skip_special_tokens` [llama_cpp/llama_tokenizer.py:94-94]().
*   **Prefix Decoding**: To maintain correctness during streaming, it decodes the entire sequence (previous + current) and subtracts the previous text to avoid issues with multi-byte characters or sub-word merging [llama_cpp/llama_tokenizer.py:95-102]().

**Sources:** [llama_cpp/llama_tokenizer.py:77-120]()

---

## Integration with Llama Class

The `Llama` class constructor accepts an optional `tokenizer` parameter. If provided, this custom tokenizer is used for all internal operations including prompt processing and response generation.

### Tokenizer Selection Logic

```mermaid
graph TD
    Start["Llama.__init__(..., tokenizer=?)"]
    CheckTok{"Is tokenizer None?"}
    UseCustom["Use provided BaseLlamaTokenizer"]
    DefaultTok["Initialize default LlamaTokenizer(self)"]
    
    Start --> CheckTok
    CheckTok -- "No" --> UseCustom
    CheckTok -- "Yes" --> DefaultTok
```

**Sources:** [llama_cpp/llama_tokenizer.py:41-41]()

---

## Creating Custom Tokenizers

To implement a custom tokenizer, inherit from `BaseLlamaTokenizer` and implement the abstract methods. This is necessary for supporting external tokenization services or proprietary formats.

```python
from llama_cpp.llama_tokenizer import BaseLlamaTokenizer

class MyCustomTokenizer(BaseLlamaTokenizer):
    def tokenize(self, text: bytes, add_bos: bool = True, special: bool = True):
        # Implementation here
        pass

    def detokenize(self, tokens: List[int], prev_tokens=None, special=False):
        # Implementation here
        pass
```

**Sources:** [llama_cpp/llama_tokenizer.py:14-43]()

---

# Page: Speculative Decoding

# Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/llama.py](llama_cpp/llama.py)
- [llama_cpp/llama_speculative.py](llama_cpp/llama_speculative.py)
- [tests/test_llama_speculative.py](tests/test_llama_speculative.py)

</details>



## Purpose and Scope

This document explains speculative decoding functionality in `llama-cpp-python`, which accelerates text generation by using a draft system to predict multiple candidate tokens that the main model evaluates in parallel. This feature reduces the number of sequential inference passes required during generation.

The package supports two primary speculative methods:
1. **Draft Models**: Using a smaller, faster neural network to predict tokens.
2. **Prompt Lookup Decoding**: Using n-gram matching within the existing context to predict repetitions.

**Sources:** [llama_cpp/llama.py:110-111](), [llama_cpp/llama_speculative.py:1-64]()

## Overview

Speculative decoding is an optimization technique that trades computational redundancy for reduced latency. A "draft" system proposes multiple candidate tokens at each generation step. The main model then evaluates all candidates in a single batch, accepting tokens that match its predictions and rejecting those that don't.

The technique is particularly effective when:
- The draft system is substantially faster than the main model.
- The draft predictions have reasonable accuracy.
- Generation is latency-sensitive rather than throughput-sensitive.

**Sources:** [llama_cpp/llama.py:913-960](), [llama_cpp/llama_speculative.py:17-18]()

## Architecture

### System Components and Code Entities

The following diagram bridges the high-level speculative concepts to the specific classes and methods in the codebase.

```mermaid
graph TB
    subgraph "Core Interface"
        A["Llama Class<br/>llama_cpp/llama.py"]
    end
    
    subgraph "Speculative Logic Space"
        B["LlamaDraftModel (ABC)<br/>llama_cpp/llama_speculative.py"]
        C["LlamaPromptLookupDecoding<br/>llama_cpp/llama_speculative.py"]
    end
    
    subgraph "Execution Pipeline"
        D["Llama.generate()<br/>llama_cpp/llama.py"]
        E["Llama._logits_all = True<br/>llama_cpp/llama.py"]
    end
    
    A -->|"contains"| B
    B -->|"implemented by"| C
    A -->|"executes"| D
    D -->|"requires"| E
    D -->|"calls"| B
```

**Sources:** [llama_cpp/llama.py:45](), [llama_cpp/llama.py:111](), [llama_cpp/llama.py:341](), [llama_cpp/llama_speculative.py:9-17]()

### Generation Flow with Speculative Decoding

The `Llama.generate` method handles the coordination between the main model and the draft system.

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant L as "Llama.generate()"
    participant D as "LlamaDraftModel.__call__"
    participant C as "llama_cpp (C API)"
    
    U->>L: "start generation"
    loop "until max_tokens"
        L->>C: "llama_decode (current tokens)"
        L->>L: "sample next token"
        
        Note over L,D: "Speculative Branch"
        L->>D: "__call__(input_ids)"
        D-->>L: "draft_tokens (np.ndarray)"
        
        L->>L: "append draft_tokens to batch"
        L->>C: "llama_decode (batch with draft)"
        
        L->>L: "validate draft tokens against logits"
        alt "mismatch detected"
            L->>C: "llama_kv_cache_seq_rm"
            Note over L: "Truncate to last valid token"
        end
        L-->>U: "yield accepted tokens"
    end
```

**Sources:** [llama_cpp/llama.py:822-961](), [llama_cpp/llama.py:946-960]()

## Configuration

### Initialization Parameters

The `draft_model` parameter is passed during `Llama` initialization. When provided, the internal state is adjusted to support parallel validation.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `draft_model` | `Optional[LlamaDraftModel]` | `None` | The draft system instance. |
| `logits_all` | `bool` | `False` | Forced to `True` if `draft_model` is present. |

**Sources:** [llama_cpp/llama.py:110-111](), [llama_cpp/llama.py:341]()

## Prompt Lookup Decoding

`LlamaPromptLookupDecoding` is a non-neural draft system that implements the `LlamaDraftModel` interface. It searches the existing `input_ids` for n-gram matches to predict the next tokens.

### Implementation Logic
1. **N-gram Search**: It takes the trailing tokens of the current sequence (up to `max_ngram_size`). [llama_cpp/llama_speculative.py:32-37]()
2. **Sliding Window**: It uses `np.lib.stride_tricks.sliding_window_view` to find occurrences of that n-gram earlier in the sequence. [llama_cpp/llama_speculative.py:34-40]()
3. **Candidate Selection**: If a match is found, it returns the tokens immediately following that match as candidates. [llama_cpp/llama_speculative.py:46-52]()

**Sources:** [llama_cpp/llama_speculative.py:17-64](), [tests/test_llama_speculative.py:6-21]()

### Example Usage

```python
from llama_cpp import Llama
from llama_cpp.llama_speculative import LlamaPromptLookupDecoding

# Initialize with Prompt Lookup (no second model file needed)
llm = Llama(
    model_path="path/to/model.gguf",
    draft_model=LlamaPromptLookupDecoding(max_ngram_size=3, num_pred_tokens=10)
)

# Generation now uses n-gram lookups to speed up repetitive text
for token in llm.generate("Repeat: Hello World. Repeat: "):
    print(token)
```

**Sources:** [llama_cpp/llama_speculative.py:20-23](), [llama_cpp/llama.py:122-134]()

## Implementation Details

### The Draft Interface
All speculative systems must inherit from the `LlamaDraftModel` abstract base class and implement the `__call__` method.

```python
class LlamaDraftModel(abc.ABC):
    @abc.abstractmethod
    def __call__(
        self, input_ids: npt.NDArray[np.intc], /, **kwargs: Any
    ) -> npt.NDArray[np.intc]:
        raise NotImplementedError()
```

**Sources:** [llama_cpp/llama_speculative.py:9-14]()

### Token Validation and KV Cache Management
In the `Llama.generate` loop, if a draft prediction is rejected, the KV cache must be synchronized with the main model's actual state.

```python
if sample_idx < self.n_tokens and token != self._input_ids[sample_idx]:
    self.n_tokens = sample_idx
    self._ctx.kv_cache_seq_rm(-1, self.n_tokens, -1)
    break
```

This ensures that the hidden states for rejected tokens are removed from the sequence before the next iteration.

**Sources:** [llama_cpp/llama.py:946-949]()

### Logits Requirement
When `draft_model` is active, the model must produce logits for all tokens in the batch (not just the last one) to allow the sampler to verify every speculative token. This is enforced during initialization:
`self._logits_all = logits_all if draft_model is None else True`

**Sources:** [llama_cpp/llama.py:341]()

## Key Classes and Methods

| Entity | Location | Role |
|--------|----------|------|
| `LlamaDraftModel` | [llama_cpp/llama_speculative.py:9]() | Abstract base class for all speculative systems. |
| `LlamaPromptLookupDecoding` | [llama_cpp/llama_speculative.py:17]() | Implements speculative decoding via n-gram matching. |
| `find_candidate_pred_tokens` | [llama_cpp/llama_speculative.py:25]() | Static method performing the actual n-gram search logic. |
| `Llama.generate` | [llama_cpp/llama.py:822]() | Orchestrates the drafting and validation steps. |

**Sources:** [llama_cpp/llama_speculative.py:9-64](), [llama_cpp/llama.py:822-961]()

---

# Page: Server Component

# Server Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/server/__init__.py](llama_cpp/server/__init__.py)
- [llama_cpp/server/__main__.py](llama_cpp/server/__main__.py)
- [llama_cpp/server/app.py](llama_cpp/server/app.py)

</details>



The Server Component in `llama-cpp-python` provides an OpenAI API-compatible web server built on **FastAPI**. It allows users to serve local LLM models through familiar HTTP endpoints, enabling seamless integration with existing applications and libraries (like the OpenAI Python client) by implementing compatible interfaces for completions, chat, embeddings, and more.

For information about specific server configuration options, see [Server Configuration](#7.1).

## Architecture Overview

The server is designed to manage one or more `llama.cpp` models via a proxy layer, making them accessible through high-level FastAPI routes.

### System Components Diagram
This diagram bridges the natural language concepts of the web server to the specific code entities found in the `llama_cpp.server` package.

```mermaid
graph TD
    subgraph "Request Layer"
        api_router["APIRouter (llama_cpp/server/app.py)"]
        auth_dep["get_api_key (llama_cpp/server/app.py)"]
    end
    
    subgraph "Logic Layer"
        llama_proxy["LlamaProxy (llama_cpp/server/model.py)"]
        event_pub["get_event_publisher (llama_cpp/server/app.py)"]
        req_res["prepare_request_resources (llama_cpp/server/app.py)"]
    end
    
    subgraph "Data & State"
        model_settings["ModelSettings (llama_cpp/server/settings.py)"]
        server_settings["ServerSettings (llama_cpp/server/settings.py)"]
        inner_lock["llama_inner_lock (llama_cpp/server/app.py)"]
        outer_lock["llama_outer_lock (llama_cpp/server/app.py)"]
    end

    api_router -- "Validates with" --> auth_dep
    api_router -- "Uses" --> llama_proxy
    api_router -- "Streaming via" --> event_pub
    event_pub -- "Configures" --> req_res
    req_res -- "Instantiates" --> llama_cpp_llama["llama_cpp.Llama"]
    
    llama_proxy -- "Holds" --> model_settings
    event_pub -- "Coordinates with" --> inner_lock
    event_pub -- "Coordinates with" --> outer_lock
```
Sources: [llama_cpp/server/app.py:48-90](), [llama_cpp/server/model.py:25-27](), [llama_cpp/server/settings.py:31-32]()

## Core Components

### 1. Application Creation and Configuration
The `create_app` function [llama_cpp/server/app.py:100-155]() is the central constructor for the server. It handles:
- **Settings Initialization**: Merges command-line arguments, environment variables, and optional YAML/JSON config files [llama_cpp/server/app.py:105-131]().
- **FastAPI Setup**: Configures middleware (CORS, Request ID) and includes the main API router [llama_cpp/server/app.py:133-147]().
- **Proxy Initialization**: Instantiates the `LlamaProxy` which will manage the lifecycle of the actual LLM instances [llama_cpp/server/app.py:150]().

For details on available flags and environment variables, see [Server Configuration](#7.1).

### 2. Model Management with LlamaProxy
The `LlamaProxy` class [llama_cpp/server/model.py:25-27]() acts as a container for multiple models. 
- It maintains a mapping of model aliases to `ModelSettings` [llama_cpp/server/model.py:25-27]().
- It ensures only one model is active in memory at a time to manage resources; calling the proxy with a new model alias will close the previous one and load the new one [llama_cpp/server/model.py:36-54]().
- It handles specialized model loading, such as attaching multimodal `ChatHandler` instances (e.g., `Llava15ChatHandler`, `MoondreamChatHandler`) when a `chat_format` and `clip_model_path` are provided [llama_cpp/server/model.py:74-173]().

For details on how models are swapped and how concurrency is handled, see [Model Management and Concurrency](#7.3).

### 3. Request Processing and Concurrency
The server employs a "double-lock" pattern using `llama_outer_lock` and `llama_inner_lock` [llama_cpp/server/app.py:64-90](). This allows the server to:
1. Prevent multiple threads from accessing the underlying `llama.cpp` context simultaneously.
2. Support request interruption: if `interrupt_requests` is enabled, a new incoming request can signal a currently streaming request to cancel [llama_cpp/server/app.py:200-215]().

### Request Execution Flow
The following diagram maps the execution flow from an HTTP request to the internal code functions.

```mermaid
sequenceDiagram
    participant C as Client
    participant R as APIRouter (app.py)
    participant P as LlamaProxy (model.py)
    participant EP as get_event_publisher (app.py)
    participant L as llama_cpp.Llama
    
    C->>R: POST /v1/chat/completions
    R->>P: get_llama_proxy() (Dependency)
    P->>P: __call__(model_alias)
    Note over P: Closes old model if switching
    P-->>R: Returns Llama instance
    
    alt is streaming
        R->>EP: get_event_publisher(...)
        EP->>L: llama_call (run_in_threadpool)
        loop Tokens
            L-->>EP: yield chunk
            EP-->>C: SSE data: {...}
        end
    else non-streaming
        R->>L: create_chat_completion(...)
        L-->>C: JSON Response
    end
```
Sources: [llama_cpp/server/app.py:191-233](), [llama_cpp/server/model.py:36-54]()

## API Endpoints

The server implements standard OpenAI-compatible routes and custom "extra" routes for utility tasks.

| Endpoint | Method | Code Entity / Handler | Purpose |
| :--- | :--- | :--- | :--- |
| `/v1/completions` | POST | `create_completion` | Legacy text completion |
| `/v1/chat/completions` | POST | `create_chat_completion` | Modern chat interface |
| `/v1/embeddings` | POST | `create_embedding` | Generate vector embeddings |
| `/v1/models` | GET | `get_models` | List available model aliases |
| `/extras/tokenize` | POST | `tokenize` | Convert text to token IDs |
| `/extras/detokenize` | POST | `detokenize` | Convert IDs back to text |

For a full list of request/response schemas, see [API Endpoints](#7.2).

## Authentication
The server supports API Key authentication. When configured in `ServerSettings`, the `get_api_key` dependency validates the `Authorization: Bearer <key>` header. If the key is missing or incorrect, it raises an `HTTP_401_UNAUTHORIZED` exception.

Sources: [llama_cpp/server/app.py:237-258](), [llama_cpp/server/settings.py:32]()

## Usage
The server can be started via the command line:

```bash
python3 -m llama_cpp.server --model <path_to_model.gguf>
```

Once running, it provides interactive documentation via Swagger UI at `/docs`.

Sources: [llama_cpp/server/app.py:134-139](), [llama_cpp/server/__main__.py:18-19](), [llama_cpp/server/settings.py:32]()

---

# Page: Server Configuration

# Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/server/configs/gemma-4-12b-it-qat.json](examples/server/configs/gemma-4-12b-it-qat.json)
- [examples/server/configs/gpt-oss-120b.json](examples/server/configs/gpt-oss-120b.json)
- [examples/server/configs/qwen3.5-0.8b.json](examples/server/configs/qwen3.5-0.8b.json)
- [examples/server/configs/qwen3.6-27b.json](examples/server/configs/qwen3.6-27b.json)
- [examples/server/configs/qwen3.6-35b-a3b.json](examples/server/configs/qwen3.6-35b-a3b.json)
- [llama_cpp/server/cli.py](llama_cpp/server/cli.py)
- [llama_cpp/server/errors.py](llama_cpp/server/errors.py)
- [llama_cpp/server/model.py](llama_cpp/server/model.py)
- [llama_cpp/server/settings.py](llama_cpp/server/settings.py)
- [llama_cpp/server/types.py](llama_cpp/server/types.py)

</details>



This document explains how to configure the OpenAI-compatible server component in `llama-cpp-python`. It covers `ServerSettings`, `ModelSettings`, multi-model configuration via `LlamaProxy`, and the different methods for providing configuration values via CLI, environment variables, or configuration files.

## Configuration Overview

The server's configuration is primarily handled by Pydantic-based settings classes which validate and type-check inputs from various sources.

- **`ServerSettings`**: Controls the FastAPI/Uvicorn HTTP server behavior (host, port, security). [llama_cpp/server/settings.py:202-231]()
- **`ModelSettings`**: Defines how a specific `Llama` model instance is loaded (path, GPU layers, context size). [llama_cpp/server/settings.py:17-191]()
- **`ConfigFileSettings`**: A container used when loading from a configuration file, allowing for multiple `ModelSettings` objects. [llama_cpp/server/settings.py:237-240]()

### Configuration Hierarchy and Data Flow

The following diagram bridges the natural language configuration concepts to the specific code entities that manage them.

**Code Entity Space: Configuration Flow**

```mermaid
graph TD
    subgraph "InputSources"
        cli_args["argparse.Namespace"]
        env_vars["os.environ"]
        json_file["config.json / .yaml"]
    end
    
    subgraph "DataParsing [llama_cpp/server/cli.py]"
        parse_args["parse_model_from_args"]
        add_args["add_args_from_model"]
    end

    subgraph "SettingsObjects [llama_cpp/server/settings.py]"
        S_Set["ServerSettings"]
        M_Set["ModelSettings"]
        C_Set["ConfigFileSettings"]
    end
    
    subgraph "RuntimeManagement"
        App["llama_cpp.server.app:create_app"]
        Proxy["llama_cpp.server.model:LlamaProxy"]
    end
    
    cli_args --> parse_args
    env_vars --> S_Set
    env_vars --> M_Set
    
    json_file --> C_Set
    C_Set --> S_Set
    C_Set -->|List of| M_Set
    
    parse_args --> S_Set
    parse_args --> M_Set
    
    S_Set --> App
    M_Set --> Proxy
    Proxy -->|Instantiates| Llama["llama_cpp.Llama"]
```

Sources: [llama_cpp/server/settings.py:17-240](), [llama_cpp/server/cli.py:82-129](), [llama_cpp/server/__main__.py:43-89]()

## Server Settings

`ServerSettings` manages the infrastructure layer of the API. It inherits from `pydantic_settings.BaseSettings`, allowing it to automatically pull from environment variables. [llama_cpp/server/settings.py:202-202]()

| Setting | Default | Description |
|---------|---------|-------------|
| `host` | "localhost" | Listen address for the server. [llama_cpp/server/settings.py:205]() |
| `port` | 8000 | Listen port. [llama_cpp/server/settings.py:206]() |
| `api_key` | None | Optional API key for Bearer authentication. [llama_cpp/server/settings.py:214]() |
| `interrupt_requests` | True | If True, new requests can interrupt pending ones via the double-lock mechanism. [llama_cpp/server/settings.py:220]() |
| `disable_ping_events` | False | Disables the "ping" comments in SSE streams. [llama_cpp/server/settings.py:228]() |

Sources: [llama_cpp/server/settings.py:202-231]()

## Model Settings

`ModelSettings` contains all parameters required to initialize the underlying `llama.cpp` context. [llama_cpp/server/settings.py:17-18]()

### Hardware and Performance
- **`n_gpu_layers`**: Number of layers to offload to GPU. Set to `-1` for all layers. [llama_cpp/server/settings.py:28-32]()
- **`n_ctx`**: The context window size (default: 2048). [llama_cpp/server/settings.py:69]()
- **`n_threads`**: Number of CPU threads. Defaults to half of available cores. [llama_cpp/server/settings.py:76-80]()
- **`flash_attn`**: Boolean to enable flash attention kernels. [llama_cpp/server/settings.py:106-108]()
- **`type_k` / `type_v`**: KV cache quantization types. [llama_cpp/server/settings.py:179-186]()

### Tokenizer and Specialized Loading
- **`hf_tokenizer_config_path`**: Path to a HuggingFace `tokenizer_config.json`. [llama_cpp/server/settings.py:156-159]()
- **`draft_model`**: Used for speculative decoding (e.g., `prompt-lookup-decoding`). [llama_cpp/server/settings.py:170-173]()
- **`chat_format`**: Specifies the template (e.g., `llama-3`, `chatml`). [llama_cpp/server/settings.py:130-133]()

Sources: [llama_cpp/server/settings.py:17-191]()

## Multi-Model Management with LlamaProxy

The `LlamaProxy` class manages multiple models defined in the configuration. It implements a "lazy-loading" pattern where only one model is active in memory at a time to conserve resources. [llama_cpp/server/model.py:14-54]()

**Entity Mapping: Request to Model Instance**

```mermaid
sequenceDiagram
    participant Req as "HTTP Request (model='alias')"
    participant App as "llama_cpp.server.app"
    participant Proxy as "llama_cpp.server.model:LlamaProxy"
    participant Llama as "llama_cpp.Llama"

    Req->>App: POST /v1/chat/completions
    App->>Proxy: __call__(model='alias')
    
    alt Requested model is current
        Proxy-->>App: Return self._current_model
    else New model requested
        Proxy->>Llama: close() (previous model)
        Proxy->>Proxy: load_llama_from_model_settings(settings)
        Llama->>Proxy: __init__(...)
        Proxy-->>App: Return new self._current_model
    end
```

Sources: [llama_cpp/server/model.py:36-54]()

## Configuration Methods

### 1. Configuration Files (JSON/YAML)
The server can load complex configurations via a file path passed to the `CONFIG_FILE` environment variable or `--config_file` CLI argument. [llama_cpp/server/__main__.py:48-52]()

If a `.yaml` or `.yml` file is detected, the server uses `PyYAML` to parse it before validating against `ConfigFileSettings`. [llama_cpp/server/__main__.py:64-70]()

```json
{
  "host": "0.0.0.0",
  "models": [
    {
      "model": "path/to/model_a.gguf",
      "model_alias": "text-model"
    },
    {
      "model": "path/to/model_b.gguf",
      "model_alias": "vision-model",
      "chat_format": "llava-1-5",
      "clip_model_path": "path/to/clip.gguf"
    }
  ]
}
```
Examples of configuration files can be found in `examples/server/configs/`:
- `examples/server/configs/gpt-oss-120b.json`
- `examples/server/configs/gemma-4-12b-it-qat.json`
- `examples/server/configs/qwen3.6-27b.json`
- `examples/server/configs/qwen3.5-0.8b.json`
- `examples/server/configs/qwen3.6-35b-a3b.json`

Sources: [llama_cpp/server/__main__.py:57-76](), [llama_cpp/server/settings.py:237-240](), [examples/server/configs/gpt-oss-120b.json:1-17]()

### 2. Command Line Interface (CLI)
The `llama_cpp.server.cli` module dynamically generates CLI arguments from the Pydantic models using `add_args_from_model`. [llama_cpp/server/cli.py:82]()

- **Boolean flags**: Handled via `_parse_bool_arg`, supporting values like `true`, `1`, `on`, `yes`. [llama_cpp/server/cli.py:55-70]()
- **JSON objects**: Arguments requiring dictionaries (like `chat_template_kwargs`) are parsed via `_parse_json_object_arg`. [llama_cpp/server/cli.py:72-79]()

The entry point in `llama_cpp/server/__main__.py` executes the following logic:
1. Initialize `argparse.ArgumentParser`. [llama_cpp/server/__main__.py:45]()
2. Add arguments from `Settings` (a union of server and model settings). [llama_cpp/server/__main__.py:47]()
3. Parse and validate into `ServerSettings` and `ModelSettings`. [llama_cpp/server/__main__.py:78-79]()
4. Pass these to `create_app`. [llama_cpp/server/__main__.py:86-89]()

Sources: [llama_cpp/server/__main__.py:43-96](), [llama_cpp/server/cli.py:82-129]()

### 3. Environment Variables
Since the settings classes inherit from `BaseSettings`, any field can be set via environment variables (e.g., `HOST`, `PORT`, `MODEL`). [llama_cpp/server/settings.py:9-32]()

## Loading Logic for Specialized Models

`LlamaProxy.load_llama_from_model_settings` contains logic to automatically attach specialized handlers based on the `chat_format` setting. [llama_cpp/server/model.py:74-75]()

- **Multimodal**: If `chat_format` is `llava-1-5`, `llava-1-6`, `moondream`, `mtmd`, etc., it instantiates the corresponding `ChatHandler` (e.g., `Llava15ChatHandler`, `MTMDChatHandler`) using the provided `clip_model_path`. [llama_cpp/server/model.py:76-168]()
- **Speculative Decoding**: If `draft_model` is set to `prompt-lookup-decoding`, it wraps the model using `LlamaPromptLookupDecoding`. [llama_cpp/server/model.py:246-252]()
- **Tokenizer**: Supports loading HuggingFace tokenizers via `LlamaHFTokenizer` if `hf_tokenizer_config_path` or `hf_pretrained_model_name_or_path` is provided. [llama_cpp/server/model.py:218-239]()

Sources: [llama_cpp/server/model.py:74-260]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/server.md](docs/server.md)
- [examples/notebooks/Functions.ipynb](examples/notebooks/Functions.ipynb)
- [examples/server/README.md](examples/server/README.md)
- [examples/server/configs/bge-small-en-v1.5.json](examples/server/configs/bge-small-en-v1.5.json)
- [llama_cpp/llama_cpp_ext.py](llama_cpp/llama_cpp_ext.py)
- [llama_cpp/server/__init__.py](llama_cpp/server/__init__.py)
- [llama_cpp/server/__main__.py](llama_cpp/server/__main__.py)
- [llama_cpp/server/app.py](llama_cpp/server/app.py)

</details>



This page documents the OpenAI-compatible HTTP API endpoints provided by the `llama-cpp-python` server component. These endpoints allow applications to interact with local LLMs using an interface compatible with OpenAI's API, facilitating seamless integration with existing tools and libraries.

The server is built using **FastAPI** and uses a **LlamaProxy** to manage model instances and concurrency.

## API Architecture Overview

The following diagram bridges the "Natural Language Space" (HTTP requests) to the "Code Entity Space" (classes and functions in `llama_cpp/server/app.py`).

```mermaid
graph TD
    subgraph "HTTP Layer"
        POST_Comp["POST /v1/completions"]
        POST_Chat["POST /v1/chat/completions"]
        POST_Embed["POST /v1/embeddings"]
        GET_Models["GET /v1/models"]
        POST_Responses["POST /v1/responses"]
        WS_Responses["WS /v1/responses"]
        GET_Healthz["GET /healthz"]
        GET_Metrics["GET /metrics"]
    end
    
    subgraph "FastAPI Router [llama_cpp/server/app.py]"
        Router["APIRouter(route_class=RouteErrorHandler)"]
        Handler["create_completion()"]
        ChatHandler["create_chat_completion()"]
        EmbedHandler["create_embedding()"]
        ModelsHandler["get_models()"]
        ResponsesHandler["create_response()"]
        ResponsesWSHandler["create_response_ws()"]
        HealthzHandler["healthz()"]
        MetricsHandler["metrics()"]
    end

    subgraph "Logic Layer"
        Proxy["LlamaProxy [llama_cpp/server/model.py]"]
        ResourcePrep["prepare_request_resources()"]
        Locking["get_llama_proxy() [Double-Lock Pattern]"]
    end

    subgraph "Core Engine"
        LlamaClass["Llama [llama_cpp/llama.py]"]
    end

    POST_Comp --> Router
    POST_Chat --> Router
    POST_Embed --> Router
    GET_Models --> Router
    POST_Responses --> Router
    WS_Responses --> Router
    GET_Healthz --> Router
    GET_Metrics --> Router
    
    Router --> Handler
    Router --> ChatHandler
    Router --> EmbedHandler
    Router --> ModelsHandler
    Router --> ResponsesHandler
    Router --> ResponsesWSHandler
    Router --> HealthzHandler
    Router --> MetricsHandler

    Handler & ChatHandler & EmbedHandler & ResponsesHandler --> Locking
    Locking --> Proxy
    Proxy --> ResourcePrep
    ResourcePrep --> LlamaClass
```

Sources: [llama_cpp/server/app.py:17-48](), [llama_cpp/server/app.py:62-90](), [llama_cpp/server/app.py:158-189](), [examples/server/README.md:113-123]()

## Core Endpoints

### 1. Text Completions
**Endpoint:** `POST /v1/completions`

Generates text completions for a given prompt. It supports both standard and streaming responses via Server-Sent Events (SSE).

*   **Request Model:** `CreateCompletionRequest` [llama_cpp/server/types.py:109-164]()
*   **Key Parameters:**
    *   `prompt`: The input text.
    *   `grammar`: Optional GBNF grammar string for constrained output [llama_cpp/server/types.py:153-153]().
    *   `logit_bias`: Adjusts token probabilities. Can be passed as raw IDs or mapped via `logit_bias_type="tokens"` [llama_cpp/server/app.py:170-175]().
    *   `stream`: If `True`, returns an `EventSourceResponse` [llama_cpp/server/app.py:348-358]().

### 2. Chat Completions
**Endpoint:** `POST /v1/chat/completions`

Provides a conversational interface compatible with the OpenAI Chat API.

*   **Request Model:** `CreateChatCompletionRequest` [llama_cpp/server/types.py:167-241]()
*   **Multimodal Support:** Supports `image_url` content types for models like LLaVA [docs/server.md:121-143]().
*   **Function Calling:** Supports tool definitions and `tool_choice` for structured output [examples/notebooks/Functions.ipynb:77-102]().
*   **Implementation:** Utilizes `llama_cpp.Llama.create_chat_completion` to handle message templates and formatting [llama_cpp/server/app.py:516-527]().

### 3. Embeddings
**Endpoint:** `POST /v1/embeddings`

Generates vector representations of input text.

*   **Request Model:** `CreateEmbeddingRequest` [llama_cpp/server/types.py:244-253]()
*   **Logic:** Calls `llama.create_embedding(input)` on the underlying model instance [llama_cpp/server/app.py:361-373]().

### 4. Model Management
**Endpoint:** `GET /v1/models`

Lists available models managed by the `LlamaProxy`.

*   **Response:** Returns a `ModelList` containing metadata for all configured models [llama_cpp/server/app.py:529-549]().

Sources: [llama_cpp/server/app.py:264-549](), [llama_cpp/server/types.py:109-253](), [docs/server.md:100-143]()

## Utility and Extra Endpoints

The server provides specialized endpoints for tokenization and debugging that extend beyond the OpenAI spec.

| Endpoint | Request Type | Description |
| :--- | :--- | :--- |
| `POST /v1/responses` | N/A | Stateless Responses API compatibility for clients that use response items and response events. [examples/server/README.md:118]() |
| `WS /v1/responses` | N/A | Stateful websocket Responses transport with per-connection `previous_response_id` replay. [examples/server/README.md:119]() |
| `GET /healthz` | N/A | Returns a simple typed health response. [examples/server/README.md:121]() |
| `GET /metrics` | N/A | Exposes scheduler, cache, draft, and model metrics in Prometheus text format. [examples/server/README.md:122]() |
| `/extras/tokenize` | `TokenizeInputRequest` | Converts text to token IDs [llama_cpp/server/app.py:556-567](). |
| `/extras/tokenize/count` | `TokenizeInputRequest` | Returns the integer count of tokens [llama_cpp/server/app.py:571-582](). |
| `/extras/detokenize` | `DetokenizeInputRequest` | Converts token IDs back to a string [llama_cpp/server/app.py:586-597](). |
| `/v1/engines/copilot-codex/completions` | `CreateCompletionRequest` | Alias for standard completions to support GitHub Copilot [llama_cpp/server/app.py:551-554](). |

Sources: [llama_cpp/server/app.py:551-597](), [llama_cpp/server/types.py:39-44](), [examples/server/README.md:118-122]()

## Data Flow and Resource Management

The server uses a **Double-Lock Pattern** in `get_llama_proxy()` to manage concurrent access to the underlying `llama.cpp` model, which is not thread-safe for simultaneous inference.

```mermaid
sequenceDiagram
    participant C as Client
    participant A as app.py
    participant P as LlamaProxy [llama_cpp/server/model.py]
    participant L as Llama [llama_cpp/llama.py]

    C->>A: POST /v1/chat/completions (stream=true)
    A->>A: acquire llama_outer_lock [llama_cpp/server/app.py:77]()
    A->>A: acquire llama_inner_lock [llama_cpp/server/app.py:80]()
    A->>A: release llama_outer_lock [llama_cpp/server/app.py:83]()
    Note over A: inner_lock held during inference
    A->>P: __call__(body_model) [llama_cpp/server/app.py:169]()
    P->>L: prepare_request_resources()
    Note over A: Setup Grammar & LogitsProcessors
    A->>L: llama_call (inference loop) [llama_cpp/server/app.py:207]()
    loop Token Generation
        L->>A: next chunk
        A->>C: SSE data chunk
        alt interrupt_requests=True
            A->>A: check llama_outer_lock.locked() [llama_cpp/server/app.py:213]()
            Note over A: If new request arrives, cancel current
        end
    end
    A->>A: release llama_inner_lock [llama_cpp/server/app.py:86]()
```

### Request Resource Preparation
The function `prepare_request_resources` transforms HTTP request parameters into internal `llama-cpp` objects:
1.  **Grammar:** Converts GBNF strings into `LlamaGrammar` objects [llama_cpp/server/app.py:177-178]().
2.  **Logit Bias:** Maps token strings to `input_ids` if `logit_bias_type` is `"tokens"` [llama_cpp/server/app.py:170-175]().
3.  **Logits Processors:** Injects a `MinTokensLogitsProcessor` if `min_tokens > 0` [llama_cpp/server/app.py:180-188]().

Sources: [llama_cpp/server/app.py:73-90](), [llama_cpp/server/app.py:158-189](), [llama_cpp/server/app.py:191-222]()

## Error Handling

The server implements a custom `RouteErrorHandler` to map internal errors to OpenAI-compatible responses.

*   **Context Length:** If requested tokens exceed the model's context, it returns `400 Bad Request` with `context_length_exceeded` [llama_cpp/server/errors.py:48-83]().
*   **Model Missing:** If a requested model alias is not found in the `LlamaProxy`, it returns `model_not_found` [llama_cpp/server/errors.py:86-99]().
*   **Tracebacks:** Unexpected exceptions are wrapped in a `500 Internal Server Error` and printed to `stderr` [llama_cpp/server/errors.errors.py:151-160]().

Sources: [llama_cpp/server/errors.py:102-160](), [llama_cpp/server/app.py:45-48]()

---

# Page: Model Management and Concurrency

# Model Management and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/server/__init__.py](llama_cpp/server/__init__.py)
- [llama_cpp/server/__main__.py](llama_cpp/server/__main__.py)
- [llama_cpp/server/app.py](llama_cpp/server/app.py)
- [llama_cpp/server/model.py](llama_cpp/server/model.py)
- [llama_cpp/server/settings.py](llama_cpp/server/settings.py)

</details>



This document describes how the `llama-cpp-python` server manages multiple models and handles concurrent requests. The server component provides thread-safe model management through the `LlamaProxy` class and implements a sophisticated concurrency control mechanism using a double-lock pattern.

## Overview

The server's model management system addresses two primary concerns:

1.  **Model Management**: Loading, switching between, and unloading multiple model configurations through the `LlamaProxy` class [llama_cpp/server/model.py:14-15]().
2.  **Concurrency Control**: Ensuring thread-safe access to models and enabling request interruption through a double-lock mechanism involving `llama_outer_lock` and `llama_inner_lock` [llama_cpp/server/app.py:64-65]().

These systems work together to allow the server to serve multiple models while handling concurrent requests efficiently and safely.

Sources: [llama_cpp/server/app.py:62-90](), [llama_cpp/server/model.py:14-35]()

## LlamaProxy Architecture

The `LlamaProxy` class serves as the central manager for all model instances in the server. It maintains a registry of model configurations and handles the lifecycle of `Llama` instances.

### Model Registry Structure

The `LlamaProxy` maintains a dictionary mapping model aliases to their `ModelSettings`:

*   **`_model_settings_dict`**: Maps model alias strings to `ModelSettings` objects containing full configuration [llama_cpp/server/model.py:18-22]().
*   **`_default_model_alias`**: The alias of the first model in the configuration list, used when no specific model is requested [llama_cpp/server/model.py:27-28]().
*   **`_current_model`**: The currently loaded `llama_cpp.Llama` instance [llama_cpp/server/model.py:24]().
*   **`_current_model_alias`**: The alias of the currently loaded model [llama_cpp/server/model.py:25]().

When initialized, `LlamaProxy` automatically loads the first model from the provided list and sets it as the default [llama_cpp/server/model.py:31-34]().

Sources: [llama_cpp/server/model.py:14-35]()

### Model Switching Logic

The `__call__` method implements the model switching logic. It checks if the requested model is already loaded; if not, it closes the current model and loads the new one.

**Model Selection and Switching Decision Tree**

```mermaid
flowchart TD
    Start["LlamaProxy.__call__(model: Optional[str])"] --> CheckNone{"model is None?"}
    CheckNone -->|Yes| UseDefault["model = _default_model_alias"]
    CheckNone -->|No| CheckExists{"model in _model_settings_dict?"}
    
    UseDefault --> CheckCurrent
    CheckExists -->|No| UseDefault
    CheckExists -->|Yes| CheckCurrent
    
    CheckCurrent{"model == _current_model_alias?"}
    CheckCurrent -->|Yes| ReturnCurrent["return _current_model"]
    CheckCurrent -->|No| CloseOld["_current_model.close()"]
    
    CloseOld --> LoadNew["load_llama_from_model_settings()"]
    LoadNew --> UpdateState["Update _current_model<br/>and _current_model_alias"]
    UpdateState --> ReturnNew["return new _current_model"]
```

This design ensures:
*   Invalid model names fall back to the default model [llama_cpp/server/model.py:40-41]().
*   Repeated requests for the same model avoid unnecessary reloading [llama_cpp/server/model.py:43-45]().
*   The previous model is properly closed before loading a new one [llama_cpp/server/model.py:47-48]().

Sources: [llama_cpp/server/model.py:36-54]()

### Model Loading

The static method `load_llama_from_model_settings` handles the initialization of a `Llama` instance from a `ModelSettings` object. This includes complex setup for multimodal handlers and speculative decoding.

| Configuration Aspect | Handled Parameters |
| :--- | :--- |
| **Chat Format** | Multimodal handlers (llava-1-5, llava-1-6, moondream, etc.) [llama_cpp/server/model.py:75-160](). |
| **Speculative Decoding** | Draft model configuration via `LlamaPromptLookupDecoding` [llama_cpp/server/model.py:265-271]() (not shown in provided code). |
| **Custom Tokenizers** | HuggingFace tokenizer support through `LlamaHFTokenizer` [llama_cpp/server/model.py:246-263]() (not shown in provided code). |
| **Model Loading** | Local file paths or HuggingFace Hub via `Llama.from_pretrained()` [llama_cpp/server/model.py:273-294]() (not shown in provided code). |

Sources: [llama_cpp/server/model.py:74-160]()

## Double-Lock Concurrency Pattern

The server implements a double-lock pattern to handle concurrent requests while enabling request interruption.

**Double-Lock Request Interruption Flow**

```mermaid
sequenceDiagram
    participant Client1 as "Client 1 (Streaming)"
    participant OuterLock as "llama_outer_lock"
    participant InnerLock as "llama_inner_lock"
    participant Proxy as "LlamaProxy"
    participant Client2 as "Client 2 (New Request)"
    
    Note over Client1,Client2: Request 1 starts streaming
    Client1->>OuterLock: acquire()
    OuterLock-->>Client1: acquired
    Client1->>InnerLock: acquire()
    InnerLock-->>Client1: acquired
    Client1->>OuterLock: release()
    Note over OuterLock: Released while streaming
    Client1->>Proxy: get model, start generation
    
    Note over Client1,Client2: Request 2 arrives
    Client2->>OuterLock: acquire()
    Note over OuterLock: Blocks - signals pending request
    
    loop Streaming chunks
        Client1->>Client1: Check llama_outer_lock.locked()
        alt outer lock is locked
            Client1->>Client1: Interrupt stream
            Client1->>InnerLock: release()
            Note over Client1: Stream ends early
        else outer lock is free
            Client1->>Client1: Continue streaming
        end
    end
    
    Client1->>InnerLock: release()
    InnerLock-->>Client2: Now Client2 can acquire
```

Sources: [llama_cpp/server/app.py:64-90](), [llama_cpp/server/app.py:191-207]()

### Lock Acquisition Pattern

The `get_llama_proxy` dependency implements the double-lock acquisition:

1.  **Outer Lock Acquired**: `llama_outer_lock` is acquired [llama_cpp/server/app.py:77]().
2.  **Inner Lock Acquired**: `llama_inner_lock` is acquired [llama_cpp/server/app.py:80]().
3.  **Outer Lock Released**: The outer lock is released [llama_cpp/server/app.py:82]().
4.  **Proxy Access**: The `_llama_proxy` is yielded to the request handler [llama_cpp/server/app.py:84]().
5.  **Inner Lock Released**: The inner lock is released in the `finally` block [llama_cpp/server/app.py:86]().

This pattern allows new requests to signal their arrival by blocking on the outer lock, while the inner lock protects actual model access.

Sources: [llama_cpp/server/app.py:73-90]()

### Request Interruption Mechanism

For streaming requests, the `get_event_publisher` function checks if `interrupt_requests` is enabled and monitors the outer lock status.

**Streaming Request Interruption Logic**

```mermaid
flowchart TD
    Start["Streaming Request Active"] --> CheckSetting{"interrupt_requests<br/>enabled?"}
    CheckSetting -->|No| Stream["Continue streaming normally"]
    CheckSetting -->|Yes| CheckLock
    
    Stream --> NextChunk["Generate next chunk"]
    NextChunk --> SendChunk["Send chunk to client"]
    SendChunk --> CheckDisconnect{"Client<br/>disconnected?"}
    CheckDisconnect -->|Yes| Cleanup
    CheckDisconnect -->|No| CheckLock
    
    CheckLock{"llama_outer_lock<br/>.locked()?"}
    CheckLock -->|No| Stream
    CheckLock -->|Yes| SendDone["Send [DONE] message"]
    SendDone --> Cleanup["Raise CancelledExc"]
    
    Cleanup --> End["Stream terminated"]
```

The interruption check occurs during the streaming loop:
```python
if interrupt_requests and llama_outer_lock.locked():
    await inner_send_chan.send(dict(data="[DONE]"))
    raise anyio.get_cancelled_exc_class()()
```
This specific code snippet is not fully visible in the provided `llama_cpp/server/app.py` excerpt, but the logic is implied by the `interrupt_requests` variable and the `llama_outer_lock` check within `get_event_publisher` [llama_cpp/server/app.py:201-202](). The `interrupt_requests` setting is defined in `ServerSettings` [llama_cpp/server/settings.py:219-222]().

Sources: [llama_cpp/server/app.py:191-207](), [llama_cpp/server/settings.py:219-222]()

## Multi-Model Configuration

The server supports serving multiple models through configuration files or command-line arguments.

### Configuration Structure

The `ConfigFileSettings` class extends `ServerSettings` to include a list of `ModelSettings`.

**Server Configuration Class Hierarchy**

```mermaid
classDiagram
    class ServerSettings {
        +str host
        +int port
        +bool interrupt_requests
    }
    
    class ModelSettings {
        +str model
        +Optional~str~ model_alias
        +int n_gpu_layers
    }
    
    class ConfigFileSettings {
        +List~ModelSettings~ models
    }
    
    ServerSettings <|-- ConfigFileSettings
    ConfigFileSettings "1" --> "*" ModelSettings
```

Sources: [llama_cpp/server/settings.py:17-183](), [llama_cpp/server/settings.py:202-241]()

### Model Selection in Requests

API endpoints receive model selection through request parameters. The `prepare_request_resources` function retrieves the specific model instance from the proxy:
```python
llama = llama_proxy(body_model)
```
[llama_cpp/server/app.py:169]().

The `LlamaProxy.__call__` method handles invalid model names by falling back to the default model [llama_cpp/server/model.py:40-41]().

Sources: [llama_cpp/server/app.py:158-189](), [llama_cpp/server/model.py:36-54]()

## Integration with FastAPI Endpoints

The concurrency and model management systems integrate with FastAPI through dependency injection.

**Dependency Injection and Lock Coordination**

```mermaid
graph LR
    subgraph "FastAPI Request Handling"
        Endpoint["Endpoint Handler<br/>(create_completion)"]
    end
    
    subgraph "Dependency Injection"
        GetProxy["get_llama_proxy()<br/>async generator"]
    end
    
    subgraph "Lock Management"
        OuterLock["llama_outer_lock"]
        InnerLock["llama_inner_lock"]
    end
    
    subgraph "Model Management"
        Proxy["_llama_proxy<br/>(LlamaProxy instance)"]
        LlamaInstance["Llama instance"]
    end
    
    Endpoint -->|"Depends()"| GetProxy
    GetProxy -->|"acquire/release"| OuterLock
    GetProxy -->|"acquire/release"| InnerLock
    GetProxy -->|"yield"| Proxy
    Proxy -->|"__call__(model)"| LlamaInstance
```

Streaming requests use `get_event_publisher` which wraps the proxy access in an `async with` block, ensuring the locks are held throughout the generation process [llama_cpp/server/app.py:203]().

Sources: [llama_cpp/server/app.py:73-90](), [llama_cpp/server/app.py:191-207]()

---

# Page: Low-Level APIs

# Low-Level APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/llama_cpp.py](llama_cpp/llama_cpp.py)

</details>





## Purpose and Scope

The Low-Level APIs provide direct access to llama.cpp functionality through two complementary layers: Python wrapper classes that manage native resources, and raw ctypes bindings to the C API. These APIs are designed for advanced users who need fine-grained control over model loading, context management, batch processing, or sampling behavior that goes beyond what the high-level `Llama` class provides.

For typical use cases involving text generation, chat completion, or embeddings, see the [High-Level API (Llama Class)](#4) documentation. The low-level APIs are primarily useful when:
- Building custom inference pipelines with non-standard sampling strategies
- Implementing specialized batching or sequence management
- Integrating llama.cpp into frameworks that require direct resource control
- Debugging or profiling specific components of the inference stack

This page provides an architectural overview of the low-level API layers. For detailed documentation of specific components, see:
- [Internal Wrappers](#8.1) — Document LlamaModel, LlamaContext, LlamaBatch, and LlamaSampler classes
- [C Bindings Layer](#8.2) — Explain the ctypes bindings for direct access to llama.cpp C API functions
- [Type Definitions](#8.3) — Document the ctypes structures, enums, and types used in the bindings

Sources: [llama_cpp/_internals.py:1-857](), [llama_cpp/llama_cpp.py:1-300]()

## Architectural Overview

The low-level APIs form a two-layer bridge between Python code and the native llama.cpp library:

**System Architecture: Natural Language to Code Entity Space**

```mermaid
graph TB
    subgraph "Python Application Layer"
        APP["User Code"]
    end
    
    subgraph "Internal Wrappers Layer (_internals.py)"
        LM["LlamaModel<br/>Model Loading & Vocab"]
        LC["LlamaContext<br/>Inference Context & KV Cache"]
        LB["LlamaBatch<br/>Token Batch Management"]
        LS["LlamaSampler<br/>Sampling Chain"]
        LTD["LlamaTokenDataArray<br/>Logits Container"]
    end
    
    subgraph "C Bindings Layer (llama_cpp.py)"
        LOAD["llama_model_load_from_file()<br/>llama_model_free()"]
        INIT["llama_init_from_model()<br/>llama_free()"]
        BATCH["llama_batch_init()<br/>llama_batch_free()"]
        DECODE["llama_decode()<br/>llama_encode()"]
        SAMPLE["llama_sampler_*()<br/>Sampler Functions"]
        TYPES["ctypes Structures<br/>llama_model_params<br/>llama_context_params<br/>llama_batch"]
    end
    
    subgraph "Native Layer"
        NATIVE["libllama.so/dylib/dll<br/>llama.cpp Implementation"]
    end
    
    APP --> LM
    APP --> LC
    APP --> LB
    APP --> LS
    APP --> LTD
    
    LM --> LOAD
    LC --> INIT
    LC --> DECODE
    LB --> BATCH
    LS --> SAMPLE
    LTD --> TYPES
    
    LOAD --> NATIVE
    INIT --> NATIVE
    BATCH --> NATIVE
    DECODE --> NATIVE
    SAMPLE --> NATIVE
    TYPES --> NATIVE
```

**Two-Layer Architecture**

The architecture separates concerns into two distinct layers:

1. **Internal Wrappers Layer** ([llama_cpp/_internals.py:28-857]()): Python classes that provide resource management, Pythonic interfaces, and automatic cleanup via `ExitStack`. These wrappers handle object lifecycles and expose methods that correspond to logical operations like decoding a batch or sampling a token.

2. **C Bindings Layer** ([llama_cpp/llama_cpp.py:1-46]()): Raw ctypes bindings generated from `llama.h` and `ggml.h` header files. This layer provides direct access to every C function, structure, and constant defined in llama.cpp, with minimal Python abstraction. The library is loaded via `load_shared_library` [llama_cpp/llama_cpp.py:43]().

Sources: [llama_cpp/_internals.py:28-243](), [llama_cpp/llama_cpp.py:33-46]()

## Component Mapping

The following table maps high-level concepts to their implementations across both layers:

| Concept | Internal Wrapper | C Binding Functions | Purpose |
|---------|------------------|---------------------|---------|
| Model Loading | `LlamaModel` | `llama_model_load_from_file()`<br/>`llama_model_free()` | Load GGUF files, manage model lifecycle |
| Vocabulary | `LlamaModel` methods | `llama_vocab_*()`<br/>`llama_tokenize()` | Tokenization and detokenization |
| Inference Context | `LlamaContext` | `llama_init_from_model()`<br/>`llama_free()` | Manage KV cache and decode tokens |
| Batch Processing | `LlamaBatch` | `llama_batch_init()`<br/>`llama_decode()`<br/>`llama_encode()` | Structure multiple tokens/sequences for processing |
| Sampling | `LlamaSampler` | `llama_sampler_init_*()`<br/>`llama_sampler_sample()` | Configure and execute token sampling chains |
| Logits | `LlamaTokenDataArray` | `llama_get_logits()`<br/>`llama_token_data_array` | Store and manipulate token probabilities |

Sources: [llama_cpp/_internals.py:31-856](), [llama_cpp/llama_cpp.py:173-206]()

## Layer 1: Internal Wrappers

The internal wrappers provide Pythonic interfaces with automatic resource management. Each class corresponds to a major subsystem in llama.cpp:

**Internal Wrapper Class Relationships**

```mermaid
graph LR
    subgraph "LlamaModel"
        M1["model: llama_model_p"]
        M2["vocab: llama_vocab_p"]
        M3["tokenize()"]
        M4["detokenize()"]
        M5["metadata()"]
    end
    
    subgraph "LlamaContext"
        C1["ctx: llama_context_p"]
        C2["memory: llama_memory_t"]
        C3["decode()"]
        C4["encode()"]
        C5["get_logits()"]
        C6["kv_cache_*()"]
    end
    
    subgraph "LlamaBatch"
        B1["batch: llama_batch"]
        B2["set_batch()"]
        B3["add_sequence()"]
        B4["reset()"]
    end
    
    subgraph "LlamaSampler"
        S1["sampler: llama_sampler_p"]
        S2["add_top_k()"]
        S3["add_temperature()"]
        S4["add_penalties()"]
        S5["sample()"]
        S6["accept()"]
    end
    
    M1 --> M3
    M2 --> M3
    M1 --> M5
    
    C1 --> C3
    C1 --> C5
    C2 --> C6
    
    B1 --> B2
    B1 --> B3
    
    S1 --> S5
```

**Resource Management Pattern**

All wrapper classes use `contextlib.ExitStack` to ensure native resources are properly freed when the Python objects are destroyed. For example, `LlamaModel` defines a cleanup callback during initialization [llama_cpp/_internals.py:72-78]():

```python
def free_model():
    if self.model is None:
        return
    llama_cpp.llama_model_free(self.model)
    self.model = None

self._exit_stack.callback(free_model)
```

**Key Classes:**

- **`LlamaModel`** ([llama_cpp/_internals.py:32-242]()): Wraps `llama_model` pointer, provides vocabulary operations and model metadata access.
- **`LlamaContext`** ([llama_cpp/_internals.py:244-434]()): Wraps `llama_context` pointer, manages KV cache and inference execution.
- **`LlamaBatch`** ([llama_cpp/_internals.py:436-497]()): Wraps `llama_batch` structure, simplifies batch preparation.
- **`LlamaSampler`** ([llama_cpp/_internals.py:644-856]()): Wraps `llama_sampler` chain, provides fluent API for configuring samplers.
- **`LlamaTokenDataArray`** ([llama_cpp/_internals.py:499-523]()): Wraps `llama_token_data_array`, manages logits in NumPy format.

For detailed documentation of each class, see [Internal Wrappers](#8.1).

Sources: [llama_cpp/_internals.py:31-856]()

## Layer 2: C Bindings

The C bindings layer provides direct ctypes access to llama.cpp functions. This layer is auto-generated and includes:

**Function Categories:**

| Category | Description | Source Range |
|----------|-------------|--------------|
| Vocabulary | Accessing token text, scores, and attributes | [llama_cpp/llama_cpp.py:174-230]() |
| Tokenization | Direct access to BPE/SPM tokenizers | [llama_cpp/llama_cpp.py:168-184]() |
| Logging | Native logging callbacks and levels | [llama_cpp/_logger.py:7-46]() |

For complete function documentation, see [C Bindings Layer](#8.2).

Sources: [llama_cpp/llama_cpp.py:33-230](), [llama_cpp/_logger.py:7-46]()

## Layer 3: Type Definitions

The type definitions layer includes ctypes structures, enums, and type aliases that mirror the C API.

**Major Enumerations:**

- **Vocabulary Types** ([llama_cpp/llama_cpp.py:208-230]()): `LLAMA_VOCAB_TYPE_SPM`, `LLAMA_VOCAB_TYPE_BPE`, etc.
- **GGML Types** ([llama_cpp/llama_cpp.py:58-127]()): `GGML_TYPE_F32`, `GGML_TYPE_Q4_0`, etc.
- **Model Magic Numbers** ([llama_cpp/llama_cpp.py:154-171]()): `LLAMA_FILE_MAGIC_GGLA`, `LLAMA_SESSION_MAGIC`.

**Type Aliases:**

- **Pointers**: `llama_model_p`, `llama_context_p`, `llama_vocab_p` [llama_cpp/llama_cpp.py:174-183]().
- **Primitives**: `llama_pos`, `llama_token`, `llama_seq_id` [llama_cpp/llama_cpp.py:198-203]().

For complete type documentation, see [Type Definitions](#8.3).

Sources: [llama_cpp/llama_cpp.py:50-230]()

## Usage Patterns and Data Flow

The following diagram illustrates how data flows through the low-level APIs during inference:

**Inference Sequence Diagram**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Model as "LlamaModel"
    participant Context as "LlamaContext"
    participant Batch as "LlamaBatch"
    participant Sampler as "LlamaSampler"
    participant Native as "llama.cpp"
    
    User->>Model: LlamaModel(path_model, params)
    Model->>Native: llama_model_load_from_file()
    Native-->>Model: llama_model_p
    
    User->>Context: LlamaContext(model, params)
    Context->>Native: llama_init_from_model()
    Native-->>Context: llama_context_p
    
    User->>Sampler: LlamaSampler()
    Sampler->>Native: llama_sampler_chain_init()
    
    User->>Model: tokenize(text, add_bos, special)
    Model->>Native: llama_tokenize()
    Native-->>Model: tokens[]
    Model-->>User: tokens[]
    
    User->>Batch: set_batch(tokens, n_past, logits_all)
    
    User->>Context: decode(batch)
    Context->>Native: llama_decode()
    Native-->>Context: return_code
    
    User->>Context: get_logits_ith(idx)
    Context->>Native: llama_get_logits_ith()
    Native-->>Context: float* logits
    Context-->>User: logits array
    
    User->>Sampler: sample(context, idx)
    Sampler->>Native: llama_sampler_sample()
    Native-->>Sampler: token_id
    Sampler-->>User: token_id
    
    User->>Sampler: accept(token_id)
    Sampler->>Native: llama_sampler_accept()
    
    User->>Model: token_to_piece(token_id)
    Model->>Native: llama_token_to_piece()
    Native-->>Model: bytes
    Model-->>User: bytes
```

Sources: [llama_cpp/_internals.py:31-856](), [llama_cpp/llama_cpp.py:168-230]()

---

# Page: Internal Wrappers

# Internal Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/_internals.py](llama_cpp/_internals.py)

</details>



## Purpose and Scope

The internal wrappers provide intermediate Python classes that wrap `llama.cpp` C structures with resource management and Python-friendly interfaces. These classes live in [llama_cpp/_internals.py:1-888]() and sit between the high-level `Llama` class and the raw `ctypes` bindings.

**Important**: These wrappers are primarily intended for internal use by the high-level API. For most use cases, you should use the `Llama` class instead. The documentation notes: "For stability it's recommended you use the Llama class instead" [llama_cpp/_internals.py:34]().

This page documents:
- `LlamaModel` - wraps `llama_model` and vocabulary operations
- `LlamaContext` - wraps `llama_context` for inference execution  
- `LlamaBatch` - wraps `llama_batch` for token batching
- `LlamaSampler` - wraps the sampler chain for token selection
- Supporting types for sampling and resource management

---

## Architectural Position

The internal wrappers form a critical intermediate layer that manages the complexity of the C API while providing Pythonic interfaces.

**Position in the Stack**

```mermaid
graph TB
    A["Llama Class<br/>(llama_cpp/llama.py)"]
    B["LlamaModel<br/>LlamaContext<br/>LlamaBatch<br/>LlamaSampler<br/>(llama_cpp/_internals.py)"]
    C["ctypes FFI<br/>(llama_cpp/llama_cpp.py)"]
    D["llama.cpp Native Library"]
    
    A -->|"Uses internally"| B
    B -->|"Calls via ctypes"| C
    C -->|"FFI boundary"| D
    
    style B stroke-width:2px
```

Sources: [llama_cpp/_internals.py:1-27]()

---

## Core Wrapper Classes

### LlamaModel

**Purpose**: Wraps a `llama_model` pointer and provides vocabulary and tokenization operations.

**Initialization**

```mermaid
graph LR
    A["LlamaModel.__init__<br/>(path_model, params)"]
    B["llama_model_load_from_file"]
    C["llama_model_get_vocab"]
    D["Store model + vocab<br/>pointers"]
    E["Register cleanup<br/>callback"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```

The class validates the model path exists before loading [llama_cpp/_internals.py:53-54]() and raises `ValueError` if loading fails [llama_cpp/_internals.py:61-62]().

**Key Methods**

| Category | Methods | Description |
|----------|---------|-------------|
| **Model Info** | `n_vocab()`, `n_ctx_train()`, `n_embd()`, `n_params()`, `size()`, `desc()` | Query model properties [llama_cpp/_internals.py:94-115]() |
| **Special Tokens** | `token_bos()`, `token_eos()`, `token_nl()`, `token_prefix()`, etc. | Get special token IDs [llama_cpp/_internals.py:133-158]() |
| **Tokenization** | `tokenize()`, `detokenize()`, `token_to_piece()` | Convert text ↔ tokens [llama_cpp/_internals.py:168-207]() |
| **Vocabulary** | `token_get_text()`, `token_get_score()`, `token_get_attr()` | Query token properties [llama_cpp/_internals.py:122-129]() |
| **Metadata** | `metadata()` | Extract model metadata as dict [llama_cpp/_internals.py:210-236]() |

**Tokenization Details**

The `tokenize()` method [llama_cpp/_internals.py:168-184]() handles dynamic buffer resizing:
1. Initially allocates buffer sized to `n_ctx_train()` [llama_cpp/_internals.py:169-170]().
2. If result is negative, buffer was too small [llama_cpp/_internals.py:174]().
3. Reallocates with exact size needed and retries [llama_cpp/_internals.py:175-179]().
4. Returns Python list of token IDs [llama_cpp/_internals.py:184]().

Sources: [llama_cpp/_internals.py:32-242]()

---

### LlamaContext

**Purpose**: Wraps a `llama_context` pointer for inference execution and KV cache management.

**Initialization Flow**

```mermaid
sequenceDiagram
    participant U as User Code
    participant LC as LlamaContext
    participant C as llama.cpp (llama_cpp.py)
    
    U->>LC: __init__(model, params)
    LC->>C: llama_init_from_model()
    C-->>LC: context pointer
    LC->>LC: Register cleanup callback
```

**KV Cache Operations**

The context provides fine-grained KV cache control:

| Method | Purpose | C Function |
|--------|---------|------------|
| `kv_cache_clear()` | Clear entire cache | `llama_kv_cache_clear()` [llama_cpp/_internals.py:284-285]() |
| `kv_cache_seq_rm()` | Remove sequence range | `llama_kv_cache_seq_rm()` [llama_cpp/_internals.py:287-289]() |
| `kv_cache_seq_cp()` | Copy sequence | `llama_kv_cache_seq_cp()` [llama_cpp/_internals.py:291-293]() |
| `kv_cache_seq_keep()` | Keep only one sequence | `llama_kv_cache_seq_keep()` [llama_cpp/_internals.py:295-297]() |
| `kv_cache_seq_shift()` | Shift sequence positions | `llama_kv_cache_seq_add()` [llama_cpp/_internals.py:299-301]() |

**Inference Methods**

- `decode(batch)` - Process tokens for text generation [llama_cpp/_internals.py:321-327]().
- `encode(batch)` - Process tokens for embeddings [llama_cpp/_internals.py:329-335]().
- `get_logits()` / `get_logits_ith(i)` - Retrieve logits after decode [llama_cpp/_internals.py:337-342]().
- `get_embeddings()` / `get_embeddings_ith(i)` / `get_embeddings_seq(seq_id)` - Retrieve embeddings after encode [llama_cpp/_internals.py:344-355]().

**Deprecated Methods**

Methods like `sample_repetition_penalties()`, `sample_top_k()`, etc. [llama_cpp/_internals.py:360-421]() now raise `NotImplementedError` directing users to use `LlamaSampler` instead. This reflects the migration to the new sampler chain architecture.

Sources: [llama_cpp/_internals.py:244-434]()

---

### LlamaBatch

**Purpose**: Wraps a `llama_batch` structure for efficiently passing multiple tokens to the context.

**Batch Structure**

```mermaid
graph TB
    subgraph "LlamaBatch Fields"
        A["batch.n_tokens<br/>(current size)"]
        B["batch.token[]<br/>(token IDs)"]
        C["batch.pos[]<br/>(positions)"]
        D["batch.seq_id[][]<br/>(sequence IDs)"]
        E["batch.n_seq_id[]<br/>(# seqs per token)"]
        F["batch.logits[]<br/>(compute logits?)"]
    end
```

**Key Operations**

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `reset()` | Clear batch | Sets `n_tokens = 0` [llama_cpp/_internals.py:465-466]() |
| `set_batch(tokens, n_past, logits_all)` | Single sequence | Sets positions as `n_past + i`, seq_id=0 [llama_cpp/_internals.py:468-484]() |
| `add_sequence(tokens, seq_id, logits_all)` | Append sequence | Positions start at 0 for each sequence [llama_cpp/_internals.py:486-497]() |

Both `set_batch()` and `add_sequence()` ensure `batch.logits[n_tokens - 1] = True` to compute logits for the last token [llama_cpp/_internals.py:483](), [llama_cpp/_internals.py:496]().

Sources: [llama_cpp/_internals.py:436-497]()

---

### LlamaSampler

**Purpose**: Wraps the `llama.cpp` sampler chain for configurable token selection strategies.

**Sampler Chain Architecture**

```mermaid
graph TB
    A["LlamaSampler<br/>(chain container)"]
    
    subgraph "Typical Chain Order"
        B["Penalties<br/>(repeat, freq, presence)"]
        C["DRY Sampler<br/>(don't repeat yourself)"]
        D["Logit Bias<br/>(token preferences)"]
        E["Top-K/Top-P/Min-P<br/>(candidate filtering)"]
        F["Temperature<br/>(entropy scaling)"]
        G["Softmax<br/>(probabilities)"]
        H["Sampler<br/>(greedy/dist)"]
    end
    
    A -->|"Chain of samplers"| B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

**Adding Samplers**

The class provides `add_*()` methods that initialize native samplers and append them to the chain:

| Method | Purpose | Underlying C Function |
|--------|---------|----------------------|
| `add_greedy()` | Deterministic selection | `llama_sampler_init_greedy()` [llama_cpp/_internals.py:674-676]() |
| `add_dist(seed)` | Probabilistic sampling | `llama_sampler_init_dist()` [llama_cpp/_internals.py:678-680]() |
| `add_top_k(k)` | Top-K filtering | `llama_sampler_init_top_k()` [llama_cpp/_internals.py:682-684]() |
| `add_top_p(p, min_keep)` | Nucleus sampling | `llama_sampler_init_top_p()` [llama_cpp/_internals.py:686-688]() |
| `add_min_p(p, min_keep)` | Min-P filtering | `llama_sampler_init_min_p()` [llama_cpp/_internals.py:690-692]() |
| `add_temp(temp)` | Temperature scaling | `llama_sampler_init_temp()` [llama_cpp/_internals.py:694-696]() |
| `add_penalties(...)` | Repetition penalties | `llama_sampler_init_penalties()` [llama_cpp/_internals.py:706-724]() |
| `add_grammar(model, grammar)` | Grammar constraints | `llama_sampler_init_grammar()` [llama_cpp/_internals.py:734-738]() |
| `add_dry(...)` | DRY repetition prevention | `llama_sampler_init_dry()` [llama_cpp/_internals.py:740-756]() |
| `add_logit_bias(n_vocab, bias_dict)` | Bias specific tokens | `llama_sampler_init_logit_bias()` [llama_cpp/_internals.py:758-771]() |

**Custom Samplers**

Users can inject custom logic with `add_custom(apply_func)` [llama_cpp/_internals.py:815-824](). Custom samplers are tracked separately in `self.custom_samplers` [llama_cpp/_internals.py:648]() and must be removed before freeing the chain to prevent native crashes [llama_cpp/_internals.py:653-656]().

**Sampling Lifecycle**

```mermaid
sequenceDiagram
    participant U as User
    participant S as LlamaSampler
    participant C as LlamaContext
    participant N as Native Chain (llama_cpp.py)
    
    U->>S: sample(ctx, idx)
    S->>N: llama_sampler_sample()
    N->>C: Get logits at idx
    N->>N: Apply each sampler in chain
    N-->>S: Selected token ID
    S-->>U: token
    U->>S: accept(token)
    S->>N: llama_sampler_accept()
    Note over N: Update internal state<br/>(grammar, penalties, etc.)
```

Sources: [llama_cpp/_internals.py:644-857]()

---

## Supporting Classes

### LlamaTokenDataArray

**Purpose**: Helper class for managing token candidate arrays during sampling.

The class wraps a `llama_token_data_array` structure using NumPy for efficient storage [llama_cpp/_internals.py:499-523](). It provides `copy_logits(logits)` [llama_cpp/_internals.py:517-522]() to populate the candidate array and reset sorting state.

### LlamaSamplingParams and LlamaSamplingContext

**Purpose**: Dataclasses for managing sampling configuration and state.

- **LlamaSamplingParams** [llama_cpp/_internals.py:538-563]() stores hyperparameters like `top_k`, `top_p`, and repetition penalties.
- **LlamaSamplingContext** [llama_cpp/_internals.py:565-609]() maintains sampling state including the grammar instance, previous tokens, and Mirostat variables.

Sources: [llama_cpp/_internals.py:499-609]()

---

## Resource Management

All wrapper classes use Python's `ExitStack` for automatic cleanup [llama_cpp/_internals.py:17]().

**Cleanup Pattern**

```mermaid
graph LR
    A["LlamaModel.__init__<br/>Create resource"]
    B["_exit_stack.callback<br/>Register cleanup"]
    C["close() or __del__<br/>Trigger cleanup"]
    D["free_model callback<br/>llama_model_free"]
    
    A --> B
    C --> D
    B -.->|"Registered"| D
```

**Example from LlamaModel** [llama_cpp/_internals.py:72-78]():

```python
def free_model():
    if self.model is None:
        return
    llama_cpp.llama_model_free(self.model)
    self.model = None

self._exit_stack.callback(free_model)
```

**Special Handling for Custom Samplers**

`LlamaSampler` must remove custom samplers before freeing the chain [llama_cpp/_internals.py:653-656]() to prevent `llama.cpp` from attempting to free Python callbacks.

Sources: [llama_cpp/_internals.py:46](), [llama_cpp/_internals.py:72-78](), [llama_cpp/_internals.py:653-656]()

---

## Default Parameters

Each wrapper class provides a static method to get default parameters by delegating to native C functions:

| Class | Method | C Function |
|-------|--------|------------|
| `LlamaModel` | `default_params()` | `llama_model_default_params()` [llama_cpp/_internals.py:238-241]() |
| `LlamaContext` | `default_params()` | `llama_context_default_params()` [llama_cpp/_internals.py:430-433]() |

Sources: [llama_cpp/_internals.py:238-241](), [llama_cpp/_internals.py:430-433]()

---

# Page: C Bindings Layer

# C Bindings Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/_ctypes_extensions.py](llama_cpp/_ctypes_extensions.py)
- [llama_cpp/_ggml.py](llama_cpp/_ggml.py)
- [llama_cpp/llama_cpp.py](llama_cpp/llama_cpp.py)
- [llama_cpp/llava_cpp.py](llama_cpp/llava_cpp.py)

</details>



## Purpose and Scope

The C Bindings Layer provides direct Python access to the `llama.cpp` C API through `ctypes`. This layer exposes all native `llama.cpp` functions as Python callables, enabling low-level control over model loading, inference, sampling, and memory management. It serves as the foundation for the higher-level `Llama` class and internal wrappers.

**Sources:** [llama_cpp/llama_cpp.py:1-45](), [llama_cpp/_ctypes_extensions.py:1-132]()

## Architecture Overview

The following diagram illustrates how the C Bindings Layer bridges the gap between Python user code and the native shared libraries.

### Natural Language to Code Entity Mapping: Core Architecture
```mermaid
graph TB
    subgraph "Python Space"
        APP["User Code / Llama Class"]
        
        subgraph "llama_cpp.py - Bindings Layer"
            direction TB
            LIB_LOAD["load_shared_library()"]
            DECORATOR["ctypes_function decorator"]
            
            subgraph "API Categories"
                MODEL_OPS["llama_model_*<br/>Model Management"]
                CTX_OPS["llama_context_*<br/>Context Operations"]
                BATCH_OPS["llama_batch_*<br/>Batching"]
                SAMPLER_OPS["llama_sampler_*<br/>Sampling Chain"]
                VOCAB_OPS["llama_vocab_*<br/>Tokenization"]
            end
        end
    end
    
    subgraph "Native Space (C/C++)"
        LIB_BIN["_lib (CDLL Handle)"]
        LLAMA_CPP["libllama.so / .dylib / .dll"]
        LLAVA_CPP["libllava.so / .dylib / .dll"]
    end

    APP --> MODEL_OPS
    APP --> CTX_OPS
    
    LIB_LOAD --> LIB_BIN
    DECORATOR --> LIB_BIN
    
    MODEL_OPS --> DECORATOR
    CTX_OPS --> DECORATOR
    BATCH_OPS --> DECORATOR
    SAMPLER_OPS --> DECORATOR
    
    LIB_BIN --> LLAMA_CPP
    LLAVA_BIN["_libllava"] --> LLAVA_CPP
```

**Sources:** [llama_cpp/llama_cpp.py:35-45](), [llama_cpp/llava_cpp.py:37-49](), [llama_cpp/_ctypes_extensions.py:105-123]()

## Library Loading Mechanism

The package uses a specialized loader to find and link the compiled `llama.cpp` binaries at runtime. This includes support for standard desktop platforms and specialized environments like Emscripten.

### Loading Logic Flow
```mermaid
graph LR
    START["Import llama_cpp"] --> ENV_CHECK{"LLAMA_CPP_LIB_PATH<br/>set?"}
    ENV_CHECK -- "Yes" --> CUSTOM_PATH["Use Path from Env"]
    ENV_CHECK -- "No" --> DEFAULT_PATH["Search llama_cpp/lib/"]
    
    CUSTOM_PATH --> FINDER["load_shared_library()"]
    DEFAULT_PATH --> FINDER
    
    FINDER --> PLATFORM{"Platform?"}
    PLATFORM -- "Linux/FreeBSD" --> SO["libllama.so"]
    PLATFORM -- "Darwin" --> DYLIB["libllama.dylib"]
    PLATFORM -- "Windows" --> DLL["llama.dll"]
    PLATFORM -- "Emscripten" --> WASM[".so (WASM module)"]
    
    SO --> CDLL["ctypes.CDLL"]
    DYLIB --> CDLL
    DLL --> CDLL
    WASM --> CDLL
```

**Key Loading Components:**

| Symbol | Definition Location | Purpose |
|--------|---------------------|---------|
| `_lib_base_name` | [llama_cpp/llama_cpp.py:35-35]() | Base name used for library discovery ("llama"). |
| `_lib` | [llama_cpp/llama_cpp.py:43-43]() | The `ctypes.CDLL` instance for the main llama library. |
| `_libllava` | [llama_cpp/llava_cpp.py:46-46]() | The `ctypes.CDLL` instance for the LLaVA multimodal library. |
| `load_shared_library` | [llama_cpp/_ctypes_extensions.py:26-108]() | Cross-platform utility to locate and load `.so`, `.dylib`, or `.dll` files. |

**Sources:** [llama_cpp/llama_cpp.py:34-45](), [llama_cpp/llava_cpp.py:36-48](), [llama_cpp/_ctypes_extensions.py:26-108]()

## Function Binding System

The codebase uses a decorator pattern to map C function signatures to Python. The `ctypes_function_for_shared_library` factory creates a decorator that assigns `argtypes` and `restype` to the shared library symbols. For non-public or ABI-variable APIs, `llama_cpp_ext.py` provides a `_ctypes_function_from_names` decorator to handle symbol name variations.

**Standard Binding Example:**
[llama_cpp/llava_cpp.py:145-148]()
```python
@ctypes_function("clip_model_load", [c_char_p, c_int], clip_ctx_p_ctypes)
def clip_model_load(
    fname: bytes, verbosity: Union[c_int, int], /
) -> Optional[clip_ctx_p]: ...
```

**Extension Binding Example:**
[llama_cpp/llama_cpp_ext.py:46-60]()
```python
@_ctypes_function_from_names(
    (
        "llama_set_embeddings_nextn",
        "_Z26llama_set_embeddings_nextnP13llama_contextbb",
        "?llama_set_embeddings_nextn@@YAXPEAUllama_context@@_N1@Z",
    ),
    [llama_cpp.llama_context_p_ctypes, ctypes.c_bool, ctypes.c_bool],
    None,
)
def llama_set_embeddings_nextn(...)
```

**Sources:** [llama_cpp/_ctypes_extensions.py:140-158](), [llama_cpp/llama_cpp.py:45-45](), [llama_cpp/llama_cpp_ext.py:19-42]()

## Core API Categories

### Model and Context Management
These functions handle the lifecycle of the model weights and the inference context.

| Function | Purpose |
|----------|---------|
| `llama_model_p` | Pointer type for the model structure [llama_cpp/llama_cpp.py:178-179](). |
| `llama_context_p` | Pointer type for the inference context [llama_cpp/llama_cpp.py:182-183](). |
| `gguf_context_p` | Pointer type for GGUF file handling [llama_cpp/llama_cpp.py:194-195](). |

### Multimodal (LLaVA) Bindings
Multimodal support is handled in `llava_cpp.py`, which loads `libllava`. This module defines structures and functions for processing image embeddings alongside text.

### Multimodal Data Flow
```mermaid
graph LR
    IMG["Image Bytes / File"] --> MAKE_EMBED["llava_image_embed_make_*"]
    CLIP["clip_model_load()"] --> MAKE_EMBED
    MAKE_EMBED --> EMBED_OBJ["llava_image_embed (Structure)"]
    EMBED_OBJ --> EVAL["llava_eval_image_embed()"]
    CTX["llama_context_p"] --> EVAL
    EVAL --> DECODE["llama_decode()"]
```

**Key Multimodal Entities:**
- `clip_ctx_p`: Pointer to the CLIP vision context [llama_cpp/llava_cpp.py:56-57]().
- `llava_image_embed`: Structure containing image embedding data [llama_cpp/llava_cpp.py:64-69]().
- `llava_image_embed_make_with_bytes`: Generates image embeddings from raw bytes [llama_cpp/llava_cpp.py:85-96]().
- `llava_eval_image_embed`: Evaluates image embeddings into the llama context [llama_cpp/llava_cpp.py:119-135]().

**Sources:** [llama_cpp/llava_cpp.py:51-154]()

## Type System and Pointers

Because `ctypes` does not inherently understand C++ opaque pointers, they are defined as `NewType` wrappers around integers, paired with `c_void_p` for the foreign function interface.

| Python Type Alias | Ctype Representation | Source |
|-------------------|----------------------|--------|
| `llama_vocab_p` | `ctypes.c_void_p` | [llama_cpp/llama_cpp.py:174-175]() |
| `llama_model_p` | `ctypes.c_void_p` | [llama_cpp/llama_cpp.py:178-179]() |
| `llama_context_p` | `ctypes.c_void_p` | [llama_cpp/llama_cpp.py:182-183]() |
| `llama_token` | `ctypes.c_int32` | [llama_cpp/llama_cpp.py:199-200]() |
| `llama_pos` | `ctypes.c_int32` | [llama_cpp/llama_cpp.py:198-198]() |

Additionally, `llama_cpp.py` defines various constants and enums directly from `llama.h` and `ggml.h` to ensure type safety and consistency with the underlying C library. For example, `GGML_TYPE_F32` [llama_cpp/llama_cpp.py:95-95]() and `LLAMA_VOCAB_TYPE_SPM` [llama_cpp/llama_cpp.py:220-220]() are direct Python representations of their C counterparts.

**Sources:** [llama_cpp/llama_cpp.py:173-206](), [llama_cpp/llama_cpp.py:57-127](), [llama_cpp/llama_cpp.py:208-225]()

---

# Page: Type Definitions

# Type Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/Multimodal.ipynb](examples/notebooks/Multimodal.ipynb)
- [examples/notebooks/OpenHermesFunctionCalling.ipynb](examples/notebooks/OpenHermesFunctionCalling.ipynb)
- [llama_cpp/llama_cpp.py](llama_cpp/llama_cpp.py)
- [llama_cpp/llama_types.py](llama_cpp/llama_types.py)

</details>





This page documents the technical type definitions used throughout the `llama-cpp-python` library. This includes both the low-level `ctypes` bindings that interface directly with the `llama.cpp` C++ shared library and the high-level `TypedDict` definitions that provide OpenAI API compatibility.

## Low-Level C Bindings (ctypes)

The core of the library relies on `ctypes` to bridge Python and the native `llama.cpp` library. These definitions match the structures and enums found in `llama.h` and `ggml.h`.

### GGML Enums and Callbacks
The library defines constants for various quantization types and callback signatures used during model evaluation.

| Constant / Type | Description |
|:---|:---|
| `GGML_TYPE_*` | Enums for tensor data types (e.g., `GGML_TYPE_F32`, `GGML_TYPE_Q4_K`). [llama_cpp/llama_cpp.py:95-127]() |
| `ggml_backend_sched_eval_callback` | Callback for backend scheduler evaluation. [llama_cpp/llama_cpp.py:131-133]() |
| `ggml_abort_callback` | Callback to abort computation. [llama_cpp/llama_cpp.py:139]() |

Sources: [llama_cpp/llama_cpp.py:95-139]()

### Llama Structures and Opaque Pointers
Most core entities in `llama.cpp` are handled as opaque pointers in Python using `ctypes.c_void_p` or `NewType` wrappers for type safety.

```mermaid
graph TD
    subgraph "Native C Entities (Opaque Pointers)"
        LModel["llama_model_p (llama_model*)"]
        LContext["llama_context_p (llama_context*)"]
        LVocab["llama_vocab_p (llama_vocab*)"]
        LGGUF["gguf_context_p (gguf_context*)"]
    end

    subgraph "Python Type Aliases (llama_cpp.py)"
        PModel["llama_model_p"]
        PContext["llama_context_p"]
        PVocab["llama_vocab_p"]
        PGGUF["gguf_context_p"]
    end

    PModel --> LModel
    PContext --> LContext
    PVocab --> LVocab
    PGGUF --> LGGUF
```
Sources: [llama_cpp/llama_cpp.py:174-195]()

### Primitive Type Definitions
The library maps C types to `ctypes` objects for consistent memory layout:
- `llama_pos`: `ctypes.c_int32` [llama_cpp/llama_cpp.py:198]()
- `llama_token`: `ctypes.c_int32` [llama_cpp/llama_cpp.py:200]()
- `llama_seq_id`: `ctypes.c_int32` [llama_cpp/llama_cpp.py:203]()
- `llama_state_seq_flags`: `ctypes.c_uint32` [llama_cpp/llama_cpp.py:205]()

Sources: [llama_cpp/llama_cpp.py:198-205]()

## OpenAI-Compatible Type System

The `llama_types.py` file contains `TypedDict` definitions that mirror the OpenAI API specification. These are used for both internal data flow and the FastAPI server responses.

```mermaid
graph TD
    subgraph "Natural Language Space (API Concepts)"
        Prompt["Prompt / User Input"]
        Response["Model Response"]
        Usage["Token Usage"]
        Tools["Function Calling"]
    end

    subgraph "Code Entity Space (llama_types.py)"
        ReqMsg["ChatCompletionRequestMessage"]
        RespChoice["ChatCompletionResponseChoice"]
        UsageDict["CompletionUsage"]
        ToolCall["ChatCompletionMessageToolCall"]
    end

    Prompt -.-> ReqMsg
    Response -.-> RespChoice
    Usage -.-> UsageDict
    Tools -.-> ToolCall
```
Sources: [llama_cpp/llama_types.py:1-254]()

### Base Types
The library defines `JsonType` to represent arbitrary JSON-serializable data, though a simplified version is used to avoid issues with Pydantic validation.
`JsonType = Union[None, int, str, bool, List[Any], Dict[str, Any]]` [llama_cpp/llama_types.py:17]()

### Embedding Types
Used for vector generation requests and responses.

| Class | Purpose | Key Fields |
|:---|:---|:---|
| `EmbeddingUsage` | Usage stats for embeddings | `prompt_tokens`, `total_tokens` |
| `Embedding` | The vector result | `index`, `embedding` (List of floats) |
| `CreateEmbeddingResponse` | Top-level API response | `data`, `model`, `usage` |

Sources: [llama_cpp/llama_types.py:20-35]()

### Completion and Chat Types
These types define the structure for text generation.

#### Completion Types
- `CompletionChoice`: Contains the generated `text` and `finish_reason`. [llama_cpp/llama_types.py:45-50]()
- `CreateCompletionResponse`: The full response object for non-chat completions. [llama_cpp/llama_types.py:58-65]()

#### Chat Completion Types
Chat completions use a more structured message-based system.

```mermaid
classDiagram
    class ChatCompletionRequestMessage {
        <<Union>>
    }
    class ChatCompletionRequestSystemMessage {
        +Literal["system"] role
        +Optional~str~ content
    }
    class ChatCompletionRequestUserMessage {
        +Literal["user"] role
        +Union~str, List~content
    }
    class ChatCompletionRequestAssistantMessage {
        +Literal["assistant"] role
        +NotRequired~str~ content
        +NotRequired~ChatCompletionMessageToolCalls~ tool_calls
    }

    ChatCompletionRequestMessage <|-- ChatCompletionRequestSystemMessage
    ChatCompletionRequestMessage <|-- ChatCompletionRequestUserMessage
    ChatCompletionRequestMessage <|-- ChatCompletionRequestAssistantMessage
```
Sources: [llama_cpp/llama_types.py:204-254]()

### Tool and Function Calling Types
The type system supports complex tool-use scenarios where the model can request to execute external functions.

- `ChatCompletionMessageToolCall`: Represents a request from the model to call a specific function. [llama_cpp/llama_types.py:219-223]()
- `ChatCompletionFunction`: Defines the schema of a function provided to the model. [llama_cpp/llama_types.py:79-82]()
- `ChatCompletionFunctions`: An alias for `ChatCompletionFunction` used in some contexts. [llama_cpp/llama_types.py:166-170]()

Sources: [llama_cpp/llama_types.py:79-82](), [llama_cpp/llama_types.py:166-170](), [llama_cpp/llama_types.py:219-223]()

### Multimodal and Vision Types
The library supports multimodal inputs (like images) through specialized content parts in user messages.

- `ChatCompletionRequestMessageContentPartImage`: Contains either a base64 encoded image string or a URL via `ChatCompletionRequestMessageContentPartImageImageUrl`. [llama_cpp/llama_types.py:193-196]()
- `ChatCompletionRequestMessageContentPartImageImageUrl`: Specifies the URL and detail level for an image. [llama_cpp/llama_types.py:188-191]()
- `ChatCompletionRequestMessageContentPartText`: Standard text part for multimodal messages. [llama_cpp/llama_types.py:183-186]()
- `ChatCompletionRequestMessageContentPart`: A `Union` type allowing either text or image parts in a message. [llama_cpp/llama_types.py:198-201]()

Sources: [llama_cpp/llama_types.py:183-201]()

### Type Aliases and Compatibility
For ease of use and backward compatibility, several aliases are provided that map to the primary `Create*Response` types.

| Alias | Target Type |
|:---|:---|
| `Completion` | `CreateCompletionResponse` |
| `ChatCompletion` | `CreateChatCompletionResponse` |
| `ChatCompletionChunk` | `CreateChatCompletionStreamResponse` |

Sources: [llama_cpp/llama_types.py:300-316]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)

</details>





The llama-cpp-python build system orchestrates the compilation of C++ code from `vendor/llama.cpp` and its packaging into a Python wheel. It uses `scikit-build-core` to bridge Python packaging with CMake-based native compilation.

## Overview

The build system performs three primary tasks:

1.  **Native Compilation**: CMake builds the `llama.cpp` C++ library and GGML backends with platform-specific optimizations.
2.  **Python Packaging**: `scikit-build-core` integrates the compiled libraries into a Python package structure.
3.  **Distribution**: Creates platform-specific wheels containing pre-compiled binaries.

For detailed configuration, see [Package Configuration](#9.1) and [Native Compilation](#9.2).

### Build System Architecture

```mermaid
graph TB
    subgraph "Python Build System"
        pyproject["pyproject.toml<br/>[build-system]"]
        skbuild["scikit-build-core"]
        pip["pip install"]
    end
    
    subgraph "Native Build System"
        cmake["CMakeLists.txt"]
        llama_build["LLAMA_BUILD option"]
        llava_build["LLAVA_BUILD option"]
    end
    
    subgraph "Source Code"
        vendor["vendor/llama.cpp/"]
        llama_src["llama.cpp sources"]
        ggml_src["GGML sources"]
    end
    
    subgraph "Compiled Targets"
        llama_target["llama (shared lib)"]
        ggml_target["ggml (shared lib)"]
        ggml_backends["ggml-{cuda,metal,cpu,...}"]
    end
    
    subgraph "Install Locations"
        source_install["llama_cpp/lib/<br/>(source dir)"]
        wheel_install["SKBUILD_PLATLIB_DIR/<br/>llama_cpp/lib/"]
    end
    
    pip --> skbuild
    pyproject --> skbuild
    skbuild --> cmake
    
    cmake --> llama_build
    cmake --> llava_build
    
    llama_build --> vendor
    vendor --> llama_src
    vendor --> ggml_src
    
    llama_src --> llama_target
    ggml_src --> ggml_target
    ggml_src --> ggml_backends
    
    llama_target --> source_install
    llama_target --> wheel_install
    ggml_target --> source_install
    ggml_target --> wheel_install
    ggml_backends --> source_install
    ggml_backends --> wheel_install
```

Sources: [CMakeLists.txt:1-6]()

## Build Components

### Two-Stage Build Process

The build executes in two stages coordinated by `scikit-build-core`:

**Stage 1: Python Package Setup**
- `pyproject.toml` declares `scikit_build_core.build` as the build backend.
- Defines package metadata, dependencies, and version extraction.
- Configures `[tool.scikit-build]` settings for CMake integration.

**Stage 2: Native Compilation**
- `CMakeLists.txt` is invoked by `scikit-build-core` [CMakeLists.txt:1-3]().
- Compiles C++ sources from `vendor/llama.cpp/` [CMakeLists.txt:134-134]().
- Installs compiled libraries to the `llama_cpp/lib/` directory [CMakeLists.txt:20-27]().

### Build Flow Diagram

```mermaid
flowchart LR
    subgraph "Entry Point"
        install["pip install<br/>llama-cpp-python"]
    end
    
    subgraph "Python Build Backend"
        skbuild["scikit_build_core.build"]
        pyproject_load["Load pyproject.toml"]
        metadata["Extract metadata<br/>(version, dependencies)"]
    end
    
    subgraph "CMake Build"
        cmake_config["CMake configuration"]
        detect["Platform detection<br/>(OS, architecture)"]
        compile["Compile C++ sources"]
        targets["Build targets:<br/>llama, ggml, ggml-*"]
    end
    
    subgraph "Installation"
        install_func["llama_cpp_python_install_target()"]
        copy_libs["Copy .so/.dylib/.dll<br/>to llama_cpp/lib/"]
        wheel["Create wheel"]
    end
    
    install --> skbuild
    skbuild --> pyproject_load
    pyproject_load --> metadata
    metadata --> cmake_config
    
    cmake_config --> detect
    detect --> compile
    compile --> targets
    
    targets --> install_func
    install_func --> copy_libs
    copy_libs --> wheel
```

Sources: [CMakeLists.txt:1-6](), [CMakeLists.txt:8-40]()

### Key Configuration Files

| File | Purpose | Key Sections |
|------|---------|--------------|
| `pyproject.toml` | Python package metadata and build system configuration | `[build-system]`, `[project]`, `[tool.scikit-build]` |
| `CMakeLists.txt` | Native compilation configuration | Build options, platform detection, target installation |
| `Makefile` | Developer shortcuts for common build commands | `build`, `build.cuda`, `build.metal` |

See [Package Configuration](#9.1) for details on `pyproject.toml` and [Native Compilation](#9.2) for `CMakeLists.txt`.

Sources: [CMakeLists.txt](), [Makefile:12-58]()

## Platform-Specific Compilation

The build system adapts to the host platform and hardware capabilities during the CMake configuration phase.

### Platform Detection Flow

```mermaid
flowchart TD
    cmake_start["CMake invoked"]
    
    cmake_start --> platform{"Platform?"}
    
    platform -->|"Apple"| apple_detect["Execute: uname -m"]
    platform -->|"Windows"| win_config["Enable WINDOWS_EXPORT_ALL_SYMBOLS"]
    platform -->|"Emscripten"| em_config["Set WASM32 properties"]
    
    apple_detect --> arch{"CMAKE_OSX_ARCHITECTURES?"}
    
    arch -->|"Not set"| host_arch["Use HOST_ARCH from uname"]
    arch -->|"Set"| target_arch["Use specified architecture"]
    
    host_arch --> is_x86{"Architecture is x86_64?"}
    target_arch --> is_x86
    
    is_x86 -->|"Yes"| disable_avx["Disable GGML_AVX, GGML_AVX2,<br/>GGML_FMA, GGML_F16C"]
    is_x86 -->|"No (arm64)"| metal["Enable GGML_METAL=ON<br/>GGML_METAL_EMBED_LIBRARY=ON"]
    
    disable_avx --> metal
    win_config --> build["Build targets"]
    em_config --> build
    metal --> build
```

Sources: [CMakeLists.txt:13-17](), [CMakeLists.txt:76-100](), [CMakeLists.txt:103-131](), [CMakeLists.txt:136-140]()

### Hardware Acceleration Backend Configuration

The build system compiles multiple GGML backend implementations based on available hardware and user-specified `CMAKE_ARGS`.

| Backend Target | Environment Variable | Platforms | Description |
|----------------|---------------------|-----------|-------------|
| `ggml-cpu` | Default | All | CPU-only implementation [CMakeLists.txt:150-150]() |
| `ggml-cuda` | `CMAKE_ARGS="-DGGML_CUDA=on"` | Linux, Windows | NVIDIA CUDA acceleration [Makefile:33-34](), [CMakeLists.txt:151-151]() |
| `ggml-metal` | Enabled by default on macOS | Apple | Metal GPU acceleration [CMakeLists.txt:129-130](), [CMakeLists.txt:154-154]() |
| `ggml-blas` | `CMAKE_ARGS="-DGGML_BLAS=ON"` | All | BLAS acceleration [Makefile:36-37](), [CMakeLists.txt:148-148]() |
| `ggml-vulkan` | `CMAKE_ARGS="-DGGML_VULKAN=on"` | All | Vulkan acceleration [Makefile:45-46](), [CMakeLists.txt:158-158]() |

Sources: [CMakeLists.txt:142-158](), [Makefile:33-55]()

## Library Installation and RPATH

### Installation Function

The `llama_cpp_python_install_target()` function handles installation of compiled targets to two locations:
1.  **Source directory**: `${CMAKE_CURRENT_SOURCE_DIR}/llama_cpp/lib` [CMakeLists.txt:20-27]().
2.  **Wheel directory**: `${SKBUILD_PLATLIB_DIR}/llama_cpp/lib` [CMakeLists.txt:29-36]().

### Target Installation Sequence

```mermaid
flowchart TD
    subgraph "Core Targets"
        llama["llama_cpp_python_install_target(llama)"]
        ggml["llama_cpp_python_install_target(ggml)"]
        ggml_base["llama_cpp_python_install_target(ggml-base)"]
    end
    
    subgraph "Backend Targets (conditional)"
        ggml_amx["llama_cpp_python_install_target(ggml-amx)"]
        ggml_blas["llama_cpp_python_install_target(ggml-blas)"]
        ggml_cuda["llama_cpp_python_install_target(ggml-cuda)"]
        ggml_metal["llama_cpp_python_install_target(ggml-metal)"]
        ggml_vulkan["llama_cpp_python_install_target(ggml-vulkan)"]
    end
    
    subgraph "Function Logic"
        check["if(NOT TARGET ${target})<br/>return()"]
        install_cmd["install(TARGETS ${target}<br/>LIBRARY/RUNTIME/ARCHIVE<br/>DESTINATION ...)"]
        rpath["set_target_properties<br/>INSTALL_RPATH<br/>BUILD_WITH_INSTALL_RPATH"]
    end
    
    llama --> check
    ggml --> check
    ggml_base --> check
    ggml_amx --> check
    ggml_cuda --> check
    
    check --> install_cmd
    install_cmd --> rpath
```

Sources: [CMakeLists.txt:8-54](), [CMakeLists.txt:142-158]()

### RPATH Configuration

RPATH is configured to ensure shared libraries find their dependencies at runtime.

| Platform | RPATH Value | Set At |
|----------|-------------|--------|
| Linux | `$ORIGIN` | [CMakeLists.txt:49]() |
| macOS | `@loader_path` | [CMakeLists.txt:44]() |

Sources: [CMakeLists.txt:37-53]()

### Windows-Specific Handling

Windows requires explicit bundling of runtime DLLs using the `$<TARGET_RUNTIME_DLLS>` generator expression [CMakeLists.txt:162-178](). This ensures that necessary dependencies for the `llama` and `ggml` targets are placed in the `llama_cpp/lib` directory for both source and wheel builds.

Sources: [CMakeLists.txt:161-178]()

## Integration with Python Packaging

### Dependency Management

The `pyproject.toml` defines core and optional dependency sets:

| Dependency Set | Declared In | Purpose |
|----------------|-------------|---------|
| Core | `[project.dependencies]` | Required: `numpy`, `diskcache`, `jinja2`, `typing-extensions` |
| `server` | `[project.optional-dependencies]` | FastAPI web server: `uvicorn`, `fastapi`, `pydantic-settings` |
| `test` | `[project.optional-dependencies]` | Testing: `pytest`, `httpx`, `huggingface-hub` |

### Version Extraction

The package version is dynamically extracted from `llama_cpp/__init__.py` using the `scikit-build-core` regex provider.

```toml
[tool.scikit-build.metadata.version]
provider = "scikit_build_core.metadata.regex"
input = "llama_cpp/__init__.py"
```

---

# Page: Package Configuration

# Package Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/py.typed](llama_cpp/py.typed)
- [pyproject.toml](pyproject.toml)
- [tests/test_llama.py](tests/test_llama.py)

</details>





## Purpose and Scope

This document details the package configuration defined in `pyproject.toml`, which specifies how `llama_cpp_python` is built, distributed, and installed. It covers package metadata, dependency specifications, optional feature groups, and `scikit-build-core` configuration settings that control the build process. For information about the actual native compilation and CMake configuration, see [9.2 Native Compilation]().

## Package Metadata

The package is configured using the modern `pyproject.toml` format, adhering to PEP 518 and PEP 621 standards. The package metadata is defined in the `[project]` section:

| Field | Value | Location |
|-------|-------|----------|
| Package Name | `llama_cpp_python` | [pyproject.toml:6-6]() |
| Description | Python bindings for the llama.cpp library | [pyproject.toml:8-8]() |
| License | MIT | [pyproject.toml:10-10]() |
| Author | Andrei Betlen | [pyproject.toml:11-13]() |
| Python Version | >=3.8 | [pyproject.toml:20-20]() |

The package version is dynamically determined using `scikit_build_core.metadata.regex`, which extracts the version from `llama_cpp/__init__.py` [pyproject.toml:73-75](). This approach ensures that the version is defined in a single location within the Python source code.

**Sources:** [pyproject.toml:5-30](), [pyproject.toml:73-75]()

## Build System Configuration

The package uses `scikit-build-core` as its build backend, which bridges Python packaging with CMake-based native compilation:

```mermaid
graph TB
    subgraph "Build System Declaration"
        A["pyproject.toml [build-system]"]
    end
    
    subgraph "Build Backend"
        B["scikit-build-core[pyproject]>=0.9.2"]
        C["scikit_build_core.build"]
    end
    
    subgraph "Build Configuration [tool.scikit-build]"
        E["wheel.packages = ['llama_cpp']"]
        F["cmake.verbose = true"]
        G["cmake.minimum-version = '3.21'"]
        H["wheel.py-api = 'py3'"]
        MIN["minimum-version = '0.5.1'"]
    end
    
    subgraph "Source Distribution"
        I["sdist.include"]
        J["'.git'"]
        K["'vendor/llama.cpp/*'"]
    end
    
    subgraph "Version Provider"
        L["provider = 'scikit_build_core.metadata.regex'"]
        M["input = 'llama_cpp/__init__.py'"]
    end
    
    A --> B
    B --> C
    C --> E
    C --> F
    C --> G
    C --> H
    C --> MIN
    C --> I
    I --> J
    I --> K
    C --> L
    L --> M
```

**Diagram: Build System Configuration Structure**

The build system configuration specifies:

- **Build Backend**: `scikit_build_core.build` is declared as the build backend [pyproject.toml:3-3]().
- **Required Build Dependencies**: `scikit-build-core[pyproject]>=0.9.2` [pyproject.toml:2-2]().
- **Package Location**: The `wheel.packages` setting ensures only the `llama_cpp` directory is included in distributions [pyproject.toml:66-66]().
- **Python API**: Uses the stable `py3` tag for the wheel [pyproject.toml:67-67]().
- **CMake Settings**: CMake verbosity is enabled and minimum version is set to 3.21 [pyproject.toml:68-69]().
- **Source Distribution Includes**: The `.git` directory and `vendor/llama.cpp/*` files are included in source distributions to enable building from source [pyproject.toml:71-71]().

**Sources:** [pyproject.toml:1-3](), [pyproject.toml:65-71]()

## Core Dependencies

The package declares four core runtime dependencies that are always installed:

```mermaid
graph LR
    subgraph "llama_cpp_python Package"
        A["llama_cpp_python"]
    end
    
    subgraph "Core Dependencies [project.dependencies]"
        B["typing-extensions>=4.5.0"]
        C["numpy>=1.20.0"]
        D["diskcache>=5.6.1"]
        E["jinja2>=2.11.3"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B -.-> F["Type hints support for Python < 3.11"]
    C -.-> G["Array operations and embeddings"]
    D -.-> H["Disk-based caching for LlamaCache"]
    E -.-> I["Chat template formatting"]
```

**Diagram: Core Dependencies and Their Purposes**

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| `typing-extensions` | 4.5.0 | Provides backported type hints for older Python versions [pyproject.toml:15-15]() |
| `numpy` | 1.20.0 | Required for embeddings generation and array operations [pyproject.toml:16-16]() |
| `diskcache` | 5.6.1 | Powers persistent caching for model states [pyproject.toml:17-17]() |
| `jinja2` | 2.11.3 | Used for chat template rendering [pyproject.toml:18-18]() |

**Sources:** [pyproject.toml:14-19]()

## Optional Dependency Groups

The package defines optional dependency groups in the `[project.optional-dependencies]` section [pyproject.toml:33-63]().

### Server Dependencies
Required for the FastAPI-based OpenAI-compatible server:
- `uvicorn`, `fastapi`, `pydantic-settings`, `sse-starlette`, `starlette-context`, and `PyYAML` [pyproject.toml:34-41]().

### Test Dependencies
Used for running the test suite:
- Includes `pytest`, `httpx`, `scipy`, `huggingface-hub` and the core server components to support API testing [pyproject.toml:42-51]().

### Development Dependencies
Tools for linting, formatting, and documentation:
- `ruff` (for linting/formatting), `twine` (for publishing), and the `mkdocs` ecosystem (for documentation) [pyproject.toml:52-60]().

### All Dependencies
A meta-group that installs everything: `llama_cpp_python[server,test,dev]` [pyproject.toml:61-63]().

**Sources:** [pyproject.toml:33-63]()

## Python Version Support

The package supports Python 3.8 through 3.14, as declared in the `requires-python` field and classifiers:

| Category | Specification |
|----------|---------------|
| Minimum Version | `requires-python = ">=3.8"` [pyproject.toml:20-20]() |
| Classifiers | `Programming Language :: Python :: 3.8` through `3.14` [pyproject.toml:23-29]() |

**Sources:** [pyproject.toml:20-30]()

## Linting and Tool Configuration

### Ruff Configuration
The project uses `ruff` for linting and formatting with the following settings:
- **Target Version**: Python 3.8 [pyproject.toml:84-84]().
- **Line Length**: 88 characters [pyproject.toml:85-85]().
- **Exclusions**: The `vendor` directory and notebook examples are excluded [pyproject.toml:88-88]().
- **Lint Selection**: Specifically selects `E4`, `E7`, and `E9` rules, while ignoring `E712` [pyproject.toml:91-92]().

### Pytest Configuration
The `[tool.pytest.ini_options]` section defines the default test discovery path:
- **Test Paths**: `tests` [pyproject.toml:95-95]().

**Sources:** [pyproject.toml:83-95]()

## Summary of Data Flow

```mermaid
graph LR
    subgraph "Input Metadata"
        V["llama_cpp/__init__.py"]
    end

    subgraph "Build Process"
        direction TB
        B1["scikit-build-core"]
        B2["Regex Version Provider"]
        B3["CMake Build (CMakeLists.txt)"]
    end

    subgraph "Output Artifact"
        W["llama_cpp_python Wheel"]
    end

    V -- "__version__" --> B2
    B2 -- "Dynamic Version" --> B1
    B1 -- "Invokes" --> B3
    B3 -- "Produces Native Libs (libllama.so/dll)" --> W
    B1 -- "Packages Python Code" --> W
```

**Diagram: Metadata and Build Data Flow**

The `pyproject.toml` file acts as the central orchestrator, directing `scikit-build-core` to extract versioning from the source code [pyproject.toml:73-75](), manage dependencies [pyproject.toml:14-19](), and trigger the native CMake build process [pyproject.toml:65-69](). During installation, `CMakeLists.txt` handles the placement of native libraries into the `llama_cpp/lib` directory within the package [CMakeLists.txt:20-36]().

**Sources:** [pyproject.toml:1-81]()

---

# Page: Native Compilation

# Native Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)

</details>



## Purpose and Scope

This document explains the CMake-based compilation process for the `llama.cpp` C++ library and its backends within the `llama-cpp-python` package. It covers platform detection, backend configuration, RPATH handling, and the target installation mechanism defined in [CMakeLists.txt:1-235]().

For information about Python package configuration and `scikit-build-core` setup, see [Package Configuration](). For details on CI/CD workflows that invoke this build system, see [Build and Release Workflow]().

---

## Build Configuration Overview

The root [CMakeLists.txt:1-7]() defines the build configuration for compiling `llama.cpp` and its associated libraries. Two primary build options control what gets compiled:

| Option | Default | Description |
|--------|---------|-------------|
| `LLAMA_BUILD` | `ON` | Build llama.cpp shared library and install alongside python package [CMakeLists.txt:5]() |
| `LLAVA_BUILD` | `ON` | Build llava shared library and install alongside python package [CMakeLists.txt:6]() |

The build system produces shared libraries that are installed into the Python package directory at `llama_cpp/lib/`, making them accessible to the ctypes bindings layer documented in [C Bindings Layer]().

**CMake Build Flow**

```mermaid
graph TB
    CMakeStart["CMakeLists.txt execution"]
    CheckOptions["Check LLAMA_BUILD<br/>and LLAVA_BUILD options"]
    ConfigRPATH["Configure RPATH settings<br/>[CMakeLists.txt:59-68]"]
    PlatformDetect["Platform detection<br/>[CMakeLists.txt:103-131]"]
    AddSubdir["Add subdirectory:<br/>vendor/llama.cpp<br/>[CMakeLists.txt:134]"]
    BuildTargets["Build targets:<br/>llama, ggml, backends"]
    InstallLlama["Install llama target<br/>[CMakeLists.txt:142]"]
    InstallGgml["Install ggml target<br/>[CMakeLists.txt:143]"]
    InstallBackends["Install backend targets<br/>[CMakeLists.txt:147-158]"]
    InstallLlava["Build and install llava<br/>[CMakeLists.txt:199-204]"]
    WindowsDLLs["Copy runtime DLLS<br/>(Windows only)<br/>[CMakeLists.txt:161-178]"]
    
    CMakeStart --> CheckOptions
    CheckOptions --> ConfigRPATH
    ConfigRPATH --> PlatformDetect
    PlatformDetect --> AddSubdir
    AddSubdir --> BuildTargets
    BuildTargets --> InstallLlama
    InstallLlama --> InstallGgml
    InstallGgml --> InstallBackends
    InstallBackends --> InstallLlava
    BuildTargets --> WindowsDLLs
```
**Sources:** [CMakeLists.txt:1-235]()

---

## Platform Detection and Architecture Settings

The build system performs platform-specific configuration, with special handling for Apple and Emscripten platforms.

### Emscripten (WebAssembly) Configuration
When building for WebAssembly via Emscripten, the system forces specific `GGML` flags to `OFF` to ensure compatibility with the WASM environment [CMakeLists.txt:76-92](). It also overrides installation paths to ensure Pyodide can correctly load side modules from the package-local `lib` directory [CMakeLists.txt:94-98]().

### Apple Platforms
On macOS, the system detects the host architecture and configures compilation accordingly.

**Architecture Detection on macOS**

```mermaid
graph TB
    AppleCheck["Platform check:<br/>APPLE [CMakeLists.txt:103]"]
    GetArch["Execute 'uname -m'<br/>[CMakeLists.txt:105-109]"]
    CheckOSXArch{"CMAKE_OSX_ARCHITECTURES<br/>set? [CMakeLists.txt:112]"}
    UseHost["Use host architecture<br/>[CMakeLists.txt:113]"]
    CheckArch{"Architecture is<br/>x86_64? [CMakeLists.txt:120]"}
    DisableAVX["Disable AVX/AVX2/FMA/F16C<br/>[CMakeLists.txt:122-125]"]
    EnableMetal["Enable Metal backend<br/>[CMakeLists.txt:129-130]"]
    
    AppleCheck --> GetArch
    GetArch --> CheckOSXArch
    CheckOSXArch -->|No| UseHost
    CheckOSXArch -->|Yes| CheckArch
    UseHost --> CheckArch
    CheckArch -->|Yes| DisableAVX
    CheckArch -->|No| EnableMetal
    DisableAVX --> EnableMetal
```
**Sources:** [CMakeLists.txt:103-131]()

The Intel Mac configuration at [CMakeLists.txt:120-126]() explicitly disables `GGML_AVX`, `GGML_AVX2`, `GGML_FMA`, and `GGML_F16C` instruction sets to ensure compatibility. For both Intel and Apple Silicon, Metal GPU acceleration is enabled via the `GGML_METAL` and `GGML_METAL_EMBED_LIBRARY` cache variables at [CMakeLists.txt:129-130]().

---

## Backend Library Compilation

The build system compiles multiple backend libraries that implement hardware-specific optimizations for the `ggml` tensor library. After building the main `llama` target from the vendored `llama.cpp` subdirectory at [CMakeLists.txt:134](), the system installs various backend targets.

**Backend Targets and Dependencies**

```mermaid
graph TB
    subgraph "Core Libraries"
        llama["llama<br/>(main library) [CMakeLists.txt:142]"]
        ggml["ggml<br/>(base tensor lib) [CMakeLists.txt:143]"]
        ggml_base["ggml-base [CMakeLists.txt:145]"]
    end
    
    subgraph "CPU Backends"
        ggml_cpu["ggml-cpu [CMakeLists.txt:150]"]
        ggml_amx["ggml-amx [CMakeLists.txt:147]"]
        ggml_blas["ggml-blas [CMakeLists.txt:148]"]
    end
    
    subgraph "GPU Backends"
        ggml_cuda["ggml-cuda [CMakeLists.txt:151]"]
        ggml_hip["ggml-hip [CMakeLists.txt:152]"]
        ggml_metal["ggml-metal [CMakeLists.txt:154]"]
        ggml_vulkan["ggml-vulkan [CMakeLists.txt:158]"]
        ggml_sycl["ggml-sycl [CMakeLists.txt:157]"]
        ggml_kompute["ggml-kompute [CMakeLists.txt:153]"]
        ggml_musa["ggml-musa [CMakeLists.txt:155]"]
    end
    
    subgraph "Other Backends"
        ggml_rpc["ggml-rpc [CMakeLists.txt:156]"]
        ggml_can["ggml-can [CMakeLists.txt:149]"]
    end
    
    llama --> ggml
    ggml --> ggml_base
```
**Sources:** [CMakeLists.txt:142-158]()

Each backend target is installed via the `llama_cpp_python_install_target()` function. The function checks if a target exists at [CMakeLists.txt:9-11]() before proceeding with installation, allowing the build to succeed even if certain backends aren't compiled.

### LLaVA (Multimodal) Library

When `LLAVA_BUILD` is enabled at [CMakeLists.txt:180](), the system compiles the `llava` library. This library requires additional compile definitions based on enabled backends:

```mermaid
graph LR
    CheckCUDA{"LLAMA_CUBLAS or<br/>LLAMA_CUDA enabled? [CMakeLists.txt:181]"}
    AddCUDADefs["Add GGML_USE_CUBLAS<br/>and GGML_USE_CUDA<br/>[CMakeLists.txt:182-183]"]
    CheckMetal{"LLAMA_METAL<br/>enabled? [CMakeLists.txt:186]"}
    AddMetalDef["Add GGML_USE_METAL<br/>[CMakeLists.txt:187]"]
    BuildLlava["Build llava target<br/>[CMakeLists.txt:199]"]
    
    CheckCUDA -->|Yes| AddCUDADefs
    CheckCUDA -->|No| CheckMetal
    AddCUDADefs --> CheckMetal
    CheckMetal -->|Yes| AddMetalDef
    CheckMetal -->|No| BuildLlava
    AddMetalDef --> BuildLlava
```
**Sources:** [CMakeLists.txt:180-204]()

---

## RPATH and Runtime Linking

The build system configures RPATH (Runtime Path) settings to ensure shared libraries can locate their dependencies at runtime.

**RPATH Configuration**

The `llama_cpp_python_install_target()` function at [CMakeLists.txt:8-54]() handles RPATH configuration for each installed target. The function sets different RPATH values based on platform:

| Platform | RPATH Value | Line Reference |
|----------|-------------|----------------|
| Linux/Unix | `$ORIGIN` | [CMakeLists.txt:49,50]() |
| macOS | `@loader_path` | [CMakeLists.txt:44,45]() |

These special values tell the dynamic linker to search for dependencies relative to the library's location:
- `$ORIGIN` (Linux): Resolves to the directory containing the library.
- `@loader_path` (macOS): Resolves to the directory containing the library that loaded the current library.

**RPATH Application Flow**

```mermaid
graph TB
    InstallTarget["llama_cpp_python_install_target(target)"]
    CheckExists{"Target exists?<br/>[CMakeLists.txt:9]"}
    InstallToSrc["Install to source tree:<br/>llama_cpp/lib/<br/>[CMakeLists.txt:20-27]"]
    InstallToSkbuild["Install to wheel dir:<br/>SKBUILD_PLATLIB_DIR/llama_cpp/lib/<br/>[CMakeLists.txt:29-36]"]
    SetDefaultRPATH["Set INSTALL_RPATH to $ORIGIN<br/>[CMakeLists.txt:38]"]
    CheckUnix{"Platform is Unix?<br/>[CMakeLists.txt:41]"}
    CheckApple{"Platform is macOS?<br/>[CMakeLists.txt:42]"}
    SetMacRPATH["Set INSTALL_RPATH to @loader_path<br/>[CMakeLists.txt:44]"]
    SetLinuxRPATH["Set INSTALL_RPATH to $ORIGIN<br/>[CMakeLists.txt:49]"]
    
    InstallTarget --> CheckExists
    CheckExists -->|No| Return["return()"]
    CheckExists -->|Yes| InstallToSrc
    InstallToSrc --> InstallToSkbuild
    InstallToSkbuild --> SetDefaultRPATH
    SetDefaultRPATH --> CheckUnix
    CheckUnix -->|Yes| CheckApple
    CheckUnix -->|No| Return
    CheckApple -->|Yes| SetMacRPATH
    CheckApple -->|No| SetLinuxRPATH
```
**Sources:** [CMakeLists.txt:8-54]()

---

## Target Installation Process

The installation process copies compiled libraries to two locations:

1. **Source tree**: `${CMAKE_CURRENT_SOURCE_DIR}/llama_cpp/lib/` [CMakeLists.txt:20-27]()
2. **Build tree**: `${SKBUILD_PLATLIB_DIR}/llama_cpp/lib/` [CMakeLists.txt:29-36]()

### Windows Runtime DLL Handling

On Windows, the build system must handle runtime DLLs (such as CUDA libraries). The special handling at [CMakeLists.txt:136-140]() enables symbol export for the `llama` target:

```cmake
if (WIN32)
    if (TARGET llama)
        set_target_properties(llama PROPERTIES WINDOWS_EXPORT_ALL_SYMBOLS ON)
    endif()
endif()
```

Additionally, the system installs all runtime DLLs required by the `llama` and `ggml` targets at [CMakeLists.txt:161-178]() using the generator expression `$<TARGET_RUNTIME_DLLS:target>`.

### Makefile Integration

For development, a [Makefile]() is provided to simplify common build commands. It wraps `pip install` with specific `CMAKE_ARGS`:

| Command | Action |
|---------|--------|
| `make build.cuda` | `CMAKE_ARGS="-DGGML_CUDA=on" python3 -m pip install --verbose -e .` [Makefile:33-34]() |
| `make build.openblas` | `CMAKE_ARGS="-DGGML_BLAS=ON -DGGML_BLAS_VENDOR=OpenBLAS" python3 -m pip install --verbose -e .` [Makefile:36-37]() |
| `make build.blis` | `CMAKE_ARGS="-DGGML_BLAS=on -DGGML_BLAS_VENDOR=FLAME" python3 -m pip install --verbose -e .` [Makefile:39-40]() |
| `make build.metal` | `CMAKE_ARGS="-DGGML_METAL=on" python3 -m pip install --verbose -e .` [Makefile:42-43]() |
| `make build.vulkan` | `CMAKE_ARGS="-DGGML_VULKAN=on" python3 -m pip install --verbose -e .` [Makefile:45-46]() |
| `make build.kompute` | `CMAKE_ARGS="-DGGML_KOMPUTE=on" python3 -m pip install --verbose -e .` [Makefile:48-49]() |
| `make build.sycl` | `CMAKE_ARGS="-DGGML_SYCL=on" python3 -m pip install --verbose -e .` [Makefile:51-52]() |
| `make build.rpc` | `CMAKE_ARGS="-DGGML_RPC=on" python3 -m pip install --verbose -e .` [Makefile:54-55]() |
| `make build.debug` | Configures `CMAKE_BUILD_TYPE=Debug` and `-ggdb -O0` [Makefile:15-22]() |
| `make build.debug.extra` | Configures `CMAKE_BUILD_TYPE=Debug` with address sanitizer [Makefile:24-31]() |

**Sources:** [Makefile:1-105](), [CMakeLists.txt:1-235]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-release.yaml](.github/workflows/build-and-release.yaml)

</details>



This document outlines the Continuous Integration (CI), Continuous Deployment (CD), and release processes for the `llama-cpp-python` project. It covers automated testing, multi-platform build workflows, and package publishing procedures.

## Overview of CI/CD Pipeline

The project utilizes GitHub Actions to automate code validation and distribution. These workflows manage the complexity of building native C++ extensions across diverse operating systems (Linux, Windows, macOS) and hardware backends (CPU, CUDA, Metal).

```mermaid
flowchart TD
    subgraph "Triggers"
        PR["Pull Request"] --> test["test.yaml"]
        Push["Push to main"] --> test
        Manual["Workflow Dispatch"] --> release_workflows
    end
    
    subgraph "Release Workflows"
        standard["build-and-release.yaml"]
        cuda["build-wheels-cuda.yaml"]
        metal["build-wheels-metal.yaml"]
    end
    
    test --> TestResults["Pytest Results"]
    
    standard --> PyPI["PyPI / GitHub Release\n(Standard Wheels)"]
    cuda --> GHReleaseCUDA["GitHub Release\n(CUDA Wheels)"]
    metal --> GHReleaseMetal["GitHub Release\n(Metal Wheels)"]
```

Sources: [.github/workflows/build-and-release.yaml:1-3]()

## Continuous Integration

The CI process automatically validates code changes across multiple platforms and Python versions.

### Testing Workflow
The primary test suite is defined in `test.yaml`. It performs matrix testing across Python 3.9 through 3.12 on `ubuntu-latest`, `windows-latest`, and `macos-15` (including specialized jobs for Apple Silicon and Intel runners) [].

For details, see [Testing Workflow](#10.1).

**Key Code Entities in CI:**
* **Model Caching**: The workflow uses several GGUF models for functional testing, including `lmstudio-community/Qwen3.5-0.8B-GGUF` [] and embedding models like `CompendiumLabs/bge-small-en-v1.5-gguf` []. It downloads these via `huggingface-hub` and stores them in `~/.cache/huggingface/hub` using `actions/cache@v5` [].
* **Dependency Management**: Dependencies are installed using `uv` for high-speed environment setup, invoking `python -m uv pip install -e .[all]` [].
* **Native Configuration**: On macOS runners, `CMAKE_ARGS="-DGGML_NATIVE=off"` is passed during the pip install to ensure the built binary is portable across different Apple Silicon generations [].

Sources: []

## Release Process

The project produces several variants of the package to support different hardware acceleration backends and architectures.

### Build and Release Workflow
The `build-and-release.yaml` workflow is the primary mechanism for generating production-ready wheels and source distributions (`sdist`).

For details, see [Build and Release Workflow](#10.2).

```mermaid
flowchart TD
    subgraph "Build Tools"
        CIBW["pypa/cibuildwheel"]
        SDIST["python -m build --sdist"]
    end

    subgraph "Environment Variables"
        CIBW_ENV["CMAKE_ARGS=-DGGML_NATIVE=off"]
        CIBW_REP["CIBW_REPAIR_WHEEL_COMMAND"]
    end

    subgraph "Target Platforms"
        U22["ubuntu-22.04 (x86_64)"]
        W22["windows-2022"]
        M15["macos-15"]
        ARM["ubuntu-24.04-arm (aarch64)"]
        RV64["riscv64 (QEMU)"]
        PYO["pyodide (wasm32)"]
    end

    U22 & W22 & M15 & ARM & RV64 & PYO --> CIBW
    CIBW_ENV & CIBW_REP -.-> CIBW
    SDIST --> Artifacts["actions/upload-artifact@v7"]
    CIBW --> Artifacts
```

**Workflow Characteristics:**
* **Multi-Arch Support**: Includes specialized jobs for `aarch64` on native ARM runners [.github/workflows/build-and-release.yaml:77-79](), `riscv64` via QEMU [.github/workflows/build-and-release.yaml:108-119](), and `pyodide` for WebAssembly targets [.github/workflows/build-and-release.yaml:142-158]().
* **Portability**: Most release builds set `GGML_NATIVE=off` via `CIBW_ENVIRONMENT` to ensure wheels run on a broad range of CPUs within an architecture [.github/workflows/build-and-release.yaml:64-67]().
* **WASM Testing**: The Pyodide build includes a functional test using a `tinyllamas` model to verify `mtmd_cpp` and basic generation in the Emscripten environment [.github/workflows/build-and-release.yaml:161-163]().
* **Artifact Management**: Build outputs are collected using `actions/upload-artifact@v7` for subsequent distribution [.github/workflows/build-and-release.yaml:72-75]().

Sources: [.github/workflows/build-and-release.yaml:9-172]()

---

# Page: Testing Workflow

# Testing Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [pyproject.toml](pyproject.toml)
- [tests/test_llama.py](tests/test_llama.py)

</details>



## Purpose and Scope

This document describes the automated testing workflow implemented in GitHub Actions that validates the `llama-cpp-python` package across multiple platforms and Python versions. The workflow ensures that the package builds correctly and passes all tests on Linux, Windows, and macOS (including Metal support on Apple platforms) before code is merged or released.

For information about the build and release workflow that creates distribution artifacts, see [Build and Release Workflow](#10.2).

## Overview

The testing workflow is defined in [.github/workflows/test.yaml:1-8]() and runs automatically on:
- Pull requests targeting the `main` branch.
- Direct pushes to the `main` branch.

The workflow validates the package against Python versions 3.9, 3.10, 3.11, and 3.12 across three operating systems, ensuring broad compatibility before changes are integrated.

## Workflow Architecture

The workflow uses a dependency structure where all platform-specific test jobs depend on the `download-model` job completing first. This ensures various test models (Dense, Recurrent, Hybrid, and Embedding) are available and cached before any builds begin.

```mermaid
graph TB
    subgraph "Trigger Events"
        A["Pull Request to main"]
        B["Push to main"]
    end
    
    subgraph "Job: download-model"
        C["Setup Python 3.9"]
        D["Install huggingface-hub"]
        E["Download Test Models<br/>(Qwen, Mamba, Falcon, BGE)"]
        F["Cache models in GitHub Actions"]
    end
    
    subgraph "Parallel Test Jobs"
        G["build-linux<br/>Python 3.9-3.12"]
        H["build-windows<br/>Python 3.9-3.12"]
        I["build-macos<br/>Python 3.9-3.12"]
        J["build-macos-intel<br/>Python 3.9 only"]
    end
    
    subgraph "Each Test Job Executes"
        K["Checkout with submodules"]
        L["Setup Python version"]
        M["Restore model cache"]
        N["Install with uv package manager"]
        O["Run pytest"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    
    F --> G
    F --> H
    F --> I
    F --> J
    
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L
    L --> M
    M --> N
    N --> O
```

**Sources:** [.github/workflows/test.yaml:1-183]()

## Test Model Configuration

The workflow uses environment variables to configure models downloaded for testing to ensure coverage across different architectures supported by `llama.cpp`:

| Variable | Value | Purpose |
|----------|-------|---------|
| `REPO_ID` | `lmstudio-community/Qwen3.5-0.8B-GGUF` | Standard Transformer (Dense) model |
| `RECURRENT_REPO_ID` | `QuantFactory/mamba-130m-hf-GGUF` | SSM / Recurrent architecture model |
| `HYBRID_REPO_ID` | `tiiuae/Falcon-H1-Tiny-90M-Instruct-GGUF` | Hybrid architecture model |
| `EMBEDDING_REPO_ID` | `CompendiumLabs/bge-small-en-v1.5-gguf` | Embedding-only model |
| `MODEL_CACHE_KEY` | `qwen35-q8-mamba130m-q2-falconh1tiny-q2-bge-small-q4` | Unique key for cache invalidation |

**Sources:** [.github/workflows/test.yaml:11-19]()

## Model Download and Caching

The `download-model` job [.github/workflows/test.yaml:22-44]() downloads the test models once and stores them in GitHub Actions cache with a key derived from the `MODEL_CACHE_KEY` [.github/workflows/test.yaml:35]().

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant HF as "HuggingFace Hub"
    participant Cache as "actions/cache@v5"
    
    GHA->>GHA: "Setup Python 3.9"
    GHA->>GHA: "pip install huggingface-hub"
    GHA->>HF: "hf download multiple models"
    HF-->>GHA: "Models downloaded to ~/.cache/huggingface/hub"
    GHA->>Cache: "Save ~/.cache/huggingface/hub"
    Note over Cache: "Key: OS-model-MODEL_CACHE_KEY"
    
    par Subsequent Jobs (Linux, Windows, macOS)
        GHA->>Cache: "Restore ~/.cache/huggingface/hub"
        Cache-->>GHA: "Models available for pytest"
    end
```

**Sources:** [.github/workflows/test.yaml:32-43](), [.github/workflows/test.yaml:62-65](), [.github/workflows/test.yaml:94-97]()

## Multi-Platform Testing

### Linux and Windows Testing
The `build-linux` [.github/workflows/test.yaml:45-75]() and `build-windows` [.github/workflows/test.yaml:76-109]() jobs test across Python 3.9 through 3.12. Both use the `uv` package manager for high-performance dependency installation, installing with the `[all]` extra to include server and test dependencies [.github/workflows/test.yaml:70](), [.github/workflows/test.yaml:103]().

### macOS Testing
macOS testing is split between ARM (Apple Silicon) and Intel runners to validate Metal acceleration and x86_64 compatibility:

1.  **build-macos**: Runs on `macos-15` (ARM) [.github/workflows/test.yaml:112](). This job uses `CMAKE_ARGS="-DGGML_NATIVE=off"` [.github/workflows/test.yaml:143]() to ensure the build remains portable across different Apple Silicon generations while still enabling Metal.
2.  **build-macos-intel**: Runs on `macos-15-intel` [.github/workflows/test.yaml:152]() using Python 3.9 to validate legacy architecture support without ARM-specific optimizations.

## Test Suite Implementation

The tests in `tests/test_llama.py` bridge the high-level Python `Llama` class with low-level `ctypes` internals and `llama.cpp` C API.

### Data Flow: Python to C++ Bindings
The following diagram illustrates how a test case interacts with the underlying `llama.cpp` library through the layered architecture.

```mermaid
graph TD
    subgraph "Natural Language Space (Test)"
        TC["test_real_llama"]
        TP["test_llama_cpp_tokenization"]
    end

    subgraph "Code Entity Space (llama-cpp-python)"
        L["class Llama"]
        LM["class LlamaModel"]
        LC["class LlamaContext"]
        LB["class LlamaBatch"]
        LS["class LlamaSampler"]
    end

    subgraph "Low-Level Bindings (ctypes)"
        CB["llama_cpp.llama_decode"]
        CS["llama_cpp.llama_sample_token"]
    end

    TC --> L
    TP --> L
    L --> LM
    L --> LC
    LC --> CB
    LS --> CS
```

**Sources:** [tests/test_llama.py:23-58](), [tests/test_llama.py:159-245]()

### Key Test Functions
- **`test_llama_cpp_tokenization`**: Validates the `Llama.tokenize` and `Llama.detokenize` methods using a small GGUF vocab file [tests/test_llama.py:23-58]().
- **`test_real_model`**: Directly tests the low-level `internals.LlamaModel` and `internals.LlamaContext` classes [tests/test_llama.py:100-157](). It manually initializes a `LlamaSampler` [tests/test_llama.py:136](), configures sampling parameters like `top_k` and `temp` [tests/test_llama.py:137-139](), and executes a manual `context.decode(batch)` loop [tests/test_llama.py:146]().
- **`test_real_llama`**: Exercises the high-level `create_completion` API [tests/test_llama.py:159-245](). It validates:
    - **Grammar-based generation**: Using `LlamaGrammar.from_string` to constrain output to a specific GBNF root [tests/test_llama.py:188-192]().
    - **Logits Processors**: Passing a `LogitsProcessorList` to manipulate token probabilities [tests/test_llama.py:202-211]().
    - **State Management**: Using `save_state` and `load_state` to ensure deterministic output after restoring context state [tests/test_llama.py:226-227]().

**Sources:** [tests/test_llama.py:23-245](), [pyproject.toml:42-51]()

## Lint Checks

In addition to functional tests, the CI workflow includes a dedicated `Lint` job defined in [.github/workflows/lint.yaml:1-29](). This job ensures code quality and consistency by running `ruff` checks:

- **`ruff check`**: Performs static analysis to catch common programming errors and enforce style guidelines on the `llama_cpp` and `tests` directories [.github/workflows/lint.yaml:26]().
- **`ruff format --check`**: Verifies that the code adheres to the configured formatting rules without making any changes, ensuring consistent code style across the codebase [.github/workflows/lint.yaml:29]().

The `ruff` configuration is specified in `pyproject.toml` [.pyproject.toml:83-93](), targeting Python 3.8, with a line length of 88 characters, and excluding the `vendor` and `examples/notebooks` directories from linting.

**Sources:** [.github/workflows/lint.yaml:1-29](), [.pyproject.toml:83-93]()

## Summary of Platform Configurations

| Job | Runner | Python | Key Commands / Args |
|:---|:---|:---|:---|
| `build-linux` | `ubuntu-latest` | 3.9-3.12 | `uv pip install -e .[all]` |
| `build-windows` | `windows-latest` | 3.9-3.12 | `uv pip install -e .[all]` |
| `build-macos` | `macos-15` | 3.9-3.12 | `CMAKE_ARGS="-DGGML_NATIVE=off"` |
| `build-macos-intel` | `macos-15-intel` | 3.9 | Legacy architecture validation |

**Sources:** [.github/workflows/test.yaml:45-183]()

---

# Page: Build and Release Workflow

# Build and Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-release.yaml](.github/workflows/build-and-release.yaml)
- [.github/workflows/build-wheels-cuda.yaml](.github/workflows/build-wheels-cuda.yaml)
- [.github/workflows/build-wheels-metal.yaml](.github/workflows/build-wheels-metal.yaml)
- [.github/workflows/build-wheels-rocm.yaml](.github/workflows/build-wheels-rocm.yaml)
- [.github/workflows/build-wheels-vulkan.yaml](.github/workflows/build-wheels-vulkan.yaml)
- [.github/workflows/generate-index-from-release.yaml](.github/workflows/generate-index-from-release.yaml)
- [.github/workflows/publish-to-test.yaml](.github/workflows/publish-to-test.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/test-pypi.yaml](.github/workflows/test-pypi.yaml)
- [scripts/get-releases.sh](scripts/get-releases.sh)
- [scripts/releases-to-pep-503.sh](scripts/releases-to-pep-503.sh)

</details>





## Purpose and Scope

This document describes the automated build and release system that compiles platform-specific binary wheels and publishes them to GitHub releases and PyPI. The workflow handles multi-platform compilation, artifact management, and deployment across diverse hardware architectures including x86_64, ARM64, RISC-V, and specialized WASM targets (Pyodide).

For information about the build system configuration and CMake setup, see [Package Configuration](9.1) and [Native Compilation](9.2). For the testing workflow, see [Testing Workflow](10.1). For manual local builds, see [Building from Source](2.3).

---

## Workflow Overview

The release process is implemented through GitHub Actions workflows that build binary wheels for multiple platforms and Python versions, along with a source distribution. The system uses [`cibuildwheel`](https://cibuildwheel.readthedocs.io/) to handle the complexity of cross-platform compilation and `uv` for high-speed dependency resolution.

### High-Level Release Flow

```mermaid
graph TB
    trigger["Manual Trigger<br/>(workflow_dispatch)"]
    
    subgraph "Parallel Build Jobs"
        job1["build_wheels<br/>Standard (x86_64)"]
        job2["build_wheels_arm64<br/>ARM64 Linux"]
        job3["build_wheels_riscv64<br/>RISC-V 64"]
        job4["build_wheels_pyodide<br/>WASM / Pyodide"]
        job5["build_sdist<br/>Source Distribution"]
        job6["build_wheels (Metal)<br/>macOS Metal"]
        job7["build_wheels (CUDA)<br/>Linux/Win CUDA"]
        job8["build_wheels (ROCm/Vulkan)<br/>AMD/Vulkan"]
    end
    
    subgraph "Artifact Collection"
        artifacts["GitHub Actions Artifacts<br/>wheels-*, sdist"]
    end
    
    subgraph "Release & Publishing"
        release1["Standard Release<br/>(GitHub)"]
        publish_pypi["Publish to PyPI<br/>(Standard sdist)"]
        gh_pages["Wheels Index<br/>(GitHub Pages)"]
    end
    
    trigger --> job1 & job2 & job3 & job4 & job5 & job6 & job7 & job8
    
    job1 & job2 & job3 & job4 & job5 --> artifacts
    
    artifacts --> release1
    job6 & job7 & job8 --> release1
    job5 --> publish_pypi
    release1 --> gh_pages
```

**Sources:** [.github/workflows/build-and-release.yaml:1-231](), [.github/workflows/build-wheels-metal.yaml:1-68](), [.github/workflows/build-wheels-cuda.yaml:1-275](), [.github/workflows/build-wheels-rocm.yaml:1-283](), [.github/workflows/build-wheels-vulkan.yaml:1-130](), [.github/workflows/generate-index-from-release.yaml:1-62]()

---

## Workflow Structure

### Main Release Workflow

The primary release workflow is defined in `.github/workflows/build-and-release.yaml`. It is triggered manually via `workflow_dispatch` [.github/workflows/build-and-release.yaml:3]().

| Job | Purpose | Environment |
|-----|---------|-------------|
| `build_wheels` | Build standard wheels for common OSs | Ubuntu 22.04, Windows 2022, macOS 14/15 [.github/workflows/build-and-release.yaml:14]() |
| `build_wheels_arm64` | Build native ARM64 wheels | Ubuntu 24.04-arm [.github/workflows/build-and-release.yaml:79]() |
| `build_wheels_riscv64` | Build RISC-V wheels using QEMU | Ubuntu Latest [.github/workflows/build-and-release.yaml:110]() |
| `build_wheels_pyodide` | Build WASM wheels for Pyodide | Ubuntu Latest [.github/workflows/build-and-release.yaml:144]() |
| `build_sdist` | Create the source distribution | Ubuntu Latest [.github/workflows/build-and-release.yaml:175]() |

**Sources:** [.github/workflows/build-and-release.yaml:8-179]()

### Hardware-Specific Workflows

The repository maintains specialized workflows for hardware acceleration backends:

1.  **Metal (macOS)**: Builds wheels with `GGML_METAL=on` [.github/workflows/build-wheels-metal.yaml:40](). Releases are tagged with a `-metal` suffix [.github/workflows/build-wheels-metal.yaml:66]().
2.  **CUDA (Linux/Windows)**: Builds for multiple CUDA versions (11.8 through 13.2) [.github/workflows/build-wheels-cuda.yaml:33](). It uses `mamba` to manage the CUDA toolkit environment [.github/workflows/build-wheels-cuda.yaml:82-136]().
3.  **ROCm (AMD)**: Builds for Linux (Ubuntu 22.04) and Windows (HIP) [.github/workflows/build-wheels-rocm.yaml:23-114](). Targets specific AMDGPU architectures like `gfx1100`, `gfx1101`, etc. [.github/workflows/build-wheels-rocm.yaml:13-17]().
4.  **Vulkan**: Cross-platform Vulkan support for Linux and Windows [.github/workflows/build-wheels-vulkan.yaml:19-32]().

**Sources:** [.github/workflows/build-wheels-metal.yaml:1-68](), [.github/workflows/build-wheels-cuda.yaml:1-275](), [.github/workflows/build-wheels-rocm.yaml:1-283](), [.github/workflows/build-wheels-vulkan.yaml:1-130]()

---

## Build Process Details

### Dependency Management

The workflows utilize `uv` for installing build-time dependencies and the package itself in editable mode with the `[all]` extra [.github/workflows/build-and-release.yaml:30-31]().

```bash
python -m pip install uv
python -m uv pip install -e .[all] --verbose
```

**Sources:** [.github/workflows/build-and-release.yaml:29-32](), [.github/workflows/publish.yaml:25-28]()

### Portable CPU Baselines

To ensure wheels run on a wide variety of hardware, release builds disable native CPU optimization (`GGML_NATIVE=off`) [.github/workflows/build-and-release.yaml:64-67](). This prevents the compiler from generating instructions specific to the build runner's CPU that might not be present on a user's machine.

For RISC-V, additional extensions like RVV (Vector) and Zfh (Half-precision) are explicitly disabled to maintain a conservative baseline [.github/workflows/build-and-release.yaml:129]().

**Sources:** [.github/workflows/build-and-release.yaml:64-67](), [.github/workflows/build-and-release.yaml:129]()

### Specialized WASM (Pyodide) Build

The `build_wheels_pyodide` job uses `cibuildwheel` with the `pyodide` platform [.github/workflows/build-and-release.yaml:157](). It disables most hardware acceleration and native features (Metal, CUDA, OpenMP) while enabling WASM-specific flags like `-DEMSCRIPTEN_SYSTEM_PROCESSOR=wasm32` [.github/workflows/build-and-release.yaml:163](). It includes a functional test loading a `tinyllamas/stories260K.gguf` model [.github/workflows/build-and-release.yaml:161-162]().

**Sources:** [.github/workflows/build-and-release.yaml:143-163]()

### CUDA and ROCm Complexity

The CUDA and ROCm builds involve complex environment setup:
- **CUDA**: Uses `conda-incubator/setup-miniconda` to install specific `cuda-toolkit` and `libcublas` versions via Mamba [.github/workflows/build-wheels-cuda.yaml:82-120]().
- **ROCm**: Uses the official `rocm/dev-ubuntu-22.04` container image [.github/workflows/build-wheels-rocm.yaml:27](). On Windows, it downloads the HIP SDK and uses `7z` to extract `rocwmma` [.github/workflows/build-wheels-rocm.yaml:147-152]().

**Sources:** [.github/workflows/build-wheels-cuda.yaml:82-120](), [.github/workflows/build-wheels-rocm.yaml:27-152]()

---

## Artifact and Distribution Management

### Wheels Index (PEP 503)

After releases are completed, the `Wheels Index` workflow runs to generate a PEP 503 compatible index for GitHub Pages [.github/workflows/generate-index-from-release.yaml:1-62](). This allows users to install specific hardware-accelerated versions via `--extra-index-url`.

```bash
./scripts/releases-to-pep-503.sh index/whl/cu124 '^[v]?[0-9]+\.[0-9]+\.[0-9]+-cu124$'
```

The `releases-to-pep-503.sh` script fetches release assets from the GitHub API, filters them by a given pattern, and generates `index.html` files in the specified output directory. It uses `jq` to parse the JSON response from the GitHub API and `curl` to download release information. The `GITHUB_TOKEN` is used for authenticated requests to avoid rate limiting [.scripts/releases-to-pep-503.sh:65-68]().

```mermaid
graph TD
    A[Trigger Workflow] --> B{Fetch All Releases};
    B --> C[Filter Releases by Pattern];
    C --> D{For Each Matching Release};
    D --> E[Fetch Release Assets (Wheels)];
    E --> F[Extract Wheel Download URLs];
    F --> G[Generate HTML Links for Wheels];
    G --> H[Append Links to index.html];
    H --> I[Upload index/ to GitHub Pages];

    subgraph "Code Entities"
        B -- `get_all_releases()` --> scripts_get_releases_sh["scripts/get-releases.sh"];
        C -- `grep -E "$pattern"` --> scripts_releases_to_pep_503_sh["scripts/releases-to-pep-503.sh"];
        E -- `curl` --> scripts_releases_to_pep_503_sh;
        F -- `jq -r '.assets[] | select(.name | endswith(".whl")) | .browser_download_url'` --> scripts_releases_to_pep_503_sh;
        G -- `echo "<a>"` --> scripts_releases_to_pep_503_sh;
        I -- `actions/upload-pages-artifact` --> generate_index_from_release_yaml[".github/workflows/generate-index-from-release.yaml"];
    end
```

**Sources:** [.github/workflows/generate-index-from-release.yaml:41-54](), [.scripts/releases-to-pep-503.sh:1-109](), [.scripts/get-releases.sh:1-47]()

### PyPI Publishing

Two workflows handle publishing to Python package indexes:

1.  **Publish to PyPI**: Triggered manually. It builds the `sdist` and uses `pypa/gh-action-pypi-publish` with a `PYPI_API_TOKEN` [.github/workflows/publish.yaml:42-51]().
2.  **Publish to TestPyPI**: Allows for testing "dev" releases. It dynamically modifies `llama_cpp/__init__.py` to append a `.devN` suffix to the `__version__` string before building and uploading [.github/workflows/publish-to-test.yaml:29-34]().

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Init as llama_cpp/__init__.py
    participant Build as python -m build
    participant TestPyPI as TestPyPI Index

    GH->>Init: Read CURRENT_VERSION
    GH->>Init: sed -i 's/__version__ = \".*\"/__version__ = \"'"${NEW_VERSION}"'\"/' llama_cpp/__init__.py
    GH->>Build: Create sdist (.tar.gz)
    GH->>TestPyPI: Upload with dev tag
```

**Sources:** [.github/workflows/publish.yaml:1-51](), [.github/workflows/publish-to-test.yaml:1-62]()

---

## Release Matrix Summary

| Platform | Architecture | Acceleration | repair_wheel |
|----------|--------------|--------------|--------------|
| Linux | x86_64 | CPU (Generic) | `auditwheel` [.github/workflows/build-and-release.yaml:51]() |
| Linux | aarch64 | CPU (Generic) | `auditwheel` [.github/workflows/build-and-release.yaml:89]() |
| Linux | riscv64 | CPU (Generic) | Disabled [.github/workflows/build-and-release.yaml:125]() |
| WASM | wasm32 | None (Pyodide) | Disabled [.github/workflows/build-and-release.yaml:160]() |
| Windows | x86_64 | CPU (Generic) | Disabled [.github/workflows/build-and-release.yaml:48]() |
| macOS | arm64 | Metal | Disabled [.github/workflows/build-wheels-metal.yaml:38]() |
| Linux | x86_64 | ROCm 7.2 | `auditwheel` (with excludes) [.github/workflows/build-wheels-rocm.yaml:85-104]() |
| Linux | x86_64 | Vulkan | `auditwheel` (exclude libvulkan) [.github/workflows/build-wheels-vulkan.yaml:92]() |

**Sources:** [.github/workflows/build-and-release.yaml:44-165](), [.github/workflows/build-wheels-metal.yaml:34-45](), [.github/workflows/build-wheels-rocm.yaml:80-108](), [.github/workflows/build-wheels-vulkan.yaml:73-96]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/api-reference.md](docs/api-reference.md)
- [docs/changelog.md](docs/changelog.md)
- [docs/icon.svg](docs/icon.svg)
- [docs/index.md](docs/index.md)
- [docs/requirements.txt](docs/requirements.txt)
- [mkdocs.yml](mkdocs.yml)

</details>



This page details the implementation and structure of the `llama-cpp-python` documentation site. The documentation is built using MkDocs with the Material for MkDocs theme, leveraging `mkdocstrings` for automatic API reference generation from Python docstrings. It is hosted on Read the Docs, which handles the build and deployment process.

The primary goal of the documentation site is to provide comprehensive and easily navigable information for users and developers of `llama-cpp-python`, covering installation, API usage, advanced features, and the underlying architecture.

## MkDocs Configuration

The core configuration for the documentation site is managed by the `mkdocs.yml` file [mkdocs.yml:1-74](). This YAML file defines the site's metadata, theme, plugins, and navigation structure.

### Site Metadata and Theme

The `site_name` is set to "llama-cpp-python" and `repo_url` points to the GitHub repository [mkdocs.yml:1-2](). The documentation uses the `material` theme, which provides a modern and responsive design. It includes a palette toggle for switching between light and dark modes [mkdocs.yml:4-20]().

### Plugins

Several MkDocs plugins are utilized to enhance the documentation:

*   **`search`**: Provides full-text search capabilities across the documentation [mkdocs.yml:23]().
*   **`mkdocstrings`**: This crucial plugin automatically generates API documentation from Python docstrings. It is configured specifically for Python handlers [mkdocs.yml:24-42](). Key options include:
    *   `members_order: source`: Orders members as they appear in the source code [mkdocs.yml:28]().
    *   `group_by_category: false`: Prevents grouping members by category (e.g., methods, attributes) [mkdocs.yml:29]().
    *   `signature_crossrefs: true`: Enables cross-referencing for signatures [mkdocs.yml:30]().
    *   `show_signature: true`: Displays the signature of functions and methods [mkdocs.yml:31]().
    *   `docstring_section_style: list`: Formats docstring sections as lists [mkdocs.yml:32]().
    *   `show_root_heading: true`: Shows the root heading for documented modules [mkdocs.yml:33]().
    *   `heading_level: 3`: Sets the heading level for generated API sections [mkdocs.yml:34]().
    *   `preload_modules`: Preloads common modules like `typing` and `ctypes` to resolve type hints [mkdocs.yml:35-38]().
    *   `inventories`: Configures intersphinx-like links to Python and NumPy documentation [mkdocs.yml:39-42]().

### Watch Configuration

The `watch` section specifies directories and files that MkDocs should monitor for changes during development, ensuring that updates to the `llama_cpp` source code and `README.md` trigger rebuilds [mkdocs.yml:43-45]().

### Navigation Structure

The `nav` section defines the main navigation menu of the documentation site [mkdocs.yml:47-53](). It organizes pages into logical sections:
*   "Getting Started" links to `index.md` [mkdocs.yml:48]().
*   "Installation Guides" contains platform-specific installation instructions, such as `macos.md` [mkdocs.yml:49-50]().
*   "API Reference" links to `api-reference.md` [mkdocs.yml:51]().
*   "OpenAI Compatible Web Server" links to `server.md` [mkdocs.yml:52]().
*   "Changelog" links to `changelog.md` [mkdocs.yml:53]().

### Markdown Extensions

A variety of Markdown extensions are enabled to support advanced formatting and features:
*   `attr_list`: Allows adding HTML attributes to Markdown elements [mkdocs.yml:56]().
*   `pymdownx.emoji`: Enables emoji support [mkdocs.yml:57-59]().
*   `pymdownx.highlight`: Provides syntax highlighting for code blocks [mkdocs.yml:60-63]().
*   `pymdownx.inlinehilite`: Enables inline syntax highlighting [mkdocs.yml:64]().
*   `pymdownx.magiclink`: Automatically converts URLs and repository references into links [mkdocs.yml:65-68]().
*   `pymdownx.snippets`: Allows embedding content from other files [mkdocs.yml:69]().
*   `pymdownx.superfences`: Enhances code block rendering [mkdocs.yml:70]().
*   `pymdownx.tabbed`: Enables tabbed content blocks [mkdocs.yml:71-72]().
*   `pymdownx.tilde`: Supports strikethrough text [mkdocs.yml:73]().
*   `tables`: Enables standard Markdown tables [mkdocs.yml:74]().

```mermaid
graph TD
    A[mkdocs.yml] --> B{Site Configuration}
    B --> C[site_name: "llama-cpp-python"]
    B --> D[repo_url: "https://github.com/abetlen/llama-cpp-python"]
    B --> E[theme: material]
    B --> F[plugins]
    F --> F1[search]
    F --> F2[mkdocstrings]
    F2 --> F2a[Python Handler Options]
    F2a --> F2a1[members_order: source]
    F2a --> F2a2[group_by_category: false]
    F2a --> F2a3[preload_modules: typing, ctypes]
    F2a --> F2a4[inventories: python.org, numpy.org]
    B --> G[watch: llama_cpp, README.md]
    B --> H[nav]
    H --> H1["Getting Started (index.md)"]
    H --> H2["Installation Guides (install/macos.md)"]
    H --> H3["API Reference (api-reference.md)"]
    H --> H4["OpenAI Compatible Web Server (server.md)"]
    H --> H5["Changelog (changelog.md)"]
    B --> I[markdown_extensions]
    I --> I1[attr_list]
    I --> I2[pymdownx.emoji]
    I --> I3[pymdownx.highlight]
    I --> I4[pymdownx.snippets]
    I --> I5[pymdownx.tabbed]
```
**MkDocs Configuration Flow**
Sources: [mkdocs.yml:1-74]()

## Read the Docs Integration

The documentation is hosted on Read the Docs, which uses the `.readthedocs.yaml` file to configure its build environment and process.

### Build Environment

The `version` is set to `2` [readthedocs.yaml:5](). The build environment specifies `ubuntu-22.04` as the operating system and `Python 3.11` as the primary tool [readthedocs.yaml:8-11]().

### MkDocs Configuration

Read the Docs is instructed to use `mkdocs.yml` for its MkDocs build [readthedocs.yaml:13-14]().

### Python Installation

The `python` section defines how Python dependencies are installed:
*   `method: pip` with `path: .` installs the `llama-cpp-python` package itself [readthedocs.yaml:17-18]().
*   `requirements: docs/requirements.txt` installs additional dependencies needed for building the documentation, such as `mkdocs`, `mkdocs-material`, and `mkdocstrings[python]` [readthedocs.yaml:19-20](), [docs/requirements.txt:1-3]().

### Submodules

The `submodules` section ensures that all Git submodules, including the vendored `llama.cpp` repository, are included and recursively initialized during the build process [readthedocs.yaml:22-24](). This is crucial for `mkdocstrings` to correctly inspect the `llama_cpp` package.

```mermaid
graph TD
    A[Read the Docs Build Process] --> B[.readthedocs.yaml]
    B --> C{Build Environment}
    C --> C1[os: ubuntu-22.04]
    C --> C2[tools: python 3.11]
    B --> D{MkDocs Configuration}
    D --> D1[configuration: mkdocs.yml]
    B --> E{Python Installation}
    E --> E1[method: pip, path: . (llama-cpp-python)]
    E --> E2[requirements: docs/requirements.txt]
    E2 --> E2a[mkdocs]
    E2 --> E2b[mkdocs-material]
    E2 --> E2c[mkdocstrings[python]]
    B --> F{Submodules}
    F --> F1[include: all]
    F --> F --> F2[recursive: true]
    F1 --> G[llama.cpp submodule]
```
**Read the Docs Build Configuration**
Sources: [readthedocs.yaml:1-24](), [docs/requirements.txt:1-3]()

## Documentation Content Layout (`docs/`)

The `docs/` directory contains all the Markdown files and assets that form the content of the documentation site.

### Main Pages

*   **`index.md`**: This is the main landing page, titled "Getting Started" [docs/index.md:1-2](). It includes the content of the project's `README.md` file using a `pymdownx.snippets` directive [docs/index.md:5]().
*   **`api-reference.md`**: This page is dedicated to the API reference. It uses `mkdocstrings` directives to automatically generate documentation for various Python classes and modules within `llama_cpp` [docs/api-reference.md:1-88]().
    *   **High-Level API**: Documents classes like `llama_cpp.Llama`, `llama_cpp.LlamaGrammar`, `llama_cpp.LlamaCache`, `llama_cpp.LlamaState`, `llama_cpp.LogitsProcessor`, `llama_cpp.LogitsProcessorList`, `llama_cpp.StoppingCriteria`, and `llama_cpp.StoppingCriteriaList` [docs/api-reference.md:5-62](). Specific members of the `Llama` class are explicitly listed for inclusion [docs/api-reference.md:11-30]().
    *   **Low-Level API**: Documents the `llama_cpp.llama_cpp` module, filtering for members starting with `llama_` (C functions) and `LLAMA_` (C constants/enums) [docs/api-reference.md:63-83]().
    *   **Misc**: Documents `llama_cpp.llama_types` [docs/api-reference.md:84-87]().
*   **`changelog.md`**: This page embeds the content of the project's `CHANGELOG.md` file [docs/changelog.md:1]().
*   **`install/macos.md`**: An example of a platform-specific installation guide. Other installation guides would reside in the `install/` subdirectory.
*   **`server.md`**: Documents the OpenAI Compatible Web Server.

### Assets

*   **`icon.svg`**: The project's SVG icon, used for branding and potentially as a favicon [docs/icon.svg:1-5]().
*   **`requirements.txt`**: Lists Python dependencies specifically required for building the documentation [docs/requirements.txt:1-3]().

```mermaid
graph TD
    A[docs/ Directory] --> B[index.md]
    B -- "Includes" --> C[README.md]
    A --> D[api-reference.md]
    D -- "mkdocstrings" --> E[llama_cpp.Llama]
    D -- "mkdocstrings" --> F[llama_cpp.LlamaGrammar]
    D -- "mkdocstrings" --> G[llama_cpp.llama_cpp (C bindings)]
    D -- "mkdocstrings" --> H[llama_cpp.llama_types]
    A --> I[changelog.md]
    I -- "Includes" --> J[CHANGELOG.md]
    A --> K[install/ Subdirectory]
    K --> K1[install/macos.md]
    A --> L[server.md]
    A --> M[icon.svg]
    A --> N[requirements.txt]
```
**Documentation Content Layout**
Sources: [docs/index.md:1-5](), [docs/api-reference.md:1-88](), [docs/changelog.md:1](), [docs/icon.svg:1-5](), [docs/requirements.txt:1-3]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE.md](LICENSE.md)
- [llama_cpp/__init__.py](llama_cpp/__init__.py)
- [llama_cpp/llama.py](llama_cpp/llama.py)
- [llama_cpp/llama_cpp.py](llama_cpp/llama_cpp.py)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within `llama-cpp-python`. It serves as a technical reference for onboarding engineers to understand the relationship between the Python high-level abstractions and the underlying `llama.cpp` C++ implementation.

## Core Concepts

### GGUF (GPT-Generated Unified Format)
The primary binary file format used for distributing LLM models in the `llama.cpp` ecosystem. It is designed for fast loading and reading of model tensors and metadata [llama_cpp/llama_cpp.py:154-172]().

### KV Cache (Key-Value Cache)
A memory structure that stores the "Key" and "Value" vectors of previously processed tokens. This prevents the model from re-calculating hidden states for the entire prompt during every generation step.
*   **Implementation**: Managed via `llama_kv_cache` structures in the low-level API [llama_cpp/llama_cpp.py:189-191]().
*   **Python Wrapper**: Handled internally by the `Llama` class to maintain conversation state and support state saving/loading [llama_cpp/llama.py:55-122]().

### Offloading
The process of moving neural network layers or operations from the CPU (System RAM) to the GPU (VRAM).
*   **`n_gpu_layers`**: Controls how many layers are sent to the GPU. Setting to `-1` offloads all layers [llama_cpp/llama.py:151-151]().
*   **`split_mode`**: Defines how layers are distributed across multiple GPUs (e.g., `LLAMA_SPLIT_MODE_LAYER`) [llama_cpp/llama.py:152-153]().

### Sampler Chain
A sequence of algorithms applied to the model's raw output (logits) to select the next token. Common samplers include Temperature, Top-P, and Mirostat.
*   **Implementation**: Recent updates aligned the Python sampling parameters with the native `llama_sampler` architecture [CHANGELOG.md:98-98]().

## Code Entity Mapping

The following diagram bridges the gap between high-level Python concepts and the specific code entities that implement them.

### From User Request to C-API
This diagram shows the data flow from a high-level `Llama` class call down to the `ctypes` bindings.

```mermaid
graph TD
    subgraph "High-Level API (Python Space)"
        A["Llama Class (llama_cpp/llama.py)"] --> B["create_completion()"]
        B --> C["LlamaModel / LlamaContext (_internals.py)"]
    end

    subgraph "Binding Layer (Ctypes Space)"
        C --> D["llama_cpp.py (Bindings)"]
        D --> E["_lib (Shared Library Handle)"]
    end

    subgraph "Native Space (C++ Space)"
        E --> F["llama.cpp (C API)"]
        F --> G["GGML (Tensor Library)"]
    end

    style A stroke-width:2px
    style D stroke-width:2px
    style F stroke-width:2px
```
Sources: [llama_cpp/llama.py:55-122](), [llama_cpp/llama_cpp.py:43-45](), [llama_cpp/llama_cpp.py:173-206]()

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BOS / EOS** | Beginning of Stream / End of Stream tokens. Used to mark the start and end of sequences. | [llama_cpp/llama_cpp.py:230-231]() |
| **GBNF** | GGML BNF. A grammar format used to constrain model output to specific formats (like JSON). | [llama_cpp/llama_grammar.py:1-35]() |
| **Logits** | The raw, unnormalized vector of scores output by the model before softmax/sampling. | [llama_cpp/llama.py:175-175]() |
| **MTMD** | Multi-Task Multi-Domain. A subsystem for handling batch encoding and multimodal inputs. | [CHANGELOG.md:47-47]() |
| **MTP** | Multi-Token Prediction. A technique where the model predicts multiple future tokens in a single pass. | [CHANGELOG.md:32-32]() |
| **RoPE** | Rotary Positional Embedding. A method for encoding token positions in the context. | [llama_cpp/llama.py:165-165]() |
| **SWA** | Sliding Window Attention. A technique to handle long contexts with fixed-size caches. | [llama_cpp/llama.py:180-180]() |
| **YaRN** | Yet another RoPE extensioN. A method for extending the context window of models. | [llama_cpp/llama.py:170-174]()

Sources: [llama_cpp/llama.py:150-185](), [llama_cpp/llama_cpp.py:230-231](), [CHANGELOG.md:32-47]()

## System Architecture: Chat Handling

The chat system translates structured messages (User/Assistant/System) into a single string prompt formatted for a specific model using handlers and templates.

```mermaid
graph LR
    subgraph "Input"
        M["List[ChatCompletionRequestMessage]"]
    end

    subgraph "Logic (llama_cpp/llama_chat_format.py)"
        R["LlamaChatCompletionHandlerRegistry"]
        H["LlamaChatCompletionHandler (Protocol)"]
        T["Jinja2 Template (ImmutableSandboxedEnvironment)"]
    end

    subgraph "Output"
        P["ChatFormatterResponse (Prompt + Stop Tokens)"]
    end

    M --> R
    R --> H
    H --> T
    T --> P
    P -->|"Passed to"| L["Llama.create_completion()"]

```
Sources: [llama_cpp/llama_chat_format.py:62-110](), [llama_cpp/llama_chat_format.py:117-149](), [llama_cpp/llama_chat_format.py:168-176]()

## Build & Environment Variables

*   **`CMAKE_ARGS`**: Used during `pip install` to pass flags to the native build system (e.g., `-DGGML_CUDA=on` or `-DGGML_METAL=on`) [Makefile:33-55]().
*   **`LLAMA_CPP_LIB_PATH`**: Environment variable to override the location of the compiled `libllama` shared library [llama_cpp/llama_cpp.py:36-41]().
*   **`SKBUILD_PLATLIB_DIR`**: A variable used in the CMake build process to specify the installation destination for shared libraries [CMakeLists.txt:31-36]().

Sources: [llama_cpp/llama_cpp.py:35-43](), [CMakeLists.txt:8-54](), [Makefile:1-60]()