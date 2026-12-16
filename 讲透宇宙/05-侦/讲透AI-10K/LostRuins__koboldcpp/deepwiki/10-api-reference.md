<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 10 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embd_res/kcpp_sdui.embd](embd_res/kcpp_sdui.embd)
- [embd_res/klite.embd](embd_res/klite.embd)
- [expose.cpp](expose.cpp)
- [expose.h](expose.h)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [koboldcpp.py](koboldcpp.py)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)

</details>





This document provides a comprehensive overview of the programming interfaces available in KoboldCpp. It serves as a technical entry point for developers looking to integrate KoboldCpp into their own applications. KoboldCpp provides three primary API layers: an HTTP REST API (supporting OpenAI, Ollama, and native formats), a Python `ctypes` interface, and a native C++ library interface.

For deep dives into specific implementations, refer to the following child pages:
- [Python API (ctypes Interface)](#10.1)
- [C++ API (expose.h Interface)](#10.2)
- [HTTP REST API Reference](#10.3)
- [Llama.cpp Core API](#10.4)

## API Architecture Overview

KoboldCpp's API system is a multi-layered architecture where high-level HTTP endpoints and Python bindings converge on a unified C++ adapter layer. This layer abstracts the underlying inference engines (llama.cpp, stable-diffusion.cpp, whisper.cpp, etc.).

**API Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        REQ["Generation Request"]
        MODEL["Model File"]
        VOICE["Voice Synthesis"]
        IMAGE_GEN["Image Generation"]
    end

    subgraph "Code Entity Space"
        HTTP_ROUTE["koboldcpp.py: HTTP Server Routes"]
        PY_STRUCT_GEN["koboldcpp.py: generation_inputs"]
        PY_STRUCT_SD["koboldcpp.py: sd_generation_inputs"]
        CPP_STRUCT_GEN["expose.h: generation_inputs"]
        CPP_STRUCT_SD["expose.h: sd_generation_inputs"]
        ADAPTER_GPT["gpttype_adapter.cpp: gpttype_generate()"]
        ADAPTER_SD["sdtype_adapter.cpp: sdtype_generate()"]
        CORE_LLAMA["llama.cpp: llama_decode()"]
        CORE_SD["stable-diffusion.h: sd_generate_image()"]
    end

    REQ --> HTTP_ROUTE
    HTTP_ROUTE --> PY_STRUCT_GEN
    HTTP_ROUTE --> PY_STRUCT_SD
    PY_STRUCT_GEN --> CPP_STRUCT_GEN
    PY_STRUCT_SD --> CPP_STRUCT_SD
    CPP_STRUCT_GEN --> ADAPTER_GPT
    CPP_STRUCT_SD --> ADAPTER_SD
    ADAPTER_GPT --> CORE_LLAMA
    ADAPTER_SD --> CORE_SD
    MODEL --> REQ
    VOICE --> ADAPTER_GPT
    IMAGE_GEN --> ADAPTER_SD
```
Sources: [koboldcpp.py:200-250](), [expose.h:89-147](), [gpttype_adapter.cpp:1-47](), [otherarch/sdcpp/sdtype_adapter.cpp:1-20]()

## HTTP REST API

The HTTP server is implemented using `cpp-httplib` and is orchestrated in `koboldcpp.py`. It provides high-level compatibility with major AI ecosystems.

*   **KoboldAI Native:** Legacy and enhanced endpoints for text generation.
*   **OpenAI Compatible:** Supports `/v1/chat/completions`, `/v1/completions`, and `/v1/embeddings`.
*   **Ollama/Anthropic:** Partial compatibility for specific integration tools.
*   **Multi-Modal:** Endpoints for Stable Diffusion (`/sdapi/v1/txt2img`), Whisper transcription, and TTS synthesis.

For details, see [HTTP REST API Reference](#10.3).
Sources: [koboldcpp.py:4000-4500]()

## Python API (ctypes Interface)

The Python orchestration layer in `koboldcpp.py` uses `ctypes` to load the compiled C++ shared library (e.g., `koboldcpp_cuda.dll` or `koboldcpp_vulkan.so`). This allows Python to pass complex data structures directly to the C++ inference engine without the overhead of HTTP.

**Key Components:**
*   **`load_model_inputs`**: A structure defining model paths, hardware offloading (`gpulayers`), and context settings. [expose.h:32-88]()
*   **`generation_inputs`**: Contains sampling parameters like `temperature`, `top_p`, and `grammar`. [expose.h:89-147]()
*   **`init_library()`**: The logic that detects system capabilities and loads the optimal backend binary. [koboldcpp.py:482-540]()

For details, see [Python API (ctypes Interface)](#10.1).
Sources: [koboldcpp.py:200-300](), [expose.h:1-155]()

## C++ API (expose.h Interface)

The `expose.h` file defines the Foreign Function Interface (FFI) boundary. Functions exported here are marked `extern "C"` to ensure stable calling conventions across different compilers and languages. The `expose.cpp` file acts as a dispatcher, routing calls to the appropriate model adapter (e.g., `gpttype_adapter.cpp`, `sdtype_adapter.cpp`).

**C++ Interface Diagram**
```mermaid
graph LR
    subgraph "expose.h / expose.cpp"
        L_MOD["load_model(load_model_inputs)"]
        GEN["generate(generation_inputs)"]
        SD_L_MOD["sdtype_load_model(sd_load_model_inputs)"]
        SD_GEN["sdtype_generate(sd_generation_inputs)"]
        W_L_MOD["whispertype_load_model(whisper_load_model_inputs)"]
        W_GEN["whispertype_generate(whisper_generation_inputs)"]
        TTS_L_MOD["ttstype_load_model(tts_load_model_inputs)"]
        TTS_GEN["ttstype_generate(tts_generation_inputs)"]
        EMB_L_MOD["embeddingstype_load_model(embeddings_load_model_inputs)"]
        EMB_GEN["embeddingstype_generate(embeddings_generation_inputs)"]
    end

    subgraph "Adapters"
        TEXT_A["gpttype_adapter.cpp"]
        IMG_A["sdtype_adapter.cpp"]
        AUD_A["whisper_adapter.cpp"]
        TTS_A["tts_adapter.cpp"]
        EMB_A["embeddings_adapter.cpp"]
    end

    L_MOD --> TEXT_A
    GEN --> TEXT_A
    SD_L_MOD --> IMG_A
    SD_GEN --> IMG_A
    W_L_MOD --> AUD_A
    W_GEN --> AUD_A
    TTS_L_MOD --> TTS_A
    TTS_GEN --> TTS_A
    EMB_L_MOD --> EMB_A
    EMB_GEN --> EMB_A
```
Sources: [expose.h:290-310](), [expose.cpp:32-157](), [gpttype_adapter.cpp:106-120](), [otherarch/sdcpp/sdtype_adapter.cpp:1-20]()

**Primary Structures:**
*   `load_model_inputs`: Used for loading the main text generation model. [expose.h:32-95]()
*   `generation_inputs`: Parameters for text generation. [expose.h:96-154]()
*   `sd_load_model_inputs`: Configures Stable Diffusion model loading. [expose.h:189-207]()
*   `sd_generation_inputs`: Parameters for Stable Diffusion image generation. [expose.h:209-229]()
*   `whisper_load_model_inputs`: Configures Whisper model loading. [expose.h:231-231]()
*   `whisper_generation_inputs`: Configures audio transcription settings. [expose.h:232-248]()
*   `tts_load_model_inputs`: Configures TTS model loading. [expose.h:250-250]()
*   `tts_generation_inputs`: Parameters for Text-to-Speech synthesis. [expose.h:251-266]()
*   `embeddings_load_model_inputs`: Configures embeddings model loading. [expose.h:268-268]()
*   `embeddings_generation_inputs`: Parameters for generating text embeddings. [expose.h:269-276]()

For details, see [C++ API (expose.h Interface)](#10.2).

## Llama.cpp Core API

At the lowest level, KoboldCpp wraps the `llama.cpp` library. This provides fine-grained control over the GGUF model tensors and the computation graph. The `gpttype_adapter.cpp` file is the primary interface between KoboldCpp's C++ layer and the `llama.cpp` core.

**Core Entities:**
*   **`llama_model`**: The loaded weights and metadata. [gpttype_adapter.cpp:124]()
*   **`llama_context`**: The stateful memory containing the KV cache for a specific session. [gpttype_adapter.cpp:124]()
*   **`llama_batch`**: The structure used to submit multiple tokens for processing in a single pass. [gpttype_adapter.cpp:93]()

For details, see [Llama.cpp Core API](#10.4).
Sources: [gpttype_adapter.cpp:122-124]()

---

