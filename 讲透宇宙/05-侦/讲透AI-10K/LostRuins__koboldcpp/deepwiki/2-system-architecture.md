<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embd_res/kcpp_sdui.embd](embd_res/kcpp_sdui.embd)
- [embd_res/klite.embd](embd_res/klite.embd)
- [expose.cpp](expose.cpp)
- [expose.h](expose.h)
- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml.c](ggml/src/ggml.c)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [koboldcpp.py](koboldcpp.py)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)

</details>



This document provides a comprehensive overview of KoboldCpp's layered architecture, covering the interaction between Python orchestration, C++ adapters, the llama.cpp inference engine, the GGML tensor library, and hardware backends. The structure facilitates modular development, multi-modal support, and efficient execution on diverse hardware devices.

## Architecture Overview

KoboldCpp is organized as a multi-layer system where each layer abstracts specific responsibilities and communicates through clearly defined APIs. This design allows flexible backend selection, multiple model format support, and integration of various modalities like text, image, speech, and embeddings.

**System Architecture Stack with Code Entity References**

```mermaid
graph TB
    subgraph Layer1["Layer 1: User Interface"]
        CLI["koboldcpp.py main()<br/>CLI argument parsing"]
        WEBUI["embedded UI (klite.embd)<br/>served by Python HTTP Server"]
        HTTPAPI["Python HTTP Server Handlers<br/>API routing"]
    end

    subgraph Layer2["Layer 2: Python Orchestration (koboldcpp.py)"]
        PYCORE["init_library() and main()"]
        HANDLE["handle = ctypes.CDLL(lib) instance"]
        CTYPES["load_model_inputs <br/>generation_inputs ctypes structs"]
        AGENT["kcpp_agent.py (agents and tools)"]
    end

    subgraph Layer3["Layer 3: C++ API and Adapters (expose.cpp)"]
        EXPOSE["extern \"C\" functions<br/>load_model(), generate()"]
        DISPATCH["Model format dispatch & routing<br/>model_adapter.cpp"]
        GPTADAPTER["gpttype_adapter.cpp:<br/>llama ctx state, generation"]
        SDADAPTER["sdtype_adapter.cpp:<br/>Stable Diffusion integration"]
        WHISPERADAPTER["whisper_adapter.cpp:<br/>speech recognition"]
        TTSADAPTER["tts_adapter.cpp:<br/>text-to-speech"]
        EMBADAPTER["embeddings_adapter.cpp:<br/>embedding generation"]
    end

    subgraph Layer4["Layer 4: Inference Engines"]
        LLAMA4["llama.cpp contexts:<br/>llama_ctx_v4 (llama_context)"]
        LLAMA3["llama_ctx_v3 (legacy GGJT_3)"]
        LLAMA2["llama_ctx_v2 (legacy GGML)"]
        SDCTX["sd_ctx (stable-diffusion-cpp)"]
        WHISPERCTX["whisper_ctx (whisper.cpp)"]
        TTSCTX["tts_model (Qwen3TTS, etc.)"]
    end

    subgraph Layer5["Layer 5: GGML Tensor Library"]
        GGMLCORE["ggml_context,<br/>ggml_cgraph computation graph"]
        GGMLBACKEND["ggml_backend_t interface<br/>hw-specific execution"]
    end

    subgraph Layer6["Layer 6: Hardware Backends"]
        CPU["ggml_backend_cpu_init()<br/>ggml-cpu.c"]
        CUDA["ggml_backend_cuda_init()<br/>ggml-cuda.cu"]
        METAL["ggml_backend_metal_init()<br/>ggml-metal.m"]
        VULKAN["ggml_backend_vk_init()<br/>ggml-vulkan.cpp"]
        HIP["ggml_backend_hip_init()<br/>ggml-hip.cpp"]
    end

    CLI --> PYCORE
    WEBUI --> HTTPAPI
    HTTPAPI --> PYCORE
    PYCORE --> HANDLE
    HANDLE --> CTYPES
    HANDLE --> AGENT
    CTYPES --> EXPOSE
    EXPOSE --> DISPATCH
    DISPATCH --> GPTADAPTER
    DISPATCH --> SDADAPTER
    DISPATCH --> WHISPERADAPTER
    DISPATCH --> TTSADAPTER
    DISPATCH --> EMBADAPTER
    GPTADAPTER --> LLAMA4
    GPTADAPTER --> LLAMA3
    GPTADAPTER --> LLAMA2
    SDADAPTER --> SDCTX
    WHISPERADAPTER --> WHISPERCTX
    TTSADAPTER --> TTSCTX
    LLAMA4 --> GGMLCORE
    LLAMA3 --> GGMLCORE
    LLAMA2 --> GGMLCORE
    SDCTX --> GGMLCORE
    WHISPERCTX --> GGMLCORE
    TTSCTX --> GGMLCORE
    GGMLCORE --> GGMLBACKEND
    GGMLBACKEND --> CPU
    GGMLBACKEND --> CUDA
    GGMLBACKEND --> METAL
    GGMLBACKEND --> VULKAN
    GGMLBACKEND --> HIP
```

Sources: [koboldcpp.py:700-837](), [expose.cpp:20-152](), [gpttype_adapter.cpp:1-130](), [otherarch/sdcpp/sdtype_adapter.cpp:1-230](), [expose.h:1-110](), [ggml/src/ggml.c:1-230]()

---

## User Interface Layer

At the top, KoboldCpp exposes three main user-facing interfaces:

- **Command Line Interface (CLI)**: Users can start KoboldCpp with various command-line arguments parsed in `koboldcpp.py`’s `main()` function. This configures model paths, backends, server settings, etc.

- **Web UI**: The embedded KoboldAI Lite UI (`klite.embd`) is served by the Python HTTP server implemented in `koboldcpp.py`. This static HTML resource requires no external dependencies and allows interactive chat, prompt editing, and story persistence.

- **HTTP API**: The Python orchestration layer provides REST endpoints compatible with OpenAI, Ollama, A1111, and other APIs for programmatic request handling.

The embedded UI assets are compressed and included as raw resources within the Python layer ([embd_res/klite.embd:1-12]()).

Sources: [koboldcpp.py:120-139](), [embd_res/klite.embd:1-12]()

---

## Python Orchestration Layer

The Python layer, centralized in `koboldcpp.py`, orchestrates process lifecycle, model loading, request routing, and backend abstraction. It primarily handles:

- **Library Backend Loading**: At startup, based on CLI flags (`--usecuda`, `--usevulkan`, `--noavx2`), `init_library()` dynamically selects and loads the appropriate compiled shared library (e.g., `koboldcpp_default.so`, `koboldcpp_vulkan.so`) using `ctypes.CDLL()` ([koboldcpp.py:700-837]()).

- **ctypes Bridge**: Defines Python classes mirroring C structs from `expose.h` such as `load_model_inputs`, `generation_inputs`, and others, enabling structured, zero-copy communication with the C++ runtime ([koboldcpp.py:200-216](), [expose.h:32-153]()).

- **API Server**: Runs HTTP server threads for web UI and API request handling, dispatching JSON requests through the ctypes-bound C++ functions.

- **Agent and Tool Integrations**: Utilizes `kcpp_agent.py` to implement higher-level orchestration for multi-model, multi-modal interaction and tool calling (e.g., vision, TTS, Whisper).

Sources: [koboldcpp.py:700-837](), [expose.h:20-94]()

---

## C++ Core and Model Adapters

The C++ layer serves as the execution backbone exposed to Python through a stable C ABI interface defined in `expose.h` and implemented in `expose.cpp`.

- **C API Surface (`expose.cpp`)**: Implements extern "C" functions (`load_model()`, `generate()`) that dispatch calls to the appropriate model adapter based on file format detection ([expose.cpp:20-152]()).

- **Model Format Dispatcher (`model_adapter.cpp`)**: Provides file format detection via `check_file_format()` supporting extensive legacy and current formats (GGML, GGUF, GPT-J, GPT-2, NeoX, MPT, RWKV) with retry mechanisms for compatibility ([model_adapter.cpp:100-190](), [model_adapter.h:15-60]()).

- **Adapters**: Dedicated adapters encapsulate different model types and modalities:

  - `gpttype_adapter.cpp`: Manages transformer text models, maintaining multiple llama contexts (`llama_ctx_v4`, `llama_ctx_v3`, etc.) for backward compatibility and advanced features including speculative decoding ([gpttype_adapter.cpp:106-130]()).

  - `sdtype_adapter.cpp`: Handles Stable Diffusion image generation models, interfacing with the stable-diffusion-cpp core and extensions ([otherarch/sdcpp/sdtype_adapter.cpp:1-230]()).

  - Additional adapters manage Whisper speech recognition, TTS synthesis, embeddings, and music models.

This layered dispatch pattern cleanly isolates model specifics, enabling easy extensibility.

Sources: [expose.cpp:20-152](), [model_adapter.cpp:100-190](), [gpttype_adapter.cpp:80-130](), [otherarch/sdcpp/sdtype_adapter.cpp:10-230]()

---

## Llama.cpp Inference Engine

At the heart of the text generation pipeline lies llama.cpp, which KoboldCpp packages with both modern and legacy variants:

- **llama_model**: Represents loaded model weights and parameters.

- **llama_context**: Holds inference state, including token caches and internal buffers.

- **llama_batch**: Enables batched token processing for improved throughput.

KoboldCpp supports multiple versions of llama contexts (`llama_ctx_v2`, `llama_ctx_v3`, `llama_ctx_v4`), ensuring compatibility and advanced feature support through `gpttype_adapter.cpp` ([gpttype_adapter.cpp:100-130]()).

The inference engine executes transformer passes including graph building, RoPE application, and token decoding.

Sources: [gpttype_adapter.cpp:106-130]()

---

## GGML Tensor Library

GGML powers the tensor and computation graph operations that underpin all inference engines:

- **ggml_context**: A memory and tensor allocation manager.

- **ggml_cgraph**: Represents model computations as operator graphs for efficient execution.

- **ggml_backend_t interface**: Abstracts hardware-specific implementations exposing identical APIs.

This minimalistic yet highly portable tensor library supports FP32, FP16, and various quantized types, offering speed-ups through SIMD, multi-threading, and hardware acceleration capabilities ([ggml/src/ggml.c:1-230](), [ggml/include/ggml.h:1-180]()).

Sources: [ggml/src/ggml.c:1-230](), [ggml/include/ggml.h:1-180]()

---

## Backend Registry and Selection

KoboldCpp’s modular backend system supports multiple hardware acceleration options:

- **CPU Backend**: Multi-threaded SIMD optimized implementation in `ggml-cpu.c`.

- **CUDA Backend**: NVIDIA GPU acceleration through CUDA kernels.

- **Vulkan Backend**: Cross-platform GPU support via Vulkan compute shaders.

- **Metal Backend**: Apple Silicon GPU acceleration.

- **HIP Backend**: AMD GPU acceleration via ROCm/HIP.

The library at runtime enumerates available devices and selects the optimal backend, applying environment variables when necessary (e.g., `GGML_VK_VISIBLE_DEVICES`) ([expose.cpp:40-54]()). The Python orchestration configures these dynamically before loading the shared backend library.

Sources: [expose.cpp:40-54](), [ggml/src/ggml-backend.cpp:30-80]()

---

This high-level architecture enables KoboldCpp to combine multi-modal model support with scalable hardware-accelerated execution, all accessible through a unified Python API and compatible web interfaces.

For detailed technical information, see the child pages:

- [Python Orchestration Layer](#2.1)
- [C++ Core and Model Adapters](#2.2)
- [Llama.cpp Inference Engine](#2.3)
- [GGML Tensor Library](#2.4)
- [Backend Registry and Selection](#2.5)

---

