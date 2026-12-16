<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/talk-llama/CMakeLists.txt](examples/talk-llama/CMakeLists.txt)
- [include/whisper.h](include/whisper.h)
- [models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin](models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin)
- [models/for-tests-silero-v6.2.0-ggml.bin](models/for-tests-silero-v6.2.0-ggml.bin)
- [models/generate-parakeet-test-model.py](models/generate-parakeet-test-model.py)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)
- [src/parakeet-arch.h](src/parakeet-arch.h)
- [src/parakeet.cpp](src/parakeet.cpp)
- [src/whisper.cpp](src/whisper.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-parakeet.cpp](tests/test-parakeet.cpp)
- [tests/test-vad-full.cpp](tests/test-vad-full.cpp)
- [tests/test-vad.cpp](tests/test-vad.cpp)
- [tests/test-whisper-buffer-loader.cpp](tests/test-whisper-buffer-loader.cpp)
- [tests/test-whisper-lang-detect-abort.cpp](tests/test-whisper-lang-detect-abort.cpp)
- [tests/test-whisper-zero-samples.cpp](tests/test-whisper-zero-samples.cpp)

</details>



## Purpose and Scope

This document provides a high-level introduction to **whisper.cpp**, a high-performance C/C++ implementation of OpenAI's automatic speech recognition (ASR) Whisper model, alongside alternative architectures such as Parakeet ASR [README.md:1-15](), [tests/CMakeLists.txt:140-150](). It covers the project's core capabilities, high-level architecture, pre-built application ecosystem, and foundational bindings.

As a parent overview page, this document keeps technical details high-level. For setup instructions, cloning, downloading models, building with CMake, and running a first transcription with `whisper-cli`, see [Getting Started](#1.1). For an exhaustive breakdown of the source tree organization (`src/`, `include/`, `ggml/`, `examples/`, `bindings/`, `models/`, `scripts/`, `tests/`), see [Repository Layout](#1.2).

Sources: [README.md:1-17](), [tests/CMakeLists.txt:140-150]()

---

## What is whisper.cpp?

`whisper.cpp` is designed to provide lightweight, high-performance offline speech recognition across a wide array of consumer and enterprise hardware platforms. Its primary design tenets include:

- **Plain C/C++ Implementation**: Built with zero external dependencies to simplify cross-platform embedding [README.md:17-17]().
- **Alternative Model Support**: Implements both OpenAI's Whisper transformer models and NVIDIA Parakeet TDT ASR architectures (`src/parakeet.cpp`, `include/parakeet.h`) [tests/CMakeLists.txt:140-150]().
- **Hardware Acceleration**: Pluggable backend support spanning CPUs (AVX, NEON, VSX), GPUs (CUDA, Metal, Vulkan, SYCL), and NPUs (CANN, OpenVINO) [README.md:18-31]().
- **Zero Runtime Allocations**: Memory layouts are statically managed after initialization to guarantee predictable, low-latency inference [README.md:23-23]().

Sources: [README.md:17-34](), [src/parakeet.cpp:1-8]()

---

## Key Features

| Feature Category | Capabilities & Code References |
|-----------------|--------------------------------|
| **Supported Models** | OpenAI Whisper (tiny, base, small, medium, large-v3) & Parakeet TDT ASR (`src/parakeet.cpp`) [README.md:131-140](), [tests/CMakeLists.txt:140-150]() |
| **Hardware Backends** | CPU SIMD (`ggml-cpu`), NVIDIA CUDA (`ggml-cuda`), Apple Metal (`ggml-metal`), Vulkan (`ggml-vulkan`), SYCL (`ggml-sycl`), CANN (`ggml-cann`) [README.md:18-31]() |
| **Quantization** | Integer quantization formats (`Q4_0`, `Q5_0`, `Q8_0`, K-quants, IQ) implemented via `examples/quantize` [README.md:22-22](), [examples/CMakeLists.txt:108-108]() |
| **Voice Activity Detection** | Integrated Voice Activity Detection (`whisper_vad_params` in `include/whisper.h`) and isolated VAD unit tests (`tests/test-vad.cpp`) [include/whisper.h:192-199](), [tests/CMakeLists.txt:116-126]() |
| **Language Bindings** | JavaScript/WASM (`examples/whisper.wasm`), Java JNI (`bindings/java`), Ruby (`bindings/ruby`), Go/Node addons [README.md:38-42](), [examples/CMakeLists.txt:96-103]() |

Sources: [README.md:17-45](), [include/whisper.h:192-199](), [tests/CMakeLists.txt:116-150]()

---

## Three-Layer Architecture

### System Architecture Overview

`whisper.cpp` is structured into three clear layers: the Application Layer containing tools and servers, the Core Engine Layer implementing audio preprocessing and transformer decoding via `whisper_init_from_file_with_params()` [include/whisper.h:56-56](), and the underlying `ggml` Tensor and Backend Abstraction layers [README.md:42-48]().

```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer (Code Entity Space)"]
        WhisperCLI["whisper-cli<br/>examples/cli/cli.cpp"]
        WhisperServer["whisper-server<br/>examples/server/server.cpp"]
        ParakeetCLI["parakeet-cli<br/>examples/parakeet-cli"]
    end
    
    subgraph WhisperCore["Whisper Core Library (Natural Language & Code Space)"]
        WhisperAPI["whisper_context<br/>include/whisper.h"]
        WhisperImpl["whisper_full() / whisper_encode()<br/>src/whisper.cpp"]
        ParakeetImpl["parakeet_context<br/>src/parakeet.cpp"]
    end
    
    subgraph GGMLBase["GGML Foundation Engine"]
        GGMLCore["ggml_cgraph<br/>ggml/src/ggml.c"]
        GGMLBackend["ggml_backend_t<br/>ggml/src/ggml-backend.cpp"]
    end
    
    subgraph HardwareBackends["Hardware Acceleration Layer"]
        CPUBackend["ggml-cpu<br/>ggml/src/ggml-cpu.c"]
        CUDABackend["ggml-cuda<br/>ggml/src/ggml-cuda.cu"]
        MetalBackend["ggml-metal<br/>ggml/src/ggml-metal.m"]
        VulkanBackend["ggml-vulkan<br/>ggml/src/ggml-vulkan.cpp"]
    end
    
    WhisperCLI --> WhisperAPI
    WhisperServer --> WhisperAPI
    ParakeetCLI --> ParakeetImpl
    
    WhisperAPI --> WhisperImpl
    WhisperImpl --> GGMLCore
    ParakeetImpl --> GGMLCore
    
    GGMLCore --> GGMLBackend
    GGMLBackend --> CPUBackend
    GGMLBackend --> CUDABackend
    GGMLBackend --> MetalBackend
    GGMLBackend --> VulkanBackend
```

Sources: [README.md:42-48](), [include/whisper.h:80-86](), [src/whisper.cpp:1-8](), [src/parakeet.cpp:1-8]()

---

## Core API and Execution Flow

### Execution Pipeline Mapping

The diagram below bridges natural language request flows to concrete C API entry points and core execution structures defined in `include/whisper.h` and `src/whisper.cpp`.

```mermaid
sequenceDiagram
    participant User as "Natural Language / User Code"
    participant API as "C API Layer (include/whisper.h)"
    participant Core as "Core Engine (src/whisper.cpp)"
    participant Backend as "GGML Backend (ggml/src/ggml-backend.cpp)"

    User->>API: whisper_init_from_file_with_params(path, cparams)
    API->>Core: whisper_model_load()
    Core->>Backend: ggml_backend_init_by_type()
    Backend-->>Core: initialized device
    Core-->>API: struct whisper_context * ctx

    User->>API: whisper_full(ctx, wparams, pcm32, size)
    API->>Core: whisper_pcm_to_mel()
    Core->>Backend: whisper_encode() (Transformer Encoder)
    Backend-->>Core: encoder output features
    Core->>Backend: whisper_decode() (Transformer Decoder)
    Backend-->>Core: token logits & sampling
    Core-->>API: transcription complete (return 0)
    
    API-->>User: Retrieve segments via whisper_full_get_segment_text()
```

Sources: [include/whisper.h:43-79](), [src/whisper.cpp:1-10]()

---

## Pre-Built Applications and Examples

The repository includes a rich set of reference applications located under `examples/`:
- **`whisper-cli`**: Batch audio transcription utility supporting multiple output formats (`examples/cli`) [examples/CMakeLists.txt:105-105]()
- **`whisper-server`**: HTTP API server compatible with OpenAI endpoints (`examples/server`) [examples/CMakeLists.txt:107-107]()
- **`whisper-stream`**: Real-time microphone audio capture and streaming via SDL2 (`examples/stream`) [examples/CMakeLists.txt:113-113]()
- **`talk-llama`**: Conversational voice agent integrating `llama.cpp` for text generation and speech synthesis (`examples/talk-llama`) [examples/talk-llama/CMakeLists.txt:29-35]()
- **`parakeet-cli`**: Command-line tool for Parakeet TDT ASR inference (`examples/parakeet-cli`) [examples/CMakeLists.txt:110-110]()

Sources: [examples/CMakeLists.txt:104-123](), [examples/talk-llama/CMakeLists.txt:29-35]()

---

## Build System and Deployment

The project uses CMake as its primary build configuration framework (`CMakeLists.txt`), supporting modular backend flags and transition helpers [CMakeLists.txt:1-150](). For details on compilation, containerization, and platform-specific deployments, refer to [Building and Deployment](#4).

Sources: [CMakeLists.txt:1-150](), [README.md:35-46]()

---

