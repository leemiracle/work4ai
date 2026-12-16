<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 9 Build System and Deployment · fetched 2026-11-19 -->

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

