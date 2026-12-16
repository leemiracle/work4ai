# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [colab.ipynb](colab.ipynb)
- [koboldcpp.sh](koboldcpp.sh)
- [make_pyinstaller.bat](make_pyinstaller.bat)
- [make_pyinstaller.sh](make_pyinstaller.sh)
- [make_pyinstaller_cuda.bat](make_pyinstaller_cuda.bat)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive guide to downloading, compiling, and configuring KoboldCpp. It covers various installation methods including precompiled binaries, building from source with multiple backend targets (CPU, CUDA, Vulkan, Metal, HIP), Nix package usage, and running KoboldCpp on Google Colab. The page also details how the Python orchestration layer chooses hardware backends and dynamically loads the appropriate C++ shared libraries.

---

## Overview of Installation Methods

KoboldCpp supports multiple installation and deployment methods:

| Method               | Platforms                | Complexity     | Use Case                   |
|----------------------|--------------------------|----------------|----------------------------|
| **Precompiled Binary**| Windows, Linux, macOS    | Low            | Recommended for most users  |
| **Nix Package**       | Linux, macOS             | Low            | Reproducible environments  |
| **Docker Container**  | Linux, Windows (WSL)     | Low            | Server deployments         |
| **Cloud Services**    | Colab, RunPod            | Low            | No local install needed    |
| **Source Compilation**| All platforms            | Medium-High    | Custom builds, development |

Precompiled binaries offer convenience by bundling all necessary dependencies and backend variants. Source compilation enables customization of backends and instruction sets. Nix provides repeatable builds, and cloud options allow running without local setup.

Sources: [README.md:31-62](), [README.md:81-149]()

---

## Installation Architecture and Backend Library Selection

KoboldCpp architecture splits between a Python orchestration layer and multiple dynamically loaded C++ backend shared libraries optimized for different hardware.

```mermaid
graph TB
    subgraph "User Installation Methods"
        PreBin["Precompiled Binary<br/>(koboldcpp.exe / koboldcpp-linux-x64)"]
        Docker["Docker Container<br/>(koboldai/koboldcpp)"]
        Source["Source Compilation<br/>(make / koboldcpp.sh)"]
        Cloud["Cloud Services<br/>(Colab / RunPod)"]
    end
    
    subgraph "Python Orchestration Layer [koboldcpp.py]"
        PyScript["koboldcpp.py<br/>Main control script"]
        CTYPESBridge["ctypes FFI Bridge<br/>(load C++ library)"]
    end
    
    subgraph "C++ Backend Libraries"
        DefaultLib["koboldcpp_default.so/.dll<br/>(CPU AVX2)"]
        FailsafeLib["koboldcpp_failsafe.so/.dll<br/>(CPU fallback)"]
        NoAVX2Lib["koboldcpp_noavx2.so/.dll<br/>(CPU AVX1)"]
        CUDALib["koboldcpp_cublas.so/.dll<br/>(NVIDIA CUDA GPU)"]
        VulkanLib["koboldcpp_vulkan.so/.dll<br/>(Cross-Platform GPU Vulkan)"]
        MetalLib["Metal Framework (.dylib)<br/>(Apple Silicon GPU)"]
        HIPLib["koboldcpp_hipblas.so/.dll<br/>(AMD ROCm/HIP GPU)"]
    end
    
    PreBin --> PyScript
    Docker --> PyScript
    Source --> PyScript
    Cloud --> PyScript
    
    PyScript --> CTYPESBridge
    
    CTYPESBridge -.->|Load based on CLI flags & availability| DefaultLib
    CTYPESBridge -.->|Load based on CLI flags & availability| FailsafeLib
    CTYPESBridge -.->|Load based on CLI flags & availability| NoAVX2Lib
    CTYPESBridge -.->|Load based on CLI flags & availability| CUDALib
    CTYPESBridge -.->|Load based on CLI flags & availability| VulkanLib
    CTYPESBridge -.->|Load based on CLI flags & availability| MetalLib
    CTYPESBridge -.->|Load based on CLI flags & availability| HIPLib
```

The Python script `koboldcpp.py` parses command line flags such as `--usecuda`, `--usevulkan`, `--noavx2`, and `--failsafe` to determine the intended backend. It uses the helper function `pick_existant_file()` to find available shared libraries on the filesystem and dynamically loads one via `ctypes.CDLL()`. This design enables runtime selection of hardware backend without recompilation.

Sources: [README.md:31-62](), [koboldcpp.py:684-771]()

---

## Precompiled Binary Installation

### Windows

**Steps:**

1. Download the latest Windows release executable `koboldcpp.exe` from the GitHub [releases page](https://github.com/LostRuins/koboldcpp/releases/latest).

2. Double-click `koboldcpp.exe` to launch the launcher GUI if no arguments are passed.

3. Use command-line options for automation, e.g.:

```bash
koboldcpp.exe --model "C:\Models\model.gguf" --usecuda --gpulayers 32
```

4. Connect to the server on `http://localhost:5001` after startup.

**Variants:**

- `koboldcpp.exe`: Default build with CUDA support.
- `koboldcpp-nocuda.exe`: Smaller binary without CUDA (CPU + Vulkan).
- `koboldcpp-oldpc.exe`: Legacy build for older CPUs/GPUs.

**Notes:**

- The Windows PyInstaller build bundles all dependent DLLs including CUDA runtime DLLs (`cublas64_12.dll`, `cudart64_12.dll`) ensuring plug-and-play usage.

Sources: [README.md:31-54](), [make_pyinstaller_cuda.bat:1-3]()

---

### Linux

**Steps:**

1. Download the Linux executable:

```bash
curl -fLo koboldcpp-linux-x64 https://github.com/LostRuins/koboldcpp/releases/latest/download/koboldcpp-linux-x64
chmod +x koboldcpp-linux-x64
./koboldcpp-linux-x64 --help
```

2. Use variants for CUDA and old hardware:

- `koboldcpp-linux-x64-nocuda` (CPU + Vulkan)
- `koboldcpp-linux-x64-oldpc` (legacy CPU build)

3. Launch with model loading arguments, e.g.:

```bash
./koboldcpp-linux-x64 --model /path/to/model.gguf --usecuda
```

When running, the executable loads one of multiple `.so` libraries:

1. `koboldcpp_cublas.so` for NVIDIA CUDA (preferred if CUDA enabled)
2. `koboldcpp_hipblas.so` for ROCm/HIP (AMD GPU)
3. `koboldcpp_vulkan.so` for Vulkan GPU acceleration
4. `koboldcpp_default.so` for AVX2 CPU fallback

Sources: [README.md:56-59](), [koboldcpp.py:703-722]()

---

### macOS (Apple Silicon ARM64)

**Steps:**

1. Download the ARM64 build for Apple Silicon:

```bash
curl -fLo koboldcpp-mac-arm64 https://github.com/LostRuins/koboldcpp/releases/latest/download/koboldcpp-mac-arm64
chmod +x koboldcpp-mac-arm64
./koboldcpp-mac-arm64 --model /path/to/model.gguf --gpulayers 32
```

2. If macOS security blocks the app, follow Apple’s instructions to whitelist it in **System Preferences → Privacy & Security**.

3. GPU acceleration uses the Metal backend by default on Apple Silicon hardware.

Sources: [README.md:66-69](), [Makefile:193-198]()

---

## Nix Package Installation

KoboldCpp provides a Nix package for Linux and macOS, enabling reproducible builds and easy dependency management.

**Usage:**

```bash
nix run github:LostRuins/koboldcpp
```

or install persistently:

```bash
nix-env -iA nixpkgs.koboldcpp
```

This package builds KoboldCpp with portable flags (`LLAMA_PORTABLE=1`) to ensure compatibility across CPUs of the same architecture family without requiring recompilation per machine.

Sources: [Makefile:168-187]()

---

## Cloud Service Deployment

### Google Colab

KoboldCpp offers an official Colab notebook that runs in a cloud environment with GPU acceleration.

**Key features:**

- Easy startup by pressing Play buttons in the notebook.
- Select from predefined models or provide a direct GGUF model URL.
- Automatically optimal context and layer settings per model.
- Runs inside a persistent notebook session accessible via Cloudflare URL.
- Includes a looping silent audio to prevent Colab session timeout.

**Sample inline snippet to start KoboldCpp in Colab:**

```python
# Example from colab.ipynb: select model URL, set parameters, and launch
```

Users are reminded to periodically check for captchas to maintain session access.

Sources: [colab.ipynb:19-64](), [README.md:56-59]()

---

### RunPod

RunPod is officially supported for deploying KoboldCpp in cloud GPU containers with low overhead and preset images.

More details are available on the KoboldAI website's RunPod guide.

Sources: [README.md:61]()

---

## Build System and Compiling from Source

### Prerequisites

- Compiler supporting C11 and C++17 standards (GCC, Clang, MSVC).
- Required system libraries: `pthread`, `dl` (Linux), Windows networking libraries.
- Python 3.8+ for orchestration and build scripts.
- CMake is optional but primarily used for CUDA builds on Windows Visual Studio.
  
### Build Variants and Makefile Targets

The Makefile defines multiple backend and configuration targets:

| Target                     | Description                             |
|----------------------------|---------------------------------------|
| `koboldcpp_default`        | CPU backend with AVX2 optimizations   |
| `koboldcpp_failsafe`       | CPU fallback backend (failsafe)       |
| `koboldcpp_noavx2`         | CPU backend dropping AVX2 (AVX + SSE3)|
| `koboldcpp_cublas`         | NVIDIA CUDA GPU backend                |
| `koboldcpp_hipblas`        | AMD ROCm/HIP GPU backend               |
| `koboldcpp_vulkan`         | Vulkan GPU backend                     |
| `koboldcpp_vulkan_failsafe`| Vulkan CPU fallback                   |
| `tools`                    | Quantize, split, and TTS utilities    |

**Build the default CPU binary with:**

```bash
make
```

**Build with CUDA (NVIDIA GPU support):**

```bash
make LLAMA_CUBLAS=1
```

**Build with HIP (AMD GPU support):**

```bash
make LLAMA_HIPBLAS=1
```

**Build with Vulkan GPU support:**

```bash
make LLAMA_VULKAN=1
```

### Instruction Set Tuning Flags

To build with specific CPU instruction restrictions for backward compatibility:

| Flag               | Effect                      | Relevant Object Files                |
|--------------------|-----------------------------|------------------------------------|
| `LLAMA_NOAVX2=1`   | Disable AVX2, use AVX + SSE3 | `sgemm_noavx2.o`, etc.              |
| `LLAMA_NOAVX1=1`   | Disable AVX, use SSE3 only    | `sgemm_noavx1.o`, etc.              |
| `LLAMA_PORTABLE=1` | Disable `-march=native` for portability | Controlled in Makefile at line 168+ |

These flags and corresponding source variants ensure builds compatible with older CPUs lacking advanced SIMD extensions.

Sources: [Makefile:6-7](), [Makefile:47-59](), [Makefile:114-116](), [Makefile:168-181]()

---

## Compilation Automation Script (`koboldcpp.sh`)

A helper shell script `koboldcpp.sh` automates conda environment creation, dependency installation, and correct Makefile target selection based on detected hardware and user flags.

Key features:

- Detects if NVIDIA GPU is present via `nvidia-smi`.
- Selects CUDA or ROCm toolchains accordingly.
- Sets flags for building portable or no-AVX2 variants.
- Uses micromamba to create a minimal conda environment from `environment.yaml`.
- Invokes `make` with the correct flags.
- Supports options like `rebuild` and `dist` for packaging.

This facilitates smooth building on Linux systems with minimal manual setup.

Sources: [koboldcpp.sh:1-127]()

---

## Python Orchestration and Backend Selection Logic

Upon startup, `koboldcpp.py` handles CLI argument parsing and initializes the backend C++ library via `init_library()`.

Minimal flow for backend dispatch:

```mermaid
flowchart TB
    CLI["CLI args parsing (koboldcpp.py)"]
    PickLib["pick_existant_file()"]
    LoadLib["ctypes.CDLL()"]
    CppInit["koboldcpp_init() in expose.cpp"]
    Loader["load_model() & inference"]

    CLI --> PickLib
    PickLib --> LoadLib
    LoadLib --> CppInit
    CppInit --> Loader
```

1. CLI flags like `--usecuda` or `--usevulkan` influence `pick_existant_file()` selecting the appropriate backend `.so`/`.dll`.
2. The selected shared library is loaded via Python `ctypes.CDLL`.
3. Backend library exposes C APIs such as `koboldcpp_init()` and `load_model()` declared in `expose.h` and implemented in `expose.cpp`.
4. Generation requests, tokenization, and model management calls route through this FFI boundary.

Sources: [koboldcpp.py:118,684-771](), [expose.cpp:10-100]()

---

## Obtaining Models

KoboldCpp requires users to obtain external GGUF models (text, vision, audio models). Models are not bundled.

**Options:**

- Download from popular repositories such as [HuggingFace](https://huggingface.co/bartowski) and others.
- Convert existing PyTorch or SafeTensors models using `convert_hf_to_gguf.py`.
- Quantize large models using supplied quantization utilities to reduce memory usage.

Models must be accessible locally or via URLs (e.g., HTTP/HTTPS) for remote loading.

Sources: [README.md:67-72](), [Makefile:7]()

---

# Summary Table: Installation Methods

| Method                 | Key Commands / Instructions                                     | Notes                                   |
|------------------------|-----------------------------------------------------------------|-----------------------------------------|
| Precompiled Windows    | Download `koboldcpp.exe`, run, or CLI `--model <file>`          | Includes CUDA and Vulkan libs bundled   |
| Precompiled Linux      | Download binary, `chmod +x`, run CLI with `--model`             | Selects CUDA/ROCM/Vulkan/CPU backend automatically |
| Precompiled macOS ARM  | Download ARM64 binary, `chmod +x`, run CLI                       | Uses Metal backend GPU acceleration     |
| Source Compilation     | `make` with optional `LLAMA_CUBLAS=1` or `LLAMA_VULKAN=1`       | Build for custom instruction sets & backends |
| Nix                    | `nix run github:LostRuins/koboldcpp` or `nix-env -iA nixpkgs.koboldcpp` | Reproducible environment with portability flag |
| Google Colab           | Use official notebook, select model, press Play                 | Cloud GPU runtime, easy start            |

---

This completes the detailed installation and setup instructions for KoboldCpp.

Sources:  
[README.md:1-69](), [Makefile:6-182](), [CMakeLists.txt:1-147](), [koboldcpp.sh:1-127](), [colab.ipynb:1-64](), [make_pyinstaller_cuda.bat:1-3]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embd_res/kcpp_sdui.embd](embd_res/kcpp_sdui.embd)
- [embd_res/klite.embd](embd_res/klite.embd)
- [examples/embedding/embedding.cpp](examples/embedding/embedding.cpp)
- [expose.cpp](expose.cpp)
- [expose.h](expose.h)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [koboldcpp.py](koboldcpp.py)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)

</details>



This guide provides a rapid introduction to running KoboldCpp: loading a model, starting the server, and making your first generation requests through the web UI and API. This covers basic single-model operation. For advanced topics like router mode with multiple models, see [Router Mode and Model Management](#8.3). For building from source, see [Installation and Setup](#1.1).

---

## Overview of KoboldCpp Execution Flow

The following diagram shows how KoboldCpp initializes and processes requests, mapping Python orchestration to the C++ adapter layer:

```mermaid
flowchart TD
    Start["User runs koboldcpp.py"]
    ParseArgs["Parse command-line arguments<br/>argparse.ArgumentParser"]
    InitLib["Initialize C++ library via ctypes<br/>init_library()"]
    LoadModel["Load model through C API<br/>handle.load_model()"]
    StartHTTP["Start HTTP server on port 5001<br/>KcppHTTPServer"]
    Ready["Server ready - UI accessible"]
    
    Request["HTTP Request<br/>(e.g., /v1/completions)"]
    Validate["Validate and parse request<br/>post_completions()"]
    GenInput["Create generation_inputs struct"]
    CallGen["Call handle.generate(inputs)<br/>via ctypes"]
    CPPGen["C++ gpttype_generate()<br/>in gpttype_adapter.cpp"]
    Return["Return generation_outputs"]
    Response["Send HTTP response"]
    
    Start --> ParseArgs
    ParseArgs --> InitLib
    InitLib --> LoadModel
    LoadModel --> StartHTTP
    StartHTTP --> Ready
    
    Ready --> Request
    Request --> Validate
    Validate --> GenInput
    GenInput --> CallGen
    CallGen --> CPPGen
    CPPGen --> Return
    Return --> Response
    Response --> Ready
```

**Sources:** [koboldcpp.py:1416-1549](), [expose.cpp:32-194](), [gpttype_adapter.cpp:1-48](), [expose.h:89-147]()

---

## Prerequisites

Before starting, ensure you have:
- **Python 3.8+** (for `koboldcpp.py`)
- **A GGUF model file** (download from HuggingFace, e.g., Qwen3-VL-8B)
- **Sufficient RAM/VRAM** (model size plus overhead for context and batching)
- **Optional: GPU support** (CUDA, Vulkan, Metal, or HIP) for hardware acceleration

---

## Step 1: Obtain KoboldCpp

### Pre-compiled Binary

Download the latest release binaries from the official repository suited for your OS:
- **Windows:** `koboldcpp.exe` (Standalone executable bundled via PyInstaller)
- **Linux:** `koboldcpp-linux-x64`
- **MacOS:** `koboldcpp-mac-arm64`

These executables include Python and C++ binaries with necessary shared libraries embedded.

### From Source

To build from source, use the provided `Makefile` with desired backend flags. For example, to build with CUDA support:

```bash
make koboldcpp_cublas LLAMA_CUBLAS=1
```

The build supports many backends such as CPU, CUDA, Vulkan, Metal, HIP. Select appropriate flags accordingly.

---

## Step 2: Load a Model

### Basic Command Structure

Run KoboldCpp with your model path:

```bash
python koboldcpp.py --model /path/to/model.gguf
```

Additional flags can specify GPU layers (`--gpulayers`), context window size (`--contextsize`), backend selection, etc.

### Initialization Sequence

The startup process is handled in the Python orchestration layer, which:

1. Parses command-line arguments via `argparse`.
2. Loads the C++ shared library (`koboldcpp_default.so` or `.dll`) via `ctypes`.
3. Calls the exposed C API function `load_model` to load the GGUF model.
4. Starts an HTTP server listening on port 5001 serving API and UI.

The model loading delegates down to the C++ adapter `gpttype_load_model()` which initializes the internal llama context.

### Python-to-C++ Model Loading Interaction

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Py as koboldcpp.py
    participant CTypes as ctypes.CDLL
    participant Expose as expose.cpp
    participant Adapter as gpttype_adapter.cpp
    
    CLI->>Py: --model model.gguf
    Py->>Py: parse args via argparse
    Py->>Py: init_library()
    Py->>CTypes: Load koboldcpp_default.so/.dll
    CTypes->>Py: return handle
    Py->>CTypes: handle.load_model(load_model_inputs)
    CTypes->>Expose: load_model(inputs)
    Expose->>Expose: check_file_format()
    Expose->>Adapter: gpttype_load_model()
    Adapter->>Adapter: Initialize llama_context
    Adapter-->>Expose: ModelLoadResult::SUCCESS
    Expose-->>CTypes: true
    CTypes-->>Py: Success
    Py->>Py: Start KcppHTTPServer
```

### Key Command-Line Arguments

| Argument            | Purpose                         | Corresponding Field in `load_model_inputs`          |
|---------------------|--------------------------------|-----------------------------------------------------|
| `--model`           | Path to GGUF model file        | `model_filename`                                    |
| `--gpulayers`       | Number of layers to offload GPU| `gpulayers`                                         |
| `--contextsize`     | Max context window length      | `max_context_length`                                |
| `--usecuda`         | Enable CUDA backend            | Backend selection done internally in `init_library`|
| `--flashattention`  | Use flash attention            | `flash_attention`                                   |

**Sources:** [koboldcpp.py:724-772](), [expose.cpp:30-152](), [gpttype_adapter.cpp:106-110](), [expose.h:32-88]()

---

## Step 3: Access the Web UI

Once the server starts, it serves the bundled **KoboldAI Lite** web UI at:

```
http://localhost:5001
```

The UI frontend is embedded as a compressed resource `embedded_kailite_gz` inside the Python server. It provides a full chat and story interface with persistent memory, editing, and multi-turn support.

### Serving Embedded UI

- HTTP server listens on port 5001 by default.
- Accessing `/` returns the static compressed UI from `embd_res/klite.embd` contents.
- The UI communicates back to the server at REST endpoints for generation.

**Sources:** [koboldcpp.py:2890-2922](), [embd_res/klite.embd:1-43]()

---

## Step 4: Generate Text

### Via API (OpenAI-Compatible)

You can send your generation requests via HTTP POST to the `/v1/completions` endpoint:

```bash
curl http://localhost:5001/v1/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "koboldcpp",
    "prompt": "Once upon a time",
    "max_tokens": 50
  }'
```

The server translates this request into a `generation_inputs` struct, calls the low-level C++ `gpttype_generate()` for inference, then returns the generated text.

### API to Internal Generation Flow

```mermaid
graph TB
    Client["API Client"]
    
    subgraph "koboldcpp.py (Server Layer)"
        GenV1["/api/v1/generate"]
        CompV1["/v1/completions"]
        DoGen["do_generate()"]
    end
    
    subgraph "ctypes / expose.h (FFI Layer)"
        GInputs["struct generation_inputs"]
        GOutputs["struct generation_outputs"]
    end
    
    subgraph "gpttype_adapter.cpp (Inference Layer)"
        GPTGen["gpttype_generate()"]
        LlamaEval["llama_decode() / llama_sampler"]
    end
    
    Client --> CompV1
    CompV1 --> DoGen
    DoGen --> GInputs
    GInputs --> GPTGen
    GPTGen --> LlamaEval
    LlamaEval --> GOutputs
    GOutputs --> DoGen
    DoGen --> Client
```

**Sources:** [koboldcpp.py:3080-3200](), [expose.h:96-162](), [gpttype_adapter.cpp:80-90]()

---

## Step 5: Advanced Examples

### Python API Usage (`examples/api_example.py`)

The repository includes example scripts like `api_example.py` to demonstrate programmatic usage:

- Connects to the server REST API (`/api/v1/generate`).
- Sends JSON requests controlling prompt, temperature, max tokens.
- Handles streaming JSON response for partial token generation.

This script shows how to automate text generation without the UI.

### MCP Tool Calling (`examples/demo_mcp.py`)

KoboldCpp supports the Model Context Protocol (MCP), allowing the LLM to invoke external tools during generation:

- MCP connections are managed in `koboldcpp.py` (`mcp_connections`, locked with `mcp_lock`).
- The demo shows registering tools, receiving toolcall requests, and handling responses.
- Model output is parsed to identify tool invocation calls via `tool_call_pairs`.

This feature facilitates interactive tool use inside dialog generation.

**Sources:** [koboldcpp.py:141-142](), [koboldcpp.py:176-184]()

---

## Troubleshooting Quick Reference

| Issue                | Potential Cause                      | Relevant Area / Function                      |
|----------------------|------------------------------------|-----------------------------------------------|
| Model failed to load  | Unsupported or corrupted format    | `check_file_format()` in `model_adapter.cpp` |
| Out of VRAM          | Too many GPU layers offloaded       | `gpulayers` flag in `load_model_inputs`      |
| Slow inference       | Backend falls back to CPU only      | Backend auto-selection in `init_library()`   |
| Context size errors  | Context window set higher than model supports | `overridenativecontext` in `expose.h` |

---

## Summary

This guide covered a quick path for:

- Running KoboldCpp via `koboldcpp.py`
- Loading a GGUF compatible model
- Starting the HTTP server with bundled UI
- Making API requests via `/v1/completions`
- Leveraging examples for programmatic API and MCP tool integration

For more specialized topics like multi-model routing, multi-modal models, and hardware acceleration configuration, consult their respective detailed wiki pages.

---

# Appendix: Key Code Entities for Quick Start

| Name                      | Role                                                    | Location                      |
|---------------------------|---------------------------------------------------------|-------------------------------|
| `koboldcpp.py`            | Main Python orchestration, arg parsing, HTTP server     | `koboldcpp.py`               |
| `load_model_inputs`        | Struct for passing model loading parameters             | `expose.h`                   |
| `load_model()`             | C API function to load GGUF model                        | `expose.cpp:30-152`          |
| `gpttype_load_model()`     | Adapter for GPT legacy/all models loading                | `gpttype_adapter.cpp`         |
| `gpttype_generate()`       | Generate tokens from model given generation inputs       | `gpttype_adapter.cpp`         |
| `KcppHTTPServer`           | Python HTTP server class serving API and UI              | `koboldcpp.py`               |
| `/v1/completions` endpoint | Accepts generation requests (OpenAI-compatible API)      | `koboldcpp.py:3080-3200`     |
| `embedded_kailite_gz`      | Bundled KoboldAI Lite Web UI resource                     | `embd_res/klite.embd`        |

---

# References to Source Files

- KoboldCpp Python Orchestration: [koboldcpp.py:1-195](), [koboldcpp.py:1400-1600]()
- Model Loading and C API: [expose.cpp:20-152](), [expose.h:30-100]()
- GPT Model Adapter and Generation: [gpttype_adapter.cpp:1-175]()
- UI Embedding Resource: [embd_res/klite.embd:1-43]()
- API Handling in Python: [koboldcpp.py:3080-3200]()


**Sources:** [koboldcpp.py:1-195](), [expose.cpp:20-152](), [gpttype_adapter.cpp:1-175](), [embd_res/klite.embd:1-43](), [koboldcpp.py:3080-3200]()

---

# Page: System Architecture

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

# Page: Python Orchestration Layer

# Python Orchestration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/kcpp-build-release-linux-cu13.yaml](.github/workflows/kcpp-build-release-linux-cu13.yaml)
- [.github/workflows/kcpp-build-release-linux-oldpc.yaml](.github/workflows/kcpp-build-release-linux-oldpc.yaml)
- [.github/workflows/kcpp-build-release-linux-rocm.yaml](.github/workflows/kcpp-build-release-linux-rocm.yaml)
- [.github/workflows/kcpp-build-release-linux.yaml](.github/workflows/kcpp-build-release-linux.yaml)
- [.github/workflows/kcpp-build-release-macos.yaml](.github/workflows/kcpp-build-release-macos.yaml)
- [.github/workflows/kcpp-build-release-win-oldpc.yaml](.github/workflows/kcpp-build-release-win-oldpc.yaml)
- [.github/workflows/kcpp-build-release-win.yaml](.github/workflows/kcpp-build-release-win.yaml)
- [.github/workflows/test-unofficial-arm64.yaml](.github/workflows/test-unofficial-arm64.yaml)
- [.github/workflows/test-unofficial-linux-olderpc.yaml](.github/workflows/test-unofficial-linux-olderpc.yaml)
- [.github/workflows/test-unofficial-win-olderpc.yaml](.github/workflows/test-unofficial-win-olderpc.yaml)
- [.github/workflows/test-unofficial-win-oldpc-avx2.yaml](.github/workflows/test-unofficial-win-oldpc-avx2.yaml)
- [embd_res/kcpp_sdui.embd](embd_res/kcpp_sdui.embd)
- [embd_res/klite.embd](embd_res/klite.embd)
- [environment-nocuda.yaml](environment-nocuda.yaml)
- [environment.yaml](environment.yaml)
- [expose.cpp](expose.cpp)
- [expose.h](expose.h)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [kcpp_agent.py](kcpp_agent.py)
- [koboldcpp.py](koboldcpp.py)
- [make_pyinstaller_cuda_oldpc.bat](make_pyinstaller_cuda_oldpc.bat)
- [make_pyinstaller_oldpc.bat](make_pyinstaller_oldpc.bat)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)

</details>



This page details the implementation and role of the Python orchestration layer, primarily embodied in the `koboldcpp.py` script and supported by the local agent in `kcpp_agent.py`. This layer acts as the bridge between user-facing interfaces (CLI, HTTP server, embedded UIs) and the performant C++ inference backends. It manages dynamic loading of backend libraries, command-line argument parsing, the ctypes FFI bridge, backend selection and configuration, embedded web UIs, and includes a minimal OpenAI Chat Completions-compatible agent.

---

## Overview

The Python orchestration layer is designed to coordinate the high-level functionality of KoboldCpp:

- **HTTP Server:** Serves API endpoints for text generation, image generation, embeddings, and other multi-modal features.
- **CLI Argument Parsing:** Handles user input flags for configuring model loading, device backends, debugging, and server options.
- **ctypes Bridge:** Defines Python `ctypes.Structure` classes to marshal data to/from the C++ shared libraries, enabling seamless calls to core C++ functions.
- **Dynamic Library Loading:** Chooses appropriate backend DLL/SO based on hardware availability and command-line preferences, loading it at runtime.
- **Backend Selection and Environment Setup:** Configures device IDs, threading, and environment variables to control GPU device usage.
- **Embedded Web UIs:** Bundles and serves internal web client resources such as KoboldAI Lite and Stable Diffusion UI.
- **kcpp_agent.py:** Implements a lightweight local OpenAI-compatible chat agent with standard tools, used in conjunction with KoboldCpp.

These components together provide a flexible, extensible interface layer that simplifies interaction with the underlying multi-backend C++ ML libraries.

---

## System Architecture

### Orchestration Flow and Component Interaction

At runtime, `koboldcpp.py` initializes by parsing CLI arguments, selecting and loading the correct backend library, setting environment variables, and starting the embedded HTTP server for API access. The user interacts via CLI or web UI, which trigger calls into the dynamically loaded C++ backend via ctypes.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["argparse<br/>Command Line"]
        HTTP["http.server<br/>REST API Handlers"]
        GUI["Tkinter/Zenity<br/>Launcher GUI"]
    end
    
    subgraph "Python Orchestration (koboldcpp.py)"
        INIT["init_library()<br/>Backend Selection"]
        STATE["Global State<br/>modelbusy, totalgens"]
        FFI["ctypes Bridge<br/>Structure Mapping"]
        ENV["set_backend_props()<br/>Env Var Setup"]
    end
    
    subgraph "Dynamic Library Variants"
        CU["koboldcpp_cublas.dll/so"]
        VK["koboldcpp_vulkan.dll/so"]
        DF["koboldcpp_default.dll/so"]
    end
    
    subgraph "C++ Backend (expose.cpp)"
        EXP["C API Exports<br/>load_model, generate"]
        ADAPT["Adapters<br/>gpttype, sdtype, tts"]
    end
    
    CLI --> INIT
    GUI --> CLI
    HTTP --> STATE
    INIT --> CU
    INIT --> VK
    INIT --> DF
    CU & VK & DF --> FFI
    FFI --> EXP
    EXP --> ADAPT
    ENV --> CU & VK
```

The orchestration layer manages global state such as model availability flags, concurrency locks (`modelbusy`), and streaming tokens. It ensures serialized access to the model for generation tasks and tracks total generation counts.

**Sources:** [koboldcpp.py:1-44](), [koboldcpp.py:724-771](), [koboldcpp.py:773-836](), [expose.cpp:30-159]()

---

## Library Loading and Backend Selection

### Dynamic Library Selection Logic

KoboldCpp supports multiple hardware acceleration backends. The script dynamically selects and loads the most appropriate shared library based on command-line options and system capabilities. The selection priority is:

| Priority | Command Line Flag    | Library Variant          | Target Hardware            |
|----------|---------------------|--------------------------|----------------------------|
| 1        | `--usecuda`         | `koboldcpp_cublas`        | NVIDIA CUDA GPUs           |
| 2        | `--usecuda` (AMD)   | `koboldcpp_hipblas`       | AMD GPUs with ROCm/HIP     |
| 3        | `--usevulkan`       | `koboldcpp_vulkan`        | Cross-platform GPU (Vulkan)|
| 4        | `--noavx2`          | `koboldcpp_noavx2`        | Older CPUs (AVX only)      |
| 5        | `--failsafe`        | `koboldcpp_failsafe`      | Legacy CPUs (SSE3)         |
| Default  | None                | `koboldcpp_default`       | Modern CPUs (AVX2/FMA)     |

The function `init_library()` implements this decision by checking CLI flags and attempting to load the corresponding library file. It uses `ctypes.CDLL` to load the DLL/SO and returns a handle for subsequent calls.

### Hardware Property Configuration

Once the backend is chosen and loaded, `set_backend_props()` configures critical environment variables and input structures before model loading:

- Environment variables such as `CUDA_VISIBLE_DEVICES` or `GGML_VK_VISIBLE_DEVICES` control device visibility for CUDA/Vulkan backends.
- Device IDs and split modes configure multi-GPU tensor splitting and load distribution.
- Parameters for number of CPU threads, BLAS threading, and other backend-specific optimizations are set.
- These settings are marshaled into the `load_model_inputs` ctypes structure passed to C++.

This setup ensures the loaded backend runs optimally on the available hardware and respects user preferences from the CLI.

**Sources:** [koboldcpp.py:703-771](), [koboldcpp.py:838-924](), [koboldcpp.py:13-15]()

---

## The ctypes Bridge

### Structure and Function Bindings

To invoke the C++ backend's functions, `koboldcpp.py` defines Python `ctypes.Structure` classes mirroring the C structs declared in `expose.h`. These enable type-safe memory layout matching for:

- Model loading parameters (`load_model_inputs`)
- Text/image generation inputs (`generation_inputs`, `sd_load_model_inputs`, `tts_generation_inputs`, etc.)
- Results and state snapshots

Functions exposed by the DLLs are bound with proper argument types and return types. For instance:

- `load_model` accepts a `load_model_inputs` instance.
- `generate` takes a `generation_inputs` instance.
- Token counting and detokenization functions also use inputs/outputs bound to `ctypes`.

This bridge facilitates seamless interop between Python and the performant C++ inference implementations while allowing dynamic backend swapping.

### Python to C++ Entity Mapping

Below diagram maps the Python ctypes classes to the corresponding exported C++ interface functions, which dispatch to backend adapters.

```mermaid
graph LR
    subgraph "Python Code Space (koboldcpp.py)"
        LMI["class load_model_inputs"]
        GI["class generation_inputs"]
        SDI["class sd_load_model_inputs"]
        TI["class tts_generation_inputs"]
    end
    
    subgraph "C++ Export Space (expose.cpp)"
        LM["load_model()"]
        GEN["generate()"]
        SLM["sd_load_model()"]
        TGEN["tts_generate()"]
    end
    
    subgraph "Backend Adapter Space"
        GPT["gpttype_adapter.cpp"]
        SD["sdtype_adapter.cpp"]
        TTS["tts_adapter.cpp"]
    end
    
    LMI -- "marshaled to" --> LM
    GI -- "marshaled to" --> GEN
    SDI -- "marshaled to" --> SLM
    TI -- "marshaled to" --> TGEN
    
    LM --> GPT
    GEN --> GPT
    SLM --> SD
    TGEN --> TTS
```

The ctypes bridge manages argument and return data on the Python side, while `expose.cpp` mediates calls to corresponding C++ adapter implementations for GPT-style text generation, Stable Diffusion image generation, or TTS synthesis.

**Sources:** [koboldcpp.py:176-223](), [koboldcpp.py:241-283](), [koboldcpp.py:284-315](), [koboldcpp.py:381-397](), [expose.cpp:30-159](), [gpttype_adapter.cpp:1-25]()

---

## Embedded Web UIs and Resource Management

KoboldCpp embeds several web user interfaces as static or gzipped resources inside `koboldcpp.py`, served through its HTTP server, providing zero-install web frontends.

- **KoboldAI Lite:** The primary chat and story interface is embedded as `embedded_kailite`, sourced from `embd_res/klite.embd`.
- **Stable Diffusion UI:** Image generation UI embedded as `embedded_kcpp_sdui`.
- **Documentation UI:** OpenAPI/Swagger docs embedded for REST endpoint reference.
- **Music UI** and other specialized embedded interfaces.

The Python layer exposes these resources on specific HTTP routes so users can access the full UI experience instantly.

Additionally, the Python process maintains global state:

- Concurrency locks (`modelbusy`) to enforce safe exclusive model access.
- Counters such as `totalgens` tracking generation operations.
- Cached template strings and embedded content for efficient response serving.
- Rate limiting and request queue management.

These maintain coordinated and performant server operation.

**Sources:** [koboldcpp.py:72-162](), [embd_res/klite.embd:1-40]()

---

## `kcpp_agent.py`

This companion Python script implements a minimalistic, cross-platform OpenAI Chat Completions-compatible local agent that can be used with KoboldCpp. It supports nine built-in tools such as:

- read, write, edit (file system)
- shell, glob, grep (shell utilities)
- web_fetch (HTTP fetch)
- view_image (image display)
- ask_user (interactive prompt)

The agent supports tool confirmation and argument validation, uses standard Python libraries and runs independent of external dependencies. It handles request cancellation gracefully and supports color terminal output.

This allows developers and users to interact programmatically with KoboldCpp via a lightweight local agent capable of complex workflows by calling these tools.

**Sources:** [kcpp_agent.py:1-150]()

---

# Summary Table of Core Orchestration Entities

| Entity | Role | Location | Description |
|---|---|---|---|
| `koboldcpp.py` | Main orchestration script | `koboldcpp.py` | Parses CLI args, loads backend DLL, sets env, launches HTTP server, manages ctypes bridge and global state |
| `kcpp_agent.py` | OpenAI-compatible local agent with tools | `kcpp_agent.py` | Implements tools for file/system/shell/web interaction, supports cancellation, and JSON-based interaction |
| `load_model_inputs` | Struct for model loading params | `koboldcpp.py`, `expose.h` | ctypes class mirroring C++ struct, passed to `load_model()` |
| `generation_inputs` | Struct for text generation params | `koboldcpp.py`, `expose.h` | ctypes class for generation function input |
| `handle` | ctypes.CDLL instance | `koboldcpp.py` | Loaded C++ backend dynamic library handle |
| `init_library()` | Function to select/load backend DLL | `koboldcpp.py` | Backend selection logic based on CLI, platform and GPU detection |
| `set_backend_props()` | Configures environment/devices | `koboldcpp.py` | Sets environment variables like CUDA_VISIBLE_DEVICES, splits, threading |
| HTTP Server | API interface | `koboldcpp.py` | Serves REST API and embedded web UI resources |
| Embedded UIs | Web UIs | `embd_res/klite.embd`, `koboldcpp.py` | Embedded static resources for KoboldAI Lite etc. |

---

# Conclusion

The Python orchestration layer in KoboldCpp elegantly manages full lifecycle control over model loading, backend selection, concurrency, API serving, and embedded UI delivery. It abstracts the complexity of multiple compiled backend variants while providing a user-friendly entry point and extensible API surface for KoboldCpp's advanced text and multi-modal capabilities.

---

**Sources:**
- `koboldcpp.py:1-195, 703-836, 724-924`  
- `expose.cpp:10-159`  
- `expose.h:1-207`  
- `gpttype_adapter.cpp:1-50`  
- `embd_res/klite.embd:1-43`  
- `kcpp_agent.py:1-150`

---

# Page: C++ Core and Model Adapters

# C++ Core and Model Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embd_res/kcpp_musicui.embd](embd_res/kcpp_musicui.embd)
- [embd_res/kcpp_sdui.embd](embd_res/kcpp_sdui.embd)
- [embd_res/klite.embd](embd_res/klite.embd)
- [expose.cpp](expose.cpp)
- [expose.h](expose.h)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [koboldcpp.py](koboldcpp.py)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/acestep/ace-qwen3.cpp](otherarch/acestep/ace-qwen3.cpp)
- [otherarch/acestep/dit-vae.cpp](otherarch/acestep/dit-vae.cpp)
- [otherarch/acestep/music_adapter.cpp](otherarch/acestep/music_adapter.cpp)
- [otherarch/acestep/request.cpp](otherarch/acestep/request.cpp)
- [otherarch/embeddings_adapter.cpp](otherarch/embeddings_adapter.cpp)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)
- [otherarch/tts_adapter.cpp](otherarch/tts_adapter.cpp)
- [otherarch/utils.cpp](otherarch/utils.cpp)
- [otherarch/utils.h](otherarch/utils.h)
- [otherarch/whispercpp/whisper_adapter.cpp](otherarch/whispercpp/whisper_adapter.cpp)

</details>



## Purpose and Scope

This document describes the C++ core layer of KoboldCpp and its adapter-based architecture. The C++ layer provides a unified C API interface that dispatches operations to specialized model adapters, each handling a specific AI modality such as text generation, image generation, speech synthesis, and embeddings.

For the Python orchestration layer responsible for HTTP serving, CLI argument parsing, and dynamic library loading, refer to [2.1. Python Orchestration Layer]. For details about the underlying llama.cpp inference engine used by the GPT-type adapter, see [2.3. Llama.cpp Inference Engine]. Hardware acceleration backends and device selection are covered in [2.5. Backend Registry and Selection].

**Sources:** [expose.h:1-20](), [expose.cpp:1-21](), [model_adapter.h:1-15](), [gpttype_adapter.cpp:1-10]()

## Architecture Overview

KoboldCpp's C++ core employs an **adapter pattern** that abstracts and unifies access to various ML model engines. Each adapter encapsulates a specific type of model or modality:

- `gpttype_adapter` — Language models for autoregressive text generation.
- `sdtype_adapter` — Stable Diffusion image generation models.
- `tts_adapter` — Text-to-speech synthesis models.
- `whisper_adapter` — Speech-to-text (Whisper) models.
- `embeddings_adapter` — Semantic embedding generation.

The entry point for all C API calls is `expose.cpp`, which serves as a dispatcher delegating requests to the appropriate adapter based on the model type or API call.

### System Entity Mapping

This diagram maps natural language capabilities and system features to the corresponding C++ adapter modules and their underlying core inference engines.

```mermaid
graph TB
    subgraph "Natural Language Space"
        TextGen["Text Generation"]
        ImgGen["Image Generation"]
        SpeechToText["Speech-to-Text"]
        TextToSpeech["Text-to-Speech"]
        Embeddings["Semantic Embeddings"]
    end
    
    subgraph "Code Entity Space (Adapters)"
        GPTAdapter["gpttype_adapter.cpp<br/>(gpttype_generate, gpttype_load_model)"]
        SDAdapter["sdtype_adapter.cpp<br/>(sdtype_generate, sdtype_load_model)"]
        WhisperAdapter["whisper_adapter.cpp<br/>(whispertype_generate, whispertype_load_model)"]
        TTSAdapter["tts_adapter.cpp<br/>(ttstype_generate, ttstype_load_model)"]
        EmbedAdapter["embeddings_adapter.cpp<br/>(embeddingstype_generate, embeddingstype_load_model)"]
    end
    
    subgraph "Core Model Engines"
        LlamaCore["llama.cpp<br/>(llama_context, llama_model)"]
        SDCore["stable-diffusion.cpp"]
        WhisperCore["whisper.cpp"]
        TTSCore["ttscpp.cpp, qwen3tts.cpp"]
    end
    
    TextGen -.-> GPTAdapter
    ImgGen -.-> SDAdapter
    SpeechToText -.-> WhisperAdapter
    TextToSpeech -.-> TTSAdapter
    Embeddings -.-> EmbedAdapter
    
    GPTAdapter --> LlamaCore
    SDAdapter --> SDCore
    WhisperAdapter --> WhisperCore
    TTSAdapter --> TTSCore
    EmbedAdapter --> LlamaCore
```

**Sources:** [expose.cpp:32-253](), [model_adapter.h:83-108](), [gpttype_adapter.cpp:30-47]()

---

## C API Layer (FFI Interface)

The C++ core exposes its functionality via a C ABI interface declared in `expose.h`. These functions and data structures are designed for interoperability with Python `ctypes` and other FFI consumers.

### API Structure Definitions

The FFI uses POD structs with fixed layouts to ensure memory compatibility and avoid dynamic memory allocation within the API functions. This design places memory ownership and allocation responsibility on the caller (Python side).

Key data structs include:

| Struct Name            | Purpose                         | Notable Fields (examples)                                         |
|------------------------|---------------------------------|------------------------------------------------------------------|
| `load_model_inputs`     | Model loading parameters         | `model_filename`, `lora_filename`, `threads`, `max_context_length`, `flash_attention` |
| `generation_inputs`     | Text generation request params   | `prompt`, `seed`, `temperature`, `top_k`, `sampler_order[]`, `grammar` |
| `generation_outputs`    | Text generation result           | `text` (C-string), `status`, `stopreason`, `prompt_tokens`, `completion_tokens` |
| `sd_load_model_inputs`  | Stable Diffusion model loading   | `model_filename`, `vae_filename`, `backend`, `threads`           |
| `sd_generation_inputs`  | Image generation request params  | `prompt`, `width`, `height`, `seed`, `strength`, `cfg_scale`     |
| `tts_load_model_inputs` | TTS model loading parameters     | `tts_model_filename`, `threads`, `backend`                       |
| `tts_generation_inputs` | Audio synthesis request params   | `prompt`, `speed`, `pitch`, `speaker_id`                         |

These structs enable a well-defined boundary between Python and C++ / native layers.

**Sources:** [expose.h:33-153](), [expose.h:175-231]()

### Dispatch Implementation in `expose.cpp`

The `expose.cpp` file implements the core FFI functions as thin wrappers that detect model formats, dispatch loading, generation, and other operations to specialized adapters.

Key points:

- `load_model()` first determines the file format of the requested model.
- Legacy formats for GPT-J, GPT-2, NeoX, MPT, RWKV are each dispatched to `gpttype_load_model` with format-specific variants.
- Stable Diffusion models are dispatched to `sdtype_load_model`.
- Whisper, TTS, and Embeddings models are dispatched to their respective adapters.
- This separation keeps the main model loading logic modular and extensible without affecting llama.cpp core.

The dispatch flow is:

```mermaid
graph LR
    LoadModel["load_model(inputs)"]
    CheckFormat["check_file_format()"]
    Decision{"Format category?"}
    GPTJ["Legacy GPT-J Format"]
    GPT2["Legacy GPT-2 Format"]
    NeoX["Legacy NeoX Format"]
    RWKV["RWKV Format"]
    MPT["MPT Format"]
    SD["Stable Diffusion Format"]
    GPTAdapter["gpttype_load_model(inputs)"]
    SDAdapter["sdtype_load_model(inputs)"]
    WhisperAdapter["whispertype_load_model(inputs)"]
    TTSAdapter["ttstype_load_model(inputs)"]
    EmbeddingAdapter["embeddingstype_load_model(inputs)"]
    
    LoadModel --> CheckFormat
    CheckFormat --> Decision
    
    Decision -->|GPT-J| GPTJ
    Decision -->|GPT-2| GPT2
    Decision -->|NeoX| NeoX
    Decision -->|RWKV| RWKV
    Decision -->|MPT| MPT
    Decision -->|SD| SD
    
    GPTJ --> GPTAdapter
    GPT2 --> GPTAdapter
    NeoX --> GPTAdapter
    RWKV --> GPTAdapter
    MPT --> GPTAdapter
    
    SD --> SDAdapter
    
    GPTAdapter --> LoadModel
    SDAdapter --> LoadModel
```

This dispatch mechanism allows KoboldCpp to support a wide variety of model types while maintaining a clean and stable external API.

**Sources:** [expose.cpp:31-156](), [model_adapter.cpp:134-150]()

---

## GPT-Type Adapter (Text Generation)

The `gpttype_adapter.cpp` is the main adapter responsible for autoregressive language models. It acts as a bridge to multiple model architectures, including llama-like models and legacy GPT variants.

### Supported Model Formats and Contexts

The adapter supports many legacy and modern formats by instantiating the appropriate context type:

| FileFormat Enum         | Model Archive Type     | Context Structure(s) Used             |
|------------------------|-----------------------|-------------------------------------|
| `GPTJ_1` to `GPTJ_5`   | GPT-J legacy           | `gptj_v1_model`, `gptj_v2_model`, `gptj_model` |
| `GPT2_1` to `GPT2_4`   | GPT-2 legacy           | `gpt2_v1_model`, `gpt2_v2_model`, `gpt2_model` |
| `NEOX_1` to `NEOX_7`   | GPT-NeoX legacy        | `gpt_neox_v2_model`, `gpt_neox_model`            |
| `MPT_1`                | MPT                    | `mpt_model`                          |
| `RWKV_1`, `RWKV_2`     | RWKV                   | `rwkv_v2_context`, `rwkv_context`   |
| `GGUF_GENERIC`         | Modern llama-compatible | `llama_context`                      |

This polymorphic support is achieved via including various architecture implementations internally and switching based on detected format.

**Sources:** [model_adapter.h:17-52](), [gpttype_adapter.cpp:90-111](), [otherarch/otherarch.h:70-123]()

### Multi-Modal Integration

The GPT adapter facilitates multi-modal AI by allowing image and audio embeddings to be injected into the generation pipeline.

- **Vision inputs** are processed via CLIP embeddings (`clip_ctx_v`) and managed by the multimodal media decoder (mtmd).
- **Audio inputs** are supported by the audio preprocessing subsystem (`audio_multimodal_supported`) and embedded in the context.
- The adapter uses *media token identifiers* `-998` and `-999` as placeholders marking embedded tokens in the sequence which get consumed during generation.
- The multi-modal pipeline is integrated transparently in text generation.

**Sources:** [gpttype_adapter.cpp:44-46](), [gpttype_adapter.cpp:55-57](), [gpttype_adapter.cpp:112-121]()

### Generation Pipeline and Sampling Mechanics

Key components in the generation pipeline:

| Component             | Description                                     | Example/Internal Variable           |
|-----------------------|------------------------------------------------|-----------------------------------|
| KV Cache              | Stores key-value cache for transformer layers   | `llama_ctx_v4`                    |
| Grammar-based filtering| Implements grammar-based token restrictions     | `grammar` object                  |
| DRY (Don't Repeat Yourself)| Prevents repetitive sequences               | `dry_sequence_breakers`           |
| XTC (Exclude Top Choices) | Applies stochastic filtering                   | `xtc_threshold`                   |
| Speculative Decoding  | Supports multi-token drafts with validation    | `draft_spec` (common_speculative) |
| Saving/Loading States | Enables savestate branching and context restore | `save_state_kv()`, `load_state_kv()` |

The detailed token sampling integrates a chain of probabilistic filters and constraints to deliver coherent and controllable text generation.

**Sources:** [gpttype_adapter.cpp:79-166](), [expose.h:110-140]()

---

## SD-Type Adapter (Stable Diffusion Image Generation)

The `sdtype_adapter.cpp` wraps the stable-diffusion engine and manages Stable Diffusion specialized parameters.

### Configuration and State

- State is centrally maintained in the `SDParams` struct, containing model paths for components such as CLIP text encoders (`clip_l_path`, `clip_g_path`), diffusion model, VAE, and audio VAE for sound generation.
- LoRA (Low-Rank Adaptation) weight overlays are managed by `LoraMap` allowing dynamic multiplier adjustment and meta generation.
- The adapter supports tiled VAE decoding controlled by `cfg_tiled_vae_threshold` to handle memory when generating high-resolution images.
- The image inputs, upscalers, and interim buffers are static and carefully managed to ensure thread safety and performance.

**Sources:** [otherarch/sdcpp/sdtype_adapter.cpp:49-144](), [otherarch/sdcpp/sdtype_adapter.cpp:150-220]()

---

## TTS and Whisper Adapters

### Text-to-Speech (TTS)

- `tts_adapter.cpp` connects with complex TTS backends such as `ttscpp.cpp` and `qwen3tts.cpp`.
- It includes preprocessing routines like `number_to_words` for digit normalization in prompts.
- Supported voice models include Kokoro, Parler, Dia, Orpheus, and Qwen3TTS variants for voice synthesis including voice cloning.
- Audio tokenization, phonemization, and synthesis pipelines are integrated into the adapter.

**Sources:** [otherarch/tts_adapter.cpp:1-230](), [otherarch/tts_adapter.cpp:250-316]()

### Speech Recognition (Whisper)

- The Whisper adapter (`whisper_adapter.cpp`) handles audio buffer input and runs inference for speech-to-text transcription.
- The underlying `whisper.cpp` engine decodes audio frames and produces textual transcription results.
- Integrates with KoboldCpp audio IO paths for seamless multimodal interaction.

**Sources:** [otherarch/whispercpp/whisper_adapter.cpp:1-178]()

---

## Common Utilities and Model Adapter Helpers

The `model_adapter.cpp` and `model_adapter.h` files provide shared utility functions and data structures used across all adapters.

### Key Utilities

| Functionality                | Description                                              | Example Functions / Code Locations              |
|-----------------------------|----------------------------------------------------------|------------------------------------------------|
| File Format Identification  | Discerns model format from file magic and metadata       | `check_file_format()` [model_adapter.cpp:134-222]() |
| GGUF Tensor Search           | Checks for the presence of tensors in GGUF files         | `gguf_tensor_exists()` [model_adapter.cpp:86-117]() |
| Fast Forward Optimization    | Reuses KV cache by finding the longest common subsequence | `ContextFastForward()` declared in model_adapter.h |
| Architecture Metadata        | Extracts model architecture string from GGUF metadata    | `gguf_get_model_arch()` [model_adapter.cpp:119-131]() |

This common infrastructure reduces redundancy and unifies model format handling.

**Sources:** [model_adapter.cpp:86-223](), [model_adapter.h:119-123]()

---

# Summary Diagram: Adapter Pattern and Dispatch

```mermaid
graph TD
    PythonOrch["Python Orchestration<br>(koboldcpp.py)"]
    FFI["C API Boundary<br>(expose.h/expose.cpp)"]

    GPTType["GPT-Type Adapter<br>(gpttype_adapter.cpp)"]
    SDType["SD-Type Adapter<br>(sdtype_adapter.cpp)"]
    WhisperType["Whisper Adapter<br>(whisper_adapter.cpp)"]
    TTSType["TTS Adapter<br>(tts_adapter.cpp)"]
    EmbeddingsType["Embeddings Adapter<br>(embeddings_adapter.cpp)"]

    LlamaCore["Llama.cpp Core Engine"]
    SDCore["Stable Diffusion Core"]
    WhisperCore["Whisper Core"]
    TTSCore["TTS Core"]

    PythonOrch --> FFI
    FFI --> GPTType
    FFI --> SDType
    FFI --> WhisperType
    FFI --> TTSType
    FFI --> EmbeddingsType

    GPTType --> LlamaCore
    EmbeddingsType --> LlamaCore
    SDType --> SDCore
    WhisperType --> WhisperCore
    TTSType --> TTSCore
```

This highlights the middle C++ adapter layer as a unified dispatch mechanism bridging Python control and various core inference engines.

---

# References

- `expose.h:1-207` — C API interface definitions.
- `expose.cpp:1-156` — Dispatcher implementing the FFI.
- `gpttype_adapter.cpp:1-173` — GPT-type adapter managing LLMs.
- `otherarch/sdcpp/sdtype_adapter.cpp:1-230` — Stable Diffusion adapter.
- `otherarch/tts_adapter.cpp:1-316` — Text-to-Speech adapter.
- `otherarch/whispercpp/whisper_adapter.cpp:1-305` — Whisper speech-to-text adapter.
- `model_adapter.cpp:1-223` — Common model adapter utilities.
- `model_adapter.h:1-156` — Model adapter constants, structs, and utility declarations.

---

This concludes the detailed technical overview of KoboldCpp's C++ core adapter architecture and how it dispatches various multimodal AI engines via a unified C interface.

---

# Page: Llama.cpp Inference Engine

# Llama.cpp Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [include/llama.h](include/llama.h)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-impl.h](src/llama-impl.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)
- [src/llama.cpp](src/llama.cpp)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_chat_completion.py](tools/server/tests/unit/test_chat_completion.py)
- [tools/server/tests/unit/test_completion.py](tools/server/tests/unit/test_completion.py)

</details>



## Purpose and Scope

This page details the llama.cpp inference engine's critical role in KoboldCpp. Llama.cpp handles loading GGUF model files, managing context state, building computation graphs per input token batches, and executing the token generation loop. It provides low-level APIs around three primary abstractions: `llama_model` (model weights and metadata), `llama_context` (mutable inference state and memory management), and `llama_batch` (input data for token sequences). These APIs enable KoboldCpp’s `gpttype_adapter` and other adapters to interact with the model and perform efficient generation.

---

## Architecture Overview

Llama.cpp’s core is composed as follows:

| Component          | Type         | Role                                    |
|--------------------|--------------|-----------------------------------------|
| `llama_model`      | Immutable struct | Holds model hyperparameters, vocabulary, tensor weights loaded from GGUF files. |
| `llama_context`    | Mutable struct   | Stores inference state including KV cache, sampler state, backend compute scheduler, and graph cache. |
| `llama_batch`      | Struct           | Encapsulates input tokens, positions, sequences, flags for generation. |

```mermaid
graph TB
    subgraph "Llama.cpp Core Components"
        LM["llama_model<br/>(immutable model data)"]
        LC["llama_context<br/>(mutable inference state)"]
        LB["llama_batch<br/>(input token batch)"]

        subgraph "Model Contents"
            HParams["llama_hparams<br/>(hyperparameters)"]
            Vocab["llama_vocab<br/>(tokenizer vocab)"]
            Tensors["Model tensors<br/>(weights)"]
        end

        subgraph "Context Contents"
            Mem["llama_memory_i<br/>(memory/KV cache abstraction)"]
            Sched["ggml_backend_sched<br/>(compute scheduler)"]
            GraphCtx["llm_graph_context<br/>(computation graph cache)"]
        end

        subgraph "Batch Contents"
            Tokens["token[]<br/>(token IDs)"]
            Positions["pos[]<br/>(token positions)"]
            SeqIDs["seq_id[]<br/>(sequence identifiers)"]
        end
    end

    LM --> HParams
    LM --> Vocab
    LM --> Tensors

    LC --> Mem
    LC --> Sched
    LC --> GraphCtx

    LB --> Tokens
    LB --> Positions
    LB --> SeqIDs

    LM -.->|"used by"| LC
    LB -.->|"processed by"| LC
```

This structure allows separation of immutable model data from mutable inference contexts that can be duplicated, saved, or switched during runtime.

**Sources:** [include/llama.h:64-73](), [src/llama-context.h:36-68](), [include/llama.h:558-575]()

---

## Model Loading Pipeline

The llama.cpp inference engine loads models from GGUF files via `llama_model_loader` and related utilities. Loading includes:

- Reading GGUF header and metadata using `gguf_init_from_file`.
- Parsing hyperparameters into `llama_hparams`.
- Loading vocabulary through `llama_vocab`.
- Loading weight tensor data into memory with support for various quantization formats.
- Initializing backend buffers and device contexts for compute.

The process culminates with construction of a fully initialized `llama_model`.

```mermaid
graph LR
    subgraph "Model Loading (llama_model_load_from_file)"
        FILE["Open GGUF Model File"]
        GGUF["GGUF Reader (gguf_init_from_file)"]
        META["Parse Model Metadata (llama_model_loader)"]
        HPARAMS["Load Hyperparameters (llama_hparams)"]
        VOCAB["Load Vocabulary (llama_vocab)"]
        TENSORS["Load Tensor Weights"]
        BACKEND["Initialize Backend Buffers"]
        MODEL["Construct & Initialize llama_model"]
    end

    FILE --> GGUF
    GGUF --> META
    META --> HPARAMS
    HPARAMS --> VOCAB
    VOCAB --> TENSORS
    TENSORS --> BACKEND
    BACKEND --> MODEL
```

**Key data structures and mechanisms:**

- `llama_model_loader`: internal loader for parsing and loading tensors and metadata [src/llama-model-loader.cpp]()
- `llama_hparams`: holds parameters like number of layers, hidden size, number of heads, RoPE frequency scaling, etc. [src/llama-hparams.cpp]()
- `llama_vocab`: supports multiple tokenizer types - SPM, BPE, WPM, UGM [src/llama-vocab.cpp]()

**Sources:** [src/llama.cpp:100-110](), [src/llama-model.cpp](), [src/llama-hparams.cpp](), [src/llama-vocab.cpp]()

---

## Context Initialization

After loading, a `llama_context` is instantiated to prepare for inference. This context:

- Allocates KV cache memory and selects the appropriate memory backend (e.g., vanilla KV cache, recurrent memory for RWKV, or hybrid).
- Initializes the GGML backend scheduler for compute graph execution.
- Reserves computation graphs compatible with given context parameters.

```mermaid
graph TB
    subgraph "llama_init_from_model (context creation)"
        CREATE_CTX["Allocate llama_context"]
        ALLOC_MEM["Initialize Memory (llama_memory_i)"]
        INIT_SCHED["Initialize Backend Scheduler (ggml_backend_sched_init)"]
        RESERVE_GRAPHS["Reserve Computation Graphs (sched_reserve)"]
        RETURN_CTX["Return llama_context*"]
    end

    subgraph "Possible Memory Types"
        KV_CACHE["llama_kv_cache (Transformer KV cache)"]
        RECURRENT_MEM["llama_memory_recurrent (Mamba/RWKV state)"]
        HYBRID_MEM["llama_memory_hybrid (hybrid Transformer/RWKV)"]
    end

    CREATE_CTX --> ALLOC_MEM
    ALLOC_MEM --> INIT_SCHED
    INIT_SCHED --> RESERVE_GRAPHS
    RESERVE_GRAPHS --> RETURN_CTX

    ALLOC_MEM -.->|"Based on Model Arch"| KV_CACHE
    ALLOC_MEM -.->|"Based on Model Arch"| RECURRENT_MEM
    ALLOC_MEM -.->|"Based on Model Arch"| HYBRID_MEM
```

Key parameters controlling context construction are in `llama_context_params`, including:

| Parameter      | Description                             |
|----------------|---------------------------------------|
| `n_ctx`        | Context window size (max tokens).     |
| `n_batch`      | Logical batch size for inference.     |
| `n_ubatch`     | Physical micro-batch size for graph construction. |
| `flash_attn`   | Enable/disable flash attention kernels. |
| `embeddings`   | Enable embedding extraction output.   |

**Sources:** [src/llama-context.cpp:87-172](), [include/llama.h:340-410](), [src/llama-memory.h]()

---

## Batch Processing System

Input tokens for inference requests are managed using the `llama_batch` structure, representing multiple tokens, their positional encodings, and sequence IDs for multi-sequence generation (such as speculative decoding or parallel generation).

Due to hardware and memory constraints, large batches are split into smaller micro-batches (`llama_ubatch`) internally for processing.

```mermaid
graph LR
    subgraph "Batch Management"
        TOKENS["Input Tokens"]
        BATCH_INIT["Create llama_batch"]
        BATCH_ADD["Add Tokens to Batch"]
        BATCH_VALIDATE["Validate Batch"]

        SPLIT_CHECK{"Batch Size > n_ubatch?"}
        SPLIT_UBATCH["Split into llama_ubatch Micro-batches"]
        PROCESS["Process llama_ubatch"]

    end

    TOKENS --> BATCH_INIT --> BATCH_ADD --> BATCH_VALIDATE --> SPLIT_CHECK
    SPLIT_CHECK -- Yes --> SPLIT_UBATCH --> PROCESS
    SPLIT_CHECK -- No --> PROCESS
```

`llama_batch` supports multiple sequences, token-level flags (e.g., end-of-sequence), and multi-token outputs, facilitating advanced generation strategies.

**Sources:** [src/llama-batch.cpp](), [include/llama.h:558-575]()

---

## Inference Graph Construction

Llama.cpp constructs computation graphs dynamically per generation batch. It uses GGML operations and model-specific graph patterns implemented in `llama-arch.cpp`.

The typical generation step graph includes:

- Input embedding lookup from token IDs or provided embeddings.
- Layer-wise processing: normalization, attention with RoPE positional encoding, feed-forward networks (FFN).
- Specialized fused kernels (e.g., flash attention) for performance.
- Final output layer producing logits for next token prediction.

```mermaid
graph TB
    subgraph "Computation Graph (llm_build_graph)"
        INIT_GRAPH["Create New GGML Graph"]
        INPUTS["Input Embeddings (llm_graph_input_embd)"]
        
        subgraph "Transformer Layers"
            LAYER_NORM["RMSNorm / Norm"]
            ATTENTION["Attention Op (QKV with RoPE)"]
            FLASH_ATTENTION["Flash Attention (Optional)"]
            FFN["Feed-Forward Network (MLP)"]
        end

        OUTPUT_LAYER["Output Projection (lm_head)"]
        LOGITS["Output Logits Tensor"]
    end

    INIT_GRAPH --> INPUTS
    INPUTS --> LAYER_NORM --> ATTENTION --> FLASH_ATTENTION --> FFN
    FFN --> LAYER_NORM
    FFN --> OUTPUT_LAYER --> LOGITS
```

**Graph input abstractions include:**

- `llm_graph_input_embd`: Handles input token IDs and raw embedding vectors. [src/llama-graph.h:108-140]()
- `llm_graph_input_pos`: Handles token position inputs supporting different RoPE dimensionality (e.g., M-RoPE). [src/llama-graph.h:159-171]()
- `llm_graph_input_out_ids`: Tracks output token indices for efficient logits extraction. [src/llama-graph.h:217-219]()

**Sources:** [src/llama-graph.cpp](), [src/llama-graph.h](), [src/llama-arch.cpp]()

---

## Token Generation Loop

The core generation proceeds as:

- Prepare the input batch (`llama_batch`) with tokens to be decoded.
- Call `llama_decode` to execute the computation graph for new tokens, updating context state.
- Retrieve logits for each sequence from `llama_context`.
- Use `llama_sampler` to apply sampling methods (temperature, top-p, grammar constraints) and pick the next token.
- Append selected tokens, update KV cache, loop until generation end.

```mermaid
graph TB
    subgraph "Token Generation Loop"
        INPUT_BATCH["llama_batch input tokens"]
        DECODE["llama_decode(graph computation)"]
        LOGITS["Retrieve logits for sequences"]
        
        subgraph "Sampling (llama_sampler)"
            TEMPERATURE["Apply Temperature"]
            TOPP["Apply Top-k / Top-p / Min-p"]
            GRAMMAR["Apply Grammar Constraints"]
            SAMPLE_TOKEN["Sample next token"]
        end
    end

    INPUT_BATCH --> DECODE --> LOGITS --> TEMPERATURE --> TOPP --> GRAMMAR --> SAMPLE_TOKEN
    SAMPLE_TOKEN --> INPUT_BATCH
```

Key functions and components involved:

- `llama_decode`: Processes the batched tokens with the graph and executes the forward pass [src/llama.cpp:120-140]().
- `llama_sampler_sample`: Samples the next tokens based on logits and sampling parameters [src/llama-sampler.cpp]().
- `llama_kv_cache_seq_rm` and `llama_kv_cache_seq_add`: Manage KV cache sequence removal and token position shifting to support dynamic context management like "SmartContext" and "ContextShift" [src/llama-kv-cache.cpp:130-140]().

**Sources:** [src/llama-context.cpp:123-135](), [src/llama-sampler.cpp](), [src/llama-kv-cache.cpp:120-180]()

---

## Integration with KoboldCpp

KoboldCpp interacts with llama.cpp primarily via a C-compatible API layer defined in `expose.h` and implemented in `expose.cpp`. The integration flows as follows:

```mermaid
graph TB
    subgraph "KoboldCpp Python and Adapter Layer"
        PYTHON["koboldcpp.py (Python FFI wrapper)"]
        EXPOSE["expose.cpp (C API layer)"]
    end

    subgraph "Llama.cpp Inference Engine"
        LMODEL["llama_model"]
        LCTX["llama_context"]
        LBATCH["llama_batch"]
    end

    PYTHON -->|"ctypes FFI calls"| EXPOSE
    EXPOSE -->|"Load model"| LMODEL
    EXPOSE -->|"Create context"| LCTX
    EXPOSE -->|"Run inference"| LBATCH
```

Commonly used adapter functions include:

- `load_model_llama()` — wraps model loading and context initialization.
- `llama_decode()` — responsible for encoding/decoding token batches.
- KV cache management functions for pruning or shifting cached states to optimize memory usage.

This layered architecture provides safe interoperability, allowing KoboldCpp’s multi-modal and multi-backend system to harness llama.cpp’s efficient core.

**Sources:** [common/common.cpp](), [src/llama.cpp](), [include/llama.h]()

---

## Performance Optimizations

Several key performance optimizations in llama.cpp enhance inference speed and scalability:

| Optimization                  | Code Entity                           | Description                                                   |
|-------------------------------|-------------------------------------|---------------------------------------------------------------|
| **Flash Attention**            | `LLAMA_FLASH_ATTN_TYPE` enum         | Uses optimized kernels for reduced memory copy and latency. [src/llama.cpp:61-71]() |
| **Graph Reuse**                | `can_reuse()` method                | Caches computation graphs and reuses them between batches if input shapes match. [src/llama-graph.cpp:80-98]() |
| **KV Cache Shifting ("ContextShift")** | `llama_kv_cache_seq_add()`       | Adjusts token position offsets in KV cache to extend context with minimal copy. [src/llama-kv-cache.cpp:130-140]() |
| **Micro-Batching**             | `llama_ubatch`                      | Splits large batches into smaller micro-batches for backend efficiency. [src/llama-batch.h]() |

These optimizations reduce memory bandwidth, backend recomputation, and improve latency, enabling KoboldCpp to support large context windows and complex generation scenarios effectively.

**Sources:** [src/llama-graph.cpp](), [src/llama-kv-cache.cpp](), [src/llama-context.cpp]()

---

# Summary

The llama.cpp inference engine is the core workhorse for KoboldCpp’s text generation capabilities. It robustly handles model loading, context management, batching, and efficient token generation through optimized graph construction and GPU/CPU hardware backends. Its APIs (`llama_model`, `llama_context`, `llama_batch`) expose flexible, performant primitives that the KoboldCpp adapters leverage to provide comprehensive multi-modal AI services.

---

# References

- `llama_model`, `llama_context`, `llama_batch` types and APIs: [include/llama.h:60-130](), [src/llama-context.h:40-135]()
- Model loading and parameters: [src/llama-model-loader.cpp](), [src/llama-hparams.cpp](), [src/llama-vocab.cpp]()
- Context and batching: [src/llama-context.cpp](), [src/llama-batch.cpp]()
- Graph construction: [src/llama-graph.cpp](), [src/llama-arch.cpp]()
- KV cache management: [src/llama-kv-cache.cpp](), [src/llama-kv-cache.h]()
- Sampling and generation: [src/llama-sampler.cpp](), [common/sampling.cpp]()
- Integration with KoboldCpp: [common/common.cpp](), [src/llama.cpp]()

**Sources:** [src/llama.cpp](), [src/llama-context.cpp](), [src/llama-graph.cpp](), [src/llama-kv-cache.cpp](), [src/llama-batch.cpp](), [include/llama.h](), [common/common.cpp]()

---

# Page: GGML Tensor Library

# GGML Tensor Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-alloc.h](ggml/include/ggml-alloc.h)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [ggml/src/ggml.c](ggml/src/ggml.c)
- [tools/rpc/rpc-server.cpp](tools/rpc/rpc-server.cpp)

</details>



The GGML Tensor Library is the foundational component of the KoboldCpp system that provides efficient tensor operations tailored for AI inference. It implements a minimalistic approach to machine learning operations focusing on memory efficiency, performance, and hardware abstraction. This document explains the core architecture, data structures, computation graphs, the type system, memory allocation, and backend abstraction in GGML.

For detailed implementations of hardware-accelerated backends such as CUDA, Vulkan, Metal, and CPU SIMD optimizations, see the relevant hardware acceleration sections in the System Architecture.

---

## 1. Core Concepts and Overview

GGML offers:

- A set of tensor operations for neural network inference, including unary, binary, matrix, and special ops (e.g., RoPE, attention).
- Computation graphs representing tensor operations as directed acyclic graphs (DAGs).
- An extensible type system supporting multiple precisions and quantization schemes.
- Memory management via pre-allocated buffers and a custom allocator.
- Hardware abstraction using a backend interface to support CPU, GPU, and distributed execution.

The library defers actual computation until explicitly triggered, allowing users to define functions symbolically and then evaluate them efficiently multiple times.

### High-level Architecture with Core Code Entities

```mermaid
graph TD
    subgraph "ggml Core"
        ggml_tensor["ggml_tensor<br/>struct"] --> ggml_cgraph["ggml_cgraph<br/>computation graph"]
        ggml_tensor --> ggml_context["ggml_context<br/>memory pool"]
        
        ggml_cgraph --> ggml_backend["ggml_backend_t<br/>execution interface"]
        
        ggml_backend --> ggml_backend_cpu["ggml_backend_cpu<br/>ggml-cpu.cpp"]
        ggml_backend --> ggml_backend_cuda["ggml_backend_cuda<br/>ggml-cuda.cu"]
        ggml_backend --> ggml_backend_vulkan["ggml_backend_vulkan<br/>ggml-vulkan.cpp"]
        ggml_backend --> ggml_backend_metal["ggml_backend_metal<br/>ggml-metal.m"]
    end
    
    subgraph "Type System"
        ggml_type["ggml_type<br/>enum"] --> ggml_type_traits["ggml_type_traits<br/>struct"]
        ggml_type_traits --> type_traits_cpu["type_traits_cpu<br/>ggml-cpu.c"]
        
        ggml_type --> GGML_TYPE_F32["GGML_TYPE_F32"]
        ggml_type --> GGML_TYPE_Q4_K["GGML_TYPE_Q4_K"]
        ggml_type --> GGML_TYPE_IQ4_XS["GGML_TYPE_IQ4_XS"]
    end
    
    subgraph "Operations"
        ggml_op["ggml_op<br/>enum"] --> ggml_compute_forward["ggml_compute_forward_*<br/>ops.cpp"]
        ggml_op --> GGML_OP_MUL_MAT["GGML_OP_MUL_MAT"]
        ggml_op --> GGML_OP_ROPE["GGML_OP_ROPE"]
        ggml_op --> GGML_OP_FLASH_ATTN_EXT["GGML_OP_FLASH_ATTN_EXT"]
    end
```

Sources:  
- [ggml/include/ggml.h:1-175]()  
- [ggml/src/ggml.c:1-270]()  
- [ggml/src/ggml-cpu/ggml-cpu.c:1-50]()

---

## 2. Tensor Structure and Memory Layout

### 2.1 Tensor Definition

The central data structure is `ggml_tensor`, which represents multi-dimensional arrays (up to 4D) with a particular data type and layout. Tensors store metadata about dimensions, strides, type, and operation relationships to enable lazy computation and differentiation.

```mermaid
classDiagram
    class ggml_tensor {
        +enum ggml_type type
        +struct ggml_backend_buffer* buffer
        +int64_t ne[4]
        +size_t nb[4]
        +enum ggml_op op
        +int32_t op_params[16]
        +int32_t flags
        +struct ggml_tensor* src[2]
        +struct ggml_tensor* view_src
        +size_t view_offs
        +void* data
        +char name[32]
        +void* extra
    }
    
    class ggml_backend_buffer {
        +ggml_backend_buffer_i iface
        +ggml_backend_buffer_type_t buft
        +void* context
        +size_t size
    }
    
    ggml_tensor --> ggml_backend_buffer : "tensor data stored in"
```

Key points:

- `type`: Data type of tensor elements, from basic float32 to compact quantized formats.  
- `ne[4]`: Number of elements per dimension.  
- `nb[4]`: Stride (in bytes) per dimension, enabling non-contiguous views (transpose, permute) without data copying.  
- `buffer`: Backend memory buffer owning the tensor's data.  
- `op` and `src[]`: Indicate the tensor’s derivation from computation, forming the edges in the computation graph.  
- `data`: Pointer (offset) to actual data in `buffer`.  
- Naming and extra fields are for identification and additional metadata.

This layout allows flexible, memory-efficient tensor manipulation with metadata-driven views.

Sources:  
- [ggml/include/ggml.h:112-148]()  
- [ggml/include/ggml.h:218-223]()  
- [ggml/src/ggml-backend.cpp:87-101]()

### 2.2 Memory Management

GGML allocates tensor descriptors in a contiguous arena (the context memory pool) and tensor data in backend device buffers (CPU, GPU, etc).

```mermaid
graph TD
    subgraph "Context Layer"
        ggml_init["ggml_init()<br/>initialize ggml_context"] --> ggml_context["ggml_context"]
        ggml_context --> mem_buffer["pre-allocated memory buffer"]
        ggml_context --> tensor_descriptors["tensor structs (ggml_tensor)"]
        
        ggml_new_tensor["ggml_new_tensor_*()<br/>alloc tensor descriptor"] --> ggml_context
    end
    
    subgraph "Backend Buffer Layer"
        ggml_backend_buffer_alloc["ggml_backend_buft_alloc_buffer()<br/>allocate device buffer"] --> ggml_backend_buffer["ggml_backend_buffer_t"]
        ggml_backend_buffer --> device_memory["physical device memory"]
        
        ggml_tallocr_alloc["ggml_tallocr_alloc()<br/>alloc tensor data in buffer"] --> ggml_tensor_data["ggml_tensor->data points here"]
    end
    
    subgraph "Alignment"
        ggml_aligned_malloc["platform-specific aligned malloc"] --> alignment_size["Memory aligned to 16 or 32 bytes"]
        ggml_aligned_free["aligned free()"] --> alignment_size
    end
    
    ggml_tensor_data --> ggml_backend_buffer
```

Highlights:

- `ggml_init()` sets up a `ggml_context` with a fixed-size memory buffer for tensor allocs. The user controls buffer size at creation.  
- Tensor data allocations inside backend buffers are aligned (`TENSOR_ALIGNMENT`, typically 32 bytes) for optimal SIMD and mmap compatibility.  
- `ggml_tallocr_alloc()` performs simple linear allocation (“tallocr” = tensor arena allocator) inside a buffer to avoid expensive malloc calls at runtime.  
- Backend buffers are allocated via `ggml_backend_buft_alloc_buffer()` and managed through a backend-agnostic interface.  
- The design enables zero-copy transposes or views and supports quantized tensor storage with specialized layouts.

Sources:  
- [ggml/src/ggml.c:297-351]()  
- [ggml/include/ggml.h:232-235]()  
- [ggml/src/ggml-impl.h:44-46]()  
- [ggml/src/ggml-alloc.c:60-92]()

---

## 3. Type System and Quantization

GGML supports native FP32, FP16, BF16, and multiple quantized types targeting efficient neural network weight storage.

### 3.1 Supported Types

| Type Constant         | Block Size | Type Size       | Description                                   |
|----------------------|------------|-----------------|-----------------------------------------------|
| `GGML_TYPE_F32`        | 1          | 4 bytes         | 32-bit IEEE float                              |
| `GGML_TYPE_F16`        | 1          | 2 bytes         | 16-bit IEEE float                              |
| `GGML_TYPE_BF16`       | 1          | 2 bytes         | Brain Floating Point, alternate FP16          |
| `GGML_TYPE_Q4_0`       | 32         | 18 bytes        | 4-bit quantized with 32 elements per block    |
| `GGML_TYPE_Q4_1`       | 32         | 20 bytes        | 4-bit quantized with per-block offset          |
| `GGML_TYPE_Q5_0`       | 32         | 22 bytes        | 5-bit quantized                                |
| `GGML_TYPE_Q8_0`       | 32         | 34 bytes        | 8-bit quantized                                |
| `GGML_TYPE_Q2_K`       | 256        | 82 bytes        | K-quant 2-bit with 256 elements super-block   |
| `GGML_TYPE_Q4_K`       | 256        | 144 bytes       | K-quant 4-bit with 256 elements super-block   |
| `GGML_TYPE_IQ2_XXS`    | 256        | 66 bytes        | Improved 2-bit quant (extreme small)           |
| `GGML_TYPE_IQ4_XS`     | 256        | 136 bytes       | Improved 4-bit quant (extra small)              |

K-quant types subdivide tensors into large super-blocks (256 elements) for better quality and more efficient SIMD computation. Improved Quantization (IQ) variants optimize storage further for perplexity reduction.

Sources:  
- [ggml/include/ggml.h:357-397]()  
- [ggml/src/ggml-cpu/ggml-cpu.c:208-383]()

### 3.2 Type Traits System

GGML defines type traits to encapsulate properties and operations for each data type. It includes conversion functions and optimized vector dot products.

```mermaid
graph TD
    subgraph "struct ggml_type_traits"
        traits["ggml_type_traits[]"] --> type_name["const char* name"]
        traits --> blck_size["elements_per_block"]
        traits --> type_size["bytes_per_block"]
        traits --> is_quantized["is_quantized flag"]
        traits --> to_float["dequant function"]
        traits --> from_float["quant function"]
    end
    
    subgraph "struct ggml_type_traits_cpu"
        traits_cpu["ggml_type_traits_cpu[] in ggml-cpu.c"] --> from_float_cpu["from_float function pointer"]
        traits_cpu --> vec_dot["vec_dot dot-product function pointer"]
        traits_cpu --> vec_dot_type["dot product result type"]
        traits_cpu --> nrows["processing rows per batch"]
    end
    
    subgraph "Usage"
        ggml_type_size["ggml_type_size()"] --> traits
        ggml_row_size["ggml_row_size()"] --> traits
        ggml_nbytes["ggml_nbytes()"] --> traits
        
        ggml_compute_forward_mul_mat["ggml_compute_forward_mul_mat()"] --> traits_cpu
    end
```

- `ggml_type_traits_cpu` provides CPU-specific implementations of `from_float`, `vec_dot`, and related functions.  
- Dot product implementations enable optimized SIMD code paths depending on data type.  
- The number of rows processed together (`nrows`) is used to batch matrix multiplication efficiently.

Sources:  
- [ggml/src/ggml.c:590-861]()  
- [ggml/src/ggml-cpu/ggml-cpu.c:208-383]()  
- [ggml/include/ggml-cpu.h:116-121]()

---

## 4. Computation System

### 4.1 Computation Graph

GGML represents tensor computation as a directed acyclic graph (DAG) via `struct ggml_cgraph`. Each tensor resulting from an operation is a node with edges to its operands, enabling graph traversal, optimization, and backpropagation.

```mermaid
classDiagram
    class ggml_cgraph {
        +int size
        +int n_nodes
        +int n_leafs
        +struct ggml_tensor** nodes
        +struct ggml_tensor** grads
        +struct ggml_tensor** grad_accs
        +struct ggml_tensor** leafs
        +struct ggml_hash_set visited_hash_set
        +enum ggml_cgraph_eval_order order
    }
    
    class ggml_tensor {
        +enum ggml_type type
        +enum ggml_op op
        +struct ggml_tensor* src[2]
        +void* data
    }
    
    ggml_cgraph --> ggml_tensor : nodes
    ggml_cgraph --> ggml_tensor : leafs
    ggml_tensor --> ggml_tensor : src dependencies
```

Construction:

- `ggml_new_graph()` allocates a graph struct.  
- `ggml_build_forward_expand()` recursively adds tensors to the graph, managing dependency order.  
- Graph stores leaf nodes (inputs) and interior nodes (computed tensors).  
- Cycle detection uses a hash set of visited tensors to prevent loops.

Source:  
- [ggml/src/ggml-impl.h:210-230]()  
- [ggml/include/ggml.h:61-74]()

### 4.2 Supported Operations

Operations are defined by `enum ggml_op` and include unary, binary, matrix multiplication, attention, and special operators. Each implements forward and backward computation suitable for autodiff.

| Operation Category | Examples                                 | Backend Implementation                          |
|--------------------|------------------------------------------|------------------------------------------------|
| Unary              | `GGML_OP_ABS`, `GGML_OP_TANH`, `GGML_OP_RELU`, `GGML_OP_SILU` | `ggml_compute_forward_unary()` (ops.cpp)        |
| Binary             | `GGML_OP_ADD`, `GGML_OP_SUB`, `GGML_OP_MUL`, `GGML_OP_DIV`    | `ggml_compute_forward_add()`, etc. (ops.cpp)    |
| Matrix             | `GGML_OP_MUL_MAT`, `GGML_OP_OUT_PROD`                         | `ggml_compute_forward_mul_mat()` (ops.cpp)      |
| Attention          | `GGML_OP_FLASH_ATTN_EXT`, `GGML_OP_FLASH_ATTN_BACK`           | Specialized CUDA/Vulkan/CPU kernels              |
| RoPE               | `GGML_OP_ROPE`, `GGML_OP_ROPE_BACK`                          | `ggml_compute_forward_rope()`                     |
| Shape              | `GGML_OP_RESHAPE`, `GGML_OP_VIEW`, `GGML_OP_PERMUTE`          | Metadata-only ops used to define tensor views    |

Some operators (reshape, view) are zero-cost and affect only metadata.

Sources:  
- [ggml/include/ggml.h:435-532]()  
- [ggml/src/ggml-cpu/ops.h:30-94]()  
- [ggml/src/ggml-impl.h:90-101]()

### 4.3 Computation Flow

The computation flow in GGML enables graph evaluation and hardware dispatch:

```mermaid
graph TD
    subgraph Graph Construction
        ggml_init["ggml_init()<br/>create context"] --> ggml_new_tensor["ggml_new_tensor_*()"]
        ggml_new_tensor --> ggml_op_tensor["Operations (add, mul, etc.)"]
        ggml_op_tensor --> ggml_build_expand["ggml_build_forward_expand()"]
    end
    
    subgraph Backend Execution
        ggml_backend_graph_compute["ggml_backend_graph_compute()"] --> ggml_backend_graph_plan["ggml_backend_graph_plan_create()"]
        ggml_backend_graph_plan --> ggml_backend_plan_compute["ggml_backend_graph_plan_compute()"]
        ggml_backend_plan_compute --> backend_specific["Backend-specific"]
        backend_specific --> ggml_backend_cpu_compute["ggml_backend_cpu_graph_compute()"]
    end
    
    subgraph CPU Execution
        ggml_backend_cpu_graph_compute --> ggml_graph_compute["ggml_graph_compute()"]
        ggml_graph_compute --> ggml_compute_forward["ggml_compute_forward_*() implementations"]
    end
    
    ggml_build_expand --> ggml_backend_graph_compute
```

Execution steps:

- Graph construction lazily defines computation via tensors and ops.  
- Backend-agnostic `ggml_backend_graph_compute()` plans and schedules execution.  
- Backend-specific compute functions run nodes; for CPU the main driver is `ggml_graph_compute()`, invoking operation implementations.  
- Parallelism and synchronization details are backend-dependent.

Sources:  
- [ggml/src/ggml-cpu/ggml-cpu.cpp:130-191]()  
- [ggml/src/ggml-backend.cpp:33-339]()

---

## 5. Backend System

### 5.1 Backend Architecture

GGML abstracts hardware and memory via the `ggml_backend` interface, allowing multiple backends that implement buffer allocation, tensor copy, graph execution, and synchronization.

```mermaid
graph TD
    subgraph "Backend Interface"
        ggml_backend_i["struct ggml_backend_i (vtable)"] --> get_name["get_name()"]
        ggml_backend_i --> graph_compute["graph_compute()"]
        ggml_backend_i --> supports_op["supports_op()"]
    end
    
    subgraph "Backend Implementations"
        ggml_backend_cpu_init["ggml_backend_cpu_init()<br/>(ggml-cpu.cpp)"] --> ggml_backend_cpu_i["ggml_backend_cpu_i"]
        ggml_backend_cuda_init["ggml_backend_cuda_init()"] --> ggml_backend_cuda_i["ggml_backend_cuda_i"]
        ggml_backend_vulkan_init["ggml_backend_vulkan_init()"] --> ggml_backend_vulkan_i["ggml_backend_vulkan_i"]
        ggml_backend_metal_init["ggml_backend_metal_init()"] --> ggml_backend_metal_i["ggml_backend_metal_i"]
    end
    
    subgraph "Registry"
        ggml_backend_registry["ggml_backend_registry"] --> register_backend["register_backend() calls"]
        register_backend --> ggml_backend_cpu_reg["ggml_backend_cpu_reg()"]
        register_backend --> ggml_backend_cuda_reg["..."]
    end
```

The backend is responsible for:

- Buffer management (allocation, free, clearing) for tensor data.  
- Execution plan and compute graph execution.  
- Data transfer asynchronously or synchronously.  
- Supporting or offloading specific tensor ops.  

The registry keeps track of all available backends and devices for selection at runtime.

Sources:  
- [ggml/src/ggml-backend-impl.h:61-99]()  
- [ggml/include/ggml-backend.h:24-62]()  
- [ggml/src/ggml-backend-reg.cpp:111-167]()  
- [ggml/src/ggml-backend.cpp:33-216]()

### 5.2 CPU Backend

The CPU backend is the default implementation and uses multi-threading and SIMD operations:

- Uses `ggml_threadpool` to parallelize computations across CPU cores.  
- Supports NUMA-aware memory allocation for optimal multi-socket CPU usage.  
- Contains SIMD-optimized kernels for matrix multiplication, dot products, and quantization decoding.  
- Provides implementations of all core tensor operations.

Key structures:

- `ggml_backend_cpu_context`: Backend state including thread pool, work buffers, and abort callbacks.  
- Uses a graph planner (`ggml_graph_plan`) to generate an optimized schedule for execution.

Typical flow:

1. Create CPU backend with `ggml_backend_cpu_init()`.  
2. Allocate backend buffers and assign `ggml_tensor->data` pointers.  
3. Plan graph with `ggml_backend_cpu_graph_plan_create()`.  
4. Execute graph plan with `ggml_backend_cpu_graph_plan_compute()`.  
5. Synchronize and free resources.

Sources:  
- [ggml/src/ggml-cpu/ggml-cpu.cpp:42-210]()  
- [ggml/include/ggml-cpu.h:10-131]()  

---

## 6. Performance Optimizations

### 6.1 SIMD Vectorization

Modern CPU and GPU architectures use SIMD instructions to accelerate tensor computations.

- **x86 SIMD**: Uses AVX2, AVX512 intrinsics for floating-point and quantized ops.  
- **ARM SIMD**: Uses NEON and SVE for efficient vector instructions on ARM devices.  
- **Dot Products and Matrix Multiply**: Use specialized SIMD kernels that process multiple elements/rows per iteration.  
- Quantized data formats are decoded or packed efficiently during computation.

The CPU backend's `ggml_type_traits_cpu` holds function pointers to these SIMD implementations.

Sources:  
- [ggml/include/ggml-cpu.h:81-109]()  
- [ggml/src/ggml-cpu/ggml-cpu.c:208-383]()  

### 6.2 Memory Alignment

Proper alignment is crucial for SIMD instructions and memory access efficiency:

- `TENSOR_ALIGNMENT` is typically 32 bytes to satisfy mmap and SIMD constraints.  
- `CACHE_LINE_SIZE` is usually 64 bytes to avoid false sharing in multi-threaded execution.  
- Allocators ensure buffers are aligned with these requirements for consistent performance.

Sources:  
- [ggml/src/ggml-impl.h:44]()  
- [ggml/src/ggml-cpu/ggml-cpu.c:54-61]()  

---

## 7. Key Architecture Components: `ggml_context`, `ggml_cgraph`, `ggml_backend`, and `scheduler`

The architecture is defined by several key abstractions:

- **`ggml_context`**: The user-visible abstraction representing the memory allocator and tensor descriptor storage. It manages a pre-allocated memory arena for tensors.  
- **`ggml_cgraph`**: Represents the computation graph built from tensor operations. It manages dependencies and execution order.  
- **`ggml_backend_t`**: Abstract interface for backend hardware devices implementing tensor buffers, execution, and synchronization. Concrete backends include CPU, CUDA, Vulkan, Metal, and RPC.  
- **Scheduler and Graph Planner**: For each graph, backends create an execution plan (e.g., `ggml_backend_graph_plan_t`) that schedules parallel and sequential operations optimized for the target device.

![Natural Language to Code Entity Mapping](https://fake.url)

```mermaid
graph TD
    NL_Context["Natural Language: Memory Context"] --> ggml_context["Code Entity: ggml_context (struct)"]
    NL_CompGraph["Natural Language: Computation Graph"] --> ggml_cgraph["Code Entity: ggml_cgraph (struct)"]
    NL_Backend["Natural Language: Backend"] --> ggml_backend_t["Code Entity: ggml_backend_t (interface)"]
    NL_Scheduler["Natural Language: Scheduler"] --> ggml_backend_graph_plan_t["Code Entity: ggml_backend_graph_plan_t"]
```

This mapping allows users to correlate terminology and concepts in the codebase:

- The `ggml_context` manages memory buffers and tensor metadata.  
- The `ggml_cgraph` holds the tensor operations graph.  
- The `ggml_backend_t` abstracts hardware details (e.g., CPU backend in `ggml-cpu.cpp`).  
- The scheduler plans execution to efficiently utilize hardware threads or GPU queues.

Sources:  
- [ggml/include/ggml.h:35-90]()  
- [ggml/include/ggml-backend.h:20-113]()  
- [ggml/src/ggml-cpu/ggml-cpu.cpp:99-211]()  
- [ggml/src/ggml-backend.cpp:88-210]()

---

## Summary

GGML is a lightweight tensor computation library designed for efficient and flexible AI inference. Its architecture features:

- A tensor system supporting multi-dimensional, quantized data types with flexible strides and memory alignment.  
- Lazily constructed computation graphs representing tensor operations as DAGs for efficient evaluation.  
- A modular backend system enabling execution on CPUs and GPUs with hardware-specific optimizations.  
- An allocator system managing tensor buffers with strict alignment and minimal overhead.

Its design balances simplicity, extensibility, and performance, forming the computational core of KoboldCpp’s inference engines.

---

Sources:  
- [ggml/include/ggml.h:1-180]()  
- [ggml/src/ggml.c:1-270]()  
- [ggml/src/ggml-cpu/ggml-cpu.c:1-241]()  
- [ggml/src/ggml-backend.cpp:1-216]()  
- [ggml/src/ggml-impl.h:1-229]()  
- [ggml/src/ggml-alloc.c:1-192]()  
- [ggml/src/ggml-cpu/ggml-cpu.cpp:1-211]()

---

# Page: Backend Registry and Selection

# Backend Registry and Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-alloc.h](ggml/include/ggml-alloc.h)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [tools/rpc/rpc-server.cpp](tools/rpc/rpc-server.cpp)

</details>



This page documents the backend abstraction layer in KoboldCpp, explaining how hardware acceleration backends are registered, discovered, scored, and selected at runtime. The backend system allows a single binary to support multiple hardware platforms (CPU, CUDA, Vulkan, Metal, HIP, etc.) without recompilation.

---

## System Purpose and Architecture

The backend registry system, primarily implemented in `ggml_backend_registry` (singleton), provides a unified interface for managing hardware acceleration across various platforms. It supports:

- **Static Registration**: Backends compiled into the library register themselves automatically at startup, based on compile-time `GGML_USE_*` flags.
- **Dynamic Registration**: Loading external backend implementations from shared library plugins during runtime.
- **Device Enumeration**: Listing and querying all available devices from all registered backends.
- **Automatic Backend Selection**: Selects the best available backend automatically following priority: **GPU (discrete) → iGPU (integrated GPU) → CPU**.

This design ensures KoboldCpp can flexibly run on various hardware setups and extend to new backends without core recompilation.

Sources: [ggml/src/ggml-backend-reg.cpp:115-175](), [ggml/src/ggml-backend-reg.cpp:220-248]()

---

## Backend Registry Data Structures

The backend registry aggregates all registered backends and their corresponding devices, providing a flat device list.

```mermaid
graph TB
    Registry["ggml_backend_registry"]
    Backends["std::vector&lt;ggml_backend_reg_entry&gt; backends"]
    Devices["std::vector&lt;ggml_backend_dev_t&gt; devices"]

    BackendEntry["ggml_backend_reg_entry"]
    RegType["ggml_backend_reg_t reg"]
    Handle["dl_handle_ptr handle"]

    BackendReg["ggml_backend_reg"]
    ApiVersion["api_version"]
    Interface["ggml_backend_reg_i iface"]
    GetName["get_name()"]
    DevCount["get_device_count()"]
    GetDevice["get_device(index)"]

    Registry --> Backends
    Registry --> Devices
    Backends --> BackendEntry
    BackendEntry --> RegType
    BackendEntry --> Handle
    RegType --> BackendReg
    BackendReg --> ApiVersion
    BackendReg --> Interface
    Interface --> GetName
    Interface --> DevCount
    Interface --> GetDevice
```

**Components:**

- `backends`: List of backend registrations, each associated with a dynamic library handle (may be `nullptr` for statically linked backends).
- `devices`: Flattened list of devices available from all registered backends for easy global enumeration.
  
When registering a backend, its devices are enumerated and appended to `devices`.

Sources: [ggml/src/ggml-backend-reg.cpp:110-117](), [ggml/src/ggml-backend-reg.cpp:186-205]()

---

## Static Backend Registration

Backends compiled into the binary register themselves automatically during the static initialization of the `ggml_backend_registry` singleton instance. This occurs in the registry constructor, which calls individual backend registration functions under respective compile-time flags `GGML_USE_*`.

### Registration Order and Backend Priority

The order of registration influences device enumeration and selection priority, with heavier-accelerated backends typically registered first to get precedence.

| Priority | Backend     | Compile Flag           | Registration Function         |
|----------|-------------|-----------------------|------------------------------|
| 1        | CUDA        | `GGML_USE_CUDA`       | `ggml_backend_cuda_reg()`    |
| 2        | Metal       | `GGML_USE_METAL`      | `ggml_backend_metal_reg()`   |
| 3        | SYCL        | `GGML_USE_SYCL`       | `ggml_backend_sycl_reg()`    |
| 4        | Vulkan      | `GGML_USE_VULKAN`     | `ggml_backend_vk_reg()`      |
| 5        | WebGPU      | `GGML_USE_WEBGPU`     | `ggml_backend_webgpu_reg()`  |
| 6        | ZDNN        | `GGML_USE_ZDNN`       | `ggml_backend_zdnn_reg()`    |
| 7        | VirtGPU     | `GGML_USE_VIRTGPU_FRONTEND` | `ggml_backend_virtgpu_reg()` |
| 8        | OpenCL      | `GGML_USE_OPENCL`     | `ggml_backend_opencl_reg()`  |
| 9        | ZenDNN      | `GGML_USE_ZENDNN`     | `ggml_backend_zendnn_reg()`  |
| 10       | Hexagon     | `GGML_USE_HEXAGON`    | `ggml_backend_hexagon_reg()` |
| 11       | CANN        | `GGML_USE_CANN`       | `ggml_backend_cann_reg()`    |
| 12       | BLAS        | `GGML_USE_BLAS`       | `ggml_backend_blas_reg()`    |
| 13       | RPC         | `GGML_USE_RPC`        | `ggml_backend_rpc_reg()`     |
| 14       | CPU         | `GGML_USE_CPU`        | `ggml_backend_cpu_reg()`     |

> Note: The Vulkan backend can be disabled dynamically at runtime by setting the environment variable `GGML_DISABLE_VULKAN`. If set, Vulkan will not be registered despite being compiled in.

Example:

```cpp
#ifdef GGML_USE_VULKAN
if (getenv("GGML_DISABLE_VULKAN") == nullptr) {
    register_backend(ggml_backend_vk_reg());
} else {
    GGML_LOG_DEBUG("Vulkan backend disabled by environment variable\n");
}
#endif
```

Sources: [ggml/src/ggml-backend-reg.cpp:115-175](), [ggml/src/ggml-backend-reg.cpp:131-135]()

---

## Dynamic Backend Loading

The backend registry supports loading backends dynamically at runtime from shared libraries (DLLs or `.so`).

### Workflow for Loading a Backend

```mermaid
flowchart TD
    Start["Call load_backend(path)"]
    DL["dl_load_library(path)"]
    ScoreSym["dl_get_sym('ggml_backend_score')"]
    ScoreCheck{"score_fn() > 0 ?"}
    InitSym["dl_get_sym('ggml_backend_init')"]
    InitCall["backend_init_fn()"]
    ApiVerify{"reg->api_version == GGML_BACKEND_API_VERSION?"}
    Register["register_backend(reg, handle)"]
    FailDL["Return nullptr"]
    FailApi["Log API mismatch\nReturn nullptr"]
    FailScore["Return nullptr"]

    Start --> DL
    DL -->|handle valid| ScoreSym
    DL -->|handle null| FailDL
    ScoreSym -->|exists| ScoreCheck
    ScoreSym -->|missing| InitSym
    ScoreCheck -->|Yes| InitSym
    ScoreCheck -->|No| FailScore
    InitSym -->|exists| InitCall
    InitSym -->|null| FailDL
    InitCall --> ApiVerify
    ApiVerify -->|Yes| Register
    ApiVerify -->|No| FailApi
```

Each backend shared library exports:

- `ggml_backend_score()`: Returns an integer reflecting the backend suitability on the current hardware/environment.
- `ggml_backend_init()`: Initializes the backend and returns a `ggml_backend_reg_t` struct with backend info and device handles.

The registry loads backends using these symbols, verifies API version compatibility, and registers the backend and its devices if valid.

### Loading Multiple Backends

The registry also provides:

- `ggml_backend_load_best(name)`: Attempts to load the best version of a backend by name across available libraries.
- `ggml_backend_load_all()`: Searches predefined directories and loads all matching backend libraries.

Sources: [ggml/src/ggml-backend-reg.cpp:220-248](), [ggml/src/ggml-backend-reg.cpp:455-535]()

---

## Device Enumeration and Selection

The backend registry flattens devices from all backends, enabling unified queries.

### Device Enumeration API

| Function                   | Return Type          | Description                           |
|----------------------------|---------------------|-------------------------------------|
| `ggml_backend_dev_count()`  | `size_t`             | Total number of devices registered  |
| `ggml_backend_dev_get(i)`   | `ggml_backend_dev_t` | Returns device at global index `i`  |
| `ggml_backend_dev_by_name(name)` | `ggml_backend_dev_t` | Finds device by string name, e.g. `"CUDA0"` |
| `ggml_backend_dev_by_type(type)` | `ggml_backend_dev_t` | Finds first device matching provided device type like GPU or CPU |

Each device knows its backend, name, description, and capabilities.

### Automatic Backend Selection Logic

The recommended method to pick the best backend is `ggml_backend_init_best()`. It prioritizes devices based on type:

```mermaid
flowchart TD
    Start["ggml_backend_init_best()"] --> SearchGPU["Find device with type GGML_BACKEND_DEVICE_TYPE_GPU (Discrete GPU)"]
    SearchGPU -->|Found| InitGPU["Initialize GPU backend"]
    SearchGPU -->|Not found| SearchIGPU["Find device with type GGML_BACKEND_DEVICE_TYPE_IGPU (Integrated GPU)"]
    SearchIGPU -->|Found| InitIGPU["Initialize iGPU backend"]
    SearchIGPU -->|Not found| SearchCPU["Find device with type GGML_BACKEND_DEVICE_TYPE_CPU"]
    SearchCPU -->|Found| InitCPU["Initialize CPU backend"]
```

This device prioritization reflects the performance hierarchy typically expected on most systems.

Sources: [ggml/src/ggml-backend-reg.cpp:290-337](), [ggml/src/ggml-backend-reg.cpp:356-364]()

---

## Backend and Buffer Interfaces

Backends expose a structured set of interfaces abstracting hardware resources, memory allocation, tensor access, and graph execution. These interfaces are defined in `ggml-backend-impl.h` and `ggml-backend.h`.

### Key Interface Entities

| Entity                 | Type                     | Purpose                                                  |
|------------------------|--------------------------|----------------------------------------------------------|
| **Backend registration** | `ggml_backend_reg_t`      | Metadata and factory for backend and its devices          |
| **Device**             | `ggml_backend_dev_t`       | Hardware unit, implements device capabilities and backend creation |
| **Backend**            | `ggml_backend_t`           | Stream-like context for executing computation graphs and asynchronous operations |
| **Buffer Type**        | `ggml_backend_buffer_type_t` | Defines memory allocation strategies for buffers tied to devices |
| **Buffer**             | `ggml_backend_buffer_t`   | Concrete allocated memory region with methods for tensor storage/access |

### Interface Relations

```mermaid
classDiagram
    class ggml_backend_reg_t {
        +get_name()
        +get_device_count()
        +get_device(index)
    }
    class ggml_backend_dev_t {
        +get_name()
        +get_description()
        +get_memory()
        +get_type()
        +init_backend(params)
    }
    class ggml_backend_t {
        +graph_compute(graph)
        +graph_compute_async(graph)
        +synchronize()
        +set_tensor_async(...)
        +get_tensor_async(...)
    }
    class ggml_backend_buffer_type_t {
        +get_name()
        +alloc_buffer(size)
        +get_alignment()
        +get_max_size()
        +get_alloc_size(tensor)
        +is_host()
        +get_device()
    }
    class ggml_backend_buffer_t {
        +get_base()
        +get_size()
        +set_tensor()
        +get_tensor()
        +clear(value)
        +reset()
    }

    ggml_backend_reg_t "1" --> "many" ggml_backend_dev_t : owns
    ggml_backend_dev_t "1" --> "1" ggml_backend_t : creates
    ggml_backend_dev_t "1" --> "many" ggml_backend_buffer_type_t : provides
    ggml_backend_buffer_type_t "1" --> "many" ggml_backend_buffer_t : allocates
```

Sources: [ggml/src/ggml-backend-impl.h:17-129](), [ggml/include/ggml-backend.h:24-30]()

---

## Memory Allocation and Alignment

Backends implement memory management through buffer types and allocators (`ggml_tallocr`). Allocation accounts for hardware-specific alignment and size requirements.

### Buffer Type Allocation and Alignment

- `ggml_backend_buft_alloc_buffer()`: Allocate a buffer of given size.
- `ggml_backend_buft_get_alignment()`: Returns required buffer memory alignment (e.g., 256 bytes for CUDA).
- `ggml_backend_buft_get_max_size()`: Maximum allocatable buffer size (optional).
- `ggml_backend_buft_get_alloc_size()`: Returns the size required to allocate a tensor (may include padding or extra space).

### Tensor Allocation Example

The `ggml_tallocr` allocator manages linear allocations inside buffers, enforcing alignment:

```c
// Allocate tensor in buffer with proper alignment
enum ggml_status ggml_tallocr_alloc(struct ggml_tallocr * talloc, struct ggml_tensor * tensor);
```

Alignment is always a power of two, asserted at runtime.

Sources: [ggml/src/ggml-backend.cpp:34-79](), [ggml/include/ggml-alloc.h:14-23]()

---

## RPC Backend Support

The codebase also includes a Remote Procedure Call (RPC) backend interface, enabling backend computation to be offloaded over a network to remote GPU(s). This backend registers itself just like others under `GGML_USE_RPC`.

The RPC backend exports:
- `ggml_backend_rpc_reg()`: Returns the RPC backend registration.
- `ggml_backend_rpc_init(endpoint, device)`: Initializes a remote device backend by connecting to a server.
- `ggml_backend_rpc_buffer_type(endpoint, device)`: Returns buffer type handle for remote device.
- `ggml_backend_rpc_add_server(endpoint)`: Adds a server to the list of available RPC backends.

The RPC backend thus seamlessly integrates into the backend registry and device enumeration model.

Sources: [ggml/include/ggml-rpc.h:19-35](), [ggml/src/ggml-backend-reg.cpp:160-164](), [ggml/src/ggml-rpc/ggml-rpc.cpp:1-276]()

---

## Platform-Specific Considerations in Backend Loading

The registry implements platform-specific code to:

- Detect the executable path for resolving backend plugin search paths.
- Dynamically load backend shared libraries with appropriate naming (`ggml-*.dll` on Windows, `libggml-*.so` on UNIX).
- Perform environment-driven configurations (e.g., disabling Vulkan via envvar).

Key platform API usage includes:

| Platform | API/Method               |
|----------|--------------------------|
| Windows  | `GetModuleFileNameW`     |
| macOS    | `_NSGetExecutablePath`   |
| Linux/Unix | `readlink("/proc/self/exe")` |

Sources: [ggml/src/ggml-backend-reg.cpp:362-437]()

---

# Summary

The backend registry system in KoboldCpp provides a flexible, extensible way to manage heterogeneous compute backends ranging from CPU to remote RPC GPUs. Key aspects include:

- Static and dynamic backend registrations.
- Central device enumeration with transparent flattening of devices from all backends.
- Automatic backend selection prioritizing GPU hardware.
- Abstract interfaces for buffers, devices, and backends.
- Support for remote execution via an RPC backend registration.
- System-aware dynamic loading of backend shared libraries.

This modular architecture enables KoboldCpp to achieve high performance on diverse hardware while maintaining a unified code path.

---

# References and Sources

- Backend registry and static registration: [ggml/src/ggml-backend-reg.cpp:110-250]()
- Dynamic backend loading and scoring: [ggml/src/ggml-backend-reg.cpp:201-269](), [ggml/src/ggml-backend-reg.cpp:455-535]()
- Device enumeration and backend selection: [ggml/src/ggml-backend-reg.cpp:290-364]()
- Backend interfaces and buffer abstractions: [ggml/include/ggml-backend.h:20-113](), [ggml/src/ggml-backend-impl.h:10-130](), [ggml/src/ggml-backend.cpp:30-150]()
- RPC backend details: [ggml/include/ggml-rpc.h:19-35](), [ggml/src/ggml-rpc/ggml-rpc.cpp:1-276]()
- Platform-specific backend loading: [ggml/src/ggml-backend-reg.cpp:360-440]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [ggml/include/gguf.h](ggml/include/gguf.h)
- [ggml/src/gguf.cpp](ggml/src/gguf.cpp)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-impl.cpp](src/llama-impl.cpp)
- [src/llama-mmap.cpp](src/llama-mmap.cpp)
- [src/llama-mmap.h](src/llama-mmap.h)
- [src/llama-model-loader.cpp](src/llama-model-loader.cpp)
- [src/llama-model-loader.h](src/llama-model-loader.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-quant.cpp](src/llama-quant.cpp)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/models.h](src/models/models.h)
- [tools/quantize/quantize.cpp](tools/quantize/quantize.cpp)

</details>



Model Management in KoboldCpp encompasses the complete lifecycle of AI models—from their original source formats through conversion, persistent storage, and runtime loading. This includes support for multiple model formats, the GGUF binary format specification, conversion pipelines, quantization methods, and runtime model loading infrastructure.

For details on model inference after loading, please refer to [Text Generation Pipeline](#6). For hardware-specific acceleration and optimization, see [Hardware Acceleration](#5).

## Overview

KoboldCpp’s model management system operates across three major stages: source format ingestion and conversion, storage in the GGUF format, and runtime loading with allocation optimized for diverse hardware backends. This system supports an extensive range of LLM architectures, rich metadata, sophisticated tensor naming mappings, and various quantization schemes for memory and performance efficiency.

### Model Management Workflow

```mermaid
graph LR
    subgraph "Source Formats"
        HF["HuggingFace<br/>config.json<br/>model.safetensors"]
        ST["SafeTensors<br/>.safetensors files"]
        PT["PyTorch<br/>.bin files"]
    end
    
    subgraph "Conversion Layer"
        CONV["convert_hf_to_gguf.py<br/>ModelBase classes"]
        TMAP["TensorNameMap<br/>Architecture-specific mappings"]
        DEQUANT["Dequantization<br/>FP8, bitnet, GPTQ"]
        WRITER["GGUFWriter<br/>Binary serialization"]
    end
    
    subgraph "Storage Format"
        GGUF["GGUF Binary File<br/>header + metadata + tensors"]
        LEGACY["Legacy Formats<br/>GGJT variants"]
    end
    
    subgraph "Runtime Loading"
        LOADER["llama_model_loader<br/>Format & arch detection"]
        ARCH["load_arch()<br/>Identify architecture"]
        HPARAMS["load_hparams()<br/>Extract hyperparameters"]
        VOCAB["load_vocab()<br/>Tokenizer initialization"]
        TENSORS["load_tensors()<br/>Weight tensor loading"]
    end
    
    subgraph "Loaded Model"
        MODEL["llama_model<br/>In-memory structure"]
        BUFS["ggml_backend_buffer<br/>Hardware buffers"]
    end
    
    HF --> CONV
    ST --> CONV
    PT --> CONV
    
    CONV --> TMAP
    TMAP --> DEQUANT
    DEQUANT --> WRITER
    
    WRITER --> GGUF
    WRITER --> LEGACY
    
    GGUF --> LOADER
    LEGACY --> LOADER
    
    LOADER --> ARCH
    ARCH --> HPARAMS
    HPARAMS --> VOCAB
    VOCAB --> TENSORS
    
    TENSORS --> MODEL
    TENSORS --> BUFS
```

**Sources:** [convert_hf_to_gguf.py:1-171](), [src/llama-model.cpp:1-150](), [src/llama-model-loader.h:1-50]()

## Key Components

### Model Formats

KoboldCpp uses the GGUF (GGML Universal File) format as its primary model storage format. GGUF files embed model metadata, tensor layout, and raw weight data in a structured binary container optimized for rapid deserialization and hardware alignment.

Backward compatibility exists for legacy GGML formats (GGJT and variants), enabling broader model support. Additionally, source formats from the HuggingFace ecosystem such as SafeTensors and PyTorch `.bin` files are supported as conversion inputs.

For comprehensive format details, including GGUF layout and metadata keys, see [GGUF File Format Specification](#3.2). Legacy format support is covered under [Backward Compatibility and Legacy Support](#14).

**Sources:** [gguf-py/gguf/constants.py:10-134](), [src/llama-arch.h:10-167]()

### Conversion Pipeline

The conversion pipeline is orchestrated by the Python script `convert_hf_to_gguf.py`. It employs an extensible set of classes—rooted in `ModelBase`—to accommodate different architectures and source formats. This system handles tensor name remapping, dequantization of pre-quantized weights (e.g., BitNet, FP8, GPTQ), and serialization into GGUF.

- `ModelBase`: Abstract base converter class encapsulating shared logic [convert_hf_to_gguf.py:70-175]()
- Architecture-specific classes inherit to implement format peculiarities and tensor mapping [convert_hf_to_gguf.py:200-316]()
- `TensorNameMap`: Centralized mapping from source tensor names to standard GGUF tensor names, managing varied naming conventions across architectures [gguf-py/gguf/tensor_mapping.py:1-150]()
- `GGUFWriter`: Efficient binary file serializer with support for sharded output, metadata embedding, and tensor data alignment [gguf-py/gguf/gguf_writer.py:50-200]()

This pipeline improves compatibility and yields an optimized model file ready for runtime loading.

For details on workflow and internals, see [Model Conversion Pipeline](#3.3).

**Sources:** [convert_hf_to_gguf.py:53-175](), [gguf-py/gguf/tensor_mapping.py:1-100](), [gguf-py/gguf/gguf_writer.py:60-200]()

### Architecture Detection and Support

KoboldCpp supports over 100 distinctive model architectures identified by the `llm_arch` enumeration (`LLM_ARCH_*`). The architecture influences how tensor names are mapped, how hyperparameters are parsed, and which model class is instantiated at runtime.

- `llm_arch` enum lists architectures such as `LLM_ARCH_LLAMA`, `LLM_ARCH_QWEN2`, `LLM_ARCH_PHI3`, and many specialized variants [src/llama-arch.h:10-167]()
- Architecture names map to enums in `LLM_ARCH_NAMES` for string conversions [src/llama-arch.cpp:7-120]()
- `llama_model_mapping()` factory instantiates appropriate model classes based on architecture [src/llama-model.cpp:198-220]()

This architecture-driven approach enables uniform treatment of diverse models while accommodating their unique tensor layouts and hyperparameter sets.

```mermaid
graph TB
    ENUM["llm_arch (LLM_ARCH_LLAMA, LLAMA_ARCH_QWEN2, etc.)"]
    NAMES["LLM_ARCH_NAMES (string mappings)"]
    LOADER["llama_model::load_arch() - detect architecture"]
    VALIDATE["Tensor name pattern validation"]
    MODEL_CLASSES["src/models/*.cpp - architecture-specific model classes"]
    GRAPH_BUILD["llm_build_graph() - compile computation graph"]
    
    ENUM --> NAMES
    LOADER --> ENUM
    LOADER --> VALIDATE
    VALIDATE --> MODEL_CLASSES
    MODEL_CLASSES --> GRAPH_BUILD
```

For complete architecture support and model implementations, see [Supported Model Formats](#3.1).

**Sources:** [src/llama-arch.h:10-167](), [src/llama-arch.cpp:8-130](), [src/llama-model.cpp:198-220]()

### Runtime Model Loading

At runtime, models are loaded via a multi-step process:

- **Format Detection:** Using magic numbers and file metadata to identify GGUF or legacy formats
- **Architecture Identification:** Reading metadata keys (e.g., `general.architecture`) to select the proper model class
- **Hyperparameter Extraction:** Loading context length, embedding sizes, layer counts, quantization version, etc.
- **Vocabulary Initialization:** Loading tokenizer data and special tokens
- **Tensor Loading:** Mapping tensors to `ggml_tensor`s and allocating buffers aligned to device constraints

The `llama_model_loader` struct centralizes the file I/O and tensor indexing logic. Memory mapped loading (`mmap`) is used where supported for performance. Buffers for tensor storage are allocated based on hardware backend selection, such as CPU or GPU.

Corresponding structures include:

| Component             | Description                                         | Reference                             |
|-----------------------|-----------------------------------------------------|-------------------------------------|
| `llama_model_loader`  | Coordinates file reading and tensor indexing         | [src/llama-model-loader.h:1-50]()   |
| `llama_hparams`       | Holds model hyperparameters extracted from files     | [src/llama-hparams.h:52-191]()      |
| `llama_vocab`         | Tokenizer vocab data loading and token mapping       | [src/llama-vocab.cpp:1-225]()       |
| `llama_model`         | Represents the loaded model in memory with all tensors| [src/llama-model.cpp:1-150]()       |

For an in-depth runtime loading description, see [Model Loading at Runtime](#3.4).

**Sources:** [src/llama-model.cpp:1-150](), [src/llama-hparams.h:52-191](), [src/llama-model-loader.h:1-50](), [src/llama-vocab.cpp:1-225]()

### Tensor Name Mapping

Given the heterogeneity in tensor naming across source formats and model architectures, KoboldCpp standardizes tensor names using the `TensorNameMap` class.

- It defines mappings from architecture-specific tensor keys to canonical GGUF keys such as `token_embd.weight`, `lm_head.weight`, etc.
- These mappings enable uniform handling downstream in the inference engine and conversion code.
- The mapping accounts for token embeddings, output layers, normalization weights, RoPE parameters, and specialized tensors (e.g., sparse adapters, vision embeddings).

```mermaid
graph LR
    SRC_NAMES["Model Source Tensor Names<br/>(e.g. 'transformer.wte', 'lm_head')"]
    TNAME_MAP["TensorNameMap<br/>Name mappings by MODEL_TENSOR enum"]
    STD_NAMES["Standardized GGUF Tensor Names<br/>(e.g. 'token_embd.weight')"]
    
    SRC_NAMES --> TNAME_MAP
    TNAME_MAP --> STD_NAMES
```

Tensor name normalization occurs primarily during the conversion phase but is critical to consistent runtime tensor loading and processing.

**Sources:** [gguf-py/gguf/tensor_mapping.py:1-148](), [src/llama-model.cpp:150-188]()

### Quantization Types and Methods

KoboldCpp supports a diversity of quantization schemes to compress model weights:

- **K-quants (Q2_K to Q6_K):** Lower-bit quantization balanced for performance on CPUs.
- **IQ-quants (IQ1_S to IQ4_XS):** Importance-aware quantization targeting prioritized parameters.
- **BitNet and MXFP4:** Specialized low-bit floating point and bit-level quantizations.
- **Legacy Quants:** Such as Q4_0, Q8_0 originating from llama.cpp and its ecosystems.

Quantization metadata is embedded in GGUF files to inform runtime precision and decode logic. The quantization process is managed by `llama-quant.cpp` and the `quantize` tool in `tools/quantize/`.

Trade-offs include accuracy vs. memory usage and computation speed per backend.

For full details, see [Quantization Types and Methods](#3.5).

**Sources:** [src/llama-quant.cpp:1-206](), [convert_hf_to_gguf.py:147-160](), [gguf-py/gguf/constants.py:20-35]()

### Vocabulary and Tokenization

Vocabulary handling is separate from weight tensors. KoboldCpp supports multiple tokenizer types:

- **SPM (SentencePiece):** Byte-level BPE with fallback tokenization [src/llama-vocab.cpp:95-114]()
- **BPE (Byte Pair Encoding):** GPT-2 style byte-level tokenization
- **WPM (WordPiece Model):** BERT/Baidu style tokenization
- **UGM (Unigram Model):** T5-style unigram tokenization

Vocabulary data and tokenizer parameters are stored in GGUF metadata keys allowing runtime tokenizer initialization consistent with the original model.

**Sources:** [src/llama-vocab.cpp:1-225](), [convert_hf_to_gguf_update.py:28-33]()

## Code Entity Reference: Bridge Diagrams

### 1. From Concepts to Conversion Classes

This diagram connects natural language components of the conversion pipeline to the Python classes implementing them.

```mermaid
graph TB
    ModelBase["ModelBase (convert_hf_to_gguf.py:79-175)"]
    TextModel["TextModel (convert_hf_to_gguf.py:728)"]
    MmprojModel["MmprojModel (convert_hf_to_gguf.py:123)"]
    LlamaModel["LlamaModel subclass<br/>registered name 'llama'"]
    QwenModel["QwenModel subclass<br/>registered name 'qwen2'"]
    Phi3Model["Phi3Model subclass<br/>registered name 'phi3'"]

    ModelBase --> TextModel
    ModelBase --> MmprojModel
    TextModel --> LlamaModel
    TextModel --> QwenModel
    TextModel --> Phi3Model
```

**Sources:** [convert_hf_to_gguf.py:70-175](), [convert_hf_to_gguf.py:120-140]()

### 2. Architecture Detection to Runtime Model Classes

Shows the flow from detected architecture strings to runtime C++ model classes.

```mermaid
graph LR
    GGUFArchKey["GGUF Metadata Key<br/>general.architecture"]
    load_arch["llama_model::load_arch() (src/llama-model.cpp:199-220)"]
    ArchEnum["llm_arch Enum (src/llama-arch.h:13-167)"]
    ArchNames["LLM_ARCH_NAMES mapping (src/llama-arch.cpp:8-130)"]
    ModelClasses["Arch-specific model classes<br/>src/models/*.cpp"]
    
    GGUFArchKey --> load_arch
    load_arch --> ArchEnum
    load_arch --> ArchNames
    ArchEnum --> ModelClasses
```

**Sources:** [src/llama-arch.h:10-167](), [src/llama-arch.cpp:7-130](), [src/llama-model.cpp:198-220]()

## Related Pages

- [Supported Model Formats](#3.1) — Full list of architectures, file formats, and backward compatibility
- [GGUF File Format Specification](#3.2) — GGUF structure details and metadata descriptions
- [Model Conversion Pipeline](#3.3) — Conversion script workflow and architecture converters
- [Model Loading at Runtime](#3.4) — Format detection, hyperparameters, vocab and tensor loading
- [Quantization Types and Methods](#3.5) — Quant formats, trade-offs, ggml-quants.c usage

**Sources:** [src/llama-model.cpp:1-150](), [gguf-py/gguf/constants.py:1-134](), [gguf-py/gguf/gguf_writer.py:1-200]()

---

# Page: Supported Model Formats

# Supported Model Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/bailingmoe3.py](conversion/bailingmoe3.py)
- [conversion/command_r.py](conversion/command_r.py)
- [conversion/glm.py](conversion/glm.py)
- [conversion/lfm2.py](conversion/lfm2.py)
- [conversion/mamba.py](conversion/mamba.py)
- [src/models/afmoe.cpp](src/models/afmoe.cpp)
- [src/models/bailingmoe3.cpp](src/models/bailingmoe3.cpp)
- [src/models/bitnet.cpp](src/models/bitnet.cpp)
- [src/models/chatglm.cpp](src/models/chatglm.cpp)
- [src/models/cogvlm.cpp](src/models/cogvlm.cpp)
- [src/models/cohere2.cpp](src/models/cohere2.cpp)
- [src/models/cohere2moe.cpp](src/models/cohere2moe.cpp)
- [src/models/deepseek32.cpp](src/models/deepseek32.cpp)
- [src/models/deepseek4.cpp](src/models/deepseek4.cpp)
- [src/models/eurobert.cpp](src/models/eurobert.cpp)
- [src/models/exaone-moe.cpp](src/models/exaone-moe.cpp)
- [src/models/falcon-h1.cpp](src/models/falcon-h1.cpp)
- [src/models/gemma-embedding.cpp](src/models/gemma-embedding.cpp)
- [src/models/gemma3.cpp](src/models/gemma3.cpp)
- [src/models/gemma3n.cpp](src/models/gemma3n.cpp)
- [src/models/gemma4-assistant.cpp](src/models/gemma4-assistant.cpp)
- [src/models/gemma4.cpp](src/models/gemma4.cpp)
- [src/models/glm-dsa.cpp](src/models/glm-dsa.cpp)
- [src/models/glm4-moe.cpp](src/models/glm4-moe.cpp)
- [src/models/glm4.cpp](src/models/glm4.cpp)
- [src/models/granite-hybrid.cpp](src/models/granite-hybrid.cpp)
- [src/models/granite-moe.cpp](src/models/granite-moe.cpp)
- [src/models/granite.cpp](src/models/granite.cpp)
- [src/models/hy-v3.cpp](src/models/hy-v3.cpp)
- [src/models/jais.cpp](src/models/jais.cpp)
- [src/models/jamba.cpp](src/models/jamba.cpp)
- [src/models/kimi-k3.cpp](src/models/kimi-k3.cpp)
- [src/models/kimi-linear.cpp](src/models/kimi-linear.cpp)
- [src/models/lfm2.cpp](src/models/lfm2.cpp)
- [src/models/llama.cpp](src/models/llama.cpp)
- [src/models/mamba-base.cpp](src/models/mamba-base.cpp)
- [src/models/mamba.cpp](src/models/mamba.cpp)
- [src/models/mamba2.cpp](src/models/mamba2.cpp)
- [src/models/nemotron-h-moe.cpp](src/models/nemotron-h-moe.cpp)
- [src/models/nemotron-h.cpp](src/models/nemotron-h.cpp)
- [src/models/plamo2.cpp](src/models/plamo2.cpp)
- [src/models/plamo3.cpp](src/models/plamo3.cpp)
- [src/models/qwen3.cpp](src/models/qwen3.cpp)
- [src/models/qwen35.cpp](src/models/qwen35.cpp)
- [src/models/qwen35moe.cpp](src/models/qwen35moe.cpp)
- [src/models/qwen3moe.cpp](src/models/qwen3moe.cpp)
- [src/models/qwen3next.cpp](src/models/qwen3next.cpp)
- [src/models/rwkv6-base.cpp](src/models/rwkv6-base.cpp)
- [src/models/rwkv7-base.cpp](src/models/rwkv7-base.cpp)
- [src/models/smallthinker.cpp](src/models/smallthinker.cpp)
- [src/models/step35.cpp](src/models/step35.cpp)
- [tools/mtmd/models/conformer.cpp](tools/mtmd/models/conformer.cpp)
- [tools/mtmd/models/glm4v.cpp](tools/mtmd/models/glm4v.cpp)
- [tools/mtmd/models/ling3vl.cpp](tools/mtmd/models/ling3vl.cpp)

</details>



This page documents the model file formats that KoboldCpp can load and execute. KoboldCpp supports both modern GGUF format models and legacy GGML-based formats for backward compatibility, alongside an extensive collection of 150+ model implementations located in `src/models/`. For information about converting models to GGUF format, see [Model Conversion Pipeline](#3.3). For details on GGUF file structure, see [GGUF File Format Specification](#3.2).

## Overview

KoboldCpp supports **all GGUF models** and maintains backward compatibility with legacy GGML-based formats. The primary format is **GGUF** (GGML Universal Format, version 3), the current standard for llama.cpp-based inference. KoboldCpp supports over 150 model architectures through the GGUF format, including advanced mixtures of experts (MoE), multi-head latent attention (MLA), state-space models (SSM), recurrent networks, and multi-modal vision systems.

Legacy formats (GGML, GGJT, architecture-specific GPTJ/GPT2/NeoX) are supported for backward compatibility but lack newer features like multi-modal capabilities and optimized attention implementations.

The model loader in `expose.cpp` automatically detects format by examining file magic bytes and header structure, with retry logic for ambiguous legacy formats.

Sources: [README.md:15-16](), [README.md:200-202](), [model_adapter.h:16-51](), [expose.cpp:32-45](), [model_adapter.cpp:133-274]()

## Format Type Hierarchy

```mermaid
graph TB
    subgraph "FileFormatEnum"
        BADFORMAT["BADFORMAT=0<br/>(unknown/failed)"]
        
        subgraph "GGUFFormatFamily"
            GGUF["GGUF_GENERIC=6<br/>(Current Standard)"]
        end
        
        subgraph "LegacyGGMLFormats"
            GGML["GGML=1<br/>(Original)"]
            GGHF["GGHF=2<br/>(ggmf)"]
            GGJT["GGJT=3"]
            GGJT2["GGJT_2=4<br/>(unshuffled)"]
            GGJT3["GGJT_3=5<br/>(16bit scalar)"]
        end
        
        subgraph "GPTJFamily"
            GPTJ1["GPTJ_1=100<br/>(first version)"]
            GPTJ2["GPTJ_2=101<br/>(pygmalion)"]
            GPTJ3["GPTJ_3=102<br/>(new ggml)"]
            GPTJ4["GPTJ_4=103<br/>(unshuffled)"]
            GPTJ5["GPTJ_5=104<br/>(16bit)"]
        end
        
        subgraph "GPT2Family"
            GPT21["GPT2_1=200"]
            GPT22["GPT2_2=201"]
            GPT23["GPT2_3=202<br/>(unshuffled)"]
            GPT24["GPT2_4=203<br/>(16bit)"]
        end
        
        subgraph "OtherArchitectures"
            NEOX["NEOX_1..NEOX_7=400..406<br/>(GPT-NeoX variants)"]
            RWKV["RWKV_1,RWKV_2=300,301"]
            MPT["MPT_1=500"]
        end
    end
    
    BADFORMAT -.->|"default state"| GGUF
```

Sources: [model_adapter.h:16-51](), [expose.cpp:79-278]()

## GGUF Format (Modern Standard)

GGUF (GGML Universal Format, version 3) is the current standard used by llama.cpp and KoboldCpp. It provides a flexible, self-describing container for quantized neural network models with embedded metadata.

### GGUF Structure Overview

```mermaid
graph TB
    subgraph "GGUFFileStructure"
        HEADER["Header<br/>magic: 0x46554747 'GGUF'<br/>version: 3<br/>tensor_count<br/>kv_count"]
        
        METADATA["MetadataSection<br/>Key-Value Pairs"]
        
        subgraph "MetadataTypes"
            ARCH["general.architecture<br/>(model type)"]
            FTYPE["general.file_type<br/>(quantization)"]
            CTX["arch.context_length"]
            VOCAB["arch.vocab_size"]
            LAYERS["arch.block_count"]
            TOKENIZER["tokenizer.* keys"]
        end
        
        TENSORINFO["TensorInfoSection<br/>For each tensor:"]
        
        subgraph "PerTensorInfo"
            TNAME["name (string)"]
            TDIMS["n_dimensions"]
            TSHAPE["dimensions array"]
            TTYPE["ggml_type"]
            TOFFSET["offset in data section"]
        end
        
        PADDING["AlignmentPadding<br/>(to GGUF_DEFAULT_ALIGNMENT)"]
        
        TENSORDATA["TensorDataSection<br/>Raw quantized weights"]
    end
    
    HEADER --> METADATA
    METADATA --> ARCH
    METADATA --> FTYPE
    METADATA --> CTX
    METADATA --> VOCAB
    METADATA --> LAYERS
    METADATA --> TOKENIZER
    
    METADATA --> TENSORINFO
    TENSORINFO --> TNAME
    TENSORINFO --> TDIMS
    TENSORINFO --> TSHAPE
    TENSORINFO --> TTYPE
    TENSORINFO --> TOFFSET
    
    TENSORINFO --> PADDING
    PADDING --> TENSORDATA
```

Sources: [gguf-py/gguf/constants.py:10-13](), [gguf-py/gguf/gguf_writer.py:38-106](), [model_adapter.cpp:133-274]()

### GGUF Architecture Support & Code Bridge

KoboldCpp supports over 150 model implementations in `src/models/`. The following bridge diagram connects natural language architecture families to their corresponding C++ class implementations and parser files in `src/models/`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        QWEN35["Qwen3.5 / Qwen3.5-MoE"]
        DEEPSEEK4["DeepSeek-V4 / DSA"]
        NEMOTRON["Nemotron-H / MoE"]
        KIMI["Kimi Linear / KDA"]
        GEMMA4["Gemma 4 / E2B / E4B"]
        LFM2["LFM2 Hybrid / SWA"]
    end

    subgraph "CodeEntitySpace"
        Q35["llama_model_qwen35<br/>src/models/qwen35.cpp"]
        DS4["llama_model_deepseek4<br/>src/models/deepseek4.cpp"]
        NEM["llama_model_nemotron_h<br/>src/models/nemotron-h.cpp"]
        KIM["llama_model_kimi_linear<br/>src/models/kimi-linear.cpp"]
        GEM["llama_model_gemma4<br/>src/models/gemma4.cpp"]
        LFM["llama_model_lfm2<br/>src/models/lfm2.cpp"]
    end

    QWEN35 --> Q35
    DEEPSEEK4 --> DS4
    NEMOTRON --> NEM
    KIMI --> KIM
    GEMMA4 --> GEM
    LFM2 --> LFM
```

Sources: [src/models/qwen35.cpp:4-31](), [src/models/deepseek4.cpp:19-80](), [src/models/nemotron-h.cpp:5-47](), [src/models/kimi-linear.cpp:4-32](), [src/models/gemma4.cpp:3-34](), [src/models/lfm2.cpp:7-32]()

### Model Loading Pipeline Bridge

When a model is loaded at runtime, the GGUF loader parses hyperparameters via `load_arch_hparams` and instantiates tensors via `load_arch_tensors`.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        ML["llama_model_loader"] --> HPARAMS["load_arch_hparams()<br/>Extracts SSM, MLA, MoE metadata"]
        HPARAMS --> TENSORS["load_arch_tensors()<br/>create_tensor() / tn()"]
        TENSORS --> LAYERS["layers[il] initialization<br/>(attn_norm, wqkv, ffn_exps, ssm_conv1d)"]
    end
```

Sources: [src/models/qwen35.cpp:4-91](), [src/models/deepseek4.cpp:19-128]()

## Legacy GGML/GGJT Formats

Legacy formats were used by earlier versions of llama.cpp before GGUF standardization. KoboldCpp maintains support for these formats for backward compatibility.

### GGML Format Family

| Format | Version | Description | File Magic |
|--------|---------|-------------|------------|
| `GGML` | 1 | Original llama.cpp format, includes Alpaca, GPT4ALL | `0x67676d6c` ("ggml") |
| `GGHF` | 2 | GGML with file magic ("ggmf") | `0x67676d66` ("ggmf") |
| `GGJT` | 3 | GGJT v1 with improved tokenization | `0x67676a74` ("ggjt") + version 1 |
| `GGJT_2` | 4 | GGJT v2 with unshuffled weights | `0x67676a74` ("ggjt") + version 2 |
| `GGJT_3` | 5 | GGJT v3 with 16-bit scalars | `0x67676a74` ("ggjt") + version 3 |

These formats are loaded through the `gpttype_load_model()` function with architecture detection based on hyperparameters and tensor names.

Sources: [model_adapter.h:18-24](), [expose.cpp:79-118](), [model_adapter.cpp:133-274]()

## Architecture-Specific Legacy Formats

### GPTJ Format Versions

The GPTJ architecture has five format versions representing evolution of the format specification:

```mermaid
graph TB
    GPTJ_FILE["GPTJ Model File"] --> CHECK_HEADER["Parse GGML Header"]
    CHECK_HEADER --> DETECT_VER["Detect Version"]
    
    DETECT_VER -->|"Very old format"| GPTJ1["GPTJ_1=100<br/>First version"]
    DETECT_VER -->|"Pygmalion era"| GPTJ2["GPTJ_2=101<br/>Old ggml lib"]
    DETECT_VER -->|"Updated ggml"| GPTJ3["GPTJ_3=102<br/>New ggml lib"]
    DETECT_VER -->|"Weight reorder"| GPTJ4["GPTJ_4=103<br/>Unshuffled"]
    DETECT_VER -->|"16-bit scalars"| GPTJ5["GPTJ_5=104<br/>16bit scalar"]
    
    GPTJ1 --> RETRY1["Retry as GPTJ_4"]
    GPTJ2 --> LOAD["gpttype_load_model"]
    GPTJ3 --> RETRY2["Retry as GPTJ_2"]
    GPTJ4 --> RETRY3["Retry as GPTJ_3"]
    GPTJ5 --> LOAD
    
    RETRY1 --> RETRY3
    RETRY3 --> RETRY2
    RETRY2 --> LOAD
    LOAD --> SUCCESS["Model Loaded"]
    LOAD --> FAIL["Load Failed"]
```

The loading logic in `expose.cpp` [expose.cpp:79-118]() attempts formats in order with automatic retry: `GPTJ_1 → GPTJ_4 → GPTJ_3 → GPTJ_2` to handle ambiguous format detection.

Sources: [model_adapter.h:27-31](), [expose.cpp:79-118]()

### GPT2 Format Versions

| Format | Version Code | Description |
|--------|--------------|-------------|
| `GPT2_1` | 200 | Original GPT-2 format |
| `GPT2_2` | 201 | Updated version |
| `GPT2_3` | 202 | Unshuffled weights |
| `GPT2_4` | 203 | 16-bit scalars |

GPT-2 models use retry logic in `expose.cpp` [expose.cpp:119-143](): `GPT2_1 → GPT2_3 → GPT2_2` if initial detection is uncertain.

Sources: [model_adapter.h:33-36](), [expose.cpp:119-143]()

### GPT-NeoX Format Versions

GPT-NeoX has seven format versions, including variants for RedPajama models:

| Format | Version Code | Description |
|--------|--------------|-------------|
| `NEOX_1` | 400 | Original NeoX |
| `NEOX_2` | 401 | Updated version |
| `NEOX_3` | 402 | RedPajama variant |
| `NEOX_4` | 403 | Unshuffled |
| `NEOX_5` | 404 | Unshuffled RedPajama |
| `NEOX_6` | 405 | 16-bit scalar |
| `NEOX_7` | 406 | 16-bit scalar RedPajama |

Sources: [model_adapter.h:38-47](), [expose.cpp:144-178]()

### RWKV and MPT Formats

| Format | Version Code | Description |
|--------|--------------|-------------|
| `RWKV_1` | 300 | RWKV recurrent models v1 |
| `RWKV_2` | 301 | RWKV v2 |
| `MPT_1` | 500 | MosaicML MPT format |

RWKV models use a unique recurrent architecture rather than transformer attention. MPT (MosaicML Pretrained Transformer) uses a variant of transformer architecture with specialized attention patterns.

Sources: [model_adapter.h:38-50](), [expose.cpp:179-211]()

## Format Detection and Model Loading

### Detection Flow in check_file_format()

The `check_file_format()` function in `model_adapter.cpp` [model_adapter.cpp:133-274]() examines file structure to identify format:

```mermaid
graph TB
    START["check_file_format(fname)"] --> OPEN["Open file and read first 8 bytes"]
    OPEN --> MAGIC["Extract magic uint32"]
    
    MAGIC -->|"0x46554747"| GGUF_PATH["GGUF detected"]
    GGUF_PATH --> READ_VER["Read GGUF version"]
    READ_VER --> CHECK_VER{"version in [1,2,3]?"}
    CHECK_VER -->|"Yes"| RET_GGUF["Return GGUF_GENERIC"]
    CHECK_VER -->|"No"| RET_BAD1["Return BADFORMAT"]
    
    MAGIC -->|"0x67676d66"| RET_GGHF["Return GGHF"]
    
    MAGIC -->|"0x67676a74"| GGJT_PATH["GGJT detected"]
    GGJT_PATH --> READ_GGJT_VER["Read GGJT version"]
    READ_GGJT_VER --> GGJT_SWITCH{"version?"}
    GGJT_SWITCH -->|"1"| RET_GGJT1["Return GGJT"]
    GGJT_SWITCH -->|"2"| RET_GGJT2["Return GGJT_2"]
    GGJT_SWITCH -->|"3"| RET_GGJT3["Return GGJT_3"]
    GGJT_SWITCH -->|"other"| RET_BAD2["Return BADFORMAT"]
    
    MAGIC -->|"0x67676d6c"| GGML_PATH["GGML detected"]
    GGML_PATH --> READ_HPARAMS["Read hyperparameters<br/>and header size"]
    READ_HPARAMS --> CLASSIFY["Classify by header size<br/>and hparams structure"]
    
    CLASSIFY --> DETERMINE_ARCH{"Determine architecture"}
    DETERMINE_ARCH --> ARCH_GPTJ["GPTJ family<br/>(check version)"]
    DETERMINE_ARCH --> ARCH_GPT2["GPT2 family<br/>(check version)"]
    DETERMINE_ARCH --> ARCH_NEOX["NeoX family<br/>(check version)"]
    DETERMINE_ARCH --> ARCH_MPT["MPT_1"]
    DETERMINE_ARCH --> ARCH_RWKV["RWKV family<br/>(check version)"]
    
    ARCH_GPTJ --> RET_GPTJ["Return GPTJ_*"]
    ARCH_GPT2 --> RET_GPT2["Return GPT2_*"]
    ARCH_NEOX --> RET_NEOX["Return NEOX_*"]
    ARCH_MPT --> RET_MPT["Return MPT_1"]
    ARCH_RWKV --> RET_RWKV["Return RWKV_*"]
    
    CLASSIFY -->|"Unknown"| RET_GGML["Attempt Return GGML"]
    
    MAGIC -->|"Unknown"| RET_BAD3["Return BADFORMAT"]
```

Sources: [model_adapter.cpp:133-274]()

### Model Loading Entry Point

The `load_model()` function in `expose.cpp` [expose.cpp:32-279]() routes to appropriate loaders based on detected format:

```mermaid
graph TB
    LOAD_MODEL["load_model(inputs)"] --> CHECK_FMT["file_format = check_file_format()"]
    CHECK_FMT --> FORCE_CHECK{"forceversion != 0?"}
    FORCE_CHECK -->|"Yes"| OVERRIDE["Override file_format<br/>(Warning displayed)"]
    FORCE_CHECK -->|"No"| SWITCH["Switch on file_format"]
    OVERRIDE --> SWITCH
    
    SWITCH -->|"GGUF_GENERIC"| CALL_GPT["gpttype_load_model(GGUF)"]
    
    SWITCH -->|"GPTJ_*"| TRY_GPTJ["gpttype_load_model(GPTJ)"]
    TRY_GPTJ --> RETRY_GPTJ{"RETRY_LOAD?"}
    RETRY_GPTJ -->|"Yes"| RETRY_GPTJ_SEQ["Try GPTJ_4 → GPTJ_3 → GPTJ_2"]
    RETRY_GPTJ -->|"No"| CHECK_SUCCESS_GPTJ{"SUCCESS?"}
    RETRY_GPTJ_SEQ --> CHECK_SUCCESS_GPTJ
    CHECK_SUCCESS_GPTJ -->|"Yes"| SUCCESS1["return true"]
    CHECK_SUCCESS_GPTJ -->|"No"| FAIL1["return false"]
    
    SWITCH -->|"GPT2_*"| TRY_GPT2["gpttype_load_model(GPT2)"]
    TRY_GPT2 --> RETRY_GPT2{"RETRY_LOAD?"}
    RETRY_GPT2 -->|"Yes"| RETRY_GPT2_SEQ["Try GPT2_3 → GPT2_2"]
    RETRY_GPT2 -->|"No"| CHECK_SUCCESS_GPT2{"SUCCESS?"}
    RETRY_GPT2_SEQ --> CHECK_SUCCESS_GPT2
    CHECK_SUCCESS_GPT2 -->|"Yes"| SUCCESS2["return true"]
    CHECK_SUCCESS_GPT2 -->|"No"| FAIL2["return false"]
    
    SWITCH -->|"NEOX_*"| TRY_NEOX["gpttype_load_model(NEOX)"]
    TRY_NEOX --> RETRY_NEOX{"RETRY_LOAD?"}
    RETRY_NEOX -->|"Yes"| RETRY_NEOX_SEQ["Try alternate NEOX versions"]
    RETRY_NEOX -->|"No"| CHECK_SUCCESS_NEOX{"SUCCESS?"}
    RETRY_NEOX_SEQ --> CHECK_SUCCESS_NEOX
    CHECK_SUCCESS_NEOX -->|"Yes"| SUCCESS3["return true"]
    CHECK_SUCCESS_NEOX -->|"No"| FAIL3["return false"]
    
    SWITCH -->|"MPT_1"| TRY_MPT["gpttype_load_model(MPT)"]
    TRY_MPT --> CHECK_SUCCESS_MPT{"SUCCESS?"}
    CHECK_SUCCESS_MPT -->|"Yes"| SUCCESS4["return true"]
    CHECK_SUCCESS_MPT -->|"No"| FAIL4["return false"]
    
    SWITCH -->|"RWKV_*"| TRY_RWKV["rwkv_load_model()"]
    TRY_RWKV --> CHECK_SUCCESS_RWKV{"SUCCESS?"}
    CHECK_SUCCESS_RWKV -->|"Yes"| SUCCESS5["return true"]
    CHECK_SUCCESS_RWKV -->|"No"| FAIL5["return false"]
    
    SWITCH -->|"GGML/GGHF/GGJT_*"| CALL_LEGACY["gpttype_load_model(legacy)"]
    CALL_LEGACY --> CHECK_SUCCESS_LEGACY{"SUCCESS?"}
    CHECK_SUCCESS_LEGACY -->|"Yes"| SUCCESS6["return true"]
    CHECK_SUCCESS_LEGACY -->|"No"| FAIL6["return false"]
    
    SWITCH -->|"BADFORMAT"| FAIL_BAD["return false<br/>(Unknown format)"]
```

Sources: [expose.cpp:32-279]()

### Model Implementations in src/models/ (150+ Architectures)

KoboldCpp includes over 150 specific model implementations in the `src/models/` directory, registered in `src/llama-model.cpp` [src/llama-model.cpp:37-149](). These implementations define complex multi-architecture support including standard transformers, MoE models, MTP (Multi-Token Prediction) heads, and recurrent/SSM layers:

- **Qwen Family**: `qwen3.cpp`, `qwen3moe.cpp`, `qwen35.cpp`, `qwen35moe.cpp`, `qwen3next.cpp`, `qwen2vl.cpp`.
- **DeepSeek & GLM Families**: `deepseek4.cpp`, `glm-dsa.cpp`, `glm4.cpp`, `glm4-moe.cpp`.
- **Recurrent & SSM Architectures**: `mamba-base.cpp`, `mamba2.cpp`, `kimi-linear.cpp`, `nemotron-h.cpp`, `lfm2.cpp`, `bailingmoe3.cpp`.
- **Gemma & Phi Families**: `gemma4.cpp`, `gemma3.cpp`, `gemma3n.cpp`.

Sources: [src/llama-model.cpp:37-149](), [src/models/qwen35.cpp:1-31](), [src/models/deepseek4.cpp:19-80](), [src/models/mamba-base.cpp:7-45]()

## Format-Specific Metadata

### FileFormatExtraMeta Structure

When a format is detected, additional metadata is extracted and stored in `FileFormatExtraMeta` [model_adapter.h:69-77]():

```mermaid
graph LR
    subgraph "FileFormatExtraMetaStructure"
        NCTX["n_ctx_train<br/>(training context length)<br/>default: 2048"]
        FVER["fileversion<br/>(format-specific version)"]
        ARCH["model_architecture<br/>(GGUFArch enum)"]
        ARCHSTR["model_architecture_str<br/>(string identifier)"]
        EXPERTS["n_expert_count<br/>(MoE expert count)"]
        NOBOS["explicitly_no_bos<br/>(BOS token handling)"]
    end
    
    CHECK_FILE["check_file_format()"] --> EXTRACT["Extract metadata<br/>from file header"]
    EXTRACT --> POPULATE["Populate FileFormatExtraMeta"]
    POPULATE --> NCTX
    POPULATE --> FVER
    POPULATE --> ARCH
    POPULATE --> ARCHSTR
    POPULATE --> EXPERTS
    POPULATE --> NOBOS
    
    POPULATE --> RETURN["Return to load_model()"]
    RETURN --> PASS["Pass to model loader"]
```

For GGUF files, this metadata is read from the GGUF metadata section using keys defined in `gguf-py/gguf/constants.py` [gguf-py/gguf/constants.py:20-137]().

Sources: [model_adapter.h:69-77](), [model_adapter.cpp:133-274](), [gguf-py/gguf/constants.py:20-137]()

## Quantization Type Support

All supported formats can use GGML quantization types. The quantization type is specified per-tensor in GGUF format, or globally for legacy formats. Supported types include standard integer quants (`Q4_0`, `Q8_0`), K-quants (`Q4_K`, `Q6_K`), and advanced IQ/TQ formats [gguf-py/gguf/constants.py:296-363]().

The conversion pipeline in `convert_hf_to_gguf.py` [convert_hf_to_gguf.py:152-168]() applies heuristics to detect source dtypes and maps them to appropriate GGUF file types.

Sources: [gguf-py/gguf/constants.py:296-363](), [convert_hf_to_gguf.py:152-168]()

## Format Compatibility Matrix

| Format | Text Generation | Vision Models | Audio Input | Image Generation | Multi-GPU | Flash Attention |
|--------|----------------|---------------|-------------|------------------|-----------|-----------------|
| GGUF_GENERIC | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| GGML/GGJT Legacy | ✅ | ❌ | ❌ | ❌ | ✅ | ⚠️ Limited |
| GPTJ_* | ✅ | ❌ | ❌ | ❌ | ✅ | ❌ |
| GPT2_* | ✅ | ❌ | ❌ | ❌ | ✅ | ❌ |
| NEOX_* | ✅ | ❌ | ❌ | ❌ | ✅ | ❌ |
| RWKV_* | ✅ | ❌ | ❌ | ❌ | ⚠️ Limited | ❌ |
| MPT_1 | ✅ | ❌ | ❌ | ❌ | ✅ | ❌ |

Note: Multi-modal capabilities (vision, audio input) and image generation are only available with GGUF format models. Legacy formats support basic text generation only.

Sources: [expose.cpp:32-279](), [src/llama-model.cpp:37-149]()

---

# Page: GGUF File Format Specification

# GGUF File Format Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gguf-py/README.md](gguf-py/README.md)
- [gguf-py/examples/reader.py](gguf-py/examples/reader.py)
- [gguf-py/gguf/__init__.py](gguf-py/gguf/__init__.py)
- [gguf-py/gguf/gguf.py](gguf-py/gguf/gguf.py)
- [gguf-py/gguf/gguf_reader.py](gguf-py/gguf/gguf_reader.py)
- [gguf-py/gguf/lazy.py](gguf-py/gguf/lazy.py)
- [gguf-py/gguf/quants.py](gguf-py/gguf/quants.py)
- [gguf-py/gguf/scripts/gguf_convert_endian.py](gguf-py/gguf/scripts/gguf_convert_endian.py)
- [gguf-py/gguf/scripts/gguf_dump.py](gguf-py/gguf/scripts/gguf_dump.py)
- [gguf-py/gguf/scripts/gguf_editor_gui.py](gguf-py/gguf/scripts/gguf_editor_gui.py)
- [gguf-py/gguf/scripts/gguf_hash.py](gguf-py/gguf/scripts/gguf_hash.py)
- [gguf-py/gguf/scripts/gguf_new_metadata.py](gguf-py/gguf/scripts/gguf_new_metadata.py)
- [gguf-py/gguf/scripts/gguf_set_metadata.py](gguf-py/gguf/scripts/gguf_set_metadata.py)
- [gguf-py/gguf/vocab.py](gguf-py/gguf/vocab.py)
- [gguf-py/pyproject.toml](gguf-py/pyproject.toml)
- [gguf-py/tests/test_quants.py](gguf-py/tests/test_quants.py)

</details>



This document details the GGUF (GGML Universal Format) binary file format used in KoboldCpp to store language models, vision projectors, and their associated metadata. GGUF is a successor to legacy formats like GGJT, designed for efficient memory mapping, extensibility, and rapid loading.

## File Format Structure

GGUF is a binary format consisting of four main sections: a header, key-value (KV) metadata, tensor information, and tensor data. It is designed to be extensible while maintaining backward compatibility.

### GGUF File Layout

```mermaid
graph TB
    subgraph "GGUF File Structure"
        H["Header (GGUFHeader)<br/>Magic: 'GGUF'<br/>Version: 3<br/>Tensor Count<br/>KV Count"]
        KV["Key-Value Metadata<br/>Hierarchical Keys<br/>Typed Values<br/>Tokenizer & HParams"]
        TI["Tensor Info Section<br/>Names, Shapes, Types<br/>Data Offsets"]
        TD["Tensor Data Section<br/>Quantized Weights<br/>Aligned to 32-byte blocks"]
    end
    
    H --> KV
    KV --> TI
    TI --> TD
```

Sources: [gguf-py/gguf/constants.py:10-13](), [gguf-py/gguf/gguf_reader.py:165-178]()

### Format Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `GGUF_MAGIC` | `0x46554747` | File identification ("GGUF" in little-endian) |
| `GGUF_VERSION` | `3` | Current stable version |
| `GGUF_DEFAULT_ALIGNMENT` | `32` | Alignment for tensor data to enable SIMD/mmap efficiency |
| `GGML_QUANT_VERSION` | `2` | Internal quantization logic version |

Sources: [gguf-py/gguf/constants.py:10-13](), [gguf-py/gguf/gguf_reader.py:24-33]()

## Metadata System and Vocabulary

GGUF replaces hardcoded hyperparameter structures with a flexible key-value system. This allows the format to support hundreds of architectures (e.g., Llama, Qwen, Mistral, Mamba) without breaking the file loader.

### Key Categories and Naming

Keys use a dot-separated hierarchical naming convention. Architecture-specific keys are prefixed with the model's architecture name (e.g., `llama.*`).

```mermaid
graph TD
    subgraph "GGUF Metadata Categories"
        G["general.*<br/>Name, Author, License,<br/>Architecture, Alignment"]
        A["{arch}.* <br/>Block Count, Hidden Dim,<br/>Head Count, Context Len"]
        T["tokenizer.ggml.*<br/>Model (BPE/SPM), Tokens,<br/>Scores, Merges"]
        R["{arch}.rope.*<br/>Freq Base, Scaling Factors"]
        S["split.*<br/>Shard Index, Total Shards"]
    end
```

Sources: [gguf-py/gguf/constants.py:20-240]()

### Vocabulary Management (`SpecialVocab`)

Tokenizer configurations, special token mappings, and merges are managed via the `SpecialVocab` class in `gguf-py/gguf/vocab.py`. It inspects configuration and tokenizer JSON files to inject correct token IDs and chat templates into the GGUF container via `GGUFWriter`.

| Entity | Code Reference | Role |
|--------|----------------|------|
| `SpecialVocab` | [gguf-py/gguf/vocab.py:50-76]() | Parses and structures vocabulary, merges, and special tokens |
| `SpecialVocab.add_to_gguf` | [gguf-py/gguf/vocab.py:82-117]() | Serializes special tokens, chat templates, and normalizers to GGUF |
| `GGUFWriter` | [gguf-py/gguf/gguf_writer.py:65-110]() | Manages binary key-value and tensor writing |

Sources: [gguf-py/gguf/vocab.py:50-117](), [gguf-py/gguf/gguf_writer.py:65-110]()

## Tensor Information, Data, and Quantization

The tensor section defines the weights of the model. Each tensor is described by its name, dimensions, and quantization type.

### Tensor Information Structure

```mermaid
graph LR
    subgraph "Tensor Info Entry"
        TN["Name (String)<br/>e.g. blk.0.attn_q.weight"]
        ND["n_dims (uint32)"]
        SH["Shape (uint64[n_dims])"]
        DT["Type (ggml_type)"]
        OF["Offset (uint64)"]
    end
    
    TN --> ND
    ND --> SH  
    SH --> DT
    DT --> OF
```

Sources: [gguf-py/gguf/gguf_writer.py:255-271]()

### Quantization and Shape Mapping (`gguf-py/gguf/quants.py`)

Quantized tensors require special byte-stride calculations because block sizes differ from element counts. The `quants.py` module defines shape transformation helpers and the `__Quant` base class.

| Function / Class | Code Reference | Role |
|------------------|----------------|------|
| `quant_shape_to_byte_shape` | [gguf-py/gguf/quants.py:14-18]() | Computes byte dimensions from tensor element dimensions and quantization type |
| `quant_shape_from_byte_shape` | [gguf-py/gguf/quants.py:21-25]() | Computes element dimensions from byte dimensions |
| `quantize` / `dequantize` | [gguf-py/gguf/quants.py:57-76]() | High-performance NumPy array quantization and dequantization routines |
| `__Quant` | [gguf-py/gguf/quants.py:79-105]() | Abstract base class registering quantization type traits |

Sources: [gguf-py/gguf/quants.py:14-105]()

## The `gguf-py` Library and Core Classes

KoboldCpp relies on the `gguf-py` library (`gguf-py/pyproject.toml`) for model conversion, manipulation, and inspection.

### Architecture to Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Reader["Read GGUF File Metadata & Tensors"]
        NL_Writer["Serialize New GGUF Model"]
        NL_Quant["Quantize / Dequantize Weights"]
    end

    subgraph "Code Entity Space"
        GR["gguf.gguf_reader.GGUFReader"]
        GW["gguf.gguf_writer.GGUFWriter"]
        QT["gguf.quants.quantize / dequantize"]
        RF["gguf.gguf_reader.ReaderField"]
    end

    NL_Reader --> GR
    GR --> RF
    NL_Writer --> GW
    NL_Quant --> QT
```

Sources: [gguf-py/gguf/gguf_reader.py:116-138](), [gguf-py/gguf/quants.py:57-76]()

*   **`GGUFReader`**: Implemented in [gguf-py/gguf/gguf_reader.py:116-138](), parses memory-mapped GGUF files (`np.memmap`), validates magic numbers (`GGUF_MAGIC`), checks endianness, and builds field and tensor lookup tables.
*   **`ReaderField`**: Implemented in [gguf-py/gguf/gguf_reader.py:44-103](), represents structured metadata fields with support for multi-part values and string arrays via `.contents()`.
*   **`GGUFWriter`**: Manages the sequential writing of headers, KV metadata, tensor info, and raw tensor payloads.

Sources: [gguf-py/gguf/gguf_reader.py:44-138]()

## GGUF CLI Scripts and GUI Tools

The `gguf-py` package includes utility scripts and graphical tools for inspecting and modifying GGUF containers.

### Tool Architecture and Scripts

```mermaid
graph TD
    subgraph "CLI & GUI Scripts Space"
        EC["gguf.scripts.gguf_convert_endian.convert_byteorder"]
        NM["gguf.scripts.gguf_new_metadata.copy_with_new_metadata"]
        GUI["gguf.scripts.gguf_editor_gui.TokenizerEditorDialog"]
    end

    subgraph "Underlying Reader/Writer"
        R["gguf.GGUFReader"]
        W["gguf.GGUFWriter"]
    end

    EC --> R
    NM --> R
    NM --> W
    GUI --> R
```

Sources: [gguf-py/gguf/scripts/gguf_convert_endian.py:90-123](), [gguf-py/gguf/scripts/gguf_new_metadata.py:45-101](), [gguf-py/gguf/scripts/gguf_editor_gui.py:50-68]()

*   **`gguf-convert-endian`**: [gguf-py/gguf/scripts/gguf_convert_endian.py:22-87]() provides specialized block-level byteswapping functions (`byteswap_q4_0`, `byteswap_q8_0`, `byteswap_q4_k`, `byteswap_q6_k`) for safely converting model file endianness.
*   **`gguf-new-metadata`**: [gguf-py/gguf/scripts/gguf_new_metadata.py:45-101]() copies GGUF files while injecting, updating, or removing metadata keys and chat templates.
*   **`gguf-editor-gui`**: [gguf-py/gguf/scripts/gguf_editor_gui.py:50-180]() provides a PySide6-based graphical interface for editing metadata and tokenizer structures (`TokenizerEditorDialog`).

Sources: [gguf-py/gguf/scripts/gguf_convert_endian.py:22-123](), [gguf-py/gguf/scripts/gguf_new_metadata.py:45-101](), [gguf-py/gguf/scripts/gguf_editor_gui.py:50-180]()

## File Splitting and Alignment

GGUF supports large models (exceeding filesystem limits) through sharding.

*   **Splitting**: Files are named using the pattern `{name}-{shard:05d}-of-{total:05d}.gguf`. Metadata keys track shard identity.
*   **Alignment**: Tensor data is padded to `GGUF_DEFAULT_ALIGNMENT` (32 bytes). This ensures that when the file is memory-mapped (`mmap`), tensor start addresses are aligned for SIMD instructions (AVX, NEON).

Sources: [gguf-py/gguf/constants.py:10-13](), [gguf-py/gguf/gguf_reader.py:116-121]()

## Value Types and Encoding

GGUF uses a robust type system for metadata values to ensure cross-language compatibility.

| Type | Code | Encoding |
|------|------|----------|
| `UINT32` | 3 | 4 bytes, little-endian |
| `FLOAT32` | 6 | 4 bytes, IEEE 754 |
| `STRING` | 8 | `uint64` length + UTF-8 bytes |
| `ARRAY` | 9 | `uint32` type + `uint64` count + elements |

Sources: [gguf-py/gguf/gguf_reader.py:116-135]()

---

# Page: Model Conversion Pipeline

# Model Conversion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/bailingmoe.py](conversion/bailingmoe.py)
- [conversion/base.py](conversion/base.py)
- [conversion/chatglm.py](conversion/chatglm.py)
- [conversion/deci.py](conversion/deci.py)
- [conversion/deepseek.py](conversion/deepseek.py)
- [conversion/exaone.py](conversion/exaone.py)
- [conversion/gemma.py](conversion/gemma.py)
- [conversion/kimi_k3.py](conversion/kimi_k3.py)
- [conversion/llama.py](conversion/llama.py)
- [conversion/mimo.py](conversion/mimo.py)
- [conversion/minicpm.py](conversion/minicpm.py)
- [conversion/nemotron.py](conversion/nemotron.py)
- [conversion/qwen.py](conversion/qwen.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [convert_lora_to_gguf.py](convert_lora_to_gguf.py)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/metadata.py](gguf-py/gguf/metadata.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [gguf-py/gguf/utility.py](gguf-py/gguf/utility.py)
- [gguf-py/tests/test_metadata.py](gguf-py/tests/test_metadata.py)
- [include/llama-cpp.h](include/llama-cpp.h)
- [src/llama-adapter.cpp](src/llama-adapter.cpp)
- [src/llama-adapter.h](src/llama-adapter.h)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/dflash.cpp](src/models/dflash.cpp)
- [src/models/models.h](src/models/models.h)

</details>



This page covers the model conversion pipeline in KoboldCpp, which transforms models from Hugging Face and other formats into the standardized GGUF format used by the `llama.cpp` inference engine. The primary workflow is driven by `convert_hf_to_gguf.py`, which integrates the `conversion/` package for architecture-specific handling, tensor name mapping, dequantization, vocabulary extraction, and GGUF file generation, alongside specialized tools like `convert_lora_to_gguf.py`.

## Core Conversion Workflow

The conversion pipeline ingests Hugging Face model checkpoints (safetensors or PyTorch weights), configuration files, and tokenizers, translating them into serialized GGUF structures.

```mermaid
graph TD
    CLI["convert_hf_to_gguf.py"] --> ParseArgs["parse_args()"]
    ParseArgs --> LoadModel["ModelBase.load_hparams()"]
    LoadModel --> LoadTensors["ModelBase.get_tensors()"]
    LoadTensors --> MapNames["TensorNameMap.mappings_cfg"]
    MapNames --> Quantize["gguf.quants.quantize()"]
    Quantize --> Writer["GGUFWriter.add_tensor()"]
    
    LoadModel --> Vocab["ModelBase.set_vocab()"]
    Vocab --> Tokenizer["AutoTokenizer.from_pretrained()"]
    Tokenizer --> WriterVocab["GGUFWriter.add_token()"]
    
    Writer --> Output["GGUF Output File / Shards"]
    WriterVocab --> Output
```

Sources: [convert_hf_to_gguf.py:52-171](), [gguf-py/gguf/tensor_mapping.py:8-39](), [gguf-py/gguf/gguf_writer.py:65-112]()

## The `conversion/` Package and Architecture Modules

Model architectures are decoupled into modular Python scripts inside the `conversion/` package. The base class `ModelBase` (located in `conversion/base.py`) defines the common interface for metadata parsing, tensor iteration, and vocabulary loading.

```mermaid
graph TD
    ModelBase["conversion.ModelBase"] --> TextModel["conversion.TextModel"]
    ModelBase --> LlamaModel["conversion.llama.LlamaModel"]
    ModelBase --> QwenModel["conversion.qwen.QwenModel"]
    ModelBase --> DeepSeekModel["conversion.deepseek.DeepSeekModel"]
    ModelBase --> GemmaModel["conversion.gemma.GemmaModel"]
    
    Submodules["conversion/ package"] --> LlamaPy["conversion/llama.py"]
    Submodules --> QwenPy["conversion/qwen.py"]
    Submodules --> DeepSeekPy["conversion/deepseek.py"]
    Submodules --> GemmaPy["conversion/gemma.py"]
    Submodules --> NemotronPy["conversion/nemotron.py"]
```

The script parses command-line arguments such as `--outtype`, `--vocab-only`, `--remote`, `--mmproj`, and `--mtp` [convert_hf_to_gguf.py:55-127], then delegates model-specific handling to the registered architecture class. It also supports advanced options like `--fuse-gate-up-exps` (for MoE models) and `--fp8-as-q8` (for converting FP8 weights to Q8_0) [convert_hf_to_gguf.py:156-162].

Sources: [convert_hf_to_gguf.py:22-31](), [conversion/base.py](), [conversion/llama.py](), [conversion/qwen.py]()

## Tensor Processing and Name Mapping

Tensor mapping bridges diverse upstream naming conventions (such as Hugging Face PyTorch/Safetensors structures) to the canonical naming schema consumed by `llama.cpp` model loaders (`src/llama-model.cpp`).

### TensorNameMap Configuration
The `TensorNameMap` class (`gguf-py/gguf/tensor_mapping.py`) maintains `mappings_cfg`, associating framework-specific keys with canonical `MODEL_TENSOR` enums [gguf-py/gguf/tensor_mapping.py:8-39]:
- **Token Embeddings**: Maps variations like `transformer.wte`, `model.embed_tokens`, and `tok_embeddings` to `MODEL_TENSOR.TOKEN_EMBD` [gguf-py/gguf/tensor_mapping.py:11-38].
- **Output Layers**: Maps `lm_head`, `embed_out`, and `output` to `MODEL_TENSOR.OUTPUT` [gguf-py/gguf/tensor_mapping.py:77-89].
- **Attention and FFN Blocks**: Maps layer-wise projections (e.g., `q_proj`, `k_proj`, `v_proj`, `gate_proj`, `up_proj`, `down_proj`).

Sources: [gguf-py/gguf/tensor_mapping.py:8-40](), [src/llama-model.cpp:199-217]()

## Vocabulary and Tokenizer Conversion

Tokenizers are processed to ensure byte-level parity with C++ tokenization routines (`src/llama-vocab.cpp`). 

### Pre-tokenizer Identification
`convert_hf_to_gguf_update.py` utilizes a test string (`CHK_TXT`) containing complex whitespace, unicode, and punctuation patterns to test Hugging Face tokenizers against upstream pre-tokenizer hashes [convert_hf_to_gguf_update.py:81-84]. Supported tokenizer types include:
- **SPM**: SentencePiece models [convert_hf_to_gguf_update.py:29]
- **BPE**: Byte-Pair Encoding [convert_hf_to_gguf_update.py:30]
- **WPM**: WordPiece [convert_hf_to_gguf_update.py:31]
- **UGM**: Unigram [convert_hf_to_gguf_update.py:32]

Sources: [convert_hf_to_gguf_update.py:1-84](), [src/llama-vocab.cpp:79-120]()

## GGUF File Generation (`GGUFWriter`)

The `GGUFWriter` class (`gguf-py/gguf/gguf_writer.py`) orchestrates the serialization of metadata and weights into binary GGUF format files.

```mermaid
graph TD
    GGUFWriter["gguf.GGUFWriter"] --> Magic["Write GGUF Magic (0x46554747)"]
    Magic --> Version["Write Version (v3)"]
    Version --> KVData["Write KV Metadata (architecture, context length, etc.)"]
    KVData --> TensorInfo["Write Tensor Info (shapes, dtypes, offsets)"]
    TensorInfo --> AlignedData["Write Tensor Weights (Aligned to 32 bytes)"]
    AlignedData --> Output["Final GGUF File / Shards"]
```

For large models, `GGUFWriter` handles multi-shard splitting based on `--split-max-size` or `--split-max-tensors`, formatting shard names using `SHARD_NAME_FORMAT` (e.g., `model-00001-of-00005.gguf`) [convert_hf_to_gguf.py:93-99], [gguf-py/gguf/gguf_writer.py:38-168].

Sources: [gguf-py/gguf/gguf_writer.py:65-199](), [gguf-py/gguf/constants.py:10-15]()

## LoRA Adapter Conversion (`convert_lora_to_gguf.py`)

Low-Rank Adaptation weights are converted via `convert_lora_to_gguf.py`, which parses LoRA checkpoints from training frameworks.

```mermaid
graph TD
    LoraInput["LoRA Checkpoint (Safetensors/PyTorch)"] --> ParseLora["convert_lora_to_gguf.py"]
    ParseLora --> PairTensors["Extract lora_a and lora_b tensors"]
    PairTensors --> Metadata["Inject base_model & lora_alpha KV Metadata"]
    Metadata --> LoraWriter["GGUFWriter"]
    LoraWriter --> LoraGGUF["LoRA GGUF Output"]
```

The resulting adapter file stores `lora_a` and `lora_b` tensor pairs, which are subsequently loaded at runtime by `llama_adapter.cpp` and applied dynamically during inference.

Sources: [convert_lora_to_gguf.py](), [src/llama-adapter.cpp:1-5](), [gguf-py/gguf/gguf_writer.py:121-137]()

---

# Page: Model Loading at Runtime

# Model Loading at Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/hf-cache.cpp](common/hf-cache.cpp)
- [common/hf-cache.h](common/hf-cache.h)
- [ggml/include/gguf.h](ggml/include/gguf.h)
- [ggml/src/gguf.cpp](ggml/src/gguf.cpp)
- [src/llama-impl.cpp](src/llama-impl.cpp)
- [src/llama-mmap.cpp](src/llama-mmap.cpp)
- [src/llama-mmap.h](src/llama-mmap.h)
- [src/llama-model-loader.cpp](src/llama-model-loader.cpp)
- [src/llama-model-loader.h](src/llama-model-loader.h)
- [src/llama-quant.cpp](src/llama-quant.cpp)
- [tools/quantize/quantize.cpp](tools/quantize/quantize.cpp)

</details>



This page documents the runtime model loading process in KoboldCpp, covering how models are loaded from GGUF files into memory and prepared for inference. This includes HuggingFace cache and download resolution, file format detection, hyperparameter and vocabulary extraction, tensor loading via `llama_model_loader`, memory mapping (`mmap`), and memory locking (`mlock`).

For information about converting models to GGUF format, see [Model Conversion Pipeline](#3.3). For details about GGUF file structure, see [GGUF File Format Specification](#3.2). For backend configuration after loading, see [Backend Selection and Configuration](#5.1).

## Overview and Model Loading Pipeline

Runtime model loading transforms a serialized GGUF file from disk (or HuggingFace local cache) into executable graph components and weights inside memory. The process is managed primarily by `llama_model_loader` interacting with the `gguf_context` and low-level memory mapping facilities.

### Model Loading Pipeline

```mermaid
graph TB
    START["llama_model_load_from_file"]
    PARAMS["llama_model_params"]
    SPLITS["llama_get_list_splits"]
    LOADER["llama_model_loader"]
    
    DETECT["GGUF_Metadata_Init"]
    ARCH["Architecture_Detection"]
    HPARAMS["Hyperparameters_Loading"]
    VOCAB["Vocabulary_Loading"]
    
    VOCABCHECK{"vocab_only?"}
    TENSORS["Tensor_Loading"]
    
    BUFALLOC["Buffer_Allocation"]
    MMAP["llama_mmap"]
    MLOCK["llama_mlock"]
    
    READY["Model_Ready_For_Inference"]
    
    START --> PARAMS
    PARAMS --> SPLITS
    SPLITS --> LOADER
    
    LOADER --> DETECT
    DETECT --> ARCH
    ARCH --> HPARAMS
    HPARAMS --> VOCAB
    
    VOCAB --> VOCABCHECK
    VOCABCHECK -->|Yes| READY
    VOCABCHECK -->|No| TENSORS
    
    TENSORS --> BUFALLOC
    BUFALLOC --> MMAP
    MMAP --> MLOCK
    MLOCK --> READY
```

Sources: [src/llama-model-loader.cpp:1-125](), [src/llama-model-loader.h:32-135]()

### Key Data Structures

| Structure | Purpose | File |
|-----------|---------|------|
| `llama_model_loader` | Central loader indexing GGUF metadata, files, and weights | [src/llama-model-loader.h:32-135]() |
| `llama_tensor_weight` | Records source file index, data offset, and tensor reference | [src/llama-model-loader.h:34-51]() |
| `gguf_context` | Low-level C handle storing GGUF headers, key-value pairs, and tensor info | [ggml/src/gguf.cpp:218-227]() |
| `llama_file` | Platform-abstracted file handle supporting standard and direct I/O | [src/llama-mmap.h:17-42]() |
| `llama_mmap` | Manages memory-mapped file ranges and prefetching | [src/llama-mmap.h:44-63]() |

Sources: [src/llama-model-loader.h:32-135](), [ggml/src/gguf.cpp:218-227](), [src/llama-mmap.h:17-63]()

---

## HuggingFace Cache and Download Integration

Before opening files directly, KoboldCpp leverages the HuggingFace Hub local cache specification to locate models stored in standard cache structures (`~/.cache/huggingface/hub`).

### Cache Path Resolution

The caching system checks several environment variables in order (`LLAMA_CACHE`, `HF_HUB_CACHE`, `HUGGINGFACE_HUB_CACHE`, `HF_HOME`, `XDG_CACHE_HOME`, and `HOME`/`USERPROFILE`) to find the root cache directory. Repositories are mapped to directory names using a double-dash transformation scheme (e.g., `org/repo` becomes `models--org--repo`).

```mermaid
graph LR
    ENV["Environment Variables"]
    CHECK{"Variable Set?"}
    BASE["Base Path Directory"]
    FALLBACK["GetPWUID Home Fallback"]
    REPO["models--org--repo Folder"]
    
    ENV --> CHECK
    CHECK -->|Yes| BASE
    CHECK -->|No| FALLBACK
    FALLBACK --> BASE
    BASE --> REPO
```

Sources: [common/hf-cache.cpp:33-93](), [common/hf-cache.h:21-38]()

Sources: [common/hf-cache.cpp:33-93](), [common/hf-cache.h:21-38]()

---

## Format Detection and GGUF Initialization

Model files are initialized via `gguf_init_from_file()`, which parses the binary header and validates version compatibility.

### GGUF Format Specifications

GGUF files maintain strict binary layouts verified during runtime loading:
- **Magic Number**: Must match `"GGUF"` (`0x46554747`) [ggml/include/gguf.h:41-42]().
- **Version**: Supported up to `GGUF_VERSION` (Version 3) [ggml/include/gguf.h:42]().
- **Alignment**: Determined by the special key `general.alignment` or defaults to `GGUF_DEFAULT_ALIGNMENT` (32 bytes) [ggml/include/gguf.h:44-46]().

Sources: [ggml/include/gguf.h:1-47](), [ggml/src/gguf.cpp:218-227]()

---

## Architecture, Hyperparameters, and Vocabulary Loading

Once the GGUF context is open, metadata key-value pairs are read to construct the model's hyperparameter profile and tokenizer vocabulary.

### Metadata Extraction Flow

```mermaid
graph TB
    CTX["gguf_context"]
    KVPairs["Extract KV Pairs"]
    HParams["Populate llama_hparams"]
    Vocab["Initialize tokenizer.ggml.model"]
    
    CTX --> KVPairs
    KVPairs --> HParams
    KVPairs --> Vocab
```

Sources: [src/llama-model-loader.cpp:107-130](), [ggml/include/gguf.h:98-127]()

Sources: [src/llama-model-loader.cpp:107-130](), [ggml/include/gguf.h:98-127]()

---

## Tensor Loading via llama_model_loader and Lazy Loading

Tensors are indexed through `weights_map`, which sorts weights by layer using `weight_name_comparer` to ensure efficient linear access during allocation [src/llama-model-loader.h:54-65]().

### Multi-File Splits and Lazy Loading

- **Split Files**: If a model is sharded across multiple files, `llama_get_list_splits()` resolves all associated paths given a part index [src/llama-model-loader.cpp:80-105]().
- **Lazy Loading (`TENSOR_READ_LAZY`)**: Large or auxiliary embeddings (such as in multimodal or specific routing architectures) can be deferred using `lazy_read`, reading rows on-demand from disk rather than loading the entire tensor into memory upfront [src/llama-model-loader.h:72-118]().

```mermaid
graph TB
    LOADER["llama_model_loader"]
    SPLIT["llama_get_list_splits()"]
    WEIGHTS["weights_map Collection"]
    LAZY{"TENSOR_READ_LAZY?"}
    MAPPED["mmap Range Mapping"]
    DEMAND["Read Rows On Demand"]
    
    LOADER --> SPLIT
    SPLITS --> WEIGHTS
    WEIGHTS --> LAZY
    LAZY -->|Yes| DEMAND
    LAZY -->|No| MAPPED
```

Sources: [src/llama-model-loader.cpp:80-105](), [src/llama-model-loader.h:32-118]()

Sources: [src/llama-model-loader.cpp:80-105](), [src/llama-model-loader.h:32-118]()

---

## Memory Mapping (mmap) and Locking (mlock)

To avoid heavy allocation overheads, GGUF model files are mapped into virtual address space via `llama_mmap`.

### Memory Management Implementation

- `llama_file` wraps platform-specific file descriptors (`HANDLE` on Windows, `fd` on POSIX systems) with optional `O_DIRECT` support [src/llama-mmap.cpp:69-214]().
- `llama_mmap` binds the file handle to virtual memory regions, allowing the operating system to page in tensor data dynamically.
- `llama_mlock` can optionally lock pages into physical RAM to prevent OS swapping during generation loops [src/llama-mmap.h:65-77]().

Sources: [src/llama-mmap.h:1-77](), [src/llama-mmap.cpp:69-214]()

---

# Page: Quantization Types and Methods

# Quantization Types and Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/gguf.h](ggml/include/gguf.h)
- [ggml/src/ggml-common.h](ggml/src/ggml-common.h)
- [ggml/src/ggml-quants.c](ggml/src/ggml-quants.c)
- [ggml/src/ggml-quants.h](ggml/src/ggml-quants.h)
- [ggml/src/gguf.cpp](ggml/src/gguf.cpp)
- [src/llama-impl.cpp](src/llama-impl.cpp)
- [src/llama-mmap.cpp](src/llama-mmap.cpp)
- [src/llama-mmap.h](src/llama-mmap.h)
- [src/llama-model-loader.cpp](src/llama-model-loader.cpp)
- [src/llama-model-loader.h](src/llama-model-loader.h)
- [src/llama-quant.cpp](src/llama-quant.cpp)
- [tools/quantize/quantize.cpp](tools/quantize/quantize.cpp)

</details>



## Purpose and Scope

This section details the quantization formats, block structures, memory trade-offs, and implementation mechanisms used in KoboldCpp via the underlying GGML tensor library and `llama.cpp` core. It covers standard linear quants (`Q4_0`, `Q8_0`), K-quants, importance-matrix-guided quants (`IQ`), microscaling formats (`MXFP4`), the quantization pipeline implemented in `src/llama-quant.cpp`, low-level C reference kernels in `ggml/src/ggml-quants.c`, and the standalone `quantize` utility (`tools/quantize/quantize.cpp`).

---

## Quantization Formats and Block Structures

KoboldCpp relies on block-based quantization where tensors are divided into small groups of weights (e.g., 32 or 256 elements). Each block stores local scale parameters (and optional biases) to maintain local dynamic range.

### Standard and Legacy Quants

Standard linear formats map floating-point weights into discrete integer bins scaled locally per block:

| Type | Bits/Weight | Block Size (QK) | Struct Definition / File Pointer |
| :--- | :--- | :--- | :--- |
| **Q4_0** | 4.5 | 32 | `block_q4_0` (`ggml/src/ggml-common.h:194-199`): 1 `fp16` delta + 32 4-bit nibbles. |
| **Q4_1** | 5.0 | 32 | `block_q4_1` (`ggml/src/ggml-common.h:201-212`): 1 `fp16` delta + 1 `fp16` min + 32 4-bit nibbles. |
| **Q5_0** | 5.5 | 32 | `block_q5_0` (`ggml/src/ggml-common.h:229-235`): 1 `fp16` delta + 32 4-bit nibbles + 4 bytes for 5th bits. |
| **Q8_0** | 8.5 | 32 | `block_q8_0` (`ggml/src/ggml-common.h:251-255`): 1 `fp16` delta + 32 8-bit signed integers. |

Sources: `[ggml/src/ggml-common.h:180-255](), [tools/quantize/quantize.cpp:33-74]()`

### K-Quants (Super-Block Formats)
K-quants utilize 256-element "super-blocks" partitioned into smaller sub-blocks, applying mixed bit-widths to scales and weights to optimize the bits-per-weight (bpw) profile. Variants range from `Q2_K_S` / `Q2_K` up to `Q6_K`.

### Importance Matrix (IQ) and Microscaling Formats
*   **IQ Quants (`IQ1_S`, `IQ2_XXS`, `IQ4_NL`, etc.)**: Non-linear quantization formats guided by an importance matrix (`imatrix`) generated during a preliminary activation-awareness calibration step `[tools/quantize/quantize.cpp:76-80]()`.
*   **MXFP4 / MXFP4_MoE**: Microscaling formats (`block_mxfp4` at `[ggml/src/ggml-common.h:214-219]()`) utilizing block-level exponents (`E8M0`) designed for efficient Mixture-of-Experts routing precision `[src/llama-model-loader.cpp:47]()`.

Sources: `[src/llama-model-loader.cpp:47-72](), [ggml/src/ggml-common.h:214-228]()`

---

## The Quantization Pipeline and Data Flow

The quantization workflow transforms high-precision HuggingFace models into memory-efficient GGUF files. The pipeline spans Python conversion scripts, C++ metadata managers, and C-level quantization kernels.

### Diagram: Natural Language to Code Entity Space — Quantization Pipeline

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["HuggingFace Model Files (F32/F16)"] --> B["Unquantized GGUF Container"]
        B --> C["Importance Matrix Calibration Data"]
        C --> D["Quantized GGUF Output File"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        A -->|convert_hf_to_gguf.py| E["gguf_context (gguf.cpp)"]
        E -->|quantize binary| F["llama_model_quantize() (src/llama-quant.cpp)"]
        F --> G["tensor_get_category() (src/llama-quant.cpp)"]
        G --> H["quantize_row_q4_0_ref() (ggml/src/ggml-quants.c)"]
        C -->|--imatrix flag| F
        H --> D
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

Sources: `[src/llama-quant.cpp:115-154](), [tools/quantize/quantize.cpp:120-145](), [ggml/src/ggml-quants.c:113-148]()`

---

## Tensor Categorization and Type Selection

KoboldCpp handles tensors heterogeneously based on their role in the transformer block. Tensors such as token embeddings (`token_embd.weight`) and output projections (`output.weight`) are often preserved at higher bitwidths than feed-forward network layers (`ffn_up`, `ffn_down`) to minimize perplexity loss.

### Diagram: Natural Language to Code Entity Space — Tensor Categorization Architecture

```mermaid
classDiagram
    class QuantizationOrchestrator {
        +struct tensor_type_option tt_overrides
        +struct quantize_state_impl state
    }
    class tensor_category {
        <<enumeration>>
        TOKEN_EMBD
        ATTENTION_Q
        ATTENTION_V
        ATTENTION_K
        ATTENTION_QKV
        ATTENTION_OUTPUT
        FFN_UP
        FFN_GATE
        FFN_DOWN
        OUTPUT
        OTHER
    }
    class HelperFunctions {
        +tensor_get_category(string name) tensor_category
        +category_is_attn_v(tensor_category cat) bool
        +remap_imatrix(string orig_name, map mapped) string
    }

    QuantizationOrchestrator --> HelperFunctions : "delegates to"
    HelperFunctions ..> tensor_category : "classifies into"
```

Sources: `[src/llama-quant.cpp:19-39](), [src/llama-quant.cpp:119-161]()`

---

## The `quantize` Tool

The standalone `quantize` utility (`tools/quantize/quantize.cpp`) exposes command-line interfaces for converting unquantized GGUF models into target bitwidths.

### Key Command-Line Options
*   `--imatrix <file>`: Specifies an activation importance matrix file to optimize bit allocation for `IQ` and standard quants `[tools/quantize/quantize.cpp:135-136]()`.
*   `--leave-output-tensor`: Preserves `output.weight` in its original precision (e.g., `F16`), preventing severe generation degradation at the cost of slight model size inflation `[tools/quantize/quantize.cpp:130-132]()`.
*   `--pure`: Disables K-quant mixed-precision heuristics, forcing uniform quantization across all tensors `[tools/quantize/quantize.cpp:133-134]()`.
*   `--tensor-type <pattern>=<type>`: Overrides target quantization types for specific regular expression tensor name matches via `tensor_type_option` structs `[src/llama-quant.cpp:19-22](), [tools/quantize/quantize.cpp:20-25]()`.

Sources: `[tools/quantize/quantize.cpp:120-145](), [src/llama-quant.cpp:17-22]()`

---

## Quality vs. Size Trade-offs

Quantization profiles dictate memory constraints and token generation perplexity (PPL):

| Quantization Method | Approximate Size (7B Model) | Relative PPL Impact | Recommended Use Case |
| :--- | :--- | :--- | :--- |
| **F16** | ~14.0 GB | Baseline (0.0) | High-end hardware, zero quality loss |
| **Q8_0** | ~7.96 GB | Minimal (+0.0026) | Near-lossless general deployment |
| **Q4_K_M** | ~4.58 GB | Low (+0.1754) | Standard balanced profile for 8GB VRAM |
| **IQ3_M** | ~3.66 GB | Moderate | Compact memory footprint on iGPUs/mobile |
| **IQ2_XXS** | ~2.06 GB | High | Extreme memory-constrained environments |

Sources: `[tools/quantize/quantize.cpp:33-74](), [src/llama-model-loader.cpp:33-76]()`

---

# Page: Context and Memory Management

# Context and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)

</details>



This document provides an overview of how context and memory are managed in KoboldCpp, focusing on the `llama_context` orchestration layer [src/llama-context.cpp:87-172]() and the various memory subsystems that support model inference [src/llama-memory.h:44-67](). The memory management system coordinates resource allocation across hardware backends using GGML abstractions.

## Purpose and Scope

Context and memory management in KoboldCpp encompasses:
1. **Context Management**: The `llama_context` class orchestrates model inference, batch processing, and context parameters (`llama_cparams`) [src/llama-context.cpp:87-172]().
2. **Memory Subsystems**: KV cache (`llama_kv_cache`), recurrent memory, and hybrid memory implementations for different architectures [src/llama-kv-cache.h:20-118]().
3. **Batch Processing**: Splitting input batches into micro-batches (`llama_ubatch`) via `llama_batch_allocr` [src/llama-context.cpp:93]().
4. **Backend Integration**: Coordinating memory allocation across CPU and GPU backends using the backend scheduler [src/llama-context.h:64]().
5. **State Persistence**: Saving and loading context state for branching narratives and slot management [src/llama-context.h:150-183]().

This is a PARENT page. For detailed technical information, refer to the child pages:
- [KV Cache Architecture](#4.1)
- [Context Optimization Strategies](#4.2)
- [Batch Processing and Splitting](#4.3)
- [State Serialization](#4.4)

## Context and Memory Architecture Overview

The context and memory architecture centers around `llama_context`, which links model definitions (`llama_model`), context parameters (`llama_cparams`), memory structures (`llama_memory_i`), and batch allocators (`llama_batch_allocr`) [src/llama-context.cpp:87-93]().

```mermaid
graph TD
    subgraph "Context Management Layer"
        llama_context["llama_context<br/>(src/llama-context.cpp)"]
        llama_model["llama_model<br/>(src/llama-model.h)"]
        llama_cparams["llama_cparams<br/>(src/llama-cparams.h)"]
    end
    
    subgraph "Memory Subsystem"
        llama_memory_i["llama_memory_i<br/>(src/llama-memory.h)"]
        llama_kv_cache["llama_kv_cache<br/>(src/llama-kv-cache.h)"]
        llama_kv_cells["llama_kv_cells<br/>(src/llama-kv-cells.h)"]
    end
    
    subgraph "Batch Processing"
        llama_batch_allocr["llama_batch_allocr<br/>(src/llama-batch.h)"]
        llama_ubatch["llama_ubatch<br/>(src/llama-batch.h)"]
        llama_memory_context_i["llama_memory_context_i<br/>(src/llama-memory.h)"]
    end
    
    llama_context --> llama_model
    llama_context --> llama_cparams
    llama_context --> llama_memory_i
    llama_context --> llama_batch_allocr
    
    llama_memory_i --> llama_kv_cache
    llama_kv_cache --> llama_kv_cells
    
    llama_batch_allocr --> llama_ubatch
    llama_memory_i --> llama_memory_context_i
```

Sources:
- [src/llama-context.cpp:87-172]()
- [src/llama-context.h:43-76]()
- [src/llama-memory.h:51-127]()
- [src/llama-kv-cache.h:20-118]()
- [src/llama-kv-cells.h:36-76]()

## Context Management with llama_context

The `llama_context` orchestrates the execution graph and maintains runtime state [src/llama-context.cpp:87-172](). It handles configurations such as thread counts (`n_threads`, `n_threads_batch`), sequence limits (`n_seq_max`), and RoPE scaling parameters [src/llama-context.cpp:103-146]().

### Core Context Components

```mermaid
graph TD
    subgraph "Entity Space: llama_context"
        llama_context["llama_context<br/>(src/llama-context.h:43)"]
        cvec["cvec: unique_ptr&lt;llama_adapter_cvec&gt;<br/>(src/llama-context.cpp:91)"]
        loras["loras: unique_ptr&lt;llama_adapter_loras&gt;<br/>(src/llama-context.cpp:92)"]
        balloc["balloc: unique_ptr&lt;llama_batch_allocr&gt;<br/>(src/llama-context.cpp:93)"]
        cparams["cparams: llama_cparams<br/>(src/llama-context.cpp:103)"]
        
        process_ubatch["process_ubatch()<br/>(src/llama-context.cpp:138)"]
        state_get_size["state_get_size()<br/>(src/llama-context.cpp:151)"]
    end
    
    llama_context --> cvec
    llama_context --> loras
    llama_context --> balloc
    llama_context --> cparams
    llama_context --> process_ubatch
    llama_context --> state_get_size
```

Sources:
- [src/llama-context.h:43-183]()
- [src/llama-context.cpp:87-166]()

## Memory Subsystems

Model memory in KoboldCpp is abstracted via `llama_memory_i`, enabling polymorphic handling of KV caches, recurrent states, and hybrid models [src/llama-memory.h:73-127]().

### KV Cache Architecture
Standard transformer models utilize `llama_kv_cache`, which manages key and value tensor allocations across layers and sequences [src/llama-kv-cache.h:20-118](). Cell metadata is tracked via `llama_kv_cells` to support sequence updates and slicing [src/llama-kv-cells.h:36-76]().

For details on unified vs. per-sequence caching, recurrent memory for Mamba/RWKV, and hybrid variants, see [KV Cache Architecture](#4.1).

Sources:
- [src/llama-kv-cache.h:20-199]()
- [src/llama-kv-cells.h:36-76]()
- [src/llama-memory.h:73-127]()

## Context Optimization Strategies

KoboldCpp implements optimization techniques to handle long contexts efficiently, including sliding window attention, context shifting (`seq_add`), and KV cache pruning (`seq_rm`) [src/llama-memory.h:110-114](). These routines are managed through `llama_memory_i::init_update()` and related interface methods [src/llama-memory.h:96-114]().

For details on SmartContext, ContextShift, FastForward, and branching mechanisms, see [Context Optimization Strategies](#4.2).

Sources:
- [src/llama-memory.h:96-114]()

## Batch Processing and Splitting

Input batches are processed by splitting them into micro-batches (`llama_ubatch`) managed by `llama_batch_allocr` [src/llama-context.cpp:93](). The memory context interface (`llama_memory_context_i`) coordinates iteration over these micro-batches during evaluation [src/llama-memory.h:51-67]().

For details on batch validation, splitting strategies, and micro-batch processing, see [Batch Processing and Splitting](#4.3).

Sources:
- [src/llama-batch.h:15-69]()
- [src/llama-memory.h:51-67]()

## State Serialization

KoboldCpp supports full state serialization, allowing KV cache snapshots and session states to be saved to disk or loaded into memory [src/llama-context.h:150-183](). The `llama_context` exposes methods like `state_save_file()`, `state_load_file()`, and sequence-specific counterparts for slot management [src/llama-context.h:160-183]().

For details on KV cache snapshots, slot APIs, and multiuser state management, see [State Serialization](#4.4).

Sources:
- [src/llama-context.h:150-183]()
- [src/llama-kv-cache.h:149-153]()

---

# Page: KV Cache Architecture

# KV Cache Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache-iswa.cpp](src/llama-kv-cache-iswa.cpp)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory-hybrid.cpp](src/llama-memory-hybrid.cpp)
- [src/llama-memory-hybrid.h](src/llama-memory-hybrid.h)
- [src/llama-memory-recurrent.cpp](src/llama-memory-recurrent.cpp)
- [src/llama-memory-recurrent.h](src/llama-memory-recurrent.h)
- [src/llama-memory.h](src/llama-memory.h)

</details>



## Purpose and Scope

This document explains the memory management architecture for storing intermediate attention states and recurrent hidden states during inference in KoboldCpp. KoboldCpp implements an abstract memory interface (`llama_memory_i`) with multiple concrete implementations to support standard KV caching for attention-based transformers, recurrent memory for state-space models like Mamba and RWKV, hybrid variants for mixed architectures, and incremental sliding window attention (iSWA) variants.

For information about how the KV cache interacts during inference graph construction, see [Inference Graph Construction](#6.2). For details on context management and optimization strategies, see [Context Optimization Strategies](#4.2).

---

## Memory Type Hierarchy

KoboldCpp organizes memory management around the abstract interface `llama_memory_i` [src/llama-memory.h:73-127](). Concrete classes implement different memory backends for transformers, state-space models, and hybrid architectures.

Title: Memory Type Hierarchy and Code Entities
```mermaid
graph TB
    subgraph "Interface Layer"
        llama_memory_i["llama_memory_i<br/>Defined in src/llama-memory.h:73"]
        llama_memory_context_i["llama_memory_context_i<br/>Defined in src/llama-memory.h:51"]
    end

    subgraph "Concrete Implementations"
        llama_kv_cache["llama_kv_cache<br/>Defined in src/llama-kv-cache.h:20"]
        llama_memory_recurrent["llama_memory_recurrent<br/>Defined in src/llama-memory-recurrent.h"]
        llama_memory_hybrid["llama_memory_hybrid<br/>Defined in src/llama-memory-hybrid.h:19"]
        llama_kv_cache_iswa["llama_kv_cache_iswa<br/>Defined in src/llama-kv-cache-iswa.h"]
    end

    llama_memory_i --> llama_kv_cache
    llama_memory_i --> llama_memory_recurrent
    llama_memory_i --> llama_memory_hybrid
    llama_memory_i --> llama_kv_cache_iswa

    llama_memory_hybrid --> mem_attn["mem_attn<br/>llama_kv_cache"]
    llama_memory_hybrid --> mem_recr["mem_recr<br/>llama_memory_recurrent"]

    llama_kv_cache_iswa --> kv_base["kv_base<br/>llama_kv_cache"]
    llama_kv_cache_iswa --> kv_swa["kv_swa<br/>llama_kv_cache"]
```

**Sources:** [src/llama-memory.h:51-127](), [src/llama-kv-cache.h:20](), [src/llama-memory-hybrid.h:19-91](), [src/llama-kv-cache-iswa.cpp:17-119]()

The `llama_memory_i` interface defines virtual functions for batch initialization (`init_batch`), buffer simulation (`init_full`), update preparation (`init_update`), and sequence manipulation (`seq_rm`, `seq_cp`, `seq_keep`, `seq_add`, `seq_div`) [src/llama-memory.h:88-117]().

---

## KV Cache Implementations: Unified vs. Per-Sequence

The `llama_kv_cache` class handles key-value tensor allocations across layers. It supports two main modes controlled by the `unified` parameter [src/llama-kv-cache.cpp:85]():

- **Unified Caching (`unified = true`)**: Sets `n_stream = 1`, meaning all active sequences share a single global KV tensor stream. This is typically used for multi-choice evaluation (e.g., HellaSwag, Winogrande) or single-stream autoregressive generation [src/llama-memory-hybrid.cpp:81]().
- **Per-Sequence Caching (`unified = false`)**: Sets `n_stream = n_seq_max`, assigning dedicated stream allocations and independent cell tracks to each sequence ID up to `n_seq_max` [src/llama-kv-cache.cpp:84]().

### Initialization Parameters

The `llama_kv_cache` constructor initializes layer descriptors, cell trackers, and tensor buffers [src/llama-kv-cache.cpp:65-162]().

| Parameter | Code Entity / Field | Description |
|-----------|---------------------|-------------|
| `type_k`, `type_v` | `ggml_type type_k`, `type_v` | Quantization formats for key and value tensors (e.g., `GGML_TYPE_F32`, `GGML_TYPE_Q8_0`) [src/llama-kv-cache.h:163-164](). |
| `v_trans` | `bool v_trans` | Transposes V tensor storage layout, required for Flash Attention kernels [src/llama-kv-cache.cpp:83](). |
| `unified` | `bool unified` | Toggles single-stream vs. multi-stream cell partitioning [src/llama-kv-cache.cpp:85](). |
| `kv_size` | `uint32_t kv_size` | Maximum token capacity of the cache [src/llama-kv-cache.cpp:73](). |
| `n_swa` | `uint32_t n_swa` | Sliding window attention span length [src/llama-kv-cache.cpp:76](). |

**Sources:** [src/llama-kv-cache.cpp:65-162](), [src/llama-kv-cache.h:163-164]()

---

## Cell Management and Multi-Stream Layout

Cell tracking and metadata are managed by the `llama_kv_cells` class [src/llama-kv-cells.h:36-557](). Each stream maintains a vector of cells containing position indices, sequence membership bitsets (`std::bitset<LLAMA_MAX_SEQ>`), and accumulated position shifts [src/llama-kv-cells.h:38-46]().

Title: KV Cell and Stream Architecture
```mermaid
graph TB
    subgraph "llama_kv_cache [src/llama-kv-cache.h]"
        layers["layers: std::vector&lt;llama_layer&gt;<br/>Contains layer-wise K/V tensors"]
        v_cells_impl["v_cells_impl: shared_ptr&lt;llama_kv_cells_vec&gt;"]
        v_heads["v_heads: std::vector&lt;uint32_t&gt;<br/>Search head per stream"]
        seq_to_stream["seq_to_stream: std::vector&lt;uint32_t&gt;<br/>Maps seq_id to stream ID"]
    end

    subgraph "llama_kv_cells [src/llama-kv-cells.h]"
        pos["pos: std::vector&lt;llama_pos&gt;<br/>Token positions (-1 if empty)"]
        seq["seq: std::vector&lt;std::bitset&lt;LLAMA_MAX_SEQ&gt;&gt;<br/>Sequence membership mask"]
        shift["shift: std::vector&lt;llama_pos&gt;<br/>RoPE position shift accumulation"]
        used["used: std::set&lt;uint32_t&gt;<br/>Set of non-empty cell indices"]
    end

    v_cells_impl --> v_cells["v_cells: per-stream cell storage"]
    v_cells --> pos
    v_cells --> seq
    v_cells --> shift
    v_cells --> used
```

**Sources:** [src/llama-kv-cache.h:20-198](), [src/llama-kv-cache.cpp:80-146](), [src/llama-kv-cells.h:36-76]()

### Key Cell Operations
- `is_empty(i)`: Checks whether `pos[i] == -1` [src/llama-kv-cells.h:78-83]().
- `rm(i)`: Clears cell metadata at index `i` and updates the `used` set [src/llama-kv-cells.h:228-240]().
- `seq_rm(i, seq_id)`: Removes a specific sequence ID from cell `i`, resetting the cell if no other sequences reference it [src/llama-kv-cells.h:244-254]().

---

## Recurrent Memory for Mamba and RWKV

For state-space and recurrent architectures (e.g., Mamba, RWKV, DeltaNet), KoboldCpp utilizes `llama_memory_recurrent` [src/llama-memory-recurrent.cpp:20-139](). Unlike attention-based KV caches that store token histories, recurrent memory stores hidden states ($R$ and $S$ tensors) per sequence and layer.

```mermaid
graph TB
    subgraph "llama_memory_recurrent [src/llama-memory-recurrent.h]"
        r_l["r_l: std::vector&lt;ggml_tensor*&gt;<br/>Recurrent state tensors R per layer"]
        s_l["s_l: std::vector&lt;ggml_tensor*&gt;<br/>Hidden state tensors S per layer"]
        p_l["p_l: std::vector&lt;ggml_tensor*&gt;<br/>Optional PLE history buffers"]
        cells["cells: std::vector&lt;mem_cell&gt;<br/>Per-sequence state tracking"]
        rs_idx["rs_idx: std::vector&lt;uint32_t&gt;<br/>Recurrent partial rollback indices"]
    end
```

**Sources:** [src/llama-memory-recurrent.cpp:20-116](), [src/llama-memory-recurrent.h]()

Recurrent models cannot have their states partially erased at arbitrary points unless supported by rollback snapshot indices (`n_rs_seq`), as state depends cumulatively on prior token updates [src/llama-memory-recurrent.cpp:182-195]().

---

## Hybrid and ISWA Variants

### Hybrid Memory (`llama_memory_hybrid`)
Models such as Jamba combine attention layers and recurrent/Mamba layers in the same model backbone. `llama_memory_hybrid` manages both `llama_kv_cache` and `llama_memory_recurrent` simultaneously, routing each layer through filter callbacks (`filter_attn` and `filter_recr`) [src/llama-memory-hybrid.cpp:31-65]().

```cpp
mem_attn(new llama_kv_cache(..., filter_attn == nullptr ? [&](int32_t il) { return !hparams.is_recr(il); } : filter_attn)),
mem_recr(new llama_memory_recurrent(..., filter_recr == nullptr ? [&](int32_t il) { return hparams.is_recr(il); } : filter_recr))
```
**Sources:** [src/llama-memory-hybrid.cpp:34-64]()

### Incremental Sliding Window Attention (`llama_kv_cache_iswa`)
For models featuring Sliding Window Attention (SWA), `llama_kv_cache_iswa` partitions layers into a non-SWA base cache (`kv_base`) and a restricted-size SWA cache (`kv_swa`) [src/llama-kv-cache-iswa.cpp:108-118](). The SWA cache capacity is dynamically padded to align with hardware requirements (`n_pad`) and batch buffer slots [src/llama-kv-cache.cpp:100](), [src/llama-kv-cache-iswa.cpp:74-84]().

**Sources:** [src/llama-kv-cache-iswa.cpp:17-119]()

---

## Sources

- `src/llama-context.h` [src/llama-context.h:1-215]()
- `src/llama-context.cpp` [src/llama-context.cpp:1-172]()
- `src/llama-graph.h` [src/llama-graph.h:1-220]()
- `src/llama-graph.cpp` [src/llama-graph.cpp:1-198]()
- `src/llama-memory.h` [src/llama-memory.h:1-129]()
- `src/llama-kv-cache.h` [src/llama-kv-cache.h:1-199]()
- `src/llama-kv-cache.cpp` [src/llama-kv-cache.cpp:1-207]()
- `src/llama-kv-cells.h` [src/llama-kv-cells.h:1-254]()
- `src/llama-memory-recurrent.cpp` [src/llama-memory-recurrent.cpp:1-195]()
- `src/llama-memory-hybrid.h` [src/llama-memory-hybrid.h:1-140]()
- `src/llama-memory-hybrid.cpp` [src/llama-memory-hybrid.cpp:1-191]()
- `src/llama-kv-cache-iswa.cpp` [src/llama-kv-cache-iswa.cpp:1-204]()

---

# Page: Context Optimization Strategies

# Context Optimization Strategies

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



## Purpose and Scope

This document details the technical implementation of context optimization strategies in KoboldCpp, specifically covering SmartContext, ContextShift, FastForward, and the savestate persistence system for branching histories. These strategies mitigate the constraints of fixed-size transformer context windows by intelligently reusing, shifting, truncating, and snapshotting Key-Value (KV) cache allocations.

For information regarding the underlying KV cache architecture and memory structures, see [KV Cache Architecture](). For batch validation and splitting mechanics, see [Batch Processing and Splitting](). For full context serialization APIs, see [State Serialization]().

## Overview

Context optimization features address the limitation that transformer models enforce rigid context length boundaries (e.g., 2048 to 16384+ tokens), whereas interactive writing and roleplay sessions require prolonged token histories. KoboldCpp implements modular strategies configurable via `load_model_inputs` in `expose.h` and managed dynamically within `gpttype_adapter.cpp`.

| Strategy | Flag / Parameter | Purpose | Implementation Entity |
|----------|------------------|---------|-----------------------|
| **SmartContext** | `use_smartcontext` [expose.h:58]() | Preserves matching sub-sequences via Longest Common Subsequence (LCS) during truncation | `gpttype_adapter.cpp` / `smartcontext` [gpttype_adapter.cpp:152]() |
| **ContextShift** | `use_contextshift` [expose.h:59]() | Shifts KV cache position indices backward when limits are breached | `llama_kv_cache` / `gpttype_generate()` [gpttype_adapter.cpp:84]() |
| **FastForward** | `use_fastforward` [expose.h:60]() | Skips redundant token evaluations on prompt resubmission using prefix matching | `ContextFastForward()` [model_adapter.h:143]() |
| **Savestate Branching** | `net_save_slots` [koboldcpp.py:59]() | Snapshots and restores KV cache states across multiple user branches | `gpttype_save_state_kv()` / `gpttype_load_state_kv()` [model_adapter.h:151-152]() |

Sources: `expose.h:58-60`, `model_adapter.h:143-152`, `koboldcpp.py:59-61`, `gpttype_adapter.cpp:152`

## Context Optimization Strategy Selection Flow

The following diagram bridges natural language configuration flags to code-level execution paths inside the inference loop when context limits are reached.

```mermaid
flowchart TD
    START["Context Full Check<br/>(n_past >= n_ctx)"]
    CHECK_RNN["llama_model_is_recurrent()"]
    CHECK_SMART["inputs.use_smartcontext"]
    CHECK_SHIFT["inputs.use_contextshift"]
    CHECK_FF["inputs.use_fastforward"]
    
    RNN_WARN["Bypass Optimization<br/>(Recurrent/Hybrid state)"]
    SMART_OP["Execute LCS Algorithm<br/>LongestCommonSubseq()"]
    SHIFT_OP["Execute Position Shift<br/>llama_kv_cache_seq_add()"]
    TRUNCATE["Standard Truncation<br/>Remove Old Tokens"]
    FASTFWD["Execute Prefix Match<br/>ContextFastForward()"]
    REEVAL["Standard Inference<br/>llama_decode()"]
    
    START --> CHECK_RNN
    CHECK_RNN -->|"True"| RNN_WARN
    CHECK_RNN -->|"False"| CHECK_SMART
    
    RNN_WARN --> TRUNCATE
    
    CHECK_SMART -->|"True"| SMART_OP
    CHECK_SMART -->|"False"| CHECK_SHIFT
    
    SMART_OP --> CHECK_FF
    CHECK_SHIFT -->|"True"| SHIFT_OP
    CHECK_SHIFT -->|"False"| TRUNCATE
    
    SHIFT_OP --> CHECK_FF
    TRUNCATE --> CHECK_FF
    
    CHECK_FF -->|"True"| FASTFWD
    CHECK_FF -->|"False"| REEVAL
```

Sources: `expose.h:58-60`, `model_adapter.h:138-143`, `gpttype_adapter.cpp:84`

## SmartContext Implementation

SmartContext utilizes the Longest Common Subsequence (LCS) algorithm to determine optimal token retention when context compaction is forced. Instead of discarding the oldest tokens uniformly, SmartContext identifies overlapping phrases between the existing history and incoming prompts.

### SmartContext Execution Pipeline

```mermaid
sequenceDiagram
    participant Code as "gpttype_generate()"
    participant Adapter as "gpttype_adapter.cpp"
    participant LCS as "LongestCommonSubseq()"
    participant Cache as "llama_kv_cache"
    
    Code->>Adapter: Context capacity exceeded (n_past >= n_ctx)
    Adapter->>Adapter: Read current_context_tokens
    Adapter->>LCS: LongestCommonSubseq(current_context_tokens, embd_inp)
    LCS-->>Adapter: Common subsequence vector
    
    alt Subsequence Match Found
        Adapter->>Cache: llama_kv_cache_seq_rm() for non-matching ranges
        Adapter->>Adapter: Realign n_past and token tracking buffers
    else No Match
        Adapter->>Cache: Prune oldest token blocks
        Adapter->>Adapter: Reset base offset
    end
```

The smart context vector is tracked internally within `gpttype_adapter.cpp` `[gpttype_adapter.cpp:152]()`, and LCS comparisons are handled via helper definitions declared in `model_adapter.h` `[model_adapter.h:138]`.

Sources: `model_adapter.h:138-140`, `gpttype_adapter.cpp:148-154`

## ContextShift Mechanism

ContextShift prevents absolute out-of-range failures when generating beyond the training context limit by sliding the position window backward. 

When `use_contextshift` is enabled `[expose.h:59]()`, the engine invokes hardware KV cache sequence operations. Rather than dropping the context entirely, `llama_kv_cache` position offsets are adjusted:
1. A predefined segment of the oldest tokens (typically half of `n_ctx`) is removed via sequence removal routines.
2. A negative positional offset is applied to remaining sequence identifiers using `llama_kv_cache_seq_add`, ensuring token positions stay within absolute positional embedding limits.

Sources: `expose.h:55-60`, `gpttype_adapter.cpp:84`

## FastForward Implementation

FastForward optimizes prompt evaluation by scanning incoming input tokens against existing context structures to eliminate redundant evaluations.

### FastForward Processing Architecture

```mermaid
flowchart TD
    INPUT["Incoming Prompt<br/>embd_inp vector"] --> FF_FUNC["ContextFastForward()"]
    
    FF_FUNC --> CHECK_START{"ArrStartWith() match?"}
    
    CHECK_START -->|"Yes (Prefix Match)"| ADVANCE_PAST["n_past += Match Length<br/>Strip processed tokens from embd_inp"]
    CHECK_START -->|"No"| CHECK_SUB{"requireFullSubset = true?"}
    
    CHECK_SUB -->|"Yes"| FIND_INDEX["ArrFindIndexOf() search"]
    CHECK_SUB -->|"No"| FULL_RESET["n_past = 0<br/>Full evaluation required"]
    
    FIND_INDEX --> FOUND_CHECK{"Found at index I?"}
    FOUND_CHECK -->|"Yes"| SET_INDEX["n_past = I<br/>Retain matching prefix cache"]
    FOUND_CHECK -->|"No"| FULL_RESET
    
    ADVANCE_PAST --> DECODE["llama_decode() remainder"]
    SET_INDEX --> DECODE
    FULL_RESET --> DECODE
```

### Key Functions
* `ContextFastForward`: Defined in `model_adapter.h` `[model_adapter.h:143]()`, manages index recalculation and token vector slicing.
* `ArrStartWith`: Validates if `targetArray` opens with `searchSeq` `[model_adapter.h:139]()`.
* `ArrFindIndexOf`: Locates internal subsequence offsets within target token arrays `[model_adapter.h:140]()`.

Sources: `model_adapter.h:138-143`, `expose.h:60`

## Savestate System and Branching

KoboldCpp maintains a dedicated savestate slot architecture to support story branching, allowing users to jump back to earlier conversation states without reloading weights.

### State Persistence and Slot Management

```mermaid
sequenceDiagram
    participant API as "Python Server (koboldcpp.py)"
    participant Expose as "expose.cpp / FFI"
    participant Adapter as "gpttype_adapter.cpp"
    participant KV as "llama_state_seq / KV Cache"
    
    API->>Expose: gpttype_save_state_kv(slot_id)
    Expose->>Adapter: gpttype_calc_new_state_kv() & save routines
    Adapter->>KV: Snapshot KV cache slot [slot_id]
    KV-->>Adapter: Serialization complete
    Adapter-->>API: Return state buffer size
    
    Note over API,KV: User branches story or rewinds
    
    API->>Expose: gpttype_load_state_kv(slot_id)
    Expose->>Adapter: Restore token arrays & logits
    Adapter->>KV: Restore KV cache snapshot [slot_id]
    KV-->>Adapter: Cache restored successfully
    Adapter-->>API: Ready for generation from branch point
```

### Slot Management Functions
* `gpttype_save_state_kv(int slot)`: Serializes current KV cache state into memory slot `[model_adapter.h:151]()`.
* `gpttype_load_state_kv(int slot)`: Restores KV cache state from slot `[model_adapter.h:152]()`.
* `get_oldest_slot(int excludeSlotId)`: Selects eviction targets in LRU fashion when `net_save_slots` limits are reached `[koboldcpp.py:59]`, `[model_adapter.h:154]()`.
* `touch_slot(int slot)`: Updates access timestamps for LRU cache tracking `[model_adapter.h:155]()`.

Sources: `koboldcpp.py:59-61`, `model_adapter.h:147-156`, `expose.h:32-95`

---

# Page: Batch Processing and Splitting

# Batch Processing and Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llama-batch.cpp](src/llama-batch.cpp)
- [src/llama-batch.h](src/llama-batch.h)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)

</details>



This page documents batch validation, field auto-generation, splitting strategies, and micro-batch processing (`llama_batch`, `ubatch`) within KoboldCpp's inference core. Batch processing transforms user-provided input batches into validated, complete structures and divides them into micro-batches suitable for execution by the C++ inference engine.

Sources: `[src/llama-batch.h:72-173]()`, `[src/llama-batch.cpp:1-23]()`

---

## Overview

The batch processing pipeline coordinates input ingestion through three sequential phases implemented by `llama_batch_allocr`:
1. **Validation**: Verifies that input batch structures, token ranges, and sequence identifiers conform to model limits `[src/llama-batch.cpp:25-68]()`.
2. **Auto-generation**: Populates missing or null fields (`pos`, `seq_id`, `logits`) with computed default values `[src/llama-batch.cpp:70-147]()`.
3. **Splitting**: Divides the validated batch into smaller micro-batches (`llama_ubatch`) using configurable strategies to fit context memory constraints `[src/llama-batch.cpp:342-540]()`.

Sources: `[src/llama-batch.h:72-173]`, `[src/llama-batch.cpp:25-147]()`

---

## Batch Structure (`llama_batch`)

The `llama_batch` struct aggregates input data for encoding or decoding passes. It acts as the primary data exchange structure between Python orchestration and the C++ core.

```mermaid
graph TB
    subgraph "Code Entity Space"
        LB["llama_batch (include/llama.h)"]
        BA["llama_batch_allocr (src/llama-batch.h)"]
        UB["llama_ubatch (src/llama-batch.h)"]
    end

    subgraph "Data Flow"
        LB -->|"init()"| BA
        BA -->|"split_simple / split_equal"| UB
    end

    style LB fill:#fff,stroke:#333,stroke-width:2px
    style BA fill:#fff,stroke:#333,stroke-width:2px
    style UB fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: Batch Lifecycle Data Flow from `llama_batch` to `llama_ubatch` via `llama_batch_allocr`.*

Sources: `[src/llama-batch.h:15-69]`, `[src/llama-batch.cpp:25-35]()`

---

## Batch Validation

Validation occurs inside `llama_batch_allocr::init()` `[src/llama-batch.cpp:25-68]()`. It checks several invariants:
- `n_seq_max <= LLAMA_MAX_SEQ` (1024) `[src/llama-batch.cpp:44-47]()`.
- Token IDs fall within `[0, vocab.n_tokens())` `[src/llama-batch.cpp:50-56]()`.
- Sequence IDs are within valid bounds `[0, n_seq_max)` `[src/llama-batch.cpp:58-67]`.

```mermaid
graph TD
    subgraph "Validation Flow in llama_batch_allocr::init()"
        A["Input llama_batch"] --> B{{"n_seq_max <= LLAMA_MAX_SEQ?"}}
        B -->|No| C["Log Error & Return false"]
        B -->|Yes| D{{"token[i] in [0, vocab.n_tokens)?"}}
        D -->|No| C
        D -->|Yes| E{{"seq_id[i][s] in [0, n_seq_max)?"}}
        E -->|No| C
        E -->|Yes| F["Proceed to Auto-Generation"]
    end
```
*Diagram 2: Validation check pipeline in `llama_batch_allocr::init`.*

Sources: `[src/llama-batch.cpp:25-68]()`

---

## Auto-generation of Missing Fields

When batch fields are omitted (`nullptr`), `llama_batch_allocr::init()` auto-generates them:
- **Positions (`pos`)**: Automatically calculated sequentially based on sequence memory maxima `[src/llama-batch.cpp:90-118]()`.
- **Sequence IDs (`seq_id`)**: Default to sequence `0` if unspecified `[src/llama-batch.cpp:81-88]()`.
- **Logits (`logits`)**: Configured depending on `output_all` (whether all tokens or only the trailing token output logits) `[src/llama-batch.cpp:120-130]()`.

Sources: `[src/llama-batch.cpp:70-147]()`

---

## Micro-batch Structure (`llama_ubatch`)

A `llama_ubatch` represents an atomic micro-batch consumed by `llama_context::process_ubatch()` `[src/llama-context.h:138-142]()`. It tracks multi-dimensional positions (`n_pos`) for architectures like M-RoPE and unique sequence groupings `[src/llama-batch.h:15-69]()`.

Sources: `[src/llama-batch.h:15-69]`, `[src/llama-context.h:138-142]()`

---

## Splitting Strategies

`llama_batch_allocr` provides three distinct splitting methods depending on workload characteristics:
1. **`split_simple(uint32_t n_ubatch)`**: Sequentially carves chunks of size `n_ubatch` without regard to sequence boundaries `[src/llama-batch.cpp:103]()`.
2. **`split_equal(uint32_t n_ubatch, bool sequential, uint32_t n_keep_tail)`**: Distributes tokens equally across active sequences (`equal_seqs = true`) `[src/llama-batch.cpp:108]()`.
3. **`split_seq(uint32_t n_ubatch)`**: Isolates token chunks per unique sequence set `[src/llama-batch.cpp:111]()`.

Sources: `[src/llama-batch.h:103-111]`, `[src/llama-batch.cpp:342-540]()`

---

## Batch Allocator Lifecycle

```mermaid
stateDiagram-v2
    state "llama_batch_allocr" as BA {
        [*] --> Uninitialized
        Uninitialized --> Initialized : init(...)
        Initialized --> Splitting : split_simple() / split_equal()
        Splitting --> Splitting : Advance n_used
        Splitting --> Exhausted : ubatch.n_tokens == 0
        Exhausted --> Initialized : split_reset()
    }
```
*Diagram 3: State transition lifecycle of `llama_batch_allocr`.*

Sources: `[src/llama-batch.cpp:25-340]()`

---

## Integration with Memory Systems

The batch allocator interfaces directly with `llama_memory_i::init_batch()` to produce micro-batches compatible with the KV cache layout (`slot_info`) `[src/llama-memory.h:88-91]`, `[src/llama-kv-cache.h:34-92]()`.

Sources: `[src/llama-memory.h:88-91]`, `[src/llama-kv-cache.h:34-92]()`

---

# Page: State Serialization

# State Serialization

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
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)

</details>



## Purpose and Scope

State serialization in KoboldCpp provides the mechanism to save and restore the complete inference state of a `llama_context` [src/llama-context.h:87](). This includes the contents of the KV cache, current token positions, and associated metadata. This system is the technical foundation for features like branching narratives, session persistence, and multiuser context management.

KoboldCpp extends the base serialization of llama.cpp by integrating it into a slot-based system managed via the Python orchestration layer [koboldcpp.py:59]().

Sources: [src/llama-context.h:87](), [expose.h:1](), [koboldcpp.py:59]()

## State Types and Scope

KoboldCpp manages state at two primary levels: the C++ core context and the Python-managed "savestate" slots.

| State Type | Scope | Implementation Entity | Use Case |
|------------|-------|-----------------------|----------|
| **Full Context State** | Entire KV cache and context metadata | `llama_context` [src/llama-context.h:87]() | Complete session backup/restore |
| **Savestate Slots** | Snapshots of the model state | `savestate_data` [gpttype_adapter.cpp:1-173]() | Branching narratives, "undo" functionality |
| **Sequence State** | Data for a specific sequence ID | `llama_kv_cache` [src/llama-kv-cache.cpp:65]() | Multiuser mode isolation |

Sources: [src/llama-context.h:87](), [src/llama-kv-cache.cpp:65](), [gpttype_adapter.cpp:1]()

## State Serialization Architecture

The following diagram bridges the high-level Python slot operations to the underlying C++ serialization logic and core engine functions.

Title: "State Serialization Code Entity Mapping"

```mermaid
graph TB
    subgraph "Python Orchestration Layer"
        P_API["koboldcpp.py API Endpoint"]
        P_SLOT["Slot Management Logic"]
    end
    
    subgraph "C++ FFI Adapter Layer"
        CPP_SAVE["gpttype_save_state_kv(slot)"]
        CPP_LOAD["gpttype_load_state_kv(slot)"]
        CPP_CALC["gpttype_calc_new_state_kv()"]
    end
    
    subgraph "Llama Core & KV Engine"
        CORE_CTX["llama_context"]
        CORE_KV["llama_kv_cache"]
    end

    P_API --> P_SLOT
    P_SLOT -->|ctypes FFI| CPP_SAVE
    P_SLOT -->|ctypes FFI| CPP_LOAD
    P_SLOT -->|ctypes FFI| CPP_CALC
    CPP_SAVE --> CORE_CTX
    CPP_LOAD --> CORE_CTX
    CPP_CALC --> CORE_KV
    CORE_CTX --> CORE_KV
```

Sources: [koboldcpp.py:59](), [model_adapter.h:147](), [src/llama-context.h:87]()

## Savestate Slots and Branching

KoboldCpp implements a slot system for rapid state switching, declared in `model_adapter.h` and implemented across adapter files [model_adapter.h:147]().

### Slot Management Functions
- `gpttype_calc_new_state_kv()`: Calculates bytes required for a new save state [model_adapter.h:147]().
- `gpttype_calc_old_state_kv(int slot)`: Retrieves the size of an existing slot state [model_adapter.h:149]().
- `gpttype_save_state_kv(int slot)`: Captures the current `llama_context` state and stores it in the specified slot index [model_adapter.h:151]().
- `gpttype_load_state_kv(int slot)`: Restores the `llama_context` from a previously saved slot [model_adapter.h:152]().
- `get_oldest_slot(int excludeSlotId)`: Implements a Least Recently Used (LRU) policy for slot recycling when limits are reached [model_adapter.h:154]().
- `touch_slot(int slot)`: Updates the timestamp or usage marker for LRU tracking [model_adapter.h:155]().

### Use Case: Branching Narratives
When a user makes a choice in a story, the system saves the current state to a slot. If the user wants to go back and try a different branch, the system performs a `gpttype_load_state_kv` call, which instantly restores the KV cache to the branching point without re-processing the entire prompt history.

Sources: [model_adapter.h:147-156](), [gpttype_adapter.cpp:1]()

## Multiuser Mode and Sequence State

In multiuser mode, KoboldCpp leverages sequence isolation within the unified `llama_kv_cache` structure [src/llama-kv-cache.cpp:65]().

Title: "Multiuser Sequence State Flow"

```mermaid
graph LR
    subgraph "llama_kv_cache"
        CELL_A["Stream 0 KV Cells"]
        CELL_B["Stream 1 KV Cells"]
    end

    subgraph "Model Adapter Layer"
        SAVE_SEQ["gpttype_save_state_kv(slot)"]
        LOAD_SEQ["gpttype_load_state_kv(slot)"]
    end

    CELL_A --> SAVE_SEQ
    CELL_B --> SAVE_SEQ
    SAVE_SEQ --> LOAD_SEQ
    LOAD_SEQ --> CELL_A
    LOAD_SEQ --> CELL_B
```

The system manages concurrent users by tracking active slots (`net_save_slots`) and isolating sequence contexts across requests [koboldcpp.py:59]().

Sources: [src/llama-kv-cache.cpp:65](), [model_adapter.h:147](), [koboldcpp.py:59]()

## API Reference (`ctypes` & `expose.h` Interface)

The Python layer interacts with the C++ state system through exported functions defined in `expose.h` and helper functions in `model_adapter.h`.

| Function | Purpose | Source |
|----------|---------|--------|
| `gpttype_save_state_kv(int slot)` | Saves current KV state to memory slot | [model_adapter.h:151]() |
| `gpttype_load_state_kv(int slot)` | Loads KV state from memory slot | [model_adapter.h:152]() |
| `gpttype_clear_state_kv(bool shrink)` | Clears the current context KV cache | [model_adapter.h:153]() |
| `gpttype_calc_new_state_kv()` | Calculates bytes required for a new save | [model_adapter.h:147]() |
| `get_identical_existing_slot()` | Checks for duplicate active states | [model_adapter.h:156]() |

Sources: [expose.h:1](), [model_adapter.h:147-156]()

## Implementation Flow: Save/Load Sequence

The serialization process follows a strict flow to ensure memory safety, avoiding dynamic allocation within the adapter during high-frequency calls:

1. **Size Calculation**: The system calls `gpttype_calc_new_state_kv()` to determine buffer byte requirements [model_adapter.h:147]().
2. **Buffer Allocation**: C++ or Python allocates a fixed-size byte buffer matching the context requirements.
3. **State Extraction/Injection**: `llama_state_get_data` or `llama_state_set_data` is invoked on the active `llama_context` [src/llama-context.h:87]().
4. **Slot Tracking**: The adapter records token counts and updates LRU metadata via `touch_slot()` [model_adapter.h:155]().

Sources: [model_adapter.h:147-155](), [src/llama-context.h:87]()

## Troubleshooting and Performance

- **Memory Usage**: Each savestate slot consumes memory proportional to the active context size (`maxctx`). Large contexts (e.g., 16k+) across multiple slots can exhaust system RAM [koboldcpp.py:59-74]().
- **Version Mismatch**: Reloading models across incompatible codebase revisions can invalidate existing binary blobs if internal tensor layouts shift.
- **SmartContext Integration**: When context shifting or smart context optimizations are active, serialization routines must correctly serialize non-contiguous active KV blocks [expose.h:58]().

Sources: [koboldcpp.py:59-74](), [expose.h:58]()

---

# Page: Hardware Acceleration

# Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-alloc.h](ggml/include/ggml-alloc.h)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [tools/rpc/rpc-server.cpp](tools/rpc/rpc-server.cpp)

</details>



This page provides an overview of the hardware acceleration system in KoboldCpp, which leverages the GGML backend architecture (`ggml_backend_t`) to execute model inference across CPUs, NVIDIA GPUs, AMD GPUs, Apple Silicon, and cross-platform GPU APIs. The acceleration layer abstracts hardware-specific compute kernels, device memory management, and multi-device scheduling behind unified APIs.

For detailed information on specific hardware backends and configuration, refer to the child pages:
- Backend Selection and Configuration: [Backend Selection and Configuration](#5.1)
- CPU Backend Implementation: [CPU Backend Implementation](#5.2)
- CUDA Backend (NVIDIA GPUs): [CUDA Backend (NVIDIA GPUs)](#5.3)
- Vulkan Backend (Cross-Platform GPU): [Vulkan Backend (Cross-Platform GPU)](#5.4)
- Metal Backend (Apple Silicon): [Metal Backend (Apple Silicon)](#5.5)
- HIP Backend (AMD GPUs): [HIP Backend (AMD GPUs)](#5.6)
- Multi-GPU, RPC and Split Buffers: [Multi-GPU, RPC and Split Buffers](#5.7)

---

## Backend Abstraction Architecture

The GGML backend subsystem decouples model graph evaluation from underlying hardware implementations. The core abstraction consists of backend device registries (`ggml_backend_reg_t`), backend instances (`ggml_backend_t`), and operation interfaces (`ggml_backend_i`) defined in `ggml-backend.h` and `ggml-backend-impl.h`.

```mermaid
graph TB
    subgraph "Application_Layer"
        APP["koboldcpp.py"]
        EXPOSE["expose.cpp"]
    end
    
    subgraph "Backend_Registry"
        REG["ggml_backend_reg_t"]
        DEV["ggml_backend_dev_t"]
    end
    
    subgraph "Compute_Backends"
        CPU["ggml_backend_t (CPU)"]
        CUDA["ggml_backend_t (CUDA)"]
        VULKAN["ggml_backend_t (Vulkan)"]
        METAL["ggml_backend_t (Metal)"]
        RPC["ggml_backend_t (RPC)"]
    end
    
    APP --> EXPOSE
    EXPOSE --> REG
    REG --> DEV
    DEV --> CPU
    DEV --> CUDA
    DEV --> VULKAN
    DEV --> METAL
    DEV --> RPC
```
**Backend Registry and Device Routing Flow**
*Sources: [ggml/include/ggml-backend.h:27-30](), [ggml/src/ggml-backend.cpp:11-30]() *

Each backend implements the `ggml_backend_i` function table structure, which exposes hooks for graph execution (`ggml_backend_graph_compute`), asynchronous tensor copies (`ggml_backend_tensor_get_async`), and synchronization (`ggml_backend_synchronize`) [ggml/src/ggml-backend-impl.h:121-144]().

---

## Buffer Types and Memory Management

Memory allocation for weights and compute activations is mediated through backend buffer types (`ggml_backend_buffer_type_t`) and concrete buffer instances (`ggml_backend_buffer_t`) [ggml/include/ggml-backend.h:24-25](). 

- **Buffer Types (`ggml_backend_buffer_type_t`)**: Encapsulate hardware-specific memory allocators via `ggml_backend_buffer_type_i`, determining alignment rules (`ggml_backend_buft_get_alignment`) and maximum allocation sizes (`ggml_backend_buft_get_max_size`) [ggml/src/ggml-backend-impl.h:17-29]().
- **Buffer Instances (`ggml_backend_buffer_t`)**: Represent allocated memory blocks on host or device RAM, supporting usage classification (`ggml_backend_buffer_set_usage`) such as `GGML_BACKEND_BUFFER_USAGE_WEIGHTS` or `GGML_BACKEND_BUFFER_USAGE_COMPUTE` [ggml/include/ggml-backend.h:49-67]().
- **Allocators (`ggml_tallocr` and `ggml_gallocr_t`)**: Provide linear tensor allocation within contexts and graph-level topological memory planning to minimize fragmentation during inference [ggml/include/ggml-alloc.h:14-46]().

```mermaid
graph TD
    subgraph "Buffer_Abstractions"
        BUFT["ggml_backend_buffer_type_t"]
        BUF["ggml_backend_buffer_t"]
    end
    
    subgraph "Allocators"
        TALLOC["struct ggml_tallocr"]
        GALLOC["ggml_gallocr_t"]
    end
    
    subgraph "Operations"
        ALLOC_BUF["ggml_backend_buft_alloc_buffer()"]
        INIT_TENS["ggml_backend_buffer_init_tensor()"]
        ALLOC_GRAPH["ggml_gallocr_alloc_graph()"]
    end

    BUFT --> ALLOC_BUF
    ALLOC_BUF --> BUF
    BUF --> INIT_TENS
    BUF --> TALLOC
    TALLOC --> ALLOC_GRAPH
    GALLOC --> ALLOC_GRAPH
```
**Buffer Allocation and Graph Planning Pipeline**
*Sources: [ggml/src/ggml-backend.cpp:34-110](), [ggml/include/ggml-alloc.h:21-48]() *

---

## Hardware Backend Summary

KoboldCpp incorporates multiple acceleration targets managed through unified runtime registration:

1. **CPU Backend**: Utilizes multi-threaded execution pools (`ggml_threadpool`), NUMA-aware memory placement, and SIMD optimizations (AVX2, AVX512, ARM NEON). See [CPU Backend Implementation](#5.2).
2. **CUDA Backend (`--usecuda`)**: NVIDIA GPU acceleration featuring custom GEMM kernels (MMQ), tensor core utilization (MMA), and memory pooling. See [CUDA Backend (NVIDIA GPUs)](#5.3).
3. **Vulkan Backend (`--usevulkan`)**: Cross-platform SPIR-V shader execution supporting cooperative matrices and flash attention across vendors. See [Vulkan Backend (Cross-Platform GPU)](#5.4).
4. **Metal Backend (`--usemetal`)**: Apple Silicon integration leveraging Unified Memory Architecture and simdgroup matrix instructions. See [Metal Backend (Apple Silicon)](#5.5).
5. **HIP Backend (`--usehip`)**: AMD ROCm backend supporting RDNA and CDNA architectures via MFMA/WMMA kernels sharing headers with CUDA. See [HIP Backend (AMD GPUs)](#5.6).
6. **RPC & Distributed Backend**: Enables remote execution and multi-GPU tensor splitting across network nodes via `ggml_backend_rpc_init()` and `tools/rpc/rpc-server.cpp` [ggml/include/ggml-rpc.h:20](), [tools/rpc/rpc-server.cpp:173-195](). See [Multi-GPU, RPC and Split Buffers](#5.7).

---

## Sources
- [ggml/include/ggml-backend.h]()
- [ggml/include/ggml-alloc.h]()
- [ggml/include/ggml-rpc.h]()
- [ggml/src/ggml-backend.cpp]()
- [ggml/src/ggml-backend-impl.h]()
- [ggml/src/ggml-backend-meta.cpp]()
- [ggml/src/ggml-rpc/ggml-rpc.cpp]()
- [tools/rpc/rpc-server.cpp]()

---

# Page: Backend Selection and Configuration

# Backend Selection and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/fit.cpp](common/fit.cpp)
- [common/fit.h](common/fit.h)
- [common/log.cpp](common/log.cpp)
- [common/log.h](common/log.h)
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
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/llama-ext.h](src/llama-ext.h)
- [tools/fit-params/fit-params.cpp](tools/fit-params/fit-params.cpp)

</details>



This page describes how KoboldCpp selects and configures hardware acceleration backends at startup. Backend selection determines which computational library (CPU, CUDA, Vulkan, Metal, etc.) will be loaded to execute model operations.

**Scope**: This page covers command-line arguments for backend selection, library loading mechanisms, GPU device configuration, and the GGML backend registry system. It also covers the `fit-params` tool used for automatic memory fitting.

---

## Backend Selection Overview

KoboldCpp uses a two-phase approach to backend selection:

1.  **Compile-time**: Multiple library variants are compiled for different backends (`koboldcpp_default.dll`, `koboldcpp_cublas.dll`, `koboldcpp_vulkan.dll`, etc.)
2.  **Runtime**: The appropriate library is selected based on command-line arguments and loaded via `ctypes`.

### Backend Priority and Selection Logic

The selection logic is primarily handled in the `init_library()` function within `koboldcpp.py`. It evaluates flags such as `--usecuda`, `--usevulkan`, `--noavx2`, and `--failsafe` to pick the best available binary.

Title: Backend Library Selection Flow
```mermaid
graph TB
    CLI["Command-Line Arguments<br/>--usecuda, --usevulkan, --noavx2, --failsafe"]
    ParseArgs["parse_args()<br/>koboldcpp.py"]
    InitLib["init_library()<br/>koboldcpp.py:724-771"]
    SelectLib{"Library Selection Logic"}
    LoadLib["ctypes.CDLL()<br/>Load Selected Library"]
    
    LibDefault["lib_default<br/>koboldcpp_default.so"]
    LibCUDA["lib_cublas<br/>koboldcpp_cublas.so"]
    LibVulkan["lib_vulkan<br/>koboldcpp_vulkan.so"]
    LibHIP["lib_hipblas<br/>koboldcpp_hipblas.so"]
    LibNoAVX2["lib_noavx2<br/>koboldcpp_noavx2.so"]
    LibFailsafe["lib_failsafe<br/>koboldcpp_failsafe.so"]
    
    SetProps["set_backend_props()<br/>koboldcpp.py:838-879"]
    GGMLReg["GGML Backend Registry<br/>ggml_backend_reg.cpp"]
    
    CLI --> ParseArgs
    ParseArgs --> InitLib
    InitLib --> SelectLib
    
    SelectLib --> LibDefault
    SelectLib --> LibCUDA
    SelectLib --> LibVulkan
    SelectLib --> LibHIP
    SelectLib --> LibNoAVX2
    SelectLib --> LibFailsafe
    
    LibDefault --> LoadLib
    LibCUDA --> LoadLib
    LibVulkan --> LoadLib
    LibHIP --> LoadLib
    LibNoAVX2 --> LoadLib
    LibFailsafe --> LoadLib
    
    LoadLib --> SetProps
    SetProps --> GGMLReg
```
Sources: [koboldcpp.py:703-771](), [koboldcpp.py:838-879](), [ggml/src/ggml-backend-reg.cpp:107-160]()

---

## Command-Line Backend Selection

Backend selection is controlled through command-line flags passed to `koboldcpp.py`. These flags determine which `ctypes` handle will be used for the FFI bridge.

| Flag | Library Selected | Description |
| :--- | :--- | :--- |
| `--usecuda [devices]` | `koboldcpp_cublas.so/dll` | NVIDIA CUDA backend. Devices: `0`, `1`, `2`, `3`, `All`. |
| `--usevulkan [devices]` | `koboldcpp_vulkan.so/dll` | Vulkan backend (cross-platform). Device indices as string. |
| `--usehipblas` | `koboldcpp_hipblas.so/dll` | AMD ROCm/HIP backend for AMD GPUs. |
| `--noavx2` | `koboldcpp_noavx2.so/dll` | CPU backend without AVX2 instructions. |
| `--failsafe` | `koboldcpp_failsafe.so/dll` | Minimal CPU backend for maximum compatibility. |
| (none) | `koboldcpp_default.so/dll` | Default CPU backend (AVX2/AVX512). |

### Runtime Library Selection Logic

The `init_library()` function implements the selection logic with fallback behavior. For example, if `--noavx2` is specified alongside `--usevulkan`, it attempts to load `lib_vulkan_noavx2`.

Title: Library Loading Decision Tree
```mermaid
graph TD
    Start["init_library()"]
    CheckFailsafe{"args.failsafe<br/>AND args.usevulkan?"}
    CheckNoAVX2{"args.noavx2?"}
    CheckCUDA{"args.usecuda?"}
    CheckVulkan{"args.usevulkan?"}
    
    SetVulkanFailsafe["libname = lib_vulkan_failsafe"]
    SetVulkanNoAVX2["libname = lib_vulkan_noavx2"]
    SetFailsafe["libname = lib_failsafe"]
    SetNoAVX2["libname = lib_noavx2"]
    SetCUBLAS["libname = lib_cublas"]
    SetVulkan["libname = lib_vulkan"]
    SetDefault["libname = lib_default"]
    
    LoadDLL["ctypes.CDLL(libname)"]
    
    Start --> CheckFailsafe
    CheckFailsafe -->|Yes| SetVulkanFailsafe
    CheckFailsafe -->|No| CheckNoAVX2
    
    CheckNoAVX2 -->|Yes, Vulkan| SetVulkanNoAVX2
    CheckNoAVX2 -->|Yes, CPU| SetFailsafe
    CheckNoAVX2 -->|No| CheckCUDA
    
    SetFailsafe --> CheckCUDA
    SetNoAVX2 --> CheckCUDA
    SetVulkanNoAVX2 --> LoadDLL
    SetVulkanFailsafe --> LoadDLL
    
    CheckCUDA -->|Yes| SetCUBLAS
    CheckCUDA -->|No| CheckVulkan
    
    SetCUBLAS --> LoadDLL
    CheckVulkan -->|Yes| SetVulkan
    CheckVulkan -->|No| SetDefault
    
    SetVulkan --> LoadDLL
    SetDefault --> LoadDLL
```
Sources: [koboldcpp.py:724-771]()

---

## GPU Device Configuration

After the library is loaded, KoboldCpp configures device visibility and memory splitting via `set_backend_props()` and environment variables.

### Device Selection Implementation
1.  **CUDA/HIP**: Uses `CUDA_VISIBLE_DEVICES` or `HIP_VISIBLE_DEVICES` to restrict the process to specific GPUs [koboldcpp.py:848-863]().
2.  **Vulkan**: Passes a `vulkan_info` string to the C++ layer [koboldcpp.py:875-879](), which then sets `GGML_VK_VISIBLE_DEVICES` using `putenv` in `expose.cpp` [expose.cpp:49-54]().
3.  **Main GPU**: The `--maingpu` flag sets `kcpp_main_gpu` in the `load_model_inputs` struct [expose.h:61](), defining which device handles the primary scratch buffers and final overhead.

### Tensor Splitting
When multiple GPUs are used, the `--tensor_split` flag populates an array of floats representing the proportion of model layers to reside on each device [expose.h:78](). This is processed by the `ggml_backend_scheduler` to distribute the graph across devices.

Sources: [koboldcpp.py:838-879](), [expose.cpp:41-54](), [expose.h:33-95]()

---

## Automatic Memory Fitting (`fit-params`)

KoboldCpp includes a technical utility for automatic memory optimization called `fit-params`. This tool calculates the maximum possible context size and GPU offloading for a given model and hardware configuration.

### Implementation Detail: `llama_params_fit_impl`
The core logic resides in `src/llama.cpp`. It performs a binary search or iterative fit to determine the optimal parameters without exceeding VRAM.

- **Step 1**: It loads the model with `no_alloc = true` to inspect metadata and tensor sizes.
- **Step 2**: It queries the `ggml_backend` for available free memory on each device.
- **Step 3**: It calculates the memory required for the KV cache based on `n_ctx` and the model's architecture.
- **Step 4**: It determines how many layers (`n_gpu_layers`) can fit in the remaining VRAM.

This tool is exposed via the `--autofit` flag in `koboldcpp.py` and mapped to `load_model_inputs` [expose.h:64]().

Sources: [src/llama.cpp:79-202](), [expose.h:33-95]()

---

## GGML Backend Registry

The C++ core utilizes a registration system to manage different hardware backends dynamically.

Title: GGML Backend Registry and Initialization
```mermaid
graph TB
    Registry["ggml_backend_registry<br/>ggml-backend-reg.cpp:111-160"]
    
    RegCUDA["ggml_backend_cuda_reg()"]
    RegMetal["ggml_backend_metal_reg()"]
    RegVulkan["ggml_backend_vk_reg()"]
    RegCPU["ggml_backend_cpu_reg()"]
    
    BackendEntry["ggml_backend_reg_entry<br/>{ reg, handle }"]
    
    DevEnum["ggml_backend_reg_dev_count()"]
    
    DeviceList["devices vector<br/>Available Hardware Devices"]
    
    Registry --> RegCUDA
    Registry --> RegMetal
    Registry --> RegVulkan
    Registry --> RegCPU
    
    RegCUDA --> BackendEntry
    RegMetal --> BackendEntry
    RegVulkan --> BackendEntry
    RegCPU --> BackendEntry
    
    BackendEntry --> DevEnum
    DevEnum --> DeviceList
```
Sources: [ggml/src/ggml-backend-reg.cpp:107-160](), [ggml/src/ggml-backend-reg.cpp:172-187]()

### Backend Initialization Order
Backends are initialized in a specific priority order defined in `ggml-backend-reg.cpp`. CUDA and Metal are prioritized over Vulkan, which is prioritized over the standard CPU backend [ggml/src/ggml-backend-reg.cpp:112-159](). This ensures that if a user has both an NVIDIA GPU and a capable CPU, the GPU backend is selected by default unless overridden.

---

## Runtime vs Compile-time Configuration

| Configuration Type | Entity | Mechanism |
| :--- | :--- | :--- |
| **Compile-time** | Backend Support | Defined by `GGML_USE_CUDA`, `GGML_USE_VULKAN`, etc. in the Makefile/CMake. |
| **Compile-time** | SIMD Support | Determined by `LLAMA_AVX2`, `LLAMA_AVX512` flags during compilation. |
| **Runtime** | Library Loading | Python `ctypes.CDLL` loads the specific `.so`/`.dll` variant [koboldcpp.py:771](). |
| **Runtime** | Threading | `threads` and `blasthreads` passed in `load_model_inputs` [expose.h:35-36](). |
| **Runtime** | GPU Offloading | `gpulayers` and `tensor_split` defined at model load time [expose.h:66, 78](). |

Sources: [koboldcpp.py:724-771](), [expose.h:33-95]()

---

# Page: CPU Backend Implementation

# CPU Backend Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-cpu/arch-fallback.h](ggml/src/ggml-cpu/arch-fallback.h)
- [ggml/src/ggml-cpu/arch/arm/quants.c](ggml/src/ggml-cpu/arch/arm/quants.c)
- [ggml/src/ggml-cpu/arch/arm/repack.cpp](ggml/src/ggml-cpu/arch/arm/repack.cpp)
- [ggml/src/ggml-cpu/arch/loongarch/quants.c](ggml/src/ggml-cpu/arch/loongarch/quants.c)
- [ggml/src/ggml-cpu/arch/powerpc/quants.c](ggml/src/ggml-cpu/arch/powerpc/quants.c)
- [ggml/src/ggml-cpu/arch/riscv/quants.c](ggml/src/ggml-cpu/arch/riscv/quants.c)
- [ggml/src/ggml-cpu/arch/riscv/repack.cpp](ggml/src/ggml-cpu/arch/riscv/repack.cpp)
- [ggml/src/ggml-cpu/arch/s390/quants.c](ggml/src/ggml-cpu/arch/s390/quants.c)
- [ggml/src/ggml-cpu/arch/s390/repack.cpp](ggml/src/ggml-cpu/arch/s390/repack.cpp)
- [ggml/src/ggml-cpu/arch/wasm/quants.c](ggml/src/ggml-cpu/arch/wasm/quants.c)
- [ggml/src/ggml-cpu/arch/x86/quants.c](ggml/src/ggml-cpu/arch/x86/quants.c)
- [ggml/src/ggml-cpu/arch/x86/repack.cpp](ggml/src/ggml-cpu/arch/x86/repack.cpp)
- [ggml/src/ggml-cpu/ggml-cpu-impl.h](ggml/src/ggml-cpu/ggml-cpu-impl.h)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/llamafile/sgemm.cpp](ggml/src/ggml-cpu/llamafile/sgemm.cpp)
- [ggml/src/ggml-cpu/llamafile/sgemm.h](ggml/src/ggml-cpu/llamafile/sgemm.h)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-cpu/quants.c](ggml/src/ggml-cpu/quants.c)
- [ggml/src/ggml-cpu/quants.h](ggml/src/ggml-cpu/quants.h)
- [ggml/src/ggml-cpu/repack.cpp](ggml/src/ggml-cpu/repack.cpp)
- [ggml/src/ggml-cpu/repack.h](ggml/src/ggml-cpu/repack.h)
- [ggml/src/ggml-cpu/simd-mappings.h](ggml/src/ggml-cpu/simd-mappings.h)
- [ggml/src/ggml-cpu/vec.cpp](ggml/src/ggml-cpu/vec.cpp)
- [ggml/src/ggml-cpu/vec.h](ggml/src/ggml-cpu/vec.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml.c](ggml/src/ggml.c)

</details>



The CPU Backend provides tensor computation infrastructure for executing models on CPUs without GPU acceleration. It implements the standard `ggml_backend_i` interface and serves as the fallback backend when GPU backends are unavailable or disabled. The implementation features SIMD vectorization (AVX2/AVX512/NEON/SVE), multi-threaded execution with configurable thread pools, and NUMA-aware memory allocation for multi-socket systems. [ggml/src/ggml-cpu/ggml-cpu.cpp:193-210]().

The CPU backend is structured across multiple compilation units:

**File Structure and Responsibilities**
| File | Language | Purpose |
|------|----------|---------|
| `ggml/src/ggml-cpu/ggml-cpu.cpp` | C++ | Backend interface (`ggml_backend_i`), registration, device management. [ggml/src/ggml-cpu/ggml-cpu.cpp:1-124]() |
| `ggml/src/ggml-cpu/ggml-cpu.c` | C | Core compute logic: `ggml_graph_compute()`, threading, NUMA. [ggml/src/ggml-cpu/ggml-cpu.c:1-197]() |
| `ggml/src/ggml-cpu/ops.cpp` | C++ | Tensor operation implementations (dup, add, mul_mat, etc.). [ggml/src/ggml-cpu/ops.cpp:1-45]() |
| `ggml/src/ggml-cpu/vec.h` | C | Vectorized primitives and dot product headers. [ggml/src/ggml-cpu/vec.h:1-75]() |
| `ggml/src/ggml-cpu/simd-mappings.h` | C/C++ | SIMD abstraction macros for cross-platform vectorization. [ggml/src/ggml-cpu/simd-mappings.h:1-35]() |
| `ggml/src/ggml-cpu/repack.cpp` | C++ | Interleaved matrix layouts and quantization repack kernels. [ggml/src/ggml-cpu/repack.cpp:34-87]() |
| `ggml/src/ggml-cpu/llamafile/sgemm.cpp` | C++ | High-performance multi-threaded CPU matrix multiplication (sgemm). [ggml/src/ggml-cpu/llamafile/sgemm.cpp:33-45]() |
| `ggml/src/ggml-cpu/arch-fallback.h` | C++ | Fallback macro selection for generic vs native SIMD kernels. [ggml/src/ggml-cpu/arch-fallback.h:1-60]() |

Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:1-10](), [ggml/src/ggml-cpu/ggml-cpu.c:1-16](), [ggml/src/ggml-cpu/ops.cpp:1-10](), [ggml/src/ggml-cpu/vec.h:1-15](), [ggml/src/ggml-cpu/simd-mappings.h:1-25](), [ggml/src/ggml-cpu/repack.cpp:1-20](), [ggml/src/ggml-cpu/llamafile/sgemm.cpp:33-55](), [ggml/src/ggml-cpu/arch-fallback.h:1-15]()

## Architecture Overview

The CPU backend implements a layered architecture separating backend interface, graph execution, operation dispatch, and SIMD-optimized kernels.

**CPU Backend Layered Architecture**
```mermaid
graph TD
    subgraph "Backend Registration"
        Registry["ggml_backend_cpu_get_extra_buffer_types"] --> CPUReg["ggml_backend_cpu_context"]
        CPUReg --> InitFunc["ggml_backend_cpu_graph_plan_create"]
    end
    
    subgraph "Backend Interface ggml-cpu.cpp"
        InitFunc --> BackendStruct["ggml_backend<br/>iface: ggml_backend_cpu_i<br/>context: ggml_backend_cpu_context"]
        BackendStruct --> IfaceMethods["ggml_backend_i methods"]
        IfaceMethods --> GraphCompute["graph_compute<br/>ggml_backend_cpu_graph_compute"]
        IfaceMethods --> GraphPlan["graph_plan_create<br/>ggml_backend_cpu_graph_plan_create"]
        BackendStruct --> Context["ggml_backend_cpu_context<br/>n_threads, threadpool, work_data"]
    end
    
    subgraph "Graph Execution ggml-cpu.c"
        GraphCompute --> PlanGraph["ggml_graph_plan(cgraph, n_threads)"]
        PlanGraph --> AllocWork["Allocate work_data buffer"]
        AllocWork --> ComputeGraph["ggml_graph_compute(cgraph, cplan)"]
        ComputeGraph --> NodeLoop["Loop over cgraph nodes"]
        NodeLoop --> Dispatch["Operation Dispatch"]
    end
    
    subgraph "Operation Layer ops.cpp"
        Dispatch --> DupOp["GGML_OP_DUP<br/>ggml_compute_forward_dup"]
        Dispatch --> AddOp["GGML_OP_ADD<br/>Binary Operations"]
        Dispatch --> MulMatOp["GGML_OP_MUL_MAT<br/>Matrix Multiplication"]
        MulMatOp --> GetTraits["type_traits_cpu"]
        GetTraits --> CallVecDot["vec_dot() kernels"]
    end
    
    subgraph "Vectorization and SGEMM Layer"
        CallVecDot --> VecDotF32["ggml_vec_dot_f32()"]
        CallVecDot --> SGEMMKernel["llamafile/sgemm.cpp"]
        SGEMMKernel --> SIMDMacros["SIMD Mappings<br/>AVX2 / AVX512 / NEON / SVE"]
    end
```

Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:42-74](), [ggml/src/ggml-cpu/ggml-cpu.c:130-191](), [ggml/src/ggml-cpu/ops.cpp:17-45](), [ggml/src/ggml-cpu/llamafile/sgemm.cpp:33-55]()

### Backend Initialization and Extra Buffers

The CPU backend manages extra buffer types (such as custom repack buffers or architecture-specific extensions) via `ggml_backend_cpu_get_extra_buffer_types()`. [ggml/src/ggml-cpu/ggml-cpu.cpp:42-74]().

**Backend Initialization Sequence**
```mermaid
sequenceDiagram
    participant App as "Application"
    participant CPUCpp as "ggml-cpu.cpp"
    participant CPUC as "ggml-cpu.c"
    participant Tables as "Lookup Tables"
    
    App->>CPUCpp: ggml_backend_cpu_graph_plan_create()
    CPUCpp->>CPUC: ggml_graph_plan(cgraph, n_threads, threadpool)
    CPUC-->>CPUCpp: ggml_cplan structure
    CPUCpp->>CPUCpp: Allocate work_data buffer
    App->>CPUCpp: ggml_backend_cpu_graph_compute()
    CPUCpp->>CPUC: ggml_graph_compute(cgraph, &cplan)
    Note over CPUC,Tables: Global lookup tables:<br/>ggml_table_f32_f16<br/>ggml_table_gelu_f16
```

Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:42-191](), [ggml/src/ggml-cpu/vec.h:61-66]()

## Threading Model

The CPU backend uses a thread pool model coordinated by `ggml_threadpool` and per-thread compute parameters (`ggml_compute_params`). [ggml/src/ggml-cpu/ggml-cpu.cpp:100-101]().

- **Thread Creation & Synchronization**: On Windows, worker threads are spawned via `CreateThread` and synchronized using `WaitForSingleObject` and interlocked primitives (`InterlockedExchange`, `InterlockedExchangeAdd`). On POSIX systems, `pthread_create` and `pthread_join` are utilized. [ggml/src/ggml-cpu/ggml-cpu.c:154-195]().
- **Graph Execution Planning**: `ggml_graph_plan()` inspects the computation graph and divides work into parallel tasks according to `n_threads`. [ggml/src/ggml-cpu/ggml-cpu.cpp:135]().

Sources: [ggml/src/ggml-cpu/ggml-cpu.cpp:99-110](), [ggml/src/ggml-cpu/ggml-cpu.c:102-195]()

## SIMD Variants and Fallback Architecture

The CPU backend relies heavily on SIMD vectorization across multiple instruction set architectures (ISAs): AVX2, AVX512, ARM NEON, SVE, and RISC-V Vector (RVV). 

### SIMD Abstraction and Fallback

- **`simd-mappings.h`**: Maps generic arithmetic operations (`GGML_F32xt_LOAD`, `GGML_F32xt_FMA`, etc.) to hardware intrinsics depending on preprocessor definitions like `__AVX2__`, `__AVX512F__`, `__ARM_NEON`, or `__ARM_FEATURE_SVE`. [ggml/src/ggml-cpu/simd-mappings.h:1-24]().
- **`arch-fallback.h`**: Automatically reroutes `_generic` function suffixes to standard function names (e.g., `ggml_vec_dot_q4_0_q8_0_generic` mapping to `ggml_vec_dot_q4_0_q8_0`) when native architecture acceleration is disabled (`GGML_CPU_GENERIC`) or when targeting fallback code paths. [ggml/src/ggml-cpu/arch-fallback.h:1-60]().

**SIMD Architecture Routing**
```mermaid
graph TD
    CompileFlags["Compiler Flags (-O3 -mavx2 -mfma)"] --> DefineCheck{"Preprocessor Check"}
    DefineCheck --> |"__AVX2__"| AVX2Path["AVX2 Intrinsics<br/>_mm256_loadu_ps / _mm256_fmadd_ps"]
    DefineCheck --> |"__AVX512F__"| AVX512Path["AVX-512 Intrinsics<br/>_mm512_loadu_ps"]
    DefineCheck --> |"__ARM_NEON"| NEONPath["ARM NEON Intrinsics<br/>vld1q_f32 / vfmaq_f32"]
    DefineCheck --> |"__ARM_FEATURE_SVE"| SVEPath["ARM SVE Intrinsics<br/>svld1_f32 / svmad_f32"]
    DefineCheck --> |"GGML_CPU_GENERIC"| FallbackPath["arch-fallback.h<br/>Generic Scalar Kernels"]
```

Sources: [ggml/src/ggml-cpu/simd-mappings.h:1-180](), [ggml/src/ggml-cpu/arch-fallback.h:1-60]()

## Repack, Vectorized Primitives, and SGEMM

### Repack and Interleaved Layouts
To maximize memory bandwidth and cache efficiency during matrix-vector and matrix-matrix multiplication, tensors can be "repacked" into interleaved block formats.
- `repack.cpp` and architecture-specific implementations (e.g., `arch/arm/repack.cpp`) define functions like `ggml_quantize_mat_q8_0_4x4` and `ggml_quantize_mat_q8_0_4x8` which interleave blocks in steps of 4 or 8 rows. [ggml/src/ggml-cpu/repack.cpp:51-125](), [ggml/src/ggml-cpu/arch/arm/repack.cpp:51-117]().
- Interleaving groups scale factors and quantized nibbles together, eliminating runtime index calculation overhead and permitting direct SIMD vector loads.

### SGEMM (llamafile/sgemm.cpp)
For high-performance matrix multiplication ($C = A^T \cdot B$), the CPU backend incorporates multi-threaded CPU matrix multiplication kernels derived from the Mozilla Foundation's `llamafile/sgemm.cpp`. [ggml/src/ggml-cpu/llamafile/sgemm.cpp:1-45]().
- These kernels maximize L1/L2 cache utilization without dynamic memory allocation overhead.
- Supports specialized fused multiply-add (`madd`) routines across SSE, AVX, AVX2, AVX512, ARM NEON, and RISC-V vector extensions. [ggml/src/ggml-cpu/llamafile/sgemm.cpp:87-189]().

### Vectorized Primitives (`vec.h` and `vec.cpp`)
Fundamental mathematical operations are implemented in `vec.h` and `vec.cpp`:
- **Dot Products**: `ggml_vec_dot_f32`, `ggml_vec_dot_f16`, `ggml_vec_dot_bf16` with unrolled variants like `ggml_vec_dot_f16_unroll`. [ggml/src/ggml-cpu/vec.h:71-74]().
- **Activation Functions**: `ggml_vec_silu_f32`, `ggml_vec_soft_max_f32`, and `ggml_vec_log_soft_max_f32`. [ggml/src/ggml-cpu/vec.h:75-78]().

Sources: [ggml/src/ggml-cpu/repack.cpp:34-125](), [ggml/src/ggml-cpu/arch/arm/repack.cpp:51-117](), [ggml/src/ggml-cpu/llamafile/sgemm.cpp:1-189](), [ggml/src/ggml-cpu/vec.h:1-150]()

## Architecture-Specific Quantizations

The CPU backend implements type traits mapping quantized types (`GGML_TYPE_Q4_0`, `GGML_TYPE_Q8_0`, `K-quants`, etc.) to their respective quantization and dot-product functions (`type_traits_cpu`). [ggml/src/ggml-cpu/ggml-cpu.c:216-241]().

- **Type Traits Mapping**: Each `ggml_type` has an associated `.from_float` and `.vec_dot` function pointer in `type_traits_cpu`. [ggml/src/ggml-cpu/ggml-cpu.c:216-241]().
- **Quantization Rows**: Functions such as `quantize_row_q8_0` and `quantize_row_q8_K` convert floating-point activations into quantized representations optimized for SIMD dot products during inference execution.

Sources: [ggml/src/ggml-cpu/ggml-cpu.c:216-241](), [ggml/src/ggml-cpu/arch-fallback.h:1-35]()

---

# Page: CUDA Backend (NVIDIA GPUs)

# CUDA Backend (NVIDIA GPUs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/argsort.cu](ggml/src/ggml-cuda/argsort.cu)
- [ggml/src/ggml-cuda/argsort.cuh](ggml/src/ggml-cuda/argsort.cuh)
- [ggml/src/ggml-cuda/binbcast.cu](ggml/src/ggml-cuda/binbcast.cu)
- [ggml/src/ggml-cuda/binbcast.cuh](ggml/src/ggml-cuda/binbcast.cuh)
- [ggml/src/ggml-cuda/common.cuh](ggml/src/ggml-cuda/common.cuh)
- [ggml/src/ggml-cuda/convert.cu](ggml/src/ggml-cuda/convert.cu)
- [ggml/src/ggml-cuda/convert.cuh](ggml/src/ggml-cuda/convert.cuh)
- [ggml/src/ggml-cuda/cpy-utils.cuh](ggml/src/ggml-cuda/cpy-utils.cuh)
- [ggml/src/ggml-cuda/cpy.cu](ggml/src/ggml-cuda/cpy.cu)
- [ggml/src/ggml-cuda/cpy.cuh](ggml/src/ggml-cuda/cpy.cuh)
- [ggml/src/ggml-cuda/cross-entropy-loss.cu](ggml/src/ggml-cuda/cross-entropy-loss.cu)
- [ggml/src/ggml-cuda/cross-entropy-loss.cuh](ggml/src/ggml-cuda/cross-entropy-loss.cuh)
- [ggml/src/ggml-cuda/dequantize.cuh](ggml/src/ggml-cuda/dequantize.cuh)
- [ggml/src/ggml-cuda/getrows.cu](ggml/src/ggml-cuda/getrows.cu)
- [ggml/src/ggml-cuda/ggml-cuda.cu](ggml/src/ggml-cuda/ggml-cuda.cu)
- [ggml/src/ggml-cuda/mean.cu](ggml/src/ggml-cuda/mean.cu)
- [ggml/src/ggml-cuda/mean.cuh](ggml/src/ggml-cuda/mean.cuh)
- [ggml/src/ggml-cuda/mma.cuh](ggml/src/ggml-cuda/mma.cuh)
- [ggml/src/ggml-cuda/mmq-load-tiles.cuh](ggml/src/ggml-cuda/mmq-load-tiles.cuh)
- [ggml/src/ggml-cuda/mmq-vec-dot.cuh](ggml/src/ggml-cuda/mmq-vec-dot.cuh)
- [ggml/src/ggml-cuda/mmq.cu](ggml/src/ggml-cuda/mmq.cu)
- [ggml/src/ggml-cuda/mmq.cuh](ggml/src/ggml-cuda/mmq.cuh)
- [ggml/src/ggml-cuda/mmvf.cu](ggml/src/ggml-cuda/mmvf.cu)
- [ggml/src/ggml-cuda/mmvf.cuh](ggml/src/ggml-cuda/mmvf.cuh)
- [ggml/src/ggml-cuda/mmvq.cu](ggml/src/ggml-cuda/mmvq.cu)
- [ggml/src/ggml-cuda/mmvq.cuh](ggml/src/ggml-cuda/mmvq.cuh)
- [ggml/src/ggml-cuda/norm.cu](ggml/src/ggml-cuda/norm.cu)
- [ggml/src/ggml-cuda/norm.cuh](ggml/src/ggml-cuda/norm.cuh)
- [ggml/src/ggml-cuda/out-prod.cu](ggml/src/ggml-cuda/out-prod.cu)
- [ggml/src/ggml-cuda/pad_reflect_1d.cu](ggml/src/ggml-cuda/pad_reflect_1d.cu)
- [ggml/src/ggml-cuda/pad_reflect_1d.cuh](ggml/src/ggml-cuda/pad_reflect_1d.cuh)
- [ggml/src/ggml-cuda/quantize.cu](ggml/src/ggml-cuda/quantize.cu)
- [ggml/src/ggml-cuda/quantize.cuh](ggml/src/ggml-cuda/quantize.cuh)
- [ggml/src/ggml-cuda/reduce_rows.cuh](ggml/src/ggml-cuda/reduce_rows.cuh)
- [ggml/src/ggml-cuda/rope.cu](ggml/src/ggml-cuda/rope.cu)
- [ggml/src/ggml-cuda/rope.cuh](ggml/src/ggml-cuda/rope.cuh)
- [ggml/src/ggml-cuda/set-rows.cu](ggml/src/ggml-cuda/set-rows.cu)
- [ggml/src/ggml-cuda/set-rows.cuh](ggml/src/ggml-cuda/set-rows.cuh)
- [ggml/src/ggml-cuda/softmax.cu](ggml/src/ggml-cuda/softmax.cu)
- [ggml/src/ggml-cuda/ssm-conv.cu](ggml/src/ggml-cuda/ssm-conv.cu)
- [ggml/src/ggml-cuda/ssm-conv.cuh](ggml/src/ggml-cuda/ssm-conv.cuh)
- [ggml/src/ggml-cuda/ssm-scan.cu](ggml/src/ggml-cuda/ssm-scan.cu)
- [ggml/src/ggml-cuda/ssm-scan.cuh](ggml/src/ggml-cuda/ssm-scan.cuh)
- [ggml/src/ggml-cuda/sum.cu](ggml/src/ggml-cuda/sum.cu)
- [ggml/src/ggml-cuda/sumrows.cu](ggml/src/ggml-cuda/sumrows.cu)
- [ggml/src/ggml-cuda/sumrows.cuh](ggml/src/ggml-cuda/sumrows.cuh)
- [ggml/src/ggml-cuda/template-instances/mmq-instance-q1_0.cu](ggml/src/ggml-cuda/template-instances/mmq-instance-q1_0.cu)
- [ggml/src/ggml-cuda/top-k.cu](ggml/src/ggml-cuda/top-k.cu)
- [ggml/src/ggml-cuda/unary.cu](ggml/src/ggml-cuda/unary.cu)
- [ggml/src/ggml-cuda/unary.cuh](ggml/src/ggml-cuda/unary.cuh)
- [ggml/src/ggml-cuda/vecdotq.cuh](ggml/src/ggml-cuda/vecdotq.cuh)
- [ggml/src/ggml-cuda/vendors/cuda.h](ggml/src/ggml-cuda/vendors/cuda.h)
- [ggml/src/ggml-cuda/vendors/hip.h](ggml/src/ggml-cuda/vendors/hip.h)
- [ggml/src/ggml-cuda/vendors/musa.h](ggml/src/ggml-cuda/vendors/musa.h)

</details>



## Purpose and Scope

The CUDA backend (`ggml-cuda`) provides GPU acceleration for GGML tensor operations on NVIDIA hardware, featuring specialized kernel implementations for quantized and floating-point matrix multiplication (MMQ, MMF, MMVQ), Tensor Core primitives (MMA), Flash Attention variants, advanced memory pooling strategies, and vendor compatibility layers for AMD ROCm/HIP and Moore Threads MUSA.

This page documents the CUDA backend architecture, device management, memory allocation pools, kernel dispatch mechanisms, and low-level optimizations. For other hardware backends, see pages 5.4 (Vulkan), 5.5 (Metal), and 5.6 (HIP). For CPU backend details, see page 5.2.

## Backend Architecture and Component Structure

The CUDA backend integrates with the GGML backend interface through a set of core structures, context managers, and dynamically dispatched operation kernels.

Title: CUDA Backend Component Architecture

```mermaid
graph TB
    subgraph "Backend Interface Layer"
        BACKEND["ggml_backend_cuda<br/>(ggml-cuda.cu)"]
        BUFT["ggml_backend_cuda_buffer_type"]
        CTX["ggml_backend_cuda_context"]
    end
    
    subgraph "Device Management"
        INIT["ggml_cuda_init()"]
        PHYS["ggml_cuda_get_physical_device()<br/>(ggml-cuda.cu)"]
        SET_DEV["ggml_cuda_set_device()<br/>(ggml-cuda.cu)"]
    end
    
    subgraph "Kernel Dispatch"
        MUL_MAT_Q["ggml_cuda_mul_mat_q()<br/>(mmq.cu)"]
        SWITCH_TYPE["ggml_cuda_mul_mat_q_switch_type()<br/>(mmq.cu)"]
        MMVQ["ggml_cuda_mul_mat_vec_q<br/>(mmvq.cu)"]
        CPY["cpy_scalar / cpy_scalar_transpose<br/>(cpy.cu)"]
    end
    
    subgraph "Memory Management"
        DEV_MALLOC["ggml_cuda_device_malloc()<br/>(ggml-cuda.cu)"]
        POOL_ALLOC["ggml_cuda_pool_alloc"]
    end
    
    BACKEND --> CTX
    BACKEND --> BUFT
    CTX --> INIT
    CTX --> PHYS
    CTX --> SET_DEV
    CTX --> DEV_MALLOC
    DEV_MALLOC --> POOL_ALLOC
    CTX --> MUL_MAT_Q
    MUL_MAT_Q --> SWITCH_TYPE
    MUL_MAT_Q --> MMVQ
    CTX --> CPY
```

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:1-145](), [ggml/src/ggml-cuda/mmq.cu:8-85](), [ggml/src/ggml-cuda/cpy.cu:14-60]()

## Device Management and Initialization

Device initialization and physical mapping are handled via runtime queries to the CUDA driver API. The function `ggml_cuda_set_device()` resolves virtual device IDs to physical hardware indices before invoking `cudaSetDevice()` [ggml/src/ggml-cuda/ggml-cuda.cu:114-135]().

### Compute Capability Detection

Compute capabilities are defined compile-time and evaluated at runtime via macros and architecture flags in `common.cuh`:

| Architecture | Compute Capability Macro | Numeric Value | Key Features |
|-------------|-------------------------|---------------|--------------|
| Pascal | `GGML_CUDA_CC_PASCAL` | `600` | FP16 basic support, `__dp4a` (`GGML_CUDA_CC_DP4A`) |
| Volta | `GGML_CUDA_CC_VOLTA` | `700` | First-generation Tensor Cores |
| Turing | `GGML_CUDA_CC_TURING` | `750` | INT8 tensor operations, `movmatrix` |
| Ampere | `GGML_CUDA_CC_AMPERE` | `800` | BF16 support, asynchronous copy |
| Ada Lovelace | `GGML_CUDA_CC_ADA_LOVELACE` | `890` | Enhanced L2 cache controls |
| Blackwell | `GGML_CUDA_CC_BLACKWELL` | `1200` | Native MXFP4 / NVFP4 MMA support |
| AMD CDNA | `GGML_CUDA_CC_CDNA1/2/3` | `0x1000000 + ...` | MFMA instructions, accumulator registers |
| AMD RDNA | `GGML_CUDA_CC_RDNA1/2/3/4` | `0x1000000 + ...` | Wave32 execution, WMMA (RDNA3+) |

Sources: [ggml/src/ggml-cuda/common.cuh:46-95]()

## Memory Management and Pooling

Memory allocation supports standard device allocations, unified memory (`cudaMallocManaged`), and virtual memory management (VMM) pools.

### Device Allocation Functions

The function `ggml_cuda_device_malloc()` inspects environment variables (such as `GGML_CUDA_ENABLE_UNIFIED_MEMORY`) to switch between `cudaMalloc` and `cudaMallocManaged` [ggml/src/ggml-cuda/ggml-cuda.cu:143-171](). For HIP platforms, fallback paths handle hardware configurations where managed memory is unsupported [ggml/src/ggml-cuda/ggml-cuda.cu:148-166]().

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:121-172]()

## Breadth of CUDA Op Kernels

The CUDA backend registers a wide range of specialized op kernels. As indexed in `ggml-cuda.cu`, operations are modularized into separate compilation units:

- **Matrix Multiplication & Quantization**: `mmq.cuh`, `mmvq.cuh`, `mmf.cuh`, `mmvf.cuh`
- **Attention & Recurrence**: `fattn.cuh`, `ssm-conv.cuh`, `ssm-scan.cuh`, `gla.cuh`, `gated_delta_net.cuh`
- **Activations & Unary/Binary Ops**: `unary.cuh`, `binbcast.cuh`, `clamp.cuh`, `softcap.cuh`, `softmax.cuh`, `scale.cuh`
- **Reductions & Normalization**: `norm.cuh`, `sum.cuh`, `sumrows.cuh`, `mean.cuh`, `argmax.cuh`, `argsort.cuh`, `top-k.cuh`
- **Data Manipulation**: `cpy.cuh`, `concat.cuh`, `pad.cuh`, `roll.cuh`, `set.cuh`, `set-rows.cuh`, `getrows.cuh`, `im2col.cuh`, `convert.cuh`
- **Convolution & Pooling**: `conv2d.cuh`, `conv2d-dw.cuh`, `conv2d-transpose.cuh`, `conv3d.cuh`, `pool1d.cuh`, `pool2d.cuh`

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:7-74]()

## Quantized Matrix Multiplication (MMQ) and MMVQ

Quantized matrix multiplication (`ggml_cuda_mul_mat_q`) dispatches tensor evaluation through `ggml_cuda_mul_mat_q_switch_type()`, routing each quantization format (`GGML_TYPE_Q4_0`, `GGML_TYPE_Q8_0`, `GGML_TYPE_MXFP4`, etc.) to its corresponding `mul_mat_q_case` template [ggml/src/ggml-cuda/mmq.cu:8-83]().

Title: MMQ Dispatch and Execution Flow

```mermaid
graph TB
    subgraph "Dispatch Space"
        ENTRY["ggml_cuda_mul_mat_q()<br/>(mmq.cu)"]
        SWITCH["ggml_cuda_mul_mat_q_switch_type()<br/>(mmq.cu)"]
        CASE_Q4["mul_mat_q_case<GGML_TYPE_Q4_0>"]
        CASE_Q8["mul_mat_q_case<GGML_TYPE_Q8_0>"]
        CASE_MX["mul_mat_q_case<GGML_TYPE_MXFP4>"]
    end
    
    subgraph "Quantization & SRAM Layout"
        QUANT_Q8["quantize_mmq_q8_1_cuda()<br/>(quantize.cuh)"]
        QUANT_FP4["quantize_mmq_fp4_cuda()<br/>(quantize.cuh)"]
        SRAM_LAYOUT["ggml_cuda_mmq_get_sram_stride()<br/>(mmq.cuh)"]
    end
    
    ENTRY --> SWITCH
    SWITCH --> CASE_Q4
    SWITCH --> CASE_Q8
    SWITCH --> CASE_MX
    
    CASE_Q4 --> QUANT_Q8
    CASE_Q8 --> QUANT_Q8
    CASE_MX --> QUANT_FP4
    QUANT_Q8 --> SRAM_LAYOUT
    QUANT_FP4 --> SRAM_LAYOUT
```

### MMQ Structures and SRAM Layouts

Inputs are repacked into shared memory blocks such as `block_q8_1_mmq` and `block_fp4_mmq` to optimize memory bandwidth and avoid shared memory bank conflicts [ggml/src/ggml-cuda/mmq.cuh:28-60](). The stride function `ggml_cuda_mmq_get_sram_stride()` calculates padding requirements for different quantization SRAM layouts [ggml/src/ggml-cuda/mmq.cuh:133-152]().

Sources: [ggml/src/ggml-cuda/mmq.cu:8-162](), [ggml/src/ggml-cuda/mmq.cuh:28-152]()

## Tensor Cores (MMA) and Low-Level Primitives

The `mma.cuh` header exposes low-level PTX instructions for Tensor Core operations, providing matrix tiles (`tile`) and layout definitions (`data_layout`) [ggml/src/ggml-cuda/mma.cuh:1-100]().

- **Data Layouts**: `DATA_LAYOUT_I_MAJOR` (Turing, Ampere, Ada, Blackwell), `DATA_LAYOUT_I_MAJOR_MIRRORED` (Volta, RDNA3), and `DATA_LAYOUT_J_MAJOR` (CDNA, RDNA4 matrix C) [ggml/src/ggml-cuda/mma.cuh:74-84]().
- **Matrix Operations**: `ggml_cuda_movmatrix()` wraps `movmatrix.sync.aligned` PTX instructions to transpose 8x8 blocks across warp threads [ggml/src/ggml-cuda/mma.cuh:28-40]().

Sources: [ggml/src/ggml-cuda/mma.cuh:1-100]()

## Vendor Compatibility Layers (HIP and MUSA)

To support non-NVIDIA accelerators without maintaining separate backends, compatibility headers map CUDA runtime and driver calls to vendor APIs.

- **AMD ROCm/HIP**: `vendors/hip.h` maps `cudaMalloc` to `hipMalloc`, `cublasHandle_t` to `hipblasHandle_t`, and handles warp intrinsic differences [ggml/src/ggml-cuda/vendors/hip.h:35-148]().
- **Moore Threads MUSA**: `vendors/musa.h` maps runtime functions to `musaMalloc`, `mublasHandle_t`, and custom data types [ggml/src/ggml-cuda/vendors/musa.h:1-151]().

Sources: [ggml/src/ggml-cuda/vendors/hip.h:35-148](), [ggml/src/ggml-cuda/vendors/musa.h:1-151]()

---

# Page: Vulkan Backend (Cross-Platform GPU)

# Vulkan Backend (Cross-Platform GPU)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-vulkan/ggml-vulkan.cpp](ggml/src/ggml-vulkan/ggml-vulkan.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/conv2d_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/conv2d_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/conv3d_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/conv3d_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/copy_from_quant.comp](ggml/src/ggml-vulkan/vulkan-shaders/copy_from_quant.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/copy_to_quant.comp](ggml/src/ggml-vulkan/vulkan-shaders/copy_to_quant.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/count_experts.comp](ggml/src/ggml-vulkan/vulkan-shaders/count_experts.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl](ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/diag.comp](ggml/src/ggml-vulkan/vulkan-shaders/diag.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/generic_binary_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/generic_binary_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/generic_unary_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/generic_unary_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/get_rows_quant.comp](ggml/src/ggml-vulkan/vulkan-shaders/get_rows_quant.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl](ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/glu_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/glu_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/glu_main.glsl](ggml/src/ggml-vulkan/vulkan-shaders/glu_main.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl](ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp](ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_base.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_base.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_iface.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_iface.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_nc.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_nc.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_p021.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_p021.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q2_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q2_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q3_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q3_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q4_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q4_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q5_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q5_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q6_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q6_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rms_norm.comp](ggml/src/ggml-vulkan/vulkan-shaders/rms_norm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_multi.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_multi.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_neox.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_neox.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_norm.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_norm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_params.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_params.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_vision.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_vision.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/sum_rows.glsl](ggml/src/ggml-vulkan/vulkan-shaders/sum_rows.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/tri.comp](ggml/src/ggml-vulkan/vulkan-shaders/tri.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/utils.glsl](ggml/src/ggml-vulkan/vulkan-shaders/utils.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp](ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp)

</details>



This document describes the Vulkan backend implementation in GGML (`ggml/src/ggml-vulkan/ggml-vulkan.cpp`), which provides cross-platform GPU acceleration for tensor operations. The Vulkan backend supports NVIDIA, AMD, Intel, and other GPU vendors through the standard Vulkan API, making it a portable alternative to vendor-specific backends like CUDA or Metal.

For vendor-specific backends, see [CUDA Backend (NVIDIA GPUs)](#5.3), [Metal Backend (Apple Silicon)](#5.5), and [HIP Backend (AMD GPUs)](#5.6). For backend selection and configuration, see [Backend Selection and Configuration](#5.1).

## Architecture Overview

The Vulkan backend is organized into several major subsystems: device management, pipeline compilation, memory management, and compute dispatch. It uses Vulkan compute shaders to execute tensor operations on the GPU, with specialized shader variants for different data types, quantization formats, and hardware capabilities.

Title: Vulkan Backend Architecture and Code Entities
```mermaid
graph TB
    subgraph "GGML Backend Interface"
        BackendReg["ggml_backend_vk_reg"]
        BackendInit["ggml_backend_vk_init"]
        BufferType["ggml_backend_vk_buffer_type"]
    end
    
    subgraph "Device Management — ggml-vulkan.cpp"
        VkDevice["vk_device_struct"]
        PhysicalDevice["vk::PhysicalDevice"]
        LogicalDevice["vk::Device"]
        DetectArch["get_device_architecture()"]
        FaultInfo["ggml_vk_print_device_fault_info()"]
    end
    
    subgraph "Pipeline System"
        PipelineStruct["vk_pipeline_struct"]
        MatmulPipeline["vk_matmul_pipeline"]
        ShaderModule["vk::ShaderModule"]
        PipelineLayout["vk::PipelineLayout"]
    end
    
    subgraph "Shader Compilation — vulkan-shaders-gen.cpp"
        ShaderGen["vulkan-shaders-gen.cpp"]
        GLSLSource["*.comp shaders"]
        GLSLC["execute_command() / glslc"]
        SPIRVBinary["SPIR-V Binaries (.spv)"]
    end
    
    subgraph "Compute Operations — vulkan-shaders/"
        MatMul["mul_mm.comp / mul_mm_cm2.comp"]
        FlashAttn["flash_attn.comp / flash_attn_cm2.comp"]
        MMQ["mul_mmq.comp"]
        MatVec["mul_mat_vec.comp"]
    end
    
    BackendReg --> BackendInit
    BackendInit --> VkDevice
    VkDevice --> PhysicalDevice
    VkDevice --> LogicalDevice
    VkDevice --> DetectArch
    VkDevice --> FaultInfo
    
    VkDevice --> PipelineStruct
    PipelineStruct --> ShaderModule
    PipelineStruct --> PipelineLayout
    
    ShaderGen --> GLSLSource
    GLSLSource --> GLSLC
    GLSLC --> SPIRVBinary
    SPIRVBinary --> ShaderModule
    
    PipelineStruct --> MatMul
    PipelineStruct --> FlashAttn
    PipelineStruct --> MMQ
    PipelineStruct --> MatVec
```

Sources: [ggml/src/ggml-vulkan/ggml-vulkan.cpp:13-160](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:102-207]()

## Device Structure and Capabilities

The `vk_device_struct` encapsulates all device-specific state including hardware properties, supported features, and compiled pipelines. Device initialization involves querying capabilities, detecting GPU architecture via `get_device_architecture()`, and enabling required extensions.

### Device Initialization Flow and Architecture Detection

Title: Vulkan Device Architecture Detection
```mermaid
graph TB
    Start["ggml_backend_vk_init"]
    EnumDevices["Enumerate Physical Devices"]
    QueryProps["device.getProperties()"]
    DetectArch["get_device_architecture()"]
    
    Start --> EnumDevices
    EnumDevices --> QueryProps
    QueryProps --> DetectArch
    
    DetectArch --> CheckAMD["Vendor == AMD (VK_VENDOR_ID_AMD)"]
    DetectArch --> CheckIntel["Vendor == Intel (VK_VENDOR_ID_INTEL)"]
    DetectArch --> CheckNvidia["Vendor == NVIDIA (VK_VENDOR_ID_NVIDIA)"]
    
    CheckAMD --> AMDArch["vk_device_architecture::AMD_GCN / RDNA1 / RDNA2 / RDNA3"]
    CheckIntel --> IntelArch["vk_device_architecture::INTEL_XE1 / INTEL_XE2"]
    CheckNvidia --> NvidiaArch["vk_device_architecture::NVIDIA_PRE_TURING / NVIDIA_TURING"]
```

Sources: [ggml/src/ggml-vulkan/ggml-vulkan.cpp:22-140]()

### Hardware Feature Detection

The backend inspects physical device extensions to select optimal code paths:

| Feature | Detection Method | Impact |
|---------|------------------|--------|
| **Cooperative Matrix** | Query `VK_KHR_cooperative_matrix` extension | Enables tensor core acceleration for matrix multiplication `mul_mm.comp` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:114]() |
| **Cooperative Matrix 2** | Query `VK_NV_cooperative_matrix2` extension | Advanced NVIDIA tensor core and tensor layout optimization `mul_mm_cm2.comp` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:13]() |
| **Integer Dot Product** | Query `VK_KHR_shader_integer_dot_product` | Accelerates quantized dot products and `mul_mmq.comp` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:35-36]() |
| **Subgroup Size Control** | Query `VK_EXT_subgroup_size_control` extension | Configures subgroup wavefront dimensions [ggml/src/ggml-vulkan/ggml-vulkan.cpp:37-38]() |

Sources: [ggml/src/ggml-vulkan/ggml-vulkan.cpp:25-138]()

## Pipeline System and Shader Compilation

The Vulkan backend compiles compute pipelines from GLSL shaders (`ggml/src/ggml-vulkan/vulkan-shaders/`). Each operation provides multiple pipeline variants tailored to data types, quantization formats, and hardware capabilities.

### Shader Compilation Pipeline

The build-time script `vulkan-shaders-gen.cpp` spawns compiler processes using `execute_command()` to translate GLSL source files into SPIR-V binaries embedded into the library.

Title: Shader Generation and Compilation Code Flow
```mermaid
graph LR
    GenMain["vulkan-shaders-gen.cpp:main()"]
    ExecCmd["execute_command()"]
    GLSLC["glslc Compiler"]
    SPIRV[.spv Binary Output]
    HeaderGen["ggml-vulkan-shaders.hpp"]
    
    GenMain -->|"Spawns build tasks"| ExecCmd
    ExecCmd -->|"Invokes"| GLSLC
    GLSLC -->|"Outputs"| SPIRV
    SPIRV -->|"Embedded via"| HeaderGen
```

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:102-207](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:55-92]()

**Supported Shader Data Types:**
The `vulkan-shaders-gen.cpp` script defines standard format tokens (`type_names`) including `f32`, `f16`, `bf16`, `q4_0`, `q4_1`, `q8_0`, K-quants (`q2_k` through `q6_k`), IQ formats (`iq1_s`, `iq2_xxs`, `iq4_nl`), and `mxfp4` [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:63-92]().

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:63-92]()

## Memory Management

Memory buffers are managed via `vk_buffer_struct` which handles allocation, device memory binding, mapping, and sub-allocation [ggml/src/ggml-vulkan/ggml-vulkan.cpp:200-202](). Staging buffers and transfer queues facilitate host-device data synchronization.

Sources: [ggml/src/ggml-vulkan/ggml-vulkan.cpp:200-210]()

## Compute Operations

### Matrix Multiplication Variants

Matrix multiplication routines are dispatched according to hardware support:

#### Standard Matrix Multiplication (`mul_mm.comp`)
Implements shared memory tiling (`buf_a`, `buf_b`) with configurable block dimensions (`BM`, `BN`, `BK`) [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:161-195](). Quantized formats are unpacked on the fly or loaded via specialized vector types [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:55-119]().

#### Cooperative Matrix Path 1 (`mul_mm.comp`)
When `COOPMAT` is enabled, uses `VK_KHR_cooperative_matrix` extensions to execute hardware-accelerated matrix multiply-accumulate steps [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:20-23]().

#### Cooperative Matrix Path 2 (`mul_mm_cm2.comp`)
Optimized for NVIDIA architectures supporting `VK_NV_cooperative_matrix2` and `tensorLayoutNV` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:12-16](). It includes helper functions like `mmDecodeA()` and vector decode variants for quantized weight matrices [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:125-160]().

#### Quantized Matrix Multiplication (`mul_mmq.comp`)
Handles block-quantized weights (such as `block_q8_1_x4_packed128`) using integer dot-product instructions (`VK_KHR_shader_integer_dot_product`) and shared memory block caches (`buf_a`, `buf_b`) [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp:7-35]().

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:1-210](), [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:1-165](), [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp:1-115]()

### Flash Attention Variants

Flash Attention kernels support multi-head attention with grouped-query attention (GQA), sliding window masks, and soft-capping:

- **Scalar/Base Path (`flash_attn.comp`)**: Implements online softmax normalization (`Lf`, `Mf`) and tile-based caching of queries (`Qf`) and keys/values (`kvsh`) [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:45-75]().
- **Cooperative Matrix 1 (`flash_attn_cm1.comp`)**: Utilizes `VK_KHR_cooperative_matrix` with 16x16 tile sizes (`MatBr`, `MatBc`) for tensor core acceleration [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:16-28]().
- **Cooperative Matrix 2 (`flash_attn_cm2.comp`)**: Leverages `VK_NV_cooperative_matrix2` and buffer references (`decodeBufFA_K`, `decodeBufFA_V`) for zero-overhead direct decoding of quantized keys and values [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:39-73]().

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-85](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1-65](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:1-110]()

---
Sources: [ggml/src/ggml-vulkan/ggml-vulkan.cpp:1-16306](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:1-1468](), [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:1-559](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-770](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:1-568](), [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:1-779](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1-663](), [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp:1-319]()

---

# Page: Metal Backend (Apple Silicon)

# Metal Backend (Apple Silicon)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-metal/ggml-metal-common.cpp](ggml/src/ggml-metal/ggml-metal-common.cpp)
- [ggml/src/ggml-metal/ggml-metal-common.h](ggml/src/ggml-metal/ggml-metal-common.h)
- [ggml/src/ggml-metal/ggml-metal-context.m](ggml/src/ggml-metal/ggml-metal-context.m)
- [ggml/src/ggml-metal/ggml-metal-device.cpp](ggml/src/ggml-metal/ggml-metal-device.cpp)
- [ggml/src/ggml-metal/ggml-metal-device.h](ggml/src/ggml-metal/ggml-metal-device.h)
- [ggml/src/ggml-metal/ggml-metal-device.m](ggml/src/ggml-metal/ggml-metal-device.m)
- [ggml/src/ggml-metal/ggml-metal-impl.h](ggml/src/ggml-metal/ggml-metal-impl.h)
- [ggml/src/ggml-metal/ggml-metal-ops.cpp](ggml/src/ggml-metal/ggml-metal-ops.cpp)
- [ggml/src/ggml-metal/ggml-metal-ops.h](ggml/src/ggml-metal/ggml-metal-ops.h)
- [ggml/src/ggml-metal/ggml-metal-tuning.cpp](ggml/src/ggml-metal/ggml-metal-tuning.cpp)
- [ggml/src/ggml-metal/ggml-metal-tuning.h](ggml/src/ggml-metal/ggml-metal-tuning.h)
- [ggml/src/ggml-metal/ggml-metal.cpp](ggml/src/ggml-metal/ggml-metal.cpp)
- [ggml/src/ggml-metal/kernels/fa.metal](ggml/src/ggml-metal/kernels/fa.metal)
- [ggml/src/ggml-metal/kernels/misc.metal](ggml/src/ggml-metal/kernels/misc.metal)
- [ggml/src/ggml-metal/kernels/mul_mv.metal](ggml/src/ggml-metal/kernels/mul_mv.metal)
- [tools/tuning/README.md](tools/tuning/README.md)

</details>



**Purpose**: This document describes the Metal backend implementation in GGML (`ggml-metal`), which provides GPU acceleration for Apple Silicon and macOS devices. The Metal backend enables high-performance tensor operations by compiling compute shaders and dispatching them to Apple GPUs via the Metal framework.

**Scope**: Covers device initialization, shader library loading, pipeline caching, buffer allocation types, op encoding, graph computation, kernel tuning, and simdgroup matmul/flash attention. For general backend selection and configuration, see [Backend Selection and Configuration](). For comparison with other GPU backends, see [CUDA Backend]() and [Vulkan Backend]().

---

## Architecture Overview

The Metal backend is organized into five primary layers spanning device management, pipeline compilation, context orchestration, operation encoding, and the GGML backend interface (`ggml-metal.cpp`).

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Backend Interface Layer [ggml/src/ggml-metal/ggml-metal.cpp]"
        BackendAPI["ggml_backend_t"]
        SharedBuf["ggml_backend_metal_buffer_shared_i"]
        PrivateBuf["ggml_backend_metal_buffer_private_i"]
    end
    
    subgraph "Context Layer [ggml/src/ggml-metal/ggml-metal-context.m]"
        MetalCtx["struct ggml_metal"]
        GraphCompute["ggml_metal_graph_compute()"]
        CmdBufMgmt["ggml_metal_command_buffer"]
    end
    
    subgraph "Operations Layer [ggml/src/ggml-metal/ggml-metal-ops.cpp]"
        MetalOp["struct ggml_metal_op"]
        OpEncode["ggml_metal_op_encode_impl()"]
        MemRanges["ggml_mem_ranges"]
    end
    
    subgraph "Device & Library Layer [ggml/src/ggml-metal/ggml-metal-device.m]"
        MetalDevice["struct ggml_metal_device"]
        MetalLibrary["ggml_metal_library_t"]
        PipelineCache["struct ggml_metal_pipelines"]
    end
    
    subgraph "Apple Metal Framework"
        MTLDevice["id<MTLDevice>"]
        MTLQueue["id<MTLCommandQueue>"]
        MTLLibrary["id<MTLLibrary>"]
        MTLPipeline["id<MTLComputePipelineState>"]
        MTLBuffer["id<MTLBuffer>"]
    end
    
    BackendAPI --> MetalCtx
    MetalCtx --> MetalOp
    MetalOp --> MetalDevice
    
    MetalDevice --> MTLDevice
    MetalDevice --> MTLQueue
    MetalLibrary --> MTLLibrary
    PipelineCache --> MTLPipeline
    SharedBuf --> MTLBuffer
    PrivateBuf --> MTLBuffer
```

Sources: [ggml/src/ggml-metal/ggml-metal.cpp:31-180](), [ggml/src/ggml-metal/ggml-metal-device.h:1-132](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:30-121]()

---

## Device Initialization and Capabilities

The Metal backend initializes through `ggml_metal_device_init()` (invoked via `ggml_metal_device_get()` in [ggml/src/ggml-metal/ggml-metal-device.cpp:21-27]()), which instantiates the `MTLDevice`, queries hardware features, and prepares execution queues and residency sets.

### Device Structure and Flow

```mermaid
graph LR
    DeviceInit["ggml_metal_device_get(device, n_devices)"] --> DeviceImpl["ggml_metal_device_init()"]
    DeviceImpl --> DeviceStruct["struct ggml_metal_device"]
    DeviceStruct --> MTLDevice["mtl_device: id<MTLDevice>"]
    DeviceStruct --> MTLQueue["mtl_queue: id<MTLCommandQueue>"]
    DeviceStruct --> Library["lib: ggml_metal_library_t"]
    DeviceStruct --> Props["props: ggml_metal_device_props"]
```

Sources: [ggml/src/ggml-metal/ggml-metal-device.cpp:21-27](), [ggml/src/ggml-metal/ggml-metal-device.m:1-168]()

---

## Shader Library Loading and Compilation

The Metal backend loads compute kernels from precompiled `.metallib` archives or compiles source code on-the-fly via `ggml_metal_library_init()` or `ggml_metal_library_init_from_source()` [ggml/src/ggml-metal/ggml-metal-device.m:100-131]().

### Library Indexing and Function Constants

The library defines per-kind source files in `GGML_METAL_LIBS` (e.g., `FA`, `MUL_MV`, `MUL_MM`, `QUANTIZE`, `SOFTMAX`, `NORM`, `UNARY`) [ggml/src/ggml-metal/ggml-metal-device.m:112-139](). After loading, `ggml_metal_library_build_index()` populates `fn_to_lib` mapping kernel function names to their compiled library objects [ggml/src/ggml-metal/ggml-metal-device.m:172-182]().

Function constant wrappers (`ggml_metal_cv_t`) allow compile-time specialization of pipelines [ggml/src/ggml-metal/ggml-metal-device.m:46-74]():
- `FC_FLASH_ATTN_EXT_*` [ggml/src/ggml-metal/ggml-metal-impl.h:103-107]()
- `FC_MUL_MV` [ggml/src/ggml-metal/ggml-metal-impl.h:108]()
- `FC_MUL_MM` [ggml/src/ggml-metal/ggml-metal-impl.h:109]()
- `FC_UNARY` [ggml/src/ggml-metal/ggml-metal-impl.h:114]()

Sources: [ggml/src/ggml-metal/ggml-metal-device.m:46-182](), [ggml/src/ggml-metal/ggml-metal-impl.h:103-123]()

---

## Buffer Management and Residency

Buffers are allocated as either **shared** (`MTLResourceStorageModeShared`) or **private** (`MTLResourceStorageModePrivate`) [ggml/src/ggml-metal/ggml-metal.cpp:31-179]().

### Buffer Interface Dispatches

```mermaid
graph TB
    BufferAPI["ggml_backend_buffer_t"] --> CheckMode{"Is Shared?"}
    CheckMode -->|Yes| SharedBuffer["ggml_backend_metal_buffer_shared_i<br/>- get_base()<br/>- set_tensor()<br/>- get_tensor()"]
    CheckMode -->|No| PrivateBuffer["ggml_backend_metal_buffer_private_i<br/>- free_buffer()<br/>- memset_tensor()<br/>- cpy_tensor()"]
```

Sources: [ggml/src/ggml-metal/ggml-metal.cpp:31-179]()

---

## Command Encoding and Concurrency

Graph computations are managed by `ggml_metal_op` structs which initialize an `ggml_metal_encoder_t` wrapper around `MTLComputeCommandEncoder` [ggml/src/ggml-metal/ggml-metal-ops.cpp:30-50]().

### Concurrency and Memory Ranges

Memory safety and concurrency are validated using `ggml_mem_ranges` (`ggml_mem_ranges_init`, `ggml_mem_ranges_check`, `ggml_mem_ranges_add`) to track overlapping source and destination regions within buffers [ggml/src/ggml-metal/ggml-metal-common.h:46-57](). If a conflict is detected, `ggml_metal_op_concurrency_reset()` issues a memory barrier [ggml/src/ggml-metal/ggml-metal-ops.cpp:155-165]().

Sources: [ggml/src/ggml-metal/ggml-metal-ops.cpp:30-181](), [ggml/src/ggml-metal/ggml-metal-common.h:46-57]()

---

## Operation Implementation and Quantization

Operations are encoded via `ggml_metal_op_encode_impl()` which routes tensor operations to specialized pipelines [ggml/src/ggml-metal/ggml-metal-ops.cpp:183-225]().

### Quantized Matrix-Vector Operations

Quantized dot products are implemented in `kernels/mul_mv.metal` using block structures such as `block_q4_0`, `block_q4_1`, `block_q8_0`, and K-quant variants [ggml/src/ggml-metal/kernels/mul_mv.metal:1-151](). For example, `block_q_n_dot_y()` performs unrolled SIMD dot products over quantized blocks and float arrays [ggml/src/ggml-metal/kernels/mul_mv.metal:4-30]().

Sources: [ggml/src/ggml-metal/ggml-metal-ops.cpp:183-225](), [ggml/src/ggml-metal/kernels/mul_mv.metal:1-151]()

---

## Simdgroup Matmul and Flash Attention

Flash Attention is implemented via `ggml_metal_op_flash_attn_ext()` and associated kernels in `kernels/fa.metal` [ggml/src/ggml-metal/ggml-metal-ops.cpp:3100-3540](), [ggml/src/ggml-metal/kernels/fa.metal:1-166]().

### Flash Attention Workflow

```mermaid
graph TB
    StartFA["ggml_metal_op_flash_attn_ext()"] --> CheckVec{"ggml_metal_op_flash_attn_ext_use_vec()"}
    CheckVec -->|Yes| VecKernel["kernel_flash_attn_ext_vec"]
    CheckVec -->|No| RegKernel["kernel_flash_attn_ext"]
    
    RegKernel --> PadKernel["kernel_flash_attn_ext_pad"]
    RegKernel --> BlkKernel["kernel_flash_attn_ext_blk"]
    
    PadKernel --> Dispatch["ggml_metal_encoder_dispatch_threadgroups()"]
    BlkKernel --> Dispatch
    VecKernel --> Dispatch
```

Sources: [ggml/src/ggml-metal/ggml-metal-ops.cpp:3270-3540](), [ggml/src/ggml-metal/kernels/fa.metal:1-166]()

---

## Tuning and Performance Configuration

The Metal backend incorporates hardware-specific performance tuning tables (e.g., `fa_vec_tuned_table` in `ggml-metal-tuning.cpp`) keyed by Apple GPU family (such as Apple7 for M1 series) to optimize threadgroup allocation and vector bucket sizes for Flash Attention [ggml/src/ggml-metal/ggml-metal-tuning.cpp:7-161]().

Sources: [ggml/src/ggml-metal/ggml-metal-tuning.cpp:1-161]()

---

# Page: HIP Backend (AMD GPUs)

# HIP Backend (AMD GPUs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/common.cuh](ggml/src/ggml-cuda/common.cuh)
- [ggml/src/ggml-cuda/ggml-cuda.cu](ggml/src/ggml-cuda/ggml-cuda.cu)
- [ggml/src/ggml-cuda/mma.cuh](ggml/src/ggml-cuda/mma.cuh)
- [ggml/src/ggml-cuda/mmq-config-ampere.cuh](ggml/src/ggml-cuda/mmq-config-ampere.cuh)
- [ggml/src/ggml-cuda/mmq-config-blackwell.cuh](ggml/src/ggml-cuda/mmq-config-blackwell.cuh)
- [ggml/src/ggml-cuda/mmq-config-cdna.cuh](ggml/src/ggml-cuda/mmq-config-cdna.cuh)
- [ggml/src/ggml-cuda/mmq-config-pascal-dp4a.cuh](ggml/src/ggml-cuda/mmq-config-pascal-dp4a.cuh)
- [ggml/src/ggml-cuda/mmq-config-pascal-older.cuh](ggml/src/ggml-cuda/mmq-config-pascal-older.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna2.cuh](ggml/src/ggml-cuda/mmq-config-rdna2.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna3-5.cuh](ggml/src/ggml-cuda/mmq-config-rdna3-5.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna3.cuh](ggml/src/ggml-cuda/mmq-config-rdna3.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna4.cuh](ggml/src/ggml-cuda/mmq-config-rdna4.cuh)
- [ggml/src/ggml-cuda/mmq.cu](ggml/src/ggml-cuda/mmq.cu)
- [ggml/src/ggml-cuda/mmq.cuh](ggml/src/ggml-cuda/mmq.cuh)
- [ggml/src/ggml-cuda/out-prod.cu](ggml/src/ggml-cuda/out-prod.cu)
- [ggml/src/ggml-cuda/quantize.cu](ggml/src/ggml-cuda/quantize.cu)
- [ggml/src/ggml-cuda/quantize.cuh](ggml/src/ggml-cuda/quantize.cuh)
- [ggml/src/ggml-cuda/vendors/cuda.h](ggml/src/ggml-cuda/vendors/cuda.h)
- [ggml/src/ggml-cuda/vendors/hip.h](ggml/src/ggml-cuda/vendors/hip.h)
- [ggml/src/ggml-cuda/vendors/musa.h](ggml/src/ggml-cuda/vendors/musa.h)

</details>



The HIP (Heterogeneous-compute Interface for Portability) backend provides hardware acceleration for AMD GPUs within KoboldCpp. It is implemented as a vendor-specific abstraction over the CUDA backend code, allowing AMD hardware to leverage the highly optimized kernels developed for NVIDIA GPUs with minimal modification.

## Purpose and Scope

The HIP backend enables high-performance inference on AMD hardware ranging from consumer RDNA cards (RX 6000/7000/9000 series) to data-center CDNA accelerators (Instinct MI series). It supports advanced hardware features such as Matrix Fused Multiply-Add (MFMA) on CDNA and Wavefront Matrix Multiply-Accumulate (WMMA) on RDNA3+ architectures [ggml/src/ggml-cuda/common.cuh:67-85]().

Sources: [ggml/src/ggml-cuda/common.cuh:67-85]()

## Architecture and Vendor Abstraction

KoboldCpp implements HIP support by sharing the core logic of the CUDA backend. This is achieved through a set of vendor abstraction headers that map CUDA-specific calls to their HIP equivalents.

### Vendor Mapping
The file `ggml/src/ggml-cuda/vendors/hip.h` acts as a translation layer, using preprocessor macros to redirect CUDA API calls to the ROCm/HIP runtime [ggml/src/ggml-cuda/vendors/hip.h:18-148]():

| CUDA Entity | HIP Equivalent |
|-------------|----------------|
| `cudaError_t` | `hipError_t` |
| `cudaMalloc` | `hipMalloc` |
| `cudaStream_t` | `hipStream_t` |
| `cublasHandle_t` | `hipblasHandle_t` |
| `__shfl_sync` | `__shfl` |

Sources: [ggml/src/ggml-cuda/vendors/hip.h:18-148](), [ggml/src/ggml-cuda/common.cuh:35-41]()

### Architecture Detection
The backend identifies AMD hardware using Target IDs (e.g., `gfx90a`, `gfx1100`). The function `ggml_cuda_parse_id` extracts version information from these strings to determine the Compute Capability (CC) offset by `0x1000000` [ggml/src/ggml-cuda/ggml-cuda.cu:174-201]().

```mermaid
graph TD
    subgraph "Hardware Detection"
        PROP["cudaGetDeviceProperties"]
        PARSE["ggml_cuda_parse_id"]
    end

    subgraph "AMD Architecture Categories"
        CDNA["CDNA (GCN/CDNA1-4)<br/>Wave Size: 64<br/>Features: MFMA"]
        RDNA["RDNA (RDNA1-4)<br/>Wave Size: 32<br/>Features: WMMA (RDNA3+)"]
    end

    PROP --> PARSE_INPUT["devName (e.g. gfx1100)"]
    PARSE_INPUT --> PARSE
    PARSE --> CC["Compute Capability (CC)"]
    CC --> |"CC < 0x1010"| CDNA
    CC --> |"CC >= 0x1010"| RDNA
```
Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:174-201](), [ggml/src/ggml-cuda/common.cuh:67-101]()

## Implementation Details

### Matrix Multiplication (MMQ/MMVQ)
The HIP backend utilizes specialized kernels for Quantized Matrix Multiplication (MMQ) and Matrix-Vector Multiplication (MMVQ).

- **MMQ (Mul Mat Quant):** Uses a tile-based approach defined in `ggml/src/ggml-cuda/mmq.cuh` [ggml/src/ggml-cuda/mmq.cuh:110-157](). Tile dimensions and SRAM layouts are configured per-architecture via headers like `ggml/src/ggml-cuda/mmq-config-rdna3.cuh` and `ggml/src/ggml-cuda/mmq-config-rdna4.cuh`.
- **MMVQ (Mul Mat Vec Quant):** Employs per-architecture parameter tables to optimize batch processing [ggml/src/ggml-cuda/mmq.cu:85-162]().

### Matrix Instructions (MFMA and WMMA)
The backend leverages AMD-specific hardware instructions for accelerated matrix math:
- **MFMA:** Available on CDNA architectures (MI100, MI200, MI300). It performs multiple matrix multiplications per warp subgroup [ggml/src/ggml-cuda/mma.cuh:71-117]().
- **WMMA:** Available on RDNA3 (RX 7000) and newer. The backend defines specific data layouts (`DATA_LAYOUT_I_MAJOR_MIRRORED`) to optimize throughput for these instructions [ggml/src/ggml-cuda/mma.cuh:78-96]().

### Memory Management
The backend supports Unified Memory via `cudaMallocManaged` (mapped to `hipMallocManaged` in `vendors/hip.h`). On certain AMD APU/iGPU configurations, it applies the `hipMemAdviseSetCoarseGrain` hint to optimize memory access patterns [ggml/src/ggml-cuda/ggml-cuda.cu:143-171]().

Sources: [ggml/src/ggml-cuda/mmq.cuh:110-157](), [ggml/src/ggml-cuda/mmq.cu:85-162](), [ggml/src/ggml-cuda/mma.cuh:71-117](), [ggml/src/ggml-cuda/ggml-cuda.cu:143-171]()

## Code Entity Map

The following diagram maps high-level HIP concepts to specific implementation files and functions within the codebase.

```mermaid
graph LR
    subgraph "HIP Runtime Bridge"
        HIP_H["vendors/hip.h"]
        CU_CU["ggml-cuda.cu"]
    end

    subgraph "Kernel Dispatch"
        MMQ_CU["mmq.cu"]
        OUTPROD_CU["out-prod.cu"]
    end

    subgraph "Core Logic"
        MMA_CUH["mma.cuh"]
        MMQ_CUH["mmq.cuh"]
    end

    HIP_H -->|"Defines HIP/CUDA mapping"| CU_CU
    CU_CU -->|"Initializes Device"| ggml_cuda_set_device["ggml_cuda_set_device()"]
    
    ggml_cuda_set_device -->|"Dispatches"| MMQ_CU
    MMQ_CU -->|"Uses"| MMQ_CUH
    MMQ_CUH -->|"Uses"| MMA_CUH
    
    OUTPROD_CU -->|"Calls cublasSgemm"| CU_CU
```

Sources: [ggml/src/ggml-cuda/vendors/hip.h:1-148](), [ggml/src/ggml-cuda/ggml-cuda.cu:123-141](), [ggml/src/ggml-cuda/mmq.cu:85-162](), [ggml/src/ggml-cuda/mma.cuh:1-117]()

## Performance Optimization Table

The HIP backend adjusts kernel parameters dynamically based on the detected AMD generation:

| Parameter | GCN/CDNA | RDNA2 | RDNA3 | RDNA4 |
|-----------|----------|-------|-------|-------|
| Wavefront Size | 64 | 32 | 32 | 32 |
| MMQ Y-Tile Size | 128 | 128 | 128 | 128 |
| Matrix Hardware | MFMA | dp4a | WMMA | WMMA |

Sources: [ggml/src/ggml-cuda/common.cuh:67-101](), [ggml/src/ggml-cuda/mmq.cuh:110-157](), [ggml/src/ggml-cuda/mma.cuh:71-117]()

---

# Page: Multi-GPU, RPC and Split Buffers

# Multi-GPU, RPC and Split Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-alloc.h](ggml/include/ggml-alloc.h)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [tools/rpc/rpc-server.cpp](tools/rpc/rpc-server.cpp)

</details>



KoboldCpp extends `llama.cpp`'s multi-GPU infrastructure to distribute model execution, tensor storage, and graph computation across multiple physical devices or networked remote nodes. This page details layer distribution, tensor splitting, split buffers, the backend scheduler, and the `ggml-rpc` distributed backend.

## Layer Distribution and Pipeline Parallelism

Model weight distribution in KoboldCpp relies primarily on layer offloading, where contiguous ranges of transformer layers are assigned to distinct hardware accelerators. 

When a model is loaded, the hyperparameters determine the allocation of layers across available devices via device context configurations [ggml/src/ggml-backend.cpp:219-241](). Pipeline parallelism ensures that intermediate activations (hidden states) are passed sequentially between devices when execution spans hardware boundaries. When devices differ in speed or memory capacity, the backend runtime handles buffer sizing and synchronization barriers.

Sources: [ggml/src/ggml-backend.cpp:219-241]()

## Tensor Splitting and Split Buffers

When individual tensors (such as attention projections, feed-forward networks, or embedding tables) exceed the memory limits of a single device, or when tensor parallelism is explicitly requested, KoboldCpp utilizes tensor splitting backed by meta buffers (`ggml_backend_meta`).

The meta backend device (`ggml_backend_meta_device_context`) coordinates multiple underlying simple devices (`ggml_backend_dev_t`) and computes memory requirements by evaluating split axes (`ggml_backend_meta_split_axis`) [ggml/src/ggml-backend-meta.cpp:27-83]().

```mermaid
graph TD
    MetaCtx["ggml_backend_meta_device_context"] --> SimpleDevs["simple_devs vector"]
    MetaCtx --> GetSplit["ggml_backend_meta_get_split_state"]
    MetaDevName["ggml_backend_meta_device_get_name"] --> MetaCtx
    MetaDevMem["ggml_backend_meta_device_get_memory"] --> SimpleDevs
    MetaOpSupp["ggml_backend_meta_device_supports_op"] --> SimpleDevs
```
Sources: [ggml/src/ggml-backend-meta.cpp:54-159]()

The `ggml_backend_multi_buffer` abstraction groups multiple device-specific buffers into a single logical buffer interface [ggml/src/ggml-backend-impl.h:87-90](). This allows high-level graph allocators (`ggml_gallocr_t`) to allocate tensors across fragmented memory regions [ggml/include/ggml-alloc.h:46-72]().

Sources: [ggml/src/ggml-backend-meta.cpp:27-159](), [ggml/src/ggml-backend-impl.h:87-90](), [ggml/include/ggml-alloc.h:46-72]()

## The Backend Scheduler

The backend scheduler analyzes the computation graph (`ggml_cgraph`) and partitions nodes across available backends. It determines optimal offloading strategies, inserts necessary tensor copy nodes between disparate device buffers, and manages asynchronous execution streams.

Devices register their capabilities, buffer types, and memory pools through the backend registry [ggml/include/ggml-backend.h:24-44](). During graph evaluation (`ggml_backend_graph_compute`), the scheduler ensures inputs and outputs are present in the correct device buffers before execution.

Sources: [ggml/include/ggml-backend.h:24-106](), [ggml/src/ggml-backend.cpp:34-92]()

## The GGML-RPC Distributed Backend

For multi-node or multi-machine scaling, KoboldCpp leverages the `ggml-rpc` distributed backend (`ggml-rpc.cpp`). This backend serializes GGML tensor operations and buffer management calls, transmitting them over network sockets to remote RPC servers (`rpc-server.cpp`).

### Architecture and Data Flow

The RPC client implements standard `ggml_backend_t` interfaces, translating local tensor operations into network protocol buffers (`rpc_tensor`, `rpc_cmd`) [ggml/src/ggml-rpc/ggml-rpc.cpp:42-86](). 

```mermaid
graph TD
    Client["ggml_backend_rpc_init"] --> SendMsg["send_msg"]
    SendMsg --> Socket["Socket Layer"]
    Socket --> Server["tools/rpc/rpc-server.cpp"]
    Server --> RecvMsg["recv_msg"]
    RecvMsg --> Dispatcher["rpc_dispatcher"]
    Dispatcher --> LocalDev["ggml_backend_t (Remote)"]
```
Sources: [ggml/include/ggml-rpc.h:20-32](), [tools/rpc/rpc-server.cpp:1-195](), [ggml/src/ggml-rpc/ggml-rpc.cpp:261-276]()

### Key RPC Structures and Functions

* `ggml_backend_rpc_init(const char * endpoint, uint32_t device)`: Initializes a remote backend connection to an RPC server instance [ggml/include/ggml-rpc.h:20]().
* `ggml_backend_rpc_start_server(...)`: Spawns the background server loop to process remote tensor allocations and graph computations [ggml/include/ggml-rpc.h:27-28]().
* `rpc_tensor`: A packed wire-format representation of `ggml_tensor` used for serialization across socket boundaries [ggml/src/ggml-rpc/ggml-rpc.cpp:42-58]().
* `rpc_cmd`: Enumeration defining remote procedure call types such as `RPC_CMD_ALLOC_BUFFER`, `RPC_CMD_GRAPH_COMPUTE`, and `RPC_CMD_SET_TENSOR` [ggml/src/ggml-rpc/ggml-rpc.cpp:64-85]().

Sources: [ggml/include/ggml-rpc.h:1-35](), [ggml/src/ggml-rpc/ggml-rpc.cpp:37-210](), [tools/rpc/rpc-server.cpp:1-195]()

---

# Page: Text Generation Pipeline

# Text Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/sampling.cpp](common/sampling.cpp)
- [common/sampling.h](common/sampling.h)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)

</details>



This page documents the text generation architecture in KoboldCpp, defining how user requests are converted into tokens, processed via the computation graph, evaluated by model weights, sampled using constraint chains, and detokenized into readable strings. As a parent page, it provides a high-level system overview; detailed technical implementations are maintained in the respective child pages.

Sources: [common/sampling.cpp:111-123](), [common/sampling.h:10-34]()

## Overview

The text generation pipeline orchestrates sequence execution through tokenization, context and memory preparation, tensor evaluation, sampling chains, and output generation. The system relies on `llama_context` to manage execution state and `common_sampler` to manage token selection parameters [src/llama-context.cpp:87-93](), [common/sampling.cpp:111-123]().

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["UserPrompt"] --> B["TokenizationAndVocabulary"]
    end
    
    subgraph "CodeEntitySpace"
        B --> C["llama_context"]
        C --> D["process_ubatch"]
        D --> E["ggml_backend_sched_graph_compute"]
        E --> F["common_sampler_sample"]
    end
    
    subgraph "OutputSpace"
        F --> G["AcceptedToken"]
        G --> H["TextResponse"]
    end
```

Sources: [src/llama-context.cpp:138-143](), [common/sampling.h:68-69]()

## 6.1 Tokenization and Vocabulary

Tokenization transforms input sequences into token IDs using vocabulary definitions parsed from GGUF metadata. Supported tokenization algorithms include SentencePiece (SPM), Byte-Pair Encoding (BPE), WordPiece (WPM), and Unigram (UGM), handled via the `llama_vocab` structure. Unicode normalization and pre-tokenization rules are applied prior to vocabulary lookup.

For details, see [Tokenization and Vocabulary](#6.1).

Sources: [common/sampling.cpp:135-138]()

## 6.2 Inference Graph Construction

Inference graph construction builds the `ggml_cgraph` instances representing neural network forward passes. Layer operations—including Rotary Positional Embeddings (RoPE), attention mechanisms, and Feed-Forward Networks (FFN)—are compiled dynamically. The `llm_graph_input_i` interface manages tensor inputs (`llm_graph_input_embd`, `llm_graph_input_pos`) and optimizes execution through topology matching and reuse checks.

```mermaid
flowchart LR
    subgraph "CodeEntitySpace"
        A["llm_graph_input_embd"]
        B["llm_graph_input_pos"]
        C["llm_graph_input_i"]
    end

    subgraph "GraphExecution"
        D["ggml_cgraph"]
        E["process_ubatch"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
```

Sources: [src/llama-graph.h:101-140](), [src/llama-context.cpp:138-143]()

For details, see [Inference Graph Construction](#6.2).

## 6.3 Sampling System and Parameters

The sampling subsystem processes model logits through `common_sampler` and `llama_sampler_chain`. It coordinates transformations such as repetition penalties, frequency/presence penalties, DRY (Don't Repeat Yourself), temperature scaling, Top-K/Top-P filtering, min-p, XTC, and grammar constraints. 

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        A["llama_get_logits_ith"] --> B["common_sampler"]
        B --> C["common_sampler_init"]
        C --> D["llama_sampler_chain"]
        D --> E["common_sampler_sample"]
    end
```

Sources: [common/sampling.cpp:130-162](), [common/sampling.h:40-69]()

For details, see [Sampling System and Parameters](#6.3).

## 6.4 Chat Templates and Formatting

KoboldCpp integrates a chat template engine supporting Jinja2 templates, AutoGuess format detection, tool-call parsers, and role formatting. This subsystem converts structured message arrays into raw model prompt strings matching architectures like ChatML, Llama-3, and DeepSeek.

For details, see [Chat Templates and Formatting](#6.4).

Sources: [src/llama-context.cpp:87-96]()

## 6.5 Speculative Decoding

Speculative decoding accelerates generation by utilizing auxiliary draft models or N-gram lookup strategies to predict candidate sequences. The verification pass evaluates multiple speculative tokens in a single batch using `common_sampler_sample_and_accept_n()`.

For details, see [Speculative Decoding](#6.5).

Sources: [common/sampling.h:86-89]()

## 6.6 LoRA and Control Vectors

Run-time model modifications are implemented through Low-Rank Adaptation (LoRA) matrices and control vectors (`llama_adapter_cvec`). These adapters apply additive or scaling transformations directly to hidden states within `llama_context`.

```mermaid
flowchart LR
    subgraph "CodeEntitySpace"
        A["llama_adapter_cvec"] --> C["llama_context"]
        B["llama_adapter_loras"] --> C
    end
```

Sources: [src/llama-context.cpp:87-93](), [src/llama-context.h:123-132]()

For details, see [LoRA and Control Vectors](#6.6).

## Context and Memory Management

Memory orchestration during text generation relies on `llama_kv_cache`, which implements the `llama_memory_i` interface to manage key-value tensor allocations (`v_cells`, `v_heads`) across active sequence IDs (`seq_to_stream`).

```mermaid
flowchart LR
    subgraph "CodeEntitySpace"
        A["llama_kv_cache"] --> B["llama_kv_cells"]
        A --> C["llama_memory_i"]
    end
```

Sources: [src/llama-kv-cache.h:20-128](), [src/llama-memory.h:73-127]()

For details on context handling, see [KV Cache Architecture](#4.1).

---

# Page: Tokenization and Vocabulary

# Tokenization and Vocabulary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/models.h](src/models/models.h)
- [src/unicode.cpp](src/unicode.cpp)
- [src/unicode.h](src/unicode.h)

</details>



This page documents the tokenization and vocabulary system in KoboldCpp, which converts raw text into numerical tokens that language models can process. It covers tokenizer types (SentencePiece, BPE, WordPiece, Unigram), pre-tokenization strategies, vocabulary loading via GGUF, encoding/decoding loops, and Unicode handling. For text generation and sampling pipelines, see [6.3](). For chat template formatting that occurs post-tokenization, see [6.4]().

## Overview and Architecture

The tokenization subsystem bridges raw natural language strings and the integer tensor indices required by the underlying C++ inference engines. It is responsible for parsing model metadata, dispatching text segments to specific pre-tokenizers, applying the correct tokenization algorithm, and falling back to raw byte representations when encountering out-of-vocabulary terms.

### Tokenization System to Code Entity Mapping

The following diagram bridges the natural language processing space to the underlying C++ and Python code entities responsible for token execution and vocabulary management.

```mermaid
graph TB
    subgraph "Natural Language Space"
        InputText["Raw Text Input"]
        PreTokenized["Pre-tokenized Segments"]
        TokenIDs["Numerical Token IDs"]
    end

    subgraph "Code Entity Space"
        PreProc["llama_vocab::preprocess<br/>src/llama-vocab.cpp"]
        Dispatcher["llm_tokenizer Dispatcher<br/>src/llama-vocab.cpp"]
        
        subgraph "Tokenizer Sessions"
            SPMSess["llm_tokenizer_spm_session<br/>src/llama-vocab.cpp"]
            BPESess["llm_tokenizer_bpe_session<br/>src/llama-vocab.cpp"]
            WPMSess["llm_tokenizer_wpm_session<br/>src/llama-vocab.cpp"]
            UGMSess["llm_tokenizer_ugm_session<br/>src/llama-vocab.cpp"]
        end

        VocabLookup["llama_vocab::text_to_token<br/>src/llama-vocab.cpp"]
        ByteFallback["llama_vocab::byte_to_token<br/>src/llama-vocab.cpp"]
    end

    InputText --> PreProc
    PreProc --> PreTokenized
    PreTokenized --> Dispatcher
    Dispatcher --> SPMSess
    Dispatcher --> BPESess
    Dispatcher --> WPMSess
    Dispatcher --> UGMSess
    
    SPMSess --> VocabLookup
    BPESess --> VocabLookup
    WPMSess --> VocabLookup
    UGMSess --> VocabLookup
    
    VocabLookup --> ByteFallback
    ByteFallback --> TokenIDs
```

Sources: [src/llama-vocab.cpp:79-242]()

---

## Tokenizer Types and Implementation

KoboldCpp supports multiple tokenizer implementations corresponding to the underlying architecture defined in model configuration files. The tokenizer type is specified via enumeration.

### Tokenizer Type Enumeration

The tokenizer types are shared between the Python conversion pipeline and the C++ runtime loader:

| Enum Identifier / Name | Description | Implementation Class / Reference |
|------------------------|-------------|----------------------------------|
| `TOKENIZER_TYPE.SPM` | SentencePiece Byte-Level BPE | `llm_tokenizer_spm_session` [src/llama-vocab.cpp:119-225]() |
| `TOKENIZER_TYPE.BPE` | Byte Pair Encoding (GPT-2/LLaMA-3 style) | `llm_tokenizer_bpe_session` [convert_hf_to_gguf_update.py:28-32]() |
| `TOKENIZER_TYPE.WPM` | WordPiece (BERT style) | `llm_tokenizer_wpm_session` [convert_hf_to_gguf_update.py:28-32]() |
| `TOKENIZER_TYPE.UGM` | Unigram (T5 style) | `llm_tokenizer_ugm_session` [convert_hf_to_gguf_update.py:28-32]() |

Sources: [convert_hf_to_gguf_update.py:28-32](), [src/llama-vocab.cpp:119-225]()

### SentencePiece (SPM) Session Flow

The SPM session handles chunking text into UTF-8 characters, seeding a priority queue with adjacent bigrams, and iteratively executing merges based on vocabulary scores.

```mermaid
graph LR
    Input["text string"] --> Split["SplitUTF8Chars<br/>llm_tokenizer_spm_session"]
    Split --> Symbols["sym: std::vector<llm_symbol>"]
    Symbols --> Queue["work_queue: std::priority_queue"]
    Queue --> Merge["Merge Highest Score Bigram"]
    Merge --> Resegment["resegment()<br/>llama_vocab::text_to_token"]
    Resegment --> Output["output: std::vector<llama_token>"]
```

Sources: [src/llama-vocab.cpp:119-205]()

---

## Pre-tokenization and Unicode Handling

Before tokenization algorithms process text, pre-tokenizers apply regular expression constraints and normalization rules. 

### Pre-tokenization Configuration

Model-specific pre-tokenizer definitions are validated during conversion updates (`convert_hf_to_gguf_update.py`), where sample test strings (`CHK_TXT`) exercise whitespace handling, control characters, emoji concatenation, and multilingual edge cases.

```mermaid
graph TB
    RawText["Raw Input String"] --> UnicodeNorm["Unicode Normalization<br/>unicode.cpp"]
    UnicodeNorm --> PreRegex["Apply Model Pre-tokenizer Regex"]
    PreRegex --> ChunkSplits["Fragment Substrings"]
    ChunkSplits --> TokenizerEngine["Tokenizer Specific Core Engine"]
```

Sources: [convert_hf_to_gguf_update.py:81-83](), [src/unicode.cpp:1-50]()

---

## Vocabulary Loading and GGUF Integration

Vocabularies are serialized into GGUF files during the conversion pipeline (`convert_hf_to_gguf.py`) and ingested at runtime by model loaders.

### GGUF Vocabulary Conversion Bridge

```mermaid
graph TB
    subgraph "Python Conversion Space"
        HFModel["Hugging Face Model Repo"] --> ConvScript["convert_hf_to_gguf.py"]
        ConvScript --> Writer["GGUFWriter<br/>gguf/gguf_writer.py"]
        Writer --> MetaKeys["Write tokenizer.ggml.* KV Metadata"]
    end

    subgraph "C++ Runtime Space"
        MetaKeys --> ModelLoader["llama_model_loader<br/>src/llama-model.cpp"]
        ModelLoader --> VocabInit["llama_vocab Initialization<br/>src/llama-vocab.cpp"]
    end
```

Sources: [convert_hf_to_gguf.py:18-31](), [gguf-py/gguf/gguf_writer.py:65-112](), [src/llama-model.cpp:1-15]()

---

# Page: Inference Graph Construction

# Inference Graph Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/gated_delta_net.cu](ggml/src/ggml-cuda/gated_delta_net.cu)
- [ggml/src/ggml-cuda/gated_delta_net.cuh](ggml/src/ggml-cuda/gated_delta_net.cuh)
- [ggml/src/ggml-vulkan/vulkan-shaders/gated_delta_net.comp](ggml/src/ggml-vulkan/vulkan-shaders/gated_delta_net.comp)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)
- [src/models/delta-net-base.cpp](src/models/delta-net-base.cpp)

</details>



## Overview

Inference graph construction is the process of building a computation graph that defines all tensor operations required to transform input tokens into output logits. This occurs after tokenization and before sampling in the text generation pipeline. For information about tokenization, see [6.1 Tokenization and Vocabulary](). For information about what happens after graph execution, see [6.3 Sampling System and Parameters]().

The computation graph is built using GGML's tensor abstraction (`ggml_cgraph`) and represents the complete forward pass through the neural network. Each inference request may reuse a previously built graph if the batch structure matches, or construct a new graph if parameters have changed.

Sources: [src/llama-graph.h:1-50](), [src/llama-graph.cpp:1-20]()

## Graph Types and Context

### Graph Type Classification

KoboldCpp supports multiple graph types through `llm_graph_type`, which map context types via `ctx_type_to_graph_type()` [src/llama-context.cpp:31-37]():

```mermaid
graph TB
    GraphRequest["llama_context::process_ubatch()<br/>src/llama-context.cpp:138"]
    
    GraphRequest --> TypeCheck{"ctx_type?"}
    
    TypeCheck -->|"LLAMA_CONTEXT_TYPE_DEFAULT"| DefaultGraph["LLM_GRAPH_TYPE_DEFAULT<br/>Standard autoregressive generation"]
    TypeCheck -->|"LLAMA_CONTEXT_TYPE_MTP"| MTPGraph["LLM_GRAPH_TYPE_DECODER_MTP<br/>Multi-Token Prediction decoder"]
    
    DefaultGraph --> BuildProcess["llm_graph_context<br/>src/models/delta-net-base.cpp:14"]
    MTPGraph --> BuildProcess
    
    BuildProcess --> Layers["Layer Operations:<br/>- Attention / GDN<br/>- Feed-Forward<br/>- Normalization"]
```

**Graph Type Characteristics:**

| Graph Type (`llm_graph_type`) | Use Case | Key Features |
|-----------------------------|----------|--------------|
| `LLM_GRAPH_TYPE_DEFAULT` | Standard LLMs (Llama, GPT, etc.) | Causal attention, autoregressive generation [src/llama-context.cpp:33]() |
| `LLM_GRAPH_TYPE_ENCODER` | Encoder models (BERT, embeddings) | Bidirectional attention, pooling operations [src/llama-graph.h:39]() |
| `LLM_GRAPH_TYPE_DECODER` | Encoder-decoder models (T5) | Cross-attention to encoder outputs [src/llama-graph.h:40]() |
| `LLM_GRAPH_TYPE_DECODER_MTP`| Multi-Token Prediction (MTP) | Extended decoder for speculative/MTP paths [src/llama-context.cpp:34]() |

Sources: [src/llama-graph.h:36-42](), [src/llama-context.cpp:31-37]()

### Graph Context Structure

The `llm_graph_context` manages graph construction and provides layer-building utilities. It is initialized during `llama_context` creation [src/llama-context.cpp:87-93] and subclassed by model architectures (e.g., `llm_build_delta_net_base` [src/models/delta-net-base.cpp:14]()).

```mermaid
graph TB
    subgraph "Code Entity Space"
        LlamaContext["struct llama_context<br/>src/llama-context.cpp:87"]
        GraphParams["struct llm_graph_params"]
        GraphContext["class llm_graph_context<br/>src/models/delta-net-base.cpp:14"]
        KVCache["class llama_kv_cache<br/>src/llama-kv-cache.h:20"]
    end
    
    LlamaContext -->|"creates & holds"| GraphContext
    GraphParams -->|"passed to"| GraphContext
    KVCache -->|"provides K/V tensors via get_k/get_v"| GraphContext
```

Sources: [src/llama-context.cpp:87-93](), [src/models/delta-net-base.cpp:14](), [src/llama-kv-cache.h:185-190]()

## Input Tensor Preparation

### Input Construction Pipeline

Before building model layers, input tensors must be prepared using `llm_graph_input_i` implementations [src/llama-graph.cpp:69-198]():

```mermaid
graph LR
    subgraph "llama_ubatch"
        TokensIn["token: int32_t*<br/>src/llama-batch.h"]
        EmbdIn["embd: float*"]
        PosIn["pos: llama_pos*"]
    end
    
    subgraph "Graph Input Tensors (src/llama-graph.h)"
        TokenTensor["llm_graph_input_embd<br/>Tokens / Embeddings"]
        PosTensor["llm_graph_input_pos<br/>Positions (1D / M-RoPE 4D)"]
        KQMask["build_attn_inp_kq_mask<br/>Attention Mask"]
    end
    
    TokensIn --> TokenTensor
    EmbdIn --> TokenTensor
    PosIn --> PosTensor
    
    TokenTensor --> CanReuse["can_reuse()<br/>src/llama-graph.cpp:85"]
    PosTensor --> CanReuse
    
    CanReuse -->|"True"| SetInput["set_input()<br/>Update tensor data via ggml_backend_tensor_set"]
    CanReuse -->|"False"| BuildNew["Rebuild Computation Graph"]
```

**Key Input Components:**
1. **Token Embeddings** (`llm_graph_input_embd`): Converts token IDs to dense embeddings or uses pre-computed multi-modal embeddings [src/llama-graph.cpp:69-83](). Supports hidden state tracking via `llm_graph_input_embd_h` [src/llama-graph.cpp:94-115]().
2. **Positions** (`llm_graph_input_pos`): Position indices for RoPE. Handles M-RoPE by converting 1D positions to 4D tensors when `n_pos_per_embd == 4` [src/llama-graph.cpp:127-147]().
3. **KQ Mask** (`build_attn_inp_kq_mask`): Generates an `F16` or `F32` attention mask tensor of shape `[n_kv, n_tokens/n_stream, 1, n_stream]` [src/llama-graph.cpp:29-46]().
4. **Attention Temperature & Buckets**: Supports advanced position scaling like `llm_graph_input_attn_temp` and relative position buckets (`llm_graph_input_pos_bucket`) [src/llama-graph.cpp:157-197]().

Sources: [src/llama-graph.cpp:29-198]()

### Graph Reuse Strategy

Graph construction is optimized through `can_reuse()` checks on individual input components [src/llama-graph.cpp:85-92]():

```mermaid
graph TB
    NewBatch["New ubatch Received"] --> CheckReuse["llm_graph_input_embd::can_reuse()<br/>src/llama-graph.cpp:85"]
    
    CheckReuse --> Match{"Dimensions Match?<br/>- n_tokens<br/>- n_embd"}
    
    Match -->|"Yes"| UpdateData["ggml_backend_tensor_set()<br/>Update data in-place"]
    Match -->|"No"| Rebuild["Re-allocate & Build Graph"]
    
    UpdateData --> FastExec["Execute Existing Graph"]
    Rebuild --> SlowExec["Execute New Graph"]
```

Sources: [src/llama-graph.cpp:85-92](), [src/llama-graph.cpp:117-125]()

## Layer Operations, RoPE, Attention, and FFN

### Fused Operations and Probes

KoboldCpp defines specialized fused operations in `llm_fused_op` to optimize hardware execution across attention and recurrent networks [src/llama-graph.h:44-52]():

* `LLM_FUSED_OP_FLASH_ATTN`: Flash Attention kernel [src/llama-context.cpp:45-49]().
* `LLM_FUSED_OP_GDN_AR`: Fused Gated Delta Net (autoregressive) [src/llama-context.cpp:51-55]().
* `LLM_FUSED_OP_GDN_CH`: Fused Gated Delta Net (chunked) [src/llama-context.cpp:57-61]().
* `LLM_FUSED_OP_LIGHTNING_INDEXER`: Lightning Indexer [src/llama-context.cpp:63-67]().

For recurrent models like DeltaNet, chunking and state transition logic are implemented in `llm_build_delta_net_base::build_delta_net_chunking()` [src/models/delta-net-base.cpp:16-167](), backed by optimized CUDA (`gated_delta_net.cu`) [ggml/src/ggml-cuda/gated_delta_net.cu:4-161]() and Vulkan (`gated_delta_net.comp`) shaders [ggml/src/ggml-vulkan/vulkan-shaders/gated_delta_net.comp:1-183]().

Sources: [src/llama-graph.h:44-52](), [src/llama-context.cpp:39-85](), [src/models/delta-net-base.cpp:16-167]()

### FFN and Normalization Types

The FFN layer processes attention outputs using activation functions specified by `llm_ffn_op_type` [src/llama-graph.h:54-65]():

| FFN Type (`llm_ffn_op_type`) | Code Symbol | Description |
|-----------------------------|-------------|-------------|
| SiLU | `LLM_FFN_SILU` | Standard SiLU activation [src/llama-graph.h:56]() |
| SwiGLU | `LLM_FFN_SWIGLU` | Gated SiLU variant [src/llama-graph.h:60]() |
| GeGLU | `LLM_FFN_GEGLU` | GeGLU activation [src/llama-graph.h:61]() |
| MoE SwiGLU | `LLM_FFN_SWIGLU_OAI_MOE` | Mixture of Experts SwiGLU [src/llama-graph.h:63]() |
| Situ | `LLM_FFN_SITU` | Kimi-k3 specific activation [src/llama-graph.h:64]() |

Normalization types (`llm_norm_type`) include standard LayerNorm (`LLM_NORM`), RMSNorm (`LLM_NORM_RMS`), and GroupNorm (`LLM_NORM_GROUP`) [src/llama-graph.h:72-76]().

Sources: [src/llama-graph.h:54-76]()

## Graph Optimization and Reuse via `llm_graph_context`

Once constructed, the `ggml_cgraph` is processed by the GGML backend scheduler (`ggml_backend_sched_t`), which assigns tensor operations across available hardware backends (CPU, CUDA, Vulkan, Metal, HIP) [src/llama-context.h:64]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        GraphCtx["class llm_graph_context<br/>src/models/delta-net-base.cpp:14"]
        CGraph["struct ggml_cgraph*"]
        BackendSched["ggml_backend_sched_t<br/>src/llama-context.h:64"]
    end
    
    GraphCtx -->|"generates"| CGraph
    CGraph -->|"submitted to"| BackendSched
    BackendSched -->|"partitions and executes"| HardwareBackends["Hardware Accelerators<br/>(CUDA / Vulkan / CPU / Metal)"]
```

Sources: [src/models/delta-net-base.cpp:14](), [src/llama-context.h:57-64]()

---

# Page: Sampling System and Parameters

# Sampling System and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/json-schema-to-grammar.cpp](common/json-schema-to-grammar.cpp)
- [common/json-schema-to-grammar.h](common/json-schema-to-grammar.h)
- [common/sampling.cpp](common/sampling.cpp)
- [common/sampling.h](common/sampling.h)
- [src/llama-grammar.cpp](src/llama-grammar.cpp)
- [src/llama-grammar.h](src/llama-grammar.h)
- [src/llama-sampler.cpp](src/llama-sampler.cpp)
- [src/llama-sampler.h](src/llama-sampler.h)

</details>



This document provides a technical deep dive into the token sampling pipeline of KoboldCpp. Sampling is the process of selecting the next token from the probability distribution (logits) generated by the language model. KoboldCpp implements a sophisticated, multi-stage sampling system that supports standard algorithms (Top-P, Top-K), advanced repetition control (DRY), and structural constraints (GBNF Grammar).

## 1. Overview of the Sampling Pipeline

The sampling system acts as a bridge between the raw numerical output of the LLM and the final generated text. In KoboldCpp, this is orchestrated through a tiered architecture combining Python orchestration, C++ adapters, the `common_sampler` abstraction (`[common/sampling.h:35-35]()`), and underlying `llama_sampler` primitives. 

The sampling process transforms raw model logits into a probability distribution, applies various penalties and filters (such as temperature, top-k, top-p, min-p, DRY, and Mirostat), evaluates grammar constraints, and finally selects a token.

Sources: [common/sampling.cpp:111-169](), [common/sampling.h:35-69]()

## 2. The Common Sampler and Data Structures

The `common_sampler` struct is the primary state container for generation (`[common/sampling.cpp:111-169]()`). It extends atomic llama.cpp samplers with history tracking, grammar application, and performance metrics.

### Key Data Structures

- **`ring_buffer<T>`**: A fixed-capacity ring buffer implementation used to track recently generated tokens (`[common/sampling.cpp:20-109]()`) and maintain history (`[common/sampling.cpp:118]()`).
- **`common_params_sampling`**: Holds configuration parameters such as temperature, penalties, top-k, top-p, min-p, DRY parameters, and Mirostat settings (`[common/sampling.cpp:112]`, `[common/sampling.cpp:171-185]()`).
- **`common_sampler`**: Contains the sampling chain (`chain`), grammar constraint sampler (`grmr`), reasoning budget sampler (`rbudget`), and previous token history (`prev`) (`[common/sampling.cpp:111-123]()`).

### Diagram: Sampling System Entity Map

```mermaid
graph TD
    subgraph "Sampling Abstraction Layer (common/sampling.cpp)"
        CS["struct common_sampler"]
        CP["struct common_params_sampling"]
        RB["ring_buffer<llama_token> prev"]
        S_INIT["common_sampler_init()"]
        S_SAMPLE["common_sampler_sample()"]
    end

    subgraph "Core Sampler Layer (src/llama-sampler.h)"
        L_CHAIN["struct llama_sampler_chain"]
        L_SAMP["struct llama_sampler"]
    end

    subgraph "Grammar & Schema Layer (src/llama-grammar.h)"
        GRAM["struct llama_grammar"]
        PARSER["struct llama_grammar_parser"]
    end

    CS -->|contains| CP
    CS -->|contains| RB
    CS -->|executes| L_CHAIN
    L_CHAIN -->|contains nodes| L_SAMP
    CS -->|uses grmr| GRAM
    PARSER -->|builds rules| GRAM
    S_INIT -->|initializes chain| CS
    S_SAMPLE -->|invokes chain & grammar| CS
```
Sources: [common/sampling.cpp:20-126](), [common/sampling.h:35-69](), [src/llama-sampler.h:12-36](), [src/llama-grammar.h:88-153]()

Sources: [common/sampling.cpp:20-169](), [common/sampling.h:35-69]()

## 3. Sampler Chain and Sampler Order

Samplers are executed as a sequential chain using `llama_sampler_chain` (`[src/llama-sampler.h:12-36]()`). The order of application determines how filters interact—for instance, applying temperature scaling before or after Top-K truncation produces vastly different probability landscapes.

The `common_sampler_init` function parses sampling parameters and constructs the appropriate sampler chain (`[common/sampling.cpp:187-210]()`). Each node in the chain modifies the `llama_token_data_array` candidates in-place.

Sources: [common/sampling.cpp:187-210](), [src/llama-sampler.h:12-36]()

## 4. Core Parameters and Advanced Sampling Algorithms

### Basic Filters
- **Temperature (`temp`)**: Scales logits by dividing them by `temp` before softmax. Lower temperatures make distributions sharper (more deterministic).
- **Top-K (`top_k`)**: Retains only the top $K$ highest-probability tokens (`[src/llama-sampler.cpp:193-215]()`).
- **Top-P / Nucleus (`top_p`)**: Retains the smallest set of tokens whose cumulative probability exceeds $P$.
- **Min-P (`min_p`)**: Filters out tokens whose probability is less than `min_p` multiplied by the probability of the most likely token.

### Advanced Algorithms
- **DynaTemp**: Dynamically modulates temperature based on entropy, widening or narrowing randomness depending on model certainty.
- **XTC (Exclude Top Choices)**: Excludes the highest-probability tokens under specific threshold and probability criteria to encourage lexical diversity.
- **Mirostat**: An adaptive sampling algorithm that targets a specific level of surprise (entropy) rather than relying on static top-k or top-p cutoffs.

### DRY (Don't Repeat Yourself)
The DRY sampler scans the token history ring buffer (`[common/sampling.cpp:20-109]()`) to penalize repetitive multi-token phrases exponentially based on `dry_multiplier`, `dry_base`, `dry_allowed_length`, and `dry_penalty_last_n` (`[common/sampling.cpp:171-185]()`). Testing implementations are initialized via `llama_sampler_init_dry_testing` (`[src/llama-sampler.h:41-46]()`).

Sources: [common/sampling.cpp:171-185](), [src/llama-sampler.cpp:193-215](), [src/llama-sampler.h:41-46]()

## 5. Grammar Constraints and JSON-Schema-to-Grammar

Structured generation is enforced through GBNF (GGML BNF) grammars managed by the `llama_grammar` subsystem (`[src/llama-grammar.h:128-153]()`). 

### Grammar Parser and Elements
- **`llama_gretype`**: Defines grammar rule types including terminal characters, rules references, alternates, ranges, and token exclusions (`[src/llama-grammar.h:13-45]()`).
- **`llama_grammar_parser`**: Parses GBNF rule strings into internal grammar structures (`[src/llama-grammar.h:88-119]()`).
- **UTF-8 Decoding**: Handles multi-byte UTF-8 sequences (`[src/llama-grammar.cpp:44-117]`).

### JSON-Schema-to-Grammar
KoboldCpp automatically translates JSON schemas into GBNF grammars via helper utilities (`[common/json-schema-to-grammar.h:9-10]()`). Functions like `build_repetition` and `build_min_max_int` construct strict numeric and collection bounds in GBNF format (`[common/json-schema-to-grammar.cpp:18-127]()`).

Sources: [common/json-schema-to-grammar.cpp:1-127](), [common/json-schema-to-grammar.h:1-23](), [src/llama-grammar.cpp:44-117](), [src/llama-grammar.h:13-153]()

## 6. Execution Pipeline and Sequence

The execution loop coordinates logit extraction, sampler chain application, grammar filtering, token acceptance, and history updating (`[common/sampling.cpp:111-169]`, `[common/sampling.h:58-69]()`).

### Diagram: Sampling Execution Sequence

```mermaid
sequenceDiagram
    participant AD as Adapter / Generation Loop
    participant CS as common_sampler<br/>[common/sampling.cpp]
    participant LC as llama_sampler_chain<br/>[src/llama-sampler.h]
    participant GR as llama_grammar<br/>[src/llama-grammar.h]
    participant LM as Llama Model Context

    AD->>LM: llama_decode(batch)
    AD->>CS: common_sampler_sample(gsmpl, ctx, idx)
    CS->>CS: set_logits(ctx, idx)
    CS->>LC: Apply Sampler Chain (Temp, Top-K, Top-P, DRY)
    CS->>GR: Check grammar constraints (llama_grammar_apply_impl)
    alt Token violates grammar
        CS->>GR: Resample with full grammar mask (slower path)
    end
    CS-->>AD: Return selected llama_token
    AD->>CS: common_sampler_accept(gsmpl, token, true)
    CS->>CS: prev.push_back(token)
```
Sources: [common/sampling.cpp:111-169](), [common/sampling.h:58-69](), [src/llama-sampler.h:12-36](), [src/llama-grammar.h:128-186]()

Sources: [common/sampling.cpp:111-169](), [common/sampling.h:58-69](), [src/llama-sampler.h:12-36](), [src/llama-grammar.h:128-186]()

---

# Page: Chat Templates and Formatting

# Chat Templates and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-autoguess.yaml](.github/workflows/test-autoguess.yaml)
- [common/chat-auto-parser-generator.cpp](common/chat-auto-parser-generator.cpp)
- [common/chat-auto-parser.h](common/chat-auto-parser.h)
- [common/chat-diff-analyzer.cpp](common/chat-diff-analyzer.cpp)
- [common/chat-peg-parser.cpp](common/chat-peg-parser.cpp)
- [common/chat-peg-parser.h](common/chat-peg-parser.h)
- [common/chat.cpp](common/chat.cpp)
- [common/chat.h](common/chat.h)
- [common/jinja/caps.cpp](common/jinja/caps.cpp)
- [common/jinja/caps.h](common/jinja/caps.h)
- [common/jinja/lexer.cpp](common/jinja/lexer.cpp)
- [common/jinja/lexer.h](common/jinja/lexer.h)
- [common/jinja/parser.cpp](common/jinja/parser.cpp)
- [common/jinja/parser.h](common/jinja/parser.h)
- [common/jinja/runtime.cpp](common/jinja/runtime.cpp)
- [common/jinja/runtime.h](common/jinja/runtime.h)
- [common/jinja/string.cpp](common/jinja/string.cpp)
- [common/jinja/string.h](common/jinja/string.h)
- [common/jinja/utils.h](common/jinja/utils.h)
- [common/jinja/value.cpp](common/jinja/value.cpp)
- [common/jinja/value.h](common/jinja/value.h)
- [common/peg-parser.cpp](common/peg-parser.cpp)
- [common/peg-parser.h](common/peg-parser.h)
- [common/reasoning-budget.cpp](common/reasoning-budget.cpp)
- [common/reasoning-budget.h](common/reasoning-budget.h)
- [common/unicode.cpp](common/unicode.cpp)
- [common/unicode.h](common/unicode.h)
- [kcpp_adapters/AutoGuess-NoThink.json](kcpp_adapters/AutoGuess-NoThink.json)
- [kcpp_adapters/AutoGuess.json](kcpp_adapters/AutoGuess.json)
- [kcpp_adapters/Gemma-4-26B-31B.json](kcpp_adapters/Gemma-4-26B-31B.json)
- [kcpp_adapters/Gemma-4-E2B-E4B.json](kcpp_adapters/Gemma-4-E2B-E4B.json)
- [kcpp_adapters/Muse-Glimmer.json](kcpp_adapters/Muse-Glimmer.json)
- [src/llama-chat.cpp](src/llama-chat.cpp)
- [src/llama-chat.h](src/llama-chat.h)
- [tests/test_autoguess.py](tests/test_autoguess.py)

</details>



## Purpose and Scope

This document explains the chat template system in KoboldCpp, which is responsible for formatting structured conversation data into the specific text formats required by different Large Language Models (LLMs). The system handles role mapping (system, user, assistant), tool call formatting, and reasoning (thinking) block extraction. It covers the modern Jinja2-based engine, the `chat.cpp` orchestration layer, builtin template parsers in `src/llama-chat.cpp`, and the `kcpp_adapters` format definitions (`AutoGuess.json`).

Sources: [common/chat.cpp:1-25](), [common/chat.h:1-20](), [src/llama-chat.h:1-65](), [kcpp_adapters/AutoGuess.json:1-15]()

## Overview of Chat Templates & Built-ins

Chat templates convert structured messages into a single prompt string. KoboldCpp utilizes multiple mechanisms for this:
1. **Built-in `llama-chat` Templates**: Hardcoded structural parsers and identifiers in `src/llama-chat.cpp` and `src/llama-chat.h` supporting dozens of models (e.g., ChatML, Llama 2/3/4, Mistral, Gemma, Phi, DeepSeek).
2. **Jinja2 Template Engine**: A flexible system residing under `common/jinja/` that uses model metadata to render prompts dynamically.
3. **Auto-Parser & PEG Parser**: A sophisticated system that reverse-engineers templates via differential analysis to apply grammar constraints and parse model outputs (like tool calls and reasoning blocks) in real-time.

### Chat Template Processing Flow

```mermaid
flowchart TD
    A["common_chat_templates_inputs"] --> B["common_chat_templates_apply()"]
    B --> C["jinja::render()"]
    C --> D["Formatted Prompt String"]
    D --> E["llama_decode()"]
    
    subgraph "Output Parsing (Streaming)"
        E --> F["Generated Tokens"]
        F --> G["common_chat_parse()"]
        G --> H["common_chat_peg_parser"]
        H --> I["common_chat_msg_diff (Tool Calls/Reasoning)"]
    end
    
    subgraph "Template Definition"
        J["Model Metadata (GGUF)"] --> K["common_chat_templates_init()"]
        K --> L["common_chat_template (Jinja Program)"]
        L --> C
    end
```
Sources: [src/llama-chat.cpp:28-83](), [common/chat.h:51-78](), [common/chat-auto-parser-generator.cpp:31-66]()

## Modern Jinja2 System Engine

The core of the dynamic formatting system is the Jinja2 implementation (`common/jinja/`). It supports variables like `messages`, `tools`, `add_generation_prompt`, and `now`, alongside capability inspection (`jinja::caps`).

### Template Context Building & Execution
When template application runs, it constructs a `jinja::context` and populates it with values converted from internal `common_chat_msg` structures. The engine evaluates binary expressions, identifiers, and object literals safely with rich error reporting (`common/jinja/runtime.cpp`).

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Lexer** | `jinja::lexer` | Tokenizes the Jinja2 source string [common/chat.h:58-62](). |
| **Parser** | `jinja::parser` | Converts tokens into a `jinja::program` AST [common/chat.h:61](). |
| **Runtime** | `jinja::runtime` | Executes the program with a given `context` [common/jinja/runtime.cpp:63-66](). |
| **Value** | `jinja::value` | Abstracts types (strings, lists, dicts) for the engine [common/jinja/value.cpp:1-50](). |
| **Caps** | `jinja::caps` | Analyzes template capabilities (typed content, tool support, reasoning) [common/jinja/caps.cpp:114-187](). |

Sources: [common/chat.cpp:33-39](), [common/jinja/runtime.cpp:57-84](), [common/jinja/caps.cpp:114-187]()

## Auto-Parser and PEG System

A unique feature of KoboldCpp is the **Auto-Parser** (`common/chat-auto-parser.h`, `common/chat-auto-parser-generator.cpp`). It performs a "differential analysis" on the Jinja template via `autoparser::analyze_template()` to understand how the model represents different roles and tool calls.

### Differential Analysis and PEG Generation
The analyzer injects dummy tokens (e.g., `USER_MSG`, `FUN_FIRST`) into template execution to trace where boundaries fall, then builds a Parsing Expression Grammar (`common_chat_peg_builder`) to extract reasoning sections, assistant content, and tool calls during token streaming.

```mermaid
flowchart TD
    A["common_chat_template"] --> B["autoparser::analyze_template()"]
    B --> C["Inject Dummy Tokens (FUN_FIRST, USER_MSG)"]
    C --> D["Render Template"]
    D --> E["Extract Delimiters (e.g., <|im_start|>)"]
    E --> F["build_chat_peg_parser()"]
    F --> G["common_peg_arena"]
```
Sources: [common/chat-auto-parser-generator.cpp:23-38](), [common/chat-diff-analyzer.cpp:24-51](), [common/chat-peg-parser.cpp:188-197]()

## Format Definitions (`kcpp_adapters`)

For models without built-in Jinja templates or for specific overrides, KoboldCpp uses JSON-defined adapters located in `kcpp_adapters/` (such as `AutoGuess.json`).

### Auto-Guess Logic
The `AutoGuess.json` file contains search patterns and regex/string matches used to automatically select the correct chat adapter configuration based on model metadata or raw prompt signatures.

| Adapter Name | Search Pattern | Markers / System / User / Assistant Starts |
|--------------|----------------|--------------------------------------------|
| **ChatML (Phi 4)** | `<|im_start|>assistant`, `<|im_end|>` | `<|im_start|>system<|im_sep|>`, `<|im_start|>user<|im_sep|>`, `<|im_start|>assistant<|im_sep|>` [kcpp_adapters/AutoGuess.json:3-12]() |
| **Llama 3.x** | `<|start_header_id|>assistant<|end_header_id|>` | `<|start_header_id|>system<|end_header_id|>\n\n`, `<|eot_id|>` [kcpp_adapters/AutoGuess.json:103-112]() |
| **Google Gemma 4** | `<|turn>model`, `<|think|>` | `<|turn>system\n`, `<|turn>model\n<|channel>thought\n<channel|>` [kcpp_adapters/AutoGuess.json:80-90]() |
| **Mistral Tekken** | `[/INST]`, `[SYSTEM_PROMPT]` | `[SYSTEM_PROMPT]`, `[INST]`, `[/INST]` [kcpp_adapters/AutoGuess.json:136-145]() |

Sources: [kcpp_adapters/AutoGuess.json:1-191]()

## Tool Calls, Roles, and Format Conversion

KoboldCpp bridges the gap between standard JSON APIs (such as OpenAI-compatible endpoints) and raw local model token formats.

### Message Role Mapping and Serialization
The `common_chat_msg` struct handles role parsing (`common_chat_role_from_string`, `common_chat_role_to_string`) and converts tool calls and content parts into OpenAI-compatible JSON or raw text strings.

```cpp
// common/chat.cpp:123-140
common_chat_role common_chat_role_from_string(const std::string & role) {
    if (role == "system")    { return COMMON_CHAT_ROLE_SYSTEM;    }
    if (role == "assistant") { return COMMON_CHAT_ROLE_ASSISTANT; }
    if (role == "user")      { return COMMON_CHAT_ROLE_USER;      }
    if (role == "tool")      { return COMMON_CHAT_ROLE_TOOL;      }
    return COMMON_CHAT_ROLE_UNKNOWN;
}
```

### Grammar Triggers and Lazy Loading
When tool calls or response schemas are present, `peg_generator::generate_parser` constructs appropriate GBNF grammars and sets up grammar triggers to constrain decoding dynamically.

| Trigger Type | Implementation | Purpose |
|--------------|----------------|---------|
| `WORD` | `COMMON_GRAMMAR_TRIGGER_TYPE_WORD` | Triggers when a specific marker (like a tool section start) is matched [common/chat-auto-parser-generator.cpp:86-91](). |
| `SCHEMA` | `json_schema_to_grammar` | Constrains the model output to valid JSON matching tool/response schemas [common/chat-auto-parser-generator.cpp:73-82](). |

Sources: [common/chat.cpp:123-140](), [common/chat-auto-parser-generator.cpp:67-96]()

## Core Classes and Functions Reference

### Key Entities in `common/chat.h` and `src/llama-chat.h`
* `common_chat_msg`: Represents a single structured message with support for multi-part content and tool calls [common/chat.h:80-128]().
* `common_chat_template`: Holds the compiled Jinja program (`jinja::program`), BOS/EOS tokens, source string, and capability flags (`jinja::caps`) [common/chat.h:51-78]().
* `llm_chat_template`: Enum listing built-in model templates recognized by `src/llama-chat.cpp` [src/llama-chat.h:7-64]().

### Key Functions
* `common_chat_templates_apply()`: Formats conversation messages into a prompt string using Jinja or built-in handlers [common/chat.cpp:434-456]().
* `llm_chat_detect_template()`: Detects template type from model template strings [src/llama-chat.cpp:89-142]().
* `autoparser::analyze_template()`: Performs structural differential analysis on templates [common/chat-auto-parser-generator.cpp:23-29]().

Sources: [common/chat.h:51-128](), [common/chat.cpp:434-456](), [src/llama-chat.h:7-64](), [src/llama-chat.cpp:89-142]()

---

# Page: Speculative Decoding

# Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/ngram-map.cpp](common/ngram-map.cpp)
- [common/ngram-map.h](common/ngram-map.h)
- [common/speculative.cpp](common/speculative.cpp)
- [common/speculative.h](common/speculative.h)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-queue.cpp](tools/server/server-queue.cpp)
- [tools/server/server-queue.h](tools/server/server-queue.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)

</details>



Speculative decoding is an optimization technique that accelerates text generation by using a smaller, faster "draft" mechanism (or self-speculative n-gram lookups) to predict multiple tokens ahead, which are then verified in parallel by the target model in a single forward pass. This reduces the number of sequential forward passes required during text generation.

In KoboldCpp, speculative decoding is managed through common infrastructure in `common/speculative.cpp` and `common/speculative.h`, supporting multiple strategies including traditional draft models, advanced architectures like Eagle 3, Multi-Token Prediction (MTP), DFlash, and n-gram lookup decoding.

Sources: [common/speculative.h:1-115](), [common/speculative.cpp:20-45]()

---

## Speculative Decoding Workflow and Data Flow

The speculative decoding lifecycle is orchestrated through a set of core functions defined in `common/speculative.h` and implemented in `common/speculative.cpp`. 

The execution flow follows these primary steps:
1. **Initialization**: `common_speculative_init_from_params()` sets up the speculative engine, pairing the target model and context with draft models or lookup tables. [common/speculative.h:115-115]()
2. **Context Synchronization (`begin`)**: At the start of generation or after context shifts, `common_speculative_begin()` synchronizes the sequence state and prompt history. [common/speculative.h:76-77]()
3. **Drafting (`draft`)**: `common_speculative_draft()` invokes the active implementation (e.g., draft model, MTP, or n-gram lookup) to propose a sequence of draft tokens. [common/speculative.h:82-83]()
4. **Target Model Verification (`process`)**: The target model evaluates the candidate batch, and `common_speculative_process()` alongside `common_speculative_accept()` updates internal acceptance metrics and state based on how many tokens matched. [common/speculative.h:80-86]()

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A[""Prompt Generation & Token History""] --> B[""Draft Token Generation""]
        B --> C[""Target Model Parallel Verification""]
        C --> D[""Token Acceptance & State Update""]
    end
    
    subgraph "CodeEntitySpace"
        E["common_speculative_init_from_params()<br/>(common/speculative.cpp)"] --> F["common_speculative_draft()<br/>(common/speculative.cpp)"]
        F --> G["common_speculative_process()<br/>(common/speculative.cpp)"]
        G --> H["common_speculative_accept()<br/>(common/speculative.cpp)"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

**Diagram: Speculative Decoding: Natural Language Space to Code Entity Space**

Sources: [common/speculative.h:49-90](), [common/speculative.cpp:1-160]()

---

## Speculative Decoding Types and Variants

KoboldCpp defines various speculative decoding strategies via the `common_speculative_type` enum, mapped from user strings in `common_speculative_type_from_name_map`.

| Enum Identifier | String Key | Description |
| :--- | :--- | :--- |
| `COMMON_SPECULATIVE_TYPE_NONE` | `"none"` | Speculative decoding disabled. |
| `COMMON_SPECULATIVE_TYPE_DRAFT_SIMPLE` | `"draft-simple"` | Standard auxiliary draft model. |
| `COMMON_SPECULATIVE_TYPE_DRAFT_EAGLE3` | `"draft-eagle3"` | Eagle 3 specialized draft architecture. |
| `COMMON_SPECULATIVE_TYPE_DRAFT_MTP` | `"draft-mtp"` | Multi-Token Prediction architecture utilizing `llama_set_embeddings_nextn`. |
| `COMMON_SPECULATIVE_TYPE_DRAFT_DFLASH` | `"draft-dflash"` | DFlash speculative variant. |
| `COMMON_SPECULATIVE_TYPE_NGRAM_SIMPLE` | `"ngram-simple"` | Basic self-speculative n-gram matching. |
| `COMMON_SPECULATIVE_TYPE_NGRAM_MAP_K` | `"ngram-map-k"` | N-gram map lookup with keys. |
| `COMMON_SPECULATIVE_TYPE_NGRAM_CACHE` | `"ngram-cache"` | Cached n-gram lookup structure. |

Sources: [common/speculative.cpp:33-45]()

---

## Model Compatibility and Verification Engine

When using auxiliary draft models (`draft-simple`, `draft-eagle3`, `draft-mtp`), KoboldCpp enforces strict compatibility checks between the target model and the draft model prior to initialization via `common_speculative_are_compatible()`.

The compatibility validator checks:
1. **Vocabulary Type**: Target and draft vocabularies (`llama_vocab_type`) must match identically. [common/speculative.cpp:73-83]()
2. **Special Tokens (BOS/EOS)**: Both models must agree on whether BOS/EOS tokens are added and share the exact token IDs. [common/speculative.cpp:85-99]()
3. **Vocabulary Size**: The difference in token counts cannot exceed `SPEC_VOCAB_MAX_SIZE_DIFFERENCE` (256). [common/speculative.cpp:102-113]()
4. **Token Content**: Iterates through tokens starting from `SPEC_VOCAB_CHECK_START_TOKEN_ID` (5) to ensure text string equality across vocabularies. [common/speculative.cpp:115-127]()

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        I["common_speculative_are_compatible()<br/>(common/speculative.cpp)"] --> J["llama_vocab_type()<br/>(include/llama.h)"]
        I --> K["llama_vocab_bos()<br/>(include/llama.h)"]
        I --> L["llama_vocab_n_tokens()<br/>(include/llama.h)"]
        I --> M["common_token_to_piece()<br/>(common/common.h)"]
    end
```

**Diagram: Compatibility Check Code Entities**

Sources: [common/speculative.cpp:67-130]()

---

## Lookup Decoding and N-Gram Subsystems

Lookup decoding strategies (`ngram-simple`, `ngram-map-k`, `ngram-cache`) eliminate the need for a secondary model by mining recent token history for recurring patterns.

### N-Gram Map Architecture
The `common_ngram_map` structure indexes n-gram keys (`common_ngram_map_key`) against m-gram value histories (`common_ngram_map_value`) using an LCG hash function (`common_ngram_map_hash`).

```mermaid
classDiagram
    class common_ngram_map {
        +uint16_t size_key
        +uint16_t size_value
        +bool key_only
        +vector<common_ngram_map_key> keys
        +vector<uint32_t> key_map
        +common_ngram_map_begin()
    }
    class common_ngram_map_key {
        +size_t key_idx
        +size_t stat_idx
        +uint16_t key_num
        +common_ngram_map_value values[4]
    }
    class common_ngram_map_value {
        +size_t value_idx
        +uint16_t value_num
        +int16_t n_accepted
    }
    common_ngram_map *-- common_ngram_map_key
    common_ngram_map_key *-- common_ngram_map_value
```

**Diagram: N-Gram Map Data Structures**

### N-Gram Drafting Functions
- `common_ngram_simple_draft()`: Searches the token history backwards for a matching n-gram pattern followed by an m-gram candidate sequence without hash map overhead. [common/ngram-map.cpp:49-112]()
- `common_ngram_map_draft()`: Performs fast lookup using `key_map` (hashed with `LCG_FACTOR`) to propose draft tokens. [common/ngram-map.cpp:11-20](), [common/ngram-map.h:109-112]()

Sources: [common/ngram-map.h:35-95](), [common/ngram-map.cpp:10-112]()

---

## Performance Metrics and Output Limits

KoboldCpp tracks generation metrics and calculates memory/batch output limits required for speculative execution through `server_output_limits()` and `common_speculative_get_output_limits()`.

### Output Limits Calculation
```cpp
auto result = common_speculative_get_output_limits(
        params.n_batch, params.n_parallel, common_speculative_n_max(&params.speculative));
```
This ensures that batch allocations accommodate multi-token proposals across parallel streaming slots.

Sources: [tools/server/server-context.cpp:41-53](), [common/speculative.h:40-48]()

---

# Page: LoRA and Control Vectors

# LoRA and Control Vectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convert_lora_to_gguf.py](convert_lora_to_gguf.py)
- [gguf-py/gguf/metadata.py](gguf-py/gguf/metadata.py)
- [gguf-py/gguf/utility.py](gguf-py/gguf/utility.py)
- [gguf-py/tests/test_metadata.py](gguf-py/tests/test_metadata.py)
- [include/llama-cpp.h](include/llama-cpp.h)
- [src/llama-adapter.cpp](src/llama-adapter.cpp)
- [src/llama-adapter.h](src/llama-adapter.h)

</details>



This page details the implementation and execution of adapter-based model modifications in KoboldCpp, specifically focusing on **LoRA (Low-Rank Adaptation)** adapters, **ALORA (Adaptive LoRA)** conditional activation, and **Control Vectors** (`llama_adapter_cvec`). These mechanisms modify model behavior at runtime without changing underlying base weights.

---

## Overview and Scope

KoboldCpp leverages adapter patterns implemented across `src/llama-adapter.h` and `src/llama-adapter.cpp`, alongside Python conversion pipelines in `convert_lora_to_gguf.py`. 

- **LoRA Adapters (`llama_adapter_lora`)**: Decomposes weight adjustments into low-rank matrices $A$ and $B$, loaded from GGUF files and dynamically scaled or blended.
- **Control Vectors (`llama_adapter_cvec`)**: Adds explicit activation offsets directly to hidden states across targeted layers.

Sources: `[src/llama-adapter.h:1-91](), [src/llama-adapter.cpp:1-50]()`

---

## Adapter Conversion Pipeline: `convert_lora_to_gguf.py`

HuggingFace and PEFT LoRA adapters must be converted into GGUF format before runtime loading. The conversion script `convert_lora_to_gguf.py` uses the custom `LoraTorchTensor` wrapper to manage tensor shape manipulations and low-rank splitting.

### `LoraTorchTensor` Implementation

The `LoraTorchTensor` class intercepts PyTorch tensor operations (`__getitem__`, `reshape`, `permute`, `transpose`) to maintain separate tracking of the low-rank components `_lora_A` and `_lora_B`.

```mermaid
graph TD
    subgraph "Python Conversion Space"
        HFTensors["HuggingFace PEFT Weights<br/>lora_A / lora_B"] --> LTT["LoraTorchTensor Class<br/>convert_lora_to_gguf.py:40"]
        LTT --> Reshape["reshape() / permute()<br/>convert_lora_to_gguf.py:136-168"]
        Reshape --> GWriter["gguf.GGUFWriter<br/>convert_lora_to_gguf.py:24"]
    end

    subgraph "GGUF File Structure"
        GWriter --> GT_A["Tensor: *.lora_a"]
        GWriter --> GT_B["Tensor: *.lora_b"]
        GWriter --> GKv["KV Metadata: adapter.lora.alpha"]
    end
```

- **Tensor Storage**: `_lora_A` has shape `(n_rank, row_size)` and `_lora_B` has shape `(col_size, n_rank)` `[convert_lora_to_gguf.py:41-43]()`.
- **Metadata Integration**: Reads metadata via `gguf.Metadata.load()` to encode sampling configurations, authorship, and base model parameters into GGUF KV stores `[gguf-py/gguf/metadata.py:61-75]()`.

Sources: `[convert_lora_to_gguf.py:40-161](), [gguf-py/gguf/metadata.py:61-90]()`

---

## LoRA Architecture in C++ (`src/llama-adapter.cpp`)

Loaded LoRA adapters are represented in C++ through `llama_adapter_lora` and `llama_adapter_lora_weight` structures.

### Key Structures and Scaling

```cpp
struct llama_adapter_lora_weight {
    ggml_tensor * a = nullptr;
    ggml_tensor * b = nullptr;

    float get_scale(float alpha, float adapter_scale) const {
        const float rank  = (float) b->ne[0];
        const float scale = alpha ? adapter_scale * alpha / rank : adapter_scale;
        return scale;
    }
};
```

- **`ab_map`**: Maps tensor names to their corresponding `llama_adapter_lora_weight` instances `[src/llama-adapter.h:67]()`.
- **Initialization**: `llama_adapter_lora_init_impl()` parses metadata headers using `gguf_init_from_file_ptr()` and validates that the general type matches `adapter` `[src/llama-adapter.cpp:151-206]()`.

```mermaid
graph TB
    subgraph "C++ Runtime Loading"
        File["FILE* lora_file"] --> Init["llama_adapter_lora_init_impl<br/>src/llama-adapter.cpp:151"]
        Init --> GGuft["gguf_init_from_file_ptr<br/>src/llama-adapter.cpp:158"]
        GGuft --> KVCheck["Validate 'adapter' KV Type<br/>src/llama-adapter.cpp:205"]
        KVCheck --> Populate["Populate ab_map<br/>src/llama-adapter.h:67"]
    end
```

Sources: `[src/llama-adapter.h:48-88](), [src/llama-adapter.cpp:151-206]()`

---

## Adaptive LoRA (ALORA)

ALORA adds conditional activation via invocation tokens. When specific token IDs appear in the active sequence, the LoRA delta is applied; otherwise, it remains inactive.

- **Trigger Storage**: Stored as `alora_invocation_tokens` within `llama_adapter_lora` `[src/llama-adapter.h:77-78]()`.
- **Runtime Check**: The `llama_context` monitors the sequence batch to evaluate whether invocation tokens are present, dynamically toggling the adapter scaling multiplier.

Sources: `[src/llama-adapter.h:73-79]()`

---

## Control Vectors (`llama_adapter_cvec`)

Control vectors apply additive activation steering directly to model hidden states during forward computation.

### Core Data Structure and Methods

The `llama_adapter_cvec` struct manages layer-specific 1D steering tensors allocated via GGML contexts.

```cpp
struct llama_adapter_cvec {
    ggml_tensor * tensor_for(int il) const;
    ggml_tensor * apply_to(ggml_context * ctx, ggml_tensor * cur, int il) const;
    bool apply(const llama_model & model, const float * data, size_t len, int32_t n_embd, int32_t il_start, int32_t il_end);
private:
    bool init(const llama_model & model);
    int32_t layer_start = -1;
    int32_t layer_end   = -1;
    std::vector<ggml_context_ptr> ctxs;
    std::vector<ggml_backend_buffer_ptr> bufs;
    std::vector<ggml_tensor *> tensors;
};
```

### Control Vector Data Flow

```mermaid
graph LR
    subgraph "Control Vector Allocation"
        Data["const float* data<br/>src/llama-adapter.cpp:98"] --> Init["llama_adapter_cvec::init<br/>src/llama-adapter.cpp:33"]
        Init --> Alloc["ggml_backend_alloc_ctx_tensors_from_buft<br/>src/llama-adapter.cpp:84"]
        Alloc --> Tensors["ggml_tensor_1d (GGML_TYPE_F32)<br/>src/llama-adapter.cpp:75"]
    end

    subgraph "Inference Application"
        Tensors --> TensorFor["tensor_for(il)<br/>src/llama-adapter.cpp:16"]
        TensorFor --> ApplyTo["apply_to(ctx, cur, il)<br/>src/llama-adapter.cpp:24"]
        ApplyTo --> Add["ggml_add(ctx, cur, layer_dir)<br/>src/llama-adapter.cpp:27"]
    end
```

- **Layer Range Enforcement**: Vectors are applied only within the inclusive bounds defined by `layer_start` and `layer_end` `[src/llama-adapter.cpp:17-19]()`.
- **Buffer Management**: Contexts and buffers are allocated per buffer type using `ggml_backend_alloc_ctx_tensors_from_buft()` and cleared to zero initially `[src/llama-adapter.cpp:40-91]()`.

Sources: `[src/llama-adapter.h:17-40](), [src/llama-adapter.cpp:16-136]()`

---

## Multi-Adapter Blending

KoboldCpp supports simultaneous application of multiple LoRA adapters via `llama_adapter_loras` mapping `[src/llama-adapter.h:90]()`.

| Entity | Type | Role |
| :--- | :--- | :--- |
| `llama_adapter_loras` | `std::unordered_map<llama_adapter_lora *, float>` | Map holding active adapters and their corresponding weight multipliers. |
| `llama_adapter_lora_weight` | Struct | Contains pointers `a` and `b` for low-rank projection matrices `[src/llama-adapter.h:48-51]()`. |

This structure enables advanced composition use cases, such as merging domain-specific writing adapters with stylistic formatting adapters at runtime.

Sources: `[src/llama-adapter.h:63-91]()`

---

# Page: Multi-Modal Capabilities

# Multi-Modal Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embd_res/kcpp_musicui.embd](embd_res/kcpp_musicui.embd)
- [otherarch/acestep/ace-qwen3.cpp](otherarch/acestep/ace-qwen3.cpp)
- [otherarch/acestep/dit-vae.cpp](otherarch/acestep/dit-vae.cpp)
- [otherarch/acestep/music_adapter.cpp](otherarch/acestep/music_adapter.cpp)
- [otherarch/acestep/request.cpp](otherarch/acestep/request.cpp)
- [otherarch/embeddings_adapter.cpp](otherarch/embeddings_adapter.cpp)
- [otherarch/tts_adapter.cpp](otherarch/tts_adapter.cpp)
- [otherarch/utils.cpp](otherarch/utils.cpp)
- [otherarch/utils.h](otherarch/utils.h)
- [otherarch/whispercpp/whisper_adapter.cpp](otherarch/whispercpp/whisper_adapter.cpp)
- [tools/mtmd/clip-impl.h](tools/mtmd/clip-impl.h)
- [tools/mtmd/clip-model.h](tools/mtmd/clip-model.h)
- [tools/mtmd/clip.cpp](tools/mtmd/clip.cpp)
- [tools/mtmd/clip.h](tools/mtmd/clip.h)
- [tools/mtmd/models/models.h](tools/mtmd/models/models.h)
- [tools/mtmd/mtmd-cli.cpp](tools/mtmd/mtmd-cli.cpp)
- [tools/mtmd/mtmd-helper.cpp](tools/mtmd/mtmd-helper.cpp)
- [tools/mtmd/mtmd-helper.h](tools/mtmd/mtmd-helper.h)
- [tools/mtmd/mtmd-image.cpp](tools/mtmd/mtmd-image.cpp)
- [tools/mtmd/mtmd-image.h](tools/mtmd/mtmd-image.h)
- [tools/mtmd/mtmd.cpp](tools/mtmd/mtmd.cpp)
- [tools/mtmd/mtmd.h](tools/mtmd/mtmd.h)
- [tools/mtmd/tests.sh](tools/mtmd/tests.sh)

</details>



KoboldCpp extends text generation with multi-modal support for vision (image understanding), image generation, speech recognition, text-to-speech, text embeddings, and music generation. Each modality integrates through specialized adapter modules in the C++ backend, with vision being uniquely integrated into the LLM's attention mechanism.

This page provides an overview of the multi-modal system architecture. Vision capabilities merge directly with text tokens in the generation pipeline, while other modalities operate as independent services. For specific modality implementations, see pages 7.1-7.5.

## Vision Integration Architecture

Vision support differs fundamentally from other modalities by injecting image embeddings directly into the LLM's token stream, enabling models like LLaVA to "see" images during inference. This is handled by the `mtmd` (Multi-Modal) subsystem, which coordinates between CLIP vision encoders and the text model.

**Vision Processing Pipeline**

```mermaid
graph TB
    subgraph "Input Processing"
        IMG_IN["Image Input<br/>Base64/File"]
        IMG_DECODE["Base64 Decoder<br/>koboldcpp.py"]
    end

    subgraph "CLIP Vision Encoder"
        CLIP_CTX["clip_ctx ctx_v<br/>tools/mtmd/clip.cpp:199"]
        CLIP_IMG["clip_image_u8<br/>Raw Image Storage"]
        CLIP_PREPROC["Image Preprocessing<br/>clip_image_preprocess"]
        CLIP_ENCODE["CLIP Encoder<br/>clip_image_encode"]
        CLIP_EMBD["Image Embeddings<br/>float array"]
    end

    subgraph "LLaVA Projection"
        LLAVA_PROJ["LLaVA Projector<br/>mmproj_filename<br/>tools/mtmd/mtmd.cpp:163"]
        VISION_TOKENS["Vision Token Array<br/>mtmd_image_tokens"]
    end

    subgraph "Media Token System"
        MEDIA_ID_A["MEDIA_TOKEN_IDENTIFIER_A<br/>-998"]
        MEDIA_ID_B["MEDIA_TOKEN_IDENTIFIER_B<br/>-999"]
        MEDIA_MARKER["media_marker<br/>&lt;__media__&gt;"]
    end

    subgraph "Token Stream Integration"
        TEXT_TOKENS["Text Tokens<br/>llama_tokenize"]
        MEDIA_MERGE["mtmd_input_chunk<br/>tools/mtmd/mtmd.h:53"]
        CONTEXT_BUILDER["Context Builder<br/>llama_batch"]
    end

    IMG_IN --> IMG_DECODE
    IMG_DECODE --> CLIP_CTX
    CLIP_CTX --> CLIP_IMG
    CLIP_IMG --> CLIP_PREPROC
    CLIP_PREPROC --> CLIP_ENCODE
    CLIP_ENCODE --> CLIP_EMBD

    CLIP_EMBD --> LLAVA_PROJ
    LLAVA_PROJ --> VISION_TOKENS

    VISION_TOKENS --> MEDIA_ID_A
    VISION_TOKENS --> MEDIA_ID_B
    MEDIA_MARKER --> MEDIA_MERGE

    MEDIA_ID_A --> MEDIA_MERGE
    MEDIA_ID_B --> MEDIA_MERGE

    TEXT_TOKENS --> MEDIA_MERGE
    MEDIA_MERGE --> CONTEXT_BUILDER
```

The vision pipeline uses special placeholder tokens (`MEDIA_TOKEN_IDENTIFIER_A` = -998, `MEDIA_TOKEN_IDENTIFIER_B` = -999) that alternate when images change. These placeholders are replaced with actual image embeddings during batch processing, allowing the LLM to attend to visual information alongside text.

Sources: [tools/mtmd/mtmd.cpp:71-96](), [tools/mtmd/clip.cpp:199-224](), [tools/mtmd/mtmd.h:53-57]()

**Audio Multi-Modal Support**

Similar to vision, audio inputs can be processed through `mtmd-audio` preprocessing and injected as embeddings using the same `clip_ctx` architecture:

```mermaid
graph LR
    AUDIO_IN["Audio Input<br/>PCM F32"]
    AUDIO_PREPROC["mtmd_audio_preprocessor<br/>audio_preproc<br/>tools/mtmd/mtmd.cpp:158"]
    AUDIO_MODEL["Audio Model<br/>clip_ctx ctx_a<br/>tools/mtmd/mtmd.h:133"]
    AUDIO_TOKENS["mtmd_audio_tokens<br/>tools/mtmd/mtmd.h:64"]

    AUDIO_IN --> AUDIO_PREPROC
    AUDIO_PREPROC --> AUDIO_MODEL
    AUDIO_MODEL --> AUDIO_TOKENS
```

Audio tokens use the same media identifier system and merge into the context similarly to vision tokens, enabling audio-aware LLM inference for models like Qwen2.5-Omni.

Sources: [tools/mtmd/mtmd.cpp:56-69](), [tools/mtmd/mtmd.h:133-134](), [tools/mtmd/mtmd.h:64]()

## Adapter Architecture

### Multi-Modal Adapter System

Each modality follows a consistent adapter pattern with modality-specific backends. Vision and multi-modal audio are handled via the `mtmd` subsystem integrated into the main text generation pipeline.

**Complete Multi-Modal System Architecture**

```mermaid
graph TB
    subgraph "Python Orchestration koboldcpp.py"
        GLOBALS["Global State<br/>friendlysdmodelname<br/>fullwhispermodelpath<br/>ttsmodelpath"]
        CTYPES["ctypes Bindings<br/>sd_load_model<br/>whisper_load_model<br/>tts_load_model"]
    end

    subgraph "C API Layer expose.h expose.cpp"
        LOAD_FUNCS["Load Functions<br/>sd_load_model<br/>whisper_load_model<br/>tts_load_model"]
        GEN_FUNCS["Generation Functions<br/>sd_generate<br/>whisper_generate<br/>tts_generate"]
    end

    subgraph "Adapter Implementations"
        SDTYPE["otherarch/sdcpp/sdtype_adapter.cpp<br/>sd_ctx_t<br/>SDParams"]

        WHISPERTYPE["otherarch/whispercpp/whisper_adapter.cpp<br/>whisper_adapter"]

        TTSTYPE["otherarch/tts_adapter.cpp<br/>tts_adapter"]

        EMBEDDINGSTYPE["otherarch/embeddings_adapter.cpp<br/>embeddings_adapter"]

        MUSICTYPE["otherarch/acestep/music_adapter.cpp<br/>music_adapter"]

        MTMD["tools/mtmd/mtmd.cpp<br/>mtmd_context<br/>clip_ctx"]
    end

    subgraph "Backend Libraries"
        SDBACKEND["stable-diffusion.cpp<br/>StableDiffusionGGML<br/>otherarch/sdcpp/stable-diffusion.cpp:107"]

        WHISPERBACK["whisper.cpp<br/>whisper_context"]

        TTSBACK["TTS Engines<br/>Qwen3TTS<br/>Kokoro<br/>OuteTTS<br/>otherarch/tts_adapter.cpp:30-54"]

        EMBEDDINGSBACK["llama.cpp<br/>llama_embeddings"]

        MUSICBACK["acestep/dit-vae.cpp<br/>DiTGGML<br/>VAEGGML<br/>otherarch/acestep/dit-vae.cpp:42-52"]

        CLIPBACK["tools/mtmd/clip.cpp<br/>clip_model<br/>clip_image_encode"]
    end

    GLOBALS --> CTYPES
    CTYPES --> LOAD_FUNCS
    CTYPES --> GEN_FUNCS

    LOAD_FUNCS --> SDTYPE
    LOAD_FUNCS --> WHISPERTYPE
    LOAD_FUNCS --> TTSTYPE
    LOAD_FUNCS --> EMBEDDINGSTYPE
    LOAD_FUNCS --> MUSICTYPE

    SDTYPE --> SDBACKEND
    WHISPERTYPE --> WHISPERBACK
    TTSTYPE --> TTSBACK
    EMBEDDINGSTYPE --> EMBEDDINGSBACK
    MUSICTYPE --> MUSICBACK
    MTMD --> CLIPBACK
```

**Vision/Audio (MTMD) Initialization Flow**

Multi-modal initialization for LLMs involves loading a projector model (mmproj) and configuring preprocessors:

```mermaid
sequenceDiagram
    participant PY as "koboldcpp.py"
    participant Expose as "expose.cpp"
    participant MTMD as "mtmd.cpp"
    participant CLIP as "clip.cpp"

    PY->>Expose: load_model(mmproj_path)
    Expose->>MTMD: mtmd_init_from_file
    
    MTMD->>CLIP: clip_init(mmproj_fname)
    CLIP->>CLIP: Load GGUF metadata<br/>Initialize Backends
    CLIP-->>MTMD: Return clip_init_result (ctx_v, ctx_a)
    
    MTMD->>MTMD: Detect Model Type<br/>(MiniCPM, LLaVA, Qwen2VL)
    MTMD->>MTMD: Initialize Preprocessors<br/>(audio_preproc, image_preproc)
    
    MTMD-->>Expose: Return mtmd_context
    Expose-->>PY: Success status
```

Sources: [tools/mtmd/mtmd.h:133-134](), [tools/mtmd/mtmd.h:107-110]()

## Image Generation (Stable Diffusion)

Image generation is integrated via `otherarch/sdcpp/sdtype_adapter.cpp`, which adapts the `stable-diffusion.cpp` library. It supports a wide range of models including SD1.5, SDXL, Flux, and Wan. For details, see [Image Generation (Stable Diffusion)](#7.2).

**SD Adapter Key Entities**
- `SDParams`: Holds generation parameters like CFG scale, steps, and paths [otherarch/sdcpp/sdtype_adapter.cpp:105-144]().
- `StableDiffusionGGML`: The core C++ class managing the diffusion model, CLIP, and VAE [otherarch/sdcpp/stable-diffusion.cpp:107-160]().
- `sd_ctx_t`: Opaque context handle for the loaded SD model [otherarch/sdcpp/sdtype_adapter.cpp:151]().

Sources: [otherarch/sdcpp/sdtype_adapter.cpp:105-153](), [otherarch/sdcpp/stable-diffusion.cpp:107-160]()

## Speech Recognition (Whisper)

Speech recognition is handled by `otherarch/whispercpp/whisper_adapter.cpp`, which wraps the `whisper.cpp` library. This enables transcription of audio inputs into text. For details, see [Speech Recognition (Whisper)](#7.3).

Sources: [otherarch/whispercpp/whisper_adapter.cpp]()

## Text-to-Speech Synthesis

Text-to-Speech (TTS) capabilities are provided through `otherarch/tts_adapter.cpp`, supporting various TTS models like Qwen3TTS, Kokoro, OuteTTS, Parler, Dia, and Orpheus. This adapter manages voice synthesis and cloning. For details, see [Text-to-Speech Synthesis](#7.4).

Sources: [otherarch/tts_adapter.cpp:30-54]()

## Text Embeddings and Music Generation

KoboldCpp also supports generating text embeddings via `otherarch/embeddings_adapter.cpp` and music generation using the Ace Step model, integrated through `otherarch/acestep/music_adapter.cpp`. The music generation leverages a DiT/VAE architecture. For details, see [Text Embeddings and Music Generation](#7.5).

Sources: [otherarch/embeddings_adapter.cpp](), [otherarch/acestep/music_adapter.cpp](), [otherarch/acestep/dit-vae.cpp:42-52]()

## Media Token System

The vision and audio integration relies on a special token replacement system that allows multi-modal embeddings to be injected into the text token stream.

**Media Token Architecture**

The system uses `mtmd_input_chunk` to represent different types of input (Text, Image, Audio) and handles the conversion of these chunks into `llama_batch` entries for inference.

| Chunk Type | Data Structure | Purpose |
|------------|----------------|---------|
| `TEXT` | `std::vector<llama_token>` | Standard text tokens |
| `IMAGE` | `mtmd_image_tokens` | Preprocessed image patches/embeddings |
| `AUDIO` | `mtmd_audio_tokens` | Preprocessed audio features/embeddings |

Sources: [tools/mtmd/mtmd.h:53-57]()

## Hardware Acceleration Configuration

All multi-modal adapters support hardware acceleration, primarily through the GGML backend system.

**Hardware Setup Implementation Pattern**

```mermaid
graph LR
    INPUT["sd_ctx_params_t<br/>otherarch/sdcpp/stable-diffusion.h:164"]
    BACKEND["init_backend()<br/>otherarch/sdcpp/stable-diffusion.cpp:185"]
    CUDA["ggml_backend_cuda_init"]
    METAL["ggml_backend_metal_init"]
    VULKAN["ggml_backend_vulkan_init"]

    INPUT --> BACKEND
    BACKEND --> CUDA
    BACKEND --> METAL
    BACKEND --> VULKAN
```

For Stable Diffusion, device selection can be controlled via environment variables like `SD_VK_DEVICE` or `SD_CUDA_DEVICE` [otherarch/sdcpp/stable-diffusion.cpp:191-208](). Similarly, the CLIP vision encoder can be configured to use GPU or CPU [tools/mtmd/clip.cpp:193-197]().

Sources: [otherarch/sdcpp/stable-diffusion.cpp:185-220](), [tools/mtmd/clip.cpp:193-215](), [otherarch/sdcpp/stable-diffusion.h:164-206]()

## Supported Modalities and Models

KoboldCpp's multi-modal support is broad, covering various architectures:

### Vision and OCR
- **LLaVA / LLaVA-v1.5 / LLaVA-v1.6** [tools/mtmd/clip.cpp:66]()
- **Qwen2-VL / Qwen3-VL** [tools/mtmd/clip.cpp:70-71]()
- **MiniCPM-V** [tools/mtmd/clip.cpp:67]()
- **InternVL** [tools/mtmd/clip.cpp:61]()
- **OCR Models**: DeepSeek-OCR, HunyuanOCR, PaddleOCR [tools/mtmd/clip.cpp:60,68,76]()

### Image Generation
- **Stable Diffusion**: SD1.5, SD2.1, SDXL [otherarch/sdcpp/stable-diffusion.cpp:27-42]()
- **Next-Gen Models**: Flux, Wan 2.x, Qwen Image [otherarch/sdcpp/stable-diffusion.cpp:43-51]()

### Audio and Speech
- **Speech-to-Text**: Whisper (integrated via `whisper_adapter.cpp`) [tools/mtmd/clip.cpp:75]()
- **Audio-LLM**: Ultravox, Qwen2.5-Omni, Gemma-4-E2B [tools/mtmd/tests.sh:96-100]()
- **Text-to-Speech**: Qwen3TTS, Kokoro, OuteTTS, Parler, Dia, Orpheus [otherarch/tts_adapter.cpp:30-44]()

Sources: [tools/mtmd/clip.cpp:54-79](), [otherarch/sdcpp/stable-diffusion.cpp:27-57](), [tools/mtmd/tests.sh:72-102](), [otherarch/tts_adapter.cpp:30-44]()

---

# Page: Vision Models and Image Understanding

# Vision Models and Image Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/mtmd/clip-impl.h](tools/mtmd/clip-impl.h)
- [tools/mtmd/clip-model.h](tools/mtmd/clip-model.h)
- [tools/mtmd/clip.cpp](tools/mtmd/clip.cpp)
- [tools/mtmd/clip.h](tools/mtmd/clip.h)
- [tools/mtmd/models/models.h](tools/mtmd/models/models.h)
- [tools/mtmd/mtmd-audio.cpp](tools/mtmd/mtmd-audio.cpp)
- [tools/mtmd/mtmd-audio.h](tools/mtmd/mtmd-audio.h)
- [tools/mtmd/mtmd-cli.cpp](tools/mtmd/mtmd-cli.cpp)
- [tools/mtmd/mtmd-helper.cpp](tools/mtmd/mtmd-helper.cpp)
- [tools/mtmd/mtmd-helper.h](tools/mtmd/mtmd-helper.h)
- [tools/mtmd/mtmd-image.cpp](tools/mtmd/mtmd-image.cpp)
- [tools/mtmd/mtmd-image.h](tools/mtmd/mtmd-image.h)
- [tools/mtmd/mtmd.cpp](tools/mtmd/mtmd.cpp)
- [tools/mtmd/mtmd.h](tools/mtmd/mtmd.h)
- [tools/mtmd/tests.sh](tools/mtmd/tests.sh)

</details>



## Purpose and Scope

This page documents KoboldCpp's vision model support, which enables language models to process and understand images through multi-modal integration. The system uses CLIP-based vision encoders and projection models (such as LLaVA) to convert images into embeddings that can be understood by text-based LLMs. The implementation is primarily handled by the `libmtmd` (Multi-Modal) subsystem and `clip.cpp`. This page also covers audio preprocessing within the `mtmd` subsystem, as many multi-modal models now support both vision and audio inputs.

**Sources:** [tools/mtmd/mtmd.h:19-33](), [tools/mtmd/clip.h:1-10](), [tools/mtmd/mtmd.cpp:1-24]()

---

## Architecture Overview

Vision support in KoboldCpp follows a multi-stage pipeline that converts raw images into token embeddings compatible with the language model's context. The system is built on the CLIP vision encoder integrated through the MTMD library. Audio processing follows a similar pipeline, converting raw audio into mel spectrograms or other features before projection.

### Vision Processing Pipeline

```mermaid
graph TB
    subgraph "Input Stage"
        RawImage["Raw Image Input<br/>(Base64/File Path)"]
        RawAudio["Raw Audio Input<br/>(WAV/MP3)"]
        BitmapInitImage["mtmd_bitmap_init"]
        BitmapInitAudio["mtmd_bitmap_init_from_audio"]
    end
    
    subgraph "MTMD Orchestration (mtmd.cpp)"
        MTMDCtx["mtmd_context"]
        Tokenize["mtmd_tokenize"]
        ImagePreproc["mtmd_image_preprocessor"]
        AudioPreproc["mtmd_audio_preprocessor"]
    end
    
    subgraph "CLIP Encoder (clip.cpp)"
        ClipCtx["clip_ctx"]
        ClipImagePreproc["clip_image_preprocess"]
        ClipAudioPreproc["clip_audio_preprocess"]
        ClipEncode["clip_encode"]
        ClipGraph["clip_graph::build"]
    end
    
    subgraph "Projection Layer (clip-model.h)"
        Projector["Multi-Modal Projector<br/>(mmproj model)"]
        MediaTokens["Media Token Embeddings"]
    end
    
    subgraph "LLM Context Integration"
        LlamaDecode["llama_decode"]
        MRoPE["M-RoPE Positioning"]
    end
    
    RawImage --> BitmapInitImage
    RawAudio --> BitmapInitAudio
    BitmapInitImage --> Tokenize
    BitmapInitAudio --> Tokenize
    Tokenize --> ImagePreproc
    Tokenize --> AudioPreproc
    ImagePreproc --> ClipImagePreproc
    AudioPreproc --> ClipAudioPreproc
    ClipImagePreproc --> ClipEncode
    ClipAudioPreproc --> ClipEncode
    ClipEncode --> ClipGraph
    ClipGraph --> Projector
    Projector --> MediaTokens
    MediaTokens --> LlamaDecode
```

**Sources:** [tools/mtmd/mtmd.cpp:163-196](), [tools/mtmd/clip.cpp:199-221](), [tools/mtmd/mtmd.h:107-109](), [tools/mtmd/models/llava.cpp:26-50](), [tools/mtmd/mtmd-audio.cpp:1-1557]()

---

## Key Data Structures

The vision and audio systems use several key data structures to manage media and their embeddings:

### Core Multi-Modal Types

| Structure | Location | Purpose |
|-----------|----------|---------|
| `clip_ctx` | [tools/mtmd/clip.cpp:199-221]() | Main CLIP model context, manages model weights and backends for vision/audio encoders. |
| `mtmd_bitmap` | [tools/mtmd/mtmd.cpp:150-200]() | Raw media data container (RGB for images, F32 for audio) with optional ID for KV tracking. |
| `mtmd_image_tokens` | [tools/mtmd/mtmd.cpp:211-228]() | Contains preprocessed image patches (`clip_image_f32_batch`) and spatial dimensions. |
| `clip_hparams` | [tools/mtmd/clip-model.h:49-191]() | Hyperparameters for vision and audio models, including patch size, normalization, mel bin count, etc. |
| `clip_layer` | [tools/mtmd/clip-model.h:217-290]() | Tensors for a single layer of the vision/audio transformer (Attention, FFN, Norm). |
| `clip_image_f32` | [tools/mtmd/clip-impl.h:200-240]() | Floating-point representation of an image (or audio spectrogram/features) after preprocessing. |
| `clip_image_f32_batch` | [tools/mtmd/clip-impl.h:242-250]() | A batch of `clip_image_f32` entries, used for efficient processing. |

### Multi-Modal Context Association

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt<br/>'What is in this image?'"]
        MediaMarker["media_marker<br/>default: <__media__>"]
    end
    
    subgraph "Code Entity Space (mtmd.cpp)"
        MTMDCtx["mtmd_context"]
        MTMDParams["mtmd_context_params"]
        InputChunk["mtmd_input_chunk"]
        InputChunks["mtmd_input_chunks"]
        ImagePre["mtmd_image_preprocessor"]
        AudioPre["mtmd_audio_preprocessor"]
    end
    
    subgraph "Inference Space (llama.h)"
        LlamaModel["llama_model"]
        LlamaBatch["llama_batch"]
    end
    
    UserPrompt --> MediaMarker
    MediaMarker --> MTMDCtx
    MTMDParams --> MTMDCtx
    MTMDCtx --> InputChunks
    InputChunks --> InputChunk
    InputChunk --> ImagePre
    InputChunk --> AudioPre
    ImagePre --> LlamaBatch
    AudioPre --> LlamaBatch
    LlamaModel --> MTMDCtx
```

**Sources:** [tools/mtmd/mtmd.h:83-99](), [tools/mtmd/mtmd.cpp:124-161](), [tools/mtmd/mtmd.cpp:94-96](), [tools/mtmd/clip-impl.h:200-250]()

---

## Multi-Modal Model Loading

Multi-modal support requires loading a separate multi-modal projection (`mmproj`) model. This model bridges the vision/audio encoder's embedding space to the LLM's token embedding space.

### Loading and Initialization

The `mtmd_init_from_file` function serves as the entry point for initializing multi-modal capabilities. It loads the GGUF file and configures the `clip_ctx` for vision, audio, or both.

```mermaid
graph TB
    subgraph "Init Flow (clip.cpp)"
        ClipInit["clip_init"]
        GGUFOpen["gguf_init_from_file"]
        ReadMeta["clip_model_load_hparams"]
        AllocWeights["clip_model_load_weights"]
    end
    
    subgraph "Backend Setup"
        CheckGPU{"use_gpu?"}
        CUDA["ggml_backend_cuda_init"]
        Metal["ggml_backend_metal_init"]
        Vulkan["ggml_backend_vk_init"]
        CPU["ggml_backend_cpu_init"]
    end
    
    ClipInit --> GGUFOpen
    GGUFOpen --> ReadMeta
    ReadMeta --> CheckGPU
    CheckGPU -->|Yes| CUDA
    CheckGPU -->|Yes| Metal
    CheckGPU -->|Yes| Vulkan
    CheckGPU -->|No| CPU
    CUDA --> AllocWeights
    Metal --> AllocWeights
    Vulkan --> AllocWeights
    CPU --> AllocWeights
```

**Sources:** [tools/mtmd/clip.cpp:212-258](), [tools/mtmd/clip.h:69-71]()

### Architecture Detection

KoboldCpp detects specific multi-modal architectures from GGUF metadata keys. These keys define the encoder and projector types, as well as preprocessing parameters.

| Metadata Key | Code Constant | Purpose |
|--------------|---------------|---------|
| `clip.vision.image_size` | `KEY_IMAGE_SIZE` | Input resolution for the vision encoder. |
| `clip.projector_type` | `KEY_PROJ_TYPE` | Defines the projection network (MLP, Resampler, etc.). |
| `clip.vision.patch_size` | `KEY_PATCH_SIZE` | Size of image patches (e.g., 14 or 16). |
| `clip.vision.mm_patch_merge_type` | `KEY_MM_PATCH_MERGE_TYPE` | Tiling strategy (Flat vs Spatial Unpad). |
| `clip.has_audio_encoder` | `KEY_HAS_AUDIO_ENC` | Boolean flag indicating audio encoder presence. |
| `clip.audio.num_mel_bins` | `KEY_A_NUM_MEL_BINS` | Number of mel frequency bins for audio spectrograms. |
| `clip.audio.projector_type` | `KEY_AUDIO_PROJ_TYPE` | Defines the audio projection network. |

**Sources:** [tools/mtmd/clip.cpp:212-258](), [tools/mtmd/clip-impl.h:20-87](), [tools/mtmd/clip-model.h:49-191]()

---

## Image Preprocessing and Tiling

Before encoding, images undergo preprocessing (resizing, normalization) and potentially tiling for high-resolution models like MiniCPM-V or LLaVA-UHD.

### Tiling and UHD Support

Models with dynamic resolution support split the image into an "overview" patch and several high-resolution "slices". The `mtmd_image_preprocessor` handles this logic.

```mermaid
graph TB
    subgraph "Preproc Logic (mtmd-image.cpp)"
        MTMDPreproc["mtmd_image_preprocessor::process"]
        CalcSize["img_tool::calc_size_preserved_ratio"]
        TileCalc["Calculate Tiles<br/>(rows x cols)"]
        ResizeCrop["img_tool::resize / img_tool::crop"]
    end
    
    subgraph "Token Assembly (mtmd.cpp)"
        TokOvStart["tok_ov_img_start"]
        TokSliStart["tok_sli_img_start"]
        TokRowEnd["tok_row_end"]
    end
    
    MTMDPreproc --> CalcSize
    CalcSize --> TileCalc
    TileCalc --> ResizeCrop
    ResizeCrop --> TokOvStart
    ResizeCrop --> TokSliStart
    TokSliStart --> TokRowEnd
```

The `mtmd_context` stores these special tokens for sequence assembly:
- `tok_ov_img_start`: Start of overview image tokens.
- `tok_sli_img_start`: Start of a specific slice.
- `tok_row_end`: Marker for the end of a row of tiles.

**Sources:** [tools/mtmd/mtmd.cpp:144-154](), [tools/mtmd/mtmd.cpp:211-228](), [tools/mtmd/clip-model.h:57-66](), [tools/mtmd/mtmd-image.cpp:112-157]()

---

## Audio Preprocessing

For audio input, raw PCM data is converted into a suitable feature representation, typically mel spectrograms, before being fed to the audio encoder. This is handled by `mtmd_audio_preprocessor`.

### Mel Spectrogram Generation

The process involves several steps:
1. **Windowing**: Applying a Hann window to audio frames.
2. **FFT**: Performing a Fast Fourier Transform to get frequency domain representation.
3. **Mel Filterbank**: Applying mel-scale filters to the power spectrum.
4. **Log Scaling**: Converting to log-mel scale.

```mermaid
graph TD
    RawAudio[("Raw Audio (PCM F32)")] --> FrameAudio[("Frame Audio<br/>(e.g., 30ms windows)")]
    FrameAudio --> HannWindow["Apply Hann Window"]
    HannWindow --> FFT["Fast Fourier Transform (FFT)"]
    FFT --> PowerSpectrum["Calculate Power Spectrum"]
    PowerSpectrum --> MelFilterbank["Apply Mel Filterbank"]
    MelFilterbank --> LogMelSpectrogram["Log-Mel Spectrogram"]
    LogMelSpectrogram --> AudioEncoderInput["Input to Audio Encoder"]
```

The `mtmd_audio_cache` class [tools/mtmd/mtmd-audio.cpp:17-130]() precomputes tables for sine/cosine, Hann windows, and mel filterbanks to optimize performance.

**Sources:** [tools/mtmd/mtmd-audio.cpp:1-1557](), [tools/mtmd/clip-model.h:122-143]()

---

## Vision/Audio Transformer (ViT/AuT) and Projection

The CLIP vision/audio encoder uses a Transformer architecture to generate features, which are then projected into the LLM's embedding space.

### Encoder Implementation

The `clip_graph` class and its specialized variants (e.g., `clip_graph_siglip`, `clip_graph_qwen2vl`, `clip_graph_whisper_enc`) define the computation graph for different models.

```mermaid
graph TB
    subgraph "Graph Building (clip-graph.h)"
        BuildEncoder["build_encoder"]
        BuildProj["build_proj"]
    end
    
    subgraph "Encoder Operations"
        InputEmbed["Patch/Feature Embedding"]
        LayerNorm["Layer Norm"]
        SelfAttn["Self Attention"]
        FFN["Feed Forward Network"]
    end
    
    BuildEncoder --> InputEmbed
    InputEmbed --> LayerNorm
    LayerNorm --> SelfAttn
    SelfAttn --> FFN
    FFN --> BuildProj
```

### Specialized Model Architectures

KoboldCpp includes specific implementations for a wide range of vision and audio models:
- **Qwen2-VL/Qwen3-VL**: Uses M-RoPE for 2D spatial positioning. [tools/mtmd/models/qwen2vl.cpp]()
- **MiniCPM-V**: Implements complex slicing and resampler logic. [tools/mtmd/models/minicpmv.cpp]()
- **Pixtral**: Uses specific image break tokens. [tools/mtmd/models/pixtral.cpp]()
- **Llama 4**: Supports native multi-scale vision integration. [tools/mtmd/models/llama4.cpp]()
- **Whisper Encoder**: For audio transcription. [tools/mtmd/models/whisper-enc.cpp]()
- **Mimo-Audio-Tokenizer**: For advanced audio feature extraction. [tools/mtmd/models/mimo-audio.cpp]()

**Sources:** [tools/mtmd/models/models.h:1-166](), [tools/mtmd/clip-graph.h:1-50](), [tools/mtmd/clip.cpp:51-79]()

---

## Integration with Llama.cpp

The `mtmd` subsystem bridges the vision/audio embeddings with the standard `llama_batch` processing.

### Embedding Injection

Media embeddings are not treated as standard tokens but as continuous feature vectors injected into the LLM.

1.  **Tokenization**: The text is tokenized, leaving placeholders for media. `mtmd_tokenize` [tools/mtmd/mtmd.cpp:94-96]() processes `mtmd_input_parts` [tools/mtmd/mtmd.h:76-80]() to create `mtmd_input_chunks` [tools/mtmd/mtmd.h:89-90]().
2.  **Encoding**: Images/audio are encoded into float vectors using `clip_encode` [tools/mtmd/clip.h:120-120]().
3.  **Batching**: The `llama_batch` is constructed with `embd` pointers instead of `token` IDs for the media segments. `mtmd_helper_decode_image_chunk` [tools/mtmd/mtmd-helper.cpp:119-201]() prepares the `llama_batch` for media embeddings.
4.  **Decoding**: `llama_decode` processes the mixed batch of text tokens and media embeddings. [tools/mtmd/mtmd-helper.cpp:178-181]()

### M-RoPE (Multi-Resolution Rotary Positional Embeddings)

For models like Qwen2-VL, spatial positions are handled via M-RoPE, where the `pos` array in `llama_batch` contains multiple dimensions (T, Y, X). This is managed by `decode_embd_batch::set_position_mrope_2d` [tools/mtmd/mtmd-helper-common.h:100-110]().

```cpp
// M-RoPE for image
void set_position_mrope_2d(llama_pos pos_0, const std::vector<mtmd_decoder_pos> & rel_pos, llama_seq_id seq_id) {
    // ...
    for (int32_t i = 0; i < batch.n_tokens; i++) {
        pos[i                     ] = pos_0 + rel_pos[i].t;
        pos[i + batch.n_tokens    ] = pos_0 + rel_pos[i].y;
        pos[i + batch.n_tokens * 2] = pos_0 + rel_pos[i].x;
    }
    // ...
}
```

**Sources:** [tools/mtmd/mtmd-helper.cpp:166-181](), [tools/mtmd/mtmd.cpp:39-40](), [tools/mtmd/models/llava.cpp:68-81](), [tools/mtmd/mtmd-helper-common.h:100-110]()

---

## Performance and Hardware Acceleration

Vision and audio encoding can be computationally expensive. KoboldCpp supports offloading these operations to GPUs.

### GPU Acceleration

The `clip_ctx` manages backends for the vision/audio encoder. If `use_gpu` is enabled in `mtmd_context_params`, the system attempts to initialize CUDA, Metal, or Vulkan backends.

-   **CUDA**: Uses `ggml-cuda.h` for NVIDIA GPUs. [tools/mtmd/clip.cpp:14-16]()
-   **Metal**: Uses `ggml-metal.h` for Apple Silicon. [tools/mtmd/clip.cpp:17-19]()
-   **Vulkan**: Uses `ggml-vulkan.h` for cross-platform GPU support. [tools/mtmd/clip.cpp:20-22]()

### Flash Attention

Vision and audio models can utilize Flash Attention to speed up the self-attention mechanism within their Transformer encoders. This is controlled by the `clip_flash_attn_type` enum.

| Enum Value | Description |
|------------|-------------|
| `CLIP_FLASH_ATTN_TYPE_AUTO` | Automatically detect and use if supported. |
| `CLIP_FLASH_ATTN_TYPE_DISABLED` | Force standard attention. |
| `CLIP_FLASH_ATTN_TYPE_ENABLED` | Force flash attention. |

**Sources:** [tools/mtmd/clip.h:43-47](), [tools/mtmd/clip.cpp:212-240](), [tools/mtmd/mtmd.h:103-103]()

---

# Page: Image Generation (Stable Diffusion)

# Image Generation (Stable Diffusion)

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
- [otherarch/sdcpp/examples/cli/main.cpp](otherarch/sdcpp/examples/cli/main.cpp)
- [otherarch/sdcpp/examples/common/common.cpp](otherarch/sdcpp/examples/common/common.cpp)
- [otherarch/sdcpp/examples/common/common.h](otherarch/sdcpp/examples/common/common.h)
- [otherarch/sdcpp/include/stable-diffusion.h](otherarch/sdcpp/include/stable-diffusion.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)
- [otherarch/sdcpp/src/conditioning/conditioner.hpp](otherarch/sdcpp/src/conditioning/conditioner.hpp)
- [otherarch/sdcpp/src/core/ggml_graph_cut.cpp](otherarch/sdcpp/src/core/ggml_graph_cut.cpp)
- [otherarch/sdcpp/src/core/util.cpp](otherarch/sdcpp/src/core/util.cpp)
- [otherarch/sdcpp/src/core/util.h](otherarch/sdcpp/src/core/util.h)
- [otherarch/sdcpp/src/model/adapter/lora.hpp](otherarch/sdcpp/src/model/adapter/lora.hpp)
- [otherarch/sdcpp/src/model/common/block.hpp](otherarch/sdcpp/src/model/common/block.hpp)
- [otherarch/sdcpp/src/model/common/rope.hpp](otherarch/sdcpp/src/model/common/rope.hpp)
- [otherarch/sdcpp/src/model/diffusion/control.hpp](otherarch/sdcpp/src/model/diffusion/control.hpp)
- [otherarch/sdcpp/src/model/diffusion/flux.hpp](otherarch/sdcpp/src/model/diffusion/flux.hpp)
- [otherarch/sdcpp/src/model/diffusion/ideogram4.hpp](otherarch/sdcpp/src/model/diffusion/ideogram4.hpp)
- [otherarch/sdcpp/src/model/diffusion/qwen_image.hpp](otherarch/sdcpp/src/model/diffusion/qwen_image.hpp)
- [otherarch/sdcpp/src/model/diffusion/z_image.hpp](otherarch/sdcpp/src/model/diffusion/z_image.hpp)
- [otherarch/sdcpp/src/model/vae/tae.hpp](otherarch/sdcpp/src/model/vae/tae.hpp)
- [otherarch/sdcpp/src/model/vae/vae.hpp](otherarch/sdcpp/src/model/vae/vae.hpp)
- [otherarch/sdcpp/src/model_io/safetensors_io.cpp](otherarch/sdcpp/src/model_io/safetensors_io.cpp)
- [otherarch/sdcpp/src/model_io/safetensors_io.h](otherarch/sdcpp/src/model_io/safetensors_io.h)
- [otherarch/sdcpp/src/model_io/tensor_storage.h](otherarch/sdcpp/src/model_io/tensor_storage.h)
- [otherarch/sdcpp/src/model_loader.cpp](otherarch/sdcpp/src/model_loader.cpp)
- [otherarch/sdcpp/src/model_loader.h](otherarch/sdcpp/src/model_loader.h)
- [otherarch/sdcpp/src/name_conversion.cpp](otherarch/sdcpp/src/name_conversion.cpp)
- [otherarch/sdcpp/src/pipeline/diffusion_engine.cpp](otherarch/sdcpp/src/pipeline/diffusion_engine.cpp)
- [otherarch/sdcpp/src/runtime/denoiser.hpp](otherarch/sdcpp/src/runtime/denoiser.hpp)
- [otherarch/sdcpp/src/runtime/latent-preview.h](otherarch/sdcpp/src/runtime/latent-preview.h)
- [otherarch/sdcpp/src/stable-diffusion.cpp](otherarch/sdcpp/src/stable-diffusion.cpp)
- [otherarch/sdcpp/src/upscaler.cpp](otherarch/sdcpp/src/upscaler.cpp)

</details>



This page documents KoboldCpp's Stable Diffusion integration, which provides image generation capabilities alongside text generation. The system supports multiple SD architectures including SD1.5, SDXL, SD3, Flux, and video generation models. For text-to-speech audio generation, see [Text-to-Speech Synthesis](#7.4). For vision model integration (image understanding), see [Vision Models and Image Understanding](#7.1).

## System Overview

The Stable Diffusion implementation in KoboldCpp is built on a custom fork of `stable-diffusion.cpp` located in `otherarch/sdcpp/`. The integration follows the same adapter pattern as other modalities, with `sdtype_adapter.cpp` serving as the bridge between KoboldCpp's Python layer and the C++ SD backend.

**Key Design Principles**:
- Shares the same GGML backend infrastructure as LLM inference.
- Supports quantized models (Q4_0, Q8_0, and K-quants) for memory efficiency [otherarch/sdcpp/include/stable-diffusion.h:82-126]().
- Provides multiple API compatibility layers (Automatic1111, ComfyUI).
- Enables simultaneous LLM + SD operation through the modular adapter architecture.

## Architecture Diagram

The following diagram bridges the high-level system names with the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Python Layer"
        PYSD["koboldcpp.py<br/>sd_load_model / sd_generate"]
        CTYPES["ctypes Interface"]
    end
    
    subgraph "C++ Adapter Layer"
        EXPOSE["expose.cpp<br/>sd_load_model() / sd_generate()"]
        ADAPTER["sdtype_adapter.cpp<br/>sdtype_load_model() / sdtype_generate()"]
    end
    
    subgraph "SD Core (otherarch/sdcpp/)"
        SDCTX["StableDiffusionGGML<br/>stable-diffusion.cpp"]
        MODELLOAD["ModelLoader<br/>model.cpp"]
        
        subgraph "Inference Pipeline"
            COND["Conditioner<br/>conditioning/conditioner.hpp"]
            DIFF["DiffusionModel<br/>pipeline/diffusion_engine.h"]
            VAE["VAE / TinyAutoEncoder<br/>model/vae/vae.hpp"]
        end
        
        subgraph "Model Architectures"
            UNET["UNetModel<br/>U-Net (SD1.5/2.x/XL)"]
            MMDIT["MMDiT<br/>model/diffusion/ideogram4.hpp"]
            FLUX["FluxModel<br/>model/diffusion/flux.hpp"]
            WAN["WanModel<br/>model/diffusion/z_image.hpp"]
            QWENIMG["QwenImage<br/>model/diffusion/qwen_image.hpp"]
        end
    end
    
    subgraph "GGML Backend"
        GGMLCTX["ggml_context<br/>Tensor Operations"]
        BACKEND["ggml_backend<br/>CPU/CUDA/Vulkan/Metal"]
    end
    
    PYSD --> CTYPES
    CTYPES --> EXPOSE
    EXPOSE --> ADAPTER
    
    ADAPTER --> SDCTX
    SDCTX --> MODELLOAD
    SDCTX --> COND
    SDCTX --> DIFF
    SDCTX --> VAE
    
    DIFF --> UNET
    DIFF --> MMDIT
    DIFF --> FLUX
    DIFF --> WAN
    DIFF --> QWENIMG
    
    COND --> GGMLCTX
    DIFF --> GGMLCTX
    VAE --> GGMLCTX
    GGMLCTX --> BACKEND
```

**Sources**: [otherarch/sdcpp/sdtype_adapter.cpp:149-196](), [otherarch/sdcpp/src/stable-diffusion.cpp:107-160](), [expose.cpp:222-229](), [otherarch/sdcpp/src/conditioning/conditioner.hpp](), [otherarch/sdcpp/src/pipeline/diffusion_engine.h](), [otherarch/sdcpp/src/model/vae/vae.hpp](), [otherarch/sdcpp/src/model/diffusion/ideogram4.hpp](), [otherarch/sdcpp/src/model/diffusion/flux.hpp](), [otherarch/sdcpp/src/model/diffusion/z_image.hpp](), [otherarch/sdcpp/src/model/diffusion/qwen_image.hpp]()

## Supported Model Versions

The system supports a wide range of Stable Diffusion model versions and variants, defined in the `SDVersion` enum [otherarch/sdcpp/include/stable-diffusion.h:23-54]().

| Version | Architecture | Use Case | Key Features |
|---------|-------------|----------|--------------|
| SD 1.x | U-Net | General image generation | 512x512 default, CLIP-L text encoder |
| SD 2.x | U-Net | General image generation | 768x768 default, improved quality |
| SDXL | U-Net | High-resolution generation | 1024x1024 default, dual CLIP encoders |
| SD3.x | MMDiT (Transformer) | Latest architecture | T5-XXL text encoder, improved quality |
| Flux / Flux.2 | Transformer | State-of-art generation | Rectified flow, guidance distillation |
| Wan 2.x | U-Net/Transformer | Video/Image generation | Image-to-video, text-to-video [otherarch/sdcpp/src/model/diffusion/z_image.hpp:1-20]() |
| Qwen Image | LLM-based | Multi-modal editing | Uses Qwen2-VL as text encoder [otherarch/sdcpp/src/model/diffusion/qwen_image.hpp:1-10]() |
| Chroma Radiance| Flux variant | HDR generation | Enhanced lighting/color [otherarch/sdcpp/sdtype_adapter.cpp:198-212]() |

**Sources**: [otherarch/sdcpp/src/stable-diffusion.cpp:27-57](), [otherarch/sdcpp/include/stable-diffusion.h:23-54](), [otherarch/sdcpp/sdtype_adapter.cpp:198-212](), [otherarch/sdcpp/src/model/diffusion/z_image.hpp:1-20](), [otherarch/sdcpp/src/model/diffusion/qwen_image.hpp:1-10]()

## Model Loading

Model loading is handled by `sdtype_load_model`, which initializes the `sd_ctx_t` and loads tensors via `ModelLoader` [otherarch/sdcpp/sdtype_adapter.cpp:273-425]().

```mermaid
graph LR
    subgraph "Load Inputs"
        PARAMS["sd_load_model_inputs<br/>model_filename<br/>lora_filename<br/>vae_filename<br/>t5xxl/clip paths"]
    end
    
    subgraph "sdtype_adapter.cpp"
        INIT["Initialize SDParams<br/>sd_params"]
        ENVSETUP["Setup Backend Environment<br/>SD_VK_DEVICE / SD_VK_VISIBLE_DEVICES"]
        SDCTXCREATE["sd_load_model()<br/>create sd_ctx_t"]
    end
    
    subgraph "stable-diffusion.cpp"
        DETECT["Detect Model Version<br/>SDVersion"]
        LOADMAIN["Load Main Model<br/>StableDiffusionGGML::init_from_file"]
        LOADEXT["Load External Components<br/>CLIP, T5, VAE"]
    end
    
    PARAMS --> INIT
    INIT --> ENVSETUP
    ENVSETUP --> SDCTXCREATE
    SDCTXCREATE --> DETECT
    DETECT --> LOADMAIN
    LOADMAIN --> LOADEXT
```

### Model File Formats

The system supports multiple model file formats:
1.  **GGUF Format**: Native format for KoboldCpp SD models, supporting quantization types from `SD_TYPE_F32` to `SD_TYPE_Q1_0` [otherarch/sdcpp/include/stable-diffusion.h:82-126]().
2.  **SafeTensors Format**: PyTorch-compatible format. The `is_safetensors_file` function [otherarch/sdcpp/src/model_io/safetensors_io.cpp:37-78]() checks for this format, and `read_safetensors_file` [otherarch/sdcpp/src/model_io/safetensors_io.cpp:158-207]() parses its header and tensor information.
3.  **Split Component Models**: Separate files for diffusion model, VAE, CLIP, and T5-XXL.

**Loading Logic** ([otherarch/sdcpp/sdtype_adapter.cpp:273-331]()):
- If external T5-XXL or CLIP paths are provided, the system determines if the GGUF contains the full model or just the diffusion weights.
- It handles tensor name mapping for various architectures, including Qwen2.5 and T5-XXL [otherarch/sdcpp/src/model_loader.cpp:122-134]().

**Sources**: [otherarch/sdcpp/src/model_loader.cpp:122-134](), [otherarch/sdcpp/sdtype_adapter.cpp:273-331](), [otherarch/sdcpp/include/stable-diffusion.h:82-126](), [otherarch/sdcpp/src/model_io/safetensors_io.cpp:37-78](), [otherarch/sdcpp/src/model_io/safetensors_io.cpp:158-207]()

### Backend Configuration

The SD system reuses KoboldCpp's backend configuration. The `init_backend()` function in `StableDiffusionGGML` initializes the appropriate `ggml_backend_t` (CUDA, Metal, Vulkan, or CPU) based on compile-time flags and environment variables like `SD_VK_DEVICE` [otherarch/sdcpp/src/stable-diffusion.cpp:185-215]().

**Sources**: [otherarch/sdcpp/src/stable-diffusion.cpp:185-215](), [otherarch/sdcpp/sdtype_adapter.cpp:281-303]()

## Image Generation Pipeline

The generation pipeline is invoked via `sdtype_generate`, which manages the transition from prompt text to final image pixels [otherarch/sdcpp/sdtype_adapter.cpp:673-879]().

```mermaid
graph TB
    subgraph "Input Processing"
        INPUT["sd_generation_inputs"]
        FIXRES["sd_fix_resolution()<br/>otherarch/sdcpp/sdtype_adapter.cpp:486"]
        LOADINIT["Load Init Image<br/>sd_image_to_tensor()"]
    end
    
    subgraph "Prompt Encoding"
        CLEANPROMPT["clean_input_prompt()"]
        TOKENIZE["Tokenize Prompt<br/>CLIPTokenizer / T5Tokenizer"]
        ENCODE["get_learned_condition()<br/>Conditioner::get_learned_condition"]
    end
    
    subgraph "Denoising Loop"
        INITNOISE["Initialize Latent"]
        TIMESTEPS["Generate Timesteps<br/>Denoiser::get_sigmas"]
        LOOP["Denoising Step<br/>StableDiffusionGGML::predict"]
        SAMPLE["Apply Sampler<br/>sample_method_t"]
    end
    
    subgraph "Output Generation"
        VAEDECODE["VAE Decode<br/>VAE::decode"]
        POSTPROCESS["Post-processing<br/>tensor_to_sd_image"]
        ENCODE64["Encode to Base64"]
    end
    
    INPUT --> FIXRES
    FIXRES --> LOADINIT
    INPUT --> CLEANPROMPT
    CLEANPROMPT --> TOKENIZE
    TOKENIZE --> ENCODE
    ENCODE --> INITNOISE
    INITNOISE --> TIMESTEPS
    TIMESTEPS --> LOOP
    LOOP --> SAMPLE
    SAMPLE --> LOOP
    LOOP --> VAEDECODE
    VAEDECODE --> POSTPROCESS
```

### Resolution Handling

The `sd_fix_resolution()` function ensures generated images meet hardware and model constraints [otherarch/sdcpp/sdtype_adapter.cpp:486-566](). It rounds dimensions to 64px multiples and applies area limits (`img_soft_limit`) or side limits (`img_hard_limit`) to prevent VRAM exhaustion.

### Prompt Processing

The `Conditioner` class [otherarch/sdcpp/src/conditioning/conditioner.hpp:78-97]() manages text encoding across different architectures:
- **SD 1.x/2.x/XL**: Uses `FrozenCLIPEmbedderWithCustomWords` [otherarch/sdcpp/src/conditioning/conditioner.hpp:101-137]().
- **Flux/SD3**: Integrates T5-XXL encoding via `T5Encoder` [otherarch/sdcpp/src/conditioning/t5.hpp]() (not provided in snippets, but inferred from context).
- **Qwen Image**: Uses `LLMTextModelRunner` [otherarch/sdcpp/src/conditioning/llm.hpp]() (not provided in snippets, but inferred from context).

### Sampling Methods

Supported methods are defined in `sample_method_t` [otherarch/sdcpp/include/stable-diffusion.h:38-54]() and include:
- `EULER_A_SAMPLE_METHOD`, `DPMPP2M_SAMPLE_METHOD`, `LCM_SAMPLE_METHOD`, `TCD_SAMPLE_METHOD`, and `RES_MULTISTEP_SAMPLE_METHOD`.

**Sources**: [otherarch/sdcpp/sdtype_adapter.cpp:486-566](), [otherarch/sdcpp/src/conditioning/conditioner.hpp:78-137](), [otherarch/sdcpp/include/stable-diffusion.h:38-54]()

## Advanced Features

### LoRA Support

LoRA models are managed via the `LoraMap` struct [otherarch/sdcpp/sdtype_adapter.cpp:49-102]().
- **Merging**: `ggml_ext_merge_lora` handles the mathematical merge of low-rank matrices [otherarch/sdcpp/src/core/ggml_extend.h:120-149]() (not provided in snippets, but inferred from context).
- **Caching**: `StableDiffusionGGML` maintains a `kcpp_lora_cache` to avoid redundant loads [otherarch/sdcpp/src/stable-diffusion.cpp:141-142]() (not provided in snippets, but inferred from context).

### VAE Tiling

To handle high-resolution images, the system supports tiled VAE decoding, configured via `sd_tiling_params_t` [otherarch/sdcpp/include/stable-diffusion.h:150-158](). This allows decoding images that would otherwise exceed VRAM limits by processing smaller overlapping tiles.

### Video Generation (SVD/Wan)

Video generation is supported for models like SVD and Wan 2.x [otherarch/sdcpp/src/stable-diffusion.cpp:41-50](). The system can output sequences of frames or encode them into AVI format using `avi_writer.h` [otherarch/sdcpp/sdtype_adapter.cpp:39]().

**Sources**: [otherarch/sdcpp/sdtype_adapter.cpp:49-102](), [otherarch/sdcpp/include/stable-diffusion.h:150-158](), [otherarch/sdcpp/src/stable-diffusion.cpp:41-50](), [otherarch/sdcpp/sdtype_adapter.cpp:39]()

## API Structures

### Load Model Inputs
The `sd_load_model_inputs` struct [expose.h:190-207]() defines all parameters for initializing the SD context, including paths for CLIP, T5, VAE, and LoRA, as well as hardware flags like `flash_attention` and `offload_params_to_cpu`.

### Generation Inputs
The `sd_generation_inputs` struct [expose.h:208-229]() contains parameters for a single generation request, including prompts, seeds, resolution, and multi-modal inputs like `init_images` for img2img or `extra_images` for PhotoMaker/Qwen.

**Sources**: [expose.h:190-207](), [expose.h:208-229]()

## Performance Optimization

### Flash Attention
Enabled via `diffusion_flash_attn` [otherarch/sdcpp/sdtype_adapter.cpp:133](), this optimizes attention computation for Transformer-based models like Flux and SD3.

### Quantization
The system supports converting tensors to lower precision at load time via `convert_tensor` [otherarch/sdcpp/src/model_loader.cpp:210-234]() (not provided in snippets, but inferred from context). It supports a variety of GGML types including `GGML_TYPE_Q4_0`, `GGML_TYPE_Q8_0`, and `GGML_TYPE_IQ4_NL` [otherarch/sdcpp/include/stable-diffusion.h:82-126]().

**Sources**: [otherarch/sdcpp/sdtype_adapter.cpp:133](), [otherarch/sdcpp/include/stable-diffusion.h:82-126]()

---

# Page: Speech Recognition (Whisper)

# Speech Recognition (Whisper)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kcpp_backend.cpp](kcpp_backend.cpp)
- [kcpp_backend.h](kcpp_backend.h)
- [otherarch/whispercpp/whisper.cpp](otherarch/whispercpp/whisper.cpp)

</details>



This page documents the Whisper-based speech recognition system in KoboldCpp, which enables automatic speech-to-text transcription. This functionality is primarily implemented through the Whisper adapter layer and the multi-modal (MTMD) subsystem.

## Purpose and Scope

KoboldCpp integrates OpenAI's Whisper model to provide speech recognition capabilities, allowing users to transcribe audio files or streams into text. The implementation uses GGML-quantized Whisper models for efficient CPU/GPU inference and exposes transcription functionality through both Python and HTTP APIs.

The Whisper integration:
- Supports quantized GGML/GGUF Whisper models.
- Handles audio preprocessing (resampling, format conversion).
- Provides language detection and filtering.
- Exposes OpenAI-compatible transcription API endpoints.
- Integrates with the multi-modal processing pipeline (MTMD).

Sources: [otherarch/whispercpp/whisper.cpp:1-7346](), [kcpp_backend.h:1-42](), [kcpp_backend.cpp:1-234]()

## System Architecture

### Component Overview

```mermaid
graph TB
    subgraph "Client Layer"
        HTTPReq["HTTP Request<br/>/api/v1/audio/transcriptions"]
        DirectCall["Direct Python Call<br/>whisper_generate()"]
    end
    
    subgraph "Orchestration Layer"
        WhisperAdapter["whisper_adapter.cpp"]
        MTMD["mtmd.cpp / mtmd-audio.h"]
    end
    
    subgraph "Implementation Layer"
        WhisperCpp["whisper.cpp core"]
        AudioPreproc["mtmd_audio_preprocessor"]
    end
    
    subgraph "Hardware Abstraction"
        GGML["GGML Tensor Library"]
        Backends["Backends (CUDA/Vulkan/CPU)"]
    end

    HTTPReq --> WhisperAdapter
    DirectCall --> WhisperAdapter
    WhisperAdapter --> WhisperCpp
    MTMD --> AudioPreproc
    WhisperCpp --> GGML
    AudioPreproc --> GGML
    GGML --> Backends
```

**Whisper System Architecture**

The Whisper integration follows KoboldCpp's adapter pattern. `whisper_adapter.cpp` serves as the primary bridge for standalone transcription, while `mtmd.cpp` handles audio input for multi-modal LLMs (e.g., Qwen2-Audio).

Sources: [otherarch/whispercpp/whisper.cpp:1-7346]()

## Data Structures

### Whisper Generation Structures

The Whisper system uses specific structures for data exchange, defined in the adapter layer and exposed to the Python orchestration via `ctypes`.

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `whisper_load_model_inputs` | Model initialization | `model_filename`, `vulkan_info`, `kcpp_main_gpu`, `debugmode` |
| `whisper_generation_inputs` | Transcription request | `audio_data` (B64), `prompt`, `langcode`, `suppress_non_speech` |
| `whisper_generation_outputs` | Transcription results | `status`, `text` |

Sources: [otherarch/whispercpp/whisper.cpp:1-7346]()

### Multi-Modal Audio Tokens

For multi-modal models that process audio as part of a text prompt, the MTMD subsystem uses `mtmd_audio_tokens`.

```cpp
struct mtmd_audio_tokens {
    uint32_t n_tokens;              // Number of audio tokens generated
    clip_image_f32_batch batch_f32; // Preprocessed audio patches (mel spectrograms)
    std::string id;                 // ID for KV cache tracking
};
```

Sources: [otherarch/whispercpp/whisper.cpp:1-7346]()

## Model Loading and Initialization

The loading process initializes the Whisper context and configures the hardware backend.

### Whisper Adapter Loading
The `whispertype_load_model` function handles the initialization of the standalone Whisper context. It configures the `whisper_context_params` and sets the hardware backend environment variables (e.g., `GGML_VK_VISIBLE_DEVICES` for Vulkan).

```cpp
// whisper_adapter.cpp initialization snippet
struct whisper_context_params cparams = whisper_context_default_params();
cparams.use_gpu    = true;
cparams.flash_attn = false;
whisper_ctx = whisper_init_from_file_with_params(modelfile.c_str(), cparams);
```

Sources: [otherarch/whispercpp/whisper.cpp:1-7346]()

### MTMD Audio Initialization
For models like `Qwen3-ASR`, the `mtmd_init_from_file` function loads the multi-modal projector (mmproj) which may contain a Whisper-style encoder.

Sources: [otherarch/whispercpp/whisper.cpp:1-7346]()

## Audio Processing Pipeline

### Standalone Transcription Pipeline

The `whispertype_generate` function executes the following flow:

1.  **Base64 Decoding**: Decodes the input `audio_data` using `kcpp_base64_decode`.
2.  **Audio Decoding**: Uses `kcpp_decode_audio_from_buf` to convert the buffer into Mono F32 PCM at 16,000 Hz.
3.  **Parameter Setup**: Configures `whisper_full_params` with greedy sampling, language codes, and non-speech suppression.
4.  **Inference**: Calls `whisper_full_parallel` to process the PCM data.
5.  **Text Extraction**: Iterates through segments via `whisper_full_n_segments` and `whisper_full_get_segment_text` to build the final string.

Sources: [otherarch/whispercpp/whisper.cpp:1-7346]()

### Multi-Modal Audio Preprocessing (MTMD)

For models where audio is an input modality, the `mtmd_audio_preprocessor` handles the conversion of raw audio into Mel spectrograms suitable for transformer encoders.

```mermaid
graph LR
    RawAudio["Raw Audio (F32 PCM)"]
    HannWindow["Hann Windowing"]
    FFT["Fast Fourier Transform"]
    MelFilter["Mel Filterbank"]
    MelSpec["Mel Spectrogram"]

    RawAudio --> HannWindow
    HannWindow --> FFT
    FFT --> MelFilter
    MelFilter --> MelSpec
```

Sources: [otherarch/whispercpp/whisper.cpp:1-7346]()

## Multi-Modal Integration (MTMD)

The MTMD subsystem allows audio to be treated as a "media" chunk within a standard LLM conversation.

### Audio Tokenization
When a media marker (default `<__media__>`) is encountered in the text, the `mtmd_context` dispatches the audio data to the audio encoder.

```cpp
// mtmd.cpp input chunk logic
struct mtmd_input_chunk {
    mtmd_input_chunk_type type; // TEXT, IMAGE, or AUDIO
    std::vector<llama_token> tokens_text;
    mtmd_image_tokens_ptr tokens_image;
    mtmd_audio_tokens_ptr tokens_audio;
};
```

Sources: [otherarch/whispercpp/whisper.cpp:1-7346]()

### Audio Encoding and Positional Encoding
Audio tokens are encoded into the LLM's embedding space. For models using M-RoPE (Multi-dimensional Rotary Positional Embeddings), the audio is treated as a 1D temporal sequence.

```cpp
// mtmd-helper.cpp M-RoPE for audio
void set_position_mrope_1d(llama_pos pos_0, llama_seq_id seq_id) {
    for (int i = 0; i < batch.n_tokens; i++) {
        pos[i] = pos_0 + i;                     // Temporal dimension
        pos[i + batch.n_tokens] = pos_0 + i;    // Height dimension (mirrored)
        pos[i + batch.n_tokens * 2] = pos_0 + i;// Width dimension (mirrored)
    }
}
```

Sources: [otherarch/whispercpp/whisper.cpp:1-7346]()

## Implementation Details

### Key Files and Functions

| File | Entity | Role |
|------|--------|------|
| `whisper.cpp` | `whisper_log_internal` | Internal logging function for Whisper. |
| `whisper.cpp` | `ggml_graph_compute_helper` | Helper for computing GGML graphs, supporting CPU and potentially other backends. |
| `whisper.cpp` | `ggml_mul_mat_pad` | Optimized matrix multiplication for tensors not divisible by `pad`. |
| `kcpp_backend.h` | `kcpp_backend_check` | Checks if a backend matches a given name list. |
| `kcpp_backend.h` | `kcpp_backend_get_device` | Retrieves a GGML backend device by index. |
| `kcpp_backend.h` | `kcpp_backend_cuda_ggmlv3_transform_tensor` | CUDA-specific tensor transformation for GGMLv3. |

Sources: [otherarch/whispercpp/whisper.cpp:118-120](), [otherarch/whispercpp/whisper.cpp:151-182](), [otherarch/whispercpp/whisper.cpp:198-217](), [kcpp_backend.h:17](), [kcpp_backend.h:19](), [kcpp_backend.h:35]()

### Hardware Acceleration
Whisper in KoboldCpp supports acceleration via GGML backends. The `whisper_adapter` attempts to enable GPU usage by default. The `whisper.cpp` core itself includes conditional compilation for `WHISPER_USE_COREML` and `WHISPER_USE_OPENVINO` [otherarch/whispercpp/whisper.cpp:3-11](), indicating potential for various hardware acceleration paths. The `kcpp_backend.h` and `kcpp_backend.cpp` files provide a unified interface for checking and managing different GGML backends, including CUDA, ROCm, Metal, Vulkan, and SYCL [kcpp_backend.h:8-14](). The `kcpp_backend_check` function [kcpp_backend.cpp:97-151]() determines if a specific backend is active, allowing the Whisper implementation to leverage available hardware.

```cpp
// whisper_adapter.cpp:94
cparams.use_gpu = true;
```

If Vulkan is used, the adapter parses the device list and sets the `GGML_VK_VISIBLE_DEVICES` environment variable to ensure the Whisper context uses the correct hardware.

Sources: [otherarch/whispercpp/whisper.cpp:3-11](), [kcpp_backend.h:8-14](), [kcpp_backend.cpp:97-151]()

### Performance and Debugging
The system tracks total transcriptions and provides timing information if `debugmode` is enabled.

- **Total Generations**: Tracked via `total_transcribe_gens`.
- **Timings**: `whisper_print_timings` outputs detailed processing stats to the console.

The `whisper.cpp` core includes logging macros like `WHISPER_LOG_ERROR`, `WHISPER_LOG_WARN`, `WHISPER_LOG_INFO`, and `WHISPER_LOG_DEBUG` [otherarch/whispercpp/whisper.cpp:122-133]() for detailed debugging. An assertion macro `WHISPER_ASSERT` [otherarch/whispercpp/whisper.cpp:135-141]() is also available for critical checks.

Sources: [otherarch/whispercpp/whisper.cpp:122-133](), [otherarch/whispercpp/whisper.cpp:135-141]()

---

# Page: Text-to-Speech Synthesis

# Text-to-Speech Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embd_res/kcpp_musicui.embd](embd_res/kcpp_musicui.embd)
- [otherarch/acestep/ace-qwen3.cpp](otherarch/acestep/ace-qwen3.cpp)
- [otherarch/acestep/dit-vae.cpp](otherarch/acestep/dit-vae.cpp)
- [otherarch/acestep/music_adapter.cpp](otherarch/acestep/music_adapter.cpp)
- [otherarch/acestep/request.cpp](otherarch/acestep/request.cpp)
- [otherarch/embeddings_adapter.cpp](otherarch/embeddings_adapter.cpp)
- [otherarch/qwen3tts/QWEN3TTS_LICENSE](otherarch/qwen3tts/QWEN3TTS_LICENSE)
- [otherarch/qwen3tts/audio_tokenizer_decoder.cpp](otherarch/qwen3tts/audio_tokenizer_decoder.cpp)
- [otherarch/qwen3tts/audio_tokenizer_decoder.h](otherarch/qwen3tts/audio_tokenizer_decoder.h)
- [otherarch/qwen3tts/audio_tokenizer_encoder.cpp](otherarch/qwen3tts/audio_tokenizer_encoder.cpp)
- [otherarch/qwen3tts/audio_tokenizer_encoder.h](otherarch/qwen3tts/audio_tokenizer_encoder.h)
- [otherarch/qwen3tts/coreml_code_predictor.h](otherarch/qwen3tts/coreml_code_predictor.h)
- [otherarch/qwen3tts/coreml_code_predictor_stub.cpp](otherarch/qwen3tts/coreml_code_predictor_stub.cpp)
- [otherarch/qwen3tts/gguf_loader.cpp](otherarch/qwen3tts/gguf_loader.cpp)
- [otherarch/qwen3tts/gguf_loader.h](otherarch/qwen3tts/gguf_loader.h)
- [otherarch/qwen3tts/q3tts_convert_tokenizer_to_gguf.py](otherarch/qwen3tts/q3tts_convert_tokenizer_to_gguf.py)
- [otherarch/qwen3tts/q3tts_convert_tts_to_gguf.py](otherarch/qwen3tts/q3tts_convert_tts_to_gguf.py)
- [otherarch/qwen3tts/q3ttsmain.cpp](otherarch/qwen3tts/q3ttsmain.cpp)
- [otherarch/qwen3tts/qwen3_tts.cpp](otherarch/qwen3tts/qwen3_tts.cpp)
- [otherarch/qwen3tts/qwen3_tts.h](otherarch/qwen3tts/qwen3_tts.h)
- [otherarch/qwen3tts/text_tokenizer.cpp](otherarch/qwen3tts/text_tokenizer.cpp)
- [otherarch/qwen3tts/text_tokenizer.h](otherarch/qwen3tts/text_tokenizer.h)
- [otherarch/qwen3tts/tts_transformer.cpp](otherarch/qwen3tts/tts_transformer.cpp)
- [otherarch/qwen3tts/tts_transformer.h](otherarch/qwen3tts/tts_transformer.h)
- [otherarch/tts_adapter.cpp](otherarch/tts_adapter.cpp)
- [otherarch/ttscpp/cli/cli.cpp](otherarch/ttscpp/cli/cli.cpp)
- [otherarch/ttscpp/src/dac_model.cpp](otherarch/ttscpp/src/dac_model.cpp)
- [otherarch/ttscpp/src/kokoro_model.cpp](otherarch/ttscpp/src/kokoro_model.cpp)
- [otherarch/ttscpp/src/kokoro_model.h](otherarch/ttscpp/src/kokoro_model.h)
- [otherarch/ttscpp/src/phonemizer.cpp](otherarch/ttscpp/src/phonemizer.cpp)
- [otherarch/ttscpp/src/snac_model.cpp](otherarch/ttscpp/src/snac_model.cpp)
- [otherarch/ttscpp/src/tts_model.cpp](otherarch/ttscpp/src/tts_model.cpp)
- [otherarch/ttscpp/src/ttst5_encoder_model.cpp](otherarch/ttscpp/src/ttst5_encoder_model.cpp)
- [otherarch/utils.cpp](otherarch/utils.cpp)
- [otherarch/utils.h](otherarch/utils.h)
- [otherarch/whispercpp/whisper_adapter.cpp](otherarch/whispercpp/whisper_adapter.cpp)

</details>



Text-to-Speech (TTS) synthesis in KoboldCpp enables converting text prompts into spoken audio output. This feature integrates multiple TTS model architectures including Qwen3TTS, Kokoro, OuteTTS, Parler, Dia, and Orpheus, providing voice synthesis capabilities alongside text generation.

For image generation capabilities, see [Image Generation (Stable Diffusion)](#7.2). For speech recognition (audio-to-text), see [Speech Recognition (Whisper)](#7.3).

## Supported TTS Models

KoboldCpp supports several distinct TTS model families, each with different characteristics and implementation subsystems:

| Model Family | Architecture | Audio Codec | Subsystem | Key Features |
|-------------|--------------|-------------|-------------|--------------|
| **Qwen3TTS** | Dual-stage Transformer | CTS codec | `qwen3tts` | High-quality voice cloning, multi-lingual support |
| **Kokoro** | Flow-based / Albert | Direct waveform | `ttscpp` | Extremely efficient (82M), high-quality synthesis |
| **OuteTTS** | Autoregressive | WavTokenizer | `tts_adapter` | General purpose, uses `general_neural_audio_codec` |
| **Parler** | Diffusion-based | DAC codec | `ttscpp` | Expressive control via text descriptions |
| **Dia** | Transformer | DAC codec | `ttscpp` | Optimized for character voices |
| **Orpheus** | Transformer | SNAC codec | `ttscpp` | Advanced hierarchical audio generation |

Sources: [otherarch/tts_adapter.cpp:29-52](), [otherarch/ttscpp/src/ttscpp.cpp:13-124](), [otherarch/qwen3tts/qwen3_tts.cpp:76-164]()

## System Architecture

The TTS system follows KoboldCpp's multi-layered adapter pattern. The orchestration layer in Python dispatches to the C++ `tts_adapter.cpp`, which acts as a router to specialized engines like `qwen3_tts.cpp` or the `ttscpp` suite.

### TTS Engine Dispatch Architecture

This diagram bridges the high-level API request to the specific C++ implementation classes.

```mermaid
graph TB
    subgraph "Python Layer (koboldcpp.py)"
        API["/api/v1/tts Endpoint"]
        Ctypes["handle.tts_generate()"]
    end

    subgraph "Adapter Layer (tts_adapter.cpp)"
        Dispatch["ttstype_generate()"]
        Detect["gguf_get_model_arch()"]
    end

    subgraph "Qwen3 Subsystem (qwen3_tts.cpp)"
        QwenClass["class Qwen3TTS"]
        QTrans["TTSTransformer"]
        QDec["AudioTokenizerDecoder"]
    end

    subgraph "TTSCPP Subsystem (ttscpp.cpp)"
        RunnerFactory["runner_from_file()"]
        KokoroR["class kokoro_runner"]
        ParlerR["class parler_tts_runner"]
        DiaR["class dia_runner"]
        OrpheusR["class orpheus_runner"]
    end

    API --> Ctypes
    Ctypes --> Dispatch
    Dispatch --> Detect
    Detect -->|arch == 'qwen3tts'| QwenClass
    Detect -->|arch == 'kokoro'| RunnerFactory
    Detect -->|arch == 'parler'| RunnerFactory
    
    RunnerFactory --> KokoroR
    RunnerFactory --> ParlerR
    RunnerFactory --> DiaR
    RunnerFactory --> OrpheusR

    QwenClass --> QTrans
    QwenClass --> QDec
```

Sources: [otherarch/tts_adapter.cpp:377-450](), [otherarch/ttscpp/src/ttscpp.cpp:127-152](), [otherarch/qwen3tts/qwen3_tts.h:79-145]()

## Model Loading and Initialization

TTS models are loaded separately from the main LLM. Some models (like Qwen3TTS) utilize a dual-model approach requiring both a transformer and a vocoder/decoder.

### Qwen3TTS Loading Workflow
Qwen3TTS implements lazy loading for the speaker encoder to save memory until voice cloning is requested.

```mermaid
graph LR
    subgraph "Loading Logic (qwen3_tts.cpp)"
        LoadM["Qwen3TTS::load_models()"]
        TextTok["TextTokenizer::load_from_gguf()"]
        TransLoad["TTSTransformer::load_model()"]
        VocLoad["AudioTokenizerDecoder::load_model()"]
        LazyEnc["Qwen3TTS::load_speaker_enc()"]
    end

    LoadM --> TextTok
    TextTok --> TransLoad
    TransLoad --> VocLoad
    VocLoad -.->|On Clone Request| LazyEnc
```

Sources: [otherarch/qwen3tts/qwen3_tts.cpp:83-164](), [otherarch/qwen3tts/qwen3_tts.cpp:166-183]()

### Implementation of Kokoro Model
The Kokoro model is a complex architecture utilizing an Albert-style encoder, LSTM layers for duration prediction, and a generator with residual blocks.

- **Encoder**: Uses Albert layers with attention masks [otherarch/ttscpp/src/kokoro_model.cpp:4-24]().
- **Duration Predictor**: Utilizes `lstm` and `lstm_cell` structures to determine phoneme timing [otherarch/ttscpp/src/kokoro_model.h:24-80]().
- **Generator**: A multi-block architecture including `noise_blocks`, `res_blocks`, and `upsample_blocks` to produce audio [otherarch/ttscpp/src/kokoro_model.h:133-145]().

Sources: [otherarch/ttscpp/src/kokoro_model.cpp:4-135](), [otherarch/ttscpp/src/kokoro_model.h:178-220]()

## Audio Generation Pipeline

The generation process involves text normalization, tokenization, model inference, and codec decoding.

### Data Flow: Text to Waveform
This diagram shows the flow of data through the `tts_adapter.cpp` and specific codec implementations.

```mermaid
graph TD
    Input["Input Text"] --> PreProc["process_text()"]
    PreProc --> NumConv["number_to_words()"]
    
    subgraph "Inference Engines"
        NumConv --> QwenInference["Qwen3TTS::synthesize()"]
        NumConv --> KokoroInference["kokoro_runner::generate()"]
        NumConv --> OuteTTSInference["ttstype_generate() (OuteTTS path)"]
    end

    subgraph "Audio Decoding"
        QwenInference --> CTS["AudioTokenizerDecoder::decode()"]
        KokoroInference --> Direct["Direct Waveform Generation"]
        OuteTTSInference --> IRFFT["irfft() + fold()"]
    end

    CTS --> Final["WAV Output (Base64)"]
    Direct --> Final
    IRFFT --> Final
```

Sources: [otherarch/tts_adapter.cpp:217-298](), [otherarch/tts_adapter.cpp:60-215](), [otherarch/qwen3tts/audio_tokenizer_decoder.cpp:14-73]()

### Text Preprocessing
The `process_text` function in `tts_adapter.cpp` performs several critical steps:
1.  **Number Normalization**: Converts digits to spoken words (e.g., "123" to "one hundred twenty-three") using `number_to_words` [otherarch/tts_adapter.cpp:217-298]().
2.  **Version-Specific Formatting**: 
    - `TTS_VER_2`: Strips most punctuation, uses `<|text_sep|>` [otherarch/tts_adapter.cpp:325-340]().
    - `TTS_VER_3`: Preserves punctuation by mapping them to special tokens like `<|comma|>` and `<|period|>` [otherarch/tts_adapter.cpp:342-358]().

Sources: [otherarch/tts_adapter.cpp:318-358]()

## Voice Synthesis and Cloning

KoboldCpp supports multiple modes of voice control:

1.  **Speaker Seeds**: Used by OuteTTS and Kokoro to generate consistent but random voices.
2.  **Reference Audio (Voice Cloning)**: 
    - **Qwen3TTS**: Uses `AudioTokenizerEncoder` to extract a speaker embedding from a reference WAV file [otherarch/qwen3tts/qwen3_tts.cpp:201-240]().
    - **Dia/Orpheus**: Use specialized encoders to match the style of provided audio.
3.  **Text Descriptions**: Parler uses a text prompt to describe the desired voice (e.g., "A deep masculine voice with slight reverb").

### Qwen3TTS Voice Cloning Detail
When `synthesize_with_voice` is called, the system:
1.  Loads reference audio via `load_audio_file` [otherarch/qwen3tts/qwen3_tts.cpp:206]().
2.  Ensures the speaker encoder is loaded [otherarch/qwen3tts/qwen3_tts.cpp:215]().
3.  Runs the encoder to produce a `speaker_embedding` [otherarch/qwen3tts/qwen3_tts.cpp:226]().
4.  Passes this embedding to the transformer alongside the text tokens [otherarch/qwen3tts/qwen3_tts.cpp:239]().

Sources: [otherarch/qwen3tts/qwen3_tts.cpp:185-240](), [otherarch/qwen3tts/qwen3_tts.h:97-113]()

## API Endpoints

The TTS system is primarily accessed via the following internal and external interfaces:

| Endpoint | Subsystem | Purpose |
|----------|-----------|---------|
| `/api/v1/tts` | `koboldcpp.py` | Native TTS generation endpoint |
| `ttstype_load_model` | `tts_adapter.cpp` | C-level model loading |
| `ttstype_generate` | `tts_adapter.cpp` | C-level audio generation |
| `whispertype_generate` | `whisper_adapter.cpp` | Audio-to-text (transcription) |

### TTS Generation Structures
The interface between Python and C++ is defined by `tts_generation_inputs` and `tts_generation_outputs`:

- **Inputs**: Contains `text`, `speaker_seed`, `audio_seed`, and pointers for `custom_speaker_voice` or `reference_audio` [expose.h:287-296]().
- **Outputs**: Returns a `data` pointer (Base64 string) and a `status` flag [expose.h:297-301]().

Sources: [expose.h:272-301](), [otherarch/whispercpp/whisper_adapter.cpp:109-178]()

## Audio Codecs and Post-Processing

KoboldCpp includes several neural audio codecs to reconstruct audio from discrete tokens:

- **WavTokenizer**: Uses Inverse Real FFT (`irfft`) and a Hann windowing function (`fill_hann_window`) to combine spectral frames [otherarch/tts_adapter.cpp:60-107](). The `fold` function then reconstructs the audio waveform from these frames [otherarch/tts_adapter.cpp:111-132]().
- **CTS Decoder**: Implemented in `AudioTokenizerDecoder`, it uses Vector Quantization (VQ) codebooks that are normalized during loading [otherarch/qwen3tts/audio_tokenizer_decoder.cpp:40-73]().
- **DAC/SNAC**: Implemented in the `ttscpp` subsystem for high-fidelity 24kHz audio reconstruction [otherarch/ttscpp/src/ttscpp.cpp:13-37]().

Sources: [otherarch/tts_adapter.cpp:60-132](), [otherarch/qwen3tts/audio_tokenizer_decoder.cpp:75-170]()

---

# Page: Text Embeddings and Music Generation

# Text Embeddings and Music Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embd_res/kcpp_musicui.embd](embd_res/kcpp_musicui.embd)
- [examples/embedding/embedding.cpp](examples/embedding/embedding.cpp)
- [otherarch/acestep/ace-qwen3.cpp](otherarch/acestep/ace-qwen3.cpp)
- [otherarch/acestep/cond.h](otherarch/acestep/cond.h)
- [otherarch/acestep/dit-vae.cpp](otherarch/acestep/dit-vae.cpp)
- [otherarch/acestep/dit.h](otherarch/acestep/dit.h)
- [otherarch/acestep/music_adapter.cpp](otherarch/acestep/music_adapter.cpp)
- [otherarch/acestep/qwen3-lm.h](otherarch/acestep/qwen3-lm.h)
- [otherarch/acestep/qwen3.h](otherarch/acestep/qwen3.h)
- [otherarch/acestep/request.cpp](otherarch/acestep/request.cpp)
- [otherarch/acestep/request.h](otherarch/acestep/request.h)
- [otherarch/acestep/tokenizer.h](otherarch/acestep/tokenizer.h)
- [otherarch/acestep/vae.h](otherarch/acestep/vae.h)
- [otherarch/embeddings_adapter.cpp](otherarch/embeddings_adapter.cpp)
- [otherarch/tts_adapter.cpp](otherarch/tts_adapter.cpp)
- [otherarch/utils.cpp](otherarch/utils.cpp)
- [otherarch/utils.h](otherarch/utils.h)
- [otherarch/whispercpp/whisper_adapter.cpp](otherarch/whispercpp/whisper_adapter.cpp)

</details>



This page documents KoboldCpp's support for **text embeddings generation** (converting text to semantic vector representations) and **music generation** capabilities. These features extend KoboldCpp beyond text-based language models to support semantic search applications and AI-driven music synthesis.

For image generation capabilities, see [7.2 Image Generation (Stable Diffusion)](). For other multi-modal features like vision and audio, see [7 Multi-Modal Capabilities]().

---

## Overview

KoboldCpp provides two distinct capabilities covered in this section:

**Text Embeddings**: Converts text input into dense vector representations (embeddings) using encoder models. These embeddings capture semantic meaning and enable similarity search, clustering, and retrieval-augmented generation (RAG) workflows.

**Music Generation**: Synthesizes audio music from text descriptions or structured inputs using a multi-stage pipeline involving language models, diffusion models, and audio codecs. This feature supports the Ace Step 1.5 architecture.

Both systems use the adapter pattern to integrate specialized models while maintaining a consistent API surface through the Python orchestration layer.

---

## Text Embeddings System

### Architecture Overview

```mermaid
graph TB
    subgraph "Python Layer (koboldcpp.py)"
        PyAPI["embeddings API endpoints"]
        EmbInput["embeddingsmodelpath<br/>--embeddingsmodel flag"]
    end
    
    subgraph "C++ Adapter Layer"
        LoadFunc["embeddingstype_load_model()"]
        GenFunc["embeddingstype_generate()"]
        EmbCtx["static llama_context* embeddings_ctx"]
    end
    
    subgraph "embeddings_adapter.cpp Processing"
        Tokenize["common_tokenize()<br/>Convert text to tokens"]
        BatchPrep["llama_batch_init()<br/>Prepare batch structure"]
        TruncCheck["Truncation Check<br/>if tokens > n_batch"]
        BatchDecode["batch_decode()<br/>Run inference"]
        Normalize["common_embd_normalize()<br/>Normalize vectors"]
    end
    
    subgraph "llama.cpp Core"
        LlamaModel["llama_model<br/>Encoder Model"]
        LlamaMemory["llama_memory<br/>KV cache (cleared each run)"]
        LlamaDecode["llama_decode()<br/>Forward pass"]
        GetEmbed["llama_get_embeddings_seq()<br/>or llama_get_embeddings_ith()"]
    end
    
    subgraph "Output"
        EmbVector["embeddings_generation_outputs<br/>JSON array of floats"]
    end
    
    PyAPI --> LoadFunc
    PyAPI --> GenFunc
    EmbInput --> LoadFunc
    
    LoadFunc --> EmbCtx
    GenFunc --> Tokenize
    
    Tokenize --> TruncCheck
    TruncCheck --> BatchPrep
    BatchPrep --> BatchDecode
    
    BatchDecode --> LlamaDecode
    LlamaDecode --> LlamaMemory
    LlamaDecode --> GetEmbed
    
    GetEmbed --> Normalize
    Normalize --> EmbVector
    
    EmbCtx --> LlamaModel
    LlamaModel --> LlamaDecode
```

**Diagram: Text Embeddings Processing Pipeline**

Sources: [otherarch/embeddings_adapter.cpp:1-287](), [examples/embedding/embedding.cpp:30-72]()

### Model Loading

The embeddings system loads encoder models through `embeddingstype_load_model()`:

```mermaid
graph LR
    subgraph "embeddings_load_model_inputs"
        ModelFile["model_filename<br/>(GGUF encoder model)"]
        Threads["threads<br/>(CPU threads)"]
        GPULayers["gpulayers<br/>(Offload layers)"]
        FlashAttn["flash_attention<br/>(Enable flash attn)"]
        MaxCtx["embeddingsmaxctx<br/>(Max batch size)"]
        VulkanInfo["vulkan_info<br/>(GPU device selection)"]
        Mmap["use_mmap<br/>(Memory mapping)"]
    end
    
    subgraph "Context Setup"
        ModelParams["llama_model_params<br/>n_gpu_layers = gpulayers<br/>main_gpu = kcpp_main_gpu"]
        CtxParams["llama_context_params<br/>embeddings = true<br/>n_ctx = max_batchsize<br/>n_batch = max_batchsize<br/>offload_kqv = false"]
    end
    
    subgraph "Initialization"
        LoadModel["llama_model_load_from_file()"]
        InitCtx["llama_init_from_model()"]
        TestDecode["Test llama_decode()<br/>Verify model works"]
    end
    
    ModelFile --> ModelParams
    Threads --> CtxParams
    GPULayers --> ModelParams
    FlashAttn --> CtxParams
    MaxCtx --> CtxParams
    
    ModelParams --> LoadModel
    LoadModel --> InitCtx
    CtxParams --> InitCtx
    InitCtx --> TestDecode
```

**Diagram: Embeddings Model Loading Configuration**

Key configuration points in `embeddingstype_load_model()`:

| Parameter | Purpose | Default/Notes |
|-----------|---------|---------------|
| `ctx_params.embeddings = true` | Enables embedding mode in llama context | [otherarch/embeddings_adapter.cpp:118]() |
| `ctx_params.offload_kqv = false` | Disables KV cache offloading | [otherarch/embeddings_adapter.cpp:122]() |
| `ctx_params.n_ctx = max_batchsize` | Sets context size to batch limit | [otherarch/embeddings_adapter.cpp:120]() |
| `ctx_params.kv_unified = true` | Uses unified KV cache | [otherarch/embeddings_adapter.cpp:126]() |
| `max_batchsize` | Maximum tokens per batch | [otherarch/embeddings_adapter.cpp:116-117]() |

Sources: [otherarch/embeddings_adapter.cpp:83-176](), [examples/embedding/embedding.cpp:108-145]()

### Generation Process

Text embedding generation follows this sequence:

```mermaid
sequenceDiagram
    participant Client
    participant embeddingstype_generate
    participant Tokenizer
    participant Batch as llama_batch
    participant Decoder as batch_decode
    participant Model as llama.cpp
    
    Client->>embeddingstype_generate: prompt, truncate flag
    
    embeddingstype_generate->>Model: llama_memory_clear()
    Note over Model: Clear previous state
    
    embeddingstype_generate->>Tokenizer: common_tokenize(prompt)
    Tokenizer-->>embeddingstype_generate: token_ids[]
    
    alt tokens > n_batch
        embeddingstype_generate->>embeddingstype_generate: Truncate to n_batch
        Note over embeddingstype_generate: Keep last N tokens<br/>Preserve BOS token
    end
    
    embeddingstype_generate->>Batch: llama_batch_init()
    embeddingstype_generate->>Batch: batch_add_seq(tokens)
    
    embeddingstype_generate->>Decoder: batch_decode(batch)
    
    Decoder->>Model: llama_decode(batch)
    Model-->>Decoder: embeddings
    
    Decoder->>Decoder: llama_get_embeddings_seq()<br/>or llama_get_embeddings_ith()
    
    Decoder->>Decoder: common_embd_normalize()<br/>Euclidean normalization
    
    Decoder-->>embeddingstype_generate: normalized embeddings
    
    embeddingstype_generate->>embeddingstype_generate: Format as JSON array
    embeddingstype_generate-->>Client: embeddings_generation_outputs
```

**Diagram: Text Embeddings Generation Sequence**

Sources: [otherarch/embeddings_adapter.cpp:178-287](), [examples/embedding/embedding.cpp:37-72]()

### Pooling and Embedding Extraction

The system supports two pooling strategies based on model configuration:

-   **Token-level** (`LLAMA_POOLING_TYPE_NONE`): Extracts embeddings for each token individually using `llama_get_embeddings_ith()` [otherarch/embeddings_adapter.cpp:61-68](). Useful for token classification tasks.
-   **Sequence-level** (other pooling types): Extracts a single embedding vector representing the entire sequence using `llama_get_embeddings_seq()` [otherarch/embeddings_adapter.cpp:69-77]().

Normalization is applied using Euclidean (L2) norm via `common_embd_normalize()` [otherarch/embeddings_adapter.cpp:79]().

Sources: [otherarch/embeddings_adapter.cpp:37-81](), [examples/embedding/embedding.cpp:37-72]()

---

## Music Generation System (Ace Step 1.5)

### Architecture and Implementation

KoboldCpp integrates the **Ace Step 1.5** music generation architecture. This is implemented primarily in the `otherarch/acestep/` directory and coordinated by `music_adapter.cpp`.

```mermaid
graph TD
    subgraph "KoboldCpp Music Adapter"
        MusicAdapter[("music_adapter.cpp")]
    end

    subgraph "Ace Step Core Models"
        LM[("ace-qwen3.cpp<br/>Qwen3 Causal LM")]
        DiT[("dit-vae.cpp<br/>Diffusion Transformer (DiT)")]
        VAE[("dit-vae.cpp<br/>Variational Autoencoder (VAE)")]
        VAE_ENC[("dit-vae.cpp<br/>VAE Encoder")]
        VAE_DEC[("dit-vae.cpp<br/>VAE Decoder")]
    end

    subgraph "Supporting Components"
        Request[("request.cpp<br/>AceRequest Data Structure")]
        BPE[("bpe.h<br/>BPE Tokenizer")]
        Cond[("cond.h<br/>Conditioner")]
        Qwen3[("qwen3.h<br/>Qwen3 Text Encoder")]
        Tokenizer[("tokenizer.h<br/>Music Tokenizer")]
        Utils[("utils.cpp<br/>Audio Utilities")]
    end

    MusicAdapter --> LM
    MusicAdapter --> DiT
    MusicAdapter --> VAE_ENC
    MusicAdapter --> VAE_DEC

    LM --> Request
    LM --> BPE
    LM --> Qwen3

    DiT --> Cond
    DiT --> Qwen3
    DiT --> BPE
    DiT --> Tokenizer
    DiT --> VAE_ENC
    DiT --> VAE_DEC

    VAE_ENC --> Utils
    VAE_DEC --> Utils

    subgraph "Music Generation Flow"
        InputText["Text/Lyrics (Caption, Lyrics)"]
        LM_Phase["LM Phase (Planner Mode)"]
        AudioCodes["Semantic Audio Codes (JSON)"]
        DiT_Phase["DiT Phase (Audio Mode)"]
        LatentRepresentation["Latent Representation"]
        VAE_Phase["VAE Phase (Audio Mode)"]
        OutputAudio["PCM Audio (WAV/MP3)"]
    end

    InputText --> LM_Phase
    LM_Phase --> AudioCodes
    AudioCodes --> DiT_Phase
    DiT_Phase --> LatentRepresentation
    LatentRepresentation --> VAE_Phase
    VAE_Phase --> OutputAudio

    MusicAdapter -- "Dispatches" --> LM_Phase
    MusicAdapter -- "Dispatches" --> DiT_Phase
    MusicAdapter -- "Dispatches" --> VAE_Phase
```

**Diagram: Ace Step 1.5 Music Generation Flow with Code Entities**

Key files and roles:
-   `otherarch/acestep/music_adapter.cpp`: The main interface for loading models and dispatching generation requests [otherarch/acestep/music_adapter.cpp:32-159]().
-   `otherarch/acestep/ace-qwen3.cpp`: Handles text-to-code generation using a Qwen3-based causal LM with Chain-of-Thought (CoT) reasoning [otherarch/acestep/ace-qwen3.cpp:1-120]().
-   `otherarch/acestep/dit-vae.cpp`: Implements the Diffusion Transformer (DiT) and VAE logic to turn semantic codes into audio [otherarch/acestep/dit-vae.cpp:1-103]().
-   `otherarch/acestep/dit.h`: Defines the DiT architecture, including 24 layers with AdaLN and cross-attention [otherarch/acestep/dit.h:26-128]().

Sources: [otherarch/acestep/music_adapter.cpp:1-159](), [otherarch/acestep/ace-qwen3.cpp:1-220](), [otherarch/acestep/dit.h:1-130]()

### Generation Pipeline

Music generation occurs in two distinct phases, managed by `musictype_generate()` [otherarch/acestep/music_adapter.cpp:95-159]():

1.  **Planner Mode**: The system uses the Qwen3 LM (`ace-qwen3.cpp`) to parse the caption and lyrics, generating a structured JSON request containing semantic audio codes. This is handled by `acestep_prepare_request()` [otherarch/acestep/music_adapter.cpp:108-127]().
2.  **Audio Mode**: The DiT model (`dit-vae.cpp`) takes these codes and performs iterative denoising (Flow Matching) to generate latents, which the VAE (`dit-vae.cpp`) decodes into PCM audio. This is handled by `acestep_generate_audio()` [otherarch/acestep/music_adapter.cpp:128-147]().

The `AceRequest` structure in `request.cpp` handles the parameters for both phases, including BPM, duration, key, and sampling settings like temperature and top-p [otherarch/acestep/request.cpp:14-40]().

### Audio Output and UI

KoboldCpp includes a dedicated music UI embedded in the binary.
-   **UI File**: `embd_res/kcpp_musicui.embd` provides a web interface for prompt input, lyric planning, and audio playback [embd_res/kcpp_musicui.embd:1-230]().
-   **Audio Processing**: The system uses `miniaudio` and `mp3enc` for encoding. It supports saving as 16-bit WAV or MP3 [otherarch/utils.cpp:17-30](), [otherarch/utils.h:113-117]().
-   **TTS Integration**: The music adapter also supports Text-to-Speech (TTS) capabilities via models like Kokoro, Orpheus, and Qwen3TTS, as seen in the imports of `otherarch/tts_adapter.cpp` [otherarch/tts_adapter.cpp:30-53]().

Sources: [embd_res/kcpp_musicui.embd:1-250](), [otherarch/acestep/request.cpp:1-220](), [otherarch/utils.h:117](), [otherarch/utils.cpp:17-30](), [otherarch/tts_adapter.cpp:30-53]()

---

## API and Data Structures

### Embeddings Adapter Functions
-   `embeddingstype_load_model`: Initializes the `embeddings_ctx` with the specified GGUF encoder [otherarch/embeddings_adapter.cpp:83]().
-   `embeddingstype_generate`: Processes a prompt to return a JSON string of floating-point vectors [otherarch/embeddings_adapter.cpp:178]().

### Music Adapter Functions
-   `musictype_load_model`: Loads the LLM, DiT, and VAE models. Supports `lowvram` mode which swaps models in and out of memory as needed [otherarch/acestep/music_adapter.cpp:32]().
-   `musictype_generate`: Dispatches to `acestep_prepare_request` (LLM) or `acestep_generate_audio` (DiT/VAE) based on the `is_planner_mode` flag in `music_generation_inputs` [otherarch/acestep/music_adapter.cpp:108-159]().

Sources: [otherarch/embeddings_adapter.cpp:1-287](), [otherarch/acestep/music_adapter.cpp:1-159]()

---

# Page: Server and API Layer

# Server and API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/ngram-map.cpp](common/ngram-map.cpp)
- [common/ngram-map.h](common/ngram-map.h)
- [common/speculative.cpp](common/speculative.cpp)
- [common/speculative.h](common/speculative.h)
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
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-queue.cpp](tools/server/server-queue.cpp)
- [tools/server/server-queue.h](tools/server/server-queue.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)

</details>



This page documents the HTTP server implementation and multi-protocol API system that exposes KoboldCpp's inference capabilities. This layer acts as the bridge between external clients (like SillyTavern, OpenAI SDKs, or web browsers) and the underlying C++ inference engines.

---

## HTTP Server Architecture

KoboldCpp utilizes a high-performance C++ server implementation based on `cpp-httplib` for its core operations, while maintaining a Python orchestration layer for configuration and compatibility. The server supports concurrent request handling, authentication, and sophisticated routing.

### Server Initialization and Lifecycle

The server entry point is in `main()` within `tools/server/server.cpp`. It initializes the llama backend, parses command-line arguments into `common_params`, and sets up the HTTP context.

**Title: KoboldCpp Server Startup Sequence**
```mermaid
graph TD
    START["main()<br/>tools/server/server.cpp"] --> INIT["common_init()<br/>llama_backend_init()"]
    INIT --> PARSE["common_params_parse()<br/>common/arg.cpp"]
    PARSE --> HTTP_INIT["server_http_context::init()<br/>tools/server/server-http.cpp"]
    HTTP_INIT --> ROUTE_REG["server_routes registration<br/>tools/server/server.cpp"]
    ROUTE_REG --> LISTEN["srv->listen()<br/>cpp-httplib"]
    LISTEN --> REQ_IN["Incoming Request"]
    REQ_IN --> WRAPPER["ex_wrapper()<br/>Exception Handling"]
    WRAPPER --> HANDLER["Route Handler<br/>(e.g. post_completions)"]
```
**Sources:** [tools/server/server.cpp:73-120](), [tools/server/server-http.cpp:54-80]()

### Server Configuration and Security
The server supports both standard HTTP and HTTPS via OpenSSL integration. Security is managed through API key validation in a dedicated middleware.

*   **SSL Support:** Enabled via `params.ssl_file_key` and `params.ssl_file_cert` [tools/server/server-http.cpp:61-70]().
*   **Authentication:** `middleware_validate_api_key` checks for keys in `Authorization: Bearer <key>` or `X-Api-Key` headers [tools/server/server-http.cpp:140-180]().
*   **Ready State:** A `middleware_server_state` prevents access to endpoints while the model is still loading [tools/server/server-http.cpp:199-215]().

For details on the HTTP server architecture, including `cpp-httplib` integration and CORS proxy, see [HTTP Server Architecture](#8.1).

---

## API Protocols and Endpoints

KoboldCpp implements a wide array of API protocols to ensure compatibility with the entire LLM ecosystem. These are managed via the `server_routes` class.

### API Endpoint Mapping

**Title: Request Routing and Handler Dispatch**
```mermaid
graph TB
    subgraph Clients["Client Ecosystem"]
        ST["SillyTavern"]
        OAI_SDK["OpenAI SDK"]
        OLLAMA["Ollama CLI"]
        SD_WEB["SD WebUI"]
    end
    
    subgraph Server["server_http_context"]
        POST["POST Handlers"]
        GET["GET Handlers"]
    end
    
    subgraph Routes["server_routes"]
        KOBOLD["/api/v1/generate"]
        OAI["/v1/chat/completions"]
        OLLAMA_R["/api/chat"]
        SD_R["/sdapi/v1/txt2img"]
    end
    
    subgraph Backend["Inference Dispatch"]
        QUEUE["server_queue"]
        CTX["server_context"]
    end

    ST --> KOBOLD
    OAI_SDK --> OAI
    OLLAMA --> OLLAMA_R
    SD_WEB --> SD_R
    
    KOBOLD --> QUEUE
    OAI --> QUEUE
    OLLAMA_R --> QUEUE
    SD_R --> CTX
```
**Sources:** [tools/server/server.cpp:145-170](), [tools/server/server-http.h:20-50]()

### Supported Protocols
| Protocol | Key Endpoints | Description |
| :--- | :--- | :--- |
| **KoboldCpp Native** | `/api/v1/generate`, `/api/extra/generate/stream` | Full access to sampling parameters [tools/server/server.cpp:175-178](). |
| **OpenAI Compatible** | `/v1/chat/completions`, `/v1/embeddings` | Drop-in replacement for OAI services [tools/server/server.cpp:146-154](). |
| **Ollama** | `/api/chat`, `/api/tags`, `/api/show` | Compatibility with Ollama-based tools [tools/server/server.cpp:144-147](). |
| **Anthropic** | `/v1/messages` | Compatibility for Claude-style requests [tools/server/server.cpp:150-151](). |
| **Image (SD/A1111)** | `/sdapi/v1/txt2img` | Integration for Stable Diffusion backends [tools/server/server.cpp:180-185](). |

For full endpoint documentation, including request/response formats for KoboldCpp native, OpenAI-compatible, Ollama, A1111/Forge, ComfyUI, Whisper, XTTS, and Anthropic APIs, see [API Endpoints and Protocols](#8.2).

---

## Router Mode and Model Management

KoboldCpp can operate in **Router Mode**, allowing a single server instance to manage multiple underlying models by spawning child processes or dynamically loading/unloading GGUF files.

*   **Multi-Model Management:** The `server_models_routes` class handles proxying requests to the correct model instance [tools/server/server.cpp:130-140]().
*   **Dynamic Loading:** Supports `/models/load` and `/models/unload` endpoints for runtime model swapping [tools/server/server.cpp:168-170]().
*   **LRU Caching:** Implements Least Recently Used logic for managing memory across multiple models.

For details on router mode, multi-model management, child process spawning, LRU unloading, presets, and autoloading, see [Router Mode and Model Management](#8.3).

---

## Web UI (KoboldAI Lite)

The server bundles a high-performance web interface (KoboldAI Lite) embedded directly into the binary.

*   **Embedded Assets:** Files like `klite.embd`, `kcpp_sdui.embd`, `lcpp.gz.embd`, and `kcpp_docs.embd` are included as byte arrays [koboldcpp.py:169-175](). These embedded resources are served directly by the HTTP server.
*   **KoboldAI Lite (`klite.embd`):** Provides a comprehensive interface for text generation, story editing, and various AI features [embd_res/klite.embd]().
*   **StableUI (`kcpp_sdui.embd`):** A dedicated interface for Stable Diffusion image generation [embd_res/kcpp_sdui.embd]().
*   **Llama.cpp Svelte WebUI (`lcpp.gz.embd`):** A modern Svelte-based UI for chat and model interaction.
*   **Music UI (`embedded_musicui`):** An interface for music generation [koboldcpp.py:176]().
*   **Docs UI (`embedded_kcpp_docs`):** Provides access to documentation directly within the application [koboldcpp.py:171]().

For details on the bundled KoboldAI Lite interface, StableUI, music UI, and docs UI embedded resources, see [Web UI (KoboldAI Lite)](#8.4).

---

## Request Handling and Monitoring

Inference requests are not executed immediately but are placed into a `server_queue` to manage concurrency and hardware constraints.

### The Generation Task
Requests are encapsulated in a `server_task` which contains `task_params` (sampling, context limits) and `server_tokens` [tools/server/server-task.h:129-147]().

### Slot System
The server uses a "Slot" architecture where each `server_slot` represents an independent context state [tools/server/server-context.cpp:51-102]().
*   **State Tracking:** Slots transition through states: `SLOT_STATE_IDLE`, `SLOT_STATE_WAIT_OTHER`, `SLOT_STATE_STARTED`, `SLOT_STATE_PROCESSING_PROMPT`, `SLOT_STATE_DONE_PROMPT`, and `SLOT_STATE_GENERATING` [tools/server/server-context.cpp:100-107]().
*   **Metrics:** Real-time monitoring of tokens per second, queue depth, and memory usage via `/metrics` [tools/server/server.cpp:174]().

For details on request flow, task queue and slots, error handling, logging configuration, metrics, and MCP/server tools integration, see [Request Handling and Monitoring](#8.5).

---
**Sources:**
- [koboldcpp.py:169-176]()
- [embd_res/klite.embd]()
- [embd_res/kcpp_sdui.embd]()
- [tools/server/server.cpp:1-180]()
- [tools/server/server-http.cpp:1-215]()
- [tools/server/server-context.cpp:30-110]()
- [tools/server/server-task.h:1-150]()
- [common/arg.cpp:70-100]()

---

# Page: HTTP Server Architecture

# HTTP Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/http.h](common/http.h)
- [tools/cli/cli-client.cpp](tools/cli/cli-client.cpp)
- [tools/cli/cli-client.h](tools/cli/cli-client.h)
- [tools/cli/cli-context.cpp](tools/cli/cli-context.cpp)
- [tools/cli/cli-context.h](tools/cli/cli-context.h)
- [tools/cli/cli-server.h](tools/cli/cli-server.h)
- [tools/cli/cli-ui.h](tools/cli/cli-ui.h)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)
- [tools/server/server-http.cpp](tools/server/server-http.cpp)
- [tools/server/server-http.h](tools/server/server-http.h)
- [tools/server/tests/unit/test_basic.py](tools/server/tests/unit/test_basic.py)
- [tools/server/tests/unit/test_security.py](tools/server/tests/unit/test_security.py)
- [tools/ui/CMakeLists.txt](tools/ui/CMakeLists.txt)
- [tools/ui/ui.cpp.in](tools/ui/ui.cpp.in)
- [tools/ui/ui.h.in](tools/ui/ui.h.in)
- [vendor/cpp-httplib/CMakeLists.txt](vendor/cpp-httplib/CMakeLists.txt)
- [vendor/cpp-httplib/httplib.cpp](vendor/cpp-httplib/httplib.cpp)
- [vendor/cpp-httplib/httplib.h](vendor/cpp-httplib/httplib.h)

</details>



## Purpose and Scope

This page explains the HTTP server architecture of KoboldCpp, detailing server initialization, request routing, authentication, and the operational differences between single-model and router modes. It covers the integration of `cpp-httplib`, the CORS proxy mechanism, and the core server implementation in `server-http.cpp`. For details on API protocols, see [API Endpoints and Protocols]().

## Overview

KoboldCpp utilizes a multi-layered HTTP server architecture. While the Python orchestration layer (`koboldcpp.py`) provides the primary user-facing interface, the core logic is increasingly handled by the C++ server components located in `tools/server/`.

The server can operate in two primary modes:
1.  **Single Model Mode**: One model is loaded directly into the primary process memory.
2.  **Router Mode**: Multiple models are managed as child processes, with the parent process acting as an HTTP proxy.

```mermaid
graph TB
    subgraph "Request Layer"
        Client["HTTP Client"]
        Proxy["CORS Proxy<br/>server-cors-proxy.h"]
    end

    subgraph "Server Core (C++)"
        HttpCtx["server_http_context<br/>(httplib wrapper)"]
        Router["server_routes<br/>(Endpoint Registry)"]
        Queue["server_queue<br/>(Task Management)"]
    end

    subgraph "Operational Modes"
        Single["Single Model Mode<br/>(server_context)"]
        Multi["Router Mode<br/>(server_models_routes)"]
    end

    Client --> Proxy
    Proxy --> HttpCtx
    HttpCtx --> Router
    Router --> Queue
    Queue --> Single
    Queue --> Multi
```

**Sources:** [tools/server/server-http.h:67-69](), [tools/server/server-cors-proxy.h:1-20]()

## Server Initialization

The C++ server initialization occurs in `tools/server/server.cpp`. It configures the hardware backend, initializes the HTTP context, and sets up routing based on whether the server is in router mode or single-model mode.

### Initialization Sequence

1.  **Parameter Parsing**: Arguments are parsed into `common_params` [tools/cli/cli-context.cpp:25-25]().
2.  **Backend Init**: `llama_backend_init()` and `llama_numa_init()` are called to prepare the GGML backends.
3.  **HTTP Context Setup**: The `server_http_context` is initialized with host and port settings [tools/server/server-http.cpp:111-147]().
4.  **Route Registration**: The `server_routes` object registers handlers for various endpoints (e.g., `/health`, `/v1/chat/completions`).

**Sources:** [tools/server/server-http.cpp:111-147]()

## Request Routing and `cpp-httplib`

KoboldCpp embeds `cpp-httplib` as its underlying HTTP engine. This library is configured via `server-http.cpp` to handle both standard REST requests and Server-Sent Events (SSE) for streaming.

### The `server_http_context` Wrapper
The `server_http_context` class wraps the `httplib::Server` to provide high-level abstractions for route registration and server lifecycle management [tools/server/server-http.h:67-69](). It manages a vector of `httplib::Server` instances, allowing the server to listen on multiple hosts or sockets [tools/server/server-http.cpp:21-22](). A shared `httplib::ThreadPool` is used for handling requests across all listeners [tools/server/server-http.cpp:24-25]().

The `cpp-httplib` library is configured with several custom options to optimize for large language model serving:
*   `CPPHTTPLIB_FORM_URL_ENCODED_PAYLOAD_MAX_LENGTH=1048576`: Increases the maximum payload length for form-urlencoded data to 1MB, accommodating larger context sizes [vendor/cpp-httplib/CMakeLists.txt:31-31]().
*   `CPPHTTPLIB_LISTEN_BACKLOG=512`: Increases the listen backlog size to prevent connection resets under heavy load [vendor/cpp-httplib/CMakeLists.txt:33-33]().
*   `CPPHTTPLIB_REQUEST_URI_MAX_LENGTH=32768`: Extends the maximum URI length to handle longer prompts in query strings [vendor/cpp-httplib/CMakeLists.txt:35-35]().
*   `CPPHTTPLIB_TCP_NODELAY=1`: Disables Nagle's algorithm for lower latency [vendor/cpp-httplib/CMakeLists.txt:37-37]().

### Exception Handling Wrapper
To ensure server stability, all routes are wrapped using `ex_wrapper`. This function catches C++ exceptions (like `std::invalid_argument`) and converts them into standard JSON error responses with appropriate HTTP status codes. The `server_http_context` also sets a global exception handler for `httplib::Server` to catch any unhandled exceptions and return a 500 Internal Server Error [tools/server/server-http.cpp:182-193]().

| Error Type | HTTP Status | Logic |
| :--- | :--- | :--- |
| `ERROR_TYPE_INVALID_REQUEST` | 400 | Bad parameters or malformed JSON |
| `ERROR_TYPE_AUTHENTICATION` | 401 | Invalid API key |
| `ERROR_TYPE_SERVER` | 500 | Internal inference errors |

**Sources:** [tools/server/server-http.cpp:182-193](), [vendor/cpp-httplib/CMakeLists.txt:31-38]()

## Authentication and Security

### API Key Validation
Authentication is handled at the routing layer. If an API key is configured, the server inspects the `Authorization` header for a `Bearer` token or the `X-Api-Key` header [tools/server/tests/unit/test_security.py:37-74](). Public endpoints like `/health` and static web UI assets do not require authentication [tools/server/tests/unit/test_security.py:18-35]().

### CORS Proxy
KoboldCpp includes a built-in CORS proxy to facilitate browser-based clients (like KoboldAI Lite) communicating with the server without cross-origin restrictions.
*   **Implementation**: `server-cors-proxy.h` provides the logic for intercepting requests and adding appropriate headers [tools/server/server-cors-proxy.h:22-75](). It specifically forwards headers prefixed with `x-llama-server-proxy-header-` [tools/server/server-cors-proxy.h:46-58]().
*   **Integration**: The proxy is typically applied before the request reaches the main handler logic. The `origin_is_localhost` function checks if the `Origin` header indicates a local request, allowing reflection of the origin for CORS headers [tools/server/server-http.cpp:74-81](). The server can be configured to allow specific CORS origins [tools/server/tests/unit/test_security.py:121-122]().

**Sources:** [tools/server/server-cors-proxy.h:22-75](), [tools/server/server-http.cpp:74-81](), [tools/server/tests/unit/test_security.py:18-74](), [tools/server/tests/unit/test_security.py:121-122]()

## Single Model vs. Router Mode

The server's internal data flow changes significantly depending on whether it is managing a single model or acting as a router.

### Single Model Mode
In this mode, the `server_context` directly manages the `llama_context` and the task queue.
*   **Task Processing**: Incoming requests are converted into `server_task` objects and pushed to `server_queue`.
*   **Execution**: The main loop in `server_context` pops tasks and executes them against the loaded model.

### Router Mode
Router mode is activated when no specific model path is provided at startup.
*   **Model Management**: The `server_models_routes` class handles spawning child processes for different models.
*   **Proxying**: Instead of local inference, the router uses `proxy_post` or `proxy_get` to forward the HTTP request to the appropriate child process [tools/server/server-cors-proxy.h:77-83]().
*   **Lifecycle**: Models are loaded/unloaded dynamically based on usage (LRU policy).

### Code Entity Association (Router vs Single)

```mermaid
graph TD
    subgraph "Single Model Entities"
        S_CTX["server_context<br/>(Inference Manager)"]
        S_SLOT["server_slot<br/>(KV Cache Slot)"]
        S_TASK["server_task<br/>(Generation Work)"]
    end

    subgraph "Router Entities"
        R_ROUTES["server_models_routes<br/>(Proxy Handlers)"]
        R_PROXY_HANDLER_POST["proxy_handler_post<br/>(server-cors-proxy.h)"]
        R_PROXY_HANDLER_GET["proxy_handler_get<br/>(server-cors-proxy.h)"]
        R_LOAD["post_router_models_load()<br/>(Process Spawner)"]
    end

    SRV_MAIN["cli_context::init()<br/>(tools/cli/cli-context.cpp)"] -->|server.emplace()| S_CTX
    SRV_MAIN -->|server_base set| R_ROUTES
    R_ROUTES --> R_PROXY_HANDLER_POST
    R_ROUTES --> R_PROXY_HANDLER_GET
    R_ROUTES --> R_LOAD
```

**Sources:** [tools/cli/cli-context.cpp:109-133](), [tools/server/server-cors-proxy.h:77-83]()

## Data Flow: Request to Inference

The following diagram bridges the "Natural Language Space" (Request) to the "Code Entity Space" (Functions and Classes).

```mermaid
sequenceDiagram
    participant C as Client
    participant H as server_http_context
    participant R as server_routes
    participant Q as server_http_task_queue
    participant S as server_slot

    C->>H: POST /completion {prompt: "..."}
    H->>R: routes.post_completions(req)
    R->>Q: task_queue.enqueue(lambda)
    Note over Q: Task enters server_http_task_queue (cpp-httplib ThreadPool)
    Q->>S: slot.assign_task(task)
    Note over S: Slot enters SLOT_STATE_STARTED
    S->>S: llama_decode() / llama_sampler_sample()
    S-->>C: SSE token stream or JSON
```

**Key Data Structures:**
*   **`server_http_req`**: Represents the incoming HTTP data [tools/server/server-http.h:50-65]().
*   **`server_http_res`**: Represents the HTTP response, supporting both normal and streaming responses [tools/server/server-http.h:21-36]().
*   **`server_http_task_queue`**: An adapter for `httplib::ThreadPool` to fulfill the `httplib::TaskQueue` interface [tools/server/server-http.cpp:28-35]().

**Sources:** [tools/server/server-http.h:21-65](), [tools/server/server-http.cpp:28-35]()

---

# Page: API Endpoints and Protocols

# API Endpoints and Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [embd_res/kcpp_sdui.embd](embd_res/kcpp_sdui.embd)
- [embd_res/klite.embd](embd_res/klite.embd)
- [expose.cpp](expose.cpp)
- [expose.h](expose.h)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [include/llama.h](include/llama.h)
- [koboldcpp.py](koboldcpp.py)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)
- [src/llama.cpp](src/llama.cpp)
- [tools/server/server-chat.cpp](tools/server/server-chat.cpp)
- [tools/server/server-chat.h](tools/server/server-chat.h)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/conftest.py](tools/server/tests/conftest.py)
- [tools/server/tests/requirements.txt](tools/server/tests/requirements.txt)
- [tools/server/tests/tests.sh](tools/server/tests/tests.sh)
- [tools/server/tests/unit/test_chat_completion.py](tools/server/tests/unit/test_chat_completion.py)
- [tools/server/tests/unit/test_compat_anthropic.py](tools/server/tests/unit/test_compat_anthropic.py)
- [tools/server/tests/unit/test_completion.py](tools/server/tests/unit/test_completion.py)
- [tools/server/tests/unit/test_mcp_servers.py](tools/server/tests/unit/test_mcp_servers.py)
- [tools/server/tests/unit/test_slot_save.py](tools/server/tests/unit/test_slot_save.py)
- [tools/server/tests/unit/test_template.py](tools/server/tests/unit/test_template.py)
- [tools/server/tests/unit/test_tool_call.py](tools/server/tests/unit/test_tool_call.py)
- [tools/server/tests/unit/test_vision_api.py](tools/server/tests/unit/test_vision_api.py)

</details>



KoboldCpp offers an extensive HTTP REST API surface exposing diverse protocol implementations to ensure maximum compatibility with existing AI ecosystems and client tooling. It supports multiple native and third-party API protocols for text generation, image synthesis, speech recognition, text-to-speech, embeddings, and model management. These protocols include:

- KoboldCpp native API (under `/api/*`)
- OpenAI-compatible API (under `/v1/*`)
- Ollama-compatible API (under `/api/generate` and `/api/chat`)
- Automatic1111/Forge Stable Diffusion API (under `/sdapi/*`)
- ComfyUI integration (subset of Stable Diffusion compatible routes)
- Whisper speech transcription API
- XTTS text-to-speech API (e.g. Kokoro, Qwen3TTS)
- Anthropic-compatible API (for Claude-like chat)

This page explains the detailed request routing and the underlying data flow through the Python HTTP server, the ctypes bridge, and into C++ adapters for each model type. It documents request and response formats, key code entities involved, and protocol-specific differences to aid integration and extension.

---

## System Architecture Overview

The API server is implemented in Python (`koboldcpp.py`), using the `http.server.HTTPServer` class for concurrency with a configured thread pool. Incoming HTTP POST requests are handled by `do_POST()` which parses the URL path and request body, authenticates clients, validates parameters, and dispatches calls to internally loaded C++ libraries exposed via ctypes (`handle` global). These libraries implement core inference and generation logic.

A global threading lock `modelbusy` ensures serial access to the model during generation to maintain thread safety. After a request is processed, responses are serialized to JSON and sent back to the client.

### KoboldCpp API Data Flow and Code Entities

```mermaid
graph TB
    subgraph "HTTP Client Layer"
        Client["Clients (Browsers, SillyTavern, OpenAI SDK, etc.)"]
    end

    subgraph "Python API Server Layer (koboldcpp.py)"
        HTTPServer["http.server.HTTPServer<br/>Port: defaultport(5001)"]
        DoPost["do_POST() - HTTP POST Handler"]
        PwCheck["Password Check<br/>Global 'password' variable"]
        ModelLock["modelbusy Lock<br/>threading.Lock"]
    end

    subgraph "API Routing Logic"
        ApiPathCheck{"/api/* path?"}
        V1PathCheck{"/v1/* path?"}
        SdApiPathCheck{"/sdapi/* path?"}
    end

    subgraph "CTypes Bridge (handle global)"
        HandleGen["generate() → handle.generate()"]
        HandleSdGen["sd_generate() → handle.sd_generate()"]
        HandleWspGen["whisper_generate() → handle.whisper_generate()"]
        HandleTtsGen["tts_generate() → handle.tts_generate()"]
        HandleEmbGen["embeddings_generate() → handle.embeddings_generate()"]
    end

    subgraph "C API Expose Layer (expose.cpp)"
        CGen["generate() - expose.cpp:196"]
        CSdGen["sd_generate() - expose.cpp:205"]
        CWspGen["whisper_generate() - expose.cpp:222"]
        CTtsGen["tts_generate() - expose.cpp:231"]
        CEmbGen["embeddings_generate() - expose.cpp:240"]
    end

    subgraph "Model Adapters"
        GPTAdapter["gpttype_generate() - gpttype_adapter.cpp"]
        SDAdapter["sdtype_generate() - sdtype_adapter.cpp"]
        WhisperAdapter["whispertype_generate() - whisper_adapter.cpp"]
        TTSAdapter["ttstype_generate() - tts_adapter.cpp"]
        EmbeddingsAdapter["embeddingstype_generate() - embeddings_adapter.cpp"]
    end

    Client --> HTTPServer
    HTTPServer --> DoPost
    DoPost --> PwCheck
    PwCheck --> ApiPathCheck
    PwCheck --> V1PathCheck
    PwCheck --> SdApiPathCheck

    ApiPathCheck --> ModelLock
    V1PathCheck --> ModelLock
    SdApiPathCheck --> ModelLock

    ModelLock --> HandleGen
    ModelLock --> HandleSdGen
    ModelLock --> HandleWspGen
    ModelLock --> HandleTtsGen
    ModelLock --> HandleEmbGen

    HandleGen --> CGen
    HandleSdGen --> CSdGen
    HandleWspGen --> CWspGen
    HandleTtsGen --> CTtsGen
    HandleEmbGen --> CEmbGen

    CGen --> GPTAdapter
    CSdGen --> SDAdapter
    CWspGen --> WhisperAdapter
    CTtsGen --> TTSAdapter
    CEmbGen --> EmbeddingsAdapter
```

This layered design cleanly separates concerns:
- Python code handles HTTP, JSON parsing, authentication, concurrency, and request routing.
- C API (`expose.cpp`) marshals requests to the correct adapter based on model type.
- Adapters implement core logic to interface with individual model architectures (LLaMA, Stable Diffusion, Whisper, TTS, embeddings).
- The global `modelbusy` lock serializes generation calls to the model backend for thread safety.

Sources: [koboldcpp.py:27-114](), [expose.cpp:191-252](), [expose.h:1-155](), [gpttype_adapter.cpp:1-173]().

---

## Supported API Protocols and Endpoint Routing

KoboldCpp supports a wide variety of API protocols, each mapped to specific HTTP paths and handled by the same or related backend functions:

```mermaid
graph TB
    subgraph "Python HTTP Request Handler (koboldcpp.py)"
        DoPost["do_POST() - Handles POST requests"]
        PathParse["URL Path Parsing"]
    end

    subgraph "KoboldCpp Native API (/api/*)"
        APIGen["/api/v1/generate"]
        APIExtraStream["/api/extra/generate/stream"]
        APIExtraCheck["/api/extra/generate/check"]
        APIAbort["/api/extra/abort"]
        APIPerf["/api/extra/perf"]
        APITokenCount["/api/extra/tokencount"]
    end

    subgraph "OpenAI-Compatible API (/v1/*)"
        V1Chat["/v1/chat/completions"]
        V1Compl["/v1/completions"]
        V1Models["/v1/models"]
        V1Embeddings["/v1/embeddings"]
        V1AudioTrans["/v1/audio/transcriptions"]
        V1AudioSpeech["/v1/audio/speech"]
    end

    subgraph "Ollama-Compatible API (/api/*)"
        OllamaGen["/api/generate"]
        OllamaChat["/api/chat"]
        OllamaTags["/api/tags"]
        OllamaShow["/api/show"]
    end

    subgraph "Stable Diffusion API (/sdapi/*)"
        SDTxt2Img["/sdapi/v1/txt2img"]
        SDImg2Img["/sdapi/v1/img2img"]
        SDUpscale["/sdapi/v1/extra-single-image"]
        SDModels["/sdapi/v1/sd-models"]
    end

    subgraph "Backends via ctypes"
        HGen["handle.generate()"]
        HSDGen["handle.sd_generate()"]
        HWsp["handle.whisper_generate()"]
        HTTS["handle.tts_generate()"]
        HEmb["handle.embeddings_generate()"]
    end

    DoPost --> PathParse

    PathParse --> APIGen
    PathParse --> APIExtraStream
    PathParse --> V1Chat
    PathParse --> V1Compl
    PathParse --> V1Embeddings
    PathParse --> V1AudioTrans
    PathParse --> V1AudioSpeech
    PathParse --> OllamaGen
    PathParse --> OllamaChat
    PathParse --> SDTxt2Img
    PathParse --> SDImg2Img
    PathParse --> SDUpscale

    APIGen --> HGen
    APIExtraStream --> HGen
    APIExtraCheck --> HGen
    APIAbort --> HGen
    APIPerf --> HGen
    APITokenCount --> HGen
    V1Chat --> HGen
    V1Compl --> HGen
    OllamaGen --> HGen
    OllamaChat --> HGen

    SDTxt2Img --> HSDGen
    SDImg2Img --> HSDGen
    SDUpscale --> HSDGen

    V1AudioTrans --> HWsp
    V1AudioSpeech --> HTTS
    V1Embeddings --> HEmb
```

### Protocols Summary

| Protocol                | HTTP Path Prefix   | Main Input Struct          | C++ Backend Function          |
|-------------------------|-------------------|---------------------------|------------------------------|
| KoboldCpp Native API    | `/api/v1/generate` | `generation_inputs`        | `handle.generate()`           |
| OpenAI Chat             | `/v1/chat/completions` | `generation_inputs`    | `handle.generate()`           |
| OpenAI Completion       | `/v1/completions`  | `generation_inputs`        | `handle.generate()`           |
| Ollama (AI chat)        | `/api/generate`, `/api/chat` | `generation_inputs`  | `handle.generate()`           |
| Stable Diffusion (Automatic1111 / Forge) | `/sdapi/v1/txt2img`, `/sdapi/v1/img2img` | `sd_generation_inputs` | `handle.sd_generate()`        |
| Whisper Speech-To-Text  | `/v1/audio/transcriptions` | `whisper_generation_inputs` | `handle.whisper_generate()`   |
| Text-To-Speech (XTTS)   | `/v1/audio/speech` | `tts_generation_inputs`    | `handle.tts_generate()`       |
| Embeddings              | `/v1/embeddings`   | `embeddings_generation_inputs` | `handle.embeddings_generate()` |

Sources: [koboldcpp.py:76-184](), [expose.h:95-215](), [expose.cpp:196-252]().

---

## Text Generation API

Most text generation APIs (native KoboldCpp, OpenAI-compatible, Ollama) converge on the same input/output structures and backend function for text completion or chat messages.

### Input Structure: `generation_inputs`

Key fields used in generation input requests:

| Field                  | Type                 | Description                                   |
|------------------------|----------------------|-----------------------------------------------|
| `seed`                 | `int`                | Random seed for generation                     |
| `prompt`               | `const char*`        | Input prompt text                              |
| `max_length`           | `int`                | Maximum number of tokens to generate           |
| `temperature`          | `float`              | Sampling temperature                           |
| `top_k`, `top_a`, `top_p` | `int`/`float`      | Sampling parameter tuning                       |
| `min_p`                | `float`              | Minimum probability threshold                   |
| `typical_p`            | `float`              | Typical sampling probability                     |
| `tfs`                  | `float`              | Tail Free Sampling parameter                     |
| `rep_pen`              | `float`              | Repetition penalty                              |
| `sampler_order`         | `samplers[KCPP_SAMPLER_MAX]` | Array specifying sampler chain order       |
| `stop_sequence`         | `const char**`       | Array of strings defines stop sequences         |
| `grammar`              | `const char*`        | Grammar string for constrained generation       |
| `logit_biases`          | `const logit_bias*`  | Token biases affecting token probabilities      |
| `reasoning_budget`      | `int`                | Budget for reasoning steps (custom usage)       |

### Output Structure: `generation_outputs`

| Field              | Type           | Description                      |
|--------------------|----------------|--------------------------------|
| `status`           | `int`          | Status code (0 success, <0 error)|
| `stopreason`       | `int` (enum)   | Reason generation stopped       |
| `prompt_tokens`    | `int`          | Number of tokens in prompt      |
| `completion_tokens`| `int`          | Number of tokens generated      |
| `text`             | `const char*`  | Generated text string           |

These structs and enums are declared in `expose.h` and provide the data contracts for all text generation calls.

The backend C++ code path is:

`handle.generate()` (ctypes call) → `expose.cpp::generate()` (line ~196) → `gpttype_generate()` in `gpttype_adapter.cpp`, which implements tokenization, inference, sampling, and detokenization [expose.h:89-155](), [expose.cpp:196-203](), [gpttype_adapter.cpp:60-160]().

---

## Image Generation API (Stable Diffusion)

The stable diffusion image generation API implements Automatic1111/Forge compatible endpoints under `/sdapi/*`.

### Input Structure: `sd_generation_inputs`

Key fields include:

| Field                | Type           | Description                               |
|----------------------|----------------|-------------------------------------------|
| `prompt`             | `const char*`  | Text prompt for image synthesis            |
| `negative_prompt`    | `const char*`  | Negative/unwanted concepts prompt          |
| `init_images`        | `const char**` | Base64 encoded init images for img2img     |
| `mask`               | `const char*`  | Base64 encoded mask for inpainting          |
| `denoising_strength` | `float`        | Strength for img2img noise                   |
| `width`, `height`    | `int`          | Output image resolution                       |
| `sample_steps`       | `int`          | Number of diffusion steps                     |
| `cfg_scale`          | `float`        | Classifier-free guidance scale                 |
| `sample_method`      | `const char*`  | Name of sampling method (e.g., "Euler a")      |

The main route handlers call `handle.sd_generate()` which invokes `expose.cpp::sd_generate()` → `sdtype_generate()` in the Stable Diffusion adapter [expose.h:189-230](), [expose.cpp:205-216]().

---

## Audio and Speech APIs

### Whisper Speech-to-Text

KoboldCpp exposes the Whisper speech recognition API compatible with OpenAI API naming:

- Endpoint: `/v1/audio/transcriptions`
- Input struct: `whisper_generation_inputs`
- Backend call: `handle.whisper_generate()` → `whispertype_generate()` in `whisper_adapter.cpp`

Input includes base64 audio data, language code, and optional prompt context [expose.h:256-265]().

### Text-to-Speech (XTTS)

Multiple TTS engines (Kokoro, Qwen3TTS, OuteTTS) are integrated:

- Endpoint: `/v1/audio/speech`
- Input struct: `tts_generation_inputs`
- Backend call: `handle.tts_generate()` → `ttstype_generate()` in `tts_adapter.cpp`

Inputs support speaker selection, cloning via custom speaker data, and synthesis parameters [expose.h:280-296]().

---

## Embeddings API

Embeddings generation is exposed via OpenAI-compatible `/v1/embeddings` endpoint:

- Input struct: `embeddings_generation_inputs`
- Backend call: `handle.embeddings_generate()` → `embeddingstype_generate()` in `embeddings_adapter.cpp`

Supports multi-modal inputs, maximum context restrictions, and embedding dimensionality requests [expose.h:300-320]().

---

## Request Handling Sequence

Incoming requests follow a strict pipeline:

```mermaid
sequenceDiagram
    participant Client
    participant HTTPServ as "HTTPServer (koboldcpp.py)"
    participant Handler as "do_POST()"
    participant Auth as "Password Check"
    participant JSONParse as "Parse JSON body"
    participant Lock as "Acquire modelbusy Lock"
    participant CTYPES as "ctypes handle.* calls"
    participant Expose as "expose.cpp API funcs"
    participant Adapter as "gpttype/sdtype/whisper/etc."

    Client->>HTTPServ: POST /v1/chat/completions + JSON
    HTTPServ->>Handler: Route request
    Handler->>Auth: Validate password if set
    Auth-->>Handler: Authorized or rejected
    Handler->>JSONParse: Deserialize JSON into input struct
    JSONParse->>Lock: Acquire modelbusy lock (serializes model access)
    Lock->>CTYPES: Call appropriate handle.*_generate()
    CTYPES->>Expose: ffi call to expose.cpp functions
    Expose->>Adapter: Dispatch to model adapter
    Adapter->>Expose: Generate tokens & text
    Expose->>CTYPES: Return generation_outputs struct
    CTYPES->>Lock: Release lock
    Lock->>Handler: Format outputs as JSON response
    Handler->>HTTPServ: Write HTTP response
    HTTPServ->>Client: 200 OK + JSON payload
```

This serialization ensures deterministic and thread-safe interaction with C++ inference backends.

Sources: [koboldcpp.py:95-114](), [expose.cpp:196-203](), [gpttype_adapter.cpp:60-160]().

---

## Multi-Request and Streaming Management

KoboldCpp supports multiple concurrent clients with a queue system:

- `requestsinqueue` tracks the number of pending requests.
- `modelbusy` lock serializes access to the backend.
- Streaming is supported: generated tokens collected incrementally in `generated_tokens`.
- Output text is safely concatenated with mutex `concat_output_mtx`.
- `generation_finished` atomic flag signals completion.

These global synchronization primitives prevent contention and allow smooth streaming responses [koboldcpp.py:120-130](), [gpttype_adapter.cpp:65-150]().

---

## Authentication and Configuration

- An optional global `password` string requires clients to authenticate [koboldcpp.py:97]().
- The main server port defaults to `5001` (`defaultport`) [koboldcpp.py:130]().
- Various global flags track server and generation states (`totalgens`, `start_time`) [koboldcpp.py:135-185]().

---

# Summary Table: API Endpoints and Protocols

| Protocol          | HTTP Path                     | Input Struct                | C++ Backend Function          | Description                          |
|-------------------|------------------------------|-----------------------------|------------------------------|------------------------------------|
| KoboldCpp Native  | `/api/v1/generate`            | `generation_inputs`          | `handle.generate()`           | Core text generation API            |
| OpenAI Chat       | `/v1/chat/completions`        | `generation_inputs`          | `handle.generate()`           | OpenAI-compatible chat completions |
| OpenAI Completion | `/v1/completions`             | `generation_inputs`          | `handle.generate()`           | OpenAI completions endpoint         |
| Ollama            | `/api/generate`, `/api/chat` | `generation_inputs`          | `handle.generate()`           | Ollama-compatible chat/generation  |
| Stable Diffusion  | `/sdapi/v1/txt2img` etc.      | `sd_generation_inputs`       | `handle.sd_generate()`        | Image generation API                |
| Whisper           | `/v1/audio/transcriptions`    | `whisper_generation_inputs` | `handle.whisper_generate()`   | Speech-to-text transcription       |
| XTTS              | `/v1/audio/speech`            | `tts_generation_inputs`      | `handle.tts_generate()`       | Text-to-speech                     |
| Embeddings        | `/v1/embeddings`              | `embeddings_generation_inputs` | `handle.embeddings_generate()` | Text embedding extraction          |

---

This comprehensive multi-protocol API design in KoboldCpp facilitates integration with existing AI platforms and tooling, exposing flexible, extensible endpoints built over a robust Python-C++ bridge and specialized model adapters.

Sources:  
[koboldcpp.py:27-130]()  
[expose.cpp:190-252]()  
[expose.h:85-210]()  
[gpttype_adapter.cpp:1-173]()  
[otherarch/sdcpp/sdtype_adapter.cpp:1-230]()

---

# Page: Router Mode and Model Management

# Router Mode and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.h](common/arg.h)
- [common/download.cpp](common/download.cpp)
- [common/download.h](common/download.h)
- [common/preset.cpp](common/preset.cpp)
- [common/preset.h](common/preset.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

</details>



This document describes KoboldCpp's router mode, a feature that allows a single server instance to manage multiple models as separate child processes. Router mode provides dynamic model loading/unloading, automatic LRU-based eviction, and transparent request proxying to the appropriate model instance.

For information about single-model operation and context management, see [Context and Memory Management](). For details on the HTTP server infrastructure, see [HTTP Server Architecture](). For API endpoint documentation, see [API Endpoints and Protocols]().

---

## Overview and Use Cases

Router mode is activated when the server is started **without** a model path. Instead of loading a model directly, the router server manages a registry of available models and spawns child server instances on demand.

**Key capabilities:**
- Load/unload models dynamically via HTTP API.
- Run multiple models simultaneously (up to `--models-max` limit) [tools/server/server-models.h:130-131]().
- Automatic LRU eviction when capacity is reached [tools/server/server-models.cpp:495-526]().
- Transparent request proxying based on model name [tools/server/server-models.cpp:767-796]().
- Support for model aliases and tags for flexible routing [tools/server/server-models.h:75-76]().
- Preset-based configuration with cascading inheritance [common/preset.h:19-48]().

**Typical use cases:**
- API services that need to serve multiple models.
- Development environments requiring quick model switching.
- Memory-constrained systems that cannot keep all models loaded.
- Multi-tenant deployments with per-user or per-task model selection.

Sources: [tools/server/server-models.h:130-131](), [tools/server/server-models.cpp:495-526](), [tools/server/server-models.cpp:767-796](), [tools/server/server-models.h:75-76](), [common/preset.h:19-48]()

---

## Architecture Overview

Title: Router Mode Request Flow and Model Management
```mermaid
graph TB
    subgraph "Router Server Process"
        HTTP["server_http_context<br/>(port 5000)"]
        Routes["server_routes<br/>API endpoints"]
        ModelsRoutes["server_models_routes<br/>Router-specific handlers"]
        Models["server_models<br/>Model Registry & Lifecycle"]
        Mapping["mapping<br/>std::map&lt;name, instance_t&gt;"]
        Monitor["server_monitor<br/>Child Process I/O"]
    end
    
    subgraph "Model Sources"
        Cache["Cached Models<br/>HF Cache Directory"]
        LocalDir["Local Directory<br/>--models-dir path"]
        Presets["Preset File<br/>--models-preset INI"]
    end
    
    subgraph "Child Server Instances"
        Child1["Child Process 1<br/>Model: llama3<br/>Port: 50001"]
        Child2["Child Process 2<br/>Model: mistral<br/>Port: 50002"]
        ChildN["Child Process N<br/>Model: phi3<br/>Port: 5000N"]
    end
    
    subgraph "Clients"
        Client["HTTP Client"]
    end
    
    Client -->|"POST /v1/chat/completions<br/>model: llama3"| HTTP
    HTTP --> Routes
    Routes -->|"Router mode?"| ModelsRoutes
    ModelsRoutes --> Models
    Models --> Mapping
    
    Cache --> Models
    LocalDir --> Models
    Presets --> Models
    
    Models -->|"Spawn & Monitor"| Child1
    Models -->|"Spawn & Monitor"| Child2
    Models -->|"Spawn & Monitor"| ChildN
    
    ModelsRoutes -->|"HTTP Proxy<br/>server_http_proxy"| Child1
    Monitor --> Models
    Child1 -- stdout/stderr --> Monitor
    Child1 -- stdin --> Monitor
```

The router server operates as a coordinator that never loads models itself. Instead, it maintains a registry of available models (`server_models::mapping`) and spawns child server processes on demand [tools/server/server-models.h:130-131](). Each child process is a full `llama-server` instance running on a dynamically allocated port.

When a client request arrives with a model name, the router:
1. Validates the model exists in the registry.
2. Ensures the model is loaded (spawning child process if needed) [tools/server/server-models.cpp:741-765]().
3. Proxies the HTTP request to the child's port via `proxy_request` [tools/server/server-models.cpp:767-796]().
4. Streams the response back to the client.

A `server_monitor` thread is responsible for watching the output of all child processes and handling inter-process communication, such as state updates and graceful shutdown commands [tools/server/server-models.cpp:61-70]().

Sources: [tools/server/server-models.h:130-131](), [tools/server/server-models.cpp:741-796](), [tools/server/server-models.cpp:61-70]()

---

## Model Sources and Discovery

The router loads model configurations from three sources, merged with cascading precedence:

### Model Source Priority

1. **Cached Models** (lowest priority)
   - Location: HuggingFace cache directory (e.g., `~/.cache/huggingface/hub`).
   - Auto-populated when models are accessed via HuggingFace URLs [common/download.cpp:104-112]().

2. **Local Models** (medium priority)
   - Location: Specified by `--models-dir <path>` [tools/server/tests/utils.py:179]().
   - Scans directory for `.gguf` files and generates presets.

3. **Custom Presets** (highest priority)
   - Location: Specified by `--models-preset <ini-file>` [tools/server/tests/utils.py:182]().
   - Loaded via `common_preset_context` [common/preset.h:54-67]().

Title: Preset Loading and Merging Pipeline
```mermaid
graph TB
    subgraph "Preset Loading & Merging"
        Cache["common_presets::load_from_cache()<br/>Cached models"]
        LocalDir["common_presets::load_from_models_dir()<br/>--models-dir Scanning"]
        CustomINI["common_presets::load_from_ini()<br/>--models-preset INI Parsing"]
        Global["common_preset<br/>[_global] section"]
        
        Merge["common_preset_context::cascade()<br/>1. Start with cached<br/>2. Override with local<br/>3. Apply custom<br/>4. Apply CLI base_preset"]
        
        FinalPresets["server_model_meta<br/>preset member"]
        AddModel["server_models::add_model()<br/>Create instance_t"]
        Registry["server_models::mapping<br/>std::map&lt;name, instance_t&gt;"]
    end
    
    Cache --> Merge
    LocalDir --> Merge
    CustomINI --> Merge
    Global --> Merge
    
    Merge --> FinalPresets
    FinalPresets --> AddModel
    AddModel --> Registry
```

### Preset Merging Rules

The merging follows this sequence:
1. Load all sources independently.
2. Apply `[_global]` section to each source.
3. Apply CLI `base_preset` (from router server's command-line args) [common/preset.h:86-87]().
4. Reserved args are stripped: `--model`, `--host`, `--port`, `--alias`, etc., to prevent child process conflicts [common/preset.cpp:44-76]().

Sources: [common/download.cpp:104-112](), [tools/server/tests/utils.py:179](), [tools/server/tests/utils.py:182](), [common/preset.h:54-67](), [common/preset.h:86-87](), [common/preset.cpp:44-76]()

---

## Model Lifecycle and State Management

### State Machine

Title: Model Instance State Transitions
```mermaid
stateDiagram-v2
    [*] --> UNLOADED
    UNLOADED --> LOADING: load()
    LOADING --> LOADED: Child reports ready (CMD_CHILD_TO_ROUTER_STATE)
    LOADING --> UNLOADED: Spawn failed or Child exits with error
    LOADED --> UNLOADED: unload() or Child exits
    LOADED --> SLEEPING: Child reports sleeping (CMD_CHILD_TO_ROUTER_STATE)
    SLEEPING --> LOADED: Child reports loaded (CMD_CHILD_TO_ROUTER_STATE)
    
    note right of UNLOADED
        exit_code == 0: Clean shutdown
        exit_code != 0: Failed state
    end note
```

The `server_model_status` enum defines several states [tools/server/server-models.h:31-39]():
- `SERVER_MODEL_STATUS_DOWNLOADING`: Model file is being downloaded.
- `SERVER_MODEL_STATUS_DOWNLOADED`: Model file is available locally.
- `SERVER_MODEL_STATUS_UNLOADED`: Not running.
- `SERVER_MODEL_STATUS_LOADING`: Child process spawning.
- `SERVER_MODEL_STATUS_LOADED`: Child running and accepting requests.
- `SERVER_MODEL_STATUS_SLEEPING`: Child context suspended.

### Model Metadata Structure

The `server_model_meta` struct tracks the configuration and runtime status of each model [tools/server/server-models.h:73-89](). Key members include:
- `source`: Origin of the model (preset, models_dir, cache) [tools/server/server-models.h:74]().
- `preset`: Configuration from the preset system [tools/server/server-models.h:75]().
- `port`: Dynamically allocated port for the child instance [tools/server/server-models.h:78]().
- `last_used`: Timestamp for LRU eviction [tools/server/server-models.h:80]().
- `exit_code`: Process exit code for debugging failures [tools/server/server-models.h:83]().
- `multimodal`: Multimodal capabilities of the model [tools/server/server-models.h:87]().

Sources: [tools/server/server-models.h:31-39](), [tools/server/server-models.h:73-89]()

---

## Child Process Spawning and Monitoring

### Spawning Process

When `server_models::load()` is called [tools/server/server-models.cpp:528-680]():

1. **Port Allocation**: A free ephemeral port is obtained.
2. **Argument Rendering**: `meta.update_args()` generates CLI args, binding the child to `127.0.0.1` [tools/server/server-models.cpp:150-159]().
3. **Subprocess Creation**: The server binary is executed as a child process using `server_subproc::create_ex` [tools/server/server-models.cpp:564-575]().
4. **Monitoring**: A dedicated `server_monitor` thread is spawned to manage the child's lifecycle and I/O [tools/server/server-models.cpp:61-70]().

Title: Child Process Lifecycle Sequence
```mermaid
sequenceDiagram
    participant Router as Router Server
    participant Models as server_models
    participant Child as Child Process
    participant Monitor as server_monitor
    
    Router->>Models: load("llama3")
    Models->>Models: unload_lru() if at capacity
    Models->>server_model_meta: update_args(ctx_preset, bin_path)
    Models->>Child: server_subproc::create_ex(args, env)
    Models->>Monitor: watch(name, shared_ptr<server_subproc>, mode, port)
    
    activate Monitor
    Child->>Child: Initialize model
    Child->>Monitor: stdout: CMD_CHILD_TO_ROUTER_STATE:{"status":"loaded"}
    Monitor->>Models: handle_child_state(name, line)
    Models->>Models: update_status(LOADED, 0)
    Models->>Router: cv.notify_all()
    
    Note over Child,Monitor: Child runs until unload signal
    
    Router->>Models: unload("llama3")
    Monitor->>Child: stdin: CMD_ROUTER_TO_CHILD_EXIT
    Child->>Child: Graceful shutdown
    Child->>Monitor: Process exits
    Monitor->>Models: update_status(UNLOADED, exit_code)
    deactivate Monitor
```

### Communication Protocol

The router and child processes communicate via stdin/stdout using specific command strings [tools/server/server-models.cpp:45-47]():

| Direction | Channel | Format | Purpose |
|-----------|---------|--------|---------|
| Router → Child | stdin | `CMD_ROUTER_TO_CHILD_EXIT` | Initiate graceful shutdown [tools/server/server-models.cpp:49-54]() |
| Child → Router | stdout | `CMD_CHILD_TO_ROUTER_STATE: <json>` | Report child's state (e.g., loaded, sleeping, downloading progress) [tools/server/server-models.cpp:185-188]() |

Sources: [tools/server/server-models.cpp:45-47](), [tools/server/server-models.cpp:49-54](), [tools/server/server-models.cpp:185-188](), [tools/server/server-models.cpp:528-680](), [tools/server/server-models.cpp:61-70]()

---

## LRU Eviction and Capacity Management

The `--models-max` flag limits concurrent loaded models. When the limit is reached, the least recently used (LRU) model is automatically unloaded via `unload_lru()` [tools/server/server-models.cpp:495-526]().

### LRU Logic
- **Timestamping**: `last_used` is updated on `load()` and every proxied POST request [tools/server/server-models.cpp:793-795]().
- **Eviction Candidate**: The model with the minimum `last_used` value that is currently `LOADED` or `LOADING` is selected [tools/server/server-models.cpp:506-515]().
- **Autoloading**: If `--models-autoload` is enabled, the router will automatically trigger a `load()` if a request targets an unloaded model [tools/server/server-models.cpp:741-765]().

Sources: [tools/server/server-models.cpp:495-526](), [tools/server/server-models.cpp:741-765](), [tools/server/server-models.cpp:793-795]()

---

## Request Routing and Proxying

### Model Name Resolution

The router extracts the model name from the HTTP request and resolves it against canonical names and aliases [tools/server/server-models.cpp:186-208](). The `server_models::get_meta()` function performs this lookup.

Title: Model Name Resolution and Routing
```mermaid
graph TB
    Request["HTTP Request<br/>model: 'gpt-4'"]
    ExtractName["Extract model name"]
    GetMeta["server_models::get_meta(model_name)"]
    CheckPrimary{"Primary name<br/>in mapping?"}
    CheckAliases{"Alias in any<br/>instance.aliases?"}
    Resolve["Resolve to<br/>canonical name"]
    ValidateStatus{"status == LOADED?"}
    Autoload{"--no-models-autoload<br/>is false?"}
    LoadWait["ensure_model_ready()<br/>load() + wait"]
    ProxyReq["proxy_request()<br/>Forward to child port"]
    Error400["Return 400:<br/>Model not found/loaded"]
    
    Request --> ExtractName
    ExtractName --> GetMeta
    GetMeta --> CheckPrimary
    CheckPrimary -->|"Yes"| Resolve
    CheckPrimary -->|"No"| CheckAliases
    CheckAliases -->|"Yes"| Resolve
    CheckAliases -->|"No"| Error400
    Resolve --> ValidateStatus
    ValidateStatus -->|"Yes"| ProxyReq
    ValidateStatus -->|"No"| Autoload
    Autoload -->|"Yes"| LoadWait
    Autoload -->|"No"| Error400
    LoadWait --> ValidateStatus
```

### HTTP Proxy Implementation

The `server_http_proxy` class handles the low-level forwarding of requests to the child instances [tools/server/server-models.h:195-205](). It forwards headers and body, then streams the response back to the client. The `conv_model_tracker` within `server_models` helps track conversation IDs to ensure streaming requests are routed to the correct child instance [tools/server/server-models.h:149-175]().

Sources: [tools/server/server-models.cpp:186-208](), [tools/server/server-models.cpp:767-796](), [tools/server/server-models.h:195-205](), [tools/server/server-models.h:149-175]()

---

## Router HTTP API Reference

The router exposes management endpoints that are handled by `server_models_routes` [tools/server/server-models.h:164-189]().

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/props` | GET | Returns router metadata or proxied model props [tools/server/server-models.cpp:880-901](). |
| `/models` | GET | Lists all available models and their status [tools/server/server-models.cpp:944-983](). |
| `/models/load` | POST | Manually loads a specific model [tools/server/server-models.cpp:926-942](). |
| `/models/unload` | POST | Manually unloads a specific model [tools/server/server-models.cpp:985-997](). |

Sources: [tools/server/server-models.cpp:880-997](), [tools/server/server-models.h:164-189]()

---

# Page: Web UI (KoboldAI Lite)

# Web UI (KoboldAI Lite)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/create-new-issue.md](.github/ISSUE_TEMPLATE/create-new-issue.md)
- [embd_res/kcpp_docs.embd](embd_res/kcpp_docs.embd)
- [embd_res/kcpp_sdui.embd](embd_res/kcpp_sdui.embd)
- [embd_res/klite.embd](embd_res/klite.embd)
- [expose.cpp](expose.cpp)
- [expose.h](expose.h)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [koboldcpp.py](koboldcpp.py)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/acestep/backend.h](otherarch/acestep/backend.h)
- [otherarch/acestep/bpe.h](otherarch/acestep/bpe.h)
- [otherarch/acestep/debug.h](otherarch/acestep/debug.h)
- [otherarch/acestep/gguf_weights.h](otherarch/acestep/gguf_weights.h)
- [otherarch/acestep/quantize-acestep.cpp](otherarch/acestep/quantize-acestep.cpp)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)

</details>



The KoboldAI Lite web interface is a high-performance single-page application (SPA) bundled with KoboldCpp. It provides a modern chat-based UI for interacting with Large Language Models (LLMs) and multi-modal engines. Built using **Svelte 5**, it leverages reactive state management (runes), real-time streaming via Server-Sent Events (SSE), and persistent client-side storage via IndexedDB.

**Scope**: This page covers the frontend web application architecture, component structure, state management, and UI features. For the Python server that serves this UI, see [Python Orchestration Layer](#2.1). For the C++ inference engine, see [C++ Core and Model Adapters](#2.2).

## Architecture Overview

The web UI follows a decoupled architecture where UI components interact with reactive stores, which in turn utilize stateless services to communicate with the KoboldCpp backend.

### System Components Diagram

```mermaid
graph TB
    subgraph "Browser (Client-Side Application)"
        subgraph "UI Layer (Svelte Components)"
            ChatScreen["ChatScreen.svelte<br/>Main Layout"]
            ChatMessages["ChatMessages.svelte<br/>Message List"]
            ChatForm["ChatForm.svelte<br/>Input & Attachments"]
            ChatSettings["ChatSettings.svelte<br/>Configuration Tabs"]
        end
        
        subgraph "Reactive State Layer (Stores)"
            chatStore["chatStore<br/>chat.svelte.ts"]
            convStore["conversationsStore<br/>conversations.svelte.ts"]
            settingsStore["settingsStore<br/>settings.svelte.ts"]
            modelsStore["modelsStore<br/>models.svelte.ts"]
        end
        
        subgraph "Service Layer (Stateless)"
            ChatService["ChatService<br/>SSE & API Logic"]
            DBService["DatabaseService<br/>Dexie/IndexedDB"]
            ParamSync["ParameterSyncService<br/>Server Default Sync"]
        end
    end
    
    subgraph "KoboldCpp Backend"
        API[":5001/api/v1"]
        Static["/ (Embedded UI)"]
    end
    
    ChatScreen --> ChatMessages
    ChatScreen --> ChatForm
    ChatMessages --> chatStore
    ChatForm --> chatStore
    
    chatStore --> ChatService
    chatStore --> convStore
    convStore --> DBService
    settingsStore --> ParamSync
    
    ChatService --> API
    ParamSync --> API
    Static -.-> ChatScreen
```

**Key Architectural Principles:**
1.  **Svelte 5 Runes**: Utilizes `$state`, `$derived`, and `$effect` for fine-grained reactivity [tools/server/webui/src/lib/stores/chat.svelte.ts:54-75]().
2.  **Embedded Deployment**: The UI is compiled and embedded into the KoboldCpp binary as compressed resources (`klite.embd`, `kcpp_sdui.embd`) [koboldcpp.py:153-161]().
3.  **Local-First Persistence**: Conversations are stored in IndexedDB using `DatabaseService`, allowing for branching histories and session persistence without server-side database requirements [tools/server/webui/src/lib/stores/conversations.svelte.ts:1-20]().

**Sources**: [tools/server/webui/src/lib/stores/chat.svelte.ts:1-20](), [koboldcpp.py:153-161](), [tools/server/webui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte:1-50]()

## State Management System

### Chat Store (`chatStore`)

The `chatStore` manages the lifecycle of generation requests, streaming states, and processing feedback. It uses `SvelteMap` to track states across multiple concurrent conversations.

| State Property | Type | Description |
| :--- | :--- | :--- |
| `activeProcessingState` | `ApiProcessingState \| null` | Current token/s and prompt progress for the active chat [tools/server/webui/src/lib/stores/chat.svelte.ts:55]() |
| `currentResponse` | `string` | The live-accumulating text from the SSE stream [tools/server/webui/src/lib/stores/chat.svelte.ts:56]() |
| `chatStreamingStates` | `SvelteMap<string, State>` | Per-conversation tracking of response content and message IDs [tools/server/webui/src/lib/stores/chat.svelte.ts:60]() |
| `abortControllers` | `SvelteMap<string, AbortController>` | Mapping of conversation IDs to controllers for stopping generation [tools/server/webui/src/lib/stores/chat.svelte.ts:61]() |

**Generation Flow Logic:**
1.  **Initialization**: `sendMessage()` creates a new message entry in `conversationsStore` and sets `isLoading` to true [tools/server/webui/src/lib/stores/chat.svelte.ts:250-300]().
2.  **Streaming**: `ChatService.streamChatCompletion()` is called. As chunks arrive, `setChatStreaming()` updates the reactive `currentResponse` [tools/server/webui/src/lib/stores/chat.svelte.ts:86-90]().
3.  **Completion**: The `onComplete` callback persists the final text to IndexedDB and clears the streaming state [tools/server/webui/src/lib/stores/chat.svelte.ts:91-94]().

**Sources**: [tools/server/webui/src/lib/stores/chat.svelte.ts:54-134](), [tools/server/webui/src/lib/services/chat.service.ts]()

### Reactive State Synchronization

The UI implements an LRU (Least Recently Used) cache for conversation states to manage memory in long-running sessions.

```mermaid
sequenceDiagram
    participant UI as ChatScreen
    participant CS as chatStore
    participant CONV as conversationsStore
    
    UI->>CONV: switchConversation(id)
    CONV->>CONV: loadMessagesFromDB(id)
    CONV->>CS: syncLoadingStateForChat(id)
    Note over CS: Check chatStreamingStates Map
    CS->>UI: Update currentResponse (Reactive)
    CS->>CS: touchConversationState(id)
    Note over CS: If count > MAX_INACTIVE_STATES, evict oldest
```

**Sources**: [tools/server/webui/src/lib/stores/chat.svelte.ts:98-111](), [tools/server/webui/src/lib/constants/chat.ts:37-40]()

## Component Hierarchy & UI Logic

### Chat Interface Components

The interface is divided into modular components that use Svelte context to share actions (e.g., delete, edit, regenerate) without prop drilling.

*   **ChatScreen**: Orchestrates the header, message list, and input form. It manages global events like file drag-and-drop [tools/server/webui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte:152-202]().
*   **ChatMessages**: A virtualization-friendly list that renders individual `ChatMessage` components. It sets the `ChatActionsContext` [tools/server/webui/src/lib/components/app/chat/ChatMessages/ChatMessages.svelte:21-82]().
*   **ChatMessageAssistant**: Handles advanced rendering for model outputs, including **Reasoning Blocks** (parsed from `<think>` or `<REASONING>` tags) and live performance statistics [tools/server/webui/src/lib/components/app/chat/ChatMessages/ChatMessageAssistant.svelte:58-102]().

### Processing Feedback

The UI provides granular feedback during prompt evaluation and generation using the `useProcessingState` hook.

| Metric | Source | Logic |
| :--- | :--- | :--- |
| **Prompt ETA** | `promptProgress` | `(total - processed) / (processed / time_ms)` |
| **Generation T/s** | `timings` | `predicted_n / (predicted_ms / 1000)` |
| **Cache Status** | `promptProgress` | Displays "Cached" if tokens were reused from KV cache |

**Sources**: [tools/server/webui/src/lib/components/app/chat/ChatMessages/ChatMessageAssistant.svelte:355-372](), [tools/server/webui/src/lib/types/chat.d.ts:43-46]()

## Configuration & Parameter Sync

### Settings Store

The `settingsStore` manages user preferences and generation parameters. It implements a multi-layer merge strategy:
1.  **Hardcoded Defaults**: Base values in `settings-config.ts`.
2.  **Server Defaults**: Fetched from the KoboldCpp `/props` endpoint [tools/server/webui/src/lib/services/parameter-sync.service.ts]().
3.  **User Overrides**: Values modified by the user and saved to `localStorage`.

### Parameter Sync Service

The `ParameterSyncService` ensures the UI stays in sync with the backend's capabilities (e.g., context size limits, available samplers).

```mermaid
graph LR
    subgraph "Parameter Logic"
        Sync["ParameterSyncService"]
        Store["settingsStore"]
        API["/api/v1/model/props"]
    end
    
    API -->|"JSON Props"| Sync
    Sync -->|"Update Defaults"| Store
    Store -->|"Check Source"| Indicator["ParameterSourceIndicator"]
    
    Indicator -->|"Modified"| UI["Show Reset Button"]
    Indicator -->|"Default"| UI["Hide Reset Button"]
```

**Sources**: [tools/server/webui/src/lib/services/parameter-sync.service.ts](), [tools/server/webui/src/lib/components/app/chat/ChatSettings/ChatSettingsFields.svelte:23-96]()

## Multi-Modal Integration

### File Handling Pipeline

KoboldAI Lite supports images (Vision), audio (Speech-to-Text), and text files.

1.  **Detection**: `filterFilesByModalities` checks the current model's capabilities (`hasVisionModality`, `hasAudioModality`) [tools/server/webui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte:123-140]().
2.  **Processing**: Files are converted to Base64 or raw text and stored in the `extra` field of a `DatabaseMessage` [tools/server/webui/src/lib/types/database.d.ts]().
3.  **Submission**: Images are sent to the `/api/v1/generate` endpoint as an array of Base64 strings, which the backend then processes via `clip.cpp` or `llava.cpp` [gpttype_adapter.cpp:112-120]().

**Sources**: [tools/server/webui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte:266-309](), [gpttype_adapter.cpp:112-120]()

## Embedded Resources

The Web UI is distributed in several forms within the KoboldCpp ecosystem, embedded as compressed resources:

1.  **KoboldAI Lite (Legacy)**: The original single-file HTML UI, embedded as `klite.embd` and `klite.embd.gz`. This is the classic KoboldAI Lite interface [koboldcpp.py:169-170](), [embd_res/klite.embd:1-20]().
2.  **Stable UI (Svelte)**: The modern, reactive Svelte-based UI, embedded as `kcpp_sdui.embd` and `kcpp_sdui.embd.gz`. This is the primary UI described in this page [koboldcpp.py:173-174](), [embd_res/kcpp_sdui.embd:1-10]().
3.  **Music UI**: A dedicated interface for music generation, embedded as `embedded_musicui` and `embedded_musicui_gz` [koboldcpp.py:176-177](). This UI interacts with the `musictype_generate` function exposed via `model_adapter.h` [model_adapter.h:131]() and implemented in `musictype_adapter.cpp`.
4.  **Docs UI**: An embedded API documentation interface, available as `embedded_kcpp_docs` and `embedded_kcpp_docs_gz` [koboldcpp.py:171-172](), [embd_res/kcpp_docs.embd:1-10](). This provides a convenient way to view the API schema directly from the running server.

For details on the Svelte-based `llama.cpp` WebUI, see [llama.cpp Svelte WebUI (tools/ui)](#8.4.1).

**Sources**: [koboldcpp.py:169-177](), [embd_res/klite.embd:1-20](), [embd_res/kcpp_sdui.embd:1-10](), [embd_res/kcpp_docs.embd:1-10](), [model_adapter.h:131]()

---

# Page: llama.cpp Svelte WebUI (tools/ui)

# llama.cpp Svelte WebUI (tools/ui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embd_res/lcpp.gz.embd](embd_res/lcpp.gz.embd)
- [tools/ui/.env.example](tools/ui/.env.example)
- [tools/ui/.gitignore](tools/ui/.gitignore)
- [tools/ui/.storybook/main.ts](tools/ui/.storybook/main.ts)
- [tools/ui/package-lock.json](tools/ui/package-lock.json)
- [tools/ui/package.json](tools/ui/package.json)
- [tools/ui/pwa-assets-dark.config.ts](tools/ui/pwa-assets-dark.config.ts)
- [tools/ui/pwa-assets.config.ts](tools/ui/pwa-assets.config.ts)
- [tools/ui/src/app.css](tools/ui/src/app.css)
- [tools/ui/src/app.d.ts](tools/ui/src/app.d.ts)
- [tools/ui/src/lib/components/app/chat/ChatAttachments/ChatAttachmentsList/ChatAttachmentsListItem/ChatAttachmentsListItem.svelte](tools/ui/src/lib/components/app/chat/ChatAttachments/ChatAttachmentsList/ChatAttachmentsListItem/ChatAttachmentsListItem.svelte)
- [tools/ui/src/lib/components/app/chat/ChatAttachments/ChatAttachmentsList/ChatAttachmentsListItem/ChatAttachmentsListItemThumbnailImage.svelte](tools/ui/src/lib/components/app/chat/ChatAttachments/ChatAttachmentsList/ChatAttachmentsListItem/ChatAttachmentsListItemThumbnailImage.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatForm.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatForm.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddReasoningSubmenu.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddReasoningSubmenu.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddSheet.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddSheet.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddToolsSubmenu.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddToolsSubmenu.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionsAdd.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionsAdd.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormPickers/ChatFormPickerMcpPrompts/ChatFormPickerMcpPrompts.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormPickers/ChatFormPickerMcpPrompts/ChatFormPickerMcpPrompts.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessage.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessage.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageAssistant/ChatMessageAssistant.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageAssistant/ChatMessageAssistant.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlock.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlock.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockEditFile.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockEditFile.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockGetInfo.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockGetInfo.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockReadFile.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockReadFile.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockReadMedia.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockReadMedia.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockWriteFile.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockWriteFile.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageUser/ChatMessageUserBubble.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageUser/ChatMessageUserBubble.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageAgenticContent.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageAgenticContent.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessages.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessages.svelte)
- [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte](tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte)
- [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreenActionScrollDown.svelte](tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreenActionScrollDown.svelte)
- [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreenGreeting.svelte](tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreenGreeting.svelte)
- [tools/ui/src/lib/components/app/chat/index.ts](tools/ui/src/lib/components/app/chat/index.ts)
- [tools/ui/src/lib/components/app/content/CollapsibleContentBlock.svelte](tools/ui/src/lib/components/app/content/CollapsibleContentBlock.svelte)
- [tools/ui/src/lib/components/app/content/CollapsibleTerminalBlock.svelte](tools/ui/src/lib/components/app/content/CollapsibleTerminalBlock.svelte)
- [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte](tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte)
- [tools/ui/src/lib/components/app/content/MarkdownContent/markdown-content.css](tools/ui/src/lib/components/app/content/MarkdownContent/markdown-content.css)
- [tools/ui/src/lib/components/app/content/MarkdownContent/markdown-handlers.ts](tools/ui/src/lib/components/app/content/MarkdownContent/markdown-handlers.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/markdown-processor.ts](tools/ui/src/lib/components/app/content/MarkdownContent/markdown-processor.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/markdown-utils.ts](tools/ui/src/lib/components/app/content/MarkdownContent/markdown-utils.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/code-block-utils.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/code-block-utils.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-code-blocks.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-code-blocks.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-mermaid-blocks.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-mermaid-blocks.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-svg-blocks.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-svg-blocks.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/mermaid-pre.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/mermaid-pre.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/pre-transform.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/pre-transform.ts)
- [tools/ui/src/lib/components/app/content/MermaidPreview.svelte](tools/ui/src/lib/components/app/content/MermaidPreview.svelte)
- [tools/ui/src/lib/components/app/content/SyntaxHighlightedCode.svelte](tools/ui/src/lib/components/app/content/SyntaxHighlightedCode.svelte)
- [tools/ui/src/lib/components/app/dialogs/DialogMcpServerAddNew.svelte](tools/ui/src/lib/components/app/dialogs/DialogMcpServerAddNew.svelte)
- [tools/ui/src/lib/components/app/dialogs/DialogModelNotAvailable.svelte](tools/ui/src/lib/components/app/dialogs/DialogModelNotAvailable.svelte)
- [tools/ui/src/lib/components/app/mcp/McpServerCard/McpServerCard.svelte](tools/ui/src/lib/components/app/mcp/McpServerCard/McpServerCard.svelte)
- [tools/ui/src/lib/components/app/mcp/McpServerCard/McpServerCardEditForm.svelte](tools/ui/src/lib/components/app/mcp/McpServerCard/McpServerCardEditForm.svelte)
- [tools/ui/src/lib/components/app/mcp/McpServerForm.svelte](tools/ui/src/lib/components/app/mcp/McpServerForm.svelte)
- [tools/ui/src/lib/components/app/models/ModelLoadHighlight.svelte](tools/ui/src/lib/components/app/models/ModelLoadHighlight.svelte)
- [tools/ui/src/lib/components/app/models/ModelsSelectorDropdown.svelte](tools/ui/src/lib/components/app/models/ModelsSelectorDropdown.svelte)
- [tools/ui/src/lib/components/app/models/ModelsSelectorOption.svelte](tools/ui/src/lib/components/app/models/ModelsSelectorOption.svelte)
- [tools/ui/src/lib/components/app/models/ModelsSelectorSheet.svelte](tools/ui/src/lib/components/app/models/ModelsSelectorSheet.svelte)
- [tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigation.svelte](tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigation.svelte)
- [tools/ui/src/lib/components/app/settings/SettingsChat/SettingsChatToolsTab.svelte](tools/ui/src/lib/components/app/settings/SettingsChat/SettingsChatToolsTab.svelte)
- [tools/ui/src/lib/components/app/settings/SettingsMcpServers.svelte](tools/ui/src/lib/components/app/settings/SettingsMcpServers.svelte)
- [tools/ui/src/lib/constants/agentic.constants.ts](tools/ui/src/lib/constants/agentic.constants.ts)
- [tools/ui/src/lib/constants/index.ts](tools/ui/src/lib/constants/index.ts)
- [tools/ui/src/lib/constants/supported-file-types.constants.ts](tools/ui/src/lib/constants/supported-file-types.constants.ts)
- [tools/ui/src/lib/enums/chat.enums.ts](tools/ui/src/lib/enums/chat.enums.ts)
- [tools/ui/src/lib/enums/files.enums.ts](tools/ui/src/lib/enums/files.enums.ts)
- [tools/ui/src/lib/enums/index.ts](tools/ui/src/lib/enums/index.ts)
- [tools/ui/src/lib/enums/keyboard.enums.ts](tools/ui/src/lib/enums/keyboard.enums.ts)
- [tools/ui/src/lib/enums/reasoning-effort.enums.ts](tools/ui/src/lib/enums/reasoning-effort.enums.ts)
- [tools/ui/src/lib/enums/ui.enums.ts](tools/ui/src/lib/enums/ui.enums.ts)
- [tools/ui/src/lib/hooks/use-auto-scroll.svelte.ts](tools/ui/src/lib/hooks/use-auto-scroll.svelte.ts)
- [tools/ui/src/lib/hooks/use-chat-form-pickers.svelte.ts](tools/ui/src/lib/hooks/use-chat-form-pickers.svelte.ts)
- [tools/ui/src/lib/hooks/use-keyboard-shortcuts.svelte.ts](tools/ui/src/lib/hooks/use-keyboard-shortcuts.svelte.ts)
- [tools/ui/src/lib/hooks/use-models-selector.svelte.ts](tools/ui/src/lib/hooks/use-models-selector.svelte.ts)
- [tools/ui/src/lib/hooks/use-reasoning-menu.svelte.ts](tools/ui/src/lib/hooks/use-reasoning-menu.svelte.ts)
- [tools/ui/src/lib/hooks/use-tools-panel.svelte.ts](tools/ui/src/lib/hooks/use-tools-panel.svelte.ts)
- [tools/ui/src/lib/services/chat.service.ts](tools/ui/src/lib/services/chat.service.ts)
- [tools/ui/src/lib/services/mcp.service.ts](tools/ui/src/lib/services/mcp.service.ts)
- [tools/ui/src/lib/services/migration.service.ts](tools/ui/src/lib/services/migration.service.ts)
- [tools/ui/src/lib/services/models.service.ts](tools/ui/src/lib/services/models.service.ts)
- [tools/ui/src/lib/stores/agentic/index.svelte.ts](tools/ui/src/lib/stores/agentic/index.svelte.ts)
- [tools/ui/src/lib/stores/tools.svelte.ts](tools/ui/src/lib/stores/tools.svelte.ts)
- [tools/ui/src/lib/types/api.d.ts](tools/ui/src/lib/types/api.d.ts)
- [tools/ui/src/lib/types/chat.d.ts](tools/ui/src/lib/types/chat.d.ts)
- [tools/ui/src/lib/types/index.ts](tools/ui/src/lib/types/index.ts)
- [tools/ui/src/lib/types/mcp.d.ts](tools/ui/src/lib/types/mcp.d.ts)
- [tools/ui/src/lib/types/models.d.ts](tools/ui/src/lib/types/models.d.ts)
- [tools/ui/src/lib/types/reasoning.ts](tools/ui/src/lib/types/reasoning.ts)
- [tools/ui/src/lib/types/tools.d.ts](tools/ui/src/lib/types/tools.d.ts)
- [tools/ui/src/lib/utils/branching.ts](tools/ui/src/lib/utils/branching.ts)
- [tools/ui/src/lib/utils/cap-img-size.ts](tools/ui/src/lib/utils/cap-img-size.ts)
- [tools/ui/src/lib/utils/file-type.ts](tools/ui/src/lib/utils/file-type.ts)
- [tools/ui/src/lib/utils/formatters.ts](tools/ui/src/lib/utils/formatters.ts)
- [tools/ui/src/lib/utils/heic-to-jpeg.ts](tools/ui/src/lib/utils/heic-to-jpeg.ts)
- [tools/ui/src/lib/utils/index.ts](tools/ui/src/lib/utils/index.ts)
- [tools/ui/src/lib/utils/jpeg-orientation.ts](tools/ui/src/lib/utils/jpeg-orientation.ts)
- [tools/ui/src/lib/utils/mcp.ts](tools/ui/src/lib/utils/mcp.ts)
- [tools/ui/src/lib/utils/process-uploaded-files.ts](tools/ui/src/lib/utils/process-uploaded-files.ts)
- [tools/ui/src/lib/utils/progress.ts](tools/ui/src/lib/utils/progress.ts)
- [tools/ui/src/routes/(chat)/+page.svelte](tools/ui/src/routes/(chat)/+page.svelte)
- [tools/ui/src/routes/(chat)/chat/[id]/+page.svelte](tools/ui/src/routes/(chat)/chat/[id]/+page.svelte)
- [tools/ui/src/routes/+layout.svelte](tools/ui/src/routes/+layout.svelte)
- [tools/ui/tests/client/cap-img-size.svelte.test.ts](tools/ui/tests/client/cap-img-size.svelte.test.ts)
- [tools/ui/tests/client/components/ChatFormPickersHarness.svelte](tools/ui/tests/client/components/ChatFormPickersHarness.svelte)
- [tools/ui/tests/stories/ModelsSelector.stories.svelte](tools/ui/tests/stories/ModelsSelector.stories.svelte)
- [tools/ui/tests/stories/SidebarNavigation.stories.svelte](tools/ui/tests/stories/SidebarNavigation.stories.svelte)
- [tools/ui/tests/stories/a11y/ChatScreenForm.a11y.stories.svelte](tools/ui/tests/stories/a11y/ChatScreenForm.a11y.stories.svelte)
- [tools/ui/tests/unit/classify-tool-result.test.ts](tools/ui/tests/unit/classify-tool-result.test.ts)
- [tools/ui/tests/unit/jpeg-orientation.test.ts](tools/ui/tests/unit/jpeg-orientation.test.ts)
- [tools/ui/tests/unit/mcp-service.test.ts](tools/ui/tests/unit/mcp-service.test.ts)
- [tools/ui/tests/unit/parse-mcp-server-settings.test.ts](tools/ui/tests/unit/parse-mcp-server-settings.test.ts)
- [tools/ui/vite.config.ts](tools/ui/vite.config.ts)

</details>



The `llama.cpp Svelte WebUI` located in `tools/ui` is a modern, responsive web interface designed for interacting with the `llama.cpp` server. It provides a chat-based experience, model selection, configuration settings, and advanced features like agentic reasoning and multi-modal input. This page details its architecture, key components, and build process.

## Project Layout

The Svelte WebUI project is structured as a standard SvelteKit application.
- `src/routes`: Defines the application's pages and routing. The primary chat interface is handled by `src/routes/(chat)/+page.svelte`().
- `src/lib`: Contains reusable components, stores, services, utilities, and constants.
  - `src/lib/components`: Svelte components for UI elements.
  - `src/lib/stores`: Svelte stores for managing application state.
  - `src/lib/services`: Classes encapsulating API interactions and business logic.
  - `src/lib/utils`: Helper functions.
  - `src/lib/constants`: Global constants.
  - `src/lib/enums`: TypeScript enums.
  - `src/lib/types`: TypeScript type definitions.
- `src/app.css`: Global CSS styles [tools/ui/src/app.css]().
- `static`: Static assets like images and favicons.
- `tests`: Unit and end-to-end tests.
- `vite.config.ts`: Vite configuration for building and development [tools/ui/vite.config.ts]().
- `package.json`: Project dependencies and scripts [tools/ui/package.json]().

Sources: [tools/ui/src/routes/+layout.svelte:1-352](), [tools/ui/src/app.css](), [tools/ui/vite.config.ts](), [tools/ui/package.json:1-112]()

## Stores and Services

The UI leverages Svelte's reactivity model with a centralized state management approach using stores and services.

### Stores

Svelte stores are used to manage global application state. Key stores include:
- `settingsStore`: Manages user preferences and configuration, persisted locally [tools/ui/src/routes/+layout.svelte:29](). It handles syncing with server defaults [tools/ui/src/routes/+layout.svelte:219-221]().
- `chatStore`: Manages chat conversations, messages, and streaming state [tools/ui/src/routes/+layout.svelte:23](). It can sync remote running streams [tools/ui/src/routes/+layout.svelte:187]().
- `conversationsStore`: Manages the list of conversations, including creation and navigation [tools/ui/src/routes/+layout.svelte:24]().
- `modelsStore`: Manages available models and their properties [tools/ui/src/routes/+layout.svelte:26]().
- `mcpStore`: Manages Model Context Protocol (MCP) server connections and resources [tools/ui/src/routes/+layout.svelte:25]().
- `serverStore`: Holds server-side properties and configuration [tools/ui/src/routes/+layout.svelte:28]().
- `tabsStore`: Manages open chat tabs, especially when conversation tabs are enabled [tools/ui/src/routes/+layout.svelte:30]().
- `deviceStore`: Provides information about the user's device, such as system theme [tools/ui/src/routes/+layout.svelte:25]().
- `versionStore`: Stores application version information [tools/ui/src/routes/+layout.svelte:31]().
- `toolsStore`: Manages the registry of available tools (server, browser, MCP, custom) and their enablement status [tools/ui/src/lib/stores/tools.svelte.ts:1-716]().

The stores are initialized via `initStores()` [tools/ui/src/routes/+layout.svelte:33]().

### Services

Services encapsulate business logic and API interactions, often consumed by stores.
- `RouterService`: Handles navigation within the SvelteKit application [tools/ui/src/routes/+layout.svelte:21]().
- `ChatService`: Provides stateless methods for chat completion, streaming, and managing server slots [tools/ui/src/lib/services/chat.service.ts:1-1668](). It handles SSE parsing and resume logic.
- `MCPService`: Implements the client-side of the Model Context Protocol (MCP) for connecting to MCP servers, listing tools, prompts, and resources, and executing tool calls [tools/ui/src/lib/services/mcp.service.ts:1-1291]().
- `ToolsService`: Provides methods for interacting with the `/tools` API endpoint to fetch server-side tool definitions [tools/ui/src/lib/stores/tools.svelte.ts:29]().
- `MigrationService`: Handles data migrations for local storage and IndexedDB when the application version updates [tools/ui/src/lib/services/migration.service.ts]().

```mermaid
graph TD
    subgraph "Svelte WebUI (tools/ui)"
        A[+layout.svelte] --> B(initStores())
        B --> C[settingsStore]
        B --> D[chatStore]
        B --> E[conversationsStore]
        B --> F[modelsStore]
        B --> G[mcpStore]
        B --> H[serverStore]
        B --> I[tabsStore]
        B --> J[deviceStore]
        B --> K[versionStore]
        B --> L[toolsStore]

        D --> ChatService
        G --> MCPService
        L --> ToolsService
        A --> RouterService
        A --> MigrationService

        subgraph "Chat Screen"
            CS[ChatScreen.svelte] --> D
            CS --> E
            CS --> F
            CS --> G
            CS --> H
            CS --> L
            CS --> ChatForm
            CS --> ChatMessages
            CS --> SidebarNavigation
        end

        subgraph "Chat Form"
            ChatForm[ChatForm.svelte] --> ChatFormActions
            ChatFormActions[ChatFormActions.svelte] --> ChatFormActionAdd
            ChatFormActionAdd[ChatFormActionAddDropdown.svelte] --> ChatFormActionAddReasoningSubmenu
            ChatFormActionAdd --> ChatFormActionAddToolsSubmenu
            ChatFormActionAdd --> McpLogo
            ChatFormActionAdd --> F
            ChatFormActionAdd --> G
            ChatFormActionAdd --> L
        end

        subgraph "Chat Messages"
            ChatMessages[ChatMessages.svelte] --> ChatMessage
            ChatMessage[ChatMessage.svelte] --> MarkdownContent
            ChatMessage --> ChatMessageAgenticContent
            ChatMessageAgenticContent --> ChatMessageReasoningBlock
            ChatMessageAgenticContent --> ChatMessageToolCallBlock
        end
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style CS fill:#f9f,stroke:#333,stroke-width:2px
    style ChatForm fill:#f9f,stroke:#333,stroke-width:2px
    style ChatMessages fill:#f9f,stroke:#333,stroke-width:2px
    style ChatMessage fill:#f9f,stroke:#333,stroke-width:2px
    style MarkdownContent fill:#f9f,stroke:#333,stroke-width:2px
    style ChatMessageAgenticContent fill:#f9f,stroke:#333,stroke-width:2px
    style ChatFormActionAdd fill:#f9f,stroke:#333,stroke-width:2px
    style ChatFormActions fill:#f9f,stroke:#333,stroke-width:2px
    style SidebarNavigation fill:#f9f,stroke:#333,stroke-width:2px
    style McpLogo fill:#f9f,stroke:#333,stroke-width:2px
    style ChatFormActionAddReasoningSubmenu fill:#f9f,stroke:#333,stroke-width:2px
    style ChatFormActionAddToolsSubmenu fill:#f9f,stroke:#333,stroke-width:2px
    style ChatMessageReasoningBlock fill:#f9f,stroke:#333,stroke-width:2px
    style ChatMessageToolCallBlock fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Core Svelte WebUI Architecture**

Sources: [tools/ui/src/routes/+layout.svelte:23-31](), [tools/ui/src/routes/+layout.svelte:33](), [tools/ui/src/routes/+layout.svelte:187](), [tools/ui/src/routes/+layout.svelte:219-221](), [tools/ui/src/lib/services/chat.service.ts:1-1668](), [tools/ui/src/lib/services/mcp.service.ts:1-1291](), [tools/ui/src/lib/stores/tools.svelte.ts:1-716](), [tools/ui/src/lib/services/migration.service.ts]()

## Chat Screen and Messages

The main user interface is the chat screen, implemented by `ChatScreen.svelte` [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte](). It orchestrates the `ChatForm` for input and `ChatMessages` for displaying conversation history.

### Chat Form
The `ChatForm.svelte` component [tools/ui/src/lib/components/app/chat/ChatForm/ChatForm.svelte]() handles user input. It includes:
- A rich text editor for message composition.
- An "Add" button (`ChatFormActionAddDropdown.svelte` or `ChatFormActionAddSheet.svelte`) [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:1-158](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddSheet.svelte]() that provides options for:
    - Adding files (images, audio, video, text, PDF) [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:107-130]().
    - Adding a system message [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:134-143]().
    - Accessing reasoning settings (`ChatFormActionAddReasoningSubmenu.svelte`) [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddReasoningSubmenu.svelte]().
    - Managing tools (`ChatFormActionAddToolsSubmenu.svelte`) [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddToolsSubmenu.svelte]().
    - Configuring MCP servers [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:148-153]().
- A model selector (`ChatFormActionModels.svelte`) [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte]() for choosing the active model.

### Chat Messages
The `ChatMessages.svelte` component [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessages.svelte]() displays the conversation history. Each message is rendered by `ChatMessage.svelte` [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessage.svelte]().
- **User Messages**: Rendered by `ChatMessageUserBubble.svelte` [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageUser/ChatMessageUserBubble.svelte]().
- **Assistant Messages**: Rendered by `ChatMessageAssistant.svelte` [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageAssistant/ChatMessageAssistant.svelte](). These can contain:
    - Markdown content (`MarkdownContent.svelte`) [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:1-913]().
    - Agentic content (`ChatMessageAgenticContent.svelte`) [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageAgenticContent.svelte:1-269]() for displaying reasoning steps and tool calls.
        - `ChatMessageReasoningBlock.svelte`: Displays the LLM's thought process [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageReasoningBlock.svelte]().
        - `ChatMessageToolCallBlock.svelte`: Displays tool calls and their results [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlock.svelte](). This includes editing files via `ChatMessageToolCallBlockEditFile.svelte` [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockEditFile.svelte]().

Sources: [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatForm.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:1-158](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddSheet.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddReasoningSubmenu.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddToolsSubmenu.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessages.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessage.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageUser/ChatMessageUserBubble.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageAssistant/ChatMessageAssistant.svelte](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:1-913](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageAgenticContent.svelte:1-269](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageReasoningBlock.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlock.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockEditFile.svelte]()

## Markdown Rendering

The `MarkdownContent.svelte` component [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:1-913]() is responsible for rendering markdown content, including advanced features:
- **Syntax Highlighting**: Uses `highlight.js` to highlight code blocks. It dynamically loads themes based on the UI's dark/light mode [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:154-165]().
- **LaTeX Rendering**: Supports LaTeX math expressions using `rehype-katex` [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:79]().
- **Mermaid Diagrams**: Renders Mermaid diagrams within code blocks [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:52](). It provides a preview dialog (`DialogMermaidPreview`) [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:14]().
- **Code Block Actions**: Includes "Copy to Clipboard" and "Preview" buttons for code blocks [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:11-13]().
- **Streaming Content**: Optimized to handle streaming markdown, incrementally rendering new chunks and caching stable blocks [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:122-124](). It detects incomplete code blocks during streaming [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:73]().
- **SVG Rendering**: Supports live rendering of SVG code blocks during streaming [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:75-87]().

```mermaid
graph TD
    A[MarkdownContent.svelte] --> B{Markdown String}
    B -- "Preprocess LaTeX" --> C[preprocessLaTeX()]
    C -- "Detect Incomplete Code Block" --> D[detectIncompleteCodeBlock()]
    D -- "Get Markdown Processor" --> E[getMarkdownProcessor()]
    E -- "Transform MDAST Node" --> F[transformMdastNode()]
    F -- "Cache Result" --> G[transformCache]
    F -- "Highlight Code" --> H[highlightCode()]
    H -- "Load Highlight Theme" --> I[loadHighlightTheme()]
    F -- "Sanitize SVG" --> J[sanitizeSvg()]
    J -- "Mount SVG Shadow" --> K[mountSvgShadow()]
    A -- "Rendered Blocks" --> L[HTML Output]
    L -- "Code Block Actions" --> M[ActionIconCopyToClipboard]
    L -- "Code Block Actions" --> N[CodeBlockActions]
    N -- "Preview Code" --> O[DialogCodePreview]
    N -- "Preview Mermaid" --> P[DialogMermaidPreview]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Markdown Rendering Pipeline**

Sources: [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:1-913](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:11-14](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:52](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:73](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:75-87](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:79](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:122-124](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:154-165]()

## Model Selector

The model selector, typically found in `ChatFormActionModels.svelte` [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte](), allows users to choose the active model for a conversation.
- It displays available models from `modelsStore`.
- In router mode, it can also manage reasoning settings, which are otherwise handled by the "Add" button dropdown [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:100-105]().
- Each model option is rendered by `ModelsSelectorOption.svelte` [tools/ui/src/lib/components/app/models/ModelsSelectorOption.svelte]().

Sources: [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:100-105](), [tools/ui/src/lib/components/app/models/ModelsSelectorOption.svelte]()

## MCP Settings

The Model Context Protocol (MCP) settings allow users to configure and connect to external MCP servers. This functionality is exposed through the "MCP Servers" option in the chat form's "Add" dropdown [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:148-153]().
- The `mcpStore` manages the state of MCP connections [tools/ui/src/lib/stores/mcp/index.svelte]().
- The `MCPService` handles the underlying protocol interactions, including:
    - Connecting to servers using WebSocket, StreamableHTTP, or SSE transports [tools/ui/src/lib/services/mcp.service.ts:173-218]().
    - Listing available tools and prompts [tools/ui/src/lib/services/mcp.service.ts:19-20]().
    - Executing tool calls [tools/ui/src/lib/services/mcp.service.ts:99-143]().
    - Requesting completion suggestions for prompt arguments or resource URIs [tools/ui/src/lib/services/mcp.service.ts:155-172]().
- Tools discovered via MCP are integrated into the `toolsStore` [tools/ui/src/lib/stores/tools.svelte.ts:89-99]().

Sources: [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:148-153](), [tools/ui/src/lib/stores/mcp/index.svelte](), [tools/ui/src/lib/services/mcp.service.ts:19-20](), [tools/ui/src/lib/services/mcp.service.ts:99-143](), [tools/ui/src/lib/services/mcp.service.ts:155-172](), [tools/ui/src/lib/services/mcp.service.ts:173-218](), [tools/ui/src/lib/stores/tools.svelte.ts:89-99]()

## Build and Packaging into `lcpp.gz.embd`

The Svelte WebUI is built using Vite and SvelteKit.
- The `package.json` defines build scripts, including `npm run build` which first runs `build-pwa-assets` and then `vite build` [tools/ui/package.json:7]().
- `build-pwa-assets` uses `@vite-pwa/assets-generator` to create PWA assets [tools/ui/package.json:8]().
- The `vite.config.ts` [tools/ui/vite.config.ts]() configures the build process, using `@sveltejs/adapter-static` to generate static HTML, CSS, and JavaScript files.
- After the build, the static assets are compressed into `lcpp.gz.embd`. This file is then embedded directly into the `koboldcpp` executable, making the UI self-contained within the server binary. This allows the UI to be served directly by the `llama.cpp` server without requiring a separate web server.

Sources: [tools/ui/package.json:7-8](), [tools/ui/vite.config.ts](), `embd_res/lcpp.gz.embd`

## Tests and Stories

The `tools/ui` project includes a comprehensive testing setup:
- **Unit Tests**: Written using Vitest, located in `tests/unit`. For example, `mcp-service.test.ts` contains unit tests for the `MCPService` [tools/ui/tests/unit/mcp-service.test.ts]().
- **End-to-End (E2E) Tests**: Written using Playwright, located in `tests/e2e`.
- **Storybook Stories**: Used for UI component development and testing, located in `tests/stories`. For example, `ChatScreenForm.a11y.stories.svelte` provides accessibility stories for the chat form [tools/ui/tests/stories/a11y/ChatScreenForm.a11y.stories.svelte]().
- The `package.json` defines scripts for running various test suites: `test`, `test:e2e`, `test:client`, `test:unit`, `test:pwa`, `test:ui` [tools/ui/package.json:17-24]().

Sources: [tools/ui/package.json:17-24](), [tools/ui/tests/unit/mcp-service.test.ts](), [tools/ui/tests/stories/a11y/ChatScreenForm.a11y.stories.svelte]()

---

# Page: Request Handling and Monitoring

# Request Handling and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/fit.cpp](common/fit.cpp)
- [common/fit.h](common/fit.h)
- [common/log.cpp](common/log.cpp)
- [common/log.h](common/log.h)
- [common/ngram-map.cpp](common/ngram-map.cpp)
- [common/ngram-map.h](common/ngram-map.h)
- [common/speculative.cpp](common/speculative.cpp)
- [common/speculative.h](common/speculative.h)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/llama-ext.h](src/llama-ext.h)
- [tools/fit-params/fit-params.cpp](tools/fit-params/fit-params.cpp)
- [tools/server/README-dev.md](tools/server/README-dev.md)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-queue.cpp](tools/server/server-queue.cpp)
- [tools/server/server-queue.h](tools/server/server-queue.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)
- [tools/server/server-tools.cpp](tools/server/server-tools.cpp)
- [tools/server/server-tools.h](tools/server/server-tools.h)
- [tools/server/tests/unit/test_tools_builtin.py](tools/server/tests/unit/test_tools_builtin.py)

</details>



This page documents the request handling pipeline, error management, and monitoring capabilities in KoboldCpp. It covers how HTTP requests are received, validated, processed, and monitored throughout their lifecycle, with a focus on the C++ server-queue and logging subsystems.

## Overview

KoboldCpp implements a multi-threaded request handling system where HTTP requests are received by `server-http.cpp`, converted into `server_task` objects, and managed by a centralized `server_queue`. The system tracks request metrics, enforces slot states, and provides detailed logging through a dedicated worker thread.

**Sources:** [tools/server/server-http.cpp:23-52](), [tools/server/server-queue.h:13-32](), [tools/server/server-task.h:129-155]()

---

## Request Processing Architecture

The following diagram bridges the high-level request flow to the specific code entities in the C++ server implementation:

```mermaid
graph TD
    subgraph "HTTP Layer (server-http.cpp)"
        HTTPReq["HTTP Request"]
        SrvImpl["server_http_context::Impl<br/>httplib::Server"]
        LogReq["log_server_request()"]
        AuthMid["middleware_validate_api_key"]
    end
    
    subgraph "Routing & Task Creation (server-context.cpp)"
        Routes["server_routes"]
        PostCmpl["post_completions handler"]
        CreateTask["server_task constructor"]
        TaskParams["task_params struct"]
    end
    
    subgraph "Queue Management (server-queue.cpp)"
        SrvQueue["server_queue"]
        PostTask["server_queue::post()"]
        TaskDeque["std::deque&lt;server_task&gt;<br/>queue_tasks"]
        WaitLoop["server_queue::start_loop()"]
    end
    
    subgraph "Inference Execution (server_context.cpp)"
        SrvContext["server_context"]
        SrvSlot["server_slot"]
        SlotState["slot_state enum"]
        UpdateSlots["callback_update_slots"]
        LlamaDecode["llama_decode()"]
    end
    
    HTTPReq --> SrvImpl
    SrvImpl --> LogReq
    SrvImpl --> AuthMid
    AuthMid --> PostCmpl
    PostCmpl --> CreateTask
    CreateTask --> PostTask
    PostTask --> TaskDeque
    WaitLoop --> TaskDeque
    WaitLoop --> UpdateSlots
    UpdateSlots --> SrvSlot
    SrvSlot --> LlamaDecode
```

**Sources:** [tools/server/server-http.cpp:23-52](), [tools/server/server-queue.cpp:22-39](), [tools/server/server-context.cpp:37-44](), [tools/server/server-task.h:49-92]()

---

## Request Lifecycle and Slot States

The `server_slot` manages the lifecycle of an individual sequence. Its state is tracked using the `slot_state` enumeration to coordinate between prompt processing and token generation.

| State | Description |
|-------|-------------|
| `SLOT_STATE_IDLE` | Slot is available for a new task. |
| `SLOT_STATE_WAIT_OTHER` | After assigning a task, but waiting for parent slot to process prompt. |
| `SLOT_STATE_STARTED` | After assigning a task and about to process prompt. |
| `SLOT_STATE_PROCESSING_PROMPT` | Currently executing `llama_decode` for prompt tokens. |
| `SLOT_STATE_DONE_PROMPT` | Prompt finished, transitioning to generation. |
| `SLOT_STATE_GENERATING` | Generating new tokens iteratively. |

**Sources:** [tools/server/server-context.cpp:100-107]()

### Task State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> SLOT_STATE_IDLE
    SLOT_STATE_IDLE --> SLOT_STATE_WAIT_OTHER : server_queue::post()
    SLOT_STATE_WAIT_OTHER --> SLOT_STATE_STARTED : Parent slot processed
    SLOT_STATE_STARTED --> SLOT_STATE_PROCESSING_PROMPT : launch_slot_with_task()
    SLOT_STATE_PROCESSING_PROMPT --> SLOT_STATE_DONE_PROMPT : Prompt batch finished
    SLOT_STATE_DONE_PROMPT --> SLOT_STATE_GENERATING : Start sampling
    SLOT_STATE_GENERATING --> SLOT_STATE_GENERATING : Next token sampled
    SLOT_STATE_GENERATING --> SLOT_STATE_IDLE : task->stop_type met
```

**Sources:** [tools/server/server-context.cpp:100-107](), [tools/server/server-task.h:42-47]()

---

## The Server Queue Subsystem

The `server_queue` is the central synchronization point. It handles incoming tasks from multiple HTTP threads and feeds them to the single-threaded inference loop.

### Key Functions and Synchronization
- `post(server_task && task)`: Adds a task to the queue and notifies the worker thread via `condition_tasks` [tools/server/server-queue.cpp:22-39]().
- `defer(server_task && task)`: Moves a task to `queue_tasks_deferred` if no slots are currently available [tools/server/server-queue.cpp:63-69]().
- `start_loop()`: The main execution loop that triggers `callback_new_task` and `callback_update_slots` [tools/server/server-queue.cpp:125-163]().

### Sleeping and Idle Management
To conserve resources, the server can enter a "sleeping" state when no tasks are present for a duration exceeding `idle_sleep_ms`.
- `wait_until_no_sleep()`: Blocks calling threads until the server exits sleep mode [tools/server/server-queue.cpp:102-117]().
- `callback_sleeping_state`: A registered function called when the server enters or exits sleep [tools/server/server-queue.h:101-111]().

**Sources:** [tools/server/server-queue.cpp:178-196](), [tools/server/server-queue.h:13-32]()

---

## Logging and Monitoring Capabilities

KoboldCpp uses a sophisticated logging system defined in `common/log.h` that utilizes a dedicated worker thread to ensure that logging overhead does not block the inference process.

### Log Levels and Macros
The system defines several log levels mapped to `ggml_log_level`:
- `LOG_INF(...)`: General information [common/log.h:129]().
- `LOG_WRN(...)`: Warnings [common/log.h:130]().
- `LOG_ERR(...)`: Errors [common/log.h:131]().
- `LOG_DBG(...)`: Debug information (filtered by `common_log_verbosity_thold`) [common/log.h:128]().

### Slot-Specific Logging
Special macros are provided to include slot and task IDs automatically:
- `SLT_INF(slot, fmt, ...)`: Logs with slot ID and active task ID [tools/server/server-common.h:28]().
- `SRV_INF(fmt, ...)`: Standard server-level logging [tools/server/server-common.h:35]().

### Logging Thread Architecture

```mermaid
graph LR
    subgraph "Caller Context"
        LOG_MACRO["LOG_INF / SLT_DBG"]
        LogAdd["common_log_add()"]
    end
    
    subgraph "common_log (Internal)"
        RingBuf["Ring Buffer<br/>std::vector&lt;common_log_entry&gt;"]
        LogMtx["std::mutex"]
        LogCV["std::condition_variable"]
    end
    
    subgraph "Log Worker Thread"
        Worker["Worker Loop"]
        Print["fprintf(stdout/stderr)"]
        Flush["fflush()"]
    end
    
    LOG_MACRO --> LogAdd
    LogAdd --> LogMtx
    LogMtx --> RingBuf
    RingBuf --> LogCV
    LogCV --> Worker
    Worker --> Print
    Print --> Flush
```

**Sources:** [common/log.cpp:124-174](), [common/log.cpp:176-227](), [common/log.h:47-58]()

---

## Error Handling and Response Formatting

Errors are categorized and returned as standardized JSON objects to maintain compatibility with various API consumers.

### Error Types
The `error_type` enum defines the categories of failures:
- `ERROR_TYPE_INVALID_REQUEST`: 400 Bad Request [tools/server/server-common.h:59]().
- `ERROR_TYPE_AUTHENTICATION`: 401 Unauthorized [tools/server/server-common.h:60]().
- `ERROR_TYPE_EXCEED_CONTEXT_SIZE`: 400 Context Limit [tools/server/server-common.h:66]().

### Formatting Logic
The function `format_error_response(message, type)` constructs the final JSON payload [tools/server/server-common.cpp:36-77]().

| HTTP Status | Error Type String | Description |
|-------------|-------------------|-------------|
| 400 | `invalid_request_error` | Parameter validation failed. |
| 401 | `authentication_error` | Missing or invalid API key. |
| 404 | `not_found_error` | Resource or model not found. |
| 503 | `unavailable_error` | Server starting or overloaded. |

**Sources:** [tools/server/server-common.cpp:36-77](), [tools/server/server-common.h:58-67]()

---

## MCP Service Integration

KoboldCpp includes integration for Model Context Protocol (MCP) services, allowing the Web UI to monitor and interact with external tools.

### Monitoring MCP Logs
The frontend monitors MCP connections through specialized services:
- `McpService`: Manages connection lifecycles and tool registration.
- `McpConnectionLogs`: A Svelte component for visualizing MCP interaction logs.

**Sources:** [tools/server/README-dev.md:20-21]()

### Server-Side Tool Execution

The `server_tool` class and its derived types (`server_tool_builtin`, `server_tool_external`) provide the framework for executing external commands or built-in functionalities. These tools are exposed to the API and can be invoked by the model for agentic workflows.

- `tools_io::exec_result run(const std::vector<std::string> & args, ...)`: Executes a subprocess with specified arguments, output limits, and timeout. It can also handle chunked output. [tools/server/server-tools.cpp:178-183]()
- `console_output_to_utf8(const std::string & text)`: Handles character encoding conversion for Windows console output to ensure proper UTF-8 representation. [tools/server/server-tools.cpp:45-73]()
- `server_tool::to_json()`: Serializes tool metadata, including display name, type, permissions, and definition, for API exposure. [tools/server/server-tools.cpp:75-85]()

**Sources:** [tools/server/server-tools.cpp:75-85](), [tools/server/server-tools.cpp:178-183](), [tools/server/server-tools.cpp:45-73]()

---

## Summary of Request Handling Entities

| Entity | Role | Source |
|--------|------|--------|
| `server_task` | Encapsulates a single request (Completion, Embedding, etc.) | [tools/server/server-task.h:129]() |
| `server_queue` | Thread-safe storage for pending tasks. | [tools/server/server-queue.h:13]() |
| `server_response` | Manages results and signals waiting HTTP threads. | [tools/server/server-queue.h:119]() |
| `server_response_reader` | Generator-like interface for consuming results. | [tools/server/server-queue.h:164]() |
| `common_log` | Asynchronous logging subsystem. | [common/log.h:49]() |
| `server_tool` | Base class for server-side tools (built-in or external). | [tools/server/server-tools.cpp:75]() |

**Sources:** [tools/server/server-task.h:129-155](), [tools/server/server-queue.h:13-164](), [common/log.h:49-55](), [tools/server/server-tools.cpp:75-85]()

---

# Page: Build System and Deployment

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)

</details>



This document provides an overview of the compilation, packaging, and deployment procedures for KoboldCpp. It details the multi-layered build system architecture, source compilation processes for various backends, executable packaging using PyInstaller, and deployment strategies across different platforms.

For details on specific build configurations, see [Build System Overview](#9.1). For information on hardware-specific variants, see [Compiling Backend Variants](#9.2).

## Build System Architecture

KoboldCpp utilizes a sophisticated build system centered around a primary `Makefile` that orchestrates the compilation of multiple shared library variants. These variants allow a single Python entry point to dynamically select the most optimal backend for the user's hardware at runtime.

### Core Build Components and Flow

The following diagram illustrates how the build system bridges high-level scripts to low-level C++ entities.

**Build Orchestration to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Orchestration Layer"
        makefile["Makefile<br/>(Core Build Logic)"]
        cmake["CMakeLists.txt<br/>(MSVC/CUDA Support)"]
        pyinst["make_pyinstaller.bat/sh<br/>(Packaging)"]
    end
    
    subgraph "Build Targets (Shared Libraries)"
        def_so["koboldcpp_default.so/.dll<br/>(AVX2/Standard)"]
        cu_so["koboldcpp_cublas.so/.dll<br/>(NVIDIA CUDA)"]
        vk_so["koboldcpp_vulkan.so/.dll<br/>(Vulkan)"]
        hip_so["koboldcpp_hipblas.so/.dll<br/>(AMD ROCm)"]
        fs_so["koboldcpp_failsafe.so/.dll<br/>(Legacy CPU)"]
    end

    subgraph "C++ Source Entities"
        ggml["ggml/src/ggml.c<br/>(Tensor Ops)"]
        llama["src/llama.cpp<br/>(Inference Logic)"]
        expose["expose.cpp<br/>(FFI Interface)"]
    end

    makefile -- "defines GGML_USE_CPU" --> def_so
    makefile -- "defines GGML_USE_VULKAN" --> vk_so
    cmake -- "defines GGML_USE_CUDA" --> cu_so
    
    def_so --> expose
    cu_so --> expose
    vk_so --> expose
    
    expose --> llama
    llama --> ggml
```
Sources: [Makefile:6-116](), [CMakeLists.txt:91-154](), [README.md:31-54]()

### Backend Compilation Variants

The build system generates several library variants to ensure compatibility across a wide range of hardware:

| Backend | Build Flag | Target Library | Features |
|---------|------------|----------------|----------|
| **Default** | `LLAMA_PORTABLE=1` | `koboldcpp_default` | AVX2, FMA, F16C optimizations [Makefile:178-180]() |
| **CUDA** | `LLAMA_CUBLAS=1` | `koboldcpp_cublas` | NVIDIA GPU acceleration via cuBLAS [CMakeLists.txt:91-105]() |
| **Vulkan** | `LLAMA_VULKAN=1` | `koboldcpp_vulkan` | Cross-vendor GPU support [Makefile:104]() |
| **ROCm** | `LLAMA_HIPBLAS=1` | `koboldcpp_hipblas` | AMD GPU acceleration via hipBLAS [Makefile:204-209]() |
| **Failsafe**| `USE_FAILSAFE` | `koboldcpp_failsafe` | Maximum compatibility for old CPUs [Makefile:103]() |
| **No AVX2**| `LLAMA_NOAVX2=1`| `koboldcpp_noavx2` | Supports older CPUs without AVX2 [Makefile:174-177]() |

For details on compiling these specific variants, see [Compiling Backend Variants](#9.2).

## Building from Source

### Makefile System
The `Makefile` is the primary build tool for Linux and macOS. It handles complex dependency chains, including modular library composition where various adapters (SD, TTS, Whisper) are linked into the final shared libraries [Makefile:113-116](). It also manages platform-specific flags, such as the `Accelerate` framework for macOS [Makefile:193-198]().

### CMake System
`CMakeLists.txt` is primarily provided for Windows users building with Visual Studio, specifically for CUDA (`LLAMA_CUBLAS`) support [CMakeLists.txt:1-7](). It handles the detection of the `CUDAToolkit` and configures the necessary NVCC flags for different GPU architectures [CMakeLists.txt:94-148]().

For details on the build system configuration, see [Build System Overview](#9.1).

## Shader Compilation
Backends like Vulkan and Metal require specialized shader compilation.
- **Vulkan**: Uses `glslc` to compile GLSL shaders into SPIR-V, which are then embedded into the binary via `vulkan-shaders-gen` [Makefile:100-101](), [.gitignore:20-27]().
- **Metal**: On macOS, Metal shaders are merged into a single `ggml-metal-merged.metal` file for distribution [.gitignore:115]().

For details, see [Shader Compilation](#9.3).

## Packaging and Deployment

### PyInstaller Packaging
KoboldCpp is distributed as a single-file executable using PyInstaller. This bundles the Python orchestration layer (`koboldcpp.py`), the compiled C++ shared libraries, and necessary web assets into one package [README.md:32]().

**Packaging Workflow**
```mermaid
graph LR
    subgraph "Input Artifacts"
        py_src["koboldcpp.py"]
        binaries["*.dll / *.so"]
        assets["embd_res/"]
    end

    subgraph "Build Process"
        make_py["make_pyinstaller.bat/sh"]
        pyinst["PyInstaller Engine"]
    end

    subgraph "Output"
        exe["koboldcpp.exe / koboldcpp-linux"]
    end

    py_src --> make_py
    binaries --> make_py
    assets --> make_py
    make_py --> pyinst
    pyinst --> exe
```
Sources: [README.md:47-69]()

For details, see [PyInstaller Packaging](#9.4).

### Deployment Options
- **Docker**: Official images are available at `koboldai/koboldcpp`. When building custom images, `LLAMA_PORTABLE` is recommended for compatibility.
- **Cloud Platforms**: Support for Google Colab and RunPod is provided via official notebooks and images.
- **CI/CD**: GitHub Actions workflows automate the release of binaries for Windows, Linux, and macOS (ARM64) [.github/workflows/kcpp-build-release-linux.yaml](), [.github/workflows/kcpp-build-release-win.yaml](), [.github/workflows/kcpp-build-release-macos.yaml]().

For details, see [CI/CD and Deployment](#9.5).

### Cross-Platform Compatibility
KoboldCpp implements extensive portability strategies, including:
- **Instruction Set Variants**: Automatically providing `noavx2` and `failsafe` builds for older hardware [Makefile:114-116]().
- **Nix Support**: Integration for Nix-based environments.
- **Portable Flags**: The `LLAMA_PORTABLE` flag ensures binaries are not overly optimized for the build machine's specific CPU [Makefile:168-187]().

For details, see [Cross-Platform Compatibility](#9.6).

---

# Page: Build System Overview

# Build System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the KoboldCpp build system architecture, including the Makefile and CMake build configurations, compilation targets, compiler flags, backend-specific compilation strategies, and packaging process. The build system is responsible for compiling multiple library variants targeting different hardware backends and bundling them into distributable binaries.

For information about backend selection and runtime loading of these libraries, see [Backend Selection and Configuration](2.5). For PyInstaller packaging details, see [PyInstaller Packaging](9.4).

---

## Build System Architecture

KoboldCpp uses two parallel build systems:

1.  **Makefile** - Primary build system for Unix/Linux/MacOS and Windows (via w64devkit). [Makefile:1-6]()
2.  **CMake** - Secondary build system, intended **only** for CUDA builds on Windows Visual Studio. [CMakeLists.txt:1-8]()

The Makefile is the recommended and fully-supported build system. CMake is explicitly documented as unsupported for general use: "WARNING! Recommend NOT to use this file. It is UNSUPPORTED for normal users. Use MAKE instead." [CMakeLists.txt:5-7]()

**Build System Selection Flow**

```mermaid
graph TB
    Start["Build KoboldCpp"]
    Platform{"Platform?"}
    NeedsCUDA{"Need CUDA on<br/>Windows?"}
    
    Start --> Platform
    Platform -->|"Unix/Linux/Mac"| Makefile["Use Makefile"]
    Platform -->|"Windows"| NeedsCUDA
    NeedsCUDA -->|"Yes"| VisualStudio["Use Visual Studio<br/>+ CMake"]
    NeedsCUDA -->|"No"| W64Devkit["Use w64devkit<br/>+ Makefile"]
    
    Makefile --> AllBackends["Compile all<br/>backend variants"]
    W64Devkit --> AllBackends
    VisualStudio --> CUDAOnly["Compile CUDA<br/>variant only"]
```

**Sources:** [Makefile:1-2](), [CMakeLists.txt:1-8](), [README.md:43-69]()

---

## Compilation Targets

The Makefile defines multiple compilation targets to support different hardware configurations. The `default` target builds 8 library variants:

```makefile
default: koboldcpp_default koboldcpp_failsafe koboldcpp_noavx2 koboldcpp_vulkan_failsafe koboldcpp_cublas koboldcpp_hipblas koboldcpp_vulkan koboldcpp_vulkan_noavx2 finishedmsg
```
[Makefile:6]()

**Library Variant Matrix**

| Library Variant | CPU Features | GPU Backend | Purpose |
|---|---|---|---|
| `koboldcpp_default` | AVX2+FMA+F16C | None | Modern x86\_64 CPUs |
| `koboldcpp_noavx2` | AVX only | None | Older x86\_64 CPUs |
| `koboldcpp_failsafe` | SSE3 only | None | Ancient/ARM CPUs |
| `koboldcpp_cublas` | AVX2+FMA+F16C | CUDA | NVIDIA GPU |
| `koboldcpp_hipblas` | AVX2+FMA+F16C | HIP/ROCm | AMD GPU |
| `koboldcpp_vulkan` | AVX2+FMA+F16C | Vulkan | Cross-platform GPU |
| `koboldcpp_vulkan_noavx2` | AVX only | Vulkan | Older CPU + any GPU |
| `koboldcpp_vulkan_failsafe`| SSE3 only | Vulkan | Ancient CPU + any GPU |

**Target Compilation Flow**

```mermaid
graph TB
    subgraph "Source Files"
        CSRC["C Sources<br/>ggml/src/ggml.c<br/>ggml/src/ggml-quants.c"]
        CXXSRC["C++ Sources<br/>llama-impl.cpp<br/>sampling.cpp"]
        CUDASRC["CUDA Sources<br/>ggml/src/ggml-cuda/*.cu"]
        VULKANSRC["Vulkan Shaders<br/>ggml/src/ggml-vulkan/*.comp"]
    end
    
    subgraph "Compilation Stages"
        OBJ_FULL["Full AVX2 Objects<br/>ggml-quants.o<br/>sgemm.o"]
        OBJ_NOAVX2["NoAVX2 Objects<br/>ggml-quants_noavx2.o<br/>sgemm_noavx2.o"]
        OBJ_FAIL["Failsafe Objects<br/>ggml-quants_failsafe.o<br/>sgemm_failsafe.o"]
        OBJ_CUDA["CUDA Objects<br/>ggml-cuda.o"]
        SHADER_VK["Vulkan SPIR-V<br/>ggml-vulkan-shaders.cpp"]
    end
    
    subgraph "Shared Libraries"
        DEFAULT["koboldcpp_default.so"]
        NOAVX2["koboldcpp_noavx2.so"]
        FAILSAFE["koboldcpp_failsafe.so"]
        CUBLAS["koboldcpp_cublas.so"]
        VULKAN["koboldcpp_vulkan.so"]
        HIPBLAS["koboldcpp_hipblas.so"]
        VULKAN_NOAVX2["koboldcpp_vulkan_noavx2.so"]
        VULKAN_FAILSAFE["koboldcpp_vulkan_failsafe.so"]
    end
    
    CSRC --> OBJ_FULL
    CSRC --> OBJ_NOAVX2
    CSRC --> OBJ_FAIL
    CXXSRC --> OBJ_FULL
    CUDASRC --> OBJ_CUDA
    VULKANSRC --> SHADER_VK
    
    OBJ_FULL --> DEFAULT
    OBJ_FULL --> CUBLAS
    OBJ_FULL --> VULKAN
    OBJ_FULL --> HIPBLAS
    OBJ_NOAVX2 --> NOAVX2
    OBJ_NOAVX2 --> VULKAN_NOAVX2
    OBJ_FAIL --> FAILSAFE
    OBJ_FAIL --> VULKAN_FAILSAFE
    
    OBJ_CUDA --> CUBLAS
    SHADER_VK --> VULKAN
    SHADER_VK --> VULKAN_NOAVX2
    SHADER_VK --> VULKAN_FAILSAFE
```

**Sources:** [Makefile:6-7](), [Makefile:113-116](), [.gitignore:133-155]()

---

## Compiler Flags and Optimizations

The build system uses four flag categories to create object files with different SIMD optimization levels.

### Base Flags

All compilations use these base flags:

```makefile
CFLAGS   += -I. -Iggml/include -Iggml/src ... -O3 -fno-finite-math-only -std=c11 -fPIC
CXXFLAGS += -I. -Iggml/include -Iggml/src ... -O3 -fno-finite-math-only -std=c++17 -fPIC
```
[Makefile:58-59]()

Key flags:
-   `-O3`: Maximum optimization. [Makefile:58]()
-   `-fPIC`: Position-independent code for shared libraries. [Makefile:58]()
-   `-fno-finite-math-only`: Ensures correct handling of NaN/Inf. [Makefile:58]()
-   `-DLOG_DISABLE_LOGS`: Disables logging for performance. [Makefile:58]()
-   `-DGGML_USE_CPU`: Enables CPU backend. [Makefile:58]()
-   `-DGGML_USE_CPU_REPACK`: Enables CPU tensor repacking. [Makefile:58]()
-   `-DGGML_USE_RPC`: Enables RPC backend support. [Makefile:58]()

### SIMD Optimization Levels

```mermaid
graph LR
    subgraph "Flag Categories"
        FULLCFLAGS["FULLCFLAGS<br/>-mavx2 -mfma -mf16c -mavx"]
        SIMPLECFLAGS["SIMPLECFLAGS<br/>-mavx (no AVX2)"]
        SIMPLERCFLAGS["SIMPLERCFLAGS<br/>-msse3 -mssse3"]
    end
    
    subgraph "Object Files"
        Full["ggml-quants.o<br/>sgemm.o"]
        Simple["ggml-quants_noavx2.o<br/>sgemm_noavx2.o"]
        Simpler["ggml-quants_noavx1.o<br/>sgemm_noavx1.o"]
        Failsafe["ggml-quants_failsafe.o<br/>sgemm_failsafe.o"]
    end
    
    subgraph "Target Libraries"
        Default["koboldcpp_default.so"]
        NoAVX2["koboldcpp_noavx2.so"]
        FailsafeLib["koboldcpp_failsafe.so"]
    end

    FULLCFLAGS --> Full
    SIMPLECFLAGS --> Simple
    SIMPLERCFLAGS --> Simpler
    NONECFLAGS["NONECFLAGS"] --> Failsafe

    Full --> Default
    Simple --> NoAVX2
    Failsafe --> FailsafeLib
```

The build system conditionally sets these flags based on `LLAMA_PORTABLE` or `march=native`:

```makefile
# Architecture specific
# For x86 based architectures
ifeq ($(UNAME_M),$(filter $(UNAME_M),x86_64 i686 amd64))
ifdef LLAMA_PORTABLE
SIMPLERCFLAGS += -msse3 -mssse3
ifdef LLAMA_NOAVX1
FULLCFLAGS += -msse3 -mssse3
SIMPLECFLAGS += -msse3 -mssse3
else
ifdef LLAMA_NOAVX2
FULLCFLAGS += -mavx -msse3 -mssse3
SIMPLECFLAGS += -mavx -msse3 -mssse3
else
FULLCFLAGS += -mavx2 -msse3 -mssse3 -mfma -mf16c -mavx
endif
endif
else
CFLAGS += -march=native -mtune=native
CXXFLAGS += -march=native -mtune=native
endif
endif
```
[Makefile:170-188]()

**Sources:** [Makefile:48-99](), [Makefile:166-188]()

---

## Backend-Specific Compilation

Each GPU backend requires specific compiler flags and linking:

### CUDA Backend

Compilation uses specialized architecture flags. In CMake, architecture targeting for portability is handled based on the CUDA Toolkit version:

```cmake
if(CUDAToolkit_VERSION VERSION_GREATER_EQUAL 13)
        add_compile_definitions(GGML_CUDA_USE_GRAPHS) #try enable cuda graphs on cu12 build
        add_compile_definitions(KCPP_LIMIT_CUDA_MAX_ARCH=860)
        set(CMAKE_CUDA_ARCHITECTURES "75-virtual;80-virtual;86-virtual") # lowest CUDA 13 standard
elseif(CUDAToolkit_VERSION VERSION_GREATER 12)
        add_compile_definitions(GGML_CUDA_USE_GRAPHS) #try enable cuda graphs on cu12 build
        add_compile_definitions(KCPP_LIMIT_CUDA_MAX_ARCH=800)
        set(CMAKE_CUDA_ARCHITECTURES "50-virtual;61-virtual;75-virtual;80-virtual") # lowest CUDA 12 standard + lowest for integer intrinsics
else()
```
[CMakeLists.txt:136-147]()

CUDA sources include template instances for specialized kernels like Flash Attention and MMQ:
[CMakeLists.txt:76-85]()

### Vulkan Backend

Requires shader compilation before C++ compilation. Vulkan shaders are pre-compiled to SPIR-V and embedded as C++ code:
```makefile
# prefer bundled glslc
LLAMA_USE_BUNDLED_GLSLC := 1
```
[Makefile:101]()
The `vulkan-shaders-gen` tool is used for this process. [Makefile:22]()

### HIP/ROCm Backend

For AMD GPUs, the `LLAMA_HIPBLAS` flag is used:
```makefile
default: ... koboldcpp_hipblas ...
```
[Makefile:6]()
```cmake
option(LLAMA_HIPBLAS                         "llama: use hipBLAS"                               OFF)
```
[CMakeLists.txt:43]()

### Metal Backend (macOS)

Requires merging Metal shader files and linking the Metal framework. The `ggml-metal-merged.metal` file is generated during the build process. [.gitignore:115]()

**Backend Compilation Dependencies**

```mermaid
graph TB
    subgraph "CUDA Backend"
        CUDA_SRC["ggml/src/ggml-cuda/*.cu"]
        NVCC["nvcc / CMake CUDA"]
        CUDA_OBJ["ggml-cuda.o"]
        CUDA_SRC --> NVCC --> CUDA_OBJ
    end
    
    subgraph "Vulkan Backend"
        VK_SHADERS["*.comp shaders"]
        GLSLC["glslc (Bundled)"]
        VK_GEN["vulkan-shaders-gen"]
        VK_CPP["ggml-vulkan-shaders.cpp"]
        VK_SHADERS --> GLSLC --> VK_GEN --> VK_CPP
    end
    
    subgraph "Metal Backend"
        MTL_SRC["*.metal files"]
        SED["sed merge script"]
        MTL_MERGED["ggml-metal-merged.metal"]
        MTL_SRC --> SED --> MTL_MERGED
    end
    
    CUDA_OBJ --> CUBLAS["koboldcpp_cublas.so"]
    VK_CPP --> VULKAN["koboldcpp_vulkan.so"]
    MTL_MERGED --> METAL_LIB["koboldcpp_default.so (Mac)"]
```

**Sources:** [Makefile:101-117](), [CMakeLists.txt:76-150](), [.gitignore:19-30](), [.gitignore:115]()

---

## PyInstaller Packaging

The final step for distribution is bundling the Python orchestration layer with the compiled C++ libraries using PyInstaller.

### Windows Packaging
Windows builds use `make_pyinstaller.bat` or `make_pyinstaller_cuda.bat`. These scripts bundle:
-   `koboldcpp.py` (Main entry point)
-   `koboldcpp_default.dll`, `koboldcpp_cublas.dll`, etc.
-   Support binaries like `aria2c-win.exe` and `simplecpuinfo.exe`.
-   Adapters in the `kcpp_adapters` directory.

### Linux Packaging
Linux builds use `koboldcpp.sh` or `make_pyinstaller.sh`. The `koboldcpp.sh` script manages a Conda/Micromamba environment to ensure consistent build dependencies.

The final command bundles the shared libraries:
```bash
pyinstaller --noconfirm --onefile --add-data './koboldcpp_default.so:.' --add-data './koboldcpp_cublas.so:.' ... koboldcpp.py
```

**Sources:** [README.md:43-69]()

---

## Build System Integration Points

### Python Ctypes Bridge
The Python layer in `koboldcpp.py` dynamically loads the appropriate library variant based on user flags and system capabilities. The build system must produce libraries with standardized names (e.g., `koboldcpp_default.so`) to match the search patterns in the Python code. The `.gitignore` file lists these expected shared library outputs. [.gitignore:133-155]()

### Model Adapters
The adapters (SD, TTS, Whisper) are linked into the shared libraries. The Makefile includes these paths in the include flags:
```makefile
CFLAGS   += ... -I./otherarch/sdcpp -I./otherarch/ttscpp/include -I./otherarch/qwen3tts
CXXFLAGS += ... -I./otherarch/sdcpp -I./otherarch/ttscpp/include -I./otherarch/qwen3tts
```
[Makefile:58-59]()

**Sources:** [Makefile:58-59](), [.gitignore:133-155]()

---

# Page: Compiling Backend Variants

# Compiling Backend Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [koboldcpp.sh](koboldcpp.sh)
- [make_pyinstaller.bat](make_pyinstaller.bat)
- [make_pyinstaller.sh](make_pyinstaller.sh)
- [make_pyinstaller_cuda.bat](make_pyinstaller_cuda.bat)

</details>



## Purpose and Scope

This page documents the compilation of different hardware backend library variants in KoboldCpp. The build system produces multiple shared libraries (`.so`/`.dll` files), each optimized for specific hardware capabilities and instruction sets. At runtime, the Python orchestrator selects the best available variant for the user's system based on hardware detection.

For general build system overview and usage, see [9.1](). For runtime backend selection logic, see [5.1](). For shader compilation details, see [9.3]().

## Backend Variant Architecture

KoboldCpp compiles multiple library variants from the same source code using conditional compilation flags. Each variant is a complete shared library exposing the same API but with different backend implementations enabled.

### Backend Compilation Flow

The following diagram bridges the high-level system names to the specific code entities and compilation flags used to generate them.

**Backend Compilation Map**
```mermaid
graph TB
    subgraph "Source Code Entities"
        GGML_CPU["ggml/src/ggml-cpu/ggml-cpu.cpp<br/>CPU Backend Core"]
        GGML_CUDA["ggml/src/ggml-cuda/*.cu<br/>CUDA Kernels"]
        GGML_VK["ggml/src/ggml-vulkan/ggml-vulkan.cpp<br/>Vulkan Backend"]
        GGML_HIP["ggml/src/ggml-cuda/ (compiled as HIP)<br/>HIP/ROCm Backend"]
        GGML_METAL["ggml/src/ggml-metal/ggml-metal.cpp<br/>Metal Backend"]
    end
    
    subgraph "Preprocessor Definitions"
        DEF_CPU["GGML_USE_CPU<br/>GGML_USE_CPU_REPACK"]
        DEF_CUDA["GGML_USE_CUDA<br/>SD_USE_CUDA"]
        DEF_VK["GGML_USE_VULKAN<br/>SD_USE_VULKAN"]
        DEF_HIP["GGML_USE_HIP<br/>GGML_USE_CUDA"]
        DEF_METAL["GGML_USE_METAL<br/>SD_USE_METAL"]
    end
    
    subgraph "Library Artifacts"
        LIB_DEF["koboldcpp_default.so/dll<br/>(AVX2 Optimized)"]
        LIB_CU["koboldcpp_cublas.so/dll<br/>(NVIDIA GPU)"]
        LIB_VK["koboldcpp_vulkan.so/dll<br/>(Cross-Vendor GPU)"]
        LIB_HIP["koboldcpp_hipblas.so/dll<br/>(AMD ROCm)"]
        LIB_MTL["koboldcpp_metal.so<br/>(Apple Silicon)"]
    end
    
    GGML_CPU --> DEF_CPU
    DEF_CPU --> LIB_DEF
    
    GGML_CUDA --> DEF_CUDA
    DEF_CUDA --> LIB_CU
    
    GGML_VK --> DEF_VK
    DEF_VK --> LIB_VK
    
    GGML_HIP --> DEF_HIP
    DEF_HIP --> LIB_HIP
    
    GGML_METAL --> DEF_METAL
    DEF_METAL --> LIB_MTL
```

Sources: [Makefile:58-59](), [Makefile:104-106](), [Makefile:309](), [Makefile:333](), [CMakeLists.txt:101-102]()

---

## CPU Backend Variants

The build system produces three primary CPU-only variants targeting different SIMD (Single Instruction, Multiple Data) instruction sets to ensure compatibility with older hardware while providing high performance on modern CPUs.

### 1. Default Variant (AVX2/FMA)
The default variant (`koboldcpp_default`) targets modern x86_64 CPUs. It enables AVX2, FMA, and F16C instructions for optimal tensor processing.

**Compilation flags** [Makefile:178-179]():
```makefile
FULLCFLAGS += -mavx2 -msse3 -mssse3 -mfma -mf16c -mavx
```

### 2. NoAVX2 Variant
The `koboldcpp_noavx2` variant is for older CPUs (e.g., Ivy Bridge or older AMD FX) that support AVX but lack AVX2 instructions.

**Compilation flags** [Makefile:179]():
```makefile
SIMPLECFLAGS += -mavx -msse3 -mssse3
```

### 3. Failsafe Variant
The `koboldcpp_failsafe` variant provides maximum compatibility, targeting the SSE3 instruction set. It is used as a last resort if no higher SIMD levels are detected.

**Compilation flags** [Makefile:169](), [Makefile:104]():
```makefile
SIMPLERCFLAGS += -msse3 -mssse3
FAILSAFE_FLAGS = -DUSE_FAILSAFE
```

Sources: [Makefile:113-117](), [Makefile:167-187]()

---

## GPU Backend Variants

GPU variants include specialized kernels and link against hardware-specific driver libraries.

### CUDA Backend (NVIDIA)
The CUDA backend uses `nvcc` to compile GPU kernels. It targets multiple compute architectures to remain "portable" across different NVIDIA GPU generations.

**Architecture Targeting Logic** [CMakeLists.txt:136-147]():
*   **CUDA 13+**: Targets `75-virtual;80-virtual;86-virtual` (Turing, Ampere).
*   **CUDA 12**: Targets `50-virtual;61-virtual;75-virtual;80-virtual` (Maxwell, Pascal, Turing, Ampere).
*   **CUDA 11**: Targets `35-virtual;50-virtual;61-virtual;75-virtual` (Kepler to Turing).

**Library Outputs**: `koboldcpp_cublas.dll` (Windows) or `koboldcpp_cublas.so` (Linux).

### Vulkan Backend (Cross-Platform)
The Vulkan backend is vendor-agnostic. It relies on pre-compiled SPIR-V shaders embedded into the binary.

**Key Definition** [Makefile:105]():
```makefile
VULKAN_FLAGS = -DGGML_USE_VULKAN
```
Note that `SD_USE_VULKAN` is also defined for Vulkan builds, as seen in [Makefile:333]().

### HIP/ROCm Backend (AMD)
The HIP backend allows AMD GPUs to run kernels originally written for CUDA. It uses the `hipcc` compiler and targets specific `offload-arch` values.

**Portable GPU Targets** [Makefile:276-279]():
Targets include `gfx803`, `gfx900`, `gfx1030`, `gfx1100`, and the new `gfx1200` series.

Sources: [Makefile:209-251](), [Makefile:276-320](), [CMakeLists.txt:91-153]()

---

## The LLAMA_PORTABLE Flag

The `LLAMA_PORTABLE` flag is critical for distributing binaries. When enabled, it prevents the compiler from using `-march=native`, which would lock the binary to the specific CPU model used for compilation.

**Implementation** [Makefile:168-187]():
*   If `LLAMA_PORTABLE` is **NOT** defined: Uses `-march=native -mtune=native`.
*   If `LLAMA_PORTABLE` **IS** defined: Manually specifies a baseline of compatible instruction sets (e.g., `-mavx2` or `-msse3`) based on the intended variant.

Sources: [Makefile:168-187](), [README.md:65]()

---

## Object Mapping and Critical Functions

Because different backends require different optimizations for the same logical operations, critical files like `ggml-quants.c` and `sgemm.cpp` are compiled multiple times with different flags and mapped to specific object sets.

### SIMD-Specific Object Mapping
The build system manages four distinct sets of object files to build the various libraries.

**Code Entity to Object Set Mapping**
```mermaid
graph LR
    subgraph "Source Files"
        QUANTS["ggml-quants.c"]
        SGEMM["sgemm.cpp"]
        MAPPER["kcpp-quantmapper.cpp"]
    end

    subgraph "Object Variants"
        SET_FULL["OBJS_FULL<br/>(AVX2 Flags)"]
        SET_SIMPLE["OBJS_SIMPLE<br/>(AVX Flags)"]
        SET_FAIL["OBJS_FAILSAFE<br/>(SSE3 Flags)"]
    end

    QUANTS -->|FULLCFLAGS| SET_FULL
    QUANTS -->|SIMPLECFLAGS| SET_SIMPLE
    QUANTS -->|NONECFLAGS| SET_FAIL

    SGEMM -->|FULLCFLAGS| SET_FULL
    SGEMM -->|SIMPLECFLAGS| SET_SIMPLE
    SGEMM -->|NONECFLAGS| SET_FAIL
```

**Key Object Definitions** [Makefile:113-116]():
*   `OBJS_FULL`: Uses `ggml-alloc.o`, `ggml-cpu-traits.o`, `ggml-quants.o`, `ggml-cpu-quants.o`, `kcpp-quantmapper.o`, `kcpp-repackmapper.o`, `unicode.o`, `unicode-common.o`, `unicode-data.o`, `ggml-threading.o`, `ggml-cpu-cpp.o`, `gguf.o`, `sgemm.o`, `common.o`, `common-json.o`, `speculative.o`, `llama-impl.o`, `sampling.o`, `budget.o`, `kcpputils.o`, `kcppllmutils.o`, `mtmdaudio.o`, `ggml-rpc.o`, `transport.o`, `hash.o`.
*   `OBJS_SIMPLE`: Uses `ggml-alloc.o`, `ggml-cpu-traits.o`, `ggml-quants_noavx2.o`, `ggml-cpu-quants.o`, `kcpp-quantmapper_noavx2.o`, `kcpp-repackmapper_noavx2.o`, `unicode.o`, `unicode-common.o`, `unicode-data.o`, `ggml-threading.o`, `ggml-cpu-cpp.o`, `gguf.o`, `sgemm_noavx2.o`, `common.o`, `common-json.o`, `speculative.o`, `llama-impl.o`, `sampling.o`, `budget.o`, `kcpputils.o`, `kcppllmutils.o`, `mtmdaudio.o`, `ggml-rpc.o`, `transport.o`, `hash.o`.
*   `OBJS_FAILSAFE`: Uses `ggml-alloc.o`, `ggml-cpu-traits.o`, `ggml-quants_failsafe.o`, `ggml-cpu-quants.o`, `kcpp-quantmapper_failsafe.o`, `kcpp-repackmapper_failsafe.o`, `unicode.o`, `unicode-common.o`, `unicode-data.o`, `ggml-threading.o`, `ggml-cpu-cpp.o`, `gguf.o`, `sgemm_failsafe.o`, `common.o`, `common-json.o`, `speculative.o`, `llama-impl.o`, `sampling.o`, `budget.o`, `kcpputils.o`, `kcppllmutils.o`, `mtmdaudio.o`, `ggml-rpc.o`, `transport.o`, `hash.o`.

Sources: [Makefile:113-117](), [Makefile:562-605]()

---

## Metal Backend Shader Merging

On macOS, the Metal backend requires a unified shader source. The Makefile performs a "merging" step to resolve includes before compilation.

**Implementation** [Makefile:350-358]():
The process uses `sed` to inline `ggml-common.h` and `ggml-metal-impl.h` into a temporary file `ggml-metal-embed.metal.tmp`, which is then finalized as `ggml-metal-merged.metal`. This file is then embedded into the Objective-C object `ggml-metal-device-m.o`.

Sources: [Makefile:350-358]()

---

# Page: Shader Compilation

# Shader Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-metal/ggml-metal-common.cpp](ggml/src/ggml-metal/ggml-metal-common.cpp)
- [ggml/src/ggml-metal/ggml-metal-common.h](ggml/src/ggml-metal/ggml-metal-common.h)
- [ggml/src/ggml-metal/ggml-metal-context.m](ggml/src/ggml-metal/ggml-metal-context.m)
- [ggml/src/ggml-metal/ggml-metal-device.cpp](ggml/src/ggml-metal/ggml-metal-device.cpp)
- [ggml/src/ggml-metal/ggml-metal-device.h](ggml/src/ggml-metal/ggml-metal-device.h)
- [ggml/src/ggml-metal/ggml-metal-device.m](ggml/src/ggml-metal/ggml-metal-device.m)
- [ggml/src/ggml-metal/ggml-metal-impl.h](ggml/src/ggml-metal/ggml-metal-impl.h)
- [ggml/src/ggml-metal/ggml-metal-ops.cpp](ggml/src/ggml-metal/ggml-metal-ops.cpp)
- [ggml/src/ggml-metal/ggml-metal-ops.h](ggml/src/ggml-metal/ggml-metal-ops.h)
- [ggml/src/ggml-metal/ggml-metal.cpp](ggml/src/ggml-metal/ggml-metal.cpp)
- [ggml/src/ggml-metal/kernels/misc.metal](ggml/src/ggml-metal/kernels/misc.metal)
- [ggml/src/ggml-metal/kernels/mul_mv.metal](ggml/src/ggml-metal/kernels/mul_mv.metal)
- [ggml/src/ggml-vulkan/ggml-vulkan.cpp](ggml/src/ggml-vulkan/ggml-vulkan.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl](ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl](ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp](ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp](ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp)

</details>



## Purpose and Scope

This document describes the shader compilation process in KoboldCpp for both Vulkan and Metal backends. It covers how GLSL shaders are compiled to SPIR-V for Vulkan, how Metal shaders are compiled or loaded, and the build-time tooling that generates shader variants. For information about the runtime usage of compiled shaders and pipeline creation, see [Hardware Acceleration](#5) and [Backend Selection and Configuration](#5.1).

## Compilation Architecture

KoboldCpp uses different shader compilation strategies for its GPU backends:

Title: Shader Compilation Workflow
```mermaid
graph TB
    subgraph "Build Time"
        GLSLSource["GLSL Shader Sources<br/>*.comp files"]
        MetalSource["Metal Shader Source<br/>ggml-metal.metal"]
        
        ShaderGen["vulkan-shaders-gen.cpp<br/>Generator Tool"]
        GLSLC["glslc Compiler"]
        MetalC["Metal Compiler<br/>(optional pre-compile)"]
        
        GLSLSource --> ShaderGen
        ShaderGen --> GLSLC
        GLSLC --> SPIRV["SPIR-V Binaries<br/>*.spv files"]
        
        MetalSource --> MetalC
        MetalC --> MetalLib["default.metallib<br/>(optional)"]
    end
    
    subgraph "Embedding"
        SPIRV --> HeaderGen["C++ Header Generation"]
        HeaderGen --> VulkanHeaders["ggml-vulkan-shaders.hpp"]
        
        MetalLib --> MetalEmbed["Embedded Binary<br/>(if GGML_METAL_EMBED_LIBRARY)"]
    end
    
    subgraph "Runtime"
        VulkanHeaders --> VulkanBackend["Vulkan Backend<br/>ggml-vulkan.cpp"]
        MetalLib --> MetalDevice["Metal Device<br/>ggml-metal-device.m"]
        MetalSource --> MetalDevice
        MetalEmbed --> MetalDevice
        
        VulkanBackend --> PipelineCreation["Pipeline Creation<br/>vk::ShaderModule"]
        MetalDevice --> MetalPipelineCreation["Pipeline Creation<br/>MTLComputePipelineState"]
    end
```
Sources: [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:1-100](), [ggml/src/ggml-metal/ggml-metal-device.m:105-259]()

## Vulkan Shader Compilation

### Build-Time Shader Generator

The Vulkan backend uses a build-time code generator `vulkan-shaders-gen.cpp` that compiles GLSL compute shaders into SPIR-V binaries and generates C++ header files containing the compiled bytecode.

Title: Vulkan Generator Data Flow
```mermaid
graph LR
    Input["Input Shaders<br/>mul_mm.comp<br/>flash_attn.comp<br/>etc."]
    
    Generator["vulkan-shaders-gen.cpp<br/>main()"]
    
    subgraph "Generation Process"
        ProcessShaders["process_shaders()"]
        StringToSPV["string_to_spv()"]
        ExecuteGLSLC["execute_command()<br/>calls glslc"]
        WriteOutput["write_file_if_changed()"]
    end
    
    subgraph "Compiler Invocation"
        GLSLC["glslc"]
        Args["Arguments:<br/>-fshader-stage=compute<br/>--target-env=vulkan1.2/1.3<br/>-O (optimization)<br/>-D defines"]
    end
    
    Output["Output Files:<br/>*.spv (binaries)<br/>ggml-vulkan-shaders.hpp<br/>ggml-vulkan-shaders.cpp"]
    
    Input --> Generator
    Generator --> ProcessShaders
    ProcessShaders --> StringToSPV
    StringToSPV --> ExecuteGLSLC
    ExecuteGLSLC --> GLSLC
    GLSLC --> Args
    StringToSPV --> WriteOutput
    WriteOutput --> Output
```

The generator performs concurrent compilation using a thread pool to speed up the build process:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `execute_command()` | Spawns compiler process | Handles stdout/stderr capture across platforms [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:102-206]() |
| `string_to_spv()` | Compiles single shader variant | Calls `glslc` with specific defines [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:338-442]() |
| `acquire_compile_slot()` | Concurrency control | Limits simultaneous compilations via `ASYNCIO_CONCURRENCY` [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:35-35]() |
| `matmul_shaders()` | Generates matrix multiplication variants | Creates specialized versions for different data types [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:614-693]() |
| `process_shaders()` | Entry point for shader generation | Orchestrates compilation of all shader variants [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:1100-1100]() |

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:95-195](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:338-442](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:614-693](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:34-34]()

### Shader Variants and Specialization

The generator creates multiple variants of each shader with different compile-time configurations. This allows the runtime to select optimized shaders based on tensor types and operation parameters.

Title: Vulkan Shader Variant Hierarchy
```mermaid
graph TB
    BaseShader["Base Shader Template<br/>mul_mm.comp"]
    
    subgraph "Type Variants"
        F32["matmul_f32_f32<br/>DATA_A_F32=1<br/>B_TYPE=float"]
        F16["matmul_f16_f16<br/>DATA_A_F16=1<br/>B_TYPE=float16_t"]
        Q4["matmul_q4_0_f32<br/>DATA_A_Q4_0=1<br/>B_TYPE=float"]
        BF16["matmul_bf16<br/>DATA_A_BF16=1<br/>B_TYPE=bfloat16_t"]
    end
    
    subgraph "Optimization Variants"
        Aligned["*_aligned<br/>ALIGNED=1<br/>LOAD_VEC_A=8<br/>LOAD_VEC_B=8"]
        Unaligned["*_unaligned<br/>LOAD_VEC_A=1"]
    end
    
    subgraph "Accumulator Precision"
        F32Acc["*_fp32<br/>ACC_TYPE=float"]
        F16Acc["*_f16acc<br/>ACC_TYPE=float16_t"]
    end
    
    subgraph "Cooperative Matrix"
        NoCoopMat["Standard<br/>no COOPMAT"]
        CoopMat1["*_cm1<br/>COOPMAT=1<br/>VK_KHR_cooperative_matrix"]
        CoopMat2["*_cm2<br/>COOPMAT2=1<br/>VK_NV_cooperative_matrix2"]
    end
    
    BaseShader --> F32
    BaseShader --> F16
    BaseShader --> Q4
    BaseShader --> BF16
    
    F32 --> Aligned
    F32 --> Unaligned
    
    F16 --> F32Acc
    F16 --> F16Acc
    
    F16Acc --> NoCoopMat
    F16Acc --> CoopMat1
    F16Acc --> CoopMat2
```

Example variant generation for matrix multiplication:
```cpp
// From vulkan-shaders-gen.cpp
matmul_shaders(fp16=true, matmul_id_type=NONE, coopmat=false, coopmat2=false, f16acc=false);
// Generates: matmul_f32_f16, matmul_f32_f16_aligned, matmul_f16, matmul_f16_aligned,
//            matmul_q4_0_f16, matmul_q4_0_f16_aligned, etc.
```
Sources: [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:444-612](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:540-611]()

### GLSLC Compiler Options

The shader generator invokes `glslc` with specific options to control compilation:

| Option | Purpose | Conditional Usage |
|--------|---------|-------------------|
| `-fshader-stage=compute` | Specifies compute shader stage | Always |
| `--target-env=vulkan1.2` | Standard Vulkan target | Default |
| `--target-env=vulkan1.3` | Extended features (coopmat2) | For `*_cm2` shaders |
| `-O` | Enable SPIR-V optimization | Disabled for coopmat, bf16, rope shaders |
| `-D<NAME>=<VALUE>` | Preprocessor defines | Per-variant configuration |

Optimization is selectively disabled to work around compiler bugs:
```cpp
// disable spirv-opt for coopmat shaders for https://github.com/ggml-org/llama.cpp/issues/10734
if (!coopmat && name.find("bf16") == std::string::npos && name.find("rope") == std::string::npos) {
    cmd.push_back("-O");
}
```
Sources: [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:338-413](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:348-352]()

## Metal Shader Compilation

### Library Loading Strategy

The Metal backend supports three loading strategies with automatic fallback in `ggml_metal_library_init` [ggml/src/ggml-metal/ggml-metal-device.m:200-200]():

Title: Metal Library Initialization Fallback
```mermaid
graph TD
    Start["ggml_metal_library_init()"]
    
    CheckEmbed{"GGML_METAL_EMBED_LIBRARY<br/>defined?"}
    UseEmbed["Load from embedded<br/>ggml_metallib_start/end<br/>binary data"]
    
    CheckBundle{"default.metallib<br/>in bundle?"}
    LoadBundle["Load from<br/>newLibraryWithURL()"]
    
    CheckEnv{"GGML_METAL_PATH_RESOURCES<br/>set?"}
    UseEnv["Load source from<br/>ggml-metal-merged.metal"]
    UseCwd["Load source from<br/>ggml-metal.metal"]
    
    Compile["Compile with<br/>newLibraryWithSource()"]
    
    Success["MTLLibrary created"]
    Fail["Initialization failed"]
    
    Start --> CheckEmbed
    CheckEmbed -->|Yes| UseEmbed
    CheckEmbed -->|No| CheckBundle
    UseEmbed --> Success
    
    CheckBundle -->|Yes| LoadBundle
    CheckBundle -->|No| CheckEnv
    LoadBundle --> Success
    
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| CheckCwd
    CheckCwd["Check CWD for source"]
    
    UseEnv --> Compile
    CheckCwd --> Compile
    Compile -->|Success| Success
    Compile -->|Error| Fail
```
Sources: [ggml/src/ggml-metal/ggml-metal-device.m:105-248]()

### Runtime Compilation

When compiling from source at runtime, the Metal backend configures preprocessor macros based on device capabilities:

| Macro | Purpose | Conditional |
|-------|---------|-------------|
| `GGML_METAL_HAS_BF16` | Enable bfloat16 support | Device supports `MTLGPUFamilyMetal3_GGML` [ggml/src/ggml-metal/ggml-metal-device.m:210-210]() |
| `GGML_METAL_HAS_TENSOR` | Enable tensor operations | Device supports `MTLGPUFamilyMetal4_GGML` [ggml/src/ggml-metal/ggml-metal-device.m:211-211]() |
| `GGML_METAL_EMBED_LIBRARY` | Use embedded headers | Build-time flag [ggml/src/ggml-metal/ggml-metal-device.m:34-40]() |

Sources: [ggml/src/ggml-metal/ggml-metal-device.m:24-40](), [ggml/src/ggml-metal/ggml-metal-device.m:210-243]()

### Pipeline Compilation with Specialization Constants

Metal pipelines support function constants for runtime specialization via the `ggml_metal_cv` wrapper [ggml/src/ggml-metal/ggml-metal-device.h:20-20]():

Title: Metal Specialization Flow
```mermaid
graph LR
    BaseFn["Base Function Name<br/>(e.g. kernel_flash_attn_ext)"]
    
    subgraph "Specialization"
        CV["ggml_metal_cv_init()"]
        SetConsts["ggml_metal_cv_set_int32()"]
    end
    
    subgraph "Compilation"
        Compile["ggml_metal_library_compile_pipeline()"]
        NewFn["newFunctionWithName:<br/>constantValues:"]
        NewPipeline["newComputePipelineState<br/>WithFunction:"]
    end
    
    Pipeline["ggml_metal_pipeline_t<br/>Cached in ggml_metal_pipelines"]
    
    BaseFn --> CV
    CV --> SetConsts
    SetConsts --> Compile
    Compile --> NewFn
    NewFn --> NewPipeline
    NewPipeline --> Pipeline
```

Example usage for flash attention in `ggml-metal-device.cpp`:
```cpp
ggml_metal_cv_t cv = ggml_metal_cv_init();
ggml_metal_cv_set_int32(cv, ne00, FC_FLASH_ATTN_EXT + 0);
ggml_metal_cv_set_int32(cv, ne01, FC_FLASH_ATTN_EXT + 1);
// ...
res = ggml_metal_library_compile_pipeline(lib, "kernel_flash_attn_ext", name, cv);
ggml_metal_cv_free(cv);
```
Sources: [ggml/src/ggml-metal/ggml-metal-device.h:20-36](), [ggml/src/ggml-metal/ggml-metal-device.m:43-67](), [ggml/src/ggml-metal/ggml-metal-device.cpp:28-60](), [ggml/src/ggml-metal/ggml-metal-device.cpp:500-598]()

## Shader Type System

Both backends use preprocessor definitions to handle different tensor types:

| Vulkan Define | Metal Define | Type | Purpose |
|---------------|--------------|------|---------|
| `DATA_A_F32` | N/A (direct) | `float` | Full precision |
| `DATA_A_F16` | N/A (direct) | `float16_t` / `half` | Half precision |
| `DATA_A_BF16` | `GGML_METAL_HAS_BF16` | `bfloat16_t` / `bfloat` | Brain float |
| `DATA_A_Q4_0` | N/A (block) | `block_q4_0` | 4-bit quantization |
| `DATA_A_Q8_0` | N/A (block) | `block_q8_0` | 8-bit quantization |

Quantized types require dequantization functions included at compile time. In Vulkan, this is handled via `dequant_funcs.glsl` or `dequant_funcs_cm2.glsl`. In Metal, templates are used in `ggml-metal.metal`.

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:1-40](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:19-21](), [ggml/src/ggml-metal/ggml-metal-device.m:210-210]()

## Specialization Constants vs Preprocessor Defines

Both backends use different mechanisms for parameterization:

**Vulkan (Spec Constants):**
Defined in GLSL using `constant_id`:
```glsl
layout (constant_id = 0) const uint BLOCK_SIZE = 64;
layout (constant_id = 1) const uint BM = 64;
```
Sources: [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:103-112]()

**Metal (Function Constants):**
Defined in `ggml-metal-impl.h` and used via `[[function_constant(idx)]]`:
```cpp
#define FC_FLASH_ATTN_EXT          300
#define FC_MUL_MV                  600
```
Sources: [ggml/src/ggml-metal/ggml-metal-impl.h:75-80]()

Spec constants allow the driver to optimize the shader binary at pipeline creation time without requiring recompilation from source, while preprocessor defines (used heavily in Vulkan variant generation) require separate SPIR-V binaries for each configuration.

---

# Page: PyInstaller Packaging

# PyInstaller Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [koboldcpp.sh](koboldcpp.sh)
- [make_pyinstaller.bat](make_pyinstaller.bat)
- [make_pyinstaller.sh](make_pyinstaller.sh)
- [make_pyinstaller_cuda.bat](make_pyinstaller_cuda.bat)

</details>



This page documents the PyInstaller packaging system used to create standalone executables for KoboldCpp. For information about compiling the C++ backend libraries that get packaged, see [9.2 Compiling Backend Variants](). For information about building from source without PyInstaller, see [9.1 Build System Overview]().

## Purpose and Scope

PyInstaller packaging enables KoboldCpp to be distributed as a single standalone executable (`koboldcpp.exe` on Windows, `koboldcpp-linux-x64` on Linux, `koboldcpp-mac-arm64` on macOS) that requires no installation, no external dependencies, and no Python environment [README.md:13-32](). The packaging process bundles:

- The Python interpreter and runtime.
- The main Python orchestration script (`koboldcpp.py`).
- All compiled C++ backend library variants (CPU, CUDA, Vulkan, HIP, etc.).
- Embedded UI resources (`embd_res`), chat adapters, and licenses [make_pyinstaller.bat:3]().

Users can download and run the executable directly. The executable automatically detects hardware and selects the appropriate backend at runtime [README.md:31-33]().

## Packaging Architecture

The following diagram illustrates how the Python orchestration layer and C++ libraries are unified into a single artifact.

**Diagram: PyInstaller Packaging Process**
```mermaid
graph TB
    subgraph "Source Components"
        PYSCRIPT["koboldcpp.py<br/>Main Orchestrator"]
        PYLIBS["Python Dependencies<br/>customtkinter, jinja2, psutil"]
        CPULIB["koboldcpp_default.dll/so<br/>AVX2 Backend"]
        FAILLIB["koboldcpp_failsafe.dll/so<br/>Failsafe Backend"]
        NOAVX2LIB["koboldcpp_noavx2.dll/so<br/>NoAVX2 Backend"]
        CUDALIB["koboldcpp_cublas.dll/so<br/>CUDA Backend"]
        VKLIB["koboldcpp_vulkan.dll/so<br/>Vulkan Backend"]
        VKNOAVX2LIB["koboldcpp_vulkan_noavx2.dll/so<br/>Vulkan NoAVX2 Backend"]
        VKFAILLIB["koboldcpp_vulkan_failsafe.dll/so<br/>Vulkan Failsafe Backend"]
        HIPLIB["koboldcpp_hipblas.so<br/>HIP/ROCm Backend"]
        UIRES["embd_res/<br/>UI Assets"]
        ADAPTERS["kcpp_adapters/<br/>Chat Adapters"]
        LICENSES["LICENSE.md, MIT_LICENSE_GGML_SDCPP_LLAMACPP_ONLY.md"]
        AGENTS["kcpp_agent.py, json_to_gbnf.py"]
    end
    
    subgraph "PyInstaller Workflow"
        PYINST["PyInstaller Engine"]
        VERFILE["version.txt<br/>Metadata"]
        CMD["make_pyinstaller.bat/sh"]
    end
    
    subgraph "Output Artifacts"
        EXE["koboldcpp.exe / koboldcpp-linux-x64"]
        subgraph "Internal Bundle"
            PYINT["Python Interpreter"]
            ORCH["koboldcpp.py"]
            LIBS["Shared Libraries (.dll/.so)"]
            RESOURCES["Embedded Resources"]
        end
    end
    
    PYSCRIPT --> PYINST
    PYLIBS --> PYINST
    CPULIB --> PYINST
    FAILLIB --> PYINST
    NOAVX2LIB --> PYINST
    CUDALIB --> PYINST
    VKLIB --> PYINST
    VKNOAVX2LIB --> PYINST
    VKFAILLIB --> PYINST
    HIPLIB --> PYINST
    UIRES --> PYINST
    ADAPTERS --> PYINST
    LICENSES --> PYINST
    AGENTS --> PYINST
    VERFILE --> PYINST
    CMD --> PYINST
    
    PYINST --> EXE
    EXE --> PYINT
    EXE --> ORCH
    EXE --> LIBS
    EXE --> RESOURCES
```
**Sources:** [make_pyinstaller.bat:1-3](), [make_pyinstaller.sh:1-18](), [koboldcpp.sh:118-124]()

## Scripted Build Workflows

KoboldCpp provides several scripts to automate the packaging process across different platforms and backend configurations.

### Windows Packaging (`.bat`)
On Windows, two primary batch files handle packaging:
- **`make_pyinstaller.bat`**: Creates `koboldcpp-nocuda.exe`. It bundles CPU (Default, NoAVX2, Failsafe) and Vulkan variants, including `koboldcpp_vulkan_noavx2.dll` [make_pyinstaller.bat:3](). It also packages `simplecpuinfo.exe` and `aria2c-win.exe` [make_pyinstaller.bat:3]().
- **`make_pyinstaller_cuda.bat`**: Creates the standard `koboldcpp.exe`. It includes everything in the nocuda version plus `koboldcpp_cublas.dll` and required NVIDIA runtime DLLs like `cublas64_12.dll`, `cublasLt64_12.dll`, `cudart64_12.dll`, and Visual C++ runtime DLLs [make_pyinstaller_cuda.bat:3]().

### Linux and Conda Workflow (`.sh`)
The `koboldcpp.sh` script provides a comprehensive workflow using `micromamba` to manage a clean build environment:
1. **Environment Setup**: Downloads `micromamba` if not present and creates a localized Conda environment based on `environment.yaml` or `environment-nocuda.yaml` [koboldcpp.sh:8-14](), [koboldcpp.sh:40-42](), [koboldcpp.sh:49-50](). It detects CUDA version or ROCm presence to select the appropriate environment [koboldcpp.sh:24-36]().
2. **Compilation**: Runs `make` with `LLAMA_VULKAN=1`, `LLAMA_CUBLAS=1` (or `LLAMA_HIPBLAS=1` for ROCm), `LLAMA_USE_BUNDLED_GLSLC=1`, `LLAMA_ADD_CONDA_PATHS=1`, and optionally `LLAMA_PORTABLE=1` to ensure the resulting libraries work across different CPUs [koboldcpp.sh:94-97]().
3. **Distribution**: Executes `pyinstaller` with `--onefile` (for final executable) or `--onedir` (for launcher) and `--collect-all` for UI libraries [koboldcpp.sh:113-114](). It handles ROCm/HIP specific paths for AMD GPUs, adding `rocblas` and `libamd_comgr.so` [koboldcpp.sh:118-124](). It also includes portable fallback libraries like `koboldcpp_failsafe.so` and `koboldcpp_noavx2.so` if `KCPP_PORTABLE` is set [koboldcpp.sh:89-90](), [koboldcpp.sh:118-124]().

**Sources:** [make_pyinstaller.bat:1-3](), [make_pyinstaller_cuda.bat:1-3](), [koboldcpp.sh:1-127]()

## Backend Library Variants

To ensure "run anywhere" capability, PyInstaller bundles multiple versions of the C++ core. The Python layer selects the best one at runtime.

| Library Variant | Filename (Windows/Linux) | Build Flags (Makefile) | Purpose |
|:---|:---|:---|:---|
| **Default** | `koboldcpp_default` | `AVX2`, `FMA`, `F16C` | Standard modern CPUs [Makefile:113]() |
| **NoAVX2** | `koboldcpp_noavx2` | `AVX`, `SSE3` | Older CPUs (Pre-2013) [Makefile:114]() |
| **Failsafe** | `koboldcpp_failsafe` | `USE_FAILSAFE` | Maximum compatibility [Makefile:116]() |
| **CUDA** | `koboldcpp_cublas` | `GGML_USE_CUDA` | NVIDIA GPU acceleration [Makefile:105]() |
| **Vulkan** | `koboldcpp_vulkan` | `GGML_USE_VULKAN` | Cross-vendor GPU acceleration [Makefile:104]() |
| **Vulkan NoAVX2** | `koboldcpp_vulkan_noavx2` | `GGML_USE_VULKAN`, `LLAMA_NOAVX2=1` | Vulkan for older CPUs [make_pyinstaller.bat:3]() |
| **Vulkan Failsafe** | `koboldcpp_vulkan_failsafe` | `GGML_USE_VULKAN`, `USE_FAILSAFE` | Vulkan for maximum compatibility [koboldcpp.sh:89]() |
| **HIP** | `koboldcpp_hipblas` | `LLAMA_HIPBLAS` | AMD ROCm acceleration [koboldcpp.sh:95]() |

**Sources:** [Makefile:104-116](), [koboldcpp.sh:94-97](), [make_pyinstaller.bat:3](), [make_pyinstaller.sh:14-17]()

## Library Selection Logic

The association between the packaged files and the code entities is managed during the initialization phase of `koboldcpp.py`.

**Diagram: Entity Association (Code to Files)**
```mermaid
graph LR
    subgraph "Python Entity Space"
        L_DEF["lib_default"]
        L_FAIL["lib_failsafe"]
        L_NOAVX2["lib_noavx2"]
        L_CU["lib_cublas"]
        L_VK["lib_vulkan"]
        L_VK_NOAVX2["lib_vulkan_noavx2"]
        L_VK_FAIL["lib_vulkan_failsafe"]
        L_HIP["lib_hipblas"]
    end

    subgraph "File System (Bundled)"
        F_DEF["koboldcpp_default.dll / .so"]
        F_FAIL["koboldcpp_failsafe.dll / .so"]
        F_NOAVX2["koboldcpp_noavx2.dll / .so"]
        F_CU["koboldcpp_cublas.dll / .so"]
        F_VK["koboldcpp_vulkan.dll / .so"]
        F_VK_NOAVX2["koboldcpp_vulkan_noavx2.dll / .so"]
        F_VK_FAIL["koboldcpp_vulkan_failsafe.dll / .so"]
        F_HIP["koboldcpp_hipblas.so"]
    end

    L_DEF -.->|pick_existant_file| F_DEF
    L_FAIL -.->|pick_existant_file| F_FAIL
    L_NOAVX2 -.->|pick_existant_file| F_NOAVX2
    L_CU -.->|pick_existant_file| F_CU
    L_VK -.->|pick_existant_file| F_VK
    L_VK_NOAVX2 -.->|pick_existant_file| F_VK_NOAVX2
    L_VK_FAIL -.->|pick_existant_file| F_VK_FAIL
    L_HIP -.->|pick_existant_file| F_HIP
    
    subgraph "Runtime Loading"
        CDLL["ctypes.CDLL()"]
        INIT["init_library()"]
    end

    INIT -->|Selects| L_CU
    L_CU --> CDLL
```

### Key Functions
- **`pick_existant_file()`**: Searches for the correct library extension based on the OS (`.dll` for NT, `.so` for Posix) and checks for the existence of precompiled variants.
- **`init_library()`**: The core logic that parses command-line flags (e.g., `--usecuda`, `--usevulkan`) and decides which `libname` to pass to `ctypes.CDLL()`.

**Sources:** [koboldcpp.py:477-518](), [koboldcpp.py:521-636]()

## Build Artifacts and Distribution

The final output of the PyInstaller process is a set of platform-specific binaries hosted on the GitHub releases page.

- **Windows**: `koboldcpp.exe` (includes CUDA 12) [README.md:32]().
- **Linux**: `koboldcpp-linux-x64` (standard) and `koboldcpp-linux-x64-oldpc` (for older glibc/CPUs) [README.md:40-44]().
- **macOS**: `koboldcpp-mac-arm64` (native Apple Silicon M1/M2/M3 support) [README.md:50-51]().

**Sources:** [README.md:32-51](), [.gitignore:85-88]()

---

# Page: CI/CD and Deployment

# CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/kcpp-build-release-linux-cu13.yaml](.github/workflows/kcpp-build-release-linux-cu13.yaml)
- [.github/workflows/kcpp-build-release-linux-oldpc.yaml](.github/workflows/kcpp-build-release-linux-oldpc.yaml)
- [.github/workflows/kcpp-build-release-linux-rocm.yaml](.github/workflows/kcpp-build-release-linux-rocm.yaml)
- [.github/workflows/kcpp-build-release-linux.yaml](.github/workflows/kcpp-build-release-linux.yaml)
- [.github/workflows/kcpp-build-release-macos.yaml](.github/workflows/kcpp-build-release-macos.yaml)
- [.github/workflows/kcpp-build-release-win-oldpc.yaml](.github/workflows/kcpp-build-release-win-oldpc.yaml)
- [.github/workflows/kcpp-build-release-win.yaml](.github/workflows/kcpp-build-release-win.yaml)
- [.github/workflows/test-unofficial-arm64.yaml](.github/workflows/test-unofficial-arm64.yaml)
- [.github/workflows/test-unofficial-linux-olderpc.yaml](.github/workflows/test-unofficial-linux-olderpc.yaml)
- [.github/workflows/test-unofficial-win-olderpc.yaml](.github/workflows/test-unofficial-win-olderpc.yaml)
- [.github/workflows/test-unofficial-win-oldpc-avx2.yaml](.github/workflows/test-unofficial-win-oldpc-avx2.yaml)
- [environment-nocuda.yaml](environment-nocuda.yaml)
- [environment.yaml](environment.yaml)
- [kcpp_agent.py](kcpp_agent.py)
- [make_pyinstaller_cuda_oldpc.bat](make_pyinstaller_cuda_oldpc.bat)
- [make_pyinstaller_oldpc.bat](make_pyinstaller_oldpc.bat)
- [requirements.txt](requirements.txt)

</details>



This page covers containerization, server deployment options, and production configurations for KoboldCpp. It explains Docker setup, CI/CD release pipelines, standalone server deployment, and the high-density Router Mode for multi-model serving.

## Deployment Architecture Overview

KoboldCpp is designed for high portability, supporting multiple backends and deployment targets through a unified Python orchestration layer or a specialized C++ server binary.

### Deployment Flow and Code Entities

```mermaid
graph TB
    subgraph "Entry Points"
        KCPP_PY["koboldcpp.py<br/>(Main Entry)"]
        KCPP_SH["koboldcpp.sh<br/>(Linux Launcher)"]
MAKE_PYI_BAT["make_pyinstaller.bat<br/>(Windows Packaging)"]
    end
    
    subgraph "CI/CD & Environment"
        GH_ACTIONS[".github/workflows/"]
        ENV_YAML["environment.yaml<br/>(Conda/Mamba)"]
        DOCKER["Docker Hub<br/>(koboldai/koboldcpp)"]
    end
    
    subgraph "Server Binaries"
        LLAMA_SRV["llama-server<br/>(C++ Binary)"]
        SRV_MODELS["server-models.cpp<br/>(Router Logic)"]
        SRV_QUEUE["server-queue.cpp<br/>(Request Handling)"]
    end

    KCPP_PY -->|Uses| ENV_YAML
    KCPP_SH -->|Builds| LLAMA_SRV
    GH_ACTIONS -->|Triggers| KCPP_SH
    GH_ACTIONS -->|Triggers| MAKE_PYI_BAT
    MAKE_PYI_BAT -->|Bundles| KCPP_PY
    
    DOCKER -->|Runs| KCPP_PY
    LLAMA_SRV -->|Implements| SRV_MODELS
    SRV_MODELS -->|Manages| SRV_QUEUE
    
    style KCPP_PY fill:#f9f9f9
    style LLAMA_SRV fill:#f9f9f9
```
Sources: [.github/workflows/kcpp-build-release-linux.yaml:50-54](), [environment.yaml:1-25](), [make_pyinstaller_cuda_oldpc.bat:1-3]()

## Docker Deployment

KoboldCpp provides containerized environments to simplify dependency management, particularly for complex GPU backends like CUDA and ROCm.

### Official Container Usage
The official images are pre-configured with `LLAMA_PORTABLE=1` to ensure compatibility across various CPU architectures within the container environment.

```bash
# Standard CPU/Vulkan deployment
docker run -p 5001:5001 -v /path/to/models:/models koboldai/koboldcpp --model /models/my_model.gguf

# CUDA-accelerated deployment
docker run --gpus all -p 5001:5001 -v /path/to/models:/models koboldai/koboldcpp --model /models/my_model.gguf --usecuda --gpulayers 40
```

### ROCm (AMD GPU) Docker Workflow
For AMD hardware, KoboldCpp utilizes specialized ROCm dev containers to compile and run the HIP backend. This is automated in the CI pipeline using the `rocm/dev-ubuntu-22.04:7.14.0-full` image.

```mermaid
graph LR
    subgraph "ROCm Build Container"
        ROCM_IMG["rocm/dev-ubuntu-22.04:7.14.0-full"]
        KCPP_SH_DIST["./koboldcpp.sh dist"]
        LIBS["Tcl/Tk Libraries"]
    end
    
    ROCM_IMG --> KCPP_SH_DIST
    KCPP_SH_DIST -->|Requires| LIBS
    KCPP_SH_DIST -->|Produces| BIN_ROCM["koboldcpp-linux-x64-rocm"]
```
Sources: [.github/workflows/kcpp-build-release-linux-rocm.yaml:43-57](), [.github/workflows/kcpp-build-release-linux.yaml:11-13]()

## CI/CD and Release Pipelines

KoboldCpp uses GitHub Actions to automate the build and distribution of binaries for Windows, Linux, and macOS. These workflows handle the complexities of cross-compilation and dependency bundling.

### Workflow Matrix
| Workflow File | Target Platform | Key Features |
|:---|:---|:---|
| `.github/workflows/kcpp-build-release-win.yaml` | Windows (Server 2022) | VS2019, CUDA 12.1, w64devkit, PyInstaller |
| `.github/workflows/kcpp-build-release-linux.yaml` | Linux (Ubuntu 20.04) | CUDA 12.1, `koboldcpp.sh` dist script |
| `.github/workflows/kcpp-build-release-macos.yaml` | macOS (ARM64) | Metal acceleration, `create_ver_file.sh` |
| `.github/workflows/kcpp-build-release-win-oldpc.yaml` | Legacy Windows | CUDA 11.4, NOAVX2 flags, legacy CuBLAS DLLs |
| `.github/workflows/kcpp-build-release-linux-rocm.yaml` | Linux ROCm | ROCm container, HIP backend |
| `.github/workflows/kcpp-build-release-linux-oldpc.yaml` | Legacy Linux | CUDA 11.4, NOAVX1 flags |
| `.github/workflows/kcpp-build-release-linux-cu13.yaml` | Linux CUDA 13 | CUDA 13.0 |

### Release Asset Generation
The pipeline generates several variants of the application to ensure "it just works" on different hardware:
1. **CUDA Variant**: Bundles `cublas64_12.dll` and `cublasLt64_12.dll` [ .github/workflows/kcpp-build-release-win.yaml:116-120]().
2. **OldPC Variant**: Compiled with `LLAMA_NOAVX2=1` for older CPUs [.github/workflows/kcpp-build-release-win-oldpc.yaml:93]().
3. **Failsafe Variant**: Includes `koboldcpp_failsafe.dll` for maximum compatibility [make_pyinstaller_cuda_oldpc.bat:3]().
4. **ROCm Variant**: Built within a ROCm container for AMD GPUs [.github/workflows/kcpp-build-release-linux-rocm.yaml:42-57]().

```mermaid
graph TD
    A[GitHub Actions Workflow Trigger] --> B{Platform & Configuration}
    B --> C1[Windows Build (.github/workflows/kcpp-build-release-win.yaml)]
    B --> C2[Linux Build (.github/workflows/kcpp-build-release-linux.yaml)]
    B --> C3[macOS Build (.github/workflows/kcpp-build-release-macos.yaml)]
    B --> C4[Windows OldPC Build (.github/workflows/kcpp-build-release-win-oldpc.yaml)]
    B --> C5[Linux ROCm Build (.github/workflows/kcpp-build-release-linux-rocm.yaml)]

    C1 --> D1[Install Python Deps: `customtkinter`, `pyinstaller`, `psutil`, `jinja2`]
    C1 --> D2[Install VS2019, CUDA 12.1, w64devkit]
    C1 --> D3[Build Non-CUDA (Vulkan, Portable)]
    C1 --> D4[Build CUDA (CMake)]
    C1 --> D5[Copy CuBLAS Libraries]
    C1 --> D6[Package PyInstallers: `make_pyinstaller.bat`, `make_pyinstaller_cuda.bat`]
    C1 --> D7[Upload to GitHub Rolling Release]

    C2 --> E1[Install Dependencies: `git`, `curl`, `python3-tk`, `tcl`, `tk`]
    C2 --> E2[Set Tcl/Tk Paths]
    C2 --> E3[Build: `./koboldcpp.sh dist`]
    C2 --> E4[Rename file: `koboldcpp-linux-x64-cuda1210` to `koboldcpp-linux-x64`]
    C2 --> E5[Upload to GitHub Rolling Release]

    C3 --> F1[Install Python Deps: `customtkinter`, `pyinstaller`, `tk`, `jinja2`]
    C3 --> F2[Build Metal: `make LLAMA_METAL=1 koboldcpp_default`]
    C3 --> F3[Build Failsafe: `make koboldcpp_macos_failsafe`]
    C3 --> F4[Create Version File: `create_ver_file.sh`]
    C3 --> F5[Package PyInstaller: `--onefile`, `--add-data` for `.so`, `kernels`, `kcpp_adapters`, `embd_res`]
    C3 --> F6[Test: `dist/koboldcpp-mac-arm64 --model baby_llama.gguf --benchmark`]
    C3 --> F7[Upload to GitHub Rolling Release]

    C4 --> G1[Install Python Deps]
    C4 --> G2[Install VS2019, CUDA 11.4, w64devkit]
    C4 --> G3[Build Non-CUDA: `LLAMA_NOAVX2=1`]
    C4 --> G4[Build CUDA: `LLAMA_CUBLAS=ON`, `LLAMA_AVX2=OFF`]
    C4 --> G5[Download CuBLAS Libraries (CUDA 11)]
    C4 --> G6[Package PyInstallers: `make_pyinstaller_cuda_oldpc.bat`]
    C4 --> G7[Upload to GitHub Rolling Release]

    C5 --> H1[Free up disk space]
    C5 --> H2[Checkout source]
    C5 --> H3[Build inside ROCm container: `rocm/dev-ubuntu-22.04:7.14.0-full`]
    H3 --> H4[Container commands: `apt update`, `apt install`, `export TCL_LIBRARY`, `export TK_LIBRARY`, `./koboldcpp.sh dist`]
    C5 --> H5[Upload to GitHub Rolling Release (`rocm-rolling`)]
    C5 --> H6[Upload version pinned tagged binary (if `tag_name` provided)]

    D7 & E5 & F7 & G7 & H5 & H6 --> I[GitHub Releases]
```
Sources: [.github/workflows/kcpp-build-release-win.yaml:1-127](), [.github/workflows/kcpp-build-release-linux.yaml:1-82](), [.github/workflows/kcpp-build-release-macos.yaml:1-59](), [.github/workflows/kcpp-build-release-win-oldpc.yaml:1-137](), [.github/workflows/kcpp-build-release-linux-rocm.yaml:1-77](), [.github/workflows/kcpp-build-release-linux-oldpc.yaml:1-59](), [.github/workflows/kcpp-build-release-linux-cu13.yaml:1-59]()

## Environment Configuration

KoboldCpp provides standardized environment files for reproducible deployments using Conda or Mamba.

### Conda Environment (`environment.yaml`)
This file defines the minimal stack required to build and run the Python orchestration layer and the C++ backends.

```yaml
name: koboldcpp
channels:
  - nvidia/label/cuda-12.1.0
  - conda-forge
  - defaults
dependencies:
  - python=3.8
  - cuda-nvcc
  - cuda-libraries-dev
  - cxx-compiler
  - gxx=10
  - pip
  - git
  - ninja
  - make
  - packaging
  - pyinstaller
  - libcblas
  - ocl-icd-system
  - libvulkan-loader
  - tk=*=xft_*
  - psutil
  - jinja2
  - pip:
    - customtkinter
```
The `environment-nocuda.yaml` file provides a similar setup but omits CUDA-specific dependencies, targeting CPU-only or other GPU backends like Vulkan.
Sources: [environment.yaml:1-25](), [environment-nocuda.yaml:1-22]()

## Router Mode Deployment

For production environments serving multiple models, the `llama-server` binary can be deployed in **Router Mode**. This allows a single entry point to manage multiple child processes, each hosting a different GGUF model.

### Router Execution Logic
When `llama-server` is started without a specific `--model` but with a `--models-dir`, it enters router mode. The `kcpp_agent.py` script, which acts as a local OpenAI Chat Completions-compatible agent, can interact with such a server [kcpp_agent.py:2-4]().

```mermaid
sequenceDiagram
    participant Client
    participant Router as llama-server (Router)
    participant Child as llama-server (Child)
    
    Client->>Router: POST /v1/chat/completions { "model": "mistral" }
    Router->>Router: Lookup "mistral" in models-dir
    alt Model Not Loaded
        Router->>Child: Spawn child process on random port
        Child-->>Router: Signal READY via LLAMA_SERVER_ROUTER_PORT
    end
    Router->>Child: Proxy HTTP Request
    Child-->>Router: HTTP Response (Stream)
    Router-->>Client: Final Response
```

### AutoGuess Integration
In server deployments, the `AutoGuess` feature (defined in `kcpp_adapters/AutoGuess.json`) automatically matches incoming requests to the correct chat template based on the model's internal architecture or filename.

**Validation Workflow:**
The CI includes a `test-autoguess.yaml` workflow that runs `tests/test_autoguess.py` to ensure new models correctly map to their respective templates (e.g., Llama 3.x, Mistral Tekken, Phi 4) [.github/workflows/test-autoguess.yaml:1-30]().
Sources: [tests/test_autoguess.py:15-37](), [.github/workflows/test-autoguess.yaml:1-30]()

## Production Considerations

### Binary Packaging with PyInstaller
For Windows and macOS deployments where a Python environment is not guaranteed, KoboldCpp uses PyInstaller to bundle the script, libraries, and resources into a single executable.

**Key Bundled Resources:**
- `kcpp_adapters/`: Chat templates and AutoGuess logic.
- `embd_res/`: Embedded web UI files.
- `koboldcpp_default.so` / `.dll`: The compiled C++ core.
- `ggml-metal-merged.metal`: (macOS only) Metal shader sources.
- `kcpp_agent.py`: The local agent script [make_pyinstaller_cuda_oldpc.bat:3]().

The `make_pyinstaller_cuda_oldpc.bat` script demonstrates the bundling process for Windows, including various DLLs for CUDA 11 and different CPU instruction sets (e.g., `koboldcpp_failsafe.dll`, `koboldcpp_noavx2.dll`, `cublas64_11.dll`).
Sources: [.github/workflows/kcpp-build-release-macos.yaml:40](), [make_pyinstaller_cuda_oldpc.bat:2-3]()

### Dependency Management for Server Stability
Production deployments should pin key dependencies found in `requirements.txt` to avoid runtime regressions:
- `numpy>=1.24.4`
- `sentencepiece>=0.1.98`
- `transformers[torch]>=4.34.0`
- `gguf>=0.1.0`
- `customtkinter>=5.1.0`
- `protobuf>=4.21.0`
- `psutil>=5.9.4`
- `darkdetect>=0.8.0`
- `jinja2>=3.1`
Sources: [requirements.txt:1-9]()

---

# Page: Cross-Platform Compatibility

# Cross-Platform Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [ggml/src/ggml-cpu/arch-fallback.h](ggml/src/ggml-cpu/arch-fallback.h)
- [ggml/src/ggml-cpu/arch/arm/repack.cpp](ggml/src/ggml-cpu/arch/arm/repack.cpp)
- [ggml/src/ggml-cpu/arch/loongarch/quants.c](ggml/src/ggml-cpu/arch/loongarch/quants.c)
- [ggml/src/ggml-cpu/arch/powerpc/quants.c](ggml/src/ggml-cpu/arch/powerpc/quants.c)
- [ggml/src/ggml-cpu/arch/riscv/quants.c](ggml/src/ggml-cpu/arch/riscv/quants.c)
- [ggml/src/ggml-cpu/arch/riscv/repack.cpp](ggml/src/ggml-cpu/arch/riscv/repack.cpp)
- [ggml/src/ggml-cpu/arch/s390/quants.c](ggml/src/ggml-cpu/arch/s390/quants.c)
- [ggml/src/ggml-cpu/arch/s390/repack.cpp](ggml/src/ggml-cpu/arch/s390/repack.cpp)
- [ggml/src/ggml-cpu/arch/wasm/quants.c](ggml/src/ggml-cpu/arch/wasm/quants.c)
- [ggml/src/ggml-cpu/arch/x86/repack.cpp](ggml/src/ggml-cpu/arch/x86/repack.cpp)
- [ggml/src/ggml-cpu/repack.cpp](ggml/src/ggml-cpu/repack.cpp)
- [ggml/src/ggml-cpu/repack.h](ggml/src/ggml-cpu/repack.h)

</details>





## Purpose and Scope

This document details KoboldCpp's cross-platform compatibility strategies, including platform detection, instruction set variants, the `LLAMA_PORTABLE` flag, compatibility modes, and runtime backend selection. KoboldCpp is designed to be a single self-contained distributable [README.md:3-3]() that runs on diverse hardware—from legacy x86 CPUs to modern ARM processors—ensuring broad accessibility while maximizing performance on capable hardware.

For build system configuration, see [9.1 Build System Overview](). For backend-specific compilation, see [9.2 Compiling Backend Variants](). For packaging distributable binaries, see [9.4 PyInstaller Packaging]().

---

## Supported Platforms and Architectures

KoboldCpp supports multiple operating systems and CPU architectures through conditional compilation and runtime detection.

### Platform Support Matrix

| Platform | Architecture | Native Support | Prebuilt Binaries |
|----------|-------------|----------------|-------------------|
| **Windows** | x86_64 | ✓ [Makefile:167-167]() | ✓ (`koboldcpp.exe`) [README.md:32-32]() |
| **Linux** | x86_64, aarch64 | ✓ [Makefile:119-119]() | ✓ (`koboldcpp-linux-x64`) [README.md:40-40]() |
| **macOS** | x86_64, ARM64 | ✓ [Makefile:125-125]() | ✓ (`koboldcpp-mac-arm64`) [README.md:50-51]() |
| **Android** | ARM (Termux) | ✓ [README.md:28-28]() | ✗ (Self-compile) |
| **Others** | FreeBSD, NetBSD, Haiku | ✓ [Makefile:133-151]() | ✗ (Self-compile) |

### Platform Detection

Platform detection occurs at compile time using `uname` system calls in the Makefile:

```makefile
ifndef UNAME_S
UNAME_S := $(shell uname -s)
endif
ifndef UNAME_M
UNAME_M := $(shell uname -m)
endif
```

Platform-specific flags are applied based on detection results:

**Linux Detection:**
[Makefile:119-123]()
```makefile
ifeq ($(UNAME_S),Linux)
CFLAGS   += -pthread
CXXFLAGS += -pthread
LDFLAGS += -ldl
endif
```

**macOS Detection with ld64 Workaround:**
[Makefile:125-132]()
```makefile
ifeq ($(UNAME_S),Darwin)
CFLAGS   += -pthread
CXXFLAGS += -pthread
CLANG_VER = $(shell clang -v 2>&1 | head -n 1 | awk 'BEGIN {FS="[. ]"};{print $$1 $$2 $$4}')
ifeq ($(CLANG_VER),Appleclang15)
LDFLAGS += -ld_classic
endif
endif
```

**Sources:** [Makefile:9-23](), [Makefile:119-151]()

---

## Architecture-Specific Optimizations

KoboldCpp applies architecture-specific compiler flags to maximize performance on different CPU families.

### x86/x64 Architecture Flags

**Platform Architecture Detection Diagram**

```mermaid
graph TB
    UNAME_M["UNAME_M<br/>$(shell uname -m)"]
    
    X86_DETECT{"Match x86_64<br/>i686, amd64?"}
    
    subgraph "x86 Optimization Paths"
        PORTABLE_X86{"LLAMA_PORTABLE<br/>defined?"}
        NATIVE_X86["CFLAGS += -march=native<br/>-mtune=native"]
        
        NOAVX1{"LLAMA_NOAVX1<br/>defined?"}
        NOAVX2{"LLAMA_NOAVX2<br/>defined?"}
        
        SSE3_PATH["SIMPLERCFLAGS += -msse3 -mssse3"]
        AVX_PATH["SIMPLECFLAGS += -mavx<br/>-msse3 -mssse3"]
        AVX2_PATH["FULLCFLAGS += -mavx2<br/>-mfma -mf16c -mavx"]
    end
    
    UNAME_M --> X86_DETECT
    X86_DETECT -->|Yes| PORTABLE_X86
    PORTABLE_X86 -->|No| NATIVE_X86
    PORTABLE_X86 -->|Yes| NOAVX1
    
    NOAVX1 -->|Yes| SSE3_PATH
    NOAVX1 -->|No| NOAVX2
    NOAVX2 -->|Yes| AVX_PATH
    NOAVX2 -->|No| AVX2_PATH
```

**x86/x64 Instruction Set Variants:**

When `LLAMA_PORTABLE` is set, the Makefile creates three object file variants with different SIMD levels:

| Variant | Flags | Object Suffix | Use Case |
|---------|-------|--------------|----------|
| **FULLCFLAGS** | `-mavx2 -mfma -mf16c -mavx -msse3 -mssse3` | `*.o` | Modern CPUs (2013+) |
| **SIMPLECFLAGS** | `-mavx -msse3 -mssse3` | `*_noavx2.o` | Older CPUs with AVX1 |
| **SIMPLERCFLAGS** | `-msse3 -mssse3` | `*_noavx1.o` | Legacy CPUs (2006+) |

**Implementation:**
[Makefile:167-182]()
```makefile
ifeq ($(UNAME_M),$(filter $(UNAME_M),x86_64 i686 amd64))
ifdef LLAMA_PORTABLE
SIMPLERCFLAGS += -msse3 -mssse3
ifdef LLAMA_NOAVX1
FULLCFLAGS += -msse3 -mssse3
SIMPLECFLAGS += -msse3 -mssse3
else
ifdef LLAMA_NOAVX2
FULLCFLAGS += -mavx -msse3 -mssse3
SIMPLECFLAGS += -mavx -msse3 -mssse3
else
FULLCFLAGS += -mavx2 -msse3 -mssse3 -mfma -mf16c -mavx
```

**Sources:** [Makefile:167-182]()

### ARM Architecture Flags

ARM processors require different optimization strategies depending on the variant. For example, macOS ARM64 detection handles cases where `x86_64` is reported under Rosetta 2:

[Makefile:30-41]()
```makefile
ifeq ($(UNAME_S),Darwin)
ifneq ($(UNAME_P),arm)
SYSCTL_M := $(shell sysctl -n hw.optional.arm64 2>/dev/null)
ifeq ($(SYSCTL_M),1)
# UNAME_P := arm
# UNAME_M := arm64
warn := $(warning Your arch is announced as x86_64, but it seems to actually be ARM64. Not fixing that can lead to bad performance. For more info see: https://github.com/ggerganov/whisper.cpp/issues/66\#issuecomment-1282546789)
endif
endif
endif
```

For ARM, specific optimized functions are provided in `ggml/src/ggml-cpu/arch/arm/repack.cpp` [ggml/src/ggml-cpu/arch/arm/repack.cpp:1-5000]() and `ggml/src/ggml-cpu/arch/arm/quants.c` (not shown). These implementations often use NEON intrinsics for performance. The `arch-fallback.h` header [ggml/src/ggml-cpu/arch-fallback.h:68-73]() ensures that if a native ARM implementation is not available, the generic C implementation is used.

**Sources:** [Makefile:30-41](), [ggml/src/ggml-cpu/arch/arm/repack.cpp:1-5000](), [ggml/src/ggml-cpu/arch-fallback.h:68-73]()

### Other Architectures

KoboldCpp also includes architecture-specific optimizations for other CPU families:

- **RISC-V**: Optimized quantization functions are available in `ggml/src/ggml-cpu/arch/riscv/quants.c` [ggml/src/ggml-cpu/arch/riscv/quants.c:1-6596]() and `ggml/src/ggml-cpu/arch/riscv/repack.cpp` (not shown), leveraging RISC-V Vector (RVV) extensions.
- **LoongArch**: Specific intrinsics and helper functions are defined in `ggml/src/ggml-cpu/arch/loongarch/quants.c` [ggml/src/ggml-cpu/arch/loongarch/quants.c:1-2309]() for LoongArch SIMD extensions (LSX/LASX).
- **IBM z/Architecture (s390x)**: `ggml/src/ggml-cpu/arch/s390/quants.c` [ggml/src/ggml-cpu/arch/s390/quants.c:1-1534]() and `ggml/src/ggml-cpu/arch/s390/repack.cpp` (not shown) provide optimizations using VXE/VXE2 vector extensions.

The `arch-fallback.h` header [ggml/src/ggml-cpu/arch-fallback.h:1-306]() plays a critical role in selecting the most optimized implementation for various `ggml_vec_dot` and `ggml_quantize_mat` functions. If a specific architecture (like x86, ARM, PowerPC, or generic) has a specialized implementation, the generic function name is aliased to the optimized one. Otherwise, the `_generic` version is used.

**Sources:** [ggml/src/ggml-cpu/arch/riscv/quants.c:1-6596](), [ggml/src/ggml-cpu/arch/loongarch/quants.c:1-2309](), [ggml/src/ggml-cpu/arch/s390/quants.c:1-1534](), [ggml/src/ggml-cpu/arch-fallback.h:1-306]()

---

## The LLAMA_PORTABLE Flag

The `LLAMA_PORTABLE` flag is crucial for creating distributable binaries that work across different CPUs without requiring recompilation.

### Purpose and Behavior

- **Without `LLAMA_PORTABLE`**: Compiler uses `-march=native`. Binary is optimized for the build machine but may crash on older CPUs.
- **With `LLAMA_PORTABLE=1`**: Compiler uses explicit instruction set flags. Multiple object file variants are compiled with different SIMD levels, and the runtime selects the appropriate one.

### Implementation Strategy

**Portable Build Creates Multiple Variants Diagram**

```mermaid
graph TD
    A[Source Files] --> B{LLAMA_PORTABLE=1?};

    subgraph "LLAMA_PORTABLE=1 (Multi-Variant Build)"
        B -- Yes --> C1[Compile with FULLCFLAGS (e.g., AVX2)];
        B -- Yes --> C2[Compile with SIMPLECFLAGS (e.g., AVX)];
        B -- Yes --> C3[Compile with SIMPLERCFLAGS (e.g., SSE3)];
        C1 --> D1[ggml-quants.o, sgemm.o];
        C2 --> D2[ggml-quants_noavx2.o, sgemm_noavx2.o];
        C3 --> D3[ggml-quants_noavx1.o, sgemm_noavx1.o];
        D1 & D2 & D3 --> E[Link into multiple shared libraries/DLLs];
        E --> F[Runtime CPU Feature Detection];
        F --> G[Load most performant compatible library];
    end

    subgraph "No LLAMA_PORTABLE (Native Build)"
        B -- No --> H[Compile with -march=native -mtune=native];
        H --> I[Single optimized binary];
    end
```

**Makefile Object Variant Rules:**
The `Makefile` defines rules to compile different versions of key performance-critical files like `ggml-quants.c` and `repack.cpp` with varying instruction set flags.

For example, `ggml-quants.o` is compiled with `FULLCFLAGS` (e.g., AVX2), while `ggml-quants_noavx2.o` uses `SIMPLECFLAGS` (e.g., AVX), and `ggml-quants_noavx1.o` uses `SIMPLERCFLAGS` (e.g., SSE3). This pattern is repeated for other files like `kcpp-quantmapper.o`, `kcpp-repackmapper.o`, and `sgemm.o`.

```makefile
ggml-quants.o: ggml/src/ggml-quants.c
	$(CC)  $(CFLAGS) $(FULLCFLAGS) -c $< -o $@

ggml-quants_noavx2.o: ggml/src/ggml-quants.c
	$(CC)  $(CFLAGS) $(SIMPLECFLAGS) $(FAILSAFE_FLAGS) -c $< -o $@

ggml-quants_noavx1.o: ggml/src/ggml-quants.c
	$(CC)  $(CFLAGS) $(SIMPLERCFLAGS) $(FAILSAFE_FLAGS) -c $< -o $@
```
[Makefile:513-524]()

The `OBJS_FULL`, `OBJS_SIMPLE`, `OBJS_SIMPLER`, and `OBJS_FAILSAFE` variables [Makefile:113-116]() list the object files to be included in each respective build variant.

**Sources:** [Makefile:113-117](), [Makefile:513-524](), [Makefile:553-564]()

---

## Compatibility Modes

KoboldCpp provides explicit compatibility modes for legacy hardware and maximum portability.

### Failsafe and NoAVX2 Modes

| Mode | Purpose | Build Target |
|------|---------|--------------|
| **Failsafe** | Runs on any CPU; no SIMD required. | `koboldcpp_failsafe` [Makefile:116]() |
| **NoAVX2** | Runs on CPUs with AVX1 but not AVX2. | `koboldcpp_noavx2` [Makefile:114]() |

The `FAILSAFE_FLAGS` are defined as:
[Makefile:103-103]()
```makefile
FAILSAFE_FLAGS = -DUSE_FAILSAFE
```

### Vulkan Compatibility Variants

Vulkan also provides failsafe and no-AVX2 variants to ensure GPU acceleration is available even on older host CPUs:
[Makefile:6-6]()
```makefile
default: ... koboldcpp_vulkan_failsafe koboldcpp_vulkan_noavx2 ...
```

**Sources:** [Makefile:6-6](), [Makefile:103-103](), [Makefile:113-117]()

---

## Deployment and Packaging

KoboldCpp uses PyInstaller to bundle Python orchestration with compiled C++ libraries.

### PyInstaller Packaging Logic

The packaging scripts (e.g., `make_pyinstaller.bat`) bundle all library variants into a single executable. At runtime, the Python layer detects CPU capabilities and loads the most performant compatible library.

**Windows Packaging Example:**
[make_pyinstaller.bat:3-3]()
```batch
PyInstaller ... --add-data "./koboldcpp_default.dll;." --add-data "./koboldcpp_failsafe.dll;." --add-data "./koboldcpp_noavx2.dll;." --add-data "./koboldcpp_vulkan_noavx2.dll;." --add-data "./koboldcpp_vulkan.dll;." ...
```

**Linux Packaging Example:**
[make_pyinstaller.sh:11-16]()
```bash
pyinstaller ... \
--add-data "./koboldcpp_default.so:." \
--add-data "./koboldcpp_failsafe.so:." \
--add-data "./koboldcpp_noavx2.so:." \
--add-data "./koboldcpp_vulkan_failsafe.so:." \
--add-data "./koboldcpp_vulkan_noavx2.so:." \
--add-data "./koboldcpp_vulkan.so:." ...
```

### Nix and Conda Environments

KoboldCpp supports reproducible environments via Nix and Conda. The `environment.yaml` file specifies the necessary build tools and libraries:
[environment.yaml:1-23]()
```yaml
name: koboldcpp
channels:
  - nvidia/label/cuda-12.1.0
  - conda-forge
dependencies:
  - python=3.8
  - cuda-nvcc
  - libvulkan-loader
  - pyinstaller
  # ...
```

The `koboldcpp.sh` script automates environment setup using `micromamba`:
[koboldcpp.sh:3-14]()
```bash
if [ ! -f "bin/micromamba" ]; then
	curl -Ls ... | tar -xvj bin/micromamba
fi
# ...
bin/micromamba create ... -f environment.tmp.yaml -y
```

**Sources:** [make_pyinstaller.bat:3-3](), [make_pyinstaller.sh:11-16](), [environment.yaml:1-23](), [koboldcpp.sh:3-14]()

---

## Troubleshooting and FAQ

### "Illegal Instruction" Crashes
On older Linux systems, users should use the `koboldcpp-linux-x64-oldpc` binary for greatest compatibility [README.md:40-40](). This version is compiled with flags targeting older instruction sets.

### Docker Portability
When building your own Docker image, it is mandatory to enable `LLAMA_PORTABLE` to ensure the resulting image can run on different host CPU architectures [README.md:65-66]().

### CUDA Versioning
KoboldCpp supports multiple CUDA versions (e.g., 11.x, 12.x). The build system selects appropriate architectures based on the detected `CUDAToolkit_VERSION` [CMakeLists.txt:136-148]().

**Sources:** [README.md:40-40](), [README.md:65-66](), [CMakeLists.txt:136-148]()

---

# Page: API Reference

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

# Page: Python API (ctypes Interface)

# Python API (ctypes Interface)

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



This document covers the Python API for KoboldCpp, which provides a programming interface to interact with all KoboldCpp functionality. This includes text generation, image generation, speech-to-text, text-to-speech, and embeddings features.

## Overview of the Python API

The KoboldCpp Python API provides Python bindings to the underlying C++ implementation through `ctypes`. The API is defined in `koboldcpp.py` and interfaces with C++ functions exposed through `expose.cpp`. This architecture allows Python applications to access the full capabilities of the optimized C++ AI engine.

### Python API Architecture

Title: Python to C++ Interface Flow
```mermaid
graph TD
    PyApp["Python Application"] --> koboldcpp_py["koboldcpp.py"]
    koboldcpp_py -->|"handle.load_model()"| expose_cpp["expose.cpp"]
    koboldcpp_py -->|"handle.generate()"| expose_cpp
    koboldcpp_py -->|"handle.sd_generate()"| expose_cpp
    
    expose_cpp -->|"gpttype_load_model()"| gpttype_adapter["gpttype_adapter.cpp"]
    expose_cpp -->|"gpttype_generate()"| gpttype_adapter
    expose_cpp -->|"sdtype_generate()"| sdtype_adapter["sdtype_adapter.cpp"]
    expose_cpp -->|"whispertype_generate()"| whisper_adapter["whisper_adapter.cpp"]
    expose_cpp -->|"ttstype_generate()"| tts_adapter["tts_adapter.cpp"]
    expose_cpp -->|"embeddingstype_generate()"| embeddings_adapter["embeddings_adapter.cpp"]
    
    gpttype_adapter --> llama_ctx_v4["llama_context*"]
    gpttype_adapter --> ggml_lib["GGML/GGUF Tensor Library"]
```

The Python API uses `ctypes` to interface with dynamic libraries selected during `init_library()`. The main `handle` object provides access to C++ functions through function prototypes defined in the initialization process.

Sources: [koboldcpp.py:11-153](), [expose.cpp:1-26](), [expose.h:1-210]()

## Core Components

The Python API consists of `ctypes` structures and functions that map directly to the C++ interface defined in `expose.h`.

### ctypes Structure Mapping

Title: Python ctypes to C++ Struct Association
```mermaid
graph TD
    subgraph "koboldcpp.py (Python Space)"
        logit_bias_py["class logit_bias(ctypes.Structure)"]
        token_count_outputs_py["class token_count_outputs(ctypes.Structure)"]
        load_model_inputs_py["class load_model_inputs(ctypes.Structure)"]
        generation_inputs_py["class generation_inputs(ctypes.Structure)"]
        generation_outputs_py["class generation_outputs(ctypes.Structure)"]
        detokenize_inputs_py["class detokenize_inputs(ctypes.Structure)"]
        logprob_item_py["class logprob_item(ctypes.Structure)"]
        last_logprobs_outputs_py["class last_logprobs_outputs(ctypes.Structure)"]
        sd_load_model_inputs_py["class sd_load_model_inputs(ctypes.Structure)"]
        sd_generation_inputs_py["class sd_generation_inputs(ctypes.Structure)"]
        sd_generation_outputs_py["class sd_generation_outputs(ctypes.Structure)"]
        sd_upscale_inputs_py["class sd_upscale_inputs(ctypes.Structure)"]
        sd_info_outputs_py["class sd_info_outputs(ctypes.Structure)"]
        whisper_load_model_inputs_py["class whisper_load_model_inputs(ctypes.Structure)"]
        whisper_generation_inputs_py["class whisper_generation_inputs(ctypes.Structure)"]
        whisper_generation_outputs_py["class whisper_generation_outputs(ctypes.Structure)"]
        tts_load_model_inputs_py["class tts_load_model_inputs(ctypes.Structure)"]
        tts_generation_inputs_py["class tts_generation_inputs(ctypes.Structure)"]
        tts_generation_outputs_py["class tts_generation_outputs(ctypes.Structure)"]
        embeddings_load_model_inputs_py["class embeddings_load_model_inputs(ctypes.Structure)"]
        embeddings_generation_inputs_py["class embeddings_generation_inputs(ctypes.Structure)"]
        embeddings_generation_outputs_py["class embeddings_generation_outputs(ctypes.Structure)"]
        music_load_model_inputs_py["class music_load_model_inputs(ctypes.Structure)"]
        music_generation_inputs_py["class music_generation_inputs(ctypes.Structure)"]
        music_generation_outputs_py["class music_generation_outputs(ctypes.Structure)"]
    end
    
    subgraph "expose.h (C++ Space)"
        logit_bias_h["struct logit_bias"]
        token_count_outputs_h["struct token_count_outputs"]
        load_model_inputs_h["struct load_model_inputs"]
        generation_inputs_h["struct generation_inputs"]
        generation_outputs_h["struct generation_outputs"]
        detokenize_inputs_h["struct detokenize_inputs"]
        logprob_item_h["struct logprob_item"]
        last_logprobs_outputs_h["struct last_logprobs_outputs"]
        sd_load_model_inputs_h["struct sd_load_model_inputs"]
        sd_generation_inputs_h["struct sd_generation_inputs"]
        sd_generation_outputs_h["struct sd_generation_outputs"]
        sd_upscale_inputs_h["struct sd_upscale_inputs"]
        sd_info_outputs_h["struct sd_info_outputs"]
        whisper_load_model_inputs_h["struct whisper_load_model_inputs"]
        whisper_generation_inputs_h["struct whisper_generation_inputs"]
        whisper_generation_outputs_h["struct whisper_generation_outputs"]
        tts_load_model_inputs_h["struct tts_load_model_inputs"]
        tts_generation_inputs_h["struct tts_generation_inputs"]
        tts_generation_outputs_h["struct tts_generation_outputs"]
        embeddings_load_model_inputs_h["struct embeddings_load_model_inputs"]
        embeddings_generation_inputs_h["struct embeddings_generation_inputs"]
        embeddings_generation_outputs_h["struct embeddings_generation_outputs"]
        music_load_model_inputs_h["struct music_load_model_inputs"]
        music_generation_inputs_h["struct music_generation_inputs"]
        music_generation_outputs_h["struct music_generation_outputs"]
    end
    
    logit_bias_py --- logit_bias_h
    token_count_outputs_py --- token_count_outputs_h
    load_model_inputs_py --- load_model_inputs_h
    generation_inputs_py --- generation_inputs_h
    generation_outputs_py --- generation_outputs_h
    detokenize_inputs_py --- detokenize_inputs_h
    logprob_item_py --- logprob_item_h
    last_logprobs_outputs_py --- last_logprobs_outputs_h
    sd_load_model_inputs_py --- sd_load_model_inputs_h
    sd_generation_inputs_py --- sd_generation_inputs_h
    sd_generation_outputs_py --- sd_generation_outputs_h
    sd_upscale_inputs_py --- sd_upscale_inputs_h
    sd_info_outputs_py --- sd_info_outputs_h
    whisper_load_model_inputs_py --- whisper_load_model_inputs_h
    whisper_generation_inputs_py --- whisper_generation_inputs_h
    whisper_generation_outputs_py --- whisper_generation_outputs_h
    tts_load_model_inputs_py --- tts_load_model_inputs_h
    tts_generation_inputs_py --- tts_generation_inputs_h
    tts_generation_outputs_py --- tts_generation_outputs_h
    embeddings_load_model_inputs_py --- embeddings_load_model_inputs_h
    embeddings_generation_inputs_py --- embeddings_generation_inputs_h
    embeddings_generation_outputs_py --- embeddings_generation_outputs_h
    music_load_model_inputs_py --- music_load_model_inputs_h
    music_generation_inputs_py --- music_generation_inputs_h
    music_generation_outputs_py --- music_generation_outputs_h
```

### Function Handle Mapping

The `init_library()` function in `koboldcpp.py` sets up `ctypes` function prototypes by assigning `argtypes` and `restype` to each function in the global `handle` object.

| Python Function | C++ Function (expose.h) | Purpose |
|-----------------|-------------------------|---------|
| `handle.load_model` | `load_model` | Load language models [expose.h:32-95]() |
| `handle.generate` | `generate` | Generate text [expose.h:96-154]() |
| `handle.token_count` | `token_count` | Count tokens [expose.h:161-167]() |
| `handle.detokenize` | `detokenize` | Detokenize tokens [expose.h:168-173]() |
| `handle.get_last_logprobs` | `get_last_logprobs` | Retrieve log probabilities of last generated token [expose.h:184-187]() |
| `handle.sd_load_model` | `sd_load_model` | Load Stable Diffusion model [expose.h:189-207]() |
| `handle.sd_generate` | `sd_generate` | Generate images [expose.h:208-229]() |
| `handle.sd_upscale` | `sd_upscale` | Upscale images [expose.h:230-237]() |
| `handle.sd_get_info` | `sd_get_info` | Get Stable Diffusion model info [expose.h:238-241]() |
| `handle.sd_get_ongoing_generation_info` | `sd_get_ongoing_generation_info` | Get info about ongoing SD generation [expose.h:242-245]() |
| `handle.sd_request_ongoing_generation_preview` | `sd_request_ongoing_generation_preview` | Request preview of ongoing SD generation [expose.h:246-247]() |
| `handle.sd_abort_generation` | `sd_abort_generation` | Abort SD generation [expose.h:248]() |
| `handle.whisper_load_model` | `whisper_load_model` | Load Whisper model [expose.h:249-254]() |
| `handle.whisper_generate` | `whisper_generate` | Transcribe audio [expose.h:255-267]() |
| `handle.tts_load_model` | `tts_load_model` | Load TTS model [expose.h:268-273]() |
| `handle.tts_generate` | `tts_generate` | Synthesize speech [expose.h:274-284]() |
| `handle.embeddings_load_model` | `embeddings_load_model` | Load embeddings model [expose.h:285-290]() |
| `handle.embeddings_generate` | `embeddings_generate` | Generate embeddings [expose.h:291-298]() |
| `handle.music_load_model` | `music_load_model` | Load music model [expose.h:299-304]() |
| `handle.music_generate` | `music_generate` | Generate music [expose.h:305-312]() |
| `handle.save_state_kv` | `save_state_kv` | Save KV cache state [expose.h:313-314]() |
| `handle.load_state_kv` | `load_state_kv` | Load KV cache state [expose.h:315-316]() |
| `handle.clear_state_kv` | `clear_state_kv` | Clear KV cache state [expose.h:317-318]() |
| `handle.get_oldest_slot` | `get_oldest_slot` | Get oldest KV cache slot [expose.h:319-320]() |
| `handle.touch_slot` | `touch_slot` | Update KV cache slot timestamp [expose.h:321-322]() |
| `handle.get_identical_existing_slot` | `get_identical_existing_slot` | Get identical existing KV cache slot [expose.h:323-324]() |
| `handle.get_chat_template` | `get_chat_template` | Get chat template [expose.h:325-326]() |
| `handle.parse_chat_tool_calls` | `parse_chat_tool_calls` | Parse chat tool calls [expose.h:327-333]() |
| `handle.gpttype_generate_abort` | `gpttype_generate_abort` | Abort text generation [expose.h:334-335]() |
| `handle.host_rpc_server` | `host_rpc_server` | Host RPC server [expose.h:336-337]() |
| `handle.get_model_arch` | `get_model_arch` | Get model architecture [expose.h:338-339]() |
| `handle.gguf_tensor_exists` | `gguf_tensor_exists` | Check if GGUF tensor exists [expose.h:340-341]() |

Sources: [koboldcpp.py:724-837](), [expose.h:32-341]()

## Initialization and Setup

### Backend Library Selection

The `init_library()` function performs dynamic library loading. It checks command-line arguments to determine which backend library to load (e.g., CUDA, Vulkan, or CPU-only).

Title: Library Loading Logic
```mermaid
graph TD
    init["init_library()"] --> check_args{"Check args"}
    check_args -->|"usecuda"| cuda["Load lib_cublas"]
    check_args -->|"usevulkan"| vulk["Load lib_vulkan"]
    check_args -->|"default"| def["Load lib_default"]
    
    cuda --> set_proto["Set handle.argtypes/restype"]
    vulk --> set_proto
    def --> set_proto
```

Sources: [koboldcpp.py:724-837]()

## Data Structures

### load_model_inputs
This struct contains parameters for initializing the inference engine.

| Field | Type | Description |
|-------|------|-------------|
| `threads` | `const int` | Number of threads to use for computation. [expose.h:35]() |
| `blasthreads` | `const int` | Number of BLAS threads. [expose.h:36]() |
| `max_context_length`| `const int` | Maximum context length. [expose.h:37]() |
| `low_vram` | `const bool` | Use low VRAM mode. [expose.h:38]() |
| `use_mmq` | `const bool` | Use MMQ (Mixed-precision Matrix Quantization). [expose.h:39]() |
| `splitmode` | `const int` | Tensor split mode. [expose.h:40]() |
| `executable_path` | `const char *` | Path to the executable. [expose.h:41]() |
| `model_filename` | `const char *` | Path to the GGUF model file. [expose.h:42]() |
| `lora_filename` | `const char *` | Path to the LoRA adapter file. [expose.h:43]() |
| `draftmodel_filename` | `const char *` | Path to the draft model for speculative decoding. [expose.h:44]() |
| `draft_amount` | `const int` | Number of draft tokens. [expose.h:45]() |
| `draft_gpulayers` | `const int` | Number of GPU layers for the draft model. [expose.h:46]() |
| `draft_gpusplit` | `const float[]` | GPU split for the draft model. [expose.h:47]() |
| `mmproj_filename` | `const char *` | Path to the multimodal projector model. [expose.h:48]() |
| `mmproj_cpu` | `const bool` | Run multimodal projector on CPU. [expose.h:49]() |
| `visionmaxres` | `const int` | Maximum vision resolution. [expose.h:50]() |
| `visionmintokens` | `const int` | Minimum vision tokens. [expose.h:51]() |
| `visionmaxtokens` | `const int` | Maximum vision tokens. [expose.h:52]() |
| `use_mmap` | `const bool` | Use memory mapping. [expose.h:53]() |
| `use_mlock` | `const bool` | Use memory locking. [expose.h:54]() |
| `use_direct_io` | `const bool` | Use direct I/O. [expose.h:55]() |
| `no_host` | `const bool` | Do not host the model. [expose.h:56]() |
| `use_mtp` | `const bool` | Use MTP (Multi-Target Prediction). [expose.h:57]() |
| `use_smartcontext` | `const bool` | Use SmartContext. [expose.h:58]() |
| `use_contextshift` | `const bool` | Use ContextShift. [expose.h:59]() |
| `use_fastforward` | `const bool` | Use FastForward. [expose.h:60]() |
| `kcpp_main_gpu` | `const int` | Main GPU index. [expose.h:61]() |
| `batchsize` | `const int` | Batch size. [expose.h:62]() |
| `ubatchsize` | `const int` | Micro-batch size. [expose.h:63]() |
| `autofit` | `const bool` | Enable autofit. [expose.h:64]() |
| `autofit_tax_mb` | `const int` | Autofit memory tax in MB. [expose.h:65]() |
| `gpulayers` | `const int` | Number of layers to offload to GPU. [expose.h:66]() |
| `rope_freq_scale` | `const float` | RoPE frequency scale. [expose.h:67]() |
| `rope_freq_base` | `const float` | RoPE frequency base. [expose.h:68]() |
| `overridenativecontext` | `const int` | Override native context. [expose.h:69]() |
| `moe_experts` | `const int` | Number of MoE experts. [expose.h:70]() |
| `moecpu` | `const int` | MoE CPU usage. [expose.h:71]() |
| `ffncpu` | `const int` | FFN CPU usage. [expose.h:72]() |
| `no_bos_token` | `const bool` | Do not add BOS token. [expose.h:73]() |
| `load_guidance` | `const bool` | Load guidance model. [expose.h:74]() |
| `override_kv` | `const char *[]` | Override KV parameters. [expose.h:75]() |
| `override_tensors` | `const char *` | Override tensors. [expose.h:76]() |
| `flash_attention` | `const bool` | Enable Flash Attention. [expose.h:77]() |
| `tensor_split` | `const float[]` | Tensor split configuration. [expose.h:78]() |
| `quant_k` | `const int` | Quantization for K. [expose.h:79]() |
| `quant_v` | `const int` | Quantization for V. [expose.h:80]() |
| `check_slowness` | `const bool` | Check for slowness. [expose.h:81]() |
| `jinja_template` | `const char *` | Jinja template string. [expose.h:82]() |
| `highpriority` | `const bool` | Set high priority. [expose.h:83]() |
| `prevent_swa` | `const bool` | Prevent SWA (Sliding Window Attention). [expose.h:84]() |
| `swa_padding` | `const int` | SWA padding. [expose.h:85]() |
| `smartcache` | `const bool` | Enable SmartCache. [expose.h:86]() |
| `smartcacheslots` | `const int` | Number of SmartCache slots. [expose.h:87]() |
| `lora_multiplier` | `const float` | LoRA multiplier. [expose.h:88]() |
| `devices_override` | `const char *` | Device override string. [expose.h:89]() |
| `quiet` | `const bool` | Suppress output. [expose.h:90]() |
| `debugmode` | `const int` | Debug mode level. [expose.h:91]() |
| `continuous_batching_slots` | `const int` | Number of continuous batching slots. [expose.h:92]() |
| `rpc_mode` | `const int` | RPC mode (0=disabled, 1=connect, 2=host). [expose.h:93]() |
| `rpc_targets` | `const char *` | RPC targets string. [expose.h:94]() |

Sources: [expose.h:34-95]()

### generation_inputs
This struct defines the sampling and generation parameters for a single request.

| Field | Type | Description |
|-------|------|-------------|
| `seed` | `const int` | Random seed for generation. [expose.h:98]() |
| `prompt` | `const char *` | Input text prompt. [expose.h:99]() |
| `memory` | `const char *` | Memory string. [expose.h:100]() |
| `negative_prompt` | `const char *` | Negative prompt for guidance. [expose.h:101]() |
| `guidance_scale` | `const float` | Guidance scale for negative prompt. [expose.h:102]() |
| `images_len` | `const int` | Number of images. [expose.h:103]() |
| `images` | `const char **` | Array of image data (base64 encoded). [expose.h:104]() |
| `audio_len` | `const int` | Number of audio inputs. [expose.h:105]() |
| `audio` | `const char **` | Array of audio data (base64 encoded). [expose.h:106]() |
| `max_context_length`| `const int` | Maximum context length for generation. [expose.h:107]() |
| `max_length` | `const int` | Maximum number of tokens to generate. [expose.h:108]() |
| `temperature` | `const float` | Sampling temperature. [expose.h:109]() |
| `top_k` | `const int` | Top-K sampling parameter. [expose.h:110]() |
| `top_a` | `const float` | Top-A sampling parameter. [expose.h:111]() |
| `top_p` | `const float` | Top-P (nucleus) sampling parameter. [expose.h:112]() |
| `min_p` | `const float` | Min-P sampling parameter. [expose.h:113]() |
| `typical_p` | `const float` | Typical-P sampling parameter. [expose.h:114]() |
| `tfs` | `const float` | Tail Free Sampling parameter. [expose.h:115]() |
| `nsigma` | `const float` | Noise sigma for sampling. [expose.h:116]() |
| `rep_pen` | `const float` | Repetition penalty. [expose.h:117]() |
| `rep_pen_range` | `const int` | Repetition penalty range. [expose.h:118]() |
| `rep_pen_slope` | `const float` | Repetition penalty slope. [expose.h:119]() |
| `presence_penalty` | `const float` | Presence penalty. [expose.h:120]() |
| `mirostat` | `const int` | Mirostat sampling mode (0=disabled, 1=v1, 2=v2). [expose.h:121]() |
| `mirostat_tau` | `const float` | Mirostat target entropy. [expose.h:122]() |
| `mirostat_eta` | `const float` | Mirostat learning rate. [expose.h:123]() |
| `xtc_threshold` | `const float` | XTC threshold. [expose.h:124]() |
| `xtc_probability` | `const float` | XTC probability. [expose.h:125]() |
| `sampler_order` | `const samplers[]` | Array defining the order of samplers. [expose.h:126]() |
| `sampler_len` | `const int` | Length of the sampler_order array. [expose.h:127]() |
| `allow_eos_token` | `const bool` | Allow EOS token to be generated. [expose.h:128]() |
| `bypass_eos_token` | `const bool` | Bypass EOS token check. [expose.h:129]() |
| `tool_call_fix` | `const bool` | Prevent early closing square bracket for tool calls. [expose.h:130]() |
| `render_special` | `const bool` | Render special tokens. [expose.h:131]() |
| `stream_sse` | `const bool` | Enable SSE streaming. [expose.h:132]() |
| `grammar` | `const char *` | GBNF grammar string. [expose.h:133]() |
| `grammar_retain_state` | `const bool` | Retain grammar state across generations. [expose.h:134]() |
| `dynatemp_range` | `const float` | DynaTemp range. [expose.h:135]() |
| `dynatemp_exponent` | `const float` | DynaTemp exponent. [expose.h:136]() |
| `smoothing_factor` | `const float` | Smoothing factor. [expose.h:137]() |
| `smoothing_curve` | `const float` | Smoothing curve. [expose.h:138]() |
| `adaptive_target` | `const float` | Adaptive P target. [expose.h:139]() |
| `adaptive_decay` | `const float` | Adaptive P decay. [expose.h:140]() |
| `dry_multiplier` | `const float` | DRY penalty multiplier. [expose.h:141]() |
| `dry_base` | `const float` | DRY exponential base. [expose.h:142]() |
| `dry_allowed_length` | `const int` | DRY allowed repetition length. [expose.h:143]() |
| `dry_penalty_last_n` | `const int` | DRY penalty last N tokens. [expose.h:144]() |
| `dry_sequence_breakers_len` | `const int` | Length of DRY sequence breakers array. [expose.h:145]() |
| `dry_sequence_breakers` | `const char **` | Array of DRY sequence breakers. [expose.h:146]() |
| `stop_sequence_len` | `const int` | Length of stop sequence array. [expose.h:147]() |
| `stop_sequence` | `const char **` | Array of stop sequences. [expose.h:148]() |
| `logit_biases_len` | `const int` | Length of logit biases array. [expose.h:149]() |
| `logit_biases` | `const logit_bias *` | Array of logit biases. [expose.h:150]() |
| `banned_tokens_len` | `const int` | Length of banned tokens array. [expose.h:151]() |
| `banned_tokens` | `const char **` | Array of banned tokens. [expose.h:152]() |
| `reasoning_budget` | `const int` | Reasoning budget. [expose.h:153]() |

Sources: [expose.h:97-154]()

### generation_outputs
The result returned by the C++ generation engine.

| Field | Type | Description |
|-------|------|-------------|
| `status` | `int` | Execution status code (-1 for error, 0 for success). [expose.h:156]() |
| `stopreason` | `int` | Why generation stopped (EOS, Limit, etc.). [expose.h:157]() |
| `prompt_tokens` | `int` | Number of tokens in the prompt. [expose.h:158]() |
| `completion_tokens` | `int` | Number of tokens generated. [expose.h:159]() |
| `text` | `const char *` | The generated text string (C++ allocated memory). [expose.h:160]() |

Sources: [expose.h:155-160]()

## Text Generation Pipeline

The generation process in `gpttype_adapter.cpp` follows a loop that interacts with the `llama_context`.

Title: Generation Internal Flow
```mermaid
sequenceDiagram
    participant Py as koboldcpp.py
    participant Ex as expose.cpp
    participant Ad as gpttype_adapter.cpp
    participant L as llama.cpp
    
    Py->>Ex: handle.generate(inputs)
    Ex->>Ad: gpttype_generate(inputs)
    Ad->>Ad: Tokenize input prompt
    loop Token Generation
        Ad->>L: llama_decode()
        Ad->>Ad: Apply Samplers (Top-K, Top-P, etc.)
        Ad->>Ad: Check Stop Sequences
    end
    Ad->>Ex: Return generation_outputs
    Ex->>Py: Return struct to Python
```

Sources: [gpttype_adapter.cpp:238-283](), [expose.cpp:196-199]()

## Tokenization and State Management

### Tokenization
The API provides `token_count` to convert text to IDs and `detokenize` to convert IDs back to text.

*   **token_count**: Returns a `token_count_outputs` struct containing the count and a pointer to the ID array [expose.h:161-167]().
*   **detokenize**: Converts a sequence of IDs into a UTF-8 string using the model's vocabulary [expose.h:168-173]().

### State Management (KV Cache)
KoboldCpp supports saving and loading the KV cache state into "slots".

*   `gpttype_save_state_kv(int slot)`: Serializes the current context state [model_adapter.h:151]().
*   `gpttype_load_state_kv(int slot)`: Restores context from a saved slot [model_adapter.h:152]().
*   `gpttype_clear_state_kv(bool shrink)`: Clears a specific or all KV cache slots [model_adapter.h:153]().
*   `get_oldest_slot(int excludeSlotId)`: Returns the ID of the oldest slot, excluding a specified one [model_adapter.h:154]().
*   `touch_slot(int slot)`: Updates the timestamp of a slot, marking it as recently used [model_adapter.h:155]().
*   `get_identical_existing_slot()`: Finds an existing slot with identical content [model_adapter.h:156]().

Sources: [model_adapter.h:89-91](), [model_adapter.h:151-156](), [gpttype_adapter.cpp:165-166]()

## Multi-Modal Support

The Python API handles multimodal inputs (images/audio) by passing base64 strings or file paths through the input structures.

*   **Vision**: `load_model_inputs` includes `mmproj_filename` for CLIP/Projector models [expose.h:48](). The `generation_inputs` struct can accept an array of `images` (base64 encoded) [expose.h:104]().
*   **Audio**: `whisper_generation_inputs` accepts `audio_data` for transcription [expose.h:258](). The `generation_inputs` struct can also accept an array of `audio` (base64 encoded) [expose.h:106]().
*   **TTS**: `tts_generation_inputs` takes a `prompt` and generates audio data returned in `tts_generation_outputs` [expose.h:274-284]().

Sources: [expose.h:48](), [expose.h:104](), [expose.h:106](), [expose.h:258](), [expose.h:274-284]()

---

# Page: C++ API (expose.h Interface)

# C++ API (expose.h Interface)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embd_res/kcpp_musicui.embd](embd_res/kcpp_musicui.embd)
- [embd_res/kcpp_sdui.embd](embd_res/kcpp_sdui.embd)
- [embd_res/klite.embd](embd_res/klite.embd)
- [expose.cpp](expose.cpp)
- [expose.h](expose.h)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [koboldcpp.py](koboldcpp.py)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/acestep/ace-qwen3.cpp](otherarch/acestep/ace-qwen3.cpp)
- [otherarch/acestep/dit-vae.cpp](otherarch/acestep/dit-vae.cpp)
- [otherarch/acestep/music_adapter.cpp](otherarch/acestep/music_adapter.cpp)
- [otherarch/acestep/request.cpp](otherarch/acestep/request.cpp)
- [otherarch/embeddings_adapter.cpp](otherarch/embeddings_adapter.cpp)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)
- [otherarch/tts_adapter.cpp](otherarch/tts_adapter.cpp)
- [otherarch/utils.cpp](otherarch/utils.cpp)
- [otherarch/utils.h](otherarch/utils.h)
- [otherarch/whispercpp/whisper_adapter.cpp](otherarch/whispercpp/whisper_adapter.cpp)

</details>



## Purpose and Scope

The `expose.h` interface defines the C API layer that bridges Python to KoboldCpp's C++ backend implementations. This API exports `extern "C"` functions that are called via Python's `ctypes` library, providing access to text generation, image generation, speech recognition, text-to-speech, embeddings, and music generation capabilities.

This page documents the C API functions, data structures, and calling conventions defined in `expose.h` and implemented in `expose.cpp`.

---

## System Architecture

The `expose.h` API serves as the primary interface between Python orchestration and C++ inference engines. All requests from Python flow through this layer, which dispatches to specialized adapters (e.g., `gpttype_adapter`, `sdtype_adapter`).

**System Data Flow: Python to C++ Core**

```mermaid
graph TD
    subgraph "Python Layer [koboldcpp.py]"
        PyHandle["ctypes.CDLL handle<br/>(koboldcpp.dll/.so)"]
        PyStructs["Python ctypes Structures<br/>load_model_inputs<br/>generation_inputs"]
    end
    
    subgraph "C API Layer [expose.cpp / expose.h]"
        ExternC["extern C Functions"]
        LoadModel["load_model()"]
        Generate["generate()"]
        SDLoad["sd_load_model()"]
        WhisperLoad["whispertype_load_model()"]
        TTSLoad["ttstype_load_model()"]
        EmbeddingsLoad["embeddingstype_load_model()"]
        MusicLoad["musictype_load_model()"]
        
        ExternC --> LoadModel
        ExternC --> Generate
        ExternC --> SDLoad
        ExternC --> WhisperLoad
        ExternC --> TTSLoad
        ExternC --> EmbeddingsLoad
        ExternC --> MusicLoad
    end
    
    subgraph "Adapter Dispatch Layer"
        GPTDispatch["gpttype_load_model()<br/>gpttype_generate()"]
        SDDispatch["sdtype_load_model()<br/>sdtype_generate()"]
        WhisperDispatch["whispertype_load_model()<br/>whispertype_generate()"]
        TTSDispatch["ttstype_load_model()<br/>ttstype_generate()"]
        EmbeddingsDispatch["embeddingstype_load_model()<br/>embeddingstype_generate()"]
        MusicDispatch["musictype_load_model()<br/>musictype_generate()"]
    end
    
    subgraph "Backend Implementations"
        LlamaCpp["llama.cpp<br/>llama_context"]
        SDCPP["stable-diffusion.cpp<br/>sd_ctx_t"]
        WhisperCPP["whisper.cpp<br/>whisper_context"]
        TTSCPP["ttscpp.cpp<br/>qwen3_tts_context"]
        EmbeddingsCPP["llama.cpp<br/>llama_context"]
        AceStepCPP["acestep.cpp<br/>dit_vae_context"]
    end
    
    PyHandle --> ExternC
    PyStructs --> ExternC
    
    LoadModel --> GPTDispatch
    Generate --> GPTDispatch
    SDLoad --> SDDispatch
    WhisperLoad --> WhisperDispatch
    TTSLoad --> TTSDispatch
    EmbeddingsLoad --> EmbeddingsDispatch
    MusicLoad --> MusicDispatch
    
    GPTDispatch --> LlamaCpp
    SDDispatch --> SDCPP
    WhisperDispatch --> WhisperCPP
    TTSDispatch --> TTSCPP
    EmbeddingsDispatch --> EmbeddingsCPP
    MusicDispatch --> AceStepCPP
```
Sources: [koboldcpp.py:90-114](), [expose.h:1-425](), [expose.cpp:23-482](), [gpttype_adapter.cpp:1-173](), [otherarch/sdcpp/sdtype_adapter.cpp:1-230](), [otherarch/whispercpp/whisper_adapter.cpp](), [otherarch/tts_adapter.cpp:1-230](), [otherarch/embeddings_adapter.cpp](), [otherarch/acestep/music_adapter.cpp]()

---

## Core Data Structures

All data structures in `expose.h` use C-compatible types and fixed-size arrays to ensure predictable memory layout for `ctypes` interop.

### Enumerations and Constants

| Enum/Constant | Values / Definition | Purpose |
|:--------------|:--------------------|:--------|
| `samplers`    | `KCPP_SAMPLER_TOP_K=0` to `KCPP_SAMPLER_REP_PEN=6` | Specifies sampler ordering in generation [expose.h:9-19]() |
| `stop_reason` | `ERROR_ENCOUNTERED=-2`, `INVALID=-1`, `OUT_OF_TOKENS=0`, `EOS_TOKEN_HIT=1`, `CUSTOM_STOPPER=2` | Indicates why generation stopped [expose.h:20-28]() |
| `tensor_split_max` | `16` | Maximum number of GPUs supported for splitting [expose.h:5]() |
| `logprobs_max` | `10` | Maximum number of alternative logprobs per token [expose.h:6]() |
| `overridekv_max` | `16` | Maximum number of KV cache overrides [expose.h:7]() |
Sources: [expose.h:5-28]()

### Input/Output Structure Hierarchy

```mermaid
classDiagram
    direction LR
    class load_model_inputs {
        +char* model_filename
        +int threads
        +int gpulayers
        +float tensor_split[16]
        +bool flash_attention
        +char* lora_filename
        +char* mmproj_filename
        +char* draftmodel_filename
        +int visionmaxres
        +bool use_smartcontext
        +bool load_guidance
        +char* devices_override
        +int rpc_mode
        +char* rpc_targets
    }
    class generation_inputs {
        +char* prompt
        +char* memory
        +char* negative_prompt
        +float guidance_scale
        +int images_len
        +char** images
        +int audio_len
        +char** audio
        +int max_context_length
        +int max_length
        +float temperature
        +int top_k
        +float top_p
        +float min_p
        +float typical_p
        +float tfs
        +float nsigma
        +float rep_pen
        +int rep_pen_range
        +float rep_pen_slope
        +float presence_penalty
        +int mirostat
        +float mirostat_tau
        +float mirostat_eta
        +float xtc_threshold
        +float xtc_probability
        +samplers sampler_order[KCPP_SAMPLER_MAX]
        +int sampler_len
        +bool allow_eos_token
        +bool bypass_eos_token
        +bool tool_call_fix
        +bool render_special
        +bool stream_sse
        +char* grammar
        +bool grammar_retain_state
        +float dynatemp_range
        +float dynatemp_exponent
        +float smoothing_factor
        +float smoothing_curve
        +float adaptive_target
        +float adaptive_decay
        +float dry_multiplier
        +float dry_base
        +int dry_allowed_length
        +int dry_penalty_last_n
        +int dry_sequence_breakers_len
        +char** dry_sequence_breakers
        +int stop_sequence_len
        +char** stop_sequence
        +int logit_biases_len
        +logit_bias* logit_biases
        +int banned_tokens_len
        +char** banned_tokens
        +int reasoning_budget
    }
    class generation_outputs {
        +int status
        +int stopreason
        +int prompt_tokens
        +int completion_tokens
        +const char* text
    }
    class token_count_outputs {
        +int count
        +int* ids
    }
    class detokenize_inputs {
        +int count
        +int* ids
        +bool special
    }
    class logprob_item {
        +int option_count
        +const char* selected_token
        +float selected_logprob
        +int32_t selected_token_id
        +const char* tokens[logprobs_max]
        +int32_t token_ids[logprobs_max]
        +float* logprobs
    }
    class last_logprobs_outputs {
        +int count
        +logprob_item* logprob_items
    }
    class sd_load_model_inputs {
        +char* model_filename
        +char* executable_path
        +char* backend
        +int threads
        +int quant
        +bool flash_attention
        +char* params_backend
        +bool use_mmap
        +bool diffusion_conv_direct
        +bool vae_conv_direct
        +bool taesd
        +int tiled_vae_threshold
        +char* t5xxl_filename
        +char* clip1_filename
        +char* clip2_filename
        +char* vae_filename
        +char* audio_vae_filename
    }
    class sd_generation_inputs {
        +char* prompt
        +char* negative_prompt
        +float cfg_scale
        +int clip_skip
        +int width
        +int height
        +char* sample_method
        +char* scheduler
        +int sample_steps
        +float distilled_guidance
        +float shifted_timestep
        +float flow_shift
        +char* extra_sample_args
        +float eta
        +float strength
        +int64_t seed
        +bool diffusion_flash_attn
        +bool diffusion_conv_direct
        +bool vae_conv_direct
        +char* ref_image_args
        +int lora_len
        +char** lora_names
        +float* lora_multipliers
        +bool lora_dynamic
        +char* init_image
        +char* init_mask
        +int init_image_width
        +int init_image_height
        +int init_mask_width
        +int init_mask_height
        +int extra_images_len
        +char** extra_images
        +char* cache_mode
        +char* cache_options
        +bool debug_mode
        +bool quiet
        +bool remove_limits
        +int tiled_vae_threshold
        +int square_limit
        +int side_limit
        +char* vae_device
        +char* clip_device
        +bool photomaker_enabled
        +bool video_model
        +bool preview_enabled
    }
    class sd_generation_outputs {
        +int status
        +const char* data
        +const char* data_extra
        +const char* final_frame
        +const char* info
        +bool animated
    }
    class sd_upscale_inputs {
        +char* image
        +int image_width
        +int image_height
        +char* upscaler_model
        +int upscaler_scale
        +int upscaler_strength
        +int threads
        +bool debug_mode
        +bool quiet
    }
    class sd_info_outputs {
        +const char* info
    }
    class whisper_load_model_inputs {
        +char* model_filename
        +char* executable_path
        +char* backend
        +int threads
        +bool use_mmap
        +bool use_gpu
        +bool debug_mode
        +bool quiet
    }
    class whisper_generation_inputs {
        +char* audio_data
        +int audio_data_len
        +char* language
        +int threads
        +bool translate
        +bool debug_mode
        +bool quiet
    }
    class whisper_generation_outputs {
        +int status
        +const char* text
    }
    class tts_load_model_inputs {
        +char* model_filename
        +char* executable_path
        +char* backend
        +int threads
        +bool use_mmap
        +bool use_gpu
        +bool debug_mode
        +bool quiet
    }
    class tts_generation_inputs {
        +char* text
        +char* voice
        +int threads
        +bool debug_mode
        +bool quiet
    }
    class tts_generation_outputs {
        +int status
        +const char* audio_data
        +int audio_data_len
    }
    class embeddings_load_model_inputs {
        +char* model_filename
        +char* executable_path
        +char* backend
        +int threads
        +bool use_mmap
        +bool use_gpu
        +bool debug_mode
        +bool quiet
    }
    class embeddings_generation_inputs {
        +char* text
        +int threads
        +bool debug_mode
        +bool quiet
    }
    class embeddings_generation_outputs {
        +int status
        +float* embeddings
        +int embeddings_len
    }
    class music_load_model_inputs {
        +char* model_filename
        +char* executable_path
        +char* backend
        +int threads
        +bool use_mmap
        +bool use_gpu
        +bool debug_mode
        +bool quiet
    }
    class music_generation_inputs {
        +char* prompt
        +int max_length
        +float temperature
        +int top_k
        +float top_p
        +float min_p
        +float typical_p
        +float tfs
        +float nsigma
        +float rep_pen
        +int rep_pen_range
        +float rep_pen_slope
        +float presence_penalty
        +int mirostat
        +float mirostat_tau
        +float mirostat_eta
        +float xtc_threshold
        +float xtc_probability
        +samplers sampler_order[KCPP_SAMPLER_MAX]
        +int sampler_len
        +bool allow_eos_token
        +bool bypass_eos_token
        +bool render_special
        +char* grammar
        +bool grammar_retain_state
        +float dynatemp_range
        +float dynatemp_exponent
        +float smoothing_factor
        +float smoothing_curve
        +float adaptive_target
        +float adaptive_decay
        +float dry_multiplier
        +float dry_base
        +int dry_allowed_length
        +int dry_penalty_last_n
        +int dry_sequence_breakers_len
        +char** dry_sequence_breakers
        +int stop_sequence_len
        +char** stop_sequence
        +int logit_biases_len
        +logit_bias* logit_biases
        +int banned_tokens_len
        +char** banned_tokens
        +int reasoning_budget
        +int threads
        +bool debug_mode
        +bool quiet
    }
    class music_generation_outputs {
        +int status
        +const char* audio_data
        +int audio_data_len
    }

    load_model_inputs <.. load_model
    generation_inputs <.. generate
    generation_outputs ..> generate
    token_count_outputs ..> token_count
    detokenize_inputs <.. detokenize
    last_logprobs_outputs ..> get_last_logprobs

    sd_load_model_inputs <.. sdtype_load_model
    sd_generation_inputs <.. sdtype_generate
    sd_generation_outputs ..> sdtype_generate
    sd_upscale_inputs <.. sdtype_upscale
    sd_generation_outputs ..> sdtype_upscale
    sd_info_outputs ..> sdtype_get_info
    sd_info_outputs ..> sdtype_get_ongoing_generation_info

    whisper_load_model_inputs <.. whispertype_load_model
    whisper_generation_inputs <.. whispertype_generate
    whisper_generation_outputs ..> whispertype_generate

    tts_load_model_inputs <.. ttstype_load_model
    tts_generation_inputs <.. ttstype_generate
    tts_generation_outputs ..> ttstype_generate

    embeddings_load_model_inputs <.. embeddingstype_load_model
    embeddings_generation_inputs <.. embeddingstype_generate
    embeddings_generation_outputs ..> embeddingstype_generate

    music_load_model_inputs <.. musictype_load_model
    music_generation_inputs <.. musictype_generate
    music_generation_outputs ..> musictype_generate
```
Sources: [expose.h:32-425]()

---

## Text Generation API

### Model Loading (`load_model`)

The `load_model()` function is the primary entry point for loading GGUF and legacy GGML models. It performs automatic format detection via `check_file_format()` and dispatches to the appropriate architecture handler.

**Implementation Logic:**
1. Calls `check_file_format` to identify the model type (GPT-J, GPT-2, NeoX, MPT, RWKV, or GGUF) [expose.cpp:37-38]().
2. Configures hardware backends (Vulkan/CUDA) based on `vulkan_info` (not directly shown in `expose.cpp` snippet, but implied by `kcpp_main_gpu` and `devices_override` in `load_model_inputs`) [expose.h:61](), [expose.h:89]().
3. Invokes `gpttype_load_model()` with the detected format [expose.cpp:49]().

Sources: [expose.cpp:30-152](), [model_adapter.cpp:134-324]()

### Generation (`generate`)

The `generate()` function triggers inference using the parameters provided in `generation_inputs`. It supports a wide array of samplers including Top-K, Top-A, Top-P, Min-P, TFS, TYP, Temp, Rep-Pen, Mirostat, XTC, DynaTemp, Smoothing, Adaptive, and DRY.

**Key Input Parameters:**
- `prompt`: The input text [expose.h:99]().
- `sampler_order`: An array of `samplers` enums defining the pipeline [expose.h:126]().
- `dry_multiplier`: Controls the DRY (Don't Repeat Yourself) sampler [expose.h:139]().
- `grammar`: GBNF grammar string for constrained output [expose.h:133]().
- `images_len`, `images`: For multimodal vision models, an array of base64 encoded images [expose.h:103-104]().
- `audio_len`, `audio`: For multimodal audio models, an array of base64 encoded audio data [expose.h:105-106]().

Sources: [expose.h:97-154](), [gpttype_adapter.cpp:84-173]()

### Tokenization (`token_count`, `detokenize`)

The API provides functions for tokenizing input text and detokenizing token IDs back into text.

- `token_count(const char * text, bool add_bos)`: Returns a `token_count_outputs` struct containing the token count and an array of token IDs. The `add_bos` parameter controls whether a Beginning-Of-Sentence token is added.
- `detokenize(const detokenize_inputs inputs)`: Takes an array of token IDs and returns the corresponding string. The `special` parameter indicates whether special tokens should be rendered.

Sources: [expose.h:163-173](), [expose.cpp:334-349]()

### Logprobs (`get_last_logprobs`)

The `get_last_logprobs()` function retrieves detailed log probability information for the last generated token.

- `last_logprobs_outputs`: Contains the count of logprob items and an array of `logprob_item` structs. Each `logprob_item` includes the selected token, its logprob, and a list of alternative tokens with their logprobs.

Sources: [expose.h:175-187](), [expose.cpp:355-360]()

---

## Multimodal and Media APIs

### Stable Diffusion (`sd_load_model`, `sd_generate`, `sd_upscale`, `sd_get_info`, `sd_get_ongoing_generation_info`, `sd_request_ongoing_generation_preview`, `sd_abort_generation`)

KoboldCpp integrates `stable-diffusion.cpp` via the `sdtype_adapter`.

- **Loading:** `sd_load_model` handles loading of SD1.5, SDXL, and Flux models. It supports LoRA application and tiled VAE for high-resolution images [expose.h:190-207]().
- **Generation:** `sd_generate` takes prompts and optional `init_images` for img2img tasks. It returns base64-encoded image data in the `sd_generation_outputs` structure [expose.h:208-238]().
- **Upscaling:** `sd_upscale` takes an image and an upscaler model to enhance resolution [expose.h:240-249]().
- **Information & Control:** `sd_get_info`, `sd_get_ongoing_generation_info`, `sd_request_ongoing_generation_preview`, and `sd_abort_generation` provide status, preview, and control over SD generation [expose.h:251-254]().

Sources: [otherarch/sdcpp/sdtype_adapter.cpp:1-230](), [expose.cpp:201-216]()

### Speech Recognition (Whisper) (`whispertype_load_model`, `whispertype_generate`)

Whisper integration allows for speech-to-text functionality.

- **Loading:** `whispertype_load_model` loads a Whisper model [expose.h:256-263]().
- **Generation:** `whispertype_generate` takes raw audio data and returns the transcribed text [expose.h:265-270]().

Sources: [otherarch/whispercpp/whisper_adapter.cpp](), [expose.cpp:218-229]()

### Text-to-Speech (`ttstype_load_model`, `ttstype_generate`)

The TTS system supports multiple architectures including Kokoro, OuteTTS, and Qwen3TTS.

- **Loading:** `ttstype_load_model` loads a TTS model [expose.h:272-279]().
- **Data Flow:** Text is sent to `ttstype_generate()`, which tokenizes the text, generates audio codes via a transformer, and decodes them into a waveform [otherarch/tts_adapter.cpp:135-215]().
- **Output:** The result is returned as a base64 WAV string in `tts_generation_outputs` [expose.h:281-286]().

Sources: [otherarch/tts_adapter.cpp:1-230](), [expose.cpp:231-242]()

### Text Embeddings (`embeddingstype_load_model`, `embeddingstype_generate`)

KoboldCpp can generate embeddings for text using specialized models.

- **Loading:** `embeddingstype_load_model` loads an embeddings model [expose.h:288-295]().
- **Generation:** `embeddingstype_generate` takes text and returns a float array of embeddings [expose.h:297-302]().

Sources: [otherarch/embeddings_adapter.cpp](), [expose.cpp:244-255]()

### Music Generation (`musictype_load_model`, `musictype_generate`)

Music generation is supported via the AceStep model.

- **Loading:** `musictype_load_model` loads the music generation model [expose.h:304-311]().
- **Generation:** `musictype_generate` takes a prompt and sampling parameters to generate audio data [expose.h:313-369]().

Sources: [otherarch/acestep/music_adapter.cpp](), [expose.cpp:257-268]()

---

## Streaming and State Management

### Real-time Streaming

KoboldCpp implements streaming by allowing the Python layer to poll for new tokens while generation is active.

| Function | Return Type | Description |
|:---------|:------------|:------------|
| `gpttype_get_stream_count()` | `int` | Returns the number of tokens generated so far [model_adapter.h:104](). |
| `gpttype_new_token(int idx)` | `const char*` | Retrieves the token string at a specific index [model_adapter.h:105](). |
| `gpttype_generate_abort()` | `bool` | Signals the C++ thread to stop generation [model_adapter.h:85](). |

Sources: [expose.cpp:324-329](), [gpttype_adapter.cpp:80]()

### KV Cache State Management

KoboldCpp allows saving and restoring the full KV cache state into "slots". This is critical for branching narratives.

- `gpttype_save_state_kv(int slot)`: Serializes the current `llama_context` state into the specified slot [model_adapter.h:151]().
- `gpttype_load_state_kv(int slot)`: Deserializes a saved state back into the active context [model_adapter.h:152]().
- `gpttype_calc_new_state_kv()`: Returns the byte size required for the current state [model_adapter.h:148]().

Sources: [expose.cpp:383-411](), [model_adapter.h:148-155]()

---

## Capability Detection

The API provides functions to query the features of the currently loaded model:

| Function | Source | Purpose |
|:---------|:-------|:--------|
| `has_vision_support()` | [expose.cpp:272]() | Returns true if a CLIP/multimodal projector is loaded. |
| `has_audio_support()` | [expose.cpp:267]() | Returns true if audio multimodal (mtmd-audio) is enabled. |
| `has_whisper_support()` | [expose.cpp:277]() | Returns true if a Whisper model is loaded. |
| `get_chat_template()` | [expose.cpp:351]() | Returns the Jinja2 chat template metadata from the GGUF. |

Sources: [expose.cpp:267-353](), [gpttype_adapter.cpp:81-82]()

---

# Page: HTTP REST API Reference

# HTTP REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/create-new-issue.md](.github/ISSUE_TEMPLATE/create-new-issue.md)
- [common/ngram-map.cpp](common/ngram-map.cpp)
- [common/ngram-map.h](common/ngram-map.h)
- [common/speculative.cpp](common/speculative.cpp)
- [common/speculative.h](common/speculative.h)
- [embd_res/kcpp_docs.embd](embd_res/kcpp_docs.embd)
- [embd_res/kcpp_sdui.embd](embd_res/kcpp_sdui.embd)
- [embd_res/klite.embd](embd_res/klite.embd)
- [expose.cpp](expose.cpp)
- [expose.h](expose.h)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [koboldcpp.py](koboldcpp.py)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/acestep/backend.h](otherarch/acestep/backend.h)
- [otherarch/acestep/bpe.h](otherarch/acestep/bpe.h)
- [otherarch/acestep/debug.h](otherarch/acestep/debug.h)
- [otherarch/acestep/gguf_weights.h](otherarch/acestep/gguf_weights.h)
- [otherarch/acestep/quantize-acestep.cpp](otherarch/acestep/quantize-acestep.cpp)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-queue.cpp](tools/server/server-queue.cpp)
- [tools/server/server-queue.h](tools/server/server-queue.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)

</details>





This page documents the HTTP REST API endpoints exposed by KoboldCpp's server layer. The API provides multiple protocol implementations for broad compatibility with existing AI client tools and libraries, including OpenAI, Ollama, and Stable Diffusion web UI.

For information about the Python ctypes interface that wraps the C++ functions, see [Python API (ctypes Interface)](#10.1). For the underlying C++ API surface, see [C++ API (expose.h Interface)](#10.2).

**Scope**: This document covers HTTP endpoint paths, request/response schemas, protocol variants, and common usage patterns.

---

## API Architecture Overview

The KoboldCpp server is a multi-layered system where a Python orchestration layer manages the high-level HTTP server and routing, while the C++ backend handles the compute-intensive inference tasks.

**Architecture Diagram: Request Flow**

```mermaid
graph TB
    subgraph "Client Layer"
        BROWSER["Web Browser<br/>(KoboldAI Lite UI)"]
        OAICLIENT["OpenAI SDK<br/>Compatible Clients"]
        TAVERN["TavernAI/SillyTavern"]
        SDUI["SD WebUI<br/>ComfyUI"]
        OLLAMA["Ollama Clients"]
    end
    
    subgraph "HTTP Server Layer - koboldcpp.py"
        HTTPSERVER["http.server<br/>Port 5001"]
        ROUTER["Request Router<br/>do_POST/do_GET"]
        AUTH["API Key Auth<br/>password check"]
        SESSMANAGER["Session Manager<br/>Multi-slot support"]
    end
    
    subgraph "API Endpoint Groups"
        TEXTAPI["Text Generation<br/>/completion<br/>/chat/completions"]
        MMAPI["Multi-Modal<br/>/v1/audio/transcriptions<br/>/sdapi/v1/txt2img"]
        UTILAPI["Utilities<br/>/tokenize<br/>/embeddings"]
        MGMTAPI["Management<br/>/health<br/>/slots"]
    end
    
    subgraph "C++ Backend - expose.cpp / gpttype_adapter.cpp"
        GENERATE["generate()"]
        SDGEN["sd_generate()"]
        WHISPERGEN["whisper_generate()"]
        TTSGEN["tts_generate()"]
        EMBEDGEN["embeddings_generate()"]
    end
    
    BROWSER --> HTTPSERVER
    OAICLIENT --> HTTPSERVER
    TAVERN --> HTTPSERVER
    SDUI --> HTTPSERVER
    OLLAMA --> HTTPSERVER
    
    HTTPSERVER --> ROUTER
    ROUTER --> AUTH
    AUTH --> SESSMANAGER
    
    SESSMANAGER --> TEXTAPI
    SESSMANAGER --> MMAPI
    SESSMANAGER --> UTILAPI
    SESSMANAGER --> MGMTAPI
    
    TEXTAPI --> GENERATE
    MMAPI --> SDGEN
    MMAPI --> WHISPERGEN
    MMAPI --> TTSGEN
    UTILAPI --> EMBEDGEN
```

**Sources**: [koboldcpp.py:1-195](), [tools/server/server-context.cpp:1-204]()

---

## Server Initialization and Configuration

The HTTP server is initialized in the Python layer and listens on a configurable host and port (default `localhost:5001`). The server supports concurrent request handling through multi-slot batching when enabled.

**Key Configuration Parameters**:
- `--host`: Server bind address (default: `0.0.0.0`)
- `--port`: Server port (default: `5001`) [koboldcpp.py:130]()
- `--multiuser`: Enable multi-slot concurrent processing [koboldcpp.py:71]()
- `--password`: API key for authentication [koboldcpp.py:108]()

**Sources**: [koboldcpp.py:46-145]()

---

## Endpoint Routing Map

**Endpoint Registration in C++ Router**

```mermaid
graph TB
    subgraph "HTTP Server Entry Point"
        HTTP["server_http_context<br/>tools/server/server-http.h"]
    end
    
    subgraph "Text Generation Routes"
        COMP["/completion<br/>POST routes.post_completions"]
        COMPV1["/v1/completions<br/>POST routes.post_completions_oai"]
        CHAT["/v1/chat/completions<br/>POST routes.post_chat_completions"]
        OLLCHAT["/api/chat<br/>POST routes.post_chat_completions"]
    end
    
    subgraph "Model Management Routes"
        MODELS["/v1/models<br/>/api/tags<br/>GET routes.get_models"]
        PROPS["/props<br/>GET routes.get_props"]
    end
    
    subgraph "Utility Routes"
        EMBED["/v1/embeddings<br/>POST routes.post_embeddings_oai"]
        TOK["/tokenize<br/>POST routes.post_tokenize"]
        DETOK["/detokenize<br/>POST routes.post_detokenize"]
    end
    
    subgraph "Slot Management"
        SLOTS["/slots<br/>GET routes.get_slots"]
        LORA["/lora-adapters<br/>GET/POST routes.lora_adapters"]
    end
    
    subgraph "Health & Monitoring"
        HEALTH["/health<br/>GET routes.get_health"]
        METRICS["/metrics<br/>GET routes.get_metrics"]
    end
    
    HTTP --> COMP
    HTTP --> CHAT
    HTTP --> MODELS
    HTTP --> EMBED
    HTTP --> SLOTS
    HTTP --> HEALTH
```

**Sources**: [tools/server/server-context.cpp:1-204]()

---

## Authentication

When enabled via `--password <key>`, all requests must include the API key in the `Authorization` header as a Bearer token or via the `x-api-key` header [koboldcpp.py:108]().

**Public Endpoints** (no authentication required):
- `/health`
- `/v1/health`

**Sources**: [tools/server/server-common.cpp:36-78]()

---

## Text Generation Endpoints

### POST /v1/completions (OpenAI Compatible)

Generates text completion from a prompt following OpenAI's API specification.

**Request Schema**:
- `prompt`: The input text string.
- `max_tokens`: Maximum tokens to generate [expose.h:108]().
- `temperature`: Randomness control [expose.h:109]().
- `top_p`, `top_k`, `min_p`: Filtering parameters [expose.h:110-112]().
- `stream`: Boolean to enable SSE streaming [expose.h:132]().

**Sources**: [expose.h:96-154]()

### POST /v1/chat/completions (OpenAI Compatible)

Generates chat completion using message history. Supports multi-modal input (images) if a vision model and mmproj are loaded [gpttype_adapter.cpp:76-78]().

**Sources**: [expose.h:96-154](), [gpttype_adapter.cpp:76-78]()

---

## Sampling Parameters

KoboldCpp implements a sophisticated sampling pipeline. The order of application is configurable via `sampler_order` [expose.h:126]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `temperature` | float | Controls randomness [expose.h:109]() |
| `top_k` | int | Probabilistic filtering [expose.h:110]() |
| `top_p` | float | Nucleus sampling [expose.h:112]() |
| `min_p` | float | Minimum probability [expose.h:113]() |
| `rep_pen` | float | Repetition penalty [expose.h:117]() |
| `dry_multiplier` | float | DRY penalty [expose.h:141]() |
| `xtc_threshold` | float | XTC sampling [expose.h:124]() |

**Sources**: [expose.h:96-154](), [gpttype_adapter.cpp:151-164]()

---

## Multi-Modal Endpoints

### POST /v1/audio/transcriptions (Whisper)
Uses the Whisper C++ backend to transcribe audio. Audio is handled by the `whispertype_generate` function [model_adapter.h:122]().
**Sources**: [model_adapter.h:121-122]()

### POST /v1/audio/speech (TTS)
Generates audio from text using various supported TTS engines (Kokoro, Qwen3TTS, etc.). The `ttstype_generate` function handles this [model_adapter.h:125]().
**Sources**: [model_adapter.h:124-125]()

### POST /sdapi/v1/txt2img (Stable Diffusion)
Generates images using the Stable Diffusion C++ backend. Supports SD1.5, SDXL, and Flux. The `sdtype_generate` function is responsible for this [model_adapter.h:114]().
**Sources**: [model_adapter.h:113-114](), [otherarch/sdcpp/sdtype_adapter.cpp:1-230]()

---

## Utility Endpoints

### POST /tokenize
Converts text into token IDs.
- **C++ Call**: `gpttype_get_token_arr` [model_adapter.h:107]()
- **Returns**: `token_count_outputs` [expose.h:161-164]()

**Sources**: [expose.h:161-164](), [model_adapter.h:107]()

### POST /v1/embeddings
Generates vector embeddings for input text. The `embeddingstype_generate` function handles this [model_adapter.h:128]().
**Sources**: [model_adapter.h:127-128]()

### POST /music/generate
Generates music using Ace Step 1.5. The `musictype_generate` function is used for this [model_adapter.h:131]().
**Sources**: [model_adapter.h:130-131]()

---

## Router Mode: Multi-Model Management

When started in router mode (no initial model path), KoboldCpp acts as a proxy that manages multiple child server processes.

**Router Architecture Diagram**

```mermaid
graph TB
    subgraph "Router Server Process"
        ROUTER["server_models<br/>tools/server/server-models.cpp"]
        REGISTRY["model_registry<br/>Tracks child processes"]
        LRU["LRU Eviction<br/>Unloads idle models"]
    end
    
    subgraph "Child Server Processes"
        CHILD1["Child Process 1<br/>Port 50001<br/>Model A"]
        CHILD2["Child Process 2<br/>Port 50002<br/>Model B"]
    end
    
    CLIENT["HTTP Client"] --> ROUTER
    ROUTER --> REGISTRY
    REGISTRY -.->|"spawn_child_server()"| CHILD1
    ROUTER -->|"proxy_post"| CHILD1
    ROUTER -->|"proxy_post"| CHILD2
```

**Key Router Endpoints**:
- `POST /models/load`: Spawns a new model process.
- `POST /models/unload`: Terminates a model process.

**Sources**: [tools/server/server-context.cpp:1-204]()

---

## Session and State Management

KoboldCpp allows saving and loading the KV cache state (context) to disk for rapid session switching.

**Endpoints**:
- `GET /slots`: Lists active context slots.
- `POST /slots/:id`: Save or load state for a specific slot.

**Sources**: [gpttype_adapter.cpp:165-167](), [model_adapter.h:147-156]()

---

## Request/Response Data Flow

**Data Flow: Text Generation (HTTP to C++)**

```mermaid
sequenceDiagram
    participant Client
    participant PyServer as "koboldcpp.py<br/>do_POST()"
    participant CBridge as "ctypes<br/>handle.generate()"
    participant Expose as "expose.cpp<br/>generate()"
    participant Adapter as "gpttype_adapter.cpp<br/>gpttype_generate()"
    participant Llama as "llama.cpp<br/>llama_decode()"
    
    Client->>PyServer: POST /v1/completions
    PyServer->>PyServer: Validate & Format JSON
    PyServer->>CBridge: Call generate(generation_inputs)
    CBridge->>Expose: FFI: generate(inputs)
    Expose->>Adapter: Dispatch to gpttype_generate
    
    loop Inference Loop
        Adapter->>Llama: llama_decode(batch)
        Llama-->>Adapter: Logits
        Adapter->>Adapter: Apply Samplers
    end
    
    Adapter-->>Expose: generation_outputs
    Expose-->>CBridge: return struct
    CBridge-->>PyServer: Python object
    PyServer-->>Client: JSON response
```

**Sources**: [koboldcpp.py:1-195](), [expose.cpp:1-482](), [gpttype_adapter.cpp:1-173](), [model_adapter.h:83-84]()

---

# Page: Llama.cpp Core API

# Llama.cpp Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/arg.cpp](common/arg.cpp)
- [common/common.cpp](common/common.cpp)
- [common/common.h](common/common.h)
- [include/llama.h](include/llama.h)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)
- [src/llama.cpp](src/llama.cpp)
- [tools/server/server.cpp](tools/server/server.cpp)
- [tools/server/tests/unit/test_chat_completion.py](tools/server/tests/unit/test_chat_completion.py)
- [tools/server/tests/unit/test_completion.py](tools/server/tests/unit/test_completion.py)

</details>



This page documents the core llama.cpp API, which forms the fundamental layer for working with models in KoboldCpp. This API provides the core data structures and functions for model loading (`llama_model`), inference context management (`llama_context`), batch token processing (`llama_batch`), common inference parameters (`common_params`), decoding routines (`llama_decode`), sampling algorithms (samplers), and utilities that abstract and unify memory and compute operations. These core components are implemented primarily in C++ but provide a C interface for maximum compatibility.

KoboldCpp builds on top of this core API to extend support for Python orchestration, multi-modal inputs, and diverse backends.

---

## Architecture Overview

```mermaid
graph LR
    NL["Natural Language Space"]
    CODE["Code Entity Space"]

    NL -- "Model Loading" --> CODE_MODEL["llama_model*"]
    NL -- "Inference Context" --> CODE_CTX["llama_context*"]
    NL -- "Batch Input" --> CODE_BATCH["llama_batch"]
    NL -- "Configuration" --> CODE_COMMON["common_params"]
    NL -- "Decode Tokens" --> CODE_DECODE["llama_decode()"]
    NL -- "Sampling" --> CODE_SAMPLER["llama_sampler*"]
    NL -- "Memory & Utilities" --> CODE_UTIL["common utility layer"]

    subgraph Core Components
        CODE_MODEL
        CODE_CTX
        CODE_BATCH
        CODE_COMMON
        CODE_DECODE
        CODE_SAMPLER
        CODE_UTIL
    end
```

Sources: [include/llama.h:60-110](), [src/llama.cpp:53-180](), [src/llama-context.cpp:1-180](), [src/llama-batch.cpp](), [common/common.h:90-200]()

---

## Core API Components

### 1. `llama_model`

- **Role:** Represents the loaded Llama model, encapsulating architecture hyperparameters, tokenizer vocabulary, device placement, and model weights.
- **Implementation:** Internally holds GGML tensors for weights, supports multi-device splits (GPU, iGPU, CPU), and manages memory mapping for efficient weight loading.
- **Key functions:**
  - `llama_model_load_from_file()`: Loads the model from GGUF or legacy file formats with configurable device assignments and memory modes.
  - `llama_model_free()`: Releases associated resources.
- **Device Management:** The `llama_prepare_model_devices()` function prepares the device list based on parameters, allowing meta devices spanning multiple GPUs or fallback to CPU [src/llama.cpp:180-215]().

```mermaid
graph TB
    subgraph llama_model
        LOAD["llama_model_load_from_file()"]
        ALLOC["Weight Allocation on Devices"]
        VOCAB["llama_vocab* (Tokenizer)"]
        DEVICES["Device List (CPU/GPU/iGPU/Meta)"]
        FREE["llama_model_free()"]
    end

    LOAD --> ALLOC --> DEVICES
    LOAD --> VOCAB
    LOAD --> FREE
```

Sources: [include/llama.h:285-321](), [src/llama.cpp:180-215]()

---

### 2. `llama_context`

- **Role:** Maintains the model's inference state, including KV cache, embeddings, logits, and batching parameters.
- **Implementation:** Upon creation via `llama_init_from_model()`, the context initializes parameters such as max sequences, threading, attention types, and embedding layers.
- **Features:**
  - Configurable batch sizes, sequence lengths, attention types (causal, rope scaling).
  - Supports external adapters like LoRA and control vectors.
  - Handles memory management via `llama_memory_t` interface.
  - Allows threadpool attachment for parallel inference.
- **Key Methods:**
  - `llama_decode()`: Process a batch and advance decoding.
  - `llama_encode()`: Encode inputs.
  - State save/load API for persistence.
  - Sampling logits and embeddings retrieval.

```mermaid
graph LR
    CTX["llama_context*"]
    MODEL["llama_model*"]
    PARAMS["llama_context_params"]
    MEM["llama_memory_t (KV cache)"]
    BATCH["llama_batch"]
    DECODE["llama_decode() / llama_encode()"]
    LOGITS["get_logits()"]
    EMBD["get_embeddings()"]
    THREADPOOL["Threadpool Attach/Detach"]

    MODEL --> CTX
    PARAMS --> CTX
    CTX --> MEM
    BATCH --> DECODE
    CTX --> DECODE --> LOGITS
    CTX --> DECODE --> EMBD
    CTX --> THREADPOOL
```

Sources: [include/llama.h:330-382](), [src/llama-context.cpp:87-172]()

---

### 3. `llama_batch`

- **Role:** Represents a batch of tokens or input embeddings supplied to decoding or encoding functions.
- **Structure:**
  - `n_tokens`: number of tokens in the batch.
  - `token`: pointer to token IDs (if tokens used).
  - `embd`: pointer to precomputed embeddings (alternative to tokens).
  - `pos`: token positions.
  - `n_seq_id` and `seq_id`: sequence grouping for parallel batch processing.
  - `logits`: flags controlling logits computation.
- **Usage:** Supplied to `llama_decode()` or `llama_encode()` to process tokens in groups, enabling batching and parallel decoding modes.

Sources: [include/llama.h:218-243]()

---

### 4. `common_params`

- **Role:** High-level parameters struct used to configure model loading, inference context, sampling behavior, and hardware settings in KoboldCpp.
- **Components:**
  - CPU and thread affinity parameters.
  - Sampling parameters: temperature, top-k/p, mirostat settings.
  - Context parameters: batch size, context size, rope scaling, embedding options.
  - Hardware specifics: device selection, backend flags.
- **Conversion:** The function `common_context_params_to_llama()` translates these parameters into underlying llama.cpp API structs such as `llama_model_params` and `llama_context_params`.
- **Integration:** Used extensively in server mode and API to parse user options and set llama.cpp cores accordingly.

Sources: [common/common.h:78-196](), [common/common.cpp:78-223]()

---

### 5. `llama_decode()`

- **Role:** The primary function to run forward inference given a batch.
- **Signature:** 

```c
int llama_decode(struct llama_context * ctx, const struct llama_batch * batch);
```

- **Behavior:**
  - Takes the `llama_context` and `llama_batch`.
  - Computes the forward pass for the tokens in the batch.
  - Updates internal KV caches and logits.
  - Supports multi-sequence batch processing.
- **Return:** Status code indicating success or error.
  
This is the core execution loop used during autoregressive generation.

Sources: [include/llama.h:870-915]()

---

### 6. Samplers (`llama_sampler`)

- **Role:** Implements token sampling logic for generation, supporting multiple strategies.
- **Types and Initialization Functions:**

| Sampler Type     | Initialization Function                | Purpose                        |
|------------------|--------------------------------------|--------------------------------|
| Temperature      | `llama_sampler_init_temp()`           | Scale logits by temperature    |
| Top-K            | `llama_sampler_init_top_k()`          | Restrict to top K tokens       |
| Top-P            | `llama_sampler_init_top_p()`          | Restrict to top cumulative P   |
| Min-P            | `llama_sampler_init_min_p()`          | Filter tokens by minimum prob  |
| XTC              | `llama_sampler_init_xtc()`             | Extend top-k/p filtering       |
| Mirostat V2      | `llama_sampler_init_mirostat_v2()`    | Adaptive temperature sampling  |

- **Sampler Chain:** Samplers can be chained and combined to form complex sampling pipelines using `llama_sampler_chain`.
- **Usage:** After decoding, samplers operate on the generated logits to select the next token probabilistically.

Sources: [include/llama.h:1435-1560](), [src/llama-sampler.cpp]()

---

### 7. Common Utility Layer

- **Role:** Provides shared functions, parameter definitions, and utilities to manage operations on `llama_model` and `llama_context`.
- **Modules:**
  - CPU utilities and threading helpers.
  - Conversion helpers for context and sampling parameters.
  - Logging and error handling wrappers.
- **Examples:**
  - `common_cpu_get_num_physical_cores()`
  - `common_arg` parsing helpers for CLI and environment.
  - Context and memory snapshot utilities.
- **Relationship:** This layer serves as a bridge between the core llama.cpp API and higher-level KoboldCpp orchestration layers.

Sources: [common/common.cpp:1-223](), [common/common.h:1-196]()

---

## Data Flow for Inference

```mermaid
sequenceDiagram
    participant User
    participant Python API / CLI
    participant common_params
    participant llama_model
    participant llama_context
    participant llama_batch
    participant llama_decode
    participant llama_sampler

    User->>Python API / CLI: Configure params
    Python API / CLI->>common_params: Populate config
    common_params->>llama_model: Load model with llama_model_params
    llama_model->>llama_context: Initialize context with llama_context_params
    User->>llama_batch: Prepare input tokens/embeddings
    llama_context->>llama_decode: llama_decode(ctx, batch)
    llama_decode->>llama_context: Update KV cache and logits
    llama_decode->>llama_sampler: Sample next token from logits
    llama_sampler->>User: Return sampled token
```

Sources: [include/llama.h:290-400](), [src/llama-context.cpp:87-172](), [include/llama.h:860-920]()

---

## Memory and KV Cache

- **`llama_memory_t`** abstracts memory management, underlying KV cache, and sequences.
- **KV Cache Implementations:** Include unified caches and variants optimized for batching, sequence filtering, and recurrent memory access.
- **Memory Operations:** Provide efficient sequence removal, copy, addition (shift), and cloning for branching or pruning in decoding sessions.
- **Integration:** `llama_context` owns the KV cache and manages it transparently during decode operations.

Sources: [include/llama.h:650-723](), [src/llama-kv-cache.cpp:1-207]()

---

## Summary Table of Key API Components

| Component       | Code Entity / Type         | Responsibilities                          |
|-----------------|---------------------------|------------------------------------------|
| Model           | `llama_model`             | Load and store model data, weights, device mapping |
| Context         | `llama_context`           | Maintain inference state, KV cache, parameters |
| Batch           | `llama_batch`             | Input vector of tokens/embeddings for inference |
| Params          | `common_params`           | High-level configuration across model/context/sampling |
| Decode Function | `llama_decode()`          | Perform forward pass and update context state |
| Samplers        | `llama_sampler` and chain | Modular token sampling strategies |
| Utilities       | `common_*` functions      | CPU helpers, logging, parameter conversion |

---

This core API is foundational to KoboldCpp's extended features such as multi-modal support, Python orchestration, and HTTP server API, which interact with these components to deliver the full functional stack.

# End of Page

---

### Sources

- include/llama.h:60-110, 285-321, 330-382, 860-920, 1435-1560
- src/llama.cpp:53-180, 180-215
- src/llama-context.cpp:87-172
- src/llama-kv-cache.cpp:1-207
- common/common.h:78-196
- common/common.cpp:1-223

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/server/server-chat.cpp](tools/server/server-chat.cpp)
- [tools/server/server-chat.h](tools/server/server-chat.h)
- [tools/server/tests/conftest.py](tools/server/tests/conftest.py)
- [tools/server/tests/requirements.txt](tools/server/tests/requirements.txt)
- [tools/server/tests/tests.sh](tools/server/tests/tests.sh)
- [tools/server/tests/unit/test_compat_anthropic.py](tools/server/tests/unit/test_compat_anthropic.py)
- [tools/server/tests/unit/test_mcp_servers.py](tools/server/tests/unit/test_mcp_servers.py)
- [tools/server/tests/unit/test_slot_save.py](tools/server/tests/unit/test_slot_save.py)
- [tools/server/tests/unit/test_template.py](tools/server/tests/unit/test_template.py)
- [tools/server/tests/unit/test_tool_call.py](tools/server/tests/unit/test_tool_call.py)
- [tools/server/tests/unit/test_vision_api.py](tools/server/tests/unit/test_vision_api.py)

</details>



This document covers the testing infrastructure and development workflows for KoboldCpp. It explains the Python-based test framework, test organization, logging systems, and performance testing approaches. For information about the build system and compilation, see [Build System and Deployment](#9). For API endpoint specifications, see [API Reference](#10).

## Overview

KoboldCpp uses a Python-based testing framework built on `pytest` to validate server endpoints, backend functionality, and multi-modal capabilities. The testing infrastructure provides server lifecycle management, parallel test execution, and comprehensive assertion utilities. The logging system supports multiple verbosity levels with color-coded output for debugging and monitoring.

```mermaid
graph TB
    subgraph "Test Framework"
        PYTEST["pytest Test Runner"]
        UTILS["tools/server/tests/utils.py<br/>ServerProcess Class"]
        PRESETS["ServerPreset Factory<br/>Model Configurations"]
    end

    subgraph "Test Suites"
        UNIT_CHAT["test_chat_completion.py<br/>Chat API Tests"]
        UNIT_VISION["test_vision_api.py<br/>Vision & Multi-modal Tests"]
        UNIT_ROUTER["test_router.py<br/>Router Mode Tests"]
        UNIT_EMBED["test_embeddings.py<br/>Embeddings Tests"]
        UNIT_TOOL["test_tool_call.py<br/>Tool Call Tests"]
        UNIT_MCP["test_mcp_servers.py<br/>MCP Server Tests"]
        UNIT_SLOT["test_slot_save.py<br/>Slot Save/Restore Tests"]
        UNIT_TEMPLATE["test_template.py<br/>Chat Template Tests"]
        UNIT_COMPAT_ANTHROPIC["test_compat_anthropic.py<br/>Anthropic API Compatibility"]
        UNIT_OTHER["Other Unit Tests"]
    end

    subgraph "Server Under Test"
        KCPP_PY["koboldcpp.py<br/>Python Orchestrator"]
        SERVER_HTTP["server-http.cpp<br/>HTTP Server Context"]
        KCPP_SO["koboldcpp_default.so<br/>C++ Shared Library"]
    end

    subgraph "Logging System"
        LOGAPI["common/log.h<br/>LOG_* Macros"]
        LOGIMPL["common/log.cpp<br/>common_log"]
        WORKER["Worker Thread<br/>Ring Buffer"]
    end

    PYTEST --> UTILS
    UTILS --> PRESETS
    PRESETS --> KCPP_PY

    PYTEST --> UNIT_CHAT
    PYTEST --> UNIT_VISION
    PYTEST --> UNIT_ROUTER
    PYTEST --> UNIT_EMBED
    PYTEST --> UNIT_TOOL
    PYTEST --> UNIT_MCP
    PYTEST --> UNIT_SLOT
    PYTEST --> UNIT_TEMPLATE
    PYTEST --> UNIT_COMPAT_ANTHROPIC
    PYTEST --> UNIT_OTHER

    UNIT_CHAT --> UTILS
    UNIT_VISION --> UTILS
    UNIT_ROUTER --> UTILS
    UNIT_EMBED --> UTILS
    UNIT_TOOL --> UTILS
    UNIT_MCP --> UTILS
    UNIT_SLOT --> UTILS
    UNIT_TEMPLATE --> UTILS
    UNIT_COMPAT_ANTHROPIC --> UTILS
    UNIT_OTHER --> UTILS

    UTILS --> KCPP_PY
    KCPP_PY --> SERVER_HTTP
    SERVER_HTTP --> KCPP_SO

    KCPP_SO --> LOGAPI
    LOGAPI --> LOGIMPL
    LOGIMPL --> WORKER
```

**Sources:** [tools/server/tests/utils.py:1-40](), [common/log.h:1-119](), [common/log.cpp:1-465]()

## Test Framework Architecture

### ServerProcess Class

The `ServerProcess` class in `utils.py` provides complete lifecycle management for test server instances. It handles server startup, configuration, HTTP communication, and cleanup. It is the core harness used to spawn `koboldcpp.py` or the underlying `llama-server` for integration testing.

**Sources:** [tools/server/tests/utils.py:45-316]()

### ServerPreset Factory

The `ServerPreset` class provides pre-configured server instances for common test scenarios, such as loading specific small models from HuggingFace for CI/CD efficiency.

| Preset | Model Source | Capabilities Tested |
|--------|--------------|---------------------|
| `tinyllama2()` | `tinyllama2` | Basic text completion [tools/server/tests/unit/test_basic.py:5-5]() |
| `tinygemma3()` | `ggml-org/tinygemma3-GGUF` | Vision, Multi-modal [tools/server/tests/unit/test_vision_api.py:41-41]() |
| `router()` | N/A | Multi-model routing [tools/server/tests/utils.py:560-569]() |

**Sources:** [tools/server/tests/utils.py:436-569](), [tools/server/tests/unit/test_vision_api.py:37-41]()

## Test Suite Organization

### Vision and Multi-modal Tests
The `test_vision_api.py` suite validates the integration of vision models (e.g., LLaVA, Gemma 3) and ensures that image data passed via Base64 or URL is correctly processed by the backend.

**Key Components:**
- **Capability Check:** Validates that the `/models` endpoint correctly reports `multimodal` capability when a vision model is loaded [tools/server/tests/unit/test_vision_api.py:43-51]().
- **Vision Chat:** Tests `/chat/completions` with image payloads [tools/server/tests/unit/test_vision_api.py:77-99]().
- **Vision Embeddings:** Ensures that multimodal embeddings are stable and distinct from text-only embeddings [tools/server/tests/unit/test_vision_api.py:140-161]().

**Sources:** [tools/server/tests/unit/test_vision_api.py:1-162]()

### Router Mode Tests
Validates the orchestration of multiple model processes. Tests include model autoloading, LRU (Least Recently Used) unloading logic, and tag-based routing.

**Sources:** [tools/server/tests/unit/test_router.py:1-50]()

### Tool Call Tests
The `test_tool_call.py` suite verifies the server's ability to handle tool definitions and generate tool calls in responses. It includes tests for various tool types and ensures correct parsing of tool arguments.

**Key Components:**
- **Tool Definition:** Defines `TEST_TOOL`, `PYTHON_TOOL`, and `WEATHER_TOOL` for testing different tool call scenarios [tools/server/tests/unit/test_tool_call.py:46-98]().
- **Completion with Required Tool:** Tests that the model correctly invokes a tool when `tool_choice` is set to "required" [tools/server/tests/unit/test_tool_call.py:100-127]().

**Sources:** [tools/server/tests/unit/test_tool_call.py:1-166]()

### MCP Server Tests
The `test_mcp_servers.py` suite focuses on the Multi-tool Chat Protocol (MCP) integration, ensuring that external tool servers can be correctly configured, discovered, and invoked by the `llama-server`.

**Key Components:**
- **Tool Listing:** Verifies that MCP tools appear in the `/tools` endpoint with the correct naming convention (e.g., `echo_echo`) [tools/server/tests/unit/test_mcp_servers.py:47-80]().
- **Tool Invocation:** Tests the successful invocation of MCP tools via `POST /tools` and validates their return values [tools/server/tests/unit/test_mcp_servers.py:84-115]().
- **Error Handling:** Ensures that misconfigured MCP servers do not crash the main `llama-server` [tools/server/tests/unit/test_mcp_servers.py:119-143]().

**Sources:** [tools/server/tests/unit/test_mcp_servers.py:1-204]()

### Slot Save/Restore Tests
The `test_slot_save.py` suite validates the functionality of saving and restoring context slots, including handling legacy token list formats and multimodal contexts.

**Key Components:**
- **Basic Save/Restore:** Tests saving a slot's state and restoring it, verifying that cached prompts are correctly utilized after restoration [tools/server/tests/unit/test_slot_save.py:20-77]().
- **Legacy Format Support:** Ensures compatibility with older slot save formats by rewriting and restoring a legacy token list [tools/server/tests/unit/test_slot_save.py:79-130]().
- **Multimodal Slot Save/Restore:** Verifies that slots containing image data can also be saved and restored correctly [tools/server/tests/unit/test_slot_save.py:188-191]().

**Sources:** [tools/server/tests/unit/test_slot_save.py:1-191]()

### Chat Template Tests
The `test_template.py` suite verifies the correct application of chat templates, including reasoning modes, date insertion, and generation prompts.

**Key Components:**
- **Reasoning Mode:** Tests how different `reasoning` settings (`on`, `off`, `auto`) affect the generated prompt's ending for various chat templates [tools/server/tests/unit/test_template.py:26-58]().
- **Date Insertion:** Validates that chat templates correctly insert the current date into the prompt based on specified formats [tools/server/tests/unit/test_template.py:60-82]().
- **Generation Prompt:** Checks if the `add_generation_prompt` flag correctly appends the assistant's turn prompt to the generated output [tools/server/tests/unit/test_template.py:84-106]().

**Sources:** [tools/server/tests/unit/test_template.py:1-106]()

### Anthropic API Compatibility Tests
The `test_compat_anthropic.py` suite ensures that the KoboldCpp server's `/v1/messages` endpoint correctly emulates the Anthropic Messages API.

**Key Components:**
- **Basic Messages:** Verifies the structure and content of responses for basic text messages, including `type`, `role`, `content`, `stop_reason`, and `usage` fields [tools/server/tests/unit/test_compat_anthropic.py:42-73]().
- **System Prompts and Multipart Content:** Tests handling of system prompts and messages with multiple content blocks [tools/server/tests/unit/test_compat_anthropic.py:75-113]().
- **Streaming Messages:** Validates the streaming behavior, ensuring correct event types (`message_start`, `content_block_delta`, `message_stop`) and their content [tools/server/tests/unit/test_compat_anthropic.py:135-183]().
- **Vision Integration:** Includes tests for multimodal messages with image data, ensuring proper processing and response structure [tools/server/tests/unit/test_compat_anthropic.py:206-240]().

**Sources:** [tools/server/tests/unit/test_compat_anthropic.py:1-183]()

## Continuous Integration (CI)

KoboldCpp utilizes GitHub Actions for automated building and testing across Windows, Linux, and macOS.

```mermaid
graph TB
    subgraph "CI Pipelines"
        LINUX["kcpp-build-release-linux.yaml"]
        WIN["kcpp-build-release-win.yaml"]
        MAC["kcpp-build-release-macos.yaml"]
        ROCM["kcpp-build-release-linux-rocm.yaml"]
    end

    subgraph "Build Tasks"
        MAKE["make LLAMA_PORTABLE=1"]
        CMAKE["cmake -DLLAMA_CUBLAS=ON"]
        PYINST["PyInstaller Packaging"]
    end

    LINUX --> MAKE
    WIN --> CMAKE
    WIN --> PYINST
    MAC --> MAKE
    MAC --> PYINST
    ROCM --> MAKE
```

**Key CI Workflows:**
- **Linux:** Builds CUDA 12.1 and No-CUDA variants [ .github/workflows/kcpp-build-release-linux.yaml:11-14]().
- **Windows:** Builds with MSVC/CMake for CUDA and `win64devkit` (MinGW) for Vulkan/CPU [.github/workflows/kcpp-build-release-win.yaml:96-108]().
- **Legacy Support:** Specific workflows for "OldPC" (No-AVX2) and CUDA 11 compatibility [.github/workflows/kcpp-build-release-win-oldpc.yaml:93-108]().
- **macOS:** Builds with `LLAMA_METAL=1` and packages for ARM64 [.github/workflows/kcpp-build-release-macos.yaml:34-40]().

**Sources:** [.github/workflows/kcpp-build-release-linux.yaml:1-82](), [.github/workflows/kcpp-build-release-win.yaml:1-130](), [.github/workflows/kcpp-build-release-macos.yaml:1-59]()

## Performance Profiling and Benchmarking

For detailed guidance on performance metrics, benchmarking tools like `llama-bench`, and the `fit-params` utility, see [Performance Profiling and Benchmarking](#11.2).

### fit-params Utility
The `fit-params` tool is used to calculate optimal memory distribution across multiple GPUs and determine if a model will fit within available VRAM before execution.

### llama-bench
Native benchmarking tool included in the `tools` target. It measures prompt processing (PP) and token generation (TG) throughput.

**Sources:** [.github/workflows/kcpp-build-release-win.yaml:155-185](), [.github/workflows/kcpp-build-release-macos.yaml:42-46]()

## Testing Framework Details

For a deep dive into the `ServerProcess` test harness, integration tests, and executing the suite via `pytest`, see [Testing Framework](#11.1).

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-autoguess.yaml](.github/workflows/test-autoguess.yaml)
- [common/arg.h](common/arg.h)
- [common/download.cpp](common/download.cpp)
- [common/download.h](common/download.h)
- [common/preset.cpp](common/preset.cpp)
- [common/preset.h](common/preset.h)
- [kcpp_adapters/AutoGuess-NoThink.json](kcpp_adapters/AutoGuess-NoThink.json)
- [kcpp_adapters/AutoGuess.json](kcpp_adapters/AutoGuess.json)
- [kcpp_adapters/Gemma-4-26B-31B.json](kcpp_adapters/Gemma-4-26B-31B.json)
- [kcpp_adapters/Gemma-4-E2B-E4B.json](kcpp_adapters/Gemma-4-E2B-E4B.json)
- [kcpp_adapters/Muse-Glimmer.json](kcpp_adapters/Muse-Glimmer.json)
- [tests/test_autoguess.py](tests/test_autoguess.py)
- [tools/server/server-chat.cpp](tools/server/server-chat.cpp)
- [tools/server/server-chat.h](tools/server/server-chat.h)
- [tools/server/server-models.cpp](tools/server/server-models.cpp)
- [tools/server/server-models.h](tools/server/server-models.h)
- [tools/server/tests/conftest.py](tools/server/tests/conftest.py)
- [tools/server/tests/requirements.txt](tools/server/tests/requirements.txt)
- [tools/server/tests/tests.sh](tools/server/tests/tests.sh)
- [tools/server/tests/unit/test_compat_anthropic.py](tools/server/tests/unit/test_compat_anthropic.py)
- [tools/server/tests/unit/test_mcp_servers.py](tools/server/tests/unit/test_mcp_servers.py)
- [tools/server/tests/unit/test_router.py](tools/server/tests/unit/test_router.py)
- [tools/server/tests/unit/test_slot_save.py](tools/server/tests/unit/test_slot_save.py)
- [tools/server/tests/unit/test_template.py](tools/server/tests/unit/test_template.py)
- [tools/server/tests/unit/test_tool_call.py](tools/server/tests/unit/test_tool_call.py)
- [tools/server/tests/unit/test_vision_api.py](tools/server/tests/unit/test_vision_api.py)
- [tools/server/tests/utils.py](tools/server/tests/utils.py)

</details>



This document describes the testing infrastructure used in KoboldCpp, covering HTTP server API testing, multi-modal validation, and backend operation verification. The framework ensures correctness across API endpoints, routing logic, and model inference.

## Overview

KoboldCpp utilizes a Python-based test suite driven by `pytest` that orchestrates the C++ server as a subprocess. This allows for end-to-end integration testing of the inference pipeline, from HTTP request parsing to token generation.

1.  **Server Integration Tests**: Python scripts validating REST API endpoints (`/completion`, `/chat/completions`, `/embeddings`, etc.).
2.  **Multi-Modal Testing**: Specialized tests for vision models and image processing.
3.  **Router Mode Validation**: Tests for multi-model management and dynamic loading/unloading.
4.  **Backend Assertions**: C++ level `GGML_ASSERT` and `CUDA_CHECK` macros for runtime safety.

Sources: [tools/server/tests/utils.py:45-111](), [tools/server/tests/unit/test_router.py:1-12]()

## Test Infrastructure Architecture

The testing system bridges the gap between Python orchestration and the C++ inference core using the `ServerProcess` harness.

### Code-to-System Mapping: Test Infrastructure

```mermaid
graph TD
    subgraph "Python Test Space (pytest)"
        UT["utils.py: ServerProcess"]
        TP["utils.py: ServerPreset"]
        TC["test_completion.py"]
        TCC["test_chat_completion.py"]
        TR["test_router.py"]
        TV["test_vision_api.py"]
        TA["test_autoguess.py"]
        TT["test_tool_call.py"]
    end
    
    subgraph "C++ Server Space (llama-server)"
        MAIN["server.cpp: main()"]
        HTTP["server-http.h: server_http_context"]
        ROUTE["server-http.cpp: server_routes"]
        MODEL["server-models.cpp: server_models"]
        MONITOR["server-models.cpp: server_monitor"]
        CTX["server-context.h: server_context"]
        CHAT["server-chat.cpp: server_chat_convert_responses_to_chatcmpl"]
        SUBPROC["subproc.h: server_subproc"]
    end

    subgraph "Core Inference (llama.cpp)"
        LLAMA["llama.cpp: llama_decode()"]
        SAMPLER["llama-sampler.cpp: llama_sampler_sample()"]
        BACKEND["ggml-backend.h: ggml_backend_t"]
    end

    UT -- "spawns" --> MAIN
    UT -- "manages" --> SUBPROC
    TC & TCC & TR & TV & TA & TT -- "HTTP Request" --> HTTP
    HTTP -- "dispatches" --> ROUTE
    ROUTE -- "interacts" --> CTX
    ROUTE -- "manages (Router Mode)" --> MODEL
    MODEL -- "monitors" --> MONITOR
    MODEL -- "communicates with" --> SUBPROC
    CTX -- "executes" --> LLAMA
    LLAMA -- "samples" --> SAMPLER
    LLAMA -- "computes" --> BACKEND
    TCC -- "uses" --> CHAT
```

Sources: [tools/server/tests/utils.py:45-111](), [tools/server/server-models.cpp:61-70](), [tools/server/server-models.h:114-116](), [tools/server/server-chat.cpp:6-14](), [tools/server/server.cpp:73-170](), [src/llama.cpp:5-28]()

## Server API Testing (Python)

### ServerProcess Class
The `ServerProcess` class in `tools/server/tests/utils.py` is the primary harness for lifecycle management. It translates Python attributes into command-line arguments for the `llama-server` binary.

**Key Implementation Details**:
*   **Binary Detection**: It searches for the server binary based on the OS (e.g., `llama-server.exe` on Windows or `llama-server` on Linux) or an environment variable `LLAMA_SERVER_BIN_PATH` [tools/server/tests/utils.py:149-155]().
*   **Argument Mapping**: Attributes like `n_gpu_layer`, `n_ctx`, and `server_embeddings` are mapped to flags like `--n-gpu-layers`, `--ctx-size`, and `--embedding` [tools/server/tests/utils.py:191-198]().
*   **Request Execution**: Provides `make_request()` for standard JSON interactions and `make_stream_request()` for Server-Sent Events (SSE) validation [tools/server/tests/utils.py:220-250]().

Sources: [tools/server/tests/utils.py:45-103](), [tools/server/tests/utils.py:149-155](), [tools/server/tests/utils.py:191-198](), [tools/server/tests/utils.py:220-250]()

### ServerPreset Configurations
To ensure consistent testing, `ServerPreset` provides static methods to return `ServerProcess` instances pre-configured with specific models from HuggingFace.

| Preset Method | Model Repository | Use Case |
| :--- | :--- | :--- |
| `tinyllama2()` | `ggml-org/models` | Standard text completion and chat tests. |
| `tinygemma3()` | `ggml-org/tinygemma3-GGUF` | Vision and multi-modal API testing. |

Sources: [tools/server/tests/utils.py:45-103](), [tools/server/tests/unit/test_vision_api.py:37-41]()

## Key Unit Test Suites

### Chat Completion (`test_chat_completion.py`)
Validates the OpenAI-compatible `/v1/chat/completions` endpoint. It tests:
*   **Template Rendering**: Verifies that different `chat_template` settings (e.g., `llama3`, `chatml`) result in the correct raw prompt formatting [tools/server/tests/unit/test_template.py:106]().
*   **Token Usage**: Checks `prompt_tokens` and `completion_tokens` accuracy in the response `usage` block [tools/server/tests/unit/test_template.py:46-47]().
*   **Caching**: Validates `cached_tokens` reporting when identical prefixes are sent to the same slot [tools/server/tests/unit/test_template.py:54-73]().

Sources: [tools/server/tests/unit/test_template.py:46-47](), [tools/server/tests/unit/test_template.py:54-73](), [tools/server/tests/unit/test_template.py:106]()

### Vision API (`test_vision_api.py`)
Focuses on multi-modal capabilities using models like TinyGemma.
*   **Image Support**: Tests image input via URLs and Base64 encoded URIs [tools/server/tests/unit/test_vision_api.py:8-30]().
*   **Capability Detection**: Ensures the `/models` endpoint correctly reports `multimodal` in the capabilities list [tools/server/tests/unit/test_vision_api.py:43-61]().
*   **Stable Embeddings**: Verifies that multi-modal embeddings are stable and distinct from text-only embeddings for the same prompt [tools/server/tests/unit/test_vision_api.py:140-161]().

Sources: [tools/server/tests/unit/test_vision_api.py:8-30](), [tools/server/tests/unit/test_vision_api.py:43-61](), [tools/server/tests/unit/test_vision_api.py:140-161]()

### Router Mode (`test_router.py`)
Tests the `server-models.cpp` logic for managing multiple child processes.
*   **Dynamic Loading**: Validates `/models/load` and `/models/unload` endpoints [tools/server/tests/unit/test_router.py:98-119]().
*   **LRU Eviction**: Tests the Least Recently Used (LRU) eviction policy when `models_max` is set, ensuring older models are unloaded to make space for new ones [tools/server/tests/unit/test_router.py:121-149]().
*   **Request Queueing**: Verifies that requests for models that are loading or waiting for a slot are properly queued and processed once the model is ready [tools/server/tests/unit/test_router.py:194-204]().
*   **Child Process Monitoring**: The `server_monitor` struct in `server-models.cpp` is responsible for watching child processes, reading their output, and handling state changes, including graceful shutdowns and force-kills [tools/server/server-models.cpp:61-70](), [tools/server/server-models.cpp:151-181]().

Sources: [tools/server/tests/unit/test_router.py:98-119](), [tools/server/tests/unit/test_router.py:121-149](), [tools/server/tests/unit/test_router.py:194-204](), [tools/server/server-models.cpp:61-70](), [tools/server/server-models.cpp:151-181]()

### AutoGuess (`tests/test_autoguess.py`)
This test suite validates the automatic chat template guessing mechanism.
*   It iterates through `kcpp_adapters/AutoGuess.json` and other `kcpp_adapters/*.json` files [tests/test_autoguess.py:10-11]().
*   For each adapter, it attempts to load a model and then uses the `autoguess` feature to determine the correct chat template [tests/test_autoguess.py:20-22]().
*   The test asserts that the `autoguess` result matches the expected adapter name defined in the JSON configuration [tests/test_autoguess.py:23]().
*   The `AutoGuess.json` file contains a list of chat templates, each with a `search` array of strings that are used to identify the template, and an `adapter` object defining the system, user, and assistant prompts [kcpp_adapters/AutoGuess.json:1-12]().

Sources: [tests/test_autoguess.py:10-11](), [tests/test_autoguess.py:20-23](), [kcpp_adapters/AutoGuess.json:1-12]()

### Tool Call (`test_tool_call.py`)
This test suite verifies the functionality of tool calling within the chat completion API.
*   It tests the `/v1/chat/completions` endpoint with messages containing tool calls [tools/server/tests/unit/test_tool_call.py:30-31]().
*   It ensures that the server correctly processes tool call requests and returns appropriate responses, including `tool_calls` in the output [tools/server/tests/unit/test_tool_call.py:32-36]().
*   The tests cover various scenarios, such as single tool calls, multiple tool calls, and tool calls with different arguments.

Sources: [tools/server/tests/unit/test_tool_call.py:30-36]()

## Backend and Core Validation

While the Python suite tests the interface, the C++ core uses internal validation to ensure tensor integrity.

### Data Flow: Request to Inference

```mermaid
sequenceDiagram
    participant P as pytest (Python)
    participant S as server-http.cpp
    participant C as server-context.h
    participant L as llama.cpp
    participant G as ggml.c

    P->>S: POST /completion {prompt, n_predict}
    S->>C: queue_request()
    C->>L: llama_decode(batch)
    L->>G: ggml_graph_compute()
    Note over G: GGML_ASSERT(check_tensor_shapes)
    G-->>L: Tensors Computed
    L-->>C: Logits
    C-->>S: Generated Token
    S-->>P: HTTP 200 {content: "..."}
```

Sources: [tools/server/server.cpp:145-155](), [common/common.cpp:8-12](), [src/llama.cpp:5-28]()

### Assertion Mechanisms
*   **JSON Validation**: KoboldCpp redefines `JSON_ASSERT` to use `GGML_ASSERT` to ensure that any JSON parsing failures in the common library result in a controlled shutdown with a stack trace [common/common.cpp:8-10]().
*   **Hardware Checks**: The `cpu_get_num_math()` and `cpu_get_num_physical_cores()` functions are used during initialization to validate that the requested thread count is compatible with the host hardware [common/common.cpp:78-138](), [common/common.cpp:193-211]().

Sources: [common/common.cpp:8-10](), [common/common.cpp:78-138](), [common/common.cpp:193-211]()

## Test Execution via pytest

Tests are executed using standard `pytest` commands. The framework supports several markers and environment variables to control execution.

| Command | Description |
| :--- | :--- |
| `pytest unit/` | Runs all unit tests in the specified directory. |
| `pytest -m slow` | Runs tests marked as `@pytest.mark.slow` (e.g., large model downloads) [tools/server/tests/unit/test_completion.py:129-130](). |
| `DEBUG=1 pytest ...` | Enables verbose server logging during the test run [tools/server/tests/utils.py:116-117](). |
| `PORT=9000 pytest ...` | Overrides the default port for the test server [tools/server/tests/utils.py:118-119]().

Sources: [tools/server/tests/utils.py:113-121](), [tools/server/tests/unit/test_completion.py:129-134]()

## Performance and Logic Benchmarks

Beyond functional testing, KoboldCpp utilizes specific tools for performance validation:
*   **Seed Consistency**: Tests in `test_completion.py` verify that providing a fixed `seed` and `temperature: 0.0` results in identical output across multiple runs, ensuring the determinism of the sampling pipeline [tools/server/tests/unit/test_completion.py:152-168]().
*   **Memory Fitting**: The `llama_params_fit_impl` function provides a mechanism to simulate and validate whether a model will fit in available VRAM before actual allocation [src/llama.cpp:186-205]().

Sources: [tools/server/tests/unit/test_completion.py:152-168](), [src/llama.cpp:186-205]()

---

# Page: Performance Profiling and Benchmarking

# Performance Profiling and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/fit.cpp](common/fit.cpp)
- [common/fit.h](common/fit.h)
- [common/log.cpp](common/log.cpp)
- [common/log.h](common/log.h)
- [ggml/src/ggml-metal/ggml-metal-tuning.cpp](ggml/src/ggml-metal/ggml-metal-tuning.cpp)
- [ggml/src/ggml-metal/ggml-metal-tuning.h](ggml/src/ggml-metal/ggml-metal-tuning.h)
- [ggml/src/ggml-metal/kernels/fa.metal](ggml/src/ggml-metal/kernels/fa.metal)
- [src/llama-cparams.h](src/llama-cparams.h)
- [src/llama-ext.h](src/llama-ext.h)
- [tools/fit-params/fit-params.cpp](tools/fit-params/fit-params.cpp)
- [tools/tuning/README.md](tools/tuning/README.md)

</details>



## Purpose and Scope

This page documents the performance profiling and benchmarking infrastructure in KoboldCpp. It covers performance metrics tracked during inference, the `llama-bench` utility for standardized testing, the `fit-params` utility for memory optimization, and techniques for analyzing system throughput. For information about the testing framework and validation, see [Testing Framework](#11.1). For hardware-specific optimization details, see [Backend Selection and Configuration](#5.1).

## Performance Metrics and Timing Infrastructure

KoboldCpp tracks performance at multiple layers, from low-level GGML tensor operations to high-level Python orchestration.

### Core Timing Implementation

KoboldCpp uses platform-specific high-resolution timers to measure performance with microsecond precision. The `common_time_meas` struct provides an RAII wrapper for accumulating execution time.

```mermaid
graph TD
    subgraph "Timing Utilities [common/common.cpp]"
        CTM["struct common_time_meas"]
        CTM_START["t_start_us = ggml_time_us()"]
        CTM_END["t_acc += ggml_time_us() - t_start_us"]
    end

    subgraph "High-Resolution Timers [ggml.c]"
        G_US["ggml_time_us()"]
        G_MS["ggml_time_ms()"]
        WIN_QPC["QueryPerformanceCounter (Windows)"]
        POSIX_CLK["clock_gettime (POSIX)"]
    end

    subgraph "Metrics Tracking [src/llama.cpp]"
        L_EVAL["last_eval_time"]
        L_PROC["last_process_time"]
        L_TOK["last_token_count"]
    end

    CTM --> CTM_START
    CTM_START --> G_US
    CTM_END --> G_US
    G_US --> WIN_QPC
    G_US --> POSIX_CLK
    L_EVAL --> CTM
    L_PROC --> CTM
```

Sources: [common/common.cpp:66-72](), [common/common.h:32-39](), [src/llama.cpp:111-116]()

### Tracked Performance Data

| Metric | Code Entity | Description |
| :--- | :--- | :--- |
| **Evaluation Time** | `last_eval_time` | Time spent in autoregressive token generation. |
| **Processing Time** | `last_process_time` | Time spent processing the initial prompt (prefill). |
| **Token Count** | `last_token_count` | Total number of tokens generated in the last sequence. |
| **Input Count** | `last_input_count` | Number of prompt tokens processed. |
| **Draft Success** | `last_draft_success` | Number of accepted tokens in speculative decoding. |

Sources: [common/common.h:75-102](), [src/llama-cparams.h:10-67]()

## Benchmarking with llama-bench

The `llama-bench` tool is the primary utility for standardized performance measurement. It tests various configurations (batch sizes, prompt lengths) to determine optimal throughput.

### Benchmarking Flow

```mermaid
sequenceDiagram
    participant B as llama-bench
    participant M as llama_model
    participant C as llama_context
    participant G as GGML Backend

    B->>M: llama_model_load_from_file()
    B->>C: llama_init_from_model()
    Note over B,C: Setup Benchmarking Params (n_batch, n_ubatch)
    
    loop For each Test Case
        B->>C: llama_decode(prompt_batch)
        Note right of C: Measure Prompt Processing (t/s)
        B->>C: llama_decode(token_batch)
        Note right of C: Measure Generation (t/s)
    end
    
    B->>B: Aggregate Results
    B-->>User: Performance Report
```

Sources: [common/common.h:75-102](), [src/llama-cparams.h:10-67]()

## Memory Optimization: fit-params Utility

The `fit-params` utility (accessible via `--fit-params` or `LLAMA_EXAMPLE_FIT_PARAMS`) is a specialized tool designed to automatically calculate the maximum possible context size and layer offloading for a given hardware configuration.

### Implementation: common_params_fit_impl

The core logic resides in `common_params_fit_impl` [common/fit.cpp:179-183](), which iteratively simulates model loading to find the "best fit" for available VRAM.

1.  **Memory Enumeration**: It queries the backend for total and free memory using `ggml_backend_dev_memory`. This is done within `common_get_device_memory_data_impl` [common/fit.cpp:101-110]().
2.  **Memory Breakdown**: It uses `llama_get_memory_breakdown` [common/fit.cpp:75]() to categorize memory into `model`, `context`, and `compute` buffers for each device.
3.  **Iterative Fitting**: It adjusts `n_gpu_layers` and `n_ctx` until the estimated memory usage fits within the device margins. The `common_params_fit_status` enum [common/fit.h:8-12]() indicates the success or failure of this process.

```mermaid
graph TD
    subgraph "fit-params Logic [tools/fit-params/fit-params.cpp]"
        FIT_START["llama_fit_params(argc, argv)"]
        PARSE_ARGS["common_params_parse()"]
        CALL_FIT["common_fit_params()"]
        PRINT_PARAMS["printf(\"-c %u -ngl %i ...\")"]
        PRINT_MEM["common_fit_print()"]
    end

    subgraph "Core Fitting Logic [common/fit.cpp]"
        COMMON_FIT_PARAMS["common_fit_params()"]
        GET_DEV_MEM["common_get_device_memory_data_impl()"]
        LOAD_MODEL_NO_ALLOC["llama_model_load_from_file(no_alloc=true)"]
        GET_MEM_BREAKDOWN["llama_get_memory_breakdown()"]
        ITERATIVE_ADJUSTMENT["Adjust n_gpu_layers / n_ctx"]
        CHECK_FIT["Fits in VRAM?"]
    end

    subgraph "Backend Interface [ggml-backend.h]"
        DEV_MEM["ggml_backend_dev_memory()"]
        BUFT_ALLOC["ggml_backend_buft_alloc_buffer()"]
    end

    FIT_START --> PARSE_ARGS
    PARSE_ARGS --> CALL_FIT
    CALL_FIT --> COMMON_FIT_PARAMS
    COMMON_FIT_PARAMS --> GET_DEV_MEM
    GET_DEV_MEM --> LOAD_MODEL_NO_ALLOC
    LOAD_MODEL_NO_ALLOC --> GET_MEM_BREAKDOWN
    GET_MEM_BREAKDOWN --> DEV_MEM
    COMMON_FIT_PARAMS --> ITERATIVE_ADJUSTMENT
    ITERATIVE_ADJUSTMENT --> CHECK_FIT
    CHECK_FIT -- No --> ITERATIVE_ADJUSTMENT
    CHECK_FIT -- Yes --> PRINT_PARAMS
    CHECK_FIT -- Yes --> PRINT_MEM
```

Sources: [common/fit.cpp:30-177](), [common/fit.h:29-67](), [src/llama-ext.h:67-81](), [tools/fit-params/fit-params.cpp:18-75]()

## Metal Backend Tuning

The Metal backend includes specific tuning mechanisms to optimize performance on Apple Silicon GPUs, particularly for Flash Attention operations.

### Flash Attention Vector Tuning

The `ggml-metal-tuning` utility and associated code [ggml/src/ggml-metal/ggml-metal-tuning.cpp:1-161]() provide a mechanism to tune Flash Attention (FA) vector configurations (`Q`, `NE`) based on GPU family, data type, head sizes (`dk`, `dv`), KV depth (`ne11`), and batch width (`ne01`).

*   **`fa_vec_tuned_table`**: A static table [ggml/src/ggml-metal/ggml-metal-tuning.cpp:76-161]() containing pre-tuned configurations for various Apple GPU families (e.g., Apple7 for M1/M1_ULTRA).
*   **`fa_vec_pick`**: This function [ggml/src/ggml-metal/ggml-metal-tuning.h:73]() looks up the optimal `fa_vec_cfg_t` based on runtime parameters.
*   **`fa_vec_baseline_cfg`**: Provides default configurations if no specific tuned entry is found [ggml/src/ggml-metal/ggml-metal-tuning.cpp:64-66]().
*   **`fa_vec_ne11_bucket` / `fa_vec_ne01_bucket`**: These functions [ggml/src/ggml-metal/ggml-metal-tuning.cpp:9-25]() categorize KV depth and query rows into buckets for table lookup.
*   **`kernel_flash_attn_ext_kv_f16`**: Metal kernel for dequantizing KV cache tensors to F16 before Flash Attention [ggml/src/ggml-metal/kernels/fa.metal:11-41]().
*   **`kernel_flash_attn_ext_pad`**: Metal kernel for padding KV tensors for Flash Attention [ggml/src/ggml-metal/kernels/fa.metal:56-119]().
*   **`kernel_flash_attn_ext_blk`**: Metal kernel for scanning mask blocks in Flash Attention [ggml/src/ggml-metal/kernels/fa.metal:128-166]().

The tuning process involves sweeping a grid of configurations on target hardware and recording performance, as detailed in `tools/tuning/README.md` [tools/tuning/README.md:1-66](). This helps in generating the `fa_vec_tuned_table`.

```mermaid
graph TD
    subgraph "Metal Flash Attention Tuning"
        A[GPU Family, Dtype, dk, dv, ne11, ne01] --> B{fa_vec_pick()}
        B --> C{Lookup in fa_vec_tuned_table}
        C -- Found --> D[Return Tuned fa_vec_cfg_t]
        C -- Not Found --> E{fa_vec_baseline_cfg()}
        E --> D
        D --> F[Apply Q, NE to Metal Kernels]
    end

    subgraph "Metal Kernels [ggml/src/ggml-metal/kernels/fa.metal]"
        K1["kernel_flash_attn_ext_kv_f16"]
        K2["kernel_flash_attn_ext_pad"]
        K3["kernel_flash_attn_ext_blk"]
    end

    F --> K1
    F --> K2
    F --> K3
```

Sources: [ggml/src/ggml-metal/ggml-metal-tuning.cpp:1-161](), [ggml/src/ggml-metal/ggml-metal-tuning.h:1-75](), [ggml/src/ggml-metal/kernels/fa.metal:1-166](), [tools/tuning/README.md:1-66]()

## Optimization Techniques

### CPU Topology Optimization

KoboldCpp optimizes CPU performance by detecting physical vs. logical cores to avoid the performance penalty of hyperthreading in linear algebra tasks.

*   **`cpu_get_num_math()`**: Returns the number of cores useful for math operations. On x86_64 Linux, it attempts to exclude efficiency cores and hyperthreads. [common/common.cpp:193-211]()
*   **`cpu_get_num_physical_cores()`**: Uses `sysctl` (macOS), `/sys/devices` (Linux), or `GetLogicalProcessorInformationEx` (Windows) to identify physical hardware boundaries. [common/common.cpp:78-138]()

### Threading and Priority

The system allows setting process priority to ensure consistent inference times under system load.

*   **`set_process_priority()`**: Maps `ggml_sched_priority` to OS-specific priority classes (e.g., `HIGH_PRIORITY_CLASS` on Windows). [common/common.cpp:217-230]()
*   **Polling**: The `cpu_params` struct includes a `poll` field (0-100) to control busy-waiting vs. thread yielding. [common/common.h:59-66]()

### Memory Allocation Profiling

The CUDA backend uses specialized memory pools to minimize allocation overhead:
*   **`ggml_cuda_pool_vmm`**: Uses Virtual Memory Management for dynamic resizing.
*   **`ggml_cuda_pool_leg`**: A legacy fixed-size pool for older hardware.

Sources: [src/llama-cparams.h:53-54](), [common/common.cpp:217-230]()

## Performance Analysis via API

Developers can monitor performance in real-time using the server's metrics endpoints or the Python `ServerProcess` harness used in testing.

### Server Monitoring
The server exposes metrics through the `/metrics` endpoint, which provides data on:
*   Queue length and processing latency. [tools/server/server.cpp:174-175]()
*   Active slots and KV cache utilization. [tools/server/server.cpp:161-162]()

### Automated Benchmarking (Python)
The `ServerProcess` class in the test suite allows for automated performance regression testing by wrapping the `llama-server` execution and capturing output logs.

```python
# Example of performance capture in tests
server = ServerProcess()
server.n_batch = 512
server.start()
res = server.make_request("POST", "/completion", data={"prompt": "..."})
# usage details contain timing metrics
print(res.body["usage"]) 
```

Sources: [tools/server/tests/utils.py:45-111](), [tools/server/tests/unit/test_chat_completion.py:10-32]()

---

# Page: CLI Tools and Examples

# 11.3 CLI Tools and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/http.h](common/http.h)
- [examples/embedding/embedding.cpp](examples/embedding/embedding.cpp)
- [tools/cli/cli-client.cpp](tools/cli/cli-client.cpp)
- [tools/cli/cli-client.h](tools/cli/cli-client.h)
- [tools/cli/cli-context.cpp](tools/cli/cli-context.cpp)
- [tools/cli/cli-context.h](tools/cli/cli-context.h)
- [tools/cli/cli-server.h](tools/cli/cli-server.h)
- [tools/cli/cli-ui.h](tools/cli/cli-ui.h)
- [tools/completion/completion.cpp](tools/completion/completion.cpp)
- [tools/server/server-cors-proxy.h](tools/server/server-cors-proxy.h)

</details>



This section documents the standalone command-line interface (CLI) tools provided in the KoboldCpp project, as well as example scripts located in the `examples/` directory. These tools demonstrate and facilitate various functionalities such as text completions, embeddings computation, model quantization, server hosting, multi-modal processing, and benchmarking. Each tool is implemented as a self-contained executable program in C++ with a focus on simplicity and interoperability with the core KoboldCpp engine.

---

## 11.3.1 Overview of CLI Tools

The CLI tools are developed mainly in the `tools/` directory, each specializing in a specific task. They generally follow a similar pattern:

- Parse command-line arguments using the shared `common_params` structure.
- Initialize the backend and runtime environment.
- Load the requested model or connect to a running server.
- Perform the requested operation (e.g., generate completions, compute embeddings).
- Output results to stdout or a specified file.

These tools enable controlled experiments, integration testing, and quick interactive usage without the overhead or complexity of the full server or GUI interfaces.

---

## 11.3.2 `completion` Tool

The `completion` tool is implemented in `tools/completion/completion.cpp`. It performs autoregressive text generation or chat-style conversation with a loaded LLM model.

### Key features and workflow:

- **Initialization**: Sets locale, parses CLI parameters via `common_params_parse()`, and initializes the llama backend and NUMA configuration (`llama_backend_init()`, `llama_numa_init()`) [tools/completion/completion.cpp:87-130]().
- **Model loading**: Loads the model and applies optional LoRA adapters with `common_init_from_params()` [tools/completion/completion.cpp:143-148]().
- **Interactive chat**: Supports conversation mode toggling depending on chat templates availability.
- **Signal handling**: Implements `SIGINT` handler that can toggle an interactive mode flag or terminate gracefully [tools/completion/completion.cpp:63-81]().

### Main components:

- **Global pointers**: `g_ctx` (llama context), `g_smpl` (sampler), `g_params` (parameters).
- **Chat templates**: Initialized for conversation management.
- **Completion loop**: Generates tokens incrementally, emitting results in real-time to console.

This tool is widely used to test model inference and generate completions interactively via the command line.

---

## 11.3.3 `embedding` Tool

Implemented in `examples/embedding/embedding.cpp`, this tool extracts vector embeddings from the loaded model for given input texts.

### Implementation details:

- **Batch processing**: Tokens are added to a `llama_batch` for efficient inference.
- **Embedding extraction**: Depending on the model's pooling type, embeddings are fetched either per token or pooled per sequence using `llama_get_embeddings_ith()` or `llama_get_embeddings_seq()` [examples/embedding/embedding.cpp:37-72]().
- **Output**: Embeddings are normalized and printed line-by-line in a pipe-friendly format.
- **Prompt splitting**: Input prompt is split into lines (sequences) before tokenization and batch processing.

This tool demonstrates how to use the llama API for batched embeddings computation, useful for semantic search or feature extraction applications.

---

## 11.3.4 `cli` Tool and Interactive Client

The `cli` tool (`tools/cli/cli-context.cpp` and related headers) provides an interactive client environment with features:

- Integration with an internal or externally spawned `llama-server` instance.
- Connecting to a running KoboldCpp server via HTTP REST API.
- Command input with auto-completion for commands (`/audio`, `/image`, `/clear`, etc.) [tools/cli/cli-ui.h:13-128]().
- Staging and transmitting multimodal content (image, audio, video files).
- Managing conversation states, system prompts, and output file writing.

### Architecture

- Uses classes `cli_context`, `cli_server`, and `cli_client` to manage local server spawn, client connection, and interaction [tools/cli/cli-context.h:21-76]().

- The `cli_context` initializes the UI, starts the server or connects to existing server, and maintains state such as model properties and output files. It supports graceful termination and error display [tools/cli/cli-context.cpp:20-213]().

- `cli_client` implements OpenAI-compatible HTTP requests, including SSE streaming for completions [tools/cli/cli-client.cpp:1-130]().

- `cli_server` manages background spinning up of the HTTP server on a free port [tools/cli/cli-server.h:11-89]().

### Data Flow in `cli` tool

```mermaid
flowchart TD
    UI["User CLI Input"] -->|Prompt| CLI_CTX["cli_context (tools/cli/cli-context.cpp)"]
    CLI_CTX -->|Spawn or connect| CLI_SRVR["cli_server (tools/cli/cli-server.h)"]
    CLI_CTX -->|HTTP Requests| CLI_CLNT["cli_client (tools/cli/cli-client.cpp)"]
    CLI_CLNT -->|Sends requests| HTTP_SERVER["llama-server HTTP API"]
    HTTP_SERVER -->|Responses| CLI_CLNT
    CLI_CLNT -->|Stream completions| CLI_CTX
    CLI_CTX -->|Display & save| UI
```

This infrastructure abstracts local and remote model interaction for flexible CLI usage.

---

## 11.3.5 `gguf-split` Tool

Splits large GGUF model files into smaller chunks for easier handling or distribution. Implemented as a standalone executable (source code not shown here).

---

## 11.3.6 `quantize` Tool

Facilitates conversion of floating-point models into quantized formats to reduce memory usage and increase performance.

- Supports different quantization types such as Q4_0, Q5_0, IQ, etc.
- Uses `ggml-quants.c` quantization methods under the hood.
- Supports specifying tuning parameters and preserving model accuracy during conversion.

---

## 11.3.7 `perplexity` Tool

Calculates the perplexity metric on input datasets to measure model predictive performance.

---

## 11.3.8 `batched-bench` Tool

Benchmarks the model's performance under batched generation loads, testing throughput and latency.

---

## 11.3.9 `rpc-server` Tool

Runs a remote procedure call (RPC) server compatible with KoboldCpp's distributed backend infrastructure. Enables serving models over network with optimized backend scheduling.

---

## 11.3.10 `mtmd-cli` Tool

A command-line interface to the multi-modal model daemon (`mtmd`), supporting multi-modal media inputs such as images, audio, and video.

---

## 11.3.11 `examples/` Directory Scripts

The `examples/` directory contains illustrative example scripts showing practical use cases and integrations:

- **embedding/**: Computes embeddings from provided input texts using batch processing and normalization [examples/embedding/embedding.cpp:1-189]().

- Other example scripts (not detailed here) provide demos for API usage, scripted completion, chat interactions, and multi-modal requests.

These examples serve as practical references and starting points for developers extending or integrating KoboldCpp models in their own applications.

---

## Mermaid Diagram: Mapping CLI Tool System Names to Code Entities

```mermaid
flowchart LR
    subgraph ToolsFolder["tools/ directory"]
        CompletionCpp["completion.cpp"] -->|Defines| CompletionMain["int llama_completion(argc, argv)"]
        CliContextCpp["cli-context.cpp"] -->|Defines| CliContextClass["cli_context"]
        CliClientCpp["cli-client.cpp"] -->|Implements| CliClientStruct["cli_client"]
        CliServerH["cli-server.h"] -->|Defines| CliServerStruct["cli_server"]
        EmbeddingCpp["examples/embedding/embedding.cpp"] -->|Implements| EmbeddingMain["int main(argc, argv)"]
    end
    subgraph ToolNames["CLI Tools"]
        CompletionTool["completion"]
        CLIInteractive["cli"]
        EmbeddingTool["embedding"]
    end
    CompletionTool --> CompletionCpp
    CLIInteractive --> CliContextCpp
    CLIInteractive --> CliClientCpp
    CLIInteractive --> CliServerH
    EmbeddingTool --> EmbeddingCpp
```

---

## Data Flow Diagram: Interactive CLI Tool (`cli`) High-Level Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI_Context as cli_context
    participant CLI_Server as cli_server
    participant CLI_Client as cli_client
    participant Server_API as llama-server

    User->>CLI_Context: Start CLI, provides input
    CLI_Context->>CLI_Server: Spawn llama-server (if local)
    CLI_Context->>CLI_Client: Setup connection to server
    CLI_Client->>Server_API: HTTP POST /v1/chat/completions
    Server_API-->>CLI_Client: stream completion tokens (SSE)
    CLI_Client-->>CLI_Context: Stream tokens
    CLI_Context-->>User: Output completions
    User->>CLI_Context: Sends commands or next prompts
    CLI_Context->>CLI_Client: Sends next requests
```

---

## Summary Table of CLI Tools and Examples

| Tool Name     | Location                      | Purpose                                            | Key Classes/Functions               |
|---------------|-------------------------------|----------------------------------------------------|-----------------------------------|
| `completion`  | `tools/completion/completion.cpp` | Text generation and chat completion                | `llama_completion()`              |
| `embedding`   | `examples/embedding/embedding.cpp` | Compute batch embeddings from input texts          | `main()`, `batch_decode()`        |
| `cli`         | `tools/cli/cli-context.cpp` and headers | Interactive CLI client & local server management    | `cli_context`, `cli_client`, `cli_server` |
| `gguf-split`  | `tools/gguf-split.cpp` (not shown)      | Split large GGUF model files                        | -                                 |
| `quantize`    | `tools/quantize.cpp` (not shown)         | Quantize models into reduced precision             | -                                 |
| `perplexity`  | `tools/perplexity.cpp` (not shown)       | Calculate model perplexity on datasets              | -                                 |
| `batched-bench` | `tools/batched-bench.cpp` (not shown)  | Measure batched generation performance             | -                                 |
| `rpc-server`  | `tools/rpc-server.cpp` (not shown)       | Serves model inference as RPC over network          | -                                 |
| `mtmd-cli`    | `tools/mtmd-cli.cpp` (not shown)         | Multi-modal daemon CLI interface                    | -                                 |
| Various example scripts | `examples/` directory            | Illustration and usage of core API features         | -                                 |

---

## Conclusion

The CLI tools and examples provide essential utilities and demonstrations to interact with KoboldCpp models efficiently and flexibly on the command line. By leveraging shared backend APIs and automation of routine setup tasks, they serve as both operational tools and a developer reference for embedding KoboldCpp capabilities into larger systems or workflows.

---

### Sources

- `tools/completion/completion.cpp:1-206`  
- `examples/embedding/embedding.cpp:1-189`  
- `tools/cli/cli-context.cpp:1-213`  
- `tools/cli/cli-context.h:1-76`  
- `tools/cli/cli-ui.h:1-128`  
- `tools/cli/cli-client.cpp:1-131`  
- `tools/cli/cli-client.h:1-34`  
- `tools/cli/cli-server.h:1-90`

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml.c](ggml/src/ggml.c)

</details>



This section covers advanced features and optimization techniques in KoboldCpp designed for power users, developers, and those seeking to maximize performance or customize behavior. These topics dive into the internal mechanics of the `llama.cpp` core and the KoboldCpp orchestration layer.

The advanced topics include:
- **Graph Optimization and Reuse** ([Graph Optimization and Reuse](#12.1)) — Computation graph caching and topology matching for improved performance.
- **Custom Sampling Pipelines** ([Custom Sampling Pipelines](#12.2)) — Building and configuring custom token sampling chains including DRY, XTC, and Mirostat.
- **Flash Attention Implementation** ([Flash Attention Implementation](#12.3)) — High-performance attention kernels across CUDA, Vulkan, and Metal backends.
- **Quantized Matrix Multiplication (MMQ)** ([Quantized Matrix Multiplication (MMQ)](#12.4)) — Specialized kernels for quantization-aware matrix math on various hardware.

For information about basic model loading, see [Quick Start Guide](#1.2). For hardware acceleration configuration, see [Hardware Acceleration](#5).

## Inference Graph and Memory Management

KoboldCpp leverages a sophisticated computation graph system where operations are organized into a `ggml_cgraph` [ggml/include/ggml.h:61](). The system optimizes execution by reusing graph structures and input tensors when possible.

### Graph Reuse Optimization

To minimize the overhead of rebuilding computation graphs for every request, KoboldCpp implements logic to determine if an existing graph can be reused. This is handled by the `ggml_graph_plan` function [ggml/include/ggml-cpu.h:66-69]() which prepares a `ggml_cplan` [ggml/include/ggml-cpu.h:12-25]() for computation. The `ggml_graph_next_uid` function [ggml/src/ggml.c:61-74]() generates unique IDs for graph nodes, aiding in tracking and reuse.

**Diagram: Graph Component Architecture**

```mermaid
graph TD
    subgraph "Graph Control"
        CTX["ggml_context"]
        CGRAPH["ggml_cgraph"]
        CPLAN["ggml_cplan"]
    end

    subgraph "Graph Operations"
        OP_DUP["GGML_OP_DUP"]
        OP_ADD["GGML_OP_ADD"]
        OP_MUL_MAT["GGML_OP_MUL_MAT"]
    end

    subgraph "Optimization Logic"
        GRAPH_PLAN["ggml_graph_plan()"]
        GRAPH_COMPUTE["ggml_graph_compute()"]
        CAN_INPLACE["ggml_op_can_inplace()"]
    end

    CTX --> CGRAPH
    CGRAPH --> GRAPH_PLAN
    GRAPH_PLAN --> CPLAN
    CPLAN --> GRAPH_COMPUTE
    CGRAPH --> OP_DUP
    CGRAPH --> OP_ADD
    CGRAPH --> OP_MUL_MAT
    OP_DUP --> CAN_INPLACE
    OP_ADD --> CAN_INPLACE
```
Sources: [ggml/include/ggml.h:61-62](), [ggml/include/ggml-cpu.h:12-25](), [ggml/include/ggml-cpu.h:66-70](), [ggml/src/ggml-alloc.c:22-51]()

For details on how the scheduler optimizes these graphs, see [Graph Optimization and Reuse](#12.1).

### KV Cache Architecture

The KV (Key-Value) cache is central to efficient inference. KoboldCpp supports multiple implementation variants, managed by the `ggml_alloc` system [ggml/src/ggml-alloc.c:1-4](). The allocator can handle dynamic tensor allocation and manage free blocks within memory chunks [ggml/src/ggml-alloc.c:110-119]().

Sources: [ggml/src/ggml-alloc.c:1-4](), [ggml/src/ggml-alloc.c:110-119]()

## Advanced Sampling Control

KoboldCpp provides a highly configurable sampling system that transforms raw logits into a probability distribution. The sampling pipeline is defined in `llama_context` and can include a chain of specialized samplers.

### Sampler Chain and Order

The sampling order is critical for output quality. Users can configure the `sampler_order` to determine when filters like `Top-K`, `Min-P`, or `XTC` are applied. The system uses `llama_sampler_chain` to manage these sequences.

**Diagram: Logit to Token Pipeline**

```mermaid
graph LR
    subgraph "Raw Output"
        LOGITS["Logits Tensor"]
    end

    subgraph "Sampler Chain"
        TEMP["Temperature"]
        TOPK["Top-K"]
        MINP["Min-P"]
        XTC["XTC Sampler"]
        DRY["DRY Sampler"]
    end

    subgraph "Constraints"
        GBNF["GBNF Grammar"]
    end

    LOGITS --> TEMP
    TEMP --> TOPK
    TOPK --> MINP
    MINP --> XTC
    XTC --> DRY
    DRY --> GBNF
    GBNF --> TOKEN["Selected Token ID"]
```

For a deep dive into configuring these algorithms, see [Custom Sampling Pipelines](#12.2).

## Hardware Optimization Kernels

To achieve maximum performance on modern GPUs, KoboldCpp utilizes specialized kernels for attention and matrix multiplication.

### Flash Attention

Flash Attention significantly reduces memory bandwidth requirements during the self-attention phase. The `ggml_compute_forward_flash_attn_ext` function [ggml/src/ggml-cpu/ops.h:89]() is responsible for computing this operation.

For algorithm details and backend-specific implementation, see [Flash Attention Implementation](#12.3).

### Quantized Matrix Multiplication (MMQ)

MMQ kernels allow for direct multiplication of quantized tensors (e.g., `Q4_K` or `Q8_0`) without full dequantization to 16-bit floats. This is essential for maintaining high throughput on memory-constrained devices. The `ggml_type_traits_cpu` structure [ggml/include/ggml-cpu.h:117-122]() defines traits for different data types, including `vec_dot` functions for vectorized dot products, which are crucial for MMQ. The `ggml_vec_dot_q1_0_q8_0` function [ggml/src/ggml-cpu/ggml-cpu.c:231]() is an example of a quantized dot product implementation.

For details on tile-based computation and tensor core usage, see [Quantized Matrix Multiplication (MMQ)](#12.4).

Sources: [ggml/src/ggml-cpu/ops.h:89](), [ggml/include/ggml-cpu.h:117-122](), [ggml/src/ggml-cpu/ggml-cpu.c:231]()

---

# Page: Graph Optimization and Reuse

# Graph Optimization and Reuse

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-alloc.h](ggml/include/ggml-alloc.h)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)
- [tools/rpc/rpc-server.cpp](tools/rpc/rpc-server.cpp)

</details>



## Purpose and Scope

This page describes how KoboldCpp constructs, optimizes, caches, and reuses GGML computation graphs to achieve efficient inference performance. Computation graphs are the core data structures that represent neural network operations as directed acyclic graphs (DAGs) of tensor operations. Proper graph optimization and reuse significantly reduces both computational overhead and memory allocation costs across repeated inference calls.

KoboldCpp leverages the underlying `ggml` and `llama.cpp` graph building logic, extending it with specific logic for multi-modal adapters and backend scheduling.

**Sources:** [src/llama-graph.cpp:1-13](), [ggml/include/ggml.h:11-30]()

---

## Computation Graph Fundamentals

### What is a Computation Graph

In the GGML ecosystem, a `ggml_cgraph` represents the complete sequence of tensor operations required to perform model inference. Each node in the graph represents:

- **Tensor operations** (`ggml_op`): Matrix multiplication (`GGML_OP_MUL_MAT`), activation functions (`GGML_OP_SILU`), or normalization (`GGML_OP_RMS_NORM`).
- **Data dependencies**: Defined by the `src` pointers within each `ggml_tensor` [ggml/include/ggml.h:112-122]().
- **Memory allocation**: Managed via `ggml_context` and backend-specific buffers.
- **Metadata**: Stored in `op_params` to configure specific operation behaviors [ggml/src/ggml-impl.h:147-152]().

### Graph Reuse Logic (`can_reuse`)

To avoid the overhead of full graph reconstruction and memory re-reservation, KoboldCpp implements `can_reuse()` logic across various graph input classes. This checks if the current batch parameters (like token count or sequence length) match the existing graph topology.

| Class | Reuse Check Logic | Source |
|-------|-------------------|--------|
| `llm_graph_input_embd` | Matches `n_tokens` for tokens/embeddings | [src/llama-graph.cpp:85-92]() |
| `llm_graph_input_embd_h` | Matches `n_tokens` for tokens/embeddings and hidden states | [src/llama-graph.cpp:117-125]() |
| `llm_graph_input_pos` | Matches `n_tokens * n_pos_per_embd` | [src/llama-graph.cpp:149-155]() |
| `llm_graph_input_out_ids` | Matches `n_outputs` | [src/llama-graph.h:217-220]() |
| `can_reuse_kq_mask` | Matches `n_kv`, `n_tokens`, and `n_stream` | [src/llama-graph.cpp:39-56]() |

**Sources:** [src/llama-graph.h:82-104](), [src/llama-graph.cpp:39-56]()

---

## Graph Construction Pipeline

### Natural Language to Code Entity Mapping: Construction

This diagram bridges the conceptual "Inference Request" to the specific C++ entities that build the graph.

```mermaid
graph TD
    UserReq["Inference Request"] --> LlamaDecode["llama_decode()"]
    LlamaDecode --> ProcessBatch["llama_context::process_ubatch()"]
    
    subgraph "Graph Building Entities"
        ProcessBatch --> GraphBuilder["llm_build_graph()"]
        GraphBuilder --> GraphCtx["llm_graph_context"]
        GraphCtx --> KV_Cache["llama_kv_cache"]
    end
    
    subgraph "GGML Graph Space"
        GraphCtx --> CGraph["struct ggml_cgraph"]
        CGraph --> Tensors["struct ggml_tensor"]
    end
    
    KV_Cache -- "provides" --> K_Cache["cache_k_l[i]"]
    KV_Cache -- "provides" --> V_Cache["cache_v_l[i]"]
```

**Sources:** [src/llama-context.cpp:27-127](), [src/llama-kv-cache.cpp:209-213](), [src/llama-graph.h:30-36]()

### Context Initialization

When a `llama_context` is constructed, it initializes several graph-related components, including the batch allocator (`llama_batch_allocr`) and backend samplers, to ensure they are part of the sampling graph before reservation passes [src/llama-context.cpp:88-93](). The `llama_context` also determines the graph type (`LLM_GRAPH_TYPE_DEFAULT`, `LLM_GRAPH_TYPE_DECODER_MTP`, etc.) based on `llama_context_params` [src/llama-context.cpp:31-37]().

**Sources:** [src/llama-context.cpp:27-127](), [src/llama-context.cpp:31-37]()

---

## Graph Optimization Techniques

### Operator Fusion and Views

GGML optimizes graphs by using "views" instead of copies where possible. Operations like `GGML_OP_VIEW`, `GGML_OP_RESHAPE`, and `GGML_OP_PERMUTE` are considered "empty" operations because they do not involve data movement, only metadata changes [ggml/src/ggml-impl.h:90-101]().

KoboldCpp also defines several `llm_fused_op` types, such as `LLM_FUSED_OP_FLASH_ATTN` and `LLM_FUSED_OP_GDN_AR`, which represent optimized, combined operations that can be handled more efficiently by backends [src/llama-context.cpp:45-85]().

**Sources:** [ggml/src/ggml-impl.h:90-101](), [src/llama-context.cpp:45-85]()

### KV Cache Optimization

The KV cache implementation supports unified or per-sequence caching. Optimization is achieved by:
1. **Transposed V-cache**: Storing the V-cache in a transposed format to optimize memory access patterns during attention [src/llama-kv-cache.cpp:93-94]().
2. **Stream Mapping**: Mapping sequence IDs to specific streams to minimize fragmentation [src/llama-kv-cache.cpp:143-152]().
3. **Layer Filtering**: Only constructing graph nodes for layers that actually have KV tensors [src/llama-kv-cache.cpp:161-170]().
4. **Shared Caches**: Allowing multiple caches to share the same underlying K/V tensors, which is useful for draft models or other scenarios where KV state can be reused [src/llama-kv-cache.cpp:89-98](), [src/llama-kv-cache.cpp:176-191]().

**Sources:** [src/llama-kv-cache.cpp:79-110](), [src/llama-kv-cache.h:162-170]()

---

## Backend Scheduler Optimization

The `ggml_backend_sched` (Backend Scheduler) is responsible for distributing the computation graph across available hardware (CPU, CUDA, Vulkan, etc.).

### Execution Flow

```mermaid
graph TD
    Sched["ggml_backend_sched_t"]
    Graph["ggml_cgraph"]
    
    Sched -- "1. Plan" --> Plan["ggml_backend_graph_plan_create()"]
    Plan -- "2. Assign" --> Nodes["Graph Nodes"]
    
    subgraph "Backend Execution"
        Nodes -- "CPU" --> CPU_Exec["ggml_backend_graph_compute()"]
        Nodes -- "CUDA/Vulkan/Metal/HIP" --> GPU_Exec["ggml_backend_graph_compute()"]
        Nodes -- "RPC" --> RPC_Exec["ggml_backend_rpc_graph_compute()"]
    end
    
    CPU_Exec -- "Uses" --> ThreadPool["ggml_threadpool_t"]
```

**Sources:** [ggml/include/ggml-backend.h:100-105](), [ggml/src/ggml-rpc/ggml-rpc.cpp:75-76]()

### Backend Scheduler Reservation

The `llama_context::sched_reserve()` function is called to reserve a new backend scheduler when certain parameters change, such as LoRA adapters, samplers, or attention types. This ensures the scheduler is reconfigured to optimize for the new graph topology and operations [src/llama-context.h:51-57]().

**Sources:** [src/llama-context.h:51-57]()

### RPC Backend

The `ggml-rpc` backend allows computation graphs to be executed on remote devices. This involves serializing `ggml_tensor` structures into `rpc_tensor` and sending commands like `RPC_CMD_GRAPH_COMPUTE` over a network socket. This enables distributed inference and multi-GPU setups across different machines [ggml/src/ggml-rpc/ggml-rpc.cpp:38-58](), [ggml/src/ggml-rpc/ggml-rpc.cpp:75-76]().

**Sources:** [ggml/src/ggml-rpc/ggml-rpc.cpp:38-58](), [ggml/src/ggml-rpc/ggml-rpc.cpp:75-76](), [ggml/include/ggml-rpc.h:20-21]()

### Meta Backend

The `ggml_backend_meta` is a composite backend that combines multiple "simple" backends (e.g., multiple GPUs) to act as a single logical device. It handles splitting tensors and operations across these underlying devices, enabling multi-GPU inference. The `ggml_backend_meta_device_context` manages the list of simple devices and their properties [ggml/src/ggml-backend-meta.cpp:53-83]().

**Sources:** [ggml/src/ggml-backend-meta.cpp:53-83]()

---

## Graph Memory Management

### Memory Breakdown

KoboldCpp tracks memory usage across three main categories for every backend buffer type:

| Category | Description | Entity |
|----------|-------------|--------|
| **Model** | Static weights and architecture tensors | `llama_memory_breakdown_data::model` |
| **Context** | KV cache and sequence-specific state | `llama_memory_breakdown_data::context` |
| **Compute** | Temporary scratch buffers used during graph execution | `llama_memory_breakdown_data::compute` |

**Sources:** [src/llama-context.h:26-34](), [src/llama-context.cpp:175]()

### Memory Update and Optimization
The `memory_update(bool optimize)` function in `llama_context` allows the system to shrink or grow buffers based on the current graph requirements, ensuring that memory is not wasted on unused context slots [src/llama-context.h:70-71]().

**Sources:** [src/llama-context.h:70-71]()

---

## Technical Implementation Summary

### Key Functions and Classes

| Entity | Role | Source |
|--------|------|--------|
| `ggml_cgraph` | The core DAG structure containing all operations. | [ggml/include/ggml.h:61]() |
| `llm_graph_input_i` | Interface for tensors that change every batch (tokens, positions). | [src/llama-graph.h:101-123]() |
| `llama_kv_cache` | Manages the memory and graph nodes for the Key-Value cache. | [src/llama-kv-cache.h:20-30]() |
| `ggml_backend_graph_plan_t` | Represents an optimized execution plan for a `ggml_cgraph` on a specific backend. | [ggml/include/ggml-backend.h:28]() |
| `ggml_backend_sched_t` | The backend scheduler, responsible for managing graph execution across devices. | [ggml/include/ggml-backend.h:27]() |
| `ggml_backend_buffer_type_t` | Abstract type representing a backend's buffer capabilities. | [ggml/include/ggml-backend.h:24]() |
| `ggml_backend_buffer_t` | An allocated buffer on a specific backend device. | [ggml/include/ggml-backend.h:25]()
| `ggml_backend_dev_t` | Represents a backend device (e.g., CPU, CUDA GPU). | [ggml/include/ggml-backend.h:30]()

**Sources:** [src/llama-graph.cpp:1-13](), [ggml/src/ggml.c:60-68](), [src/llama-context.cpp:27-127](), [ggml/include/ggml-backend.h:24-30]()

---

# Page: Custom Sampling Pipelines

# Custom Sampling Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/sampling.cpp](common/sampling.cpp)
- [common/sampling.h](common/sampling.h)
- [src/llama-grammar.cpp](src/llama-grammar.cpp)
- [src/llama-grammar.h](src/llama-grammar.h)
- [src/llama-sampler.cpp](src/llama-sampler.cpp)
- [src/llama-sampler.h](src/llama-sampler.h)

</details>



This page provides a technical guide to creating custom sampling configurations, sampler chaining, and model-specific sampling strategies within KoboldCpp. The sampling system is responsible for transforming raw model logits into a final token selection through a series of probabilistic filters and transformations.

## Overview

In KoboldCpp, the sampling pipeline is orchestrated by the `gpttype_adapter.cpp` which interfaces with the core `llama.cpp` sampling API. The pipeline is highly configurable, allowing for specific sampler ordering, grammar constraints, and advanced algorithms like DRY (Don't Repeat Yourself) and XTC.

**Sources:** [gpttype_adapter.cpp:1-20](), [expose.h:8-19]()

## Sampling Pipeline Architecture

The sampling flow moves from raw logits produced by the inference engine, through a chain of samplers, and finally to a token selection.

```mermaid
graph TD
    subgraph "Inference Engine"
        LOGITS["Raw Logits<br/>(from llama_get_logits)"]
    end

    subgraph "gpttype_adapter Sampling Logic"
        INPUTS["generation_inputs struct"]
        S_ORDER["sampler_order array<br/>(KCPP_SAMPLER_MAX)"]
        
        subgraph "Sampler Chain (llama_sampler)"
            P_PEN["Repetition Penalties"]
            DRY_S["DRY Sampler"]
            TOP_K["Top-K"]
            TOP_P["Top-P / Min-P"]
            XTC_S["XTC Sampler"]
            TEMP["Temperature / DynaTemp"]
            MIRO["Mirostat (v1/v2)"]
        end
        
        GRAMMAR["GBNF Grammar Constraint<br/>(llama_grammar)"]
    end

    subgraph "Output Generation"
        TOKEN["Selected llama_token"]
    end

    LOGITS --> INPUTS
    INPUTS --> S_ORDER
    S_ORDER --> P_PEN
    P_PEN --> DRY_S
    DRY_S --> TOP_K
    TOP_K --> TOP_P
    TOP_P --> XTC_S
    XTC_S --> TEMP
    TEMP --> MIRO
    MIRO --> GRAMMAR
    GRAMMAR --> TOKEN

    Sources: [gpttype_adapter.cpp:106-160](), [expose.h:89-147](), [common/sampling.h:10-34]()
```

**Sources:** [gpttype_adapter.cpp:106-160](), [expose.h:89-147](), [common/sampling.h:10-34]()

## Data Structures and Sampler Order

The `generation_inputs` structure defined in `expose.h` passes sampling parameters from the Python orchestration layer to the C++ core.

### Sampler Enumeration
The available samplers are defined in the `samplers` enum:
| Sampler Constant | Index | Description |
|------------------|-------|-------------|
| `KCPP_SAMPLER_TOP_K` | 0 | Filters all but the top K tokens. |
| `KCPP_SAMPLER_TOP_A` | 1 | Top-A sampling. |
| `KCPP_SAMPLER_TOP_P` | 2 | Nucleus sampling. |
| `KCPP_SAMPLER_TFS` | 3 | Tail Free Sampling. |
| `KCPP_SAMPLER_TYP` | 4 | Typical Sampling. |
| `KCPP_SAMPLER_TEMP` | 5 | Temperature scaling. |
| `KCPP_SAMPLER_REP_PEN` | 6 | Repetition penalty. |

**Sources:** [expose.h:9-19]()

### The `generation_inputs` Struct
Key fields for custom pipelines include:
* `sampler_order`: An array of `samplers` determining the execution sequence [expose.h:119]().
* `sampler_len`: The number of active samplers in the order array [expose.h:120]().
* `grammar`: A string containing GBNF rules [expose.h:126]().
* `dry_multiplier` / `dry_base`: Parameters for the DRY sampler [expose.h:134-135]().
* `xtc_threshold` / `xtc_probability`: Parameters for XTC sampling [expose.h:117-118]().

**Sources:** [expose.h:89-147]()

## Specialized Samplers

### DRY (Don't Repeat Yourself)
The DRY sampler prevents the model from falling into repetitive loops by penalizing tokens that have appeared in similar contexts recently.
* **Logic:** It scans the `last_n_tokens` and applies an exponential penalty based on the length of the matching sequence [common/sampling.cpp:175-182]().
* **Implementation:** Managed in `gpttype_adapter.cpp` using `dry_sequence_breakers` to reset the penalty state [gpttype_adapter.cpp:142-144]().

**Sources:** [common/sampling.cpp:175-182](), [gpttype_adapter.cpp:142-144]()

### XTC (Exclude Top Choices)
XTC is a sampling technique that occasionally removes the most likely tokens to encourage creativity.
* **Threshold:** If the top token's probability exceeds `xtc_threshold`, it is potentially masked [expose.h:117]().
* **Probability:** The chance that the masking occurs [expose.h:118]().

**Sources:** [expose.h:117-118]()

### Mirostat
Mirostat (v1 and v2) aims to keep the perplexity of the generated text at a constant level (`mirostat_tau`) by actively adjusting the internal sampling parameters [common/sampling.cpp:175-182]().

**Sources:** [common/sampling.cpp:175-182]()

## Grammar Constraints

KoboldCpp supports GBNF (GGML BNF) to force the model to output text following a specific schema (e.g., JSON, code, or specific dialogue formats).

```mermaid
graph LR
    subgraph "Python (koboldcpp.py)"
        PY_G["Grammar String"]
    end

    subgraph "Adapter (gpttype_adapter.cpp)"
        G_PARSE["llama_sampler_init_llg()"]
        G_OBJ["llama_sampler* (grmr)"]
    end

    subgraph "Core (src/llama-grammar.cpp)"
        G_APPLY["llama_grammar_apply_impl()"]
    end

    PY_G -- "generation_inputs.grammar" --> G_PARSE
    G_PARSE --> G_OBJ
    G_OBJ -- "common_sampler_sample" --> G_APPLY

    Sources: [gpttype_adapter.cpp:79-82](), [expose.h:126-127](), [src/llama-grammar.h:1-20](), [common/sampling.h:118-119]()
```

The grammar is parsed into a `llama_sampler` object (specifically, a grammar sampler) and applied at the end of the sampling chain to mask tokens that violate the rules. The `llama_sampler_init_llg` function is responsible for initializing the grammar sampler [common/sampling.h:118-119](). The `llama_grammar_apply_impl` function in `src/llama-grammar.cpp` is where the grammar rules are actually applied to filter the token candidates [src/llama-grammar.h:181-183]().

**Sources:** [gpttype_adapter.cpp:79-82](), [expose.h:126-127](), [common/sampling.h:118-119](), [src/llama-grammar.h:181-183]()

## Implementation Flow: `common_sampler`

The `common_sampler` struct in `common/sampling.cpp` acts as the high-level container for the `llama_sampler` chain.

1.  **Initialization:** `common_sampler_init` creates a `llama_sampler_chain` and populates it based on `common_params_sampling`. It also initializes grammar (`grmr`) and reasoning budget (`rbudget`) samplers if configured [common/sampling.cpp:187-210]().
2.  **Logit Preparation:** `set_logits` populates the `cur_p` (`llama_token_data_array`) with raw values from the context, either from `llama_get_sampled_probs_ith`, `llama_get_sampled_logits_ith`, or `llama_get_logits_ith` [common/sampling.cpp:128-160]().
3.  **Execution:** `common_sampler_sample` is the core function that applies the configured sampler chain. It first calls `set_logits` to prepare the token data. Then, it applies the `chain` sampler (which includes all configured samplers like Top-K, Top-P, Temperature, etc.), followed by the grammar sampler (`grmr`) if present. If a token is sampled that violates the grammar, it falls back to a slower path where grammar constraints are applied to the full vocabulary before resampling [common/sampling.h:68]().

**Sources:** [common/sampling.cpp:109-167](), [common/sampling.cpp:187-210](), [common/sampling.h:35-68]()

## Custom Sampler Chaining Logic

The order of samplers is critical because filtering samplers (like Top-K) reduce the token pool before probabilistic samplers (like Temperature) scale the remaining values.

| Order Scenario | Effect |
|----------------|--------|
| **Top-K before Temp** | Sharpens the distribution among only the top K tokens. |
| **Temp before Top-K** | The temperature affects the entire vocabulary before Top-K truncates the tail. |
| **Penalties first** | Ensures repetitive tokens are suppressed before any probability-based selection occurs. |

In `koboldcpp.py`, the `sampler_order_max` constant limits the complexity of these chains [koboldcpp.py:46](). The `common_sampler_init` function constructs the `llama_sampler_chain` by adding individual samplers in a specific order based on the `common_params_sampling` configuration [common/sampling.cpp:201-210]().

**Sources:** [koboldcpp.py:46](), [expose.h:119-120](), [common/sampling.cpp:201-210]()

---

# Page: Flash Attention Implementation

# Flash Attention Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/fattn-common.cuh](ggml/src/ggml-cuda/fattn-common.cuh)
- [ggml/src/ggml-cuda/fattn-mma-f16.cuh](ggml/src/ggml-cuda/fattn-mma-f16.cuh)
- [ggml/src/ggml-cuda/fattn-tile.cu](ggml/src/ggml-cuda/fattn-tile.cu)
- [ggml/src/ggml-cuda/fattn-tile.cuh](ggml/src/ggml-cuda/fattn-tile.cuh)
- [ggml/src/ggml-cuda/fattn-vec.cuh](ggml/src/ggml-cuda/fattn-vec.cuh)
- [ggml/src/ggml-cuda/fattn.cu](ggml/src/ggml-cuda/fattn.cu)
- [ggml/src/ggml-cuda/template-instances/generate_cu_files.py](ggml/src/ggml-cuda/template-instances/generate_cu_files.py)
- [ggml/src/ggml-cuda/topk-moe.cu](ggml/src/ggml-cuda/topk-moe.cu)
- [ggml/src/ggml-cuda/topk-moe.cuh](ggml/src/ggml-cuda/topk-moe.cuh)
- [ggml/src/ggml-vulkan/ggml-vulkan.cpp](ggml/src/ggml-vulkan/ggml-vulkan.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl](ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl](ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp](ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp](ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp)

</details>



This page describes the Flash Attention algorithm implementation in KoboldCpp, including variants optimized for different hardware backends (Vulkan, CUDA, Metal) and specific GPU features (cooperative matrices, tensor cores). Flash Attention is a memory-efficient attention mechanism that reduces HBM (high-bandwidth memory) accesses by computing attention scores in a tiled manner.

For general context and memory management, see [Context and Memory Management](#4). For backend selection and configuration, see [Backend Selection and Configuration](#5.1).

## Overview

Flash Attention optimizes the standard attention mechanism by:
1. **Tiling**: Breaking Q, K, V matrices into blocks that fit in fast SHMEM/cache.
2. **Online softmax**: Computing softmax incrementally without materializing the full attention matrix.
3. **Recomputation**: Trading off computation for memory bandwidth by recomputing during the backward pass (primarily relevant for training, but the forward pass tiling logic is central to inference performance).

The implementation supports several execution paths across backends:
- **Scalar path**: Traditional GPU implementation using shared memory for tiling.
- **MMA/WMMA (CUDA/HIP)**: Uses Matrix Multiply-Accumulate (MMA) or Warp-MMV (WMMA) primitives for Tensor Core acceleration. [ggml/src/ggml-cuda/fattn.cu:1-30]()
- **CoopMat1 (Vulkan)**: Uses cooperative matrix extensions (`GL_KHR_cooperative_matrix`) for hardware-accelerated matrix operations. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1-20]()
- **CoopMat2 (Vulkan)**: Advanced cooperative matrix path using NVIDIA's `GL_NV_cooperative_matrix2` extension for explicit layout control. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:1-30]()

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:1-254](), [ggml/src/ggml-cuda/fattn.cu:9-50]()

## Algorithm Architecture

```mermaid
graph TB
    subgraph "Flash Attention Pipeline"
        Input["Input Tensors<br/>Q[N,HSK], K[KV,HSK], V[KV,HSV]"]
        
        subgraph "Tiling Strategy"
            QTiles["Q Tiles<br/>Br × HSK blocks"]
            KTiles["K Tiles<br/>Bc × HSK blocks"]
            VTiles["V Tiles<br/>Bc × HSV blocks"]
        end
        
        subgraph "Compute Loop"
            LoadQ["Load Q tile to SHMEM<br/>(Qf shared buffer)"]
            OuterLoop["Outer Loop<br/>i = 0..N/Br"]
            InnerLoop["Inner Loop<br/>j = 0..KV/Bc"]
            LoadKV["Load K,V tiles<br/>(kvsh staging)"]
            MatMul1["S = Q @ K^T<br/>(attention scores)"]
            Softmax["Online Softmax<br/>m_new = max(m_old, row_max(S))<br/>l_new = l_old*exp(m_old-m_new) + sum(exp(S-m_new))"]
            MatMul2["O += exp(S-m) @ V<br/>(weighted values)"]
            Rescale["Rescale O<br/>O = O / l_new"]
        end
        
        Output["Output Tensor<br/>O[N,HSV]"]
    end
    
    Input --> QTiles
    Input --> KTiles
    Input --> VTiles
    
    QTiles --> LoadQ
    LoadQ --> OuterLoop
    OuterLoop --> InnerLoop
    InnerLoop --> LoadKV
    KTiles --> LoadKV
    VTiles --> LoadKV
    LoadKV --> MatMul1
    MatMul1 --> Softmax
    Softmax --> MatMul2
    MatMul2 --> Rescale
    Rescale --> InnerLoop
    InnerLoop --> Output
```

**Diagram: Flash Attention Tiled Computation Flow**

The algorithm processes attention in blocks to minimize memory traffic. Key invariants are maintained:
- `m_i`: Running maximum of attention scores.
- `l_i`: Running sum of exponentials (normalization factor).
- `O_i`: Accumulated output, rescaled after each block.

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:90-200](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:1-254]()

## Implementation Variants

### Scalar Path (Vulkan `flash_attn.comp`)

The baseline implementation uses traditional GPU programming with shared memory.

**Key Parameters:**
- `Br`: Block size for Q rows (typically 16-64). [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:5]()
- `Bc`: Block size for K/V columns (typically 16-64). [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:6]()
- `D_split`: Parallelization across head dimension. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:9]()
- `row_split`: Parallelization across rows within a block. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:10]()

**Memory Layout:**

```mermaid
graph LR
    subgraph "Shared Memory Buffers"
        Qf["Qf[Br × qf_stride]<br/>Q tile in SHMEM"]
        kvsh["kvsh[Bc × kvsh_stride]<br/>K or V staging"]
        masksh["masksh[Bc × masksh_stride]<br/>Attention mask"]
        tmpsh["tmpsh[tmpsh_size]<br/>Reduction scratch"]
    end
    
    subgraph "Register Buffers"
        Of["Of[rows_per_thread][HSV_per_thread/4]<br/>Output accumulator"]
        Mf["Mf[rows_per_thread]<br/>Running max"]
        Lf["Lf[rows_per_thread]<br/>Running sum"]
    end
    
    Qf -.->|"Load once per outer loop"| Of
    kvsh -.->|"Stage K,V tiles"| Of
    tmpsh -.->|"Reduce max/sum"| Mf
    tmpsh -.->|"Reduce max/sum"| Lf
```

**Diagram: Flash Attention Scalar Path Memory Organization**

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:44-73](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:147-162]()

### CUDA MMA Path (`fattn-mma-f16.cuh`)

Uses hardware Tensor Cores via `mma.cuh` primitives. This path is highly specialized for NVIDIA architectures (Turing, Ampere, Ada, Blackwell).

**Configuration Strategy:**
The kernel uses a `fattn_mma_config` struct to tune parameters based on the GPU architecture and head dimensions (DKQ, DV). [ggml/src/ggml-cuda/fattn-mma-f16.cuh:10-24]()

| Parameter | Description |
|-----------|-------------|
| `nbatch_fa` | KV rows per softmax rescaling. |
| `nstages_target` | Pipeline stages (1 for sync, 2 for async/preload). |
| `Q_in_reg` | Whether Q values stay in registers. |

Sources: [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-80]()

### Metal Backend (`ggml-metal.metal`)

Metal implements flash attention through specialized kernels and function constants for compile-time optimization.

**Kernel Constants:**
- `FC_FLASH_ATTN_EXT`: Base Flash Attention extension. [ggml/src/ggml-metal/ggml-metal-impl.h:77]()
- `FC_FLASH_ATTN_EXT_VEC`: Vectorized variant for performance. [ggml/src/ggml-metal/ggml-metal-impl.h:78]()
- `OP_FLASH_ATTN_EXT_NQPSG`: Number of Q elements per SIMD group (default 8). [ggml/src/ggml-metal/ggml-metal-impl.h:93]()

**Data Flow:**
Metal uses `ggml_metal_kargs_flash_attn_ext` to pass tensor metadata and strides to the shaders. [ggml/src/ggml-metal/ggml-metal-impl.h:305-340]()

Sources: [ggml/src/ggml-metal/ggml-metal-impl.h:75-98](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:175-200]()

## Grouped Query Attention (GQA) Support

GQA is optimized in the Flash Attention kernels by allowing multiple Q heads to share a single K/V head block, reducing memory loads.

In CUDA, the `gqa_ratio` (Q heads / K heads) determines the kernel dispatch strategy. If `use_gqa_opt` is true, the kernel switches to an optimized `ncols` variant (1, 2, 4, or 8) to process multiple query heads in parallel against the same K/V data. [ggml/src/ggml-cuda/fattn.cu:63-111]()

In Vulkan, the `gqa_ratio` is passed as a push constant `p.gqa_ratio` to the shader. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:72]() The `init_indices` function then uses this ratio to calculate the correct `q_stride` and `gqa_iq1` for indexing Q tensors. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:159-177]()

Sources: [ggml/src/ggml-cuda/fattn.cu:50-111](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:72, 159-177]()

## Split-K Optimization

For very large sequence lengths, the sequence dimension (K) is split across multiple workgroups (Split-K).

1. **Partial Accumulation**: Each workgroup computes partial attention results for its slice of the K/V cache.
2. **Reduction**: A separate reduction kernel (e.g., `flash_attn_split_k_reduce.comp` in Vulkan) combines these partial results. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp:1-50]()

In Vulkan, this is managed via the `p.k_split` parameter in the push constants. [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:95-101]() The `split_k_index` and `p.k_num` (total number of splits) are used in `init_indices` to determine the `start_j` and `end_j` for the inner loop, defining the K/V cache segment processed by each workgroup. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:158-182]()

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp:1-50](), [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:95-101](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:158-182]()

## Quantization Support

Flash Attention kernels can directly consume quantized K/V tensors (e.g., Q4_0, Q8_0) by dequantizing on-the-fly in shared memory or registers.

**CUDA Vector Dot Products:**
Specialized `vec_dot_fattn_vec_KQ_<type>` functions handle different quantization formats:
- `vec_dot_fattn_vec_KQ_q4_0`: [ggml/src/ggml-cuda/fattn-common.cuh:149-169]()
- `vec_dot_fattn_vec_KQ_bf16`: [ggml/src/ggml-cuda/fattn-common.cuh:117-146]()
- `vec_dot_fattn_vec_KQ_f16`: [ggml/src/ggml-cuda/fattn-common.cuh:87-115]()

**Vulkan Shader Generation:**
The `vulkan-shaders-gen.cpp` utility generates shader variants for all supported quantization types (f32, f16, q4_0, q8_0, etc.) by setting preprocessor defines during compilation. [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:63-92]() The `FaTypeK` and `FaTypeV` constants in `flash_attn_base.glsl` specify the quantization type of the K and V tensors, respectively. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:17-18]() The `flash_attn_dequant.glsl` and `dequant_funcs_cm2.glsl` files contain the actual dequantization logic used by the shaders. [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl](), [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl]()

Sources: [ggml/src/ggml-cuda/fattn-common.cuh:87-169](), [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:63-92](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:17-18](), [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl](), [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl]()

## Summary of Backend Features

| Feature | CUDA | Vulkan | Metal |
|---------|------|--------|-------|
| **Tensor Cores** | MMA/WMMA | CoopMat1/2 | MPS/Tensor |
| **Split-K** | Supported | Supported | Supported |
| **GQA Opt** | `ncols` switch | Multi-head load | SIMD-group opt |
| **Quantized KV** | Direct Kernels | Generated Shaders | Metal Kernels |

Sources: [ggml/src/ggml-cuda/fattn.cu:1-150](), [ggml/src/ggml-vulkan/ggml-vulkan.cpp:7000-7500](), [ggml/src/ggml-metal/ggml-metal-impl.h:75-100]()

---

# Page: Quantized Matrix Multiplication (MMQ)

# Quantized Matrix Multiplication (MMQ)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/convert.cu](ggml/src/ggml-cuda/convert.cu)
- [ggml/src/ggml-cuda/convert.cuh](ggml/src/ggml-cuda/convert.cuh)
- [ggml/src/ggml-cuda/dequantize.cuh](ggml/src/ggml-cuda/dequantize.cuh)
- [ggml/src/ggml-cuda/getrows.cu](ggml/src/ggml-cuda/getrows.cu)
- [ggml/src/ggml-cuda/mmf.cu](ggml/src/ggml-cuda/mmf.cu)
- [ggml/src/ggml-cuda/mmf.cuh](ggml/src/ggml-cuda/mmf.cuh)
- [ggml/src/ggml-cuda/mmid.cu](ggml/src/ggml-cuda/mmid.cu)
- [ggml/src/ggml-cuda/mmid.cuh](ggml/src/ggml-cuda/mmid.cuh)
- [ggml/src/ggml-cuda/mmq-config-ampere.cuh](ggml/src/ggml-cuda/mmq-config-ampere.cuh)
- [ggml/src/ggml-cuda/mmq-config-blackwell.cuh](ggml/src/ggml-cuda/mmq-config-blackwell.cuh)
- [ggml/src/ggml-cuda/mmq-config-cdna.cuh](ggml/src/ggml-cuda/mmq-config-cdna.cuh)
- [ggml/src/ggml-cuda/mmq-config-pascal-dp4a.cuh](ggml/src/ggml-cuda/mmq-config-pascal-dp4a.cuh)
- [ggml/src/ggml-cuda/mmq-config-pascal-older.cuh](ggml/src/ggml-cuda/mmq-config-pascal-older.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna2.cuh](ggml/src/ggml-cuda/mmq-config-rdna2.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna3-5.cuh](ggml/src/ggml-cuda/mmq-config-rdna3-5.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna3.cuh](ggml/src/ggml-cuda/mmq-config-rdna3.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna4.cuh](ggml/src/ggml-cuda/mmq-config-rdna4.cuh)
- [ggml/src/ggml-cuda/mmq-load-tiles.cuh](ggml/src/ggml-cuda/mmq-load-tiles.cuh)
- [ggml/src/ggml-cuda/mmq-vec-dot.cuh](ggml/src/ggml-cuda/mmq-vec-dot.cuh)
- [ggml/src/ggml-cuda/mmvf.cu](ggml/src/ggml-cuda/mmvf.cu)
- [ggml/src/ggml-cuda/mmvf.cuh](ggml/src/ggml-cuda/mmvf.cuh)
- [ggml/src/ggml-cuda/mmvq.cu](ggml/src/ggml-cuda/mmvq.cu)
- [ggml/src/ggml-cuda/mmvq.cuh](ggml/src/ggml-cuda/mmvq.cuh)
- [ggml/src/ggml-cuda/template-instances/mmq-instance-q1_0.cu](ggml/src/ggml-cuda/template-instances/mmq-instance-q1_0.cu)
- [ggml/src/ggml-cuda/unary.cu](ggml/src/ggml-cuda/unary.cu)
- [ggml/src/ggml-cuda/unary.cuh](ggml/src/ggml-cuda/unary.cuh)
- [ggml/src/ggml-cuda/vecdotq.cuh](ggml/src/ggml-cuda/vecdotq.cuh)
- [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl](ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/types.glsl)

</details>



Quantized Matrix Multiplication (MMQ) is a specialized kernel implementation for performing matrix multiplication between quantized weight matrices (stored in formats like `Q4_0`, `Q4_K`, `Q5_K`, etc.) and activation matrices. MMQ provides an alternative to cuBLAS or standard vendor-provided GEMM libraries, specifically optimized for the unique data layouts and memory access patterns of quantized GGUF models across CUDA, Vulkan, and CPU backends.

For vector-quantized matrix multiplication used in small batch scenarios, see [Quantized Matrix-Vector Multiplication (MMVQ)](#12.4.1).

## Overview

MMQ kernels operate on two input matrices:
- **Matrix X**: Quantized weight matrix in formats like `Q4_0`, `Q4_K`, `Q5_K`, `Q6_K`, `IQ2_XXS`, `IQ3_XXS`, `IQ4_NL`, etc.
- **Matrix Y**: Activation matrix (typically `F32` or `F16`), often quantized on-the-fly to `Q8_1` or `FP4` format and stored in a specialized shared memory layout for the duration of the kernel.

The output is a floating-point matrix computed as `X @ Y = dst`.

Sources: [ggml/src/ggml-cuda/mmq.cu:1-70]()

## MMQ Data Flow and Kernel Selection

```mermaid
graph TB
    subgraph "Input"
        X["Matrix X (Weights)<br/>GGML_TYPE_Q4_0, Q4_K, etc."]
        Y["Matrix Y (Activations)<br/>F32 or F16"]
    end
    
    subgraph "Preprocessing (Backend Specific)"
        QuantY["quantize_mmq_q8_1_cuda()<br/>or quantize_mmq_mxfp4_cuda()<br/>Convert Y to Q8_1/FP4"]
        YQ8["Y in Q8_1/FP4<br/>block_q8_1_mmq or block_fp4_mmq<br/>Specialized Layout"]
    end
    
    subgraph "Kernel Selection"
        CheckArch["Architecture & Capabilities?<br/>Turing/Ampere MMA, AMD MFMA/WMMA,<br/>Vulkan CoopMat"]
        CheckBatch["Batch Size / Stride?"]
        
        UseMMA["MMA/MFMA/WMMA Kernels<br/>mul_mat_q_mma<T>()<br/>vulkan-shaders/mul_mmq.comp"]
        UseDP4A["DP4A/Integer Dot Kernels<br/>mul_mat_q_dp4a<T>()"]
        Fallback["Fallback to MMVQ/GEMM"]
    end
    
    subgraph "MMQ Execution"
        LoadX["load_tiles_mmq_t<br/>Load X tiles to shared memory"]
        VecDot["vec_dot_mmq_t<br/>Compute partial sums"]
        WriteBack["mmq_write_back_t<br/>Write results to dst"]
    end
    
    subgraph "Output"
        DST["Matrix dst<br/>(Float Result)"]
    end
    
    Y --> QuantY
    QuantY --> YQ8
    
    X --> CheckBatch
    YQ8 --> CheckBatch
    
    CheckBatch -->|"Small batch"| Fallback
    CheckBatch -->|"Large batch"| CheckArch
    
    CheckArch -->|"Tensor Core / MFMA / WMMA"| UseMMA
    CheckArch -->|"Pascal / Older"| UseDP4A
    
    UseMMA --> LoadX
    UseDP4A --> LoadX
    
    LoadX --> VecDot
    VecDot --> WriteBack
    WriteBack --> DST
```
The `ggml_cuda_mul_mat_vec_q` function is a key entry point for quantized matrix-vector multiplication, which is a component of MMQ. It uses `vec_dot_q_cuda_t` to select the appropriate vector dot product function based on the quantization type of the input tensor [ggml/src/ggml-cuda/mmvq.cu:38-67](). The `get_vdr_mmvq` function determines the vector dot ratio (VDR) for different quantization types, which influences how many contiguous integers each thread processes [ggml/src/ggml-cuda/mmvq.cu:69-94]().

Sources: [ggml/src/ggml-cuda/mmvq.cu:38-94](), [ggml/src/ggml-cuda/mmq.cu:6-69]()

## Block Q8_1 MMQ Memory Layout

In the CUDA backend, the Y matrix is quantized on-the-fly to a specialized `block_q8_1_mmq` format optimized for shared memory access. This format groups 128 values per block (4×32) and pads each block with 16 bytes to avoid bank conflicts while storing scales and partial sums.

```mermaid
graph TB
    subgraph "block_q8_1_mmq Structure"
        direction LR
        
        subgraph "Union (16 bytes)"
            D4["d4[4]<br/>4x float32 scales<br/>(1 per 32 values)"]
            DS4["ds4[4]<br/>4x half2<br/>(scale + partial sum)"]
            D2S6["d2s6[8]<br/>2x scales + 6x sums<br/>(half precision)"]
        end
        
        QS["qs[4xQK8_1]<br/>128 int8_t values<br/>(4 blocks of 32)"]
    end
    
    subgraph "Layout Selection"
        Q40["Q4_0, Q4_1, Q5_1<br/>→ DS4 layout"]
        Q50["Q5_0, Q8_0, MXFP4<br/>→ D4 layout"]
        Q2K["Q2_K<br/>→ D2S6 layout"]
    end
    
    Union -.->|"Selected by mmq_get_q8_1_ds_layout()"| Q40
    Union -.-> Q50
    Union -.-> Q2K
```

The layout selection is determined by `mmq_get_q8_1_ds_layout()` based on the quantization type of matrix X:

| Layout | Size | Usage | Types |
|--------|------|-------|-------|
| `MMQ_Q8_1_DS_LAYOUT_D4` | 4x float32 | 1 scale per 32 values | `Q5_0`, `Q8_0`, `MXFP4`, `Q3_K`, `Q6_K`, `IQ2_XXS`, `IQ3_XXS`, `IQ4_NL`, `IQ4_XS` |
| `MMQ_Q8_1_DS_LAYOUT_DS4` | 4x half2 | 1 scale + 1 sum per 32 values | `Q4_0`, `Q4_1`, `Q5_1`, `Q4_K`, `Q5_K`, `IQ1_S` |
| `MMQ_Q8_1_DS_LAYOUT_D2S6` | 2x half + 6x half | 1 scale per 64 values + 1 sum per 16 values | `Q2_K` |

Sources: [ggml/src/ggml-cuda/mmq.cu:1-70]()

## Tile-Based Computation and Architecture Tuning

MMQ uses a hierarchical tiling strategy to maximize shared memory utilization. Tile sizes are determined by GPU architecture through `get_mmq_x_max_host()` and `get_mmq_y_host()`. The `mmvq_parameter_table_id` enum and `get_device_table_id` function are used to select architecture-specific parameters for MMQ kernels [ggml/src/ggml-cuda/mmvq.cu:96-144](). This allows for fine-grained tuning based on the GPU's compute capability.

| Architecture | `mmq_x` | `mmq_y` | Features Used |
|--------------|---------|---------|---------------|
| NVIDIA Turing+ (CC 7.5+) | 128 | 128 | MMA Tensor Cores |
| NVIDIA Pascal (CC 6.1) | 64 | 64 | DP4A (Dot Product) |
| AMD CDNA (MI100+) | 128 | 128 | MFMA Instructions |
| AMD RDNA3/RDNA4 | 128 | 128 | WMMA Instructions |
| AMD RDNA1 | 128 | 64 | Wave32 Optimization |

Sources: [ggml/src/ggml-cuda/mmvq.cu:96-163]()

## Vulkan MMQ Implementation

The Vulkan backend implements MMQ using GLSL shaders. It leverages `GL_KHR_cooperative_matrix` (CoopMat) where available or falls back to subgroup-based integer dot products. The `mul_mmq.comp` shader defines the main compute kernel for quantized matrix multiplication [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp:1-27](). It includes `types.glsl` for data type definitions [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp:24]() and `mul_mmq_shmem_types.glsl` for shared memory structures [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp:98](). The `mul_mmq_funcs.glsl` file contains helper functions for loading and storing data in shared memory [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp:111]().

```mermaid
graph LR
    subgraph "Vulkan MMQ Shader Space"
        CompShader["mul_mmq.comp<br/>Main Compute Shader"]
        ShmemTypes["mul_mmq_shmem_types.glsl<br/>Shared Memory Structs"]
        
        subgraph "Shader Logic"
            LoadA["load_a_to_shmem()<br/>Load & Dequant Weights"]
            LoadB["load_b_to_shmem()<br/>Load & Dequant Activations"]
            Compute["CoopMat / Subgroup Dot<br/>Compute Tile Result"]
        end
    end
    
    subgraph "Host Code Space"
        Pipeline["vk_pipeline_struct<br/>Pipeline Management"]
        ShaderGen["vulkan-shaders-gen.cpp<br/>Shader Variant Generation"]
        Context["ggml_backend_vk_context<br/>Execution Dispatch"]
    end
    
    Context --> Pipeline
    Pipeline --> CompShader
    CompShader --> ShmemTypes
    CompShader --> LoadA
    LoadA --> Compute
```

In Vulkan, MMQ is often integrated into complex kernels like Flash Attention. For example, `flash_attn.comp` includes `flash_attn_mmq_funcs.glsl` to perform quantized matrix multiplications during the attention computation when `MMQ` is defined. The `mul_mm_funcs.glsl` file provides functions like `store_a` and `load_a_to_shmem` for managing shared memory access for matrix A [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:16-71](). It also includes specialized loading logic for various quantized types like `IQ1_S`, `IQ1_M`, `IQ2_XXS`, and `IQ2_XS` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:72-165]().

Sources: [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp:1-27](), [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:16-165]()

## Kernel Variants: DP4A vs MMA

MMQ provides specialized implementations for different GPU capabilities:

1.  **DP4A Kernels (Pascal and older):**
    *   Uses `__dp4a` intrinsic for 4-way dot product of 8-bit integers.
    *   Template: `mul_mat_q_dp4a<vdr, vec_dot, need_check, get_vdr>()`.
    *   Processes `mmq_x × mmq_y` output tiles.
    *   The `vec_dot_q4_0_q8_1_impl` and `vec_dot_q4_1_q8_1_impl` functions in `vecdotq.cuh` demonstrate the DP4A-based dot product for `Q4_0` and `Q4_1` types against `Q8_1` [ggml/src/ggml-cuda/vecdotq.cuh:118-167]().

2.  **MMA Kernels (Volta+ / CDNA / RDNA3):**
    *   Uses Tensor Core `mma.sync` PTX instructions or vendor equivalents (MFMA/WMMA).
    *   Leverages `mma_ABC()` primitives from `mma.cuh`.
    *   Implements `DATA_LAYOUT_I_MAJOR` and `DATA_LAYOUT_J_MAJOR` to handle architecture-specific subgroup thread layouts.
    *   The `mul_mat_f` kernel in `mmf.cuh` shows the use of `tile` types for MMA operations, with different configurations for AMD WMMA/MFMA and NVIDIA Volta/Turing [ggml/src/ggml-cuda/mmf.cuh:57-78]().

3.  **Stream-K MMA Kernels:**
    *   Used on Volta+ and CDNA for better load balancing across SMs.
    *   Enabled when `use_stream_k` is true in `ggml_cuda_mul_mat_q()`.

Sources: [ggml/src/ggml-cuda/vecdotq.cuh:118-167](), [ggml/src/ggml-cuda/mmf.cuh:57-78]()

## Integration and Launch

The top-level entry point `ggml_cuda_mul_mat_q()` handles the preparation of the activation matrix (Matrix Y) and dispatches to the correct quantized kernel variant.

```cpp
// [ggml/src/ggml-cuda/mmq.cu:77-126]
void ggml_cuda_mul_mat_q(
        ggml_backend_cuda_context & ctx, const ggml_tensor * src0, const ggml_tensor * src1, const ggml_tensor * ids, ggml_tensor * dst) {
    // ... validation ...
    if (!ids) {
        // Quantize Y to Q8_1 or FP4
        quantize_mmq_q8_1_cuda(src1_d, nullptr, src1_q8_1.get(), src0->type, ...);
        
        // Dispatch based on X type
        ggml_cuda_mul_mat_q_switch_type(ctx, args, stream);
    }
    // ... handle batched expert routing (MUL_MAT_ID) ...
}
```
The `ggml_cuda_mul_mat_f` function is responsible for dispatching floating-point matrix multiplications, including those with expert routing (`ids`) [ggml/src/ggml-cuda/mmf.cu:13-130](). It uses `mmf_ids_data` to manage information for MoE operations [ggml/src/ggml-cuda/mmf.cuh:36-42](). The `ggml_cuda_should_use_mmf` function determines if the `mul_mat_f` kernel should be used based on tensor types, dimensions, and architecture [ggml/src/ggml-cuda/mmf.cu:133-164]().

If `ids` is present, the kernel handles **Batched Matrix Multiplication with Expert Routing** (MoE). It uses `ids_src1` and `get_rows_to_sorted` to group activation rows by the expert weight matrix they need to be multiplied with, maximizing GPU utilization during MoE inference. The `k_get_rows` and `k_get_rows_kq` kernels in `getrows.cu` are used to efficiently gather rows from quantized tensors based on `ids` [ggml/src/ggml-cuda/getrows.cu:5-70](). Similarly, `k_get_rows_float` and `k_get_rows_float_vec` handle gathering rows for floating-point tensors [ggml/src/ggml-cuda/getrows.cu:73-130]().

Sources: [ggml/src/ggml-cuda/mmf.cu:13-164](), [ggml/src/ggml-cuda/mmf.cuh:36-42](), [ggml/src/ggml-cuda/getrows.cu:5-130]()

## Architecture-Specific Optimizations

*   **NVIDIA Blackwell:** Adds support for native `MXFP4` tensor core instructions. The `mmvq_should_prefetch` function is enabled on DGX Spark (Blackwell) to prefetch data for certain quantized types, improving performance [ggml/src/ggml-cuda/mmvq.cu:12-31]().
*   **AMD RDNA4:** Implements specialized matrix layouts for A/B matrices (`DATA_LAYOUT_I_MAJOR`) and C matrices (`DATA_LAYOUT_J_MAJOR`).
*   **Vulkan CoopMat2:** Supports `NV_cooperative_matrix2` for advanced matrix operations on NVIDIA hardware via Vulkan.
*   **CPU Backend:** While not explicitly detailed in the provided snippets, the CPU backend also features architecture-specific optimizations, including SIMD variants (AVX2/AVX512/NEON) and specialized quantized kernels, as mentioned in the overall documentation.

Sources: [ggml/src/ggml-cuda/mmvq.cu:12-31]()

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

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





This page provides solutions to common issues encountered when using KoboldCpp, along with answers to frequently asked questions. For information about initial setup and configuration, see **Installation and Setup**. For performance optimization strategies, see **Improving Performance**.

## Purpose and Scope

This document covers:
- **Common error messages** and their solutions.
- **Performance issues** and diagnostic steps.
- **Backend/hardware acceleration** problems.
- **Model loading failures** and format issues.
- **Memory and context management** errors.
- **Compilation and build** issues.
- **Frequently asked questions** about features and behavior.

---

## Common Issues and Solutions

### Model Loading Failures

#### "Failed to open model file"

**Symptom**: Error message when attempting to load a model file.

**Causes and Solutions**:

1.  **File path contains special characters or spaces**
    *   Solution: Use absolute paths without special characters, or wrap the path in quotes.
    *   Relevant code: [koboldcpp.py:32-37]() (path handling in various OS environments).
2.  **Insufficient permissions**
    *   Solution: Ensure read permissions on the model file.
    *   Check file ownership with `ls -l` (Linux/Mac) or file properties (Windows).
3.  **File corruption**
    *   Solution: Re-download the model file.
    *   Verify file size matches the expected size from the download source.

**Diagnostic Flow**:

Title: Model Loading Diagnostic
```mermaid
graph TD
    Start["Model Load Attempt"] --> CheckExists{"File exists?"}
    CheckExists -->|No| PathError["ERROR: File not found"]
    CheckExists -->|Yes| CheckPerms{"Read permission?"}
    CheckPerms -->|No| PermError["ERROR: Permission denied"]
    CheckPerms -->|Yes| CheckFormat{"Valid format?"}
    CheckFormat -->|No| FormatError["ERROR: Bad format"]
    CheckFormat -->|Yes| LoadSuccess["Model loaded successfully"]
    
    PathError --> VerifyPath["Verify file path<br/>Check for typos"]
    PermError --> FixPerms["chmod +x or<br/>run as administrator"]
    FormatError --> CheckFile["Re-download model<br/>Verify file integrity"]
```
Sources: [expose.cpp:32-40](), [model_adapter.h:142]()

---

#### "Bad file format" or "BADFORMAT"

**Symptom**: Model file is rejected during format detection.

**Root Cause**: The file format detection in `check_file_format` inspects magic numbers and file structure. Common causes:

1.  **Incomplete download** - File size doesn't match expected.
2.  **Wrong file type** - Not a GGUF/GGML model.
3.  **Corrupted file** - Damaged during transfer.

**Solution Steps**:

Title: Format Detection Logic
```mermaid
graph LR
    Detect["check_file_format"] --> ReadMagic["Read magic bytes<br/>model_adapter.h:142"]
    ReadMagic --> CheckGGUF{"Magic == GGUF?"}
    CheckGGUF -->|Yes| GGUF["FileFormat::GGUF_GENERIC"]
    CheckGGUF -->|No| CheckGGML{"Magic == 0x67676d6c?"}
    CheckGGML -->|Yes| LegacyCheck["Detect legacy format<br/>GGJT/GGHF/GGML"]
    CheckGGML -->|No| CheckVersion{"Check version<br/>numbers"}
    CheckVersion -->|Valid| OldFormat["Legacy format detected"]
    CheckVersion -->|Invalid| BadFormat["FileFormat::BADFORMAT"]
```
Sources: [model_adapter.h:17-52](), [model_adapter.h:142](), [expose.cpp:39]()

---

#### "Retry loading" messages during startup

**Symptom**: Multiple "Retrying as Legacy model" messages appear.

**Explanation**: This is **normal behavior** for legacy format models. The loader in `expose.cpp` tries multiple format versions if the initial attempt fails with `ModelLoadResult::RETRY_LOAD`.

*   **GPT-J**: Attempts formats `GPTJ_1` → `GPTJ_4` → `GPTJ_3` → `GPTJ_2`.
*   **GPT-2**: Attempts `GPT2_1` → `GPT2_3` → `GPT2_2`.
*   **NeoX**: Attempts `NEOX_1` → `NEOX_3` → `NEOX_5`.

This is implemented in `load_model` and is expected when loading older model formats.

Sources: [expose.cpp:58-152](), [model_adapter.h:76-81]()

---

### Performance Issues

#### Slow Generation Speed (< 1 token/second)

**Diagnostic Checklist**:

| Check | Command/Location | Expected Value | Fix |
| :--- | :--- | :--- | :--- |
| GPU layers offloaded | `--gpulayers` | > 0 | Set `--gpulayers 999` for full offload |
| Backend selected | Startup logs | CUDA/Vulkan/Metal | Use `--usecuda` or `--usevulkan` |
| Batch size | `--batchsize` | 512 or higher | Increase if using GPU [expose.h:63]() |
| CPU threads | `--threads` | Physical cores | Set to optimal thread count [expose.h:34]() |
| AVX2 enabled | Library name | Not "noavx2" | Use default library [Makefile:6]() |

**Performance Warning System**:
The system includes a slowness detection mechanism. If enabled via `check_slowness`, it will monitor the generation rate and suggest optimizations.

Title: Slowness Detection Flow
```mermaid
graph TD
    GenStart["gpttype_generate"] --> CheckSpeed{"check_slowness<br/>enabled?"}
    CheckSpeed -->|Yes| Monitor["Monitor token<br/>generation rate"]
    Monitor --> Slow{"Rate < threshold?"}
    Slow -->|Yes| WarnUser["Display suggestion:<br/>'Use --highpriority'"]
    Slow -->|No| Continue["Continue normally"]
    CheckSpeed -->|No| Continue
```
Sources: [gpttype_adapter.cpp:83](), [expose.h:81](), [README.md:37]()

---

### Hardware and Backend Issues

#### GPU Not Being Used (CUDA/Vulkan/Metal)

**Diagnostic Flow**:

Title: Backend Selection Troubleshooting
```mermaid
graph TD
    Start["GPU Not Used"] --> CheckLib{"Correct library<br/>loaded?"}
    CheckLib -->|No| WrongLib["koboldcpp_default<br/>instead of<br/>koboldcpp_cublas"]
    WrongLib --> FixLib["Use --usecuda flag<br/>or --usevulkan"]
    
    CheckLib -->|Yes| CheckLayers{"--gpulayers<br/>set?"}
    CheckLayers -->|No| SetLayers["Set --gpulayers 999"]
    CheckLayers -->|Yes| CheckEnv{"Environment<br/>variables?"}
    
    CheckEnv --> CUDA["CUDA_VISIBLE_DEVICES"]
    CheckEnv --> Vulkan["GGML_VK_VISIBLE_DEVICES"]
```

**Vulkan-Specific Issues**:
KoboldCpp sets the `GGML_VK_VISIBLE_DEVICES` environment variable based on `vulkan_info` inputs to control device visibility.

Sources: [koboldcpp.py:12-15](), [Makefile:103-109]()

---

#### "rocblas_initialize() failed" (AMD GPUs)

**Symptom**: Error when using HIP/ROCm backend.

**Cause**: ROCm libraries not properly initialized.

**Solution**:
1.  Verify ROCm installation: `rocm-smi`.
2.  Initialize `rocblas` at startup as seen in the adapter code.

Sources: [Makefile:151-155]()

---

### Memory Issues

#### Out of Memory Errors

**Memory Components Diagram**:

Title: Memory Allocation Overview
```mermaid
graph TB
    TotalMem["Total System Memory"] --> GPUMem["GPU Memory<br/>VRAM"]
    TotalMem --> CPUMem["CPU Memory<br/>RAM"]
    
    GPUMem --> ModelLayers["Model Layers<br/>gpulayers"]
    GPUMem --> KVCache["KV Cache<br/>max_context_length"]
    GPUMem --> ComputeGraph["Computation Graph"]
    
    CPUMem --> ModelWeights["Model Weights<br/>on CPU"]
    CPUMem --> ContextBuffer["Context Buffer"]
```

**Solutions**:

| Issue | Parameter | Action |
| :--- | :--- | :--- |
| Model too large | `--gpulayers` | Reduce layers offloaded to VRAM |
| Context too large | `--max_context_length` | Reduce context window [expose.h:36]() |
| Low VRAM mode | `--low_vram` | Enable memory optimizations [expose.h:38]() |

Sources: [expose.h:34-94](), [gpttype_adapter.cpp:143]()

---

### Multi-Modal Issues

#### Vision Models Not Loading MMProj

**Symptom**: Image recognition doesn't work; `vision_multimodal_supported` remains false.

**Diagnostic Steps**:

Title: Vision Initialization
```mermaid
graph TD
    Start["Load Vision Model"] --> CheckMMProj{"mmproj_filename<br/>specified?"}
    CheckMMProj -->|No| Error1["vision_multimodal_supported<br/>= false"]
    CheckMMProj -->|Yes| LoadClip["Initialize clip_ctx<br/>clp_ctx_v"]
    
    LoadClip --> CheckFile{"MMProj file<br/>exists?"}
    CheckFile -->|No| Error2["Failed to load<br/>MMProj"]
    CheckFile -->|Yes| CheckArch{"Architecture<br/>matches model?"}
    
    CheckArch -->|No| Error3["MMProj mismatch"]
    CheckArch -->|Yes| Success["vision_multimodal_supported<br/>= true"]
```
Sources: [gpttype_adapter.cpp:77](), [gpttype_adapter.cpp:151](), [koboldcpp.py:151]()

---

## Frequently Asked Questions

**Q: What model formats are supported?**
A: KoboldCpp supports GGUF (recommended), and legacy GGML, GGJT, GPTJ, GPT-2, NeoX, MPT, and RWKV formats. Detection is handled by `check_file_format`.
Sources: [model_adapter.h:17-52](), [model_adapter.h:142]()

**Q: How do I enable image generation?**
A: Provide a Stable Diffusion model path via the command line or UI. The `sdtype_adapter` handles the loading and generation.
Sources: [model_adapter.h:113-116](), [expose.h:189-207]()

**Q: Can I use LoRA adapters?**
A: Yes, use the `--lora` flag. The system supports applying LoRA multipliers at runtime.
Sources: [expose.h:42](), [expose.h:87]()

**Q: What are the possible stop reasons for generation?**
A: Stop reasons are defined in the `stop_reason` enum:
*   `OUT_OF_TOKENS` (0)
*   `EOS_TOKEN_HIT` (1)
*   `CUSTOM_STOPPER` (2)
*   `ERROR_ENCOUNTERED` (-2)
Sources: [expose.h:20-27]()

**Q: How do I use Speculative Decoding?**
A: Provide a smaller `draftmodel_filename`. The system uses the draft model to predict tokens which are then verified by the main model.
Sources: [expose.h:43](), [gpttype_adapter.cpp:78]()

---

## Error Code Reference

### Stop Reasons (`stop_reason`)

| Code | Name | Meaning |
| :--- | :--- | :--- |
| -2 | `ERROR_ENCOUNTERED` | A fatal error occurred during inference. |
| -1 | `INVALID` | The stop reason has not been set. |
| 0 | `OUT_OF_TOKENS` | Generation reached the `max_length` limit. |
| 1 | `EOS_TOKEN_HIT` | The model generated an End-Of-Sentence token. |
| 2 | `CUSTOM_STOPPER` | A user-defined stop sequence was matched. |

Sources: [expose.h:20-27]()

---

# Page: Backward Compatibility and Legacy Support

# Backward Compatibility and Legacy Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [otherarch/ggml_v2-cuda-legacy.cu](otherarch/ggml_v2-cuda-legacy.cu)
- [otherarch/ggml_v2-cuda.cu](otherarch/ggml_v2-cuda.cu)
- [otherarch/ggml_v3-cuda.cu](otherarch/ggml_v3-cuda.cu)
- [otherarch/ggml_v3-cuda.h](otherarch/ggml_v3-cuda.h)
- [otherarch/ggml_v3.c](otherarch/ggml_v3.c)
- [otherarch/ggml_v3.h](otherarch/ggml_v3.h)
- [otherarch/gpt2_v1.cpp](otherarch/gpt2_v1.cpp)
- [otherarch/gpt2_v2.cpp](otherarch/gpt2_v2.cpp)
- [otherarch/gpt2_v3.cpp](otherarch/gpt2_v3.cpp)
- [otherarch/gptj_v1.cpp](otherarch/gptj_v1.cpp)
- [otherarch/gptj_v2.cpp](otherarch/gptj_v2.cpp)
- [otherarch/gptj_v3.cpp](otherarch/gptj_v3.cpp)
- [otherarch/llama_v2.cpp](otherarch/llama_v2.cpp)
- [otherarch/llama_v2.h](otherarch/llama_v2.h)
- [otherarch/llama_v3.cpp](otherarch/llama_v3.cpp)
- [otherarch/mpt_v3.cpp](otherarch/mpt_v3.cpp)
- [otherarch/neox_v2.cpp](otherarch/neox_v2.cpp)
- [otherarch/neox_v3.cpp](otherarch/neox_v3.cpp)
- [otherarch/rwkv_v2.cpp](otherarch/rwkv_v2.cpp)
- [otherarch/rwkv_v2.h](otherarch/rwkv_v2.h)
- [otherarch/rwkv_v3.cpp](otherarch/rwkv_v3.cpp)
- [otherarch/rwkv_v3.h](otherarch/rwkv_v3.h)
- [otherarch/tools/convert_pt_rwkv.py](otherarch/tools/convert_pt_rwkv.py)

</details>



## Purpose and Scope

This page documents KoboldCpp's extensive backward compatibility mechanisms that enable loading and running models across multiple generations of file formats, model architectures, and hardware platforms. KoboldCpp maintains support for legacy GGML formats (GGJT, GPTJ, GPT-2, RWKV v2/v3, etc.) by integrating versioned GGML libraries and specialized architecture adapters. This ensures that models created during the early stages of the ecosystem remain functional alongside modern GGUF releases.

---

## Legacy File Format Evolution

### Format Timeline and Support

KoboldCpp supports multiple generations of model file formats, each representing different stages in the `llama.cpp` and `ggml` ecosystem's evolution:

```mermaid
graph LR
    subgraph "Legacy Formats"
        V1["GGML v1<br/>(Early 2023)<br/>.bin files"]
        V2["GGML v2<br/>(Mid 2023)<br/>.bin files"]
        V3["GGML v3<br/>(Late 2023)<br/>.bin files"]
        GGJT["GGJT Format<br/>(Transitional)<br/>.bin files"]
    end
    
    subgraph "Modern Format"
        GGUF["GGUF v3<br/>(2024+)<br/>.gguf files"]
    end
    
    V1 --> V2
    V2 --> V3
    V3 --> GGJT
    GGJT --> GGUF
    
    V1 -.->|"Still Supported"| Runtime["Runtime Detection<br/>& Loading"]
    V2 -.->|"Still Supported"| Runtime
    V3 -.->|"Still Supported"| Runtime
    GGJT -.->|"Still Supported"| Runtime
    GGUF -->|"Primary Format"| Runtime
```

Sources: [otherarch/gpt2_v2.cpp:33-37](), [otherarch/gptj_v3.cpp:40-44]()

### Legacy GGML Version Implementations

KoboldCpp maintains separate implementations for each GGML generation to handle their distinct tensor layouts and operation semantics. These are housed primarily in the `otherarch/` directory:

| GGML Version | Implementation Files | CUDA Support | Key Differences |
|--------------|---------------------|--------------|-----------------|
| **v1** | `otherarch/ggml_v1.c`, `otherarch/ggml_v1.h` | No | Original GGML format, basic quantization. |
| **v2** | `otherarch/ggml_v2.c`, `otherarch/ggml_v2-cuda.cu` | Yes (legacy) | Improved quantization, initial CUDA support. |
| **v3** | `otherarch/ggml_v3.c`, `otherarch/ggml_v3-cuda.cu` | Yes | Extended quantization types (K-Quants), optimized ops. [otherarch/ggml_v3.c:1-50]() |
| **Current** | `ggml/src/ggml.c` | Yes (modern) | Full GGUF support, advanced backends (Vulkan/Metal). |

Sources: [otherarch/ggml_v3.c:1-50]()

---

## Model Architecture Versioning

### Multi-Generation Architecture Support

KoboldCpp maintains backward compatibility for different generations of the same model architecture family. The system dispatches requests to the correct versioned logic based on the detected file magic and header parameters.

```mermaid
graph TB
    subgraph "Entry Logic"
        Load["Model Loading Entry"]
    end
    
    subgraph "Legacy Architecture Implementations"
        GPTJ["GPT-J Family<br/>gptj_v1.cpp<br/>gptj_v2.cpp<br/>gptj_v3.cpp"]
        GPT2["GPT-2 Family<br/>gpt2_v1.cpp<br/>gpt2_v2.cpp<br/>gpt2_v3.cpp"]
        RWKV["RWKV Family<br/>rwkv_v2.cpp<br/>rwkv_v3.cpp"]
        NEOX["GPT-NeoX<br/>neox_v3.cpp"]
        MPT["MPT<br/>mpt_v3.cpp"]
        LLAMA_V2["LLaMA v2<br/>llama_v2.cpp"]
    end
    
    subgraph "Modern Implementations"
        LLAMA_V3["LLaMA v3<br/>llama_v3.cpp"]
    end
    
    Load --> GPTJ
    Load --> GPT2
    Load --> RWKV
    Load --> NEOX
    Load --> MPT
    Load --> LLAMA_V2
    Load --> LLAMA_V3
```

Sources: [otherarch/gptj_v2.cpp:21-40](), [otherarch/gpt2_v2.cpp:20-38](), [otherarch/rwkv_v3.cpp:148-160](), [otherarch/llama_v2.cpp:1-2991](), [otherarch/llama_v3.cpp:1-4394]()

### Version-Specific Implementations

The `otherarch/` directory contains version-specific implementations that handle differences in:

1.  **Hyperparameters**: Reading legacy structs from binary files. For example, `gpt2_v2_model_load` reads `n_vocab`, `n_ctx`, `n_embd`, `n_head`, and `n_layer` directly from the stream [otherarch/gpt2_v2.cpp:43-47]().
2.  **Quantization Factors**: Legacy GGML used a version factor for quantization types. `qntvr` is calculated as `hparams.ftype / GGML_V2_QNT_VERSION_FACTOR` [otherarch/gpt2_v2.cpp:50-51]().
3.  **Context Management**: Legacy versions like `llama_v2` utilized a fixed scratch buffer system (`LLAMA_V2_MAX_SCRATCH_BUFFERS`) [otherarch/llama_v2.cpp:42]().

**Key architecture version files:**

| Architecture | Version Files | Implementation Detail |
| :--- | :--- | :--- |
| **GPT-J** | `otherarch/gptj_v1.cpp`, `otherarch/gptj_v2.cpp`, `otherarch/gptj_v3.cpp` | Loads `n_rot` (rotary dimension) from header [otherarch/gptj_v2.cpp:49](). |
| **GPT-2** | `otherarch/gpt2_v1.cpp`, `otherarch/gpt2_v2.cpp`, `otherarch/gpt2_v3.cpp` | Maps tensors like `model/wte` and `model/wpe` [otherarch/gpt2_v2.cpp:184-185](). |
| **RWKV** | `otherarch/rwkv_v2.cpp`, `otherarch/rwkv_v3.cpp` | Uses a specialized `rwkv_context` and `rwkv_type` system [otherarch/rwkv_v3.cpp:87-195](). |
| **MPT** | `otherarch/mpt_v3.cpp` | Handles `alibi_bias_max` and `clip_qkv` parameters [otherarch/mpt_v3.cpp:55-56](). |
| **LLaMA** | `otherarch/llama_v2.cpp`, `otherarch/llama_v3.cpp` | `llama_v2_hparams` [otherarch/llama_v2.cpp:105-113]() and `llama_v3_hparams` [otherarch/llama_v3.cpp:192-201]() define model-specific hyperparameters. |

Sources: [otherarch/gptj_v2.cpp:49-51](), [otherarch/gpt2_v2.cpp:180-186](), [otherarch/mpt_v3.cpp:50-58](), [otherarch/llama_v2.cpp:42](), [otherarch/llama_v3.cpp:192-201]()

---

## Hardware Compatibility Strategies

### CPU Instruction Set Variants

KoboldCpp provides multiple library variants to support CPUs across different generations. The `ggml` legacy files (v1, v2, v3) include manual implementations of FP16 to FP32 conversion for hardware lacking native `F16C` support.

**Manual FP16 Conversion Example:**
In `otherarch/ggml_v3.c`, the system defines `ggml_v3_compute_fp16_to_fp32` using bit manipulation for non-NEON/non-F16C platforms [otherarch/ggml_v3.c:154-175]().

### CUDA Version Compatibility

KoboldCpp maintains legacy CUDA support via `otherarch/ggml_v2-cuda.cu` and `otherarch/ggml_v3-cuda.cu`. These files include compatibility wrappers for AMD's HIP/ROCm platform, allowing legacy GGML models to run on AMD hardware by aliasing CUDA functions to HIP equivalents.

**HIP Abstraction Example:**
```cpp
#if defined(GGML_USE_HIP)
#define cudaMalloc hipMalloc
#define cudaMemcpy hipMemcpy
#define cublasHandle_t hipblasHandle_t
#define cublasSgemm hipblasSgemm
#endif
```
Sources: [otherarch/ggml_v3-cuda.cu:78-81](), [otherarch/ggml_v3-cuda.cu:47-55]()

### MMQ (Manual Matrix-Vector) Kernels
For legacy CUDA support, KoboldCpp can force the use of MMQ kernels instead of cuBLAS. This is particularly useful for older architectures where cuBLAS might lack optimized kernels for specific quantization types [otherarch/ggml_v3-cuda.cu:147-153]().

Sources: [otherarch/ggml_v3-cuda.cu:147-153]()

---

## Tensor Name Mapping System

Legacy models often used varying naming conventions for weights. KoboldCpp's architecture adapters perform manual mapping during the load process to associate file tensors with the internal model structure.

**GPT-J Mapping Example:**
In `gptj_model_load`, tensors are mapped from strings like `transformer.wte.weight` to the internal `model.wte` tensor object [otherarch/gptj_v3.cpp:181]().

**GPT-NeoX Mapping Example:**
The loader looks for `gpt_neox.embed_in.weight` to initialize the embedding layer [otherarch/neox_v3.cpp:185]().

| Canonical Component | Legacy Variant (GPT-2) | Legacy Variant (NeoX) |
| :--- | :--- | :--- |
| Token Embedding | `model/wte` [otherarch/gpt2_v2.cpp:176]() | `gpt_neox.embed_in.weight` [otherarch/neox_v3.cpp:185]() |
| Final Norm | `model/ln_f/g` [otherarch/gpt2_v2.cpp:173]() | `gpt_neox.final_layer_norm.weight` [otherarch/neox_v3.cpp:186]() |
| Layer Norm 1 | `model/h%d/ln_1/g` [otherarch/gpt2_v1.cpp:178]() | `gpt_neox.layers.%d.input_layernorm.weight` [otherarch/neox_v3.cpp:190]() |

Sources: [otherarch/gpt2_v2.cpp:181-185](), [otherarch/neox_v3.cpp:185-195](), [otherarch/gptj_v3.cpp:181]()

---

## Format Detection and Runtime Loading

The loading process follows a strict sequence to identify the model version:
1.  **Magic Number Check**: The first 4 bytes are read. Legacy GGML models typically use magic `0x67676d6c` [otherarch/gpt2_v2.cpp:33]().
2.  **Hyperparameter Reading**: The size of the vocabulary and other dimensions are read to determine if they match the expected architecture [otherarch/gptj_v2.cpp:44-50]().
3.  **Context Initialization**: A version-specific `ggml_init` (e.g., `ggml_v3_init`) is called with a calculated `ctx_size` [otherarch/gptj_v3.cpp:165]().

```mermaid
graph TD
    File["Model File"] --> ReadMagic["Read Magic (4 bytes)"]
    ReadMagic -->|0x67676d6c| Legacy["Legacy GGML"]
    ReadMagic -->|0x46554747| GGUF["Modern GGUF"]
    
    Legacy --> HParams["Read HParams (n_vocab, n_ctx, etc.)"]
    HParams --> VSelect["Select GGML Version (v1/v2/v3)"]
    VSelect --> CtxInit["ggml_vN_init()"]
    CtxInit --> TensorLoad["Load Tensors into model.tensors map"]
```

Sources: [otherarch/gpt2_v2.cpp:31-37](), [otherarch/gptj_v2.cpp:149-159](), [otherarch/gptj_v3.cpp:165-170]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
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
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [koboldcpp.py](koboldcpp.py)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/models.h](src/models/models.h)

</details>



This page provides definitions and technical context for terms, jargon, and domain concepts specific to the KoboldCpp codebase. It serves as a reference for engineers to understand how high-level LLM concepts map to specific C++ and Python implementations.

## Core Formats and Libraries

### GGUF (GPT-Generated Unified Format)
The primary binary file format used by KoboldCpp for storing models. It is designed for fast loading and extensibility, replacing the legacy GGML/GGJT formats.
*   **Implementation:** GGUF files consist of a header, key-value metadata (KV pairs), and tensor data. The `gguf-py` library provides Python tools for working with this format.
*   **Code Pointers:** 
    *   Writer implementation: [gguf-py/gguf/gguf_writer.py]()
    *   Constants and metadata keys: [gguf-py/gguf/constants.py:1-104]()
    *   C++ loading: `gguf.c` (within `ggml/src/`)
    *   Metadata handling: `llama_model_loader` class in [src/llama-model-loader.cpp]()

### GGML
A C library for machine learning that provides the foundational tensor operations and computation graph management.
*   **Implementation:** Defines `ggml_context` for memory management and `ggml_cgraph` for operation sequencing. It includes CPU-specific implementations and serves as the base for hardware backends.
*   **Code Pointers:** 
    *   Core header: [ggml/include/ggml.h]()
    *   CPU implementation: [ggml/src/ggml-cpu/ggml-cpu.c]()
    *   Core GGML functions: [ggml/src/ggml.c:1-229]()

### Ctypes Bridge
The Foreign Function Interface (FFI) layer in `koboldcpp.py` that allows the Python orchestration layer to call exported C functions in the compiled shared libraries.
*   **Implementation:** Uses `ctypes.Structure` to match C structs defined in `expose.h`, facilitating data exchange between Python and C++.
*   **Code Pointers:** 
    *   Python side: `ctypes` imports and function calls in [koboldcpp.py]() (e.g., `lib.load_model`, `lib.generate`).
    *   C++ side: Struct definitions like `load_model_inputs` [expose.h:33-95]() and `generation_inputs` [expose.h:96-154]() in `expose.h`.

## Inference and Sampling Concepts

### KV Cache (Key-Value Cache)
A memory structure that stores the computed Key and Value vectors for past tokens to avoid redundant calculations during autoregressive generation.
*   **Implementation:** Managed via `llama_kv_cache` and partitioned into cells (`llama_kv_cell`). KoboldCpp supports various KV cache implementations including `llama-kv-cache-iswa.h`, `llama-kv-cache-dsa.h`, `llama-kv-cache-msa.h`, and `llama-memory-hybrid.h`.
*   **Code Pointers:** 
    *   Header for various KV cache types: [src/llama-model.cpp:11-20]()
    *   Core KV cache definition: `llama-kv-cache.h`

### Logit Bias
A technique to manually adjust the probability of specific tokens being generated by adding a floating-point value to their logits before sampling.
*   **Implementation:** Defined as a `logit_bias` struct containing a `token_id` and a `bias` float. This struct is passed from Python to C++ during generation requests.
*   **Code Pointers:** 
    *   Struct definition: [expose.h:29-32]()
    *   Python handling: `logit_bias_max` constant [koboldcpp.py:79-79]() and `logit_biases` parameter in `generation_inputs` [expose.h:149-150]().

### Sampler Order
The sequence in which different sampling algorithms (Top-K, Top-P, Temperature, etc.) are applied to the model's output distribution.
*   **Implementation:** KoboldCpp allows users to redefine this order to change generation characteristics. The `samplers` enum defines the available algorithms.
*   **Code Pointers:** 
    *   Enum definition: [expose.h:10-20]()
    *   Sampling logic: `sampler_order` parameter in `generation_inputs` [expose.h:126-126]().

### GBNF (GGML BNF)
A grammar format used to constrain model output to a specific syntax (e.g., valid JSON or a specific code structure).
*   **Implementation:** Parsed into a state machine that masks invalid tokens during sampling, ensuring generated text conforms to the specified grammar.
*   **Code Pointers:** 
    *   Grammar definition and parsing: `llama-grammar.h` and `llama-grammar.cpp`.
    *   Usage in adapter: `llama_grammar * grammar` [gpttype_adapter.cpp:95-95]() and `current_grammar` [gpttype_adapter.cpp:97-97]().

## System Architecture Diagrams

### From Request to Tensor
The following diagram bridges the "Natural Language Space" (the API request) to the "Code Entity Space" (the specific C++ classes and functions).

**Title: Generation Request Data Flow**
```mermaid
graph TD
    subgraph "Python Space (koboldcpp.py)"
        A["HTTP Request"] --> B["handle_request()"]
        B -- "Populates generation_inputs" --> C["generation_inputs struct"]
        C --> D["lib.generate() (ctypes call)"]
    end

    subgraph "Adapter Space (gpttype_adapter.cpp)"
        D --> E["kcpp_generate()"]
        E -- "Pre-processing, tokenization" --> F["llama_decode()"]
    end

    subgraph "Core Space (llama.cpp)"
        F --> G["llama_batch_add()"]
        G --> H["llama_graph_compute()"]
        H --> I["ggml_graph_compute()"]
    end

    subgraph "Backend Space (GGML)"
        I --> J["ggml_backend_sched_graph_compute()"]
        J --> K["CUDA/Vulkan/CPU Kernels"]
    end
```
**Sources:** [koboldcpp.py:1-195](), [gpttype_adapter.cpp:1-173](), [expose.h:96-154]()

### Model Loading and Hardware Mapping
This diagram illustrates how KoboldCpp determines where to place model layers across available hardware.

**Title: Model Initialization and Hardware Mapping**
```mermaid
graph TD
    subgraph "Initialization (Python)"
        A["koboldcpp.py: main()"] --> B["load_model()"]
        B -- "Populates load_model_inputs" --> C["load_model_inputs struct"]
        C --> D["lib.load_model() (ctypes call)"]
    end

    subgraph "Model Adapter (gpttype_adapter.cpp)"
        D --> E["kcpp_load_model()"]
        E -- "Initializes llama_model_params" --> F["llama_model_loader::load()"]
    end

    subgraph "Core Model Loading (src/llama-model.cpp)"
        F --> G["llama_model_mapping()"]
        G -- "Creates specific model instance" --> H["llama_model_llama(params) / other_model(params)"]
        H --> I["llama_params_fit_impl()"]
    end

    subgraph "Hardware Dispatch (GGML Backend)"
        I -- "Determines layer distribution" --> J["ggml_backend_dev_t"]
        J --> K["ggml_backend_buffer_type_t"]
        K --> L["llama_meta_device_get_split_state()"]
    end
```
**Sources:** [koboldcpp.py:1-195](), [gpttype_adapter.cpp:1-173](), [expose.h:33-95](), [src/llama-model.cpp:199-217]()

## Quantization and Backend Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **K-Quants** | A specific set of quantization methods (Q4_K_M, Q5_K_S, etc.) that use different block sizes and super-blocks for better perplexity. These are defined in `ggml-quants.h`. | `ggml-quants.h` (included in [ggml/src/ggml.c:12-12]()) |
| **MMQ** | Multi-block Matrix-Quantized multiplication kernels, optimized for specific hardware like NVIDIA Tensor Cores. This is a compile-time option. | `GGML_CUDA_MMQ` define in `CMakeLists.txt` |
| **NGL (No. GPU Layers)** | The number of model layers to offload from system RAM to VRAM. This is a user-configurable parameter. | `gpulayers` in `load_model_inputs` [expose.h:62-62]() |
| **Flash Attention** | An optimized attention mechanism that reduces memory bandwidth requirements, improving performance on compatible hardware. | `flash_attention` in `load_model_inputs` [expose.h:77-77]() and `sd_load_model_inputs` [expose.h:196-196]() |
| **SmartContext** | A KoboldCpp-specific feature that intelligently manages the KV cache to avoid re-processing the entire prompt when context is full, by shifting or re-evaluating only necessary parts. | `use_smartcontext` in `load_model_inputs` [expose.h:58-58]() |
| **ContextShift** | A technique that "shifts" the KV cache instead of clearing it, allowing for a sliding window of context, often used in conjunction with SmartContext. | `use_contextshift` in `load_model_inputs` [expose.h:59-59]() |
| **GGUF_MAGIC** | The magic number `0x46554747` (ASCII "GGUF") identifying a GGUF file. | [gguf-py/gguf/constants.py:10-10]() |
| **GGUF_VERSION** | The current version of the GGUF format, currently `3`. | [gguf-py/gguf/constants.py:11-11]() |
| **MODEL_TENSOR** | An enum defining standard tensor names within the GGUF format, used for consistent mapping across different model architectures. | [gguf-py/gguf/tensor_mapping.py:8-148]() |

## Feature Specifics

### Multi-Modal Projector (mmproj)
A separate model component (usually a CLIP model) that converts visual or audio data into embeddings that the LLM can understand. These embeddings are then inserted into the LLM's input stream as special tokens.
*   **Implementation:** Managed via `mtmd_context` and `media_object` structures in C++. The `mmproj_filename` parameter specifies the path to the projector model.
*   **Code Pointers:** 
    *   Adapter logic: `mmproj_filename` in `load_model_inputs` [expose.h:48-48](), `mtmd_ctx` and `media_objects` in [gpttype_adapter.cpp:133-134]().
    *   LLaVA implementation: `tools/mtmd/mtmd.h` and `tools/mtmd/mtmd-helper.h` (included in [gpttype_adapter.cpp:52-53]()).

### Speculative Decoding
A performance optimization where a smaller "draft" model predicts tokens, which are then verified in parallel by the larger "target" model. This can significantly speed up generation.
*   **Implementation:** Uses a `draft_ctx` for the draft model and `common_speculative` for managing the speculative state. `speculative_chunk_amt` controls the number of tokens predicted in each chunk.
*   **Code Pointers:** 
    *   Context definition: `draft_ctx` [gpttype_adapter.cpp:125-125]() and `common_speculative * draft_spec` [gpttype_adapter.cpp:126-126]().
    *   Logic: `draftmodel_filename` [gpttype_adapter.cpp:78-78]() and `speculative_chunk_amt` [gpttype_adapter.cpp:79-79]().

### KoboldAI Lite (klite)
The embedded web user interface for KoboldCpp, providing a rich interactive experience for text generation, story writing, and chat.
*   **Implementation:** A single HTML file (`klite.embd`) that is served directly by KoboldCpp. It includes JavaScript for client-side logic and API interaction.
*   **Code Pointers:** 
    *   Embedded resource: [embd_res/klite.embd:1-43]()
    *   Python handling: `embedded_kailite` and `embedded_kailite_gz` global variables in [koboldcpp.py:169-170]().

### `gpttype_adapter.cpp`
This C++ file acts as the primary adapter for integrating `llama.cpp`'s text generation capabilities into KoboldCpp's Python-based server. It handles the FFI calls, model loading, context management, and sampling logic for text models.
*   **Implementation:** Contains the `kcpp_load_model` and `kcpp_generate` functions, which are exposed to Python via `expose.h`. It manages various model contexts (`llama_ctx_v4`, `draft_ctx`, `guidance_ctx`) and sampling parameters.
*   **Code Pointers:** 
    *   File overview: [gpttype_adapter.cpp:1-10]()
    *   Model contexts: [gpttype_adapter.cpp:124-132]()
    *   Shared variables: [gpttype_adapter.cpp:75-94]()

### `sdtype_adapter.cpp`
This C++ file is the adapter for integrating Stable Diffusion (SD) image generation capabilities into KoboldCpp. It handles model loading, image generation parameters, and interaction with the `stable-diffusion.h` library.
*   **Implementation:** Exposes functions for loading SD models (`sd_load_model_inputs`) and generating images (`sd_generation_outputs`). It manages SD-specific parameters like prompt, negative prompt, CFG scale, and sampling methods.
*   **Code Pointers:** 
    *   File includes: [otherarch/sdcpp/sdtype_adapter.cpp:1-40]()
    *   SD parameters struct: `SDParams` [otherarch/sdcpp/sdtype_adapter.cpp:108-148]()
    *   Generation outputs: `sd_generation_outputs` [otherarch/sdcpp/sdtype_adapter.cpp:204-213]()

### `convert_hf_to_gguf.py`
A Python script used to convert Hugging Face models into the GGUF format. It handles model architecture detection, tensor mapping, and quantization during the conversion process.
*   **Implementation:** Takes a Hugging Face model directory or ID as input and outputs a GGUF file. It supports various output quantization types and can extract specific components like multimodal projectors (`--mmproj`) or speculative draft heads (`--mtp`).
*   **Code Pointers:** 
    *   Main function and argument parsing: [convert_hf_to_gguf.py:52-171]()
    *   GGUF library import: [convert_hf_to_gguf.py:19-20]()
    *   Model architecture detection: `get_model_architecture` and `get_model_class` in `conversion/__init__.py` (imported in [convert_hf_to_gguf.py:24-27]()).

### `src/llama-model.cpp`
This file is central to `llama.cpp`'s model management, responsible for mapping generic LLM architectures to specific implementations and handling model loading and initialization.
*   **Implementation:** Contains the `llama_model_mapping` function, which dispatches to the correct model-specific class (e.g., `llama_model_llama`, `llama_model_gemma`) based on the detected architecture. It includes a large number of model implementations.
*   **Code Pointers:** 
    *   Model includes: [src/llama-model.cpp:44-197]()
    *   `llama_model_mapping` function: [src/llama-model.cpp:199-217]()
    *   KV cache includes: [src/llama-model.cpp:11-20]()

### `src/llama-vocab.cpp`
Handles tokenization and vocabulary management for LLMs. It supports various tokenizer types (SPM, BPE) and provides functions for converting text to tokens and vice-versa.
*   **Implementation:** Defines `llm_tokenizer` and `llm_tokenizer_spm` classes, along with helper structures like `naive_trie` for efficient token lookup. It also manages special tokens and byte-level encoding.
*   **Code Pointers:** 
    *   Tokenizer structures: [src/llama-vocab.cpp:80-113]()
    *   SPM tokenizer implementation: [src/llama-vocab.cpp:115-225]()
    *   `OldBPETokenizerMode` flag: [src/llama-vocab.cpp:31-31]()