<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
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





**KoboldCpp** is an easy-to-use AI inference system built as an extension of [llama.cpp](https://github.com/ggml-org/llama.cpp). It adds Python orchestration, multi-modal capabilities, and extensive API compatibility while maintaining llama.cpp's core performance and hardware acceleration. The system is distributed as a single self-contained executable that requires no installation.

## Key Features

- **Multi-Modal AI**: Text generation (GGUF/GGML models), image generation (Stable Diffusion), video generation (WAN 2.2), speech-to-text (Whisper), text-to-speech (multiple engines like Kokoro and OuteTTS), music generation (Ace Step 1.5), and text embeddings [README.md:15-24]().
- **Extensive API Compatibility**: Implements KoboldAI, OpenAI, Ollama, A1111/Forge, and ComfyUI API protocols for seamless integration with existing tools [README.md:28]().
- **Hardware Flexibility**: CPU-only operation or GPU acceleration via CUDA, Vulkan, Metal, or HIP/ROCm [README.md:29-30]().
- **Backward Compatibility**: Supports all legacy GGML model formats (GGJT, GPTJ, GPT-2, NeoX, MPT, RWKV v2/v3) alongside modern GGUF [model_adapter.h:17-52](), [README.md:19]() 
- **Bundled Web UI**: KoboldAI Lite UI included with persistent stories, editing tools, character cards, multiple themes, and classic llama.cpp WebUI [README.md:27]().
- **Single Executable**: PyInstaller-bundled distribution with no external dependencies [koboldcpp.py:4-9]().

This overview introduces KoboldCpp’s design and architecture. For detailed technical instructions or usage, refer to the respective child wiki pages listed in the sidebar.

**Sources**: [README.md:1-30](), [koboldcpp.py:4-9]()

## System Architecture

KoboldCpp builds upon the llama.cpp foundation by layering Python orchestration and rich multi-modal adapter support above the performant C++ inference engines and GGML backends.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI (koboldcpp.py)"]
        WebUI["KoboldAI Lite Web UI (Browser)"]
        APIClients["API Clients<br/>(SillyTavern, etc.)"]
    end

    subgraph "Python Orchestration (koboldcpp.py)"
        HTTPServer["HTTP Server (port 5001)"]
        PyOrchestrator["Orchestration, API Routing"]
        CTYPESBridge["ctypes FFI Bridge to C++"]
    end

    subgraph "C++ Backend (.dll/.so libs)"
        ExposeAPI["expose.cpp<br/>C API Dispatcher"]
        subgraph "Adapters"
            GPTAdapter["gpttype_adapter.cpp<br/>Text Generation"]
            SDAdapter["sdtype_adapter.cpp<br/>Image Generation"]
            TTSAdapter["tts_adapter.cpp<br/>Text-to-Speech"]
            WhisperAdapter["whispertype_adapter.cpp<br/>Speech Recognition"]
            EmbedAdapter["embeddings_adapter.cpp<br/>Text Embeddings"]
            MusicAdapter["music_adapter.cpp<br/>Music Generation"]
        end
    end

    subgraph "Inference Engines"
        LLAMA["llama.cpp<br/>Text LLM Inference"]
        SDCPP["stable-diffusion.cpp"]
        WhisperCPP["whisper.cpp"]
        TTSCPP["tts.cpp"]
        AceStep["Ace Step Music Engine"]
    end

    subgraph "GGML Backend"
        GGML["ggml Core<br/>Tensor Operations"]
        subgraph "Hardware Backends"
            CPU["CPU (AVX2/AVX512/NEON)"]
            CUDA["CUDA (NVIDIA GPUs)"]
            Vulkan["Vulkan (Cross-platform GPU)"]
            Metal["Metal (Apple Silicon)"]
            HIP["HIP (AMD GPUs)"]
        end
    end

    CLI --> PyOrchestrator
    WebUI --> HTTPServer
    APIClients --> HTTPServer

    HTTPServer --> PyOrchestrator
    PyOrchestrator --> CTYPESBridge

    CTYPESBridge --> ExposeAPI

    ExposeAPI -->|dispatch| GPTAdapter
    ExposeAPI --> SDAdapter
    ExposeAPI --> TTSAdapter
    ExposeAPI --> WhisperAdapter
    ExposeAPI --> EmbedAdapter
    ExposeAPI --> MusicAdapter

    GPTAdapter --> LLAMA
    SDAdapter --> SDCPP
    WhisperAdapter --> WhisperCPP
    TTSAdapter --> TTSCPP
    MusicAdapter --> AceStep
    EmbedAdapter --> LLAMA

    LLAMA --> GGML
    SDCPP --> GGML
    WhisperCPP --> GGML
    TTSCPP --> GGML
    AceStep --> GGML

    GGML --> CPU
    GGML --> CUDA
    GGML --> Vulkan
    GGML --> Metal
    GGML --> HIP
```

This architecture clarifies the flow from user inputs at the CLI, Web UI, or API clients through the Python orchestration layer, down into the C++ adapters and inference engines, finally executing optimized tensor computations on various hardware backends.

**Sources**: [koboldcpp.py:1-200](), [expose.cpp:1-100](), [gpttype_adapter.cpp:1-80](), [model_adapter.h:14-105]()

### Layer Responsibilities Summary

| Layer                     | Main Components                             | Role                                                              |
|---------------------------|--------------------------------------------|-------------------------------------------------------------------|
| **User Interfaces**        | CLI (`koboldcpp.py` args), Web UI, API     | Accept user input via command line, web browser UI, or API calls. |
| **Python Orchestration**   | `koboldcpp.py` HTTP server, CLI parser, FFI bridge | Parses user input, routes requests, manages server, loads libs via ctypes. |
| **C++ API Surface**        | `expose.cpp`, `expose.h`                    | Exposes C ABI functions (`load_model()`, `generate()` etc.) callable via ctypes. |
| **Adapter Layer**          | `gpttype_adapter.cpp`, `sdtype_adapter.cpp`, `tts_adapter.cpp`, etc. | Implements modality-specific logic wrapping inference engines.    |
| **Inference Engines**      | `llama.cpp` core, `stable-diffusion.cpp`, `whisper.cpp`, TTS, AceStep | Runs model inference leveraging GGML tensor primitives.           |
| **GGML Backend**           | `ggml` core + hardware backends (CPU/CUDA/Vulkan/Metal/HIP) | Low-level tensor computations optimized per hardware platform.   |

**Sources**: [koboldcpp.py:1-100](), [expose.cpp:1-50](), [expose.h:1-100](), [gpttype_adapter.cpp:1-80](), [model_adapter.cpp:1-80]()

## Core Components

### Python Orchestrator Layer

Core orchestration is implemented in `koboldcpp.py`. This includes:

- CLI argument parsing with `argparse`.
- Embedded HTTP server listening on port 5001 for Web UI and API.
- Dynamic loading of C++ backend shared libraries using Python `ctypes`.
- Backend library selection based on flags (`--usecuda`, `--usevulkan`, `--noavx2`, `--failsafe`, etc.).
- Maintains global state, user sessions, multi-user limits, and manages model hot-swapping.
- Provides embedded resources for web UIs and documents like `klite.embd` (KoboldAI Lite WebUI).

#### Backend Library Selection Flow in Python

```mermaid
graph TB
    Start["Startup: koboldcpp.py"] --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> InitLibrary["init_library()"]

    subgraph LibrarySelection
        CheckNoAVX2["Check --noavx2 or --failsafe flags"]
        CheckCUDA["Check --usecuda flag"]
        CheckVulkan["Check --usevulkan flag"]
        PickFile["pick_existant_file() helper"]
        LibDefault["koboldcpp_default.so/dll"]
        LibNoAVX2["koboldcpp_noavx2.so/dll"]
        LibFailsafe["koboldcpp_failsafe.so/dll"]
        LibCublas["koboldcpp_cublas.so/dll"]
        LibVulkan["koboldcpp_vulkan.so/dll"]
        LibHipblas["koboldcpp_hipblas.so/dll"]
    end

    InitLibrary --> CheckNoAVX2
    CheckNoAVX2 -->|True| LibNoAVX2
    CheckNoAVX2 -->|False| CheckCUDA
    CheckCUDA -->|True| LibCublas
    CheckCUDA -->|False| CheckVulkan
    CheckVulkan -->|True| LibVulkan
    CheckVulkan -->|False| LibDefault

    LibNoAVX2 --> LoadLib["Load with ctypes.CDLL()"]
    LibFailsafe --> LoadLib
    LibDefault --> LoadLib
    LibCublas --> LoadLib
    LibVulkan --> LoadLib
    LibHipblas --> LoadLib
    LoadLib --> SetFunctionTypes["Set argtypes/restypes"]
    SetFunctionTypes --> Ready["Library Handle Ready for Calls"]
```

This logic ensures the optimal shared library is loaded matching user preference and hardware capabilities.

#### Python ctypes Structs

`koboldcpp.py` defines ctypes data structures matching the C structs in `expose.h` to facilitate communication:

| Structure Name        | Role                                        | Code Reference           |
|-----------------------|---------------------------------------------|--------------------------|
| `load_model_inputs`    | Model loading options and parameters         | [expose.h:33-95]()       |
| `generation_inputs`    | Generation prompt, sampling, constraints     | [expose.h:96-154]()      |
| `generation_outputs`   | Outputs from generation (text, tokens info) | [expose.h:155-161]()     |
| `sd_load_model_inputs` | Stable Diffusion model loading params        | [expose.h:188-207]()     |
| `sd_generation_inputs` | SD image generation parameters               | [expose.h:208-243]()     |

**Sources**: [koboldcpp.py:11-145](), [expose.h:1-243]()

### C++ API Surface (`expose.cpp`)

The `expose.cpp` file exports C-compatible functions (extern "C") which serve as the FFI bridge between Python and the C++ backend. Its main responsibilities:

- Detects model file format using `check_file_format()`.
- Dispatches model loading and generation calls to the appropriate adapter (GPT, SD, Whisper, TTS, Embeddings).
- Handles backward compatibility by trying alternate legacy formats if an initial load fails.
- Maintains static state for generation metadata and error reporting.

Example function dispatch flow:

```mermaid
graph TB
    load_model["load_model() call<br/>expose.cpp:30-150"]
    check_fmt["check_file_format()<br/>model_adapter.cpp"]
    FileFormatEnum["FileFormat enum<br/>model_adapter.h"]

    AdapterGPT["gpttype_load_model()"]
    AdapterSD["sdtype_load_model()"]
    AdapterWhisper["whispertype_load_model()"]
    AdapterTTS["ttstype_load_model()"]

    load_model --> check_fmt
    check_fmt --> FileFormatEnum

    FileFormatEnum -->|Text LLM| AdapterGPT
    FileFormatEnum -->|Image Generation| AdapterSD
    FileFormatEnum -->|Speech Recognition| AdapterWhisper
    FileFormatEnum -->|Text-to-Speech| AdapterTTS
```

**Sources**: [expose.cpp:20-160](), [model_adapter.cpp:120-250](), [model_adapter.h:15-60]()

### Model Format Detection and Adapter Routing

KoboldCpp employs heuristics to identify the model file format and route loading/generation to the correct adapter:

- Reads magic bytes ("ggml" = `0x67676d6c`, "GGUF" = `0x46554747`).
- Uses additional metadata like vocabulary size to distinguish subtypes.
- Supports legacy formats including GPT-J, GPT-2, NeoX, MPT, RWKV versions.
- Modern models use the GGUF container format for extensibility.

```mermaid
graph TB
    load_model_call["load_model() called<br/>expose.cpp"]
    check_format["check_file_format()<br/>model_adapter.cpp"]
    magic_bytes["Read Magic Bytes<br/>'ggml'(0x67676d6c) or 'GGUF'(0x46554747)"]
    vocab_size["Read Vocab Size"]
    
    FileFormatEnum["FileFormat Enum<br/>model_adapter.h"]
    GPT_J["GPT-J (Legacy)"]
    GPT_2["GPT-2 (Legacy)"]
    GGUF["GGUF (Modern)"]
    GGJT["GGJT (Legacy llama)"]
    
    load_model_call --> check_format
    check_format --> magic_bytes
    magic_bytes -->|GGUF| GGUF
    magic_bytes -->|ggml| vocab_size
    vocab_size -->|50400| GPT_J
    vocab_size -->|50257| GPT_2
    vocab_size -->|others| GGJT
    GGUF --> gpttype_adapter
    GPT_J --> gpttype_adapter
    GPT_2 --> gpttype_adapter
    GGJT --> gpttype_adapter
```

This robust format detection supports a wide range of model architectures and historical artifacts.

**Sources**: [model_adapter.cpp:130-250](), [model_adapter.h:17-52](), [expose.cpp:25-145]()

## Multi-Modal Processing Architecture

KoboldCpp seamlessly integrates multiple modalities (vision, audio, speech, embeddings) into the LLM generation pipeline through coordinated adapters and media token injection.

### Multi-Modal Data Flow

```mermaid
graph TB
    subgraph Inputs["Input Sources"]
        TextPrompt["Text Prompt Input"]
        ImageInput["Image Input (file/base64)"]
        AudioInput["Audio Input (file/base64)"]
    end

    subgraph Preprocessing["Preprocessing (gpttype_adapter.cpp)"]
        ClipVision["Vision CLIP Context<br/>(clp_ctx_v)"]
        ClipAudio["Audio CLIP Context<br/>(clp_ctx_a)"]
        MediaTokens["Media Tokens<br/>(MEDIA_TOKEN_IDENTIFIER_A/B)"]
        MediaObjects["media_objects vector<br/>Image/Audio Data Storage"]
        MmProjModel["LLaVA projector<br/>(mmproj_filename)"]
    end

    subgraph LLM["LLM Inference (llama.cpp)"]
        LlamaContext["llama_context (gpttype_adapter.cpp)"]
        TokenGen["Token Generation"]
    end

    TextPrompt --> LlamaContext
    ImageInput --> ClipVision
    AudioInput --> ClipAudio

    ClipVision --> MediaTokens
    ClipAudio --> MediaTokens
    MediaTokens --> LlamaContext

    MediaObjects --> MediaTokens
    LlamaContext --> TokenGen
```

**Multi-Modal Components**

| Component               | Purpose                           | Code Location                   |
|-------------------------|---------------------------------|--------------------------------|
| `clp_ctx_v`             | Vision encoder context (CLIP)    | [gpttype_adapter.cpp:110-115]()|
| `clp_ctx_a`             | Audio encoder context (CLIP)     | [gpttype_adapter.cpp:112-115]()|
| `media_objects`         | Stores images/sound objects      | [gpttype_adapter.cpp:133-140]()|
| `MEDIA_TOKEN_IDENTIFIER_A/B` | Special tokens for media placeholders | [gpttype_adapter.cpp:70-72]()  |
| `mmproj_filename`       | LLaVA projection model filename  | [gpttype_adapter.cpp:61-65]()  |

This integration enables models to consume image and audio embeddings as tokens during generation, extending GPT-style LLMs to multi-modal AI.

**Sources**: [gpttype_adapter.cpp:50-140](), [expose.h:45-50]()

## Hardware Acceleration Backends

KoboldCpp supports multiple hardware acceleration backends abstracted by GGML’s runtime:

| Backend           | Library Name           | Build Flag / Notes            |
|-------------------|------------------------|------------------------------|
| CPU Default       | `koboldcpp_default`    | Default AVX2/AVX512/NEON     |
| CPU NoAVX2        | `koboldcpp_noavx2`     | `LLAMA_NOAVX2` flag          |
| CPU Failsafe      | `koboldcpp_failsafe`   | `USE_FAILSAFE` flag          |
| CUDA (NVIDIA)     | `koboldcpp_cublas`     | `LLAMA_CUBLAS=1` in build    |
| Vulkan (cross-platform GPU) | `koboldcpp_vulkan`   | `GGML_USE_VULKAN` flag       |
| HIP/ROCm (AMD)    | `koboldcpp_hipblas`    | `GGML_USE_HIP`               |
| Metal (Apple)     | `ggml-metal`            | Uses Apple’s Metal API       |

Python chooses the appropriate shared library at startup based on user flags and detected hardware.

**Sources**: [Makefile:6-110](), [koboldcpp.py:10-90](), [gpttype_adapter.cpp:48-50]()

## Build System Overview

KoboldCpp uses a modular multi-target build system defined primarily in a Makefile (for general builds) and CMake (for CUDA/Windows):

```mermaid
graph LR
    makefile["Makefile: primary build system"]
    cmake["CMakeLists.txt (CUDA builds, Windows Visual Studio)"]

    src_ggml["ggml src (C)"]
    src_cpp["src (C++)"]
    src_cuda["ggml/src/ggml-cuda (*.cu)"]

    makefile --> default["Build default libs: koboldcpp_default, failsafe, noavx2, vulkan variants"]
    makefile --> tools["Build tools: quantize, whispermain, ttsmain, etc."]
    cmake --> cuda_build["CUDA backend (koboldcpp_cublas)"]

    src_ggml --> makefile
    src_cpp --> makefile
    src_cuda --> cmake
```

Key points:

- The default Makefile target builds all CPU and GPU variants for cross-platform support [Makefile:6-20]().
- CUDA backend is built only with CMake on Windows [CMakeLists.txt:1-60]().
- Specialized build flags enable hardware-specific optimizations and instruction sets [Makefile:170-180]().

**Sources**: [Makefile:1-110](), [CMakeLists.txt:1-60](), [README.md:80-90]()

---

## Installation and Setup

For detailed instructions on downloading pre-compiled binaries, selecting build targets (CPU, CUDA, Vulkan, Metal), building from source, and configuring KoboldCpp, see [Installation and Setup](#1.1).

## Quick Start Guide

For a rapid introduction to running KoboldCpp—loading a model, starting the server, and making the first requests via UI and API—see [Quick Start Guide](#1.2).

---

This page provides an architectural introduction that connects the natural language space of users with the underlying technical code entities operating within KoboldCpp. For further technical details, each subsystem and component is documented in the linked child pages.

**Sources**:  
[koboldcpp.py:1-150](), [expose.cpp:20-160](), [gpttype_adapter.cpp:1-140](), [model_adapter.h:17-100](),  
[model_adapter.cpp:120-250](), [Makefile:6-110](), [CMakeLists.txt:1-60](), [README.md:1-30]()

---

