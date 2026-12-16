<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · page 4 Building and Deployment · fetched 2026-11-17 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/talk-llama/CMakeLists.txt](examples/talk-llama/CMakeLists.txt)
- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/cmake/common.cmake](ggml/cmake/common.cmake)
- [ggml/include/ggml-opencl.h](ggml/include/ggml-opencl.h)
- [ggml/include/ggml-webgpu.h](ggml/include/ggml-webgpu.h)
- [ggml/src/CMakeLists.txt](ggml/src/CMakeLists.txt)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-cpu/CMakeLists.txt](ggml/src/ggml-cpu/CMakeLists.txt)
- [ggml/src/ggml-cpu/llamafile/sgemm.cpp](ggml/src/ggml-cpu/llamafile/sgemm.cpp)
- [ggml/src/ggml-cpu/llamafile/sgemm.h](ggml/src/ggml-cpu/llamafile/sgemm.h)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-hip/CMakeLists.txt](ggml/src/ggml-hip/CMakeLists.txt)
- [ggml/src/ggml-musa/CMakeLists.txt](ggml/src/ggml-musa/CMakeLists.txt)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)

</details>



This page provides a high-level overview of whisper.cpp's build system, cross-platform compilation configurations, continuous integration pipelines, and containerization strategies. whisper.cpp uses CMake as its primary build configuration framework [CMakeLists.txt:1-25](), bridging the core library with the GGML computation backend and diverse hardware acceleration targets [README.md:15-32]().

For detailed technical coverage, refer to the following child pages:
- [Build System](#4.1) — CMake build configurations, Makefile wrappers, backend options, deprecated flag mappings, package configs, and variant generation.
- [Cross-Platform Support](#4.2) — Platform-specific build configurations for Linux, macOS/Apple XCFramework, Windows, iOS, Android, FreeBSD, and WebAssembly.
- [CI/CD Pipeline](#4.3) — GitHub Actions workflows, matrix builds, sanitizers, release artifact generation, and testing scripts.
- [Docker Images](#4.4) — DevOps Dockerfiles for CPU, CUDA, MUSA, Intel, and Vulkan backends, along with publishing workflows.

## Build System Overview

whisper.cpp relies on **CMake** as its core build system, supported by convenience `Makefile` rules [Makefile:5-9]() for rapid local development and model execution. The configuration is organized hierarchically, connecting the root project definitions with `ggml/CMakeLists.txt` and example targets.

```mermaid
graph TB
    subgraph "Configuration Entry Points"
        RootCMake["CMakeLists.txt<br/>Root project configuration"]
        Makefile["Makefile<br/>Convenience wrapper"]
        GGMLCMake["ggml/CMakeLists.txt<br/>GGML & Backend selection"]
    end

    subgraph "Core Components"
        SrcCMake["src/CMakeLists.txt<br/>Whisper library targets"]
        ExamplesCMake["examples/CMakeLists.txt<br/>Applications & Servers"]
    end

    subgraph "Build Outputs"
        LibWhisper["libwhisper.a/so<br/>Core library"]
        LibGGML["libggml.a/so<br/>Tensor engine"]
        Executables["whisper-cli<br/>whisper-server<br/>quantize"]
    end

    RootCMake --> GGMLCMake
    RootCMake --> SrcCMake
    RootCMake --> ExamplesCMake
    Makefile --> RootCMake

    SrcCMake --> LibWhisper
    GGMLCMake --> LibGGML
    ExamplesCMake --> Executables
```
Sources: [CMakeLists.txt:1-50](), [Makefile:5-9](), [ggml/CMakeLists.txt:1-88]()

For comprehensive details on CMake configurations, variant generation, and package configs, see [Build System](#4.1).

## Cross-Platform Support

whisper.cpp is designed for zero-dependency portability across desktop, mobile, embedded, and browser environments. The build system adapts to target architectures via platform checks, enabling hardware-specific instruction sets (such as AVX2, ARM NEON, SME/SVE, and VSX) and platform acceleration libraries (such as Apple Metal and CoreML).

| Platform | Architectures | Primary Build Tools | Key Features |
|----------|---------------|---------------------|--------------|
| **Linux** | x86_64, ARM64, PPC64LE | CMake, Make | Full backend support (CUDA, Vulkan, SYCL, etc.) |
| **macOS** | x86_64, ARM64 | CMake, Xcode | Metal GPU acceleration, Accelerate, CoreML/ANE |
| **Windows** | x86, x64 | CMake, MSVC, MinGW | CUDA, Vulkan, and SYCL backends |
| **iOS** | ARM64 | Xcode, CMake | XCFramework, Metal, CoreML integration |
| **Android** | ARMv7, ARM64, x86 | Gradle, NDK | JNI bindings, mobile CPU micro-kernels |
| **WebAssembly** | wasm32 | Emscripten | Browser-based execution, single-file JS/WASM output |

Sources: [README.md:35-46](), [CMakeLists.txt:52-69](), [ggml/src/ggml-cpu/CMakeLists.txt:100-115]()

For detailed platform-specific toolchains and build guides, see [Cross-Platform Support](#4.2).

## CI/CD Pipeline

To ensure multi-platform stability and regression-free releases, whisper.cpp employs a comprehensive GitHub Actions CI/CD pipeline. The pipeline executes matrix builds across operating systems, compilers, and hardware backends, while incorporating runtime sanitizers (`WHISPER_SANITIZE_THREAD`, `WHISPER_SANITIZE_ADDRESS`, `WHISPER_SANITIZE_UNDEFINED`) [CMakeLists.txt:97-101]() to catch memory and threading defects.

```mermaid
graph LR
    subgraph "CI/CD Pipeline"
        PR["Pull Request / Push"] --> Matrix["Matrix Builds<br/>Linux / macOS / Windows"]
        Matrix --> Sanitizers["Sanitizers<br/>Thread / Address / Undefined"]
        Matrix --> Tests["Test Suites<br/>Unit & Accuracy Tests"]
        Tests --> Artifacts["Release Artifacts<br/>Binaries & Packages"]
    end
```
Sources: [CMakeLists.txt:97-101](), [ggml/src/CMakeLists.txt:11-26]()

For complete documentation on workflow definitions, sanitizer flags, and test harnesses, see [CI/CD Pipeline](#4.3).

## Docker Images and Deployment

For cloud and containerized deployments, the repository provides a `.devops` container ecosystem. These Dockerfiles package whisper.cpp with specific hardware acceleration runtimes—such as NVIDIA CUDA, Moore Threads MUSA, Intel SYCL, and Vulkan—allowing seamless deployment in isolated environments.

Sources: [README.md:45]()

For information on Dockerfile variants and container publishing workflows, see [Docker Images](#4.4).

---

