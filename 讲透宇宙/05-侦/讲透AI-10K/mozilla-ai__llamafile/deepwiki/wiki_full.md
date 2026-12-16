# Page: Overview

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

# Page: Project Architecture

# Project Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_0.10.0.md](README_0.10.0.md)
- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)
- [llamafile/version.h](llamafile/version.h)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of the llamafile system, describing how its major components integrate to enable single-file distribution of Large Language Models with GPU acceleration and HTTP server capabilities. It covers the core integration of llama.cpp, Cosmopolitan Libc, and the execution modes introduced in v0.10.0.

---

## System Overview

llamafile integrates four major external components with custom infrastructure to create a portable LLM inference system:

```mermaid
graph TB
    subgraph "External Dependencies"
        LLAMA["llama.cpp<br/>LLM inference engine"]
        COSMO["Cosmopolitan Libc<br/>Cross-platform runtime"]
        GGML["ggml (via llama.cpp)<br/>Tensor operations"]
        THIRD_PARTY["third_party/<br/>Support libraries"]
    end
    
    subgraph "llamafile Core"
        LLAMAFILE_LIB["llamafile/ library<br/>llamafile.h API<br/>Global FLAG_ variables"]
        GPU_LAYER["GPU abstraction layer<br/>cuda.c, metal.c, vulkan.c"]
        TINYBLAS["tinyBLAS Kernels<br/>tinyblas_cpu_sgemm_*.cpp"]
        UTILS["Utilities<br/>zip.c, sandbox.c"]
    end
    
    subgraph "Execution Modes (v0.10.0)"
        CHATBOT_MAIN["chatbot_repl.cpp<br/>ProgramMode enum"]
        AUTO["AUTO Mode<br/>Server + Browser"]
        CHAT["CHAT Mode<br/>Interactive REPL"]
        SERVER["SERVER Mode<br/>HTTP API"]
        CLI["CLI Mode<br/>Non-interactive"]
    end
    
    subgraph "Build System"
        MAKEFILE["llamafile/BUILD.mk<br/>Component builds"]
        CONFIG["config.mk<br/>Toolchain configuration"]
        RULES["rules.mk<br/>Compilation rules"]
    end
    
    LLAMA --> LLAMAFILE_LIB
    GGML --> LLAMAFILE_LIB
    COSMO --> LLAMAFILE_LIB
    THIRD_PARTY --> LLAMAFILE_LIB
    
    LLAMAFILE_LIB --> GPU_LAYER
    LLAMAFILE_LIB --> TINYBLAS
    
    LLAMAFILE_LIB --> CHATBOT_MAIN
    CHATBOT_MAIN --> AUTO
    CHATBOT_MAIN --> CHAT
    CHATBOT_MAIN --> SERVER
    CHATBOT_MAIN --> CLI
    
    MAKEFILE --> CONFIG
    CONFIG --> RULES
```

**Sources:** [README.md:13-22](), [llamafile/version.h:21-29](), [llamafile/BUILD.mk:135-168]()

---

## Core Integration Points

### llamafile.h: Central Configuration API

The `llamafile.h` header defines the system's configuration interface through global `FLAG_` variables. These flags control all aspects of runtime behavior:

| Category | Key FLAGS | Purpose |
|----------|-----------|---------|
| GPU Control | `FLAG_gpu` | GPU backend selection (Auto/NVIDIA/AMD/Apple) [llamafile/llamafile.h:39-39]() |
| Performance | `FLAG_precise` | Forces precise math in tinyBLAS kernels [llamafile/llamafile.h:36-36]() |
| UI/UX | `FLAG_nologo`, `FLAG_ascii` | Controls branding and startup output [llamafile/llamafile.h:33-34]() |
| Content | `FLAG_nothink` | Filters reasoning/thinking tokens from output [llamafile/llamafile.h:35-35]() |
| Security | `FLAG_unsecure` | Disables pledge/unveil sandboxing [llamafile/llamafile.h:32-32]() |
| Debugging | `FLAG_verbose`, `FLAG_log_disable` | Logging and diagnostic control [llamafile/llamafile.h:31-40]() |

**Sources:** [llamafile/llamafile.h:28-40]()

### Component Integration Flow

The following diagram bridges high-level initialization concepts to specific code entities, emphasizing the transition from CPU dispatch to GPU acceleration and sandboxing.

```mermaid
graph LR
    subgraph "Entry & Config (llamafile/)"
        MAIN["chatbot_main.cpp<br/>main()"]
        LOGO["chatbot_logo.cpp<br/>llamafile_logo()"]
        SANDBOX["sandbox.c<br/>llamafile_sandbox_server()"]
    end
    
    subgraph "GPU Dispatch (llamafile/)"
        GPU_DETECT["llamafile.c<br/>llamafile_has_gpu()"]
        CUDA_LOAD["cuda.c<br/>ImportCuda()"]
        METAL_LOAD["metal.c<br/>ImportMetal()"]
        VULKAN_LOAD["vulkan.c<br/>ImportVulkan()"]
    end
    
    subgraph "Compute Backends"
        CUDA_DESC["cuda.c<br/>CUDA_DESC / ROCM_DESC"]
        METAL_DYLIB["metal.c<br/>BuildMetal()"]
        GPU_REG["gpu_backend.c<br/>gpu_backend_register()"]
    end
    
    subgraph "GGUF Handling"
        ZIP_OPEN["llamafile.c<br/>llamafile_open_zip()"]
        GGUF_LOAD["llamafile.c<br/>llamafile_open_gguf()"]
    end
    
    MAIN --> LOGO
    MAIN --> SANDBOX
    MAIN --> GPU_DETECT
    GPU_DETECT --> CUDA_LOAD
    GPU_DETECT --> METAL_LOAD
    GPU_DETECT --> VULKAN_LOAD
    
    CUDA_LOAD --> CUDA_DESC
    METAL_LOAD --> METAL_DYLIB
    CUDA_DESC --> GPU_REG
    METAL_DYLIB --> GPU_REG
    
    MAIN --> ZIP_OPEN
    ZIP_OPEN --> GGUF_LOAD
```

**Sources:** [llamafile/cuda.c:46-62](), [llamafile/llamafile.c:70-182](), [llamafile/metal.c:153-165](), [llamafile/sandbox.c:38-55]()

---

## Compute Backend Architecture

### GPU Acceleration and Dynamic Loading

GPU support is provided via dynamic loading of shared libraries (DSOs). This allows a single binary to support multiple GPU vendors without hard dependencies on proprietary drivers at build time.

*   **NVIDIA/AMD**: Handled via `cuda.c`. It attempts to load `ggml-cuda.so` (for NVIDIA) or `ggml-rocm.so` (for AMD) using `cosmo_dlopen`. It uses `gpu_backend_probe` to verify hardware availability before committing to a backend. [llamafile/cuda.c:42-82]()
*   **Apple Silicon**: Handled via `metal.c`. It extracts Metal source files from the embedded ZIP, compiles them into a self-contained dylib using the system compiler, and loads it at runtime. [llamafile/metal.c:22-31]()
*   **CPU Optimization**: The `tinyBLAS` suite provides runtime CPU dispatch to architecture-specific SIMD implementations (AVX, AVX2, AVX512, NEON) for matrix multiplication. [llamafile/BUILD.mk:175-188]()

**Sources:** [llamafile/cuda.c:42-82](), [llamafile/metal.c:92-133](), [llamafile/BUILD.mk:170-190]()

---

## Distribution Model: Actually Portable Executables

llamafile uses Cosmopolitan Libc to create "Actually Portable Executables" (APE) - single binaries that run on multiple operating systems (Linux, macOS, Windows, FreeBSD) and architectures (x86_64, aarch64).

### ZIP weights embedding

The weights (GGUF models) are embedded inside the executable as uncompressed ZIP entries. The `llamafile_open_zip` function parses the Central Directory of the ZIP file appended to the binary to locate these weights.

```mermaid
graph TB
    subgraph "Single Executable File (APE)"
        APE_HEADER["APE Header<br/>Polyglot bootloader"]
        
        subgraph "Code Segments"
            X86_CODE["x86_64 Binary Data"]
            ARM_CODE["aarch64 Binary Data"]
        end
        
        subgraph "Embedded GGUF (ZIP)"
            ZIP_EOCD["llamafile.c<br/>End of Central Directory"]
            GGUF_TENSORS["llamafile.c<br/>ZIP_CFILE_OFFSET"]
        end
    end
    
    subgraph "Runtime Access"
        MMAP["llamafile.c<br/>mmap()"]
        GGUF_PTR["llamafile.c<br/>llamafile_content()"]
    end
    
    APE_HEADER --> ZIP_EOCD
    ZIP_EOCD --> GGUF_TENSORS
    GGUF_TENSORS --> MMAP
    MMAP --> GGUF_PTR
```

**Sources:** [llamafile/llamafile.c:114-136](), [llamafile/llamafile.c:156-182](), [llamafile/zip.c:20-45]()

---

## Execution Modes (v0.10.0)

Version 0.10.0 introduces a unified entry point that manages four primary execution modes via the `ProgramMode` enumeration.

| Mode | Flag | Description |
|------|------|-------------|
| **AUTO** | Default | Automatically starts the HTTP server and opens a browser UI. [llamafile/llamafile.h:103-103]() |
| **CHAT** | `--chat` | Launches the interactive TUI/REPL mode for local conversation. [llamafile/llamafile.h:104-104]() |
| **SERVER** | `--server` | Starts the OpenAI-compatible HTTP server without opening a browser. [llamafile/llamafile.h:105-105]() |
| **CLI** | `--cli` | Executes a single prompt or batch operation. [llamafile/llamafile.h:106-106]() |

**Sources:** [README.md:29-36](), [llamafile/llamafile.h:101-107](), [llamafile/chatbot_repl.cpp:1-50]()

---

## Build System Architecture

The build system is based on GNU Make and supports multi-architecture builds.

*   **Multi-Platform Compilation**: The system uses `cosmocc` to compile C/C++ code into APE format. [llamafile/BUILD.mk:63-63]()
*   **TUI Integration**: When `LLAMAFILE_TUI` is defined, the llama.cpp server's `main()` is renamed to `server_main()` and called by llamafile's `main.cpp`. [llamafile/BUILD.mk:55-62]()
*   **Patch Management**: Changes to submodules (llama.cpp, whisper.cpp) are managed via patches to remain compatible and upstreamable. [CONTRIBUTING.md:7-8](), [llama.cpp.patches/llamafile-files/BUILD.mk:1-5]()

**Sources:** [llamafile/BUILD.mk:53-64](), [CONTRIBUTING.md:103-114](), [llama.cpp.patches/llamafile-files/BUILD.mk:18-43]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitbook.yaml](.gitbook.yaml)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/cli_arguments.md](docs/cli_arguments.md)
- [docs/images/llamafile-640x640.png](docs/images/llamafile-640x640.png)
- [docs/images/mozilla-logo-bw-rgb.png](docs/images/mozilla-logo-bw-rgb.png)
- [docs/index.md](docs/index.md)
- [docs/pre-built-llamafiles.md](docs/pre-built-llamafiles.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/running_llamafile.md](docs/running_llamafile.md)
- [docs/security.md](docs/security.md)
- [docs/support.md](docs/support.md)

</details>



This page provides technical instructions for getting started with llamafile, covering building from source, downloading pre-built executables, and utilizing the execution modes introduced in v0.10.0.

## Overview

llamafile collapses the complexity of LLMs into a single-file executable (an "Actually Portable Executable") that runs on six operating systems (Linux, macOS, Windows, FreeBSD, OpenBSD, and NetBSD) and two CPU architectures (x86-64 and ARM64) [docs/index.md:13-22](). It achieves this by combining [llama.cpp](https://github.com/ggml-org/llama.cpp) with [Cosmopolitan Libc](https://github.com/jart/cosmopolitan) [docs/index.md:18-22]().

### Data Flow and Execution Architecture

The following diagram bridges the "Natural Language Space" (user inputs) to the "Code Entity Space" (system internals).

```mermaid
graph TD
    subgraph "Natural Language Space"
    USER_PROMPT["User Query / Image Upload (/upload)"]
    end

    subgraph "Code Entity Space (llamafile)"
    MAIN_ENTRY["main() / chatbot_main()"]
    MODE_DISPATCH["ProgramMode Enum<br/>(AUTO, CHAT, SERVER, CLI)"]
    BACKEND_SELECT["GpuBackend Selection<br/>(Metal, CUDA, ROCm, Vulkan, CPU)"]
    LLAMA_CONTEXT["llama_context"]
    ZIP_FS["PKZIP /zip/ weights mapping"]
    end

    USER_PROMPT --> MAIN_ENTRY
    MAIN_ENTRY --> MODE_DISPATCH
    MODE_DISPATCH --> LLAMA_CONTEXT
    LLAMA_CONTEXT --> ZIP_FS
    LLAMA_CONTEXT --> BACKEND_SELECT
```
**Sources:** [docs/index.md:44-84](), [docs/cli_arguments.md:100-101](), [docs/running_llamafile.md:126-132]()

---

## Getting Started with Pre-built Executables

The fastest way to use llamafile is to download a model that has already been bundled with the llamafile runtime.

### 1. Download and Run
```sh
# Download Qwen3.5 0.8B (Small, fast, supports images)
curl -LO https://huggingface.co/mozilla-ai/llamafile_0.10/resolve/main/Qwen3.5-0.8B-Q8_0.llamafile

# Grant execution permissions (macOS/Linux/BSD)
chmod +x Qwen3.5-0.8B-Q8_0.llamafile

# Run it
./Qwen3.5-0.8B-Q8_0.llamafile
```
**Windows users:** Rename the file to add a `.exe` extension (e.g., `Qwen3.5-0.8B-Q8_0.llamafile.exe`) [docs/quickstart.md:17-35]().

### 2. Execution Modes (v0.10.0+)
Starting with version 0.10.0, llamafile supports four primary execution modes defined by the `ProgramMode` enumeration [docs/cli_arguments.md:100-101]():

| Mode | Flag | Description |
| :--- | :--- | :--- |
| **Combined** | (Default) | Starts a server at `localhost:8080` AND a terminal chat simultaneously [docs/running_llamafile.md:126-132](). |
| **CHAT** | `--chat` | Launches a terminal-based interactive REPL with `/commands` like `/upload` [docs/running_llamafile.md:65-71](). |
| **SERVER** | `--server` | Starts an HTTP server with a Web UI and OpenAI-compatible API [docs/running_llamafile.md:73-86](). |
| **CLI** | `--cli` | Runs a single task (e.g., `-p "prompt"`, `--image "path"`) and exits [docs/running_llamafile.md:21-30](). |

**Sources:** [docs/running_llamafile.md:21-132](), [docs/cli_arguments.md:100-101](), [docs/quickstart.md:37-45]()

---

## Building from Source

Building from source allows for custom optimizations and developer contributions.

### Prerequisites
- Modern GNU `make` (or `gmake`).
- `sha256sum`, `wget`/`curl`, and `unzip`.
- Windows users require the `cosmos bash` shell [docs/source_installation.md:1-6]().

### Build Steps
```sh
# Initialize submodules and download cosmocc
make setup

# Compile using the downloaded toolchain
.cosmocc/4.0.2/bin/make -j8

# Install (optional)
sudo .cosmocc/4.0.2/bin/make install PREFIX=/usr/local
```
**Sources:** [docs/source_installation.md:7-27]()

### GPU Support and Backend Selection
llamafile detects GPU hardware at runtime. If a compatible SDK is found, it compiles or loads an optimized module [docs/support.md:39-55]().

- **Apple Metal:** Offload is enabled by default on ARM64 macOS. Compiles a small module using Xcode Command Line Tools on the first run, stored in `$TMPDIR/.llamafile` or `$HOME/.llamafile` [docs/support.md:59-83]().
- **NVIDIA CUDA:** Detected via `nvcc` on the `PATH`. Pass `-ngl 999` to enable maximum offloading [docs/support.md:60-108]().
- **AMD ROCm:** Detected via `hipcc` on the `PATH`. Requires the HIP SDK [docs/support.md:61-111]().
- **Vulkan:** Select with `--gpu vulkan`. Covers hardware where CUDA/ROCm backends are unavailable [docs/support.md:62-62]().

```mermaid
graph LR
    subgraph "Toolchain Detection"
    PATH_ENV["PATH Environment"]
    NVCC["nvcc (NVIDIA)"]
    HIPCC["hipcc (AMD)"]
    XCODE["xcrun (Apple)"]
    VULKAN_LIB["Vulkan Loader"]
    end

    subgraph "Compilation & Loading"
    DSO_GEN["Dynamic Shared Object (.so / .dll / .dylib)"]
    LOC_PREBUILT["~/.llamafile/v/VERSION"]
    end

    PATH_ENV --> NVCC
    PATH_ENV --> HIPCC
    PATH_ENV --> XCODE
    NVCC --> DSO_GEN
    HIPCC --> DSO_GEN
    XCODE --> DSO_GEN
    VULKAN_LIB --> DSO_GEN
    DSO_GEN --> LOC_PREBUILT
```
**Sources:** [docs/support.md:39-124](), [docs/source_installation.md:29-34]()

---

## Advanced Usage: External Weights

You can use the standalone `llamafile` executable with any external `.gguf` model. This is particularly useful on Windows to bypass the 4GB executable limit or when using models larger than available RAM [docs/quickstart.md:166-174]().

```sh
# Download standalone runtime (e.g. v0.10.1)
curl -L -o llamafile.exe https://huggingface.co/mozilla-ai/llamafile_0.10/resolve/main/llamafile_0.10.1

# Download external weights
curl -L -o gpt-oss.gguf https://huggingface.co/unsloth/gpt-oss-20b-GGUF/resolve/main/gpt-oss-20b-Q5_K_S.gguf

# Run with external weights
./llamafile.exe -m gpt-oss.gguf
```
**Sources:** [docs/quickstart.md:175-181]()

---

## Creating Your Own Llamafile

A llamafile is created by bundling the `llamafile` executable, model weights, and a `.args` configuration file using the `zipalign` tool [docs/creating_llamafiles.md:1-9]().

### The `.args` File
This file defines default CLI arguments. The `/zip/` prefix is used to refer to files embedded within the executable's PKZIP structure [docs/creating_llamafiles.md:77-81]().
```text
-m
/zip/Qwen3-0.6B-Q8_0.gguf
--temp
0.6
...
```
*Note: The `...` token is replaced with user arguments provided at runtime [docs/creating_llamafiles.md:82-83].*

### Bundling with zipalign
```bash
# 1. Build or download the base executable
make o//third_party/zipalign
cp o//llamafile/llamafile my_model.llamafile

# 2. Embed weights and args (j0 = no compression for memory mapping)
o//third_party/zipalign/zipalign -j0 \
  my_model.llamafile \
  Qwen3-0.6B-Q8_0.gguf \
  .args
```
**Sources:** [docs/creating_llamafiles.md:13-21](), [docs/creating_llamafiles.md:85-96]()

---

## API Quickstart

When running in `--server` mode, llamafile exposes an OpenAI-compatible and Anthropic-compatible API at `http://localhost:8080/v1/chat/completions` [docs/quickstart.md:50-60]().

### Example Request (Python)
```python
from openai import OpenAI
client = OpenAI(base_url="http://localhost:8080/v1", api_key="sk-no-key-required")

completion = client.chat.completions.create(
    model="LLaMA_CPP",
    messages=[{"role": "user", "content": "Write a limerick about python exceptions"}]
)
print(completion.choices[0].message.content)
```
**Sources:** [docs/quickstart.md:142-157]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)
- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)

</details>



## Purpose and Scope

The Configuration System in llamafile provides a comprehensive command-line interface for controlling model loading, inference behavior, HTTP server settings, GPU acceleration, and security policies. The system exposes configuration variables through a unified `FLAG_` namespace that is parsed at startup and used throughout the runtime.

This document covers flag declaration, parsing, and integration with runtime components. For detailed information about specific flag categories, see the following child page:
- **[Model and Runtime Flags](#2.1)**: Controls model loading, context size, GPU layers, batch sizes, and runtime behavior. Documents `FLAG_gpu`, `FLAG_verbose`, `FLAG_precise`, `FLAG_nothink`, `FLAG_nocompile`, `FLAG_recompile`, `FLAG_unsecure`, and related globals.

---

## Configuration Architecture

The configuration system utilizes global variables declared as externs in the `llamafile` header. These flags are defined in [llamafile/llamafile.h:31-40]() and implemented in [llamafile/llamafile.c](). The `llamafile_get_flags()` function is declared to handle the population of these variables from `argc` and `argv` [llamafile/llamafile.h:75-75]().

### Configuration Data Flow

```mermaid
graph TB
    CLI["Command Line Arguments<br/>(argc, argv)"]
    PARSER["llamafile_get_flags()<br/>(llamafile.h:75)"]
    
    subgraph "Global Flag Variables (llamafile.h)"
        BOOL["Boolean Flags<br/>FLAG_log_disable, FLAG_nocompile, etc."]
        NUMERIC["Numeric Flags<br/>FLAG_gpu, FLAG_verbose"]
    end
    
    subgraph "Runtime Consumers"
        LOGGING["Logging System<br/>(chatbot_comm.cpp)"]
        COMPILER["GPU Compiler/Loader<br/>(metal.c / cuda.c)"]
        BACKEND["Backend Selection<br/>(llamafile.c)"]
        UI["CLI/REPL<br/>(chatbot_main.cpp / chatbot_cli.cpp)"]
        MATH["Math Kernels<br/>(tinyblas_cpu.h)"]
    end
    
    CLI --> PARSER
    PARSER --> BOOL
    PARSER --> NUMERIC
    
    BOOL --> LOGGING
    BOOL --> COMPILER
    BOOL --> UI
    BOOL --> MATH
    NUMERIC --> BACKEND
    NUMERIC --> UI
```

**Sources:** [llamafile/llamafile.h:31-40](), [llamafile/llamafile.h:75-75]()

---

## Global Flag Definitions

The following core flags are defined in the global namespace to control the fundamental behavior of the llamafile executable.

### Behavior and UI Flags

| Flag Name | Type | Purpose | Source |
|-----------|------|---------|--------|
| `FLAG_log_disable` | `bool` | Disables logging in `chatbot_comm.cpp` | [llamafile/llamafile.h:31]() |
| `FLAG_ascii` | `bool` | Uses ASCII art for logo in `chatbot_logo.cpp` | [llamafile/llamafile.h:33]() |
| `FLAG_nologo` | `bool` | Suppresses logo display in `chatbot_main.cpp` | [llamafile/llamafile.h:34]() |
| `FLAG_nothink` | `bool` | Filters thinking/reasoning content in `chatbot_cli.cpp` | [llamafile/llamafile.h:35]() |
| `FLAG_verbose` | `int` | Controls diagnostic output in main and GPU loaders | [llamafile/llamafile.h:40]() |

### Performance and Security Flags

| Flag Name | Type | Purpose | Source |
|-----------|------|---------|--------|
| `FLAG_precise` | `bool` | Forces precise math in `tinyblas_cpu.h` | [llamafile/llamafile.h:36]() |
| `FLAG_unsecure` | `bool` | Disables `pledge()` sandboxing in `sandbox.c` | [llamafile/llamafile.h:38]() |

### GPU and Compilation Flags

| Flag Name | Type | Purpose | Source |
|-----------|------|---------|--------|
| `FLAG_nocompile` | `bool` | Disables GPU library compilation in `metal.c` | [llamafile/llamafile.h:32]() |
| `FLAG_recompile` | `bool` | Forces GPU library recompilation in `metal.c` | [llamafile/llamafile.h:37]() |
| `FLAG_gpu` | `int` | GPU backend selection (AMD/Apple/NVIDIA/Vulkan) | [llamafile/llamafile.h:39]() |

---

## GPU Backend Configuration

The `FLAG_gpu` variable accepts specific integer constants to determine how llamafile interacts with hardware accelerators. The logic in `cuda.c` and `metal.c` branches based on these values to decide whether to load specific DSOs [llamafile/cuda.c:91-98]().

### GPU Selection Constants

```mermaid
graph LR
    subgraph "GPU Selection Modes (llamafile.h)"
        AUTO["LLAMAFILE_GPU_AUTO (0)"]
        DISABLE["LLAMAFILE_GPU_DISABLE (-1)"]
        AMD["LLAMAFILE_GPU_AMD (1)"]
        APPLE["LLAMAFILE_GPU_APPLE (2)"]
        NVIDIA["LLAMAFILE_GPU_NVIDIA (4)"]
        VULKAN["LLAMAFILE_GPU_VULKAN (8)"]
        ERROR["LLAMAFILE_GPU_ERROR (-2)"]
    end

    FLAG_gpu["FLAG_gpu"] --> AUTO
    FLAG_gpu --> DISABLE
    FLAG_gpu --> AMD
    FLAG_gpu --> APPLE
    FLAG_gpu --> NVIDIA
    FLAG_gpu --> VULKAN
```

**Sources:** [llamafile/llamafile.h:101-107]()

### GPU Utility Functions

The configuration system relies on several utility functions to validate and describe the GPU environment:
- `llamafile_gpu_parse(const char *)`: Converts a string argument (e.g., "nvidia") into the corresponding integer flag [llamafile/llamafile.h:114]().
- `llamafile_describe_gpu()`: Returns a human-readable string describing the detected or selected GPU [llamafile/llamafile.h:115]().
- `llamafile_early_gpu_init(char **)`: Performs early-stage initialization of GPU drivers [llamafile/llamafile.h:116]().

---

## Sandboxing and Security Configuration

The security posture is configured via `FLAG_unsecure` and specific sandbox definitions. By default, llamafile applies `pledge()` and `unveil()` (or their platform equivalents like SECCOMP/Landlock) [llamafile/llamafile.h:122-125]().

### Sandbox Status Codes

| Constant | Value | Description | Source |
|----------|-------|-------------|--------|
| `LLAMAFILE_SANDBOX_ACTIVE` | 0 | `pledge()` is active | [llamafile/llamafile.h:128]() |
| `LLAMAFILE_SANDBOX_UNSECURE` | 1 | Skipped due to `--unsecure` flag | [llamafile/llamafile.h:129]() |
| `LLAMAFILE_SANDBOX_GPU` | 2 | Skipped because a GPU backend is loaded | [llamafile/llamafile.h:130]() |
| `LLAMAFILE_SANDBOX_UNSUPPORTED` | 3 | OS cannot enforce the sandbox | [llamafile/llamafile.h:131]() |

---

## Flag Subcategories

Detailed documentation for specific flags is partitioned into the following child section:

### [Model and Runtime Flags](#2.1)
Covers flags that define the execution environment for the LLM, including:
- **GPU Management**: `FLAG_gpu`, `FLAG_nocompile`, and `FLAG_recompile`.
- **Numerical Precision**: `FLAG_precise` for tinyBLAS kernels.
- **Diagnostics**: `FLAG_verbose` levels.
- **Security**: `FLAG_unsecure` for sandbox bypass.
- **Content Filtering**: `FLAG_nothink` for reasoning models.

**Sources:** [llamafile/llamafile.h:27-41](), [llamafile/llamafile.h:121-134]()

---

# Page: Model and Runtime Flags

# Model and Runtime Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/args.cpp](llamafile/args.cpp)
- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/main.cpp](llamafile/main.cpp)
- [llamafile/metal.c](llamafile/metal.c)
- [tests/integration/README.md](tests/integration/README.md)
- [tests/integration/pyproject.toml](tests/integration/pyproject.toml)
- [tests/integration/tests/test_help.py](tests/integration/tests/test_help.py)
- [tests/integration/tests/test_ssl.py](tests/integration/tests/test_ssl.py)

</details>



## Purpose and Scope

This page documents the configuration flags that control model loading, GPU acceleration, context management, and runtime behavior in llamafile. These flags are declared as external global variables in [llamafile/llamafile.h:31-40]() and are primarily parsed and initialized during the early startup phase of the executable. They configure the underlying llama.cpp inference engine, the TinyBLAS compute kernels, the sandbox environment, and the dynamic GPU loading system.

## Flag Architecture

In llamafile, flags are managed as global state to ensure consistency across various subsystems, including the HTTP server, CLI, and dynamically loaded GPU backends. The parsing logic is centralized in `lf::parse_llamafile_args`, which filters out llamafile-specific flags before passing the remaining arguments to the llama.cpp core.

Title: Flag Data Flow and Consumers
```mermaid
flowchart TD
    subgraph "Declaration Space [llamafile/llamafile.h]"
        extern_bool["extern bool FLAG_log_disable"]
        extern_gpu["extern int FLAG_gpu"]
        extern_verbose["extern int FLAG_verbose"]
        extern_un["extern bool FLAG_unsecure"]
        extern_think["extern bool FLAG_nothink"]
    end

    subgraph "Initialization [llamafile/args.cpp]"
        INIT["lf::parse_llamafile_args()"]
        EGPU["llamafile_early_gpu_init()"]
    end

    subgraph "Runtime Consumers"
        CHAT_CLI["chatbot_cli.cpp<br/>Uses FLAG_nothink"]
        METAL_C["llamafile/metal.c<br/>Uses FLAG_nocompile, FLAG_recompile"]
        TINYBLAS["tinyblas_cpu.h<br/>Uses FLAG_precise"]
        CUDA_C["llamafile/cuda.c<br/>Uses FLAG_gpu, FLAG_verbose"]
        SANDBOX["sandbox.c<br/>Uses FLAG_unsecure"]
    end

    extern_bool --> INIT
    extern_gpu --> EGPU
    extern_un --> INIT
    INIT --> CHAT_CLI
    INIT --> METAL_C
    INIT --> TINYBLAS
    INIT --> SANDBOX
    EGPU --> CUDA_C
```

**Sources:** [llamafile/llamafile.h:31-40](), [llamafile/args.cpp:44-97](), [llamafile/args.cpp:49]()

## Global Configuration Flags

The following flags are declared in the core header and control fundamental aspects of the executable's behavior.

| Flag Variable | Type | CLI Equivalent | Purpose |
| :--- | :--- | :--- | :--- |
| `FLAG_log_disable` | `bool` | N/A | Disables all logging output in `chatbot_comm.cpp`. |
| `FLAG_nocompile` | `bool` | N/A | Prevents dynamic compilation of GPU kernels in `metal.c`. |
| `FLAG_ascii` | `bool` | `--ascii` | Forces ASCII-only art for logos in `chatbot_logo.cpp`. |
| `FLAG_nologo` | `bool` | `--nologo` | Suppresses the display of the llamafile logo at startup. |
| `FLAG_nothink` | `bool` | `--nothink` | Filters out reasoning tags (e.g., `<think>`) from model output. |
| `FLAG_precise` | `bool` | N/A | Forces precise mathematical operations in `tinyblas_cpu.h`. |
| `FLAG_recompile` | `bool` | N/A | Forces recompilation of GPU libraries even if cached. |
| `FLAG_unsecure` | `bool` | `--unsecure` | Disables `pledge()`/`SECCOMP` sandboxing. |
| `FLAG_gpu` | `int` | `--gpu` | Selects the GPU backend (AMD, Apple, NVIDIA, Vulkan, or Auto). |
| `FLAG_verbose` | `int` | `--verbose` | Enables verbose diagnostic output for GPU and runtime. |

**Sources:** [llamafile/llamafile.h:31-40](), [llamafile/args.cpp:82-93](), [llamafile/args.cpp:31-42]()

## GPU Backend Selection

The `FLAG_gpu` variable controls which compute backend is utilized for matrix multiplications. Llamafile uses a dynamic detection system to choose the best available hardware at runtime, often involving out-of-process probing on Windows to prevent driver crashes from corrupting the main process.

### GPU Mode Constants
The following integer constants are used to set and check `FLAG_gpu`:

| Constant | Value | Description |
| :--- | :--- | :--- |
| `LLAMAFILE_GPU_ERROR` | `-2` | Indicates a failure in GPU detection or initialization. |
| `LLAMAFILE_GPU_DISABLE` | `-1` | Forces CPU-only execution. |
| `LLAMAFILE_GPU_AUTO` | `0` | Automatically detects the best available GPU (Default). |
| `LLAMAFILE_GPU_AMD` | `1` | Forces the use of the ROCm/HIP backend. |
| `LLAMAFILE_GPU_APPLE` | `2` | Forces the use of the Metal backend. |
| `LLAMAFILE_GPU_NVIDIA` | `4` | Forces the use of the CUDA backend. |
| `LLAMAFILE_GPU_VULKAN` | `8` | Forces the use of the Vulkan backend. |

**Sources:** [llamafile/llamafile.h:101-107]()

### Detection and Initialization Flow
Llamafile performs an "early" GPU initialization to determine hardware capabilities before the full model is loaded into memory. This involves probing for DSOs (Dynamic Shared Objects) and checking for compatible hardware devices.

Title: GPU Initialization and Probe Logic
```mermaid
flowchart TD
    START["Entry Point [llamafile/main.cpp]"] --> EARLY["llamafile_early_gpu_init()"]
    EARLY --> PARSE["llamafile_gpu_parse()"]
    PARSE --> TRY_LOAD["llamafile_try_load_prebuilt_dso()"]
    
    subgraph "Dynamic Probing [llamafile/cuda.c]"
        TRY_LOAD --> CHECK_CUDA["llamafile_has_cuda()"]
        TRY_LOAD --> CHECK_AMD["llamafile_has_amd_gpu()"]
    end
    
    subgraph "Dynamic Probing [llamafile/metal.c]"
        TRY_LOAD --> CHECK_METAL["llamafile_has_metal()"]
    end

    CHECK_CUDA --> PROBE_OOP{"IsWindows()?"}
    PROBE_OOP -- Yes --> OOP["gpu_backend_probe_oop()"]
    PROBE_OOP -- No --> IP["gpu_backend_probe()"]
    
    OOP --> REG["gpu_backend_register()"]
    IP --> REG
    
    REG --> RESULT["Set FLAG_gpu"]
```

**Sources:** [llamafile/llamafile.h:109-117](), [llamafile/cuda.c:76-82](), [llamafile/cuda.c:126-130](), [llamafile/args.cpp:49]()

## Sandboxing and Security Flags

Llamafile implements security via `pledge()` (syscall filtering) and `unveil()` (filesystem path confinement). These are controlled by `FLAG_unsecure` and `FLAG_confine_reads`.

### Security Policy Gate
The function `sandbox_skip_status()` in `sandbox.c` acts as a centralized gate for determining if a sandbox should be applied based on the current configuration and hardware.

| Condition | Status Code | Result |
| :--- | :--- | :--- |
| `FLAG_unsecure == true` | `LLAMAFILE_SANDBOX_UNSECURE` | Sandbox skipped by user request. |
| `llamafile_has_gpu() == true` | `LLAMAFILE_SANDBOX_GPU` | Sandbox skipped (GPU drivers require /dev access). |
| OS unsupported | `LLAMAFILE_SANDBOX_UNSUPPORTED` | Sandbox skipped (Non-Linux/OpenBSD). |
| Default | `LLAMAFILE_SANDBOX_ACTIVE` | Sandbox is applied. |

**Sources:** [llamafile/llamafile.h:121-135](), [llamafile/args.cpp:92-96]()

## Runtime Utility Functions

Llamafile provides several utility functions to handle the environment and file system, which are influenced by runtime flags.

### File and Directory Utilities
- **`llamafile_has(char **list, const char *arg)`**: A helper to check if a specific string exists within a list of arguments. [llamafile/llamafile.c:79]()
- **`llamafile_get_app_dir(char *path, size_t size)`**: Retrieves the directory where the llamafile executable or its assets are stored. [llamafile/llamafile.c:80]()
- **`llamafile_extract(const char *zip_path, const char *dest)`**: Extracts embedded assets (like GPU DSOs) from the APE/ZIP structure. [llamafile/llamafile.c:82]()
- **`llamafile_is_file_newer_than(const char *a, const char *b)`**: Used to determine if GPU kernels need recompilation. [llamafile/llamafile.c:83]()

### GPU Logging Control
Llamafile allows redirecting or silencing logs from the GPU backends via specific callback setters.

- **`llamafile_cuda_log_set`**: Configures logging for the CUDA/ROCm dynamic library. [llamafile/cuda.c:190]()
- **`llamafile_metal_log_set`**: Configures logging for the Metal dynamic library. [llamafile/metal.c:143]()

**Sources:** [llamafile/llamafile.h:79-83](), [llamafile/cuda.c:190-191](), [llamafile/metal.c:143-150]()

---

# Page: Core Inference Engine

# Core Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llama.cpp.patches/patches/common_arg.cpp.patch](llama.cpp.patches/patches/common_arg.cpp.patch)
- [llama.cpp.patches/patches/common_common.cpp.patch](llama.cpp.patches/patches/common_common.cpp.patch)
- [llama.cpp.patches/patches/tools_server_server-models.cpp.patch](llama.cpp.patches/patches/tools_server_server-models.cpp.patch)
- [llama.cpp.patches/patches/tools_server_server.cpp.patch](llama.cpp.patches/patches/tools_server_server.cpp.patch)
- [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch](llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)

</details>



## Purpose and Scope

The Core Inference Engine is the heart of llamafile, responsible for loading language models, managing computational state, and executing token generation. This page documents the high-level architecture of the inference engine powered by llama.cpp and the underlying GGML tensor library. It bridges the gap between high-level application logic and low-level hardware acceleration.

Llamafile integrates a heavily patched version of llama.cpp to enable multi-platform portability via Cosmopolitan Libc. These patches handle ABI compatibility for GPU backends, cross-module memory management, and OS-specific threading workarounds.

For detailed information about specific subsystems:
- **Model and Context Management**: See [Model and Context Management](#3.1) for how GGUF models are mapped into memory and managed via `llama_context`.
- **Tokenization and Chat Templates**: See [Tokenization and Chat Templates](#3.2) for text processing and the `common_chat_msg` pipeline.
- **Sampling and Generation**: See [Sampling and Generation](#3.3) for the sampling pipeline and token selection strategies.

Sources: [llama.cpp.patches/llamafile-files/BUILD.mk:50-54](), [llamafile/BUILD.mk:135-167]()

## Architecture Overview

The Core Inference Engine integrates llama.cpp as the primary LLM inference library. Llamafile provides wrapper functionality for model loading, memory warmup, and thread management, while llama.cpp handles the actual neural network execution. The engine supports a vast array of model architectures, including Llama, Mistral, Qwen, and DeepSeek [llama.cpp.patches/llamafile-files/BUILD.mk:53-190]().

### Core Components and Their Relationships

**Inference Engine Component Architecture**

```mermaid
graph TB
    subgraph "Application_Layer"
        CLI["llamafile_CLI<br/>chatbot_main.cpp"]
        SERVER["llamafile_HTTP_Server<br/>server_main()"]
    end
    
    subgraph "Llamafile_Integration"
        OPEN["llamafile_open_gguf()<br/>Model_file_access"]
        SCHLEP["llamafile_schlep()<br/>Memory_warmup"]
        GPU_FIT["common_fit_params()<br/>VRAM_Estimation"]
    end
    
    subgraph "llama.cpp_Inference_Engine"
        LOAD["llama_load_model_from_file()"]
        MODEL["llama_model<br/>Weights_&_Metadata"]
        CTX_NEW["llama_new_context_with_model()"]
        CONTEXT["llama_context<br/>KV_Cache_&_State"]
        DECODE["llama_decode()"]
        SAMPLING["llama_sampling_context<br/>Sampling_State"]
    end
    
    subgraph "GGML_Tensor_Library"
        TENSOR["ggml_tensor<br/>N-dimensional_Arrays"]
        CGRAPH["ggml_cgraph<br/>Computation_DAG"]
        BACKEND["ggml_backend<br/>Device_Abstraction"]
        COMPUTE["ggml_backend_graph_compute()"]
    end
    
    subgraph "Compute_Backends"
        CPU["ggml_backend_cpu"]
        CUDA["ggml_backend_cuda"]
        METAL["ggml_backend_metal"]
    end
    
    CLI --> OPEN
    SERVER --> OPEN
    OPEN --> LOAD
    LOAD --> MODEL
    MODEL --> SCHLEP
    SCHLEP --> CTX_NEW
    CTX_NEW --> CONTEXT
    
    CONTEXT --> DECODE
    DECODE --> CGRAPH
    CGRAPH --> COMPUTE
    COMPUTE --> BACKEND
    
    DECODE --> SAMPLING
    
    BACKEND --> CPU
    BACKEND --> CUDA
    BACKEND --> METAL
    
    GPU_FIT --> BACKEND
```

Sources: [llama.cpp.patches/llamafile-files/BUILD.mk:18-47](), [llama.cpp.patches/llamafile-files/BUILD.mk:53-190](), [llama.cpp.patches/patches/common_common.cpp.patch:97-129](), [llama.cpp.patches/patches/tools_server_server.cpp.patch:55-84]()

## Primary Data Structures

The inference engine is built around several core data structures that maintain model state and computation:

### llama_model

The `llama_model` structure holds the neural network weights, architecture metadata, and vocabulary. It is immutable after loading and can be shared across multiple contexts. Llamafile supports an extensive list of model families, from standard Transformers to MoE (Mixture of Experts) and Mamba architectures [llama.cpp.patches/llamafile-files/BUILD.mk:55-188]().

### llama_context

The `llama_context` maintains the runtime state for inference, including the KV (key-value) cache. Llamafile patches ensure that `llama_context` initialization correctly estimates VRAM requirements, including extra reservations for multimodal projectors (`mmproj`) when using GPU acceleration [llama.cpp.patches/patches/common_common.cpp.patch:103-121]().

**llama_context and Backend Interface**

```mermaid
graph LR
    CTX["llama_context"]
    
    CTX --> MODEL["llama_model*"]
    CTX --> BUF["ggml_backend_buffer"]
    
    BUF --> IFACE["ggml_backend_buffer_i<br/>Interface_vtable"]
    IFACE --> CALL["GGML_CALL<br/>ABI_Stable_Callbacks"]
    IFACE --> FREE["free_struct<br/>Cross-module_cleanup"]
    
    subgraph "Patched_Function_Pointers"
        FREE
        CALL
    end
```

Sources: [llama.cpp.patches/llamafile-files/BUILD.mk:50-54](), [llamafile/BUILD.mk:135-167]()

## Inference Execution Flow

The inference process follows a structured pipeline from model initialization through token generation. Llamafile enhances this pipeline with platform-aware logic for core detection and signal handling.

### Platform-Aware Initialization
Llamafile uses Cosmopolitan Libc to detect the host OS at runtime (e.g., `IsLinux()`) to correctly calculate the number of physical CPU cores for the thread pool [llama.cpp.patches/patches/common_common.cpp.patch:20-50](). This is critical because `cosmocc` cross-compiles for both Linux and macOS simultaneously, making compile-time checks insufficient [llama.cpp.patches/patches/common_common.cpp.patch:21-23]().

### Threading and Signal Safety
To prevent crashes during long-running inference tasks on macOS (XNU), llamafile replaces untimed `condition_variable::wait()` calls with 30-second `wait_for()` loops [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:16-30](). Additionally, it blocks signals like `SIGINT` on worker threads to avoid `EINTR` exceptions that could terminate the process [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:67-82]().

**Inference Pipeline with Signal Management**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Srv as "Server/Queue Thread"
    participant Llama as "llama.cpp Engine"
    
    App->>Srv: Request Inference
    Note over Srv: pthread_sigmask(SIG_BLOCK, ...)<br/>Prevent EINTR
    
    Srv->>Llama: llama_decode()
    Llama->>Llama: Build Graph
    
    loop "Wait for Compute"
        Srv->>Srv: cv.wait_for(30s)
        Note over Srv: Workaround XNU futex timeout
    end
    
    Llama-->>Srv: Logits
    Srv-->>App: Result
```

Sources: [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:93-99](), [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:8-23](), [llama.cpp.patches/patches/common_common.cpp.patch:18-50]()

## Memory and Backend Management

### Cross-Module Memory
When GPU backends (CUDA, Metal, Vulkan) are loaded, llamafile ensures that memory management remains consistent across the host binary and dynamic libraries. This includes specific handling for TLS certificate paths in the HTTP server, where the CA bundle is zipped directly into the APE executable [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:46-66]().

### Model Loading and Sandboxing
Llamafile introduces a sandboxing layer (using `pledge()` and `unveil()`) that is applied just before the model is loaded [llama.cpp.patches/patches/tools_server_server.cpp.patch:92-111](). This ensures that untrusted GGUF data is parsed within a restricted environment. The sandbox allows read access to the model path, multimodal projector path, and lora adapters while restricting write access to specific paths like the prompt cache [llama.cpp.patches/patches/tools_server_server.cpp.patch:127-140]().

Sources: [llama.cpp.patches/patches/tools_server_server.cpp.patch:92-150](), [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:60-66]()

---

# Page: Model and Context Management

# Model and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/zip.c](llamafile/zip.c)
- [llamafile/zip.h](llamafile/zip.h)

</details>



This page documents how llamafile loads GGUF model files, manages memory mapping, and handles model lifecycle. It covers the `llamafile` abstraction layer that provides unified access to models stored either as standalone files or embedded within ZIP archives.

For information about tokenization and vocabulary handling, see [Tokenization and Vocabulary](3.2). For details on the HTTP server's context slot management system, see [Slot Management](5.4). For information about embedding models in executables, see [Embedded Model Format](7.2).

## Overview

The model loading system provides a unified interface for accessing GGUF model files regardless of their storage format. Models can be:

- **Standalone files**: Regular `.gguf` files on the filesystem.
- **ZIP-embedded**: Models stored within a ZIP archive (including the executable itself).
- **Aligned ZIP-embedded**: Models stored with specific byte alignment (typically 64KB) for GPU direct access via memory mapping.

The system uses memory mapping for efficient access and includes optional multi-threaded warmup via `llamafile_schlep` to preload model data into physical memory.

## Model File Abstraction

### The llamafile Structure

The `struct llamafile` provides a unified interface for file access, abstracting whether the data is coming from a standard file handle or a memory-mapped ZIP entry.

```mermaid
classDiagram
    class llamafile {
        +FILE* "fp"
        +size_t "size"
        +char* "content"
        +size_t "position"
        +void* "mapping"
        +size_t "mapsize"
        +char "fname[PATH_MAX]"
        +atomic_int "refs"
    }
    note for llamafile "Defined in llamafile/llamafile.c"
    
    class "File_Mode" {
        fp: "FILE handle"
        size: "from fstat"
        mapping: "NULL"
    }
    
    class "ZIP_Mode" {
        fp: "NULL"
        content: "mmap pointer"
        mapping: "mmap base"
        position: "current offset"
    }
    
    llamafile <|-- "File_Mode"
    llamafile <|-- "ZIP_Mode"
```

**Sources:** [llamafile/llamafile.c:59-68]()

The structure has two operational modes based on how the model was opened:

| Mode | `fp` | `mapping` | `content` | Description |
|------|------|-----------|-----------|-------------|
| **File** | Set | NULL | NULL | Standard file I/O via `fopen()` [llamafile/llamafile.c:246-262]() |
| **ZIP** | NULL | Set | Set | Memory-mapped ZIP content [llamafile/llamafile.c:214-233]() |

### API Functions

The following functions manage the lifecycle and access to a `llamafile` instance. These are defined in `llamafile.c` and declared in `llamafile.h`.

| Function | Purpose |
|----------|---------|
| `llamafile_open_gguf()` | Opens model from file or ZIP [llamafile/llamafile.c:264-305]() |
| `llamafile_fp()` | Returns FILE pointer (or NULL) [llamafile/llamafile.c:323-325]() |
| `llamafile_content()` | Returns memory-mapped pointer [llamafile/llamafile.c:319-321]() |
| `llamafile_size()` | Returns total size [llamafile/llamafile.c:327-329]() |
| `llamafile_tell()` / `llamafile_seek()` | Position management [llamafile/llamafile.c:331-353]() |
| `llamafile_read()` / `llamafile_write()` | I/O operations [llamafile/llamafile.c:355-390]() |
| `llamafile_ref()` / `llamafile_unref()` | Reference counting [llamafile/llamafile.c:401-413]() |
| `llamafile_close()` | Closes and frees resources [llamafile/llamafile.c:415-417]() |

**Sources:** [llamafile/llamafile.c:307-417](), [llamafile/llamafile.h:48-61]()

## Model Loading Flow

### llamafile_open_gguf Entry Point

`llamafile_open_gguf` implements a multi-stage fallback strategy to find the model data.

```mermaid
flowchart TD
    Start["llamafile_open_gguf(fname, mode)"]
    
    CheckAt{"Contains '@'?"}
    Start --> CheckAt
    
    SplitPath["Split into:<br/>archive @ entry"]
    CheckAt -->|Yes| SplitPath
    SplitPath --> OpenZipDirect["llamafile_open_zip(archive, entry, mode)"]
    
    TryFile["llamafile_open_file(fname, mode)"]
    CheckAt -->|No| TryFile
    
    FileSuccess{"Success?"}
    TryFile --> FileSuccess
    
    CheckEnoent{"errno == ENOENT?"}
    FileSuccess -->|No| CheckEnoent
    
    ReturnError["Return NULL<br/>errno set"]
    CheckEnoent -->|No| ReturnError
    
    TryExe["Try ZIP in executable:<br/>GetProgramExecutableName()"]
    CheckEnoent -->|Yes| TryExe
    
    OpenZipExe["llamafile_open_zip(exe, fname, mode)"]
    TryExe --> OpenZipExe
    
    ZipSuccess{"Success?"}
    OpenZipExe --> ZipSuccess
    OpenZipDirect --> ZipSuccess
    
    ZipSuccess -->|No| ReturnError
    
    ReadHeader["pread(fd, buf, 8, 0)"]
    FileSuccess -->|Yes| ReadHeader
    
    CheckGGUF{"Magic == 'GGUF'<br/>or 'ggml'?"}
    ReadHeader --> CheckGGUF
    
    ReturnFile["Return llamafile*<br/>(File mode)"]
    CheckGGUF -->|Yes| ReturnFile
    
    CloseReopenZip["Close file<br/>llamafile_open_zip(fname, NULL, mode)"]
    CheckGGUF -->|No| CloseReopenZip
    
    CloseReopenZip --> ZipSuccess
    
    ReturnZip["Return llamafile*<br/>(ZIP mode)"]
    ZipSuccess -->|Yes| ReturnZip
```

**Sources:** [llamafile/llamafile.c:264-305]()

The function allows flexible model specification:
- `model.gguf`: Standalone file or search within the current executable.
- `archive.zip@model.gguf`: Explicitly targets an entry within a specific ZIP archive.
- `llamafile`: If no filename is provided, it searches for the first `.gguf` in the executable's ZIP store.

## ZIP Archive Access

### ZIP Structure Parsing

The system reads PKZIP archives to locate embedded models using `llamafile_open_zip`.

```mermaid
flowchart TD
    Start["llamafile_open_zip(prog, fname, mode)"]
    
    OpenFile["fd = open(prog, O_RDONLY)"]
    Start --> OpenFile
    
    ReadLast64["Read last 64KB:<br/>Search for EOCD"]
    OpenFile --> ReadLast64
    
    SearchEocd{"Found EOCD<br/>signature?"}
    ReadLast64 --> SearchEocd
    
    Failed["Return NULL"]
    SearchEocd -->|No| Failed
    
    ParseEocd["Extract:<br/>- cnt (record count)<br/>- off (CDIR offset)<br/>- amt (CDIR size)"]
    SearchEocd -->|Yes| ParseEocd
    
    ReadCdir["pread CDIR:<br/>cdirdata = malloc(amt)<br/>pread(fd, cdirdata, amt, off)"]
    ParseEocd --> ReadCdir
    
    IterateEntries["Iterate CDIR entries"]
    ReadCdir --> IterateEntries
    
    CheckMatch{"Entry name<br/>matches fname<br/>or '*.gguf'?"}
    IterateEntries --> CheckMatch
    
    NextEntry["Next entry"]
    CheckMatch -->|No| NextEntry
    NextEntry --> IterateEntries
    
    CheckFound{"Found entries?"}
    CheckMatch -->|Yes| CheckFound
    
    CheckUnique{"Exactly one<br/>match?"}
    CheckFound -->|Yes| CheckUnique
    CheckFound -->|No| Failed
    
    CheckUnique -->|No| Failed
    
    CheckCompression{"Compression<br/>== NONE?"}
    CheckUnique -->|Yes| CheckCompression
    
    CheckCompression -->|No| Failed
    
    ReadLfile["Read local file header<br/>to get content offset"]
    CheckCompression -->|Yes| ReadLfile
    
    CalculateOffset["Content offset =<br/>CDIR offset + LFILE header size"]
    ReadLfile --> CalculateOffset
    
    CheckAlign{"Offset &<br/>16383 == 0?"}
    CalculateOffset --> CheckAlign
    
    WarnAlign["fprintf: 'use zipalign'"]
    CheckAlign -->|No| WarnAlign
    
    Mmap["mmap(0, size, PROT_READ,<br/>MAP_SHARED, fd, mapoff)"]
    CheckAlign -->|Yes| Mmap
    WarnAlign --> Mmap
    
    SetupFile["Setup llamafile:<br/>- content = mapping + skew<br/>- size, position = 0"]
    Mmap --> SetupFile
    
    Return["Return llamafile*"]
    SetupFile --> Return
```

**Sources:** [llamafile/llamafile.c:70-244]()

### EOCD and ZIP64 Support

The system searches backwards through the last 64KB of the file for:
1. **ZIP64 EOCD Locator** (`kZipCdir64LocatorMagic = 0x07064b50`) [llamafile/zip.h:83]()
2. **Standard EOCD** (`kZipCdirHdrMagic = 0x06054b50`) [llamafile/zip.h:69]()

Both ZIP32 and ZIP64 formats are supported via macros like `ZIP_CDIR64_RECORDS` and `ZIP_CDIR_RECORDS`, enabling models larger than 4GB.

**Sources:** [llamafile/llamafile.c:111-133](), [llamafile/zip.h:173-201](), [llamafile/zip.c:21-65]()

### Entry Matching Logic

When no filename is specified, the system finds the first entry with a `.gguf` extension (case-insensitive).

```c
// From llamafile/llamafile.c:170-172
if ((fname ? (fname_len == entry_name_len && !memcmp(fname, entry_name_bytes, fname_len))
           : (entry_name_len > 5 &&
              !memcasecmp(entry_name_bytes + entry_name_len - 5, ".gguf", 5))))
```

**Sources:** [llamafile/llamafile.c:170-172]()

## Memory Mapping and Alignment

### Memory Mapping Strategy

ZIP-embedded models use `mmap()` for zero-copy access. Because `mmap` requires page-aligned offsets, the system calculates a "skew" to find the actual data within the mapped page.

```mermaid
graph TB
    subgraph "File_Layout"
        FileStart["File Start"]
        ZipHeader["ZIP Headers"]
        LfileHdr["Local File Header<br/>Variable size"]
        Alignment["Padding<br/>(alignment gap)"]
        ModelData["Model Data<br/>(GGUF content)"]
        CentralDir["Central Directory"]
        EOCD["End of Central Dir"]
    end
    
    subgraph "Memory_Mapping"
        PageBoundary["Page-aligned<br/>mapoff"]
        Skew["Skew bytes<br/>(page offset)"]
        Content["content pointer<br/>(actual data)"]
    end
    
    FileStart --> ZipHeader
    ZipHeader --> LfileHdr
    LfileHdr --> Alignment
    Alignment --> ModelData
    ModelData --> CentralDir
    CentralDir --> EOCD
    
    PageBoundary -.->|"maps to"| ZipHeader
    Skew -.->|"offset within page"| Alignment
    Content -.->|"points to"| ModelData
```

**Sources:** [llamafile/llamafile.c:214-233]()

### Alignment Calculation

The mapping offset is rounded down to the system's page size (granularity), and the difference is stored as `skew`.

```c
// From llamafile/llamafile.c:215-218
long pagesz = sysconf(_SC_GRANSIZE);
off_t mapoff = off & -pagesz;        // Round down to page boundary
long skew = off - mapoff;             // Bytes into the page
file->mapsize = skew + file->size;    // Total mapping size
```

**Sources:** [llamafile/llamafile.c:215-223]()

### Alignment Warning

GPU backends (especially Metal) require 16KB alignment for direct memory access. If the offset is not aligned, a warning is issued recommending the use of `zipalign`.

```c
// From llamafile/llamafile.c:210-212
if (off & 16383)
    fprintf(stderr, "%s: warning: use zipalign (rather than zip) to create llamafiles\n",
            file->fname);
```

**Sources:** [llamafile/llamafile.c:210-212]()

## Memory Warmup System

### llamafile_schlep Function

The `llamafile_schlep()` function is declared in `llamafile.h` and is responsible for preloading memory-mapped data into physical RAM. It touches each page of the model, forcing the OS to perform page faults and populate the file cache.

**Sources:** [llamafile/llamafile.h:73]()

## Reference Counting

The `llamafile` structure uses atomic reference counting to manage its lifecycle safely in multi-threaded environments.

```c
// From llamafile/llamafile.c:401-413
void llamafile_ref(struct llamafile *file) {
    atomic_fetch_add(&file->refs, 1);
}

void llamafile_unref(struct llamafile *file) {
    if (atomic_fetch_sub(&file->refs, 1) == 1) {
        llamafile_close_impl(file);
    }
}
```

**Sources:** [llamafile/llamafile.c:67](), [llamafile/llamafile.c:401-413]()

## I/O Operations

### Dual-Mode Read/Write

The API provides unified I/O regardless of whether the model is a standard file or memory-mapped.

```c
// From llamafile/llamafile.c:355-373
long llamafile_read(struct llamafile *file, void *ptr, size_t len) {
    if (!file->fp) {
        // ZIP mode: copy from memory-mapped region
        size_t remain = file->size - file->position;
        size_t amt = Min(len, remain);
        memcpy(ptr, file->content + file->position, amt);
        file->position += amt;
        return amt;
    }
    // File mode: use standard I/O
    return fread(ptr, 1, len, file->fp);
}
```

**Sources:** [llamafile/llamafile.c:355-390]()

### Seek Operations

Seeking is handled by either updating the internal `position` counter (for memory-mapped ZIPs) or calling `fseek` (for regular files).

```c
// From llamafile/llamafile.c:337-353
bool llamafile_seek(struct llamafile *file, size_t offset, int whence) {
    if (!file->fp) {
        switch (whence) {
            case SEEK_SET: file->position = offset; break;
            case SEEK_CUR: file->position += offset; break;
            case SEEK_END: file->position = file->size + offset; break;
            default: return false;
        }
        return true;
    }
    return !fseek(file->fp, (long)offset, whence);
}
```

**Sources:** [llamafile/llamafile.c:337-353]()

---

# Page: Tokenization and Chat Templates

# Tokenization and Chat Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/patches/common_arg.cpp.patch](llama.cpp.patches/patches/common_arg.cpp.patch)
- [llama.cpp.patches/patches/common_common.cpp.patch](llama.cpp.patches/patches/common_common.cpp.patch)
- [llama.cpp.patches/patches/tools_server_server-models.cpp.patch](llama.cpp.patches/patches/tools_server_server-models.cpp.patch)
- [llama.cpp.patches/patches/tools_server_server.cpp.patch](llama.cpp.patches/patches/tools_server_server.cpp.patch)
- [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch](llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch)
- [llamafile/llama.cpp](llamafile/llama.cpp)
- [llamafile/llama.h](llamafile/llama.h)

</details>



This page details how llamafile manages the conversion of natural language into model-compatible tensors and the application of chat templates. llamafile integrates custom patches into the `llama.cpp` core to provide enhanced performance, unified argument handling for multimodal and chat-based execution modes, and Cosmopolitan Libc compatibility for cross-platform execution.

## Overview

Tokenization in llamafile is handled through the `llama_model` and `llama_context` interfaces, wrapped by llamafile-specific utility functions. For interactive and server-based use cases, llamafile utilizes a "common" pipeline (patched from `llama.cpp`) to handle chat templates, which format raw user messages into the specific prompt structures required by models (e.g., Llama-3, ChatML, or Mistral).

### Key Integration Points
*   **Argument Parsing**: Patched in `common/arg.cpp` to support Cosmopolitan-specific path limits and environment variables [llama.cpp.patches/patches/common_arg.cpp.patch:1-12]().
*   **Context Management**: llamafile provides wrappers for tokenization and piece conversion that handle buffer resizing and special token parsing [llamafile/llama.cpp:32-65]().
*   **Multimodal Pipeline**: Integrates multimodal logic for interleaving text tokens with image embeddings during evaluation [llama.cpp.patches/patches/common_common.cpp.patch:104-120]().

---

## The Tokenization Flow

The primary entry point for tokenization is `llamafile_tokenize`. This function wraps the `llama_tokenize` API, providing automatic result vector resizing and handling of special tokens.

### Tokenization Utilities
llamafile defines several helper functions in `llamafile/llama.cpp` to simplify interaction with the `llama.cpp` vocabulary:

| Function | Source | Description |
| :--- | :--- | :--- |
| `llamafile_token_eot` | [llamafile/llama.cpp:24-30]() | Retrieves the End-of-Turn token, falling back to EOS if EOT is null. |
| `llamafile_token_to_piece` | [llamafile/llama.cpp:32-47]() | Converts a single token to its string representation, handling buffer growth. |
| `llamafile_tokenize` | [llamafile/llama.cpp:49-65]() | Converts text to a vector of tokens, supporting special token parsing. |

### Tokenization Data Flow Diagram
This diagram bridges the Natural Language Space to the Code Entity Space, showing how user text is transformed into tokens.

"Tokenization Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Input (Text)"]
    end

    subgraph "Code Entity Space (llamafile/llama.cpp)"
        Input --> L_TOK["llamafile_tokenize()"]
        L_TOK --> L_WRAP["llama_tokenize() wrapper"]
        L_WRAP -->|Success| RET["std::vector<llama_token>"]
        L_WRAP -->|Insufficient Space| RESIZE["result.resize(-n_tokens)"]
        RESIZE --> L_WRAP
    end

    subgraph "Inference Engine (llama.cpp)"
        L_WRAP --> CORE["llama_tokenize (llama.cpp core)"]
    end
```
Sources: [llamafile/llama.h:44-47](), [llamafile/llama.cpp:24-65]()

---

## Chat Template Application and Server Integration

The application of chat templates occurs within the `common` library, which is shared between the `server` and `chatbot` modes. llamafile applies significant patches to the `llama.cpp` server and common utilities to support its unique distribution model.

### Cosmocc Runtime Detection
Because llamafile is built as an Actually Portable Executable (APE) using Cosmopolitan Libc, it cannot rely on compile-time OS macros. `common_cpu_get_num_physical_cores` is patched to detect the host OS (Linux vs macOS) at runtime to correctly identify core topology [llama.cpp.patches/patches/common_common.cpp.patch:20-50](). Similarly, filesystem paths for configuration and cache are resolved at runtime [llama.cpp.patches/patches/common_common.cpp.patch:59-93]().

### Multimodal Memory Fitting
llamafile patches `common_init_result` to handle multimodal projection (`mmproj`) models. If a vision model is specified, the system queries the GGUF file to estimate the required VRAM and reserves extra device memory during the parameter-fitting phase [llama.cpp.patches/patches/common_common.cpp.patch:104-120]().

### Server and Threading Fixes
llamafile implements several workarounds for Cosmopolitan-specific threading behavior, particularly on macOS (XNU):
*   **Futex Expiration**: Patches `condition_variable::wait()` calls in the server to use `wait_for(30s)` loops, avoiding a bug where untimed waits expire after ~72 minutes [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:18-30](), [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:32-38]().
*   **Signal Blocking**: Blocks signals on server worker threads to prevent `pthread_cond_timedwait()` from being interrupted by `EINTR`, which can cause process termination in `libcxx` [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:67-82](), [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:8-22]().

"Server Initialization and Sandboxing"
```mermaid
graph TD
    subgraph "Startup (llama.cpp/tools/server/server.cpp)"
        MAIN["server_main()"] --> PARSE["common_params_parse()"]
        PARSE --> SAND["llamafile_sandbox_server()"]
        SAND --> LOAD["load_model()"]
    end

    subgraph "Sandbox Logic (llamafile/sandbox.c)"
        SAND --> PLEDGE["pledge() / Landlock"]
        PLEDGE --> UNVEIL["unveil() path confinement"]
    end

    subgraph "Model Loading (llama.cpp/common/common.cpp)"
        LOAD --> FIT["common_fit_params()"]
        FIT -->|If mmproj| RSVD["Reserve VRAM for vision encoder"]
    end
```
Sources: [llama.cpp.patches/patches/tools_server_server.cpp.patch:56-120](), [llama.cpp.patches/patches/common_common.cpp.patch:104-120]()

---

## Token Handling Constants

To improve code readability when interacting with the `llama.cpp` API, llamafile defines several semantic constants for boolean parameters used in tokenization and sampling [llamafile/llama.h:26-39]():

| Constant | Value | Usage |
| :--- | :--- | :--- |
| `ADD_SPECIAL` | `true` | Include BOS/EOS tokens during tokenization. |
| `DONT_ADD_SPECIAL` | `false` | Raw tokenization without control tokens. |
| `PARSE_SPECIAL` | `true` | Treat special token strings (e.g. `<|end|>`) as tokens. |
| `ADD_ASSISTANT` | `true` | Append assistant prefix to chat templates. |
| `RENDER_SPECIAL_TOKENS` | `true` | Show control tokens in string output. |

Sources: [llamafile/llama.h:23-40](), [llamafile/llama.cpp:49-65]()

---

# Page: Sampling and Generation

# Sampling and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)
- [llamafile/compute.cpp](llamafile/compute.cpp)
- [llamafile/compute.h](llamafile/compute.h)

</details>



## Purpose and Scope

This page documents the sampling and generation system in llamafile, which controls how tokens are selected during inference to produce model outputs. This includes the configuration of sampling parameters (temperature, top-p, top-k), the application of repetition penalties, and the orchestration of the generation loop. For information about model loading and context management, see [Model and Context Management](3.1). For details on tokenization before generation, see [Tokenization and Chat Templates](3.2).

## Overview

Token generation in llamafile is a two-phase process: the model computes logits (scores) for all vocabulary tokens, and the sampling system selects the next token based on configurable strategies. The generation loop repeats this process until a stop condition is met (EOS token, max length, or stop sequence match).

The sampling system provides multiple strategies:
- **Greedy sampling**: Always select the highest probability token (temperature=0).
- **Temperature sampling**: Scale logits by temperature to control randomness.
- **Top-p (nucleus) sampling**: Sample from tokens comprising top-p cumulative probability.
- **Top-k sampling**: Restrict sampling to k highest probability tokens.
- **Repetition penalties**: Reduce probability of recently generated tokens.
- **Grammar constraints**: Force output to conform to a grammar (e.g., JSON schema).

## Sampling Parameters

### Core Sampling Parameters

The `common_params_sampling` structure defines all configurable sampling behavior. These parameters are often mapped from global flags or API request bodies.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `temp` | float | 0.8 | Temperature scaling factor (0.0 = greedy, >1.0 = more random) |
| `top_k` | int32_t | 40 | Restrict to top-k highest probability tokens |
| `top_p` | float | 0.95 | Nucleus sampling: cumulative probability threshold |
| `min_p` | float | 0.05 | Minimum probability threshold for candidates |
| `penalty_last_n` | int32_t | 64 | Window of recent tokens for repetition penalty |
| `penalty_repeat` | float | 1.0 | Repetition penalty multiplier (>1.0 = discourage) |
| `penalty_freq` | float | 0.0 | Frequency penalty (OpenAI-style) |
| `penalty_present` | float | 0.0 | Presence penalty (OpenAI-style) |
| `seed` | uint32_t | -1 | Random seed for sampling (-1 = time-based) |

**Sources:** [llama.cpp/common/sampling.h](), [llama.cpp/common/common.cpp]()

### Parameter Flow Through System

This diagram traces how user-provided configuration (Natural Language Space/API) flows into the core engine (Code Entity Space).

```mermaid
graph TB
    subgraph "Natural Language / User Space"
        CLI["Command Line Arguments<br/>'--temp', '--top-p'"]
        API["HTTP API Request<br/>'temperature', 'top_p'"]
    end

    subgraph "Code Entity Space"
        GPTPARAMS["common_params<br/>(common.h)"]
        
        SAMPPARAMS["common_params_sampling<br/>(sampling.h)"]
        
        SAMPCTX["common_sampler<br/>(sampling.h)"]
        
        SAMPLE["common_sampler_sample()<br/>(sampling.cpp)"]
    end
    
    CLI --> GPTPARAMS
    API --> GPTPARAMS
    
    GPTPARAMS --> SAMPPARAMS
    SAMPPARAMS --> SAMPCTX
    SAMPCTX --> SAMPLE
```

**Sources:** [llama.cpp/common/common.h](), [llama.cpp/common/sampling.h](), [llama.cpp/common/sampling.cpp]()

## Sampling Context

### common_sampler Structure

The `common_sampler` maintains the state needed for sampling operations across multiple steps of generation. It is initialized via `common_sampler_init()` and cleaned up with `common_sampler_free()`.

- **Parameters**: The `common_params_sampling` configuration.
- **Previous tokens**: A buffer storing recent tokens used to calculate repetition penalties.
- **Grammar state**: Parser state for grammar-constrained generation (e.g., GBNF).
- **Mirostat state**: Running entropy estimates if Mirostat sampling is enabled.

**Sources:** [llama.cpp/common/sampling.h](), [llama.cpp/common/sampling.cpp]()

### Context Lifecycle in Generation

```mermaid
graph LR
    subgraph "Initialization"
        INIT["common_sampler_init()"]
    end
    
    subgraph "Loop"
        SAMPLE["common_sampler_sample()"]
        ACCEPT["common_sampler_accept()"]
    end
    
    subgraph "Cleanup"
        FREE["common_sampler_free()"]
    end
    
    INIT --> SAMPLE
    SAMPLE --> ACCEPT
    ACCEPT --> SAMPLE
    SAMPLE --> FREE
```

**Sources:** [llama.cpp/common/sampling.cpp](), [llamafile/chatbot_eval.cpp:58-61]()

## Generation Loop

### Chatbot Evaluation Pipeline

In `chatbot_eval.cpp`, llamafile manages token evaluation for both text and multimodal (image) inputs. The `eval_tokens` function orchestrates batching and context synchronization.

```mermaid
graph TB
    subgraph "Input Processing"
        EVAL_S["eval_string()"]
        MTMD["mtmd_tokenize()"]
        EXTRACT["extract_data_uris()"]
    end

    subgraph "Token Generation Loop"
        BATCH["llama_batch_get_one()"]
        DECODE["llama_decode()"]
        SYNC["llama_synchronize()"]
        HISTORY["Update g_history"]
    end

    subgraph "Multimodal Handling"
        M_ROPE["n_pos vs n_tokens<br/>(M-RoPE Compatibility)"]
        CHUNK["mtmd_helper_eval_chunk_single()"]
    end

    EVAL_S --> EXTRACT
    EXTRACT --> MTMD
    MTMD --> CHUNK
    CHUNK --> BATCH
    BATCH --> DECODE
    DECODE --> SYNC
    SYNC --> HISTORY
    HISTORY --> M_ROPE
```

**Sources:** [llamafile/chatbot_eval.cpp:36-63](), [llamafile/chatbot_eval.cpp:76-147](), [llamafile/chatbot_eval.cpp:152-189](), [llamafile/extract_data_uris.cpp:24-25](), [llamafile/image.cpp:26-27]()

### Synchronization Requirements

Unlike standard inference loops that sample immediately, the llamafile chatbot requires explicit synchronization. `llama_decode()` may defer computation to later stages (like `common_sampler_sample()`). When loading system prompts or images where no sampling occurs, `llama_synchronize(g_ctx)` is called to ensure stats are computed and control returns to the REPL correctly.

**Sources:** [llamafile/chatbot_eval.cpp:56-62](), [llamafile/chatbot_eval.cpp:145-146]()

## Token Selection Process

### Sampling Pipeline Steps

The `common_sampler_sample()` function applies a sequence of transformations to raw logits:

1.  **Logit Bias**: Modifies specific token probabilities via a `logit_bias` map.
2.  **Penalties**: Applies repetition, frequency, and presence penalties based on the token history.
3.  **Temperature**: Scales logits (e.g., `logits /= temp`).
4.  **Truncation**: Applies Top-K, Top-P (Nucleus), and Min-P filtering.
5.  **Grammar**: Masks tokens that violate the active GBNF grammar or JSON schema.
6.  **Selection**: Performs a weighted random selection (or greedy selection if temp=0).

**Sources:** [llama.cpp/common/sampling.cpp]()

### M-RoPE and Multimodal Generation

For multimodal models (like LLaVA), llamafile tracks `n_past` and `n_pos` explicitly. In models using Multi-dimensional Rotary Positional Embeddings (M-RoPE), the number of positions (`n_pos`) does not always equal the number of tokens. The sampling pipeline must account for this discrepancy to maintain context integrity.

**Sources:** [llamafile/chatbot_eval.cpp:79-85](), [llamafile/chatbot_eval.cpp:126-138]()

## Stop Conditions

Generation terminates when one of the following triggers:

- **End-of-Generation (EOG)**: The model produces a token identified by `llama_token_is_eog()`.
- **Max Tokens**: The number of generated tokens reaches the `max_tokens` or `n_predict` limit.
- **Stop Sequences**: The generated text matches a user-defined "antiprompt" or stop string.
- **Thinking Filter**: If reasoning tags (like `<think>`) are detected and `FLAG_nothink` is enabled, generation behavior is modified.

**Sources:** [llama.cpp/src/llama.cpp](), [llamafile/chatbot_eval.cpp:38-39]()

## Code Entity Reference

### Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `common_sampler_init` | `llama.cpp/common/sampling.cpp` | Initializes the sampling context. |
| `common_sampler_sample` | `llama.cpp/common/sampling.cpp` | The primary entry point for selecting the next token. |
| `eval_tokens` | [llamafile/chatbot_eval.cpp:36]() | Evaluates a vector of tokens in batches. |
| `mtmd_helper_eval_chunk_single` | [llamafile/chatbot_eval.cpp:109]() | Evaluates a single multimodal input chunk. |
| `llama_synchronize` | [llamafile/chatbot_eval.cpp:61]() | Ensures all pending GPU/CPU computations are finished. |

### Key Structures

| Structure | File | Purpose |
|-----------|------|---------|
| `common_params_sampling` | [llama.cpp/common/sampling.h]() | Stores user-configurable sampling settings. |
| `common_sampler` | [llama.cpp/common/sampling.h]() | Encapsulates the runtime state of the sampler. |
| `common_params` | [llama.cpp/common/common.h]() | High-level parameter struct used by the CLI and server. |

**Sources:** [llama.cpp/common/sampling.h](), [llama.cpp/common/sampling.cpp](), [llamafile/chatbot_eval.cpp](), [llama.cpp/common/common.h]()

---

# Page: Compute Backends

# Compute Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/gpu_backend.c](llamafile/gpu_backend.c)
- [llamafile/gpu_backend.h](llamafile/gpu_backend.h)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/vulkan.c](llamafile/vulkan.c)
- [tests/gpu_backend_test.cpp](tests/gpu_backend_test.cpp)

</details>



## Purpose and Scope

This document describes llamafile's compute backend system, which provides CPU and GPU acceleration for matrix multiplication and tensor operations. The system uses runtime detection to select optimal implementations based on available hardware capabilities, supporting x86_64 (AVX, AVX2, AVX512, Zen4) and ARM (NEON, DOTPROD, FP16) architectures on CPU, and CUDA, ROCm, Vulkan, and Metal on GPU.

The system is designed for high portability and performance, utilizing a dynamic dispatch mechanism that allows a single "Actually Portable Executable" (APE) to run with hardware acceleration across diverse operating systems and processor generations.

For detailed technical specifications, see the following child pages:
- [Backend Architecture](#4.1) — Function pointers, dynamic loading, crash guards, and the `GpuBackend` abstraction layer.
- [CPU Backend](#4.2) — SIMD feature discovery, the `GemmFuncs` dispatcher, and the TinyBLAS kernel implementation.
- [GPU Backends](#4.3) — CUDA, ROCm, Vulkan, and Metal integration with runtime DSO loading and out-of-process probing.

---

## Backend Selection Architecture

The compute backend system uses a multi-tier selection hierarchy: GPU backend selection (governed by `FLAG_gpu` [llamafile/llamafile.h:39]()), safety probing (including out-of-process checks), and runtime CPU kernel dispatch based on SIMD features.

### Backend Selection Flow

```mermaid
flowchart TD
    Start["Application Startup"] --> CheckFlags["Check FLAG_gpu"]
    
    CheckFlags -->|"LLAMAFILE_GPU_AUTO"| TryMetal
    CheckFlags -->|"LLAMAFILE_GPU_VULKAN"| TryVulkan
    CheckFlags -->|"LLAMAFILE_GPU_AMD"| TryROCm
    CheckFlags -->|"LLAMAFILE_GPU_NVIDIA"| TryCUDA
    CheckFlags -->|"LLAMAFILE_GPU_DISABLE"| CPUPath
    
    TryVulkan["ImportVulkan()"] --> VulkanProbe{"gpu_backend_probe"}
    VulkanProbe -->|"Success"| VulkanInit["g_vulkan.supported = true"]
    VulkanProbe -->|"Fail"| CPUPath

    TryMetal["llamafile_has_metal()"] -->|"Success"| MetalInit["g_metal.supported = true"]
    TryMetal -->|"Fail"| TryCUDA
    
    TryCUDA["llamafile_has_cuda()"] -->|"Success"| g_cuda["g_cuda.supported = true"]
    TryCUDA -->|"Fail"| TryROCm
    
    TryROCm["TryLoadPrebuiltDso()"] -->|"AMD GPU Found"| ROCmInit["g_cuda.is_amd = true"]
    TryROCm -->|"Fail"| CPUPath
    
    MetalInit --> Done
    g_cuda --> Done
    ROCmInit --> Done
    VulkanInit --> Done
    
    CPUPath["CPU Backend Selection"] --> ArchDetect{{"Architecture?"}}
    
    ArchDetect -->|"x86_64"| X86Features["CPUID Detection"]
    ArchDetect -->|"aarch64"| ARMFeatures["getauxval(AT_HWCAP)"]
    
    X86Features --> X86Dispatch["GemmFuncs Constructor"]
    ARMFeatures --> ARMDispatch["GemmFuncs Constructor"]
    
    X86Dispatch --> CheckAVX512{{"AVX512F?"}}
    CheckAVX512 -->|"Yes + Zen4 Flags"| Zen4["llamafile_sgemm_amd_zen4"]
    CheckAVX512 -->|"Yes"| AVX512["llamafile_sgemm_amd_avx512f"]
    CheckAVX512 -->|"No"| CheckAVX2
    
    CheckAVX2{{"AVX2?"}} -->|"Yes + AVXVNNI"| AVXVNNI["llamafile_sgemm_amd_avxvnni"]
    CheckAVX2 -->|"Yes + FMA"| AVX2["llamafile_sgemm_amd_avx2"]
    CheckAVX2 -->|"No"| CheckAVX
    
    CheckAVX{{"AVX?"}} -->|"Yes + FMA"| FMA["llamafile_sgemm_amd_fma"]
    CheckAVX -->|"Yes"| AVX["llamafile_sgemm_amd_avx"]
    CheckAVX -->|"No"| Unsupported["llamafile_sgemm_unsupported"]
    
    ARMDispatch --> CheckARM82{{"DOTPROD + FP16?"}}
    CheckARM82 -->|"Yes"| ARM82["llamafile_sgemm_arm82"]
    CheckARM82 -->|"No"| ARM80["llamafile_sgemm_arm80"]
    
    Zen4 --> Done
    AVX512 --> Done
    AVXVNNI --> Done
    AVX2 --> Done
    FMA --> Done
    AVX --> Done
    ARM82 --> Done
    ARM80 --> Done
    Unsupported --> Done
    
    Done["Backend Ready"]
```

**Sources:** [llamafile/vulkan.c:56-94](), [llamafile/gpu_backend.c:176-213](), [llamafile/cuda.c:84-129]()

---

## Runtime Detection and Safety

### GPU Abstraction Layer

llamafile uses a standardized `GpuBackend` structure to manage dynamically loaded GPU drivers. This ensures that CUDA, ROCm, and Vulkan follow the same safety protocols.

| Entity | File | Purpose |
|----------|------|---------|
| `GpuBackend` | [llamafile/gpu_backend.h:74-87]() | Runtime state for a loaded backend DSO (handles, symbols, path). |
| `GpuBackendDesc` | [llamafile/gpu_backend.h:56-63]() | Static identity and symbol names for a backend (e.g., `VULKAN_DESC`). |
| `gpu_backend_probe` | [llamafile/gpu_backend.c:176-213]() | In-process crash guard using `siglongjmp` to handle driver faults. |
| `gpu_backend_probe_oop` | [llamafile/gpu_backend.c:215-258]() | Out-of-process probe (Windows) to prevent driver init from corrupting the parent. |

### ABI-Correct Call Helpers

On Windows, DSOs export functions using the `ms_abi` calling convention, while the host executable uses System V. llamafile provides wrappers to bridge this gap safely.

| Helper | Purpose |
|--------|---------|
| `gpu_call_reg` | Invokes `ggml_backend_reg_t` export [llamafile/gpu_backend.c:46-52]() |
| `gpu_call_device_count` | Invokes device count probe [llamafile/gpu_backend.c:54-60]() |
| `gpu_call_log_set` | Sets backend-specific logging [llamafile/gpu_backend.c:71-78]() |

**Sources:** [llamafile/gpu_backend.c:38-78]()

---

## CPU Backend Implementation

### Architecture-Specific Compilation

The build system compiles specialized kernels for various microarchitectures. These are linked into the final executable and selected by the `GemmFuncs` dispatcher.

| Implementation | Target Architecture | Description |
|----------------|---------------------|-------------|
| `amd_zen4` | Zen 4 | AVX-512 VNNI/BF16 optimizations. |
| `amd_avx512f` | Skylake+ | Standard AVX-512 foundation. |
| `amd_avxvnni` | Alderlake+ | AVX2 with VNNI instructions. |
| `arm82` | ARMv8.2-A | DotProd and FP16 hardware support. |

**Sources:** [llamafile/llamafile.h:36](), [llamafile/gpu_backend.h:29-36]()

---

## GPU Backend Implementation

### Vulkan, CUDA, and ROCm

These backends share a common lifecycle: loading a bundled DSO (e.g., `ggml-vulkan.so`), resolving symbols, and performing a safety probe to ensure usable hardware is present.

- **Vulkan:** Implemented in `vulkan.c`, it uses `gpu_backend_link` to bind to the Vulkan GGML backend [llamafile/vulkan.c:52-54](). It handles Windows driver faults via `gpu_backend_probe_oop` [llamafile/vulkan.c:89]().
- **CUDA/ROCm:** Managed in `cuda.c`. It defines two descriptors (`CUDA_DESC` and `ROCM_DESC`) that share the same underlying `GpuBackend` structure but target different library tags [llamafile/cuda.c:42-62]().

### Metal (Apple Silicon)

The Metal backend is specialized for macOS. It utilizes a dynamic compilation pipeline where Metal source files are extracted from the ZIP archive and compiled into a self-contained dylib at runtime [llamafile/metal.c:22-31]().

For details, see [GPU Backends](#4.3).

---

## Source Code Organization

| File | Purpose |
|------|---------|
| [llamafile/gpu_backend.c]() | Core logic for DSO loading, crash guards, and out-of-process probing. |
| [llamafile/gpu_backend.h]() | Definitions for `GpuBackend`, `GpuBackendDesc`, and ABI-correct call helpers. |
| [llamafile/vulkan.c]() | Vulkan-specific backend registration and DSO linking. |
| [llamafile/cuda.c]() | CUDA and ROCm dynamic loading and device detection. |
| [llamafile/metal.c]() | Metal JIT compilation and dylib loading for macOS. |
| [llamafile/llamafile.h]() | Global GPU flags (`FLAG_gpu`) and detection API. |

**Sources:** [llamafile/gpu_backend.c:1-31](), [llamafile/cuda.c:19-32](), [llamafile/metal.c:19-32]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/gpu_backend.c](llamafile/gpu_backend.c)
- [llamafile/gpu_backend.h](llamafile/gpu_backend.h)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/vulkan.c](llamafile/vulkan.c)
- [tests/gpu_backend_test.cpp](tests/gpu_backend_test.cpp)

</details>



## Purpose and Scope

This document describes llamafile's compute backend abstraction layer, which enables runtime selection between CPU and GPU acceleration backends (CUDA, ROCm, Metal, and Vulkan). The architecture uses dynamic loading, function pointers, and runtime feature detection to support multiple compute devices without requiring compile-time backend selection.

For details on specific backend implementations, see [CPU Backend](4.2) and [GPU Backends](4.3). For the overall compute system overview, see [Compute Backends](4).

**Sources:** [llamafile/cuda.c:20-31](), [llamafile/metal.c:20-31](), [llamafile/vulkan.c:19-28](), [llamafile/llamafile.h:98-117]()

---

## Architecture Overview

The backend system implements a unified abstraction for GPU discovery and registration. It bridges the gap between the static application and dynamic external libraries (DSOs).

### System Entity Mapping

The following diagram maps high-level concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        S1["GPU Feature Detection"]
        S2["Dynamic Symbol Resolution"]
        S3["Crash Protection"]
        S4["Hardware Gating"]
    end

    subgraph "Code Entity Space"
        C1["llamafile_try_load_prebuilt_dso()"]
        C2["cosmo_dlsym() / gpu_backend_link()"]
        C3["gpu_run_guarded() / siglongjmp()"]
        C4["gpu_backend_probe() / gpu_backend_probe_oop()"]
    end

    S1 --- C1
    S2 --- C2
    S3 --- C3
    S4 --- C4

    subgraph "Data Structures"
        D1["GpuBackend"]
        D2["GpuBackendDesc"]
    end

    C1 --> D1
    C2 --> D1
    D1 --> D2
```

**Sources:** [llamafile/gpu_backend.h:56-87](), [llamafile/gpu_backend.c:97-141](), [llamafile/gpu_backend.c:176-215](), [llamafile/llamafile.h:94-95]()

---

## Backend Abstraction Layer

### Unified Backend Descriptor

Llamafile uses a shared mechanism for CUDA, ROCm, and Vulkan backends via the `GpuBackend` and `GpuBackendDesc` structures. This centralization ensures consistent behavior for logging, device counting, and registration.

#### Core Data Structures

```mermaid
classDiagram
    class GpuBackendDesc {
        +const char* tag  -- "cuda" / "vulkan"
        +const char* name -- "CUDA" / "ROCm" / "Vulkan"
        +const char* init -- Symbol name for init
        +const char* reg  -- Symbol name for reg
        +const char* get_device_count
    }

    class GpuBackend {
        +GpuBackendDesc* desc
        +bool supported
        +atomic_uint once
        +void* lib_handle
        +void* backend_init
        +void* backend_reg
        +void* get_device_count
        +char lib_path[PATH_MAX]
    }

    GpuBackend --> GpuBackendDesc : identity
```

The `GpuBackendDesc` defines the static identity and expected symbol names [llamafile/gpu_backend.h:56-63](). The `GpuBackend` struct holds the runtime state and resolved function pointers [llamafile/gpu_backend.h:74-87]().

### ABI-Correct Dispatch

Because llamafile is built with Cosmopolitan Libc (System V ABI) but may load DSOs on Windows (MS ABI), all calls to dynamically loaded symbols must use the `gpu_call_*` helpers. These helpers wrap the platform-specific calling conventions.

- `gpu_call_reg(void *fp)` [llamafile/gpu_backend.c:46-52]()
- `gpu_call_device_count(void *fp)` [llamafile/gpu_backend.c:54-60]()
- `gpu_call_get_description(void *fp, int device, char *buf, size_t n)` [llamafile/gpu_backend.c:62-69]()

**Sources:** [llamafile/gpu_backend.c:39-78](), [llamafile/gpu_backend.h:126-130]()

---

## Robust Backend Probing

A critical challenge in dynamic loading is handling driver initialization that may crash or hang. Llamafile implements two distinct mechanisms to protect the main process during hardware probing.

### Crash Guard (In-Process)

The `gpu_run_guarded()` function uses `sigsetjmp` and signal handlers (`SIGSEGV`, `SIGABRT`, etc.) to trap faults during the call to `get_device_count`. If the driver faults, the system recovers cleanly and marks the backend as unavailable. This mechanism is specifically tested to ensure that a 0-device backend is rejected and unlinked so that `AUTO` mode can fall back to the next available backend [tests/gpu_backend_test.cpp:154-161]().

**Sources:** [llamafile/gpu_backend.c:159-215](), [tests/gpu_backend_test.cpp:143-170]()

### Out-of-Process Probe (OOP)

On Windows, in-process recovery from SEH/C++ exceptions thrown by drivers can leave the process in a corrupted state. Llamafile solves this by spawning a short-lived child process (a re-exec of the binary) specifically to call the driver's device count function.

1. **Parent** calls `gpu_backend_probe_oop()` [llamafile/gpu_backend.c:284-331]().
2. **Parent** spawns a child with a special environment variable `LLAMAFILE_GPU_PROBE` [llamafile/gpu_backend.c:303-311]().
3. **Child** attempts to load the DSO and call `get_device_count`.
4. **Child** exits with the device count as the return code (or crashes).
5. **Parent** reads the exit status via `waitpid` [llamafile/gpu_backend.c:317-323]().

**Sources:** [llamafile/gpu_backend.c:284-331](), [llamafile/gpu_backend.h:108-118]()

---

## Runtime Detection and Selection

### GPU Configuration Flags

The `FLAG_gpu` variable controls the selection logic. It supports explicit overrides and an "AUTO" mode.

| Value | Constant | Implementation Logic |
|-------|----------|----------------------|
| 0 | `LLAMAFILE_GPU_AUTO` | Try Metal (if Apple), then CUDA, then ROCm, then Vulkan [llamafile/cuda.c:107-118]() |
| 1 | `LLAMAFILE_GPU_AMD` | Force ROCm [llamafile/cuda.c:114]() |
| 2 | `LLAMAFILE_GPU_APPLE` | Force Metal [llamafile/metal.c:286]() |
| 4 | `LLAMAFILE_GPU_NVIDIA` | Force CUDA [llamafile/cuda.c:109]() |
| 8 | `LLAMAFILE_GPU_VULKAN` | Force Vulkan [llamafile/vulkan.c:63]() |

**Sources:** [llamafile/llamafile.h:101-107](), [llamafile/cuda.c:91-98](), [llamafile/vulkan.c:61-67]()

---

## Dynamic Loading System

### Initialization Flow

Backend initialization uses thread-safe lazy loading via `cosmo_once`.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "llamafile_has_cuda()"
    participant Once as "cosmo_once()"
    participant Init as "ImportCuda()"
    participant Impl as "ImportCudaImpl()"
    participant Probe as "gpu_backend_probe()"
    
    App->>API: llamafile_has_cuda()
    API->>Once: cosmo_once(&g_cuda.once, ImportCuda)
    
    alt First call
        Once->>Init: ImportCuda()
        Init->>Impl: ImportCudaImpl()
        
        Impl->>Impl: llamafile_try_load_prebuilt_dso()
        Impl->>Probe: Device count check + Crash Guard
        
        alt Probe Success
            Probe-->>Impl: true
            Impl->>Impl: gpu_backend_register()
            Impl-->>Init: true
        else Probe Failure (0 devices or crash)
            Probe-->>Impl: false
            Impl-->>Init: false
        end
        
        Init->>Init: Set g_cuda.supported
    end
    
    API-->>App: return g_cuda.supported
```

**Sources:** [llamafile/cuda.c:131-143](), [llamafile/cuda.c:145-148](), [llamafile/vulkan.c:96-116](), [llamafile/gpu_backend.c:100-141]()

### Metal Dynamic Compilation

Unlike other backends, Metal is compiled at runtime on macOS. It extracts source files from the embedded ZIP [llamafile/metal.c:93-133]() and invokes the system compiler to produce a self-contained dylib [llamafile/metal.c:23-27](). This is necessary because the Metal backend must include a subset of GGML to resolve symbols correctly when loaded via `cosmo_dlopen` [llamafile/metal.c:29-30]().

**Sources:** [llamafile/metal.c:56-91](), [llamafile/metal.c:153-178]()

---

## Error Handling and Diagnostics

### Explicit Backend Failures

If a user explicitly requests a backend (e.g., `--gpu nvidia`) and the probe fails, llamafile terminates with a fatal error to prevent accidental fallback to a slower CPU mode.

[llamafile/cuda.c:138-142]()
```c
    } else if (FLAG_gpu == LLAMAFILE_GPU_NVIDIA || FLAG_gpu == LLAMAFILE_GPU_AMD) {
        fprintf(stderr, "fatal error: support for --gpu %s was explicitly requested, "
                "but it wasn't available\n", llamafile_describe_gpu());
        exit(1);
    }
```

### Logging Integration

Each backend supports dynamic log callback registration. This allows llamafile to route GPU driver logs through its own logging system.

- `llamafile_cuda_log_set` [llamafile/cuda.c:190-194]()
- `llamafile_vulkan_log_set` [llamafile/vulkan.c:158-162]()
- `llamafile_metal_log_set` [llamafile/metal.c:338-348]()

**Sources:** [llamafile/gpu_backend.c:71-78](), [llamafile/gpu_backend.h:130]()

---

# Page: CPU Backend

# CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/sgemm.cpp](llamafile/sgemm.cpp)
- [llamafile/sgemm.h](llamafile/sgemm.h)
- [llamafile/tinyblas_cpu.h](llamafile/tinyblas_cpu.h)
- [llamafile/tinyblas_cpu_mixmul.inc](llamafile/tinyblas_cpu_mixmul.inc)
- [llamafile/tinyblas_cpu_sgemm.inc](llamafile/tinyblas_cpu_sgemm.inc)
- [llamafile/tinyblas_cpu_unsupported.cpp](llamafile/tinyblas_cpu_unsupported.cpp)
- [tests/BUILD.mk](tests/BUILD.mk)

</details>



## Purpose and Scope

The CPU Backend implements optimized matrix multiplication kernels for running LLM inference on CPU without GPU acceleration. It provides runtime detection of SIMD capabilities and dynamically dispatches to the best available implementation for the host architecture. This backend is critical for the "Actually Portable" nature of llamafile, ensuring high performance across a wide range of hardware from Raspberry Pi 5 to Zen 4 servers.

This page covers CPU-based compute operations and the dispatch logic. For details on specific implementations, see:
- [CPU GEMM Optimization](#4.2.1) — Detailed documentation of tinyBLAS CPU kernels, tiling, and Kahan summation.
- [Quantized Matrix Multiplication](#4.2.2) — IQK quantized matmul kernels for Q4_K, Q8_0, and MoE routing.

---

## Architecture Detection and Runtime Dispatch

The CPU backend uses runtime feature detection to select the optimal kernel implementation during process initialization. The `GemmFuncs` constructor in [llamafile/sgemm.cpp:54-138]() executes once at startup and probes CPU capabilities using `X86_HAVE` macros (x86_64) or `getauxval(AT_HWCAP)` (ARM).

**Runtime Dispatcher Initialization Flow**

```mermaid
flowchart TD
    START["GemmFuncs Constructor"] --> DISABLE_CHECK{"sgemm_disabled()?"}
    DISABLE_CHECK -->|Yes| UNSUPPORTED["sgemm = unsupported<br/>mixmul = unsupported<br/>fa_helpers = unsupported"]
    DISABLE_CHECK -->|No| ARCH{Architecture?}
    
    ARCH -->|x86_64| X86_AVX{"X86_HAVE(AVX)?"}
    ARCH -->|aarch64| ARM_HWCAP["getauxval(AT_HWCAP)"]
    ARCH -->|other| UNSUPPORTED
    
    X86_AVX -->|No| UNSUPPORTED
    X86_AVX -->|Yes| X86_FMA{"X86_HAVE(FMA)?"}
    
    X86_FMA -->|No| AVX_ONLY["llamafile_sgemm_amd_avx<br/>llamafile_mixmul_amd_avx"]
    X86_FMA -->|Yes| X86_AVX2{"X86_HAVE(AVX2)?"}
    
    X86_AVX2 -->|No| FMA_ONLY["llamafile_sgemm_amd_fma<br/>llamafile_mixmul_amd_fma<br/>iqk_mixmul = iqk_mul_mat_moe (F16C)"]
    X86_AVX2 -->|Yes| X86_AVX512F{"X86_HAVE(AVX512F)?"}
    
    X86_AVX512F -->|No| CHECK_AVXVNNI{"X86_HAVE(AVXVNNI)?"}
    CHECK_AVXVNNI -->|Yes| ALDERLAKE["llamafile_sgemm_amd_avxvnni<br/>llamafile_mixmul_amd_avxvnni<br/>iqk_mixmul = iqk_mul_mat_moe"]
    CHECK_AVXVNNI -->|No| AVX2["llamafile_sgemm_amd_avx2<br/>llamafile_mixmul_amd_avx2<br/>iqk_mixmul = iqk_mul_mat_moe (F16C)"]
    
    X86_AVX512F -->|Yes| FA_SET["fa_vec_dot_f16 = avx512f<br/>fa_simd_gemm = avx512f"]
    FA_SET --> ZEN4_CHECK{"AVX512VL && AVX512BW &&<br/>AVX512DQ && AVX512_VNNI &&<br/>AVX512_BF16?"}
    ZEN4_CHECK -->|Yes| ZEN4["llamafile_sgemm_amd_zen4<br/>llamafile_mixmul_amd_zen4<br/>iqk_mixmul = iqk_mul_mat_moe_zen4"]
    ZEN4_CHECK -->|No| AVX512F["llamafile_sgemm_amd_avx512f<br/>llamafile_mixmul_amd_avx512f<br/>iqk_mixmul = iqk_mul_mat_moe"]
    
    ARM_HWCAP --> ARM_CHECK{"HWCAP_FPHP &&<br/>HWCAP_ASIMDHP &&<br/>HWCAP_ASIMDDP?"}
    ARM_CHECK -->|Yes| ARM82["llamafile_sgemm_arm82<br/>llamafile_mixmul_arm82<br/>iqk_mixmul = iqk_mul_mat_moe_arm82"]
    ARM_CHECK -->|No| ARM80["llamafile_sgemm_arm80<br/>llamafile_mixmul_arm80<br/>iqk_mixmul = unsupported"]
    
    AVX_ONLY --> FUNCS["funcs struct"]
    FMA_ONLY --> FUNCS
    AVX2 --> FUNCS
    ALDERLAKE --> FUNCS
    AVX512F --> FUNCS
    ZEN4 --> FUNCS
    ARM82 --> FUNCS
    ARM80 --> FUNCS
    UNSUPPORTED --> FUNCS
```

Sources: [llamafile/sgemm.cpp:32-139](), [llamafile/sgemm.h:39-57]()

### Supported CPU Feature Sets

The dispatcher selects from the following implementations based on detected features:

| Architecture | Required Features | Implementation | Target CPUs |
|--------------|------------------|----------------|-------------|
| x86_64 | AVX | `llamafile_sgemm_amd_avx` | Sandy Bridge (2011+) |
| x86_64 | AVX + FMA | `llamafile_sgemm_amd_fma` | Piledriver (2011+) |
| x86_64 | AVX2 + FMA + F16C | `llamafile_sgemm_amd_avx2` | Haswell (2013+) |
| x86_64 | AVX2 + AVXVNNI | `llamafile_sgemm_amd_avxvnni` | Alder Lake (2021+) |
| x86_64 | AVX512F | `llamafile_sgemm_amd_avx512f` | Skylake-X (2015+) |
| x86_64 | AVX512F + VNNI + BF16 | `llamafile_sgemm_amd_zen4` | Zen 4 (2023+) |
| aarch64 | NEON (baseline) | `llamafile_sgemm_arm80` | ARMv8.0-A |
| aarch64 | DOTPROD + FP16 | `llamafile_sgemm_arm82` | ARMv8.2-A (RPi5, M1) |

Sources: [llamafile/sgemm.cpp:64-133](), [llamafile/sgemm.h:39-57]()

### Flash-Attention Helpers

Llamafile includes optimized replacements for hot `ggml-cpu` inner loops, specifically for Flash-Attention (issue #975). These helpers, such as `llamafile_fa_vec_dot_f16`, are dispatched to AVX-512F implementations when available to avoid the performance penalties of baseline AVX2 code compiled by `cosmocc` for generic targets [llamafile/sgemm.cpp:70-72]().

---

## SGEMM Implementation Architecture

The SGEMM (Single-precision General Matrix Multiply) implementation uses the `tinyBLAS` template class to perform `C = Aᵀ × B` operations. These kernels are designed to fit in CPU cache without overhead like `malloc` calls [llamafile/tinyblas_cpu_sgemm.inc:32-35]().

**tinyBLAS Dispatch within llamafile_sgemm_impl**

```mermaid
classDiagram
    class tinyBLAS {
        +long k
        +const TA* A
        +const TB* B
        +TC* C
        +matmul(m, n)
    }
    
    class GemmFuncs {
        +sgemm_func_t sgemm
        +iqk_mixmul_func_t iqk_mixmul
        +fa_simd_gemm_func_t fa_simd_gemm
    }
    
    class tinyblas_cpu_sgemm_inc {
        <<template>>
        +llamafile_sgemm_impl(m, n, k, ...)
    }

    tinyblas_cpu_sgemm_inc --> tinyBLAS : instantiates with SIMD types
    GemmFuncs --> tinyblas_cpu_sgemm_inc : calls selected arch impl
```

Sources: [llamafile/tinyblas_cpu_sgemm.inc:45-130](), [llamafile/tinyblas_cpu.h:108-240]()

### Precision and Error Correction

For F32, F16, and BF16 types, roundoff errors grow logarithmically rather than linearly [llamafile/tinyblas_cpu_sgemm.inc:37-39](). This is achieved via Kahan summation in the `madder` template:

```cpp
template <typename T, typename U>
inline U madder(T a, T b, U c, U *e) {
    U y = sub(mul(a, b), *e);
    U t = add(c, y);
    *e = sub(sub(t, c), y);
    return t;
}
```

Sources: [llamafile/tinyblas_cpu.h:208-214]()

---

## Mixture of Experts (MoE)

The `mixmul` operation handles MoE tensor multiplication where "expert" weight matrices are selected per token. The `MixMul` class manages shared memory allocation for the routing plan and expert-specific buffers [llamafile/tinyblas_cpu_mixmul.inc:77-107]().

**MoE Computation Structure**

```mermaid
flowchart TB
    subgraph Inputs["Input Tensors"]
        WEIGHTS["weights [cols, rows, experts]"]
        THOUGHT["thought [cols, tasks, tokens]"]
        PLAN["plan [thinkers, tokens]"]
    end
    
    subgraph Processing["MixMul::mixmul()"]
        ALLOC["allocate_shared_memory()"]
        DISPATCH["Runtime Dispatcher<br/>(AVX2/Zen4/ARM82)"]
        MATMUL["For each expert:<br/>tinyBLAS matmul"]
    end
    
    subgraph Output["Output Tensor"]
        RESULT["result [rows, thinkers, tokens]"]
    end
    
    WEIGHTS --> DISPATCH
    THOUGHT --> DISPATCH
    PLAN --> DISPATCH
    DISPATCH --> ALLOC
    ALLOC --> MATMUL
    MATMUL --> RESULT
```

Sources: [llamafile/tinyblas_cpu_mixmul.inc:32-51](), [llamafile/tinyblas_cpu_mixmul.inc:113-155]()

---

## Public API Entry Points

### llamafile_sgemm()
Main entry point for optimized matrix multiplication. It delegates to the `funcs.sgemm` pointer initialized during startup [llamafile/sgemm.cpp:148-154]().

### llamafile_mixmul()
Handles Mixture of Experts operations. It selects between standard `tinyBLAS` implementations and the `iqk` variant for quantized experts [llamafile/sgemm.cpp:159-162]().

### llamafile_fa_vec_dot_f16()
Optimized Flash-Attention helper. Returns `false` if no optimized kernel is available for the current architecture, signaling the caller to use the generic fallback [llamafile/sgemm.h:89-94]().

Sources: [llamafile/sgemm.cpp:141-174](), [llamafile/sgemm.h:26-108]()

---

# Page: CPU GEMM Optimization

# CPU GEMM Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/iqk_mul_mat_arm82.cpp](llamafile/iqk_mul_mat_arm82.cpp)
- [llamafile/sgemm.cpp](llamafile/sgemm.cpp)
- [llamafile/sgemm.h](llamafile/sgemm.h)
- [llamafile/tinyblas_cpu.h](llamafile/tinyblas_cpu.h)
- [llamafile/tinyblas_cpu_mixmul.inc](llamafile/tinyblas_cpu_mixmul.inc)
- [llamafile/tinyblas_cpu_sgemm.inc](llamafile/tinyblas_cpu_sgemm.inc)
- [llamafile/tinyblas_cpu_sgemm_arm82.cpp](llamafile/tinyblas_cpu_sgemm_arm82.cpp)
- [llamafile/tinyblas_cpu_unsupported.cpp](llamafile/tinyblas_cpu_unsupported.cpp)
- [tests/BUILD.mk](tests/BUILD.mk)

</details>



## Purpose and Scope

This page documents the optimized CPU matrix multiplication kernels used by llamafile for inference. These kernels implement efficient computation of `C = Aᵀ * B` (transposed matrix-matrix multiplication) through architecture-specific SIMD optimizations and register tiling strategies.

The implementation is called "tinyBLAS" and focuses on small-to-medium matrices that fit in CPU cache without requiring explicit blocking or memory allocation [llamafile/tinyblas_cpu_sgemm.inc:32-35](). The kernels achieve performance through:

- Runtime dispatch to microarchitecture-specific implementations [llamafile/sgemm.cpp:47-138]()
- SIMD vectorization (AVX, AVX2, AVX-512, NEON) [llamafile/tinyblas_cpu.h:130-188]()
- Register tiling to maximize data reuse [llamafile/tinyblas_cpu.h:432-530]()
- Logarithmic accumulation using the ruler function to minimize roundoff errors [llamafile/tinyblas_cpu.h:547-569]()
- Support for floating-point (F32, F16, BF16) and quantized (Q8_0, IQK) data types [llamafile/tinyblas_cpu_sgemm.inc:49-218]()

**Sources:** [llamafile/tinyblas_cpu.h:20-41](), [llamafile/sgemm.h:24-57](), [llamafile/tinyblas_cpu_sgemm.inc:32-41]()

## Runtime Kernel Dispatch

The CPU GEMM implementation uses runtime CPU feature detection to select the optimal kernel for the host processor. This dispatch occurs once at initialization via the `GemmFuncs` constructor [llamafile/sgemm.cpp:54-138]().

### Dispatch Mechanism

```mermaid
graph TB
    Entry["llamafile_sgemm()"]
    Funcs["GemmFuncs constructor<br/>(llamafile/sgemm.cpp:54)"]
    
    subgraph "x86_64 Detection"
        CPUID["X86_HAVE() macros<br/>(llamafile/sgemm.cpp:65)"]
        AVX512["AVX512F + VL + BW + DQ + VNNI + BF16"]
        AVX512F["AVX512F only"]
        AVXVNNI["AVXVNNI"]
        AVX2["AVX2 + FMA"]
        FMA["FMA only"]
        AVX["AVX only"]
        NONE_X86["No AVX support"]
    end
    
    subgraph "ARM64 Detection"
        AUXVAL["getauxval(AT_HWCAP)<br/>(llamafile/sgemm.cpp:121)"]
        ARM82["HWCAP_FPHP + ASIMDHP + ASIMDDP"]
        ARM80["ARM64 baseline"]
    end
    
    subgraph "Selected Implementations"
        ZEN4["llamafile_sgemm_amd_zen4<br/>iqk_mul_mat_moe_zen4"]
        AVX512IMPL["llamafile_sgemm_amd_avx512f"]
        AVXVNNIIMPL["llamafile_sgemm_amd_avxvnni"]
        AVX2IMPL["llamafile_sgemm_amd_avx2"]
        FMAIMPL["llamafile_sgemm_amd_fma"]
        AVXIMPL["llamafile_sgemm_amd_avx"]
        ARM82IMPL["llamafile_sgemm_arm82<br/>iqk_mul_mat_moe_arm82"]
        ARM80IMPL["llamafile_sgemm_arm80"]
        UNSUPPORTED["llamafile_sgemm_unsupported"]
    end
    
    Entry --> Funcs
    Funcs --> CPUID
    Funcs --> AUXVAL
    
    CPUID --> AVX512
    AVX512 -->|Yes| ZEN4
    AVX512 -->|No| AVX512F
    AVX512F -->|Yes| AVX512IMPL
    AVX512F -->|No| AVXVNNI
    AVXVNNI -->|Yes| AVXVNNIIMPL
    AVXVNNI -->|No| AVX2
    AVX2 -->|Yes| AVX2IMPL
    AVX2 -->|No| FMA
    FMA -->|Yes| FMAIMPL
    FMA -->|No| AVX
    AVX -->|Yes| AVXIMPL
    AVX -->|No| NONE_X86
    NONE_X86 --> UNSUPPORTED
    
    AUXVAL --> ARM82
    ARM82 -->|Yes| ARM82IMPL
    ARM82 -->|No| ARM80IMPL
```

The `GemmFuncs` struct in [llamafile/sgemm.cpp:47-139]() performs one-time initialization. Subsequent calls to `llamafile_sgemm()` route through these function pointers [llamafile/sgemm.cpp:153-154]().

**Sources:** [llamafile/sgemm.cpp:47-154](), [llamafile/sgemm.h:39-57]()

### CPU Feature Detection Hierarchy

| Architecture | Feature Flags | Target Processors | Vector Width |
|--------------|---------------|-------------------|--------------|
| **AMD Zen4** | AVX512F, VL, BW, DQ, VNNI, BF16 | AMD Ryzen 7000+ (2023+) | 512-bit [llamafile/sgemm.cpp:73-79]() |
| **Intel Xeon Skylake** | AVX512F | Intel Xeon Skylake-SP (2015+) | 512-bit [llamafile/sgemm.cpp:84-87]() |
| **Intel Alderlake** | AVXVNNI | Intel 12th gen (2021+) | 256-bit [llamafile/sgemm.cpp:88-92]() |
| **Intel Haswell** | AVX2, FMA | Intel Haswell, AMD Excavator | 256-bit [llamafile/sgemm.cpp:96-100]() |
| **AMD Piledriver** | FMA | AMD Piledriver (2011-2014) | 256-bit [llamafile/sgemm.cpp:103-107]() |
| **Intel Sandybridge** | AVX | Intel Sandybridge/Ivybridge | 256-bit [llamafile/sgemm.cpp:111-112]() |
| **ARM v8.2-a** | FPHP, ASIMDHP, ASIMDDP | Apple M1, Raspberry Pi 5 | 128-bit [llamafile/sgemm.cpp:122-128]() |
| **ARM v8.0-a** | Baseline NEON | Raspberry Pi 4 | 128-bit [llamafile/sgemm.cpp:131-132]() |

**Sources:** [llamafile/sgemm.cpp:64-137]()

## Multi-Architecture Build System

Each architecture-specific kernel is compiled as a separate object file with appropriate CPU feature flags enabled. The build system creates multiple variants of the same source code, allowing the runtime dispatcher to choose the best available implementation.

### Compilation Strategy

```mermaid
graph LR
    subgraph "Source Templates"
        SGEMM_INC["tinyblas_cpu_sgemm.inc<br/>(llamafile/tinyblas_cpu_sgemm.inc)"]
        MIXMUL_INC["tinyblas_cpu_mixmul.inc<br/>(llamafile/tinyblas_cpu_mixmul.inc)"]
    end
    
    subgraph "Build Targets (x86_64)"
        AVX_O["tinyblas_cpu_sgemm_amd_avx.o"]
        FMA_O["tinyblas_cpu_sgemm_amd_fma.o"]
        AVX2_O["tinyblas_cpu_sgemm_amd_avx2.o"]
        AVXVNNI_O["tinyblas_cpu_sgemm_amd_avxvnni.o"]
        AVX512_O["tinyblas_cpu_sgemm_amd_avx512f.o"]
        ZEN4_O["tinyblas_cpu_sgemm_amd_zen4.o"]
    end
    
    subgraph "Build Targets (ARM64)"
        ARM80_O["tinyblas_cpu_sgemm_arm80.o"]
        ARM82_O["tinyblas_cpu_sgemm_arm82.o"]
    end
    
    subgraph "Final Library"
        LIB["libllamafile.a"]
    end
    
    SGEMM_INC --> AVX_O
    SGEMM_INC --> FMA_O
    SGEMM_INC --> AVX2_O
    SGEMM_INC --> AVXVNNI_O
    SGEMM_INC --> AVX512_O
    SGEMM_INC --> ZEN4_O
    SGEMM_INC --> ARM80_O
    SGEMM_INC --> ARM82_O
    
    AVX_O --> LIB
    ZEN4_O --> LIB
    ARM82_O --> LIB
```

The Makefile in [tests/BUILD.mk:63-89]() lists various architecture-specific object files required for numerical testing. These files, such as `tinyblas_cpu_sgemm_amd_zen4.o`, are generated by compiling architecture-specific wrappers like [llamafile/tinyblas_cpu_sgemm_arm82.cpp:1-5]().

**Sources:** [tests/BUILD.mk:63-89](), [llamafile/tinyblas_cpu_sgemm_arm82.cpp:1-5]()

## tinyBLAS Template Implementation

The core matrix multiplication kernel is implemented as a C++ template class `tinyBLAS` in [llamafile/tinyblas_cpu.h]().

### Template Parameters and Configuration

The `tinyBLAS` template is defined with parameters for memory configuration, vector width, and data types [llamafile/tinyblas_cpu.h:419-425](). Memory layout is controlled via bit flags `NCA`, `NCB`, and `NCC` [llamafile/tinyblas_cpu.h:99-101]().

**Sources:** [llamafile/tinyblas_cpu.h:99-103](), [llamafile/tinyblas_cpu.h:419-425]()

### Register Tiling Strategy

The kernel uses recursive tiling to maximize register reuse. The `mnpack()` function at [llamafile/tinyblas_cpu.h:432-530]() subdivides the output matrix into tiles.

```mermaid
graph TB
    MATMUL["matmul(m, n)<br/>(llamafile/tinyblas_cpu.h:531)"]
    MNPACK["mnpack(m0, m, n0, n)<br/>Recursive tiling"]
    GEMM55["gemm&lt;5,5&gt;()"]
    GEMM22["gemm&lt;2,2&gt;()"]
    GEMM21["gemm&lt;2,1&gt;()"]
    GEMM11["gemm&lt;1,1&gt;()"]
    
    MATMUL --> MNPACK
    MNPACK -->|"(m-m0)≥5 and (n-n0)≥5"| GEMM55
    MNPACK -->|"(m-m0)≥2 and (n-n0)≥2"| GEMM22
    MNPACK -->|"(m-m0)≥2 and (n-n0)≥1"| GEMM21
    MNPACK -->|"(m-m0)≥1 and (n-n0)≥1"| GEMM11
```

The tile size is selected via a switch on dimensions [llamafile/tinyblas_cpu.h:436-484](). For 32-register architectures like AVX-512 and ARM NEON, a 5×5 tile is preferred [llamafile/tinyblas_cpu.h:68-72]().

**Sources:** [llamafile/tinyblas_cpu.h:432-530](), [llamafile/tinyblas_cpu.h:68-72]()

## Vectorization and SIMD Operations

### Vector Type Abstractions

| ISA | Vector Type | Width | Load Function |
|-----|-------------|-------|---------------|
| SSE | `__m128` | 4×F32 | `_mm_loadu_ps()` [llamafile/tinyblas_cpu.h:312]() |
| AVX | `__m256` | 8×F32 | `_mm256_loadu_ps()` [llamafile/tinyblas_cpu.h:322]() |
| AVX-512 | `__m512` | 16×F32 | `_mm512_loadu_ps()` [llamafile/tinyblas_cpu.h:332]() |
| NEON | `float32x4_t` | 4×F32 | `vld1q_f32()` [llamafile/tinyblas_cpu.h:364]() |

**Sources:** [llamafile/tinyblas_cpu.h:308-399]()

### Fused Multiply-Add (FMA)

The `madd()` template function at [llamafile/tinyblas_cpu.h:196-199]() provides hardware-accelerated FMA. tinyBLAS also supports Kahan summation through the `madder()` function to maintain precision [llamafile/tinyblas_cpu.h:209-214]().

**Sources:** [llamafile/tinyblas_cpu.h:196-238](), [llamafile/tinyblas_cpu.h:209-214]()

## Accumulation Strategy: The Ruler Function

To minimize roundoff error without the cost of full Kahan summation in every step, tinyBLAS uses a logarithmic accumulation pattern based on the ruler function [llamafile/tinyblas_cpu.h:547-569]().

```mermaid
graph TB
    subgraph "Accumulation Loop"
        LOOP["for l = 0 to k by KN*CHUNK*4"]
        FMA["Perform KN*CHUNK*4 FMAs"]
        RULER["rule = bsr(step & -step)<br/>(llamafile/tinyblas_cpu.h:558)"]
        MERGE["Merge Cv with stack[sp]<br/>depth determined by rule"]
        PUSH["Push to stack"]
    end
    
    LOOP --> FMA
    FMA --> RULER
    RULER --> MERGE
    MERGE --> PUSH
    PUSH --> LOOP
```

This pattern ensures that values of similar magnitude are added together, keeping error growth logarithmic relative to the matrix dimension `K` [llamafile/tinyblas_cpu_sgemm.inc:37-38]().

**Sources:** [llamafile/tinyblas_cpu.h:547-569](), [llamafile/tinyblas_cpu_sgemm.inc:37-41]()

## Mixture of Experts (MoE) Optimization

The `MixMul` class in [llamafile/tinyblas_cpu_mixmul.inc:77-155]() implements optimized tensor multiplication for MoE models like Mixtral.

### MoE Data Flow

MoE requires routing tokens to different expert weights based on a routing plan [llamafile/tinyblas_cpu_mixmul.inc:39-50]().

| Entity | Shape | Role |
|--------|-------|------|
| `weights` | [cols, rows, experts] | Expert weight matrices [llamafile/tinyblas_cpu_mixmul.inc:34]() |
| `thought` | [cols, tasks, tokens] | Input hidden states [llamafile/tinyblas_cpu_mixmul.inc:35]() |
| `plan` | [thinkers, tokens] | Routing indices [llamafile/tinyblas_cpu_mixmul.inc:37]() |
| `result` | [rows, thinkers, tokens] | Output tensor [llamafile/tinyblas_cpu_mixmul.inc:36]() |

The implementation manages shared memory for quantized thoughts and row pointers via `allocate_shared_memory()` [llamafile/tinyblas_cpu_mixmul.inc:97-107]().

**Sources:** [llamafile/tinyblas_cpu_mixmul.inc:32-155](), [llamafile/tinyblas_cpu_mixmul.inc:77-95]()

---

# Page: Quantized Matrix Multiplication

# Quantized Matrix Multiplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/building_dlls.md](docs/building_dlls.md)
- [llamafile/iqk_mul_mat.inc](llamafile/iqk_mul_mat.inc)
- [llamafile/iqk_mul_mat_amd_avx2.cpp](llamafile/iqk_mul_mat_amd_avx2.cpp)
- [llamafile/iqk_mul_mat_amd_zen4.cpp](llamafile/iqk_mul_mat_amd_zen4.cpp)
- [llamafile/tinyblas_cpu_sgemm_amd_zen4.cpp](llamafile/tinyblas_cpu_sgemm_amd_zen4.cpp)
- [llamafile/vulkan.bat](llamafile/vulkan.bat)
- [tests/backend_ops_harness.cpp](tests/backend_ops_harness.cpp)

</details>



## Purpose and Scope

This page documents the IQK (Iwan's Quant Kernels) quantized matrix multiplication implementation for CPU backends. These kernels perform matrix-matrix and matrix-vector multiplication on quantized weight matrices (Q4_0, Q8_0, Q8_K, and other formats) using SIMD-optimized unpacking and computation strategies. The implementation achieves 150-400% speedup over baseline approaches for prompt processing by reusing unpacked quantized values across multiple Q8 columns through sophisticated tiling.

For floating-point matrix multiplication (F32, F16, BF16), see [CPU GEMM Optimization](4.2.1). For GPU-based quantized kernels, see [GPU GEMM Kernels](4.3.4).

**Sources:** [llamafile/iqk_mul_mat.inc:61-77]()

## Supported Quantization Formats

The IQK kernels support the following quantization formats for the weight matrix (A):

| Format | Bits per Weight | Block Size | Architecture Support |
|--------|----------------|------------|---------------------|
| Q4_0 | 4-bit | 32 elements | AVX2, AVX512, ARM DOTPROD |
| Q8_0 | 8-bit | 32 elements | AVX2, AVX512, ARM DOTPROD |
| Q8_K | 8-bit | 256 elements | AVX2, AVX512, ARM DOTPROD |
| Q4_K | 4-bit + scales | 256 elements | AVX2, AVX512 (Zen4) |
| Q5_K | 5-bit + scales | 256 elements | AVX2, AVX512 (Zen4) |
| Q6_K | 6-bit + scales | 256 elements | AVX2, AVX512 (Zen4) |
| Q2_K | 2-bit + scales | 256 elements | AVX2, AVX512 (Zen4) |
| Q3_K | 3-bit + scales | 256 elements | AVX2, AVX512 (Zen4) |
| IQ4_XS | 4-bit i-quant | 256 elements | AVX2, AVX512 (Zen4) |

All formats operate on block-quantized data where each block contains packed integer values and associated scaling factors. The activation matrix (B) is typically quantized to `GGML_TYPE_Q8_0` or `GGML_TYPE_Q8_K` format at runtime for optimal dot product computation.

**Sources:** [llamafile/iqk_mul_mat.inc:61-77](), [llamafile/iqk_mul_mat.inc:145-148]()

## Architecture-Specific Implementations

### Compilation Targets

The build system compiles separate kernel variants for different CPU architectures by including the template header with specific macros. For instance, Zen4-specific optimizations for matrix multiplication and MoE are gated by architecture defines.

```mermaid
graph TB
    subgraph "Source Files"
        IQK_INC["iqk_mul_mat.inc<br/>Template Implementation"]
    end
    
    subgraph "x86_64 Variants"
        AVX2["iqk_mul_mat_amd_avx2.cpp<br/>Includes .inc directly"]
        ZEN4["iqk_mul_mat_amd_zen4.cpp<br/>Defines iqk_mul_mat_zen4"]
    end
    
    subgraph "Code Entities"
        IQK_DEFAULT["iqk_mul_mat()"]
        IQK_ZEN4["iqk_mul_mat_zen4()"]
        IQK_MOE_ZEN4["iqk_mul_mat_moe_zen4()"]
    end
    
    IQK_INC --> AVX2
    IQK_INC --> ZEN4
    
    AVX2 -.defines.-> IQK_DEFAULT
    ZEN4 -.defines.-> IQK_ZEN4
    ZEN4 -.defines.-> IQK_MOE_ZEN4
```

**Sources:** [llamafile/iqk_mul_mat_amd_avx2.cpp:1-3](), [llamafile/iqk_mul_mat_amd_zen4.cpp:1-5]()

### Runtime Dispatch

The selection logic identifies the best kernel based on the `GGML_TYPE` of the input tensors and CPU features. The `llamafile_sgemm` dispatcher (often aliased to architecture-specific versions like `llamafile_sgemm_amd_zen4`) selects between floating-point BLAS and IQK quantized paths.

```mermaid
graph TD
    START["llamafile_sgemm_impl()"]
    TYPE_CHECK{"Atype?"}
    
    TYPE_F32["GGML_TYPE_F32"]
    TYPE_Q4_0["GGML_TYPE_Q4_0"]
    TYPE_Q8_0["GGML_TYPE_Q8_0"]
    
    SIMD_LEVEL{"SIMD Level?"}
    
    ZEN4_IQK["iqk_mul_mat_zen4"]
    AVX2_IQK["iqk_mul_mat (AVX2)"]
    TINYBLAS["tinyBLAS CPU Kernel"]
    
    START --> TYPE_CHECK
    TYPE_CHECK --> TYPE_F32 --> TINYBLAS
    TYPE_CHECK --> TYPE_Q4_0 --> SIMD_LEVEL
    TYPE_CHECK --> TYPE_Q8_0 --> SIMD_LEVEL
    
    SIMD_LEVEL -->|Zen4| ZEN4_IQK
    SIMD_LEVEL -->|AVX2| AVX2_IQK
```

**Sources:** [llamafile/tinyblas_cpu_sgemm_amd_zen4.cpp:1-5](), [llamafile/iqk_mul_mat.inc:145-148]()

## IQK Implementation Architecture

### Core Abstraction: MulMat Class

The IQK implementation uses a `MulMat` class that manages function pointers for different row-tile sizes (up to 8 rows). It uses `IQK_NOINLINE` to prevent compiler regressions in critical paths and `IQK_ALWAYS_INLINE` for performance-sensitive helper functions.

```mermaid
classDiagram
    class MulMat {
        +array~mul_mat_t, 8~ funcs
        +mul_mat_NxM(n, vx, bx, info, nrc_x, nrc_y)
        +set_mul_mat(typeA, ne00, mm, row_size_q8, Ny) bool$
        +set_functions~Dequantizer~(m) void$
    }
    
    class mul_mat_t {
        <<function pointer>>
        void (n, vx, bx, info, nrc_x)
    }
    
    class DataInfo {
        +float* s
        +const char* cy
        +size_t bs, by
        +int cur_y, ne11
        +mmid_row_mapping* row_mapping
        +src1_row(iy) const char*
        +dst_row(iy) float*
        +store(ix, iy, result)
    }
    
    MulMat --> mul_mat_t : uses specialized variants
    MulMat ..> DataInfo : state container
```

**Sources:** [llamafile/iqk_mul_mat.inc:33-39](), [llamafile/iqk_mul_mat.inc:85-148]()

### Data Flow and Tiling

The `mul_mat_NxM` function implements a tiling strategy with a default `k_x_step = 64`. This works by partitioning the work into tiles that fit efficiently in CPU caches.

1.  **Tile Iteration**: The outer loops iterate over columns (`ix`) in steps of 64.
2.  **Row Batching**: It batches rows (`iy`) based on the number of available specialized functions in `funcs`.
3.  **Kernel Execution**: The specialized kernel (e.g., `funcs.back()`) is called to perform the dot products for the current tile.

**Sources:** [llamafile/iqk_mul_mat.inc:125-144]()

### Memory Mapping and Indirect Addressing

The `DataInfo` struct provides `src1_row` and `dst_row` methods that support both direct contiguous access and indirect mapping via `mmid_row_mapping`. This indirection is crucial for Mixture of Experts (MoE) where tokens may be routed to non-contiguous expert weights.

**Sources:** [llamafile/iqk_mul_mat.inc:90-118]()

## SIMD Unpacking Strategies

### ARM NEON Optimization
For ARM architectures, IQK utilizes packed block types to minimize load instructions and ensure correct alignment for NEON intrinsics:
- `block_q8_1_x4`: Groups 4 `block_q8_1` structures.
- `block_q8_0_x4`: Groups 4 `block_q8_0` structures.

**Sources:** [llamafile/iqk_mul_mat.inc:46-57]()

### Q4 Scale Processing
The `make_q4_scales` function efficiently unpacks 4-bit scales into 32-bit auxiliary buffers using bitwise shifts and masks, preparing them for vectorized scaling of dot product results.

**Sources:** [llamafile/iqk_mul_mat.inc:150-159]()

### Bit Manipulation Helpers
The implementation includes large lookup tables like `keven_signs` (128 entries) to accelerate sign extraction and bit-level manipulations during the unpacking of i-quant and k-quant formats.

**Sources:** [llamafile/iqk_mul_mat.inc:161-176]()

## Numerical Consistency and Validation

To ensure that these optimized quantized kernels maintain mathematical parity with standard implementations, llamafile provides the `backend_ops_test` harness. This tool compares the output of the IQK-accelerated CPU path against reference implementations.

- **Gate Mechanism**: The harness wires `test-backend-ops` into llamafile's runtime loading path through functions like `llamafile_has_metal` or `llamafile_has_cuda`.
- **Toggle**: Users can set `LLAMAFILE_DISABLE_SGEMM=1` to bypass IQK/tinyBLAS and use vanilla GGML code for attribution of numerical discrepancies.

**Sources:** [tests/backend_ops_harness.cpp:18-78](), [docs/building_dlls.md:78-109]()

---

# Page: GPU Backends

# GPU Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/gpu_backend.c](llamafile/gpu_backend.c)
- [llamafile/gpu_backend.h](llamafile/gpu_backend.h)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/vulkan.c](llamafile/vulkan.c)
- [tests/gpu_backend_test.cpp](tests/gpu_backend_test.cpp)

</details>



## Purpose and Scope

This page documents the GPU backend abstraction layer in llamafile, which provides unified access to NVIDIA CUDA, AMD ROCm/HIP, Apple Metal, and Vulkan compute APIs. It covers runtime detection, dynamic compilation, DSO (Dynamic Shared Object) loading, and the shared backend selection logic. For implementation details of individual backends, see [CUDA Backend](#4.3.1), [ROCm/HIP Backend](#4.3.2), [Metal Backend](#4.3.3), and [GPU GEMM Kernels](#4.3.4). For CPU compute details, see [CPU Backend](#4.2).

The GPU backend system enables llamafile to run on heterogeneous hardware without requiring users to install SDKs beyond the base GPU driver. The system automatically detects available GPUs, extracts source files, and dynamically links the appropriate compute library using `cosmo_dlopen`.

## Architecture Overview

The GPU backend system is designed around dynamic loading to maintain the "Actually Portable Executable" (APE) nature of llamafile. It uses a shared probing infrastructure to handle cross-platform differences, such as the `ms_abi` calling convention on Windows.

| Component | File | Purpose |
|-----------|------|---------|
| CUDA/ROCm Loader | [llamafile/cuda.c:20-31]() | Dynamic loading of CUDA/ROCm backends using shared symbols. |
| Metal Loader | [llamafile/metal.c:20-31]() | Runtime compilation and loading of Apple Metal dylib. |
| Vulkan Loader | [llamafile/vulkan.c:19-28]() | Dynamic loading of Vulkan backend via shared probe mechanics. |
| Shared Probe Logic | [llamafile/gpu_backend.c:18-44]() | Centralized load, crash-guard, and device-count gating logic. |

### GPU Backend Selection Flow

llamafile attempts to load backends in priority order based on the platform and user flags. In `AUTO` mode, it favors native high-performance backends (Metal on Mac, CUDA/ROCm on Linux/Windows) before falling back to Vulkan or CPU.

```mermaid
graph TD
    subgraph "Initialization [llamafile.c]"
        Start["Application Start"] --> EarlyInit["llamafile_early_gpu_init()<br/>[llamafile/llamafile.c:116]()"]
    end

    subgraph "Backend Discovery [cuda.c / metal.c / vulkan.c]"
        EarlyInit --> CheckMetal{"IsXnuSilicon()?"}
        CheckMetal -- Yes --> Metal["llamafile_has_metal()<br/>[llamafile/metal.c:110]()"]
        CheckMetal -- No --> Cuda["llamafile_has_cuda()<br/>[llamafile/cuda.c:145]()"]
        Cuda -- Fail --> Amd["llamafile_has_amd_gpu()<br/>[llamafile/cuda.c:150]()"]
        Amd -- Fail --> Vulkan["llamafile_has_vulkan()<br/>[llamafile/vulkan.c:118]()"]
    end

    subgraph "Shared Probing [gpu_backend.c]"
        Cuda --> Probe["gpu_backend_probe()<br/>[llamafile/gpu_backend.c:106]()"]
        Probe --> CrashGuard["gpu_run_guarded()<br/>[llamafile/gpu_backend.c:176]()"]
        CrashGuard -- Success --> Reg["gpu_backend_register()<br/>[llamafile/gpu_backend.c:123]()"]
        CrashGuard -- Fault --> Unlink["gpu_backend_unlink()<br/>[llamafile/gpu_backend.c:84]()"]
    end
```

Sources: [llamafile/cuda.c:84-129](), [llamafile/gpu_backend.c:106-121](), [llamafile/llamafile.h:101-116]()

## Shared Probing and Crash Guard

A significant challenge in dynamic GPU loading is that driver initialization (triggered by checking device counts) can crash the process if the driver is broken or incompatible. llamafile implements two layers of protection:

1.  **In-Process Crash Guard**: On POSIX systems, `gpu_run_guarded` installs signal handlers (SIGSEGV, SIGILL, etc.) and uses `sigsetjmp`/`siglongjmp` to recover from faults during the `get_device_count` call [llamafile/gpu_backend.c:159-190]().
2.  **Out-of-Process (OOP) Probe**: On Windows, where signal handling is less robust for foreign driver faults, `gpu_backend_probe_oop` re-executes the binary in a child process to probe the GPU. This prevents process corruption from C++/SEH exceptions that bypass `siglongjmp` [llamafile/gpu_backend.c:108-118]().

### Backend Interface Abstraction

The `GpuBackend` and `GpuBackendDesc` structures define the interface for pre-built DSO backends (CUDA, ROCm, Vulkan).

```mermaid
classDiagram
    class GpuBackendDesc {
        +const char* tag
        +const char* name
        +const char* init
        +const char* reg
        +const char* get_device_count
    }
    class GpuBackend {
        +GpuBackendDesc* desc
        +bool supported
        +void* lib_handle
        +void* backend_init
        +void* backend_reg
        +char lib_path[PATH_MAX]
    }
    GpuBackend --> GpuBackendDesc : identifies
```

Sources: [llamafile/gpu_backend.h:56-87](), [llamafile/gpu_backend.c:46-78]()

## Metal Backend Integration

The Metal backend is unique because it is compiled at runtime on macOS ARM64. Since `cosmo_dlopen()` cannot resolve symbols from the parent APE process on macOS, llamafile builds a **self-contained dylib**. This dylib includes the core GGML implementation (`ggml.c`, `ggml-alloc.c`, etc.) alongside the Metal backend code [llamafile/metal.c:29-31]().

The JIT pipeline involves:
1.  **Extraction**: Extracting source and header files from the ZIP [llamafile/metal.c:93-133]().
2.  **Preprocessing**: Handling the `.metal` shader source [llamafile/metal.c:25]().
3.  **Compilation**: Invoking the system compiler to produce a `.dylib` [llamafile/metal.c:26]().
4.  **Loading**: Dynamic loading via `cosmo_dlopen()` and symbol resolution [llamafile/metal.c:27]().

Sources: [llamafile/metal.c:56-90](), [llamafile/metal.c:153-170]()

## CUDA, ROCm, and Vulkan Loading

These backends follow a shared pattern of loading pre-built DSOs. llamafile looks for these libraries in priority order:
1.  The embedded `/zip/` filesystem (extracted to a temporary app directory) [llamafile/cuda.c:24-26]().
2.  The user's home directory `~/.llamafile/` [llamafile/cuda.c:25]().

### Calling Convention Handling
On Windows, GPU DSOs typically use the `ms_abi` calling convention, while the Cosmopolitan host uses System V. The `gpu_call_*` helpers in `gpu_backend.c` wrap these calls to ensure the correct ABI is used based on the `IsWindows()` check [llamafile/gpu_backend.c:39-78]().

Sources: [llamafile/cuda.c:46-62](), [llamafile/vulkan.c:42-49](), [llamafile/gpu_backend.c:97-141]()

## Child Pages

For detailed information on specific backends and kernel optimizations, refer to the following sub-pages:

*   [CUDA Backend](#4.3.1) — NVIDIA-specific implementation, `nvcc` flags, and compute capability detection.
*   [ROCm/HIP Backend](#4.3.2) — AMD-specific implementation, `hipcc` usage, and GFX architecture targeting.
*   [Metal Backend](#4.3.3) — Apple Silicon integration, self-contained dylib creation, and `.metal` shader handling.
*   [GPU GEMM Kernels](#4.3.4) — Technical details of the TinyBLAS GPU kernels (e.g., `matmul_block2d`, `matmul_warp2d`) used across CUDA and ROCm.

Sources: [llamafile/llamafile.h:101-116](), [llamafile/gpu_backend.h:29-42]()

---

# Page: CUDA Backend

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/patches/ggml_include_ggml-cuda.h.patch](llama.cpp.patches/patches/ggml_include_ggml-cuda.h.patch)
- [llama.cpp.patches/patches/ggml_src_ggml-cuda_ggml-cuda.cu.patch](llama.cpp.patches/patches/ggml_src_ggml-cuda_ggml-cuda.cu.patch)
- [llamafile/cuda.bat](llamafile/cuda.bat)
- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/cuda.sh](llamafile/cuda.sh)
- [llamafile/cuda_parallel.bat](llamafile/cuda_parallel.bat)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/rocm.bat](llamafile/rocm.bat)
- [llamafile/rocm_parallel.bat](llamafile/rocm_parallel.bat)

</details>



## Purpose and Scope

This document describes the CUDA backend implementation in llamafile, which provides GPU acceleration for NVIDIA GPUs (via CUDA) and AMD GPUs (via ROCm/HIP). The CUDA backend uses a dynamic loading strategy where it attempts to load pre-built shared objects (DSOs) bundled within the executable or located in specific system directories. It targets architectures from Pascal through Hopper for NVIDIA, and various GFX architectures for AMD.

For information about the Metal backend for Apple Silicon, see [4.3.3](). For details about GPU matrix multiplication kernels (tinyBLAS), see [4.3.4](). For the general backend architecture abstraction, see [4.1]().

## Architecture Overview

The CUDA backend operates through a multi-stage initialization process that determines GPU availability and handles dynamic linking via `cosmo_dlopen`. Unlike the Metal backend, which JIT-compiles sources at runtime, the CUDA backend focuses on loading pre-compiled DSOs (`ggml-cuda.so` or `ggml-cuda.dll`) to avoid the overhead of `nvcc` or `hipcc` during standard execution.

### CUDA Backend Initialization Flow

```mermaid
flowchart TD
    Start["llamafile_has_cuda()"]
    CheckOnce["cosmo_once(&g_cuda.once, ImportCuda)"]
    CheckGPU{"FLAG_gpu allows<br/>CUDA/AMD?"}
    
    subgraph Loading_Logic ["ImportCudaImpl (llamafile/cuda.c)"]
        TryCuda["TryGpuBackend(cuda_dso, LinkCudaNvidia)"]
        TryRocm["TryGpuBackend(rocm_dso, LinkCudaAmd)"]
        Probe["gpu_backend_probe() / oop"]
    end

    LinkDSO["gpu_backend_link()"]
    Register["gpu_backend_register()"]
    
    Success["g_cuda.supported = true"]
    Fail["Return false"]
    
    Start --> CheckOnce
    CheckOnce --> CheckGPU
    CheckGPU -->|No| Fail
    CheckGPU -->|Yes| TryCuda
    TryCuda -->|Success| Probe
    TryCuda -->|Fail| TryRocm
    TryRocm -->|Success| Probe
    TryRocm -->|Fail| Fail
    
    Probe -->|Devices Found| Register
    Register --> Success
```

**Sources:** [llamafile/cuda.c:145-148](), [llamafile/cuda.c:84-129](), [llamafile/cuda.c:76-82]()

### Code Entity Mapping

The following table maps system concepts to specific code entities within the CUDA implementation:

| System Name | Code Entity | Role |
| :--- | :--- | :--- |
| **Backend State** | `g_cuda` | Global `GpuBackend` instance holding DSO handles and function pointers [llamafile/cuda.c:44](). |
| **NVIDIA Descriptor** | `CUDA_DESC` | `GpuBackendDesc` defining CUDA-specific symbol names [llamafile/cuda.c:46-53](). |
| **AMD Descriptor** | `ROCM_DESC` | `GpuBackendDesc` defining ROCm-specific symbol names [llamafile/cuda.c:55-62](). |
| **Initialization** | `ImportCuda` | Orchestrates the loading and registration of the backend [llamafile/cuda.c:131-143](). |
| **Device Probe** | `gpu_backend_probe_oop` | Out-of-process probe for Windows to prevent driver-init crashes [llamafile/cuda.c:81](). |

**Sources:** [llamafile/cuda.c:44-82]()

## Dynamic DSO Loading

llamafile prioritizes loading pre-compiled binaries to minimize startup latency. It uses `cosmo_dlopen` (wrapped in `gpu_backend_link`) to load `.so` (Linux) or `.dll` (Windows) files.

### Search and Link Mechanics
1.  **Identity Selection**: The backend uses two descriptors (`CUDA_DESC` and `ROCM_DESC`) over a single `GpuBackend` structure. This allows it to share symbol resolution logic while distinguishing between NVIDIA and AMD at the UI level [llamafile/cuda.c:42-44]().
2.  **Dynamic Thunks**: Functions like `LinkCudaNvidia` and `LinkCudaAmd` act as thunks that pass the correct descriptor to the shared `gpu_backend_link` machinery [llamafile/cuda.c:65-71]().
3.  **Symbol Resolution**: The system resolves symbols defined in the descriptors, such as `ggml_backend_cuda_init` and `ggml_backend_cuda_get_device_count` [llamafile/cuda.c:49-51]().

### Runtime Wrappers
The CUDA backend provides wrapper functions that check for backend support before dispatching to the loaded DSO symbols:
*   `ggml_backend_cuda_init(int device)`: Calls the loaded `backend_init` pointer, handling `__ms_abi__` calling convention on Windows [llamafile/cuda.c:157-168]().
*   `ggml_backend_cuda_get_device_count()`: Dispatches to `gpu_call_device_count` [llamafile/cuda.c:170-174]().

**Sources:** [llamafile/cuda.c:157-189](), [llamafile/cuda.c:46-62]()

## Compilation and Build System

While the runtime primarily loads DSOs, llamafile includes scripts for users to compile the CUDA/ROCm backends if pre-built binaries are missing.

### NVIDIA CUDA Compilation (`cuda.sh` / `cuda.bat`)
The build scripts use `nvcc` to compile the GGML CUDA backend.
*   **Architecture Targeting**: Targets include `sm_75` (Turing), `sm_80` (Ampere), `sm_86` (Ampere Mobile), `sm_89` (Ada), and `sm_90` (Hopper). Support for Blackwell (`sm_120f`) is included when using CUDA 13+ [llamafile/cuda.sh:198-204](), [llamafile/cuda.bat:159-161]().
*   **Virtual PTX**: For minimal size builds, the script uses `compute_75` and `compute_90` virtual PTX to allow JIT-compilation on newer hardware while keeping the binary small [llamafile/cuda.sh:191-196](), [llamafile/cuda.bat:126-131]().
*   **TinyBLAS vs cuBLAS**: By default, the scripts compile with `GGML_USE_TINYBLAS`, but can be switched to `GGML_USE_NVIDIA_CUBLAS` (or `cuBLAS`) via the `--cublas` flag [llamafile/cuda.sh:142-156](), [llamafile/cuda.bat:92-102]().

### AMD ROCm Compilation (`rocm.sh` / `rocm.bat`)
The ROCm build scripts use `hipcc` (or `clang++` with HIP support) to target AMD GPUs.
*   **GFX Targets**: Targets include `gfx906` (Vega 20), `gfx942` (MI300), `gfx1030` (RDNA2), and `gfx1100`-`gfx1103` (RDNA3) [llamafile/rocm.bat:96-121]().
*   **HIP Abstraction**: Uses `-DGGML_USE_HIP=1` and `-D__HIP_PLATFORM_AMD__` to compile the shared CUDA/HIP codebase for AMD hardware [llamafile/rocm.bat:135]().
*   **Binary Size**: The `--offload-compress` flag is used to shrink the fat binary for ROCm [llamafile/rocm.bat:138]().

**Sources:** [llamafile/cuda.sh:188-212](), [llamafile/rocm.bat:96-138](), [llamafile/cuda.bat:125-161]()

## Size and Optimization Flags

The build system provides several flags to control the footprint of the resulting CUDA DSO:

| Flag | Effect | Code Reference |
| :--- | :--- | :--- |
| `--minimize-size` | Enables minimal archs, excludes IQ quants, and enables compression. | [llamafile/cuda.sh:61-66]() |
| `--no-iq-quants` | Excludes IQ quant MMQ template instances to reduce binary size. | [llamafile/cuda.sh:70-72]() |
| `--compress` | Passes `--compress-mode=size` to `nvcc` (requires CUDA >= 12.8). | [llamafile/cuda.sh:220-229]() |
| `--fa-all-quants` | Compiles all flash-attention vector quantization combinations. | [llamafile/cuda.sh:58-60]() |

**Sources:** [llamafile/cuda.sh:45-78](), [llamafile/cuda.bat:37-41]()

## Comparison with Metal Backend

Unlike the Metal backend which focuses on macOS ARM64 and performs dynamic source extraction and preprocessing, the CUDA backend relies on external toolchains (`nvcc`/`hipcc`) and external driver libraries (`nvcuda.dll`/`libcuda.so`).

| Feature | CUDA Backend | Metal Backend |
| :--- | :--- | :--- |
| **Language** | CUDA C++ / HIP | Metal Shading Language |
| **Compilers** | `nvcc` / `hipcc` | System `cc` (for dylib) + `metal` |
| **Dynamic Loading** | DSO via `cosmo_dlopen` | Dylib via `cosmo_dlopen` |
| **Self-Contained** | No (requires external driver) | Yes (includes ggml core) |
| **Compilation** | External scripts (`cuda.sh`) | In-process JIT (`metal.c`) |

**Sources:** [llamafile/cuda.c:22-31](), [llamafile/metal.c:23-31]()

## Key Files and Components

*   `llamafile/cuda.c`: Runtime dynamic loader and symbol resolver [llamafile/cuda.c:1-192]().
*   `llamafile/cuda.sh` / `cuda.bat`: Build scripts for NVIDIA GPUs [llamafile/cuda.sh:1-240](), [llamafile/cuda.bat:1-175]().
*   `llamafile/rocm.bat`: Build script for AMD GPUs on Windows [llamafile/rocm.bat:1-210]().
*   `llamafile/cuda_parallel.bat`: Parallelized Windows build using a custom C job runner [llamafile/cuda_parallel.bat:1-175]().
*   `llama.cpp.patches/patches/ggml_src_ggml-cuda_ggml-cuda.cu.patch`: Patches applied to ensure correct cross-module memory management via `free_struct` [llama.cpp.patches/patches/ggml_src_ggml-cuda_ggml-cuda.cu.patch:95-111]().

**Sources:** [llamafile/cuda.c:1-192](), [llamafile/cuda.sh:1-240](), [llamafile/rocm.bat:1-210]()

---

# Page: ROCm/HIP Backend

# ROCm/HIP Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/patches/ggml_include_ggml-cuda.h.patch](llama.cpp.patches/patches/ggml_include_ggml-cuda.h.patch)
- [llamafile/cuda.bat](llamafile/cuda.bat)
- [llamafile/cuda.sh](llamafile/cuda.sh)
- [llamafile/cuda_parallel.bat](llamafile/cuda_parallel.bat)
- [llamafile/rocm.bat](llamafile/rocm.bat)
- [llamafile/rocm.sh](llamafile/rocm.sh)
- [llamafile/rocm_parallel.bat](llamafile/rocm_parallel.bat)

</details>



The ROCm/HIP Backend provides GPU acceleration for AMD graphics cards through AMD's ROCm (Radeon Open Compute) platform and HIP (Heterogeneous-compute Interface for Portability) API. This backend enables llamafile to offload tensor operations to AMD GPUs for faster inference by dynamically compiling or loading GGML CUDA kernels translated for AMD hardware.

**Scope**: This page covers AMD GPU support implementation, including runtime architecture detection, dynamic compilation using `hipcc`, and DSO (Dynamic Shared Object) loading via `cosmo_dlopen`.

---

## Overview

The ROCm/HIP backend provides a portable abstraction layer that allows llamafile to run CUDA-based compute kernels on AMD GPUs. The system treats the `ggml-cuda` source as a dual-purpose codebase that is compiled with `hipcc` to target AMD's discrete and integrated GPUs.

### System Architecture and Data Flow

```mermaid
graph TB
    subgraph "ROCm/HIP Integration"
        FLAG_GPU["FLAG_gpu<br/>(LLAMAFILE_GPU_AMD)"]
        DETECTION["llamafile_has_amd_gpu()"]
        CUDA_C["llamafile/cuda.c<br/>CudaBackend struct"]
    end
    
    subgraph "Compilation Path"
        HIPCC_FIND["Find hipcc<br/>/opt/rocm/bin/hipcc"]
        ARCH_DETECT["Detect gfx arch<br/>--offload-arch=gfx1100,..."]
        COMPILE_SH["rocm.sh / rocm.bat<br/>Parallel Compilation"]
        TINYBLAS["tinyblas.cu<br/>Custom Kernels"]
        DSO_OUTPUT["ggml-rocm.so/dll"]
    end
    
    subgraph "Runtime Loading"
        DLOPEN["cosmo_dlopen()<br/>Load Shared Object"]
        DLSYM["cosmo_dlsym()<br/>Import Symbols"]
        IMPORT["Import: ggml_backend_cuda_init<br/>Import: ggml_backend_cuda_reg"]
        REGISTER["ggml_backend_register()<br/>Register with GGML"]
    end
    
    FLAG_GPU --> DETECTION
    DETECTION --> CUDA_C
    CUDA_C --> HIPCC_FIND
    HIPCC_FIND --> ARCH_DETECT
    ARCH_DETECT --> COMPILE_SH
    TINYBLAS --> COMPILE_SH
    COMPILE_SH --> DSO_OUTPUT
    DSO_OUTPUT --> DLOPEN
    DLOPEN --> DLSYM
    DLSYM --> IMPORT
    IMPORT --> REGISTER
```

**Sources**: [llamafile/cuda.c:20-28](), [llamafile/rocm.sh:20-31](), [llamafile/rocm.bat:3-13]()

---

## Backend Selection and Initialization

The system manages the ROCm backend through the `CudaBackend` structure. This structure is shared with the CUDA implementation but switches logic based on the `is_amd` boolean flag.

### Code Entity Space: CudaBackend Structure

The following diagram maps the logical components of the ROCm backend to the specific members of the `CudaBackend` struct defined in the source.

```mermaid
classDiagram
    class CudaBackend {
        +bool supported
        +bool is_amd
        +atomic_uint once
        +void* lib_handle
        +ggml_backend_t backend_init(int device)
        +ggml_backend_reg_t backend_reg()
        +int get_device_count()
        +void get_device_description(int device, char* desc, size_t size)
        +void log_set(callback, user_data)
    }
    
    CudaBackend --|> LinkCuda : "Populated by cosmo_dlsym"
    CudaBackend --|> TryLoadPrebuiltDso : "Loads /zip/ or app dir"
    CudaBackend --|> ggml_backend_cuda_init : "Maps to DSO symbol"
```

**Key Initialization Logic**:
1. **DSO Discovery**: The system first attempts to load a pre-built DSO from the embedded ZIP filesystem (`/zip/ggml-rocm.so` on Linux/macOS or `/zip/ggml-rocm.dll` on Windows) or the local application directory [llamafile/cuda.c:163-194]().
2. **Extraction**: If a bundled DSO is found, it is extracted to the local `.llamafile` cache directory because `cosmo_dlopen` cannot execute directly from the ZIP [llamafile/cuda.c:170-193]().
3. **Symbol Linking**: The `LinkCuda` function uses `cosmo_dlsym` to map local function pointers (like `g_cuda.backend_init`) to the symbols exported by the ROCm DSO (e.g., `ggml_backend_cuda_init`) [llamafile/cuda.c:120-161]().

**Sources**: [llamafile/cuda.c:56-70](), [llamafile/cuda.c:120-161](), [llamafile/cuda.c:163-194]()

---

## GPU Architecture Detection and Targeting

AMD GPUs are targeted using the `--offload-arch` flag. The build system targets a wide range of architectures by default to ensure portability across different generations of Radeon hardware.

### Supported Architectures in rocm.sh and rocm.bat

The build scripts explicitly target the following architectures to maximize compatibility:

| Flag | Architecture | Typical Hardware |
|------|--------------|------------------|
| `gfx906` | Vega 20 | Radeon VII, Instinct MI50 [llamafile/rocm.sh:88](), [llamafile/rocm.bat:97]() |
| `gfx942` | CDNA 3 | AMD Instinct MI300X/MI300A [llamafile/rocm.sh:96](), [llamafile/rocm.bat:98]() |
| `gfx1030` | RDNA 2 | RX 6800, 6900 XT [llamafile/rocm.sh:89](), [llamafile/rocm.bat:99]() |
| `gfx1031` | RDNA 2 | RX 6700 series [llamafile/rocm.sh:90](), [llamafile/rocm.bat:100]() |
| `gfx1032` | RDNA 2 | RX 6600 series [llamafile/rocm.sh:91](), [llamafile/rocm.bat:101]() |
| `gfx1100` | RDNA 3 | RX 7900 XTX [llamafile/rocm.sh:92](), [llamafile/rocm.bat:102]() |
| `gfx1101` | RDNA 3 | RX 7800 series [llamafile/rocm.sh:93](), [llamafile/rocm.bat:103]() |
| `gfx1102` | RDNA 3 | RX 7600 series [llamafile/rocm.sh:94](), [llamafile/rocm.bat:104]() |
| `gfx1103` | RDNA 3 | Ryzen 7000 Mobile (Phoenix) [llamafile/rocm.sh:95](), [llamafile/rocm.bat:105]() |

**Sources**: [llamafile/rocm.sh:87-108](), [llamafile/rocm.bat:96-121]()

---

## Compilation Process

When a pre-built DSO is not available, llamafile can compile the ROCm backend at runtime if `hipcc` (Linux) or `clang++.exe` (Windows ROCm SDK) is detected.

### The rocm.sh / rocm.bat Build Pipeline

The scripts automate the parallel compilation of the GGML ROCm backend, combining core GGML CUDA source with llamafile's `tinyblas` kernels.

1. **Environment Setup**:
    - **Linux**: Detects `hipcc` at `/opt/rocm/bin/hipcc` or via `ROCM_PATH` [llamafile/rocm.sh:48-56]().
    - **Windows**: Detects `clang++.exe` via `HIP_PATH` or by searching `C:\Program Files\AMD\ROCm\*` [llamafile/rocm.bat:80-94]().
2. **TinyBLAS Integration**: Copies `tinyblas.h`, `tinyblas.cu`, and `tinyblas-compat.h` to the build directory [llamafile/rocm.sh:82-85](), [llamafile/rocm.bat:124-126]().
3. **Compiler Flags**:
    - `-DGGML_USE_HIP=1`: Enables HIP-specific code paths in GGML [llamafile/rocm.sh:123](), [llamafile/rocm.bat:135]().
    - `-DGGML_USE_TINYBLAS=1`: Opts for llamafile's optimized GEMM kernels over standard hipBLAS [llamafile/rocm.sh:125](), [llamafile/rocm.bat:135]().
    - `-fPIC -shared`: Required for creating the dynamic library [llamafile/rocm.sh:113]().
    - `--offload-compress`: Shrinks the resulting fat binary by compressing device code [llamafile/rocm.sh:128](), [llamafile/rocm.bat:138]().
4. **Parallel Compilation**:
    - **Linux**: Uses `compile_gpu_sources_parallel` to build `.cu` files using multiple CPU cores [llamafile/rocm.sh:138]().
    - **Windows**: Uses a small C job runner (`parallel.exe`) to manage concurrent compilation [llamafile/rocm_parallel.bat:108-116]().
5. **Linking**: Combines object files into the final `ggml-rocm.so` or `ggml-rocm.dll` [llamafile/rocm.sh:148](), [llamafile/rocm.bat:214]().

**Sources**: [llamafile/rocm.sh:47-151](), [llamafile/rocm.bat:80-216](), [llamafile/rocm_parallel.bat:108-116]()

---

## TinyBLAS and Cross-Platform Abstraction

Llamafile uses a custom BLAS implementation called **TinyBLAS** to provide high-performance matrix multiplication without the heavy dependency of the full ROCm/hipBLAS library.

### TinyBLAS Integration Logic

```mermaid
graph LR
    subgraph "llamafile/tinyblas.cu"
        KERNELS["Matrix Mult Kernels<br/>(Warp Tiling)"]
    end
    
    subgraph "GGML Integration"
        GGML_CUDA["ggml-cuda.cu"]
        COMPAT["tinyblas-compat.h"]
    end
    
    KERNELS --> COMPAT
    COMPAT --> GGML_CUDA
    
    subgraph "Build Defines"
        USE_HIP["-DGGML_USE_HIP=1"]
        USE_TINY["-DGGML_USE_TINYBLAS=1"]
    end
    
    USE_HIP --> GGML_CUDA
    USE_TINY --> GGML_CUDA
```

The `tinyblas-compat.h` header provides the necessary shims to make TinyBLAS kernels compatible with the GGML CUDA backend, allowing the same high-level logic to run on both NVIDIA and AMD hardware by simply switching the compiler from `nvcc` to `hipcc` [llamafile/rocm.sh:123-125](), [llamafile/rocm.bat:135]().

**Sources**: [llamafile/rocm.sh:123-125](), [llamafile/rocm.bat:135](), [llamafile/cuda.c:20-28]()

---

## Runtime Loading and Symbol Mapping

The backend is loaded dynamically at runtime using Cosmopolitan's `cosmo_dlopen`. This allows the main llamafile executable to remain small while loading the heavy GPU-specific code only when needed.

### Function Mapping Table

| Logical Function | DSO Symbol | Purpose |
|------------------|------------|---------|
| `g_cuda.backend_init` | `ggml_backend_cuda_init` | Initializes the ROCm backend for a specific device index [llamafile/cuda.c:132](). |
| `g_cuda.backend_reg` | `ggml_backend_cuda_reg` | Returns the backend registration structure for GGML [llamafile/cuda.c:135](). |
| `g_cuda.get_device_count` | `ggml_backend_cuda_get_device_count` | Detects the number of available AMD GPUs [llamafile/cuda.c:138](). |
| `g_cuda.log_set` | `ggml_log_set` | Redirects ROCm backend logging to the llamafile logger [llamafile/cuda.c:145](). |

**Sources**: [llamafile/cuda.c:120-161](), [llama.cpp.patches/patches/ggml_include_ggml-cuda.h.patch:1-14]()

---

# Page: Metal Backend

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/patches/ggml_src_ggml-metal_ggml-metal.cpp.patch](llama.cpp.patches/patches/ggml_src_ggml-metal_ggml-metal.cpp.patch)
- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)

</details>



## Purpose and Scope

The Metal backend provides Apple Silicon GPU acceleration for llamafile on macOS and iOS. It implements a dynamic compilation and loading system that extracts Metal source files from the executable's embedded ZIP filesystem, compiles them into a self-contained dynamic library (DSO) using the system compiler, and links them at runtime.

This approach ensures compatibility across different macOS versions without requiring pre-built binaries for every possible environment. For NVIDIA or AMD acceleration, see [CUDA Backend](4.3.1) or [ROCm/HIP Backend](4.3.2).

---

## Architecture Overview

The Metal backend operates by transforming embedded source code into a functional GPU provider at runtime. Unlike the CUDA/ROCm backends which attempt to load pre-built DSOs [llamafile/cuda.c:24-31](), the Metal backend prioritizes a JIT (Just-In-Time) compilation pipeline to ensure optimal performance on the host's specific hardware and OS version.

### Natural Language to Code Entity Space: Initialization Flow

The following diagram maps the high-level initialization concepts to the specific C functions and structures in the codebase.

```mermaid
graph TD
    subgraph "Initialization Entry"
        START["Application Start"]
        HAS_METAL["llamafile_has_metal()<br/>[llamafile/metal.c:354-359]()"]
        ONCE_GUARD["cosmo_once(&g_metal.once, ImportMetal)<br/>[llamafile/metal.c:357]()"]
    end

    subgraph "Platform Validation"
        IMPORT_METAL["ImportMetal()<br/>[llamafile/metal.c:334-345]()"]
        IS_SILICON["IsXnuSilicon()<br/>[llamafile/metal.c:335]()"]
        FLAG_GPU["FLAG_gpu check<br/>[llamafile/metal.c:338-341]()"]
    end

    subgraph "DSO Preparation"
        BUILD_METAL["BuildMetal(dso_path)<br/>[llamafile/metal.c:166-286]()"]
        EXTRACT["llamafile_extract()<br/>[llamafile/metal.c:215]()"]
        COMPILE["posix_spawnp('cc')<br/>[llamafile/metal.c:254]()"]
    end

    subgraph "Runtime Linking"
        LINK_METAL["LinkMetal(dso_path)<br/>[llamafile/metal.c:288-332]()"]
        DLOPEN["cosmo_dlopen()<br/>[llamafile/metal.c:292]()"]
        G_METAL["static struct MetalBackend g_metal<br/>[llamafile/metal.c:153-164]()"]
    end

    START --> HAS_METAL
    HAS_METAL --> ONCE_GUARD
    ONCE_GUARD --> IMPORT_METAL
    IMPORT_METAL --> IS_SILICON
    IS_SILICON --> FLAG_GPU
    FLAG_GPU --> BUILD_METAL
    BUILD_METAL --> EXTRACT
    EXTRACT --> COMPILE
    COMPILE --> LINK_METAL
    LINK_METAL --> DLOPEN
    DLOPEN --> G_METAL
```

**Sources:** [llamafile/metal.c:153-359](), [llamafile/cuda.c:24-31]()

---

## Source File Management

The Metal backend carries its own source code within the executable. It "yoinks" (embeds) the necessary `llama.cpp` and `ggml` files using the Cosmopolitan `__static_yoink` macro.

### Embedded Assets

The following files are embedded and tracked in the `metal_srcs` array for runtime extraction:

| File Type | Examples | Source Reference |
| :--- | :--- | :--- |
| **GGML Core** | `ggml.c`, `ggml-alloc.c`, `ggml-quants.c`, `ggml-threading.cpp` | [llamafile/metal.c:56-61]() |
| **Headers** | `ggml.h`, `ggml-metal.h`, `ggml-impl.h`, `ggml-cpu-impl.h` | [llamafile/metal.c:64-76]() |
| **Metal Kernels** | `ggml-metal.metal`, `ggml-metal-ops.cpp`, `ggml-metal-common.cpp` | [llamafile/metal.c:79-82](), [llamafile/metal.c:87-90]() |
| **Objective-C** | `ggml-metal-device.m`, `ggml-metal-context.m` | [llamafile/metal.c:83-86]() |

### Extraction and Dependency Logic

At runtime, `BuildMetal` checks if the files in the application directory (`~/.llamafile/`) are up to date using `llamafile_is_file_newer_than` [llamafile/metal.c:205](). If the embedded ZIP versions are newer, it extracts them [llamafile/metal.c:215](). 

A key step in the pipeline is `PreprocessMetalShader` [llamafile/metal.c:166](), which inlines header files into `ggml-metal.metal` to create a self-contained shader source before compilation. The backend specifically targets Apple Silicon; if `IsXnuSilicon()` returns false, the initialization terminates [llamafile/metal.c:335-336]().

**Sources:** [llamafile/metal.c:93-133](), [llamafile/metal.c:166-225](), [llamafile/metal.c:335-336]()

---

## Compilation Process

If a rebuild is required (e.g., first run or `FLAG_recompile` is set), llamafile invokes the system compiler (`cc`) via `posix_spawnp` [llamafile/metal.c:254](). Compilation is skipped if `FLAG_nocompile` is true [llamafile/llamafile.h:32]().

### Compiler Flags and Rationale

The compilation command uses specific flags to ensure the resulting DSO is compatible with the Cosmopolitan Libc environment:

| Flag | Purpose | Code Reference |
| :--- | :--- | :--- |
| `-O3` | High optimization for math kernels | [llamafile/metal.c:231]() |
| `-fPIC` | Position Independent Code for shared library | [llamafile/metal.c:232]() |
| `-shared` | Produce a `.dylib` / `.so` | [llamafile/metal.c:233]() |
| `-ffixed-x28` | **Critical:** Reserves x28 register for Cosmo TLS (Thread Local Storage) | [llamafile/metal.c:237]() |
| `-framework Metal` | Links Apple's Metal framework | [llamafile/metal.c:247]() |
| `-framework Foundation`| Links Apple's Foundation framework for Objective-C support | [llamafile/metal.c:248]() |

**Sources:** [llamafile/metal.c:227-251](), [llamafile/llamafile.h:32-37]()

---

## Dynamic Linking and Dispatch

Once the DSO is compiled, `LinkMetal` loads it into the process space using `cosmo_dlopen` [llamafile/metal.c:292]().

### Code Entity Space: Symbol Mapping

This diagram illustrates how the `g_metal` structure is populated with symbols from the dynamically generated library.

```mermaid
classDiagram
    class MetalBackend {
        +bool supported
        +atomic_uint once
        +void* lib_handle
        +backend_init()
        +backend_is_metal()
        +backend_metal_reg()
        +log_set()
    }

    class DynamicLibrarySymbols {
        <<DSO: ggml-metal.dylib>>
        ggml_backend_metal_init()
        ggml_backend_is_metal()
        ggml_backend_metal_reg()
        ggml_log_set()
    }

    MetalBackend --|> DynamicLibrarySymbols : cosmo_dlsym imports
```

The mapping occurs in `LinkMetal`:
* `backend_init` maps to `ggml_backend_metal_init` [llamafile/metal.c:303]().
* `backend_metal_reg` maps to `ggml_backend_metal_reg` [llamafile/metal.c:309]().
* `log_set` maps to `ggml_log_set` [llamafile/metal.c:312]().

**Sources:** [llamafile/metal.c:153-164](), [llamafile/metal.c:288-332]()

---

## API Integration

The Metal backend provides standard `ggml` entry points that wrap the dynamic function pointers stored in `g_metal`.

### Key Functions

*   **`ggml_backend_metal_init()`**: Checks for Metal support and returns a `ggml_backend_t` instance [llamafile/metal.c:361-365]().
*   **`ggml_backend_is_metal()`**: Identifies if a specific backend instance is using the Metal implementation [llamafile/metal.c:367-371]().
*   **`ggml_backend_metal_reg()`**: Returns the backend registration structure required for the GGML backend registry [llamafile/metal.c:373-377]().

### Cross-Module Memory Management

A critical patch in `llama.cpp.patches/patches/ggml_src_ggml-metal_ggml-metal.cpp.patch` adds `ggml_backend_metal_buffer_free_struct` [llama.cpp.patches/patches/ggml_src_ggml-metal_ggml-metal.cpp.patch:75-77](). This ensures that when the Metal backend is loaded as a dynamic library, the buffer structure (allocated by the dylib's `new`) is freed by the dylib's own `delete` operator, preventing memory corruption across module boundaries.

### Logging Control

Llamafile redirects Metal-specific logging through `ggml_log_set`. If a log callback is requested before the Metal DSO is loaded, it is stored in `g_metal_pending_log` [llamafile/metal.c:146-150]() and applied immediately after the library is linked [llamafile/metal.c:316-320]().

**Sources:** [llamafile/metal.c:361-387](), [llama.cpp.patches/patches/ggml_src_ggml-metal_ggml-metal.cpp.patch:71-87]()

---

## Platform Support Matrix

| Feature | Support Level | Notes |
| :--- | :--- | :--- |
| **macOS (ARM64)** | Full | Primary target for Metal acceleration. |
| **macOS (x86_64)** | None | Metal backend specifically checks for `IsXnuSilicon()` [llamafile/metal.c:335](). |
| **iOS** | Supported | Relies on the same Metal kernel implementation and JIT logic. |
| **Linux/Windows** | None | Users should refer to [CUDA Backend](4.3.1) or [ROCm/HIP Backend](4.3.2). |

**Sources:** [llamafile/metal.c:334-345]()

---

# Page: GPU GEMM Kernels

# GPU GEMM Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/tinyblas-compat.h](llamafile/tinyblas-compat.h)
- [llamafile/tinyblas.cu](llamafile/tinyblas.cu)
- [llamafile/tinyblas.h](llamafile/tinyblas.h)
- [tests/strsm/BUILD.mk](tests/strsm/BUILD.mk)
- [tests/strsm/build_and_run.sh](tests/strsm/build_and_run.sh)
- [tests/strsm/strsm_test.cu](tests/strsm/strsm_test.cu)

</details>



## Purpose and Scope

This page documents the GPU kernel implementations for General Matrix Multiplication (GEMM) operations in the tinyBLAS library. These kernels execute on NVIDIA CUDA and AMD ROCm/HIP GPUs to perform high-performance matrix multiplication operations (`C = α*A*B + β*C`). The implementations use block tiling, warp tiling, and shared memory optimization to approach cuBLAS-level performance [llamafile/tinyblas.cu:32-39]().

For the overall GPU backend architecture and dynamic loading mechanisms, see [GPU Backends](#4.3). For CPU-based matrix multiplication, see [CPU GEMM Optimization](#4.2.1).

## Kernel Architecture Overview

The tinyBLAS GPU implementation provides specialized kernels with increasing complexity based on problem size and batching requirements.

| Kernel | Use Case | Key Features | Location |
|--------|----------|--------------|----------|
| `matvec` | Matrix-vector (n=1, k≥4096) | Warp reduction, Kahan summation | [llamafile/tinyblas.cu:101-113]() |
| `matmul_block2d` | Small matrices, batched GEMM | Simple block tiling, minimal shared memory | [llamafile/tinyblas.cu:143-226]() |
| `matmul_warp2d` | Large matrices, main path | Warp-level tiling, vectorized loads | [llamafile/tinyblas.cu:233-356]() |

**Kernel Selection Flow**

```mermaid
graph TB
    Entry["tinyblasGemmEx<br/>(API Entry)"]
    CheckMatvec["n == 1 &&<br/>k >= 4096 &&<br/>isone(alpha) &&<br/>!beta"]
    Matvec["matvec_launch<br/>Warp reduction"]
    CheckSize{"Large matrix?<br/>(default path)"}
    Warp2d["matmul_warp2d<br/>BM=128, BN=64"]
    Block2d["matmul_block2d<br/>BM=16, BN=16"]
    
    Entry --> CheckMatvec
    CheckMatvec -->|Yes| Matvec
    CheckMatvec -->|No| CheckSize
    CheckSize -->|Yes| Warp2d
    CheckSize -->|Batched| Block2d
    
    Matvec --> Result["GPU Execution"]
    Warp2d --> Result
    Block2d --> Result
```

Sources: [llamafile/tinyblas.cu:131-137](), [llamafile/tinyblas.cu:514-532]()

## Block Tiling Kernel (matmul_block2d)

The `matmul_block2d` kernel implements a block-tiled matrix multiplication suitable for small to medium matrices and batched operations. Each thread block processes a `BM×BN` tile of the output matrix [llamafile/tinyblas.cu:143-145]().

**Memory Hierarchy**

```mermaid
graph TB
    GlobalA["Global Memory A<br/>(m×k)"]
    GlobalB["Global Memory B<br/>(k×n)"]
    SharedAs["Shared Memory As<br/>(BK×BM)"]
    SharedBs["Shared Memory Bs<br/>(BK×BN)"]
    RegisterAt["Thread Registers At<br/>(TM elements)"]
    RegisterBt["Thread Registers Bt<br/>(TN elements)"]
    RegisterCt["Thread Registers Ct<br/>(TM×TN elements)"]
    
    GlobalA --> SharedAs
    GlobalB --> SharedBs
    SharedAs --> RegisterAt
    SharedBs --> RegisterBt
    RegisterAt --> RegisterCt
    RegisterBt --> RegisterCt
    RegisterCt --> GlobalC["Global Memory C<br/>(m×n)"]
```

**Kernel Configuration**

The block kernel uses template parameters to control tile sizes:

- **BM, BN**: Block dimensions (typically 16×16) [llamafile/tinyblas.cu:143]()
- **BK**: K-dimension block size (equals `THREAD_COUNT`) [llamafile/tinyblas.cu:147]()
- **TM, TN**: Per-thread tile dimensions (typically 4×4) [llamafile/tinyblas.cu:143]()

**Algorithm Steps**:

1. **Load A and B tiles into shared memory** - Each thread loads data into `As` and `Bs` arrays [llamafile/tinyblas.cu:185-192]().
2. **Synchronize threads** - `__syncthreads()` ensures shared memory is ready [llamafile/tinyblas.cu:194]().
3. **Compute outer product** - Each thread computes a `TM×TN` tile using values from shared memory [llamafile/tinyblas.cu:196-204]().
4. **Accumulate in registers** - Results accumulate in `Ct[TM * TN]` array [llamafile/tinyblas.cu:170]().
5. **Write results** - After all K iterations, write `Ct` to global memory with alpha/beta scaling [llamafile/tinyblas.cu:209-225]().

Sources: [llamafile/tinyblas.cu:143-226]()

## Warp Tiling Kernel (matmul_warp2d)

The `matmul_warp2d` kernel is the primary high-performance implementation, adding warp-level tiling on top of block tiling. This kernel achieves performance comparable to NVIDIA cuBLAS [llamafile/tinyblas.cu:233-356]().

**Default Configuration** [llamafile/tinyblas.cu:520-529]():

```cpp
TT = 256    // Total threads per block
BM = 128    // Block M dimension
BN = 64     // Block N dimension  
BK = 64     // Block K dimension
VE = 16     // Vector elements per load
WM = 32     // Warp M dimension
WN = 32     // Warp N dimension
TM = 8      // Thread M dimension
TN = 4      // Thread N dimension
```

**Three-Level Tiling Hierarchy**

```mermaid
graph TB
    Block["Block (BM×BN)<br/>128×64 = 8192 elements<br/>8 warps"]
    Warp0["Warp 0 (WM×WN)<br/>32×32 = 1024 elements<br/>32 threads"]
    Warp1["Warp 1 (WM×WN)<br/>32×32 = 1024 elements"]
    WarpN["Warp 7..."]
    Thread0["Thread (TM×TN)<br/>8×4 = 32 elements<br/>registers"]
    Thread1["Thread 1..."]
    ThreadN["Thread 31..."]
    
    Block --> Warp0
    Block --> Warp1
    Block --> WarpN
    Warp0 --> Thread0
    Warp0 --> Thread1
    Warp0 --> ThreadN
```

**Vectorized Memory Loading**

The warp kernel uses vectorized loads (`VE=16`) to maximize memory bandwidth. Each thread loads multiple elements per transaction:

- **A matrix loading** [llamafile/tinyblas.cu:287-296](): Loads `VE` elements at a time, utilizing coalesced access patterns.
- **B matrix loading** [llamafile/tinyblas.cu:298-307](): Similar vectorized pattern for B matrix.
- **Shared memory layout**: `As[BK * BM]` and `Bs[BK * BN]` arrays store tiles [llamafile/tinyblas.cu:264-267]().

Sources: [llamafile/tinyblas.cu:233-356](), [llamafile/tinyblas.cu:473-511]()

## Matrix-Vector Specialization (matvec)

When multiplying a matrix by a vector (`n=1`), a specialized kernel achieves better performance through warp-level reduction [llamafile/tinyblas.cu:81-128]().

**Conditions for Use** [llamafile/tinyblas.cu:131-137]():
- `n == 1` (vector output)
- `k >= 4096` (long enough for efficiency)
- `!(m % WARPSIZE)` (m divisible by 32)
- `!(k % WARPSIZE)` (k divisible by 32)
- `isone(alpha) && !beta` (no scaling)

**Warp Reduction Algorithm** [llamafile/tinyblas.cu:101-113]():

```mermaid
graph TB
    Init["Initialize Ct[32] and Ce[32]<br/>error compensation arrays"]
    Loop["For l in k:<br/>Each thread processes<br/>k/32 elements"]
    Madd["Kahan summation:<br/>madd(&Ct[j], &Ce[j], A[...], B[l])"]
    Reduce["Warp reduction:<br/>warpSum(Ct[j]) for j in 0..31"]
    Write["Thread 0 writes<br/>C[i+j] = result"]
    
    Init --> Loop
    Loop --> Madd
    Madd --> Reduce
    Reduce --> Write
```

**Kahan Summation** [llamafile/tinyblas.cu:90-98](): The kernel uses compensated summation to reduce floating-point error accumulation:

```cpp
WORD z = x * y - *kahan;      // Subtract accumulated error
WORD t = *tally + z;           // Add to running sum
*kahan = (t - *tally) - z;    // Update error compensation
*tally = t;                    // Store new sum
```

Sources: [llamafile/tinyblas.cu:81-128]()

## Triangular Solve (STRSM)

TinyBLAS includes a batched triangular solve implementation (`tinyblasStrsmBatched`) used for solving linear systems where the coefficient matrix is triangular [llamafile/tinyblas.h:74-78](). This is specifically utilized by the `solve_tri` CUDA backend in GGML [tests/strsm/strsm_test.cu:31]().

**Implementation Validation**:
The correctness of the STRSM implementation is validated against cuBLAS using a dedicated test suite [tests/strsm/strsm_test.cu:23-41](). This test measures:
- Average kernel execution time over multiple iterations [tests/strsm/strsm_test.cu:37]().
- Maximum absolute error and RMSE [tests/strsm/strsm_test.cu:38-39]().
- Units in Last Place (ULP) difference [tests/strsm/strsm_test.cu:40]().

Sources: [llamafile/tinyblas.h:74-78](), [tests/strsm/strsm_test.cu:19-41](), [tests/strsm/BUILD.mk:7-12]()

## Compatibility Layer

TinyBLAS provides a compatibility header `tinyblas-compat.h` that allows the `ggml` CUDA backend to use TinyBLAS as a drop-in replacement for cuBLAS by mapping `cublas*` types and functions to `tinyblas*` equivalents [llamafile/tinyblas-compat.h:20-30]().

**Key Mappings**:
- `cublasHandle_t` → `tinyblasHandle_t` [llamafile/tinyblas-compat.h:42]()
- `cublasSgemm` → `tinyblasSgemm` [llamafile/tinyblas-compat.h:60]()
- `cublasGemmEx` → `tinyblasGemmEx` [llamafile/tinyblas-compat.h:62]()
- `cublasStrsmBatched` → `tinyblasStrsmBatched` [llamafile/tinyblas-compat.h:154]()

**Precision Warning**:
TinyBLAS does not support BF16 (bfloat16). The compatibility layer maps `CUDA_R_16BF` to `TINYBLAS_R_16F`, but this will produce incorrect results due to different bit layouts. The backend is expected to check `GGML_USE_TINYBLAS` and disable BF16 paths [llamafile/tinyblas-compat.h:103-113]().

Sources: [llamafile/tinyblas-compat.h:1-156]()

## Data Type Support

The kernels support multiple precision levels through template instantiation [llamafile/tinyblas.cu:560-642]().

**Supported Combinations** [llamafile/tinyblas.cu:591-641]():

| Input (A, B) | Output (C) | Compute Type | Use Case |
|--------------|------------|--------------|----------|
| `half` | `half` | `half` (16F) | Maximum throughput |
| `half` | `half` | `float` (32F) | Better accuracy |
| `half` | `float` | `float` (32F) | Mixed precision |
| `float` | `float` | `float` (32F) | Full precision |

Sources: [llamafile/tinyblas.cu:560-642]()

---

# Page: HTTP Server and API

# HTTP Server and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llama.cpp.patches/patches/common_arg.cpp.patch](llama.cpp.patches/patches/common_arg.cpp.patch)
- [llama.cpp.patches/patches/common_common.cpp.patch](llama.cpp.patches/patches/common_common.cpp.patch)
- [llama.cpp.patches/patches/tools_server_server-models.cpp.patch](llama.cpp.patches/patches/tools_server_server-models.cpp.patch)
- [llama.cpp.patches/patches/tools_server_server.cpp.patch](llama.cpp.patches/patches/tools_server_server.cpp.patch)
- [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch](llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)

</details>



The llamafile HTTP server provides a high-performance, local inference endpoint derived from `llama.cpp`'s server implementation. It is designed to be both a developer-friendly tool and a production-ready backend, supporting industry-standard APIs and advanced security features like sandboxing.

The server is integrated directly into the llamafile executable and can be invoked in multiple execution modes (e.g., `--server` or the combined TUI+Server `AUTO` mode) [llamafile/chatbot_main.cpp:158-160](). It handles model loading, state management, and request dispatching across various backends.

## Server Architecture and Execution

The server's entry point is `server_main`, a patched version of `llama_server` that allows llamafile to inject custom logic for initialization, sandboxing, and lifecycle management [llama.cpp.patches/patches/tools_server_server.cpp.patch:40-42]().

### Request Lifecycle Diagram
This diagram maps the flow of an HTTP request through the system components, from the network listener to the inference engine.

```mermaid
graph TD
    subgraph "Network Space"
        Client["HTTP Client (Browser/CURL)"]
    end

    subgraph "Server Entity Space"
        Listener["httplib::Server / SSLServer"]
        CtxHTTP["server_http_context"]
        CtxServer["server_context"]
        ModelsHandler["common_models_handler"]
    end

    subgraph "Inference Space"
        LlamaModel["llama_model"]
        LlamaCtx["llama_context"]
    end

    Client -- "POST /v1/chat/completions" --> Listener
    Listener -- "dispatch" --> CtxHTTP
    CtxHTTP -- "queue task" --> CtxServer
    CtxServer -- "request model" --> ModelsHandler
    ModelsHandler -- "inference" --> LlamaCtx
    LlamaCtx -- "weights access" --> LlamaModel
```
**Sources:** [llama.cpp.patches/patches/tools_server_server.cpp.patch:86-90](), [llama.cpp.patches/patches/tools_server_server.cpp.patch:141-145]()

## Key Features

- **OpenAI Compatibility**: Implements the `/v1/chat/completions` and `/v1/completions` endpoints, allowing llamafile to drop into existing workflows designed for OpenAI [llamafile/chatbot_api.cpp:20-50]().
- **Anthropic Messages API**: Support for Anthropic-style message formats and tool-calling structures.
- **Web UI**: An embedded user interface available at `localhost:8080` (by default) for interactive testing and configuration.
- **TLS/SSL Support**: Encrypted communication using `mbedTLS` [llamafile/BUILD.mk:73-77](). The server supports `HTTPS` via `httplib::SSLServer` [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:132-144]().
- **Sandboxing**: Advanced security using `pledge()` and `unveil()` on supported platforms to restrict filesystem and network access [llama.cpp.patches/patches/tools_server_server.cpp.patch:93-102]().

## Execution Modes and Configuration

Llamafile uses a sophisticated argument parsing system to distinguish between its own flags and those passed to the underlying `llama.cpp` server logic.

| Mode | Flag | Description |
| :--- | :--- | :--- |
| **SERVER** | `--server` | HTTP server only. Enables full sandboxing by default [llamafile/args.cpp:127](). |
| **AUTO** | (default) | Combined TUI chat and HTTP server. Sandbox is disabled to allow the in-process TUI to connect to the server [llama.cpp.patches/patches/tools_server_server.cpp.patch:104-107](). |
| **CLI** | `--cli` | Single prompt/response mode using `chatbot_cli.cpp` [llamafile/chatbot_cli.cpp:148-150](). |
| **CHAT** | `--chat` | Interactive TUI only. No HTTP server is started [llamafile/chatbot_main.cpp:158-160](). |

**Sources:** [llamafile/args.cpp:127](), [llamafile/chatbot_main.cpp:158-165]()

### Initialization Flow
The following diagram illustrates how the server initializes, specifically highlighting the point where the sandbox is applied relative to model loading.

```mermaid
sequenceDiagram
    participant M as main()
    participant A as llamafile_args_parse()
    participant S as server_main()
    participant SB as llamafile_sandbox_server()
    participant L as llama_model_load_from_file()

    M->>A: Filter flags (--gpu, --server, etc.)
    A-->>M: LlamafileArgs
    M->>S: Invoke with filtered argv
    S->>S: common_init()
    Note over S: Initialize TLS (ctx_http.init)
    S->>SB: Apply pledge/unveil
    Note over SB: Restrict FS to model/media paths
    S->>L: Load GGUF (Sandboxed)
    S->>S: ctx_http.start()
```
**Sources:** [llamafile/args.cpp:127](), [llama.cpp.patches/patches/tools_server_server.cpp.patch:56-145]()

## API Endpoints and Compatibility
For detailed information on supported routes, request/response schemas, and how llamafile patches `llama.cpp` to support specific tool-calling and multimodal features, see **[API Endpoints and Compatibility](#5.1)**.

## Security and Sandboxing
Llamafile provides industry-leading security for LLM deployment via `pledge()` and `unveil()`. To learn about promise sets, Landlock LSM integration, and the `--confine-reads` flag, see **[Security and Sandboxing](#5.2)**.

## Integration Testing
The server and API surface are verified using a comprehensive Python-based integration suite. These tests cover:
- **SSL/TLS**: Verification of HTTPS serving and certificate handling [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:46-52]().
- **Multimodal**: API-based image description and question answering [llamafile/image.cpp:20-40]().
- **Condition Variables**: Patches ensure stability under heavy load by working around Cosmopolitan/XNU futex limitations [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:17-30]().

**Sources:** [llamafile/BUILD.mk:145-168](), [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:12-30]()

---

# Page: API Endpoints and Compatibility

# API Endpoints and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/fetch-ui-assets.sh](llama.cpp.patches/fetch-ui-assets.sh)
- [llama.cpp.patches/patches/common_arg.cpp.patch](llama.cpp.patches/patches/common_arg.cpp.patch)
- [llama.cpp.patches/patches/common_common.cpp.patch](llama.cpp.patches/patches/common_common.cpp.patch)
- [llama.cpp.patches/patches/common_http.h.patch](llama.cpp.patches/patches/common_http.h.patch)
- [llama.cpp.patches/patches/tools_server_server-http.cpp.patch](llama.cpp.patches/patches/tools_server_server-http.cpp.patch)
- [llama.cpp.patches/patches/tools_server_server-models.cpp.patch](llama.cpp.patches/patches/tools_server_server-models.cpp.patch)
- [llama.cpp.patches/patches/tools_server_server.cpp.patch](llama.cpp.patches/patches/tools_server_server.cpp.patch)
- [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch](llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch)

</details>



llamafile provides a robust HTTP API surface that maintains high compatibility with industry-standard protocols while introducing optimizations for local execution and portability. The server is derived from `llama.cpp` but is heavily patched to support the Cosmopolitan Libc environment, specialized sandboxing, and unified execution modes.

## Unified Server Entry Point

The llamafile server logic is encapsulated in `server_main`, a modified entry point that allows the server to run either as a standalone process or as a background backend for the interactive TUI.

### Implementation Details
The server implementation in [llama.cpp.patches/patches/tools_server_server.cpp.patch:38-44]() replaces the standard `llama_server` with `server_main`. This function accepts optional callbacks:
- `on_ready`: Invoked when the HTTP server is fully initialized and the model is loaded [llama.cpp.patches/patches/tools_server_server.cpp.patch:41]().
- `on_shutdown_available`: Provides the caller with a handle to trigger a graceful termination [llama.cpp.patches/patches/tools_server_server.cpp.patch:42]().

### Data Flow and Initialization
The following diagram illustrates the server startup sequence, highlighting where llamafile-specific patches (like Metal backend registration and sandboxing) are integrated into the `llama.cpp` server flow.

**Server Startup and Initialization Flow**
```mermaid
sequenceDiagram
    participant M as "main (chatbot_main.cpp)"
    participant S as "server_main (server.cpp)"
    participant L as "llama.cpp Core"
    participant B as "Backend (Metal/CUDA)"
    participant SB as "Sandbox (sandbox.c)"

    M->>S: "Calls server_main()"
    S->>B: "llamafile_has_metal() [Trigger registration]" [llama.cpp.patches/patches/tools_server_server.cpp.patch:67-68]
    S->>L: "common_init()" [llama.cpp.patches/patches/tools_server_server.cpp.patch:70]
    S->>L: "llama_backend_init()" [llama.cpp.patches/patches/tools_server_server.cpp.patch:74]
    S->>SB: "llamafile_sandbox_server() [pledge/unveil]" [llama.cpp.patches/patches/tools_server_server.cpp.patch:94-100]
    S->>L: "llama_server() [HTTP loop]" [llama.cpp.patches/patches/tools_server_server.cpp.patch:82-84]
    S->>M: "on_ready() callback" [llama.cpp.patches/patches/tools_server_server.cpp.patch:41]
```
Sources: [llama.cpp.patches/patches/tools_server_server.cpp.patch:38-155]()

## API Endpoints

llamafile supports three primary API surfaces, served by default at `http://localhost:8080`.

### 1. OpenAI-Compatible API
The primary endpoint for integration is `/v1/chat/completions`. It supports:
- **Streaming**: Server-sent events (SSE) for real-time token generation.
- **Vision**: Multi-modal inputs via base64 encoded images in the `messages` array.
- **Tool Calling**: Integration for function calling, supported by patches to the `llama.cpp` server logic.

### 2. Anthropic Messages API
llamafile provides compatibility for applications designed for the Anthropic Messages API, mapping these requests internally to the underlying GGML inference engine.

### 3. Local Web UI
A user-friendly chatbot interface is available at the root URL (`/`). The assets for this UI are fetched from Hugging Face during the build process and embedded into the binary.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/v1/chat/completions` | POST | OpenAI-compatible chat completion |
| `/v1/models` | GET | Lists available loaded models |
| `/health` | GET | Returns server status (ready/loading/error) |
| `/tokenize` | POST | Converts text to model-specific tokens |
| `/detokenize` | POST | Converts tokens back to text |

Sources: [llama.cpp.patches/patches/tools_server_server.cpp.patch:141-143](), [llama.cpp.patches/fetch-ui-assets.sh:2-9]()

## Web UI Asset Management

The web UI is a Svelte/PWA application. llamafile uses a specialized script `fetch-ui-assets.sh` to download prebuilt assets from the `ggml-org/llama-ui` Hugging Face bucket [llama.cpp.patches/fetch-ui-assets.sh:4-9]().

- **Compression**: To minimize binary size, every asset is gzip-compressed and stored in a `_gzip/` mirror directory [llama.cpp.patches/fetch-ui-assets.sh:11-14]().
- **Embedding**: The `tools/ui/embed.cpp` utility bakes these files into `ui.cpp` and `ui.h` for static serving by the embedded server [llama.cpp.patches/fetch-ui-assets.sh:8-9]().
- **Fallback**: If assets cannot be fetched, the build generates a "no-asset" `ui.cpp`, allowing the server to function without the UI [llama.cpp.patches/fetch-ui-assets.sh:16-18]().

Sources: [llama.cpp.patches/fetch-ui-assets.sh:1-111]()

## llamafile-Specific Patches

The `llama.cpp` server is modified via several patches to handle the unique requirements of the Actually Portable Executable (APE) format and the Cosmopolitan runtime.

### Threading and Signal Handling
To prevent process termination during signal interrupts, worker threads in `httplib.cpp` and `server-models.cpp` block signals. This ensures that `pthread_cond_timedwait` (used by `condition_variable::wait`) is not interrupted by `EINTR`, which can cause `libcxx` to terminate the process [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:8-22](), [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:67-82]().

### Futex Timeout Workaround
On macOS (XNU), untimed futex waits in Cosmopolitan Libc can expire after approximately 72 minutes. llamafile patches `server-models.cpp` and `httplib.cpp` to replace `cond.wait()` with `cond.wait_for()` using a 30-second interval to prevent `ETIMEDOUT` exceptions [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:16-30](), [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:32-38]().

### Multi-modal Memory Management
The server logic is patched to account for the memory requirements of multi-modal projection models (`mmproj`). When `params.fit_params` is enabled, the server calculates the size of the projection model tensors and reserves extra GPU VRAM to prevent allocation failures during request time [llama.cpp.patches/patches/common_common.cpp.patch:104-120]().

**Memory Fit Calculation for Multi-modal Models**
```mermaid
graph TD
    subgraph "common_init_result (common_common.cpp)"
        A["Check params.mmproj.path"] --> B{"Is params.mmproj_use_gpu true?"}
        B -- "Yes" --> C["gguf_init_from_file()"]
        C --> D["Iterate gguf_get_n_tensors()"]
        D --> E["Accumulate mmproj_size"]
        E --> F["Add mmproj_size to fit_params_target"]
        F --> G["common_fit_params()"]
    end
```
Sources: [llama.cpp.patches/patches/common_common.cpp.patch:104-129]()

### SSL and CA Root Support
llamafile enables SSL support via `mbedtls`. A key patch in `httplib.cpp` uses `__static_yoink("ssl_root_support")` to ensure that the Mozilla CA roots, zipped into the APE, are included by the linker [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:46-52](). This provides a trust-store fallback on hosts without a system CA store, such as Windows [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:49-50]().

Sources: [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:46-66](), [llama.cpp.patches/patches/tools_server_server-http.cpp.patch:8-12]()

---

# Page: Security and Sandboxing

# Security and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/llamafile-640x640.png](docs/images/llamafile-640x640.png)
- [docs/images/mozilla-logo-bw-rgb.png](docs/images/mozilla-logo-bw-rgb.png)
- [docs/index.md](docs/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/security.md](docs/security.md)
- [docs/support.md](docs/support.md)
- [llamafile/sandbox.c](llamafile/sandbox.c)

</details>



llamafile provides a multi-layered security system designed to protect the host system from potentially malicious models or exploits in the inference engine. This system leverages Cosmopolitan Libc to provide consistent sandboxing primitives across different operating systems, primarily using `pledge()` and `unveil()` semantics.

The sandboxing system is active by default in all execution modes (CLI, CHAT, and SERVER) unless a GPU backend is utilized or the user explicitly disables it [docs/security.md:8-19]().

## The Sandboxing Mechanism

The core of the llamafile sandbox is built on two OpenBSD-inspired primitives implemented for Linux and OpenBSD within Cosmopolitan Libc:

1.  **`pledge()`**: Restricts the system calls a process can make to a predefined set of "promises" [llamafile/sandbox.c:23-26](). On Linux, this is implemented using SECCOMP BPF filters [llamafile/sandbox.c:24-25]().
2.  **`unveil()`**: Restricts the filesystem paths that a process can see and access [llamafile/sandbox.c:27-30](). On Linux, this utilizes the Landlock LSM (available in kernel 5.13+) [llamafile/sandbox.c:28-30]().

### Promise Sets

llamafile uses specific promise sets depending on the operational mode:

| Promise Set | Description | Usage in llamafile |
| :--- | :--- | :--- |
| `stdio` | Basic I/O on open FDs, memory mapping (without `PROT_EXEC`), futexes, and thread creation. | Required for GGML inference and basic operation [llamafile/sandbox.c:39-41](). |
| `rpath` | Read-only access to files. | Used to open model weights and the executable's internal ZIP store [llamafile/sandbox.c:42-42](). |
| `wpath` | Write access to existing files. | Used for saving chat logs or persistent state [llamafile/sandbox.c:43-43](). |
| `cpath` | Create/rename/unlink files. | Used in `--chat` mode for temporary files [llamafile/sandbox.c:44-44](). |
| `inet` | Full IPv4/IPv6 networking (connect and accept). | Standard networking promise [llamafile/sandbox.c:46-46](). |
| `anet` | "Async" networking: allows `accept()` but forbids `connect()`. | Primary security layer for `--server` mode on Linux [llamafile/sandbox.c:47-49](). |

**Sources:** [llamafile/sandbox.c:36-50](), [docs/security.md:23-43]()

### Sandbox Lifecycle and Data Flow

The sandbox is applied early in the process lifecycle but after initial resource acquisition (like loading the model weights into memory).

```mermaid
graph TD
    A["main() Start"] --> B["llamafile_has_gpu()"]
    B --> C{"GPU Loaded?"}
    C -- "Yes" --> D["Skip Sandbox (Driver Access Required)"]
    C -- "No" --> E{"FLAG_unsecure?"}
    E -- "Yes" --> D
    E -- "No" --> F["llamafile_sandbox_enter()"]
    F --> G["unveil() Paths (if FLAG_confine_reads)"]
    G --> H["pledge() Promises"]
    H --> I["Worker Threads Spawned"]
    I --> J["Model Inference / HTTP Server"]
```
**Sources:** [llamafile/sandbox.c:51-72](), [llamafile/sandbox.c:107-115](), [docs/security.md:73-88]()

## Sandboxing in Different Modes

### CLI and Chat Modes
In these modes, llamafile typically pledges `stdio rpath tty` (CLI) or `stdio rpath wpath cpath tty` (CHAT) [docs/security.md:41-43](). This allows the engine to read model weights and interact with the terminal but prevents any outbound network activity. Path confinement is usually not applied here as these modes legitimately read user-chosen files (e.g., via `/upload` or `--image`) [llamafile/sandbox.c:140-141]().

### Server Mode
The server mode utilizes a more complex sandbox to allow network listening while preventing the server from "calling home" or being used as a proxy.
*   **Promises**: Typically `stdio anet rpath` on Linux [docs/security.md:23-24]().
*   **`anet` Promise**: This Linux-specific extension ensures the process can accept incoming HTTP connections but cannot initiate any outbound connections [llamafile/sandbox.c:47-49]().
*   **Relaxation**: If outbound features like `--rpc` or MCP proxies are used, the promise is relaxed to `inet` to allow `connect()` [docs/security.md:74-77]().

### Path Confinement (`--confine-reads`)
By default, `unveil()` is not applied because the server might need to open files at request time (like static assets or multimodal media) [docs/security.md:37-38](). When `--confine-reads` is passed, llamafile restricts visibility to:
*   The executable itself.
*   The directory containing the weights and its shards.
*   Specific directories for media (`--media-path`) or web roots (`--path`) [docs/security.md:46-52]().

**Sources:** [docs/security.md:21-68](), [llamafile/sandbox.c:163-188]()

## Implementation Details

### Key Functions and Variables

| Code Entity | File | Description |
| :--- | :--- | :--- |
| `llamafile_sandbox()` | [llamafile/sandbox.c:142-147]() | High-level policy entry point. Checks GPU and `--unsecure` before applying. |
| `llamafile_sandbox_enter()` | [llamafile/sandbox.c:153-161]() | Boilerplate wrapper that calls `llamafile_sandbox()` and logs status. |
| `sandbox_install_pledge()` | [llamafile/sandbox.c:118-127]() | Sets `__pledge_mode` to `EPERM` and calls the Libc `pledge()`. |
| `FLAG_unsecure` | [llamafile/sandbox.c:92-92]() | Global flag to disable sandboxing entirely via `--unsecure`. |
| `FLAG_confine_reads` | [llamafile/sandbox.c:93-93]() | Global flag to enable `unveil()` path confinement. |

### The GPU Exception
GPU backends (CUDA, ROCm, Metal) are loaded dynamically via `cosmo_dlopen()`. Drivers require access to `/dev` nodes and `ioctl` calls that are not covered by standard sandbox promises [llamafile/sandbox.c:60-62](). If a GPU is in use, `llamafile_has_gpu()` returns true, and `sandbox_skip_status()` returns `LLAMAFILE_SANDBOX_GPU`, causing the sandbox to be skipped [llamafile/sandbox.c:110-111]().

### Penalty Mode
On Linux, llamafile configures the sandbox to return `EPERM` (Permission Denied) rather than killing the process on a violation by setting `__pledge_mode = PLEDGE_PENALTY_RETURN_EPERM` [llamafile/sandbox.c:120-121](). This allows blocked syscalls to surface as ordinary I/O errors [docs/security.md:89-92](). On OpenBSD, the process is always terminated with `SIGABRT` on violation [llamafile/sandbox.c:69-70]().

## Code Entity Map

The following diagram maps high-level security concepts to specific implementation entities in `sandbox.c`.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        SEC["SECCOMP BPF Filters"]
        LL["Landlock LSM"]
        US["Unsecure Override"]
        GS["GPU Sandbox Exception"]
    end

    subgraph "Code Entity Space (sandbox.c)"
        P["pledge()"]
        U["unveil()"]
        F_UN["FLAG_unsecure"]
        H_GPU["llamafile_has_gpu()"]
        S_STAT["sandbox_skip_status()"]
        P_MODE["__pledge_mode"]
    end

    SEC --> P
    LL --> U
    US --> F_UN
    F_UN --> S_STAT
    GS --> H_GPU
    H_GPU --> S_STAT
    S_STAT --> P
    P --> P_MODE
```
**Sources:** [llamafile/sandbox.c:92-127](), [docs/security.md:1-20]()

## Verification

The sandbox can be verified manually or via the test suite:
*   **Manual Check**: On Linux, checking `/proc/$PID/status` for `Seccomp: 2` indicates the filter is active [docs/security.md:122-123]().
*   **Unit Tests**: `tests/sandbox_test.c` (accessible via `make o//tests/sandbox_test`) exercises every promise set and asserts that forbidden operations return `EPERM` [docs/security.md:98-106]().
*   **Integration Tests**: `tests/integration/run_tests.sh -m sandbox` verifies end-to-end behavior, including path confinement and the `--unsecure` flag [docs/security.md:108-117]().

**Sources:** [docs/security.md:98-125](), [llamafile/sandbox.c:133-137]()

---

# Page: Multimodal Support (LLaVA)

# Multimodal Support (LLaVA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)
- [tests/integration/tests/test_multimodal.py](tests/integration/tests/test_multimodal.py)

</details>



## Purpose and Scope

This document describes the multimodal vision-language capabilities in llamafile, implemented through the LLaVA (Large Language and Vision Assistant) architecture. This support enables language models to process and understand images by integrating a CLIP vision encoder with the LLaMA text model. The system processes images into embeddings that are combined with text tokens, allowing the model to answer questions about visual content.

In addition to the core inference engine, llamafile provides a rich interactive chatbot interface with multimodal support, including image uploading and data URI extraction. Integration tests verify these capabilities across CLI, TUI, and Server modes [tests/integration/tests/test_multimodal.py:1-173]().

For deep technical details on the image processing pipeline, see [Image Processing Pipeline](#6.1).

---

## Architecture Overview

The multimodal system consists of three main components: the CLIP vision encoder, a multimodal projector, and the LLaMA language model. Images are processed independently through CLIP to generate embeddings, which are then projected into LLaMA's embedding space and interleaved with text tokens for unified processing. The build system includes `clip.cpp` and specific multimodal tools to support these operations [llama.cpp.patches/llamafile-files/BUILD.mk:68](), [llamafile/BUILD.mk:48]().

### High-Level Component Diagram

```mermaid
graph TB
    subgraph Input["Input Layer"]
        IMG["Image File<br/>(JPG/PNG)"]
        TEXT["Text Prompt<br/>(string)"]
        URI["Data URI Extraction<br/>ApiBackend::build_content"]
    end
    
    subgraph Vision["Vision Processing"]
        STBI["stbi_load_from_memory<br/>(stb_image.h)"]
        PREP["clip_image_preprocess<br/>bicubic_resize + normalize"]
    end
    
    subgraph CLIP["CLIP Vision Encoder<br/>(clip.cpp)"]
        LAYERS["clip_layer structs<br/>Transformer Layers"]
        ATTN["ggml_mul_mat<br/>Attention"]
    end
    
    subgraph Integration["LLaMA Integration"]
        EMBED["llava_image_embed struct"]
        MTMD["mtmd_context g_mtmd"]
    end
    
    subgraph Chatbot["Chatbot Interface"]
        REPL["repl() loop<br/>chatbot_repl.cpp"]
        UPLOAD["on_upload command<br/>chatbot_file.cpp"]
        PENDING["g_pending_file_content"]
    end
    
    IMG --> UPLOAD
    UPLOAD --> STBI
    URI --> STBI
    STBI --> PREP
    PREP --> LAYERS
    LAYERS --> ATTN
    ATTN --> EMBED
    
    TEXT --> REPL
    REPL --> URI
    UPLOAD --> PENDING
    PENDING --> MTMD
    EMBED --> MTMD
```

**Sources:** [llamafile/chatbot_main.cpp:52-60](), [llamafile/chatbot_file.cpp:39-96](), [llamafile/chatbot_repl.cpp:154-210](), [llamafile/chatbot_api.cpp:58-102](), [llama.cpp.patches/llamafile-files/BUILD.mk:68]()

---

## Chatbot Multimodal Integration

The llamafile chatbot provides a user-friendly way to interact with multimodal models through both a Command Line Interface (CLI) and a REPL.

### Image Uploading and Handling
Users can provide images to the model using the `/upload` command in the REPL or by embedding data URIs in their text input.

| Feature | Implementation | Description |
|-----------|----------|---------|
| `/upload` Command | [llamafile/chatbot_file.cpp:39-96]() | Loads a local image file, displays it in the terminal, and queues it for the next prompt. |
| Data URI Handling | [llamafile/chatbot_api.cpp:58-102]() | `ApiBackend::build_content` parses input text for `data:image/` URIs and converts them to JSON `image_url` parts. |
| Pending Content | [llamafile/chatbot_main.cpp:60]() | Stores uploaded file content in `g_pending_file_content` until the user sends a message. |
| Image Placeholder | [llamafile/chatbot_main.cpp:84-87]() | Uses `IMAGE_PLACEHOLDER_TOKEN` (-31337) to mark image positions in the sequence. |

### Multimodal Context
The chatbot maintains a global multimodal context `g_mtmd` initialized during startup if the `--mmproj` flag is provided. This context is used by the `DirectBackend` to process images locally.

```mermaid
graph LR
    subgraph GlobalState["Global Multimodal State"]
        MTMD["mtmd_context *g_mtmd"]
        PARAMS["common_params *g_params"]
        PENDING["string g_pending_file_content"]
    end

    subgraph Logic["Processing Logic"]
        UPLOAD["on_upload()"]
        REPL["repl()"]
        API["ApiBackend::build_content()"]
    end

    UPLOAD -->|Updates| PENDING
    PENDING -->|Injected into| REPL
    API -->|Transforms URIs| REPL
    REPL -->|Uses| MTMD
```

**Sources:** [llamafile/chatbot_main.cpp:52-60](), [llamafile/chatbot_file.cpp:67-96](), [llamafile/chatbot_api.cpp:58-64]()

---

## Image Processing Pipeline (Summary)

The pipeline converts raw image bytes into high-dimensional vectors that the language model can understand. For a detailed breakdown of this process, see [Image Processing Pipeline](#6.1).

1.  **Loading**: Images are read from disk via `/upload` [llamafile/chatbot_file.cpp:56-60]() or extracted from data URIs [llamafile/chatbot_api.cpp:58-102]().
2.  **Preprocessing**: Images are resized and normalized using CLIP-specific parameters.
3.  **Encoding**: The CLIP Vision Transformer processes image patches through self-attention layers.
4.  **Projection**: A projector maps CLIP outputs to the LLaMA embedding dimension.
5.  **Interleaving**: Resulting image embeddings are inserted at the position of the image placeholder token [llamafile/chatbot_main.cpp:84-87]().

---

## Interactive Commands

The chatbot REPL includes specific commands to manage multimodal interactions and the conversation state.

| Command | Function | File Reference |
|---------|----------|----------------|
| `/upload FILE` | Shares a local image or text file with the assistant. | [llamafile/chatbot_file.cpp:39-96]() |
| `/clear` | Restarts the conversation, clearing the context window. | [llamafile/chatbot_comm.cpp:63-64]() |
| `/undo` | Erases the last exchange, restoring the conversation to the previous state. | [llamafile/chatbot_hist.cpp:181-194]() |
| `/forget` | Erases the oldest chat message to free up context space. | [llamafile/chatbot_hist.cpp:195-215]() |

**Sources:** [llamafile/chatbot_comm.cpp:33-87](), [llamafile/chatbot_hist.cpp:181-215](), [llamafile/chatbot_file.cpp:39-96]()

---

## Model Loading and Initialization

When running in multimodal mode, llamafile initializes both the LLM and the vision encoder.

1.  **GPU Initialization**: GPU support is initialized before loading models to ensure backends like Metal or CUDA are ready [llamafile/chatbot_main.cpp:125-138]().
2.  **Model Loading**: The main model is loaded via `llama_model_load_from_file` [llamafile/chatbot_main.cpp:189]().
3.  **Multimodal Context**: If a projector is provided via `--mmproj`, the `mtmd_context` is created to handle vision tasks [llamafile/chatbot_main.cpp:55]().
4.  **Compute Description**: The system identifies the active compute backend (e.g., "Apple Metal GPU") for logging [llamafile/chatbot_main.cpp:68-81]().

**Sources:** [llamafile/chatbot_main.cpp:55](), [llamafile/chatbot_main.cpp:68-81](), [llamafile/chatbot_main.cpp:125-189]()

---

## Child Pages

- [Image Processing Pipeline](#6.1) — Detailed documentation of image upload, base64 encoding, compression, CLIP vision encoder integration, and embedding generation.

---

# Page: Image Processing Pipeline

# Image Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)
- [tests/integration/tests/test_multimodal.py](tests/integration/tests/test_multimodal.py)

</details>



## Purpose and Scope

This document describes the image processing pipeline in llamafile, covering both the client-side preparation in the Web UI/Chatbot and the server-side ingestion into the multimodal LLM inference engine. The pipeline handles image upload, base64 encoding, compression, data URI parsing, and integration with the CLIP vision encoder for embedding generation.

The pipeline supports the local Chatbot REPL (via the `/upload` command), the CLI mode (via the `--image` flag), and the HTTP server API (via OpenAI-compatible multimodal messages).

---

## System Overview

The image processing pipeline bridges the gap between raw user files and high-dimensional vector embeddings. It begins with the user providing an image, which is normalized and encoded, and ends in the inference engine where it is processed by a CLIP model.

### Architecture Diagram: End-to-End Flow

```mermaid
flowchart TD
    subgraph Input["Input Interface"]
        CLI["Chatbot REPL /upload"]
        CMD["CLI --image flag"]
        API["HTTP /v1/chat/completions"]
    end

    subgraph Encoding["Encoding & Transport"]
        Base64["Base64 Encoding"]
        DataURI["Data URI Construction"]
        JSON["JSON Payload (image_url)"]
    end

    subgraph Server["Llamafile Core (C++)"]
        Extract["extract_data_uris()"]
        DUParse["DataUri::parse()"]
        MTMD["mtmd_context"]
    end

    subgraph Inference["Vision Engine"]
        CLIP["CLIP Vision Encoder"]
        Embeds["Image Embeddings"]
        Llama["llama_decode()"]
    end

    CLI --> Base64
    CMD --> DataURI
    API --> JSON
    
    Base64 --> Extract
    JSON --> Extract
    DataURI --> Extract
    
    Extract --> DUParse
    DUParse --> MTMD
    MTMD --> CLIP
    CLIP --> Embeds
    Embeds --> Llama
```

**Sources:** [llamafile/chatbot_api.cpp:58-102](), [llamafile/chatbot_main.cpp:55-60](), [llamafile/chatbot_repl.cpp:154-220](), [llamafile/extract_data_uris.cpp:24-30]()

---

## Client and Interface Handling

### Chatbot REPL (/upload)
In the interactive CLI, users can upload images using the `/upload` command. The command reads the file from disk, encodes it as a data URI, and prepares it for the next user message.

- **Accumulation**: Content from `/upload` is stored in the global `g_pending_file_content` buffer [llamafile/chatbot_main.cpp:60]().
- **Integration**: When the user sends their next text message, the pending image content is prepended to the message body [llamafile/chatbot_repl.cpp:218-220]().

### CLI Mode (--image)
The `llamafile` executable supports a `--image` flag for multimodal inference in non-interactive modes.
- **Multiple Images**: Multiple images can be passed as a comma-separated list to `--image` [tests/integration/tests/test_multimodal.py:50-53]().
- **Markers**: The prompt must contain `<__media__>` markers to indicate where images should be injected. A mismatch between marker count and image count triggers an error [tests/integration/tests/test_multimodal.py:60-70]().

### API Backend (Multimodal JSON)
The `ApiBackend` class handles the conversion of text containing data URIs into structured OpenAI-compatible JSON.

- **Content Building**: The `build_content()` function scans user input for `data:image/` prefixes [llamafile/chatbot_api.cpp:58-62]().
- **JSON Transformation**: It splits the message into an array of "parts", distinguishing between `type: "text"` and `type: "image_url"` [llamafile/chatbot_api.cpp:67-88]().
- **Streaming**: Images are sent as part of the initial message in a `Post` request to `/v1/chat/completions` [llamafile/chatbot_api.cpp:129-134]().

**Sources:** [llamafile/chatbot_api.cpp:58-102](), [llamafile/chatbot_main.cpp:60](), [llamafile/chatbot_repl.cpp:218-220](), [tests/integration/tests/test_multimodal.py:17-70]()

---

## Server-Side Ingestion

The server-side pipeline is responsible for extracting raw binary data from the encoded strings provided by the interfaces.

### Data URI Parsing
The `DataUri` class (defined in `datauri.cpp`) implements a state-machine parser based on RFC 2397 to extract raw binary data from the incoming string.

```mermaid
stateDiagram-v2
    [*] --> BEGIN
    BEGIN --> MIME_TYPE: kMimeToken[c]
    MIME_TYPE --> MIME_SLASH: '/'
    MIME_SLASH --> MIME_SUBTYPE: kMimeToken[c]
    MIME_SUBTYPE --> PARAMETER: ';'
    PARAMETER --> PAYLOAD: ','
    PAYLOAD --> [*]: Decode Base64/Percent
```

- **MIME Detection**: Identifies `image/jpeg`, `image/png`, and other standard formats [llamafile/datauri.cpp:186-192]().
- **Encoding Detection**: Specifically looks for the `;base64` parameter to determine the decoding strategy [llamafile/datauri.cpp:218-223]().
- **Decoding**: The parser handles both Base64 decoding and Percent-encoding (URL encoding) [llamafile/datauri.cpp:83-143]().

### Multimodal Context (MTMD)
The multimodal state is managed by the `mtmd_context` struct, which is initialized during the startup of the chatbot or server if a multimodal projection (`--mmproj`) is provided [llamafile/chatbot_main.cpp:55]().

1.  **Initialization**: The CLIP vision model is loaded into the `g_mtmd` context [llamafile/chatbot_main.cpp:220-230]().
2.  **Placeholder Tokens**: During tokenization, images are represented by a special `IMAGE_PLACEHOLDER_TOKEN` (rendered as `⁑`) which serves as a hook for the vision embeddings [llamafile/chatbot_main.cpp:83-87]().

**Sources:** [llamafile/datauri.cpp:153-245](), [llamafile/chatbot_main.cpp:55-87](), [llamafile/chatbot_main.cpp:220-230]()

---

## Inference Integration

The final stage involves passing the decoded image data to the vision encoder to generate embeddings that the LLM can process.

### Data Flow to CLIP
When a message containing an image is processed:
1.  **Extraction**: `extract_data_uris()` (defined in `extract_data_uris.cpp`) identifies all embedded images in the prompt string [llamafile/extract_data_uris.cpp:24]().
2.  **Encoding**: The binary data is passed to the CLIP encoder (contained within the `mtmd_context`) which performs image preprocessing and feature extraction.
3.  **Projection**: The vision encoder produces a sequence of embeddings (typically representing spatial patches of the image).
4.  **Decoding**: These embeddings are passed to `llama_decode()` as if they were a sequence of tokens, allowing the LLM to attend to the visual information via cross-attention or concatenation.

### Key Code Entities

| Entity | Role | File Reference |
|--------|------|----------------|
| `g_mtmd` | Global multimodal context (CLIP encoder/projector). | [llamafile/chatbot_main.cpp:55]() |
| `DataUri::parse` | RFC-compliant data URI parser for binary extraction. | [llamafile/datauri.cpp:153]() |
| `extract_data_uris` | Scans text for embedded image URIs. | [llamafile/extract_data_uris.cpp:24]() |
| `build_content` | Converts text URIs to JSON image parts for API calls. | [llamafile/chatbot_api.cpp:58]() |
| `IMAGE_PLACEHOLDER_TOKEN` | Token used to represent image position in text (⁑). | [llamafile/chatbot_main.cpp:84]() |
| `g_pending_file_content` | Buffer for `/upload` command content in REPL. | [llamafile/chatbot_main.cpp:60]() |

**Sources:** [llamafile/chatbot_main.cpp:50-87](), [llamafile/chatbot_api.cpp:58-102](), [llamafile/datauri.cpp:153-245](), [llamafile/extract_data_uris.cpp:24-30]()

---

# Page: Distribution System

# Distribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/version.h](llamafile/version.h)

</details>



## Purpose and Scope

The Distribution System enables llamafile's core value proposition: **distributing and running Large Language Models as single-file executables**. This system combines three key technologies:

1.  **Cosmopolitan Libc** to create Actually Portable Executables (APE) that run on Linux, macOS, Windows, and FreeBSD without modification [README.md:14-23]().
2.  **ZIP-based model embedding** to package GGUF model weights inside the executable with proper memory alignment [llamafile/llamafile.c:70-182]().
3.  **Multi-Architecture Fat Binaries** containing optimized code paths for both x86_64 and aarch64 in a single file [llamafile/version.h:21-29]().

The result is a truly portable LLM distribution: users download one file, make it executable, and run it—no installation, no dependencies, no platform-specific builds [README.md:44-66]().

For details on the specific mechanisms, see the child pages:
*   For details on cross-platform portability, see [Cosmopolitan Libc Integration](#7.1).
*   For details on GGUF embedding and memory mapping, see [Embedded Model Format](#7.2).
*   For details on fat binary creation, see [Multi-Architecture Support](#7.3).

**Sources:** [README.md:13-24](), [llamafile/version.h:21-29]()

---

## Actually Portable Executable (APE) Format

### Cosmopolitan Libc Integration

Llamafile uses [Cosmopolitan Libc](https://github.com/jart/cosmopolitan), a C library that enables the creation of **Actually Portable Executables (APE)**. An APE is a single binary file that executes natively on multiple operating systems and architectures without requiring recompilation or separate builds [README.md:17-22]().

The APE format works by structuring the executable to be valid in multiple formats simultaneously (PE, ELF, Mach-O). At runtime, a small bootstrap shim detects the host platform and jumps to the appropriate platform-specific code path. Llamafile leverages `cosmo_once` and `cosmo_dlopen` to manage platform-specific initialization and dynamic library loading [llamafile/cuda.c:146-153]().

```mermaid
graph TB
    APE["llamafile Binary<br/>(APE Format)"]
    
    APE --> DETECT["APE Bootstrap<br/>(Platform Detection)"]
    
    subgraph OS_PATHS["Platform Execution Paths"]
        DETECT --> LINUX["Linux<br/>(ELF)"]
        DETECT --> MACOS["macOS<br/>(Mach-O)"]
        DETECT --> WINDOWS["Windows<br/>(PE/EXE)"]
        DETECT --> BSD["FreeBSD<br/>(ELF)"]
    end
    
    LINUX --> COSMO["Cosmopolitan Libc<br/>Unified System Call Interface"]
    MACOS --> COSMO
    WINDOWS --> COSMO
    BSD --> COSMO
    
    COSMO --> APP["llamafile_main()<br/>Inference Engine"]
```
**Diagram: APE Bootstrap and Platform Detection**

For details, see [Cosmopolitan Libc Integration](#7.1).

**Sources:** [README.md:19-22](), [llamafile/llamafile.c:19-24](), [llamafile/cuda.c:36-40]()

---

## ZIP-based Model Embedding

### GGUF in ZIP Archives

Llamafile embeds GGUF model weights inside the executable using the PKZIP format [llamafile/llamafile.c:70-82](). This allows the weights to be memory-mapped directly from the archive without extraction, provided they are stored uncompressed and properly aligned [llamafile/llamafile.c:170-182](). The system searches for the PKZIP End of Central Directory (EOCD) record at the end of the file to locate embedded models [llamafile/llamafile.c:110-136]().

The structure of a llamafile with an embedded model:

```mermaid
graph TD
    subgraph FILE_STRUCTURE["llamafile Single-File Structure"]
        APE_CODE["APE Executable Code<br/>(x86_64 + aarch64)"]
        
        subgraph ZIP_CONTAINER["PKZIP Archive (Appended)"]
            ALIGN["Padding for Alignment<br/>(zipalign)"]
            LHDR["Local File Header<br/>(kZipLfileHdrMagic)"]
            GGUF["GGUF Model Weights<br/>(Uncompressed)"]
            
            CDIR["Central Directory<br/>(kZipCfileHdrMagic)"]
            EOCD["End of Central Directory<br/>(kZipCdirHdrMagic)"]
        end
    end
    
    EOCD -- "ZIP_CDIR_OFFSET" --> CDIR
    CDIR -- "ZIP_CFILE_OFFSET" --> LHDR
    LHDR -- "Immediate" --> GGUF
```
**Diagram: Llamafile Internal File Layout**

### Memory Alignment Requirements

GPU backends require model weights to be aligned on specific boundaries for efficient memory mapping [llamafile/llamafile.c:170-182](). The internal `struct llamafile` manages the file mapping and references to the embedded content [llamafile/llamafile.c:59-68]().

For details, see [Embedded Model Format](#7.2).

**Sources:** [llamafile/llamafile.c:59-182](), [llamafile/zip.h:1-100](), [llamafile/llamafile.h:48-61]()

---

## Multi-Architecture Fat Binaries

### Dual x86_64 and aarch64 Support

Llamafile executables are "fat binaries" containing machine code for both x86_64 and aarch64 architectures. The distribution system ensures that the correct optimized kernels are selected at runtime. For example, on macOS ARM64, the system detects Apple Silicon (`IsXnuSilicon()`) and prioritizes the Metal backend [llamafile/cuda.c:85-88]().

| Feature | x86_64 Path | aarch64 Path |
| :--- | :--- | :--- |
| **Detection** | `!IsXnuSilicon()` | `IsXnuSilicon()` |
| **Backends** | CUDA, ROCm, Vulkan | Metal, Vulkan |
| **Library Extension** | `llamafile_get_dso_extension()` | `llamafile_get_dso_extension()` |

### Build Pipeline for Fat Binaries

The build system facilitates multi-architecture support by embedding source files and headers that can be compiled on the fly if a pre-built binary is not available [llamafile/metal.c:54-91]().

```mermaid
graph LR
    SRC["source.cpp"]
    
    SRC --> CC_X86["cc (x86_64)"]
    SRC --> CC_ARM["cc (aarch64)"]
    
    CC_X86 --> OBJ_X86["o/x86_64/source.o"]
    CC_ARM --> OBJ_ARM["o/aarch64/source.o"]
    
    OBJ_X86 --> FAT_BIN["llamafile (Fat Binary)"]
    OBJ_ARM --> FAT_BIN
```
**Diagram: Fat Binary Concept**

For details, see [Multi-Architecture Support](#7.3).

**Sources:** [llamafile/cuda.c:85-117](), [llamafile/metal.c:54-91](), [llamafile/llamafile.h:101-117]()

---

## Dynamic GPU Backend Loading

Llamafile supports dynamic loading of GPU acceleration backends (CUDA, ROCm, and Metal) at runtime [llamafile/cuda.c:22-31](). These backends are often provided as shared libraries (`.so` or `.dll`) that can be bundled within the llamafile's ZIP store and loaded using `cosmo_dlopen()` [llamafile/cuda.c:26-31]().

*   **CUDA/ROCm Backend:** Uses a shared `GpuBackend` structure and `GpuBackendDesc` to identify whether NVIDIA or AMD hardware is present [llamafile/cuda.c:44-62]().
*   **Metal Backend:** On macOS, the system can extract Metal source files (such as `ggml-metal.metal`) from the internal ZIP and compile a self-contained dylib at runtime using `posix_spawn` and the system compiler [llamafile/metal.c:23-48]().
*   **DSO Resolution:** The function `llamafile_try_load_prebuilt_dso` handles searching for platform-appropriate binaries in `/zip/`, the application directory, or the user's home directory [llamafile/llamafile.h:94-96]().

**Sources:** [llamafile/cuda.c:44-82](), [llamafile/metal.c:20-48](), [llamafile/llamafile.h:85-96]()

---

# Page: Cosmopolitan Libc Integration

# Cosmopolitan Libc Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [build/config.mk](build/config.mk)
- [build/deps.mk](build/deps.mk)
- [build/rules.mk](build/rules.mk)
- [build/tags.mk](build/tags.mk)
- [docs/images/llamafile-640x640.png](docs/images/llamafile-640x640.png)
- [docs/images/mozilla-logo-bw-rgb.png](docs/images/mozilla-logo-bw-rgb.png)
- [docs/index.md](docs/index.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/security.md](docs/security.md)
- [docs/support.md](docs/support.md)

</details>



## Purpose and Scope

This document explains how llamafile integrates Cosmopolitan Libc to create Actually Portable Executables (APE) that run across multiple operating systems and CPU architectures without modification. It covers the APE format, the platform-specific execution flows, and how the build system utilizes the `cosmocc` toolchain to produce polyglot binaries.

For information about how GGUF models are embedded as ZIP archives within llamafiles, see [Embedded Model Format](7.2). For details on how both x86_64 and aarch64 binaries coexist, see [Multi-Architecture Support](7.3).

## Overview of Cosmopolitan Libc

Cosmopolitan Libc is a C standard library that enables the creation of binaries that run on Linux, macOS, Windows, FreeBSD, OpenBSD, and NetBSD from a single file [docs/index.md:19-22](). llamafile leverages this to collapse the complexity of LLM distribution into a single executable [docs/index.md:13-15]().

The integration uses the `cosmocc` toolchain (currently version 4.0.2) to compile C/C++ code into the APE format [build/config.mk:19-23]().

**Supported Platforms:**

| Operating System | Architectures | Minimum Version / Notes |
|------------------|---------------|-------------------------|
| Linux | x86_64, ARM64 | 2.6.18+ [docs/support.md:7-7]() |
| macOS (Darwin) | x86_64, ARM64 | 23.1.0+ (GPU on ARM64 only) [docs/support.md:8-8]() |
| Windows | x86_64 | Windows 10+ (AMD64 only) [docs/support.md:9-9]() |
| FreeBSD | x86_64, ARM64 | 13+ [docs/support.md:10-10]() |
| NetBSD | x86_64 | 9.2+ [docs/support.md:11-11]() |
| OpenBSD | x86_64 | 7.0 to 7.4 [docs/support.md:12-12]() |

**Sources:** [docs/index.md:13-22](), [build/config.mk:19-23](), [build/config.mk:75-76](), [docs/support.md:7-12]()

## APE Format Structure

llamafile uses the Actually Portable Executable (APE) format, which is a polyglot file interpreted differently by various operating systems.

### File Format Composition

```mermaid
graph TB
    subgraph "llamafile_APE_Structure"
        SHEBANG["Shell_Script_Header<br/>#!/bin/sh"]
        MZ["MZ_Prefix<br/>Windows_PE_Signature"]
        ELF_MACH["ELF/Mach-O_Headers<br/>UNIX_Metadata"]
        AMD64_CODE["x86_64_Binary_Code"]
        ARM64_CODE["aarch64_Binary_Code"]
        ZIP_DATA["ZIP_Archive_Footer<br/>Models_and_Assets"]
    end
    
    SHEBANG --> MZ
    MZ --> ELF_MACH
    ELF_MACH --> AMD64_CODE
    AMD64_CODE --> ARM64_CODE
    ARM64_CODE --> ZIP_DATA
    
    subgraph "OS_Interpretation"
        WIN["Windows_Kernel"]
        UNIX["UNIX_Shell/Kernel"]
    end
    
    MZ -.->|Recognizes_PE| WIN
    SHEBANG -.->|Executes_Script| UNIX
```

**Diagram: APE Polyglot File Structure**

The file begins with a shell script shebang, followed immediately by the `MZ` bytes required for Windows PE compatibility. This allows the same file to be run as a script on UNIX or as a native `.exe` on Windows [docs/index.md:60-63](). On UNIX systems, llamafile extracts a small loader program named `ape` to `$TMPDIR/.ape-1.10` which is used to map the model into memory [docs/support.md:14-17]().

**Sources:** [docs/index.md:59-67](), [build/config.mk:20-26](), [docs/support.md:14-17]()

## Build System Integration

The llamafile build system is centered around the `cosmocc` toolchain. It defines the compiler (`cosmocc`), archiver (`ar.ape`), and specialized tools like `zipobj` for embedding data [build/config.mk:19-26]().

### Toolchain Mapping

| Code Entity | File Path | Role |
|-------------|-----------|------|
| `TOOLCHAIN` | `$(COSMOCC)/bin/cosmo` | Base path for Cosmopolitan tools [build/config.mk:20-20]() |
| `CC` | `$(TOOLCHAIN)cc` | Cosmopolitan C Compiler [build/config.mk:22-22]() |
| `CXX` | `$(TOOLCHAIN)c++` | Cosmopolitan C++ Compiler [build/config.mk:23-23]() |
| `AR` | `$(COSMOCC)/bin/ar.ape` | APE-compatible static library creator [build/config.mk:24-24]() |
| `ZIPOBJ` | `$(COSMOCC)/bin/zipobj` | Compiles files into COFF/ELF objects for ZIP embedding [build/config.mk:25-25]() |

### Compilation Logic

The build system uses `TARGET_ARCH = -Xx86_64-mtune=znver4` to target modern x86_64 features while maintaining compatibility via Cosmopolitan's runtime dispatch [build/config.mk:33-33](). For multi-architecture support, the `AR` tool is used to create fat archives containing both x86_64 and aarch64 objects by creating a hidden `.aarch64` directory for ARM components [build/rules.mk:68-71]().

**Sources:** [build/config.mk:19-33](), [build/rules.mk:68-71]()

## Execution and GPU Backend Loading

Because Cosmopolitan binaries are statically linked for portability, they cannot be pre-linked against platform-specific GPU libraries like CUDA or ROCm. Instead, llamafile uses shell scripts to compile and load GPU support at runtime [Makefile:66-80]().

### GPU Runtime Flow

```mermaid
sequenceDiagram
    participant Binary as "llamafile_Binary"
    participant Script as "cuda.sh / rocm.sh"
    participant Compiler as "nvcc / hipcc"
    participant DSO as "Shared_Library (.so / .dll)"

    Binary->>Script: Execute_with_GGML_VERSION
    Note over Script: [Makefile:68-76]
    Script->>Compiler: Compile_GPU_Sources
    Compiler->>DSO: Generate_Shared_Object
    DSO-->>Binary: Dynamic_Load_at_runtime
```

**Diagram: Runtime GPU Backend Integration**

The build system passes `GGML_VERSION` and `GGML_COMMIT` from the main `config.mk` to these scripts to ensure the dynamically compiled GPU backend matches the core inference engine [Makefile:66-80](). On Linux, NVIDIA users need the CUDA SDK and ROCm users need the HIP SDK, detected via `nvcc` or `hipcc` on the `PATH` [docs/support.md:106-115]().

**Sources:** [Makefile:66-80](), [build/config.mk:8-12](), [docs/support.md:106-115]()

## Sandboxing with Cosmopolitan

Cosmopolitan Libc provides the `pledge()` and `unveil()` primitives used by llamafile for security [docs/security.md:3-5]().

| Function | OS Support | Description |
|----------|------------|-------------|
| `pledge()` | Linux (SECCOMP), OpenBSD | Restricts system calls. On by default [docs/security.md:6-8](). |
| `unveil()` | Linux (Landlock), OpenBSD | Restricts filesystem visibility. Opt-in via `--confine-reads` [docs/security.md:9-13](). |

### Sandbox Promise Sets
*   **Server Mode:** Uses `stdio anet rpath` on Linux. `anet` allows `accept()` but prevents `connect()`, blocking outbound exfiltration [docs/security.md:23-30]().
*   **CLI Mode:** Runs under `stdio rpath tty` [docs/security.md:41-41]().
*   **Chat Mode:** Runs under `stdio rpath wpath cpath tty` [docs/security.md:41-42]().

**Sources:** [docs/security.md:3-42]()

## binfmt_misc Registration

On Linux, APE files can be registered with the kernel to bypass shell script interpretation, allowing them to be treated as native binaries. The build system provides a target to automate this registration [build/rules.mk:113-115]().

```bash
# Registration string used by llamafile
:APE:M::MZqFpD::/usr/bin/ape:
```

This tells the Linux kernel to use the APE loader (typically installed at `/usr/bin/ape`) whenever it encounters a file starting with the APE magic bytes `MZqFpD` [build/rules.mk:114-115]().

**Sources:** [build/rules.mk:113-115]()

## Build Pipeline and Modes

The build system supports multiple "modes" (e.g., `make m=dbg`) which are exported to the environment to control output directories and compiler flags [build/config.mk:47-60]().

| Variable | Definition | Role |
|----------|------------|------|
| `CCFLAGS` | `-O2 -g -fexceptions ...` | Standard C flags for Cosmopolitan [build/config.mk:31-31]() |
| `CPPFLAGS_` | `-iquote. -mcosmo ...` | Essential Cosmopolitan preprocessor flags [build/config.mk:32-32]() |
| `LINK.o` | `$(CXX) $(CCFLAGS) ...` | The link command using the Cosmopolitan C++ driver [build/rules.mk:8-8]() |

**Sources:** [build/config.mk:31-60](), [build/rules.mk:8-10]()

---

# Page: Embedded Model Format

# Embedded Model Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/zip.c](llamafile/zip.c)
- [llamafile/zip.h](llamafile/zip.h)

</details>



## Purpose and Scope

This document describes how llamafile embeds GGUF model files within ZIP archives to create single-file executables that contain both the inference engine and the model weights. This system enables distribution of complete AI models as standalone executables while maintaining GPU-compatible memory alignment for efficient inference.

For information about the executable format itself, see [Cosmopolitan Libc Integration](#7.1). For multi-architecture binary creation, see [Multi-Architecture Support](#7.3).

## Overview

Llamafile uses the PKZIP archive format to embed GGUF model files directly into executables. The key technical requirement is that model weights must be stored **uncompressed** and **aligned** to specific byte boundaries to enable zero-copy memory mapping for GPU operations. The system provides:

- **zipalign utility**: Creates properly aligned ZIP archives.
- **llamafile_open_gguf API**: Transparently accesses models from files or embedded ZIP archives [llamafile/llamafile.h:49]().
- **Memory mapping**: Zero-copy access to embedded models via `mmap()` [llamafile/llamafile.c:214-233]().
- **ZIP64 support**: Handles models larger than 4GB [llamafile/zip.c:21-65]().

Sources: [llamafile/llamafile.h:42-60](), [llamafile/llamafile.c:264-305](), [llamafile/zip.c:21-65]()

## ZIP-Based Embedding Architecture

### Structural Layout Diagram

This diagram shows the relationship between the APE executable structure and the embedded ZIP components used to house the GGUF model.

```mermaid
graph TB
    subgraph "Standalone_Executable_[APE_Format]"
        APE["APE_Header<br/>(multi-arch_code)"]
        ZIP_MARKER["ZIP_Central_Directory<br/>kZipCfileHdrMagic"]
        EOCD["End_of_Central_Directory<br/>kZipCdirHdrMagic"]
    end
    
    subgraph "Embedded_Model_(Uncompressed)"
        ALIGN["Alignment_Padding<br/>(to_64KB_boundary)"]
        LFILE["Local_File_Header<br/>kZipLfileHdrMagic"]
        GGUF["GGUF_Model_Weights<br/>(mmap-able)"]
    end
    
    APE --> ALIGN
    ALIGN --> LFILE
    LFILE --> GGUF
    GGUF --> ZIP_MARKER
    ZIP_MARKER --> EOCD
    
    GPU["GPU_Memory"] -.->|"Direct_mmap()<br/>llamafile_open_zip"| GGUF
```

**ZIP Structure in Llamafile**

The executable combines an Actually Portable Executable with a ZIP archive. The GGUF model is stored as an uncompressed ZIP entry with precise alignment. The ZIP central directory at the end allows standard ZIP tools to extract the model, while `mmap()` enables direct GPU access to the embedded weights.

Sources: [llamafile/llamafile.c:61-244](), [llamafile/zip.h:69-100]()

## Alignment Requirements

### Memory Alignment for GPUs

| Platform | Minimum Alignment | Recommended | Reason |
|----------|------------------|-------------|---------|
| Apple Metal | 16KB (16384 bytes) | 64KB | `MTLBuffer` alignment requirement |
| CUDA/ROCm | 512 bytes | 64KB | Optimal coalesced memory access |
| CPU | System page size | 64KB | Universal page size compatibility |

The default alignment of **65536 bytes (64KB)** ensures compatibility with all GPU platforms and page-aligned access on all architectures (4KB, 16KB, 64KB pages).

### Alignment Logic in Code

```mermaid
graph LR
    subgraph "File_Layout"
        START["Executable_Code<br/>offset:_0"]
        PAD["Alignment_Padding<br/>filled_with_zeros"]
        HEADER["ZIP_Local_Header<br/>kZipLfileHdrMinSize"]
        WEIGHTS["GGUF_Weights<br/>offset_%_65536_==_0"]
    end
    
    START --> PAD
    PAD --> HEADER
    HEADER --> WEIGHTS
    
    MMAP["mmap()_in<br/>llamafile_open_zip"] -.-> WEIGHTS
```

**Alignment Calculation**

The 64KB alignment ensures that the `llamafile_open_zip` function can use `mmap()` effectively. When mapping, the offset must be a multiple of the system page size. By aligning to 64KB, llamafile guarantees compatibility across different hardware architectures and operating systems [llamafile/llamafile.c:208-212]().

Sources: [llamafile/llamafile.c:208-212](), [llamafile/zip.h:69-85]()

## The llamafile_open_gguf API

### Data Structures

The `struct llamafile` is the primary handle for interacting with embedded models.

```c
struct llamafile {
    FILE *fp;              // File pointer (if regular file) [llamafile/llamafile.c:60]
    size_t size;           // Total file size [llamafile/llamafile.c:61]
    char *content;         // Pointer to content (if mmap'd) [llamafile/llamafile.c:62]
    size_t position;       // Current position (for ZIP) [llamafile/llamafile.c:63]
    void *mapping;         // mmap() result [llamafile/llamafile.c:64]
    size_t mapsize;        // Size of mapping [llamafile/llamafile.c:65]
    char fname[PATH_MAX];  // Full path [llamafile/llamafile.c:66]
    atomic_int refs;       // Reference count [llamafile/llamafile.c:67]
};
```

Sources: [llamafile/llamafile.h:48-61](), [llamafile/llamafile.c:59-68]()

### File Opening Logic

The function `llamafile_open_gguf` handles the resolution of model paths, supporting both external files and embedded ZIP entries.

```mermaid
flowchart TD
    START[["llamafile_open_gguf(fname, mode)"]]
    
    CHECK_AT{"Contains_'@'<br/>character?"}
    SPLIT["Split_on_'@':<br/>archive@entry"]
    OPEN_ZIP_EXPLICIT["llamafile_open_zip(archive, entry)"]
    
    OPEN_FILE["llamafile_open_file(fname, mode)"]
    SUCCESS{"Success?"}
    
    CHECK_MAGIC["Read_first_8_bytes"]
    IS_GGUF{"Magic_==<br/>'GGUF'_or_'ggml'?"}
    RETURN_FILE["Return_file_handle"]
    
    CLOSE_FILE["Close_file"]
    OPEN_ZIP_AUTO["llamafile_open_zip(fname, NULL)"]
    
    CHECK_ENOENT{"errno_==<br/>ENOENT?"}
    GET_EXE["GetProgramExecutableName()"]
    OPEN_ZIP_EMBEDDED["llamafile_open_zip(exe, fname)"]
    
    RETURN_NULL["Return_NULL"]
    RETURN_RESULT["Return_result"]
    
    START --> CHECK_AT
    CHECK_AT -->|Yes| SPLIT
    SPLIT --> OPEN_ZIP_EXPLICIT
    OPEN_ZIP_EXPLICIT --> RETURN_RESULT
    
    CHECK_AT -->|No| OPEN_FILE
    OPEN_FILE --> SUCCESS
    SUCCESS -->|No| CHECK_ENOENT
    CHECK_ENOENT -->|Yes| GET_EXE
    GET_EXE --> OPEN_ZIP_EMBEDDED
    OPEN_ZIP_EMBEDDED --> RETURN_RESULT
    CHECK_ENOENT -->|No| RETURN_NULL
    
    SUCCESS -->|Yes| CHECK_MAGIC
    CHECK_MAGIC --> IS_GGUF
    IS_GGUF -->|Yes| RETURN_FILE
    IS_GGUF -->|No| CLOSE_FILE
    CLOSE_FILE --> OPEN_ZIP_AUTO
    OPEN_ZIP_AUTO --> RETURN_RESULT
```

Sources: [llamafile/llamafile.c:264-305]()

### ZIP Archive Access and Memory Mapping

The `llamafile_open_zip()` function locates and memory-maps GGUF files within ZIP archives using the following process:

1.  **Locate EOCD**: Searches backwards for the end-of-central-directory record [llamafile/llamafile.c:111-133]().
2.  **Read Central Directory**: Loads the ZIP file index into memory [llamafile/llamafile.c:143-154]().
3.  **Find GGUF Entry**: Iterates through entries to find a match for the requested filename or the first `.gguf` file [llamafile/llamafile.c:162-182]().
4.  **Calculate Content Offset**: Determines the exact byte offset where uncompressed weights begin [llamafile/llamafile.c:195-206]().
5.  **Memory Map**: Uses `mmap()` to map the content, handling page-alignment skew [llamafile/llamafile.c:214-233]().

**Memory Mapping Strategy Diagram:**

```mermaid
graph TB
    subgraph "Physical_File_[llamafile/llamafile.c]"
        FILE_START["File_Start<br/>offset:_0"]
        PAGE_BOUNDARY["Page_Boundary<br/>offset:_mapoff"]
        CONTENT_START["Content_Start<br/>offset:_offset"]
        CONTENT_END["Content_End<br/>offset_+_size"]
    end
    
    subgraph "Memory_Mapping_[struct_llamafile]"
        MAP_START["file->mapping<br/>(mmap_base)"]
        SKEW["Skew_bytes<br/>(offset_-_mapoff)"]
        CONTENT_PTR["file->content<br/>(data_pointer)"]
        MAP_END["End_of_mapping"]
    end
    
    PAGE_BOUNDARY -.->|"mmap()_offset"| MAP_START
    CONTENT_START -.->|"skew_adjustment"| CONTENT_PTR
    
    MAP_START --> SKEW
    SKEW --> CONTENT_PTR
    CONTENT_PTR --> MAP_END
```

Sources: [llamafile/llamafile.c:61-244](), [llamafile/zip.h:173-202]()

## ZIP Format Details

### Central Directory and ZIP64

Llamafile supports large models (>4GB) via ZIP64 extensions.

*   **ZIP64 EOCD Locator**: Found by searching for `kZipCdir64LocatorMagic` (0x07064b50) [llamafile/llamafile.c:116]().
*   **ZIP64 Extra Field**: Used to store 64-bit sizes and offsets when the 32-bit fields in the standard header are set to `0xFFFFFFFFu` [llamafile/zip.c:21-65]().

### Local File Header

Each entry is preceded by a `LocalFileHeader` [llamafile/zip.h:99-110](). The `llamafile_open_zip` function reads this header to find the start of the actual file data [llamafile/llamafile.c:195-204]().

Sources: [llamafile/zip.h:69-210](), [llamafile/zip.c:21-65](), [llamafile/llamafile.c:111-133]()

## Technical Constraints

### Compression Requirement

Model files **must** be stored uncompressed (`kZipCompressionNone` [llamafile/zip.h:66]()). Compressed data cannot be memory-mapped for zero-copy GPU access. The system explicitly checks the compression method and will fail if the model is deflated [llamafile/llamafile.c:187-193]().

### Alignment Constraints

If the model content in a ZIP archive is not aligned to at least a 16KB boundary, `llamafile_open_zip` will issue a warning regarding potential GPU performance issues [llamafile/llamafile.c:208-212](). This is because certain GPU backends like Apple Metal require specific alignment for `MTLBuffer` creation.

Sources: [llamafile/llamafile.c:187-212](), [llamafile/zip.h:66-67]()

---

# Page: Multi-Architecture Support

# Multi-Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [build/config.mk](build/config.mk)
- [build/deps.mk](build/deps.mk)
- [build/rules.mk](build/rules.mk)
- [build/tags.mk](build/tags.mk)
- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)

</details>



## Purpose and Scope

This document describes how llamafile achieves **multi-architecture support** through "fat binary" compilation, enabling a single executable to run optimally on both x86_64 and aarch64 systems without recompilation. The system leverages **Cosmopolitan Libc** to create Actually Portable Executables (APE) that contain native code for multiple CPU architectures and instruction set extensions, with runtime detection and dispatch to the optimal code path.

For information about the Cosmopolitan Libc integration that enables this capability, see [Cosmopolitan Libc Integration](7.1). For CPU-specific SIMD optimizations and runtime dispatch, see [CPU Backend](4.2).

---

## Fat Binary Architecture

llamafile executables are **fat binaries** containing compiled code for multiple architectures in a single file. This is achieved through the Cosmopolitan Libc toolchain, which creates Actually Portable Executables (APE) that can run on Linux, macOS, Windows, and FreeBSD on both x86_64 and aarch64 platforms.

### Binary Structure

```mermaid
graph TB
    subgraph "Single Executable File (APE)"
        [APE_HEADER] --> [X86_TEXT]
        [APE_HEADER] --> [ARM_TEXT]
        
        subgraph "x86_64 Code Section"
            [X86_TEXT] -- "Instructions" --> [X86_DATA]
            [X86_TEXT] -- "SIMD" --> [X86_KERNELS]
        end
        
        subgraph "aarch64 Code Section"
            [ARM_TEXT] -- "Instructions" --> [ARM_DATA]
            [ARM_TEXT] -- "SIMD" --> [ARM_KERNELS]
        end
        
        subgraph "Shared Resources"
            [ASSETS] -- "Embedded GGUF" --> [MODEL]
        end
        
        [X86_DATA] --> [ASSETS]
        [ARM_DATA] --> [ASSETS]
    end

    style [APE_HEADER] stroke-dasharray: 5 5
    style [MODEL] stroke-dasharray: 5 5
```

**Sources:** [build/config.mk:19-33](), [build/rules.mk:68-71](), [llamafile/BUILD.mk:135-143]()

### Runtime Architecture Selection

At startup, the executable detects the host CPU architecture and jumps to the appropriate code section. Once within the architecture-specific path, llamafile performs fine-grained feature detection (e.g., AVX512 or ARM DotProd) to select the fastest math kernels via the `GemmFuncs` dispatcher [llamafile/sgemm.cpp:47-139]().

```mermaid
graph LR
    [START] --> [DETECT_CPU]
    
    [DETECT_CPU] --> [X86_64_BRANCH]
    [DETECT_CPU] --> [AARCH64_BRANCH]
    
    [X86_64_BRANCH] --> [X86_ENTRY]
    [AARCH64_BRANCH] --> [ARM_ENTRY]
    
    [X86_ENTRY] --> [X86_DISPATCH]
    [ARM_ENTRY] --> [ARM_DISPATCH]
    
    subgraph "GemmFuncs Dispatcher"
        [X86_DISPATCH] -- "X86_HAVE" --> [ZEN4_KERNEL]
        [ARM_DISPATCH] -- "getauxval" --> [ARM82_KERNEL]
    end
    
    [ZEN4_KERNEL] --> [server_main]
    [ARM82_KERNEL] --> [server_main]

    linkStyle 0,1,2,3,4,5,6,7,8,9 stroke-width:2px;
```

**Sources:** [llamafile/sgemm.cpp:54-139](), [build/config.mk:37-37](), [llamafile/BUILD.mk:55-58]()

---

## Build System Integration

### Dual Compilation Pipeline

The build system compiles every source file twice: once for x86_64 and once for aarch64. Object files and archives are organized in parallel directory structures [build/rules.mk:68-71]().

| Architecture | Object File Location | Static Library Location |
|--------------|---------------------|------------------------|
| x86_64 | `o/$(MODE)/*.o` | `o/$(MODE)/*.a` |
| aarch64 | `o/$(MODE)/.aarch64/*.o` | `o/$(MODE)/.aarch64/*.a` |

**Sources:** [build/rules.mk:68-71](), [build/rules.mk:104-107]()

### Compilation Rules

The `build/rules.mk` file defines pattern rules for dual compilation and archiving. The archiving rule specifically ensures that when a library is created, both the x86_64 and aarch64 versions are updated simultaneously by referencing the `.aarch64` subdirectory [build/rules.mk:68-71]().

```makefile
o/$(MODE)/%.a:
	@mkdir -p $(dir $@)/.aarch64
	$(AR) $(ARFLAGS) $@ $^
	$(AR) $(ARFLAGS) $(dir $@)/.aarch64/$(notdir $@) $(foreach x,$^,$(dir $(x)).aarch64/$(notdir $(x)))
```

**Sources:** [build/rules.mk:68-71]()

### Compiler Configuration

The `build/config.mk` file configures the Cosmopolitan toolchain (`cosmocc`) and architecture-specific flags.

| Variable | Value | Purpose |
|----------|-------|---------|
| `TOOLCHAIN` | `.cosmocc/4.0.2/bin/cosmo` | Cosmopolitan compiler driver [build/config.mk:20-20]() |
| `CC` | `$(TOOLCHAIN)cc` | C compiler [build/config.mk:22-22]() |
| `CXX` | `$(TOOLCHAIN)c++` | C++ compiler [build/config.mk:23-23]() |
| `TARGET_ARCH` | `-Xx86_64-mtune=znver4` | Default x86_64 tuning target [build/config.mk:33-33]() |
| `CPPFLAGS_` | `-mcosmo -DGGML_MULTIPLATFORM` | Multi-arch flags [build/config.mk:32-32]() |

**Sources:** [build/config.mk:19-33]()

---

## Architecture-Specific Kernel Dispatch

Performance-critical kernels for matrix multiplication (`sgemm`), Mixture-of-Experts (`mixmul`), and Flash Attention helpers are selected at runtime. The `GemmFuncs` struct in `llamafile/sgemm.cpp` acts as the central dispatcher [llamafile/sgemm.cpp:47-53]().

### CPU Feature Detection Logic

The dispatcher uses architecture-specific macros and system calls to identify CPU capabilities:

1.  **x86_64**: Uses `X86_HAVE()` macros (wrapping `cpuid.h`) to check for `AVX`, `FMA`, `AVX2`, `AVX512F`, `AVX512_VNNI`, and `AVX512_BF16` [llamafile/sgemm.cpp:64-87]().
2.  **aarch64**: Uses `getauxval(AT_HWCAP)` to check for `HWCAP_FPHP` (FP16), `HWCAP_ASIMDHP` (Advanced SIMD FP16), and `HWCAP_ASIMDDP` (Dot Product) [llamafile/sgemm.cpp:120-124]().

### Kernel Selection Table

| Target | Required Features | Selected Kernel Function |
|--------|-------------------|--------------------------|
| **AMD Zen4+** | AVX512F, VNNI, BF16 | `llamafile_sgemm_amd_zen4` |
| **Intel Skylake+**| AVX512F | `llamafile_sgemm_amd_avx512f` |
| **Intel Alderlake**| AVXVNNI | `llamafile_sgemm_amd_avxvnni` |
| **Modern ARM** | DotProd, FP16 (e.g. M1, Pi 5) | `llamafile_sgemm_arm82` |
| **Baseline ARM** | ASIMD (NEON) | `llamafile_sgemm_arm80` |

**Sources:** [llamafile/sgemm.cpp:64-133](), [llamafile/sgemm.h:39-57](), [llamafile/BUILD.mk:175-183]()

---

## IQK (Integer Quantized Kernels) Support

In addition to standard SGEMM, llamafile provides specialized kernels for k-quant and i-quant formats (Q4_K, Q8_K, etc.) which offer significant speedups. These also follow the multi-architecture dispatch pattern via `iqk_mixmul` [llamafile/sgemm.cpp:38-39]().

| Kernel Type | Target Architecture | Implementation Function |
|-------------|---------------------|--------------------------|
| **MoE Zen4** | x86_64 (Zen4) | `iqk_mul_mat_moe_zen4` |
| **MoE AVX2** | x86_64 (AVX2) | `iqk_mul_mat_moe` |
| **MoE ARM8.2** | aarch64 (DotProd) | `iqk_mul_mat_moe_arm82` |

**Sources:** [llamafile/sgemm.cpp:81-128](), [llamafile/sgemm.h:11-22]()

---

## Asset Embedding for Multiple Architectures

Static assets are embedded into the binary using the `zipobj` tool. Similar to code compilation, assets are processed twice to ensure they are correctly mapped into the data segments of both architectures within the fat binary [build/rules.mk:104-107]().

```makefile
o/$(MODE)/%.zip.o: % $(COSMOCC)
	@mkdir -p $(dir $@)/.aarch64
	$(ZIPOBJ) $(ZIPOBJ_FLAGS) -a x86_64 -o $@ $<
	$(ZIPOBJ) $(ZIPOBJ_FLAGS) -a aarch64 -o $(dir $@)/.aarch64/$(notdir $@) $<
```

**Sources:** [build/rules.mk:104-107]()

---

## GPU Backend Multi-Architecture Strategy

While CPU code is bundled into a single APE fat binary, GPU backends are built as shared libraries. The build system passes `GGML_VERSION` and `GGML_COMMIT` to scripts like `llamafile/cuda.sh` and `llamafile/rocm.sh` to ensure compatibility [Makefile:65-81]().

### CUDA Multi-Arch Support
The CUDA build targets multiple "Compute Capabilities" in a single library, allowing support for various NVIDIA GPU generations (Pascal through Hopper) [Makefile:66-72]().

### ROCm Multi-Arch Support
The ROCm build targets multiple `gfx` architectures simultaneously using `hipcc` [Makefile:74-76]().

**Sources:** [Makefile:65-81](), [build/config.mk:8-12]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/bestline.c](llamafile/bestline.c)
- [llamafile/bestline.h](llamafile/bestline.h)
- [llamafile/chatbot_api.cpp](llamafile/chatbot_api.cpp)
- [llamafile/chatbot_hint.cpp](llamafile/chatbot_hint.cpp)
- [llamafile/chatbot_hist.cpp](llamafile/chatbot_hist.cpp)
- [llamafile/chatbot_main.cpp](llamafile/chatbot_main.cpp)
- [llamafile/chatbot_repl.cpp](llamafile/chatbot_repl.cpp)

</details>



This page documents llamafile's Command Line Interface (CLI), which provides an interactive text generation session. The CLI is built on the **chatbot REPL** system and uses the **bestline** library for advanced line editing, history management, and UTF-8 support.

## Overview

The CLI mode allows users to chat with Large Language Models directly from the terminal. Since version 0.10.0, the CLI is part of a unified execution system that supports different backends (local inference or API-based). The interface provides a persistent history, multi-line input support, and a rich set of slash commands (e.g., `/help`, `/undo`, `/upload`). [llamafile/chatbot_hint.cpp:37-51]()

**Key components of the CLI:**
- **[Bestline Library](#8.1)**: A lightweight, readline-compatible library providing ANSI terminal control, UTF-8 editing, and a kill ring. [llamafile/bestline.c:8-14]()
- **[Chatbot REPL and Execution Modes](#8.2)**: The high-level logic managing conversation history, role-playing (user/assistant/system), and backend dispatching. [llamafile/chatbot_repl.cpp:154-207]()
- **[Syntax Highlighting](#8.3)**: Integrated TUI highlighting for code blocks and markdown using `HighlightMarkdown` and `ColorBleeder`. [llamafile/chatbot_repl.cpp:173-175]()

Sources: [llamafile/chatbot_repl.cpp:19-35](), [llamafile/bestline.c:5-15](), [llamafile/chatbot_hint.cpp:37-51]()

## Architecture

The CLI bridges user input from the terminal to the underlying inference engine through a layered architecture. It supports execution modes defined by `ProgramMode`, which dictates whether the REPL communicates with a local model or a remote server. [llamafile/chatbot_api.cpp:37-40]()

### CLI System Structure

```mermaid
graph TD
    subgraph "User Interface"
        TERM["Terminal (ANSI/UTF-8)"]
        BL["bestline library<br/>(bestline.c)"]
    end

    subgraph "REPL Logic (chatbot_repl.cpp)"
        REPL["repl() Loop"]
        CMD["Command Handler<br/>(on_hint, etc.)"]
        HIST["Message History<br/>(g_messages)"]
        SAMP["common_sampler<br/>(g_sampler)"]
    end

    subgraph "Backends (chatbot_backend.h)"
        BE["ChatBackend Interface"]
        DB["DirectBackend<br/>(chatbot_direct.cpp)"]
        AB["ApiBackend<br/>(chatbot_api.cpp)"]
    end

    TERM <--> BL
    BL <--> REPL
    REPL --> CMD
    REPL <--> HIST
    REPL <--> SAMP
    REPL --> BE
    BE --> DB
    BE --> AB
```

**CLI to Code Entity Association**: The `repl()` function in [llamafile/chatbot_repl.cpp:154]() serves as the main loop, calling `bestlineWithHistory()` [llamafile/bestline.h:27]() to capture input. The `ChatBackend` [llamafile/chatbot_backend.h:20]() (abstract base class) facilitates polymorphic dispatch to either `DirectBackend` (local llama.cpp context) or `ApiBackend` [llamafile/chatbot_api.cpp:37]() (OpenAI-compatible HTTP client).

Sources: [llamafile/chatbot_repl.cpp:152-207](), [llamafile/bestline.h:23-40](), [llamafile/chatbot_api.cpp:37-54]()

## Interactive Features

### Line Editing and History
The CLI uses `bestline` to provide a modern terminal experience. It supports standard GNU readline shortcuts (e.g., `CTRL-A` for start of line, `CTRL-R` for reverse history search) and handles complex UTF-8 characters including emojis and non-Latin scripts. [llamafile/bestline.c:52-95]()

- **Persistent History**: Managed via `bestlineHistoryLoad()` and `bestlineHistorySave()`. [llamafile/bestline.h:29-30]()
- **LLM Optimization**: `bestlineLlamaMode(true)` [llamafile/bestline.h:38]() is enabled to tune the editor for long-form LLM prompts, specifically handling indentation and multi-line submissions. [llamafile/chatbot_repl.cpp:195]()
- **Tab Completion**: The `on_completion` and `on_hint` callbacks provide interactive command discovery for slash commands like `/forget` or `/undo`. [llamafile/chatbot_hint.cpp:27-72]()

Sources: [llamafile/bestline.c:52-95](), [llamafile/chatbot_repl.cpp:189-200](), [llamafile/chatbot_hint.cpp:27-72]()

### Execution State Management
The CLI tracks the conversation state using several global vectors to support advanced features like undo and context forgetting.

| Entity | Type | Role |
| :--- | :--- | :--- |
| `g_messages` | `std::vector<common_chat_msg>` | High-level chat history for templates. [llamafile/chatbot_hist.cpp:35]() |
| `g_history` | `std::vector<int>` | Token-level history for local inference. [llamafile/chatbot_hist.cpp:38]() |
| `g_undo` | `std::vector<int>` | Stack of token positions for the `/undo` command. [llamafile/chatbot_hist.cpp:37]() |
| `g_role` | `enum Role` | Current speaker (User, Assistant, System). [llamafile/chatbot_hist.cpp:34]() |

Sources: [llamafile/chatbot_hist.cpp:33-51](), [llamafile/chatbot_hist.cpp:181-193]()

## Execution Flow

When a user submits a line in the REPL, the following sequence occurs:

```mermaid
sequenceDiagram
    participant U as User
    participant R as repl()
    participant B as ChatBackend
    participant T as apply_chat_template_with_thinking
    participant O as Output

    U->>R: Input text (ENTER)
    R->>T: Format messages with reasoning support
    T-->>R: Formatted Prompt
    R->>B: complete(messages, callback)
    loop Token Generation
        B->>R: Token callback
        R->>O: Stream tokens to stdout with Markdown highlighting
        O-->>U: Display text
    end
    R->>U: Display role-colored ">>> " prompt
```

**Reasoning Support**: The CLI implements `apply_chat_template_with_thinking` to honor `--reasoning` flags for models like Qwen3.5 or DeepSeek, enabling or disabling `<thought>` blocks. [llamafile/chatbot_repl.cpp:67-90]() It also uses `maintain_faint_styling` to ensure reasoning content remains visually distinct (dimmed) even when internal markdown highlighting resets terminal attributes. [llamafile/chatbot_repl.cpp:47-62]()

Sources: [llamafile/chatbot_repl.cpp:47-90](), [llamafile/chatbot_repl.cpp:193-207]()

## Platform Support

The CLI is designed to be highly portable, leveraging **Cosmopolitan Libc** to run across multiple operating systems with a single binary.

- **Platform Support**: Runs on Linux, macOS, Windows (CMD.EXE or MinTTY), and BSDs. [llamafile/bestline.c:49-50]()
- **Signal Handling**: Correctly handles `SIGINT` (CTRL-C) via `on_sigint` to interrupt current generation and return to the prompt without exiting the application. [llamafile/chatbot_repl.cpp:92-94]()
- **Multimodal Support**: Supports the `/upload` command to inject image data into the conversation history, which `ApiBackend` converts into OpenAI-compatible `image_url` parts. [llamafile/chatbot_api.cpp:58-102]()

Sources: [llamafile/bestline.c:49-50](), [llamafile/chatbot_repl.cpp:92-94](), [llamafile/chatbot_api.cpp:58-102]()

## Sub-Pages

For deeper technical details on the CLI components, see the following child pages:

- **[Bestline Library](#8.1)**: Details on the ANSI terminal control, UTF-8 editing logic, and the kill ring implementation. Covers `bestline.c` and `bestline.h`.
- **[Chatbot REPL and Execution Modes](#8.2)**: Details on the `ProgramMode` logic, the `ChatBackend` abstraction (`DirectBackend` vs `ApiBackend`), history management, and reasoning filters. Covers `chatbot_repl.cpp`, `chatbot_main.cpp`, `chatbot_hist.cpp`, and `chatbot_api.cpp`.
- **[Syntax Highlighting](#8.3)**: Details on the TUI highlighting subsystem and language-specific highlighters. Covers `llamafile/highlight/`.

---

# Page: Bestline Library

# Bestline Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/bestline.c](llamafile/bestline.c)
- [llamafile/bestline.h](llamafile/bestline.h)

</details>



The Bestline library provides an interactive line editor for command-line interfaces with GNU readline-style keyboard shortcuts, full UTF-8 support, ANSI terminal control, and a kill ring. It is a fork of `linenoise` that fixes bugs and adds missing features while maintaining a small binary footprint (~30KB). Llamafile uses Bestline for its interactive CLI prompt when running in interactive mode. [llamafile/bestline.c:1-15]()

## Overview

Bestline is a permissively-licensed terminal line editor that implements nearly all GNU readline editing shortcuts while supporting unlimited line lengths, UTF-8 editing, CTRL-R history search, terminal resizing, and parentheses-aware navigation. The library operates by placing the terminal in raw mode, reading and parsing ANSI escape sequences, and redrawing the edited line as the user types. [llamafile/bestline.c:10-50]()

**Key Features:**
- Full UTF-8 support including diacritics, Russian, Greek, Chinese, Japanese, Korean, and emoji. [llamafile/bestline.c:33-50]()
- Kill ring for cut/copy/paste operations (8-slot ring buffer). [llamafile/bestline.c:31-207]()
- CTRL-R incremental history search. [llamafile/bestline.c:34-65]()
- Completion callbacks with tab completion. [llamafile/bestline.h:11-20]()
- Hints system for inline suggestions. [llamafile/bestline.h:13-14]()
- Parentheses/bracket balancing and navigation. [llamafile/bestline.c:36]()
- Terminal flow control (CTRL-S/CTRL-Q) and resizing support. [llamafile/bestline.c:37-39]()
- Support for Windows (MinTTY, CMD.EXE on Win10+), Linux, macOS, FreeBSD. [llamafile/bestline.c:49]()

Sources: [llamafile/bestline.c:1-133](), [llamafile/bestline.h:1-55]()

## Architecture

The following diagram maps the high-level functional components to specific code entities within the library.

### System Mapping: API to Implementation
Title: "Bestline Functional Architecture"
```mermaid
graph TB
    subgraph "Public_API [llamafile/bestline.h]"
        bestline["bestline()"]
        bestlineWithHistory["bestlineWithHistory()"]
        bestlineRaw["bestlineRaw()"]
        bestlineHistoryAdd["bestlineHistoryAdd()"]
        bestlineHistoryLoad["bestlineHistoryLoad()"]
    end
    
    subgraph "Core_Editing_Loop [llamafile/bestline.c]"
        bestlineEdit["bestlineEdit()<br/>Main editing loop"]
        bestlineEditWithHistory["bestlineEditWithHistory()<br/>History-enabled editing"]
        bestlineRefreshLine["bestlineRefreshLine()<br/>Display refresh"]
    end
    
    subgraph "Input_Processing [llamafile/bestline.c]"
        bestlineReadCharacter["bestlineReadCharacter()<br/>ANSI sequence parser"]
        bestlineEditFeed["bestlineEditFeed()<br/>Keystroke dispatch"]
    end
    
    subgraph "State_Management [llamafile/bestline.c]"
        bestlineState["struct bestlineState<br/>Editing state"]
        history["char *history[]<br/>History buffer"]
        ring["struct bestlineRing<br/>Kill ring"]
    end
    
    subgraph "Character_Handling [llamafile/bestline.c]"
        GetUtf8["GetUtf8()<br/>UTF-8 decoder"]
        EncodeUtf8["EncodeUtf8()<br/>UTF-8 encoder"]
        bestlineCharacterWidth["bestlineCharacterWidth()<br/>Monospace width"]
        GetMonospaceWidth["GetMonospaceWidth()<br/>String width"]
    end
    
    subgraph "Terminal_Control [llamafile/bestline.c]"
        enableRawMode["enableRawMode()<br/>Set raw mode"]
        bestlineDisableRawMode["bestlineDisableRawMode()<br/>Restore cooked mode"]
        getCursorPosition["getCursorPosition()<br/>Query cursor"]
        getColumns["getColumns()<br/>Terminal size"]
    end
    
    subgraph "Callbacks [llamafile/bestline.h]"
        completionCallback["bestlineCompletionCallback<br/>Tab completion"]
        hintsCallback["bestlineHintsCallback<br/>Inline hints"]
        xlatCallback["bestlineXlatCallback<br/>Character translation"]
    end
    
    bestline --> bestlineEdit
    bestlineWithHistory --> bestlineEditWithHistory
    bestlineRaw --> bestlineEdit
    
    bestlineEditWithHistory --> bestlineEdit
    bestlineEdit --> bestlineReadCharacter
    bestlineEdit --> bestlineEditFeed
    bestlineEdit --> bestlineRefreshLine
    
    bestlineEditFeed --> bestlineState
    bestlineEditFeed --> ring
    bestlineEditFeed --> completionCallback
    bestlineEditFeed --> hintsCallback
    
    bestlineReadCharacter --> GetUtf8
    bestlineRefreshLine --> EncodeUtf8
    bestlineRefreshLine --> GetMonospaceWidth
    GetMonospaceWidth --> bestlineCharacterWidth
    
    bestlineEdit --> enableRawMode
    bestlineEdit --> bestlineDisableRawMode
    bestlineRefreshLine --> getCursorPosition
    bestlineRefreshLine --> getColumns
    
    bestlineHistoryAdd --> history
    bestlineHistoryLoad --> history
    bestlineEditWithHistory --> history
```

The library is organized into several functional layers. The public API provides entry points like `bestline()` and `bestlineWithHistory()`, which internally call the core editing loop `bestlineEdit()`. The editing loop manages a `bestlineState` structure containing the current buffer, cursor position, and display state. Input processing parses ANSI escape sequences through `bestlineReadCharacter()` and dispatches keystrokes via `bestlineEditFeed()`. Character handling functions decode UTF-8, calculate display widths for CJK characters and emoji, and encode output. [llamafile/bestline.c:134-260](), [llamafile/bestline.h:1-55]()

Sources: [llamafile/bestline.c:134-260](), [llamafile/bestline.h:1-55]()

## Core Data Structures

### bestlineState

The `bestlineState` structure tracks all state during line editing. [llamafile/bestline.c:212-230]()

| Field | Description |
|-------|-------------|
| `buf`, `len`, `buflen` | The edited line buffer, current byte length, and allocated capacity. |
| `pos` | Current cursor position (byte offset into `buf`). |
| `prompt` | The string displayed at the start of the line. |
| `hindex` | Current position in history (-1 for new line, ≥0 for history entries). |
| `mark` | Saved cursor position for region operations (set with CTRL-SPACE). |
| `yi`, `yj` | Boundaries of the last yank operation for yank-pop (ALT-Y). |
| `ws` | Terminal window size (rows and columns). |
| `full` | `struct abuf` used for building the terminal refresh sequence. |

Sources: [llamafile/bestline.c:212-230]()

### bestlineRing (Kill Ring)

The kill ring implements Emacs-style cut/copy/paste with rotation. It stores up to 8 killed text regions in a circular buffer. [llamafile/bestline.c:204-207]()

```c
struct bestlineRing {
    unsigned i;
    char *p[BESTLINE_MAX_RING];  /* 8 slots */
};
```

Operations like CTRL-K (kill line forward), CTRL-U (kill line backward), ALT-D (kill word forward), and CTRL-W (kill word backward) push text onto the ring. CTRL-Y yanks the most recent entry, and ALT-Y rotates through older entries. [llamafile/bestline.c:79-85]()

Sources: [llamafile/bestline.c:204-207]()

### abuf (Append Buffer)

The append buffer is used for building output strings efficiently without repeated reallocation. [llamafile/bestline.c:193-197]()

```c
struct abuf {
    char *b;
    unsigned len;
    unsigned cap;
};
```

It grows geometrically (by 50% each time) when capacity is exhausted. Primary use is in `bestlineRefreshLine()` to construct the full terminal update sequence before writing. [llamafile/bestline.c:193-197]()

Sources: [llamafile/bestline.c:193-197]()

## Terminal Control

Bestline places the terminal in raw mode during editing to intercept all keystrokes before the terminal driver processes them. [llamafile/bestline.c:2605-2673]()

Title: "Terminal Mode Lifecycle"
```mermaid
stateDiagram-v2
    [*] --> Cooked: "Application starts"
    Cooked --> Raw: "enableRawMode()"
    Raw --> Editing: "Enter bestlineEdit()"
    Editing --> Raw: "Continue editing"
    Raw --> Cooked: "bestlineDisableRawMode()"
    Cooked --> [*]: "Return to shell"
    
    Raw --> Suspended: "SIGTSTP (Ctrl-Z)"
    Suspended --> Raw: "SIGCONT (fg)"
    
    note right of Raw
        tcsetattr():
        - ECHO off
        - ICANON off
        - ISIG off
        - IXON off (no flow control)
        - IEXTEN off
        - ICRNL off
        - INPCK off
        - ISTRIP off
        - VMIN=1, VTIME=0
    end note
```

### Raw Mode Configuration

The configuration disables features like automatic echo and line buffering. [llamafile/bestline.c:2605-2673]()

| Flag | Effect |
|------|--------|
| `~ECHO` | Disable automatic echo (we draw ourselves) |
| `~ICANON` | Disable line buffering (read char-by-char) |
| `~ISIG` | Disable SIGINT/SIGQUIT signals (we handle CTRL-C) |
| `~IXON` | Disable CTRL-S/CTRL-Q flow control (use them as keys) |
| `~ICRNL` | Don't translate CR to NL |
| `IUTF8` | Enable UTF-8 mode on supported terminals |
| `VMIN=1, VTIME=0` | Read blocks with 1-char minimum |

Sources: [llamafile/bestline.c:2605-2673]()

### Signal Handling

Bestline installs ephemeral signal handlers for `SIGWINCH` (resize), `SIGCONT` (resume), and `SIGINT` (interrupt). These handlers are active only during the editing loop. [llamafile/bestline.c:258-268](), [llamafile/bestline.c:2675-2761]()

Sources: [llamafile/bestline.c:258-268](), [llamafile/bestline.c:2675-2761]()

## Input Processing

The `bestlineReadCharacter()` function implements a state machine that parses ASCII, UTF-8, and complex ANSI escape sequences. [llamafile/bestline.c:1606-1825]()

Title: "bestlineReadCharacter Sequence Parser"
```mermaid
stateDiagram-v2
    [*] --> kAscii: "Initial State"
    
    kAscii --> kAscii: "ASCII < 0x80"
    kAscii --> kUtf8: "Lead byte >= 0xC0"
    kAscii --> kEsc: "ESC (0x1B)"
    kAscii --> kDone: "Control char or printable"
    
    kUtf8 --> kUtf8: "Continuation byte 0x80-0xBF"
    kUtf8 --> kDone: "Complete character"
    
    kEsc --> kCsi1: "'[' (CSI)"
    kEsc --> kDone: "Other Fe/Fp/Fs"
    
    kCsi1 --> kCsi1: "Parameters '0'-'9', ';'"
    kCsi1 --> kDone: "Final '@'-'~'"
    
    kDone --> [*]: "Return character/sequence"
```

The keystroke dispatch in `bestlineEditFeed()` handles over 80 keyboard shortcuts, including cursor movement (CTRL-A/E), deletion (CTRL-H/D), and history navigation. [llamafile/bestline.c:4092]()

Sources: [llamafile/bestline.c:1606-1825](), [llamafile/bestline.c:4092]()

## UTF-8 and Unicode Support

### Character Width Calculation

The `bestlineCharacterWidth()` function implements the Unicode monospace width algorithm. It is essential for correct cursor positioning. [llamafile/bestline.c:284-531]()

- **0**: Control characters and combining marks.
- **1**: Most characters (ASCII, Latin, etc.).
- **2**: CJK ideographs, emoji, and fullwidth forms.

Sources: [llamafile/bestline.c:284-531]()

### Word Boundary and Case Conversion

`bestlineIsSeparator()` uses binary search over Unicode glyph tables to determine word boundaries for navigation (ALT-F/B). [llamafile/bestline.c:541-936]() Bestline also includes conversion tables for uppercase, lowercase, and capitalization across multiple scripts. [llamafile/bestline.c:938-1325]()

Sources: [llamafile/bestline.c:541-936](), [llamafile/bestline.c:938-1325]()

## API Reference

### Main Entry Points

| Function | Purpose |
|----------|---------|
| `bestline(prompt)` | Simple line editing. Returns allocated string. [llamafile/bestline.h:23]() |
| `bestlineWithHistory(prompt, path)` | Line editing with persistent history. [llamafile/bestline.h:27]() |
| `bestlineRaw(prompt, ifd, ofd)` | Line editing with custom file descriptors. [llamafile/bestline.h:25]() |

Sources: [llamafile/bestline.h:23-27]()

### Configuration and Callbacks

| Function | Purpose |
|----------|---------|
| `bestlineSetCompletionCallback(fn)` | Register tab-completion logic. [llamafile/bestline.h:17]() |
| `bestlineSetHintsCallback(fn)` | Register inline suggestion logic. [llamafile/bestline.h:18]() |
| `bestlineHistoryAdd(line)` | Manually add a line to the history buffer. [llamafile/bestline.h:28]() |
| `bestlineBalanceMode(enable)` | Toggle structural editing (slurp/barf). [llamafile/bestline.h:31]() |
| `bestlineMaskModeEnable()` | Enable password-style masking (asterisks). [llamafile/bestline.h:40]() |

Sources: [llamafile/bestline.h:17-40]()

### Utility Functions

| Function | Purpose |
|----------|---------|
| `bestlineCharacterWidth(c)` | Get display width of a Unicode codepoint. [llamafile/bestline.h:45]() |
| `bestlineReadCharacter(fd, p, n)` | Low-level ANSI/UTF-8 sequence parser. [llamafile/bestline.h:51]() |
| `bestlineFree(ptr)` | Free memory allocated by the library. [llamafile/bestline.h:35]() |

Sources: [llamafile/bestline.h:45-51]()

---

# Page: Chatbot REPL and Execution Modes

# Chatbot REPL and Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/chatbot.h](llamafile/chatbot.h)
- [llamafile/chatbot_api.cpp](llamafile/chatbot_api.cpp)
- [llamafile/chatbot_cli.cpp](llamafile/chatbot_cli.cpp)
- [llamafile/chatbot_comm.cpp](llamafile/chatbot_comm.cpp)
- [llamafile/chatbot_comp.cpp](llamafile/chatbot_comp.cpp)
- [llamafile/chatbot_eval.cpp](llamafile/chatbot_eval.cpp)
- [llamafile/chatbot_file.cpp](llamafile/chatbot_file.cpp)
- [llamafile/chatbot_help.cpp](llamafile/chatbot_help.cpp)
- [llamafile/chatbot_hint.cpp](llamafile/chatbot_hint.cpp)
- [llamafile/chatbot_hist.cpp](llamafile/chatbot_hist.cpp)
- [llamafile/chatbot_logo.cpp](llamafile/chatbot_logo.cpp)
- [llamafile/chatbot_main.cpp](llamafile/chatbot_main.cpp)
- [llamafile/chatbot_repl.cpp](llamafile/chatbot_repl.cpp)
- [tests/integration/tests/test_server.py](tests/integration/tests/test_server.py)

</details>



The llamafile chatbot REPL (Read-Eval-Print Loop) provides an interactive terminal interface for engaging with Large Language Models. Introduced in v0.10.0, the system supports multiple execution modes that determine whether the REPL interacts directly with a local model or acts as a client to a remote or embedded HTTP server.

## Program Execution Modes

llamafile operates in several primary modes, governed by command-line flags or the environment in which the executable is launched. While the high-level logic is orchestrated in `main`, specific main functions handle different entry points.

| Mode | Flag | Entry Point | Description |
| :--- | :--- | :--- | :--- |
| **SERVER** | `--server` | `llamafile_sandbox_server` | Starts the HTTP server and web UI. This is the default when no arguments are provided. |
| **CHAT** | `--chat` | `lf::chatbot::main` | Launches the interactive chatbot REPL in the terminal. |
| **CLI** | `--cli` | `lf::chatbot::cli_main` | Executes a single prompt and prints the completion to stdout before exiting. |
| **API/Combined**| (internal) | `lf::chatbot::api_main` | Acts as a client to a local or remote server URL. |

**Sources:** [llamafile/chatbot_main.cpp:109-156](), [llamafile/chatbot_cli.cpp:131-180](), [llamafile/chatbot.h:79-88]()

## ChatBackend Abstraction

The REPL is decoupled from the inference engine via the `ChatBackend` abstract class [llamafile/chatbot_backend.h:20-50](). This allows the same REPL logic to function regardless of whether the model is running in-process or behind an API.

### DirectBackend
Used in `--chat` mode. It interacts directly with the `llama_context` and `llama_model` loaded into the process memory [llamafile/chatbot_main.cpp:187-194](). It handles manual KV cache management, tokenization, and local sampling via `common_sampler` [llamafile/chatbot_main.cpp:53-57](). It is created via the `create_direct_backend()` factory [llamafile/chatbot.h:90]().

### ApiBackend
Used when the REPL acts as a client to a llamafile server (e.g., in "combined" mode). It translates user input into OpenAI-compatible JSON requests and sends them to the `/v1/chat/completions` endpoint using `httplib::Client` [llamafile/chatbot_api.cpp:104-133](). It supports SSE streaming and extracts usage statistics from the final chunk [llamafile/chatbot_api.cpp:168-177]().

### Logic Flow: REPL to Backend
The following diagram illustrates how the `repl()` function interacts with the backend abstraction to generate responses.

**Diagram: REPL Inference Flow**
```mermaid
graph TD
    subgraph "REPL Loop [chatbot_repl.cpp]"
        A["repl(ChatBackend& backend)"] --> B["bestlineWithHistory()"]
        B --> C{"Is Command?"}
        C -- "Yes" --> D["handle_command()"]
        C -- "No" --> E["eval_string()"]
    end

    subgraph "Backend Layer [chatbot_backend.h]"
        E --> F{"ChatBackend Type"}
        F -- "Direct" --> G["DirectBackend::complete()"]
        F -- "API" --> H["ApiBackend::complete()"]
    end

    subgraph "Execution Space"
        G --> I["llama_decode()"]
        H --> J["HTTP POST /v1/chat/completions"]
    end
```
**Sources:** [llamafile/chatbot_repl.cpp:154-220](), [llamafile/chatbot.h:77-78](), [llamafile/chatbot_api.cpp:104-133](), [llamafile/chatbot_eval.cpp:36-63]()

## Interactive Features and Commands

The REPL uses the `bestline` library to provide a rich terminal experience, including tab completion, persistent history, and syntax highlighting [llamafile/chatbot_repl.cpp:173-176]().

### Command System
Users can issue IRC-style commands starting with `/`. These are intercepted by `handle_command()` before being sent to the model.

| Command | Function | Description |
| :--- | :--- | :--- |
| `/clear` | `on_clear()` | Restarts the conversation and resets the KV cache [llamafile/chatbot_help.cpp:98-104](). |
| `/undo` | `on_undo()` | Erases the last exchange from history and rewinds the KV cache [llamafile/chatbot_hist.cpp:181-193](). |
| `/forget` | `on_forget()` | Erases the oldest message (after the system prompt) to free context [llamafile/chatbot_hist.cpp:195-215](). |
| `/upload` | `on_upload()` | Ingests a file (text or image) into the conversation context [llamafile/chatbot_help.cpp:130-139](). |
| `/manual` | `on_manual()` | Toggles manual role selection (User/Assistant/System) [llamafile/chatbot_hist.cpp:224-236](). |

**Sources:** [llamafile/chatbot_help.cpp:27-46](), [llamafile/chatbot_hist.cpp:40-90]()

## History and Context Management

llamafile manages a history stack that allows for "backtracking" conversations. This is implemented through several global vectors in the `lf::chatbot` namespace.

*   `g_messages`: A vector of `common_chat_msg` objects representing the high-level chat history [llamafile/chatbot_hist.cpp:35]().
*   `g_history`: A vector of raw `llama_token` IDs currently residing in the KV cache [llamafile/chatbot_hist.cpp:38]().
*   `g_undo`: A stack of token offsets used to restore the `g_history` and KV cache state [llamafile/chatbot_hist.cpp:37]().

### The Reasoning Filter and Styling
For models that output internal "reasoning" or "thinking" tokens (like DeepSeek-R1), llamafile implements filters to handle the display of these segments. In the REPL, reasoning content is styled with "faint" ANSI codes. The `maintain_faint_styling` function ensures that if markdown highlighting resets attributes, the faint styling is immediately reapplied [llamafile/chatbot_repl.cpp:47-62]().

The `apply_chat_template_with_thinking` helper ensures that templates supporting the `enable_thinking` parameter are correctly invoked for `DirectBackend` operations, honoring the `g_params->enable_reasoning` flag [llamafile/chatbot_repl.cpp:67-90]().

**Sources:** [llamafile/chatbot_repl.cpp:47-90](), [llamafile/chatbot_hist.cpp:33-39]()

## Implementation Details: Bestline Integration

The `bestline` library provides the low-level terminal handling for the REPL.

**Diagram: Terminal Input Handling**
```mermaid
graph LR
    subgraph "User Input Space"
        Input["Keyboard Input"]
    end

    subgraph "bestline Library [bestline.c]"
        L["bestlineWithHistory()"] --> E["Editing Shortcuts"]
        E --> H["History Search"]
    end

    subgraph "Chatbot REPL [chatbot_repl.cpp]"
        H --> CB["on_completion() callback"]
        H --> HI["on_hint() callback"]
    end

    CB --> Final["Final String returned to repl()"]
```
**Sources:** [llamafile/chatbot_repl.cpp:196-200](), [llamafile/chatbot_hint.cpp:74-78](), [llamafile/chatbot_comp.cpp:39-74]()

### Multimodal and CLI Logic
In `CLI` mode, the system bypasses the REPL loop and performs a single inference pass. It uses `cli_apply_chat_template_full` to prepare the prompt, including support for DeepSeek-style reasoning extraction via the `COMMON_REASONING_FORMAT_DEEPSEEK` parser [llamafile/chatbot_cli.cpp:67-96]().

In `ApiBackend`, images detected in text via `data:image/` URIs are converted into OpenAI-compatible `image_url` content parts before being sent to the server [llamafile/chatbot_api.cpp:58-102]().

**Sources:** [llamafile/chatbot_cli.cpp:131-165](), [llamafile/chatbot_api.cpp:58-102](), [llamafile/chatbot_eval.cpp:152-180]()

---

# Page: Syntax Highlighting

# Syntax Highlighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)

</details>



The syntax highlighting subsystem in llamafile provides real-time ANSI colorization for code blocks and terminal output within the Text User Interface (TUI). It supports over 40 programming languages and specialized formats, utilizing a combination of hand-written lexers, `gperf`-generated keyword dictionaries, and a dispatch interface that facilitates integration with the chatbot REPL.

The subsystem is primarily contained within the `llamafile/highlight/` directory, which houses the individual language highlighters and utility classes for managing terminal escape sequences.

### Architecture and Data Flow

The highlighting system operates as a stream processor. Text is fed into a `ColorBleeder` which manages the transition between different highlighting states (e.g., transitioning from Markdown text into a C++ code block). The `ColorBleeder` delegates the actual tokenization to specific `Highlight` subclasses.

#### Highlighting Dispatch Flow

The following diagram illustrates how the `chatbot_repl.cpp` utilizes the highlighting classes to render model output.

**TUI Highlighting Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REPL["chatbot_repl.cpp: repl()"]
        MB["chatbot_repl.cpp: maintain_faint_styling()"]
    end

    subgraph "Code Entity Space"
        CB["color_bleeder.cpp: ColorBleeder"]
        HM["highlight_markdown.cpp: HighlightMarkdown"]
        HT["highlight_txt.cpp: HighlightTxt"]
        H_CPP["highlight_cpp.cpp: HighlightCpp"]
        H_PY["highlight_python.cpp: HighlightPython"]
        H_DISPATCH["highlight.cpp: highlight()"]
    end

    REPL -->|Instantiates| CB
    REPL -->|Instantiates| HM
    REPL -->|Instantiates| HT
    
    CB -->|Wraps| HM
    CB -->|Wraps| HT
    
    HM -->|Detects Code Fence| H_DISPATCH
    H_DISPATCH -->|Look up by name| H_CPP
    H_DISPATCH -->|Look up by name| H_PY
    
    REPL -->|Raw String| MB
    MB -->|ANSI String| REPL
```
**Sources:** [llamafile/chatbot_repl.cpp:173-176](), [llamafile/highlight/highlight.cpp:24-80](), [llamafile/highlight/color_bleeder.cpp:18-25]()

### Core Components

#### 1. The Highlight Interface
All language-specific highlighters inherit from the `Highlight` abstract base class defined in `highlight.h`. This interface requires the implementation of a `feed` method, which processes a single character and returns the appropriate ANSI color code.

Key functions in the interface:
- `feed(char)`: Processes one byte of input and returns an ANSI escape sequence if the color should change.
- `flush()`: Returns the escape sequence required to reset the terminal state.

#### 2. ColorBleeder
The `ColorBleeder` class (defined in `llamafile/highlight/color_bleeder.cpp`) acts as a stateful wrapper. It ensures that ANSI codes are only emitted when a logical color change occurs, preventing redundant escape sequences in the terminal output. It also handles the "bleeding" of styles across line boundaries and resets.

#### 3. Language Highlighters
Each supported language has a dedicated implementation (e.g., `highlight_cpp.cpp`, `highlight_python.cpp`). These implementations typically use a state machine to track whether the lexer is inside a string, a comment, a keyword, or a preprocessor directive.

| Language | Implementation File | Key Mechanism |
| :--- | :--- | :--- |
| C++ | `highlight_cpp.cpp` | `gperf` keywords, state machine for templates/macros |
| Python | `highlight_python.cpp` | Triple-quote string detection, indentation awareness |
| Markdown | `highlight_markdown.cpp` | Code fence detection (` ``` `) and recursive dispatch |
| Shell | `highlight_shell.cpp` | Variable expansion and command substitution tracking |
| Assembly | `highlight_asm.cpp` | Mnemonic and register highlighting |

**Sources:** [llamafile/BUILD.mk:83-129](), [llamafile/chatbot_repl.cpp:173-176](), [llamafile/highlight/highlight_cpp.cpp:1-50](), [llamafile/highlight/highlight_python.cpp:1-50]()

### Implementation Details: Markdown and Dispatch

The `HighlightMarkdown` class is unique because it acts as a meta-highlighter. When it encounters a code fence (e.g., ` ```cpp `), it parses the language identifier and uses the `highlight()` dispatch function to instantiate the appropriate sub-highlighter.

**Language Dispatch Logic**
```mermaid
graph LR
    subgraph "highlight.cpp"
        H_FUNC["highlight(const char *name)"]
    end

    subgraph "Language Implementations"
        H_ADA["highlight_ada.cpp: HighlightAda"]
        H_ASM["highlight_asm.cpp: HighlightAsm"]
        H_C["highlight_c.cpp: HighlightC"]
        H_JAVA["highlight_java.cpp: HighlightJava"]
        H_JS["highlight_js.cpp: HighlightJs"]
        H_ZIG["highlight_zig.cpp: HighlightZig"]
    end

    H_FUNC -->| "ada" | H_ADA
    H_FUNC -->| "asm" | H_ASM
    H_FUNC -->| "c" | H_C
    H_FUNC -->| "java" | H_JAVA
    H_FUNC -->| "js" | H_JS
    H_FUNC -->| "zig" | H_ZIG
```
**Sources:** [llamafile/highlight/highlight.cpp:24-80](), [llamafile/highlight/highlight_markdown.cpp:1-50]()

### Integration with Chatbot REPL

In `chatbot_repl.cpp`, the system prompt and model responses are passed through the highlighting subsystem before being printed to `stdout`. 

- **Base Models:** Use `HighlightTxt` for simple styling [llamafile/chatbot_repl.cpp:175-176]().
- **Instruct/Chat Models:** Use `HighlightMarkdown` to render formatted responses and colorized code blocks [llamafile/chatbot_repl.cpp:175-176]().
- **Reasoning Content:** The function `maintain_faint_styling` is used to preserve the "dim" (faint) look of reasoning/thought blocks even when the internal markdown highlighting attempts to reset terminal attributes [llamafile/chatbot_repl.cpp:47-62]().

### Compilation and Build System

The highlighting sources are compiled into the main `llamafile` library. The `LLAMAFILE_HIGHLIGHT_SRCS` variable in the build system tracks the 40+ individual implementation files.

**Key Build Variables:**
- `LLAMAFILE_HIGHLIGHT_SRCS`: Lists all `highlight_*.cpp` files, including `highlight_ada.cpp`, `highlight_rust.cpp`, `highlight_zig.cpp`, etc. [llamafile/BUILD.mk:83-129]().
- `LLAMAFILE_SRCS_CPP`: Includes the highlight sources in the final binary by referencing `$(LLAMAFILE_HIGHLIGHT_SRCS)` [llamafile/BUILD.mk:167]().

**Sources:** [llamafile/BUILD.mk:83-129](), [llamafile/BUILD.mk:167](), [llamafile/chatbot_repl.cpp:47-62](), [llamafile/chatbot_repl.cpp:173-176]()

---

# Page: Derived Tools

# Derived Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffusionfile/BUILD.mk](diffusionfile/BUILD.mk)
- [tests/transcribefile_smoke.sh](tests/transcribefile_smoke.sh)
- [transcribe.cpp.patches/llamafile-files/BUILD.mk](transcribe.cpp.patches/llamafile-files/BUILD.mk)
- [transcribefile/BUILD.mk](transcribefile/BUILD.mk)
- [transcribefile/main.cpp](transcribefile/main.cpp)
- [whisperfile/BUILD.mk](whisperfile/BUILD.mk)
- [whisperfile/whisperfile.cpp](whisperfile/whisperfile.cpp)

</details>



The llamafile framework extends beyond text-based Large Language Models (LLMs). By leveraging the same core technologies—**Cosmopolitan Libc**, **GGML**, and the **Actually Portable Executable (APE)** format—the project provides a family of specialized tools for speech-to-text transcription and image generation.

These tools share the llamafile philosophy: they are distributed as single-file executables that run on multiple platforms (Linux, macOS, Windows, etc.) with high-performance CPU and GPU acceleration.

### Overview of the Tool Family

| Tool | Core Engine | Primary Function | Key Features |
| :--- | :--- | :--- | :--- |
| **whisperfile** | `whisper.cpp` | Speech-to-Text | HTTP Server, real-time streaming, CLI. |
| **transcribefile** | `transcribe.cpp` | Multi-model Transcription | Supports 16+ model families (Parakeet, Canary, etc.). |
| **diffusionfile** | `stable-diffusion.cpp` | Image Generation | CLI-based image generation with GPU support. |

The relationship between the shared llamafile infrastructure and these derived tools is illustrated below:

**System Component Relationship**
```mermaid
graph TD
    subgraph "Core_Infrastructure"
        [o/MODE/llamafile/llamafile.o]
        [o/MODE/llamafile/gpu.a]
        [o/MODE/llamafile/zip.o]
        [o/MODE/llamafile/check_cpu.o]
    end

    subgraph "Derived_Tools"
        [whisperfile]
        [transcribefile]
        [diffusionfile]
    end

    [whisperfile] --> [o/MODE/llamafile/llamafile.o]
    [whisperfile] --> [o/MODE/llamafile/gpu.a]
    
    [transcribefile] --> [o/MODE/llamafile/llamafile.o]
    [transcribefile] --> [o/MODE/llamafile/gpu.a]

    [diffusionfile] --> [o/MODE/llamafile/llamafile.o]
    [diffusionfile] --> [o/MODE/llamafile/gpu.a]

    [whisperfile] -.-> |"wraps"| [whisper_cli_main]
    [transcribefile] -.-> |"wraps"| [transcribe_cli_main]
    [diffusionfile] -.-> |"wraps"| [diffusion_cli_main]
```
Sources: [whisperfile/BUILD.mk:100-104](), [transcribefile/BUILD.mk:76-80](), [diffusionfile/BUILD.mk:76-80](), [transcribefile/main.cpp:27-27](), [whisperfile/whisperfile.cpp:27-27]()

---

### Whisperfile
`whisperfile` is a high-performance speech-to-text tool built on the `whisper.cpp` engine. It provides a suite of executables for different use cases, including a CLI for batch processing, an OpenAI-compatible HTTP server, and real-time microphone streaming.

*   **Key Entry Point**: `whisperfile/whisperfile.cpp` [whisperfile/whisperfile.cpp:29-48]()
*   **Integration**: It renames the upstream `main()` to `whisper_cli_main()` via `-DWHISPERFILE` and wraps it with llamafile features like `llamafile_check_cpu()` and `cosmo_args()` [whisperfile/whisperfile.cpp:25-42]().
*   **Executables**:
    *   `whisperfile`: Standard CLI transcription [whisperfile/BUILD.mk:115-125]().
    *   `whisper-server`: HTTP API server [whisperfile/BUILD.mk:161-171]().
    *   `stream`: Real-time microphone transcription [whisperfile/BUILD.mk:128-136]().
    *   `mic2txt`: Record-then-transcribe utility [whisperfile/BUILD.mk:139-147]().

For details, see [Whisperfile](#9.1).

---

### Transcribefile
`transcribefile` is a specialized transcription CLI built on `transcribe.cpp`. Unlike whisperfile, which focuses on the Whisper architecture, transcribefile supports a wide array of modern model families including Parakeet, Canary, Voxtral, and Moonshine.

*   **Key Entry Point**: `transcribefile/main.cpp` [transcribefile/main.cpp:114-158]()
*   **Model Support**: Supports 16+ families (e.g., `arch/parakeet`, `arch/canary`, `arch/cohere`) by linking against a comprehensive `transcribe.cpp.a` library [transcribe.cpp.patches/llamafile-files/BUILD.mk:140-165]().
*   **GPU Support**: Currently features a runtime-compiled Metal backend for macOS/Apple Silicon, managed by `llamafile_has_metal()` [transcribefile/main.cpp:89-112]().
*   **Packaging**: Uses `cosmo_args("/zip/.args", &argv)` to allow bundling GGUF models directly inside the executable using `zipalign` [transcribefile/main.cpp:132-134]().

For details, see [Transcribefile](#9.2).

---

### Diffusionfile
`diffusionfile` provides image generation capabilities by integrating `stable-diffusion.cpp`. It allows users to generate images from text prompts using various Stable Diffusion models.

*   **Key Entry Point**: `diffusionfile/diffusionfile.cpp` [diffusionfile/diffusionfile.cpp:28-43]()
*   **Integration**: Similar to the transcription tools, it renames the upstream entry point to `diffusion_cli_main()` [diffusionfile/BUILD.mk:93-97]().
*   **Math Compatibility**: Includes a specialized `sd_math_shim.o` to ensure compatibility between llamafile's environment and the requirements of `stable-diffusion.cpp` [diffusionfile/BUILD.mk:100]().

For details, see [Diffusionfile](#9.3).

---

### Shared Implementation Patterns

All derived tools follow a consistent architectural pattern to maintain portability and feature parity with the main `llamafile` project.

**Execution Flow for Derived Tools**
```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Main as "Tool main()"
    participant Cosmo as "cosmo_args()"
    participant Llama as "llamafile Core"
    participant Upstream as "Upstream Engine"

    OS->>Main: "Execute APE"
    Main->>Llama: "llamafile_check_cpu()"
    Llama-->>Main: "CPU Verified"
    Main->>Cosmo: "cosmo_args('/zip/.args')"
    Cosmo-->>Main: "Default Args Loaded"
    Main->>Llama: "load_gpu_backends() / llamafile_has_metal()"
    Llama->>Llama: "Runtime DSO Compilation"
    Main->>Upstream: "transcribe_cli_main / whisper_cli_main"
```
Sources: [transcribefile/main.cpp:114-158](), [whisperfile/whisperfile.cpp:29-48](), [transcribefile/main.cpp:89-112](), [transcribefile/main.cpp:134-134]()

#### Common Characteristics
1.  **Argument Injection**: They all use `cosmo_args()` to read a `.args` file from the embedded ZIP store, enabling "zero-config" executables where the model and parameters are pre-baked [transcribefile/main.cpp:134](), [whisperfile/whisperfile.cpp:41]().
2.  **GPU Runtime Loading**: They utilize the `gpu.a` library and `llamafile/llamafile.o` to handle dynamic loading of GPU backends (CUDA, Metal, ROCm) at runtime [whisperfile/BUILD.mk:100-104](), [transcribefile/BUILD.mk:76-80]().
3.  **Crash Reporting**: They invoke `ShowCrashReports()` to provide symbolized backtraces across different operating systems [transcribefile/main.cpp:116](), [whisperfile/whisperfile.cpp:32]().

---

# Page: Whisperfile

# Whisperfile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
- [whisper.cpp.patches/apply-patches.sh](whisper.cpp.patches/apply-patches.sh)
- [whisper.cpp.patches/llamafile-files/BUILD.mk](whisper.cpp.patches/llamafile-files/BUILD.mk)
- [whisperfile/whisper-server.cpp](whisperfile/whisper-server.cpp)
- [whisperfile/whisperfile.cpp](whisperfile/whisperfile.cpp)

</details>



`whisperfile` is a single-file speech-to-text tool built on the `whisper.cpp` engine and Cosmopolitan Libc. It provides a highly portable, high-performance implementation of OpenAI's Whisper model that runs on Linux, macOS, Windows, FreeBSD, OpenBSD, and NetBSD without modification. The tool supports both a Command Line Interface (CLI) for batch processing and a server mode for HTTP-based transcription services.

## Architecture and Integration

Whisperfile integrates the `whisper.cpp` project into the llamafile ecosystem by applying a series of patches and providing a Cosmopolitan-compatible build system. Unlike the main `llamafile` executable which uses a unified GGML backend, `whisperfile` currently utilizes the specific version of GGML bundled within the `whisper.cpp` submodule, as the APIs between the two have diverged [whisper.cpp.patches/llamafile-files/BUILD.mk:7-8]().

### Component Overview

| Component | File / Path | Description |
| :--- | :--- | :--- |
| **CLI Entrypoint** | `whisperfile/whisperfile.cpp` | Main entry for the command-line transcription tool. |
| **Server Entrypoint** | `whisperfile/whisper-server.cpp` | Main entry for the HTTP transcription server. |
| **Build System** | `whisper.cpp.patches/llamafile-files/BUILD.mk` | Make-based build configuration for Cosmopolitan. |
| **Patch Management** | `whisper.cpp.patches/apply-patches.sh` | Script to apply llamafile-specific fixes to the submodule. |
| **Upstream Logic** | `whisper.cpp/` | The core inference engine and example implementations. |

### Data Flow: Initialization to Inference

The following diagram illustrates how a `whisperfile` execution transitions from the Cosmopolitan entry point to the patched `whisper.cpp` core.

**Whisperfile Startup Sequence**

```mermaid
graph TD
    subgraph "Cosmopolitan Layer"
        [main] --> ["llamafile_check_cpu()"]
        ["llamafile_check_cpu()"] --> ["cosmo_args('/zip/.args', &argv)"]
    end

    subgraph "Whisperfile Wrapper"
        ["cosmo_args('/zip/.args', &argv)"] --> ["llamafile_has(argv, '--version')"]
        ["llamafile_has(argv, '--version')"] -- "Yes" --> ["puts(LLAMAFILE_VERSION_STRING)"]
        ["llamafile_has(argv, '--version')"] -- "No" --> DISPATCH["Dispatch to Engine"]
    end

    subgraph "whisper.cpp Engine"
        DISPATCH -- "whisperfile.cpp" --> ["whisper_cli_main(argc, argv)"]
        DISPATCH -- "whisper-server.cpp" --> ["whisper_server_main(argc, argv)"]
        ["whisper_cli_main(argc, argv)"] --> INF["whisper_full_parallel()"]
        ["whisper_server_main(argc, argv)"] --> HTTP["httplib server loop"]
    end

    style [main] stroke-width:2px
    style INF stroke-dasharray: 5 5
```

**Sources:** [whisperfile/whisperfile.cpp:29-47](), [whisperfile/whisper-server.cpp:27-40](), [whisper.cpp.patches/llamafile-files/BUILD.mk:109-127]()

## Implementation Details

### Entry Points and Wrappers

The `whisperfile` project provides two primary binary entry points that wrap the upstream `whisper.cpp` example code. These wrappers ensure that Cosmopolitan features (like APE loading and CPU detection) are initialized before the inference engine starts.

*   **`whisperfile.cpp`**: This file defines the `main` function for the CLI tool. It calls `llamafile_check_cpu()` to ensure the host hardware supports the required instructions and then invokes `whisper_cli_main()` [whisperfile/whisperfile.cpp:31-47](). The function `whisper_cli_main` is a renamed version of the upstream `main` in `whisper.cpp/examples/cli/cli.cpp`, achieved via the `-DWHISPERFILE` compiler flag [whisperfile/whisperfile.cpp:25-27]().
*   **`whisper-server.cpp`**: Similar to the CLI wrapper, this entry point initializes the environment and then calls `whisper_server_main()` [whisperfile/whisper-server.cpp:27-40](). It specifically handles the loading of default arguments from an embedded `.args` file located at `/zip/.args` within the APE executable [whisperfile/whisper-server.cpp:38-39]().

### Patch Management

The integration relies on a patch-based workflow to maintain compatibility with the upstream `whisper.cpp` repository while adding llamafile-specific features. The `apply-patches.sh` script performs the following:
1.  Copies llamafile-specific build files (like `BUILD.mk`) into the submodule [whisper.cpp.patches/apply-patches.sh:21-22]().
2.  Runs `renames.sh` to handle symbol conflicts [whisper.cpp.patches/apply-patches.sh:24]().
3.  Applies `.patch` files from the `patches/` directory to modify upstream source files [whisper.cpp.patches/apply-patches.sh:33-38]().

One notable patch includes `examples_miniaudio.h.patch`, which fixes Windows audio device detection for the Cosmopolitan runtime [whisper.cpp.patches/llamafile-files/BUILD.mk:95-96]().

### Build System and Compilation

The build process is managed by `whisper.cpp.patches/llamafile-files/BUILD.mk`. It defines the compilation pipeline for three distinct layers:

1.  **GGML Base**: Includes the core tensor library (`ggml.c`), allocator, and quantizers [whisper.cpp.patches/llamafile-files/BUILD.mk:45-56]().
2.  **GGML CPU Backend**: Contains architecture-specific optimizations for CPU inference, including AMX support for Intel processors [whisper.cpp.patches/llamafile-files/BUILD.mk:62-76]().
3.  **Whisper Core**: The high-level transcription logic defined in `whisper.cpp` [whisper.cpp.patches/llamafile-files/BUILD.mk:89-90]().

**Whisperfile Compilation Map**

```mermaid
graph LR
    subgraph "Source Groups"
        GGML_BASE["WHISPER_GGML_BASE_SRCS"]
        GGML_CPU["WHISPER_GGML_CPU_SRCS"]
        CORE["WHISPER_CORE_SRCS_CPP"]
        CLI_SRV["WHISPER_CLI_SRCS"]
    end

    subgraph "Build Artifacts"
        LIB_A["whisper.cpp.a"]
        BIN_CLI["whisperfile"]
        BIN_SRV["whisper-server"]
    end

    GGML_BASE --> LIB_A
    GGML_CPU --> LIB_A
    CORE --> LIB_A
    LIB_A --> BIN_CLI
    LIB_A --> BIN_SRV
    CLI_SRV -- "-DWHISPERFILE" --> BIN_CLI
    CLI_SRV -- "-DWHISPERFILE" --> BIN_SRV
```

| Source Group | Flags | Output |
| :--- | :--- | :--- |
| **GGML Base** | `-DGGML_USE_CPU`, `-frtti` | `whisper.cpp.a` |
| **GGML CPU** | `-DGGML_SCHED_MAX_COPIES=4` | `whisper.cpp.a` |
| **CLI/Server** | `-DWHISPERFILE` | `whisperfile`, `whisper-server` |

**Sources:** [whisper.cpp.patches/llamafile-files/BUILD.mk:36-40](), [whisper.cpp.patches/llamafile-files/BUILD.mk:149-169](), [whisper.cpp.patches/apply-patches.sh:1-44]()

## Distribution and Packaging

Whisperfile is distributed as an Actually Portable Executable (APE). To create a production-ready `whisperfile`, model weights (in GGUF format) and default configuration files are typically bundled into the binary using `zipalign`.

The standard release structure includes:
*   The `whisperfile` binary itself [RELEASE.md:52]().
*   An embedded `/zip/.args` file containing default flags like model paths or thread counts [whisperfile/whisperfile.cpp:41]().
*   Man pages for documentation (`whisperfile.1`) [RELEASE.md:57]().

**Sources:** [RELEASE.md:41-59](), [whisperfile/whisperfile.cpp:40-41]()

---

# Page: Transcribefile

# Transcribefile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [tests/transcribefile_smoke.sh](tests/transcribefile_smoke.sh)
- [tools/check_patches.sh](tools/check_patches.sh)
- [transcribe.cpp.patches/apply-patches.sh](transcribe.cpp.patches/apply-patches.sh)
- [transcribe.cpp.patches/llamafile-files/BUILD.mk](transcribe.cpp.patches/llamafile-files/BUILD.mk)
- [transcribe.cpp.patches/patches/examples_cli_main.cpp.patch](transcribe.cpp.patches/patches/examples_cli_main.cpp.patch)
- [transcribe.cpp.patches/renames.sh](transcribe.cpp.patches/renames.sh)
- [transcribefile/BUILD.mk](transcribefile/BUILD.mk)
- [transcribefile/README.md](transcribefile/README.md)
- [transcribefile/cosmo_compat.c](transcribefile/cosmo_compat.c)
- [transcribefile/main.cpp](transcribefile/main.cpp)

</details>



`transcribefile` is a high-performance, single-file speech-to-text CLI built on the `transcribe.cpp` engine. It extends the core transcription capabilities with the llamafile distribution framework, enabling multi-platform execution via Cosmopolitan Libc, GPU acceleration (starting with Apple Metal), and self-contained model bundling using ZIP-embedded GGUF files.

The tool supports over 16 model families, including:
*   **Parakeet** (TDT/RNN-T)
*   **Whisper** (OpenAI)
*   **Canary** (NVIDIA)
*   **Voxtral**
*   **Moonshine**

## Architecture and Integration

`transcribefile` is implemented as a wrapper around the `transcribe.cpp` submodule. It replaces the upstream standalone entry point with a custom main function that integrates llamafile-specific features like automatic argument loading and GPU runtime detection.

### Data Flow and Entry Point
The execution flow starts in `transcribefile/main.cpp`, which initializes the Cosmopolitan environment and merges command-line arguments with those found in the executable's internal ZIP store.

| Component | Responsibility |
| :--- | :--- |
| `main()` | Entry point; handles crash reports, versioning, and argument merging [transcribefile/main.cpp:114-158](). |
| `cosmo_args()` | Merges arguments from `/zip/.args` into the process `argv` [transcribefile/main.cpp:134-134](). |
| `load_gpu_backends()` | Probes for Metal support and registers backends with GGML [transcribefile/main.cpp:89-112](). |
| `transcribe_cli_main()` | The core logic from `transcribe.cpp/examples/cli/main.cpp` [transcribefile/main.cpp:27-27](). |

### System Architecture Diagram
The following diagram illustrates how `transcribefile` bridges the `llamafile` framework with the `transcribe.cpp` engine.

**Figure 1: Transcribefile Execution Architecture**
```mermaid
graph TD
    subgraph "ExecutionEntry"
        A["main() [transcribefile/main.cpp]"] --> B["ShowCrashReports()"]
        A --> C["cosmo_args('/zip/.args')"]
    end

    subgraph "ResourceLoading"
        C --> D["ZIP Store [/zip/model.gguf]"]
        C --> E["Argument Merging"]
    end

    subgraph "ComputeInitialization"
        E --> F["load_gpu_backends()"]
        F --> G["llamafile_has_metal()"]
        G --> H["ggml-metal.dylib [~/.transcribefile]"]
    end

    subgraph "CoreLogic"
        H --> I["transcribe_cli_main()"]
        I --> J["transcribe.cpp Engine"]
        J --> K["GGML Backend (CPU/Metal)"]
    end
```
Sources: [transcribefile/main.cpp:114-158](), [transcribefile/BUILD.mk:6-13](), [transcribefile/main.cpp:89-112]()

## GPU Acceleration and Metal Support

`transcribefile` utilizes the llamafile runtime loader to provide GPU acceleration. Currently, Metal support is prioritized for macOS on Apple Silicon.

### Metal Runtime Compilation
Unlike traditional binaries that link against a static GPU library, `transcribefile` bundles Metal shader sources. On the first run on a compatible Mac, it compiles these sources into `ggml-metal.dylib` and caches them under `~/.transcribefile` [transcribefile/main.cpp:68-70](). The cache is deliberately separated from the standard `~/.llamafile` directory to prevent divergence issues between `llama.cpp` and `transcribe.cpp` GGML trees [transcribefile/main.cpp:118-122]().

### Logging and Verbosity
To maintain a clean CLI experience, GPU loader diagnostics and backend initialization logs are suppressed by default. They can be enabled using the `--verbose` flag, which sets the `FLAG_verbose` global and configures the Metal log callback [transcribefile/main.cpp:107-110]().

Sources: [transcribefile/main.cpp:89-112](), [transcribefile/main.cpp:139-142](), [transcribefile/main.cpp:118-122]()

## Implementation Details

### Cosmopolitan Compatibility
Because `transcribefile` is built as an Actually Portable Executable (APE), it requires shims for certain C++ standard library functions that may not be present in the underlying libc or require specific ABI matching for LP64 (where `long` and `long long` are both 64-bit).

**Table 1: Compatibility Shims in `cosmo_compat.c`**
| Symbol | Implementation | Purpose |
| :--- | :--- | :--- |
| `llround` | `lround(x)` | Maps 64-bit round to available lround [transcribefile/cosmo_compat.c:15-15](). |
| `llroundf` | `lroundf(x)` | Maps float 64-bit round [transcribefile/cosmo_compat.c:16-16](). |
| `llroundl` | `lroundl(x)` | Maps long double 64-bit round [transcribefile/cosmo_compat.c:17-17](). |

Sources: [transcribefile/cosmo_compat.c:1-17]()

### Build System and Patches
The build process involves applying llamafile-specific patches to the `transcribe.cpp` submodule. This includes renaming the upstream `main` function to `transcribe_cli_main` so that the llamafile wrapper can take control of the entry point [transcribe.cpp.patches/patches/examples_cli_main.cpp.patch:8-13]().

The `BUILD.mk` for `transcribe.cpp` uses a "generic CPU" recipe (`-DGGML_CPU_GENERIC`), ensuring that a single binary can run on both x86_64 and aarch64 without needing architecture-specific CPU dispatching for the base build [transcribe.cpp.patches/llamafile-files/BUILD.mk:14-17]().

**Figure 2: Build and Patch Workflow**
```mermaid
graph LR
    subgraph "Submodule"
        S["transcribe.cpp"]
    end

    subgraph "LlamafilePatches"
        P1["apply-patches.sh"]
        P2["llamafile-files/BUILD.mk"]
        P3["examples_cli_main.cpp.patch"]
    end

    S --> P1
    P1 -->|Copies| P2
    P1 -->|Applies| P3
    P3 -->|"rename main() to transcribe_cli_main()"| S
    P2 -->|"Compile transcribe.cpp.a"| OUT["o/$(MODE)/transcribe.cpp/transcribe.cpp.a"]
```
Sources: [transcribe.cpp.patches/apply-patches.sh:1-49](), [transcribe.cpp.patches/patches/examples_cli_main.cpp.patch:1-29](), [transcribefile/BUILD.mk:86-93]()

## Testing and Verification

`transcribefile` includes a multi-layered smoke test suite to ensure CLI stability and transcription accuracy across different backends.

### Smoke Test Layers
1.  **Model-free Probes**: Validates `--help` and WAV file header parsing without requiring a heavy GGUF model [tests/transcribefile_smoke.sh:46-59]().
2.  **Parakeet End-to-End**: Performs a real transcription of `jfk.wav` using a Parakeet model, verifying that the output contains expected keywords like "country" [tests/transcribefile_smoke.sh:61-80]().
3.  **Metal Backend Verification**: On macOS/ARM64, it ensures the Metal backend is selectable and that its output matches the CPU backend's text exactly [tests/transcribefile_smoke.sh:82-120]().

Sources: [tests/transcribefile_smoke.sh:1-120]()

---

# Page: Diffusionfile

# Diffusionfile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffusionfile/BUILD.mk](diffusionfile/BUILD.mk)
- [diffusionfile/diffusionfile.cpp](diffusionfile/diffusionfile.cpp)
- [stable-diffusion.cpp.patches/apply-patches.sh](stable-diffusion.cpp.patches/apply-patches.sh)
- [stable-diffusion.cpp.patches/llamafile-files/BUILD.mk](stable-diffusion.cpp.patches/llamafile-files/BUILD.mk)
- [stable-diffusion.cpp.patches/sd_math_shim.cpp](stable-diffusion.cpp.patches/sd_math_shim.cpp)
- [transcribe.cpp.patches/patches/ggml_include_ggml-backend.h.patch](transcribe.cpp.patches/patches/ggml_include_ggml-backend.h.patch)
- [transcribe.cpp.patches/patches/ggml_include_ggml-cpu.h.patch](transcribe.cpp.patches/patches/ggml_include_ggml-cpu.h.patch)
- [transcribe.cpp.patches/patches/ggml_src_ggml-backend-impl.h.patch](transcribe.cpp.patches/patches/ggml_src_ggml-backend-impl.h.patch)
- [transcribe.cpp.patches/patches/ggml_src_ggml-backend-meta.cpp.patch](transcribe.cpp.patches/patches/ggml_src_ggml-backend-meta.cpp.patch)
- [transcribe.cpp.patches/patches/ggml_src_ggml-backend.cpp.patch](transcribe.cpp.patches/patches/ggml_src_ggml-backend.cpp.patch)
- [whisperfile/BUILD.mk](whisperfile/BUILD.mk)

</details>



Diffusionfile is a single-file image generation tool built on the `stable-diffusion.cpp` engine and integrated with the llamafile framework. It leverages Cosmopolitan Libc to provide a multi-platform, portable executable that supports GPU acceleration and GGUF-based image generation models.

## Architecture Overview

The `diffusionfile` tool is a composite build that merges the core logic of `stable-diffusion.cpp` with llamafile's runtime features, such as CPU feature detection, ZIP-embedded model loading, and multi-backend GPU support.

### Component Relationship
The following diagram illustrates how the `diffusionfile` entry point interacts with the patched upstream library and the llamafile support layer.

**Diagram: Diffusionfile Component Interaction**
```mermaid
graph TD
    subgraph "Entry_Layer"
        DF_MAIN["diffusionfile.cpp:main()"]
    end

    subgraph "llamafile_Runtime"
        L_CPU["llamafile_check_cpu()"]
        L_ZIP["cosmo_args('/zip/.args')"]
        L_GPU["o/$(MODE)/llamafile/gpu.a"]
    end

    subgraph "Stable_Diffusion_Engine"
        SD_CLI["diffusion_cli_main()"]
        SD_CORE["stable-diffusion.cpp.a"]
        SD_SHIM["sd_math_shim.o"]
    end

    DF_MAIN --> L_CPU
    DF_MAIN --> L_ZIP
    DF_MAIN --> SD_CLI
    SD_CLI --> SD_CORE
    SD_CORE --> SD_SHIM
    SD_CORE --> L_GPU
```
**Sources:** [diffusionfile/diffusionfile.cpp:28-43](), [diffusionfile/BUILD.mk:95-105]()

## Implementation Details

### The Entry Point
The main entry point for the tool is defined in `diffusionfile/diffusionfile.cpp`. Its primary responsibilities are:
1.  **Hardware Validation**: Calling `llamafile_check_cpu()` to ensure the host processor supports the required instruction sets [diffusionfile/diffusionfile.cpp:30]().
2.  **Portable Arguments**: Utilizing `cosmo_args` to extract default command-line arguments from a `.args` file embedded within the executable's ZIP segment [diffusionfile/diffusionfile.cpp:40]().
3.  **Engine Handoff**: Invoking `diffusion_cli_main()`, which is the renamed `main()` function from the `stable-diffusion.cpp` CLI example [diffusionfile/diffusionfile.cpp:42]().

### Math Compatibility Layer
Because `diffusionfile` is compiled with the Cosmopolitan toolchain (`cosmocc`), it requires a compatibility layer for certain C math functions that may be declared but not fully implemented in the target environment. The `sd_math_shim.cpp` file provides implementations for `llround`, `llroundf`, and `llroundl` by wrapping the standard `round` functions [stable-diffusion.cpp.patches/sd_math_shim.cpp:23-33]().

### Build Integration
The build process for `diffusionfile` is managed via `diffusionfile/BUILD.mk`. It links several disparate object groups into a single static executable:
*   **llamafile core**: `llamafile.o`, `gpu.a`, `zip.o`, and `check_cpu.o` for hardware abstraction and model loading [diffusionfile/BUILD.mk:76-80]().
*   **GGML**: The core tensor library shared with llamafile [diffusionfile/BUILD.mk:102]().
*   **stable-diffusion.cpp**: The core diffusion logic and its example CLI code [diffusionfile/BUILD.mk:97-98]().
*   **TinyBLAS**: CPU-optimized matrix multiplication kernels [diffusionfile/BUILD.mk:103]().

**Sources:** [diffusionfile/BUILD.mk:86-105](), [stable-diffusion.cpp.patches/sd_math_shim.cpp:18-33]()

## Patch Management and Submodules

To maintain compatibility with the llamafile ecosystem, the `stable-diffusion.cpp` submodule is modified using a patch-based workflow similar to other llamafile components.

| File/Component | Purpose |
| :--- | :--- |
| `apply-patches.sh` | Shell script that applies `.patch` files and copies the custom `BUILD.mk` to the submodule [stable-diffusion.cpp.patches/apply-patches.sh:19-30](). |
| `llamafile-files/BUILD.mk` | A specialized Makefile for the submodule that enables `cosmocc` compilation and RTTI [stable-diffusion.cpp.patches/llamafile-files/BUILD.mk:121-123](). |
| `-DDIFFUSIONFILE` | A compiler flag used when building the upstream `main.cpp` to rename its `main()` function to `diffusion_cli_main()`, allowing `diffusionfile.cpp` to act as the primary entry point [stable-diffusion.cpp.patches/llamafile-files/BUILD.mk:149-152](). |

### Cross-Module Memory Management
Patches applied to the underlying GGML layer (shared with `transcribefile`) introduce `free_struct` to the `ggml_backend_buffer_i` interface. This allows for safe memory management when buffers are allocated by dynamically loaded libraries (e.g., GPU DSOs) [transcribe.cpp.patches/patches/ggml_src_ggml-backend.cpp.patch:4-17]().

**Sources:** [stable-diffusion.cpp.patches/apply-patches.sh:1-36](), [stable-diffusion.cpp.patches/llamafile-files/BUILD.mk:146-152](), [transcribe.cpp.patches/patches/ggml_src_ggml-backend.cpp.patch:4-17]()

## Data Flow

The following diagram maps the flow of execution from the shell command through the llamafile initialization to the generation of an image.

**Diagram: Diffusionfile Execution Flow**
```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant DF as "diffusionfile.cpp"
    participant LFILE as "llamafile_check_cpu()"
    participant ZIP as "cosmo_args()"
    participant SD as "diffusion_cli_main()"
    participant GGML as "GGML/GPU Backend"

    OS->>DF: execute(argc, argv)
    DF->>LFILE: validate hardware
    DF->>ZIP: parse "/zip/.args"
    DF->>SD: transfer control
    SD->>GGML: load model weights (GGUF)
    SD->>GGML: compute diffusion UNet/VAE
    GGML-->>SD: return image tensor
    SD->>OS: write output (PNG/JPG)
```
**Sources:** [diffusionfile/diffusionfile.cpp:28-43](), [stable-diffusion.cpp.patches/llamafile-files/BUILD.mk:51-75]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [build/config.mk](build/config.mk)
- [build/deps.mk](build/deps.mk)
- [build/rules.mk](build/rules.mk)
- [build/tags.mk](build/tags.mk)
- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)

</details>



The Build System orchestrates the compilation of llamafile from source code into cross-platform executables. It manages multi-architecture compilation, architecture-specific optimizations, asset embedding, and the creation of "Actually Portable Executables" (APE) that run natively on Linux, macOS, Windows, and BSD systems across both x86_64 and AARCH64 architectures without modification.

For information about the distribution format produced by the build system, see [Distribution System](#7). For details on how the runtime selects optimal code paths, see [CPU Backend](#4.2) and [Architecture-Specific Builds](#10.3).

## Build Configuration

The build system is configured through `build/config.mk`, which defines essential variables and environment settings for the compilation process.

### Toolchain Variables

The build system uses the Cosmopolitan Libc toolchain, referenced through several key variables [build/config.mk:18-27]():

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `PREFIX` | `/usr/local` | Installation directory for binaries and man pages |
| `COSMOCC` | `.cosmocc/4.0.2` | Directory containing the Cosmopolitan compiler toolchain |
| `TOOLCHAIN` | `$(COSMOCC)/bin/cosmo` | Path prefix for compiler executables |
| `CC` | `$(TOOLCHAIN)cc` | C compiler |
| `CXX` | `$(TOOLCHAIN)c++` | C++ compiler |
| `AR` | `$(COSMOCC)/bin/ar.ape` | Static library archiver |
| `ZIPOBJ` | `$(COSMOCC)/bin/zipobj` | Tool for embedding assets as ZIP objects |

The Cosmopolitan toolchain is automatically downloaded if not present [build/config.mk:75-76]():

```makefile
.cosmocc/4.0.2:
	build/download-cosmocc.sh $@ 4.0.2 85b8c37a406d862e656ad4ec14be9f6ce474c1b436b9615e91a55208aced3f44
```

### Compiler Flags

Default compilation flags are defined in [build/config.mk:29-34]():

- `ARFLAGS = rcsD` - Archive flags for creating static libraries.
- `CXXFLAGS = -frtti -std=gnu++23` - C++ standard with RTTI enabled.
- `CCFLAGS = -O2 -g -fexceptions -ffunction-sections -fdata-sections -mclang` - Common C/C++ flags with optimization and section separation.
- `CPPFLAGS_ = -iquote. -mcosmo -DGGML_MULTIPLATFORM -Wno-attributes -DLLAMAFILE_DEBUG` - Preprocessor flags including Cosmopolitan mode and platform defines.
- `TARGET_ARCH = -Xx86_64-mtune=znver4` - Default target architecture (AMD Zen 4).

### Build Modes and Environment

The build system supports different build modes through the `MODE` variable [build/config.mk:47-52](). All build artifacts are placed in `o/$(MODE)/` directories. Deterministic builds are enforced by setting `SOURCE_DATE_EPOCH = 0` [build/config.mk:56]().

For details, see [Build Configuration](#10.1).

**Sources:** [build/config.mk:1-76]()

## Makefile Structure

The main `Makefile` orchestrates the build by including specialized build files for different components [Makefile:12-26]().

### Component Inclusion Map

```mermaid
graph TB
    Main["Makefile"]
    Config["build/config.mk"]
    Rules["build/rules.mk"]
    
    ThirdParty["third_party/BUILD.mk"]
    Llamafile["llamafile/BUILD.mk"]
    LlamaCpp["llama.cpp/BUILD.mk"]
    WhisperCpp["whisper.cpp/BUILD.mk"]
    Whisperfile["whisperfile/BUILD.mk"]
    Transcribefile["transcribefile/BUILD.mk"]
    Diffusionfile["diffusionfile/BUILD.mk"]
    Tests["tests/BUILD.mk"]
    
    Main --> Config
    Main --> Rules
    
    Main --> ThirdParty
    Main --> Llamafile
    Main --> LlamaCpp
    Main --> WhisperCpp
    Main --> Whisperfile
    Main --> Transcribefile
    Main --> Diffusionfile
    Main --> Tests
```

Each `BUILD.mk` file defines package-specific sources (`SRCS`), headers (`HDRS`), and compiler flags (e.g., `LLAMAFILE_CPPFLAGS`) [llamafile/BUILD.mk:32-64]().

**Sources:** [Makefile:1-26](), [llamafile/BUILD.mk:1-64]()

## Compilation Pipeline

The `build/rules.mk` file defines pattern rules for compiling different source file types into object files.

### Core Compilation Rules

The pipeline uses standard and extension-preserving rules to handle filename collisions (e.g., when `ggml.c` and `ggml.cpp` exist in the same directory) [build/rules.mk:8-54]().

| Rule | Input | Output | Tool |
|------|-------|--------|------|
| `COMPILE.c` | `.c` | `.o` | `$(CC)` |
| `COMPILE.cc` | `.cc`, `.cpp` | `.o` | `$(CXX)` |
| `o/$(MODE)/%.c` | `.gperf` | `.c` | `build/gperf` |
| `o/$(MODE)/%.zip.o` | Any asset | `.zip.o` | `$(ZIPOBJ)` |

### Dual-Architecture Archives

Static libraries are created with special handling for dual-architecture support [build/rules.mk:68-71]():

```makefile
o/$(MODE)/%.a:
	@mkdir -p $(dir $@)/.aarch64
	$(AR) $(ARFLAGS) $@ $^
	$(AR) $(ARFLAGS) $(dir $@)/.aarch64/$(notdir $@) $(foreach x,$^,$(dir $(x)).aarch64/$(notdir $(x)))
```

This creates both x86_64 and AARCH64 versions of each library, with the ARM version stored in a `.aarch64` subdirectory.

For details, see [Compilation Pipeline](#10.2).

**Sources:** [build/rules.mk:1-115]()

## Multi-Architecture Optimized Kernels

The build system compiles source code into multiple architecture-specific variants within a single build. This is most prominent in the `llamafile` package, which provides runtime CPU dispatch to SIMD implementations [llamafile/BUILD.mk:175-200]().

### CPU Kernel Dispatch Logic

The `llamafile/sgemm.cpp` file acts as a runtime dispatcher, selecting the best kernel based on CPU features detected via `X86_HAVE` or `getauxval(AT_HWCAP)`.

```mermaid
graph TD
    subgraph "Natural Language Space"
    Dispatch["Runtime Dispatcher"]
    X86_Path["x86 SIMD Paths"]
    ARM_Path["ARM SIMD Paths"]
    end

    subgraph "Code Entity Space"
    GemmFuncs["GemmFuncs::funcs"]
    Zen4["llamafile_sgemm_amd_zen4"]
    AVX2["llamafile_sgemm_amd_avx2"]
    ARM82["llamafile_sgemm_arm82"]
    ARM80["llamafile_sgemm_arm80"]
    end

    Dispatch --- GemmFuncs
    X86_Path --- Zen4
    X86_Path --- AVX2
    ARM_Path --- ARM82
    ARM_Path --- ARM80

    GemmFuncs --> Zen4
    GemmFuncs --> AVX2
    GemmFuncs --> ARM82
    GemmFuncs --> ARM80
```

### Specialized Source Groups

| Group | Files | Optimizations |
|-------|-------|---------------|
| **SGEMM** | `tinyblas_cpu_sgemm_*.cpp` | AVX, AVX2, AVX512, Zen4, ARM80, ARM82 [llamafile/BUILD.mk:175-184]() |
| **MIXMUL** | `tinyblas_cpu_mixmul_*.cpp` | Mixture-of-Experts kernels for SIMD [llamafile/BUILD.mk:186-194]() |
| **IQK** | `iqk_mul_mat_*.cpp` | Integer Quantized Kernels (Q4_K, Q8_K) [llamafile/BUILD.mk:198-201]() |

For details, see [Architecture-Specific Builds](#10.3).

**Sources:** [llamafile/BUILD.mk:175-201]()

## GPU Backend Targets

The build system includes standalone targets for building GPU shared libraries (`.so`/`.dll`) that can be loaded at runtime [Makefile:65-80]().

```mermaid
graph LR
    subgraph "Make Targets"
    T_CUDA["make cuda"]
    T_ROCM["make rocm"]
    T_VULKAN["make vulkan"]
    end

    subgraph "Build Scripts"
    S_CUDA["llamafile/cuda.sh"]
    S_ROCM["llamafile/rocm.sh"]
    S_VULKAN["llamafile/vulkan.sh"]
    end

    subgraph "Version Metadata"
    GV["GGML_VERSION"]
    GC["GGML_COMMIT"]
    end

    T_CUDA --> S_CUDA
    T_ROCM --> S_ROCM
    T_VULKAN --> S_VULKAN
    GV -.-> S_CUDA
    GC -.-> S_CUDA
```

- `make cuda`: Builds CUDA backend with TinyBLAS [Makefile:65-67]().
- `make cublas`: Builds CUDA backend using NVIDIA's cuBLAS library [Makefile:69-71]().
- `make rocm`: Builds ROCm backend for AMD GPUs [Makefile:73-75]().
- `make vulkan`: Builds Vulkan backend [Makefile:77-79]().

These targets invoke specialized scripts, passing the `GGML_VERSION` and `GGML_COMMIT` extracted from the submodules [build/config.mk:8-12]().

**Sources:** [Makefile:65-80](), [build/config.mk:8-12]()

## Setup and Patch Management

Before building, the system requires initialization via `make setup` [Makefile:87-128]().

1. **Submodule Initialization**: Fetches `llama.cpp`, `whisper.cpp`, `stable-diffusion.cpp`, `transcribe.cpp`, and `zipalign` [Makefile:92-125]().
2. **Patch Application**: Applies custom llamafile patches to submodules to enable Cosmopolitan support and TUI integration [Makefile:97, 104, 113, 120]().
3. **Toolchain Setup**: Downloads the required `cosmocc` version [Makefile:127]().

If the submodules need to be restored to their original state, `make reset-repo` can be used [Makefile:129-141]().

**Sources:** [Makefile:87-141]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [build/config.mk](build/config.mk)
- [build/deps.mk](build/deps.mk)
- [build/download-cosmocc.sh](build/download-cosmocc.sh)
- [build/rules.mk](build/rules.mk)
- [build/sha256sum.c](build/sha256sum.c)
- [build/tags.mk](build/tags.mk)

</details>



The build configuration system defines the toolchain, compiler flags, environment variables, and build parameters used throughout the llamafile compilation process. This page documents `build/config.mk`, which establishes the foundation for all compilation activities, including the integration of the Cosmopolitan Libc toolchain and the extraction of versioning metadata from the underlying `llama.cpp` core.

## Overview

The build configuration is centralized in `build/config.mk`, which is included by the main `Makefile` before any build rules or package-specific definitions are processed [Makefile:12-14](). This file establishes:

*   **Version Metadata**: Extracts GGML and llama.cpp versioning for backend compatibility [build/config.mk:8-12]().
*   **Toolchain Selection**: Points to the Cosmopolitan Libc compiler suite (version 4.0.2) [build/config.mk:19-20]().
*   **Compiler Flags**: Defines optimization, C++ standard compliance, and architecture targeting [build/config.mk:30-33]().
*   **Build Environment**: Ensures deterministic builds via environment variable exports [build/config.mk:54-60]().

**Sources:** [build/config.mk:1-76](), [Makefile:12-14]()

## Version Metadata Extraction

The build system programmatically extracts version information from the `llama.cpp` submodule to ensure that GPU backends and compiled objects remain synchronized with the core inference engine.

| Variable | Extraction Source | Purpose |
| :--- | :--- | :--- |
| `GGML_VERSION_MAJOR` | `llama.cpp/ggml/CMakeLists.txt` | Major version of the GGML tensor library [build/config.mk:8]() |
| `GGML_VERSION` | Combined Major.Minor.Patch | Full version string for runtime checks [build/config.mk:11]() |
| `GGML_COMMIT` | `git rev-parse --short HEAD` | Specific git hash for build traceability [build/config.mk:12]() |

These variables are passed as environment variables to GPU build scripts (e.g., `cuda.sh`, `rocm.sh`, `vulkan.sh`) to ensure shared libraries match the host executable's expectations [Makefile:65-80]().

**Sources:** [build/config.mk:8-12](), [Makefile:65-80]()

## Toolchain Configuration

### Cosmopolitan Toolchain

The build system uses Cosmopolitan Libc version 4.0.2 as the compiler toolchain [build/config.mk:19](). This toolchain enables "Actually Portable Executable" (APE) binaries that run natively on multiple operating systems (Linux, macOS, Windows, FreeBSD) without modification.

Title: Toolchain Resolution and Component Mapping
```mermaid
graph TB
    subgraph "Configuration_Space [build/config.mk]"
        COSMOCC_DIR[".cosmocc/4.0.2"]
        TOOLCHAIN_VAR["TOOLCHAIN = $(COSMOCC)/bin/cosmo"]
        TARGET_ARCH_VAR["TARGET_ARCH = -Xx86_64-mtune=znver4"]
    end
    
    subgraph "Code_Entity_Space [Binaries]"
        CC_BIN["cc: $(TOOLCHAIN)cc"]
        CXX_BIN["c++: $(TOOLCHAIN)c++"]
        AR_BIN["ar.ape: $(COSMOCC)/bin/ar.ape"]
        ZIPOBJ_BIN["zipobj: $(COSMOCC)/bin/zipobj"]
        MKDEPS_BIN["mkdeps: $(COSMOCC)/bin/mkdeps"]
    end
    
    subgraph "Logic_Flow [build/download-cosmocc.sh]"
        DL_SCRIPT["download-cosmocc.sh"]
        VERIFY["sha256sum -c"]
        EXTRACT["unzip cosmocc.zip"]
    end
    
    COSMOCC_DIR --> TOOLCHAIN_VAR
    TOOLCHAIN_VAR --> CC_BIN
    TOOLCHAIN_VAR --> CXX_BIN
    COSMOCC_DIR --> AR_BIN
    COSMOCC_DIR --> ZIPOBJ_BIN
    COSMOCC_DIR --> MKDEPS_BIN
    
    DL_SCRIPT --> VERIFY
    VERIFY --> EXTRACT
    EXTRACT --> COSMOCC_DIR
```

**Toolchain Variables:**

| Variable | Value | Purpose |
| :--- | :--- | :--- |
| `COSMOCC` | `.cosmocc/4.0.2` | Base directory for the toolchain [build/config.mk:19]() |
| `CC` | `$(TOOLCHAIN)cc` | C compiler wrapper [build/config.mk:22]() |
| `CXX` | `$(TOOLCHAIN)c++` | C++ compiler wrapper [build/config.mk:23]() |
| `AR` | `$(COSMOCC)/bin/ar.ape` | Archive utility for static libraries [build/config.mk:24]() |
| `ZIPOBJ` | `$(COSMOCC)/bin/zipobj` | Tool for embedding assets into object files [build/config.mk:25]() |
| `MKDEPS` | `$(COSMOCC)/bin/mkdeps` | Dependency tracking utility [build/config.mk:26]() |

**Sources:** [build/config.mk:18-26](), [build/download-cosmocc.sh:7-11]()

### Toolchain Acquisition and Verification

If the toolchain is missing, `make` triggers the `.cosmocc/4.0.2` target which executes `build/download-cosmocc.sh` [build/config.mk:75-76](). The script performs several critical steps:
1.  **Dependency Check**: Ensures `unzip` and either `wget` or `curl` are available [build/download-cosmocc.sh:27-75]().
2.  **Bootstrap Hash**: If `sha256sum` is missing, the script compiles a minimal implementation from `build/sha256sum.c` using the host's system compiler [build/download-cosmocc.sh:40-64]().
3.  **Verification**: Validates the downloaded ZIP against a hardcoded SHA256 sum (`85b8c37a406d...`) [build/download-cosmocc.sh:9-11](), [build/download-cosmocc.sh:94-95]().

**Sources:** [build/download-cosmocc.sh:1-101](), [build/sha256sum.c:1-50](), [build/config.mk:75-76]()

## Compiler and Linker Flags

### Architecture Targeting

The `TARGET_ARCH` variable [build/config.mk:33]() controls architecture-specific optimizations. The `-Xx86_64-mtune=znver4` flag optimizes for AMD Zen 4 microarchitecture, enabling advanced features like AVX-512 and VNNI where available. 

Note that `llamafile` uses multi-architecture compilation rules. While `TARGET_ARCH` sets defaults, `build/rules.mk` defines logic to produce `.aarch64` variants for ARM systems by creating subdirectories and invoking the toolchain with appropriate flags [build/rules.mk:68-71]().

**Sources:** [build/config.mk:33](), [build/rules.mk:68-71]()

### Global Flags

| Category | Flag Variable | Values / Purpose |
| :--- | :--- | :--- |
| **Optimization** | `CCFLAGS` | `-O2 -g -fexceptions -ffunction-sections -fdata-sections -mclang` [build/config.mk:31]() |
| **C++ Standard** | `CXXFLAGS` | `-frtti -std=gnu++23` (Enables modern C++ features) [build/config.mk:30]() |
| **Preprocessor** | `CPPFLAGS_` | `-iquote. -mcosmo -DGGML_MULTIPLATFORM -DLLAMAFILE_DEBUG` [build/config.mk:32]() |
| **Archiver** | `ARFLAGS` | `rcsD` (Deterministic archive creation) [build/config.mk:29]() |

The `-ffunction-sections` and `-fdata-sections` flags [build/config.mk:31]() are critical for minimizing binary size, as they allow the linker to discard unused code paths during the final link stage.

**Sources:** [build/config.mk:29-33]()

## Environment and Build Determinism

To ensure that builds are reproducible (the same source produces the same binary hash), the configuration exports specific environment variables:

```makefile
LC_ALL = C.UTF-8
SOURCE_DATE_EPOCH = 0
export MODE
export TMPDIR
export LC_ALL
export SOURCE_DATE_EPOCH
```

*   **`LC_ALL`**: Standardizes locale to prevent variations in text processing/sorting [build/config.mk:55]().
*   **`SOURCE_DATE_EPOCH`**: Pins the Unix timestamp to 0 (1970-01-01) for all generated files to ensure consistent metadata [build/config.mk:56]().
*   **`TMPDIR`**: Redirects temporary files to `o//tmp` within the project root to avoid system `/tmp` side effects [build/config.mk:35-36]().

**Sources:** [build/config.mk:35-60]()

## Build Modes and Directories

The system supports a `MODE` variable (aliased to `m`) to switch between different optimization profiles [build/config.mk:47-52]().

Title: Build Mode and Directory Structure
```mermaid
graph LR
    subgraph "Input_Resolution [build/config.mk]"
        M_ARG["make m=dbg"]
        MODE_RESOLVE["MODE := dbg"]
    end
    
    subgraph "File_System_Entities [o/]"
        OBJ_DIR["o/$(MODE)/ (e.g., o/dbg/)"]
        DEP_FILE["o/$(MODE)/depend"]
        EXE_BIN["o/$(MODE)/llamafile/llamafile"]
    end
    
    subgraph "Build_Process [rules.mk]"
        COMPILE["COMPILE.cc -o $@ $<"]
        LINK["LINK.o $^ -o $@"]
    end
    
    M_ARG --> MODE_RESOLVE
    MODE_RESOLVE --> OBJ_DIR
    OBJ_DIR --> DEP_FILE
    DEP_FILE --> COMPILE
    COMPILE --> LINK
    LINK --> EXE_BIN
```

Artifacts are segregated by mode in the `o/` directory (e.g., `o/rel/llamafile`, `o/dbg/llamafile`). The default target builds all major components (llamafile, whisperfile, etc.) for the active mode [Makefile:30-39]().

**Sources:** [build/config.mk:47-52](), [Makefile:30-39](), [build/rules.mk:16-30]()

## Installation Configuration

The `PREFIX` variable [build/config.mk:18]() defaults to `/usr/local`. The `install` target uses this to deploy binaries and man pages:

```makefile
install: o/$(MODE)/llamafile/llamafile ...
	mkdir -p $(PREFIX)/bin
	$(INSTALL) o/$(MODE)/llamafile/llamafile $(PREFIX)/bin/llamafile
```

**Sources:** [build/config.mk:18](), [Makefile:41-54]()

## Component Integration

`build/config.mk` serves as the foundation, but the actual build graph is constructed by including component-specific logic. If not performing a setup task, the main `Makefile` includes the following in order:

1.  `build/config.mk`: Toolchain and flags [Makefile:13]().
2.  `build/rules.mk`: Pattern rules for `.c`, `.cpp`, `.o`, and `.a` files [Makefile:14]().
3.  `third_party/BUILD.mk`, `llama.cpp/BUILD.mk`, `llamafile/BUILD.mk`, etc.: Component-specific source lists and local targets [Makefile:16-25]().
4.  `build/deps.mk`: Generated header dependencies [Makefile:158]().

**Sources:** [Makefile:12-26](), [Makefile:157-160]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [build/config.mk](build/config.mk)
- [build/deps.mk](build/deps.mk)
- [build/rules.mk](build/rules.mk)
- [build/tags.mk](build/tags.mk)
- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)

</details>



The compilation pipeline defines the pattern rules and build recipes used to transform source files into executables. This system is implemented in [build/rules.mk]() and orchestrates C/C++ compilation, static library creation, asset embedding, and dual-architecture linking to produce Actually Portable Executables (APE). It also manages the patch system for external submodules like `llama.cpp`, `whisper.cpp`, and `stable-diffusion.cpp`.

---

## Purpose and Scope

The compilation pipeline provides:

- **Pattern rules** for compiling `.c`, `.cc`, and `.cpp` files into object files [build/rules.mk:16-31]().
- **Dual-architecture compilation** that produces both x86_64 and aarch64 builds simultaneously [build/rules.mk:68-71]().
- **Extension-preserving rules** to handle filename collisions (e.g., `ggml/src/ggml.c` and `ggml/src/ggml.cpp` in `llama.cpp`) [build/rules.mk:36-54]().
- **Submodule Patch Management** to adapt upstream code for llamafile's build system and Cosmopolitan Libc [Makefile:89-128]().
- **Asset embedding** via `zipobj` for resources like web UIs or model weights [build/rules.mk:104-108]().

All compilation occurs under the `o/$(MODE)/` output directory [build/config.mk:64](), where `MODE` defaults to the build mode (e.g., `opt`, `dbg`) [build/config.mk:47-52]().

**Sources:** [build/rules.mk:1-115](), [build/config.mk:1-76](), [Makefile:1-160]()

---

## Submodule Patch Management

Before compilation begins, llamafile must initialize and patch its core submodules. This is handled by the `setup` target in the root [Makefile:89-128]().

### Patch Execution Flow

```mermaid
graph TD
    START["make setup"] --> SUB["git submodule update --init"]
    SUB --> LPATCH["llama.cpp.patches/apply-patches.sh"]
    SUB --> WPATCH["whisper.cpp.patches/apply-patches.sh"]
    SUB --> SDPATCH["stable-diffusion.cpp.patches/apply-patches.sh"]
    SUB --> TPATCH["transcribe.cpp.patches/apply-patches.sh"]
    
    LPATCH --> LC["Copy llamafile-files/"]
    LC --> LC_BUILD["Copy BUILD.mk"]
    LC --> LC_LIC["Copy common/license.cpp"]
    LPATCH --> L_PATCH_FILES["Apply patches/*.patch"]
    
    READY["Submodules Ready for rules.mk"]
    L_PATCH_FILES --> READY
    WPATCH --> READY
    SDPATCH --> READY
    TPATCH --> READY
```

**Diagram: Submodule Initialization and Patching**

The `setup` process performs the following for each submodule (e.g., `llama.cpp`):
1.  **Initialization**: Clones the submodule and nested dependencies [Makefile:107-112]().
2.  **Modification**: Applies `.patch` files using the `apply-patches.sh` script [Makefile:114]().
3.  **Injection**: Copies llamafile-specific files from `llamafile-files/` (such as `BUILD.mk`) into the submodule directory [llama.cpp.patches/llamafile-files/BUILD.mk:1-5]().
4.  **License Generation**: Since `llama.cpp` generates `license.cpp` at build time via CMake, llamafile provides a static version or specific patch integration.

**Sources:** [Makefile:89-128](), [llama.cpp.patches/llamafile-files/BUILD.mk:1-47]()

---

## Compilation Variables

The pipeline uses predefined variables that combine toolchain paths with flags:

| Variable | Definition | Purpose |
|----------|-----------|---------|
| `COMPILE.c` | `$(CC) $(CCFLAGS) $(CFLAGS) $(CPPFLAGS_) $(CPPFLAGS) $(TARGET_ARCH) -c` | C compilation [build/rules.mk:9]() |
| `COMPILE.cc` | `$(CXX) $(CCFLAGS) $(CXXFLAGS) $(CPPFLAGS_) $(CPPFLAGS) $(TARGET_ARCH) -c` | C++ compilation [build/rules.mk:10]() |
| `LINK.o` | `$(CXX) $(CCFLAGS) $(LDFLAGS)` | Linking command [build/rules.mk:8]() |

The `TARGET_ARCH` variable defaults to `-Xx86_64-mtune=znver4` [build/config.mk:33](), which is passed to the Cosmopolitan toolchain to enable architecture-specific optimizations. The toolchain itself is defined by `COSMOCC` and `TOOLCHAIN` variables [build/config.mk:19-20]().

**Sources:** [build/rules.mk:8-10](), [build/config.mk:19-34]()

---

## Pattern Rules

### Basic Compilation Flow

```mermaid
flowchart TD
    C_SOURCE["source.c"]
    CPP_SOURCE["source.cpp"]
    GPERF["source.gperf"]
    
    GPERF_GEN["build/gperf"]
    
    X86_OBJ["o/$(MODE)/source.o<br/>(x86_64)"]
    ARM_OBJ["o/$(MODE)/.aarch64/source.o<br/>(aarch64)"]
    
    X86_LIB["o/$(MODE)/lib.a"]
    ARM_LIB["o/$(MODE)/.aarch64/lib.a"]
    
    EXE["o/$(MODE)/executable<br/>(Fat APE)"]
    
    GPERF --> GPERF_GEN --> C_SOURCE
    C_SOURCE -->|"COMPILE.c"| X86_OBJ
    C_SOURCE -->|"COMPILE.c"| ARM_OBJ
    CPP_SOURCE -->|"COMPILE.cc"| X86_OBJ
    
    X86_OBJ -->|"AR rcsD"| X86_LIB
    ARM_OBJ -->|"AR rcsD"| ARM_LIB
    
    X86_LIB -->|"LINK.o"| EXE
    ARM_LIB -->|"LINK.o"| EXE
```

**Diagram: Compilation and Linking Flow**

**Sources:** [build/rules.mk:16-82]()

### C and C++ Compilation Rules

The pipeline defines pattern rules for source types:

**C source compilation:**
```makefile
o/$(MODE)/%.o: %.c $(COSMOCC)
	@mkdir -p $(@D)
	$(COMPILE.c) -o $@ $<
```
[build/rules.mk:16-18]()

**C++ source compilation (`.cpp` extension):**
```makefile
o/$(MODE)/%.o: %.cpp $(COSMOCC)
	@mkdir -p $(@D)
	$(COMPILE.cc) -o $@ $<
```
[build/rules.mk:28-30]()

**Extension-preserving rules:**
Required for submodules like `llama.cpp` where `ggml.c` and `ggml.cpp` exist in the same directory. These rules produce `foo.c.o` and `foo.cpp.o` to prevent object file collisions [build/rules.mk:40-54]().

**Gperf Hash Functions:**
Used to generate C code from `.gperf` files, primarily for the keyword dictionaries in the syntax highlighting subsystem [build/rules.mk:60-62]().

**Sources:** [build/rules.mk:16-62](), [llama.cpp.patches/llamafile-files/BUILD.mk:45-48]()

---

## Dual-Architecture Build System

### Static Library Creation

Static libraries are created using a dual-invocation of the archiver `$(AR)` [build/config.mk:24]():

```makefile
o/$(MODE)/%.a:
	@mkdir -p $(dir $@)/.aarch64
	$(AR) $(ARFLAGS) $@ $^
	$(AR) $(ARFLAGS) $(dir $@)/.aarch64/$(notdir $@) $(foreach x,$^,$(dir $(x)).aarch64/$(notdir $(x)))
```
[build/rules.mk:68-71]()

This rule:
1.  Creates a hidden `.aarch64/` subdirectory for ARM objects [build/rules.mk:69]().
2.  Archives x86_64 object files into the root library [build/rules.mk:70]().
3.  Archives aarch64 object files (found in parallel `.aarch64/` directories) into the corresponding ARM library [build/rules.mk:71]().

**Sources:** [build/rules.mk:68-71](), [build/config.mk:24-29]()

---

## Asset Embedding with ZIPOBJ

Resources are embedded into the binary using the Cosmopolitan `zipobj` tool [build/config.mk:25]():

```makefile
o/$(MODE)/%.zip.o: % $(COSMOCC)
	@mkdir -p $(dir $@)/.aarch64
	$(ZIPOBJ) $(ZIPOBJ_FLAGS) -a x86_64 -o $@ $<
	$(ZIPOBJ) $(ZIPOBJ_FLAGS) -a aarch64 -o $(dir $@)/.aarch64/$(notdir $@) $<
```
[build/rules.mk:104-107]()

This converts any file (HTML, CSS, or even a `.gguf` model) into a linkable object file compatible with both x86_64 and aarch64 architectures [build/rules.mk:106-107]().

**Sources:** [build/rules.mk:104-108](), [build/config.mk:25]()

---

## Executable Linking

The final linking step produces the Actually Portable Executable (APE):

```makefile
o/$(MODE)/%: o/$(MODE)/%.o
	$(LINK.o) $^ $(LOADLIBES) $(LDLIBS) -o $@
```
[build/rules.mk:77-78]()

The `LINK.o` command uses `$(CXX)` with `CCFLAGS` and `LDFLAGS` [build/rules.mk:8](). Because the input libraries (`.a` files) contain both architectures, the resulting binary is a "fat" executable that can run on Linux, macOS, Windows, and FreeBSD on both x86 and ARM hardware.

### Integration Example: llama.cpp

The `llama.cpp` component uses these rules to build the core tensor and inference libraries:

```makefile
# From llama.cpp.patches/llamafile-files/BUILD.mk
GGML_OBJS := \
	$(GGML_SRCS_C:%.c=o/$(MODE)/%.c.o) \
	$(GGML_SRCS_CPP:%.cpp=o/$(MODE)/%.cpp.o)
```
[llama.cpp.patches/llamafile-files/BUILD.mk:45-47]()

This target uses the extension-preserving pattern rules in `rules.mk` to build the static library from a mix of C and C++ sources, ensuring that `ggml.c` and `ggml.cpp` do not collide [build/rules.mk:40-47]().

**Sources:** [build/rules.mk:77-81](), [llama.cpp.patches/llamafile-files/BUILD.mk:1-47]()

---

## Summary of Key Rules

| Rule Pattern | Command | Output |
|--------------|---------|--------|
| `o/$(MODE)/%.o` | `COMPILE.c/cc` | Object file [build/rules.mk:16-31]() |
| `o/$(MODE)/%.c.o` | `COMPILE.c` | Extension-preserving C object [build/rules.mk:40-42]() |
| `o/$(MODE)/%.a` | `$(AR)` | Multi-arch static library [build/rules.mk:68-71]() |
| `o/$(MODE)/%.zip.o` | `$(ZIPOBJ)` | Embedded asset object [build/rules.mk:104-107]() |
| `o/$(MODE)/%` | `LINK.o` | APE Executable [build/rules.mk:77-78]() |
| `o/$(MODE)/%.c` | `build/gperf` | Generated C code [build/rules.mk:60-62]() |

**Sources:** [build/rules.mk:1-115]()

---

# Page: Architecture-Specific Builds

# Architecture-Specific Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)
- [llamafile/iqk_mul_mat_arm82.cpp](llamafile/iqk_mul_mat_arm82.cpp)
- [llamafile/tinyblas_cpu_sgemm_arm82.cpp](llamafile/tinyblas_cpu_sgemm_arm82.cpp)

</details>



## Purpose and Scope

This document explains how llamafile compiles the same source code multiple times with different compiler optimization flags to create architecture-specific variants optimized for different CPU microarchitectures. At runtime, the appropriate variant is selected based on CPU feature detection.

For information about:
- The overall build system and Makefile structure, see [Build System]() [10.1]
- Cross-platform fat binaries (AMD64 + ARM64), see [Multi-Architecture Support]() [7.3]
- CPU backend implementation and execution, see [CPU Backend]() [4.2]
- CPU GEMM optimization details, see [CPU GEMM Optimization]() [4.2.1]

## Overview

Performance-critical matrix multiplication kernels are compiled multiple times from the same source code with progressively more aggressive SIMD instruction flags. This creates a collection of specialized object files (e.g., `tinyblas_cpu_sgemm_amd_avx2.o`, `tinyblas_cpu_sgemm_amd_zen4.o`). At startup, CPU feature detection (CPUID on x86_64, `getauxval()` on ARM) determines which variant to use, selecting the most advanced implementation supported by the running CPU [llamafile/sgemm.cpp:64-133]().

This approach enables a single binary to achieve near-optimal performance across CPUs spanning two decades of microarchitecture evolution, from 2003 AMD K8 processors through 2023 Zen4 and Intel Alder Lake systems [llamafile/sgemm.cpp:78-119]().

**Sources:** [llamafile/BUILD.mk:175-202](), [llamafile/sgemm.cpp:64-133]()

## Build-Time Compilation Strategy

### Compilation Flow

```mermaid
graph TB
    SOURCE["Source File<br/>tinyblas_cpu_sgemm.inc"]
    
    BASEFLAGS["Base Flags<br/>CCFLAGS, CPPFLAGS"]
    
    AVX["TARGET_ARCH<br/>-mavx"]
    FMA["TARGET_ARCH<br/>-mfma"]
    AVX2["TARGET_ARCH<br/>-mavx2"]
    AVX512["TARGET_ARCH<br/>-mavx512f"]
    ZEN4["TARGET_ARCH<br/>-mtune=znver4<br/>-mavx512bf16"]
    
    O_AVX["o/MODE/llamafile/<br/>tinyblas_cpu_sgemm_amd_avx.o"]
    O_FMA["o/MODE/llamafile/<br/>tinyblas_cpu_sgemm_amd_fma.o"]
    O_AVX2["o/MODE/llamafile/<br/>tinyblas_cpu_sgemm_amd_avx2.o"]
    O_AVX512["o/MODE/llamafile/<br/>tinyblas_cpu_sgemm_amd_avx512f.o"]
    O_ZEN4["o/MODE/llamafile/<br/>tinyblas_cpu_sgemm_amd_zen4.o"]
    
    LIB["LLAMAFILE<br/>Static Library"]
    
    SOURCE --> BASEFLAGS
    BASEFLAGS --> AVX
    BASEFLAGS --> FMA
    BASEFLAGS --> AVX2
    BASEFLAGS --> AVX512
    BASEFLAGS --> ZEN4
    
    AVX --> O_AVX
    FMA --> O_FMA
    AVX2 --> O_AVX2
    AVX512 --> O_AVX512
    ZEN4 --> O_ZEN4
    
    O_AVX --> LIB
    O_FMA --> LIB
    O_AVX2 --> LIB
    O_AVX512 --> LIB
    O_ZEN4 --> LIB
```

Each source file produces multiple object files in the final static library. The build system achieves this through per-target `private TARGET_ARCH` variable assignments that append architecture-specific flags to the base compilation command [llamafile/BUILD.mk:17-18]().

**Sources:** [llamafile/BUILD.mk:175-202](), [llamafile/BUILD.mk:17-18]()

### Makefile Pattern

The pattern used in `llamafile/BUILD.mk` for multiple compilations utilizes specific filenames that correspond to the desired ISA. The `TINYBLAS_CPU_SGEMM_SRCS` list includes variants for both x86_64 and AArch64 [llamafile/BUILD.mk:175-185]().

```makefile
TINYBLAS_CPU_SGEMM_SRCS := \
	llamafile/tinyblas_cpu_sgemm_amd_avx.cpp \
	llamafile/tinyblas_cpu_sgemm_amd_fma.cpp \
	llamafile/tinyblas_cpu_sgemm_amd_avx2.cpp \
	llamafile/tinyblas_cpu_sgemm_amd_avxvnni.cpp \
	llamafile/tinyblas_cpu_sgemm_amd_avx512f.cpp \
	llamafile/tinyblas_cpu_sgemm_amd_zen4.cpp \
	llamafile/tinyblas_cpu_sgemm_arm80.cpp \
	llamafile/tinyblas_cpu_sgemm_arm82.cpp \
	llamafile/tinyblas_cpu_unsupported.cpp
```

**Sources:** [llamafile/BUILD.mk:175-185]()

## Runtime Dispatch Mechanism

### CPU Feature Detection and Selection

```mermaid
graph TB
    START["Program Startup"]
    INIT["GemmFuncs<br/>Constructor"]
    
    ARCH{"Architecture?"}
    
    X86["x86_64 Path"]
    ARM["ARM64 Path"]
    
    CPUID["CPUID<br/>X86_HAVE macros"]
    AUXVAL["getauxval AT_HWCAP<br/>Hardware Capabilities"]
    
    AVXCHECK{"X86_HAVE(AVX)?"}
    FMACHECK{"X86_HAVE(FMA)?"}
    AVX2CHECK{"X86_HAVE(AVX2)?"}
    AVX512CHECK{"X86_HAVE(AVX512F)?"}
    ZEN4CHECK{"X86_HAVE(AVX512_BF16)?"}
    
    FP16CHECK{"HWCAP_FPHP<br/>& HWCAP_ASIMDHP<br/>& HWCAP_ASIMDDP?"}
    
    ZEN4["funcs.sgemm =<br/>llamafile_sgemm_amd_zen4"]
    AVX512["funcs.sgemm =<br/>llamafile_sgemm_amd_avx512f"]
    AVXVNNI["funcs.sgemm =<br/>llamafile_sgemm_amd_avxvnni"]
    AVX2["funcs.sgemm =<br/>llamafile_sgemm_amd_avx2"]
    FMA["funcs.sgemm =<br/>llamafile_sgemm_amd_fma"]
    AVX["funcs.sgemm =<br/>llamafile_sgemm_amd_avx"]
    UNSUP["funcs.sgemm =<br/>llamafile_sgemm_unsupported"]
    
    ARM82["funcs.sgemm =<br/>llamafile_sgemm_arm82"]
    ARM80["funcs.sgemm =<br/>llamafile_sgemm_arm80"]
    
    CALL["llamafile_sgemm called<br/>Dispatches to selected function"]
    
    START --> INIT
    INIT --> ARCH
    
    ARCH -->|x86_64| X86
    ARCH -->|aarch64| ARM
    
    X86 --> CPUID
    ARM --> AUXVAL
    
    CPUID --> AVXCHECK
    AVXCHECK -->|Yes| FMACHECK
    AVXCHECK -->|No| UNSUP
    
    FMACHECK -->|Yes| AVX2CHECK
    FMACHECK -->|No| AVX
    
    AVX2CHECK -->|Yes| AVX512CHECK
    AVX2CHECK -->|No| FMA
    
    AVX512CHECK -->|Yes| ZEN4CHECK
    AVX512CHECK -->|No| AVXVNNI
    
    ZEN4CHECK -->|Yes| ZEN4
    ZEN4CHECK -->|No| AVX512
    
    AUXVAL --> FP16CHECK
    FP16CHECK -->|Yes| ARM82
    FP16CHECK -->|No| ARM80
    
    ZEN4 --> CALL
    AVX512 --> CALL
    AVXVNNI --> CALL
    AVX2 --> CALL
    FMA --> CALL
    AVX --> CALL
    UNSUP --> CALL
    ARM82 --> CALL
    ARM80 --> CALL
```

The `GemmFuncs` constructor executes once at startup, performing feature detection and initializing function pointers [llamafile/sgemm.cpp:54-139](). All subsequent calls to `llamafile_sgemm()` and `llamafile_mixmul()` dispatch through these pointers without additional branching overhead [llamafile/sgemm.cpp:141-160]().

**Sources:** [llamafile/sgemm.cpp:54-139](), [llamafile/sgemm.cpp:141-160]()

### Function Pointer Table

The dispatch mechanism uses a global struct `funcs` of type `GemmFuncs` initialized at startup. It includes pointers for SGEMM, Mixture-of-Experts (mixmul), and IQK MoE [llamafile/sgemm.cpp:47-54]().

```cpp
static const struct GemmFuncs {
    sgemm_func_t sgemm;
    typeof(llamafile_mixmul) *mixmul;
    iqk_mixmul_func_t iqk_mixmul = iqk_mul_mat_moe_unsupported;
    fa_vec_dot_f16_func_t fa_vec_dot_f16 = llamafile_fa_vec_dot_f16_unsupported;
    fa_fp16_to_fp32_row_func_t fa_fp16_to_fp32_row = llamafile_fa_fp16_to_fp32_row_unsupported;
    fa_simd_gemm_func_t fa_simd_gemm = llamafile_fa_simd_gemm_unsupported;
    GemmFuncs() {
        // CPU detection and function pointer assignment
    }
} funcs;
```

The public API forwards to the selected implementation:

```cpp
bool llamafile_sgemm(const struct ggml_compute_params *params, ...) {
    return funcs.sgemm(..., params->ith, params->nth, ...);
}
```

**Sources:** [llamafile/sgemm.cpp:47-63](), [llamafile/sgemm.cpp:141-160]()

## x86_64 Architecture Variants

### Microarchitecture Timeline and Features

| Variant | Microarchitecture | Year | Key Features | Example CPUs | Function Name |
|---------|-------------------|------|--------------|--------------|-------------------|
| avx | Intel Sandy Bridge | 2011 | AVX | i5-2500K | `llamafile_sgemm_amd_avx` |
| fma | AMD Piledriver | 2012 | FMA3 | FX-8350 | `llamafile_sgemm_amd_fma` |
| avx2 | Intel Haswell | 2013 | AVX2, FMA | i7-4770K | `llamafile_sgemm_amd_avx2` |
| avxvnni | Intel Alder Lake | 2021 | AVX-VNNI | i5-12400 | `llamafile_sgemm_amd_avxvnni` |
| avx512f | Intel Skylake-X | 2015 | AVX-512F | Xeon W-2145 | `llamafile_sgemm_amd_avx512f` |
| zen4 | AMD Zen 4 | 2023 | AVX-512 VNNI/BF16 | Ryzen 7950X | `llamafile_sgemm_amd_zen4` |

**Sources:** [llamafile/sgemm.cpp:64-119](), [llamafile/sgemm.h:42-53]()

### Feature Detection Logic

The selection cascade ensures the most advanced supported variant is chosen using `X86_HAVE` macros [llamafile/sgemm.cpp:65-119]().

```
IF X86_HAVE(AVX512F) + X86_HAVE(AVX512_VNNI) + X86_HAVE(AVX512_BF16):
    → zen4 (AMD Zen4 2023+)
ELSE IF X86_HAVE(AVX512F):
    → avx512f (Intel Xeon Skylake+ 2015+)
ELSE IF X86_HAVE(AVXVNNI):
    → avxvnni (Intel Alder Lake 2021+)
ELSE IF X86_HAVE(AVX2):
    → avx2 (Intel Haswell 2013+)
ELSE IF X86_HAVE(FMA):
    → fma (AMD Piledriver 2011+)
ELSE IF X86_HAVE(AVX):
    → avx (Intel Sandy Bridge 2010+)
ELSE:
    → unsupported (AMD K8/Intel Nehalem)
```

**Sources:** [llamafile/sgemm.cpp:65-119]()

## ARM Architecture Variants

### ARM ISA Evolution

| Variant | ARM Version | Features | Example Devices | Function Name |
|---------|-------------|----------|-----------------|-------------------|
| arm80 | ARMv8.0-a | Baseline NEON | Raspberry Pi 3 | `llamafile_sgemm_arm80` |
| arm82 | ARMv8.2-a+ | FP16, DotProd | Apple M1, RPi 5 | `llamafile_sgemm_arm82` |

**Sources:** [llamafile/sgemm.cpp:120-133](), [llamafile/sgemm.h:54-57]()

### ARM Feature Detection

ARM uses `getauxval(AT_HWCAP)` to query hardware capabilities [llamafile/sgemm.cpp:121-133]().

```cpp
long hwcap = getauxval(AT_HWCAP);
if ((hwcap & HWCAP_FPHP) && (hwcap & HWCAP_ASIMDHP) && (hwcap & HWCAP_ASIMDDP)) {
    // Use arm82 variant (Apple M1, Raspberry Pi 5)
    sgemm = llamafile_sgemm_arm82;
} else {
    // Use arm80 baseline
    sgemm = llamafile_sgemm_arm80;
}
```

**Sources:** [llamafile/sgemm.cpp:121-133]()

## Source Files with Multiple Variants

### tinyBLAS CPU Kernels

The following groups in `llamafile/` are compiled for multiple targets using the build system's multi-pass mechanism [llamafile/BUILD.mk:175-202]().

**SGEMM (Single-Precision General Matrix Multiply):**
- `tinyblas_cpu_sgemm_amd_avx.cpp`
- `tinyblas_cpu_sgemm_amd_fma.cpp`
- `tinyblas_cpu_sgemm_amd_avx2.cpp`
- `tinyblas_cpu_sgemm_amd_avxvnni.cpp`
- `tinyblas_cpu_sgemm_amd_avx512f.cpp`
- `tinyblas_cpu_sgemm_amd_zen4.cpp`
- `tinyblas_cpu_sgemm_arm80.cpp`
- `tinyblas_cpu_sgemm_arm82.cpp`

**MIXMUL (Mixture of Experts):**
- `tinyblas_cpu_mixmul_amd_avx.cpp` through `tinyblas_cpu_mixmul_arm82.cpp` (8 variants)

**IQK Quantized Operations:**
- `iqk_mul_mat_amd_avx2.cpp` [llamafile/iqk_mul_mat_amd_avx2.cpp:1-3]()
- `iqk_mul_mat_amd_zen4.cpp` [llamafile/iqk_mul_mat_amd_zen4.cpp:1-5]()
- `iqk_mul_mat_arm82.cpp` [llamafile/iqk_mul_mat_arm82.cpp:1-5]()

**Sources:** [llamafile/BUILD.mk:175-202](), [llamafile/iqk_mul_mat_arm82.cpp:1-5]()

## Implementation Details

### TinyBLAS Header and Templates

The core logic for these kernels resides in `llamafile/tinyblas_cpu.h`, which provides vectorized arithmetic abstractions for different ISAs [llamafile/tinyblas_cpu.h:130-188]().

```mermaid
classDiagram
    class TinyBLAS_CPU {
        <<header>>
        +madd(a, b, c)
        +madder(a, b, c, e)
        +unhalf(d)
    }
    class x86_Intrinsics {
        +_mm256_fmadd_ps()
        +_mm512_fmadd_ps()
    }
    class ARM_Intrinsics {
        +vaddq_f32()
        +vmulq_f32()
    }
    TinyBLAS_CPU ..> x86_Intrinsics : uses if __FMA__
    TinyBLAS_CPU ..> ARM_Intrinsics : uses if __ARM_NEON
```

**Sources:** [llamafile/tinyblas_cpu.h:130-240]()

### Kahan Summation

To maintain precision during large matrix accumulations, the kernels use `madder` (Kahan summation) to reduce truncation errors [llamafile/tinyblas_cpu.h:208-214]().

```cpp
template <typename T, typename U>
inline U madder(T a, T b, U c, U *e) {
    U y = sub(mul(a, b), *e);
    U t = add(c, y);
    *e = sub(sub(t, c), y);
    return t;
}
```

**Sources:** [llamafile/tinyblas_cpu.h:208-214]()

### Diagnostic Support

The system provides a way to identify which kernel was selected at runtime via `llamafile_sgemm_name()`, which is useful for verifying that the architecture-specific build is working as intended on a given host [llamafile/sgemm.h:37]().

**Sources:** [llamafile/sgemm.h:37]()

### Fallback Mechanism

If no optimized kernel is available for the host CPU (e.g., an extremely old x86 processor), the system dispatches to `llamafile_sgemm_unsupported`, which returns `false` [llamafile/tinyblas_cpu_unsupported.cpp:22-26](). This signals the GGML graph evaluator to fall back to its generic, non-optimized reference implementations [llamafile/sgemm.cpp:117-119]().

**Sources:** [llamafile/tinyblas_cpu_unsupported.cpp:22-26](), [llamafile/sgemm.cpp:117-119]()

---

# Page: Debugging and Diagnostics

# Debugging and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/check_cpu.c](llamafile/check_cpu.c)
- [llamafile/fa_helpers_amd_avx512f.cpp](llamafile/fa_helpers_amd_avx512f.cpp)
- [llamafile/fa_helpers_unsupported.cpp](llamafile/fa_helpers_unsupported.cpp)
- [llamafile/fa_simd_gemm_amd_avx512f.cpp](llamafile/fa_simd_gemm_amd_avx512f.cpp)
- [tests/fa_helpers_test.cpp](tests/fa_helpers_test.cpp)

</details>



## Purpose and Scope

This document describes llamafile's debugging and diagnostic infrastructure for detecting, diagnosing, and recovering from runtime errors during model inference. The system provides floating-point exception trapping, computation graph dumping, backtrace generation, and thermal throttling prevention for benchmarking workloads. It also includes early-stage CPU feature verification to prevent illegal instruction crashes and a runtime dispatcher for optimized kernels, including specialized AVX-512F helpers for Flash-Attention.

For details on specific subsystems, see:
- [Floating-Point Exception Debugging](#11.1) — FPE trap handling, SIGFPE recovery, and graph dumping.
- [Performance Monitoring](#11.2) — CPU temperature monitoring and core management.

---

## Overview

Llamafile implements a comprehensive debugging infrastructure focused on three primary concerns:

1.  **Numerical Stability**: Detecting and recovering from floating-point exceptions (overflow, underflow, divide-by-zero, invalid operations) during matrix operations.
2.  **System Performance**: Monitoring CPU temperature and managing core allocation to prevent thermal throttling during benchmarks.
3.  **Hardware Compatibility**: Ensuring the host CPU supports the microarchitecture features (AVX, FMA, etc.) required by the binary at load time, and selecting the most efficient math kernels.

**Key Components:**

| Component | File | Purpose |
| :--- | :--- | :--- |
| `llamafile_actually_check_cpu()` | [llamafile/check_cpu.c:50-78]() | Early CPU feature verification |
| `GemmFuncs` | [llamafile/sgemm.cpp:47-139]() | Runtime dispatcher for optimized CPU kernels |
| `llamafile_fa_simd_gemm_amd_avx512f` | [llamafile/fa_simd_gemm_amd_avx512f.cpp:24-33]() | AVX-512F Flash-Attention GEMM helper |
| `on_sigfpe()` | [llamafile/debug.cpp:124-194]() | SIGFPE signal handler with graph dumping |
| `llamafile_trapping_enabled()` | [llamafile/debug.cpp:207-220]() | Enable/disable FP exception trapping |
| `CoreManager` | [llamafile/core_manager.cpp]() | CPU core acquisition and release |
| `llamafile_govern()` | [llamafile/govern.cpp:71-85]() | Temperature-based throttling |

---

## Early Hardware Diagnostics

Before inference begins, llamafile performs a mandatory check of CPU capabilities. This is implemented as a high-priority constructor `llamafile_actually_check_cpu` with priority 101 [llamafile/check_cpu.c:50]().

### CPU Feature Verification

The system checks for features required at build time (e.g., `__AVX2__`) and compares them against runtime detection macros like `X86_CHECK(AVX2)` [llamafile/check_cpu.c:60-62](). If a required feature is missing, the process prints a fatal error and exits immediately [llamafile/check_cpu.c:34-45](). It specifically checks for modern extensions like `AVX512F`, `AVX512VBMI`, and `AVX512_VNNI` if the binary was compiled to require them [llamafile/check_cpu.c:69-77]().

```mermaid
graph TD
    START["Process Startup"] --> CONSTR["__constructor__(101)<br/>llamafile_actually_check_cpu"]
    CONSTR --> CHECK{"X86_NEED(feat) &&<br/>!X86_CHECK(feat)?"}
    CHECK -->|"Feature Missing"| ERR["on_missing_feature()"]
    CHECK -->|"All OK"| RUN["Continue to main()"]
    ERR --> PRINT["tinyprint(stderr, error)"]
    PRINT --> EXIT["_Exit(1)"]
```
**CPU Feature Verification Flow**

Sources: [llamafile/check_cpu.c:30-78]()

### Runtime Kernel Selection and Optimization

Llamafile uses a dispatcher mechanism in `sgemm.cpp` to select the most efficient math kernels based on detected CPU features [llamafile/sgemm.cpp:54-139](). This includes selecting optimized implementations for `sgemm`, `mixmul`, and Flash-Attention (FA) helpers [llamafile/sgemm.h:89-98](). 

For x86_64 systems with AVX-512F, llamafile provides specialized helpers such as `llamafile_fa_simd_gemm_amd_avx512f` which uses 16-lane ZMM registers to achieve roughly 2.7x peak FMA throughput compared to AVX2 [llamafile/fa_simd_gemm_amd_avx512f.cpp:4-17](). If the CPU lacks these features, the system falls back to `llamafile_fa_simd_gemm_unsupported` which returns `false`, directing the engine to use upstream reference implementations [llamafile/fa_helpers_unsupported.cpp:26-29]().

```mermaid
graph TD
    subgraph "Kernel Dispatcher"
        D["GemmFuncs struct"]
        S["sgemm_func_t"]
        M["llamafile_mixmul"]
        F["fa_simd_gemm_func_t"]
    end

    subgraph "Optimized Implementations"
        AVX512["llamafile_fa_simd_gemm_amd_avx512f"]
        STUB["llamafile_fa_simd_gemm_unsupported"]
    end

    D -->|detects| X86["x86_64 (AVX512F)"]
    X86 -->|assigns| AVX512
    D -->|fallback| STUB
    AVX512 -->|uses| SIMD["simd_gemm template"]
```
**Mapping Kernel Dispatcher to Architecture Detection**

Sources: [llamafile/sgemm.cpp:47-139](), [llamafile/fa_simd_gemm_amd_avx512f.cpp:24-33](), [llamafile/fa_helpers_unsupported.cpp:4-29]()

---

## Floating-Point Exception Handling

The debugging system traps critical floating-point exceptions: `FE_INVALID`, `FE_DIVBYZERO`, and `FE_OVERFLOW` [llamafile/debug.cpp:34](). When an exception occurs, the `on_sigfpe()` handler captures the state and, if a `ggml_cgraph` is active, dumps the failing operation to `/tmp/cgraph.txt` [llamafile/debug.cpp:168-188]().

To ensure these optimized kernels are numerically sound, llamafile includes a test suite `tests/fa_helpers_test.cpp` that compares the AVX-512-optimized helpers against reference `ggml-cpu` implementations, validating they are within ULP (Unit in the Last Place) tolerance [tests/fa_helpers_test.cpp:18-26]().

```mermaid
flowchart LR
    subgraph "Code Entities"
        F_TRAP["llamafile_trapping_enabled()"]
        F_TEST["tests/fa_helpers_test.cpp"]
        H_SIGFPE["on_sigfpe()"]
        V_GRAPH["llamafile_debug_graph"]
    end

    subgraph "Natural Language Concepts"
        TRAPPING["Exception Trapping"]
        VALIDATION["Numerical Validation"]
        DIAG["Graph Diagnostics"]
    end

    TRAPPING --- F_TRAP
    VALIDATION --- F_TEST
    DIAG --- V_GRAPH
    DIAG --- H_SIGFPE
```
**Mapping Debugging Concepts to Code Entities**

Sources: [llamafile/debug.cpp:34-43](), [tests/fa_helpers_test.cpp:18-31]()

---

## Performance Monitoring and Governance

Llamafile includes tools to maintain deterministic performance, particularly during benchmarks.

### Core Management
The `CoreManager` class [llamafile/core_manager.cpp]() provides thread-safe CPU core allocation. It uses a two-phase acquisition strategy: blocking until a minimum number of cores are available (`need`), then optionally taking more if idle (`greed`) [llamafile/core_manager.cpp:38-70]().

### Thermal Governance
The `llamafile_govern()` function [llamafile/govern.cpp:71-85]() implements a temperature-based pause loop. It reads from a system thermal file (e.g., `/sys/class/hwmon/...`) and pauses execution with exponential backoff if the temperature exceeds `LLAMAFILE_TEMPERATURE_MAX` [llamafile/govern.cpp:42-69]().

For details on core allocation logic and thermal monitoring setup, see [Performance Monitoring](#11.2).

Sources: [llamafile/core_manager.cpp:38-84](), [llamafile/govern.cpp:71-85]()

---

## Underflow Visual Warnings

Underflow exceptions (`FE_UNDERFLOW`) are treated as non-fatal but noteworthy. If the process is running in a terminal, llamafile displays a transient "UNDERFLOW" warning in the top-left corner using ANSI escape sequences [llamafile/debug.cpp:35-37](). This warning is automatically cleared by `llamafile_trapping_restore()` after a 2-second delay [llamafile/debug.cpp:222-236]().

Sources: [llamafile/debug.cpp:35-37](), [llamafile/debug.cpp:131-140](), [llamafile/debug.cpp:222-236]()

---

# Page: Floating-Point Exception Debugging

# Floating-Point Exception Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/fa_helpers_amd_avx512f.cpp](llamafile/fa_helpers_amd_avx512f.cpp)
- [llamafile/fa_helpers_unsupported.cpp](llamafile/fa_helpers_unsupported.cpp)
- [llamafile/fa_simd_gemm_amd_avx512f.cpp](llamafile/fa_simd_gemm_amd_avx512f.cpp)
- [tests/fa_helpers_test.cpp](tests/fa_helpers_test.cpp)

</details>



## Purpose and Scope

The floating-point exception (FPE) debugging system provides robust error detection, reporting, and recovery mechanisms for numerical instabilities that occur during model inference. This system traps floating-point exceptions (divide-by-zero, overflow, invalid operations) at the hardware level, provides detailed diagnostic information including computation graph dumps and stack traces, and implements architecture-specific recovery strategies to allow execution to continue.

This page covers FPE trap handling, exception recovery, and diagnostic tooling. It also details the **Flash-Attention (FA) helper debugging** and optimization layer introduced to resolve performance regressions on x86 CPUs lacking native FP16 hardware acceleration.

---

## System Architecture

The FPE debugging system operates at the signal handler level, intercepting hardware floating-point exceptions before they terminate the process. When enabled via the `FLAG_trap` configuration flag, the system installs a SIGFPE handler that captures exception context, diagnoses the issue, and optionally recovers by disabling the specific trap that triggered.

### Core Components

| Component | Purpose | Thread Safety |
|-----------|---------|---------------|
| `FLAG_trap` | Global flag to enable FPE trapping | Read-only after init |
| `llamafile_debug_op_index` | Thread-local operation index in graph | Thread-local |
| `llamafile_debug_graph` | Pointer to current GGML computation graph | Thread-local |
| `g_underflowed` | Atomic counter for underflow events | Atomic |
| `on_sigfpe()` | Signal handler for SIGFPE | Signal-safe |
| `recover()` | Architecture-specific FPU state recovery | Signal-safe |

```mermaid
graph TB
    subgraph "Configuration"
        FLAG_trap["FLAG_trap<br/>(global bool)"]
    end
    
    subgraph "Thread-Local Context"
        op_index["llamafile_debug_op_index<br/>(int)"]
        graph_ptr["llamafile_debug_graph<br/>(ggml_cgraph*)"]
        enabled["g_enabled<br/>(int counter)"]
    end
    
    subgraph "Signal Handler Infrastructure"
        setup["setup_sigfpe()<br/>Install SA_SIGINFO handler"]
        handler["on_sigfpe()<br/>SIGFPE handler"]
        recover_fn["recover(ucontext_t*, int)<br/>FPU state manipulation"]
    end
    
    subgraph "Diagnostic Output"
        print_graph["print_graph(FILE*, ggml_cgraph*)<br/>Dump graph to /tmp/cgraph.txt"]
        backtrace["ShowBacktrace(int, StackFrame*)<br/>Stack trace output"]
        terminal["TerminalBuddy<br/>TTY state management"]
    end
    
    subgraph "Enable/Disable Control"
        enable_fn["llamafile_trapping_enabled(int delta)<br/>feenableexcept/fedisableexcept"]
        restore_fn["llamafile_trapping_restore()<br/>Re-enable after library calls"]
    end
    
    FLAG_trap --> enable_fn
    enable_fn --> setup
    setup --> handler
    
    handler --> op_index
    handler --> graph_ptr
    handler --> recover_fn
    handler --> print_graph
    handler --> backtrace
    handler --> terminal
    
    restore_fn --> enabled
```

**FPE Debugging System Architecture**

Sources: [llamafile/debug.cpp:1-237]()

---

## Flash-Attention Helper Debugging (Issue #975)

A specialized debugging and optimization effort was implemented to handle performance issues in the CPU Flash-Attention (FA) path. On x86 hardware without `AVX512-FP16` (e.g., Skylake-X, Zen 4), the standard `ggml-cpu` FA path was found to be significantly slower than non-FA paths due to frequent `f16<->f32` round-trips.

### FA Optimization Dispatch

The `llamafile/sgemm.cpp` dispatcher provides optimized AVX-512F helpers that bypass the baseline AVX2 implementations in `ggml-cpu/ops.cpp`. These helpers are implemented in architecture-specific files and return `true` if the operation was handled by the optimized kernel, allowing the caller to fall back to generic code otherwise.

| Function | Implementation File | Purpose |
|----------|---------------------|---------|
| `llamafile_fa_vec_dot_f16_amd_avx512f` | [llamafile/fa_helpers_amd_avx512f.cpp:25-53]() | AVX-512F unrolled dot product for F16 using `_mm512_fmadd_ps` |
| `llamafile_fa_fp16_to_fp32_row_amd_avx512f` | [llamafile/fa_helpers_amd_avx512f.cpp:55-67]() | Vectorized F16 to F32 conversion using `_mm512_cvtph_ps` |
| `llamafile_fa_simd_gemm_amd_avx512f` | [llamafile/fa_simd_gemm_amd_avx512f.cpp:24-33]() | 4x4 tiled GEMM using 16-lane ZMM registers via `simd_gemm` |
| `llamafile_fa_simd_gemm_unsupported` | [llamafile/fa_helpers_unsupported.cpp:26-29]() | Fallback stub returning `false` for non-AVX512 hardware |

### Automatic Recovery Strategy

In `llama.cpp/src/llama-context.cpp`, llamafile implements a patch to automatically disable Flash Attention on CPU-only systems to prevent performance degradation unless explicitly requested by the user.

```mermaid
graph TD
    start["llama_context::sched_reserve()"]
    check_fa{"cparams.auto_fa && CPU-only?"}
    disable_fa["Set cparams.flash_attn = false<br/>Set cparams.auto_fa = false"]
    log_info["Log: FA set to disabled (CPU-only)"]
    proceed["Proceed with graph reservation"]

    start --> check_fa
    check_fa -->|Yes| disable_fa
    disable_fa --> log_info
    log_info --> proceed
    check_fa -->|No| proceed
```

**CPU Flash-Attention Safety Logic**

Sources: [llamafile/fa_helpers_amd_avx512f.cpp:1-71](), [llamafile/fa_simd_gemm_amd_avx512f.cpp:1-35](), [llamafile/fa_helpers_unsupported.cpp:1-31]()

---

## Exception Trapping and Detection

The system traps three classes of floating-point exceptions defined by the `TRAPS` macro:

- **FE_INVALID**: Invalid operations (NaN generation, sqrt of negative)
- **FE_DIVBYZERO**: Division by zero
- **FE_OVERFLOW**: Result exceeds representable range

### Trap Lifecycle

```mermaid
sequenceDiagram
    participant App as "Application Thread"
    participant Enable as "llamafile_trapping_enabled(+1)"
    participant FPU as "FPU Control Registers"
    participant Handler as "on_sigfpe()"
    participant Recovery as "recover()"
    
    App->>Enable: Enable FPE trapping
    Enable->>Enable: pthread_once(setup_sigfpe)
    Enable->>FPU: feenableexcept(TRAPS)<br/>Set FE_INVALID | FE_DIVBYZERO | FE_OVERFLOW
    FPU-->>Enable: Traps armed
    
    Note over App: Inference computation begins
    App->>App: Matrix multiplication
    App->>FPU: Invalid operation (e.g., 0/0)
    FPU->>Handler: Raise SIGFPE (si_code=FPE_FLTINV)
    
    Handler->>Handler: spinlock(&lock)<br/>Single-threaded dump
    Handler->>Handler: Extract llamafile_debug_op_index
    Handler->>Handler: Extract llamafile_debug_graph
    Handler->>Handler: tinyprint() error details
    Handler->>Handler: ShowBacktrace() from uc_mcontext.PC
    Handler->>Handler: print_graph() to /tmp/cgraph.txt
    
    Handler->>Recovery: recover(ctx, TRAPS)
    Recovery->>FPU: Disable traps in MXCSR/FPCR<br/>Clear exception flags
    Recovery-->>Handler: FPU state recovered
    
    Handler->>Handler: spunlock(&lock)
    Handler-->>App: Return from signal handler
    
    App->>App: Execution continues with traps disabled
```

**Exception Trapping and Recovery Flow**

Sources: [llamafile/debug.cpp:34](), [llamafile/debug.cpp:124-194](), [llamafile/debug.cpp:207-220]()

---

## Architecture-Specific Recovery

The `recover()` function manipulates FPU control registers to disable traps and clear exception flags, allowing execution to resume.

### x86_64 Recovery
On x86_64, the system manipulates the MXCSR register through the `fpregs` field of the signal context:
- `mxcsr |= (traps << 7)`: Set mask bits to disable traps.
- `mxcsr &= ~traps`: Clear exception flags.

### ARM64 Recovery
On ARM64, the system walks the `__reserved` area of the ucontext to locate the `fpsimd_context` (identified by `FPSIMD_MAGIC`), then:
- `fpcr &= ~(traps << 8)`: Disable trap enable bits in Control Register.
- `fpsr &= ~traps`: Clear exception flags in Status Register.

Sources: [llamafile/debug.cpp:100-122]()

---

## GGML Graph Dumping

When an FPE occurs and `llamafile_debug_graph` is non-NULL, the system dumps the entire GGML computation graph to `/tmp/cgraph.txt`.

### Graph Dump Format
The `print_graph()` function outputs each node in the graph:
` <index> <tensor_addr> <type>:<op>(<src0_type>:<src0_op>[<src0_addr>], ...)`

### Graph Dumping Process

```mermaid
flowchart TD
    START["on_sigfpe() invoked"]
    CHECK_GRAPH{"llamafile_debug_graph<br/>!= NULL?"}
    FORMAT_IDX["FormatInt32(location, idx)<br/>Convert op index to string"]
    PRINT_ERROR["tinyprint() error message<br/>Include operation name and index"]
    
    CHECK_ONCE{"once == false?<br/>(First exception only)"}
    BACKTRACE["ShowBacktrace(2, &sf)<br/>Print stack trace to stderr"]
    
    OPEN_FILE["FILE* f = fopen('/tmp/cgraph.txt', 'w')"]
    ITERATE["for (i = 0; i < g->n_nodes; ++i)"]
    DESCRIBE["describe_vertex(g->nodes[i])<br/>Get operation name"]
    PRINT_NODE["fprintf() node info"]
    CLOSE_FILE["fclose(f)"]
    
    START --> CHECK_GRAPH
    CHECK_GRAPH -->|Yes| FORMAT_IDX
    CHECK_GRAPH -->|No| FORMAT_PC["FormatHex64(location, PC)"]
    FORMAT_IDX --> PRINT_ERROR
    PRINT_ERROR --> CHECK_ONCE
    CHECK_ONCE -->|Yes| BACKTRACE
    BACKTRACE --> OPEN_FILE
    OPEN_FILE --> ITERATE
    ITERATE --> DESCRIBE
    DESCRIBE --> PRINT_NODE
    PRINT_NODE --> ITERATE
    ITERATE --> CLOSE_FILE
```

Sources: [llamafile/debug.cpp:76-96](), [llamafile/debug.cpp:165-190]()

---

## Underflow Monitoring

Underflow exceptions (`FPE_FLTUND`) are common during quantized inference and do not typically indicate bugs. Instead of dumping diagnostics, the system displays a visual "check engine light" on the terminal using ANSI escape sequences (`UNDERFLOW_ALARM`).

### Underflow Handling Logic
The atomic `g_underflowed` variable tracks the last underflow timestamp across all threads, ensuring the alarm doesn't flicker excessively (minimum `UNDERFLOW_DELAY` of 2ms).

Sources: [llamafile/debug.cpp:35-37](), [llamafile/debug.cpp:131-140]()

---

## Regression Testing

Numerical-equivalence tests for the optimized Flash-Attention helpers are provided in `tests/fa_helpers_test.cpp`. These tests compare the optimized AVX-512 kernels against `ggml_vec_dot_f16` and `ggml_fp16_to_fp32_row` reference implementations.

| Test Case | Code Reference | Purpose |
|-----------|----------------|---------|
| `fp16_to_fp32_row_normal_inputs` | [tests/fa_helpers_test.cpp:160-181]() | Validates bit-identical conversion for normal f16 values. |
| `fp16_to_fp32_row_edge_values` | [tests/fa_helpers_test.cpp:183-203]() | Validates handling of ±0, ±INF, denormals, and NaN. |
| `vec_dot_f16` | [tests/fa_helpers_test.cpp:205-231]() | Validates dot product within ULP tolerance using `vec_dot_tol`. |

The test suite uses `ASSERT_BITEQ_F32` [tests/fa_helpers_test.cpp:87-102]() for bitwise comparisons and `ASSERT_NEAR_F32` [tests/fa_helpers_test.cpp:104-118]() for reductions where floating-point summation order might vary between SIMD widths.

Sources: [tests/fa_helpers_test.cpp:1-231]()

---

# Page: Performance Monitoring

# Performance Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/check_cpu.c](llamafile/check_cpu.c)

</details>



## Purpose and Scope

This document describes llamafile's performance monitoring and resource management systems. These systems prevent performance degradation through intelligent CPU core allocation, thermal throttling prevention, and mandatory architecture verification. The primary components are:

- **Core Management**: Thread-aware CPU core allocation to prevent oversubscription.
- **Temperature Monitoring**: Thermal governance for benchmark stability.
- **CPU Feature Verification**: Early-stage validation of hardware capabilities to prevent illegal instruction crashes via `llamafile_check_cpu()`.
- **CPU Description**: Runtime identification of the host processor and its utilized SIMD capabilities.

For general debugging and diagnostics beyond performance monitoring, see [11.1 Floating-Point Exception Debugging](). For HTTP server performance and slot management, see [5.4 Slot Management]().

---

## CPU Feature Verification

Before execution begins, llamafile performs a mandatory check of the host CPU's capabilities. This prevents the application from crashing with a `SIGILL` (Illegal Instruction) if it was compiled for a higher microarchitecture than the host provides.

### Implementation and Data Flow

The check is implemented as a high-priority constructor that runs before `main()` and before C++ global objects are initialized. The function `llamafile_check_cpu()` is provided as a linker hook to ensure the constructor in `check_cpu.c` is included in the final binary.

```mermaid
graph TD
    subgraph "Initialization Sequence"
        START["Process Start"]
        CONS["llamafile_actually_check_cpu()<br/>__attribute__((constructor(101)))"]
        MAIN["main()"]
    end

    subgraph "Feature Validation"
        X86_NEED["X86_NEED(FEATURE)"]
        X86_CHECK["X86_CHECK(FEATURE)"]
        FATAL["on_missing_feature(name)"]
    end

    START --> CONS
    CONS --> X86_NEED
    X86_NEED --> X86_CHECK
    X86_CHECK -- "Missing" --> FATAL
    X86_CHECK -- "Present" --> MAIN
    FATAL --> EXIT["_Exit(1)"]
```

**Sources:** [llamafile/check_cpu.c:30-32](), [llamafile/check_cpu.c:50-78]()

### Verified Instruction Sets
The system checks for the following features if they were required at build time (detected via `X86_NEED` macros):
- **SIMD Extensions**: SSE3, SSSE3, AVX, AVX2, AVX512F, AVX512VBMI. [llamafile/check_cpu.c:51-74]()
- **Math Accelerators**: FMA (Fused Multiply-Add), F16C (Half-precision conversion), AVX512_VNNI (Vector Neural Network Instructions). [llamafile/check_cpu.c:63-77]()

If a required feature is missing, `on_missing_feature` prints a diagnostic message suggesting compatible hardware (e.g., Intel post-2013 or AMD post-2017 for AVX2) and terminates the process immediately via `_Exit(1)`. [llamafile/check_cpu.c:34-45]()

---

## CPU Identification and Capability Reporting

The `llamafile_describe_cpu()` function provides a human-readable string identifying the host processor and the specific math kernels currently in use. This is used in logs and benchmarking headers to ensure results are contextually accurate.

### Host Identification Logic

The function uses architecture-specific methods to extract the CPU model name:
- **x86_64**: Uses the `cpuid` instruction with leaves `0x80000002` through `0x80000004` to retrieve the processor brand string. [llamafile/compute.cpp:48-59]()
- **ARM/Linux**: Parses `/proc/cpuinfo` for the "model name" or "Model" fields. [llamafile/compute.cpp:61-82]()

### Feature Annotation

The model string is appended with the specific compute capabilities being utilized:
1. **SGEMM Kernel**: Appends the name of the active TinyBLAS kernel (e.g., `(AVX2)`, `(AVX512F)`) via `llamafile_sgemm_name()`. [llamafile/compute.cpp:89-95]()
2. **Fallback Detection**: 
    - On x86, it uses `__cpu_march` to identify the microarchitecture subtype. [llamafile/compute.cpp:98-105]()
    - On ARM, it uses `getauxval(AT_HWCAP)` to detect specific features like `+fp16` (ASIMDHP) or `+dotprod` (ASIMDDP). [llamafile/compute.cpp:108-119]()

**Sources:** [llamafile/compute.cpp:45-124](), [llamafile/compute.h:21-21]()

---

## Core Management System

The `CoreManager` class coordinates CPU core allocation across multiple threads to prevent resource contention. It ensures that threads do not oversubscribe available CPU cores, which would degrade performance through excessive context switching.

### Architecture

```mermaid
graph TB
    subgraph "Global State"
        GLOBAL["g_core_manager<br/>(CoreManager instance)"]
        TOTAL["total_<br/>(from cpu_get_num_math())"]
        USED["used_<br/>(currently allocated cores)"]
    end
    
    subgraph "Synchronization"
        MUTEX["mu_<br/>(pthread_mutex_t)"]
        CONDVAR["cv_<br/>(pthread_cond_t)"]
    end
    
    subgraph "Thread Logic"
        T_ACQ["CoreManager::acquire(need, greed)"]
        T_REL["CoreManager::release(count)"]
    end
    
    GLOBAL --> TOTAL
    GLOBAL --> USED
    GLOBAL --> MUTEX
    GLOBAL --> CONDVAR
    
    T_ACQ --> MUTEX
    T_ACQ --> USED
    T_REL --> MUTEX
    T_REL --> CONDVAR
```

**Sources:** [llamafile/core_manager.cpp:1-85](), [llamafile/core_manager.h:1-35]()

### Core Allocation API

The `CoreManager` provides a two-parameter acquisition interface:

| Function | Parameters | Purpose |
|----------|-----------|---------|
| `acquire(need, greed)` | `need`: minimum cores required<br/>`greed`: maximum cores desired | Acquires CPU cores, blocking until `need` is satisfied, then opportunistically taking up to `greed`. |
| `release(count)` | `count`: number of cores to return | Returns cores to the pool and signals waiting threads. |

The `acquire` method implements a two-phase strategy:
1. **Blocking Phase**: Acquires cores until `need` is satisfied, blocking on a condition variable if insufficient cores are available. [llamafile/core_manager.cpp:45-56]()
2. **Opportunistic Phase**: Attempts to acquire additional cores up to `greed` using non-blocking `pthread_mutex_trylock`. [llamafile/core_manager.cpp:58-69]()

**Sources:** [llamafile/core_manager.cpp:38-70]()

---

## Temperature Monitoring and Thermal Governance

The temperature monitoring system prevents thermal throttling during benchmarks by waiting for the CPU temperature to drop below a configured threshold before proceeding.

### Thermal Governance Flow

```mermaid
graph TB
    subgraph "Input Sources"
        ENV_FILE["LLAMAFILE_TEMPERATURE_FILE"]
        ENV_MAX["LLAMAFILE_TEMPERATURE_MAX"]
    end
    
    subgraph "Governance Loop"
        GOVERN["llamafile_govern()"]
        READ["llamafile_read_temperature()"]
        COMPARE{"Temp > Max?"}
        SLEEP["usleep(delay)"]
        BACKOFF["Exponential Backoff"]
    end
    
    ENV_FILE --> READ
    ENV_MAX --> COMPARE
    GOVERN --> READ
    READ --> COMPARE
    COMPARE -- "Yes" --> SLEEP
    SLEEP --> BACKOFF
    BACKOFF --> READ
    COMPARE -- "No" --> EXIT["Proceed with Work"]
```

**Sources:** [llamafile/govern.cpp:1-86]()

### Configuration and Reading

The system is controlled via environment variables:
- `LLAMAFILE_TEMPERATURE_FILE`: Path to a Linux sysfs temperature sensor (e.g., `/sys/class/hwmon/hwmon3/temp1_input`). [llamafile/govern.cpp:43]()
- `LLAMAFILE_TEMPERATURE_MAX`: Maximum threshold in millidegrees Celsius (e.g., `60000` for 60°C). [llamafile/govern.cpp:33]()

The `llamafile_read_temperature()` function performs a raw read of the sysfs file and converts the string to an integer. [llamafile/govern.cpp:42-55]()

### Governance Loop and Backoff

The `llamafile_govern()` function implements an exponential backoff to minimize polling overhead. The delay starts at 1 microsecond and doubles per iteration until it reaches a cap of 16,384 microseconds. [llamafile/govern.cpp:71-85]()

**Sources:** [llamafile/govern.cpp:71-85]()

---

## Integration Summary

| System | Code Entity | Trigger Point |
|--------|-------------|---------------|
| **CPU Check** | `llamafile_actually_check_cpu` | Process startup (constructor 101). [llamafile/check_cpu.c:50]() |
| **CPU Description** | `llamafile_describe_cpu` | Model loading/Benchmark initialization. [llamafile/compute.cpp:45]() |
| **Core Mgmt** | `g_core_manager` | Thread pool task distribution. [llamafile/core_manager.cpp:24]() |
| **Thermal** | `llamafile_govern` | Before starting a benchmark iteration. [llamafile/govern.cpp:71]() |

**Sources:** [llamafile/check_cpu.c:50](), [llamafile/compute.cpp:45](), [llamafile/core_manager.cpp:24](), [llamafile/govern.cpp:71]()

---

# Page: LocalScore Benchmarking

# LocalScore Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [localscore/README.md](localscore/README.md)
- [localscore/ascii_digits.h](localscore/ascii_digits.h)
- [localscore/cmd.cpp](localscore/cmd.cpp)
- [localscore/cmd.h](localscore/cmd.h)
- [localscore/localscore.cpp](localscore/localscore.cpp)
- [localscore/system.cpp](localscore/system.cpp)
- [localscore/utils.h](localscore/utils.h)

</details>



LocalScore is an open-source benchmarking tool integrated into the llamafile ecosystem, designed to measure the performance of Large Language Models (LLMs) on specific hardware configurations [localscore/README.md:1-3](). It provides standardized metrics for prompt processing and text generation, enabling users to evaluate their hardware's efficiency and optionally contribute to a global public database at [localscore.ai](https://localscore.ai) [localscore/README.md:5-6]().

### Overview of Capabilities

LocalScore automates the process of loading a model, performing a warmup run to stabilize hardware states, and executing multiple iterations of inference to gather statistically significant performance data [localscore/localscore.cpp:134-174]().

*   **Standardized Metrics**: Measures Prompt Processing (TPS), Generation Speed (TPS), and Time to First Token (TTFT) [localscore/README.md:26-30]().
*   **Hardware Detection**: Automatically identifies CPU architectures, GPU models, RAM capacity, and OS kernel details [localscore/system.cpp:178-205]().
*   **Multi-Backend Support**: Leverages llamafile's compute backends, supporting CPU, NVIDIA (CUDA), AMD (ROCm), and Apple Silicon (Metal) [localscore/README.md:20-21]().
*   **Result Submission**: Provides an optional pipeline to submit JSON-formatted benchmark results to a central leaderboard [localscore/localscore.cpp:176-220]().

### High-Level Architecture

The benchmarking system is built as a specialized CLI wrapper around the `llama.cpp` and `llamafile` core libraries. It uses a `cmd_params` structure to manage benchmark-specific configurations like repetition counts and output formats [localscore/cmd.h:10-38]().

#### System Entity Mapping
The following diagram illustrates how LocalScore components map to specific code entities and how they interact with the underlying llamafile infrastructure.

**LocalScore System Components**
```mermaid
graph TD
    subgraph "LocalScore_CLI_Space"
        A["main()_localscore.cpp"] --> B["parse_cmd_params()_cmd.cpp"]
        B --> C["cmd_params_cmd.h"]
        A --> D["get_sys_info()_system.cpp"]
        A --> E["warmup_run()_localscore.cpp"]
        A --> F["benchmark_run()_benchmark.cpp"]
    end

    subgraph "Core_Inference_Space"
        F --> G["llama_decode()_llama.h"]
        F --> H["llama_kv_cache_clear()_llama.h"]
        E --> G
    end

    subgraph "Reporting_Space"
        F --> I["printer_printer.h"]
        I --> J["console_printer_printer.h"]
        I --> K["json_printer_printer.h"]
        A --> L["submitBenchmarkResults()_localscore.cpp"]
    end
    
    C -- "to_llama_mparams()" --> M["llama_model_params"]
    C -- "to_llama_cparams()" --> N["llama_context_params"]
```
Sources: [localscore/localscore.cpp:134-174](), [localscore/cmd.cpp:34-68](), [localscore/system.cpp:178-195](), [localscore/cmd.h:10-38]()

### Benchmark Metrics and Scoring

LocalScore evaluates hardware using a composite "LocalScore" value. This score is calculated as the geometric mean of three primary metrics: Prompt Tokens Per Second (TPS), Generation TPS, and the inverse of Time to First Token (TTFT) [localscore/README.md:32-34]().

The tool supports various execution modes to ensure reliability:
*   **Standard**: Single run for quick checks [localscore/cmd.cpp:27]().
*   **Extended**: 4 repetitions (`--extended`) [localscore/cmd.cpp:136-137]().
*   **Long**: 16 repetitions (`--long`) [localscore/cmd.cpp:138-139]().

The utility functions in `utils.h` provide the mathematical foundation for these calculations, including `utils::avg` for mean performance and `utils::stdev` for measuring variance across repetitions [localscore/utils.h:61-79]().

For detailed information on the scoring formula, statistical methods, and output formats (CSV, JSON, Markdown), see **[Benchmark Metrics and Scoring](#12.1)**.

Sources: [localscore/README.md:32-34](), [localscore/utils.h:61-79](), [localscore/cmd.cpp:136-144]()

### Hardware Detection and Result Submission

Before running tests, LocalScore performs deep inspection of the host system. It uses `cpuid` on x86_64 systems to identify CPU manufacturers and models [localscore/system.cpp:21-56]() and queries system-specific APIs (like `sysctlbyname` on macOS or `/proc/cpuinfo` on Linux) to determine core counts and architecture features [localscore/system.cpp:74-124]().

**Hardware Data Flow**
```mermaid
graph LR
    subgraph "Detection_Logic"
        CPUID["cpuid()_system.cpp"]
        SYS["sysinfo()_system.cpp"]
        GPU["get_gpu_info()_localscore.cpp"]
    end

    subgraph "Data_Structure"
        SI["SystemInfo_struct_system.h"]
    end

    subgraph "External_Integration"
        JS["jt::Json_json.h"]
        WEB["localscore.ai/api/results"]
    end

    CPUID --> SI
    SYS --> SI
    GPU --> SI
    SI --> JS
    JS -- "POST_request" --> WEB
```
Sources: [localscore/system.cpp:21-56](), [localscore/system.cpp:169-177](), [localscore/localscore.cpp:204-208]()

Users can choose to submit these results to the public database. The submission process includes a privacy-conscious sanitization step using `utils::sanitize_string` that ensures only non-personally identifiable information (CPU/GPU specs, RAM, and performance) is uploaded [localscore/localscore.cpp:176-186](), [localscore/README.md:149-157](), [localscore/utils.h:168-175]().

For details on GPU backend selection, power sampling, and the submission API, see **[Hardware Detection and Result Submission](#12.2)**.

### Execution Modes
LocalScore can be executed in several ways depending on the user's environment:
1.  **Standalone**: Running the `localscore` binary with a GGUF model path via `-m` or `--model` [localscore/README.md:61-62]().
2.  **Llamafile Integration**: Using the `--bench` flag on any llamafile (v0.9.2+) [localscore/README.md:71-83]().
3.  **Direct Build**: Building from source within the llamafile repository using the standard build instructions [localscore/README.md:45]().

The tool also provides visual feedback using ASCII art for scores and logos [localscore/ascii_digits.h:18-60]() and supports terminal colorization based on environment variables [localscore/utils.h:189-202]().

Sources: [localscore/README.md:47-107](), [localscore/localscore.cpp:130-132](), [localscore/cmd.cpp:70-155](), [localscore/ascii_digits.h:54-60]()

---

# Page: Benchmark Metrics and Scoring

# Benchmark Metrics and Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [localscore/ascii_digits.h](localscore/ascii_digits.h)
- [localscore/cmd.cpp](localscore/cmd.cpp)
- [localscore/cmd.h](localscore/cmd.h)
- [localscore/localscore.cpp](localscore/localscore.cpp)
- [localscore/system.cpp](localscore/system.cpp)
- [localscore/utils.h](localscore/utils.h)

</details>



The `LocalScore` tool is a specialized benchmarking utility within the llamafile ecosystem designed to measure and quantify Large Language Model (LLM) performance across different hardware configurations. It focuses on three primary dimensions of inference: prompt processing speed, token generation speed, and responsiveness (latency). The tool calculates a unified "LocalScore" to facilitate objective comparisons between different systems and model architectures.

### LocalScore Formula and Metrics

The performance of an LLM is reduced to a single scalar value, the **LocalScore**, which represents the geometric mean of three key performance indicators (KPIs). Using a geometric mean ensures that a significant deficiency in any one metric heavily penalizes the overall score, preventing a system from appearing performant if it is, for example, extremely fast at generation but takes minutes to start (high TTFT).

The score is calculated as follows:
$$\text{LocalScore} = \sqrt[3]{\text{Prompt TPS} \times \text{Generation TPS} \times \frac{1000}{\text{TTFT}}}$$

| Metric | Definition | Implementation Detail |
| :--- | :--- | :--- |
| **Prompt TPS** | Tokens Per Second during the initial prompt ingestion phase. | Measures the speed of filling the KV cache [localscore/localscore.cpp:147-158](). |
| **Generation TPS** | Tokens Per Second during the autoregressive decoding phase. | Measures how quickly the model predicts subsequent tokens [localscore/localscore.cpp:165-169](). |
| **TTFT** | Time To First Token (in milliseconds). | The latency between the end of prompt processing and the arrival of the first generated token. |

Sources: [localscore/localscore.cpp:55-69](), [localscore/localscore.cpp:134-174]()

### Benchmark Methodology

The benchmarking process follows a strict lifecycle to ensure results are reproducible and not influenced by cold-start penalties or hardware thermal throttling.

#### 1. Initialization and Warmup
Before recording metrics, the system performs a `warmup_run` [localscore/localscore.cpp:134-174](). This function initializes the `llama_context` and performs a full pass of prompt decoding and token generation using random tokens from the model's vocabulary. This ensures that memory is paged in, GPU kernels are compiled/loaded, and the hardware has reached a stable operating state.

#### 2. Execution Flow
The benchmark execution is managed through `cmd_params`, which defines the workload (batch sizes, thread counts, and GPU offloading). The parameters are parsed via `parse_cmd_params` [localscore/cmd.cpp:70-176]().

Title: LocalScore Execution Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User CLI Command"]
    end

    subgraph "Code Entity Space"
        Main["main() in localscore.cpp"]
        Parser["parse_cmd_params()"]
        Warmup["warmup_run()"]
        Model["llama_model_load_from_file()"]
        Context["llama_new_context_with_model()"]
        Decode["llama_decode()"]
        Sync["llama_synchronize()"]
    end

    User -->|"Invokes"| Main
    Main -->|"Configures"| Parser
    Parser -->|"Returns"| Params["cmd_params"]
    Main -->|"Loads"| Model
    Main -->|"Initializes"| Context
    Main -->|"Executes"| Warmup
    Warmup -->|"Pre-fill Cache"| Decode
    Warmup -->|"Wait for Compute"| Sync
    Main -->|"Loop N Reps"| Decode
```
Sources: [localscore/localscore.cpp:134-174](), [localscore/cmd.cpp:70-176](), [localscore/cmd.h:10-38]()

### Repetition Modes

To improve statistical significance, `LocalScore` supports multiple repetition modes. These modes control the `reps` variable in `cmd_params`, which determines how many times the inference test is cycled before averaging the results.

| Flag | Mode | Repetitions (`reps`) | Purpose |
| :--- | :--- | :--- | :--- |
| (Default) | Standard | 1 | Quick verification of system capability [localscore/cmd.cpp:27](). |
| `--extended` | Extended | 4 | Balanced measurement for stable environments [localscore/cmd.cpp:136-137](). |
| `--long` | Long | 16 | Stress testing and identifying thermal throttling issues [localscore/cmd.cpp:138-139](). |

The `utils::avg` and `utils::stdev` functions are used to calculate the mean and standard deviation across these repetitions to ensure data integrity [localscore/utils.h:60-79]().

Sources: [localscore/cmd.cpp:136-144](), [localscore/utils.h:60-79]()

### Output Formats

Benchmark results can be exported in several formats to facilitate either human reading or automated data processing. This is controlled by the `output_format` member of the `cmd_params` struct [localscore/cmd.h:33]().

*   **CONSOLE (Default):** Prints a formatted table to the terminal. If the terminal supports ANSI and `NO_COLOR` is not set [localscore/utils.h:189-195](), it uses the `utils::color_str` helper for syntax highlighting [localscore/utils.h:197-202]() and the `ascii_display::printLargeNumber` function for visual impact [localscore/ascii_digits.h:18-52]().
*   **CSV:** Generates a comma-separated values list suitable for import into spreadsheet software [localscore/cmd.h:7]().
*   **JSON:** Produces a structured JSON object via the `jt::Json` library [localscore/localscore.cpp:53](). This format includes comprehensive metadata including `SystemInfo` (CPU, RAM, Kernel) and `RuntimeInfo` (llamafile version, commit hash).

Title: Data Flow to Output Formatters
```mermaid
graph LR
    subgraph "Data Entities"
        TI["test struct (Metrics)"]
        SI["SystemInfo (Hardware)"]
        RI["RuntimeInfo (Software)"]
    end

    subgraph "Logic Entities"
        Printer["printer class"]
        CPrint["console_printer"]
        JPrint["json_printer"]
    end

    TI & SI & RI --> Printer
    Printer -->|"Inherits"| CPrint
    Printer -->|"Inherits"| JPrint
    CPrint -->|"Output"| Terminal["Stdout (ANSI/Markdown)"]
    JPrint -->|"Output"| File["results.json"]
```
Sources: [localscore/cmd.h:7-8](), [localscore/localscore.cpp:81-118](), [localscore/utils.h:189-202](), [localscore/ascii_digits.h:18-52]()

### Implementation Details

#### Metric Calculation
The system uses `utils::get_time_ns()` to capture high-resolution timestamps before and after inference calls to ensure microsecond precision [localscore/utils.h:22-25]().

#### System Information Integration
The `get_sys_info` function populates the benchmark report with hardware context [localscore/system.cpp:178-206](). On x86 systems, it uses the `cpuid` instruction to determine the specific CPU architecture and manufacturer (e.g., "AuthenticAMD" or "GenuineIntel") [localscore/system.cpp:21-56](). On macOS (XNU), it utilizes `sysctlbyname` to extract brand strings and core counts (Performance vs Efficiency cores) [localscore/system.cpp:98-124]().

#### Live Updates
For interactive console output, the `update_t_gen_column` function runs in a separate thread to provide real-time updates of the generation speed as tokens are produced, using ANSI escape codes to overwrite the current line [localscore/localscore.cpp:81-118]().

#### Result Submission
Users can optionally submit their scores to `https://localscore.ai`. The tool prompts for confirmation unless the `--send-results` or `--no-send-results` flags are provided [localscore/localscore.cpp:176-213](). Submissions are sent via a POST request containing a JSON payload with system and performance data [localscore/localscore.cpp:204-206]().

Sources: [localscore/utils.h:22-25](), [localscore/system.cpp:178-206](), [localscore/system.cpp:21-56](), [localscore/localscore.cpp:81-118](), [localscore/localscore.cpp:176-213]()

---

# Page: Hardware Detection and Result Submission

# Hardware Detection and Result Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [localscore/README.md](localscore/README.md)
- [localscore/localscore.cpp](localscore/localscore.cpp)
- [localscore/system.cpp](localscore/system.cpp)
- [localscore/utils.h](localscore/utils.h)

</details>



The llamafile project includes sophisticated mechanisms for identifying host hardware capabilities and optionally sharing performance benchmarks with the community. This system encompasses runtime detection of CPU and GPU architectures, power consumption sampling, and a submission pipeline to the [localscore.ai](https://www.localscore.ai) public database.

## Hardware Detection Architecture

Hardware detection is performed at runtime to ensure that the "Actually Portable Executable" (APE) format can select the optimal compute kernels for the specific machine it is executing on. This process involves identifying the CPU instruction set, the presence of discrete GPUs (NVIDIA, AMD, or Apple Silicon), and available system memory.

### CPU Feature Discovery
For x86_64 systems, llamafile uses the `cpuid` instruction to identify the manufacturer and supported SIMD extensions [localscore/system.cpp:21-56](). It specifically extracts the CPU brand string by querying leaves `0x80000002` through `0x80000004` [localscore/system.cpp:66-72](). On macOS, it utilizes `sysctlbyname` to extract the processor brand string (`machdep.cpu.brand_string`) and the count of performance vs. efficiency cores using `hw.perflevel0.logicalcpu` and `hw.perflevel1.logicalcpu` [localscore/system.cpp:98-124](). On Linux systems where `cpuid` might not be the primary source (like ARM), it parses `/proc/cpuinfo` for "model name" [localscore/system.cpp:74-97]().

### GPU Backend Selection
The GPU detection logic is controlled via `FLAG_gpu` (defaulting to `LLAMAFILE_GPU_AUTO`) [localscore/localscore.cpp:130-132](). The system attempts to identify available accelerators and can be manually overridden via the CLI [localscore/cmd.cpp:103-114](). Specific vendor probing is handled by `nvml.cpp` for NVIDIA, `rsmi.cpp` for AMD, and `apple.cpp` for Apple Silicon (Metal).

### System Information Flow
The following diagram illustrates how raw hardware data is aggregated into the `SystemInfo` and `RuntimeInfo` structures used for benchmarking and reporting.

**Diagram: Hardware Information Aggregation**
```mermaid
graph TD
    subgraph "Hardware_Probing_Space"
        A["cpuid_instruction"] -- "Manufacturer/Brand" --> D["get_cpu_info()"]
        B["sysctlbyname_XNU"] -- "P/E_Core_Counts" --> D
        C["proc_cpuinfo_Linux"] -- "Model_Name" --> D
        E["sysinfo_struct"] -- "totalram" --> F["get_mem_gb()"]
    end

    subgraph "Code_Entity_Space"
        D --> G["SystemInfo_struct"]
        F --> G
        H["uname_syscall"] -- "sysname/machine" --> G
        K["LLAMAFILE_VERSION_STRING"] --> L["RuntimeInfo_struct"]
        M["LLAMA_COMMIT"] --> L
    end

    subgraph "Execution_Space"
        G --> I["get_sys_info()"]
        L --> N["get_runtime_info()"]
        I --> J["submitBenchmarkResults()"]
        N --> J
    end
```
Sources: [localscore/system.cpp:58-153](), [localscore/system.cpp:155-167](), [localscore/system.cpp:169-176](), [localscore/system.cpp:178-206](), [localscore/localscore.cpp:176-216]()

## LocalScore Result Submission

The LocalScore utility (`localscore.cpp`) benchmarks the hardware and provides an optional path to submit these results to the `localscore.ai` public database.

### Submission Workflow
1.  **Warmup**: Before benchmarking, `warmup_run` processes a random token sequence to stabilize clock speeds, fill KV caches, and synchronize the context [localscore/localscore.cpp:134-174]().
2.  **Execution**: The benchmark runs for a specified number of repetitions (`--reps`), which can be set to standard (1), extended (4), or long (16) modes [localscore/cmd.cpp:136-144]().
3.  **User Consent**: By default, the system prompts the user via `getUserConfirmation()` before sending data unless `params.send_results` is explicitly set to `SEND_YES` [localscore/localscore.cpp:120-128](), [localscore/localscore.cpp:178-182]().
4.  **Payload Generation**: System metadata and performance metrics are serialized into a JSON object using the `jt::Json` library [localscore/localscore.cpp:53](), [localscore/localscore.cpp:189-210]().
5.  **HTTP POST**: The payload is sent to `https://www.localscore.ai/api/results` via the `POST()` function defined in `http.h` [localscore/localscore.cpp:55](), [localscore/localscore.cpp:204-206](). The system implements a retry loop with exponential backoff (up to 3 attempts) [localscore/localscore.cpp:195-201]().

**Diagram: Benchmark Submission Pipeline**
```mermaid
sequenceDiagram
    participant U as "User_CLI"
    participant B as "localscore.cpp"
    participant S as "system.cpp"
    participant H as "http.cpp_POST()"
    participant D as "localscore.ai_API"

    U->>B: "Run_Benchmark"
    B->>S: "get_sys_info()"
    S-->>B: "SystemInfo_(CPU,_RAM,_OS)"
    B->>B: "warmup_run()"
    B->>B: "Execute_Inference_Loop"
    Note over B: "Calculate_TPS_&_TTFT"
    B->>U: "getUserConfirmation()"
    U-->>B: "'y'_/_'yes'"
    B->>H: "POST('/api/results',_req_payload)"
    H->>D: "HTTP_Request"
    D-->>H: "200_OK"
    H-->>B: "Response_Body"
    B->>U: "Print_Success_Status"
```
Sources: [localscore/localscore.cpp:120-128](), [localscore/localscore.cpp:134-174](), [localscore/localscore.cpp:176-216](), [localscore/cmd.cpp:132-135](), [localscore/localscore.cpp:30]()

## Power Sampling
The system includes a `PowerSampler` class defined in `powersampler.cpp` to monitor energy consumption during inference. This is integrated into the benchmark loop to provide efficiency metrics (tokens per joule) when hardware sensors are accessible.

## Command Line Configuration

Hardware detection and submission behavior are tuned via flags parsed by `parse_cmd_params` [localscore/cmd.cpp:70-176]().

| Flag | Effect | Code Pointer |
| :--- | :--- | :--- |
| `-c`, `--cpu` | Disables GPU detection; sets `FLAG_gpu` to `LLAMAFILE_GPU_DISABLE`. | [localscore/cmd.cpp:100-102]() |
| `-g`, `--gpu` | Manually selects backend (auto, amd, apple, nvidia, disabled). | [localscore/cmd.cpp:103-114]() |
| `--list-gpus` | Probes hardware and lists available accelerators. | [localscore/cmd.cpp:95-99]() |
| `-y`, `--send-results` | Sets `send_results` mode to `SEND_YES` (auto-submit). | [localscore/cmd.cpp:132-133]() |
| `-n`, `--no-send-results` | Sets `send_results` mode to `SEND_NO` (skip submission). | [localscore/cmd.cpp:134-135]() |
| `--reps` | Manually sets the number of benchmark repetitions. | [localscore/cmd.cpp:140-144]() |
| `--output` | Sets format to `csv`, `json`, or `md` (markdown). | [localscore/cmd.cpp:115-127]() |

### Utility Functions
The `localscore/utils.h` header provides helper functions for data processing during detection and submission:
*   `utils::exec()`: Executes shell commands using `popen` and captures output [localscore/utils.h:81-92]().
*   `utils::avg()` and `utils::stdev()`: Calculate arithmetic mean and standard deviation for benchmark repetitions [localscore/utils.h:61-79]().
*   `utils::round_to_decimal()`: Rounds double values to specified precision for formatting [localscore/utils.h:184-187]().
*   `utils::sanitize_string()`: Ensures hardware strings contain only printable ASCII [localscore/utils.h:168-175]().
*   `utils::get_time_ns()`: Provides high-resolution timestamps using `std::chrono` [localscore/utils.h:22-25]().

Sources: [localscore/cmd.cpp:70-176](), [localscore/cmd.h:7-38](), [localscore/utils.h:20-204](), [localscore/localscore.cpp:31-37]()

---

# Page: Developer Workflow

# Developer Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/editorconfig.yml](.github/workflows/editorconfig.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/pages-redirect.yml](.github/workflows/pages-redirect.yml)
- [.github/workflows/update-llama-cpp.yml](.github/workflows/update-llama-cpp.yml)
- [.llamafile_plugin/.claude-plugin/marketplace.json](.llamafile_plugin/.claude-plugin/marketplace.json)
- [.llamafile_plugin/.claude-plugin/plugin.json](.llamafile_plugin/.claude-plugin/plugin.json)
- [docs/commands/verify-clean.md](docs/commands/verify-clean.md)
- [docs/skills/llamafile/development.md](docs/skills/llamafile/development.md)
- [docs/skills/llamafile/update_llamacpp.md](docs/skills/llamafile/update_llamacpp.md)
- [llama.cpp.patches/apply-patches.sh](llama.cpp.patches/apply-patches.sh)

</details>



The llamafile project employs a specialized developer workflow designed to maintain high-performance AI inference engines while ensuring cross-platform compatibility via Cosmopolitan Libc. This workflow centers on a patch-based management system for submodules, a robust CI/CD pipeline, and AI-assisted development tools.

## Submodule and Patch Management

Llamafile does not modify upstream projects like `llama.cpp`, `whisper.cpp`, or `stable-diffusion.cpp` directly in the main tree. Instead, it maintains a **patch-based workflow** where modifications are stored as `.patch` files and applied during the build process.

### The Patch Cycle
1.  **In-place Editing**: Developers make changes directly within the submodule directories, such as `llama.cpp/` [docs/skills/llamafile/development.md:62-70]().
2.  **Verification**: Changes are proven through builds and testing before generating patches [docs/skills/llamafile/update_llamacpp.md:32-33]().
3.  **Generation**: The `tools/generate_patches.sh` script (wrapped by the `llamafile:generate-patches` skill) captures edits into the respective `.patches/` directory [docs/skills/llamafile/development.md:75-82]().
4.  **Round-trip Validation**: The `make reset-repo` and `make setup` targets ensure the repository can be restored and patches applied successfully from a clean slate [docs/commands/verify-clean.md:7-12]().

For a deep dive into this process, see [Patch Management and Submodule Updates](#13.2).

### Component Integration Diagram
This diagram illustrates how the llamafile build system bridges the gap between upstream submodule code and the final "Actually Portable Executable" (APE) via the patch system.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Feature_Request"["Feature Request"] --> "Edit_Submodule"["Edit Submodule"]
        "Upstream_Update"["Upstream Update"] --> "Reconcile_Patches"["Reconcile Patches"]
    end

    subgraph "Code Entity Space"
        "Edit_Submodule" --> SubCode["llama.cpp/src/"]
        SubCode --> GenPatches["tools/generate_patches.sh"]
        GenPatches --> PatchFiles["llama.cpp.patches/patches/*.patch"]
        
        "make_setup"["make setup"] --> ApplyPatches["llama.cpp.patches/apply-patches.sh"]
        ApplyPatches --> SubCode
        
        SubCode --> CosmoCC["cosmocc (Cosmopolitan Toolchain)"]
        CosmoCC --> APE["o/$(MODE)/llamafile/llamafile (APE Binary)"]
    end
```
Sources: [docs/skills/llamafile/development.md:40-59](), [docs/skills/llamafile/development.md:75-82](), [docs/commands/verify-clean.md:33-38](), [llama.cpp.patches/apply-patches.sh:1-22]()

## CI/CD Pipeline

Llamafile utilizes GitHub Actions to automate testing, submodule synchronization, and documentation deployment.

*   **Continuous Integration**: The `ubuntu-focal-make` job builds the project using the `cosmocc` toolchain and executes smoke tests on a TinyLLaMA model [.github/workflows/ci.yml:10-68]().
*   **Submodule Automation**: A scheduled workflow checks for updates in the upstream `llama.cpp` master branch and automatically creates Pull Requests for version bumps [.github/workflows/update-llama-cpp.yml:1-88]().
*   **Quality Gates**: The pipeline enforces `EditorConfig` compliance and uses a `labeler` to categorize PRs based on modified files [.github/workflows/editorconfig.yml:22-27](), [.github/workflows/labeler.yml:1-17]().
*   **Documentation**: Updates to the `docs/` directory trigger a redirect generation and deployment to GitHub Pages [.github/workflows/pages-redirect.yml:1-79]().

For technical details on these workflows, see [CI/CD Pipeline](#13.1).

## AI-Assisted Development

The project includes a **Claude Plugin** to assist developers with complex workflows like patching and environment setup.

*   **Plugin Configuration**: Defined in `.llamafile_plugin/.claude-plugin/plugin.json` [.llamafile_plugin/.claude-plugin/plugin.json:1-5]().
*   **Development Guidance**: The `update_llamacpp.md` and `development.md` files provide a structured knowledge base for AI models to understand `make setup`, `make reset-repo`, and patch triage procedures [docs/skills/llamafile/update_llamacpp.md:1-20](), [docs/skills/llamafile/development.md:1-22]().

### Developer Skill Mapping
This diagram shows how natural language development intents are mapped to specific scripts and make targets through the AI skill system.

```mermaid
graph LR
    subgraph "Natural Language Intent"
        "Intent_Setup"["'Set up llamafile'"]
        "Intent_Patch"["'Fix patch conflict'"]
        "Intent_Update"["'Bump llama.cpp'"]
    end

    subgraph "Code Entity (Skill Mapping)"
        "Intent_Setup" --> MakeSetup["make setup"]
        "Intent_Patch" --> CheckPatches["tools/check_patches.sh"]
        "Intent_Update" --> UpdateWorkflow[".github/workflows/update-llama-cpp.yml"]
        
        MakeSetup --> SubUpdate["git submodule update"]
        CheckPatches --> PatchDir["llama.cpp.patches/patches/"]
        UpdateWorkflow --> PR["GitHub Pull Request"]
    end
```
Sources: [docs/skills/llamafile/update_llamacpp.md:12-20](), [docs/skills/llamafile/development.md:185-192](), [.github/workflows/update-llama-cpp.yml:51-88]()

## Core Workflow Summary

| Task | Command / Tool | Purpose |
| :--- | :--- | :--- |
| **Initial Setup** | `make setup` | Init submodules and apply patches [docs/skills/llamafile/development.md:55-59]() |
| **Full Build** | `make -j$(nproc)` | Compile all targets using `cosmocc` [.github/workflows/ci.yml:47-50]() |
| **Patch Triage** | `tools/check_patches.sh` | Identify which patches need reconciliation during a bump [docs/skills/llamafile/update_llamacpp.md:16]() |
| **Update Patches** | `llamafile:generate-patches` | Refresh patch files from submodule edits [docs/skills/llamafile/development.md:75-82]() |
| **Reset Environment** | `make reset-repo` | Destructive reset to clean state [docs/commands/verify-clean.md:33]() |
| **Clean Verification** | `llamafile:verify-clean` | Round-trip test: reset, setup, build, check [docs/commands/verify-clean.md:1-12]() |

---
**Child Pages:**
*   [CI/CD Pipeline](#13.1) — GitHub Actions, build automation, and submodule sync.
*   [Patch Management and Submodule Updates](#13.2) — Detailed procedures for the patch-based workflow and `llama.cpp` bumps.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitbook-branch-readme.md](.gitbook-branch-readme.md)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/editorconfig.yml](.github/workflows/editorconfig.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/pages-redirect.yml](.github/workflows/pages-redirect.yml)
- [.github/workflows/update-llama-cpp.yml](.github/workflows/update-llama-cpp.yml)
- [.gitignore](.gitignore)
- [docs/creating_llamafiles.md](docs/creating_llamafiles.md)
- [docs/source_installation.md](docs/source_installation.md)
- [scripts/generate_github_pages_redirects.py](scripts/generate_github_pages_redirects.py)
- [tests/docs/test_github_pages_redirects.py](tests/docs/test_github_pages_redirects.py)

</details>



The llamafile project utilizes GitHub Actions to automate the build process, maintain submodules, deploy documentation, and enforce code quality standards. The pipeline is designed to handle the unique requirements of the Actually Portable Executable (APE) format and the Cosmopolitan Libc toolchain.

## Build and Test Workflow

The primary CI workflow is defined in `.github/workflows/ci.yml`. It executes on a custom runner (`llamafile-runner`) to handle the resource-intensive compilation of the llama.cpp engine and various GPU kernels.

### Execution Steps
1.  **Dependency Initialization**: Runs `make setup` to initialize git submodules and apply llamafile-specific patches [.github/workflows/ci.yml:25-27]().
2.  **Toolchain Provisioning**: Downloads and caches the `cosmocc` toolchain in `.cosmocc/` [.github/workflows/ci.yml:29-42](). The workflow uses `sudo make cosmocc-ci` to install the compiler and APE loader to `/usr` [.github/workflows/ci.yml:43-45]().
3.  **Parallel Build**: Executes `make -j $(nproc)` to build the core components, including the `llamafile` executable and the `zipalign` utility [.github/workflows/ci.yml:47-49]().
4.  **Artifact Assembly**: Creates a test llamafile by concatenating the `llamafile` binary with `TinyLLama` model weights and a `.args` file using `zipalign` [.github/workflows/ci.yml:51-64]().
5.  **Validation**: Executes the generated llamafile in `--cli` mode to verify CPU inference functionality [.github/workflows/ci.yml:66-68]().

### CI Build and Assembly Flow
The following diagram illustrates the transformation from source code to a functional portable executable within the CI environment.

**Diagram: CI Assembly Pipeline**
```mermaid
graph TD
    subgraph "Source_Space"
        SRC[".github/workflows/ci.yml"]
        MK["Makefile"]
        PATCH["llama.cpp.patches/"]
    end

    subgraph "Toolchain_Space"
        COSMO[".cosmocc/"]
        ZIPA["o//third_party/zipalign/zipalign"]
    end

    subgraph "Build_Artifacts"
        LF_BIN["o//llamafile/llamafile"]
        ARGS[".args file"]
        MODEL["tinyllama.gguf"]
    end

    SRC -->|"triggers"| MK
    MK -->|"make setup"| PATCH
    MK -->|"make"| LF_BIN
    MK -->|"make"| ZIPA

    LF_BIN & ARGS & MODEL --> ZIPA
    ZIPA -->|"produces"| FINAL["tinyllama.llamafile"]

    style FINAL stroke-width:4px
```
Sources: [.github/workflows/ci.yml:47-64](), [docs/source_installation.md:29-34](), [docs/creating_llamafiles.md:85-96]()

## Submodule Management

Llamafile relies on a patch-based workflow to modify upstream dependencies like `llama.cpp`. The `update-llama-cpp.yml` workflow automates the synchronization with upstream.

-   **Schedule**: Runs weekly (Monday at 00:00) or via manual dispatch [.github/workflows/update-llama-cpp.yml:3-7]().
-   **Logic**:
    1.  Fetches the latest commit from `llama.cpp` origin master [.github/workflows/update-llama-cpp.yml:35-37]().
    2.  Compares the current submodule HEAD with the remote HEAD [.github/workflows/update-llama-cpp.yml:40-49]().
    3.  If an update is available, it creates a new branch (e.g., `update-llama-cpp-789abcd`) and commits the submodule change [.github/workflows/update-llama-cpp.yml:56-76]().
    4.  Opens a Pull Request using `gh pr create` with a link to the upstream diff [.github/workflows/update-llama-cpp.yml:80-88]().

Sources: [.github/workflows/update-llama-cpp.yml:1-88]()

## Documentation Deployment

The project maintains two distinct documentation targets: a GitBook site for public consumption and a GitHub Pages redirect site for legacy URL support.

### GitBook Sync (`docs.yml`)
This workflow populates the `gitbook-docs` branch, which serves as the source for GitBook.
-   **Filtering**: Runs `scripts/publish_docs.py` to copy public markdown from `docs/` to a temporary `site/` directory, specifically excluding internal developer docs like `AGENTS.md` or `skills/` [.gitbook-branch-readme.md:9-12]().
-   **Deployment**: Uses an orphan branch strategy to ensure the `gitbook-docs` branch only contains the latest documentation artifacts [.github/workflows/docs.yml:48-61]().

### Legacy Redirects (`pages-redirect.yml`)
To prevent broken links, `scripts/generate_github_pages_redirects.py` generates HTML files with `<meta http-equiv="refresh">` tags and JavaScript redirect logic.
-   **Mapping**: Uses `LEGACY_GITBOOK_ROUTES` to map old GitHub Pages paths to new GitBook slugs [scripts/generate_github_pages_redirects.py:25-43]().
-   **Smart 404**: Generates a `404.html` that attempts to find the best match for a missing URL based on known legacy routes [scripts/generate_github_pages_redirects.py:160-178]().

### Documentation Data Flow
**Diagram: Documentation Pipeline**
```mermaid
graph LR
    subgraph "Main_Branch"
        MD["docs/*.md"]
        PUB_PY["scripts/publish_docs.py"]
        RED_PY["scripts/generate_github_pages_redirects.py"]
    end

    subgraph "Deployment_Branches"
        GB_BR["gitbook-docs branch"]
        GP_BR["gh-pages branch"]
    end

    MD --> PUB_PY
    PUB_PY -->|"filters & copies"| GB_BR
    GB_BR -->|"syncs to"| GITBOOK["docs.mozilla.ai"]

    MD --> RED_PY
    RED_PY -->|"generates HTML"| GP_BR
    GP_BR -->|"serves via"| G_PAGES["GitHub Pages (Legacy)"]

    G_PAGES -->|"redirects to"| GITBOOK
```
Sources: [.github/workflows/docs.yml:32-61](), [.github/workflows/pages-redirect.yml:42-79](), [scripts/generate_github_pages_redirects.py:25-43]()

## Quality Control and Metadata

### PR Labeling
The `labeler.yml` workflow automatically categorizes Pull Requests based on the files changed, using the configuration defined in `.github/labeler.yml` [.github/workflows/labeler.yml:15-17]().

### Code Style
The `editorconfig.yml` workflow enforces consistent coding styles (indentation, line endings, etc.) across the repository by running `editorconfig-checker` on every push and PR to the `master` branch [.github/workflows/editorconfig.yml:10-27]().

### Python Testing
The redirect generator script is validated using `unittest` in the `pages-redirect.yml` workflow to ensure the redirection logic correctly handles URL encoding and path normalization [tests/docs/test_github_pages_redirects.py:30-71]().

| Workflow | Trigger | Primary Tool | Output |
| :--- | :--- | :--- | :--- |
| **CI** | Push/PR | `make`, `zipalign` | Compiled binaries & CLI test |
| **Documentation** | Push to `main` | `publish_docs.py` | `gitbook-docs` branch |
| **Pages Redirects**| Push to `main` | `generate_github_pages_redirects.py` | `gh-pages` branch |
| **Update llama.cpp**| Weekly Schedule| `git`, `gh` CLI | Update Pull Request |
| **EditorConfig** | Push/PR | `editorconfig-checker` | Linting status |

Sources: [.github/workflows/ci.yml:1-7](), [.github/workflows/docs.yml:3-11](), [.github/workflows/update-llama-cpp.yml:3-5](), [.github/workflows/editorconfig.yml:10-15]()

---

# Page: Patch Management and Submodule Updates

# Patch Management and Submodule Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [.llamafile_plugin/.claude-plugin/marketplace.json](.llamafile_plugin/.claude-plugin/marketplace.json)
- [.llamafile_plugin/.claude-plugin/plugin.json](.llamafile_plugin/.claude-plugin/plugin.json)
- [docs/commands/generate-patches.md](docs/commands/generate-patches.md)
- [docs/commands/verify-clean.md](docs/commands/verify-clean.md)
- [docs/skills/llamafile/SKILL.md](docs/skills/llamafile/SKILL.md)
- [docs/skills/llamafile/building.md](docs/skills/llamafile/building.md)
- [docs/skills/llamafile/development.md](docs/skills/llamafile/development.md)
- [docs/skills/llamafile/testing.md](docs/skills/llamafile/testing.md)
- [docs/skills/llamafile/update_llamacpp.md](docs/skills/llamafile/update_llamacpp.md)
- [llama.cpp.patches/README.md](llama.cpp.patches/README.md)
- [llama.cpp.patches/apply-patches.sh](llama.cpp.patches/apply-patches.sh)
- [tools/check_patches.sh](tools/check_patches.sh)
- [transcribe.cpp.patches/apply-patches.sh](transcribe.cpp.patches/apply-patches.sh)
- [transcribe.cpp.patches/patches/examples_cli_main.cpp.patch](transcribe.cpp.patches/patches/examples_cli_main.cpp.patch)
- [transcribe.cpp.patches/renames.sh](transcribe.cpp.patches/renames.sh)

</details>



llamafile maintains a sophisticated patch-based workflow to integrate and extend upstream projects like `llama.cpp`, `whisper.cpp`, `stable-diffusion.cpp`, and `transcribe.cpp`. This system allows llamafile to support Cosmopolitan Libc, implement cross-platform GPU ABI compatibility, and add custom features while maintaining the ability to track upstream updates.

## Overview of the Patch System

Each submodule has a corresponding `.patches/` directory (e.g., `llama.cpp.patches/`) that contains the necessary logic to transform the upstream repository into a llamafile-compatible component.

### Directory Structure
Taking `llama.cpp.patches/` as the primary example, the structure includes:
*   **`patches/`**: Standard `.patch` files targeting specific upstream source files [llama.cpp.patches/README.md:18-18]().
*   **`llamafile-files/`**: Entirely new files (like `BUILD.mk`) that are copied into the submodule tree during setup [llama.cpp.patches/README.md:13-17]().
*   **`apply-patches.sh`**: The script responsible for executing the transformation [llama.cpp.patches/README.md:10-10]().
*   **`renames.sh`**: Handles file moves or deletions required for the build system [llama.cpp.patches/README.md:12-12]().
*   **`fetch-ui-assets.sh`**: Downloads and validates the prebuilt web UI assets [llama.cpp.patches/README.md:11-11]().

### Submodule Integration Diagram

The following diagram illustrates how the patch system bridges the gap between raw upstream submodules and the llamafile build system.

**Submodule Transformation Flow**
```mermaid
graph TD
    subgraph "Upstream_Space"
        ["llama.cpp Submodule"]
        ["whisper.cpp Submodule"]
    end

    subgraph "Patch_Management_Logic"
        ["llama.cpp.patches/"]
        ["whisper.cpp.patches/"]
        ["apply-patches.sh"]
        ["llamafile-files/"]
        ["patches/*.patch"]
    end

    subgraph "Llamafile_Build_Space"
        ["o/$(MODE)/llama.cpp/"]
        ["BUILD.mk (copied)"]
        ["libllama.a"]
    end

    ["llama.cpp Submodule"] --> ["apply-patches.sh"]
    ["llama.cpp.patches/"] --> ["apply-patches.sh"]
    ["llamafile-files/"] -->|Copy| ["o/$(MODE)/llama.cpp/"]
    ["patches/*.patch"] -->|patch -p1| ["llama.cpp Submodule"]
    ["apply-patches.sh"] --> ["BUILD.mk (copied)"]
    ["BUILD.mk (copied)"] -->|make| ["libllama.a"]
```
Sources: [llama.cpp.patches/README.md:1-19](), [.gitmodules:1-15](), [llama.cpp.patches/apply-patches.sh:33-59]()

---

## Core Patch Workflows

Llamafile strictly enforces a "Generate, don't hand-edit" policy for patches. Developers modify the submodule code in-place and then use specialized tools to update the patch sets.

### 1. `make setup`
This is the entry point for developers. It initializes submodules, downloads UI assets, and runs the `apply-patches.sh` scripts. It is the primary way to apply patches to a clean tree [docs/skills/llamafile/SKILL.md:22-26](), [docs/skills/llamafile/building.md:32-40]().

### 2. `llamafile:generate-patches`
This command is the only sanctioned way to produce patches. It wraps `tools/generate_patches.sh`, which compares the current (modified) state of a submodule against its base commit, rewrites paths to be repo-rooted, and regenerates the `.patch` files [docs/skills/llamafile/update_llamacpp.md:17-17](), [docs/commands/generate-patches.md:7-12]().

### 3. `llamafile:verify-clean`
A critical verification tool that performs a "round-trip" check:
1.  Resets the repository to a clean state (`make reset-repo`) [docs/commands/verify-clean.md:33-33]().
2.  Applies patches (`make setup`) [docs/commands/verify-clean.md:34-34]().
3.  Performs a clean build (`make clean` then `make`) [docs/commands/verify-clean.md:35-36]().
4.  Runs the unit test suite (`make check`) [docs/commands/verify-clean.md:37-37]().
This ensures that the generated patches are sufficient to reproduce the working state from scratch [docs/skills/llamafile/update_llamacpp.md:18-18]().

### 4. `tools/check_patches.sh`
Used during upstream updates to triage which existing patches still apply to a newer version of the submodule using `git apply --check` [docs/skills/llamafile/update_llamacpp.md:16-16](), [docs/skills/llamafile/update_llamacpp.md:111-120]().

---

## The llama.cpp Bump Procedure

Updating the core inference engine requires a disciplined sequence of steps to manage "upstream drift."

| Step | Action | Tool / Command | Purpose |
| :--- | :--- | :--- | :--- |
| **0** | **Reset** | `make reset-repo` | Ensure a clean tree before bumping [docs/skills/llamafile/update_llamacpp.md:58-62](). |
| **1** | **Bump** | `git submodule update` | Move the submodule pointer to the target upstream commit [docs/skills/llamafile/update_llamacpp.md:72-89](). |
| **2** | **Triage** | `tools/check_patches.sh` | Identify which patches are free, drifted, or obsolete [docs/skills/llamafile/update_llamacpp.md:111-120](). |
| **3** | **Reconcile** | `apply-patches.sh --tolerant` | Apply what fits, then manually edit files to resolve `.rej` hunks [docs/skills/llamafile/update_llamacpp.md:134-145](). |
| **4** | **Prove** | `llamafile:build` | Build and run tests on the modified tree to ensure logic is correct [docs/skills/llamafile/update_llamacpp.md:146-150](). |
| **5** | **Regenerate** | `llamafile:generate-patches` | Update the `.patches/` directory from the in-place edits [docs/skills/llamafile/update_llamacpp.md:152-156](). |

Sources: [docs/skills/llamafile/update_llamacpp.md:45-156](), [docs/commands/generate-patches.md:1-37]()

---

## Technical Implementation Details

### ABI Compatibility (`GGML_CALL`)
A primary role of the patches is ensuring that the llamafile host (built with Cosmopolitan System V ABI) can communicate with GPU backends (CUDA/ROCm/Metal) built as DSOs with native compilers. The `GGML_CALL` macro (using `__ms_abi__` when `GGML_MULTIPLATFORM` is set) is patched into hundreds of locations, including backend interface structs like `ggml_backend_i` and implementation callbacks [llama.cpp.patches/README.md:37-56]().

### Cross-Module Memory Management
Patches add a `free_struct` callback to the `ggml_backend_buffer_i` interface. This ensures that memory allocated by a GPU DSO (CUDA, Vulkan, Metal) is freed by that DSO's specific allocator, preventing memory corruption when the host executable attempts to clean up resources [llama.cpp.patches/README.md:58-68]().

### Cosmopolitan Libc Compatibility
Patches address specific `cosmocc` requirements, such as:
*   Replacing `switch` statements over `E*` errno values with `if/else` chains in `vendor_sheredom_subprocess.h`, because Cosmopolitan resolves errnos at runtime [llama.cpp.patches/README.md:79-79]().
*   Adding platform-aware cache and config directory detection for Cosmopolitan (`fs_get_cache_directory`, `fs_get_config_directory`) [llama.cpp.patches/README.md:77-77]().
*   Blocking `SIGINT`/`SIGTERM` on logger threads and implementing futex timeout workarounds for XNU [llama.cpp.patches/README.md:87-88]().

**Patch Application Logic**
```mermaid
graph LR
    subgraph "Natural_Language_Intent"
        ["Update llama.cpp"]
        ["Fix ABI Conflict"]
    end

    subgraph "Code_Entity_Space"
        ["apply-patches.sh"]
        ["GGML_CALL"]
        ["free_struct"]
        ["generate_patches.sh"]
    end

    ["Update llama.cpp"] --> ["apply-patches.sh"]
    ["Fix ABI Conflict"] --> ["GGML_CALL"]
    ["apply-patches.sh"] --> ["GGML_CALL"]
    ["apply-patches.sh"] --> ["free_struct"]
    ["GGML_CALL"] -.-> ["generate_patches.sh"]
```
Sources: [llama.cpp.patches/README.md:37-68](), [llama.cpp.patches/apply-patches.sh:48-59](), [docs/commands/generate-patches.md:7-12]()

### Claude Plugin Integration
Llamafile includes a Claude plugin skill that provides AI assistance for these workflows. The `SKILL.md` file defines the "sanctioned" commands (like `llamafile:generate-patches` and `llamafile:verify-clean`) and helps developers navigate the development cycle [docs/skills/llamafile/SKILL.md:3-54](), [.llamafile_plugin/.claude-plugin/plugin.json:1-5]().

Sources: [docs/skills/llamafile/SKILL.md:1-62](), [docs/skills/llamafile/development.md:72-82]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/args.cpp](llamafile/args.cpp)
- [llamafile/main.cpp](llamafile/main.cpp)
- [llamafile/tinyblas_cpu.h](llamafile/tinyblas_cpu.h)
- [llamafile/tinyblas_cpu_mixmul.inc](llamafile/tinyblas_cpu_mixmul.inc)
- [llamafile/tinyblas_cpu_sgemm.inc](llamafile/tinyblas_cpu_sgemm.inc)
- [tests/BUILD.mk](tests/BUILD.mk)
- [tests/integration/README.md](tests/integration/README.md)
- [tests/integration/pyproject.toml](tests/integration/pyproject.toml)
- [tests/integration/tests/test_help.py](tests/integration/tests/test_help.py)
- [tests/integration/tests/test_ssl.py](tests/integration/tests/test_ssl.py)

</details>



The llamafile project employs a multi-layered testing strategy to ensure the reliability of its "Actually Portable Executable" (APE) format, the accuracy of its high-performance compute kernels, and the stability of its HTTP server and CLI components. Testing ranges from low-level unit tests for specific mathematical kernels to high-level integration tests that simulate user interactions across different operating systems.

## Overview of Test Suites

The infrastructure is divided into two primary categories:
1.  **Unit Tests:** Fast-running C++ tests targeting individual components like the SGEMM (Single-precision General Matrix Multiplication) kernels, GPU backend probing, and the sandboxing engine. These are typically invoked via `make check` and defined in [tests/BUILD.mk:1-172]().
2.  **Integration Tests:** A comprehensive Python-based suite using `pytest` that validates the end-to-end behavior of the llamafile executable, including server API compliance, GPU acceleration, and multi-platform compatibility. These are managed via [tests/run_integration_tests.sh:1-60]() and [tests/integration/run_tests.sh:1-28]().

### Testing Architecture

The following diagram illustrates how the testing infrastructure interacts with the core codebase and bridges the gap between test harnesses and internal logic.

**Test System to Code Mapping**

```mermaid
graph TD
    subgraph "Test Suites"
        UT["Unit Tests (tests/BUILD.mk)"]
        IT["Integration Tests (run_tests.sh)"]
    end

    subgraph "Core Logic"
        SGEMM["llamafile_sgemm() [llamafile/sgemm.cpp]"]
        BACKEND["GpuBackend [llamafile/gpu_backend.h]"]
        SANDBOX["llamafile_sandbox() [llamafile/sandbox.c]"]
        SRV["server_main() [llamafile/main.cpp]"]
        ARGS["parse_llamafile_args() [llamafile/args.cpp]"]
    end

    UT -->|"fa_helpers_test"| SGEMM
    UT -->|"gpu_backend_test"| BACKEND
    UT -->|"sandbox_test"| SANDBOX
    IT -->|"v1/chat/completions"| SRV
    IT -->|"Argument Filtering"| ARGS
    IT -->|"Numerical Parity"| SGEMM
```
**Sources:** [tests/BUILD.mk:53-143](), [tests/run_integration_tests.sh:5-30](), [llamafile/sgemm.h:26-38](), [llamafile/args.cpp:44-125]()

---

## Unit Tests

Unit tests focus on the mathematical correctness and security properties of the system. A critical component is the **fa_helpers_test**, which compares llamafile's AVX-512F optimized flash-attention implementations against upstream GGML references [tests/BUILD.mk:53-62]().

*   **SGEMM and TinyBLAS:** Tests ensure that the optimized kernels in `tinyblas_cpu_sgemm.inc` and `tinyblas_cpu_mixmul.inc` produce results consistent with baseline implementations across various architectures [llamafile/tinyblas_cpu_sgemm.inc:45-72](), [llamafile/tinyblas_cpu_mixmul.inc:158-180]().
*   **Security Validation:** The `sandbox_test` forks children to install `pledge()` and `SECCOMP` filters, asserting that blocked syscalls fail with `EPERM` [tests/BUILD.mk:124-131]().
*   **GPU Probing:** The `gpu_backend_test` exercises the crash-guard and out-of-process probe mechanisms to ensure hardware detection is robust [tests/BUILD.mk:102-108]().
*   **Data URIs:** The `extract_data_uris_test` validates the parsing of base64-encoded images used in multimodal inference [tests/BUILD.mk:16-40]().

For detailed information on running and adding unit tests, see **[Unit Tests (#14.1)]**.

**Sources:** [tests/BUILD.mk:1-172](), [llamafile/tinyblas_cpu_sgemm.inc:45-72](), [llamafile/tinyblas_cpu.h:74-81]()

---

## Integration Tests

Integration testing is handled by a Python-based harness that executes the final `llamafile` binary in various modes. This suite is essential for verifying the complex interactions between Cosmopolitan Libc and the host operating system.

*   **Model Coverage:** The suite runs against a wide array of models including Qwen, Llama, Ministral, and LLaVA vision models [tests/run_integration_tests.sh:5-30]().
*   **Functional Markers:** Tests are categorized using markers such as `thinking`, `multimodal`, `tool_calling`, and `determinism` [tests/integration/pyproject.toml:18-35]().
*   **Network & Security:** Includes specialized tests for SSL serving and online connectivity. The `test_ssl.py` suite covers HTTPS serving via `--ssl-cert-file` and model downloads from Hugging Face using the `-hf` flag [tests/integration/tests/test_ssl.py:1-25]().
*   **CLI & Help:** The `test_help.py` suite ensures that `--help` output correctly delegates to the underlying `llama.cpp` argument parser to show all available sampling and context flags [tests/integration/tests/test_help.py:1-11](), [llamafile/main.cpp:130-154]().

For detailed information on the integration test categories and the `run_tests.sh` harness, see **[Integration Tests (#14.2)]**.

**Sources:** [tests/run_integration_tests.sh:1-60](), [tests/integration/pyproject.toml:10-35](), [tests/integration/tests/test_help.py:48-55]()

---

## Continuous Integration (CI)

The project uses GitHub Actions to automate testing across different environments. The CI pipeline performs the following steps:
1.  **Build:** Compiles the project using the Cosmocc toolchain.
2.  **Package:** Creates a functional llamafile by embedding models into the binary using `zipalign`.
3.  **Execute:** Runs both the C++ unit test suite (`make check`) and the Python integration suite.

### CI Workflow Data Flow

```mermaid
graph LR
    subgraph "CI Pipeline"
        S1["make check (Unit)"] --> S2["make -j (Build)"]
        S2 --> S3["zipalign (Package)"]
        S3 --> S4["pytest (Integration)"]
    end

    subgraph "Artifacts"
        APE["llamafile (APE Binary)"]
        TEST_RESULTS["Test Reports"]
    end

    S3 --> APE
    S1 --> TEST_RESULTS
    S4 --> TEST_RESULTS
    S4 -->|"Invokes"| APE
```
**Sources:** [tests/BUILD.mk:1-9](), [tests/run_integration_tests.sh:32-34]()

## Diagnostic Tools for Testing

To assist in debugging test failures, llamafile provides several diagnostic features:
*   **Numerical Debugging:** The `fa_helpers_test` provides detailed logs for numerical equivalence failures in AVX-512F implementations [tests/BUILD.mk:53-61]().
*   **TinyBLAS Logs:** The `tinylogf` macro allows for low-level logging within compute kernels without introducing heavy dependencies [llamafile/tinyblas_cpu.h:51-52]().
*   **Not Supported Guards:** Kernels use `NOT_SUPPORTED` and `NOT_PROFITABLE` macros to signal when specific SIMD paths are bypassed [llamafile/tinyblas_cpu.h:74-81]().
*   **Signal Diagnostics:** A `diag_signal_log` handler is installed to capture and log asynchronous signals that might interrupt thread synchronization [llamafile/main.cpp:61-96]().

**Sources:** [llamafile/tinyblas_cpu.h:51-81](), [tests/BUILD.mk:53-61](), [llamafile/main.cpp:61-71]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/fa_helpers_amd_avx512f.cpp](llamafile/fa_helpers_amd_avx512f.cpp)
- [llamafile/fa_helpers_unsupported.cpp](llamafile/fa_helpers_unsupported.cpp)
- [llamafile/fa_simd_gemm_amd_avx512f.cpp](llamafile/fa_simd_gemm_amd_avx512f.cpp)
- [llamafile/gpu_backend.c](llamafile/gpu_backend.c)
- [llamafile/gpu_backend.h](llamafile/gpu_backend.h)
- [llamafile/tinyblas_cpu.h](llamafile/tinyblas_cpu.h)
- [llamafile/tinyblas_cpu_mixmul.inc](llamafile/tinyblas_cpu_mixmul.inc)
- [llamafile/tinyblas_cpu_sgemm.inc](llamafile/tinyblas_cpu_sgemm.inc)
- [llamafile/vulkan.c](llamafile/vulkan.c)
- [tests/BUILD.mk](tests/BUILD.mk)
- [tests/fa_helpers_test.cpp](tests/fa_helpers_test.cpp)
- [tests/gpu_backend_test.cpp](tests/gpu_backend_test.cpp)
- [tests/sgemm/BUILD.mk](tests/sgemm/BUILD.mk)
- [tests/sgemm/iqk_legacy_test.cpp](tests/sgemm/iqk_legacy_test.cpp)

</details>



The llamafile unit test suite provides low-level validation for critical performance kernels, GPU backend robustness, and security primitives. These tests ensure numerical parity across different CPU architectures and GPU vendors, verify the integrity of the sandboxing system, and prevent regressions in optimized mathematical routines.

The test infrastructure is managed via `tests/BUILD.mk` and `tests/sgemm/BUILD.mk`, integrating both standard C/C++ unit tests and specialized benchmarking utilities.

## CPU Numerical Parity (fa_helpers_test)

The `fa_helpers_test` is designed to catch numerical regressions in alternative AVX-512F implementations used for flash-attention. It compares `llamafile_fa_vec_dot_f16` and `llamafile_fa_fp16_to_fp32_row` against the upstream `ggml` reference implementations using random and edge-case inputs [tests/BUILD.mk:53-62]().

This test is critical because llamafile ships specialized AVX-512F kernels that bypass standard paths to optimize for specific hardware like AMD Zen4 [tests/BUILD.mk:66-74](). Specifically, the `llamafile_fa_simd_gemm_amd_avx512f` implementation wraps `simd_gemm` from `simd-gemm.h` to leverage 16-lane zmm registers and a 4x4 tile configuration, providing significantly higher throughput on Skylake-X+ CPUs [llamafile/fa_simd_gemm_amd_avx512f.cpp:4-17]().

### Implementation Details
*   **Data Flow**: Randomly generated F16 tensors are passed to both the `llamafile` optimized helpers and the reference `ggml` functions.
*   **Verification**: The test asserts bitwise or near-bitwise equivalence. On CPUs lacking AVX-512F support, the test calls `llamafile_fa_vec_dot_f16_unsupported` or `llamafile_fa_simd_gemm_unsupported`, which return `false` to signal fallback to upstream `ggml` [llamafile/fa_helpers_unsupported.cpp:16-29]().

Sources: [tests/BUILD.mk:53-74](), [llamafile/tinyblas_cpu_sgemm.inc:54-58](), [llamafile/fa_simd_gemm_amd_avx512f.cpp:4-33](), [llamafile/fa_helpers_unsupported.cpp:1-31]()

## GPU Backend Robustness (gpu_backend_test)

The `gpu_backend_test` exercises the shared probing logic defined in `gpu_backend.c`. This test was specifically introduced to validate the fix for issue #988, ensuring that a GPU DSO (Dynamic Shared Object) that loads but contains no usable devices does not block the system from falling back to CPU [tests/gpu_backend_test.cpp:21-25]().

### Crash Guard and Probe Validation
The test uses "test doubles" and injected stub entry points to simulate various GPU driver behaviors without requiring actual hardware [tests/gpu_backend_test.cpp:26-32](). The core probing logic in `gpu_backend_probe` uses a signal guard (`gpu_run_guarded`) to catch `SIGSEGV` or `SIGABRT` during driver initialization, which is common when a DSO attempts to initialize a broken or unsupported driver [llamafile/gpu_backend.c:144-157]().

| Test Case | Simulated Behavior | Expected Outcome |
| :--- | :--- | :--- |
| `dc_two` | Reports 2 devices [tests/gpu_backend_test.cpp:67]() | Backend accepted and registered [tests/gpu_backend_test.cpp:143-150]() |
| `dc_zero` | Reports 0 devices [tests/gpu_backend_test.cpp:68]() | Backend rejected and unlinked [tests/gpu_backend_test.cpp:154-161]() |
| `dc_segv` | Driver crashes during init [tests/gpu_backend_test.cpp:74-77]() | Signal guard catches crash; backend rejected [llamafile/gpu_backend.c:176-184]() |

### Code Entity Space: GPU Probing
The following diagram illustrates how the `GpuBackend` structure interacts with the probing functions.

**Diagram: GPU Probe Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Probe Request"
        "Crash Protection"
        "Device Discovery"
        "Out-of-Process Isolation"
    end

    subgraph "Code Entity Space"
        "gpu_backend_probe()" --> "gpu_run_guarded()"
        "gpu_backend_probe_oop()" --> "posix_spawn()"
        "gpu_run_guarded()" --> "gpu_call_device_count()"
        "gpu_call_device_count()" -- "invokes" --> "get_device_count_ptr"
        "GpuBackend" -- "contains" --> "get_device_count_ptr"
        "GpuBackendDesc" -- "defines" --> "tag/name/init"
    end

    "Probe Request" -.-> "gpu_backend_probe()"
    "Crash Protection" -.-> "gpu_run_guarded()"
    "Device Discovery" -.-> "gpu_call_device_count()"
    "Out-of-Process Isolation" -.-> "gpu_backend_probe_oop()"
```
Sources: [llamafile/gpu_backend.c:159-190](), [llamafile/gpu_backend.h:74-87](), [tests/gpu_backend_test.cpp:154-161](), [llamafile/gpu_backend.c:39-78]()

## Sandbox Verification (sandbox_test)

The `sandbox_test` verifies the enforcement of `pledge()` and `SECCOMP` filters. It forks child processes to install specific promise sets used by the llamafile server and CLI modes, asserting that unauthorized syscalls are blocked with `EPERM`.

### Verified Promise Sets
1.  **stdio rpath**: Used by CLI/Chat modes. Allows reading model weights but blocks network and filesystem writes.
2.  **stdio anet**: Used by Server mode. Allows `accept()` on existing sockets but blocks outbound `connect()` calls.
3.  **unveil**: Verifies filesystem confinement using Landlock (Linux) or `unveil()` (OpenBSD). Ensures files outside the allowed path are hidden.

Sources: [tests/BUILD.mk:124-134]()

## Matrix Multiplication Kernels (sgemm/iqk)

The tests in `tests/sgemm/` focus on the correctness of TinyBLAS kernels and Integer Quantized Kernels (IQK). These include multithreaded CPU matrix multiplication for contiguous use cases where $C = A^T \times B$ [llamafile/tinyblas_cpu_sgemm.inc:32-35]().

### Legacy Quantization (iqk_legacy_test)
This test targets legacy GGML types (`Q4_0`, `Q4_1`, `Q5_0`, `Q5_1`) processed through the IQK path. It specifically addresses layout mismatches and bit-masking bugs in dequantizers, reproducing issue #922 [tests/sgemm/iqk_legacy_test.cpp:4-10]().

### Implementation of `test_type`
The `test_type` function in the legacy test performs the following flow:
1.  **Quantization**: Converts source float data into the target quantized format (e.g., `Q4_1`) [tests/sgemm/iqk_legacy_test.cpp:122-125]().
2.  **Execution**: Runs the `iqk_mul_mat` kernel (or `iqk_mul_mat_arm82` on ARM) [tests/sgemm/iqk_legacy_test.cpp:51-66]().
3.  **Reference**: Dequantizes the data and performs a high-precision double-precision matrix multiplication [tests/sgemm/iqk_legacy_test.cpp:166-174]().
4.  **Comparison**: Validates the result against an error threshold, checking for `NaN` or `Inf` values [tests/sgemm/iqk_legacy_test.cpp:182-195]().

**Diagram: SGEMM Kernel Validation**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Weight Quantization"
        "Reference Computation"
        "Error Analysis"
        "Mixture of Experts"
    end

    subgraph "Code Entity Space"
        "quantize_row_q4_1_ref()" --> "A_quant"
        "A_quant" --> "iqk_mul_mat()"
        "dequantize_row_q4_1()" --> "A_float"
        "A_float" --> "DoublePrecisionMatMul"
        "DoublePrecisionMatMul" --> "C_ref"
        "iqk_mul_mat()" --> "C_iqk"
        "C_iqk" -- "Compare" --> "C_ref"
        "MixMul::mixmul()" --> "tinyBLAS::matmul()"
    end

    "Weight Quantization" -.-> "quantize_row_q4_1_ref()"
    "Reference Computation" -.-> "DoublePrecisionMatMul"
    "Error Analysis" -.-> "C_iqk"
    "Mixture of Experts" -.-> "MixMul::mixmul()"
```
Sources: [tests/sgemm/iqk_legacy_test.cpp:110-174](), [llamafile/tinyblas_cpu_sgemm.inc:45-47](), [llamafile/tinyblas_cpu_mixmul.inc:113-155]()

## Build and Execution

The test suite is built using the `TESTS` package in the main Makefile. Manual benchmark tests for SGEMM are separated into `tests/sgemm/BUILD.mk` because they involve large matrices and require manual inspection of ULP comparisons [tests/sgemm/BUILD.mk:7-11]().

| Target | Description | Dependencies |
| :--- | :--- | :--- |
| `o/$(MODE)/tests/fa_helpers_test` | AVX-512 numerical test | `sgemm.o`, `fa_helpers_amd_avx512f.o` [tests/BUILD.mk:63-89]() |
| `o/$(MODE)/tests/gpu_backend_test` | Probe and Crash Guard test | `gpu_backend.o` [tests/BUILD.mk:110-111]() |
| `o/$(MODE)/tests/sandbox_test` | pledge/SECCOMP validation | `sandbox.o` [tests/BUILD.mk:133-134]() |
| `o/$(MODE)/tests/sgemm` | Benchmark and correctness suite | `TINYBLAS_CPU_OBJS`, `GGML_OBJS`, `llamafile.o` [tests/sgemm/BUILD.mk:20-23]() |

Sources: [tests/BUILD.mk:1-15](), [tests/sgemm/BUILD.mk:117-123]()

---

# Page: Integration Tests

# Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/args.cpp](llamafile/args.cpp)
- [llamafile/main.cpp](llamafile/main.cpp)
- [tests/integration/README.md](tests/integration/README.md)
- [tests/integration/pyproject.toml](tests/integration/pyproject.toml)
- [tests/integration/tests/test_cli.py](tests/integration/tests/test_cli.py)
- [tests/integration/tests/test_combined.py](tests/integration/tests/test_combined.py)
- [tests/integration/tests/test_gpu.py](tests/integration/tests/test_gpu.py)
- [tests/integration/tests/test_help.py](tests/integration/tests/test_help.py)
- [tests/integration/tests/test_multimodal.py](tests/integration/tests/test_multimodal.py)
- [tests/integration/tests/test_ssl.py](tests/integration/tests/test_ssl.py)
- [tests/integration/utils/llamafile.py](tests/integration/utils/llamafile.py)
- [tests/run_integration_tests.sh](tests/run_integration_tests.sh)

</details>



The llamafile integration test suite is a Python-based framework leveraging `pytest` to validate the end-to-end behavior of the system. Unlike unit tests, which verify individual components, integration tests execute the full `llamafile` binary across its various operational modes, including CLI, TUI, and Server API modes.

## Test Infrastructure Overview

The testing harness ensures that the `llamafile` executable—built using Cosmopolitan Libc for multi-platform support—behaves consistently across different execution paths and hardware configurations.

### The `run_tests.sh` Harness
The primary entry point for running integration tests is `tests/integration/run_tests.sh` [tests/integration/README.md:113-120](). This script manages the Python environment (often via `uv`), model weight availability, and `pytest` invocation. For comprehensive testing across multiple model families, `tests/run_integration_tests.sh` iterates through a list of pre-defined models and filters [tests/run_integration_tests.sh:5-30]().

### Core Components
- **Full Binary Execution**: Tests run the actual compiled binary, such as `o/llamafile/llamafile` [tests/run_integration_tests.sh:34-34]().
- **LlamafileRunner**: A utility class in `tests/integration/utils/llamafile.py` that abstracts subprocess management, server polling, and log capturing [tests/integration/utils/llamafile.py:112-206]().
- **Execution Modes**: Tests cover the four primary modes: `AUTO`, `CHAT`, `SERVER`, and `CLI` [llamafile/main.cpp:25-30]().

## Test Categories and Implementation

The integration suite is divided into functional categories using `pytest` markers [tests/integration/pyproject.toml:18-35]().

### 1. CLI and TUI Tests
- **CLI Mode**: Validates that passing `--cli` and `-p` (prompt) returns expected text output directly to `stdout` [tests/integration/tests/test_cli.py:12-17](). It also tests the `--nothink` flag which filters reasoning content [llamafile/args.cpp:85-86]() [tests/integration/tests/test_cli.py:50-60]().
- **TUI/Chat Mode**: Tests interactive REPL behavior by piping input files containing user prompts and commands like `/exit` [tests/integration/utils/llamafile.py:94-98](). It verifies multi-turn conversation memory and multimodal uploads [tests/integration/tests/test_multimodal.py:84-95]().

### 2. Server API Tests
These tests focus on the embedded HTTP server capabilities.
- **OpenAI Compatibility**: Validates the `/v1/chat/completions` endpoint and verifies JSON response integrity via `LlamafileRunner.chat_completion` [tests/integration/utils/llamafile.py:228-258]().
- **Combined Mode**: Verifies that the TUI and Server can operate simultaneously, ensuring the server remains responsive during active TUI generation [tests/integration/tests/test_combined.py:37-82]().

### 3. Tool Calling and Multimodal Tests
- **Tool Calling**: Uses the `tool_calling` marker to verify that models can correctly invoke function definitions via the API [tests/integration/pyproject.toml:21-21]().
- **Multimodal (Vision)**: Validates image processing by feeding images via the `--image` flag in CLI mode [tests/integration/tests/test_multimodal.py:24-33]() or the `/upload` command in TUI mode [tests/integration/tests/test_multimodal.py:84-95](). It also tests the OpenAI-compatible image completion API [tests/integration/tests/test_multimodal.py:124-148]().

### 4. GPU Acceleration Tests
Gated by the `gpu` marker, these tests verify compute backends (CUDA, ROCm, Metal) [tests/integration/tests/test_gpu.py:124-126]().
- **Offloading**: The `check_gpu_in_output` function scans `llamafile` log output for patterns like `offloaded X/Y layers to GPU` or `using device` to confirm hardware utilization [tests/integration/tests/test_gpu.py:49-112]().
- **Device Detection**: `get_available_gpu()` detects available hardware (Apple Silicon, NVIDIA, or AMD) and ensures the `--gpu` flag correctly targets the backend [tests/integration/tests/test_gpu.py:14-46]().

### 5. SSL and Help Tests
- **HTTPS Serving**: Tests serving over TLS using `--ssl-cert-file` and `--ssl-key-file` [tests/integration/tests/test_ssl.py:115-147]().
- **HTTPS Model Download**: Verifies client-side TLS support by downloading models from Hugging Face via `--hf-repo` [tests/integration/tests/test_ssl.py:171-206]().
- **Help Delegation**: Ensures that `--help` correctly displays both llamafile-specific flags and the full catalog of llama.cpp options by delegating to `common_params_parse` [llamafile/main.cpp:107-128](). The suite asserts that specific llama.cpp flags like `--top-k` and `--ctx-size` are present in the output [tests/integration/tests/test_help.py:48-55]().

## Data Flow and Code Entity Mapping

The following diagram illustrates how the integration tests interact with the `llamafile` system components.

### System Interaction Diagram
```mermaid
graph TD
    subgraph "Test Space (Python/Pytest)"
        A["pytest_suite"] --> B["LlamafileRunner (utils/llamafile.py)"]
        B --> C["subprocess.Popen"]
        B --> D["requests.post (API)"]
    end

    subgraph "Code Entity Space (llamafile binary)"
        E["main.cpp (Entry)"]
        F["server_main (HTTP Server)"]
        G["chatbot_main (REPL)"]
        H["parse_llamafile_args (args.cpp)"]
    end

    C -- "Executes with --cli/--server" --> E
    E -- "Calls" --> H
    H -- "Sets" --> I["ProgramMode"]
    I -- "SERVER" --> F
    I -- "CHAT" --> G
    D -- "v1/chat/completions" --> F
```
Sources: [llamafile/main.cpp:101-103](), [llamafile/args.cpp:44-80](), [tests/integration/utils/llamafile.py:112-123]()

### Argument Parsing and Mode Selection
Integration tests verify the logic in `args.cpp` that separates llamafile flags from llama.cpp flags.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "User Command" --> "Filter Flags"
        "Filter Flags" --> "Start Mode"
    end

    subgraph "Code Entity Space"
        J["parse_llamafile_args()"] -- "Detects" --> K["is_llamafile_flag()"]
        K -- "Removes" --> L["--gpu, --chat, --server, --nothink"]
        J -- "Populates" --> M["LlamafileArgs"]
        M -- "Passed to" --> N["common_params_parse()"]
    end
```
Sources: [llamafile/args.cpp:31-42](), [llamafile/args.cpp:98-125](), [llamafile/main.cpp:149-152]()

## Execution Markers

The test suite uses markers in `pyproject.toml` to categorize tests [tests/integration/pyproject.toml:18-35]():

| Marker | Description |
| :--- | :--- |
| `gpu` | Tests GPU acceleration (NVIDIA, AMD, Apple). |
| `thinking` | Targets models with reasoning traces (QwQ, DeepSeek-R1). |
| `tool_calling` | Requires a tool-capable model. |
| `server` | Tests HTTP API endpoints. |
| `ssl` | Tests HTTPS serving and model downloads. |
| `bare_executable` | Tests requiring a binary without an embedded model. |
| `determinism` | Requires reproducible output at `temperature=0`. |
| `multimodal` | Requires a vision-capable model. |

## Continuous Integration (CI)

The CI environment executes these tests to ensure no regressions in core functionality. The `help` and `ssl` tests are specifically designed to run against "bare" executables (those without embedded models) to verify the APE loading and argument delegation logic [tests/integration/tests/test_help.py:141-152]().

**Sources:**
- [tests/integration/pyproject.toml:1-35]() - Pytest configuration and markers
- [tests/integration/README.md:1-134]() - Integration test documentation
- [llamafile/main.cpp:106-155]() - Help delegation and mode handling
- [llamafile/args.cpp:19-127]() - Argument filtering and mode detection
- [tests/run_integration_tests.sh:1-62]() - Full suite test runner
- [tests/integration/tests/test_help.py:1-138]() - Help output validation
- [tests/integration/tests/test_gpu.py:49-112]() - GPU log parsing logic
- [tests/integration/utils/llamafile.py:1-206]() - Process runner and utility functions
- [tests/integration/tests/test_ssl.py:1-206]() - HTTPS and model download tests
- [tests/integration/tests/test_multimodal.py:1-173]() - Multimodal/Vision test suite

---

# Page: Third-Party Dependencies

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/BUILD.mk](third_party/BUILD.mk)
- [third_party/mbedtls/README.llamafile](third_party/mbedtls/README.llamafile)
- [third_party/mbedtls/include/mbedtls/version.h](third_party/mbedtls/include/mbedtls/version.h)
- [third_party/sqlite/BUILD.mk](third_party/sqlite/BUILD.mk)
- [third_party/sqlite/README.llamafile](third_party/sqlite/README.llamafile)
- [third_party/sqlite/shell.c](third_party/sqlite/shell.c)
- [third_party/sqlite/sqlite3.c](third_party/sqlite/sqlite3.c)
- [third_party/sqlite/sqlite3.h](third_party/sqlite/sqlite3.h)
- [third_party/sqlite/sqlite3ext.h](third_party/sqlite/sqlite3ext.h)

</details>



The llamafile project bundles several mature third-party libraries to provide specialized functionality such as secure networking, persistent storage, image processing, and high-performance number conversion. These dependencies are integrated directly into the build system to ensure the project remains a self-contained, "actually portable" executable.

### Dependency Integration Overview

Llamafile uses a unified build system where third-party packages are included via `BUILD.mk` files [third_party/BUILD.mk:1-4](). This allows the project to apply local patches and specific compiler flags to external code to maintain compatibility with Cosmopolitan Libc. For instance, the SQLite integration uses `-mgcc` and several `SQLITE_ENABLE` flags to tune the engine for the llamafile environment [third_party/sqlite/BUILD.mk:22-54]().

**Dependency to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        HTTPS["HTTPS/TLS Support"]
        DB["Persistent Storage"]
        IMG["Image Decoding"]
        NUM["Number Formatting"]
        ALIGN["Weight Alignment"]
    end

    subgraph "Code Entity Space"
        MBED["mbedTLS (third_party/mbedtls)"]
        SQL["SQLite (third_party/sqlite/sqlite3.c)"]
        STB["STB (third_party/stb)"]
        DC["double-conversion"]
        ZA["zipalign (third_party/zipalign/zipalign.c)"]
    end

    HTTPS --> MBED
    DB --> SQL
    IMG --> STB
    NUM --> DC
    ALIGN --> ZA

    MBED -.-> "sslroot.pem"
    SQL -.-> "sqlite3_open()"
    STB -.-> "stbi_load_from_memory()"
    ZA -.-> "PKZIP_Alignment"
```

**Sources:** [third_party/BUILD.mk:1-12](), [third_party/mbedtls/README.llamafile:1-3](), [third_party/sqlite/README.llamafile:1-3](), [third_party/sqlite/BUILD.mk:22-54]()

---

### TLS and Security Libraries

Llamafile integrates **mbedTLS**, a library developed by ARM Limited, to provide TLS support for its embedded HTTP server [third_party/mbedtls/README.llamafile:1-3](). This enables secure HTTPS communication when running in server mode. The codebase includes a mapping header to ensure standard include paths like `<mbedtls/version.h>` point to the vendored copy [third_party/mbedtls/include/mbedtls/version.h:1-4]().

The integration includes specific performance enhancements for x86-64 architectures [third_party/mbedtls/README.llamafile:14-16](). It also bundles a root certificate store to allow llamafile to verify external connections when acting as a client (e.g., in API mode).

For details, see [TLS and Security Libraries](#15.1).

**Sources:** [third_party/mbedtls/README.llamafile:1-16](), [third_party/mbedtls/include/mbedtls/version.h:1-4]()

---

### SQLite and Media Libraries

For persistence and media handling, llamafile bundles the following:

*   **SQLite**: The world's most widely deployed database engine. Llamafile uses the SQLite amalgamation (version 3.47.1), which combines the entire core library into a single `sqlite3.c` file for maximum compiler optimization [third_party/sqlite/sqlite3.c:1-8](). The library is configured with extensive features enabled, including FTS5, RTREE, and Math functions [third_party/sqlite/BUILD.mk:38-42](). The project also includes the `shell.c` to build a standalone `sqlite3` shell utility [third_party/sqlite/BUILD.mk:16-18]().
*   **STB**: A collection of single-file public domain libraries used primarily for image decoding in multimodal (LLaVA) modes and audio processing in whisperfile via `stb_vorbis`.

**Library Components**

| Library | Primary Files | Purpose |
| :--- | :--- | :--- |
| **SQLite** | `sqlite3.c`, `sqlite3.h` | Persistent storage and SQL query engine [third_party/sqlite/BUILD.mk:6-11]() |
| **STB Image** | `stb_image.h` | Decoding JPG, PNG, etc., for vision models |
| **STB Vorbis** | `stb_vorbis.c` | Audio decoding for whisperfile |

For details, see [SQLite and Media Libraries](#15.2).

**Sources:** [third_party/sqlite/sqlite3.c:1-22](), [third_party/sqlite/shell.c:1-32](), [third_party/sqlite/BUILD.mk:6-12](), [third_party/sqlite/README.llamafile:1-16](), [third_party/sqlite/sqlite3.h:149-151]()

---

### Utility Dependencies

Llamafile also includes specialized utilities to manage its unique distribution format:

*   **double-conversion**: Provides binary-to-text and text-to-binary routines for IEEE doubles, ensuring fast and accurate number formatting in JSON responses.
*   **zipalign**: A utility used during the build process to ensure that model weights embedded within the ZIP-based APE executable are aligned to 64KB boundaries [third_party/BUILD.mk:15-20](). This alignment is critical for memory-mapping weights directly onto GPUs. It is compiled with `zlib` support from the Cosmopolitan toolchain [third_party/BUILD.mk:24-26]().

**Build Integration Diagram**

```mermaid
graph LR
    subgraph "Build Process"
        CC["Compiler (cosmocc)"]
        ZA["zipalign (third_party/zipalign/zipalign.c)"]
    end

    subgraph "Output (APE)"
        EXE["llamafile executable"]
        subgraph "Embedded ZIP"
            GGUF["Model Weights (64KB Aligned)"]
        end
    end

    CC --> EXE
    ZA --> GGUF
    GGUF -- "mmap()" --> EXE
```

**Sources:** [third_party/BUILD.mk:15-30](), [third_party/double-conversion/BUILD.mk:1]()

---

# Page: TLS and Security Libraries

# TLS and Security Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/BUILD.mk](third_party/BUILD.mk)
- [third_party/mbedtls/README.llamafile](third_party/mbedtls/README.llamafile)
- [third_party/mbedtls/include/mbedtls/version.h](third_party/mbedtls/include/mbedtls/version.h)
- [third_party/sqlite/sqlite3.h](third_party/sqlite/sqlite3.h)
- [third_party/sqlite/sqlite3ext.h](third_party/sqlite/sqlite3ext.h)

</details>



Llamafile integrates robust security and cryptography libraries to provide secure communication for its HTTP server mode and reliable data persistence. The primary TLS provider is **mbedTLS**, which has been specifically optimized for the llamafile distribution format to ensure high-performance HTTPS support across multiple platforms.

## mbedTLS Integration

The llamafile project bundles `mbedtls`, a TLS library originally created by ARM Limited [third_party/mbedtls/README.llamafile:3-3](). This library provides the underlying cryptographic primitives and protocol implementation required for the llamafile server to handle HTTPS connections.

### Performance Enhancements
While the base library is maintained by ARM, llamafile utilizes a version with significant local changes. Specifically, it includes x86-64 performance enhancements developed for the Cosmopolitan Libc project [third_party/mbedtls/README.llamafile:16-16](). These optimizations ensure that the overhead of TLS encryption is minimized when running the server on modern desktop and server hardware.

### Build Integration and Requirements
The mbedTLS library is integrated into the llamafile build system via a dedicated makefile fragment [third_party/BUILD.mk:2-2](). It is treated as a core package and is compiled into the final executable as part of the `third_party` object tree [third_party/BUILD.mk:9-9]().

A critical compilation requirement for any translation unit that includes `httplib.h` is the use of `LLAMAFILE_HTTPLIB_TLS_FLAGS`. This variable ensures that `cpp-httplib` is built with its Mbed TLS backend enabled via `-DCPPHTTPLIB_MBEDTLS_SUPPORT`. The project provides a mapping header at `third_party/mbedtls/include/mbedtls/version.h` to redirect standard mbedTLS include paths to the vendored copy [third_party/mbedtls/include/mbedtls/version.h:1-4]().

## Security Library Data Flow

The following diagram illustrates how security libraries are positioned within the llamafile architecture to protect server communications and manage encrypted data.

### TLS Handshake and Data Flow
```mermaid
graph TD
    subgraph "Network_Space"
        ["Remote_HTTP_Client"]
    end

    subgraph "llamafile_Process"
        subgraph "Security_Layer"
            MBEDTLS["mbedTLS_Engine"]
            SSLROOT["sslroot_Bundle"]
        end

        subgraph "Server_Engine"
            SERVER["llamafile_Server"]
            HTTPLIB["cpp-httplib_with_MBEDTLS_SUPPORT"]
        end
    end

    ["Remote_HTTP_Client"] -- "HTTPS_Request_(Encrypted)" --> MBEDTLS
    MBEDTLS -- "Verify_Certs" --> SSLROOT
    MBEDTLS -- "Decrypted_Stream" --> HTTPLIB
    HTTPLIB -- "Request_Object" --> SERVER
    SERVER -- "Cleartext_Response" --> HTTPLIB
    HTTPLIB -- "HTTPS_Response_(Encrypted)" --> ["Remote_HTTP_Client"]
```
**Sources:** [third_party/mbedtls/README.llamafile:1-16](), [third_party/BUILD.mk:1-12](), [third_party/mbedtls/include/mbedtls/version.h:1-4]()

## SQLite Persistence

In addition to network security, llamafile includes **SQLite** for structured data storage and persistence. This is used for features such as chat history and server-side state management.

### Implementation Details
Llamafile uses SQLite version 3.47.1 [third_party/sqlite/sqlite3.h:149-149](). The implementation is integrated as an amalgamation, providing a stable C API for the rest of the system [third_party/sqlite/sqlite3.h:12-16]().

For extension support, llamafile provides the `sqlite3_api_routines` structure, which holds pointers to all relevant SQLite API functions [third_party/sqlite/sqlite3ext.h:32-150](). This allows for modular expansion of database capabilities without modifying the core engine.

### Entity Mapping: Database Interface
The following diagram bridges the natural language concept of "Database Persistence" to the specific code entities used in the SQLite integration.

```mermaid
graph LR
    subgraph "Application_Logic"
        APP["llamafile_Server_Logic"]
    end

    subgraph "SQLite_Library_third_party/sqlite/"
        API["sqlite3_api_routines"]
        CORE["sqlite3.h_Core_API"]
        EXT["sqlite3ext.h_Extensions"]
    end

    APP -- "Calls" --> CORE
    CORE -- "Version_3.47.1" --> API
    API -- "bind_text()" --> EXT
    API -- "exec()" --> EXT
    API -- "prepare()" --> EXT
```
**Sources:** [third_party/sqlite/sqlite3.h:149-151](), [third_party/sqlite/sqlite3ext.h:32-115]()

## Dependency Summary

The security and utility libraries are managed as part of the `third_party` build process [third_party/BUILD.mk:1-5]().

| Library | Purpose | Key Files / Flags |
| :--- | :--- | :--- |
| **mbedTLS** | TLS/SSL encryption for HTTPS server mode. | `third_party/mbedtls/`, `LLAMAFILE_HTTPLIB_TLS_FLAGS` |
| **SQLite** | Persistent storage for chat history and settings. | `third_party/sqlite/sqlite3.h`, `third_party/sqlite/sqlite3ext.h` |
| **zipalign** | Ensures embedded model data is aligned for efficient access. | `third_party/zipalign/zipalign.c` |

The `third_party/BUILD.mk` file orchestrates the compilation of these components, ensuring they are available for the main llamafile linking stage. For instance, the `zipalign` utility is compiled using the system `CC` and linked with `LDFLAGS` [third_party/BUILD.mk:20-22](), while including zlib headers from the Cosmopolitan toolchain [third_party/BUILD.mk:26-26]().

**Sources:** [third_party/BUILD.mk:1-30](), [third_party/mbedtls/README.llamafile:1-16](), [third_party/sqlite/sqlite3.h:1-152](), [third_party/mbedtls/include/mbedtls/version.h:1-4]()

---

# Page: SQLite and Media Libraries

# SQLite and Media Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/BUILD.mk](third_party/BUILD.mk)
- [third_party/mbedtls/README.llamafile](third_party/mbedtls/README.llamafile)
- [third_party/sqlite/BUILD.mk](third_party/sqlite/BUILD.mk)
- [third_party/sqlite/README.llamafile](third_party/sqlite/README.llamafile)
- [third_party/sqlite/shell.c](third_party/sqlite/shell.c)
- [third_party/sqlite/sqlite3.c](third_party/sqlite/sqlite3.c)
- [third_party/sqlite/sqlite3.h](third_party/sqlite/sqlite3.h)
- [third_party/sqlite/sqlite3ext.h](third_party/sqlite/sqlite3ext.h)

</details>



llamafile integrates several industry-standard third-party libraries to handle persistent storage and media processing. SQLite provides a robust relational database engine for session management and configuration persistence, while the STB libraries handle image decoding for multimodal models (LLaVA) and audio processing for speech-to-text (whisperfile). Additionally, `double-conversion` is included to provide high-performance binary-to-text conversion for IEEE floating-point numbers.

## SQLite Integration

SQLite is integrated as an amalgamation, allowing it to be compiled as a single translation unit for maximum performance optimization [third_party/sqlite/sqlite3.c:1-8](). It serves as the backbone for features requiring persistent relational data, such as the server's session tracking or specialized metadata storage.

### Build Configuration

The SQLite build process is managed via `third_party/sqlite/BUILD.mk`. It is compiled with a specific set of flags to ensure compatibility with Cosmopolitan Libc and to enable advanced features like Full-Text Search (FTS5) and Math functions.

| Flag | Purpose |
| :--- | :--- |
| `SQLITE_OS_UNIX` | Forces Unix-style OS interface, compatible with Cosmopolitan's POSIX layer [third_party/sqlite/BUILD.mk:25](). |
| `SQLITE_ENABLE_FTS5` | Enables Full-Text Search version 5 [third_party/sqlite/BUILD.mk:38](). |
| `SQLITE_ENABLE_RTREE` | Enables the R*Tree index extension for spatial queries [third_party/sqlite/BUILD.mk:39](). |
| `SQLITE_HAVE_ZLIB` | Enables compression support using the bundled zlib [third_party/sqlite/BUILD.mk:50](). |
| `SQLITE_DQS=0` | Disables double-quoted string literals for better SQL standard compliance [third_party/sqlite/BUILD.mk:54](). |
| `SQLITE_CORE` | Informs the library it is being built as part of the core application [third_party/sqlite/BUILD.mk:24](). |

### Implementation Details

The implementation involves two primary components:
1.  **Core Library**: `sqlite3.c` and `sqlite3.h` provide the C API used by the llamafile C++ codebase [third_party/sqlite/sqlite3.c:10-18]().
2.  **Command Line Shell**: A standalone `shell.c` is compiled to provide a management utility for llamafile-generated databases [third_party/sqlite/shell.c:1-13]().

The build system produces a static library `sqlite3.a` and a standalone `shell` executable for database inspection [third_party/sqlite/BUILD.mk:13-18](). Local changes include renaming `<zlib.h>` to `<third_party/zlib/zlib.h>` to maintain the internal dependency structure [third_party/sqlite/README.llamafile:15-15]().

**Sources:** [third_party/sqlite/BUILD.mk:1-63](), [third_party/sqlite/sqlite3.c:1-28](), [third_party/sqlite/shell.c:1-32](), [third_party/sqlite/README.llamafile:1-16]()

## Media Processing Libraries

llamafile utilizes the "stb" header-only libraries for efficient, lightweight media decoding. These libraries are essential for the multimodal and speech-to-text capabilities of the project.

### Image Decoding (stb_image)

For multimodal support (e.g., LLaVA), llamafile uses `stb_image` to decode various image formats (JPEG, PNG, BMP, etc.) into raw pixel buffers. This data is then processed by the CLIP vision encoder to generate embeddings for the LLM.

**Data Flow: Image to LLM Context**
1.  User uploads an image via the Web UI or API.
2.  The server receives the base64 encoded string.
3.  `stb_image` decodes the buffer into a raw RGBA/RGB array.
4.  The vision encoder (CLIP) processes the array into a tensor.
5.  The tensor is injected into the llama context as a prefix or system message.

### Audio Decoding (stb_vorbis)

In the `whisperfile` implementation, `stb_vorbis` is utilized to handle Ogg Vorbis audio streams [third_party/BUILD.mk:4](). This allows the speech-to-text engine to process compressed audio files directly without requiring external heavy-weight dependencies like FFmpeg for standard web-audio formats.

**Sources:** [third_party/stb/BUILD.mk:1-10](), [third_party/BUILD.mk:4-11]()

## Double-Conversion

The `double-conversion` library provides efficient routines for converting IEEE-754 floating-point numbers to and from strings. It is included to ensure precise and fast formatting of model outputs and telemetry data [third_party/BUILD.mk:1]().

**Sources:** [third_party/double-conversion/BUILD.mk:1-5](), [third_party/BUILD.mk:8]()

## Architecture Diagrams

### Storage and Media Entity Mapping

This diagram maps the high-level functional requirements to the specific code entities and third-party files that implement them.

**Diagram: Media and Storage Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Persistent Storage"]
        B["Image Processing"]
        C["Audio Decoding"]
        D["Number Formatting"]
    end

    subgraph "CodeEntitySpace"
        A --> E["sqlite3.c"]
        A --> F["sqlite3.h"]
        E --> G["SQLITE_CORE"]
        
        B --> H["stb_image.h"]
        B --> I["llama_image_preprocess"]
        
        C --> J["stb_vorbis.c"]
        C --> K["whisper_audio_load"]

        D --> L["double-conversion"]
    end

    subgraph "BuildArtifacts"
        E --> M["o/$(MODE)/third_party/sqlite/sqlite3.a"]
        N["shell.c"] --> O["o/$(MODE)/third_party/sqlite/shell"]
    end
```
**Sources:** [third_party/sqlite/BUILD.mk:6-18](), [third_party/sqlite/sqlite3.c:23-24](), [third_party/BUILD.mk:1-12]()

### Database and Media Initialization Flow

The following diagram illustrates how these libraries are initialized and utilized during the lifecycle of a `llamafile` execution.

**Diagram: Library Initialization and Data Flow**
```mermaid
sequenceDiagram
    participant M as "main.cpp"
    participant S as "sqlite3_open()"
    participant I as "stb_image_load()"
    participant V as "stb_vorbis_decode()"

    M->>S: Initialize session store
    Note over S: Uses SQLITE_OS_UNIX for APE compatibility
    
    alt "Multimodal Request"
        M->>I: Decode incoming base64 image
        I-->>M: Return raw pixel buffer
    else "Whisper Audio Request"
        M->>V: Decode Ogg/Vorbis stream
        V-->>M: Return PCM audio samples
    end
```
**Sources:** [third_party/sqlite/BUILD.mk:25](), [third_party/sqlite/sqlite3.c:1-22](), [third_party/sqlite/sqlite3.h:113]()

---

# Page: Glossary

# Glossary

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
- [llamafile/cuda.c](llamafile/cuda.c)
- [llamafile/llamafile.c](llamafile/llamafile.c)
- [llamafile/llamafile.h](llamafile/llamafile.h)
- [llamafile/metal.c](llamafile/metal.c)
- [llamafile/sgemm.cpp](llamafile/sgemm.cpp)
- [llamafile/sgemm.h](llamafile/sgemm.h)
- [llamafile/tinyblas-compat.h](llamafile/tinyblas-compat.h)
- [llamafile/tinyblas.cu](llamafile/tinyblas.cu)
- [llamafile/tinyblas.h](llamafile/tinyblas.h)
- [llamafile/tinyblas_cpu_unsupported.cpp](llamafile/tinyblas_cpu_unsupported.cpp)
- [llamafile/version.h](llamafile/version.h)
- [tests/strsm/BUILD.mk](tests/strsm/BUILD.mk)
- [tests/strsm/build_and_run.sh](tests/strsm/build_and_run.sh)
- [tests/strsm/strsm_test.cu](tests/strsm/strsm_test.cu)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the llamafile project. It is intended to assist onboarding engineers in navigating the integration of Large Language Models (LLMs) with multi-platform runtime environments.

## Core Concepts

### Actually Portable Executable (APE)
A binary format enabled by **Cosmopolitan Libc** that allows a single file to run on multiple operating systems (Linux, macOS, Windows, FreeBSD, OpenBSD, NetBSD) and architectures (x86_64, ARM64) without installation [README.md:19-22](). In llamafile, this is used to package the LLM weights, the inference engine, and the HTTP server into one executable [README.md:13-15](). On UNIX systems, it extracts a small loader program named `ape` to `$TMPDIR/.ape-1.10` to map the model into memory [docs/support.md:14-17]().

### GGUF (GPT-Generated Unified Format)
The standard file format for LLM weights used by llama.cpp and llamafile. llamafile extends this by embedding GGUF files within a ZIP structure inside the APE binary [llamafile/llamafile.c:70-76](). Weights are typically memory-mapped directly from the executable for efficiency [llamafile/llamafile.c:64-68]().

### TinyBLAS
A lightweight, header-only Basic Linear Algebra Subprograms (BLAS) library implemented in llamafile to provide optimized matrix multiplication kernels for both CPU and GPU backends [llamafile/tinyblas.h:1-97](). It supports runtime dispatch based on CPU features like AVX, AVX2, AVX512, and ARM NEON [llamafile/sgemm.cpp:64-138](). The GPU implementation uses warp and block tiling strategies for performance [llamafile/tinyblas.cu:140-154]().

---

## Technical Terms & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DSO** | Dynamic Shared Object. Used for runtime loading of GPU backends (CUDA/ROCm/Metal). | [llamafile/cuda.c:22-27]() |
| **IQK** | Integer Quantized Kernels. Highly optimized matmul for `Q4_K`, `Q5_K`, and `Q6_K` formats. | [llamafile/sgemm.h:11-22]() |
| **MoE** | Mixture of Experts. llamafile provides specialized routing and multiplication kernels for MoE models. | [llamafile/sgemm.cpp:50-58]() |
| **Pledge / Unveil** | Security sandboxing mechanisms from OpenBSD, ported via Cosmopolitan to restrict process capabilities. | [llamafile/llamafile.h:119-125]() |
| **Schlep** | Internal term for memory-mapping or "warming up" model weights into RAM. | [llamafile/llamafile.h:73-73]() |
| **Yoink** | A Cosmopolitan Libc macro (`__static_yoink`) used to force the inclusion of source files or assets into the binary. | [llamafile/metal.c:54-60]() |
| **ProgramMode** | Enum defining the execution mode (AUTO, CHAT, SERVER, CLI). | [llamafile/llamafile.h:139-144]() |
| **tinyblasHandle_t** | A pointer to a `tinyblasContext`, used to manage GPU streams and state. | [llamafile/tinyblas.h:49-50]() |

---

## Architecture & Data Flow

### GPU Backend Discovery and Loading
llamafile detects GPU hardware at runtime and attempts to load or compile the necessary drivers. It uses `cosmo_dlopen` to load shared libraries (`.so`, `.dylib`, or `.dll`) dynamically [llamafile/cuda.c:26-31](). If a backend is explicitly requested via `FLAG_gpu` but fails, the program exits with a fatal error [llamafile/cuda.c:138-142]().

Title: GPU Backend Initialization Flow
```mermaid
graph TD
    A["main()"] --> B["llamafile_early_gpu_init()"]
    B --> C{Check FLAG_gpu}
    C -- "LLAMAFILE_GPU_AUTO (0)" --> D["llamafile_has_gpu()"]
    C -- "LLAMAFILE_GPU_NVIDIA (4)" --> E["llamafile_has_cuda()"]
    C -- "LLAMAFILE_GPU_APPLE (2)" --> F["llamafile_has_metal()"]
    
    E --> G["TryLoadPrebuiltDso('ggml-cuda.so')"]
    G -- "Fail" --> H["Compile at runtime (nvcc)"]
    H --> I["LinkCudaNvidia() via gpu_backend_link"]
    
    F --> J["ImportMetal()"]
    J --> K["Extract Metal sources from /zip/"]
    K --> L["Compile dylib via system cc"]
    L --> M["cosmo_dlopen('ggml-metal.dylib')"]
    
    I --> N["gpu_backend_register()"]
    M --> N
```
Sources: [llamafile/llamafile.h:101-116](), [llamafile/cuda.c:64-82](), [llamafile/metal.c:22-30](), [llamafile/cuda.c:126-130]()

### CPU Kernel Dispatch (SGEMM)
The `GemmFuncs` struct acts as a traffic controller, selecting the fastest available math kernel based on the host CPU's instruction set discovered via `X86_HAVE` or `getauxval` [llamafile/sgemm.cpp:47-139]().

Title: Natural Language Space to Code Entity Space: CPU Dispatch
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        SIMD["SIMD Instruction Set"]
        Dispatcher["Runtime Dispatcher"]
        Kernel["Optimized Kernel"]
    end

    subgraph "Code Entity Space"
        CPUID["X86_HAVE(AVX512F)"]
        S_FUNC["sgemm_func_t"]
        D_LOGIC["GemmFuncs::GemmFuncs()"]
        K_ZEN4["llamafile_sgemm_amd_zen4"]
        K_AVX["llamafile_sgemm_amd_avx"]
        K_ARM["llamafile_sgemm_arm82"]
    end

    SIMD -.-> CPUID
    Dispatcher -.-> D_LOGIC
    Kernel -.-> K_ZEN4
    
    D_LOGIC -->|if AVX512F| K_ZEN4
    D_LOGIC -->|if AVX| K_AVX
    D_LOGIC -->|if AARCH64| K_ARM
    S_FUNC --> D_LOGIC
```
Sources: [llamafile/sgemm.cpp:47-139](), [llamafile/sgemm.h:39-57]()

---

## Global Configuration Flags

The behavior of the llamafile runtime is controlled by several global `extern` variables defined in `llamafile.h` and implemented in `llamafile.c`.

| Flag | Description | Code Pointer |
| :--- | :--- | :--- |
| `FLAG_gpu` | Integer selecting the GPU backend (0=Auto, -1=Disable, 1=AMD, 2=Apple, 4=NVIDIA, 8=Vulkan). | [llamafile/llamafile.h:39-39]() |
| `FLAG_nocompile` | If true, prevents the runtime from attempting to compile GPU DSOs (e.g., Metal). | [llamafile/llamafile.h:32-32]() |
| `FLAG_recompile` | Forces recompilation of GPU libraries even if they exist in the cache. | [llamafile/llamafile.h:37-37]() |
| `FLAG_precise` | Forces the use of higher-precision math in TinyBLAS kernels. | [llamafile/llamafile.h:36-36]() |
| `FLAG_nothink` | Filters out "thinking" or reasoning tokens (e.g., `<thought>`) from output. | [llamafile/llamafile.h:35-35]() |
| `FLAG_unsecure` | Disables `pledge()` sandboxing. | [llamafile/llamafile.h:38-38]() |

Sources: [llamafile/llamafile.h:31-40](), [llamafile/llamafile.c:1-40]()

## Derived Tools and Tooling Terminology

*   **`cosmocc`**: The Cosmopolitan C toolchain used to build the "Actually Portable" binaries [docs/support.md:29-31]().
*   **`zipalign`**: A utility used to ensure that model weights within the ZIP archive are aligned to 64KB boundaries, required for direct memory mapping to GPU [llamafile/llamafile.c:188-195]().
*   **`whisperfile`**: A single-file speech-to-text tool built on whisper.cpp [README.md:24-24]().
*   **`transcribefile`**: A CLI tool for multi-model transcription supporting various families like Parakeet and Moonshine.
*   **`diffusionfile`**: A single-file image generation tool built on stable-diffusion.cpp.
*   **`LocalScore`**: A benchmarking tool for measuring LLM performance (TPS, TTFT) and hardware capabilities [README.md:61-63]().
*   **`mnpack`**: Part of the build system for creating multi-architecture fat binaries.

Sources: [llamafile/llamafile.c:70-155](), [README.md:1-70](), [docs/support.md:1-40]()