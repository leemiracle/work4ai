<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/llamafile-640x640.png](docs/images/llamafile-640x640.png)
- [docs/images/mozilla-logo-bw-rgb.png](docs/images/mozilla-logo-bw-rgb.png)
- [docs/index.md](docs/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/security.md](docs/security.md)
- [docs/support.md](docs/support.md)
- [llamafile/version.h](llamafile/version.h)

</details>



## Purpose

This page provides an architectural overview of the llamafile project, explaining its design principles, core components, and how they work together to enable single-file distribution and execution of Large Language Models (LLMs). For detailed information about specific subsystems, see the specialized pages: [Project Architecture](#1.1) and [Quick Start](#1.2).

## What is llamafile

llamafile is a system that distributes and runs Large Language Models (LLMs) as single-file executables that work across multiple operating systems and CPU architectures without installation [README.md:13-22](). It combines [llama.cpp](https://github.com/ggerganov/llama.cpp) (the inference engine), [Cosmopolitan Libc](https://github.com/jart/cosmopolitan) (cross-platform runtime), and GGML (tensor operations) into a unified framework [docs/index.md:13-22](). Model weights in GGUF format can be embedded directly into the executable using ZIP archives with 64KB page alignment for memory-mapped access [docs/index.md:72-78]().

Starting with version 0.10.0 [llamafile/version.h:21-29](), llamafile has transitioned to a new build system designed to maintain closer alignment with the latest upstream llama.cpp releases [README.md:27-36](). The project also bundles `whisperfile` for speech-to-text, `transcribefile` for multi-model transcription, and `diffusionfile` for image generation [README.md:24]().

**Sources:** [README.md:13-22](), [README.md:27-36](), [docs/index.md:13-22](), [docs/index.md:72-78](), [llamafile/version.h:21-29](), [README.md:24]()

## Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Cross-platform | Single binary runs on Windows, macOS, Linux, FreeBSD, NetBSD, OpenBSD | Cosmopolitan Libc APE format [docs/support.md:7-12]() |
| Multi-architecture | x86_64 and aarch64 support in one file | Runtime dispatching and fat binary support [docs/index.md:55-63]() |
| Embedded weights | Model weights inside executable | ZIP + 64KB alignment for `mmap` [docs/index.md:72-78]() |
| GPU acceleration | NVIDIA (CUDA), AMD (ROCm), Apple (Metal), Vulkan | Dynamic DSO compilation/loading [docs/support.md:37-44]() |
| HTTP Server | OpenAI and Anthropic compatible REST API | Embedded server with Web UI [docs/quickstart.md:50-59]() |
| Execution Modes | AUTO, CHAT, SERVER, and CLI modes | `ProgramMode` enum in `chatbot_repl.cpp` [README_0.10.0.md:33]() |
| Security | System call and filesystem sandboxing | `pledge()` and `unveil()` via Cosmopolitan [docs/security.md:3-13]() |

**Sources:** [README.md:13-24](), [docs/index.md:52-78](), [docs/support.md:7-12](), [docs/quickstart.md:50-59](), [docs/security.md:3-13](), [README_0.10.0.md:33]()

## Core Architecture

The llamafile system bridges high-level model distribution with low-level hardware acceleration:

```mermaid
graph TB
    subgraph "Distribution Layer"
        APE["Actually Portable Executable<br/>(Cosmopolitan Libc)"]
        ZIP["Embedded GGUF Weights<br/>(PKZIP + 64KB Align)"]
    end
    
    subgraph "Inference Engine"
        LLAMACPP["llama.cpp Core"]
        WHISPER["whisper.cpp (whisperfile)"]
        SD["stable-diffusion.cpp (diffusionfile)"]
    end
    
    subgraph "Compute Backends"
        TINYBLAS["TinyBLAS Kernels<br/>(tinyblas.h / tinyblas.cu)"]
        CUDA["CUDA Backend<br/>(ggml-cuda.so via nvcc)"]
        ROCM["ROCm/HIP Backend<br/>(ggml-rocm.so via hipcc)"]
        METAL["Metal Backend<br/>(ggml-metal.dylib via Xcode)"]
        VULKAN["Vulkan Backend<br/>(ggml-vulkan.so)"]
    end
    
    subgraph "Interface Layer"
        CLI["CLI Mode (--cli)"]
        CHAT["Chat REPL (--chat / chatbot_main.cpp)"]
        SERVER["HTTP Server (--server / tools_server_server.cpp.patch)"]
    end
    
    APE --> LLAMACPP
    ZIP --> LLAMACPP
    LLAMACPP --> TINYBLAS
    LLAMACPP --> CUDA
    LLAMACPP --> ROCM
    LLAMACPP --> METAL
    LLAMACPP --> VULKAN
    LLAMACPP --> SERVER
    LLAMACPP --> CHAT
    CLI --> LLAMACPP
```

**System Architecture: Bridging Code Entities to System Components**

The system integrates Cosmopolitan Libc for portability, llama.cpp for inference, and specialized shell scripts to handle GPU backend compilation. For example, `rocm.sh` and `cuda.sh` manage the dynamic generation of shared libraries (`.so`/`.dll`) for specific hardware architectures [docs/support.md:44-51]().

**Sources:** [README.md:17-24](), [docs/index.md:52-78](), [docs/support.md:44-51](), [docs/security.md:3-13]()

## Execution Modes

llamafile v0.10.0+ introduces unified execution modes that allow a single binary to behave as a chat interface, a server, or a command-line tool [README_0.10.0.md:33]().

- **CHAT**: Launches an interactive terminal REPL using `bestline` for line editing and `chatbot_repl.cpp` for state management [docs/quickstart.md:31-39]().
- **SERVER**: Starts the HTTP server (typically on port 8080) providing an OpenAI-compatible API and a web-based chat UI [docs/quickstart.md:50-59]().
- **CLI**: Runs a one-shot completion based on a provided prompt [docs/security.md:41]().
- **Combined Mode (Default)**: When run without flags, it starts both the server and the terminal chat simultaneously [docs/security.md:83-85]().

For details, see [Project Architecture](#1.1).

**Sources:** [README_0.10.0.md:33](), [docs/quickstart.md:31-59](), [docs/security.md:41-85]()

## Hardware Support and Backends

llamafile dynamically detects hardware capabilities at runtime to select the most efficient compute path.

```mermaid
graph LR
    subgraph "Hardware Detection"
        CPU_CHECK["check_cpu.c<br/>(AVX/AVX2/AVX512/NEON)"]
    end

    subgraph "Backend Selection"
        GPU_TYPE{GPU Type?}
        CPU_ONLY["CPU Path<br/>(TinyBLAS CPU / GemmFuncs)"]
        
        GPU_TYPE -->|"NVIDIA"| NV["CUDA<br/>(cuda.c / cuda.sh)"]
        GPU_TYPE -->|"AMD"| AMD["ROCm/HIP<br/>(rocm.sh / rocm.bat)"]
        GPU_TYPE -->|"Apple"| APPLE["Metal<br/>(metal.c / Xcode)"]
        GPU_TYPE -->|"Vulkan"| VULK["Vulkan<br/>(ggml-vulkan)"]
    end

    CPU_CHECK --> GPU_TYPE
    CPU_CHECK --> CPU_ONLY
    
    NV --> TINY_GPU["tinyblas.cu"]
    AMD --> TINY_GPU
```

**Backend Dispatch: Mapping Hardware to Code Logic**

The system supports AVX, AVX2, AVX512, FMA, F16C, and VNNI on AMD64, and ARMv8a+ on ARM64 [docs/support.md:25-36](). For GPUs, it detects tools like `nvcc` or `hipcc` on the `PATH` to compile optimized shared libraries on the fly [docs/support.md:106-115](). If no specific vendor backend is available, it defaults to Vulkan or CPU fallback [docs/support.md:40-42]().

**Sources:** [docs/support.md:21-51](), [docs/support.md:106-115](), [docs/support.md:40-42]()

## Getting Started

To run a llamafile, you generally follow a three-step process:
1. Download a pre-built `.llamafile` (e.g., Qwen3.5-0.8B) [README.md:49-50]().
2. Grant execution permissions (`chmod +x` on Unix) or add `.exe` on Windows [README.md:52-65]().
3. Execute the file directly [README.md:56]().

For a step-by-step guide, see [Quick Start](#1.2).

**Sources:** [README.md:44-65](), [docs/quickstart.md:1-35]()

## Project Structure

- **`llama.cpp/`**: The upstream inference engine and core GGML library.
- **`llamafile/`**: Core project logic, including GPU scripts (`rocm.sh`, `cuda.sh`), TinyBLAS kernels (`tinyblas.cu`), and versioning [llamafile/version.h:21-29]().
- **`docs/`**: Technical documentation and user guides.
- **`whisperfile/`**, **`transcribefile/`**, **`diffusionfile/`**: Specialized single-file tools for audio and image tasks [README.md:24]().
- **`tests/`**: Unit and integration tests, including `sandbox_test` for security verification [docs/security.md:98-106]().

**Sources:** [README.md:24](), [README.md:69-81](), [llamafile/version.h:21-29](), [docs/security.md:98-106]()

---

