# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/faq.en.md](docs/faq.en.md)
- [docs/faq.md](docs/faq.md)
- [docs/how-to-build/how-to-build.md](docs/how-to-build/how-to-build.md)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md](docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.h](src/net.h)
- [src/platform.h.in](src/platform.h.in)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



![ncnn](https://raw.githubusercontent.com/Tencent/ncnn/master/images/256-ncnn.png)

ncnn is a high-performance neural network inference framework optimized for mobile platforms and edge devices. Developed by Tencent, it is designed with a "mobile-first" philosophy, providing a complete pipeline from model conversion to high-speed deployment without third-party dependencies [README.md:9-11](). It runs faster than many other open-source frameworks on mobile CPUs by leveraging architecture-specific SIMD optimizations and Vulkan GPU acceleration [README.md:12,18]().

This page provides a high-level overview of ncnn's architecture, core components, and design philosophy. For detailed information on specific subsystems, see:
- [Platform Support and Build System](#1.1) — Platform matrix and CMake build configuration.
- [Getting Started Guide](#1.2) — Quick start for compilation and basic inference.
- [Core Runtime Architecture](#2) — Detailed look at the `Net` class and inference pipeline.
- [GPU and Vulkan System](#3) — Vulkan-based GPU acceleration and memory management.
- [CPU Layer Implementations](#4) — Architecture-specific CPU optimizations.
- [Model Conversion and Optimization](#6) — PNNX and legacy model converters.

---

## Design Principles

ncnn is built on several key principles that distinguish it from other inference frameworks:

*   **Zero Dependencies**: ncnn has no required third-party dependencies for core functionality [README.md:11](). Features like Vulkan, OpenMP, and Protobuf are optional [CMakeLists.txt:63,81]().
*   **Mobile-First**: Every design decision considers mobile constraints, including limited memory, heterogeneous CPU architectures (ARM big.LITTLE), and thermal throttling [README.md:10,16]().
*   **Cross-Platform**: A single codebase supports over 20 platforms and multiple CPU architectures (x86, ARM, RISC-V, MIPS, LoongArch, PowerPC) through a robust CMake-based build system [docs/how-to-build/how-to-build.md:9-36]().
*   **Progressive Optimization**: Layers implement a hierarchy of optimizations, from scalar C++ fallbacks to SIMD variants (NEON, SSE, AVX, AVX-512, RVV) and Vulkan GPU compute shaders [src/platform.h.in:25-60]().
*   **Flexible Precision**: Native support for FP32, FP16, BF16, and INT8 inference with per-layer precision control via the `Option` class [src/CMakeLists.txt:91-93]().
*   **Modern Conversion Pipeline**: Primary model conversion through **PNNX** (PyTorch Neural Network eXchange), providing graph optimization and operator fusion [README.md:52-55]().

**Sources**: [README.md:9-21](), [src/platform.h.in:1-65](), [CMakeLists.txt:61-94](), [src/CMakeLists.txt:17-45]()

---

## System Architecture

The following diagram shows ncnn's overall system architecture and the relationships between major subsystems:

### High-Level Architecture
```mermaid
graph TB
    subgraph "Model_Conversion"
        PyTorchModel["PyTorch_Models"]
        ONNXModel["ONNX_Models"]
        PNNX["PNNX_Converter"]
        LegacyConv["Legacy_Converters<br/>onnx2ncnn,_caffe2ncnn"]
        ParamBin["Model_Files<br/>.param_+_.bin"]
        ncnnoptimize["ncnnoptimize<br/>Layer_fusion"]
    end
    
    subgraph "Application_Layer"
        App["User_Application"]
        CppAPI["C++_API<br/>Net,_Extractor,_Mat"]
        CAPI["C_API<br/>src/c_api.cpp"]
        PyAPI["Python_API"]
    end
    
    subgraph "Core_Runtime"
        Net["Net_Class<br/>src/net.h:27"]
        Extractor["Extractor_Class<br/>src/net.h:167"]
        Option["Option_Struct<br/>src/option.cpp"]
        LayerRegistry["layer_registry[]<br/>src/layer_registry.h.in"]
        CreateLayer["create_layer()<br/>src/layer.cpp:159"]
    end
    
    subgraph "Layer_Execution"
        Layer["Layer_base<br/>src/layer.h"]
        CPULayer["CPU_Layers<br/>src/layer/"]
        VulkanLayer["Vulkan_Layers<br/>src/layer/vulkan/"]
    end
    
    subgraph "Data_&_Memory"
        Mat["Mat<br/>src/mat.h"]
        VkMat["VkMat<br/>src/gpu.h"]
        PoolAlloc["PoolAllocator<br/>src/c_api.cpp:48"]
    end
    
    PyTorchModel --> PNNX
    ONNXModel --> PNNX
    PNNX --> ParamBin
    LegacyConv --> ParamBin
    ParamBin --> ncnnoptimize
    
    ParamBin --> Net
    App --> CppAPI
    App --> CAPI
    App --> PyAPI
    CppAPI --> Net
    CAPI --> Net
    
    Net --> Option
    Net --> Extractor
    Extractor --> CreateLayer
    CreateLayer --> LayerRegistry
    LayerRegistry --> Layer
    Layer --> CPULayer
    Layer --> VulkanLayer
    
    CPULayer --> Mat
    CPULayer --> PoolAlloc
    VulkanLayer --> VkMat
```

**Architecture Overview**: 
Models are converted into `.param` (network structure) and `.bin` (weights) files. The `Net` class [src/net.h:27]() loads these files and manages the network structure. Inference is performed via an `Extractor` [src/net.h:167](), which executes layers by looking up the `layer_registry` [src/layer_registry.h.in](). Layers operate on `Mat` tensors for CPU or `VkMat` for GPU, using specialized allocators like `PoolAllocator` [src/c_api.cpp:48]() to minimize memory overhead.

**Sources**: [src/net.h:27-220](), [src/CMakeLists.txt:17-45](), [src/c_api.cpp:48-69](), [src/platform.h.in:7-22]()

---

## Core Components and Code Entities

This diagram bridges the conceptual space to concrete code entities within the ncnn repository:

### Code Entity Mapping
```mermaid
graph LR
    subgraph "Network_Management"
        NetClass["Net<br/>src/net.h:27"]
        load_param["load_param()<br/>src/net.h:60"]
        load_model["load_model()<br/>src/net.h:65"]
        Blob["Blob<br/>src/blob.h"]
    end
    
    subgraph "Inference_Session"
        ExtractorClass["Extractor<br/>src/net.h:167"]
        input_fn["input()<br/>src/net.h:203"]
        extract_fn["extract()<br/>src/net.h:209"]
    end
    
    subgraph "Computation"
        LayerBase["Layer<br/>src/layer.h"]
        MatClass["Mat<br/>src/mat.h"]
        OptionClass["Option<br/>src/net.h:37"]
    end
    
    subgraph "Infrastructure"
        CpuInfo["cpu.cpp<br/>src/cpu.cpp"]
        AllocatorBase["Allocator<br/>src/c_api.cpp:22"]
        VkCompute["VkCompute<br/>src/net.h:22"]
    end
    
    NetClass --> load_param
    NetClass --> load_model
    NetClass --> ExtractorClass
    ExtractorClass --> input_fn
    ExtractorClass --> extract_fn
    extract_fn --> LayerBase
    LayerBase --> MatClass
    LayerBase --> OptionClass
    MatClass --> AllocatorBase
    LayerBase --> VkCompute
    LayerBase --> CpuInfo
```

**Component Details**:
*   **Net**: The primary class for model loading and management [src/net.h:27](). It parses network structure and manages the lifecycle of `Layer` and `Blob` objects.
*   **Extractor**: A session-level object created from `Net` [src/net.h:131,167](). It provides the `input()` and `extract()` methods for inference and manages intermediate feature maps.
*   **Mat**: The fundamental CPU tensor structure [src/mat.h](). It supports various pixel formats and element packing (1/4/8) for SIMD efficiency [src/c_api.h:115,124-128]().
*   **Layer**: The base class for all neural network operations [src/layer.h](). Each layer type (e.g., `Convolution`, `ReLU`) inherits from this and implements forward logic [src/layer.cpp:64,80]().
*   **Option**: A centralized configuration struct [src/net.h:37]() that controls thread counts, precision modes, and memory allocation strategies [src/c_api.cpp:142-160]().

**Sources**: [src/net.h:27-220](), [src/c_api.cpp:142-160](), [src/platform.h.in:7-60](), [src/CMakeLists.txt:17-45]()

---

## Inference Execution Flow

The inference process follows a streamlined pipeline from model loading to result extraction:

1.  **Initialization**: The user creates a `Net` instance and configures it via the `opt` member [src/net.h:31,37]().
2.  **Loading**: Network structure is loaded via `load_param()` [src/net.h:60]() and weights via `load_model()` [src/net.h:65]().
3.  **Extraction**: An `Extractor` is created [src/net.h:131](). Input data is provided as a `Mat` [src/net.h:203]().
4.  **Forward Pass**: When `extract()` is called [src/net.h:209](), ncnn executes the required layers in dependency order.
5.  **Optimization**: During execution, ncnn uses runtime CPU detection [src/cpu.cpp:182-246]() to dispatch to the most efficient SIMD implementation (e.g., NEON on ARM or AVX2 on x86).
6.  **Memory Management**: Activation tensors are managed by specialized allocators like `PoolAllocator` [src/c_api.cpp:48]() to minimize fragmentation and allocation overhead.

**Sources**: [src/net.h:27-220](), [src/cpu.cpp:182-246](), [src/c_api.cpp:48-139]()

---

## Platform Support and Build System

ncnn supports an extensive matrix of platforms and architectures. The build system is powered by CMake and provides toolchain files for easy cross-compilation to mobile and embedded targets.

*   **Operating Systems**: Android, iOS, HarmonyOS, Linux, Windows, macOS, WebAssembly [README.md:72-237]().
*   **Architectures**: ARM (v7, v8), x86 (SSE, AVX), RISC-V (RVV), MIPS (MSA), LoongArch (LSX), PowerPC (VSX) [src/platform.h.in:27-57]().
*   **Build System**: CMake-based with specific options for library size reduction (e.g., `NCNN_DISABLE_RTTI`, `NCNN_DISABLE_EXCEPTION`) [CMakeLists.txt:61-101]().

For detailed build instructions and platform-specific notes, see [Platform Support and Build System](#1.1).

**Sources**: [README.md:60-488](), [CMakeLists.txt:1-110](), [docs/how-to-build/how-to-build.md:1-37]()

---

## APIs and Integration

ncnn provides multiple programming interfaces to suit different development environments:

*   **C++ API**: The primary, full-featured interface [src/net.h:27]().
*   **C API**: A wrapper for integration with C projects or languages with FFI support [src/c_api.h:1-130]().
*   **Python API**: Bindings for easy prototyping and use in Python environments [CMakeLists.txt:90]().

For a quick start on integrating ncnn into your project, see the [Getting Started Guide](#1.2).

**Sources**: [src/net.h:27-220](), [src/c_api.h:1-130](), [src/c_api.cpp:6-31]()

---

# Page: Platform Support and Build System

# Platform Support and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [build.sh](build.sh)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/faq.en.md](docs/faq.en.md)
- [docs/faq.md](docs/faq.md)
- [docs/how-to-build/how-to-build.md](docs/how-to-build/how-to-build.md)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md](docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [package.sh](package.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer/arm/cast_arm_vfpv4.cpp](src/layer/arm/cast_arm_vfpv4.cpp)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.h](src/net.h)
- [src/platform.h.in](src/platform.h.in)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)
- [toolchains/aarch64-linux-gnu-c.toolchain.cmake](toolchains/aarch64-linux-gnu-c.toolchain.cmake)
- [toolchains/aarch64-linux-gnu.toolchain.cmake](toolchains/aarch64-linux-gnu.toolchain.cmake)
- [toolchains/arm-linux-gnueabi-c.toolchain.cmake](toolchains/arm-linux-gnueabi-c.toolchain.cmake)
- [toolchains/arm-linux-gnueabi.toolchain.cmake](toolchains/arm-linux-gnueabi.toolchain.cmake)
- [toolchains/arm-linux-gnueabihf.toolchain.cmake](toolchains/arm-linux-gnueabihf.toolchain.cmake)
- [toolchains/himix100.toolchain.cmake](toolchains/himix100.toolchain.cmake)
- [toolchains/himix200.toolchain.cmake](toolchains/himix200.toolchain.cmake)
- [toolchains/hisiv300.toolchain.cmake](toolchains/hisiv300.toolchain.cmake)
- [toolchains/hisiv500.toolchain.cmake](toolchains/hisiv500.toolchain.cmake)
- [toolchains/hisiv600.toolchain.cmake](toolchains/hisiv600.toolchain.cmake)
- [toolchains/host.gcc.toolchain.cmake](toolchains/host.gcc.toolchain.cmake)
- [toolchains/iossimxc-x64.toolchain.cmake](toolchains/iossimxc-x64.toolchain.cmake)
- [toolchains/iossimxc.toolchain.cmake](toolchains/iossimxc.toolchain.cmake)
- [toolchains/iosxc-arm64.toolchain.cmake](toolchains/iosxc-arm64.toolchain.cmake)
- [toolchains/iosxc.toolchain.cmake](toolchains/iosxc.toolchain.cmake)
- [toolchains/pi3.toolchain.cmake](toolchains/pi3.toolchain.cmake)
- [toolchains/v831.toolchain.cmake](toolchains/v831.toolchain.cmake)

</details>



This page covers the extensive set of platforms ncnn supports, the CMake-based build system that compiles the library for each target, and the cross-compilation toolchains provided for embedded and mobile environments.

For information about using ncnn after it is built, see [APIs and Integration](#7). For runtime CPU feature detection (separate from compile-time flags), see [Runtime CPU Detection and Dispatch](#5.1). For layer registration through CMake, see [Layer System and Registry](#2.2).

---

## Supported Platforms

ncnn targets a broad range of operating systems and CPU/GPU combinations. The framework is designed for mobile and edge deployment with no third-party dependencies [README.md:9-11]().

| Hardware | Windows | Linux | Android | macOS | iOS |
|---|---|---|---|---|---|
| intel-cpu | ✔️ | ✔️ | ✔️ | ✔️ | — |
| intel-gpu (Vulkan) | ✔️ | ✔️ | ✔️ | ✔️ | — |
| amd-cpu | ✔️ | ✔️ | ✔️ | ✔️ | — |
| amd-gpu (Vulkan) | ✔️ | ✔️ | ✔️ | ✔️ | — |
| nvidia-gpu (Vulkan) | ✔️ | ✔️ | ✔️ | ✔️ | — |
| qcom-cpu (ARM) | ✅ | ✅ | ✅ | — | — |
| qcom-gpu (Vulkan) | ✔️ | ✔️ | ✔️ | — | — |
| arm-cpu | ✅ | ✅ | ✅ | — | — |
| arm-gpu (Vulkan) | ❔ | ✔️ | ✔️ | — | — |
| apple-cpu | — | — | — | ✔️ | ✅ |
| apple-gpu (MoltenVK) | — | — | — | ✔️ | ✔️ |
| ibm-cpu (POWER VSX) | — | ✔️ | — | — | — |

**Legend:** ✅ optimized (NEON/AVX kernels) · ✔️ works · ❔ unconfirmed · — not applicable

### Supported Architectures

ncnn's CPU backend includes optimized implementations for:
- **x86/x86_64**: SSE2 through AVX-512 FP16, including AVX VNNI variants [src/platform.h.in:27-39]().
- **ARM**: ARMv7 NEON (VFPv4), ARMv8.2 FP16/DotProd, ARMv8.4 INT8/BF16, ARMv8.6 SVE/SVE2 [src/platform.h.in:40-50]().
- **RISC-V**: RVV 1.0, ZFH, ZVFH, XTheadVector [src/platform.h.in:54-57]().
- **MIPS**: MSA, Loongson MMI [src/platform.h.in:51-53]().
- **LoongArch**: LSX (128-bit), LASX (256-bit) [src/platform.h.in:52]().
- **POWER**: VSX with optimized kernels for POWER8/POWER9 [docs/how-to-build/how-to-build.md:94-110]().

The GPU backend uses Vulkan compute shaders with optional cooperative matrix support for hardware tensor cores [src/platform.h.in:22-23](), [src/platform.h.in:61]().

### Pre-Built Binaries and Special Targets

Official releases provide pre-built packages for a wide array of targets:
- **Android**: armeabi-v7a, arm64-v8a, x86, x86_64 (CPU + Vulkan variants) [README.md:97-118]().
- **HarmonyOS**: Native support with cross-compiling [README.md:126-146]().
- **iOS**: device (arm64) + simulator (x86_64, arm64) for iOS, Mac-Catalyst [README.md:159-212]().
- **WebAssembly**: Emscripten with SIMD and OpenMP support [README.md:72](), [docs/how-to-build/how-to-build.md:29]().
- **Embedded**: Raspberry Pi, AllWinner D1, Loongson 2K1000, QNX, ESP32, Nintendo 3DS [docs/how-to-build/how-to-build.md:78-140]().

Sources: [README.md:9-212](), [docs/how-to-build/how-to-build.md:1-140](), [src/platform.h.in:1-65]().

---

## Build System Structure

The build system is driven by CMake. The root `CMakeLists.txt` handles platform detection and compiler feature probing, while `src/CMakeLists.txt` assembles the library and registers layers.

**CMake Build Configuration Flow**

Title: "CMake Build Configuration Flow"
```mermaid
flowchart TD
    Root["CMakeLists.txt"] --> DetectArch["CMAKE_SYSTEM_PROCESSOR\n→ NCNN_TARGET_ARCH"]
    Root --> DeclareOpts["option() declarations:\nNCNN_VULKAN\nNCNN_OPENMP\nNCNN_INT8\n..."]
    Root --> ProbeCompiler["check_cxx_source_compiles():\nNCNN_COMPILER_SUPPORT_GNU_INLINE_ASM"]
    
    DetectArch --> CreateISAOpts["Conditional ISA Flags:\nNCNN_AVX2\nNCNN_ARM82\nNCNN_RVV\n..."]
    ProbeCompiler --> CreateISAOpts
    
    CreateISAOpts --> SrcCMake["src/CMakeLists.txt"]
    DeclareOpts --> SrcCMake
    
    SrcCMake --> ConfigFiles["configure_file():\nplatform.h.in → platform.h"]
    
    SrcCMake --> LayerMacro["ncnn_add_layer(Convolution)\nncnn_add_layer(Pooling)\n..."]
    
    LayerMacro --> AddLib["add_library(ncnn)\nsrc/ncnn_SRCS"]
    
    ConfigFiles --> AddLib
    
    AddLib --> Link["target_link_libraries():\nOpenMP::OpenMP_CXX\nVulkan"]
    
    Link --> Install["install(TARGETS ncnn)\ninstall(FILES platform.h)"]
```
Sources: [CMakeLists.txt:1-110](), [src/CMakeLists.txt:1-196](), [src/platform.h.in:1-65]().

### Layer Registration via CMake

The build system automates the inclusion of layers. `src/CMakeLists.txt` uses the `ncnn_add_layer` macro to include standard layers [src/CMakeLists.txt:66-175](). This macro generates:
1. `layer_declaration.h`: External declarations for layer creator functions [src/CMakeLists.txt:185]().
2. `layer_registry.h`: The static registry table used by the `Net` class [src/CMakeLists.txt:186]().
3. `layer_type_enum.h`: Enums for identifying layer types [src/CMakeLists.txt:187]().

The macro logic resides in `cmake/ncnn_add_layer.cmake`, which checks for architecture-specific implementations in `src/layer/${NCNN_TARGET_ARCH}/` and appends them to `ncnn_SRCS` if they exist [cmake/ncnn_add_layer.cmake:99-105]().

Sources: [src/CMakeLists.txt:57-191](), [cmake/ncnn_add_layer.cmake:82-125]().

---

## Core CMake Options

All options are set with `-DOPTION=ON/OFF`. Defaults are optimized for standard builds but change for mobile/cross-compilation.

| Option | Description |
|---|---|
| `NCNN_SHARED_LIB` | Build shared library instead of static [CMakeLists.txt:61](). |
| `NCNN_OPENMP` | OpenMP multi-threading support [CMakeLists.txt:63](). |
| `NCNN_VULKAN` | Vulkan GPU compute support [CMakeLists.txt:81](). |
| `NCNN_RUNTIME_CPU` | Runtime dispatch of CPU-specific routines [CMakeLists.txt:84](). |
| `NCNN_INT8` | Enable INT8 inference paths [CMakeLists.txt:91](). |
| `NCNN_BF16` | Enable BF16 inference paths [CMakeLists.txt:92](). |
| `NCNN_SIMPLESTL` | Use minimal C++ STL emulation [CMakeLists.txt:69](). |
| `NCNN_SIMPLEOMP` | Minimal OpenMP replacement for threading [CMakeLists.txt:68](). |
| `NCNN_C_API` | Build with C API wrapper [CMakeLists.txt:73](). |
| `NCNN_PYTHON` | Build Python bindings [CMakeLists.txt:90](). |

Sources: [CMakeLists.txt:61-109]().

---

## Target Architecture Detection

The build system inspects `CMAKE_SYSTEM_PROCESSOR` and compiler IDs to set the target architecture and instruction set optimizations.

**Architecture and ISA Detection Flow**

Title: "Architecture and ISA Detection Flow"
```mermaid
flowchart TD
    Detect["CMakeLists.txt"] --> ProcMatch{"Match Processor"}
    
    ProcMatch -->|"arm|aarch64"| ARM["NCNN_TARGET_ARCH = arm"]
    ProcMatch -->|"i386|x86_64"| X86["NCNN_TARGET_ARCH = x86"]
    ProcMatch -->|"riscv"| RV["NCNN_TARGET_ARCH = riscv"]
    
    ARM --> ARM_ISA["Probe: NEON, VFPv4,\nARM82 (FP16), SVE"]
    X86 --> X86_ISA["Probe: SSE2, AVX, AVX2,\nAVX512 (VNNI, BF16, FP16)"]
    RV --> RV_ISA["Probe: RVV (Vector),\nZFH (Half-float)"]
    
    X86_ISA --> BuildStep["cmake -DNCNN_AVX2=ON ..."]
```
Sources: [CMakeLists.txt:162-230](), [src/platform.h.in:27-57]().

---

## Runtime vs. Compile-Time Dispatch

When `NCNN_RUNTIME_CPU` is enabled, ncnn compiles multiple versions of kernels into the same binary and selects the best one at runtime based on the detected hardware features.

**Runtime Dispatch Implementation**

Title: "Runtime Dispatch Implementation"
```mermaid
flowchart TD
    Init["src/cpu.cpp"] --> Detect["detect_isa() via getauxval / cpuid"]
    
    Detect --> SetGlobals["Set global flags:\ng_cpu_support_x86_avx2\ng_cpu_support_arm_asimdhp\netc."]
    
    App["Application"] --> NetLoad["ncnn::Net::load_param()"]
    
    NetLoad --> Dispatch["ncnn::create_layer()"]
    
    Dispatch -->|"CPU Support AVX2"| AVX2["Instantiate Layer_x86_avx2"]
    Dispatch -->|"Fallback"| Generic["Instantiate Generic Layer"]
```

### CPU Feature Detection Mechanisms

`cpu.cpp` handles detection across different operating systems:
- **Linux/Android**: Uses `getauxval()` to detect features like NEON or RVV [src/cpu.cpp:47-54]().
- **Windows**: Uses `__cpuid()` and `_xgetbv()` for x86 features [src/cpu.cpp:25-29]().
- **iOS/macOS**: Uses `sysctlbyname()` to detect Apple Silicon features [src/cpu.cpp:67-134]().
- **RISC-V**: Uses the `ruapu` library for instruction set detection [src/cpu.cpp:140-143]().

The results of these checks are stored in static global variables such as `g_cpu_support_x86_avx2` or `g_hwcaps` [src/cpu.cpp:209-238]().

Sources: [src/cpu.cpp:25-246]().

---

## Cross-Compilation and Toolchains

ncnn provides pre-configured toolchain files in the `toolchains/` directory to simplify cross-compilation for various hardware.

### Toolchain Examples

| Toolchain File | Target Platform |
|---|---|
| `toolchains/jetson.toolchain.cmake` | NVIDIA Jetson (ARM64) [docs/how-to-build/how-to-build.md:74](). |
| `toolchains/pi3.toolchain.cmake` | Raspberry Pi 3 (ARMv7) [docs/how-to-build/how-to-build.md:92](). |
| `toolchains/iosxc.toolchain.cmake` | iOS Device (arm64) [docs/how-to-build/how-to-build.md:28](). |
| `toolchains/arm-linux-gnueabihf.toolchain.cmake` | ARM Linux (Hard Float) [docs/how-to-build/how-to-build.md:24](). |
| `toolchains/aarch64-linux-gnu.toolchain.cmake` | AArch64 Generic Linux [docs/how-to-build/how-to-build.md:24](). |

### Build Automation and Configuration

The `CMakeLists.txt` file manages special platform requirements, such as forcing static CRT on MSVC or enabling LTO (Link Time Optimization) [CMakeLists.txt:48-54](), [CMakeLists.txt:111-125](). For Android builds, it integrates with the NDK via the `CMAKE_TOOLCHAIN_FILE` mechanism, ensuring library output paths are correctly handled [CMakeLists.txt:1-7]().

Sources: [docs/how-to-build/how-to-build.md:1-140](), [CMakeLists.txt:1-125]().

---

# Page: Getting Started Guide

# Getting Started Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/model-convert.md](.github/ISSUE_TEMPLATE/model-convert.md)
- [.github/ISSUE_TEMPLATE/others.md](.github/ISSUE_TEMPLATE/others.md)
- [.github/ISSUE_TEMPLATE/quantization.md](.github/ISSUE_TEMPLATE/quantization.md)
- [README.md](README.md)
- [docs/developer-guide/aarch64-mix-assembly-and-intrinsic.md](docs/developer-guide/aarch64-mix-assembly-and-intrinsic.md)
- [docs/developer-guide/add-custom-layer.zh.md](docs/developer-guide/add-custom-layer.zh.md)
- [docs/developer-guide/armv7-mix-assembly-and-intrinsic.md](docs/developer-guide/armv7-mix-assembly-and-intrinsic.md)
- [docs/developer-guide/custom-allocator.md](docs/developer-guide/custom-allocator.md)
- [docs/developer-guide/element-packing.md](docs/developer-guide/element-packing.md)
- [docs/developer-guide/how-to-implement-custom-layer-step-by-step.md](docs/developer-guide/how-to-implement-custom-layer-step-by-step.md)
- [docs/developer-guide/low-level-operation-api.md](docs/developer-guide/low-level-operation-api.md)
- [docs/developer-guide/new-model-load-api.md](docs/developer-guide/new-model-load-api.md)
- [docs/developer-guide/new-param-load-api.md](docs/developer-guide/new-param-load-api.md)
- [docs/developer-guide/param-and-model-file-structure.md](docs/developer-guide/param-and-model-file-structure.md)
- [docs/faq.en.md](docs/faq.en.md)
- [docs/faq.md](docs/faq.md)
- [docs/how-to-build/how-to-build.md](docs/how-to-build/how-to-build.md)
- [docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md](docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md)
- [docs/how-to-use-and-FAQ/FAQ-ncnn-throw-error.md](docs/how-to-use-and-FAQ/FAQ-ncnn-throw-error.md)
- [docs/how-to-use-and-FAQ/FAQ-ncnn-vulkan.md](docs/how-to-use-and-FAQ/FAQ-ncnn-vulkan.md)
- [docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md](docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md)
- [docs/how-to-use-and-FAQ/use-ncnn-with-pytorch-or-onnx.md](docs/how-to-use-and-FAQ/use-ncnn-with-pytorch-or-onnx.md)
- [tools/onnx/README.md](tools/onnx/README.md)
- [tools/pytorch/README.md](tools/pytorch/README.md)

</details>



This guide provides step-by-step instructions for compiling ncnn, integrating it into your projects, and running basic inference. This page covers the essential workflow to get ncnn operational on your platform.

For detailed platform-specific build instructions, see [Platform Support and Build System](1.1). For in-depth model conversion details, see [Model Conversion and Optimization](6). For API usage patterns, see [APIs and Integration](7).

---

## Prerequisites

Before building or using ncnn, ensure you have the following tools and dependencies installed on your system:

### Core Build Tools

| Tool | Purpose | Installation |
|------|---------|--------------|
| Git | Clone repository with submodules | Platform package manager |
| CMake | Build system (≥ 3.10 recommended) | Platform package manager [docs/faq.md:97-103]() |
| C++ Compiler | Compile source code (g++, clang, MSVC) | Platform-specific [docs/how-to-build/how-to-build.md:45]() |
| Protocol Buffers | Model conversion tools | `libprotobuf-dev protobuf-compiler` [docs/how-to-build/how-to-build.md:47]() |

### Optional Dependencies

| Dependency | Purpose | CMake Flag |
|------------|---------|------------|
| Vulkan SDK | GPU acceleration | `-DNCNN_VULKAN=ON` [docs/how-to-build/how-to-build.md:74]() |
| OpenMP | Multi-threading | `-DNCNN_OPENMP=ON` [docs/faq.md:52]() |
| OpenCV | Example applications | `-DNCNN_BUILD_EXAMPLES=ON` [docs/how-to-build/how-to-build.md:49]() |

**On Ubuntu/Debian/Raspberry Pi OS:**
```bash
sudo apt install build-essential git cmake libprotobuf-dev protobuf-compiler libomp-dev libopencv-dev
```

**On Redhat/CentOS:**
```bash
sudo dnf install gcc-c++ git cmake protobuf-devel protobuf-compiler opencv-devel
```

Sources: [docs/how-to-build/how-to-build.md:40-65](), [docs/faq.md:30-43]()

---

## Obtaining ncnn

You can obtain ncnn through pre-built binaries or by building from source.

### Method 1: Using Pre-built Binaries

Pre-built packages are available for major platforms from the [GitHub Releases page](https://github.com/Tencent/ncnn/releases).

**Download Structure:**

```mermaid
graph LR
    subgraph "Pre-built Packages"
        Android["ncnn-YYYYMMDD-android-vulkan.zip<br/>ABI: armeabi-v7a, arm64-v8a, x86, x86_64"]
        iOS["ncnn-YYYYMMDD-ios-vulkan.zip<br/>Architectures: arm64, arm64e"]
        Windows["ncnn-YYYYMMDD-windows-vs2019.zip<br/>Static/Shared, Debug/Release"]
        macOS["ncnn-YYYYMMDD-macos-vulkan.zip<br/>x86_64 + arm64 universal"]
    end
    
    subgraph "Package Contents"
        IncludeDir["include/ncnn/<br/>net.h, mat.h, layer.h, etc."]
        LibDir["lib/<br/>libncnn.a or ncnn.lib"]
        CMakeConfig["lib/cmake/ncnn/<br/>ncnnConfig.cmake"]
    end
    
    Android --> IncludeDir
    iOS --> IncludeDir
    Windows --> IncludeDir
    macOS --> IncludeDir
    
    IncludeDir --> LibDir
    LibDir --> CMakeConfig
```

Sources: [README.md:62-210](), [docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md:18-22]()

### Method 2: Building from Source

**Step 1: Clone the repository with submodules**

```bash
git clone https://github.com/Tencent/ncnn.git
cd ncnn
git submodule update --init
```

Sources: [docs/how-to-build/how-to-build.md:1-7](), [docs/faq.md:14-29]()

**Step 2: Create build directory and configure**

```bash
mkdir -p build
cd build

# Basic CPU-only build
cmake -DCMAKE_BUILD_TYPE=Release ..

# With Vulkan GPU support
cmake -DCMAKE_BUILD_TYPE=Release -DNCNN_VULKAN=ON -DNCNN_BUILD_EXAMPLES=ON ..
```

**Step 3: Build and install**

```bash
make -j$(nproc)
make install
```

Sources: [docs/how-to-build/how-to-build.md:71-76](), [docs/faq.md:100-101]()

---

## Platform-Specific Build Examples

### Building for Android

**Using Android NDK toolchain:**

```bash
cmake -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK/build/cmake/android.toolchain.cmake" \
      -DANDROID_ABI="arm64-v8a" \
      -DANDROID_PLATFORM=android-24 \
      -DNCNN_VULKAN=ON \
      ..
```

Sources: [docs/how-to-use-and-FAQ/FAQ-ncnn-vulkan.md:56-60]()

### Building for Windows (Visual Studio)

```cmd
cmake -G "Visual Studio 15 2017" -A x64 ^
      -DNCNN_VULKAN=ON ^
      -DNCNN_BUILD_EXAMPLES=ON ..
cmake --build . --config Release --target install
```

Sources: [docs/how-to-build/how-to-build.md:17-18](), [docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md:27-36]()

---

## Integrating ncnn into Your Project

### Method 1: Using CMake (Recommended)

**CMakeLists.txt example:**

```cmake
# Set ncnn_DIR to the directory containing ncnnConfig.cmake
set(ncnn_DIR "<ncnn_install_dir>/lib/cmake/ncnn" CACHE PATH "Directory that contains ncnnConfig.cmake")
find_package(ncnn REQUIRED)
add_executable(my_app main.cpp)
target_link_libraries(my_app ncnn)
```

**Workflow diagram:**

```mermaid
graph TD
    CMakeLists["CMakeLists.txt<br/>set(ncnn_DIR ...)"]
    FindPackage["find_package(ncnn REQUIRED)"]
    ncnnConfig["ncnnConfig.cmake<br/>Defines ncnn target"]
    TargetLink["target_link_libraries(my_app ncnn)"]
    
    CMakeLists --> FindPackage
    FindPackage --> ncnnConfig
    ncnnConfig --> TargetLink
    
    subgraph "Auto-configured"
        IncludeDirs["Include directories:<br/>net.h, mat.h, layer.h"]
        LinkLibs["Link libraries:<br/>libncnn.a/ncnn.lib"]
        VulkanDeps["Vulkan dependencies:<br/>glslang, libvulkan.so"]
    end
    
    TargetLink --> IncludeDirs
    TargetLink --> LinkLibs
    TargetLink --> VulkanDeps
```

Sources: [docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md:5-17](), [docs/faq.md:44-47]()

### Method 2: Manual Integration

Link `libncnn.a` (or `ncnn.lib`) and include the `include/ncnn` directory. If using Vulkan, link your project with `libvulkan.so` (Android) or `MoltenVK` (iOS).

Sources: [docs/how-to-use-and-FAQ/FAQ-ncnn-vulkan.md:60-70](), [docs/how-to-use-and-FAQ/use-ncnn-with-own-project.md:23-37]()

---

## Converting Models to ncnn Format

### Conversion Workflow

PNNX is the modern, recommended tool for converting models from PyTorch or ONNX.

```mermaid
graph LR
    subgraph "Source Frameworks"
        PyTorch["PyTorch Model<br/>nn.Module"]
        ONNX["ONNX Model<br/>.onnx file"]
    end
    
    subgraph "Conversion Tool"
        PNNX["pnnx<br/>Modern converter<br/>(Recommended)"]
        Legacy["Legacy converters<br/>onnx2ncnn<br/>caffe2ncnn"]
    end
    
    subgraph "ncnn Format"
        ParamFile[".ncnn.param<br/>Network structure"]
        BinFile[".ncnn.bin<br/>Model weights"]
    end
    
    PyTorch --> PNNX
    ONNX --> PNNX
    ONNX -.-> Legacy
    
    PNNX --> ParamFile
    PNNX --> BinFile
    Legacy --> ParamFile
    Legacy --> BinFile
```

Sources: [docs/how-to-use-and-FAQ/use-ncnn-with-pytorch-or-onnx.md:14-23](), [docs/faq.md:117-139]()

---

## Running Basic Inference

### C++ Inference Example

The core classes involved are:
- `ncnn::Net` - Network container
- `ncnn::Extractor` - Inference executor
- `ncnn::Mat` - Tensor data structure

```cpp
#include "net.h"
#include "mat.h"

ncnn::Net net;
// Enable Vulkan if needed before loading
net.opt.use_vulkan_compute = 1; // [docs/how-to-use-and-FAQ/FAQ-ncnn-vulkan.md:12]()

net.load_param("model.ncnn.param"); // [docs/faq.md:163-172]()
net.load_model("model.ncnn.bin");

// Prepare input data
ncnn::Mat in = ncnn::Mat::from_pixels(rgb_data, ncnn::Mat::PIXEL_RGB, w, h); // [docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md:27]()
const float mean_vals[3] = {127.5f, 127.5f, 127.5f};
const float norm_vals[3] = {1/127.5f, 1/127.5f, 1/127.5f};
in.substract_mean_normalize(mean_vals, norm_vals); // [docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md:85]()

ncnn::Extractor ex = net.create_extractor(); // [docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md:154]()
ex.input("in0", in); 

ncnn::Mat out;
ex.extract("out0", out); // [docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md:125]()
```

Sources: [docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md:145-160](), [docs/how-to-use-and-FAQ/FAQ-ncnn-vulkan.md:9-13]()

---

## Core System Entities

The following diagram maps high-level concepts to the primary C++ entities in the codebase.

```mermaid
classDiagram
    class Net["ncnn::Net"] {
        +Option opt
        +load_param()
        +load_model()
        +create_extractor()
    }
    class Extractor["ncnn::Extractor"] {
        +input(blob_name, Mat)
        +extract(blob_name, Mat)
    }
    class Mat["ncnn::Mat"] {
        +void* data
        +int w, h, c
        +from_pixels()
        +substract_mean_normalize()
    }
    class Option["ncnn::Option"] {
        +int num_threads
        +bool use_vulkan_compute
        +bool use_fp16_storage
    }
    class Layer["ncnn::Layer"] {
        +forward()
        +forward_inplace()
    }

    Net *-- Option : uses
    Net "1" *-- "many" Layer : composed of
    Net ..> Extractor : creates
    Extractor ..> Mat : inputs/extracts
    Layer ..> Mat : processes
```

Sources: [docs/developer-guide/low-level-operation-api.md:9-30](), [docs/developer-guide/add-custom-layer.zh.md:26-32]()

---

## Common Configuration Options

### Runtime Options (`ncnn::Option`)

| Option | Description | File Context |
|--------|-------------|--------------|
| `use_vulkan_compute` | Enable GPU acceleration | [docs/how-to-use-and-FAQ/FAQ-ncnn-vulkan.md:12]() |
| `num_threads` | Set CPU thread count | [docs/developer-guide/low-level-operation-api.md:10]() |
| `use_fp16_storage` | Enable FP16 storage | [docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md:186]() |
| `use_packing_layout` | Enable element packing | [docs/developer-guide/low-level-operation-api.md:12]() |

Sources: [docs/developer-guide/low-level-operation-api.md:9-12](), [docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md:182-188]()

---

## Troubleshooting

- **Vulkan Initialization Failed:** Ensure your GPU drivers are up to date. On Linux, check `vulkaninfo`. [docs/how-to-build/how-to-build.md:64](), [docs/faq.md:203-210]()
- **Missing Protobuf:** Install `libprotobuf-dev` and `protobuf-compiler`. [docs/faq.md:30-33]()
- **Param is too old:** Regenerate your `.param` and `.bin` files using the latest conversion tools. [docs/faq.md:256-262](), [docs/how-to-use-and-FAQ/FAQ-ncnn-throw-error.md:1-7]()
- **File Open Failed:** Ensure the path to `.param` and `.bin` is correct relative to the working directory. [docs/faq.md:242-246]()
- **Wrong Results:** Check image channel order (RGB vs BGR) and normalization parameters. [docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md:18-37]()

Sources: [docs/faq.md:1-275](), [docs/how-to-use-and-FAQ/FAQ-ncnn-throw-error.md:1-85]()

---

# Page: Core Runtime Architecture

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/allocator.cpp](src/allocator.cpp)
- [src/allocator.h](src/allocator.h)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/command.cpp](src/command.cpp)
- [src/command.h](src/command.h)
- [src/convert_ycbcr.comp](src/convert_ycbcr.comp)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/gpu.cpp](src/gpu.cpp)
- [src/gpu.h](src/gpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.cpp](src/net.cpp)
- [src/net.h](src/net.h)
- [src/option.cpp](src/option.cpp)
- [src/option.h](src/option.h)
- [src/pipeline.cpp](src/pipeline.cpp)
- [src/pipeline.h](src/pipeline.h)
- [src/platform.h.in](src/platform.h.in)
- [src/vulkan_header_fix.h](src/vulkan_header_fix.h)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



## Purpose and Scope

This document explains the fundamental components of ncnn's runtime system that execute neural network inference. It covers the architecture of the `Net` class (network manager), the layer system, tensor data structures (`Mat` and `VkMat`), memory allocators, and the configuration system.

For details on specific subsystems, see:
- Network loading and inference pipeline: [Network Loading and Inference Pipeline](#2.1)
- Layer implementation details: [Layer System and Registry](#2.2)
- Tensor data structure internals: [Mat and Tensor Data Structures](#2.3)
- Memory allocation strategies: [Memory Allocators](#2.4)
- Configuration options: [Option and Configuration System](#2.5)

## Core Components Overview

The runtime system consists of five primary components that work together to execute neural network inference:

```mermaid
graph TB
    Net["ncnn::Net<br/>src/net.h:27"]
    Layer["ncnn::Layer<br/>src/layer.h:20"]
    Mat["ncnn::Mat<br/>src/mat.h:50"]
    Allocator["ncnn::Allocator<br/>src/allocator.h:142"]
    Option["ncnn::Option<br/>src/option.h:22"]
    
    Net -->|"std::vector&lt;Layer*&gt; layers"| Layer
    Net -->|"create_extractor()"| Extractor["ncnn::Extractor<br/>src/net.h:167"]
    Layer -->|"forward(Mat&, Mat&, Option&)"| Mat
    Mat -->|"data allocated by"| Allocator
    Option -->|"Net::opt"| Net
    Option -->|"passed to Layer::forward()"| Layer
    Option -->|"blob_allocator<br/>workspace_allocator"| Allocator
    
    Extractor -->|"std::vector&lt;Mat&gt; blob_mats"| Mat
    Extractor -->|"invokes Layer::forward()"| Layer
```

**Diagram: Core Runtime Component Relationships (C++ Entity Level)**

Sources: [src/net.h:27-164](), [src/layer.h:20-141](), [src/mat.h:50-336](), [src/allocator.h:142-148](), [src/option.h:22-85]()

## Net Class - Network Manager

The `Net` class serves as the top-level container for a neural network model. It manages the network topology, layer instances, blob definitions, and provides the factory for creating `Extractor` instances that perform inference.

### Net Responsibilities

The `Net` class (defined in [src/net.h:27-164]()) is the public interface for loading and managing a neural network model. It uses the pimpl pattern: all mutable state is owned by the `NetPrivate` class ([src/net.cpp:27-84]()), which contains `std::vector<Blob>` for blob topology, `std::vector<Layer*>` for instantiated layer objects, local `PoolAllocator` instances for blob and workspace memory ([src/net.cpp:69-70]()), and optional Vulkan state ([src/net.cpp:76-83]()). The public `Net::opt` member ([src/net.h:37]()) is an `Option` struct that must be configured before calling any load method.

```mermaid
graph LR
    subgraph "ncnn::Net members"
        Blobs["std::vector&lt;Blob&gt; blobs<br/>topology definition"]
        Layers["std::vector&lt;Layer*&gt; layers<br/>computation units"]
        CustomReg["layer_creator_func<br/>custom_layer_registry"]
        NetOpt["Option opt<br/>src/net.h:37"]
    end
    
    LoadParam["int load_param(const char*)<br/>int load_param_bin(const char*)"]
    LoadModel["int load_model(const char*)"]
    CreateExt["Extractor create_extractor() const<br/>src/net.h:131"]
    
    LoadParam -->|"parses .param"| Blobs
    LoadParam -->|"calls create_custom_layer()<br/>or layer_to_index()"| Layers
    LoadModel -->|"calls Layer::load_model(ModelBin&)"| Layers
    NetOpt -->|"Layer::create_pipeline(opt)"| Layers
    CreateExt -->|"new ExtractorPrivate"| Extractor["ncnn::Extractor<br/>src/net.h:167"]
    
    Layers -->|"shared read-only"| Extractor
    Blobs -->|"blob_count copied"| Extractor
```

**Diagram: Net Class Structure and Lifecycle (Method Level)**

Sources: [src/net.h:27-164](), [src/net.cpp:27-84]()

### Network Loading API

The `Net` class provides multiple loading methods to support different deployment scenarios:

| Method Signature | Return Type | Use Case |
|------------------|-------------|----------|
| `int load_param(const char* protopath)` | 0 on success | Load text .param file from filesystem |
| `int load_param_bin(const char* protopath)` | 0 on success | Load binary .param.bin from filesystem |
| `int load_model(const char* modelpath)` | 0 on success | Load weight .bin file from filesystem |
| `size_t load_param(const unsigned char* mem)` | bytes consumed | Load .param from memory buffer |
| `size_t load_model(const unsigned char* mem)` | bytes consumed | Reference weights in memory (zero-copy) |
| `int load_param(const DataReader& dr)` | 0 on success | Custom I/O via DataReader interface |
| `int load_model(const DataReader& dr)` | 0 on success | Custom I/O for weights |

The memory-based `load_model(const unsigned char*)` does **not** copy weight data; the memory pointer must remain valid during the `Net` lifetime ([src/net.cpp:886-896]()). For encrypted or specialized models, implement a custom `DataReader` subclass ([src/datareader.h]()).

Sources: [src/net.h:60-108](), [src/net.cpp:616-1052]()

### Layer Registration and Creation

The `Net` class maintains layer factories through a two-tier dispatch system:

```mermaid
graph TB
    subgraph "Layer Creation Flow"
        TypeName["Layer type<br/>(const char* or int)"]
        BuiltinReg["layer_registry[]<br/>src/layer.cpp"]
        CustomReg["Net::custom_layer_to_index()<br/>Net::create_custom_layer()"]
        
        TypeName -->|"1. Net::register_custom_layer()"| CustomReg
        CustomReg -->|"if found"| CustomCreator["layer_creator_func creator<br/>from custom_layer_registry"]
        CustomReg -->|"if not found"| BuiltinReg
        BuiltinReg -->|"layer_to_index(type)<br/>create_layer(index)"| BuiltinCreator["layer_registry[i].creator()"]
        
        CustomCreator --> LayerInst["Layer* instance"]
        BuiltinCreator --> LayerInst
        
        LayerInst -->|"Layer::load_param(ParamDict&)"| InitParams["Parse layer params"]
        InitParams -->|"Layer::load_model(ModelBin&)"| InitWeights["Load weights"]
        InitWeights -->|"Layer::create_pipeline(Option&)"| InitPipeline["Setup resources"]
    end
```

**Diagram: Layer Factory and Initialization (Function Level)**

The `layer_registry[]` array is auto-generated by CMake at build time ([src/CMakeLists.txt:185-191]()). Each entry contains a `layer_creator_func` function pointer that returns a new `Layer*` instance.

Sources: [src/net.h:50-57](), [src/layer.cpp:143-196](), [src/CMakeLists.txt:66-175]()

## Extractor - Inference Session

The `Extractor` class (defined in [src/net.h:167-248]()) represents a single inference session. It manages the lifecycle of intermediate blobs and invokes layers in topological order.

### Extractor State Management

```mermaid
graph TB
    subgraph "Extractor Lifecycle"
        Create["Net::create_extractor() const<br/>returns Extractor"]
        Input["int input(const char* blob_name, const Mat& in)<br/>int input(int blob_index, const Mat& in)"]
        Execute["Internal: extract()<br/>executes layers in topology order"]
        Extract["int extract(const char* blob_name, Mat& feat, int type=0)<br/>int extract(int blob_index, Mat& feat, int type=0)"]
        Clear["void clear()<br/>releases blob_mats"]
    end
    
    Create --> Configure["Configuration Phase"]
    Configure -->|"void set_light_mode(bool)"| LightMode["light_mode flag"]
    Configure -->|"void set_blob_allocator(Allocator*)"| BlobAlloc["local_blob_allocator"]
    Configure -->|"void set_workspace_allocator(Allocator*)"| WorkAlloc["local_workspace_allocator"]
    
    Configure --> Input
    Input -->|"blob_mats[index] = in"| BlobStorage["std::vector&lt;Mat&gt; blob_mats<br/>ExtractorPrivate member"]
    Input --> Execute
    
    Execute -->|"layers[i]->forward(bottom, top, opt)"| LayerForward["Layer::forward()"]
    LayerForward -->|"stores in blob_mats[]"| IntermBlobs["Intermediate Mat objects"]
    IntermBlobs -->|"if lightmode=true"| Recycle["Mat::release()<br/>refcount decrement"]
    
    Execute --> Extract
    Extract -->|"feat = blob_mats[index]"| BlobStorage
    Extract --> Clear
```

**Diagram: Extractor Inference Flow (Implementation Level)**

The actual execution logic resides in `NetPrivate::forward_layer()` ([src/net.cpp:123-189]()), which is called recursively by the `Extractor`. It performs layout conversion logic via `NetPrivate::convert_layout()` ([src/net.cpp:358-549]()) before layer execution to ensure data satisfies requirements.

Sources: [src/net.h:166-248](), [src/net.cpp:123-189](), [src/net.cpp:358-549]()

### Light Mode Optimization

The `Extractor` supports "light mode" (controlled via `void set_light_mode(bool enable)` in [src/net.h:184]()) to reduce peak memory usage:

- **Light Mode Enabled (default)**: Intermediate `Mat` objects are released immediately after their last consumer layer finishes execution. This is managed by decrementing the `Mat` reference count ([src/mat.h:134]()).
- **Light Mode Disabled**: All intermediate `Mat` objects are retained in `blob_mats[]` until the `Extractor` is cleared, allowing for layer-by-layer debugging.

Sources: [src/net.h:181-184](), [src/net.cpp:123-189]()

## Layer System Architecture

Layers are the fundamental computation units. The `Layer` base class ([src/layer.h:20-141]()) defines the interface, while architecture-specific implementations provide optimizations.

### Layer Implementation Selection

NCNN uses a multi-level dispatch system to select the optimal layer implementation at runtime in `create_layer(int index)` ([src/layer.cpp:198-273]()):

```mermaid
graph TB
    LayerRequest["create_layer(int index)<br/>called by Net::load_param()"]
    
    LayerRequest --> CheckVulkan{"opt.use_vulkan_compute<br/>& layer_registry[index].support_vulkan?"}
    CheckVulkan -->|"true"| VulkanPath["return layer_registry_vulkan[index].creator()"]
    CheckVulkan -->|"false"| CPUPath["CPU dispatch"]
    
    CPUPath --> CheckRuntimeCPU{"NCNN_RUNTIME_CPU<br/>defined at compile time?"}
    CheckRuntimeCPU -->|"true"| DynamicDispatch["Runtime ISA detection"]
    CheckRuntimeCPU -->|"false"| StaticArch["layer_registry_arch[index].creator()"]
```

**Diagram: Layer Implementation Selection (Function Call Level)**

CPU capabilities are detected at runtime (e.g., AVX512, NEON, RVV) through platform-specific logic in `cpu.cpp` ([src/cpu.cpp:521-866]()).

Sources: [src/layer.cpp:198-273](), [src/cpu.cpp:521-866](), [src/platform.h.in:25]()

## Memory Management and Configuration

### Memory Allocators
Memory management is built on the `Allocator` interface ([src/allocator.h:142-148]()). The primary CPU allocator is `PoolAllocator` ([src/allocator.h:151-177]()), which uses a budget/payout system to reuse memory blocks. `PoolAllocator` provides methods like `set_size_compare_ratio` ([src/allocator.cpp:82-91]()) and `set_size_drop_threshold` ([src/allocator.cpp:93-96]()) to tune recycling behavior. For GPU execution, `VkAllocator` variants manage specialized memory types ([src/allocator.h:261-306]()).

### Option System
The `Option` class ([src/option.h:22-85]()) centralizes runtime configuration:
- **Execution**: `num_threads` ([src/option.h:32]()), `use_vulkan_compute` ([src/option.h:44]()), `use_local_pool_allocator` ([src/option.h:46]()).
- **Precision**: `use_fp16_storage` ([src/option.h:54]()), `use_fp16_arithmetic` ([src/option.h:55]()), `use_int8_inference` ([src/option.h:56]()).
- **Optimizations**: `use_winograd_convolution` ([src/option.h:49]()), `use_sgemm_convolution` ([src/option.h:50]()).

Sources: [src/allocator.h:142-306](), [src/allocator.cpp:30-200](), [src/option.h:22-85]()

---

# Page: Network Loading and Inference Pipeline

# Network Loading and Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/datareader.cpp](src/datareader.cpp)
- [src/datareader.h](src/datareader.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer/memorydata.cpp](src/layer/memorydata.cpp)
- [src/layer/memorydata.h](src/layer/memorydata.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/modelbin.cpp](src/modelbin.cpp)
- [src/modelbin.h](src/modelbin.h)
- [src/net.h](src/net.h)
- [src/paramdict.cpp](src/paramdict.cpp)
- [src/paramdict.h](src/paramdict.h)
- [src/platform.h.in](src/platform.h.in)
- [src/simplestl.cpp](src/simplestl.cpp)
- [src/simplestl.h](src/simplestl.h)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_paramdict.cpp](tests/test_paramdict.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)
- [tools/ncnn2mem.cpp](tools/ncnn2mem.cpp)

</details>



This document details the complete process of loading neural network models into ncnn and executing inference, including the `.param` and `.bin` file formats, the `Net` class loading mechanism, the `Extractor` inference pipeline, layer execution with automatic dependency resolution, and data layout conversions between layers.

---

## Model File Format

ncnn uses two files to represent a neural network model:

| File Type | Extension | Format | Content |
|-----------|-----------|---------|---------|
| Parameter File | `.param` | Text or Binary | Network structure: layer types, connections, parameters |
| Model File | `.bin` | Binary | Weight data: convolution filters, batch norm parameters, etc. |

The `.param` file can be in text format (human-readable) or binary format (compact). The binary format uses a more efficient encoding and is preferred for deployment.

**Text .param Format:**
The first line contains a magic number (`7767517`). The second line contains the layer count and blob count. Subsequent lines define layers.
[src/net.cpp:1102-1110]()

**Binary .param Format:**
The binary format uses the magic number `0x007685DD`.
[src/net.cpp:1053-1065]()

The `.bin` file contains raw weight data in the order layers are defined. Layers load their specific weights via the `ModelBin` interface.
[src/modelbin.h:23-45]()

**Sources:** [src/net.cpp:1049-1420](), [src/modelbin.cpp:1-100](), [src/modelbin.h:23-45]()

---

## Net Class Architecture

The `Net` class provides the public API while delegating implementation to `NetPrivate`.

### Code Entity Relationship Diagram

```mermaid
graph TB
    subgraph "Public_API_Space"
        Net["ncnn::Net"]
        Extractor["ncnn::Extractor"]
    end
    
    subgraph "Implementation_Space_NetPrivate"
        NetP["ncnn::NetPrivate"]
        Blobs["std::vector<Blob>_blobs"]
        Layers["std::vector<Layer*>_layers"]
        Opt["ncnn::Option_opt"]
    end
    
    subgraph "Memory_and_GPU_Space"
        Alloc["ncnn::PoolAllocator*_local_blob_allocator"]
        VkDev["const_ncnn::VulkanDevice*_vkdev"]
        PipeCache["ncnn::PipelineCache*_pipeline_cache"]
    end
    
    Net --> NetP
    NetP --> Blobs
    NetP --> Layers
    NetP --> Opt
    NetP --> Alloc
    NetP --> VkDev
    NetP --> PipeCache
    Extractor --> NetP
```

**Key Members:**
- `blobs`: Vector of `Blob` structures representing intermediate tensors. Each blob tracks its producer and consumer layers. [src/net.h:141-141]()
- `layers`: Vector of `Layer*` pointers representing the computational operations. [src/net.h:142-142]()
- `input_indexes` / `output_indexes`: Identification of network entry and exit points. [src/net.h:134-135]()

**Sources:** [src/net.h:27-164](), [src/net.cpp:27-84]()

---

## Network Loading Process

### 1. Loading Parameter File
The `Net::load_param` function parses the network topology.
1. **Magic Number Validation**: Identifies text vs binary format. [src/net.cpp:1053-1065]()
2. **Layer Instantiation**: For each layer entry, `Net` calls `create_layer` (or looks up in the registry) to instantiate the specific `Layer` subclass. [src/net.cpp:1118-1123]()
3. **ParamDict Parsing**: Layer-specific attributes are parsed into a `ParamDict`. [src/paramdict.cpp:263-273]()

### 2. Loading Model Weights
The `Net::load_model` function populates layer weights.
1. **ModelBin Wrapper**: Weights are accessed via a `DataReader` wrapped in a `ModelBin`. [src/modelbin.cpp:34-54]()
2. **Layer Weight Loading**: Each layer's `load_model(const ModelBin& mb)` is called. [src/net.cpp:1645-1645]()
3. **Vulkan Pipeline Preparation**: If Vulkan is enabled, `layer->create_pipeline(opt)` is called to compile shaders and prepare GPU resources. [src/net.cpp:1680-1680]()

**Sources:** [src/net.cpp:1049-1420](), [src/net.cpp:1611-1696](), [src/paramdict.cpp:1-160](), [src/modelbin.cpp:1-54]()

---

## Inference Execution Pipeline

### Extractor and Forward Pass
The `Extractor` class manages the state for a single inference call. It uses a recursive, lazy-evaluation strategy implemented in `NetPrivate::forward_layer`.

```mermaid
graph TD
    Start["extractor.extract(blob_idx, out_mat)"]
    CheckReady{"blob_mats[idx].dims_!=_0?"}
    CallForward["NetPrivate::forward_layer(producer_idx)"]
    ResolveDeps["For_each_bottom_blob:_recursive_forward_layer()"]
    Convert["NetPrivate::convert_layout()"]
    Execute["NetPrivate::do_forward_layer()"]
    Finish["Return_out_mat"]

    Start --> CheckReady
    CheckReady -- "No" --> CallForward
    CallForward --> ResolveDeps
    ResolveDeps --> Convert
    Convert --> Execute
    Execute --> CheckReady
    CheckReady -- "Yes" --> Finish
```

**Key Execution Logic:**
- **Recursive Resolution**: `forward_layer` checks if input blobs are ready. If not, it calls `forward_layer` on the producer layer of that blob. [src/net.cpp:138-142]()
- **Feature Masking**: Options like FP16 or INT8 can be masked per layer using `get_masked_option`. [src/net.cpp:100-121]()
- **Inplace Support**: Layers can define `forward_inplace` to modify tensors without additional allocation. [src/layer.cpp:92-100]()

**Sources:** [src/net.cpp:123-189](), [src/net.cpp:192-260](), [src/layer.cpp:64-100]()

---

## Data Layout Conversions

### Precision and Packing
ncnn automatically handles transitions between different data formats during the forward pass in `NetPrivate::convert_layout`.

1. **Precision Conversion**: Transitions between FP32, FP16, BF16, and INT8 based on the `Option` settings and layer requirements. [src/net.cpp:103-115]()
2. **Element Packing**: Groups channels (e.g., `pack4`, `pack8`) to utilize SIMD instructions (NEON, AVX). [src/cpu.cpp:224-238]()
   - Runtime detection of features like `cpu_support_x86_avx2` or `cpu_support_arm_neon` informs the packing strategy. [src/cpu.h:47-82]()
3. **Vulkan Layout**: For GPU inference, `convert_layout` handles transitions between `VkMat` (buffer-based) and `VkImageMat` (image-based) if required by the layer's Vulkan implementation. [src/net.cpp:41-44]()

**Sources:** [src/net.cpp:41-49](), [src/cpu.cpp:224-238](), [src/cpu.h:43-120](), [src/net.h:208-220]()

---

# Page: Layer System and Registry

# Layer System and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer/flatten.cpp](src/layer/flatten.cpp)
- [src/layer/flatten.h](src/layer/flatten.h)
- [src/layer/packing.cpp](src/layer/packing.cpp)
- [src/layer/packing.h](src/layer/packing.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.h](src/net.h)
- [src/platform.h.in](src/platform.h.in)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



## Purpose and Scope

This document describes ncnn's layer registration and instantiation system. It covers how layers (computational operations) are registered at build time through CMake macros, how the factory pattern enables runtime layer creation, and how the system selects optimal platform-specific implementations. For information about how layers execute during inference, see [Network Loading and Inference Pipeline](2.1). For details on specific layer implementations, see [CPU Layer Implementations](4) and [Vulkan Layer Implementations](3.4).

## Layer Base Class Architecture

The `Layer` class serves as the abstract base for all computational operations in ncnn. Each layer type (Convolution, Pooling, ReLU, etc.) inherits from this base and implements the forward pass computation.

Title: Layer Class Hierarchy and Interface
```mermaid
graph TB
    Layer["Layer<br/>(src/layer.h)"]
    Convolution["Convolution<br/>(src/layer/convolution.h)"]
    Pooling["Pooling<br/>(src/layer/pooling.h)"]
    ReLU["ReLU<br/>(src/layer/relu.h)"]
    ConvolutionArm["Convolution_arm<br/>(src/layer/arm/convolution_arm.h)"]
    ConvolutionX86["Convolution_x86<br/>(src/layer/x86/convolution_x86.h)"]
    
    Layer --> Convolution
    Layer --> Pooling
    Layer --> ReLU
    Convolution --> ConvolutionArm
    Convolution --> ConvolutionX86
    
    Layer --> |"virtual int"| forward["forward()"]
    Layer --> |"virtual int"| forward_inplace["forward_inplace()"]
    Layer --> |"virtual int"| load_param["load_param()"]
    Layer --> |"virtual int"| load_model["load_model()"]
    Layer --> |"virtual int"| create_pipeline["create_pipeline()"]
```
Sources: [src/layer.h:20-141](), [src/layer.cpp:14-141]()

**Core Layer Interface**

The `Layer` base class defines the standard interface that all layers must implement:

| Method | Purpose |
|--------|---------|
| `load_param()` | Parse layer parameters from the `ParamDict` network definition [src/layer.h:30]() |
| `load_model()` | Load layer weights from the `ModelBin` binary model file [src/layer.h:34]() |
| `create_pipeline()` | Initialize resources (e.g., SIMD constants or internal sub-layers) [src/layer.h:38]() |
| `forward()` | Execute the layer computation (out-of-place) [src/layer.h:94-95]() |
| `forward_inplace()` | Execute the layer computation (in-place) [src/layer.h:99-100]() |
| `destroy_pipeline()` | Clean up resources [src/layer.h:42]() |

**Layer Capability Flags**

The base class contains boolean flags that declare each layer's capabilities, allowing the engine to optimize data flow and select implementations:

```cpp
// From src/layer.h
bool one_blob_only;              // Layer has exactly one input and one output
bool support_inplace;            // Layer can modify input buffer in-place
bool support_vulkan;             // Layer has GPU implementation
bool support_packing;            // Layer supports packed data layouts (pack1/4/8)
bool support_bf16_storage;       // Layer supports BF16 precision
bool support_fp16_storage;       // Layer supports FP16 precision
bool support_int8_storage;       // Layer supports INT8 precision
```
Sources: [src/layer.h:45-86](), [src/layer.cpp:14-38]()

## Layer Type System

ncnn uses a dual identification system for layers: integer type indices and string type names. The type index is the primary identifier used internally, while string names are used for human-readable network definitions (`.param` files).

**Type Index Enumeration**

The `LayerType` namespace contains compile-time constants for all built-in layers. This is generated into `layer_type_enum.h` during the build process based on `ncnn_add_layer` calls in `src/CMakeLists.txt`.

**Type String Mapping**

String-to-index conversion is performed by `layer_to_index()` functions (when `NCNN_STRING` is enabled). These use compile-time generated lookup tables in `layer_registry.h`.

Sources: [src/layer.h:181-189](), [src/layer.cpp:148-157](), [src/CMakeLists.txt:62-175]()

## Build-Time Layer Registration

The layer registration system uses CMake macros to generate C++ code at build time. This approach enables compile-time selection of which layers to include and automatic generation of registration tables.

Title: Build-Time Code Generation Flow
```mermaid
graph LR
    CMakeLists["src/CMakeLists.txt<br/>ncnn_add_layer()"]
    Macro["cmake/ncnn_add_layer.cmake"]
    Template1["src/layer_declaration.h.in"]
    Template2["src/layer_registry.h.in"]
    Template3["src/layer_type_enum.h.in"]
    
    Gen1["layer_declaration.h<br/>#include statements"]
    Gen2["layer_registry.h<br/>factory arrays"]
    Gen3["layer_type_enum.h<br/>type constants"]
    
    CMakeLists -->|"foreach layer"| Macro
    Macro --> Template1
    Macro --> Template2
    Macro --> Template3
    Template1 --> Gen1
    Template2 --> Gen2
    Template3 --> Gen3
```
Sources: [src/CMakeLists.txt:185-190](), [cmake/ncnn_add_layer.cmake:82-140]()

**The ncnn_add_layer Macro**

The primary CMake macro `ncnn_add_layer()` is invoked for each layer type in `src/CMakeLists.txt`. It performs the following:
1. Checks if the layer is enabled via `WITH_LAYER_<name>` option [cmake/ncnn_add_layer.cmake:87-89]().
2. Adds the base layer source files (e.g., `src/layer/convolution.cpp`) to the build [cmake/ncnn_add_layer.cmake:97]().
3. Searches for architecture-specific implementations (e.g., `src/layer/arm/convolution_arm.cpp`) [cmake/ncnn_add_layer.cmake:101-105]().
4. If `NCNN_VULKAN` is enabled, searches for Vulkan implementations (e.g., `src/layer/vulkan/convolution_vulkan.cpp`) [cmake/ncnn_add_layer.cmake:107-111]().
5. Appends entries to the code generation templates to build the `layer_registry` [cmake/ncnn_add_layer.cmake:114-125]().

Sources: [cmake/ncnn_add_layer.cmake:82-130](), [src/CMakeLists.txt:66-175]()

**Platform-Specific Variant Generation**

For architectures requiring multiple instruction set variants (like x86 SSE/AVX/AVX2), the macro `ncnn_add_arch_opt_layer` generates separate compilation units with specific compiler flags:

```cmake
# Example of generating an AVX2 variant
ncnn_add_arch_opt_layer(Convolution x86_avx2 "-mavx2 -mfma")
```
This macro copies the base architecture source, rewrites the class name (e.g., `Convolution_x86` to `Convolution_x86_avx2`), and compiles it with the specified flags [cmake/ncnn_add_layer.cmake:2-46]().

Sources: [cmake/ncnn_add_layer.cmake:2-46]()

## Runtime Layer Creation and Dispatch

At runtime, ncnn uses a factory pattern to instantiate layers. The `Net` class uses `create_layer()` to generate the appropriate implementation based on the current platform and options.

Title: Runtime Layer Dispatch Mechanism
```mermaid
graph TD
    Net_load["Net::load_param()"]
    CreateLayer["create_layer(index)"]
    CheckRuntime["NCNN_RUNTIME_CPU?"]
    
    DetectCPU["cpu.cpp<br/>cpu_support_x86_avx2()"]
    SelectRegistry["Select layer_registry_avx2"]
    
    CallCreator["Call creator()"]
    NewLayer["new Layer_final"]
    
    Net_load --> CreateLayer
    CreateLayer --> CheckRuntime
    CheckRuntime -->|"Yes"| DetectCPU
    DetectCPU --> SelectRegistry
    SelectRegistry --> CallCreator
    CheckRuntime -->|"No"| CallCreator
    CallCreator --> NewLayer
```
Sources: [src/layer.cpp:143-410](), [src/net.h:155-157](), [src/cpu.cpp:224-238]()

**Architecture-Specific Implementation Dispatch**

The framework utilizes an internal wrapper class `Layer_final` [src/layer.cpp:199-258]() which manages the lifecycle of both CPU and Vulkan layer implementations. It ensures that properties such as `bottoms`, `tops`, and `featmask` are synchronized between the implementation instances [src/layer.cpp:208-232](). During `load_param`, `Layer_final` attempts to initialize the Vulkan implementation if available and supported by the device; otherwise, it falls back to the CPU implementation [src/layer.cpp:280-297]().

Sources: [src/layer.cpp:199-297](), [src/net.h:147-157]()

**Runtime CPU Dispatch**

When `NCNN_RUNTIME_CPU` is enabled (default on many platforms [src/CMakeLists.txt:84]()), the framework detects CPU features at startup [src/cpu.cpp:182-246](). It maintains multiple registry tables:
- `layer_registry`: Generic implementations.
- `layer_registry_arm82`: ARMv8.2+ (FP16/DotProd) optimized.
- `layer_registry_avx2`: x86 AVX2 optimized.

The `create_layer` function selects the creator from the most advanced registry supported by the current hardware [src/layer.cpp:314-350]().

Sources: [src/cpu.h:43-118](), [src/layer.cpp:314-350](), [src/cpu.cpp:182-246]()

## Custom Layer Registration

Applications can extend ncnn by registering custom layers. This allows users to implement operations not present in the core library or override built-in behaviors.

**Registration API**

Custom layers can be registered by string name (if `NCNN_STRING` is enabled) or by a custom index:

```cpp
// From src/net.h
int register_custom_layer(const char* type, layer_creator_func creator, layer_destroyer_func destroyer = 0, void* userdata = 0);
int register_custom_layer(int index, layer_creator_func creator, layer_destroyer_func destroyer = 0, void* userdata = 0);
```
Sources: [src/net.h:52-57]()

**Implementation Detail**

Custom layers are managed via the `Net` class. During model loading, if a layer type is not found in the built-in `layer_registry`, the engine searches the custom registry. Built-in layers can also be "overwritten" by registering a custom creator for an existing type name [src/net.h:149-157]().

Sources: [src/net.h:49-57](), [src/c_api.cpp:15-31]()

## Vulkan Shader Registry

For GPU acceleration, ncnn employs a similar registration system for SPIR-V shaders. Shaders are compiled from `.comp` files and embedded as hexadecimal data in the binary.

1. **Compilation**: GLSL shaders are compiled to SPIR-V.
2. **Embedding**: The `ncnn_add_shader` macro converts SPIR-V to C++ headers (e.g., `vulkan_activation.comp.hex.h`) [src/CMakeLists.txt:178-179]().
3. **Registry**: Templates like `layer_shader_registry.h.in` are used to map shader type enums to the embedded bytecode at build time [src/CMakeLists.txt:188-190]().

Sources: [src/CMakeLists.txt:177-190](), [cmake/ncnn_add_shader.cmake:1-10]()

---

# Page: Mat and Tensor Data Structures

# Mat and Tensor Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/layer/arm/cast_arm.cpp](src/layer/arm/cast_arm.cpp)
- [src/layer/arm/cast_arm.h](src/layer/arm/cast_arm.h)
- [src/layer/arm/convolution_7x7_pack1to4_bf16s.h](src/layer/arm/convolution_7x7_pack1to4_bf16s.h)
- [src/layer/arm/packing_arm.cpp](src/layer/arm/packing_arm.cpp)
- [src/layer/arm/packing_arm.h](src/layer/arm/packing_arm.h)
- [src/layer/arm/padding_arm.cpp](src/layer/arm/padding_arm.cpp)
- [src/layer/arm/padding_arm.h](src/layer/arm/padding_arm.h)
- [src/layer/arm/padding_pack4.h](src/layer/arm/padding_pack4.h)
- [src/layer/arm/padding_pack4_bf16s_fp16s.h](src/layer/arm/padding_pack4_bf16s_fp16s.h)
- [src/layer/cast.cpp](src/layer/cast.cpp)
- [src/layer/cast.h](src/layer/cast.h)
- [src/layer/padding.cpp](src/layer/padding.cpp)
- [src/layer/padding.h](src/layer/padding.h)
- [src/layer/vulkan/absval_vulkan.cpp](src/layer/vulkan/absval_vulkan.cpp)
- [src/layer/x86/cast_bf16.h](src/layer/x86/cast_bf16.h)
- [src/layer/x86/cast_fp16.h](src/layer/x86/cast_fp16.h)
- [src/layer/x86/cast_x86.cpp](src/layer/x86/cast_x86.cpp)
- [src/layer/x86/cast_x86_avx2.cpp](src/layer/x86/cast_x86_avx2.cpp)
- [src/layer/x86/cast_x86_avx512bf16.cpp](src/layer/x86/cast_x86_avx512bf16.cpp)
- [src/layer/x86/cast_x86_f16c.cpp](src/layer/x86/cast_x86_f16c.cpp)
- [src/mat.cpp](src/mat.cpp)
- [src/mat.h](src/mat.h)
- [src/mat_pixel.cpp](src/mat_pixel.cpp)
- [src/mat_pixel_android.cpp](src/mat_pixel_android.cpp)
- [src/mat_pixel_drawing.cpp](src/mat_pixel_drawing.cpp)
- [src/mat_pixel_drawing_font.h](src/mat_pixel_drawing_font.h)
- [src/mat_pixel_resize.cpp](src/mat_pixel_resize.cpp)
- [tests/test_cast.cpp](tests/test_cast.cpp)
- [tests/test_mat_pixel.cpp](tests/test_mat_pixel.cpp)
- [tests/test_mat_pixel_resize.cpp](tests/test_mat_pixel_resize.cpp)
- [tests/test_packing.cpp](tests/test_packing.cpp)

</details>



## Purpose and Scope

This page documents the core tensor data structures in ncnn: `Mat`, `VkMat`, and `VkImageMat`. These classes represent multi-dimensional arrays for CPU and GPU computation, providing memory management, dimension tracking, and support for packed SIMD layouts. 

The `Mat` class is the fundamental building block for CPU-based inference, handling everything from raw image pixel ingestion to high-dimensional feature map storage.

---

## Mat Class Overview

The `Mat` class is ncnn's primary CPU tensor representation, supporting 1D vectors, 2D images, 3D feature maps, and 4D volumes with flexible element packing for SIMD optimization.

### Core Data Members

The following diagram maps the natural language concepts of tensor management to the specific members and classes defined in the `ncnn` namespace.

**Natural Language to Code Entity Space: Mat Structure**
```mermaid
classDiagram
    class Mat {
        +void* data
        +int* refcount
        +size_t elemsize
        +int elempack
        +Allocator* allocator
        +int dims
        +int w
        +int h
        +int d
        +int c
        +size_t cstep
        +create(int w, size_t elemsize, Allocator* allocator)
        +clone(Allocator* allocator)
        +reshape(int w, int h, int c)
        +channel(int c)
        +release()
    }
    
    class Allocator {
        <<interface>>
        +fastMalloc(size_t size)
        +fastFree(void* ptr)
    }
    
    class PoolAllocator {
        +fastMalloc(size_t size)
        +fastFree(void* ptr)
    }
    
    Mat --> Allocator : "uses for memory"
    PoolAllocator --|> Allocator : "implements"
```

**Sources:** [src/mat.h:50-336](), [src/allocator.h:29-50]()

### Dimension Configurations

The `Mat` class uses a fixed set of dimension variables (`w`, `h`, `d`, `c`) to represent different tensor ranks. The interpretation of these variables changes based on the `dims` member.

| dims | Layout | Dimensions Used | Interpretation |
|------|--------|-----------------|----------------|
| 1 | `w` | w only | 1D vector (e.g., fully-connected output) |
| 2 | `w × h` | w, h | 2D matrix (e.g., single channel image) |
| 3 | `w × h × c` | w, h, c | 3D tensor (e.g., feature maps) |
| 4 | `w × h × d × c` | w, h, d, c | 4D tensor (e.g., 3D convolution volumes) |

**Sources:** [src/mat.h:327-336](), [src/mat.cpp:25-32]()

---

## Memory Layout and Element Packing

### Channel-First Layout (CHW)

ncnn uses **channel-first (CHW)** memory layout by default, where channels are the outermost dimension. This differs from frameworks using HWC layouts (like OpenCV or TensorFlow).

```mermaid
graph TD
    subgraph "3D Tensor Memory Layout (CHW)"
        Channel0["Channel 0<br/>(w × h elements)"]
        Channel1["Channel 1<br/>(w × h elements)"]
        ChannelN["Channel c-1<br/>(w × h elements)"]
    end
    
    Channel0 --> Channel1
    Channel1 --> ChannelN
    
    subgraph "Memory Address Space"
        Addr0["data + 0"]
        Addr1["data + cstep × elemsize"]
        AddrN["data + (c-1) × cstep × elemsize"]
    end
    
    Channel0 -.-> Addr0
    Channel1 -.-> Addr1
    ChannelN -.-> AddrN
```

The `cstep` member specifies the number of elements between consecutive channels, typically aligned to 16 bytes for SIMD efficiency:

```cpp
// Example of cstep calculation for 3D Mat
// From src/mat.cpp:309
cstep = alignSize((size_t)w * h * elemsize, 16) / elemsize;
```

**Sources:** [src/mat.cpp:239-244](), [src/mat.cpp:309-344]()

### Element Packing for SIMD

Element packing (`elempack`) allows multiple consecutive channels to be stored together in a single "packed" element. This allows SIMD units (NEON, AVX, RVV) to process multiple channels in a single instruction.

| elempack | Architecture | Register Type | Channel Grouping |
|----------|-------------|---------------|------------------|
| 1 | Generic | Scalar | No packing |
| 4 | ARM NEON / SSE | 128-bit | 4 channels packed |
| 8 | AVX / ARM FP16 | 256-bit (AVX) / 128-bit FP16 | 8 channels packed |
| 16 | AVX-512 | 512-bit | 16 channels packed |

When `elempack > 1`, the `elemsize` member is multiplied by the pack factor. For example, a packed FP32 tensor with `elempack=4` has an `elemsize` of 16 bytes (4 bytes * 4).

The `Packing` layer is responsible for converting between different `elempack` values during inference. Architecture-specific implementations like `Packing_arm` handle optimized packing transitions using intrinsics like `vld4q_f32` and `vst4q_f32`.

**Sources:** [src/mat.h:318-322](), [src/layer/arm/cast_arm.cpp:53-69](), [src/mat.cpp:346-351](), [src/layer/arm/packing_arm.cpp:128-140](), [src/layer/packing.cpp:8-12]()

---

## Element Size and Precision

The `elemsize` member indicates the total bytes per packed element. Precision conversion is handled by the `Cast` layer family (e.g., `Cast_arm`, `Cast_x86`).

| Precision | type_to ID | elempack=1 | elempack=4 |
|-----------|-----------|-----------|-----------|
| float32 | 1 | 4 bytes | 16 bytes |
| float16 | 2 | 2 bytes | 8 bytes |
| int8 | 3 | 1 byte | 4 bytes |
| bfloat16 | 4 | 2 bytes | 8 bytes |

The `elembits()` function returns the bit-width of a single scalar within the pack:
```cpp
// src/mat.h:181
int elembits() const; 
```

**Sources:** [src/mat.h:312-316](), [src/layer/arm/cast_arm.cpp:44-70](), [src/layer/x86/cast_x86.cpp:43-69](), [src/layer/cast.cpp:56-76]()

---

## Reference Counting and Memory Management

### Automatic Reference Counting

`Mat` uses reference counting for automatic memory management. The `refcount` pointer is stored immediately after the data allocation. 

**Natural Language to Code Entity Space: Memory Management**
```mermaid
graph LR
    subgraph "Heap Allocation via fastMalloc"
        Data["Data Array<br/>(totalsize bytes)"]
        RefCount["int refcount"]
    end
    
    MatEntity["Mat Object"]
    MatEntity -- "data" --> Data
    MatEntity -- "refcount" --> RefCount
    
    Data -. "adjacent" .-> RefCount
    
    subgraph "Key Functions"
        AddRef["Mat::addref()"]
        Release["Mat::release()"]
        Create["Mat::create()"]
    end
    
    AddRef -. "increments" .-> RefCount
    Release -. "decrements & fastFree" .-> RefCount
```

**Key Operations:**

| Operation | Refcount Change | Implementation |
|-----------|----------------|---------------|
| `Mat m1 = m2` | `refcount++` | `operator=` in [src/mat.h:92]() |
| `m.release()` | `refcount--` | `release()` in [src/mat.cpp:520-539]() |
| `m.create(...)` | New allocation | `create()` in [src/mat.cpp:222-255]() |

**Sources:** [src/mat.cpp:222-254](), [src/mat.h:172-175]()

### Shallow vs Deep Copy

- **Shallow Copy:** Assignment `operator=` and copy constructor increment the `refcount` and share the underlying `data` pointer. [src/mat.h:72-92]()
- **Deep Copy:** The `clone()` method allocates new memory and copies the data using `memcpy`. If `cstep` differs between source and destination, it performs a channel-by-channel copy. [src/mat.cpp:19-53]()

---

## Reshape and Dimension Management

Reshape allows reinterpreting tensor dimensions. If the target shape is compatible with the existing `cstep` alignment, it is a zero-copy operation. Otherwise, it triggers a new allocation and a flatten/copy operation to ensure proper alignment in the new shape.

```cpp
// src/mat.cpp:60
Mat Mat::reshape(int _w, Allocator* _allocator) const
```

**Constraint:** The total number of elements (`w * h * d * c`) must remain constant between the source and destination shapes. [src/mat.cpp:62]()

**Sources:** [src/mat.cpp:60-220](), [src/mat.h:140-147]()

---

## Image and Pixel Processing

The `Mat` class includes a "Pixel API" for converting between raw image buffers and `Mat` tensors, supporting various formats and hardware-accelerated resizing.

### Supported Pixel Formats

Defined in `enum PixelType` [src/mat.h:219-254]():
- `PIXEL_RGB`, `PIXEL_BGR`, `PIXEL_GRAY`
- `PIXEL_RGBA`, `PIXEL_BGRA`
- Conversion types: `PIXEL_RGB2GRAY`, `PIXEL_BGR2RGB`, etc.

### Key Pixel Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `from_pixels()` | Raw buffer → Mat | [src/mat_pixel.cpp:16-127]() |
| `to_pixels()` | Mat → Raw buffer | [src/mat_pixel.cpp:129-198]() |
| `from_pixels_resize()` | Resize + Convert → Mat | [src/mat_pixel_resize.cpp:116-173]() |
| `from_android_bitmap()` | Android Bitmap → Mat | [src/mat_pixel_android.cpp:19-56]() |
| `draw_rectangle()` | Draw shape on pixel buffer | [src/mat_pixel_drawing.cpp:25-43]() |

The resizing functions utilize SIMD (NEON/SSE) for bilinear interpolation, as seen in `vresize_two` and `vresize_one`.

**Sources:** [src/mat.h:218-296](), [src/mat_pixel.cpp:16-198](), [src/mat_pixel_android.cpp:19-207](), [src/mat_pixel_drawing.cpp:25-175](), [src/mat_pixel_resize.cpp:16-114]()

---

## Summary of Key Data Entities

| Entity | Role | Location |
|--------|------|----------|
| `ncnn::Mat` | CPU Tensor with refcounting and packing | [src/mat.h:50]() |
| `ncnn::Allocator` | Interface for memory allocation | [src/allocator.h:29]() |
| `ncnn::Packing` | Layer for changing tensor packing (elempack) | [src/layer/packing.h:11]() |
| `ncnn::Cast_arm` | ARM-optimized precision conversion | [src/layer/arm/cast_arm.h:14]() |
| `ncnn::Padding_arm` | ARM-optimized padding with packing support | [src/layer/arm/padding_arm.h:14]() |

**Sources:** [src/mat.h:50-336](), [src/layer/arm/cast_arm.cpp:18-28](), [src/layer/packing.cpp:8-12](), [src/layer/arm/padding_arm.cpp:23-35]()

---

# Page: Memory Allocators

# Memory Allocators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/allocator.cpp](src/allocator.cpp)
- [src/allocator.h](src/allocator.h)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/command.cpp](src/command.cpp)
- [src/command.h](src/command.h)
- [src/convert_ycbcr.comp](src/convert_ycbcr.comp)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/gpu.cpp](src/gpu.cpp)
- [src/gpu.h](src/gpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.cpp](src/net.cpp)
- [src/net.h](src/net.h)
- [src/option.cpp](src/option.cpp)
- [src/option.h](src/option.h)
- [src/pipeline.cpp](src/pipeline.cpp)
- [src/pipeline.h](src/pipeline.h)
- [src/platform.h.in](src/platform.h.in)
- [src/vulkan_header_fix.h](src/vulkan_header_fix.h)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



This document describes the memory allocation system in ncnn, covering both CPU and GPU (Vulkan) memory allocators. The allocator system provides pooling mechanisms to reduce allocation overhead, reference counting for automatic memory management, and specialized allocators for different memory access patterns (temporary workspaces, persistent weights, staging transfers).

For information about the `Mat` and `VkMat` data structures that use these allocators, see [2.3](). For details on Vulkan GPU memory transfer operations, see [3.3]().

## Allocator Architecture Overview

The ncnn allocator system uses an abstract interface pattern with specialized implementations for different use cases. CPU allocators handle host memory with optional pooling, while Vulkan allocators manage device memory, staging buffers, and image memory with fine-grained control over memory types and access patterns.

### Core Entity Mapping

The following diagram maps the high-level allocator concepts to the specific C++ classes found in the codebase.

Title: Allocator Class Hierarchy and Relationships
```mermaid
graph TB
    subgraph "CPU_Allocators"
        Allocator["Allocator [src/allocator.h]"]
        PoolAllocator["PoolAllocator [src/allocator.h]"]
        UnlockedPoolAllocator["UnlockedPoolAllocator [src/allocator.h]"]
    end
    
    subgraph "Vulkan_Allocators"
        VkAllocator["VkAllocator [src/allocator.h]"]
        VkBlobAllocator["VkBlobAllocator [src/allocator.h]"]
        VkWeightAllocator["VkWeightAllocator [src/allocator.h]"]
        VkStagingAllocator["VkStagingAllocator [src/allocator.h]"]
        VkWeightStagingAllocator["VkWeightStagingAllocator [src/allocator.h]"]
    end
    
    subgraph "Memory_Containers"
        VkBufferMemory["VkBufferMemory [src/allocator.h]"]
        VkImageMemory["VkImageMemory [src/allocator.h]"]
    end
    
    subgraph "Configuration_Context"
        Option["Option [src/option.h]"]
        NetPrivate["NetPrivate [src/net.cpp]"]
    end
    
    Allocator --> PoolAllocator
    Allocator --> UnlockedPoolAllocator
    
    VkAllocator --> VkBlobAllocator
    VkAllocator --> VkWeightAllocator
    VkAllocator --> VkStagingAllocator
    VkAllocator --> VkWeightStagingAllocator
    
    VkAllocator --> VkBufferMemory
    VkAllocator --> VkImageMemory
    
    Option --> NetPrivate
    NetPrivate --> PoolAllocator
    NetPrivate --> VkBlobAllocator
    NetPrivate --> VkStagingAllocator
```
Sources: [src/allocator.h:142-442](), [src/net.cpp:27-84](), [src/allocator.cpp:1-13]()

## CPU Memory Allocators

### Allocator Base Interface

The abstract `Allocator` class defines the interface for all CPU memory allocators with two core operations: `fastMalloc` and `fastFree` [src/allocator.h:142-148]().

| Method | Purpose |
|--------|---------|
| `fastMalloc(size_t size)` | Allocate memory of specified size, returning pointer |
| `fastFree(void* ptr)` | Free previously allocated memory |

### PoolAllocator

`PoolAllocator` implements a thread-safe memory pool using a budget/payout system to reduce allocation overhead during inference [src/allocator.h:151-177](). Memory blocks are recycled rather than immediately freed to the OS [src/allocator.cpp:170-193]().

Title: PoolAllocator Internal Logic Space
```mermaid
graph LR
    subgraph "PoolAllocatorPrivate [src/allocator.cpp]"
        Budgets["budgets<br/>(std::list&lt;size, void*&gt;)"]
        Payouts["payouts<br/>(std::list&lt;size, void*&gt;)"]
        BudgetsLock["budgets_lock (Mutex)"]
        PayoutsLock["payouts_lock (Mutex)"]
    end
    
    subgraph "Parameters"
        CompareRatio["size_compare_ratio<br/>(0~256)"]
        DropThreshold["size_drop_threshold<br/>(default: 10)"]
    end

    Budgets --> BudgetsLock
    Payouts --> PayoutsLock
    Budgets --> CompareRatio
    Budgets --> DropThreshold
```

**Budget/Payout System:**
- **Budgets**: Free memory blocks available for allocation [src/allocator.cpp:26]().
- **Payouts**: Currently allocated blocks tracked for later return [src/allocator.cpp:27]().
- **Size compare ratio**: Controls when cached blocks can be reused. A ratio of 0 means exact size match; higher values allow reusing larger blocks for smaller requests [src/allocator.cpp:109]().
- **Drop threshold**: Maximum number of cached blocks before the allocator starts freeing memory back to the OS [src/allocator.cpp:136-154]().

**Allocation Flow (`fastMalloc`):**
1. Lock `budgets_lock` and search `budgets` for a suitable block [src/allocator.cpp:100-105]().
2. If found, move block to `payouts` and return the pointer [src/allocator.cpp:113-124]().
3. If not found and `budgets.size()` exceeds `size_drop_threshold`, evict the smallest or largest block to keep the pool size in check [src/allocator.cpp:136-154]().
4. If no suitable block exists, call `ncnn::fastMalloc` to get new memory from the system [src/allocator.cpp:159]().

Sources: [src/allocator.h:150-177](), [src/allocator.cpp:19-200]()

### UnlockedPoolAllocator

`UnlockedPoolAllocator` provides the same budget/payout pooling mechanism as `PoolAllocator` but without mutex locking [src/allocator.cpp:202-209](). It is used in single-threaded contexts or where external synchronization is guaranteed, such as local blob allocators within a specific `Extractor` instance [src/net.cpp:69-70](). The C API also provides wrappers for these allocators via `ncnn_allocator_create_pool_allocator` and `ncnn_allocator_create_unlocked_pool_allocator` [src/c_api.cpp:114-130]().

Sources: [src/allocator.h:179-206](), [src/allocator.cpp:202-347](), [src/c_api.cpp:48-112]()

### Memory Alignment and Overread

CPU allocators use platform-specific alignment for SIMD operations:
- **AVX-512**: 64 bytes [src/allocator.h:25-26]().
- **AVX**: 32 bytes [src/allocator.h:27-28]().
- **Default**: 16 bytes [src/allocator.h:29-30]().

All allocations include an additional 64-byte overread buffer (`NCNN_MALLOC_OVERREAD`) [src/allocator.h:36](). This prevents segmentation faults (`SEGV_ACCERR`) in optimized kernels that may load data for the next loop iteration before the current iteration's boundary check [src/allocator.h:33-35]().

Sources: [src/allocator.h:24-36](), [src/allocator.h:56-75]()

## Vulkan Memory Allocators

### VkAllocator Base Class

`VkAllocator` is the abstract base class for managing Vulkan buffer and image memory [src/allocator.h:267-299](). It provides specialized sub-classes for different data types.

**Memory Properties:**
- **mappable**: Whether memory can be mapped to host address space [src/allocator.h:296]().
- **coherent**: Whether host writes are automatically visible to the GPU without explicit `flush` calls [src/allocator.h:297]().

For non-coherent memory, ncnn provides `flush()` and `invalidate()` methods that handle the necessary `VkMappedMemoryRange` operations, ensuring alignment with `non_coherent_atom_size` [src/allocator.cpp:379-421]().

### VkBlobAllocator

`VkBlobAllocator` manages temporary GPU memory using a block-based suballocation strategy [src/allocator.h:301-323](). It is designed for blobs that are frequently created and destroyed during inference.

**Block Strategy:**
- It maintains `buffer_blocks` (large `VkBuffer` objects) [src/allocator.cpp:608-614]().
- It tracks free regions within these blocks using `buffer_budgets` [src/allocator.cpp:603]().
- Suballocations are aligned to the least common multiple of `buffer_offset_alignment` and `bind_memory_offset_alignment` [src/allocator.cpp:655-666]().

Sources: [src/allocator.h:301-323](), [src/allocator.cpp:596-949]()

### VkWeightAllocator

`VkWeightAllocator` is used for persistent model weights [src/allocator.h:325-352](). Unlike the blob allocator, it typically allocates dedicated memory for large weights to avoid fragmentation.

- **prefer_host_memory**: If enabled, weights are allocated in host-visible memory to allow streaming or reduce VRAM usage on integrated GPUs [src/allocator.h:349]().
- It can also utilize `VK_EXT_external_memory_host` for zero-copy weight loading where supported [src/allocator.cpp:975-985]().

Sources: [src/allocator.h:325-352](), [src/allocator.cpp:951-1246]()

### VkStagingAllocator

`VkStagingAllocator` manages temporary buffers used for CPU-GPU data transfers [src/allocator.h:354-380](). It uses a pooling mechanism similar to `PoolAllocator` to reuse staging buffers across different transfer operations [src/allocator.cpp:1248-1256]().

- **Required Properties**: Memory must be `HOST_VISIBLE` and `HOST_CACHED` [src/allocator.cpp:1273-1277]().
- **Usage**: Staging buffers are stashed in `VkCompute` during command recording and released after the command buffer finishes execution [src/command.cpp:31-34]().

Sources: [src/allocator.h:354-380](), [src/allocator.cpp:1248-1478](), [src/command.cpp:209-228]()

## Memory Management and Reference Counting

ncnn uses reference counting to manage the lifetime of `Mat` (CPU) and `VkMat` (GPU) objects.

Title: Reference Counting Logic
```mermaid
graph TD
    subgraph "CPU_Mat_Space"
        MatData["Mat::data"]
        MatRef["Mat::refcount (int*)"]
        MatRef -->|"NCNN_XADD"| AtomicOp["Atomic Inc/Dec"]
    end
    
    subgraph "GPU_VkMat_Space"
        VkBufMem["VkBufferMemory"]
        VkRef["VkBufferMemory::refcount"]
        VkCmdRef["VkImageMemory::command_refcount"]
    end

    AtomicOp -->|"refcount == 0"| FastFree["fastFree()"]
    VkRef -->|"refcount == 0"| VkDestroy["vkDestroyBuffer()"]
    VkCmdRef -->|"Tracks in-flight GPU ops"| VkDestroyImg["vkDestroyImage()"]
```

**Atomic Operations:**
The `NCNN_XADD` macro provides platform-specific atomic exchange-add for thread-safe reference counting [src/allocator.h:95-140](). It supports various compilers including GCC, Clang, and MSVC, and provides fallbacks for architectures without atomic extensions (like some RISC-V variants) [src/allocator.h:97-132]().

**GPU Command Tracking:**
`VkImageMemory` includes a `command_refcount` to ensure images are not destroyed while GPU commands are still referencing them in the pipeline [src/allocator.h:261](). When a `VkCompute` object finishes execution in `submit_and_wait()`, it decrements the `command_refcount` for all associated images stashed in `image_blocks_to_destroy` [src/command.cpp:209-228]().

Sources: [src/allocator.h:95-140](), [src/allocator.h:212-265](), [src/command.cpp:209-228]()

---

# Page: Option and Configuration System

# Option and Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/allocator.cpp](src/allocator.cpp)
- [src/allocator.h](src/allocator.h)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/command.cpp](src/command.cpp)
- [src/command.h](src/command.h)
- [src/convert_ycbcr.comp](src/convert_ycbcr.comp)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/gpu.cpp](src/gpu.cpp)
- [src/gpu.h](src/gpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.cpp](src/net.cpp)
- [src/net.h](src/net.h)
- [src/option.cpp](src/option.cpp)
- [src/option.h](src/option.h)
- [src/pipeline.cpp](src/pipeline.cpp)
- [src/pipeline.h](src/pipeline.h)
- [src/platform.h.in](src/platform.h.in)
- [src/vulkan_header_fix.h](src/vulkan_header_fix.h)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



The `Option` class provides centralized runtime configuration for ncnn inference operations, controlling threading behavior, memory allocation, precision modes, optimization strategies, and Vulkan GPU settings. This system allows fine-grained control over performance and resource usage without requiring model recompilation.

For network loading and model structure, see [2.1](). For memory allocation internals, see [2.4](). For Vulkan device configuration, see [3.1]().

## Overview

The `Option` class serves as a configuration container passed through the inference pipeline to control runtime behavior at multiple levels. Each `Net` instance maintains its own `Option` object, which can be modified before or between inference calls. Options can be selectively masked on a per-layer basis using `featmask` flags.

Sources: [src/option.h:17-151](), [src/option.cpp:10-78](), [src/net.cpp:30-32]()

## Option Class Structure

### Configuration Categories
The `Option` class centralizes parameters that were previously scattered across the codebase.

| Category | Key Code Entities |
|:---|:---|
| **Threading** | `num_threads`, `openmp_blocktime` |
| **Precision** | `use_fp16_arithmetic`, `use_int8_inference`, `use_bf16_storage` |
| **Memory** | `blob_allocator`, `workspace_allocator`, `use_local_pool_allocator` |
| **Vulkan** | `use_vulkan_compute`, `vulkan_device_index`, `use_cooperative_matrix` |
| **Optimizations** | `use_winograd_convolution`, `use_sgemm_convolution`, `use_packing_layout` |

Sources: [src/option.h:17-151]()

### Option Class Hierarchy
Title: Option Class Fields
```mermaid
graph TB
    subgraph "Option_Class_Fields"
        Threading["Threading Control<br/>num_threads<br/>openmp_blocktime"]
        MemCPU["CPU Memory Allocators<br/>blob_allocator<br/>workspace_allocator"]
        MemVulkan["Vulkan Memory Allocators<br/>blob_vkallocator<br/>workspace_vkallocator<br/>staging_vkallocator"]
        Precision["Precision Modes<br/>use_fp16_packed/storage/arithmetic<br/>use_bf16_packed/storage<br/>use_int8_packed/storage/arithmetic"]
        Optimization["Optimization Flags<br/>use_winograd_convolution<br/>use_sgemm_convolution<br/>use_packing_layout<br/>use_a53_a55_optimized_kernel"]
        Vulkan["Vulkan Settings<br/>use_vulkan_compute<br/>vulkan_device_index<br/>pipeline_cache<br/>use_cooperative_matrix<br/>use_shader_local_memory"]
        Misc["Other Settings<br/>lightmode<br/>flush_denormals<br/>use_local_pool_allocator"]
    end
    
    Option["Option"]
    Option --> Threading
    Option --> MemCPU
    Option --> MemVulkan
    Option --> Precision
    Option --> Optimization
    Option --> Vulkan
    Option --> Misc
```
Sources: [src/option.h:17-151]()

## Threading Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `num_threads` | `int` | `get_physical_big_cpu_count()` | Number of OpenMP threads for CPU inference |
| `openmp_blocktime` | `int` | `20` | Milliseconds threads wait before sleeping (balances latency vs power) |

The `num_threads` setting controls the OpenMP thread pool size for parallel CPU operations. The default value queries the system for the number of physical big cores on ARM big.LITTLE architectures using topology helpers, falling back to total CPU count on other platforms.

Sources: [src/option.h:36-63](), [src/option.cpp:17](), [src/cpu.cpp:182-188]()

## Memory Allocator Configuration

Title: CPU and Vulkan Allocator Mapping
```mermaid
graph LR
    subgraph "CPU_Allocators"
        BlobAlloc["blob_allocator<br/>Allocator*"]
        WorkspaceAlloc["workspace_allocator<br/>Allocator*"]
    end
    
    subgraph "Vulkan_Allocators"
        VkBlobAlloc["blob_vkallocator<br/>VkAllocator*"]
        VkWorkspaceAlloc["workspace_vkallocator<br/>VkAllocator*"]
        VkStagingAlloc["staging_vkallocator<br/>VkAllocator*"]
    end
    
    subgraph "Allocator_Implementations"
        PoolAllocator["PoolAllocator"]
        VkBlobAllocator["VkBlobAllocator"]
        VkStagingAllocator["VkStagingAllocator"]
    end
    
    BlobAlloc -.-> PoolAllocator
    WorkspaceAlloc -.-> PoolAllocator
    VkBlobAlloc -.-> VkBlobAllocator
    VkWorkspaceAlloc -.-> VkBlobAllocator
    VkStagingAlloc -.-> VkStagingAllocator
```

Allocator pointers in `Option` allow custom memory management strategies. When set to null (default), layers use global allocators or local pool allocators depending on `use_local_pool_allocator`. The `blob_allocator` handles intermediate tensors (`Mat`), while `workspace_allocator` manages temporary computation buffers.

Sources: [src/option.h:40-58](), [src/allocator.h:142-208]()

## Precision Mode Configuration

### Precision Control Flags

The `Option` class provides granular control over numeric precision through multiple boolean flags that affect storage format, packing strategy, and arithmetic operations:

| Field | Default | Scope | Description |
|-------|---------|-------|-------------|
| `use_fp16_packed` | `true` | CPU/GPU | Pack 4/8 fp16 elements together |
| `use_fp16_storage` | `true` | CPU/GPU | Store intermediate blobs as fp16 |
| `use_fp16_arithmetic` | `true` | CPU/GPU | Perform computations in fp16 |
| `use_bf16_storage` | `false` | CPU/GPU | Store intermediate blobs as bf16 |
| `use_int8_inference` | `true` | CPU | Enable int8 inference path for quantized models |

Sources: [src/option.h:86-96](), [src/option.cpp:35-42](), [src/option.h:143-146]()

### Precision Mode Interaction

Title: Data Flow Precision and Layout Conversion
```mermaid
graph TB
    InputBlob["Input Blob<br/>(FP32)"]
    
    subgraph "Storage_Conversion"
        CheckFP16S{"use_fp16_storage &&<br/>layer->support_fp16_storage"}
        CheckBF16S{"use_bf16_storage &&<br/>layer->support_bf16_storage"}
        ConvertToFP16["cast_float32_to_float16"]
        ConvertToBF16["cast_float32_to_bfloat16"]
    end
    
    subgraph "Packing_Conversion"
        CheckPacking{"use_packing_layout"}
        ResolvePack["Resolve dst_elempack<br/>based on SIMD width"]
        ConvertPack["convert_packing"]
    end
    
    subgraph "Arithmetic_Selection"
        CheckArith{"use_fp16_arithmetic"}
        SelectKernel["Select FP16/FP32<br/>compute kernel"]
    end
    
    ForwardPass["Layer Forward Pass"]
    
    InputBlob --> CheckFP16S
    CheckFP16S -->|true| ConvertToFP16
    CheckFP16S -->|false| CheckBF16S
    CheckBF16S -->|true| ConvertToBF16
    CheckBF16S -->|false| CheckPacking
    ConvertToFP16 --> CheckPacking
    ConvertToBF16 --> CheckPacking
    
    CheckPacking -->|true| ResolvePack
    CheckPacking -->|false| CheckArith
    ResolvePack --> ConvertPack
    ConvertPack --> CheckArith
    
    CheckArith --> SelectKernel
    SelectKernel --> ForwardPass
```

The precision mode system operates during the forward pass in `NetPrivate::convert_layout` [src/net.cpp:41-44]():

1. **Storage Conversion**: Convert blob element size (fp32→fp16/bf16) based on `use_fp16_storage`/`use_bf16_storage` flags and layer support flags.
2. **Packing Conversion**: Adjust element packing (pack1→pack4/8/16) based on SIMD capabilities and `use_packing_layout`.
3. **Arithmetic Selection**: Layer implementations select optimized kernels based on `use_fp16_arithmetic` and `use_int8_arithmetic`.

Sources: [src/net.cpp:100-121](), [src/net.cpp:161-168]()

## Optimization Flags

### Convolution Optimizations

| Flag | Default | Description |
|------|---------|-------------|
| `use_winograd_convolution` | `true` | Enable Winograd algorithm for 3x3 convolutions |
| `use_sgemm_convolution` | `true` | Enable im2col+GEMM for 1x1 convolutions |

These flags control whether layers should use optimized convolution algorithms that trade memory for speed. Changes must be applied before loading the network structure, as they affect layer creation decisions.

Sources: [src/option.h:65-75](), [src/option.cpp:30-31]()

### Platform-Specific Optimizations

| Flag | Default | Description |
|------|---------|-------------|
| `use_packing_layout` | `true` | Use SIMD-friendly packed memory layout (CHW with pack4/8) |
| `use_a53_a55_optimized_kernel` | `auto` | Use kernels optimized for ARM Cortex-A53/A55 |

The `use_packing_layout` flag enables element packing throughout the network, improving SIMD utilization. The A53/A55 flag is automatically detected in `src/cpu.cpp` [src/cpu.cpp:182-188]() but can be overridden.

Sources: [src/option.h:98-102](), [src/option.cpp:44](), [src/option.cpp:68]()

## Vulkan GPU Configuration

### Vulkan Control Flags

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `use_vulkan_compute` | `bool` | `false` | Enable GPU compute path (requires Vulkan support) |
| `vulkan_device_index` | `int` | `-1` | GPU device index (-1 = auto-select) |
| `use_cooperative_matrix` | `bool` | `true` | Enable cooperative matrix operations for GEMM |
| `use_shader_local_memory` | `bool` | `true` | Use local/shared memory in compute shaders |
| `use_tensor_storage` | `bool` | `false` | Prefer `VkImageMat` over `VkMat` for tensor storage |

Sources: [src/option.h:46-58](), [src/option.h:105-133](), [src/option.cpp:33]()

## Option Flow Through Inference Pipeline

Title: Option Flow and Masking Pipeline
```mermaid
graph TB
    NetOpt["Net::opt<br/>(Option instance)"]
    ExtractorCreate["Extractor::create_extractor()"]
    
    subgraph "Forward_Pass"
        ForwardLayer["NetPrivate::forward_layer()"]
        CheckFeatmask{"layer->featmask != 0"}
        GetMaskedOpt["get_masked_option()<br/>Apply per-layer masks"]
        DoForward["NetPrivate::do_forward_layer()"]
    end
    
    subgraph "Layer_Execution"
        ConvertLayout["convert_layout()<br/>Apply precision conversions"]
        LayerForward["Layer::forward()<br/>Use opt.num_threads, etc"]
    end
    
    NetOpt --> ExtractorCreate
    ExtractorCreate --> ForwardLayer
    ForwardLayer --> CheckFeatmask
    CheckFeatmask -->|true| GetMaskedOpt
    CheckFeatmask -->|false| DoForward
    GetMaskedOpt --> DoForward
    
    DoForward --> ConvertLayout
    ConvertLayout --> LayerForward
```

The `Option` object flows through the inference pipeline:

1. **Network Level**: `Net` stores a global `Option` in `NetPrivate::opt` [src/net.cpp:32]().
2. **Extractor Level**: Each `Extractor` receives a copy of the `Option` during creation.
3. **Forward Pass**: `forward_layer()` checks `layer->featmask` and applies selective masking via `get_masked_option()` [src/net.cpp:161-168]().
4. **Layer Execution**: Layers receive the (potentially masked) `Option` and query flags during forward pass.

Sources: [src/net.cpp:123-189](), [src/net.cpp:100-121]()

## Layer-Specific Option Masking

The `get_masked_option()` function creates a modified `Option` where certain features are disabled based on the layer's `featmask` bitmask:

| Bit | Mask | Disabled Feature |
|-----|------|------------------|
| 0 | `1 << 0` | `use_fp16_arithmetic` |
| 1 | `1 << 1` | `use_fp16_packed`, `use_fp16_storage` |
| 2 | `1 << 2` | `use_bf16_packed`, `use_bf16_storage` |
| 3 | `1 << 3` | `use_int8_packed`, `use_int8_storage`, `use_int8_arithmetic` |
| 4 | `1 << 4` | `use_vulkan_compute`, `use_tensor_storage` |
| 5 | `1 << 5` | `use_sgemm_convolution` |
| 6 | `1 << 6` | `use_winograd_convolution` |
| 7 | `1 << 7` | Forces `num_threads = 1` |

Sources: [src/net.cpp:100-121]()

## C API Integration

For non-C++ environments, the Option system is exposed via the C API defined in `src/c_api.h`.

| C Function | C++ Equivalent |
|:---|:---|
| `ncnn_option_create()` | `new Option()` [src/c_api.cpp:142-145]() |
| `ncnn_option_set_num_threads()` | `Option::num_threads` [src/c_api.cpp:157-160]() |
| `ncnn_option_set_use_vulkan_compute()` | `Option::use_vulkan_compute` [src/c_api.cpp:262-270]() |
| `ncnn_option_set_blob_allocator()` | `Option::blob_allocator` [src/c_api.cpp:162-165]() |

Sources: [src/c_api.cpp:142-281](), [src/c_api.h:35-77]()

---

# Page: GPU and Vulkan System

# GPU and Vulkan System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer-guide/vulkan-driver-loader.md](docs/developer-guide/vulkan-driver-loader.md)
- [src/allocator.cpp](src/allocator.cpp)
- [src/allocator.h](src/allocator.h)
- [src/command.cpp](src/command.cpp)
- [src/command.h](src/command.h)
- [src/convert_ycbcr.comp](src/convert_ycbcr.comp)
- [src/gpu.cpp](src/gpu.cpp)
- [src/gpu.h](src/gpu.h)
- [src/net.cpp](src/net.cpp)
- [src/option.cpp](src/option.cpp)
- [src/option.h](src/option.h)
- [src/pipeline.cpp](src/pipeline.cpp)
- [src/pipeline.h](src/pipeline.h)
- [src/simplevk.cpp](src/simplevk.cpp)
- [src/simplevk.tbd](src/simplevk.tbd)
- [src/vulkan_header_fix.h](src/vulkan_header_fix.h)

</details>



## Purpose and Scope

This document provides an overview of ncnn's Vulkan-based GPU acceleration system, which enables high-performance neural network inference on GPU compute devices. The system manages the Vulkan instance lifecycle, physical device enumeration, capability detection (`GpuInfo`), pipeline compilation, command buffer recording, and specialized GPU memory allocation. It provides a compute-focused abstraction layer that integrates with the core `Net` and `Extractor` runtime.

For details on CPU layer implementations, see [CPU Layer Implementations](#4). For information on how the GPU system integrates with the network execution pipeline, see [Core Runtime Architecture](#2). For Vulkan-specific layer implementations and compute shaders, see [Vulkan Layer Implementations](#3.4).

## System Architecture Overview

The GPU system consists of four major subsystems: instance/device management, command recording/execution, memory management, and layer implementations. These components work together to provide efficient GPU acceleration while maintaining compatibility with CPU execution paths via the `VkMat` and `Mat` data structures.

Title: GPU System Component Relationships
```mermaid
graph TB
    subgraph "Application Layer"
        Net["Net"]
        Extractor["Extractor"]
        Option["Option<br/>(use_vulkan_compute)"]
    end
    
    subgraph "Instance Management"
        CreateInstance["create_gpu_instance()"]
        GpuInstance["g_instance<br/>VkInstance"]
        GpuInfoArray["g_gpu_infos[]<br/>GpuInfo objects"]
        VulkanDevice["VulkanDevice"]
    end
    
    subgraph "Device Abstraction"
        GpuInfo["GpuInfo<br/>(capabilities, extensions)"]
        PhysicalDevice["VkPhysicalDevice"]
        LogicalDevice["VkDevice"]
        QueueManagement["Queue Management<br/>(compute/transfer)"]
    end
    
    subgraph "Command System"
        VkCompute["VkCompute<br/>(command recording)"]
        VkTransfer["VkTransfer<br/>(upload operations)"]
        CommandBuffer["VkCommandBuffer"]
        CommandFence["VkFence"]
    end
    
    subgraph "Pipeline System"
        Pipeline["Pipeline<br/>(compute pipeline)"]
        PipelineCache["PipelineCache<br/>(binary cache)"]
        ShaderModule["VkShaderModule<br/>(SPIR-V)"]
        DescriptorSets["VkDescriptorSet"]
    end
    
    subgraph "Memory System"
        VkAllocator["VkAllocator<br/>(base class)"]
        VkBlobAllocator["VkBlobAllocator<br/>(temporary buffers)"]
        VkWeightAllocator["VkWeightAllocator<br/>(persistent weights)"]
        VkStagingAllocator["VkStagingAllocator<br/>(CPU-GPU transfer)"]
    end
    
    subgraph "Data Structures"
        VkMat["VkMat<br/>(GPU buffer)"]
        VkImageMat["VkImageMat<br/>(GPU image)"]
        VkBufferMemory["VkBufferMemory"]
        VkImageMemory["VkImageMemory"]
    end
    
    Option --> CreateInstance
    CreateInstance --> GpuInstance
    GpuInstance --> GpuInfoArray
    GpuInstance --> GpuInfo
    
    Net --> VulkanDevice
    VulkanDevice --> GpuInfo
    VulkanDevice --> LogicalDevice
    VulkanDevice --> QueueManagement
    
    GpuInfo --> PhysicalDevice
    PhysicalDevice --> LogicalDevice
    
    Extractor --> VkCompute
    Extractor --> VkTransfer
    
    VkCompute --> CommandBuffer
    VkCompute --> Pipeline
    VkTransfer --> CommandBuffer
    
    Pipeline --> PipelineCache
    Pipeline --> ShaderModule
    Pipeline --> DescriptorSets
    
    VulkanDevice --> VkAllocator
    VkAllocator --> VkBlobAllocator
    VkAllocator --> VkWeightAllocator
    VkAllocator --> VkStagingAllocator
    
    VkBlobAllocator --> VkBufferMemory
    VkWeightAllocator --> VkBufferMemory
    VkStagingAllocator --> VkBufferMemory
    VkAllocator --> VkImageMemory
    
    VkMat --> VkBufferMemory
    VkImageMat --> VkImageMemory
    
    CommandBuffer --> CommandFence
```

**Sources:** [src/gpu.h:13-91](), [src/command.h:22-111](), [src/allocator.h:208-398](), [src/pipeline.h:35-80](), [src/net.cpp:76-83]()

## Core Components

### Instance and Device Management

The GPU system maintains a global Vulkan instance and enumerates available physical devices. Applications interact with devices through the `VulkanDevice` class, which wraps a `VkDevice` and provides device-specific capabilities and resource pools.

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Global Instance | `g_instance` | Singleton `__ncnn_vulkan_instance_holder` managing `VkInstance` [src/gpu.cpp:78](). |
| GPU Info | `GpuInfo` | Stores hardware limits, supported extensions, and memory properties [src/gpu.h:186-414](). |
| Device Wrapper | `VulkanDevice` | Logical device context for a specific `VkPhysicalDevice` [src/gpu.h:423-549](). |
| Registry | `layer_shader_registry` | Static mapping of layer types to compiled SPIR-V shader data [src/gpu.cpp:99-101](). |

**Key Lifecycle Functions:**
- `create_gpu_instance()`: Initializes the Vulkan instance, enables validation layers if configured, and probes physical devices [src/gpu.h:21]().
- `get_gpu_instance()`: Provides access to the initialized `VkInstance` [src/gpu.h:25]().
- `destroy_gpu_instance()`: Ensures all devices are idle before destroying the instance [src/gpu.h:30]().

For details, see [Vulkan Instance and Device Management](#3.1).

**Sources:** [src/gpu.cpp:34-89](), [src/gpu.h:21-30](), [src/gpu.h:423-549]()

### Command Recording and Pipeline Execution

The command system abstracts Vulkan command buffer management into `VkCompute` and `VkTransfer` classes. These handle the complexities of memory barriers, descriptor set binding, and asynchronous execution.

Title: VkCompute Command Flow
```mermaid
graph LR
    subgraph "VkCompute Workflow"
        VkComputeInit["VkCompute(vkdev)"]
        RecordUpload["record_upload(Mat, VkMat)"]
        RecordPipeline["record_pipeline(Pipeline, bindings)"]
        RecordDownload["record_download(VkMat, Mat)"]
        SubmitWait["submit_and_wait()"]
        Reset["reset()"]
    end
    
    subgraph "Internal State (VkComputePrivate)"
        CommandPool["VkCommandPool"]
        CommandBuffer["VkCommandBuffer"]
        DelayedRecords["delayed_records[]"]
        StagingBuffers["upload/download staging"]
        Fence["VkFence"]
    end
    
    subgraph "VkTransfer Workflow"
        VkTransferInit["VkTransfer(vkdev)"]
        TransferUpload["record_upload(Mat, VkMat)"]
        TransferSubmit["submit_and_wait()"]
    end
    
    VkComputeInit --> CommandPool
    CommandPool --> CommandBuffer
    
    RecordUpload --> StagingBuffers
    RecordUpload --> DelayedRecords
    RecordPipeline --> DelayedRecords
    RecordDownload --> StagingBuffers
    
    DelayedRecords --> SubmitWait
    CommandBuffer --> SubmitWait
    SubmitWait --> Fence
    
    Fence --> Reset
    
    VkTransferInit --> TransferUpload
    TransferUpload --> TransferSubmit
```

**Key Features:**
- **Pipeline Caching**: The `Pipeline` class interacts with `PipelineCache` to avoid redundant `VkPipeline` creation [src/pipeline.cpp:224-227]().
- **Delayed Recording**: Operations are queued in `delayed_records` to optimize barrier placement and batching [src/command.cpp:181]().
- **Workgroup Optimization**: `set_optimal_local_size_xyz` automatically calculates optimal dispatch dimensions based on device limits [src/pipeline.cpp:70-103]().

For details, see [Command Recording and Pipeline Execution](#3.2).

**Sources:** [src/command.h:22-88](), [src/command.h:91-111](), [src/command.cpp:13-189](), [src/pipeline.cpp:65-112]()

### GPU Memory and Data Transfer

Memory management is handled by specialized `VkAllocator` implementations. Data is represented as `VkMat` (Buffer-backed) or `VkImageMat` (Image-backed).

| Allocator Type | Purpose |
|----------------|---------|
| `VkBlobAllocator` | Manages temporary buffers for layer inputs/outputs with a recycling pool [src/allocator.h:350-366](). |
| `VkWeightAllocator` | Allocates persistent memory for model weights, often optimized for device-local storage [src/allocator.h:368-382](). |
| `VkStagingAllocator` | Provides host-visible memory for CPU-GPU data transfers [src/allocator.h:384-398](). |

**Data Transfer Logic:**
- `record_upload`: Transfers data from a CPU `Mat` to a GPU `VkMat` using staging buffers [src/command.h:29]().
- `record_download`: Retrieves results from GPU memory back to CPU [src/command.h:31]().

For details, see [GPU Memory and Data Transfer](#3.3).

**Sources:** [src/allocator.h:267-398](), [src/mat.h:464-863](), [src/command.h:29-48]()

### Vulkan Layer Implementations

Vulkan-accelerated layers extend the base `Layer` class and implement specialized logic for the GPU. These layers leverage GLSL shaders and hardware-specific features.

- **Winograd & Cooperative Matrix**: Convolution layers use `use_winograd_convolution` and `use_cooperative_matrix` options in `Option` to select high-performance kernels [src/option.cpp:30-62]().
- **Layout Conversion**: The system automatically handles layout transitions between CPU and GPU formats within the `NetPrivate::forward_layer` logic [src/net.cpp:192-220]().
- **Shader Specialization**: Layers use `vk_specialization_type` to inject runtime constants (like local sizes or channel counts) into SPIR-V modules [src/pipeline.cpp:229-236]().

For details, see [Vulkan Layer Implementations](#3.4).

**Sources:** [src/net.cpp:192-220](), [src/option.cpp:30-62](), [src/pipeline.cpp:229-236](), [src/layer.h:102-121]()

## Summary

The ncnn GPU system provides a comprehensive Vulkan abstraction that balances performance and portability. Key architectural pillars include:

1.  **Global Instance Management**: Centralized `VkInstance` and `GpuInfo` management [src/gpu.cpp:78]().
2.  **Asynchronous Command Pipeline**: Efficient command recording via `VkCompute` [src/command.cpp:181]().
3.  **Specialized Allocators**: Targeted memory management for blobs, weights, and staging [src/allocator.h:350-398]().
4.  **Hardware-Specific Tuning**: Support for subgroups and cooperative matrices [src/gpu.h:141-142]().

For detailed information on specific subsystems, see:
- [Vulkan Instance and Device Management](#3.1)
- [Command Recording and Pipeline Execution](#3.2)
- [GPU Memory and Data Transfer](#3.3)
- [Vulkan Layer Implementations](#3.4)

**Sources:** [src/gpu.cpp:1-130](), [src/command.cpp:13-189](), [src/allocator.cpp:1-209](), [src/pipeline.cpp:18-48]()

---

# Page: Vulkan Instance and Device Management

# Vulkan Instance and Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer-guide/vulkan-driver-loader.md](docs/developer-guide/vulkan-driver-loader.md)
- [src/allocator.cpp](src/allocator.cpp)
- [src/allocator.h](src/allocator.h)
- [src/command.cpp](src/command.cpp)
- [src/command.h](src/command.h)
- [src/convert_ycbcr.comp](src/convert_ycbcr.comp)
- [src/gpu.cpp](src/gpu.cpp)
- [src/gpu.h](src/gpu.h)
- [src/net.cpp](src/net.cpp)
- [src/option.cpp](src/option.cpp)
- [src/option.h](src/option.h)
- [src/pipeline.cpp](src/pipeline.cpp)
- [src/pipeline.h](src/pipeline.h)
- [src/simplevk.cpp](src/simplevk.cpp)
- [src/simplevk.tbd](src/simplevk.tbd)
- [src/vulkan_header_fix.h](src/vulkan_header_fix.h)

</details>



This document describes the initialization and management of Vulkan instances and devices in ncnn. It covers the creation of the global `VkInstance`, enumeration of physical devices, capability detection through the `GpuInfo` class, and logical device creation via the `VulkanDevice` wrapper.

For information about Vulkan memory allocation and allocators, see [2.4](). For Vulkan command recording and pipeline execution, see [3.2]().

---

## Overview

The Vulkan GPU system in ncnn uses a global singleton pattern for the Vulkan instance, with automatic enumeration of available physical devices and on-demand creation of logical devices. The system provides three primary interfaces:

| Interface | Purpose | Lifecycle |
|-----------|---------|-----------|
| **Instance Management** | Global `VkInstance` creation/destruction | Application lifetime |
| **GpuInfo** | Physical device capabilities and properties | Cached after enumeration |
| **VulkanDevice** | Logical device wrapper with queues and allocators | Created on-demand, cached per GPU |

Sources: [src/gpu.h:17-30](), [src/gpu.h:184-416](), [src/gpu.h:423-549]()

---

## Instance Lifecycle and Global State

### Initialization Flow

The Vulkan instance is created through `create_gpu_instance()` and stored in a global singleton holder. This function must be called before any GPU operations.

Title: "Vulkan Instance Initialization Flow"
```mermaid
graph TB
    App["Application Startup"]
    CreateInst["create_gpu_instance()"]
    Holder["__ncnn_vulkan_instance_holder"]
    LoadLib["Load Vulkan Library<br/>(NCNN_VULKAN_LOADER)"]
    CreateVkInst["vkCreateInstance()"]
    EnumExt["Enumerate Instance Extensions"]
    EnumDevices["vkEnumeratePhysicalDevices()"]
    QueryInfo["Query Each Physical Device"]
    StoreGpus["Store in g_gpu_infos[]"]
    
    App --> CreateInst
    CreateInst --> Holder
    Holder --> LoadLib
    LoadLib --> EnumExt
    EnumExt --> CreateVkInst
    CreateVkInst --> EnumDevices
    EnumDevices --> QueryInfo
    QueryInfo --> StoreGpus
    
    StoreGpus --> Ready["Instance Ready"]
```

**Instance Lifecycle Functions**

The global instance holder `g_instance` (of type `__ncnn_vulkan_instance_holder`) manages the `VkInstance` and related state:

| Function | File:Line | Description |
|----------|-----------|-------------|
| `create_gpu_instance` | [src/gpu.h:21]() | Entry point for Vulkan initialization. Loads `libvulkan`, creates instance, and probes physical devices. |
| `get_gpu_instance` | [src/gpu.h:25]() | Returns the global `VkInstance` handle from `g_instance`. |
| `destroy_gpu_instance` | [src/gpu.h:30]() | Tears down instance and all cached devices. Calls `vkDeviceWaitIdle` on all active devices before destruction. |

Sources: [src/gpu.cpp:37-78](), [src/gpu.h:17-31]()

### Global State Variables

The framework maintains several static variables in `src/gpu.cpp` to track the state of the Vulkan subsystem:

| Variable | Type | Purpose |
|----------|------|---------|
| `g_instance` | `__ncnn_vulkan_instance_holder` | Singleton instance holder defined in [src/gpu.cpp:78](). |
| `g_gpu_count` | `int` | Number of enumerated physical devices [src/gpu.cpp:80](). |
| `g_default_gpu_index` | `int` | Index of default GPU, typically the highest-scoring discrete GPU [src/gpu.cpp:81](). |
| `g_gpu_infos[32]` | `GpuInfo*[]` | Array of capability info pointers per physical device [src/gpu.cpp:85](). |
| `g_default_vkdev[32]` | `VulkanDevice*[]` | Cached logical devices mapped to physical device indices [src/gpu.cpp:89](). |

Sources: [src/gpu.cpp:78-89]()

---

## Physical Device Enumeration

### Enumeration Process

During instance creation, ncnn enumerates all available physical devices using `vkEnumeratePhysicalDevices` and creates a `GpuInfo` object for each.

Title: "Physical Device Enumeration and GpuInfo Setup"
```mermaid
graph LR
    Enum["vkEnumeratePhysicalDevices()"]
    Loop["For Each Physical Device"]
    CreateInfo["new GpuInfo()"]
    QueryFeat["GpuInfoPrivate::query_features()"]
    QueryProp["GpuInfoPrivate::query_properties()"]
    QueryQueue["GpuInfoPrivate::query_queue_properties()"]
    QueryMem["GpuInfoPrivate::query_memory_properties()"]
    QueryExt["GpuInfoPrivate::query_extensions()"]
    Score["evaluate_rough_score()"]
    Store["Store in g_gpu_infos[i]"]
    
    Enum --> Loop
    Loop --> CreateInfo
    CreateInfo --> QueryFeat
    QueryFeat --> QueryProp
    QueryProp --> QueryQueue
    QueryQueue --> QueryMem
    QueryMem --> QueryExt
    QueryExt --> Score
    Score --> Store
```

**Queue Family Selection**

The system identifies compute and transfer queue families using priority-based selection:

- **Compute Queue**: Prefers compute-only queue families, then compute+graphics, then any family supporting compute.
- **Transfer Queue**: Prefers transfer-only families, then any transfer-capable family, falling back to the compute queue if no dedicated transfer queue exists.

Sources: [src/gpu.h:96-113](), [src/gpu.h:184-416]()

### Default GPU Selection

The default GPU is selected based on a scoring system that prioritizes discrete GPUs for performance.

| Device Type | Rough Score (Lower is better) |
|-------------|-------------------------|
| `VK_PHYSICAL_DEVICE_TYPE_DISCRETE_GPU` | 0 |
| `VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU` | 1 |
| `VK_PHYSICAL_DEVICE_TYPE_VIRTUAL_GPU` | 2 |
| `VK_PHYSICAL_DEVICE_TYPE_CPU` | 3 |

Sources: [src/gpu.cpp:80-81]()

---

## GpuInfo: Capability Detection

### Architecture

The `GpuInfo` class provides a read-only interface to query physical device capabilities. It uses a private implementation pattern with `GpuInfoPrivate` containing the logic for querying Vulkan features, properties, and extensions.

Title: "GpuInfo Class Structure and Implementation"
```mermaid
classDiagram
    class GpuInfo {
        +physicalDevice() VkPhysicalDevice
        +physicalDeviceFeatures() VkPhysicalDeviceFeatures
        +physicalDeviceProperties() VkPhysicalDeviceProperties
        +support_VK_KHR_8bit_storage() int
        +support_VK_KHR_16bit_storage() int
        +support_subgroup_basic() bool
    }
    class GpuInfoPrivate {
        -VkPhysicalDevice physical_device
        -VkPhysicalDeviceFeatures physical_device_features
        -VkPhysicalDeviceProperties physical_device_properties
        +query_features()
        +query_properties()
        +query_extensions()
    }
    GpuInfo *-- GpuInfoPrivate : d
```

Sources: [src/gpu.h:184-416]()

### Capability Query Methods

Capability detection is performed using standard Vulkan queries:

| Method | Purpose | Implementation Detail |
|--------|---------|-------------------|
| `query_features()` | Basic device features | Calls `vkGetPhysicalDeviceFeatures` [src/gpu.h:108](). |
| `query_properties()` | Device properties and limits | Calls `vkGetPhysicalDeviceProperties` [src/gpu.h:112](). |
| `query_queue_properties()` | Queue family indices | Calls `vkGetPhysicalDeviceQueueFamilyProperties` [src/gpu.h:113](). |
| `query_memory_properties()` | Memory heaps and types | Calls `vkGetPhysicalDeviceMemoryProperties` [src/gpu.h:111](). |
| `query_extensions()` | Available extensions | Calls `vkEnumerateDeviceExtensionProperties` [src/gpu.h:94](). |

Sources: [src/gpu.h:94-113]()

---

## VulkanDevice: Logical Device Management

### Device Creation

The `VulkanDevice` class wraps a `VkDevice` (logical device) along with its associated queues, allocators, and pipeline caches.

Title: "VulkanDevice Initialization"
```mermaid
graph TB
    GetDevice["get_gpu_device(device_index)"]
    CheckCache["Check g_default_vkdev[i]"]
    Create["new VulkanDevice(device_index)"]
    
    subgraph "VulkanDevice::VulkanDevice"
        GetInfo["info = g_gpu_infos[i]"]
        CreateDevice["vkCreateDevice()"]
        GetQueues["vkGetDeviceQueue()"]
        InitAllocators["Create VkBlobAllocator/VkStagingAllocator"]
        InitCache["new PipelineCache()"]
        InitDummy["Create Dummy VkMat/VkImageMat"]
    end
    
    Return["Return VulkanDevice*"]
    
    GetDevice --> CheckCache
    CheckCache -->|"Exists"| Return
    CheckCache -->|"Not Cached"| Create
    Create --> GetInfo
    GetInfo --> CreateDevice
    CreateDevice --> GetQueues
    GetQueues --> InitAllocators
    InitAllocators --> InitCache
    InitCache --> InitDummy
    InitDummy --> Return
```

Sources: [src/gpu.h:423-549](), [src/gpu.cpp:89]()

### VulkanDevice Components

| Component | Type | Purpose |
|-----------|------|---------|
| `info` | `const GpuInfo&` | Reference to physical device capabilities [src/gpu.h:541](). |
| Compute queues | `std::vector<VkQueue>` | Queues dedicated to compute operations [src/gpu.h:476](). |
| Transfer queues | `std::vector<VkQueue>` | Queues for memory transfers [src/gpu.h:477](). |
| Blob allocators | `std::vector<VkBlobAllocator*>` | Pool of allocators for GPU buffers [src/gpu.h:479](). |
| Pipeline cache | `PipelineCache*` | Shared cache for compiled shader pipelines [src/gpu.h:481](). |

Sources: [src/gpu.h:423-549]()

### Queue Management

`VulkanDevice` maintains separate pools for compute and transfer queues to support multi-threaded command recording:

- `acquire_queue(uint32_t queue_family_index)`: Retrieves an available queue from the pool [src/gpu.h:466]().
- `reclaim_queue(uint32_t queue_family_index, VkQueue queue)`: Returns a queue to the pool for reuse [src/gpu.h:467]().

Sources: [src/gpu.h:466-467]()

---

## Extension and Function Loading

### Function Pointer Resolution

ncnn resolves Vulkan function pointers at runtime to support dynamic loading via `NCNN_VULKAN_LOADER` and to maintain compatibility with older Vulkan SDKs using `vulkan_header_fix.h`.

- **Instance Functions**: Resolved during instance creation using `vkGetInstanceProcAddr` [src/gpu.cpp:252]().
- **Device Functions**: Resolved during `VulkanDevice` initialization using `vkGetDeviceProcAddr` [src/gpu.h:103]().

Key extensions handled include:
- `VK_KHR_get_physical_device_properties2` [src/vulkan_header_fix.h:19]()
- `VK_KHR_external_memory_capabilities` [src/vulkan_header_fix.h:102]()
- `VK_KHR_cooperative_matrix` [src/gpu.h:142]()

Sources: [src/gpu.h:33-178](), [src/gpu.cpp:106-252](), [src/vulkan_header_fix.h:1-125]()

---

## Summary of Key Classes

| Class | File | Role |
|-------|------|------|
| `__ncnn_vulkan_instance_holder` | [src/gpu.cpp:37]() | Manages the singleton `VkInstance` and global library loading state. |
| `GpuInfo` | [src/gpu.h:184]() | Read-only interface for physical device capabilities and Vulkan limits. |
| `VulkanDevice` | [src/gpu.h:423]() | Primary wrapper for a logical `VkDevice`, managing queues, allocators, and the pipeline cache. |
| `PipelineCache` | [src/pipelinecache.h]() | Caches and manages the lifecycle of Vulkan pipelines and shader modules [src/gpu.h:481](). |

Sources: [src/gpu.cpp:37-78](), [src/gpu.h:184-549]()

---

# Page: Command Recording and Pipeline Execution

# Command Recording and Pipeline Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/allocator.cpp](src/allocator.cpp)
- [src/allocator.h](src/allocator.h)
- [src/command.cpp](src/command.cpp)
- [src/command.h](src/command.h)
- [src/convert_ycbcr.comp](src/convert_ycbcr.comp)
- [src/gpu.cpp](src/gpu.cpp)
- [src/gpu.h](src/gpu.h)
- [src/net.cpp](src/net.cpp)
- [src/option.cpp](src/option.cpp)
- [src/option.h](src/option.h)
- [src/pipeline.cpp](src/pipeline.cpp)
- [src/pipeline.h](src/pipeline.h)
- [src/vulkan_header_fix.h](src/vulkan_header_fix.h)

</details>



This document describes the command recording and pipeline execution system for GPU compute operations in ncnn's Vulkan backend. This system provides the interface for recording GPU work into Vulkan command buffers and executing compute shaders on the GPU.

**Scope:** This page covers the `VkCompute` class used for recording GPU operations, the `Pipeline` class for managing compute pipelines, and the execution flow from command recording to GPU submission.

---

## VkCompute Class Architecture

The `VkCompute` class is the primary interface for recording GPU compute operations. It encapsulates a Vulkan command buffer and manages the recording, submission, and synchronization of GPU work.

Title: VkCompute and Pipeline Class Relationship
```mermaid
classDiagram
    class VkCompute {
        -VulkanDevice* vkdev
        -VkComputePrivate* d
        +VkCompute(vkdev)
        +record_upload(src, dst, opt)
        +record_download(src, dst, opt)
        +record_clone(src, dst, opt)
        +record_pipeline(pipeline, bindings, constants, dispatcher)
        +submit_and_wait()
        +reset()
        +pending_dispatch_total()
    }

    class VkComputePrivate {
        -VkCommandPool compute_command_pool
        -VkCommandBuffer compute_command_buffer
        -VkFence compute_command_fence
        -vector~VkMat~ upload_staging_buffers
        -vector~VkMat~ download_post_buffers
        -vector~record~ delayed_records
        -uint64_t pending_dispatch_total
        -VkQueryPool query_pool
        +init()
        +begin_command_buffer()
        +end_command_buffer()
    }

    class Pipeline {
        -VulkanDevice* vkdev
        -PipelinePrivate* d
        +set_local_size_xyz(w, h, c)
        +create(spv_data, specializations)
        +pipeline()
        +descriptor_update_template()
    }

    class VkTransfer {
        -VulkanDevice* vkdev
        -VkTransferPrivate* d
        +record_upload(src, dst, opt)
        +submit_and_wait()
        +reset()
    }

    VkCompute *-- VkComputePrivate
    VkCompute ..> Pipeline : "uses"
    VkCompute --> VulkanDevice : "references"
```

Sources: [src/command.h:22-88](), [src/command.cpp:13-189](), [src/pipeline.h:15-88]()

---

## Command Buffer Lifecycle

The command buffer follows a specific lifecycle from initialization through recording, submission, and reset.

Title: Vulkan Command Buffer State Transitions
```mermaid
stateDiagram-v2
    [*] --> Initialized: "VkCompute::VkCompute()"
    Initialized --> Recording: "begin_command_buffer()"
    Recording --> Recording: "record_upload/download/clone/pipeline"
    Recording --> ReadyToSubmit: "end_command_buffer()"
    ReadyToSubmit --> Submitting: "vkQueueSubmit()"
    Submitting --> WaitingFence: "vkWaitForFences()"
    WaitingFence --> Completed: "Fence signaled"
    Completed --> Reset: "reset()"
    Reset --> Recording: "begin_command_buffer()"
    
    note right of Recording
        Operations recorded:
        - Upload/Download
        - Clone
        - Pipeline dispatch
        - Memory barriers
    end note
    
    note right of Completed
        Post-processing:
        - Download data copies
        - FP16/BF16 conversions
    end note
```

**Initialization** ([src/command.cpp:255-316]()):
- Creates `VkCommandPool` via `vkCreateCommandPool` [src/gpu.cpp:134-134]().
- Allocates primary `VkCommandBuffer` from the pool using `vkAllocateCommandBuffers` [src/gpu.cpp:106-106]().
- Creates `VkFence` for synchronization via `vkCreateFence` [src/gpu.cpp:139-139]().
- For devices with push descriptor support, begins command buffer immediately via `begin_command_buffer()` [src/command.cpp:299-302]().

Sources: [src/command.cpp:255-316](), [src/gpu.cpp:106-147]()

---

## Command Recording Operations

### Upload and Download Operations

Data transfer between CPU and GPU is recorded using staging buffers and memory barriers.

Title: CPU-GPU Data Transfer Flow
```mermaid
sequenceDiagram
    participant App as "Application/Net"
    participant VkCompute as "VkCompute"
    participant Staging as "Staging Buffer (VkMat)"
    participant GPU as "GPU Buffer (VkMat)"
    participant CB as "VkCommandBuffer"

    Note over App,CB: Upload Path (record_upload)
    App->>VkCompute: record_upload(src, dst, opt)
    VkCompute->>Staging: "Create staging buffer"
    VkCompute->>Staging: "memcpy CPU data"
    VkCompute->>Staging: "Set access_flags = HOST_WRITE"
    VkCompute->>CB: "Record convert_packing"
    VkCompute->>GPU: "Create destination buffer"
    
    Note over App,CB: Download Path (record_download)
    App->>VkCompute: record_download(src, dst, opt)
    VkCompute->>CB: "Record convert_packing to staging"
    VkCompute->>CB: "Record buffer memory barrier"
    VkCompute->>CB: "Mark for post-download memcpy"
```

**Upload Implementation** ([src/command.cpp:358-432]()):
1. **CPU to FP16 conversion**: Converts FP32 to FP16/BF16 on CPU if using discrete GPU or specific precision modes.
2. **Create staging buffer**: Allocates mappable staging buffer using `staging_vkallocator` [src/option.h:54-54]().
3. **Copy to staging**: Uses `memcpy` to transfer data from CPU `Mat` to staging buffer.
4. **Flush staging**: Calls `allocator->flush()` to make CPU writes visible to GPU if memory is not coherent.
5. **Convert packing**: Records `vkdev->convert_packing()` command to convert element packing and optionally cast types.

**Download Implementation** ([src/command.cpp:434-586]()):
1. **Convert packing**: Records conversion to staging buffer with optimal packing.
2. **Memory barrier**: Inserts `VkBufferMemoryBarrier` to ensure GPU writes complete before CPU read [src/command.cpp:556-566]().
3. **Delayed memcpy**: Schedules post-execution memory copy from staging to destination `Mat` using `delayed_records` [src/command.cpp:581-582]().
4. **FP16 to CPU conversion**: Schedules FP16/BF16 to FP32 conversion after download completes [src/command.cpp:539-550]().

Sources: [src/command.cpp:358-586](), [src/option.h:10-76]()

### Clone Operations

Clone operations duplicate data between `Mat`, `VkMat`, and `VkImageMat` representations.

| Source Type | Destination Type | Implementation |
|-------------|------------------|----------------|
| `Mat` | `VkMat` | CPU→Staging→GPU (via `record_upload`) |
| `Mat` | `VkImageMat` | CPU→Staging→GPU buffer→GPU image |
| `VkMat` | `Mat` | GPU→Staging→CPU (via `record_download`) |
| `VkImageMat` | `Mat` | GPU image→GPU buffer→Staging→CPU |
| `VkMat` | `VkMat` | GPU buffer copy or packing conversion |
| `VkImageMat` | `VkImageMat` | GPU image copy |

Sources: [src/command.cpp:588-1038]()

---

## Pipeline Execution

Pipeline execution involves binding a compute pipeline, setting up descriptors, and dispatching work.

Title: Pipeline Lifecycle and Dispatch
```mermaid
graph TB
    subgraph "Pipeline Creation"
        A["Pipeline::create()"] --> B["Compile shader module"]
        B --> C["Create descriptor set layout"]
        C --> D["Create pipeline layout"]
        D --> E["Create compute pipeline"]
        E --> F["Create descriptor update template"]
    end
    
    subgraph "Recording Pipeline Dispatch"
        G["VkCompute::record_pipeline()"] --> H["Process bindings<br/>(VkMat/VkImageMat)"]
        H --> I["Insert memory barriers<br/>if needed"]
        I --> J["Bind pipeline"]
        J --> K["Update descriptors<br/>(push or allocate)"]
        K --> L["Push constants"]
        L --> M["vkCmdDispatch()<br/>or vkCmdDispatchIndirect()"]
    end
    
    subgraph "Workgroup Calculation"
        M --> N["Calculate workgroups"]
        N --> O["group_count_x = (w + local_x - 1) / local_x<br/>group_count_y = (h + local_y - 1) / local_y<br/>group_count_z = (c + local_z - 1) / local_z"]
    end
    
    F -.stored in.-> P["PipelineCache"]
    P -.reused by.-> G
```

**Pipeline Creation** ([src/pipeline.cpp:219-237]()):
- `Pipeline::create()` queries `PipelineCache` [src/pipelinecache.h]() for cached pipeline objects.
- If not cached, creates shader module, layouts, and pipeline via `vkCreateComputePipelines` [src/gpu.cpp:135-135]().
- Stores created objects in `PipelinePrivate` structure [src/pipeline.cpp:18-33]().

**Local Workgroup Size** ([src/pipeline.cpp:65-217]()):
- `set_optimal_local_size_xyz()`: Automatically calculates optimal workgroup dimensions based on tensor shape and device limits like `max_workgroup_invocations` [src/pipeline.cpp:88-88]().
- `adjust_xyz()`: Ensures total threads are multiple of subgroup size for optimal performance by adjusting `local_size_x/y/z` [src/pipeline.cpp:136-203]().

**Descriptor Binding** ([src/command.cpp:1040-1348]()):
- **Push descriptors**: Uses `vkCmdPushDescriptorSetWithTemplateKHR` for direct binding if supported by the device.
- **Traditional path**: Allocates descriptor set from pool using `vkAllocateDescriptorSets` [src/gpu.cpp:107-107]() and binds with `vkCmdBindDescriptorSets` [src/gpu.cpp:113-113]().

**Dispatch** ([src/command.cpp:1350-1433]()):
- Calculates workgroup counts based on dispatcher dimensions and local workgroup size.
- Accumulates `pending_dispatch_total` for submit thresholding [src/command.cpp:1432-1432]().

Sources: [src/command.cpp:1040-1433](), [src/pipeline.cpp:65-237](), [src/gpu.cpp:106-147]()

---

## Memory Barriers

Memory barriers ensure proper synchronization between GPU operations by controlling when memory becomes visible between pipeline stages.

**Barrier Functions** ([src/command.cpp:2187-2296]()):

| Function | Access Pattern | Pipeline Stages | Purpose |
|----------|----------------|-----------------|---------|
| `barrier_readwrite(VkMat)` | `SHADER_WRITE` → `SHADER_READ\|WRITE` | `COMPUTE` → `COMPUTE` | Ensure compute shader writes visible to subsequent shader reads. |
| `barrier_readonly(VkImageMat)` | `current` → `SHADER_READ` | `current` → `COMPUTE` | Prepare image for shader sampling. |

Sources: [src/command.cpp:2187-2296](), [src/gpu.cpp:126-126]()

---

## Submission and Synchronization

The submit-and-wait mechanism executes recorded commands and synchronizes with the CPU.

Title: Command Buffer Submission and Post-Processing
```mermaid
sequenceDiagram
    participant Net as "NetPrivate::forward_layer"
    participant VkCompute as "VkCompute"
    participant CB as "VkCommandBuffer"
    participant Queue as "VkQueue"
    participant Fence as "VkFence"

    Net->>VkCompute: "Check pending_dispatch_total"
    alt "threshold exceeded"
        Net->>VkCompute: submit_and_wait()
    end
    
    VkCompute->>CB: "vkEndCommandBuffer()"
    VkCompute->>Queue: "vkQueueSubmit(fence)"
    Queue->>Fence: "Signal on completion"
    VkCompute->>Fence: "vkWaitForFences(UINT64_MAX)"
    Fence-->>VkCompute: "GPU work complete"
    
    loop "For each delayed record"
        VkCompute->>VkCompute: "Execute post-processing"
        Note over VkCompute: - memcpy downloads<br/>- FP16→FP32 conversion
    end
    
    VkCompute->>VkCompute: "Clear staging buffers"
    VkCompute->>CB: "vkResetCommandBuffer()"
    VkCompute->>CB: "vkBeginCommandBuffer()"
    VkCompute-->>Net: "Ready for new commands"
```

**Submission Threshold** ([src/net.cpp:250-298]()):
During the network forward pass, `NetPrivate::forward_layer` [src/net.cpp:192-192]() automatically calls `submit_and_wait()` when `cmd.pending_dispatch_total()` exceeds a threshold. This threshold scales with device performance to prevent driver timeouts.

**submit_and_wait() Implementation** ([src/command.cpp:1435-1587]()):
1. **End command buffer**: Calls `vkEndCommandBuffer()` [src/gpu.cpp:166-166]().
2. **Submit to queue**: Submits command buffer to compute queue with fence via `vkQueueSubmit` [src/gpu.cpp:192-192]().
3. **Wait for fence**: Blocks until GPU work completes with `vkWaitForFences` [src/gpu.cpp:127-127]().
4. **Post-processing**: Executes delayed operations like memory copies and precision casting (e.g., `post_cast_float16_to_float32` [src/command.cpp:1546-1559]()).
5. **Reset**: Resets fence via `vkResetFences` [src/gpu.cpp:124-124]() and command buffer for reuse.

Sources: [src/command.cpp:1435-1605](), [src/net.cpp:192-298](), [src/gpu.cpp:124-192]()

---

## Benchmarking Support

When `NCNN_BENCHMARK` is enabled, `VkCompute` supports timestamp queries for performance measurement.

**Query Pool Management** ([src/command.cpp:1607-1652]()):
- `create_query_pool(query_count)`: Creates `VkQueryPool` with timestamp query type via `vkCreateQueryPool` [src/gpu.cpp:144-144]().
- Layer duration is computed using `vkCmdWriteTimestamp` [src/gpu.cpp:131-131]() and results are retrieved via `vkGetQueryPoolResults` [src/gpu.cpp:188-188]().

Sources: [src/command.cpp:1607-1695](), [src/gpu.cpp:131-188]()

---

## VkTransfer Class

`VkTransfer` is a specialized command recorder for weight upload operations during model loading.

**Differences from VkCompute:**
- Optimized for bulk data transfer using `VkTransferPrivate` [src/command.h:90-91]().
- Simpler operations: only buffer uploads, no pipeline dispatch.
- Uses `staging_vkallocator` for transfer operations [src/command.cpp:1718-1718]().

Sources: [src/command.cpp:1697-1997](), [src/command.h:90-111]()

---

# Page: GPU Memory and Data Transfer

# GPU Memory and Data Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/allocator.cpp](src/allocator.cpp)
- [src/allocator.h](src/allocator.h)
- [src/command.cpp](src/command.cpp)
- [src/command.h](src/command.h)
- [src/convert_ycbcr.comp](src/convert_ycbcr.comp)
- [src/gpu.cpp](src/gpu.cpp)
- [src/gpu.h](src/gpu.h)
- [src/layer/arm/cast_arm.cpp](src/layer/arm/cast_arm.cpp)
- [src/layer/arm/cast_arm.h](src/layer/arm/cast_arm.h)
- [src/layer/cast.cpp](src/layer/cast.cpp)
- [src/layer/cast.h](src/layer/cast.h)
- [src/layer/vulkan/absval_vulkan.cpp](src/layer/vulkan/absval_vulkan.cpp)
- [src/mat.cpp](src/mat.cpp)
- [src/mat.h](src/mat.h)
- [src/mat_pixel.cpp](src/mat_pixel.cpp)
- [src/mat_pixel_android.cpp](src/mat_pixel_android.cpp)
- [src/mat_pixel_drawing.cpp](src/mat_pixel_drawing.cpp)
- [src/mat_pixel_drawing_font.h](src/mat_pixel_drawing_font.h)
- [src/mat_pixel_resize.cpp](src/mat_pixel_resize.cpp)
- [src/net.cpp](src/net.cpp)
- [src/option.cpp](src/option.cpp)
- [src/option.h](src/option.h)
- [src/pipeline.cpp](src/pipeline.cpp)
- [src/pipeline.h](src/pipeline.h)
- [src/vulkan_header_fix.h](src/vulkan_header_fix.h)
- [tests/test_mat_pixel.cpp](tests/test_mat_pixel.cpp)
- [tests/test_mat_pixel_resize.cpp](tests/test_mat_pixel_resize.cpp)

</details>



This document describes GPU memory structures, memory allocation strategies, and CPU-GPU data transfer mechanisms in ncnn's Vulkan backend. It covers the `VkMat` and `VkImageMat` tensor types, the `VkAllocator` hierarchy for memory management, and the transfer operations provided by `VkCompute` and `VkTransfer` for moving data between host and device memory.

---

## GPU Tensor Types

ncnn uses two primary data structures to represent tensors in GPU memory: `VkMat` for buffer-backed storage and `VkImageMat` for image-backed storage. Both types wrap underlying Vulkan resources and provide automatic reference counting.

### VkBufferMemory Structure

The `VkBufferMemory` structure represents a buffer allocation with associated metadata:

```mermaid
graph TB
    VkBufferMemory["VkBufferMemory"]
    VkBufferMemory --> buffer["VkBuffer buffer"]
    VkBufferMemory --> memory["VkDeviceMemory memory"]
    VkBufferMemory --> mapped_ptr["void* mapped_ptr"]
    VkBufferMemory --> offset["size_t offset"]
    VkBufferMemory --> capacity["size_t capacity"]
    VkBufferMemory --> memory_type_index["uint32_t memory_type_index"]
    VkBufferMemory --> access_flags["VkAccessFlags access_flags"]
    VkBufferMemory --> stage_flags["VkPipelineStageFlags stage_flags"]
    VkBufferMemory --> refcount["int refcount"]
```

**Sources:** [src/allocator.h:212-232]()

### VkImageMemory Structure

The `VkImageMemory` structure represents an image allocation with image-specific properties:

```mermaid
graph TB
    VkImageMemory["VkImageMemory"]
    VkImageMemory --> image["VkImage image"]
    VkImageMemory --> imageview["VkImageView imageview"]
    VkImageMemory --> memory["VkDeviceMemory memory"]
    VkImageMemory --> mapped_ptr["void* mapped_ptr"]
    VkImageMemory --> dimensions["width, height, depth"]
    VkImageMemory --> format["VkFormat format"]
    VkImageMemory --> bind_offset["size_t bind_offset"]
    VkImageMemory --> bind_capacity["size_t bind_capacity"]
    VkImageMemory --> access_flags["VkAccessFlags access_flags"]
    VkImageMemory --> image_layout["VkImageLayout image_layout"]
    VkImageMemory --> stage_flags["VkPipelineStageFlags stage_flags"]
    VkImageMemory --> command_refcount["int command_refcount"]
    VkImageMemory --> refcount["int refcount"]
```

The `command_refcount` field tracks in-flight command buffer references, allowing safe cleanup when both userspace and command references reach zero.

**Sources:** [src/allocator.h:234-265]()

### VkMat and VkImageMat Classes

Both `VkMat` and `VkImageMat` provide tensor-like interfaces wrapping the underlying memory structures. They inherit dimension properties (width, height, depth, channels) and element packing information from the base `Mat` class.

| Property | VkMat | VkImageMat |
|----------|-------|------------|
| Storage | `VkBufferMemory*` | `VkImageMemory*` |
| Access | Linear buffer access | Texture sampling |
| Use Cases | Compute shaders, general tensors | Image operations, texture inputs |
| Memory Layout | Tightly packed | Optimal tiling (driver-dependent) |

**Sources:** [src/mat.h:44-47](), [src/mat.h:1099-1222](), [src/mat.h:1224-1335]() (Note: Line numbers for definitions are representative of the class structure in the header).

---

## VkAllocator Architecture

The `VkAllocator` base class defines the interface for all GPU memory allocators. Each allocator selects appropriate memory types based on usage requirements and device capabilities.

### Memory Type Selection

Memory types are selected based on required and preferred properties within the `VulkanDevice`. The `VkAllocator` base class stores the selected memory type indices for buffers and images:

- `buffer_memory_type_index` - memory type for buffer allocations
- `image_memory_type_index` - memory type for image allocations
- `mappable` - whether the memory type is host-visible
- `coherent` - whether the memory type is host-coherent

**Sources:** [src/allocator.h:267-299]()

### Buffer and Image Allocation

The `VkAllocator` interface defines separate allocation paths for buffers and images:

```mermaid
graph TB
    VkAllocator["VkAllocator (abstract)"]
    
    VkAllocator --> fastMalloc_buffer["fastMalloc(size_t size)<br/>→ VkBufferMemory*"]
    VkAllocator --> fastFree_buffer["fastFree(VkBufferMemory* ptr)"]
    VkAllocator --> fastMalloc_image["fastMalloc(w, h, c, elemsize, elempack)<br/>→ VkImageMemory*"]
    VkAllocator --> fastFree_image["fastFree(VkImageMemory* ptr)"]
    
    VkAllocator --> flush["flush(VkBufferMemory* ptr)<br/>For non-coherent memory"]
    VkAllocator --> invalidate["invalidate(VkBufferMemory* ptr)<br/>For non-coherent memory"]
```

Non-coherent memory requires explicit flush and invalidate operations, which round to `non_coherent_atom_size` boundaries.

**Sources:** [src/allocator.h:275-282]()

---

## Memory Allocator Types

ncnn provides specialized allocators, each optimized for different usage patterns:

### Allocator Comparison

| Allocator | Purpose | Lifetime | Pooling | Memory Type |
|-----------|---------|----------|---------|-------------|
| `VkBlobAllocator` | Temporary blobs during inference | Per-inference | Yes | Device-local or host-visible |
| `VkWeightAllocator` | Persistent model weights | Model lifetime | No | Device-local (optionally host-visible) |
| `VkStagingAllocator` | Staging buffers for transfers | Per-command | Yes | Host-visible, coherent |

**Sources:** [src/allocator.h:301-401]()

---

## CPU-GPU Data Transfer

Data transfer between CPU and GPU memory involves format conversions, staging buffers, and memory barriers. The `VkCompute` class orchestrates these transfers through a delayed recording system.

### Upload Path

The upload path converts CPU tensors to GPU format with optional precision conversion. `VkCompute::record_upload` handles the recording of these operations into the command buffer.

```mermaid
graph TB
    subgraph "CPU to GPU Upload Path"
        A["Mat (CPU)<br/>fp32/fp16/bf16"]
        A --> B{"Precision<br/>conversion?"}
        B -->|Discrete GPU| C["CPU-side cast<br/>fp32 → fp16/bf16"]
        B -->|Integrated GPU| D["Keep fp32<br/>(GPU will cast)"]
        C --> E["Mat src_fp16"]
        D --> E
        
        E --> F{"Elempack > 4?"}
        F -->|Yes| G["convert_packing<br/>to pack4"]
        F -->|No| H["VkMat staging"]
        G --> H
        
        H --> I["memcpy to<br/>staging.mapped_ptr"]
        I --> J["VkAllocator::flush<br/>(if non-coherent)"]
        J --> K["Mark HOST_WRITE_BIT"]
        K --> L["VulkanDevice::convert_packing<br/>(staging → dst)"]
        L --> M["VkMat (GPU)<br/>device-local"]
    end
```

**Sources:** [src/command.h:29-30](), [src/command.cpp:358-432]() (Note: implementation details in `command.cpp` vary based on specific overloads).

### Download Path

The download path reverses the upload process, converting GPU tensors back to CPU format via `VkCompute::record_download`.

```mermaid
graph TB
    subgraph "GPU to CPU Download Path"
        A["VkMat (GPU)<br/>device-local"]
        A --> B["VulkanDevice::convert_packing<br/>(src → staging)"]
        B --> C["VkMat staging<br/>host-visible"]
        
        C --> D["Memory barrier:<br/>SHADER_WRITE → HOST_READ"]
        D --> E["Record in delayed_records"]
        
        E --> F["submit_and_wait()"]
        F --> G["VkAllocator::invalidate<br/>(if non-coherent)"]
        G --> H["memcpy from<br/>staging.mapped_ptr"]
        
        H --> I{"Precision<br/>conversion?"}
        I -->|Discrete GPU| J["CPU-side cast<br/>fp16/bf16 → fp32"]
        I -->|Integrated GPU| K["Already fp32"]
        J --> L["Mat (CPU)<br/>fp32"]
        K --> L
    end
```

**Sources:** [src/command.h:31](), [src/command.cpp:434-586]()

---

## Transfer Operations in VkCompute

The `VkCompute` class provides high-level transfer operations that manage staging buffers, memory barriers, and format conversions automatically.

### Record Upload and Download

`VkCompute::record_upload` and `VkCompute::record_download` are the primary methods for moving data.

```cpp
void record_upload(const Mat& src, VkMat& dst, const Option& opt);
void record_download(const VkMat& src, Mat& dst, const Option& opt);
```

**Sources:** [src/command.h:29-31]()

### Record Clone Operations

`VkCompute` provides multiple `record_clone` overloads for copying between different memory spaces, including buffer-to-image and image-to-buffer copies.

| Signature | Use Case |
|-----------|----------|
| `record_clone(const Mat&, VkMat&)` | Host → Device (via staging) |
| `record_clone(const Mat&, VkImageMat&)` | Host → Device image (via staging) |
| `record_clone(const VkMat&, Mat&)` | Device → Host (via staging) |
| `record_clone(const VkMat&, VkMat&)` | Device → Device (buffer copy) |
| `record_clone(const VkMat&, VkImageMat&)` | Buffer → Image (via copy command) |

**Sources:** [src/command.h:33-47]()

---

## VkTransfer for Staging Operations

The `VkTransfer` class provides an alternative transfer mechanism, primarily intended for initial weight uploads during model loading. It uses specialized `VkStagingAllocator` to manage temporary host-visible memory for the transfer.

### VkTransfer Usage

```cpp
VkTransfer transfer(vkdev);
transfer.record_upload(src_mat, dst_vkmat, opt);
transfer.submit_and_wait();  // Submits to queue and synchronizes
```

**Sources:** [src/command.h:91-111](), [src/command.cpp:780-850]() (Note: Implementation details for `VkTransfer` private class are found in `command.cpp`).

---

## Data Transfer in Inference Pipeline

The `NetPrivate::forward_layer` function demonstrates how data transfers integrate into the inference pipeline, checking for `support_vulkan` and recording uploads/downloads as needed. If a layer supports Vulkan but its input is currently on the CPU, a `record_upload` is triggered. Conversely, if a layer requires CPU execution but its input is on the GPU, a `record_download` followed by a synchronization point (`submit_and_wait`) is performed.

```mermaid
graph TB
    subgraph "NetPrivate::forward_layer Execution"
        A["Check layer->support_vulkan"]
        A --> B{"GPU layer?"}
        
        B -->|Yes| C{"Input on GPU?"}
        C -->|No| D["cmd.record_upload<br/>Mat → VkMat"]
        C -->|Yes| E["do_forward_layer<br/>(GPU)"]
        D --> E
        
        B -->|No| F{"Input on CPU?"}
        F -->|No| G["cmd.record_download<br/>VkMat → Mat"]
        F -->|Yes| H["do_forward_layer<br/>(CPU)"]
        G --> I["cmd.submit_and_wait<br/>(sync point)"]
        I --> H
    end
```

**Sources:** [src/net.cpp:192-355](), [src/net.cpp:38-49]()

---

# Page: Vulkan Layer Implementations

# Vulkan Layer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer-guide/glsl-extension.md](docs/developer-guide/glsl-extension.md)
- [docs/developer-guide/glsl-extension.zh.md](docs/developer-guide/glsl-extension.zh.md)
- [src/layer/arm/unaryop_arm_asimdhp.cpp](src/layer/arm/unaryop_arm_asimdhp.cpp)
- [src/layer/loongarch/unaryop_loongarch.cpp](src/layer/loongarch/unaryop_loongarch.cpp)
- [src/layer/vulkan/absval_vulkan.h](src/layer/vulkan/absval_vulkan.h)
- [src/layer/vulkan/batchnorm_vulkan.cpp](src/layer/vulkan/batchnorm_vulkan.cpp)
- [src/layer/vulkan/cast_vulkan.cpp](src/layer/vulkan/cast_vulkan.cpp)
- [src/layer/vulkan/cast_vulkan.h](src/layer/vulkan/cast_vulkan.h)
- [src/layer/vulkan/clip_vulkan.cpp](src/layer/vulkan/clip_vulkan.cpp)
- [src/layer/vulkan/concat_vulkan.cpp](src/layer/vulkan/concat_vulkan.cpp)
- [src/layer/vulkan/convolution_vulkan.cpp](src/layer/vulkan/convolution_vulkan.cpp)
- [src/layer/vulkan/convolution_vulkan.h](src/layer/vulkan/convolution_vulkan.h)
- [src/layer/vulkan/convolutiondepthwise_vulkan.cpp](src/layer/vulkan/convolutiondepthwise_vulkan.cpp)
- [src/layer/vulkan/convolutiondepthwise_vulkan.h](src/layer/vulkan/convolutiondepthwise_vulkan.h)
- [src/layer/vulkan/deconvolution_vulkan.cpp](src/layer/vulkan/deconvolution_vulkan.cpp)
- [src/layer/vulkan/deconvolution_vulkan.h](src/layer/vulkan/deconvolution_vulkan.h)
- [src/layer/vulkan/deconvolutiondepthwise_vulkan.cpp](src/layer/vulkan/deconvolutiondepthwise_vulkan.cpp)
- [src/layer/vulkan/deconvolutiondepthwise_vulkan.h](src/layer/vulkan/deconvolutiondepthwise_vulkan.h)
- [src/layer/vulkan/dropout_vulkan.cpp](src/layer/vulkan/dropout_vulkan.cpp)
- [src/layer/vulkan/eltwise_vulkan.cpp](src/layer/vulkan/eltwise_vulkan.cpp)
- [src/layer/vulkan/eltwise_vulkan.h](src/layer/vulkan/eltwise_vulkan.h)
- [src/layer/vulkan/flatten_vulkan.cpp](src/layer/vulkan/flatten_vulkan.cpp)
- [src/layer/vulkan/gemm_vulkan.cpp](src/layer/vulkan/gemm_vulkan.cpp)
- [src/layer/vulkan/gemm_vulkan.h](src/layer/vulkan/gemm_vulkan.h)
- [src/layer/vulkan/hardsigmoid_vulkan.cpp](src/layer/vulkan/hardsigmoid_vulkan.cpp)
- [src/layer/vulkan/hardswish_vulkan.cpp](src/layer/vulkan/hardswish_vulkan.cpp)
- [src/layer/vulkan/innerproduct_vulkan.cpp](src/layer/vulkan/innerproduct_vulkan.cpp)
- [src/layer/vulkan/innerproduct_vulkan.h](src/layer/vulkan/innerproduct_vulkan.h)
- [src/layer/vulkan/instancenorm_vulkan.cpp](src/layer/vulkan/instancenorm_vulkan.cpp)
- [src/layer/vulkan/normalize_vulkan.cpp](src/layer/vulkan/normalize_vulkan.cpp)
- [src/layer/vulkan/packing_vulkan.cpp](src/layer/vulkan/packing_vulkan.cpp)
- [src/layer/vulkan/padding_vulkan.cpp](src/layer/vulkan/padding_vulkan.cpp)
- [src/layer/vulkan/permute_vulkan.cpp](src/layer/vulkan/permute_vulkan.cpp)
- [src/layer/vulkan/pooling_vulkan.cpp](src/layer/vulkan/pooling_vulkan.cpp)
- [src/layer/vulkan/prelu_vulkan.cpp](src/layer/vulkan/prelu_vulkan.cpp)
- [src/layer/vulkan/priorbox_vulkan.cpp](src/layer/vulkan/priorbox_vulkan.cpp)
- [src/layer/vulkan/relu_vulkan.cpp](src/layer/vulkan/relu_vulkan.cpp)
- [src/layer/vulkan/reorg_vulkan.cpp](src/layer/vulkan/reorg_vulkan.cpp)
- [src/layer/vulkan/reshape_vulkan.cpp](src/layer/vulkan/reshape_vulkan.cpp)
- [src/layer/vulkan/scale_vulkan.cpp](src/layer/vulkan/scale_vulkan.cpp)
- [src/layer/vulkan/sdpa_vulkan.cpp](src/layer/vulkan/sdpa_vulkan.cpp)
- [src/layer/vulkan/sdpa_vulkan.h](src/layer/vulkan/sdpa_vulkan.h)
- [src/layer/vulkan/shader/absval.comp](src/layer/vulkan/shader/absval.comp)
- [src/layer/vulkan/shader/convolution_1x1s1d1_cm.comp](src/layer/vulkan/shader/convolution_1x1s1d1_cm.comp)
- [src/layer/vulkan/shader/convolution_gemm_cm.comp](src/layer/vulkan/shader/convolution_gemm_cm.comp)
- [src/layer/vulkan/shader/convolution_winograd_gemm_cm.comp](src/layer/vulkan/shader/convolution_winograd_gemm_cm.comp)
- [src/layer/vulkan/shader/deconvolution_gemm_cm.comp](src/layer/vulkan/shader/deconvolution_gemm_cm.comp)
- [src/layer/vulkan/shader/deconvolution_gemm_packed.comp](src/layer/vulkan/shader/deconvolution_gemm_packed.comp)
- [src/layer/vulkan/shader/eltwise.comp](src/layer/vulkan/shader/eltwise.comp)
- [src/layer/vulkan/shader/gemm.comp](src/layer/vulkan/shader/gemm.comp)
- [src/layer/vulkan/shader/gemm_cm.comp](src/layer/vulkan/shader/gemm_cm.comp)
- [src/layer/vulkan/shader/gemm_sg.comp](src/layer/vulkan/shader/gemm_sg.comp)
- [src/layer/vulkan/shader/instancenorm_coeffs.comp](src/layer/vulkan/shader/instancenorm_coeffs.comp)
- [src/layer/vulkan/shader/instancenorm_coeffs_pack4.comp](src/layer/vulkan/shader/instancenorm_coeffs_pack4.comp)
- [src/layer/vulkan/shader/instancenorm_reduce_mean.comp](src/layer/vulkan/shader/instancenorm_reduce_mean.comp)
- [src/layer/vulkan/shader/instancenorm_reduce_mean_pack4.comp](src/layer/vulkan/shader/instancenorm_reduce_mean_pack4.comp)
- [src/layer/vulkan/shader/instancenorm_reduce_sum4_fp16_to_fp32.comp](src/layer/vulkan/shader/instancenorm_reduce_sum4_fp16_to_fp32.comp)
- [src/layer/vulkan/shader/instancenorm_reduce_sum4_fp16_to_fp32_pack4.comp](src/layer/vulkan/shader/instancenorm_reduce_sum4_fp16_to_fp32_pack4.comp)
- [src/layer/vulkan/shader/instancenorm_sub_mean_square.comp](src/layer/vulkan/shader/instancenorm_sub_mean_square.comp)
- [src/layer/vulkan/shader/instancenorm_sub_mean_square_pack4.comp](src/layer/vulkan/shader/instancenorm_sub_mean_square_pack4.comp)
- [src/layer/vulkan/shader/pooling.comp](src/layer/vulkan/shader/pooling.comp)
- [src/layer/vulkan/shader/pooling_pack4.comp](src/layer/vulkan/shader/pooling_pack4.comp)
- [src/layer/vulkan/shader/priorbox.comp](src/layer/vulkan/shader/priorbox.comp)
- [src/layer/vulkan/shader/priorbox_mxnet.comp](src/layer/vulkan/shader/priorbox_mxnet.comp)
- [src/layer/vulkan/shader/sdpa_cross.comp](src/layer/vulkan/shader/sdpa_cross.comp)
- [src/layer/vulkan/shader/sdpa_cross_cm.comp](src/layer/vulkan/shader/sdpa_cross_cm.comp)
- [src/layer/vulkan/shader/sdpa_fa.comp](src/layer/vulkan/shader/sdpa_fa.comp)
- [src/layer/vulkan/shader/sdpa_fa_cm.comp](src/layer/vulkan/shader/sdpa_fa_cm.comp)
- [src/layer/vulkan/shader/slice.comp](src/layer/vulkan/shader/slice.comp)
- [src/layer/vulkan/shader/slice_pack1to4.comp](src/layer/vulkan/shader/slice_pack1to4.comp)
- [src/layer/vulkan/shader/slice_pack4.comp](src/layer/vulkan/shader/slice_pack4.comp)
- [src/layer/vulkan/shader/softmax_div_sum.comp](src/layer/vulkan/shader/softmax_div_sum.comp)
- [src/layer/vulkan/shader/softmax_div_sum_pack4.comp](src/layer/vulkan/shader/softmax_div_sum_pack4.comp)
- [src/layer/vulkan/shader/softmax_exp_sub_max.comp](src/layer/vulkan/shader/softmax_exp_sub_max.comp)
- [src/layer/vulkan/shader/softmax_exp_sub_max_pack4.comp](src/layer/vulkan/shader/softmax_exp_sub_max_pack4.comp)
- [src/layer/vulkan/shader/softmax_reduce_max.comp](src/layer/vulkan/shader/softmax_reduce_max.comp)
- [src/layer/vulkan/shader/softmax_reduce_max_pack4.comp](src/layer/vulkan/shader/softmax_reduce_max_pack4.comp)
- [src/layer/vulkan/shader/unaryop.comp](src/layer/vulkan/shader/unaryop.comp)
- [src/layer/vulkan/sigmoid_vulkan.cpp](src/layer/vulkan/sigmoid_vulkan.cpp)
- [src/layer/vulkan/slice_vulkan.cpp](src/layer/vulkan/slice_vulkan.cpp)
- [src/layer/vulkan/tanh_vulkan.cpp](src/layer/vulkan/tanh_vulkan.cpp)
- [src/layer/vulkan/unaryop_vulkan.cpp](src/layer/vulkan/unaryop_vulkan.cpp)
- [src/layer/vulkan/unaryop_vulkan.h](src/layer/vulkan/unaryop_vulkan.h)
- [tests/perf/CMakeLists.txt](tests/perf/CMakeLists.txt)
- [tests/perf/perf_deconvolution.cpp](tests/perf/perf_deconvolution.cpp)
- [tests/perf/perf_sdpa_decode.cpp](tests/perf/perf_sdpa_decode.cpp)
- [tests/perf/perf_sdpa_prefill.cpp](tests/perf/perf_sdpa_prefill.cpp)
- [tests/test_slice.cpp](tests/test_slice.cpp)

</details>



This page documents the GPU-side layer classes located in `src/layer/vulkan/`. Each class wraps a CPU layer with a Vulkan compute pipeline that operates on `VkMat` tensors. The page covers the shared lifecycle pattern, packing layout selection, and the key per-layer implementation details including weight packing strategies, Winograd convolution shaders, and cooperative-matrix GEMM.

For the Vulkan pipeline and command recording infrastructure (`Pipeline`, `VkCompute`, `record_pipeline`), see [3.2](). For GPU memory management (`VkMat`, `VkTransfer`), see [3.3](). For the CPU-side counterparts of these layers, see [4]().

---

## Vulkan Layer Lifecycle

Every Vulkan layer class follows a three-phase lifecycle. The methods are defined on the base `Layer` class and overridden in each `_vulkan` subclass.

**Lifecycle Phases and Method Calls**

```mermaid
sequenceDiagram
    participant Net["Net"]
    participant L["Layer_vulkan"]
    participant P["Pipeline"]
    participant T["VkTransfer"]
    participant C["VkCompute"]

    Net->>L: "load_param(ParamDict)"
    Note over L: "reads kernel size, groups,<br/>sets support_vulkan=true"
    Net->>L: "create_pipeline(Option)"
    L->>L: "pack weights into weight_data_packed"
    L->>P: "new Pipeline(vkdev)"
    L->>P: "create(shader_type_index, opt, specializations)"
    Note over P: "compiles SPIR-V, sets local_size"
    Net->>L: "upload_model(VkTransfer&)"
    L->>T: "record_upload(weight_data_packed, weight_data_gpu, opt)"
    L->>L: "weight_data_packed.release()"
    Net->>L: "forward(VkMat, VkMat, VkCompute, Option)"
    L->>C: "record_pipeline(pipeline, bindings, constants, top_blob)"
```

Sources: [src/layer/vulkan/convolution_vulkan.cpp:58-176](), [src/layer/vulkan/convolutiondepthwise_vulkan.cpp:125-204](), [src/layer/vulkan/innerproduct_vulkan.cpp:26-225]()

| Phase | Method | Key Actions |
|---|---|---|
| Parameter load | `load_param` | Reads layer params; may set `support_vulkan = false` for dynamic weights [src/layer/vulkan/convolution_vulkan.cpp:46-56]() |
| Pipeline setup | `create_pipeline` | Packs weights on CPU; allocates `Pipeline` objects with specialization constants [src/layer/vulkan/convolution_vulkan.cpp:58-151]() |
| Weight upload | `upload_model` | Transfers packed weights to device-local `VkMat` via `VkTransfer::record_upload` [src/layer/vulkan/convolution_vulkan.h:21-21]() |
| Inference | `forward(VkMat, ...)` | Calls `VkCompute::record_pipeline` for each dispatch; no CPU/GPU sync here [src/layer/vulkan/convolution_vulkan.h:24-24]() |
| Cleanup | `destroy_pipeline` | Deletes `Pipeline` objects and any sub-layers [src/layer/vulkan/convolution_vulkan.h:19-19]() |

---

## Pack Variant Selection

The Vulkan layers use a **pack4** layout when channel counts are divisible by 4. Each shader invocation processes 4 channels at once using GLSL `vec4`. Two independent packing factors are computed: one for the input tensor and one for the output tensor.

```cpp
int elempack = num_input % 4 == 0 ? 4 : 1;
int out_elempack = num_output % 4 == 0 ? 4 : 1;
```

This yields four possible shader variants selected at `create_pipeline` time:

| `elempack` | `out_elempack` | Shader suffix example |
|---|---|---|
| 1 | 1 | `convolution` |
| 4 | 4 | `convolution_pack4` |
| 1 | 4 | `convolution_pack1to4` |
| 4 | 1 | `convolution_pack4to1` |

The correct `LayerShaderType` enum value is chosen and passed to `Pipeline::create`. The pipeline object is stored as a class member (e.g., `pipeline_convolution_pack4`).

Sources: [src/layer/vulkan/convolution_vulkan.cpp:97-111](), [src/layer/vulkan/convolutiondepthwise_vulkan.cpp:74-76](), [src/layer/vulkan/innerproduct_vulkan.cpp:33-34]()

**Packing variant selection in create_pipeline**

```mermaid
flowchart TD
    A["create_pipeline(opt)"]
    A --> B{"num_input % 4 == 0?"}
    B -- yes --> C["elempack = 4"]
    B -- no --> D["elempack = 1"]
    C --> E{"num_output % 4 == 0?"}
    D --> E
    E -- "4,4" --> F["shader: _pack4"]
    E -- "1,4" --> G["shader: _pack1to4"]
    E -- "4,1" --> H["shader: _pack4to1"]
    E -- "1,1" --> I["shader: (base)"]
    F --> J["pipeline->create(shader_type_index, opt, specializations)"]
    G --> J
    H --> J
    I --> J
```

Sources: [src/layer/vulkan/convolution_vulkan.cpp:97-111](), [src/layer/vulkan/deconvolution_vulkan.cpp:69-70]()

---

## Convolution_vulkan

**Class:** `Convolution_vulkan` in `src/layer/vulkan/convolution_vulkan.h`

`Convolution_vulkan` inherits from `Convolution` and selects one of several compute strategies at `create_pipeline` time, depending on kernel geometry, channel counts, and `Option` flags.

### Compute Path Selection

```mermaid
flowchart TD
    CP["create_pipeline(opt)"]
    CP --> PAD["create Padding_vulkan sub-layer"]
    CP --> IS1x1{"kernel_w==1 &&\nkernel_h==1?"}
    IS1x1 -- yes --> FCPATH["Create Reshape sub-layers\n(reshape_1x1xw, reshape_w)\nfor FC-style dispatch"]
    IS1x1 -- no --> IS3x3{"is_conv3x3s1d1 &&\nnum_input>=16 &&\nnum_output>=16?"}
    IS3x3 -- yes --> WINO{"opt.use_winograd_convolution?"}
    WINO -- yes --> CM{"vkdev->info.\nsupport_cooperative_matrix()\n&& opt.use_cooperative_matrix?"}
    CM -- yes --> WINO_CM["pipeline_convolution_3x3s1d1_winograd*_gemm\nusing convolution_winograd_gemm_cm shader"]
    CM -- no --> WINO_STD["pipeline_convolution_3x3s1d1_winograd*_gemm\nusing standard winograd_gemm shader"]
    WINO -- no --> GEMM
    IS3x3 -- no --> GEMM{"opt.use_sgemm_convolution?"}
    GEMM -- yes --> GEMM_PIPE["pipeline_convolution_gemm"]
    GEMM -- no --> STD["pipeline_convolution (direct)"]
```

Sources: [src/layer/vulkan/convolution_vulkan.cpp:58-180](), [src/layer/vulkan/convolution_vulkan.h:36-50]()

### Winograd Paths

For 3×3 stride-1 dilation-1 convolutions with at least 16 input and output channels, two Winograd variants are supported:

| Variant | Tile size | Filter domain size | Pipeline members |
|---|---|---|---|
| Winograd F(2,3) | 2×2 output | 4×4 = 16 transforms | `pipeline_convolution_3x3s1d1_winograd23_*` |
| Winograd F(4,3) | 4×4 output | 6×6 = 36 transforms | `pipeline_convolution_3x3s1d1_winograd43_*` |

Each variant is a three-stage pipeline:

1. **transform_input** — transforms input tiles into the frequency domain [src/layer/vulkan/convolution_vulkan.h:43-48]()
2. **gemm** — batched matrix multiply over all frequency positions [src/layer/vulkan/convolution_vulkan.h:44-49]()
3. **transform_output** — applies bias and activation, transforms back [src/layer/vulkan/convolution_vulkan.h:45-50]()

Kernel weights are transformed on the CPU during `create_pipeline` and stored in `weight_winograd23_data_packed` or `weight_winograd43_data_packed`, then uploaded via `upload_model`.

Sources: [src/layer/vulkan/convolution_vulkan.cpp:207-533](), [src/layer/vulkan/convolution_vulkan.h:43-50]()

### Cooperative Matrix GEMM

When `vkdev->info.support_cooperative_matrix()` returns true and FP16 storage is active, the Winograd GEMM stage uses the `convolution_winograd_gemm_cm` shader instead of the standard GEMM. This shader uses `GL_KHR_cooperative_matrix`.

The parameters `coopmat_M`, `coopmat_N`, `coopmat_K` and the unroll factors `UNROLL_SG_M/N/K`, `UNROLL_WG_M/N` are computed at pipeline creation time by calling `vkdev->info.get_optimal_cooperative_matrix_mnk(...)` [src/layer/vulkan/convolution_vulkan.cpp:195-204](). These are passed as Vulkan specialization constants.

Sources: [src/layer/vulkan/convolution_vulkan.cpp:180-210](), [src/layer/vulkan/convolution_vulkan.h:57-66]()

---

## Deconvolution_vulkan

**File:** `src/layer/vulkan/deconvolution_vulkan.cpp`

`Deconvolution_vulkan` implements transposed convolution. It creates two `Crop_vulkan` sub-layers (`crop` and `output_crop`) for post-convolution output trimming [src/layer/vulkan/deconvolution_vulkan.cpp:73-108]().

### Compute Paths

- **GEMM + col2im path**:
  - Weight layout: `(num_input/ep) × (maxk*num_output/oep)` — the kernel and output dimensions are fused [src/layer/vulkan/deconvolution_vulkan.cpp:165-203]().
  - Two pipelines: `pipeline_deconvolution_gemm` and `pipeline_deconvolution_col2im` [src/layer/vulkan/deconvolution_vulkan.cpp:19-22]().
  - Supports cooperative matrix via `deconvolution_gemm_cm` shader [src/layer/vulkan/deconvolution_vulkan.cpp:118-126]().

- **Direct path**: Weights are transposed (kernel order reversed) and packed. A single `pipeline_deconvolution` handles the full computation [src/layer/vulkan/deconvolution_vulkan.cpp:19-19]().

Sources: [src/layer/vulkan/deconvolution_vulkan.cpp:48-501](), [src/layer/vulkan/deconvolution_vulkan.h:1-34]()

---

## InnerProduct_vulkan

**File:** `src/layer/vulkan/innerproduct_vulkan.cpp`

`InnerProduct_vulkan` creates a `Flatten_vulkan` sub-layer to convert multi-dimensional input into a 1D vector before the weight multiply [src/layer/vulkan/innerproduct_vulkan.cpp:133-146]().

### Dispatch Strategy

The class chooses among three approaches:

**1. GEMM path (2D input — batch matrix multiply)**
Triggered when `shape.dims == 2 && shape.w == num_input`. Uses `pipeline_innerproduct_gemm` with shader variants like `innerproduct_gemm_wp4` [src/layer/vulkan/innerproduct_vulkan.cpp:65-111]().

**2. Two-pass sum8 path (large flat input)**
Triggered when `num_input / in_elempack >= 32`. Splits work across:
- `pipeline_innerproduct_sum8` — partial dot products grouped into blocks of 8 [src/layer/vulkan/innerproduct_vulkan.cpp:153-168]().
- `pipeline_innerproduct_reduce_sum8` — reduces partial sums and applies bias/activation [src/layer/vulkan/innerproduct_vulkan.cpp:171-186]().

**3. Direct path (small flat input)**
A single `pipeline_innerproduct` computes the full dot product in one dispatch [src/layer/vulkan/innerproduct_vulkan.cpp:18-18]().

Sources: [src/layer/vulkan/innerproduct_vulkan.cpp:26-392]()

---

## SDPA_vulkan (Flash Attention)

**File:** `src/layer/vulkan/sdpa_vulkan.cpp`

`SDPA_vulkan` implements Scaled Dot Product Attention. It supports a specialized **Flash Attention** path when using FP16/BF16 storage [src/layer/vulkan/sdpa_vulkan.cpp:70-70]().

### Flash Attention Implementation
- **Cooperative Matrix Support**: If the device supports it (via `support_cooperative_matrix` or `support_bf16_cooperative_matrix`), `SDPA_vulkan` uses the `sdpa_fa_cm` shader [src/layer/vulkan/sdpa_vulkan.cpp:61-87](), [src/layer/vulkan/sdpa_vulkan.cpp:124-124]().
- **Tree Reduction**: For global attention, it utilizes multiple pipeline stages (up to 8) to manage output chunks via `pipeline_sdpa_fa[i]` [src/layer/vulkan/sdpa_vulkan.cpp:113-125]().
- **Specialization**: Parameters like `attn_mask`, `FA_coopmat_M/N/K`, and `UNROLL` factors are passed as specialization constants [src/layer/vulkan/sdpa_vulkan.cpp:103-112]().
- **Cross Attention**: Standard attention without flash optimizations uses `pipeline_sdpa_qk_cross` and `pipeline_sdpa_qkv_cross` [src/layer/vulkan/sdpa_vulkan.cpp:20-21]().

Sources: [src/layer/vulkan/sdpa_vulkan.cpp:59-161](), [src/layer/vulkan/sdpa_vulkan.h:1-60]()

---

## Vulkan Layer Class Hierarchy

The diagram below maps layer names to their class names and the pipeline member names that identify which shaders are loaded.

**Key Vulkan Layer Classes and Their Pipeline Members**

```mermaid
classDiagram
    class "Convolution_vulkan" {
        +pipeline_convolution
        +pipeline_convolution_1x1s1d1
        +pipeline_convolution_gemm
        +pipeline_convolution_3x3s1d1_winograd23_transform_input
        +pipeline_convolution_3x3s1d1_winograd23_gemm
        +pipeline_convolution_3x3s1d1_winograd23_transform_output
        +pipeline_convolution_3x3s1d1_winograd43_transform_input
        +pipeline_convolution_3x3s1d1_winograd43_gemm
        +pipeline_convolution_3x3s1d1_winograd43_transform_output
        +padding: Layer ptr
        +reshape_1x1xw: Layer ptr
        +reshape_w: Layer ptr
        +use_cooperative_matrix: bool
    }
    class "ConvolutionDepthWise_vulkan" {
        +pipeline_convolutiondepthwise
        +pipeline_convolutiondepthwise_pack4
        +pipeline_convolutiondepthwise_group
        +pipeline_convolutiondepthwise_group_pack4
        +pipeline_convolutiondepthwise_group_pack1to4
        +pipeline_convolutiondepthwise_group_pack4to1
        +padding: Layer ptr
    }
    class "InnerProduct_vulkan" {
        +pipeline_innerproduct
        +pipeline_innerproduct_sum8
        +pipeline_innerproduct_reduce_sum8
        +pipeline_innerproduct_gemm
        +flatten: Layer ptr
    }
    class "SDPA_vulkan" {
        +pipeline_sdpa_qk_cross
        +pipeline_sdpa_qkv_cross
        +pipeline_sdpa_fa[8]
        +use_flash_attention: bool
        +use_cooperative_matrix: bool
    }
    class "Deconvolution_vulkan" {
        +pipeline_deconvolution
        +pipeline_deconvolution_gemm
        +pipeline_deconvolution_col2im
        +crop: Layer ptr
        +output_crop: Layer ptr
        +use_cooperative_matrix: bool
    }
```

Sources: [src/layer/vulkan/convolution_vulkan.h:11-67](), [src/layer/vulkan/convolutiondepthwise_vulkan.cpp:11-25](), [src/layer/vulkan/innerproduct_vulkan.cpp:11-24](), [src/layer/vulkan/sdpa_vulkan.h:11-58](), [src/layer/vulkan/deconvolution_vulkan.h:11-54]()

---

## GLSL Extension System

ncnn uses a custom GLSL extension to handle the variety of Vulkan storage and arithmetic types (FP16, BF16, FP32) without code duplication [docs/developer-guide/glsl-extension.md:1-42]().

| ncnn Type | Description |
|---|---|
| `sfp` / `sfpvec4` | Storage Floating Point (maps to `float`, `float16_t`, or `uint` for packed) [docs/developer-guide/glsl-extension.md:133-138]() |
| `afp` / `afpvec4` | Arithmetic Floating Point (maps to `float` or `float16_t`) [docs/developer-guide/glsl-extension.md:150-155]() |
| `buffer_ld4` | Load 4 elements from buffer, handling unpacking if necessary [docs/developer-guide/glsl-extension.md:174-177]() |
| `buffer_st4` | Store 4 elements to buffer, handling packing if necessary [docs/developer-guide/glsl-extension.md:182-185]() |

This system allows a single shader source to be compiled into multiple SPIR-V variants based on the `Option` flags (e.g., `use_fp16_storage`, `use_fp16_arithmetic`) [docs/developer-guide/glsl-extension.md:94-106]().

Sources: [docs/developer-guide/glsl-extension.md:1-206]()

---

# Page: CPU Layer Implementations

# CPU Layer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/layer/arm/convolution_arm.cpp](src/layer/arm/convolution_arm.cpp)
- [src/layer/arm/convolution_arm.h](src/layer/arm/convolution_arm.h)
- [src/layer/arm/convolutiondepthwise_arm.cpp](src/layer/arm/convolutiondepthwise_arm.cpp)
- [src/layer/arm/convolutiondepthwise_arm.h](src/layer/arm/convolutiondepthwise_arm.h)
- [src/layer/arm/deconvolution_arm.cpp](src/layer/arm/deconvolution_arm.cpp)
- [src/layer/arm/deconvolutiondepthwise_arm.cpp](src/layer/arm/deconvolutiondepthwise_arm.cpp)
- [src/layer/arm/innerproduct_arm.cpp](src/layer/arm/innerproduct_arm.cpp)
- [src/layer/arm/innerproduct_arm.h](src/layer/arm/innerproduct_arm.h)
- [src/layer/convolution.cpp](src/layer/convolution.cpp)
- [src/layer/convolution.h](src/layer/convolution.h)
- [src/layer/convolutiondepthwise.cpp](src/layer/convolutiondepthwise.cpp)
- [src/layer/convolutiondepthwise.h](src/layer/convolutiondepthwise.h)
- [src/layer/deconvolution.cpp](src/layer/deconvolution.cpp)
- [src/layer/deconvolution.h](src/layer/deconvolution.h)
- [src/layer/deconvolutiondepthwise.cpp](src/layer/deconvolutiondepthwise.cpp)
- [src/layer/deconvolutiondepthwise.h](src/layer/deconvolutiondepthwise.h)
- [src/layer/innerproduct.cpp](src/layer/innerproduct.cpp)
- [src/layer/innerproduct.h](src/layer/innerproduct.h)
- [src/layer/x86/convolution_x86.cpp](src/layer/x86/convolution_x86.cpp)
- [src/layer/x86/convolutiondepthwise_x86.cpp](src/layer/x86/convolutiondepthwise_x86.cpp)

</details>



This document describes the CPU-based neural network layer implementations in ncnn, including standard convolution, depthwise convolution, fully-connected (InnerProduct), and various other computational layers. These implementations form the primary execution path for neural network inference on CPU devices, utilizing architecture-specific SIMD optimizations for ARM NEON, x86 AVX/SSE, RISC-V RVV, and generic fallbacks.

For information about GPU layer implementations using Vulkan compute shaders, see [Vulkan Layer Implementations](#3.4). For details on runtime CPU feature detection and dispatch mechanisms, see [Runtime CPU Detection and Dispatch](#5.1). For architecture-specific SIMD optimization strategies, see sections [ARM NEON Optimizations](#5.2), [x86 SIMD Optimizations](#5.3), and [RISC-V and Other Architecture Backends](#5.5).

## Layer Implementation Architecture

CPU layers in ncnn follow a hierarchical design with platform-agnostic base classes and architecture-specific derived implementations. At build time, the system generates multiple layer registries for different optimization levels, and at runtime, CPU feature detection selects the optimal implementation.

### Layer Class Hierarchy

Title: CPU Layer Inheritance Structure
```mermaid
graph TB
    Layer["Layer<br/>(Abstract Base)<br/>src/layer.h"]
    
    subgraph "Generic Implementations"
        Convolution["Convolution<br/>src/layer/convolution.cpp"]
        ConvDepthWise["ConvolutionDepthWise<br/>src/layer/convolutiondepthwise.cpp"]
        InnerProduct["InnerProduct<br/>src/layer/innerproduct.cpp"]
        Deconvolution["Deconvolution<br/>src/layer/deconvolution.cpp"]
        DeconvDepthWise["DeconvolutionDepthWise<br/>src/layer/deconvolutiondepthwise.cpp"]
    end
    
    subgraph "ARM NEON Optimized"
        ConvARM["Convolution_arm<br/>src/layer/arm/convolution_arm.cpp"]
        ConvDepthWiseARM["ConvolutionDepthWise_arm<br/>src/layer/arm/convolutiondepthwise_arm.cpp"]
        InnerProductARM["InnerProduct_arm<br/>src/layer/arm/innerproduct_arm.cpp"]
        DeconvARM["Deconvolution_arm<br/>src/layer/arm/deconvolution_arm.cpp"]
        DeconvDepthWiseARM["DeconvolutionDepthWise_arm<br/>src/layer/arm/deconvolutiondepthwise_arm.cpp"]
    end
    
    subgraph "x86 SSE/AVX Optimized"
        ConvX86["Convolution_x86<br/>src/layer/x86/convolution_x86.cpp"]
        ConvDepthWiseX86["ConvolutionDepthWise_x86<br/>src/layer/x86/convolutiondepthwise_x86.cpp"]
        InnerProductX86["InnerProduct_x86<br/>src/layer/x86/innerproduct_x86.cpp"]
    end
    
    Layer --> Convolution
    Layer --> ConvDepthWise
    Layer --> InnerProduct
    Layer --> Deconvolution
    Layer --> DeconvDepthWise
    
    Convolution --> ConvARM
    Convolution --> ConvX86
    
    ConvDepthWise --> ConvDepthWiseARM
    ConvDepthWise --> ConvDepthWiseX86
    
    InnerProduct --> InnerProductARM
    InnerProduct --> InnerProductX86

    Deconvolution --> DeconvARM
    DeconvolutionDepthWise --> DeconvDepthWiseARM
```
Sources: [src/layer/arm/convolution_arm.h:11-12](), [src/layer/arm/convolutiondepthwise_arm.h:11-12](), [src/layer/arm/innerproduct_arm.h:11-12](), [src/layer/arm/deconvolution_arm.h:11-12](), [src/layer/arm/deconvolutiondepthwise_arm.h:11-12]()

### Layer Creation and Runtime Dispatch

The layer factory system selects the optimal implementation based on hardware capabilities detected at runtime. For example, `Convolution_arm` checks for ARMv8.2 FP16 support using `cpu_support_arm_asimdhp()`, while x86 implementations check for AVX-512 or AVX support.

Title: CPU Runtime Dispatch and Feature Detection
```mermaid
graph LR
    Net["Net::load_param"] --> CreateLayer["create_layer_cpu()"]
    
    subgraph "Dispatch Logic"
        FeatureDetect["cpu_support_xxx()"]
        Registry["Layer Registry"]
    end
    
    subgraph "Specialized Implementations"
        ARM_v82["ARMv8.2 FP16<br/>(ASIMDHP)"]
        x86_AVX512["x86 AVX-512<br/>(AVX512F/VNNI)"]
        Generic["Generic C++<br/>(Fallback)"]
    end
    
    CreateLayer --> FeatureDetect
    FeatureDetect --> Registry
    Registry --> ARM_v82
    Registry --> x86_AVX512
    Registry --> Generic
```
Sources: [src/layer/arm/convolution_arm.cpp:66-71](), [src/layer/x86/convolution_x86.cpp:66-68](), [src/layer/arm/convolutiondepthwise_arm.cpp:43-48](), [src/layer/arm/innerproduct_arm.cpp:21-26]()

### Common Layer Base Features

All layer implementations inherit common functionality from the `Layer` base class, supporting various memory layouts and precision modes:

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| `support_packing` | Enables SIMD element packing (pack4/pack8/pack16) | [src/layer/arm/convolution_arm.cpp:67]() |
| `support_fp16_storage` | Half-precision weight storage support | [src/layer/arm/convolution_arm.cpp:69]() |
| `support_bf16_storage` | BFloat16 weight storage support | [src/layer/arm/convolution_arm.cpp:74]() |
| `support_int8_storage` | INT8 quantized weights support | [src/layer/convolution.cpp:48-49]() |
| `activation` | Fused activation (ReLU, LeakyReLU, etc.) | [src/layer/arm/convolution_arm.cpp:77]() |
| `dynamic_weight` | Weights provided as input blobs at runtime | [src/layer/convolution.cpp:38-43]() |

Sources: [src/layer/arm/convolution_arm.cpp:64-80](), [src/layer/convolution.cpp:12-56](), [src/layer/convolutiondepthwise.cpp:12-44]()

## Convolution and Deconvolution Layers

Convolution layers implement 2D spatial convolution operations. ncnn provides multiple algorithm implementations optimized for different scenarios, including direct convolution, Winograd F(2,3)/F(4,3)/F(6,3), and im2col+GEMM. Deconvolution (transposed convolution) implementations involve weight flipping and stride-based upsampling.

For details, see [Convolution and Deconvolution Layers](#4.1).

### Algorithm Selection Logic
The `create_pipeline()` method selects the optimal algorithm based on kernel size, stride, and cache size. It often prefers Winograd for 3x3 stride-1 kernels and im2col+GEMM for larger kernels or specific channel counts to maximize cache efficiency.

Sources: [src/layer/arm/convolution_arm.cpp:118-225](), [src/layer/x86/convolution_x86.cpp:115-183](), [src/layer/arm/deconvolution_arm.cpp:39-128]()

## Depthwise Convolution Layers

Depthwise convolution applies a separate kernel to each input channel, significantly reducing computation. The implementation exploits channel-wise independence, using specialized assembly kernels for common sizes like 3x3 and 5x5.

For details, see [Depthwise Convolution Layers](#4.2).

### Group Convolution Support
Depthwise convolution is a special case of group convolution where `group == channels`. ncnn handles generic group convolutions by creating multiple internal convolution operations via `create_group_ops()`.

Sources: [src/layer/arm/convolutiondepthwise_arm.cpp:169-232](), [src/layer/x86/convolutiondepthwise_x86.cpp:139-234](), [src/layer/arm/deconvolutiondepthwise_arm.cpp:120-181]()

## InnerProduct and GEMM

InnerProduct layers implement fully-connected operations. These are optimized using high-performance GEMM (General Matrix Multiplication) kernels that support different element packing strategies (e.g., `out_elempack == 4`) to maximize SIMD throughput.

For details, see [InnerProduct and GEMM](#4.3).

### Matrix Multiplication Kernels
ncnn implements highly optimized GEMM kernels for various architectures. For ARM, it leverages NEON and AArch64-specific instructions like `vfmaq_laneq_f32` to perform 4x4 block accumulations.

Sources: [src/layer/arm/innerproduct_arm.cpp:186-243](), [src/layer/innerproduct.cpp:101-133]()

## Pooling, Normalization, and Activation Layers

These layers perform element-wise or spatial reduction operations. Activation functions are often fused into the preceding convolution or innerproduct kernels using `fused_activation.h` to eliminate redundant memory roundtrips.

For details, see [Pooling, Normalization, and Activation Layers](#4.4).

Sources: [src/layer/convolution.cpp:8-9](), [src/layer/innerproduct.cpp:8-9](), [src/layer/convolutiondepthwise.cpp:8-9]()

## Reshape, Crop, and Interpolation Layers

These layers manipulate tensor shapes and spatial dimensions. Reshape operations are often zero-copy if the memory layout is contiguous. Weight transformation for deconvolution is handled during `create_pipeline` to prepare the `weight_data_tm` buffer with transposed kernels.

For details, see [Reshape, Crop, and Interpolation Layers](#4.5).

Sources: [src/layer/arm/deconvolution_arm.cpp:131-175](), [src/layer/arm/deconvolutiondepthwise_arm.cpp:60-75]()

## Image and Pixel Processing

ncnn provides specialized utilities for pixel-oriented operations like format conversion and resizing. The framework includes a dedicated `Mat` API for handling image data and converting between different color spaces (RGB, BGR, Gray, YUV420SP).

For details, see [Image and Pixel Processing](#4.6).

Sources: [src/layer/arm/convolution_arm.cpp:82-116](), [src/layer/x86/convolution_x86.cpp:79-113]()

## Precision Mode Support

CPU layers support multiple precision modes to balance performance and accuracy:

*   **FP32**: Standard single-precision floating point.
*   **FP16**: Half-precision floating point, supported on ARMv8.2+ (ASIMDHP) and newer x86 CPUs.
*   **BF16**: Brain Floating Point, supported via `NCNN_BF16` build option.
*   **INT8**: Quantized integer inference with per-channel scales and runtime quantization of weights.

### Precision Mode Dispatch

Title: Precision Mode Selection Flow
```mermaid
graph TB
    Forward["forward()"]
    
    subgraph "Precision Dispatch"
        IsInt8{"opt.use_int8_inference?"}
        IsFP16{"opt.use_fp16_storage?"}
        IsBF16{"opt.use_bf16_storage?"}
    end
    
    Forward --> IsInt8
    IsInt8 -->|Yes| forward_int8["forward_int8_arm() / forward_int8_x86()"]
    IsInt8 -->|No| IsFP16
    IsFP16 -->|Yes| forward_fp16["forward_fp16s()"]
    IsFP16 -->|No| IsBF16
    IsBF16 -->|Yes| forward_bf16["forward_bf16s()"]
    IsBF16 -->|No| forward_fp32["Standard FP32 Forward"]
```
Sources: [src/layer/arm/convolution_arm.cpp:126-145](), [src/layer/arm/innerproduct_arm.cpp:134-163](), [src/layer/innerproduct.cpp:86-91](), [src/layer/convolution.cpp:188-193]()

---

# Page: Convolution and Deconvolution Layers

# Convolution and Deconvolution Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/layer/arm/convolution1d_arm.cpp](src/layer/arm/convolution1d_arm.cpp)
- [src/layer/arm/convolution1d_arm.h](src/layer/arm/convolution1d_arm.h)
- [src/layer/arm/convolution1d_arm_asimdhp.cpp](src/layer/arm/convolution1d_arm_asimdhp.cpp)
- [src/layer/arm/convolution1d_packed.h](src/layer/arm/convolution1d_packed.h)
- [src/layer/arm/convolution1d_packed_bf16s.h](src/layer/arm/convolution1d_packed_bf16s.h)
- [src/layer/arm/convolution1d_packed_fp16s.h](src/layer/arm/convolution1d_packed_fp16s.h)
- [src/layer/arm/convolution_1x1.h](src/layer/arm/convolution_1x1.h)
- [src/layer/arm/convolution_2x2.h](src/layer/arm/convolution_2x2.h)
- [src/layer/arm/convolution_3x3.h](src/layer/arm/convolution_3x3.h)
- [src/layer/arm/convolution_3x3_int8.h](src/layer/arm/convolution_3x3_int8.h)
- [src/layer/arm/convolution_3x3_pack1to4.h](src/layer/arm/convolution_3x3_pack1to4.h)
- [src/layer/arm/convolution_3x3_pack1to4_bf16s.h](src/layer/arm/convolution_3x3_pack1to4_bf16s.h)
- [src/layer/arm/convolution_3x3_pack4.h](src/layer/arm/convolution_3x3_pack4.h)
- [src/layer/arm/convolution_3x3_pack4_bf16s.h](src/layer/arm/convolution_3x3_pack4_bf16s.h)
- [src/layer/arm/convolution_3x3_pack4_fp16s.h](src/layer/arm/convolution_3x3_pack4_fp16s.h)
- [src/layer/arm/convolution_3x3_pack4to1.h](src/layer/arm/convolution_3x3_pack4to1.h)
- [src/layer/arm/convolution_3x3_pack8_fp16s.h](src/layer/arm/convolution_3x3_pack8_fp16s.h)
- [src/layer/arm/convolution_4x4.h](src/layer/arm/convolution_4x4.h)
- [src/layer/arm/convolution_5x5.h](src/layer/arm/convolution_5x5.h)
- [src/layer/arm/convolution_7x7.h](src/layer/arm/convolution_7x7.h)
- [src/layer/arm/convolution_arm.cpp](src/layer/arm/convolution_arm.cpp)
- [src/layer/arm/convolution_arm.h](src/layer/arm/convolution_arm.h)
- [src/layer/arm/convolution_packed.h](src/layer/arm/convolution_packed.h)
- [src/layer/arm/convolution_packed_bf16s.h](src/layer/arm/convolution_packed_bf16s.h)
- [src/layer/arm/convolution_packed_fp16s.h](src/layer/arm/convolution_packed_fp16s.h)
- [src/layer/arm/convolutiondepthwise_3x3.h](src/layer/arm/convolutiondepthwise_3x3.h)
- [src/layer/arm/convolutiondepthwise_5x5.h](src/layer/arm/convolutiondepthwise_5x5.h)
- [src/layer/arm/convolutiondepthwise_arm.cpp](src/layer/arm/convolutiondepthwise_arm.cpp)
- [src/layer/arm/convolutiondepthwise_arm.h](src/layer/arm/convolutiondepthwise_arm.h)
- [src/layer/arm/deconvolution_3x3.h](src/layer/arm/deconvolution_3x3.h)
- [src/layer/arm/deconvolution_4x4.h](src/layer/arm/deconvolution_4x4.h)
- [src/layer/arm/deconvolution_arm.cpp](src/layer/arm/deconvolution_arm.cpp)
- [src/layer/arm/deconvolution_arm.h](src/layer/arm/deconvolution_arm.h)
- [src/layer/arm/deconvolutiondepthwise_arm.cpp](src/layer/arm/deconvolutiondepthwise_arm.cpp)
- [src/layer/arm/deconvolutiondepthwise_arm.h](src/layer/arm/deconvolutiondepthwise_arm.h)
- [src/layer/arm/innerproduct_arm.cpp](src/layer/arm/innerproduct_arm.cpp)
- [src/layer/arm/innerproduct_arm.h](src/layer/arm/innerproduct_arm.h)
- [src/layer/arm/pooling_2x2.h](src/layer/arm/pooling_2x2.h)
- [src/layer/arm/pooling_3x3.h](src/layer/arm/pooling_3x3.h)
- [src/layer/convolution.cpp](src/layer/convolution.cpp)
- [src/layer/convolution.h](src/layer/convolution.h)
- [src/layer/convolutiondepthwise.cpp](src/layer/convolutiondepthwise.cpp)
- [src/layer/convolutiondepthwise.h](src/layer/convolutiondepthwise.h)
- [src/layer/deconvolution.cpp](src/layer/deconvolution.cpp)
- [src/layer/deconvolution.h](src/layer/deconvolution.h)
- [src/layer/deconvolutiondepthwise.cpp](src/layer/deconvolutiondepthwise.cpp)
- [src/layer/deconvolutiondepthwise.h](src/layer/deconvolutiondepthwise.h)
- [src/layer/innerproduct.cpp](src/layer/innerproduct.cpp)
- [src/layer/innerproduct.h](src/layer/innerproduct.h)
- [src/layer/mips/convolution1d_mips.cpp](src/layer/mips/convolution1d_mips.cpp)
- [src/layer/mips/convolution1d_mips.h](src/layer/mips/convolution1d_mips.h)
- [src/layer/mips/padding_mips.cpp](src/layer/mips/padding_mips.cpp)
- [src/layer/riscv/convolution1d_riscv.cpp](src/layer/riscv/convolution1d_riscv.cpp)
- [src/layer/riscv/convolution1d_riscv.h](src/layer/riscv/convolution1d_riscv.h)
- [src/layer/x86/convolution1d_packed.h](src/layer/x86/convolution1d_packed.h)
- [src/layer/x86/convolution1d_packed_bf16s.h](src/layer/x86/convolution1d_packed_bf16s.h)
- [src/layer/x86/convolution1d_x86.cpp](src/layer/x86/convolution1d_x86.cpp)
- [src/layer/x86/convolution1d_x86.h](src/layer/x86/convolution1d_x86.h)
- [src/layer/x86/convolution1d_x86_avx512bf16.cpp](src/layer/x86/convolution1d_x86_avx512bf16.cpp)
- [src/layer/x86/convolution_3x3.h](src/layer/x86/convolution_3x3.h)
- [src/layer/x86/convolution_3x3_winograd_bf16s.h](src/layer/x86/convolution_3x3_winograd_bf16s.h)
- [src/layer/x86/convolution_im2col_gemm_bf16s.h](src/layer/x86/convolution_im2col_gemm_bf16s.h)
- [src/layer/x86/convolution_im2col_gemm_int8.h](src/layer/x86/convolution_im2col_gemm_int8.h)
- [src/layer/x86/convolution_packed.h](src/layer/x86/convolution_packed.h)
- [src/layer/x86/convolution_packed_bf16s.h](src/layer/x86/convolution_packed_bf16s.h)
- [src/layer/x86/convolution_x86.cpp](src/layer/x86/convolution_x86.cpp)
- [src/layer/x86/convolution_x86.h](src/layer/x86/convolution_x86.h)
- [src/layer/x86/convolution_x86_avx2.cpp](src/layer/x86/convolution_x86_avx2.cpp)
- [src/layer/x86/convolution_x86_avx512bf16.cpp](src/layer/x86/convolution_x86_avx512bf16.cpp)
- [src/layer/x86/convolution_x86_avx512vnni.cpp](src/layer/x86/convolution_x86_avx512vnni.cpp)
- [src/layer/x86/convolution_x86_avxvnni.cpp](src/layer/x86/convolution_x86_avxvnni.cpp)
- [src/layer/x86/convolution_x86_xop.cpp](src/layer/x86/convolution_x86_xop.cpp)
- [src/layer/x86/convolutiondepthwise_x86.cpp](src/layer/x86/convolutiondepthwise_x86.cpp)
- [tests/test_convolution1d.cpp](tests/test_convolution1d.cpp)
- [tests/test_convolution_1.cpp](tests/test_convolution_1.cpp)
- [tests/test_convolution_2.cpp](tests/test_convolution_2.cpp)
- [tests/test_convolution_3.cpp](tests/test_convolution_3.cpp)
- [tests/test_convolution_4.cpp](tests/test_convolution_4.cpp)
- [tests/test_deformableconv2d.cpp](tests/test_deformableconv2d.cpp)
- [tests/test_deformableconv2d_1.cpp](tests/test_deformableconv2d_1.cpp)
- [tests/test_deformableconv2d_2.cpp](tests/test_deformableconv2d_2.cpp)
- [tests/test_deformableconv2d_3.cpp](tests/test_deformableconv2d_3.cpp)

</details>



This page documents the convolution and deconvolution (transposed convolution) layer implementations in ncnn, including standard convolution, depthwise convolution, and their transposed variants. These layers implement the core convolution operations with multiple algorithm backends optimized for different architectures.

For depthwise and grouped convolution specifics, see [4.2](). For fully-connected layers implemented via 1x1 convolution, see [4.3](). For platform-specific SIMD optimizations, see [5.1](), [5.2](), and [5.3]().

## Layer Class Hierarchy

The convolution family consists of four base layer types, each with architecture-specific subclasses. The CPU dispatch system selects the appropriate subclass (e.g., `Convolution_arm` or `Convolution_x86`) based on the runtime environment.

### Layer Inheritance Structure
```mermaid
graph TB
    Layer["Layer<br/>(Abstract Base)"]
    
    Conv["Convolution<br/>src/layer/convolution.h"]
    ConvDW["ConvolutionDepthWise<br/>src/layer/convolutiondepthwise.h"]
    Deconv["Deconvolution<br/>src/layer/deconvolution.h"]
    DeconvDW["DeconvolutionDepthWise<br/>src/layer/deconvolutiondepthwise.h"]
    
    ConvARM["Convolution_arm<br/>src/layer/arm/convolution_arm.h"]
    ConvX86["Convolution_x86<br/>src/layer/x86/convolution_x86.h"]
    ConvDWARM["ConvolutionDepthWise_arm<br/>src/layer/arm/convolutiondepthwise_arm.h"]
    ConvDWX86["ConvolutionDepthWise_x86<br/>src/layer/x86/convolutiondepthwise_x86.h"]
    
    DeconvARM["Deconvolution_arm<br/>src/layer/arm/deconvolution_arm.h"]
    DeconvX86["Deconvolution_x86<br/>src/layer/x86/convolution_x86.h"]
    DeconvDWARM["DeconvolutionDepthWise_arm<br/>src/layer/arm/deconvolutiondepthwise_arm.h"]
    
    Layer --> Conv
    Layer --> ConvDW
    Layer --> Deconv
    Layer --> DeconvDW
    
    Conv --> ConvARM
    Conv --> ConvX86
    ConvDW --> ConvDWARM
    ConvDW --> ConvDWX86
    
    Deconv --> DeconvARM
    Deconv --> DeconvX86
    DeconvDW --> DeconvDWARM
```
Sources: [src/layer/convolution.h:12-40](), [src/layer/convolutiondepthwise.h:12-40](), [src/layer/arm/convolution_arm.h:11-61](), [src/layer/arm/convolutiondepthwise_arm.h:41-55](), [src/layer/x86/convolution_x86.h:64-77](), [src/layer/arm/deconvolution_arm.h:1-20](), [src/layer/arm/deconvolutiondepthwise_arm.h:19-31]()

## Layer Parameters

All convolution variants share a common parameter structure defined through the `ParamDict` interface in the `load_param` method. These parameters control the spatial properties and optimization flags of the operation.

| Parameter | Index | Description |
|-----------|-------|-------------|
| `num_output` | 0 | Number of output channels |
| `kernel_w` | 1 | Kernel width |
| `kernel_h` | 11 | Kernel height (defaults to width) |
| `dilation_w` | 2 | Dilation width factor |
| `dilation_h` | 12 | Dilation height factor |
| `stride_w` | 3 | Stride width |
| `stride_h` | 13 | Stride height |
| `pad_left` | 4 | Left padding |
| `pad_right` | 15 | Right padding |
| `pad_top` | 14 | Top padding |
| `pad_bottom` | 16 | Bottom padding |
| `bias_term` | 5 | Whether bias is applied (0 or 1) |
| `weight_data_size` | 6 | Total weight elements |
| `group` | 7 | Number of groups (depthwise variants only) |
| `int8_scale_term` | 8 | INT8 quantization mode |
| `activation_type` | 9 | Fused activation type |
| `activation_params` | 10 | Parameters for fused activation (e.g., alpha, beta) |
| `dynamic_weight` | 19 | Whether weights are provided as input blob |

Sources: [src/layer/convolution.cpp:18-56](), [src/layer/convolutiondepthwise.cpp:18-63](), [src/layer/innerproduct.cpp:18-38]()

## Pipeline Creation and Algorithm Selection

The `create_pipeline()` method transforms weights during model loading based on runtime configuration and hardware capabilities. This process selects the optimal algorithm (Winograd, SGEMM, or Direct) and prepares weight data accordingly.

### Algorithm Selection Decision Flow
```mermaid
graph TB
    Start["Convolution_arm::create_pipeline(opt)"]
    
    DynamicCheck{"dynamic_weight?"}
    INT8Check{"opt.use_int8_inference<br/>&&<br/>weight_data.elemsize==1u?"}
    FP16Check{"opt.use_fp16_storage<br/>&&<br/>support_fp16_storage?"}
    BF16Check{"opt.use_bf16_storage?"}
    
    WinogradCheck{"kernel==3x3<br/>&&<br/>stride==1<br/>&&<br/>dilation==1<br/>&&<br/>opt.use_winograd_convolution?"}
    
    SGEMMCheck{"prefer_sgemm?"}
    
    DirectConv["Direct Convolution<br/>weight_data_tm"]
    
    WinogradTransform["Winograd Transform<br/>conv3x3s1_winogradXX_transform_kernel"]
    
    GEMMTransform["im2col+GEMM Transform<br/>convolution_im2col_gemm_transform_kernel"]
    
    PackedTransform["Packed Transform<br/>convolution_transform_kernel_packed_neon"]
    
    Return["return 0"]
    
    Start --> DynamicCheck
    DynamicCheck -->|Yes| Return
    DynamicCheck -->|No| INT8Check
    
    INT8Check -->|Yes| CreatePipelineINT8["create_pipeline_int8_arm"]
    INT8Check -->|No| FP16Check
    
    FP16Check -->|Yes| CreatePipelineFP16["create_pipeline_fp16s"]
    FP16Check -->|No| BF16Check
    
    BF16Check -->|Yes| CreatePipelineBF16["create_pipeline_bf16s"]
    BF16Check -->|No| WinogradCheck
    
    WinogradCheck -->|Yes| WinogradTransform
    WinogradCheck -->|No| SGEMMCheck
    
    SGEMMCheck -->|Yes| GEMMTransform
    SGEMMCheck -->|No| PackedTransform
    
    WinogradTransform --> Return
    GEMMTransform --> Return
    PackedTransform --> Return
```
Sources: [src/layer/arm/convolution_arm.cpp:118-304](), [src/layer/x86/convolution_x86.cpp:269-483]()

### Algorithm Preference Heuristics

The `prefer_sgemm` flag is determined by comparing expected computation against L2 cache size to minimize cache misses during matrix multiplication:

```cpp
int l2_cache_size_fp32 = get_cpu_level2_cache_size() / sizeof(float);
bool prefer_sgemm = num_input * num_output * kernel_w * kernel_h * dilation_w * dilation_h * stride_w * stride_h * 2 > l2_cache_size_fp32 || (num_input > 16 || num_output > 16);
```
Sources: [src/layer/arm/convolution_arm.cpp:223-224](), [src/layer/x86/convolution_x86.cpp:401-402]()

Winograd is preferred when both input and output channels are sufficient (≥8) and the kernel is 3x3 with stride=1 and dilation=1. Selection between F(2,3), F(4,3), and F(6,3) depends on channel counts and `Option` flags. ARM implementation checks `opt.use_winograd63_convolution` for specific channel thresholds (≤128).

Sources: [src/layer/arm/convolution_arm.cpp:205-221](), [src/layer/x86/convolution_x86.cpp:115-260]()

## Weight Transformation Formats

Different algorithms require different weight layouts for optimal memory access patterns.

### Packed Weight Transform
The `convolution_transform_kernel_packed_neon()` and `convolution_transform_kernel_packed_sse()` functions reorganize weights from `[kw, kh, inch, outch]` to a SIMD-friendly layout.

- **Source Layout:** kw-kh-inch-outch
- **Destination Layout:** pb-pa-kw-kh-inch/pa-outch/pb (where pa/pb are packing factors like 4, 8, or 16)

Sources: [src/layer/arm/convolution_arm.cpp:82-116](), [src/layer/x86/convolution_x86.cpp:79-113]()

### Winograd Weight Transforms
Winograd algorithms transform 3x3 kernels into larger tiles for efficient computation. ncnn supports multiple variants:

| Variant | Transform Size | Implementation Function |
|---------|----------------|-------------------------|
| F(2,3) | 4×4 | `conv3x3s1_winograd23_transform_kernel` |
| F(4,3) | 6×6 | `conv3x3s1_winograd43_transform_kernel` |
| F(6,3) | 8×8 | `conv3x3s1_winograd63_transform_kernel` |

Sources: [src/layer/arm/convolution_arm.cpp:210-215](), [src/layer/x86/convolution_x86.cpp:30-32]()

## Forward Execution Path

The `forward()` method dispatches to different implementations based on input characteristics and the weight transforms performed in `create_pipeline`.

### Forward Dispatch Logic
```mermaid
graph TB
    ForwardStart["Convolution_arm::forward(bottom_blob, top_blob, opt)"]
    
    INT8Runtime{"opt.use_int8_inference<br/>&&<br/>int8_scale_term?"}
    FP16Runtime{"opt.use_fp16_storage<br/>&&<br/>elembits==16?"}
    BF16Runtime{"opt.use_bf16_storage<br/>&&<br/>elembits==16?"}
    
    FlattenCheck{"bottom_blob.dims==1<br/>&&<br/>kernel==1x1?"}
    
    DilationPath{"convolution_dilation1?"}
    WinogradPath{"weight_winogradXX_data<br/>not empty?"}
    SGEMMPath{"weight_sgemm_data<br/>not empty?"}
    
    DirectPath["Direct Convolution<br/>Specialized kernels"]
    
    ForwardStart --> INT8Runtime
    INT8Runtime -->|Yes| ForwardINT8["forward_int8_arm"]
    INT8Runtime -->|No| FP16Runtime
    
    FP16Runtime -->|Yes| ForwardFP16["forward_fp16s/fp16sa"]
    FP16Runtime -->|No| BF16Runtime
    
    BF16Runtime -->|Yes| ForwardBF16["forward_bf16s"]
    BF16Runtime -->|No| FlattenCheck
    
    FlattenCheck -->|Yes| InnerProduct["Call InnerProduct layer"]
    FlattenCheck -->|No| DilationPath
    
    DilationPath -->|Yes| DilationForward["forwardDilation_arm"]
    DilationPath -->|No| WinogradPath
    
    WinogradPath -->|Yes| WinogradForward["conv3x3s1_winogradXX"]
    WinogradPath -->|No| SGEMMPath
    
    SGEMMPath -->|Yes| GEMMForward["convolution_im2col_gemm"]
    SGEMMPath -->|No| DirectPath
```
Sources: [src/layer/arm/convolution_arm.cpp:325-731](), [src/layer/x86/convolution_x86.cpp:504-825]()

## Architecture-Specific Kernel Implementations

### ARM NEON Kernels
The ARM implementation utilizes inline assembly and NEON intrinsics for common kernel sizes and strides.

- **1x1 Convolution:** `conv1x1s1_neon` handles 1x1 kernels by processing multiple output channels (up to 8) in parallel using `fmla` instructions. [src/layer/arm/convolution_1x1.h:4-190]()
- **3x3 Convolution:** `conv3x3s1_neon` provides optimized sliding window computation using assembly blocks for `aarch64` and `armv7`. [src/layer/arm/convolution_3x3.h:4-182]()
- **Packing Support:** NEON kernels frequently use `elempack=4` for FP32 and `elempack=8` for FP16/BF16. [src/layer/arm/convolution_arm.cpp:197-203]()

### x86 SIMD Kernels
The x86 backend uses SSE, AVX, and AVX-512 for optimized processing.

- **3x3 Convolution:** Supports multiple packing layouts including `pack1to4`, `pack1to8`, `pack8`, and `pack16` for AVX-512. [src/layer/x86/convolution_x86.cpp:49-62]()
- **Direct Implementations:** Specialized kernels for 3x3 and 5x5 kernels are included for both standard and depthwise convolution. [src/layer/x86/convolution_x86.cpp:27-28]()

## Deconvolution (Transposed Convolution)

Deconvolution implements the transpose of convolution, effectively performing upsampling.

### Deconvolution Weight Transposition
During `create_pipeline()`, deconvolution kernels are spatially flipped (reversed) to allow using standard convolution-like sliding window patterns on the input. This is explicitly seen in depthwise variants.

```cpp
for (int k = 0; k < maxk; k++)
{
    pt[maxk - 1 - k] = p[k];
}
```
Sources: [src/layer/arm/deconvolutiondepthwise_arm.cpp:61-75]()

### Grouped Deconvolution
If the layer is not depthwise, it falls back to creating individual deconvolution operations for each group using `create_layer_cpu(ncnn::LayerType::Deconvolution)`. 
Sources: [src/layer/arm/deconvolutiondepthwise_arm.cpp:120-181]()

## Depthwise Convolution

Depthwise convolution processes each input channel independently, drastically reducing computation.

### Depthwise vs. Grouped Convolution
ncnn distinguishes between true depthwise (`channels == group`) and general grouped convolution.

```cpp
// depth-wise condition
if (channels == group && group == num_output)
{
    // Specialized DW kernels (e.g., 3x3, 5x5 pack4/pack8)
}
else
{
    // Fallback to grouped convolution via multiple Convolution layers
    create_group_ops(opt);
}
```
Sources: [src/layer/arm/convolutiondepthwise_arm.cpp:82-167](), [src/layer/x86/convolutiondepthwise_x86.cpp:64-137]()

## INT8 Quantization Support

Convolution layers support INT8 inference for reduced memory footprint and improved performance on supported hardware.

### INT8 Weight Quantization
If `int8_scale_term` is enabled, weights are quantized to INT8 during model loading using `quantize_to_int8`. This can happen at runtime if the model weights are provided in FP32.

Sources: [src/layer/convolution.cpp:87-108](), [src/layer/convolutiondepthwise.cpp:117-141]()

### INT8 Forward Path
The INT8 forward path performs the dot product in INT32 accumulation before dequantizing the result back to FP32 for activation and bias addition. Architecture-specific implementations (e.g., `forward_int8_arm`) use SIMD instructions like `vmlal.s16` or `vpadd` for efficient accumulation.

Sources: [src/layer/innerproduct.cpp:167-225](), [src/layer/arm/convolution_arm.cpp:39-45]()

## Activation Fusion

Convolution layers support fusing activation functions (ReLU, LeakyReLU, Sigmoid, etc.) directly into the output stage of the convolution kernel to reduce memory round-trips.

```cpp
activation = create_activation_layer(activation_type, activation_params, opt);
// ... in forward kernel
outptr[j] = activation_ss(sum, activation_type, activation_params);
```
Sources: [src/layer/arm/convolution_arm.cpp:123](), [src/layer/convolution.cpp:176](), [src/layer/innerproduct.cpp:128]()

---

**Summary:** The ncnn convolution and deconvolution layers provide a high-performance implementation backbone. By utilizing a variety of algorithms (Winograd, GEMM, Direct) and architecture-specific SIMD optimizations (NEON, AVX), ncnn ensures efficient execution across mobile and desktop CPUs. The system's ability to fuse activations and handle various precision modes (FP32, FP16, BF16, INT8) further optimizes the inference pipeline.

---

# Page: Depthwise Convolution Layers

# Depthwise Convolution Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/layer/arm/convolution_arm.cpp](src/layer/arm/convolution_arm.cpp)
- [src/layer/arm/convolution_arm.h](src/layer/arm/convolution_arm.h)
- [src/layer/arm/convolutiondepthwise_arm.cpp](src/layer/arm/convolutiondepthwise_arm.cpp)
- [src/layer/arm/convolutiondepthwise_arm.h](src/layer/arm/convolutiondepthwise_arm.h)
- [src/layer/arm/deconvolution_arm.cpp](src/layer/arm/deconvolution_arm.cpp)
- [src/layer/arm/deconvolutiondepthwise_arm.cpp](src/layer/arm/deconvolutiondepthwise_arm.cpp)
- [src/layer/arm/innerproduct_arm.cpp](src/layer/arm/innerproduct_arm.cpp)
- [src/layer/arm/innerproduct_arm.h](src/layer/arm/innerproduct_arm.h)
- [src/layer/convolution.cpp](src/layer/convolution.cpp)
- [src/layer/convolution.h](src/layer/convolution.h)
- [src/layer/convolutiondepthwise.cpp](src/layer/convolutiondepthwise.cpp)
- [src/layer/convolutiondepthwise.h](src/layer/convolutiondepthwise.h)
- [src/layer/deconvolution.cpp](src/layer/deconvolution.cpp)
- [src/layer/deconvolution.h](src/layer/deconvolution.h)
- [src/layer/deconvolutiondepthwise.cpp](src/layer/deconvolutiondepthwise.cpp)
- [src/layer/deconvolutiondepthwise.h](src/layer/deconvolutiondepthwise.h)
- [src/layer/innerproduct.cpp](src/layer/innerproduct.cpp)
- [src/layer/innerproduct.h](src/layer/innerproduct.h)
- [src/layer/mips/convolution_mips.cpp](src/layer/mips/convolution_mips.cpp)
- [src/layer/mips/convolution_mips.h](src/layer/mips/convolution_mips.h)
- [src/layer/mips/convolutiondepthwise_3x3.h](src/layer/mips/convolutiondepthwise_3x3.h)
- [src/layer/mips/convolutiondepthwise_mips.cpp](src/layer/mips/convolutiondepthwise_mips.cpp)
- [src/layer/mips/convolutiondepthwise_mips.h](src/layer/mips/convolutiondepthwise_mips.h)
- [src/layer/mips/deconvolution_mips.cpp](src/layer/mips/deconvolution_mips.cpp)
- [src/layer/mips/deconvolution_mips.h](src/layer/mips/deconvolution_mips.h)
- [src/layer/mips/deconvolutiondepthwise_mips.cpp](src/layer/mips/deconvolutiondepthwise_mips.cpp)
- [src/layer/mips/deconvolutiondepthwise_mips.h](src/layer/mips/deconvolutiondepthwise_mips.h)
- [src/layer/mips/innerproduct_mips.cpp](src/layer/mips/innerproduct_mips.cpp)
- [src/layer/mips/innerproduct_mips.h](src/layer/mips/innerproduct_mips.h)
- [src/layer/riscv/convolution_3x3.h](src/layer/riscv/convolution_3x3.h)
- [src/layer/riscv/convolution_3x3_packn.h](src/layer/riscv/convolution_3x3_packn.h)
- [src/layer/riscv/convolution_3x3_packn_fp16s.h](src/layer/riscv/convolution_3x3_packn_fp16s.h)
- [src/layer/riscv/convolution_riscv.cpp](src/layer/riscv/convolution_riscv.cpp)
- [src/layer/riscv/convolution_riscv.h](src/layer/riscv/convolution_riscv.h)
- [src/layer/riscv/convolution_winograd_transform.h](src/layer/riscv/convolution_winograd_transform.h)
- [src/layer/riscv/convolution_winograd_transform_packn.h](src/layer/riscv/convolution_winograd_transform_packn.h)
- [src/layer/riscv/convolution_winograd_transform_packn_fp16s.h](src/layer/riscv/convolution_winograd_transform_packn_fp16s.h)
- [src/layer/riscv/convolutiondepthwise_riscv.cpp](src/layer/riscv/convolutiondepthwise_riscv.cpp)
- [src/layer/riscv/convolutiondepthwise_riscv.h](src/layer/riscv/convolutiondepthwise_riscv.h)
- [src/layer/riscv/deconvolution_riscv.cpp](src/layer/riscv/deconvolution_riscv.cpp)
- [src/layer/riscv/deconvolution_riscv.h](src/layer/riscv/deconvolution_riscv.h)
- [src/layer/riscv/deconvolutiondepthwise_riscv.cpp](src/layer/riscv/deconvolutiondepthwise_riscv.cpp)
- [src/layer/riscv/deconvolutiondepthwise_riscv.h](src/layer/riscv/deconvolutiondepthwise_riscv.h)
- [src/layer/riscv/padding_packn.h](src/layer/riscv/padding_packn.h)
- [src/layer/riscv/padding_riscv.cpp](src/layer/riscv/padding_riscv.cpp)
- [src/layer/riscv/padding_riscv.h](src/layer/riscv/padding_riscv.h)
- [src/layer/riscv/pooling_riscv.cpp](src/layer/riscv/pooling_riscv.cpp)
- [src/layer/x86/convolution_x86.cpp](src/layer/x86/convolution_x86.cpp)
- [src/layer/x86/convolutiondepthwise_x86.cpp](src/layer/x86/convolutiondepthwise_x86.cpp)

</details>



This document describes ncnn's depthwise convolution layer implementations, which provide specialized computation for depthwise separable convolutions commonly used in efficient neural network architectures like MobileNet, EfficientNet, and other mobile-optimized models. For standard convolution operations, see page 4.1. For fully-connected layers, see page 4.3.

## Overview

Depthwise convolution is a specialized convolution operation where each input channel is convolved independently with its own set of filters, rather than mixing all channels. When `group == num_input == num_output`, the operation becomes a pure depthwise convolution with significantly reduced computational cost (1/C of standard convolution, where C is the number of channels). When these conditions are not met, ncnn falls back to group convolution by creating separate standard `Convolution` layers.

ncnn implements depthwise convolution through a multi-tier architecture:
1. **Generic implementation** (`ConvolutionDepthWise`) - Portable C++ for all platforms.
2. **ARM-optimized** (`ConvolutionDepthWise_arm`) - NEON intrinsics with pack4 support.
3. **x86-optimized** (`ConvolutionDepthWise_x86`) - SSE/AVX/AVX512 with pack4/8/16 support.
4. **RISC-V optimized** (`ConvolutionDepthWise_riscv`) - RVV vector support.

Sources: [src/layer/convolutiondepthwise.cpp:12-16](), [src/layer/arm/convolutiondepthwise_arm.cpp:41-55](), [src/layer/x86/convolutiondepthwise_x86.cpp:38-44](), [src/layer/riscv/convolutiondepthwise_riscv.cpp:21-25]()

## Depthwise vs Standard Convolution

The following diagram illustrates the fundamental difference in data flow between standard convolution and the depthwise variant.

Title: Convolution Data Flow Comparison
```mermaid
graph TB
    subgraph Standard["Standard Convolution (Convolution.cpp)"]
        SC_IN["Input: H×W×C_in"]
        SC_W["Weights: K×K×C_in×C_out"]
        SC_OUT["Output: H'×W'×C_out"]
        SC_IN --> SC_COMPUTE["Mix all C_in channels<br/>for each output channel"]
        SC_W --> SC_COMPUTE
        SC_COMPUTE --> SC_OUT
        SC_COST["Cost: H'×W'×K×K×C_in×C_out"]
    end
    
    subgraph Depthwise["Depthwise Convolution (group=C)"]
        DW_IN["Input: H×W×C"]
        DW_W["Weights: K×K×C<br/>(one filter per channel)"]
        DW_OUT["Output: H'×W'×C"]
        DW_IN --> DW_COMPUTE["Process each channel<br/>independently"]
        DW_W --> DW_COMPUTE
        DW_COMPUTE --> DW_OUT
        DW_COST["Cost: H'×W'×K×K×C"]
    end
    
    subgraph GroupConv["Group Convolution (1 < group < C)"]
        GC_IN["Input: H×W×C_in"]
        GC_W["Weights: K×K×(C_in/G)×(C_out/G)×G"]
        GC_OUT["Output: H'×W'×C_out"]
        GC_IN --> GC_COMPUTE["G independent convolutions<br/>C_in/G → C_out/G each"]
        GC_W --> GC_COMPUTE
        GC_COMPUTE --> GC_OUT
        GC_COST["Cost: H'×W'×K×K×C_in×C_out/G"]
    end
```

**Key Distinction**: The depthwise condition `inch == group && group == outch` determines whether true depthwise kernels are used or if the layer delegates to a group convolution fallback.

Sources: [src/layer/convolutiondepthwise.cpp:179-180](), [src/layer/convolution.cpp:146-181]()

## Class Hierarchy and Architecture

The ncnn layer system uses a factory pattern where architecture-specific implementations inherit from the base CPU implementation.

Title: Depthwise Convolution Implementation Hierarchy
```mermaid
graph TB
    Layer["ncnn::Layer<br/>(Base class)"]
    
    ConvDW["ncnn::ConvolutionDepthWise<br/>src/layer/convolutiondepthwise.cpp"]
    ConvDW_ARM["ncnn::ConvolutionDepthWise_arm<br/>src/layer/arm/convolutiondepthwise_arm.cpp"]
    ConvDW_X86["ncnn::ConvolutionDepthWise_x86<br/>src/layer/x86/convolutiondepthwise_x86.cpp"]
    ConvDW_RVV["ncnn::ConvolutionDepthWise_riscv<br/>src/layer/riscv/convolutiondepthwise_riscv.cpp"]
    
    Layer --> ConvDW
    ConvDW --> ConvDW_ARM
    ConvDW --> ConvDW_X86
    ConvDW --> ConvDW_RVV
    
    ConvDW_ARM --> ARM_PACK4["Pack4 Kernels<br/>convolutiondepthwise_3x3_pack4.h<br/>convolutiondepthwise_5x5_pack4.h"]
    ConvDW_ARM --> ARM_INT8["INT8 Kernels<br/>convolutiondepthwise_3x3_pack8_int8.h"]
    ConvDW_ARM --> ARM_BF16["BF16 Kernels<br/>convolutiondepthwise_3x3_pack4_bf16s.h"]
    
    ConvDW_X86 --> X86_PACK4["Pack4 (SSE)<br/>convolutiondepthwise_3x3_pack4.h"]
    ConvDW_X86 --> X86_PACK8["Pack8 (AVX)<br/>convolutiondepthwise_3x3_pack8.h"]
    ConvDW_X86 --> X86_PACK16["Pack16 (AVX512)<br/>convolutiondepthwise_3x3_pack16.h"]
    
    ConvDW_ARM -.fallback.-> CONV_OPS["group_ops<br/>std::vector&lt;Layer*&gt;<br/>via create_group_ops()"]
    ConvDW_X86 -.fallback.-> CONV_OPS
```

**Key Entities**:
- `ConvolutionDepthWise::load_param()`: Parses `.param` configuration including `group`, `kernel`, and `stride` [src/layer/convolutiondepthwise.cpp:18-63]().
- `ConvolutionDepthWise_arm::create_pipeline()`: Architecture-specific initialization. It determines if the layer can run as true depthwise or needs `group_ops` [src/layer/arm/convolutiondepthwise_arm.cpp:57-167]().
- `create_group_ops()`: Populates a vector of standard `Convolution` layers, each handling one group of the input [src/layer/arm/convolutiondepthwise_arm.cpp:169-234]().
- `weight_data_tm`: The transformed weight buffer, often repacked into SIMD-friendly layouts (e.g., pack4, pack8) [src/layer/arm/convolutiondepthwise_arm.cpp:123-125]().

Sources: [src/layer/convolutiondepthwise.cpp:18-63](), [src/layer/arm/convolutiondepthwise_arm.cpp:169-234](), [src/layer/x86/convolutiondepthwise_x86.cpp:139-234]()

## Layer Parameters

The `ConvolutionDepthWise` layer accepts the following parameters via `load_param()`:

| Parameter | ParamDict ID | Description | Default |
|-----------|--------------|-------------|---------|
| `num_output` | 0 | Number of output channels | 0 |
| `kernel_w` | 1 | Kernel width | 0 |
| `kernel_h` | 11 | Kernel height | `kernel_w` |
| `dilation_w` | 2 | Dilation width | 1 |
| `dilation_h` | 12 | Dilation height | `dilation_w` |
| `stride_w` | 3 | Stride width | 1 |
| `stride_h` | 13 | Stride height | `stride_w` |
| `pad_left` | 4 | Left padding | 0 |
| `bias_term` | 5 | Whether bias is present | 0 |
| `weight_data_size` | 6 | Total weight data size | 0 |
| `group` | 7 | Number of groups | 1 |
| `int8_scale_term` | 8 | INT8 quantization mode | 0 |
| `activation_type` | 9 | Fused activation type | 0 |
| `dynamic_weight` | 19 | Runtime weight input | 0 |

Sources: [src/layer/convolutiondepthwise.cpp:18-40]()

## Pipeline Creation and Weight Transformation

During `create_pipeline`, ncnn transforms weights into an optimal memory layout for the target CPU architecture.

Title: Pipeline Creation Logic Flow
```mermaid
flowchart TD
    START["ConvolutionDepthWise_arm::create_pipeline(opt)"]
    DW_CHECK{"channels == group<br/>&& group == num_output?"}
    
    subgraph DepthwisePath["True Depthwise Path"]
        PACK_CHECK{"opt.use_packing_layout?"}
        PACK4["elempack = 4"]
        PACK1["elempack = 1"]
        CONVERT["ncnn::convert_packing(weight_data_r2, weight_data_tm, elempack)"]
    end
    
    subgraph GroupPath["Group Convolution Fallback"]
        CGO["ConvolutionDepthWise_arm::create_group_ops(opt)"]
        LOOP_G["For g in 0..group-1"]
        CREATE_C["ncnn::create_layer_cpu(LayerType::Convolution)"]
        LOAD_C["op->load_param(pd_g)<br/>op->load_model(weight_g)"]
    end
    
    START --> DW_CHECK
    DW_CHECK -->|Yes| PACK_CHECK
    DW_CHECK -->|No| CGO
    
    PACK_CHECK -->|Yes| PACK4
    PACK_CHECK -->|No| PACK1
    PACK4 --> CONVERT
    PACK1 --> CONVERT
    
    CGO --> LOOP_G
    LOOP_G --> CREATE_C
    CREATE_C --> LOAD_C
```

**Weight Packing**: On ARM, if `channels % 4 == 0`, weights are reshaped to `(maxk, group)` and packed into groups of 4 to utilize NEON `float32x4_t` registers [src/layer/arm/convolutiondepthwise_arm.cpp:122-123](). On x86, this extends to pack8 (AVX) and pack16 (AVX512) [src/layer/x86/convolutiondepthwise_x86.cpp:84-104]().

Sources: [src/layer/arm/convolutiondepthwise_arm.cpp:82-90](), [src/layer/x86/convolutiondepthwise_x86.cpp:63-78](), [src/layer/arm/convolutiondepthwise_arm.cpp:120-124]()

## Optimized Kernel Dispatch

The ARM and x86 backends provide specialized kernels for common kernel sizes (3x3, 5x5) and strides.

### ARM NEON Kernels
The implementation dispatches based on kernel dimensions and stride in the `forward` pass.

| Kernel Size | Stride | Packing | Header / Source |
|-------------|--------|---------|-----------------|
| 3x3 | 1, 2 | Pack4 | [src/layer/arm/convolutiondepthwise_3x3_pack4.h]() |
| 5x5 | 1, 2 | Pack4 | [src/layer/arm/convolutiondepthwise_5x5_pack4.h]() |
| 3x3 | 1, 2 | Scalar | [src/layer/arm/convolutiondepthwise_3x3.h]() |
| 3x3 | 1, 2 | INT8 Pack8 | [src/layer/arm/convolutiondepthwise_3x3_pack8_int8.h]() |

### x86 SIMD Kernels
The x86 backend uses a similar dispatch mechanism but supports wider SIMD widths.

| Packing | SIMD Extension | Header |
|---------|----------------|--------|
| Pack4 | SSE2 | [src/layer/x86/convolutiondepthwise_3x3_pack4.h]() |
| Pack8 | AVX | [src/layer/x86/convolutiondepthwise_3x3_pack8.h]() |
| Pack16 | AVX512 | [src/layer/x86/convolutiondepthwise_3x3_pack16.h]() |

Sources: [src/layer/arm/convolutiondepthwise_arm.cpp:18-39](), [src/layer/x86/convolutiondepthwise_x86.cpp:20-32]()

## Data Flow in Forward Pass

The `forward` function handles padding, SIMD execution, and fused activations.

Title: Depthwise Forward Execution Sequence
```mermaid
sequenceDiagram
    participant B as bottom_blob
    participant L as ncnn::ConvolutionDepthWise_arm
    participant K as Optimized Kernel (e.g. 3x3_pack4)
    participant T as top_blob

    L->>L: ncnn::Layer::make_padding(B, bottom_blob_bordered)
    L->>T: top_blob.create(outw, outh, outc)
    
    alt is true depthwise
        L->>K: convdw3x3s1_pack4_neon(bottom_blob_bordered, top_blob, weight_tm, bias, ...)
        K->>K: Loop over channels (step 4)
        K->>K: vld1q_f32 (load 4 channels)
        K->>K: vmlaq_f32 (fused multiply-add)
        K->>T: vst1q_f32 (store result)
    else is group convolution
        loop for each group g
            L->>L: group_ops[g]->forward(bottom_g, top_g)
        end
    end
    
    L->>L: activation->forward_inplace(top_blob)
```

**Space Offsets**: For generic depthwise implementations, ncnn precomputes `space_ofs` to avoid repeated coordinate calculations [src/layer/convolutiondepthwise.cpp:160-176](). This array stores the relative memory offsets for each kernel element based on the input width and dilation.

Sources: [src/layer/convolutiondepthwise.cpp:160-176](), [src/layer/arm/convolutiondepthwise_arm.cpp:181-211]()

## INT8 Quantization

Depthwise convolution supports INT8 inference for reduced memory and higher performance.

1. **Model Loading**: If `int8_scale_term` is set, `load_model` retrieves per-group weight scales and the input scale [src/layer/convolutiondepthwise.cpp:82-114]().
2. **Runtime Quantization**: If weights are provided as FP32, they are quantized to INT8 during `load_model` using `quantize_to_int8` [src/layer/convolutiondepthwise.cpp:118-141]().
3. **Execution**: The pipeline dispatches to INT8 kernels (e.g., `convolutiondepthwise_3x3_int8.h`). These kernels use SIMD registers and perform dot products with `int32` accumulators, followed by dequantization and optional activation fusion.

Sources: [src/layer/convolutiondepthwise.cpp:81-141](), [src/layer/arm/convolutiondepthwise_arm.cpp:64-69]()

## Deconvolution DepthWise

`DeconvolutionDepthWise` implements the transposed version of depthwise convolution.

- **Weight Transformation**: In `create_pipeline`, weights are transposed (flipped spatially) to allow the use of standard convolution-like logic for the backward pass [src/layer/arm/deconvolutiondepthwise_arm.cpp:61-75]().
- **Implementation**: Similar to depthwise convolution, it supports optimized ARM/x86 backends and falls back to `group_ops` containing standard `Deconvolution` layers if the depthwise condition is not met [src/layer/arm/deconvolutiondepthwise_arm.cpp:118-181]().

Sources: [src/layer/arm/deconvolutiondepthwise_arm.cpp:49-117](), [src/layer/deconvolutiondepthwise.cpp:97-142]()

---

# Page: InnerProduct and GEMM

# InnerProduct and GEMM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-x64-sde.yml](.github/workflows/linux-x64-sde.yml)
- [src/layer/arm/convolution_3x3_winograd.h](src/layer/arm/convolution_3x3_winograd.h)
- [src/layer/arm/convolution_3x3_winograd_bf16s.h](src/layer/arm/convolution_3x3_winograd_bf16s.h)
- [src/layer/arm/convolution_3x3_winograd_fp16s.h](src/layer/arm/convolution_3x3_winograd_fp16s.h)
- [src/layer/arm/convolution_arm.cpp](src/layer/arm/convolution_arm.cpp)
- [src/layer/arm/convolution_arm.h](src/layer/arm/convolution_arm.h)
- [src/layer/arm/convolution_im2col_gemm.h](src/layer/arm/convolution_im2col_gemm.h)
- [src/layer/arm/convolution_im2col_gemm_bf16s.h](src/layer/arm/convolution_im2col_gemm_bf16s.h)
- [src/layer/arm/convolution_im2col_gemm_fp16s.h](src/layer/arm/convolution_im2col_gemm_fp16s.h)
- [src/layer/arm/convolutiondepthwise_arm.cpp](src/layer/arm/convolutiondepthwise_arm.cpp)
- [src/layer/arm/convolutiondepthwise_arm.h](src/layer/arm/convolutiondepthwise_arm.h)
- [src/layer/arm/deconvolution_arm.cpp](src/layer/arm/deconvolution_arm.cpp)
- [src/layer/arm/deconvolutiondepthwise_arm.cpp](src/layer/arm/deconvolutiondepthwise_arm.cpp)
- [src/layer/arm/gemm_arm.cpp](src/layer/arm/gemm_arm.cpp)
- [src/layer/arm/gemm_arm_asimdfhm.cpp](src/layer/arm/gemm_arm_asimdfhm.cpp)
- [src/layer/arm/gemm_arm_asimdhp.cpp](src/layer/arm/gemm_arm_asimdhp.cpp)
- [src/layer/arm/gemm_arm_vfpv4.cpp](src/layer/arm/gemm_arm_vfpv4.cpp)
- [src/layer/arm/gemm_bf16s.h](src/layer/arm/gemm_bf16s.h)
- [src/layer/arm/gemm_bf16s_fp16s.h](src/layer/arm/gemm_bf16s_fp16s.h)
- [src/layer/arm/gemm_fp16s.h](src/layer/arm/gemm_fp16s.h)
- [src/layer/arm/innerproduct_arm.cpp](src/layer/arm/innerproduct_arm.cpp)
- [src/layer/arm/innerproduct_arm.h](src/layer/arm/innerproduct_arm.h)
- [src/layer/convolution.cpp](src/layer/convolution.cpp)
- [src/layer/convolution.h](src/layer/convolution.h)
- [src/layer/convolutiondepthwise.cpp](src/layer/convolutiondepthwise.cpp)
- [src/layer/convolutiondepthwise.h](src/layer/convolutiondepthwise.h)
- [src/layer/deconvolution.cpp](src/layer/deconvolution.cpp)
- [src/layer/deconvolution.h](src/layer/deconvolution.h)
- [src/layer/deconvolutiondepthwise.cpp](src/layer/deconvolutiondepthwise.cpp)
- [src/layer/deconvolutiondepthwise.h](src/layer/deconvolutiondepthwise.h)
- [src/layer/gemm.cpp](src/layer/gemm.cpp)
- [src/layer/gemm.h](src/layer/gemm.h)
- [src/layer/innerproduct.cpp](src/layer/innerproduct.cpp)
- [src/layer/innerproduct.h](src/layer/innerproduct.h)
- [src/layer/loongarch/concat_loongarch.cpp](src/layer/loongarch/concat_loongarch.cpp)
- [src/layer/mips/concat_mips.cpp](src/layer/mips/concat_mips.cpp)
- [src/layer/mips/crop_mips.cpp](src/layer/mips/crop_mips.cpp)
- [src/layer/riscv/concat_riscv.cpp](src/layer/riscv/concat_riscv.cpp)
- [src/layer/riscv/concat_riscv.h](src/layer/riscv/concat_riscv.h)
- [src/layer/riscv/crop_riscv.cpp](src/layer/riscv/crop_riscv.cpp)
- [src/layer/riscv/crop_riscv.h](src/layer/riscv/crop_riscv.h)
- [src/layer/riscv/innerproduct_riscv.cpp](src/layer/riscv/innerproduct_riscv.cpp)
- [src/layer/riscv/innerproduct_riscv.h](src/layer/riscv/innerproduct_riscv.h)
- [src/layer/x86/convolution_3x3_winograd.h](src/layer/x86/convolution_3x3_winograd.h)
- [src/layer/x86/convolution_x86.cpp](src/layer/x86/convolution_x86.cpp)
- [src/layer/x86/convolutiondepthwise_x86.cpp](src/layer/x86/convolutiondepthwise_x86.cpp)
- [src/layer/x86/gemm_bf16s.h](src/layer/x86/gemm_bf16s.h)
- [src/layer/x86/gemm_x86.cpp](src/layer/x86/gemm_x86.cpp)
- [src/layer/x86/gemm_x86.h](src/layer/x86/gemm_x86.h)
- [src/layer/x86/gemm_x86_avx512bf16.cpp](src/layer/x86/gemm_x86_avx512bf16.cpp)
- [src/layer/x86/innerproduct_bf16s.h](src/layer/x86/innerproduct_bf16s.h)
- [src/layer/x86/innerproduct_gemm_bf16s.h](src/layer/x86/innerproduct_gemm_bf16s.h)
- [src/layer/x86/innerproduct_x86.cpp](src/layer/x86/innerproduct_x86.cpp)
- [src/layer/x86/innerproduct_x86.h](src/layer/x86/innerproduct_x86.h)
- [src/layer/x86/innerproduct_x86_avx512bf16.cpp](src/layer/x86/innerproduct_x86_avx512bf16.cpp)
- [src/layer/x86/multiheadattention_x86.h](src/layer/x86/multiheadattention_x86.h)

</details>



The InnerProduct layer implements fully-connected (dense) operations, which are mathematically equivalent to matrix-vector or matrix-matrix multiplication. This page documents the InnerProduct layer implementation, its relationship to General Matrix Multiplication (GEMM), and how ncnn optimizes these operations across different hardware architectures.

**Scope**: This page covers the InnerProduct layer (`InnerProduct`, `InnerProduct_arm`, `InnerProduct_x86`) and its GEMM-based execution strategies. For convolution layers that may delegate to InnerProduct, see [Convolution and Deconvolution Layers](4.1). For depthwise operations, see [Depthwise Convolution Layers](4.2).

---

## Core Functionality

The InnerProduct layer performs the operation: `Y = X·W^T + b`, where:
- `X` is the input tensor (flattened to 2D if necessary) [src/layer/innerproduct.cpp:101-103]()
- `W` is the weight matrix (`num_output × num_input`) [src/layer/innerproduct.cpp:93]()
- `b` is the bias vector (optional) [src/layer/innerproduct.cpp:120-121]()
- `Y` is the output tensor [src/layer/innerproduct.cpp:104]()

This operation is fundamental to neural networks and appears in classification heads, attention mechanisms, and MLP blocks. ncnn implements InnerProduct with multiple execution paths depending on input dimensions and hardware capabilities.

**Sources**: [src/layer/innerproduct.cpp:12-164](), [src/layer/innerproduct.h:11-48]()

---

## Layer Class Hierarchy

```mermaid
graph TB
    Layer["Layer<br/>(base interface)"]
    InnerProduct["InnerProduct<br/>Generic implementation<br/>innerproduct.cpp"]
    InnerProduct_arm["InnerProduct_arm<br/>ARM NEON optimizations<br/>innerproduct_arm.cpp"]
    InnerProduct_x86["InnerProduct_x86<br/>x86 SSE/AVX optimizations<br/>innerproduct_x86.cpp"]
    
    Layer --> InnerProduct
    InnerProduct --> InnerProduct_arm
    InnerProduct --> InnerProduct_x86
    
    InnerProduct_arm --> FlattenOp["flatten<br/>Layer instance"]
    InnerProduct_arm --> WeightTM["weight_data_tm<br/>Transformed weights<br/>for SIMD packing"]
    
    InnerProduct_x86 --> FlattenOp2["flatten<br/>Layer instance"]
    InnerProduct_x86 --> WeightTM2["weight_data_tm<br/>SSE/AVX packed"]
```

**Diagram**: InnerProduct layer hierarchy and key components

The `InnerProduct` base class provides a generic scalar implementation, while platform-specific subclasses (`InnerProduct_arm`, `InnerProduct_x86`) provide SIMD-optimized implementations. Each implementation maintains a `flatten` layer instance to handle multi-dimensional inputs and a `weight_data_tm` matrix for optimized weight layout.

**Sources**: [src/layer/innerproduct.h:11-48](), [src/layer/arm/innerproduct_arm.h:11-49](), [src/layer/arm/innerproduct_arm.cpp:19-33]()

---

## Forward Execution Paths

The InnerProduct layer dispatches to different execution strategies based on input shape:

```mermaid
graph TD
    Forward["InnerProduct::forward<br/>bottom_blob → top_blob"]
    
    CheckINT8{"opt.use_int8_inference?"}
    CheckFP16{"opt.use_fp16_storage?"}
    CheckShape{"bottom_blob.dims == 2<br/>AND w == num_input?"}
    
    Forward --> CheckINT8
    CheckINT8 -->|Yes| INT8Path["forward_int8<br/>Quantized inference"]
    CheckINT8 -->|No| CheckFP16
    
    CheckFP16 -->|Yes| FP16Path["forward_fp16s<br/>Half-precision"]
    CheckFP16 -->|No| CheckShape
    
    CheckShape -->|Yes| GEMMPath["GEMM Path<br/>Matrix-matrix multiply<br/>Output: (num_output, h)"]
    CheckShape -->|No| FlattenPath["Flatten + GEMV<br/>1. Flatten input<br/>2. Matrix-vector multiply<br/>Output: (num_output)"]
    
    GEMMPath --> ParallelH["#pragma omp parallel for<br/>Loop over h rows"]
    ParallelH --> InnerLoop["For each row:<br/>Compute num_output dot products"]
    
    FlattenPath --> FlattenOp["flatten->forward()"]
    FlattenOp --> ParallelOut["#pragma omp parallel for<br/>Loop over num_output"]
    ParallelOut --> DotProduct["For each output:<br/>Dot product with<br/>all input elements"]
```

**Diagram**: Forward execution dispatch logic

### GEMM Path (2D Input)

When `bottom_blob.dims == 2` and `w == num_input`, the layer performs batch matrix multiplication. This is efficient for processing multiple samples simultaneously or for multi-head attention patterns [src/layer/innerproduct.cpp:101-103](). In `InnerProduct_arm::forward`, this path uses specialized NEON kernels to handle `elempack == 4` scenarios [src/layer/arm/innerproduct_arm.cpp:190-243]().

**Sources**: [src/layer/innerproduct.cpp:101-133](), [src/layer/arm/innerproduct_arm.cpp:167-396]()

### Flatten + GEMV Path (Multi-dimensional Input)

For inputs with `dims != 1`, the layer first flattens the spatial dimensions (`w × h × channels`) into a single vector, then performs matrix-vector multiplication [src/layer/innerproduct.cpp:135-163](). This is the typical path for classification heads. The flattening is handled by an internal `flatten` layer instance created during `create_pipeline` [src/layer/arm/innerproduct_arm.cpp:35-45]().

**Sources**: [src/layer/innerproduct.cpp:135-163](), [src/layer/arm/innerproduct_arm.cpp:32-45](), [src/layer/arm/innerproduct_arm.cpp:399-409]()

---

## Weight Transformation and Packing

During `create_pipeline`, weights are transformed from their stored layout to an execution-optimized layout. This transformation enables efficient SIMD operations by rearranging data to match hardware vector widths.

### ARM NEON Weight Packing (out_elempack=4)

For ARM NEON, if `opt.use_packing_layout` is enabled and `num_output % 4 == 0`, weights are reorganized from `(num_input × num_output)` to `(num_input × num_output/4)` where each row in the transformed matrix contains 4 consecutive output channels for a specific input index [src/layer/arm/innerproduct_arm.cpp:80-93]().

```mermaid
graph LR
    Original["Original Layout<br/>weight_data<br/>Shape: (num_input, num_output)"]
    
    Transformed["Transformed Layout<br/>weight_data_tm<br/>Shape: (num_input, num_output/4)<br/>out_elempack: 4"]
    
    Original -->|"InnerProduct_arm::create_pipeline"| Transformed
```

**Diagram**: Weight transformation for ARM NEON packing

The transformation groups 4 consecutive output channels together at each input position, enabling NEON instructions to compute 4 outputs simultaneously using `float32x4_t` registers [src/layer/arm/innerproduct_arm.cpp:95-107]().

**Sources**: [src/layer/arm/innerproduct_arm.cpp:86-112]()

### x86 SSE/AVX Weight Packing

The x86 implementation supports multiple packing levels (4, 8, 16) depending on available SIMD extensions. The `pack_A_tile` function in `gemm_x86.cpp` rearranges matrix A into tiles compatible with the current SIMD width [src/layer/x86/gemm_x86.cpp:44-55]().

| Extension | elempack | Register Type | Elements per Op |
|-----------|----------|---------------|-----------------|
| SSE2      | 4        | `__m128`      | 4 floats        |
| AVX       | 8        | `__m256`      | 8 floats        |
| AVX512    | 16       | `__m512`      | 16 floats       |

**Sources**: [src/layer/x86/gemm_x86.cpp:55-174]()

---

## ARM NEON Optimizations

The ARM implementation provides multiple optimized kernels for different input/output packing combinations:

### elempack=4, out_elempack=4 (Batch Processing)

This kernel processes 4 input samples simultaneously, computing 4 output channels per sample using `vfmaq_laneq_f32` (on aarch64) or `vmlaq_lane_f32` (on armv7) [src/layer/arm/innerproduct_arm.cpp:217-227]().

```mermaid
graph LR
    Input["bottom_blob<br/>Shape: (num_input, h)<br/>elempack: 4"]
    
    Kernel["NEON Kernel<br/>4×4 computation<br/>InnerProduct_arm::forward"]
    
    Output["top_blob<br/>Shape: (num_output, h)<br/>elempack: 4"]
    
    Input --> Kernel
    Kernel --> Output
    
    Registers["NEON Registers<br/>_sum0, _sum1, _sum2, _sum3<br/>Accumulators"]
    Kernel -.-> Registers
```

**Diagram**: ARM NEON 4×4 kernel for batched computation

**Sources**: [src/layer/arm/innerproduct_arm.cpp:189-243]()

### Inline Assembly Optimization

For maximum performance on ARM, the implementation includes specialized assembly headers for convolution-related operations like 1x1, 3x3, and im2col GEMM [src/layer/arm/convolution_arm.cpp:19-31]().

**Sources**: [src/layer/arm/convolution_arm.cpp:19-31]()

---

## x86 SIMD Optimizations

The x86 implementation provides optimizations for SSE2, AVX, and AVX512. The `Gemm_x86` class handles general matrix multiplication with tile-based packing for better cache locality [src/layer/x86/gemm_x86.cpp:31-42]().

### Tile Packing in GEMM

`Gemm_x86` uses `pack_A_tile` to rearrange input matrices into SIMD-friendly tiles. For example, on AVX512, it uses `_mm512_load_ps` and `_mm512_store_ps` to process 16 elements at once [src/layer/x86/gemm_x86.cpp:63-66]().

**Sources**: [src/layer/x86/gemm_x86.cpp:44-157]()

---

## Integration with Convolution Layer

A key optimization in ncnn is recognizing when a Convolution layer can be implemented as InnerProduct:

```mermaid
graph TD
    ConvForward["Convolution::forward<br/>kernel_w=1, kernel_h=1<br/>bottom_blob.dims=1"]
    
    CheckShape{"bottom_blob.w * elempack<br/>== num_input?"}
    
    ConvForward --> CheckShape
    
    CheckShape -->|Yes| CreateIP["Create InnerProduct layer<br/>ncnn::create_layer_cpu<br/>(LayerType::InnerProduct)"]
    CheckShape -->|No| RegularConv["Regular convolution path"]
    
    CreateIP --> SetParams["Set parameters"]
    
    SetParams --> IPForward["InnerProduct::forward<br/>Execute optimized GEMM"]
```

**Diagram**: Convolution to InnerProduct delegation

This delegation occurs when a 1x1 convolution is applied to a 1D flattened input, effectively making it a fully-connected operation [src/layer/convolution.cpp:196-200]().

**Sources**: [src/layer/convolution.cpp:195-241]()

---

## Precision Modes

### FP16 and BF16 Support

Both ARM and x86 backends support reduced precision modes to improve throughput:

- **ARM82**: Uses native FP16 arithmetic when `cpu_support_arm_asimdhp()` is true [src/layer/arm/innerproduct_arm.cpp:24]().
- **BF16**: Supported via `forward_bf16s` which handles bfloat16 storage and arithmetic [src/layer/arm/innerproduct_arm.cpp:154-156]().
- **VFPV4**: Older ARM architectures use `create_pipeline_fp16s` for half-precision storage [src/layer/arm/innerproduct_arm.cpp:69-73]().

**Sources**: [src/layer/arm/innerproduct_arm.cpp:21-30](), [src/layer/arm/innerproduct_arm.cpp:143-163]()

### INT8 Quantization

For INT8 inference, InnerProduct performs quantized matrix multiplication. Weights are quantized at runtime if provided in FP32 format during `load_model` [src/layer/innerproduct.cpp:63-78]().

**Sources**: [src/layer/innerproduct.cpp:61-79](), [src/layer/innerproduct.cpp:167-269]()

---

## Weight and Bias Loading

The InnerProduct layer loads weights and biases from the model file using `ModelBin`.

```mermaid
graph TD
    LoadModel["InnerProduct::load_model<br/>(ModelBin& mb)"]
    
    LoadWeights["weight_data = mb.load<br/>(weight_data_size, 0)"]
    
    CheckBias{"bias_term == 1?"}
    
    LoadBias["bias_data = mb.load<br/>(num_output, 1)"]
    
    LoadModel --> LoadWeights
    LoadWeights --> CheckBias
    CheckBias -->|Yes| LoadBias
    LoadBias --> CheckINT8["Check int8_scale_term"]
```

**Diagram**: Model loading flow

**Sources**: [src/layer/innerproduct.cpp:40-82]()

---

## GEMM and Im2Col

Convolution layers often use `convolution_im2col_gemm.h` to implement convolution as a GEMM operation. This is particularly preferred when the input/output channels are large (e.g., > 16) or when Winograd is not applicable [src/layer/arm/convolution_arm.cpp:224-225]().

**Sources**: [src/layer/arm/convolution_arm.cpp:224-225](), [src/layer/arm/convolution_arm.cpp:30]()

---

# Page: Pooling, Normalization, and Activation Layers

# Pooling, Normalization, and Activation Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/layer/arm/absval_arm.cpp](src/layer/arm/absval_arm.cpp)
- [src/layer/arm/batchnorm_arm.cpp](src/layer/arm/batchnorm_arm.cpp)
- [src/layer/arm/batchnorm_arm.h](src/layer/arm/batchnorm_arm.h)
- [src/layer/arm/clip_arm.cpp](src/layer/arm/clip_arm.cpp)
- [src/layer/arm/clip_arm.h](src/layer/arm/clip_arm.h)
- [src/layer/arm/convolutiondepthwise_3x3_fp16s.h](src/layer/arm/convolutiondepthwise_3x3_fp16s.h)
- [src/layer/arm/dropout_arm.cpp](src/layer/arm/dropout_arm.cpp)
- [src/layer/arm/dropout_arm.h](src/layer/arm/dropout_arm.h)
- [src/layer/arm/groupnorm_arm.cpp](src/layer/arm/groupnorm_arm.cpp)
- [src/layer/arm/groupnorm_arm.h](src/layer/arm/groupnorm_arm.h)
- [src/layer/arm/groupnorm_arm_asimdhp.cpp](src/layer/arm/groupnorm_arm_asimdhp.cpp)
- [src/layer/arm/hardsigmoid_arm.cpp](src/layer/arm/hardsigmoid_arm.cpp)
- [src/layer/arm/hardsigmoid_arm.h](src/layer/arm/hardsigmoid_arm.h)
- [src/layer/arm/hardswish_arm.cpp](src/layer/arm/hardswish_arm.cpp)
- [src/layer/arm/hardswish_arm.h](src/layer/arm/hardswish_arm.h)
- [src/layer/arm/mish_arm.cpp](src/layer/arm/mish_arm.cpp)
- [src/layer/arm/mish_arm.h](src/layer/arm/mish_arm.h)
- [src/layer/arm/pooling_arm.cpp](src/layer/arm/pooling_arm.cpp)
- [src/layer/arm/pooling_arm.h](src/layer/arm/pooling_arm.h)
- [src/layer/arm/prelu_arm.cpp](src/layer/arm/prelu_arm.cpp)
- [src/layer/arm/prelu_arm.h](src/layer/arm/prelu_arm.h)
- [src/layer/arm/relu_arm.cpp](src/layer/arm/relu_arm.cpp)
- [src/layer/arm/relu_arm.h](src/layer/arm/relu_arm.h)
- [src/layer/arm/scale_arm.cpp](src/layer/arm/scale_arm.cpp)
- [src/layer/arm/scale_arm.h](src/layer/arm/scale_arm.h)
- [src/layer/arm/sigmoid_arm.cpp](src/layer/arm/sigmoid_arm.cpp)
- [src/layer/arm/sigmoid_arm.h](src/layer/arm/sigmoid_arm.h)
- [src/layer/arm/swish_arm.cpp](src/layer/arm/swish_arm.cpp)
- [src/layer/arm/swish_arm.h](src/layer/arm/swish_arm.h)
- [src/layer/arm/tanh_arm.cpp](src/layer/arm/tanh_arm.cpp)
- [src/layer/arm/tanh_arm.h](src/layer/arm/tanh_arm.h)
- [src/layer/batchnorm.cpp](src/layer/batchnorm.cpp)
- [src/layer/batchnorm.h](src/layer/batchnorm.h)
- [src/layer/bias.h](src/layer/bias.h)
- [src/layer/convolution1d.h](src/layer/convolution1d.h)
- [src/layer/groupnorm.cpp](src/layer/groupnorm.cpp)
- [src/layer/groupnorm.h](src/layer/groupnorm.h)
- [src/layer/hardsigmoid.cpp](src/layer/hardsigmoid.cpp)
- [src/layer/hardsigmoid.h](src/layer/hardsigmoid.h)
- [src/layer/hardswish.cpp](src/layer/hardswish.cpp)
- [src/layer/hardswish.h](src/layer/hardswish.h)
- [src/layer/instancenorm.cpp](src/layer/instancenorm.cpp)
- [src/layer/instancenorm.h](src/layer/instancenorm.h)
- [src/layer/layernorm.cpp](src/layer/layernorm.cpp)
- [src/layer/layernorm.h](src/layer/layernorm.h)
- [src/layer/mips/batchnorm_mips.cpp](src/layer/mips/batchnorm_mips.cpp)
- [src/layer/mips/batchnorm_mips.h](src/layer/mips/batchnorm_mips.h)
- [src/layer/noop.cpp](src/layer/noop.cpp)
- [src/layer/noop.h](src/layer/noop.h)
- [src/layer/pooling.cpp](src/layer/pooling.cpp)
- [src/layer/pooling.h](src/layer/pooling.h)
- [src/layer/pooling1d.cpp](src/layer/pooling1d.cpp)
- [src/layer/pooling1d.h](src/layer/pooling1d.h)
- [src/layer/prelu.cpp](src/layer/prelu.cpp)
- [src/layer/prelu.h](src/layer/prelu.h)
- [src/layer/riscv/shufflechannel_riscv.cpp](src/layer/riscv/shufflechannel_riscv.cpp)
- [src/layer/riscv/shufflechannel_riscv.h](src/layer/riscv/shufflechannel_riscv.h)
- [src/layer/scale.cpp](src/layer/scale.cpp)
- [src/layer/scale.h](src/layer/scale.h)
- [src/layer/split.cpp](src/layer/split.cpp)
- [src/layer/swish.cpp](src/layer/swish.cpp)
- [src/layer/swish.h](src/layer/swish.h)
- [src/layer/vulkan/clip_vulkan.h](src/layer/vulkan/clip_vulkan.h)
- [src/layer/vulkan/dequantize_vulkan.h](src/layer/vulkan/dequantize_vulkan.h)
- [src/layer/vulkan/dropout_vulkan.h](src/layer/vulkan/dropout_vulkan.h)
- [src/layer/vulkan/hardsigmoid_vulkan.h](src/layer/vulkan/hardsigmoid_vulkan.h)
- [src/layer/vulkan/hardswish_vulkan.h](src/layer/vulkan/hardswish_vulkan.h)
- [src/layer/vulkan/quantize_vulkan.h](src/layer/vulkan/quantize_vulkan.h)
- [src/layer/vulkan/relu_vulkan.h](src/layer/vulkan/relu_vulkan.h)
- [src/layer/vulkan/requantize_vulkan.h](src/layer/vulkan/requantize_vulkan.h)
- [src/layer/vulkan/shader/hardsigmoid.comp](src/layer/vulkan/shader/hardsigmoid.comp)
- [src/layer/vulkan/shader/hardswish.comp](src/layer/vulkan/shader/hardswish.comp)
- [src/layer/vulkan/shader/pooling_adaptive.comp](src/layer/vulkan/shader/pooling_adaptive.comp)
- [src/layer/vulkan/shader/pooling_adaptive_pack4.comp](src/layer/vulkan/shader/pooling_adaptive_pack4.comp)
- [src/layer/vulkan/shader/swish.comp](src/layer/vulkan/shader/swish.comp)
- [src/layer/vulkan/swish_vulkan.cpp](src/layer/vulkan/swish_vulkan.cpp)
- [src/layer/vulkan/swish_vulkan.h](src/layer/vulkan/swish_vulkan.h)
- [src/layer/x86/batchnorm_bf16s.h](src/layer/x86/batchnorm_bf16s.h)
- [src/layer/x86/batchnorm_x86.cpp](src/layer/x86/batchnorm_x86.cpp)
- [src/layer/x86/batchnorm_x86.h](src/layer/x86/batchnorm_x86.h)
- [src/layer/x86/batchnorm_x86_avx512bf16.cpp](src/layer/x86/batchnorm_x86_avx512bf16.cpp)
- [src/layer/x86/clip_bf16s.h](src/layer/x86/clip_bf16s.h)
- [src/layer/x86/clip_x86.cpp](src/layer/x86/clip_x86.cpp)
- [src/layer/x86/clip_x86.h](src/layer/x86/clip_x86.h)
- [src/layer/x86/clip_x86_avx512bf16.cpp](src/layer/x86/clip_x86_avx512bf16.cpp)
- [src/layer/x86/convolution_3x3_pack1to8.h](src/layer/x86/convolution_3x3_pack1to8.h)
- [src/layer/x86/convolutiondepthwise_3x3_pack8.h](src/layer/x86/convolutiondepthwise_3x3_pack8.h)
- [src/layer/x86/groupnorm_bf16s.h](src/layer/x86/groupnorm_bf16s.h)
- [src/layer/x86/groupnorm_x86.cpp](src/layer/x86/groupnorm_x86.cpp)
- [src/layer/x86/groupnorm_x86.h](src/layer/x86/groupnorm_x86.h)
- [src/layer/x86/groupnorm_x86_avx512bf16.cpp](src/layer/x86/groupnorm_x86_avx512bf16.cpp)
- [src/layer/x86/instancenorm_bf16s.h](src/layer/x86/instancenorm_bf16s.h)
- [src/layer/x86/instancenorm_x86.cpp](src/layer/x86/instancenorm_x86.cpp)
- [src/layer/x86/instancenorm_x86.h](src/layer/x86/instancenorm_x86.h)
- [src/layer/x86/instancenorm_x86_avx512bf16.cpp](src/layer/x86/instancenorm_x86_avx512bf16.cpp)
- [src/layer/x86/layernorm_bf16s.h](src/layer/x86/layernorm_bf16s.h)
- [src/layer/x86/layernorm_x86.cpp](src/layer/x86/layernorm_x86.cpp)
- [src/layer/x86/layernorm_x86.h](src/layer/x86/layernorm_x86.h)
- [src/layer/x86/layernorm_x86_avx512bf16.cpp](src/layer/x86/layernorm_x86_avx512bf16.cpp)
- [src/layer/x86/lrn_x86.cpp](src/layer/x86/lrn_x86.cpp)
- [src/layer/x86/lrn_x86.h](src/layer/x86/lrn_x86.h)
- [src/layer/x86/prelu_bf16s.h](src/layer/x86/prelu_bf16s.h)
- [src/layer/x86/prelu_x86.cpp](src/layer/x86/prelu_x86.cpp)
- [src/layer/x86/prelu_x86.h](src/layer/x86/prelu_x86.h)
- [src/layer/x86/prelu_x86_avx512bf16.cpp](src/layer/x86/prelu_x86_avx512bf16.cpp)
- [src/layer/x86/relu_bf16s.h](src/layer/x86/relu_bf16s.h)
- [src/layer/x86/relu_x86.cpp](src/layer/x86/relu_x86.cpp)
- [src/layer/x86/relu_x86.h](src/layer/x86/relu_x86.h)
- [src/layer/x86/relu_x86_avx512bf16.cpp](src/layer/x86/relu_x86_avx512bf16.cpp)
- [src/layer/x86/scale_bf16s.h](src/layer/x86/scale_bf16s.h)
- [src/layer/x86/scale_x86.cpp](src/layer/x86/scale_x86.cpp)
- [src/layer/x86/scale_x86.h](src/layer/x86/scale_x86.h)
- [src/layer/x86/sigmoid_bf16s.h](src/layer/x86/sigmoid_bf16s.h)
- [src/layer/x86/sigmoid_x86.cpp](src/layer/x86/sigmoid_x86.cpp)
- [src/layer/x86/sigmoid_x86.h](src/layer/x86/sigmoid_x86.h)
- [src/layer/x86/sigmoid_x86_avx512bf16.cpp](src/layer/x86/sigmoid_x86_avx512bf16.cpp)
- [src/layer/x86/swish_x86.cpp](src/layer/x86/swish_x86.cpp)
- [src/layer/x86/swish_x86.h](src/layer/x86/swish_x86.h)
- [tests/test_absval.cpp](tests/test_absval.cpp)
- [tests/test_batchnorm.cpp](tests/test_batchnorm.cpp)
- [tests/test_dropout.cpp](tests/test_dropout.cpp)
- [tests/test_groupnorm.cpp](tests/test_groupnorm.cpp)
- [tests/test_instancenorm.cpp](tests/test_instancenorm.cpp)
- [tests/test_layernorm.cpp](tests/test_layernorm.cpp)
- [tests/test_permute.cpp](tests/test_permute.cpp)
- [tests/test_pooling.cpp](tests/test_pooling.cpp)
- [tests/test_prelu.cpp](tests/test_prelu.cpp)
- [tests/test_relu.cpp](tests/test_relu.cpp)
- [tests/test_scale.cpp](tests/test_scale.cpp)
- [tests/test_sigmoid.cpp](tests/test_sigmoid.cpp)
- [tests/test_swish.cpp](tests/test_swish.cpp)
- [tools/pnnx/src/pass_level5/eliminate_identity_operator.cpp](tools/pnnx/src/pass_level5/eliminate_identity_operator.cpp)
- [tools/pnnx/tests/ncnn/test_F_group_norm.py](tools/pnnx/tests/ncnn/test_F_group_norm.py)
- [tools/pnnx/tests/ncnn/test_F_sigmoid.py](tools/pnnx/tests/ncnn/test_F_sigmoid.py)
- [tools/pnnx/tests/ncnn/test_F_silu.py](tools/pnnx/tests/ncnn/test_F_silu.py)
- [tools/pnnx/tests/ncnn/test_convnext_tiny.py](tools/pnnx/tests/ncnn/test_convnext_tiny.py)
- [tools/pnnx/tests/ncnn/test_nn_GroupNorm.py](tools/pnnx/tests/ncnn/test_nn_GroupNorm.py)
- [tools/pnnx/tests/ncnn/test_nn_SiLU.py](tools/pnnx/tests/ncnn/test_nn_SiLU.py)
- [tools/pnnx/tests/ncnn/test_nn_Sigmoid.py](tools/pnnx/tests/ncnn/test_nn_Sigmoid.py)

</details>



## Purpose and Scope

This page covers three groups of CPU layer implementations in ncnn:

- **Pooling**: The `Pooling` class for spatial downsampling (max, average, global, and adaptive modes) with four padding strategies, and its platform-specific subclasses.
- **Normalization**: `BatchNorm`, `InstanceNorm`, `GroupNorm`, `LayerNorm`, and `Scale` implementations, including their optimized ARM NEON and x86 SIMD variants.
- **Activation Functions**: Standalone layers and fused SIMD helpers for common non-linearities (ReLU, PReLU, Sigmoid, Softmax, Clip, etc.).

For Vulkan GPU implementations of these layers see [3.4](). For INT8 quantization interactions see [5.4](). Normalization layers such as BatchNorm are typically fused into convolution layers by `ncnnoptimize`; see [6.5]().

---

## Pooling Layer

### Class Structure

The `Pooling` class is declared in [src/layer/pooling.h:11-46]() and implemented in [src/layer/pooling.cpp]().

**Layer flags**: `one_blob_only = true`, `support_inplace = false` [src/layer/pooling.cpp:14-15]().

**Layer hierarchy and file mapping:**

*Figure 1: Pooling layer class hierarchy and dispatch*

```mermaid
graph TD
    L["Layer\n(src/layer/layer.h)"] --> P["Pooling\n(src/layer/pooling.h)"]
    P --> PA["Pooling_arm\n(src/layer/arm/pooling_arm.h)"]
    P --> PX["Pooling_x86\n(src/layer/x86/pooling_x86.h)"]
    
    PA --> PA_kern["pooling_2x2.h\npooling_3x3.h\npooling_2x2_pack4.h\npooling_3x3_pack4.h"]
    
    subgraph Implementation_Files
        P_CPP["pooling.cpp"]
        PA_CPP["pooling_arm.cpp"]
        PX_CPP["pooling_x86.cpp"]
    end
    
    P -.-> P_CPP
    PA -.-> PA_CPP
    PX -.-> PX_CPP
```

Sources: [src/layer/pooling.h:11-46](), [src/layer/arm/pooling_arm.cpp:30-42]()

### Parameters

All parameters are loaded from `ParamDict` in `Pooling::load_param` ([src/layer/pooling.cpp:18-37]()).

| Param ID | Field | Default | Description |
|---|---|---|---|
| 0 | `pooling_type` | 0 | 0 = `PoolMethod_MAX`, 1 = `PoolMethod_AVE` [src/layer/pooling.h:20-24]() |
| 1 | `kernel_w` | 0 | Kernel width |
| 11 | `kernel_h` | `kernel_w` | Kernel height |
| 2 | `stride_w` | 1 | Stride width |
| 12 | `stride_h` | `stride_w` | Stride height |
| 4 | `global_pooling` | 0 | If 1, reduce entire spatial extent to 1×1 |
| 5 | `pad_mode` | 0 | 0=full, 1=valid, 2=SAME_UPPER, 3=SAME_LOWER |
| 6 | `avgpool_count_include_pad` | 0 | Include padding in average calculation |
| 7 | `adaptive_pooling` | 0 | If 1, use target-size pooling |
| 8 | `out_w` | 0 | Target width for adaptive pooling |
| 18 | `out_h` | `out_w` | Target height for adaptive pooling |

Sources: [src/layer/pooling.h:31-45](), [src/layer/pooling.cpp:20-35]()

### Pooling Modes

`Pooling::forward` selects between three execution branches:

1. **Global pooling** (`global_pooling == 1`): Reduces each channel to a scalar. For `PoolMethod_MAX`, it finds the maximum value per channel; for `PoolMethod_AVE`, it calculates the mean [src/layer/pooling.cpp:50-92]().
2. **Adaptive pooling** (`adaptive_pooling == 1`): Maps input bins to target output cells `out_w` x `out_h` using floor/ceil integer arithmetic to determine input window boundaries [src/layer/pooling.cpp:94-186]().
3. **Windowed pooling** (default): Applies a sliding window. It uses `make_padding` to handle spatial boundaries and a precomputed `space_ofs` array for kernel element access [src/layer/pooling.cpp:188-347]().

### Platform Backend Optimizations

- **ARM Backend (`Pooling_arm`)**: Overrides `forward` with NEON-accelerated paths. It supports `elempack == 4` (pack4) and dispatches to optimized inline assembly kernels for common configurations like 2x2s2 or 3x3s2 [src/layer/arm/pooling_arm.cpp:94-201]().
- **x86 Backend (`Pooling_x86`)**: Provides similar optimizations for SSE, AVX, and AVX-512 architectures.
- **Storage Support**: Both backends implement `forward_fp16s` and `forward_bf16s` for reduced precision inference [src/layer/arm/pooling_arm.cpp:67-80]().

Sources: [src/layer/arm/pooling_arm.cpp:18-28](), [src/layer/arm/pooling_arm.cpp:94-201]()

---

## Normalization and Scaling Layers

### BatchNorm

The `BatchNorm` layer applies the transformation $y = \frac{x - \text{mean}}{\sqrt{\text{var} + \epsilon}} \cdot \text{slope} + \text{bias}$.

- **Model Loading**: `load_model` precomputes combined scale `b` and shift `a` factors to simplify the runtime calculation to a single fused multiply-add [src/layer/batchnorm.cpp:47-54]().
  - $b = \frac{\text{slope}}{\sqrt{\text{var} + \epsilon}}$
  - $a = \text{bias} - \frac{\text{slope} \cdot \text{mean}}{\sqrt{\text{var} + \epsilon}}$
- **Execution**: `forward_inplace` applies $y = b \cdot x + a$ [src/layer/batchnorm.cpp:63]().

**SIMD Optimizations**:
- **ARM NEON**: Uses `vmlaq_f32` (Vector Multiply-Accumulate) to apply the precomputed factors across 4 channels simultaneously when `elempack == 4` [src/layer/arm/batchnorm_arm.cpp:63-68]().
- **x86 SIMD**: Utilizes `_mm_comp_fmadd_ps` (SSE), `_mm256_comp_fmadd_ps` (AVX), or `_mm512_fmadd_ps` (AVX-512) for high-throughput normalization [src/layer/x86/batchnorm_x86.cpp:60-91]().

Sources: [src/layer/batchnorm.cpp:47-63](), [src/layer/arm/batchnorm_arm.cpp:63-121](), [src/layer/x86/batchnorm_x86.cpp:57-93]()

### InstanceNorm and LayerNorm

- **InstanceNorm**: Normalizes per-channel across spatial dimensions. Optimized x86 and ARM implementations handle various element packing strategies.
- **LayerNorm**: Computes statistics across elements. The x86 implementation in [src/layer/x86/layernorm_x86.cpp:32-248]() uses architecture-specific reduction functions (e.g., `_mm512_comp_reduce_add_ps` for AVX-512) to calculate statistics and `_mm256_rsqrt_ps` for fast reciprocal square root.
- **Precision**: Supports BF16 storage and arithmetic via `layernorm_bf16s.h` [src/layer/x86/layernorm_x86.cpp:18-20]().

Sources: [src/layer/x86/layernorm_x86.cpp:32-248](), [src/layer/layernorm.cpp]()

---

## Activation Functions

### Softmax

The `Softmax` layer implements the normalized exponential function. It is performed in-place and supports an `axis` parameter to define the dimension along which to normalize.

**Implementation Details**:
1. **Max Subtraction**: Finds the maximum value in the vector to prevent numerical overflow during exponentiation.
2. **Exp and Sum**: Computes $e^{(x_i - \text{max})}$ and their sum.
3. **Division**: Divides each element by the sum.

Sources: [src/layer/softmax.cpp]()

### PReLU (Parametric ReLU)

`PReLU` applies $y = \max(0, x) + \text{slope} \cdot \min(0, x)$.

- **Parameters**: Supports either a single slope for all channels or one slope per channel (`num_slope`).
- **SIMD Path (ARM)**: Uses `vcleq_f32` to create a mask for negative values and `vbslq_f32` (Bitwise Select) to choose between the original value and the scaled value [src/layer/arm/prelu_arm.cpp:71-74]().

Sources: [src/layer/arm/prelu_arm.cpp:71-74]()

### ReLU

`ReLU` applies $y = \max(0, x)$ or $y = x \cdot \text{slope}$ if $x < 0$ (Leaky ReLU).

- **ARM Optimization**: Uses `vmaxq_f32` for standard ReLU (slope=0) [src/layer/arm/relu_arm.cpp:98-101](). For Leaky ReLU, it uses inline assembly on AArch64 to perform comparison (`fcmle`), multiplication (`fmul`), and bitwise selection (`bit`) [src/layer/arm/relu_arm.cpp:149-164]().

Sources: [src/layer/arm/relu_arm.cpp:53-168]()

### Sigmoid

The `Sigmoid` layer applies $y = \frac{1}{1 + e^{-x}}$.

- **ARM Optimization**: Uses `sigmoid_ps` helper for vectorized calculation. For `elempack == 16`, it processes chunks of vectors using `vld1q_f32` and `vst1q_f32` [src/layer/arm/sigmoid_arm.cpp:65-80]().

Sources: [src/layer/arm/sigmoid_arm.cpp:31-109]()

### Clip

The `Clip` layer restricts values to a range $[min, max]$.

- **ARM Optimization**: Uses `vmaxq_f32` and `vminq_f32` NEON intrinsics. For AArch64, it utilizes inline assembly with `fmax` and `fmin` for maximum performance [src/layer/arm/clip_arm.cpp:63-74]().

Sources: [src/layer/arm/clip_arm.cpp:57-112]()

---

## SIMD Dispatch Architecture

*Figure 2: Activation and Pooling Dispatch Logic*

```mermaid
graph LR
    subgraph Natural_Language["Natural Language Space"]
        A["Forward Pass Request"]
    end

    subgraph Code_Entities["Code Entity Space"]
        B["Layer::forward()"]
        C{"Is ARM?"}
        D["Pooling_arm::forward()\n(src/layer/arm/pooling_arm.cpp)"]
        E["Pooling::forward()\n(src/layer/pooling.cpp)"]
        F["vld1q_f32 (NEON)\n(arm_neon.h)"]
        G["#pragma omp parallel\n(src/layer/pooling.cpp:60)"]
    end

    A --> B
    B --> C
    C -- Yes --> D
    C -- No --> E
    D --> F
    E --> G
```

Sources: [src/layer/pooling.cpp:60-61](), [src/layer/arm/pooling_arm.cpp:111-115]()

---

## Testing and Verification

Pooling and activation layers are verified using the `test_layer` utility, which compares CPU generic, SIMD-optimized, and (if available) GPU implementations against random input tensors.

**Example: `test_pooling.cpp`**
- Tests `PoolMethod_MAX` and `PoolMethod_AVE` [tests/test_pooling.cpp:11-23]().
- Iterates through various kernel sizes (2x2, 3x3, 7x7), strides, and padding modes [tests/test_pooling.cpp:34-46]().
- Specifically validates `adaptive_pooling` with varying output dimensions [tests/test_pooling.cpp:126-163]().

Sources: [tests/test_pooling.cpp:6-30](), [tests/test_pooling.cpp:126-163]()

---

# Page: Reshape, Crop, and Interpolation Layers

# Reshape, Crop, and Interpolation Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer-guide/expression.md](docs/developer-guide/expression.md)
- [src/expression.cpp](src/expression.cpp)
- [src/expression.h](src/expression.h)
- [src/layer/arm/concat_arm.cpp](src/layer/arm/concat_arm.cpp)
- [src/layer/arm/concat_arm.h](src/layer/arm/concat_arm.h)
- [src/layer/arm/crop_arm.cpp](src/layer/arm/crop_arm.cpp)
- [src/layer/arm/interp_arm.cpp](src/layer/arm/interp_arm.cpp)
- [src/layer/arm/interp_arm.h](src/layer/arm/interp_arm.h)
- [src/layer/arm/interp_bicubic.h](src/layer/arm/interp_bicubic.h)
- [src/layer/arm/interp_bicubic_fp16s.h](src/layer/arm/interp_bicubic_fp16s.h)
- [src/layer/arm/reshape_arm.cpp](src/layer/arm/reshape_arm.cpp)
- [src/layer/arm/reshape_arm.h](src/layer/arm/reshape_arm.h)
- [src/layer/arm/slice_arm.cpp](src/layer/arm/slice_arm.cpp)
- [src/layer/arm/slice_arm.h](src/layer/arm/slice_arm.h)
- [src/layer/crop.cpp](src/layer/crop.cpp)
- [src/layer/crop.h](src/layer/crop.h)
- [src/layer/expanddims.cpp](src/layer/expanddims.cpp)
- [src/layer/expanddims.h](src/layer/expanddims.h)
- [src/layer/interp.cpp](src/layer/interp.cpp)
- [src/layer/interp.h](src/layer/interp.h)
- [src/layer/loongarch/slice_loongarch.cpp](src/layer/loongarch/slice_loongarch.cpp)
- [src/layer/mips/interp_bicubic.h](src/layer/mips/interp_bicubic.h)
- [src/layer/mips/interp_mips.cpp](src/layer/mips/interp_mips.cpp)
- [src/layer/mips/slice_mips.cpp](src/layer/mips/slice_mips.cpp)
- [src/layer/reshape.cpp](src/layer/reshape.cpp)
- [src/layer/reshape.h](src/layer/reshape.h)
- [src/layer/riscv/interp_bicubic.h](src/layer/riscv/interp_bicubic.h)
- [src/layer/riscv/interp_bicubic_fp16s.h](src/layer/riscv/interp_bicubic_fp16s.h)
- [src/layer/riscv/interp_riscv.cpp](src/layer/riscv/interp_riscv.cpp)
- [src/layer/shufflechannel.cpp](src/layer/shufflechannel.cpp)
- [src/layer/shufflechannel.h](src/layer/shufflechannel.h)
- [src/layer/slice.cpp](src/layer/slice.cpp)
- [src/layer/slice.h](src/layer/slice.h)
- [src/layer/squeeze.cpp](src/layer/squeeze.cpp)
- [src/layer/squeeze.h](src/layer/squeeze.h)
- [src/layer/tile.h](src/layer/tile.h)
- [src/layer/vulkan/concat_vulkan.h](src/layer/vulkan/concat_vulkan.h)
- [src/layer/vulkan/crop_vulkan.cpp](src/layer/vulkan/crop_vulkan.cpp)
- [src/layer/vulkan/crop_vulkan.h](src/layer/vulkan/crop_vulkan.h)
- [src/layer/vulkan/interp_vulkan.cpp](src/layer/vulkan/interp_vulkan.cpp)
- [src/layer/vulkan/interp_vulkan.h](src/layer/vulkan/interp_vulkan.h)
- [src/layer/vulkan/lrn_vulkan.cpp](src/layer/vulkan/lrn_vulkan.cpp)
- [src/layer/vulkan/reshape_vulkan.h](src/layer/vulkan/reshape_vulkan.h)
- [src/layer/vulkan/shader/crop.comp](src/layer/vulkan/shader/crop.comp)
- [src/layer/vulkan/shader/crop_pack1to4.comp](src/layer/vulkan/shader/crop_pack1to4.comp)
- [src/layer/vulkan/shader/crop_pack4.comp](src/layer/vulkan/shader/crop_pack4.comp)
- [src/layer/vulkan/shader/crop_pack4to1.comp](src/layer/vulkan/shader/crop_pack4to1.comp)
- [src/layer/vulkan/shader/interp.comp](src/layer/vulkan/shader/interp.comp)
- [src/layer/vulkan/shader/interp_bicubic.comp](src/layer/vulkan/shader/interp_bicubic.comp)
- [src/layer/vulkan/shader/interp_bicubic_coeffs.comp](src/layer/vulkan/shader/interp_bicubic_coeffs.comp)
- [src/layer/vulkan/shader/interp_bicubic_pack4.comp](src/layer/vulkan/shader/interp_bicubic_pack4.comp)
- [src/layer/vulkan/shader/interp_pack4.comp](src/layer/vulkan/shader/interp_pack4.comp)
- [src/layer/vulkan/shader/reshape.comp](src/layer/vulkan/shader/reshape.comp)
- [src/layer/vulkan/shader/reshape_pack1to4.comp](src/layer/vulkan/shader/reshape_pack1to4.comp)
- [src/layer/vulkan/shader/reshape_pack4.comp](src/layer/vulkan/shader/reshape_pack4.comp)
- [src/layer/vulkan/shader/reshape_pack4to1.comp](src/layer/vulkan/shader/reshape_pack4to1.comp)
- [src/layer/vulkan/shader/shufflechannel.comp](src/layer/vulkan/shader/shufflechannel.comp)
- [src/layer/vulkan/shader/shufflechannel_pack4.comp](src/layer/vulkan/shader/shufflechannel_pack4.comp)
- [src/layer/vulkan/shufflechannel_vulkan.cpp](src/layer/vulkan/shufflechannel_vulkan.cpp)
- [src/layer/vulkan/softmax_vulkan.cpp](src/layer/vulkan/softmax_vulkan.cpp)
- [src/layer/x86/concat_x86.cpp](src/layer/x86/concat_x86.cpp)
- [src/layer/x86/concat_x86.h](src/layer/x86/concat_x86.h)
- [src/layer/x86/crop_x86.cpp](src/layer/x86/crop_x86.cpp)
- [src/layer/x86/crop_x86.h](src/layer/x86/crop_x86.h)
- [src/layer/x86/flatten_x86.cpp](src/layer/x86/flatten_x86.cpp)
- [src/layer/x86/flatten_x86.h](src/layer/x86/flatten_x86.h)
- [src/layer/x86/interp_bf16s.h](src/layer/x86/interp_bf16s.h)
- [src/layer/x86/interp_bicubic.h](src/layer/x86/interp_bicubic.h)
- [src/layer/x86/interp_bicubic_pack16.h](src/layer/x86/interp_bicubic_pack16.h)
- [src/layer/x86/interp_bicubic_pack4.h](src/layer/x86/interp_bicubic_pack4.h)
- [src/layer/x86/interp_bicubic_pack8.h](src/layer/x86/interp_bicubic_pack8.h)
- [src/layer/x86/interp_bilinear.h](src/layer/x86/interp_bilinear.h)
- [src/layer/x86/interp_bilinear_pack16.h](src/layer/x86/interp_bilinear_pack16.h)
- [src/layer/x86/interp_bilinear_pack4.h](src/layer/x86/interp_bilinear_pack4.h)
- [src/layer/x86/interp_bilinear_pack8.h](src/layer/x86/interp_bilinear_pack8.h)
- [src/layer/x86/interp_x86.cpp](src/layer/x86/interp_x86.cpp)
- [src/layer/x86/interp_x86.h](src/layer/x86/interp_x86.h)
- [src/layer/x86/interp_x86_avx2.cpp](src/layer/x86/interp_x86_avx2.cpp)
- [src/layer/x86/interp_x86_avx512bf16.cpp](src/layer/x86/interp_x86_avx512bf16.cpp)
- [src/layer/x86/packing_x86.cpp](src/layer/x86/packing_x86.cpp)
- [src/layer/x86/packing_x86.h](src/layer/x86/packing_x86.h)
- [src/layer/x86/padding_pack16_bf16s_fp16s.h](src/layer/x86/padding_pack16_bf16s_fp16s.h)
- [src/layer/x86/padding_pack4_bf16s_fp16s.h](src/layer/x86/padding_pack4_bf16s_fp16s.h)
- [src/layer/x86/padding_pack8_bf16s_fp16s.h](src/layer/x86/padding_pack8_bf16s_fp16s.h)
- [src/layer/x86/padding_x86.cpp](src/layer/x86/padding_x86.cpp)
- [src/layer/x86/padding_x86.h](src/layer/x86/padding_x86.h)
- [src/layer/x86/reshape_x86.cpp](src/layer/x86/reshape_x86.cpp)
- [src/layer/x86/reshape_x86.h](src/layer/x86/reshape_x86.h)
- [src/layer/x86/slice_x86.cpp](src/layer/x86/slice_x86.cpp)
- [src/layer/x86/slice_x86.h](src/layer/x86/slice_x86.h)
- [tests/test_copyto_1.cpp](tests/test_copyto_1.cpp)
- [tests/test_crop.cpp](tests/test_crop.cpp)
- [tests/test_crop_1.cpp](tests/test_crop_1.cpp)
- [tests/test_expanddims.cpp](tests/test_expanddims.cpp)
- [tests/test_interp.cpp](tests/test_interp.cpp)
- [tests/test_reshape.cpp](tests/test_reshape.cpp)
- [tests/test_slice_oom.cpp](tests/test_slice_oom.cpp)
- [tests/test_squeeze.cpp](tests/test_squeeze.cpp)
- [tests/test_tile.cpp](tests/test_tile.cpp)
- [tools/pnnx/src/pass_ncnn/convert_torch_tensor_split.cpp](tools/pnnx/src/pass_ncnn/convert_torch_tensor_split.cpp)
- [tools/pnnx/src/pass_ncnn/torch_squeeze.cpp](tools/pnnx/src/pass_ncnn/torch_squeeze.cpp)
- [tools/pnnx/src/pass_ncnn/torch_unsqueeze.cpp](tools/pnnx/src/pass_ncnn/torch_unsqueeze.cpp)
- [tools/pnnx/tests/ncnn/test_F_interpolate.py](tools/pnnx/tests/ncnn/test_F_interpolate.py)
- [tools/pnnx/tests/ncnn/test_F_upsample.py](tools/pnnx/tests/ncnn/test_F_upsample.py)
- [tools/pnnx/tests/ncnn/test_F_upsample_nearest.py](tools/pnnx/tests/ncnn/test_F_upsample_nearest.py)
- [tools/pnnx/tests/ncnn/test_Tensor_repeat.py](tools/pnnx/tests/ncnn/test_Tensor_repeat.py)
- [tools/pnnx/tests/ncnn/test_nn_UpsamplingNearest2d.py](tools/pnnx/tests/ncnn/test_nn_UpsamplingNearest2d.py)
- [tools/pnnx/tests/ncnn/test_torch_squeeze.py](tools/pnnx/tests/ncnn/test_torch_squeeze.py)
- [tools/pnnx/tests/ncnn/test_torch_unsqueeze.py](tools/pnnx/tests/ncnn/test_torch_unsqueeze.py)

</details>



This page documents the `Reshape`, `Crop`, `Interp`, and related tensor manipulation layer implementations in ncnn. These layers perform tensor shape transformation, sub-tensor extraction, and spatial resampling. For documentation of the `Mat` data structure and its fields (`w`, `h`, `d`, `c`, `elempack`, `cstep`) referenced throughout this page, see [2.3](). For Vulkan pipeline infrastructure referenced in the GPU backends, see [3.4]().

---

## Layer Class Hierarchy

The following diagram maps the layer names to their source files across all backends.

**Layer class hierarchy for Reshape, Crop, and Interp**

```mermaid
graph TD
    LayerBase["Layer<br/>(src/layer/layer.h)"]

    LayerBase --> Reshape["Reshape<br/>(src/layer/reshape.h)"]
    LayerBase --> Crop["Crop<br/>(src/layer/crop.h)"]
    LayerBase --> Interp["Interp<br/>(src/layer/interp.h)"]
    LayerBase --> Packing["Packing<br/>(src/layer/packing.h)"]
    LayerBase --> Concat["Concat<br/>(src/layer/concat.h)"]
    LayerBase --> Slice["Slice<br/>(src/layer/slice.h)"]
    LayerBase --> ShuffleChannel["ShuffleChannel<br/>(src/layer/shufflechannel.h)"]

    Reshape --> ReshapeARM["Reshape_arm<br/>(src/layer/arm/reshape_arm.cpp)"]
    Reshape --> ReshapeX86["Reshape_x86<br/>(src/layer/x86/reshape_x86.cpp)"]

    Crop --> CropARM["Crop_arm<br/>(src/layer/arm/crop_arm.cpp)"]
    Crop --> CropVK["Crop_vulkan<br/>(src/layer/vulkan/crop_vulkan.cpp)"]

    Interp --> InterpARM["Interp_arm<br/>(src/layer/arm/interp_arm.cpp)"]
    Interp --> InterpVK["Interp_vulkan<br/>(src/layer/vulkan/interp_vulkan.cpp)"]
    
    Packing --> PackingX86["Packing_x86<br/>(src/layer/x86/packing_x86.cpp)"]
    Concat --> ConcatX86["Concat_x86<br/>(src/layer/x86/concat_x86.cpp)"]
    Slice --> SliceARM["Slice_arm<br/>(src/layer/arm/slice_arm.cpp)"]
```

Sources: [src/layer/reshape.h:18-20](), [src/layer/crop.h:10-14](), [src/layer/interp.h:10-14](), [src/layer/arm/crop_arm.cpp:14-26](), [src/layer/vulkan/crop_vulkan.cpp:11-20](), [src/layer/arm/interp_arm.cpp:32-44](), [src/layer/x86/reshape_x86.cpp:18-27](), [src/layer/shufflechannel.h:10-14](), [src/layer/arm/slice_arm.cpp:10-22]()

---

## Reshape Layer

**Source:** `src/layer/reshape.h`, `src/layer/reshape.cpp`

`Reshape` reinterprets the shape of an input `Mat`. It attempts to avoid data copies when the packing layout is compatible, falling back to a flatten-then-repack path otherwise.

### Parameters

| Param ID | Field | Default | Description |
|---|---|---|---|
| 0 | `w` | -233 | Output width |
| 1 | `h` | -233 | Output height |
| 2 | `c` | -233 | Output channels |
| 11 | `d` | -233 | Output depth |
| 6 | `shape_expr` | `""` | Expression string for dynamic shapes |

### Implementation Details (x86)
In `Reshape_x86`, the layer handles different `ndim` (1 to 4). For `ndim=2`, it calculates `out_elempack` based on whether the height is divisible by 16, 8, or 4 for AVX-512, AVX, or SSE respectively [src/layer/x86/reshape_x86.cpp:84-91](). If the layout is compatible, it performs a zero-copy assignment [src/layer/x86/reshape_x86.cpp:95-99](). Otherwise, it flattens the input and uses optimized transpose kernels like `transpose16x16_ps` to repack data into the target `elempack` [src/layer/x86/reshape_x86.cpp:179-192]().

Sources: [src/layer/x86/reshape_x86.cpp:68-132](), [src/layer/reshape.cpp:1-50]()

---

## Crop Layer

**Source:** `src/layer/crop.h`, `src/layer/crop.cpp`

`Crop` extracts a contiguous sub-region from an input tensor. It supports fixed offsets, reference-blob-based cropping, and NumPy-style slicing.

### Parameters

| Param ID | Field | Default | Description |
|---|---|---|---|
| 0 | `woffset` | 0 | Width start offset |
| 1 | `hoffset` | 0 | Height start offset |
| 2 | `coffset` | 0 | Channel start offset |
| 3 | `outw` | 0 | Output width |
| 4 | `outh` | 0 | Output height |
| 5 | `outc` | 0 | Output channels |
| 9 | `starts` | `Mat()` | NumPy-style slice start indices |
| 10 | `ends` | `Mat()` | NumPy-style slice end indices |
| 13 | `doffset` | 0 | Depth start offset |
| 14 | `outd` | 0 | Output depth |

Sources: [src/layer/crop.cpp:16-33]()

### Operating Modes

The layer resolves the Region of Interest (ROI) using `resolve_crop_roi` or `eval_crop_expr` if expressions are provided [src/layer/crop.cpp:105-114](). 

- **Single Blob**: Uses parameters or expressions to define the crop area.
- **Two Blobs**: The second blob acts as a reference for the target shape [src/layer/crop.cpp:46-49]().

### Platform-Specific Implementations

- **`Crop_arm`**: Optimizes cropping for packed data (elempack 4 or 8). If offsets are aligned with the `elempack`, it uses NEON SIMD functions like `crop_pack8_neon` to copy memory [src/layer/arm/crop_arm.cpp:29-52](). It supports FP16 and BF16 storage modes [src/layer/arm/crop_arm.cpp:18-25]().
- **`Crop_vulkan`**: Implements cropping via compute shaders. It creates specialized pipelines for different packing transitions (`crop_pack1to4`, `crop_pack4to1`) [src/layer/vulkan/crop_vulkan.cpp:16-20](). It calculates `offset_elempack` to determine if a specialized packing shader is needed [src/layer/vulkan/crop_vulkan.cpp:129-140]().

Sources: [src/layer/arm/crop_arm.cpp:148-242](), [src/layer/vulkan/crop_vulkan.cpp:22-189]()

---

## Interp Layer

**Source:** `src/layer/interp.h`, `src/layer/interp.cpp`

`Interp` performs spatial resampling. It supports three interpolation algorithms: nearest (1), bilinear (2), and bicubic (3) [src/layer/interp.cpp:26-30]().

### Parameters

| Param ID | Field | Default | Description |
|---|---|---|---|
| 0 | `resize_type` | 0 | 1=nearest, 2=bilinear, 3=bicubic |
| 1 | `height_scale` | 1.0 | Scale factor for height |
| 2 | `width_scale` | 1.0 | Scale factor for width |
| 3 | `output_height` | 0 | Absolute output height |
| 4 | `output_width` | 0 | Absolute output width |
| 6 | `align_corner` | 0 | Coordinate alignment mode |

Sources: [src/layer/interp.cpp:16-24]()

### Resize Algorithms

**Interp Data Flow and Implementation**

```mermaid
flowchart TD
    InputMat["Input Mat<br/>(bottom_blob)"] --> ParamCheck{"Check<br/>resize_type"}
    
    ParamCheck -->|"1"| Nearest["Nearest Neighbor<br/>(Simple floor indexing)"]
    ParamCheck -->|"2"| Bilinear["Bilinear<br/>(linear_coeffs + resize_bilinear_image)"]
    ParamCheck -->|"3"| Bicubic["Bicubic<br/>(cubic_coeffs + resize_bicubic_image)"]

    Bilinear --> RowBuf["Row Buffer<br/>(Reuse horizontal resampled rows)"]
    Bicubic --> RowBuf4["4-Row Buffer<br/>(Horizontal bicubic sampling)"]
    
    RowBuf --> OutputMat["Output Mat<br/>(top_blob)"]
    RowBuf4 --> OutputMat
    Nearest --> OutputMat
```

#### Bilinear Interpolation
The CPU implementation in `interp.cpp` uses `linear_coeffs` to precompute horizontal/vertical offsets and alpha/beta weights [src/layer/interp.cpp:56-91](). `resize_bilinear_image` employs a two-row buffer (`rowsbuf0`, `rowsbuf1`) to reuse horizontally resampled data, significantly reducing computation when moving vertically [src/layer/interp.cpp:99-110]().

#### Bicubic Interpolation
Uses a 4x4 pixel neighborhood. `cubic_coeffs` calculates weights based on a cubic convolution kernel [src/layer/interp.cpp:179-192](). The image resizer `resize_bicubic_image` manages four row buffers to store intermediate horizontal results [src/layer/interp.cpp:258-266]().

### Platform-Specific Optimizations
- **`Interp_arm`**: Accelerates bilinear and bicubic sampling using NEON. For `elempack=4`, it uses `vmulq_lane_f32` and `vmlaq_lane_f32` to apply weights to vector registers [src/layer/arm/interp_arm.cpp:182-184](). It also supports FP16 and BF16 arithmetic/storage paths [src/layer/arm/interp_arm.cpp:55-67]().
- **`Interp_vulkan`**: Offloads interpolation to GPU. For bicubic, it uses separate pipelines for precomputing coefficients (`pipeline_interp_bicubic_coeffs_x/y`) and the main interpolation pass [src/layer/vulkan/interp_vulkan.cpp:18-21]().

Sources: [src/layer/interp.cpp:93-177](), [src/layer/arm/interp_arm.cpp:157-233](), [src/layer/vulkan/interp_vulkan.cpp:76-156]()

---

## Slice and Concat Layers

### Slice Layer (ARM)
**Source:** `src/layer/arm/slice_arm.cpp`
The `Slice` layer divides a tensor into multiple sub-tensors along a specified axis. The ARM implementation supports `elempack` transitions, calculating an `out_elempack` (1 or 4) for each slice based on alignment [src/layer/arm/slice_arm.cpp:76-82](). If the input `elempack` exceeds the required output packing, it uses `convert_packing` to adjust the layout [src/layer/arm/slice_arm.cpp:157-161]().

### Concat Layer (x86)
**Source:** `src/layer/x86/concat_x86.cpp`
`Concat` joins multiple tensors along a specified axis. The x86 implementation determines the optimal `out_elempack` based on the total dimension along the concatenation axis (supporting 4, 8, or 16 elements) [src/layer/x86/concat_x86.cpp:44-55](). It handles complex repacking, such as concatenating `elempack=16` inputs into `elempack=8` or `4` outputs via manual unrolling [src/layer/x86/concat_x86.cpp:128-154]().

Sources: [src/layer/arm/slice_arm.cpp:41-96](), [src/layer/x86/concat_x86.cpp:21-216]()

---

## ShuffleChannel Layer

**Source:** `src/layer/shufflechannel.cpp`

`ShuffleChannel` permutes the channels of a tensor, typically used in ShuffleNet architectures. It rearranges channels by treating them as a 2D matrix (groups x channels_per_group) and transposing it [src/layer/shufflechannel.cpp:35-36]().

### Implementation
The layer allocates a `top_blob` and performs a series of `memcpy` operations to move data from the source channel `src_q` to the destination channel `dst_q` [src/layer/shufflechannel.cpp:43-51]().

Sources: [src/layer/shufflechannel.cpp:22-54]()

---

## Packing Layer

**Source:** `src/layer/packing.h`, `src/layer/packing.cpp`

The `Packing` layer is responsible for converting between different `elempack` layouts (e.g., pack1 to pack4, pack8 to pack1). This is critical for moving between generic implementations and architecture-specific SIMD optimized paths.

### Data Repacking Logic
The layer creates a new `top_blob` with the requested `out_elempack`. It uses nested loops to map source elements to the target interleaved layout. For `dims=3`, it iterates through channels and spatial dimensions, performing `memcpy` for individual lanes.

Sources: [src/layer/packing.cpp:25-213]()

---

# Page: Image and Pixel Processing

# Image and Pixel Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/layer/arm/cast_arm.cpp](src/layer/arm/cast_arm.cpp)
- [src/layer/arm/cast_arm.h](src/layer/arm/cast_arm.h)
- [src/layer/cast.cpp](src/layer/cast.cpp)
- [src/layer/cast.h](src/layer/cast.h)
- [src/layer/riscv/clip_riscv.cpp](src/layer/riscv/clip_riscv.cpp)
- [src/layer/riscv/clip_riscv.h](src/layer/riscv/clip_riscv.h)
- [src/layer/roialign.cpp](src/layer/roialign.cpp)
- [src/layer/roialign.h](src/layer/roialign.h)
- [src/layer/vulkan/absval_vulkan.cpp](src/layer/vulkan/absval_vulkan.cpp)
- [src/layer/x86/roialign_x86.cpp](src/layer/x86/roialign_x86.cpp)
- [src/layer/x86/roialign_x86.h](src/layer/x86/roialign_x86.h)
- [src/mat.cpp](src/mat.cpp)
- [src/mat.h](src/mat.h)
- [src/mat_pixel.cpp](src/mat_pixel.cpp)
- [src/mat_pixel_affine.cpp](src/mat_pixel_affine.cpp)
- [src/mat_pixel_android.cpp](src/mat_pixel_android.cpp)
- [src/mat_pixel_drawing.cpp](src/mat_pixel_drawing.cpp)
- [src/mat_pixel_drawing_font.h](src/mat_pixel_drawing_font.h)
- [src/mat_pixel_resize.cpp](src/mat_pixel_resize.cpp)
- [src/simpleocv.cpp](src/simpleocv.cpp)
- [src/simpleocv.h](src/simpleocv.h)
- [src/stb_image.h](src/stb_image.h)
- [src/stb_image_write.h](src/stb_image_write.h)
- [tests/test_mat_pixel.cpp](tests/test_mat_pixel.cpp)
- [tests/test_mat_pixel_affine.cpp](tests/test_mat_pixel_affine.cpp)
- [tests/test_mat_pixel_resize.cpp](tests/test_mat_pixel_resize.cpp)
- [tests/test_roialign.cpp](tests/test_roialign.cpp)
- [toolchains/riscv32-unknown-elf.toolchain.cmake](toolchains/riscv32-unknown-elf.toolchain.cmake)
- [tools/plugin/ImageWatchNCNN.natvis](tools/plugin/ImageWatchNCNN.natvis)
- [tools/plugin/ImageWatchNNIE.natvis](tools/plugin/ImageWatchNNIE.natvis)
- [tools/plugin/README.md](tools/plugin/README.md)
- [tools/plugin/ncnn_snapshot.png](tools/plugin/ncnn_snapshot.png)
- [tools/plugin/nnie_snapshot.png](tools/plugin/nnie_snapshot.png)
- [tools/quantize/imreadwrite.cpp](tools/quantize/imreadwrite.cpp)
- [tools/quantize/imreadwrite.h](tools/quantize/imreadwrite.h)

</details>



## Overview

NCNN's pixel processing API converts raw image data between `unsigned char*` buffers and `Mat` tensors. The API is conditionally compiled via the `NCNN_PIXEL` macro and provides high-performance utilities for vision preprocessing.

- **Format conversion**: RGB/BGR/GRAY/RGBA/BGRA ↔ channel-separated `Mat` [src/mat_pixel.cpp:16-127]().
- **Resizing**: Bilinear interpolation via `resize_bilinear_c{1,2,3,4}()` [src/mat_pixel_resize.cpp:16-188]().
- **YUV conversion**: `yuv420sp2rgb()` and related functions for video frame preprocessing [src/mat.h:608-613]().
- **Transformations**: `kanna_rotate()`, `warpaffine_bilinear()` [src/mat.h:627-670]().
- **Drawing**: `draw_rectangle()`, `draw_circle()`, `draw_text()` [src/mat.h:672-722]().

All conversions produce `Mat` objects with `dims=3`, `elemsize=4u` (float32), and planar channel layout (CHW) optimized for neural network inference. SIMD implementations for ARM NEON, x86 SSE2, and other architectures accelerate these critical paths [src/mat_pixel.cpp:35-110]().

**Sources:** [src/mat.h:218-296](), [src/mat_pixel.cpp:1-127]()

---

## Pixel Format System

### PixelType Enumeration

NCNN defines pixel formats through the `PixelType` enum. It uses a bit-packing scheme where the lower 16 bits represent the format and the upper 16 bits represent a conversion target [src/mat.h:221-223]().

| Format | Value | Description |
|--------|-------|-------------|
| `PIXEL_RGB` | 1 | 24-bit RGB (3 channels) |
| `PIXEL_BGR` | 2 | 24-bit BGR (3 channels) |
| `PIXEL_GRAY` | 3 | 8-bit grayscale (1 channel) |
| `PIXEL_RGBA` | 4 | 32-bit RGBA (4 channels) |
| `PIXEL_BGRA` | 5 | 32-bit BGRA (4 channels) |

Conversion operations are encoded by combining source and destination formats:
`conversion_type = source_format | (destination_format << PIXEL_CONVERT_SHIFT)` [src/mat.h:221-223]().

**Sources:** [src/mat.h:219-255]()

### Pixel Format Conversion Matrix

**Diagram: PixelType Enumeration and Conversion Flow**

```mermaid
graph TB
    subgraph ["Single_Channel"]
        GRAY["PIXEL_GRAY=3<br/>1_channel"]
    end
    
    subgraph ["Three_Channel"]
        RGB["PIXEL_RGB=1<br/>3_channels"]
        BGR["PIXEL_BGR=2<br/>3_channels"]
    end
    
    subgraph ["Four_Channel"]
        RGBA["PIXEL_RGBA=4<br/>4_channels"]
        BGRA["PIXEL_BGRA=5<br/>4_channels"]
    end
    
    subgraph ["Mat_Output"]
        MatTensor["Mat<br/>dims=3<br/>elemsize=4u<br/>elempack=1<br/>data:_float*"]
    end
    
    GRAY -->|"from_gray()"| MatTensor
    GRAY -->|"PIXEL_GRAY2RGB"| RGB
    GRAY -->|"PIXEL_GRAY2BGR"| BGR
    
    RGB -->|"from_rgb()"| MatTensor
    RGB -->|"PIXEL_RGB2BGR<br/>from_rgb2bgr()"| BGR
    RGB -->|"PIXEL_RGB2GRAY<br/>from_rgb2gray()"| GRAY
    
    BGR -->|"from_rgb2bgr()"| MatTensor
    BGR -->|"PIXEL_BGR2RGB<br/>from_rgb2bgr()"| RGB
    BGR -->|"PIXEL_BGR2GRAY<br/>from_rgb2gray()"| GRAY
    
    RGBA -->|"from_rgba()"| MatTensor
    RGBA -->|"PIXEL_RGBA2BGRA"| BGRA
    
    BGRA -->|"from_rgba()"| MatTensor
    BGRA -->|"PIXEL_BGRA2RGBA"| RGBA
    
    MatTensor -->|"to_rgb()"| RGB
    MatTensor -->|"to_bgr2rgb()"| BGR
    MatTensor -->|"to_gray()"| GRAY
    MatTensor -->|"to_rgba()"| RGBA
```

**Sources:** [src/mat.h:219-255](), [src/mat_pixel.cpp:16-127]()

---

## Image Construction: from_pixels Family

### Basic Construction

The `Mat::from_pixels` static method converts raw interleaved pixel data (`unsigned char*`) to an ncnn `Mat` [src/mat.h:257](). 

**Conversion Logic:**
1. **Normalization**: Pixel bytes (uint8, 0-255) are cast to Float32 values [src/mat_pixel.cpp:113-115]().
2. **De-interleaving**: Interleaved HWC layout is transformed into planar CHW layout [src/mat_pixel.cpp:29-31]().
3. **SIMD Path**: On ARM NEON, `vld3_u8` or `vld4_u8` instructions are used to load and de-interleave pixels in a single operation [src/mat_pixel.cpp:46-56]().

**Sources:** [src/mat.h:257-263](), [src/mat_pixel.cpp:16-127]()

### Integrated Resize and ROI

To minimize memory overhead and CPU cycles, NCNN provides fused operations:
- `from_pixels_resize`: Combines format conversion and bilinear resizing [src/mat.h:261-263]().
- `from_pixels_roi`: Extracts a subregion (Region of Interest) during conversion [src/mat.h:265-267]().
- `from_pixels_roi_resize`: Performs cropping followed by resizing in a single pipeline [src/mat.h:269-271]().

**Sources:** [src/mat.h:261-271]()

### from_pixels Function Variants

**Diagram: Mat::from_pixels* Static Method Family**

```mermaid
graph LR
    subgraph ["Input_Sources"]
        RawPixels["unsigned_char*_pixels"]
        AndroidBmp["jobject_bitmap"]
    end
    
    subgraph ["Mat_Static_Methods"]
        Basic["Mat::from_pixels()<br/>mat.h:257"]
        Stride["Mat::from_pixels()<br/>stride_variant<br/>mat.h:259"]
        ROI["Mat::from_pixels_roi()<br/>mat.h:265"]
        Resize["Mat::from_pixels_resize()<br/>mat.h:261"]
        ROIResize["Mat::from_pixels_roi_resize()<br/>mat.h:269"]
        AndroidBasic["Mat::from_android_bitmap()<br/>mat_pixel_android.cpp:19"]
        AndroidResize["Mat::from_android_bitmap_resize()<br/>mat_pixel_android.cpp:58"]
    end
    
    subgraph ["Implementation_Functions"]
        FromRGB["from_rgb()<br/>mat_pixel.cpp:16"]
        FromGray["from_gray()<br/>mat_pixel.cpp:200"]
        ResizeBilinear["resize_bilinear_c{1,2,3,4}()<br/>mat_pixel_resize.cpp:190"]
    end
    
    subgraph ["Output"]
        MatOutput["Mat<br/>dims=3<br/>w_x_h_x_c<br/>elemsize=4u<br/>float*_data"]
    end
    
    RawPixels --> Basic
    RawPixels --> Stride
    RawPixels --> ROI
    RawPixels --> Resize
    AndroidBmp --> AndroidBasic
    AndroidBmp --> AndroidResize
    
    Basic --> FromRGB
    Basic --> FromGray
    Resize --> ResizeBilinear
    
    FromRGB --> MatOutput
    FromGray --> MatOutput
    ResizeBilinear --> MatOutput
```

**Sources:** [src/mat.h:257-295](), [src/mat_pixel.cpp:16-200](), [src/mat_pixel_android.cpp:19-173]()

---

## Image Export: to_pixels Family

### Basic Export

The `to_pixels` method converts planar `Mat` tensors back to interleaved raw pixel buffers [src/mat.h:273](). It uses `SATURATE_CAST_UCHAR` to clamp float values to the [0, 255] range and round them to the nearest integer [src/mat_pixel.cpp:147]().

**Sources:** [src/mat.h:273-276](), [src/mat_pixel.cpp:129-198]()

---

## Image Resizing Implementation

### Bilinear Interpolation Algorithm

NCNN implements bilinear image resizing with fixed-point arithmetic for speed and architecture-specific SIMD optimizations. The algorithm precomputes horizontal and vertical interpolation coefficients using 11-bit precision (`INTER_RESIZE_COEF_SCALE = 2048`) [src/mat_pixel_resize.cpp:226-283]().

**SIMD Optimizations:**
- **ARM NEON**: Uses `vqdmulhq_s16` for high-precision fixed-point multiplication and `vqrshrun_n_s16` for saturated rounding and narrowing [src/mat_pixel_resize.cpp:30-34]().
- **x86 SSE2**: Uses `_mm_mulhi_epi16` and `_mm_packus_epi16` to process 16 pixels at a time [src/mat_pixel_resize.cpp:71-80]().

**Sources:** [src/mat_pixel_resize.cpp:16-374]()

---

## Image Transformations

### Rotation: kanna_rotate

The `kanna_rotate` functions perform 90/180/270 degree rotations and mirroring [src/mat.h:627-650](). These are often used to handle EXIF orientation tags from mobile cameras.

### Affine Transformations

NCNN supports general affine transformations via `warpaffine_bilinear` [src/mat.h:652-670]().
- `get_rotation_matrix`: Computes the 2x3 matrix for combined rotation and scaling [src/mat_pixel_affine.cpp:15-27]().
- `get_affine_transform`: Solves for the 2x3 matrix using least squares from point correspondences [src/mat_pixel_affine.cpp:29-121]().
- `invert_affine_transform`: Inverts the 2x3 transformation matrix [src/mat_pixel_affine.cpp:123-141]().

**Sources:** [src/mat_pixel_affine.cpp:15-141](), [src/mat.h:652-670]()

---

## Drawing and Visualization

NCNN provides basic drawing utilities directly on pixel buffers:
- **Primitives**: `draw_rectangle`, `draw_circle`, `draw_line` [src/mat.h:672-708]().
- **Text**: `draw_text` using an internal 10x40 monospace font bitmap [src/mat.h:709-722](), [src/mat_pixel_drawing_font.h:1-9500]().
- **Color**: Colors are passed as `unsigned int` values, typically encoded as 0xRRGGBB or 0xAABBGGRR depending on the target pixel format [src/mat_pixel_drawing.cpp:25-2500]().

**Sources:** [src/mat.h:672-722](), [src/mat_pixel_drawing.cpp:1-2500]()

---

## SimpleOCV: Minimal OpenCV Interface

For users familiar with OpenCV, NCNN includes `simpleocv.h`, a lightweight header-only replacement for common OpenCV functions. It uses `stb_image` and `stb_image_write` as backends for image I/O [src/simpleocv.cpp:10-22]().

- **I/O**: `cv::imread`, `cv::imwrite`, `cv::imdecode` [src/simpleocv.cpp:26-214]().
- **Processing**: `cv::resize`, `cv::cvtColor` [src/simpleocv.cpp:304-450]().
- **Structures**: `cv::Mat`, `cv::Point`, `cv::Rect`, `cv::Scalar` [src/simpleocv.h:46-234]().

**Sources:** [src/simpleocv.h:1-342](), [src/simpleocv.cpp:1-450]()

---

## Type Conversion and Precision Casting

### Precision Casting Functions

Low-level functions for converting between floating-point formats are available in `mat.h`:
- **Float16**: `float32_to_float16` and `float16_to_float32` [src/mat.h:726-729]().
- **BFloat16**: `float32_to_bfloat16` (truncation) and `bfloat16_to_float32` [src/mat.h:731-753]().

### Cast Layer

The `Cast` layer provides a high-level interface for tensor type conversion during inference [src/layer/cast.h:11-29](). 
- `Cast_arm`: Optimized implementation for ARM using NEON intrinsics to convert between FP32, FP16, and BF16 [src/layer/arm/cast_arm.cpp:92-127]().

**Diagram: Precision Casting Functions and Cast Layer**

```mermaid
graph TB
    subgraph ["Numeric_Types"]
        FP32["float32<br/>type_to=1"]
        FP16["float16<br/>type_to=2"]
        BF16["bfloat16<br/>type_to=4"]
        INT8["int8<br/>type_to=3"]
    end
    
    subgraph ["Conversion_Functions"]
        F32toF16["float32_to_float16()<br/>mat.h:727"]
        F16toF32["float16_to_float32()<br/>mat.h:729"]
        F32toBF16["float32_to_bfloat16()<br/>mat.h:731"]
        BF16toF32["bfloat16_to_float32()<br/>mat.h:743"]
    end
    
    subgraph ["Cast_Layer"]
        CastBase["Cast::forward()<br/>cast.cpp:40"]
        CastARM["Cast_arm::forward()<br/>cast_arm.cpp:28"]
    end
    
    FP32 -->|"F32toF16"| FP16
    FP16 -->|"F16toF32"| FP32
    FP32 -->|"F32toBF16"| BF16
    BF16 -->|"BF16toF32"| FP32
    INT8 -->|"(float)ptr[i]"| FP32
    
    CastBase --> CastARM
```

**Sources:** [src/mat.h:726-753](), [src/layer/cast.h:11-29](), [src/layer/cast.cpp:40-177](), [src/layer/arm/cast_arm.cpp:28-128]()

---

# Page: Platform-Specific Optimizations

# Platform-Specific Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.h](src/net.h)
- [src/platform.h.in](src/platform.h.in)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



ncnn achieves high-performance inference across diverse CPU architectures through a multi-layered optimization strategy. This involves build-time Instruction Set Architecture (ISA) selection, runtime CPU feature detection, SIMD vectorization via element packing, and architecture-specific kernel implementations. The framework supports ARM (NEON, FP16, DotProd, SVE), x86 (SSE2, AVX, AVX2, AVX-512), RISC-V (RVV), LoongArch (LSX, LASX), and MIPS (MSA) with precision modes ranging from INT8 to FP32.

**Architecture Coverage**

| Architecture | ISA Extensions | Build Flags | Runtime Detection |
|--------------|----------------|-------------|-------------------|
| ARM (32-bit) | NEON, VFPv4 | `NCNN_VFPV4` | `cpu_support_arm_neon()` |
| ARM (64-bit) | NEON, FP16, DotProd, I8MM, SVE | `NCNN_ARM82`, `NCNN_ARM86SVE` | `cpu_support_arm_asimdhp()` |
| x86/x86_64 | SSE2, AVX, AVX2, AVX-512, VNNI | `NCNN_AVX2`, `NCNN_AVX512` | `cpu_support_x86_avx512()` |
| RISC-V | RVV, ZFH, ZVFH | `NCNN_RVV`, `NCNN_ZVFH` | `cpu_support_riscv_zvfh()` |
| LoongArch | LSX, LASX | `NCNN_LSX`, `NCNN_LASX` | `cpu_support_loongarch_lasx()` |

For detailed information about specific topics:
- Runtime CPU feature detection and layer registry dispatch: see page [Runtime CPU Detection and Dispatch](#5.1)
- ARM NEON-specific optimizations and kernels: see page [ARM NEON Optimizations](#5.2)
- x86 SIMD-specific optimizations (SSE/AVX): see page [x86 SIMD Optimizations](#5.3)
- INT8 quantization and precision modes: see page [INT8 Quantization and Precision Modes](#5.4)
- RISC-V and other architecture backends: see page [RISC-V and Other Architecture Backends](#5.5)

Sources: [src/cpu.cpp:190-257](), [src/cpu.h:43-120](), [src/platform.h.in:27-60]()

## Runtime CPU Detection System

ncnn performs runtime CPU feature detection during initialization to enable optimal architecture-specific code paths even when a single binary is distributed across different hardware generations. The detection system queries hardware capabilities through platform-specific APIs and sets global flags that control layer dispatch.

Title: CPU Feature Detection and Export
```mermaid
graph TB
    ["ncnn::Net"] -- "initialization" --> DetectArch{"Detect Architecture<br/>NCNN_TARGET_ARCH"}
    
    DetectArch -- "ARM" --> ARMDetect["ARM CPU Detection<br/>getauxval() / sysctl"]
    DetectArch -- "x86" --> x86Detect["x86 CPU Detection<br/>__cpuid()"]
    DetectArch -- "RISC-V" --> RISCVDetect["RISC-V Detection<br/>ruapu library"]
    
    ARMDetect --> ARMCaps["g_hwcaps, g_hwcaps2<br/>HWCAP_ASIMD<br/>HWCAP_ASIMDHP<br/>HWCAP_SVE"]
    
    x86Detect --> x86Caps["g_cpu_support_x86_*<br/>g_cpu_support_x86_avx<br/>g_cpu_support_x86_avx2<br/>g_cpu_support_x86_avx512"]
    
    RISCVDetect --> RISCVCaps["g_cpu_support_riscv_*<br/>g_cpu_support_riscv_zfh<br/>g_cpu_support_riscv_zvfh"]
    
    ARMCaps --> Export["Exported API Functions<br/>cpu_support_arm_neon()<br/>cpu_support_arm_asimdhp()"]
    
    x86Caps --> Export
    RISCVCaps --> Export
    
    Export --> LayerCreate["Layer::create_pipeline(opt)<br/>Select ISA variant"]
```

**CPU Feature Detection Implementation**

The detection system uses platform-specific mechanisms to query hardware capabilities:

| Platform | Detection Method | Files | Key Functions |
|----------|------------------|-------|---------------|
| Linux/Android ARM | `/proc/self/auxv` parsing, `getauxval()` | [src/cpu.cpp:44-61]() | `getauxval()` |
| Apple ARM | `sysctlbyname()` queries | [src/cpu.cpp:63-134]() | `sysctlbyname()` |
| Windows ARM/RISC-V | `ruapu` library | [src/cpu.cpp:140-143]() | `ruapu` implementation |
| x86/x86_64 | `cpuid` instruction | [src/cpu.cpp:25-33]() | `__cpuid()`, `__get_cpuid()` |

Sources: [src/cpu.cpp:1-250](), [src/cpu.h:1-154]()

## Multi-ISA Layer Architecture

ncnn implements a hierarchy for layers: generic base classes, architecture-specific subclasses (e.g., `_arm`, `_x86`), and ISA-variant specializations. The layer registry performs runtime dispatch to select the most optimized implementation available for the detected CPU features.

Title: Layer Class Hierarchy and Registry Dispatch
```mermaid
graph TB
    subgraph "Layer Registry System"
        ["layer_registry.h.in"] --> CreateLayer["create_layer_cpu()"]
    end
    
    subgraph "Generic Base Classes"
        Convolution["class Convolution<br/>src/layer/convolution.cpp"]
        InnerProduct["class InnerProduct<br/>src/layer/innerproduct.cpp"]
    end
    
    subgraph "Architecture-Specific Subclasses"
        ConvARM["class Convolution_arm<br/>layer/arm/convolution_arm.cpp"]
        Convx86["class Convolution_x86<br/>layer/x86/convolution_x86.cpp"]
        
        ConvARM -- "inherits" --> Convolution
        Convx86 -- "inherits" --> Convolution
    end
    
    subgraph "ISA Variant Kernels"
        NEON["ARM NEON<br/>__ARM_NEON"]
        AVX512["x86 AVX-512<br/>__AVX512F__"]
    end
    
    CreateLayer -- "NCNN_TARGET_ARCH==arm" --> ConvARM
    CreateLayer -- "NCNN_TARGET_ARCH==x86" --> Convx86
    CreateLayer -- "Fallback" --> Convolution
```

Sources: [src/layer.cpp:199-315](), [src/layer_registry.h.in:1-10](), [cmake/ncnn_add_layer.cmake:82-130](), [src/CMakeLists.txt:53-57]()

## SIMD Vectorization and Element Packing

ncnn uses element packing (`elempack`) to process multiple channels simultaneously using SIMD instructions. This significantly improves memory bandwidth utilization and computational throughput by aligning data with vector register widths.

Title: Element Packing Strategy
```mermaid
graph LR
    subgraph "Packing Logic"
        Input["Input Channels<br/>C channels"]
        
        Pack1["elempack=1<br/>Scalar"]
        Pack4["elempack=4<br/>ARM NEON / SSE"]
        Pack8["elempack=8<br/>AVX"]
        Pack16["elempack=16<br/>AVX-512"]
        
        Decision{"Platform &<br/>Alignment"}
        
        Input --> Decision
        Decision --> Pack4
        Decision --> Pack8
        Decision --> Pack16
        Decision --> Pack1
    end
    
    subgraph "Memory Layout"
        CHW["CHW Layout<br/>elempack=1"]
        C4HW4["C4HW4 Layout<br/>elempack=4"]
    end
    
    Pack1 -.-> CHW
    Pack4 -.-> C4HW4
```

The packing strategy is determined during runtime based on the `Option` flags:
- **ARM**: Uses `elempack=4` for float32 or `elempack=8` for float16 when channels are aligned.
- **x86**: Selects between `elempack=4` (SSE), `8` (AVX), or `16` (AVX-512) depending on the available ISA.

Sources: [src/c_api.cpp:197-200](), [src/c_api.h:115](), [src/layer.cpp:19-27]()

## Precision Mode Support

ncnn supports various precision modes to balance performance and accuracy. Selection occurs via the `Option` class.

| Mode | Storage | Computation | Platform Support |
|------|---------|-------------|------------------|
| FP32 | 4-byte | float | All |
| FP16 Storage | 2-byte | float | ARM82, x86 F16C |
| FP16 Arithmetic | 2-byte | half | ARM82 native |
| BF16 | 2-byte | bfloat16 | ARM84, x86 AVX512BF16 |
| INT8 | 1-byte | int8 | ARM DotProd/I8MM, x86 VNNI |

**Precision Selection in Code**:
- `opt.use_int8_inference`: Enables the INT8 quantization pipeline [src/c_api.cpp:217-230]().
- `opt.use_fp16_storage`: Enables FP16 storage for weights and blobs [src/c_api.cpp:207-211]().
- `opt.use_bf16_storage`: Enables BF16 storage [src/c_api.cpp:237-240]().

Sources: [src/platform.h.in:58-59](), [src/c_api.h:52-77](), [src/CMakeLists.txt:91-92](), [src/option.cpp:20-50]()

## Kernel Selection Heuristics

ncnn employs heuristics to select the optimal algorithm (Direct, Winograd, or GEMM) based on layer parameters and hardware features.

Title: Algorithm Selection Flow
```mermaid
graph TD
    Start["Convolution Parameters"]
    
    Check3x3{"kernel=3x3<br/>stride=1?"}
    
    Check3x3 -- "Yes" --> CheckWinograd{"opt.use_winograd_convolution?"}
    CheckWinograd -- "Yes" --> Winograd["Winograd Algorithm"]
    
    Check3x3 -- "No" --> CheckSGEMM{"opt.use_sgemm_convolution?"}
    CheckWinograd -- "No" --> CheckSGEMM
    
    CheckSGEMM -- "Yes" --> SGEMM["Im2Col + GEMM"]
    
    CheckSGEMM -- "No" --> Direct["Direct Convolution"]
```

**Selection Logic**:
- **Winograd**: Optimized for 3x3s1 convolutions when `use_winograd_convolution` is enabled [src/c_api.cpp:187-190]().
- **SGEMM**: Preferred for large channel counts or when `use_sgemm_convolution` is explicitly set [src/c_api.cpp:192-195]().
- **Direct**: Standard sliding window approach, used as a fallback [src/layer.cpp:64-90]().

Sources: [src/c_api.cpp:187-195](), [src/c_api.h:49-50](), [src/layer.cpp:64-100]()

---

# Page: Runtime CPU Detection and Dispatch

# Runtime CPU Detection and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer/arm/arm_usability.h](src/layer/arm/arm_usability.h)
- [src/layer/arm/convolutiondepthwise_3x3_int8.h](src/layer/arm/convolutiondepthwise_3x3_int8.h)
- [src/layer/arm/quantize_arm.cpp](src/layer/arm/quantize_arm.cpp)
- [src/layer/arm/requantize_arm.cpp](src/layer/arm/requantize_arm.cpp)
- [src/layer/loongarch/convolution_loongarch.cpp](src/layer/loongarch/convolution_loongarch.cpp)
- [src/layer/loongarch/requantize_loongarch.cpp](src/layer/loongarch/requantize_loongarch.cpp)
- [src/layer/mips/requantize_mips.cpp](src/layer/mips/requantize_mips.cpp)
- [src/layer/requantize.cpp](src/layer/requantize.cpp)
- [src/layer/x86/convolution_3x3_int8.h](src/layer/x86/convolution_3x3_int8.h)
- [src/layer/x86/convolutiondepthwise_3x3_int8.h](src/layer/x86/convolutiondepthwise_3x3_int8.h)
- [src/layer/x86/quantize_x86.cpp](src/layer/x86/quantize_x86.cpp)
- [src/layer/x86/requantize_x86.cpp](src/layer/x86/requantize_x86.cpp)
- [src/layer/x86/x86_usability.h](src/layer/x86/x86_usability.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.h](src/net.h)
- [src/platform.h.in](src/platform.h.in)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



## Purpose and Scope

This page documents ncnn's runtime CPU feature detection and dynamic dispatch system. At startup, ncnn detects which CPU instruction set extensions (ISA) are available on the host processor and selects the most optimized layer implementations accordingly. This allows a single ncnn binary to run efficiently across different CPU architectures and feature levels without requiring separate builds for each ISA variant.

For details on specific optimizations for ARM and x86 platforms, see [ARM NEON Optimizations](5.2) and [x86 SIMD Optimizations](5.3). For quantized inference modes, see [INT8 Quantization and Precision Modes](5.4).

## Overview of Runtime CPU Dispatch

ncnn's runtime dispatch system operates through three main components:

1.  **CPU Feature Detection**: At library initialization, ncnn queries the operating system and hardware to determine available CPU features.
2.  **Layer Registry System**: Multiple layer implementation variants are compiled with different ISA flags and registered in separate arrays.
3.  **Dynamic Layer Creation**: When creating a layer, ncnn selects the most optimized variant based on detected CPU capabilities.

Title: "Runtime CPU Dispatch Flow"
```mermaid
graph TB
    Init["Library Initialization"]
    Detect["CPU Feature Detection<br/>cpu.cpp::cpu_support_*()"]
    Flags["Set Global Feature Flags<br/>g_cpu_support_*"]
    
    Load["Model Loading"]
    CreateLayer["Layer Creation Request"]
    Registry["Layer Registry Lookup<br/>layer.cpp::create_layer()"]
    Dispatch{"Runtime ISA<br/>Selection"}
    
    Variant1["Generic Implementation<br/>layer_registry[]"]
    Variant2["AVX Implementation<br/>layer_registry_avx[]"]
    Variant3["AVX512 Implementation<br/>layer_registry_avx512[]"]
    VariantARM["ARM NEON Implementation<br/>layer_registry_arch[]"]
    
    Init --> Detect
    Detect --> Flags
    
    Load --> CreateLayer
    CreateLayer --> Registry
    Registry --> Dispatch
    
    Dispatch -->|"!cpu_support_avx512"| Variant1
    Dispatch -->|"cpu_support_avx512"| Variant3
    Dispatch -->|"cpu_support_avx && !avx512"| Variant2
    Dispatch -->|"ARM with NEON"| VariantARM
```

Sources: [src/cpu.cpp:182-250](), [src/layer.cpp:143-200]()

## Build Configuration

### NCNN_RUNTIME_CPU Option

Runtime CPU dispatch is controlled by the `NCNN_RUNTIME_CPU` CMake option, which is enabled by default:

[CMakeLists.txt:84-84]()

When `NCNN_RUNTIME_CPU=ON`, ncnn compiles multiple ISA-specific versions of performance-critical layers. Each variant is compiled with appropriate compiler flags to enable specific instruction sets.

### Compilation of ISA Variants

The build system generates multiple layer source files with different ISA flags. The `ncnn_add_arch_opt_layer` macro creates ISA-specific variants by generating proxy source files that include the original headers but are compiled with specific flags:

[cmake/ncnn_add_layer.cmake:2-46]()

For x86 platforms, variants are generated for:
*   Generic (no special flags)
*   AVX: `layer_registry_avx[]`
*   FMA: `layer_registry_fma[]`
*   AVX512: `layer_registry_avx512[]`
*   AVX512_VNNI: `layer_registry_avx512_vnni[]`

For ARM platforms:
*   Generic
*   Architecture-specific: `layer_registry_arch[]` (NEON, dotprod, i8mm, SVE, etc.)

The layer source generation is automated through custom CMake commands that duplicate and rename layer implementations to avoid symbol collisions:

[cmake/ncnn_add_layer.cmake:11-27]()

Sources: [CMakeLists.txt:84-84](), [cmake/ncnn_add_layer.cmake:2-80](), [src/CMakeLists.txt:65-175]()

## CPU Feature Detection

### Platform-Specific Detection Methods

ncnn uses different methods to detect CPU capabilities depending on the platform:

| Platform | Method | Key Logic |
| :--- | :--- | :--- |
| **Linux/Android** | `getauxval()` or `/proc/self/auxv` | `get_elf_hwcap()` queries ELF auxiliary vectors |
| **Windows (ARM/RISC-V)** | `ruapu` library | Instruction probing with exception handling |
| **macOS/iOS** | `sysctlbyname()` | Queries `hw.cpufamily` and `hw.optional.arm.*` |
| **x86/x86_64** | CPUID instruction | `__cpuid()` and `_xgetbv()` for OS feature support |
| **RISC-V (Linux)** | `ruapu` or `getauxval` | Detection of `v` (vector) and `zfh` extensions |

Title: "Platform-Specific CPU Detection Methods"
```mermaid
graph TB
    subgraph "Linux/Android ARM"
        LinuxInit["get_elf_hwcap(AT_HWCAP)"]
        LinuxAuxv["/proc/self/auxv"]
        LinuxGetauxval["getauxval() dlsym"]
        LinuxFlags["HWCAP_ASIMD<br/>HWCAP_ASIMDHP<br/>HWCAP_ASIMDDP<br/>HWCAP2_I8MM"]
        
        LinuxInit --> LinuxGetauxval
        LinuxInit --> LinuxAuxv
        LinuxGetauxval --> LinuxFlags
        LinuxAuxv --> LinuxFlags
    end
    
    subgraph "Windows ARM / RISC-V"
        WinInit["ruapu_init()"]
        WinDetect["ruapu_supports()"]
        WinFlags["arm_neon<br/>arm_asimdhp<br/>riscv_v<br/>riscv_zfh"]
        
        WinInit --> WinDetect
        WinDetect --> WinFlags
    end
    
    subgraph "Apple Platforms"
        AppleInit["sysctlbyname()"]
        AppleFamily["hw.cpufamily"]
        AppleFeature["hw.optional.arm.*"]
        AppleFlags["CPUFAMILY_ARM_*<br/>hw.optional.arm.FEAT_*"]
        
        AppleInit --> AppleFamily
        AppleInit --> AppleFeature
        AppleFamily --> AppleFlags
        AppleFeature --> AppleFlags
    end
    
    subgraph "x86/x86_64"
        x86Init["__cpuid(1)"]
        x86Extended["__cpuid_count(7, 0)"]
        x86XCR["_xgetbv(0)"]
        x86Flags["AVX, FMA, F16C<br/>AVX2, AVX512<br/>AVX_VNNI"]
        
        x86Init --> x86Extended
        x86Init --> x86XCR
        x86Extended --> x86Flags
        x86XCR --> x86Flags
    end
```

Sources: [src/cpu.cpp:312-519](), [src/cpu.cpp:521-838](), [src/cpu.cpp:140-143]()

### Hardware Capability Queries

#### Linux/Android ARM Detection
On Linux and Android, ncnn reads hardware capabilities from the ELF auxiliary vector. The `get_elf_hwcap()` function first attempts to use `getauxval()` (available on Android API level 18+), then falls back to reading `/proc/self/auxv`:

[src/cpu.cpp:407-451]()

#### Apple Platform Detection
On macOS and iOS, ncnn queries CPU features through `sysctlbyname()`. It maps `hw.cpufamily` to specific chip generations like A14/M1 (`CPUFAMILY_ARM_FIRESTORM_ICESTORM`) or M4 (`CPUFAMILY_ARM_DONAN`):

[src/cpu.cpp:75-133](), [src/cpu.cpp:487-518]()

#### x86/x86_64 Detection
On x86 platforms, ncnn uses the CPUID instruction. It verifies OS support for AVX/AVX512 states using the `XGETBV` instruction to ensure the operating system can correctly save/restore extended registers:

[src/cpu.cpp:522-658]()

### Global Feature Flags

CPU detection results are stored in global static variables within `cpu.cpp`:

[src/cpu.cpp:182-250]()

For ARM platforms:
*   `g_cpu_support_arm_asimdhp`: FP16 arithmetic support.
*   `g_cpu_support_arm_asimddp`: Dot product support.
*   `g_cpu_support_arm_i8mm`: INT8 matrix multiply support.

For x86 platforms:
*   `g_cpu_support_x86_avx`, `g_cpu_support_x86_avx2`, `g_cpu_support_x86_avx512`.
*   `g_cpu_support_x86_avx512_vnni`, `g_cpu_support_x86_avx512_bf16`.

Sources: [src/cpu.cpp:182-250]()

## Layer Registry System

### Multiple Registry Arrays

ncnn maintains separate layer registry arrays for different ISA levels. These are defined in `layer_registry.h` (generated from `layer_registry.h.in`):

[src/layer_registry.h.in:1-34]()

The template generates:
*   `layer_registry[]`: Generic implementations.
*   `layer_registry_arch[]`: Architecture-specific (ARM NEON, RVV, etc.).
*   `layer_registry_avx[]`, `layer_registry_fma[]`, `layer_registry_avx512[]`: x86 ISA variants.

Each registry entry maps a layer type name (if `NCNN_STRING` is enabled) to its creator function:

[src/layer.cpp:143-157]()

### ISA-Specific Layer Variants

For each layer that benefits from ISA-specific optimization, the build system creates proxy source files. For example, a `Convolution` layer might have:
*   `convolution.cpp`: Generic C++ implementation.
*   `convolution_x86.cpp`: Base x86 SIMD implementation.
*   `convolution_x86_avx2.cpp`: Compiled with `-mavx2 -mfma`.
*   `convolution_x86_avx512.cpp`: Compiled with `-mavx512f ...`.

Sources: [src/layer.cpp:143-157](), [cmake/ncnn_add_layer.cmake:2-80]()

## Runtime Dispatch Mechanism

### Layer Creation Flow

When a layer is requested by index or name, ncnn selects the most optimized implementation through a prioritized dispatch logic. This is handled by `create_layer_cpu` which is called during network construction.

Title: "Layer Creation and ISA Dispatch"
```mermaid
graph TB
    CreateReq["create_layer_cpu(typeindex)"]
    CheckRuntime{"NCNN_RUNTIME_CPU?"}
    
    GenericPath["Use layer_registry[typeindex]"]
    RuntimePath["Runtime ISA Selection"]
    
    CheckAVX512{"cpu_support_x86_avx512()?"}
    CheckAVX2{"cpu_support_x86_avx2()?"}
    CheckARMArch{"Architecture-specific?"}
    
    RegAVX512["layer_registry_avx512[typeindex]"]
    RegAVX2["layer_registry_avx2[typeindex]"]
    RegArch["layer_registry_arch[typeindex]"]
    RegGeneric["layer_registry[typeindex]"]
    
    CreateLayer["layer_creator_func()"]
    Return["Return Layer*"]
    
    CreateReq --> CheckRuntime
    CheckRuntime -->|"OFF"| GenericPath
    CheckRuntime -->|"ON"| RuntimePath
    
    GenericPath --> RegGeneric
    
    RuntimePath --> CheckAVX512
    CheckAVX512 -->|"Yes (x86)"| RegAVX512
    CheckAVX512 -->|"No"| CheckAVX2
    CheckAVX2 -->|"Yes"| RegAVX2
    CheckAVX2 -->|"No"| CheckARMArch
    CheckARMArch -->|"Yes (ARM/RVV)"| RegArch
    CheckARMArch -->|"No"| RegGeneric
    
    RegAVX512 --> CreateLayer
    RegAVX2 --> CreateLayer
    RegArch --> CreateLayer
    RegGeneric --> CreateLayer
    
    CreateLayer --> Return
```

### ISA Selection Logic

The runtime dispatch logic is implemented in the `create_layer` functions in `layer.cpp`. The priority logic checks:
1.  **Compile-time support**: Is the ISA variant compiled into the binary (e.g., `#if NCNN_AVX512`)?
2.  **Runtime support**: Does the current CPU support the ISA (e.g., `if (ncnn::cpu_support_x86_avx512())`)?
3.  **Registry availability**: Is there a non-null creator function in the corresponding registry array for this layer type?

If all checks pass, the creator function from the highest-priority registry is called. Otherwise, it falls back to the next ISA or finally the generic `layer_registry`.

Sources: [src/layer.cpp:143-200](), [src/layer_registry.h.in:1-34]()

## Disabling Runtime CPU Dispatch

To build ncnn without runtime dispatch (e.g., for a specific embedded target with a known ISA), the `NCNN_RUNTIME_CPU` option can be disabled. This reduces binary size by only including one implementation variant:

```bash
cmake -DNCNN_RUNTIME_CPU=OFF -DNCNN_AVX2=ON ..
```

When `NCNN_RUNTIME_CPU` is `OFF`, ncnn uses the flags provided at compile time and only references the base `layer_registry`.

Sources: [CMakeLists.txt:84-84]()

---

# Page: ARM NEON Optimizations

# ARM NEON Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer-guide/kvcache.md](docs/developer-guide/kvcache.md)
- [src/layer/arm/arm_activation.h](src/layer/arm/arm_activation.h)
- [src/layer/arm/batchnorm_arm_asimdhp.cpp](src/layer/arm/batchnorm_arm_asimdhp.cpp)
- [src/layer/arm/binaryop_arm.cpp](src/layer/arm/binaryop_arm.cpp)
- [src/layer/arm/binaryop_arm.h](src/layer/arm/binaryop_arm.h)
- [src/layer/arm/binaryop_arm_asimdhp.cpp](src/layer/arm/binaryop_arm_asimdhp.cpp)
- [src/layer/arm/convolution_arm.cpp](src/layer/arm/convolution_arm.cpp)
- [src/layer/arm/convolution_arm.h](src/layer/arm/convolution_arm.h)
- [src/layer/arm/convolutiondepthwise_arm.cpp](src/layer/arm/convolutiondepthwise_arm.cpp)
- [src/layer/arm/convolutiondepthwise_arm.h](src/layer/arm/convolutiondepthwise_arm.h)
- [src/layer/arm/deconvolution_arm.cpp](src/layer/arm/deconvolution_arm.cpp)
- [src/layer/arm/deconvolutiondepthwise_arm.cpp](src/layer/arm/deconvolutiondepthwise_arm.cpp)
- [src/layer/arm/eltwise_arm.cpp](src/layer/arm/eltwise_arm.cpp)
- [src/layer/arm/eltwise_arm.h](src/layer/arm/eltwise_arm.h)
- [src/layer/arm/eltwise_arm_asimdhp.cpp](src/layer/arm/eltwise_arm_asimdhp.cpp)
- [src/layer/arm/innerproduct_arm.cpp](src/layer/arm/innerproduct_arm.cpp)
- [src/layer/arm/innerproduct_arm.h](src/layer/arm/innerproduct_arm.h)
- [src/layer/arm/multiheadattention_arm.cpp](src/layer/arm/multiheadattention_arm.cpp)
- [src/layer/arm/neon_mathfun.h](src/layer/arm/neon_mathfun.h)
- [src/layer/arm/neon_mathfun_fp16s.h](src/layer/arm/neon_mathfun_fp16s.h)
- [src/layer/arm/neon_mathfun_tanh.h](src/layer/arm/neon_mathfun_tanh.h)
- [src/layer/arm/pooling_arm_asimdhp.cpp](src/layer/arm/pooling_arm_asimdhp.cpp)
- [src/layer/arm/prelu_arm_asimdhp.cpp](src/layer/arm/prelu_arm_asimdhp.cpp)
- [src/layer/arm/quantize_arm_asimdhp.cpp](src/layer/arm/quantize_arm_asimdhp.cpp)
- [src/layer/arm/shufflechannel_arm.cpp](src/layer/arm/shufflechannel_arm.cpp)
- [src/layer/arm/shufflechannel_arm.h](src/layer/arm/shufflechannel_arm.h)
- [src/layer/arm/unaryop_arm.cpp](src/layer/arm/unaryop_arm.cpp)
- [src/layer/arm/unaryop_arm.h](src/layer/arm/unaryop_arm.h)
- [src/layer/convolution.cpp](src/layer/convolution.cpp)
- [src/layer/convolution.h](src/layer/convolution.h)
- [src/layer/convolutiondepthwise.cpp](src/layer/convolutiondepthwise.cpp)
- [src/layer/convolutiondepthwise.h](src/layer/convolutiondepthwise.h)
- [src/layer/deconvolution.cpp](src/layer/deconvolution.cpp)
- [src/layer/deconvolution.h](src/layer/deconvolution.h)
- [src/layer/deconvolutiondepthwise.cpp](src/layer/deconvolutiondepthwise.cpp)
- [src/layer/deconvolutiondepthwise.h](src/layer/deconvolutiondepthwise.h)
- [src/layer/innerproduct.cpp](src/layer/innerproduct.cpp)
- [src/layer/innerproduct.h](src/layer/innerproduct.h)
- [src/layer/loongarch/binaryop_loongarch.cpp](src/layer/loongarch/binaryop_loongarch.cpp)
- [src/layer/loongarch/eltwise_loongarch.cpp](src/layer/loongarch/eltwise_loongarch.cpp)
- [src/layer/mips/binaryop_mips.cpp](src/layer/mips/binaryop_mips.cpp)
- [src/layer/multiheadattention.cpp](src/layer/multiheadattention.cpp)
- [src/layer/multiheadattention.h](src/layer/multiheadattention.h)
- [src/layer/riscv/binaryop_riscv.cpp](src/layer/riscv/binaryop_riscv.cpp)
- [src/layer/riscv/binaryop_riscv.h](src/layer/riscv/binaryop_riscv.h)
- [src/layer/vulkan/multiheadattention_vulkan.cpp](src/layer/vulkan/multiheadattention_vulkan.cpp)
- [src/layer/vulkan/multiheadattention_vulkan.h](src/layer/vulkan/multiheadattention_vulkan.h)
- [src/layer/x86/binaryop_bf16s.h](src/layer/x86/binaryop_bf16s.h)
- [src/layer/x86/binaryop_functor.h](src/layer/x86/binaryop_functor.h)
- [src/layer/x86/binaryop_x86.cpp](src/layer/x86/binaryop_x86.cpp)
- [src/layer/x86/binaryop_x86.h](src/layer/x86/binaryop_x86.h)
- [src/layer/x86/binaryop_x86_avx512bf16.cpp](src/layer/x86/binaryop_x86_avx512bf16.cpp)
- [src/layer/x86/convolution_x86.cpp](src/layer/x86/convolution_x86.cpp)
- [src/layer/x86/convolutiondepthwise_x86.cpp](src/layer/x86/convolutiondepthwise_x86.cpp)
- [src/layer/x86/deconvolution_packed_bf16s.h](src/layer/x86/deconvolution_packed_bf16s.h)
- [src/layer/x86/deconvolution_x86.h](src/layer/x86/deconvolution_x86.h)
- [src/layer/x86/deconvolution_x86_avx512bf16.cpp](src/layer/x86/deconvolution_x86_avx512bf16.cpp)
- [src/layer/x86/multiheadattention_x86.cpp](src/layer/x86/multiheadattention_x86.cpp)
- [src/layer/x86/shufflechannel_x86.h](src/layer/x86/shufflechannel_x86.h)
- [tests/test_binaryop.cpp](tests/test_binaryop.cpp)
- [tests/test_binaryop_1.cpp](tests/test_binaryop_1.cpp)
- [tests/test_binaryop_2.cpp](tests/test_binaryop_2.cpp)
- [tests/test_binaryop_3.cpp](tests/test_binaryop_3.cpp)
- [tests/test_convolutiondepthwise_1.cpp](tests/test_convolutiondepthwise_1.cpp)
- [tests/test_eltwise.cpp](tests/test_eltwise.cpp)
- [tests/test_multiheadattention.cpp](tests/test_multiheadattention.cpp)
- [tests/test_multiheadattention_kvcache.cpp](tests/test_multiheadattention_kvcache.cpp)
- [tests/test_shufflechannel.cpp](tests/test_shufflechannel.cpp)
- [tests/test_unaryop.cpp](tests/test_unaryop.cpp)

</details>



## Purpose and Scope

This page documents the ARM NEON (Advanced SIMD) optimization layer in ncnn: the ARM-specific layer subclass hierarchy, the `pack4` and `pack8` channel-interleaving layouts, the `neon_mathfun.h` vectorized math library, key kernel implementations for convolution and element-wise operations, FP16/BF16/INT8 precision dispatch, and the distinction between AArch32 and AArch64 inline assembly paths.

For how ncnn detects ARM ISA extensions at runtime and selects the correct layer subclass, see [Runtime CPU Detection and Dispatch](5.1). For the `Mat` fields (`elempack`, `cstep`, `elembits`) that underpin packing, see [Mat and Tensor Data Structures](2.3). For the INT8 quantization pipeline (Quantize, Dequantize, Requantize layers), see [INT8 Quantization and Precision Modes](5.4).

---

## ARM Layer Class Architecture

All ARM-specific layers live in `src/layer/arm/`. Each class subclasses a generic base layer and overrides `create_pipeline` and `forward` to use NEON-accelerated kernels. The `create_pipeline` step repacks model weights into the layout that the selected kernel expects.

**ARM NEON Layer Class Hierarchy**

```mermaid
classDiagram
    class Convolution {
        <<base>>
    }
    class Convolution_arm {
        +create_pipeline(opt)
        +forward(bottom, top, opt)
        +forward_fp16s()
        +forward_fp16sa()
        +forward_bf16s()
        +forward_int8_arm()
        +weight_data_tm Mat
        +weight_winograd23_data Mat
        +weight_winograd43_data Mat
        +weight_winograd63_data Mat
        +activation Layer
        +convolution_dilation1 Layer
    }
    Convolution <|-- Convolution_arm

    class ConvolutionDepthWise {
        <<base>>
    }
    class ConvolutionDepthWise_arm {
        +create_pipeline(opt)
        +forward(bottom, top, opt)
        +forward_fp16s()
        +forward_fp16sa()
        +forward_bf16s()
        +forward_int8_arm()
        +create_group_ops(opt)
        +weight_data_tm Mat
        +activation Layer
        +group_ops vector~Layer*~
    }
    ConvolutionDepthWise <|-- ConvolutionDepthWise_arm

    class InnerProduct {
        <<base>>
    }
    class InnerProduct_arm {
        +create_pipeline(opt)
        +forward(bottom, top, opt)
        +forward_fp16s()
        +forward_bf16s()
        +forward_int8_arm()
        +weight_data_tm Mat
        +flatten Layer
    }
    InnerProduct <|-- InnerProduct_arm

    class DeconvolutionDepthWise {
        <<base>>
    }
    class DeconvolutionDepthWise_arm {
        +create_pipeline(opt)
        +forward(bottom, top, opt)
        +group_ops vector~Layer*~
        +weight_data_tm Mat
    }
    DeconvolutionDepthWise <|-- DeconvolutionDepthWise_arm
```

Sources: [src/layer/arm/convolution_arm.h:11-61](), [src/layer/arm/convolution_arm.cpp:64-80](), [src/layer/arm/convolutiondepthwise_arm.cpp:41-55](), [src/layer/arm/innerproduct_arm.cpp:19-33](), [src/layer/arm/deconvolutiondepthwise_arm.cpp:19-31]()

---

## Data Packing Layouts

ncnn stores channel data in an interleaved format so that a single NEON load instruction covers multiple channels for one spatial position. The `Mat::elempack` field records the pack factor. Weights in `create_pipeline` are repacked into the matching layout before inference begins.

| Layout | `elempack` | Element type | Memory arrangement |
|--------|-----------|-------------|-------------------|
| Standard (pack1) | 1 | `float` | One channel plane per `c` index; stride `cstep` floats between planes |
| pack4 | 4 | `float32x4_t` | 4 channels interleaved per spatial position; `c` dimension is `C/4` |
| pack8 | 8 | `float16x8_t` | 8 channels interleaved per spatial position; used with FP16 storage on ARMv8.2 |

**Pack4 Weight Transformation**

The `convolution_transform_kernel_packed_neon` function reorganizes weights from `kw-kh-inch-outch` to a packed format optimized for SIMD access.

```mermaid
graph LR
    subgraph "Source_Weights_pack1"
        W1["C_out_0_C_in_0"]
        W2["C_out_1_C_in_0"]
        W3["C_out_2_C_in_0"]
        W4["C_out_3_C_in_0"]
    end
    subgraph "Transformed_Weights_pack4"
        WT["Interleaved_C0_C3_for_C_in_0"]
    end
    W1 & W2 & W3 & W4 -->|"convolution_transform_kernel_packed_neon"| WT
```

Sources: [src/layer/arm/convolution_arm.cpp:82-116](), [src/layer/arm/innerproduct_arm.cpp:86-108](), [src/layer/arm/convolutiondepthwise_arm.cpp:118-125]()

---

## NEON Math Function Libraries

### neon_mathfun.h

Vectorized implementations of transcendental functions using NEON intrinsics are provided in `src/layer/arm/neon_mathfun.h` and specialized variants.

| Function | Operation | Header |
|----------|-----------|--------|
| `log_ps(x)` | Natural logarithm | [src/layer/arm/neon_mathfun.h]() |
| `exp_ps(x)` | Exponential | [src/layer/arm/neon_mathfun.h]() |
| `sin_ps(x)` | Sine | [src/layer/arm/neon_mathfun.h]() |
| `cos_ps(x)` | Cosine | [src/layer/arm/neon_mathfun.h]() |
| `tanh_ps(x)` | Hyperbolic tangent | [src/layer/arm/neon_mathfun_tanh.h]() |

The header defines portability macros for fused multiply-accumulate:
- `VFMAQ_F32(a, b, c)` maps to `vfmaq_f32(a, b, c)` on AArch64 and `vmlaq_f32(a, b, c)` on AArch32.

Sources: [src/layer/arm/unaryop_arm.cpp:9-12](), [src/layer/arm/unaryop_arm.cpp:210-256]()

---

## Convolution Kernels

### Specialized NEON Kernels

Specialized headers provide high-performance implementations for specific kernel sizes and strides, often using inline assembly for maximum throughput.

*   **convolution_3x3.h**: Implements 3x3 stride-1 and stride-2 convolution using NEON intrinsics and inline assembly. It loads kernel weights into `float32x4_t` registers and performs sliding window accumulation. [src/layer/arm/convolution_arm.cpp:22-51]()
*   **convolution_1x1.h**: Optimized 1x1 convolution. On AArch64, it uses assembly-optimized loops to maximize register utilization. [src/layer/arm/convolution_arm.cpp:20]()
*   **Winograd Convolution**: ncnn uses Winograd F(2,3), F(4,3), or F(6,3) transforms for 3x3s1 convolutions when input/output channel counts are sufficiently large (>= 8). [src/layer/arm/convolution_arm.cpp:205-221]()

### im2col + SGEMM

For cases where specialized kernels are not available or weights are too large for the cache, ncnn uses an optimized im2col followed by a GEMM kernel.
- **Cache Awareness**: `Convolution_arm` calculates `l2_cache_size_fp32` to decide if the kernel data should be treated as a matrix multiplication. [src/layer/arm/convolution_arm.cpp:223-225]()

Sources: [src/layer/arm/convolution_arm.cpp:28-30](), [src/layer/arm/convolution_arm.cpp:192-225]()

---

## InnerProduct Optimizations

The `InnerProduct_arm` implementation supports both standard GEMV (vector-matrix) and GEMM (matrix-matrix) paths.

**GEMM Path (M=h, K=num_input, N=num_output):**
When `bottom_blob.dims == 2`, it treats the input as a batch of vectors.
- **Vectorization**: If `elempack == 4` and `num_output_elempack == 4`, it uses 4 accumulators (`_sum0` to `_sum3`) to process 4 output channels simultaneously.
- **AArch64 specific**: Uses `vfmaq_laneq_f32` to broadcast weight lanes into a vector accumulator. [src/layer/arm/innerproduct_arm.cpp:217-221]()
- **AArch32 specific**: Uses `vmlaq_lane_f32` with `vget_low_f32`/`vget_high_f32`. [src/layer/arm/innerproduct_arm.cpp:223-227]()

Sources: [src/layer/arm/innerproduct_arm.cpp:167-243](), [src/layer/arm/innerproduct_arm.cpp:189-210]()

---

## Depthwise Convolution Kernels

`ConvolutionDepthWise_arm` handles depthwise (group == channels) and grouped convolutions.

**Depthwise Specific Optimization:**
- For kernel sizes 3x3 and 5x5, specialized assembly headers like `convolutiondepthwise_3x3.h` and `convolutiondepthwise_5x5.h` are included. [src/layer/arm/convolutiondepthwise_arm.cpp:18-39]()
- **Packing**: Supports `pack4` layout where 4 depthwise channels are processed in one NEON register. [src/layer/arm/convolutiondepthwise_arm.cpp:118-125]()
- **BF16 Support**: Specialized `pack4_bf16s` kernels are used when `opt.use_bf16_storage` is enabled. [src/layer/arm/convolutiondepthwise_arm.cpp:92-116]()

Sources: [src/layer/arm/convolutiondepthwise_arm.cpp:81-158]()

---

## Precision Paths and Dispatch

`Convolution_arm::create_pipeline` selects the optimal implementation based on `Option` flags and CPU support detected via `cpu.h`.

**Pipeline Selection Logic**

```mermaid
graph TD
    Start["Convolution_arm::create_pipeline"]
    Int8{"opt.use_int8_inference?"}
    Fp16{"opt.use_fp16_storage?"}
    Bf16{"opt.use_bf16_storage?"}
    Winograd{"opt.use_winograd_convolution?"}
    
    Start --> Int8
    Int8 -->|Yes| P_Int8["create_pipeline_int8_arm"]
    Int8 -->|No| Fp16
    Fp16 -->|Yes| P_Fp16["create_pipeline_fp16s"]
    Fp16 -->|No| Bf16
    Bf16 -->|Yes| P_Bf16["create_pipeline_bf16s"]
    Bf16 -->|No| Winograd
    Winograd -->|Yes| P_Wino["conv3x3s1_winograd_transform_kernel"]
    Winograd -->|No| P_Sgemm["im2col + SGEMM"]
```

Sources: [src/layer/arm/convolution_arm.cpp:118-221](), [src/layer/arm/innerproduct_arm.cpp:35-74](), [src/layer/arm/deconvolutiondepthwise_arm.cpp:33-50]()

---

## Big.LITTLE CPU Scheduling

ncnn manages power and performance on mobile SoCs by controlling thread affinity through the `Option` system and `cpu.h`.

- **PowerSave Modes**: The framework can prioritize "Big" cores (performance) or "Little" cores (efficiency) by binding threads to specific CPU clusters using `ncnn::set_cpu_powersave`.
- **Thread Count**: `nT = opt.num_threads` is used in `#pragma omp parallel for` throughout the ARM implementations to scale computation across available cores. [src/layer/arm/convolution_arm.cpp:124](), [src/layer/arm/innerproduct_arm.cpp:186]()
- **Runtime Feature Detection**: Architecture-specific extensions like ARMv8.2 FP16 (ASIMDHP) are detected at runtime via `cpu_support_arm_asimdhp()`. [src/layer/arm/convolution_arm.cpp:69]()

Sources: [src/layer/arm/convolution_arm.cpp:124](), [src/layer/arm/innerproduct_arm.cpp:186]()

---

## AArch32 vs AArch64 Inline Assembly

Most NEON kernels provide multiple variants to optimize for the available register set:

1. **AArch64 inline assembly** (`#if __aarch64__`): Uses 32 quad-word registers (v0–v31) and AArch64 mnemonics. [src/layer/arm/innerproduct_arm.cpp:217-221]()
2. **AArch32 inline assembly** (`#else`): Uses 16 quad-word registers (q0–q15) and AArch32 mnemonics. [src/layer/arm/innerproduct_arm.cpp:223-227]()
3. **C++ intrinsics fallback**: Portable `<arm_neon.h>` intrinsics used when `NCNN_GNU_INLINE_ASM` is not available or for simpler operations like `UnaryOp_arm`. [src/layer/arm/unaryop_arm.cpp:52-70]()

**UnaryOp Vectorization Example**
The `unary_op_inplace` template uses NEON intrinsics to process elements in blocks.

| Feature | AArch64 | AArch32 |
|---------|---------|---------|
| Registers | `v0.4s` - `v31.4s` | `q0` - `q15` |
| Math Ops | `vrndmq_f32` (floor) | `vcvtq_s32_f32` + mask |
| Intrinsics | `vsqrtq_f32` | `vrsqrteq_f32` + Newton-Raphson |

Sources: [src/layer/arm/unaryop_arm.cpp:52-70](), [src/layer/arm/unaryop_arm.cpp:120-127](), [src/layer/arm/innerproduct_arm.cpp:217-227]()

---

# Page: x86 SIMD Optimizations

# x86 SIMD Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-x64-sde.yml](.github/workflows/linux-x64-sde.yml)
- [src/layer/x86/avx512_mathfun.h](src/layer/x86/avx512_mathfun.h)
- [src/layer/x86/avx_mathfun.h](src/layer/x86/avx_mathfun.h)
- [src/layer/x86/dropout_x86.cpp](src/layer/x86/dropout_x86.cpp)
- [src/layer/x86/eltwise_x86.cpp](src/layer/x86/eltwise_x86.cpp)
- [src/layer/x86/erf_x86.cpp](src/layer/x86/erf_x86.cpp)
- [src/layer/x86/erf_x86.h](src/layer/x86/erf_x86.h)
- [src/layer/x86/gelu_x86.cpp](src/layer/x86/gelu_x86.cpp)
- [src/layer/x86/gelu_x86.h](src/layer/x86/gelu_x86.h)
- [src/layer/x86/hardsigmoid_x86.cpp](src/layer/x86/hardsigmoid_x86.cpp)
- [src/layer/x86/hardswish_x86.cpp](src/layer/x86/hardswish_x86.cpp)
- [src/layer/x86/innerproduct_bf16s.h](src/layer/x86/innerproduct_bf16s.h)
- [src/layer/x86/innerproduct_gemm_bf16s.h](src/layer/x86/innerproduct_gemm_bf16s.h)
- [src/layer/x86/innerproduct_x86.cpp](src/layer/x86/innerproduct_x86.cpp)
- [src/layer/x86/innerproduct_x86.h](src/layer/x86/innerproduct_x86.h)
- [src/layer/x86/innerproduct_x86_avx512bf16.cpp](src/layer/x86/innerproduct_x86_avx512bf16.cpp)
- [src/layer/x86/mish_x86.cpp](src/layer/x86/mish_x86.cpp)
- [src/layer/x86/sse_mathfun.h](src/layer/x86/sse_mathfun.h)
- [src/layer/x86/tanh_x86.cpp](src/layer/x86/tanh_x86.cpp)
- [src/layer/x86/unaryop_bf16s.h](src/layer/x86/unaryop_bf16s.h)
- [src/layer/x86/unaryop_functor.h](src/layer/x86/unaryop_functor.h)
- [src/layer/x86/unaryop_x86.cpp](src/layer/x86/unaryop_x86.cpp)
- [src/layer/x86/unaryop_x86.h](src/layer/x86/unaryop_x86.h)
- [src/layer/x86/unaryop_x86_avx512bf16.cpp](src/layer/x86/unaryop_x86_avx512bf16.cpp)
- [src/layer/x86/x86_activation.h](src/layer/x86/x86_activation.h)

</details>



This document describes ncnn's x86 Single Instruction Multiple Data (SIMD) optimizations for accelerating neural network inference on Intel and AMD processors. It covers the instruction set hierarchy, runtime CPU feature detection, element packing strategies, optimized layer implementations, and testing infrastructure.

For ARM NEON optimizations, see [5.2](). For runtime CPU detection across all architectures, see [5.1](). For INT8 quantization optimizations, see [5.4]().

---

## Instruction Set Support Hierarchy

ncnn supports multiple x86 SIMD instruction set levels, with each tier building upon the previous. The framework utilizes specialized intrinsics for floating-point and integer arithmetic across various vector widths.

| Instruction Set | First CPU Generation | Key Features | Element Pack Size |
|----------------|---------------------|--------------|-------------------|
| SSE2 | Pentium 4 (2001) | 128-bit registers, baseline x86-64 | pack4 (4×float32) |
| SSSE3 | Core 2 (2006) | Additional shuffle operations | pack4 |
| SSE4.1 | Penryn (2007) | Blend, dot product instructions | pack4 |
| AVX | Sandy Bridge (2011) | 256-bit registers, 3-operand syntax | pack8 (8×float32) |
| F16C | Ivy Bridge (2012) | FP16 conversion instructions | pack8 |
| FMA | Haswell (2013) | Fused multiply-add | pack8 |
| AVX2 | Haswell (2013) | 256-bit integer operations | pack8 |
| AVXVNNI | Alder Lake (2021) | AVX-VNNI INT8 dot products | pack8 |
| AVX512F | Knights Landing (2016) | 512-bit registers, foundation | pack16 (16×float32) |
| AVX512VNNI | Cascade Lake (2019) | INT8 VNNI in AVX512 | pack16 |
| AVX512BF16 | Cooper Lake (2020) | BF16 arithmetic | pack16 |
| AVX512FP16 | Sapphire Rapids (2023) | Native FP16 arithmetic | pack16 |

Sources: [src/layer/x86/unaryop_x86.cpp:9-22](), [src/layer/x86/innerproduct_x86.cpp:6-11](), [src/layer/x86/eltwise_x86.cpp:6-11]()

---

## Runtime CPU Detection and Dispatch

### CPU Feature Detection

ncnn performs runtime CPU feature detection through the `cpu_support_*` functions. At initialization, ncnn probes for available instruction sets using CPUID instructions.

**CPU Feature Detection Flow**
```mermaid
graph TB
    ["Init Application Startup"] --> ["CPUDetect get_cpu_info() in cpu.cpp"]
    ["CPUDetect get_cpu_info() in cpu.cpp"] --> ["CheckSSE2 cpu_support_x86_sse2()"]
    ["CPUDetect get_cpu_info() in cpu.cpp"] --> ["CheckAVX cpu_support_x86_avx()"]
    ["CPUDetect get_cpu_info() in cpu.cpp"] --> ["CheckAVX2 cpu_support_x86_avx2()"]
    ["CPUDetect get_cpu_info() in cpu.cpp"] --> ["CheckAVX512 cpu_support_x86_avx512()"]
    ["CPUDetect get_cpu_info() in cpu.cpp"] --> ["CheckVNNI cpu_support_x86_avx512vnni()"]
    ["CPUDetect get_cpu_info() in cpu.cpp"] --> ["CheckBF16 cpu_support_x86_avx512_bf16()"]
    
    ["CheckSSE2 cpu_support_x86_sse2()"] --> ["SetCPUFlags Set global CPU capability flags"]
    ["CheckAVX cpu_support_x86_avx()"] --> ["SetCPUFlags Set global CPU capability flags"]
    ["CheckAVX2 cpu_support_x86_avx2()"] --> ["SetCPUFlags Set global CPU capability flags"]
    ["CheckAVX512 cpu_support_x86_avx512()"] --> ["SetCPUFlags Set global CPU capability flags"]
    ["CheckVNNI cpu_support_x86_avx512vnni()"] --> ["SetCPUFlags Set global CPU capability flags"]
    ["CheckBF16 cpu_support_x86_avx512_bf16()"] --> ["SetCPUFlags Set global CPU capability flags"]
```

Sources: [src/layer/x86/unaryop_x86.cpp:203-205](), [src/layer/x86/innerproduct_x86.cpp:78](), [src/layer/x86/innerproduct_x86.cpp:131]()

### Layer Creation and Dispatch

Layer creation uses a factory pattern. The framework selects the optimal implementation based on detected CPU features. For example, `UnaryOp_x86` and `InnerProduct_x86` use preprocessor macros and runtime checks to select between AVX-512, AVX, and SSE2 paths.

**Code Entity Dispatch Map**
```mermaid
graph LR
    ["create_layer_cpu() LayerType"] --> ["RuntimeCheck ncnn::cpu_support_x86_avx512()"]
    
    subgraph "x86_Optimized_Implementations"
        ["ncnn::UnaryOp_x86"]
        ["ncnn::InnerProduct_x86"]
        ["ncnn::TanH_x86"]
        ["ncnn::Eltwise_x86"]
    end
    
    ["RuntimeCheck ncnn::cpu_support_x86_avx512()"] --> ["ncnn::UnaryOp_x86"]
    ["RuntimeCheck ncnn::cpu_support_x86_avx512()"] --> ["ncnn::InnerProduct_x86"]
    
    ["ncnn::UnaryOp_x86"] --> ["AVX512_Path __m512 / pack16"]
    ["ncnn::UnaryOp_x86"] --> ["AVX_Path __m256 / pack8"]
    ["ncnn::UnaryOp_x86"] --> ["SSE2_Path __m128 / pack4"]
```

Sources: [src/layer/x86/unaryop_x86.cpp:67-107](), [src/layer/x86/innerproduct_x86.cpp:37-48](), [src/layer/x86/tanh_x86.cpp:16-24]()

---

## Math and Activation Intrinsics

### Vectorized Math Functions
ncnn provides optimized math functions for SSE, AVX, and AVX512, implementing `sin`, `cos`, `exp`, `log`, and `tanh` using rational approximations.

- **SSE**: Defined in `sse_mathfun.h` using `v4sf` (`__m128`). [src/layer/x86/sse_mathfun.h:125-201]()
- **AVX**: Defined in `avx_mathfun.h` using `__m256`. [src/layer/x86/avx_mathfun.h:1-35]()
- **AVX512**: Defined in `avx512_mathfun.h` using `__m512`. [src/layer/x86/avx512_mathfun.h:60-117]()

### Activation Functions
The `x86_activation.h` header centralizes fused activation logic. Functions utilize vectorized math headers to process entire SIMD registers.

| Function | SSE2 (128-bit) | AVX (256-bit) | AVX512 (512-bit) |
|----------|----------------|---------------|------------------|
| Sigmoid  | `sigmoid_sse` [src/layer/x86/x86_activation.h:15-19]() | `sigmoid_avx` [src/layer/x86/x86_activation.h:115-119]() | `sigmoid_avx512` [src/layer/x86/x86_activation.h:218-222]() |
| Tanh     | `tanh_sse` [src/layer/x86/x86_activation.h:21-26]() | `tanh_avx` [src/layer/x86/x86_activation.h:121-130]() | `tanh_avx512` [src/layer/x86/x86_activation.h:224-229]() |
| Mish     | `mish_sse` [src/layer/x86/x86_activation.h:28-31]() | `mish_avx` [src/layer/x86/x86_activation.h:132-135]() | `mish_avx512` [src/layer/x86/x86_activation.h:231-234]() |

---

## Layer Optimizations

### InnerProduct and GEMM
`InnerProduct_x86` handles optimized matrix-vector and matrix-matrix multiplications. It supports data packing (`support_packing = true`) for SSE2 and above [src/layer/x86/innerproduct_x86.cpp:39-41]().

- **Pipeline Selection**: The framework selects between standard float, BF16, FP16S, or INT8 pipelines during `create_pipeline` [src/layer/x86/innerproduct_x86.cpp:50-92]().
- **Dispatch**: It dispatches to `innerproduct_sse` or `innerproduct_gemm_sse` based on input dimensions [src/layer/x86/innerproduct_x86.cpp:137-192]().
- **Output Packing**: The `out_elempack` is determined by `num_output` alignment (16 for AVX-512, 8 for AVX, 4 for SSE2) [src/layer/x86/innerproduct_x86.cpp:171-182]().

### Unary and Eltwise Operations
`UnaryOp_x86` and `Eltwise_x86` implement element-wise operations with tiered SIMD loops. They handle different packing sizes and use masked loads/stores for the remaining elements in AVX-512 paths.

```cpp
// Example of tiered SIMD dispatch in UnaryOp_x86::unary_op_inplace
#if __AVX512F__
    for (; i + 15 < size; i += 16) {
        __m512 _p = _mm512_loadu_ps(ptr);
        _p = op.func_pack16(_p);
        _mm512_storeu_ps(ptr, _p);
        ptr += 16;
    }
    if (i < size) { // Masked tail processing using AVX-512 masks
        const unsigned int remain = size - i;
        __mmask16 _mask = (__mmask16)((1u << remain) - 1);
        __m512 _p = _mm512_maskz_loadu_ps(_mask, ptr);
        _p = op.func_pack16(_p);
        _mm512_mask_storeu_ps(ptr, _mask, _p);
    }
#endif
```
Sources: [src/layer/x86/unaryop_x86.cpp:67-82](), [src/layer/x86/eltwise_x86.cpp:63-110]()

### Low-Precision Support (BF16, FP16C, INT8)
ncnn leverages specialized x86 instructions for reduced precision:
- **BF16**: `UnaryOp_x86` includes a runtime dispatch to `unaryop_bf16s_sse_avx512bf16` if `ncnn::cpu_support_x86_avx512_bf16()` is true [src/layer/x86/unaryop_x86.cpp:202-207]().
- **FP16C**: `InnerProduct_x86` uses `cpu_support_x86_f16c()` to enable `forward_fp16s` which utilizes half-precision storage [src/layer/x86/innerproduct_x86.cpp:130-135]().
- **INT8**: `InnerProduct_x86` supports INT8 inference via `forward_int8_x86` when `opt.use_int8_inference` is enabled [src/layer/x86/innerproduct_x86.cpp:108-121]().

---

## Intel SDE Testing Infrastructure

To ensure correctness of optimized paths for hardware not yet widely available, ncnn utilizes the **Intel Software Development Emulator (SDE)** in its CI pipelines. This allows validating AVX-512, VNNI, and BF16 implementations on standard runners.

**SDE Emulation Workflow**
```mermaid
graph TD
    subgraph "CI_Environment"
        ["Linux x64 Runner"] --> ["Intel SDE Binary sde64"]
    end
    
    subgraph "Emulated_Architectures"
        ["Sapphire Rapids -spr"]
        ["Alder Lake -adl"]
        ["Haswell -hsw"]
        ["Skylake -skx"]
    end
    
    ["Intel SDE Binary sde64"] --> ["Sapphire Rapids -spr"]
    ["Intel SDE Binary sde64"] --> ["Alder Lake -adl"]
    ["Intel SDE Binary sde64"] --> ["Haswell -hsw"]
    
    ["Sapphire Rapids -spr"] --> ["TestExec ctest"]
    ["Alder Lake -adl"] --> ["TestExec ctest"]
    ["Haswell -hsw"] --> ["TestExec ctest"]
```

Sources: [.github/workflows/linux-x64-sde.yml:44-88](), [src/layer/x86/unaryop_x86.cpp:202-207]()

---

## Utility Functions and Alignment

### Math Helpers
The math headers provide architecture-specific wrappers for bitwise and integer operations that might not have direct equivalents across all SIMD levels.

- **AVX2 Emulation**: `AVX2_BITOP_USING_SSE2` and `AVX2_INTOP_USING_SSE2` macros provide AVX2-style integer operations using SSE2 instructions when AVX2 is not natively available [src/layer/x86/avx_mathfun.h:118-154]().
- **Alignment**: Constants are aligned to 16 bytes for SSE [src/layer/x86/sse_mathfun.h:42-48](), 32 bytes for AVX [src/layer/x86/avx_mathfun.h:41-47](), and 64 bytes for AVX-512 [src/layer/x86/avx512_mathfun.h:12-18]().

### Precision Support
- **BF16 Storage**: Layers like `TanH_x86`, `Mish_x86`, and `GELU_x86` set `support_bf16_storage = true` [src/layer/x86/tanh_x86.cpp:22](), [src/layer/x86/mish_x86.cpp:22](), [src/layer/x86/gelu_x86.cpp:34]().
- **Packing Support**: Most x86 optimized layers enable `support_packing = true` when `__SSE2__` is defined [src/layer/x86/unaryop_x86.cpp:41-43](), [src/layer/x86/innerproduct_x86.cpp:39-41]().

Sources: [src/layer/x86/unaryop_x86.cpp:39-47](), [src/layer/x86/innerproduct_x86.cpp:37-48](), [src/layer/x86/avx512_mathfun.h:12-26]()

---

# Page: INT8 Quantization and Precision Modes

# INT8 Quantization and Precision Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/layer/arm/arm_usability.h](src/layer/arm/arm_usability.h)
- [src/layer/arm/convolution_arm_asimddp.cpp](src/layer/arm/convolution_arm_asimddp.cpp)
- [src/layer/arm/convolution_arm_i8mm.cpp](src/layer/arm/convolution_arm_i8mm.cpp)
- [src/layer/arm/convolution_im2col_gemm_int8.h](src/layer/arm/convolution_im2col_gemm_int8.h)
- [src/layer/arm/convolution_packed_int8.h](src/layer/arm/convolution_packed_int8.h)
- [src/layer/arm/convolutiondepthwise_3x3_int8.h](src/layer/arm/convolutiondepthwise_3x3_int8.h)
- [src/layer/arm/dequantize_arm.cpp](src/layer/arm/dequantize_arm.cpp)
- [src/layer/arm/dequantize_arm.h](src/layer/arm/dequantize_arm.h)
- [src/layer/arm/dequantize_arm_asimdhp.cpp](src/layer/arm/dequantize_arm_asimdhp.cpp)
- [src/layer/arm/quantize_arm.cpp](src/layer/arm/quantize_arm.cpp)
- [src/layer/arm/quantize_arm.h](src/layer/arm/quantize_arm.h)
- [src/layer/arm/requantize_arm.cpp](src/layer/arm/requantize_arm.cpp)
- [src/layer/loongarch/convolution_loongarch.cpp](src/layer/loongarch/convolution_loongarch.cpp)
- [src/layer/loongarch/dequantize_loongarch.cpp](src/layer/loongarch/dequantize_loongarch.cpp)
- [src/layer/loongarch/quantize_loongarch.cpp](src/layer/loongarch/quantize_loongarch.cpp)
- [src/layer/loongarch/requantize_loongarch.cpp](src/layer/loongarch/requantize_loongarch.cpp)
- [src/layer/mips/dequantize_mips.cpp](src/layer/mips/dequantize_mips.cpp)
- [src/layer/mips/dequantize_mips.h](src/layer/mips/dequantize_mips.h)
- [src/layer/mips/mips_usability.h](src/layer/mips/mips_usability.h)
- [src/layer/mips/quantize_mips.cpp](src/layer/mips/quantize_mips.cpp)
- [src/layer/mips/quantize_mips.h](src/layer/mips/quantize_mips.h)
- [src/layer/mips/requantize_mips.cpp](src/layer/mips/requantize_mips.cpp)
- [src/layer/mips/requantize_mips.h](src/layer/mips/requantize_mips.h)
- [src/layer/quantize.cpp](src/layer/quantize.cpp)
- [src/layer/requantize.cpp](src/layer/requantize.cpp)
- [src/layer/x86/convolution_3x3_int8.h](src/layer/x86/convolution_3x3_int8.h)
- [src/layer/x86/convolution_3x3_winograd_int8.h](src/layer/x86/convolution_3x3_winograd_int8.h)
- [src/layer/x86/convolution_packed_int8.h](src/layer/x86/convolution_packed_int8.h)
- [src/layer/x86/convolutiondepthwise_3x3_int8.h](src/layer/x86/convolutiondepthwise_3x3_int8.h)
- [src/layer/x86/dequantize_x86.cpp](src/layer/x86/dequantize_x86.cpp)
- [src/layer/x86/lstm_int8.h](src/layer/x86/lstm_int8.h)
- [src/layer/x86/lstm_x86_avx512vnni.cpp](src/layer/x86/lstm_x86_avx512vnni.cpp)
- [src/layer/x86/lstm_x86_avxvnni.cpp](src/layer/x86/lstm_x86_avxvnni.cpp)
- [src/layer/x86/quantize_x86.cpp](src/layer/x86/quantize_x86.cpp)
- [src/layer/x86/requantize_x86.cpp](src/layer/x86/requantize_x86.cpp)
- [src/layer/x86/shufflechannel_x86.cpp](src/layer/x86/shufflechannel_x86.cpp)
- [src/layer/x86/x86_usability.h](src/layer/x86/x86_usability.h)
- [tests/test_dequantize.cpp](tests/test_dequantize.cpp)
- [tests/test_quantize_oom.cpp](tests/test_quantize_oom.cpp)

</details>



## Purpose and Scope

This document describes ncnn's support for reduced precision inference modes, with a focus on INT8 quantization. ncnn supports multiple precision formats (FP32, FP16, BF16, INT8) to optimize inference performance and memory usage on different hardware platforms. INT8 quantization reduces model size by 4× and provides significant speedup on hardware with integer acceleration support, such as ARM dot product (ASIMDDP/I8MM) or x86 VNNI.

For information about architecture-specific SIMD optimizations that complement precision modes, see [5.2]() (ARM NEON) and [5.3]() (x86 SIMD). For general layer implementations, see [4.1]() (Convolution) and [4.3]() (InnerProduct).

---

## Supported Precision Modes

ncnn supports four precision modes, each with specific hardware requirements and use cases:

| Precision | Element Size | Macro Guard | Primary Use Case |
|-----------|--------------|-------------|------------------|
| FP32 | 4 bytes | (default) | Baseline accuracy, all platforms |
| FP16 | 2 bytes | `NCNN_ARM82` | ARM v8.2+ with FP16 arithmetic (`asimdhp`) |
| BF16 | 2 bytes | `NCNN_BF16` | Brain float format, AVX512 BF16, ARM BF16 |
| INT8 | 1 byte | `NCNN_INT8` | Quantized inference, 4× memory reduction |

### Precision Selection at Runtime

The `Option` class controls which precision mode is used during inference. Layer implementations check these flags in their constructors or forward passes to dispatch to optimized kernels. For example, `Convolution_arm` and `Convolution_x86` check for `use_int8_inference`, `use_fp16_storage`, and `use_bf16_storage` to select specialized pipeline creation and forward paths.

**Sources:** [src/layer/arm/dequantize_arm.cpp:16-28](), [src/layer/arm/quantize_arm.cpp:17-29](), [src/layer/x86/requantize_x86.cpp:18-23]()

---

## INT8 Quantization Architecture

### Quantization Formula

ncnn uses symmetric per-channel quantization. The conversion between floating point and 8-bit signed integers is handled by utility functions that perform rounding and saturation clipping to the range $[-127, 127]$. This specific range (avoiding -128) is often used to simplify certain SIMD hardware implementations and maintain symmetry.

```cpp
static NCNN_FORCEINLINE signed char float2int8(float v)
{
    int int32 = (int)round(v);
    if (int32 > 127) return 127;
    if (int32 < -127) return -127;
    return (signed char)int32;
}
```

**Sources:** [src/layer/arm/arm_usability.h:7-13](), [src/layer/x86/x86_usability.h:143-149](), [src/layer/requantize.cpp:10-16]()

### INT8 Model Structure

**Diagram: INT8 Model Components and Data Flow**

```mermaid
graph TB
    subgraph "FP32_Model"
        FP32Param["FP32_.param_file"]
        FP32Bin["FP32_.bin_file"]
    end
    
    subgraph "Calibration_Process"
        ncnn2table["ncnn2table_tool"]
        TableFile[".table_file<br/>weight_scales<br/>blob_scales"]
    end
    
    subgraph "INT8_Conversion"
        ncnn2int8["ncnn2int8_tool"]
        INT8Param["INT8_.param_file<br/>int8_scale_term"]
        INT8Bin["INT8_.bin_file<br/>S8_Weights<br/>F32_Scales"]
    end
    
    subgraph "Runtime_Inference"
        NetLoad["Net::load_model"]
        CheckINT8["Option::use_int8_inference"]
        QuantLayer["Quantize_Layer<br/>FP32_to_INT8"]
        ComputeINT8["Convolution_int8<br/>InnerProduct_int8"]
        DequantLayer["Dequantize_Layer<br/>INT8_to_FP32"]
    end
    
    FP32Param --> ncnn2table
    FP32Bin --> ncnn2table
    ncnn2table --> TableFile
    
    TableFile --> ncnn2int8
    FP32Param --> ncnn2int8
    FP32Bin --> ncnn2int8
    
    ncnn2int8 --> INT8Param
    ncnn2int8 --> INT8Bin
    
    INT8Param --> NetLoad
    INT8Bin --> NetLoad
    NetLoad --> CheckINT8
    CheckINT8 -->|Enabled| QuantLayer
    QuantLayer --> ComputeINT8
    ComputeINT8 --> DequantLayer
```

**Sources:** [src/layer/requantize.cpp:24-33](), [src/layer/requantize.cpp:35-53](), [src/layer/arm/dequantize_arm.cpp:149-173]()

---

## Quantization Workflow and Tools

### Tool Pipeline

The INT8 quantization process involves generating a calibration table and then converting the model weights.

1.  **ncnn2table**: Analyzes activation distributions using a calibration dataset to find optimal thresholds for each blob.
2.  **ncnn2int8**: Reads the calibration table, quantizes weights to `signed char` (INT8), and embeds the scale factors into the ncnn `.bin` file. It also updates the `.param` file to indicate INT8 support by setting `int8_scale_term`.

### Runtime Weight Quantization

While offline quantization via `ncnn2int8` is preferred, ncnn provides specialized layers to handle data conversion during inference. The `Quantize` and `Dequantize` layers manage the transitions between floating-point and integer domains.

**Sources:** [src/layer/quantize.cpp:18-22](), [src/layer/arm/quantize_arm.cpp:211-235](), [src/layer/arm/dequantize_arm.cpp:149-173]()

---

## Layer INT8 Support

### Supported Layer Types

**Diagram: Layer INT8 Implementation Hierarchy**

```mermaid
graph TB
    subgraph "Base_Layers"
        Layer["ncnn::Layer"]
        Quantize["ncnn::Quantize"]
        Dequantize["ncnn::Dequantize"]
        Requantize["ncnn::Requantize"]
    end
    
    subgraph "Architecture_Optimized"
        Quantize_arm["ncnn::Quantize_arm"]
        Dequantize_arm["ncnn::Dequantize_arm"]
        Requantize_arm["ncnn::Requantize_arm"]
        Conv_X86_INT8["convolution_packed_int8"]
        LSTM_X86_INT8["lstm_int8"]
    end
    
    subgraph "Computation_Kernels"
        Conv_INT8_Winograd["conv3x3s1_winograd23_int8"]
        Conv_DW_INT8["convdw3x3s1_int8_neon"]
        LSTM_VNNI["lstm_int8_avx512vnni"]
    end
    
    Layer --> Quantize
    Layer --> Dequantize
    Layer --> Requantize
    
    Quantize --> Quantize_arm
    Dequantize --> Dequantize_arm
    Requantize --> Requantize_arm
    
    Conv_X86_INT8 --> Conv_INT8_Winograd
    Quantize_arm --> Conv_DW_INT8
    LSTM_X86_INT8 --> LSTM_VNNI
```

**Sources:** [src/layer/arm/quantize_arm.h:16-24](), [src/layer/arm/dequantize_arm.h:16-24](), [src/layer/x86/convolution_packed_int8.h:4-20](), [src/layer/x86/lstm_int8.h:4-23]()

### Quantization and Dequantization Layers

*   **Quantize Layer**: Converts FP32 input to INT8 using a scale factor. It supports element packing (pack4/pack8) and architecture-specific SIMD acceleration. On ARM, `quantize_pack4to8` and `quantize_pack4to1` are used for efficient data restructuring.
*   **Dequantize Layer**: Converts INT32 (accumulation results) back to FP32. It handles bias addition during the dequantization step and supports per-channel scales.
*   **Requantize Layer**: Directly converts INT32 (intermediate accumulation results) back to INT8 for the next layer. This "fused" layer applies input scales, bias, and output scales in one pass, supporting fused activations like ReLU or Leaky ReLU to minimize memory round-trips.

**Sources:** [src/layer/arm/quantize_arm.cpp:99-141](), [src/layer/arm/dequantize_arm.cpp:30-147](), [src/layer/arm/requantize_arm.cpp:23-173](), [src/layer/x86/requantize_x86.cpp:25-175]()

---

## Runtime INT8 Execution

### Accumulation and Scaling

During INT8 convolution, intermediate results are accumulated in `int32` to prevent overflow. Scale factors are applied to dequantize the result back to the desired output range.

**Key Scale Terms:**
*   `scale_in_data`: Input activation scale factors.
*   `scale_out_data`: Output activation scale factors (used in requantization).
*   `bias_data`: Optional bias applied during dequantization or requantization.

**Sources:** [src/layer/requantize.cpp:26-30](), [src/layer/arm/dequantize_arm.cpp:32-38](), [src/layer/x86/requantize_x86.cpp:27-30]()

### SIMD Acceleration

ncnn utilizes architecture-specific SIMD to accelerate computation and scaling.

**x86 AVX/VNNI Example:**
The x86 implementation uses optimized kernels for `Convolution` and `LSTM`. The `FastDivider_epu32` class provides optimized integer division for tiling logic. x86-specific activation functions (`activation_avx`, `activation_avx512`) are fused into the requantize path.

**Sources:** [src/layer/x86/x86_usability.h:31-63](), [src/layer/x86/requantize_x86.cpp:112-125](), [src/layer/x86/lstm_int8.h:4-7]()

**ARM NEON Example:**
The ARM implementation provides optimized INT8 kernels for depthwise convolutions and standard convolutions. It leverages `vcvtq_f32_s32` for conversion and `vfmaq_f32` (on AArch64) or `vmlaq_f32` for fused multiply-add during dequantization.

**Sources:** [src/layer/arm/convolutiondepthwise_3x3_int8.h:51-147](), [src/layer/arm/dequantize_arm.cpp:115-122](), [src/layer/arm/arm_usability.h:27-49]()

---

## FP16 and BF16 Precision Modes

### FP16 Precision (ARMv8.2+)

On ARM platforms supporting `asimdhp`, ncnn can perform inference using half-precision floating point. This reduces memory bandwidth requirements and leverages specialized FP16 arithmetic units.

*   **Storage**: Controlled by `use_fp16_storage`.
*   **Arithmetic**: Controlled by `use_fp16_arithmetic`.

**Sources:** [src/layer/arm/dequantize_arm.cpp:20-22](), [src/layer/arm/quantize_arm.cpp:21-23](), [src/layer/arm/arm_usability.h:114-130]()

### BF16 Precision

Brain Floating Point (BF16) provides a similar dynamic range to FP32 but with reduced precision (16-bit). ncnn supports BF16 storage and computation across backends.

*   **Conversion**: Utility functions like `float2bfloat` and `bfloat2float` handle the bit-shifting required to convert between formats.
*   **Forward**: The `forward_bf16s` path is selected when `use_bf16_storage` is enabled in `Option`.

**Sources:** [src/layer/arm/arm_usability.h:18-25](), [src/layer/arm/dequantize_arm.cpp:25-27](), [src/layer/arm/quantize_arm.cpp:26-28]()

---

## Summary of Data Layout and Storage

| Mode | Weight Storage | Blob Storage | Accumulation |
| :--- | :--- | :--- | :--- |
| **FP32** | FP32 | FP32 | FP32 |
| **FP16** | FP16 | FP16 | FP16 |
| **BF16** | BF16 | BF16 | FP32 |
| **INT8** | INT8 | INT8 | INT32 |

**Sources:** [src/layer/arm/dequantize_arm.cpp:153-163](), [src/layer/arm/quantize_arm.cpp:213-228](), [src/layer/requantize.cpp:67-73](), [src/layer/x86/convolution_packed_int8.h:31-51]()

---

# Page: RISC-V and Other Architecture Backends

# RISC-V and Other Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/linux-riscv32.yml](.github/workflows/linux-riscv32.yml)
- [.github/workflows/linux-riscv64.yml](.github/workflows/linux-riscv64.yml)
- [src/layer/mips/absval_mips.cpp](src/layer/mips/absval_mips.cpp)
- [src/layer/mips/bias_mips.cpp](src/layer/mips/bias_mips.cpp)
- [src/layer/mips/clip_mips.cpp](src/layer/mips/clip_mips.cpp)
- [src/layer/mips/convolution_mips.cpp](src/layer/mips/convolution_mips.cpp)
- [src/layer/mips/convolution_mips.h](src/layer/mips/convolution_mips.h)
- [src/layer/mips/convolutiondepthwise_3x3.h](src/layer/mips/convolutiondepthwise_3x3.h)
- [src/layer/mips/convolutiondepthwise_mips.cpp](src/layer/mips/convolutiondepthwise_mips.cpp)
- [src/layer/mips/convolutiondepthwise_mips.h](src/layer/mips/convolutiondepthwise_mips.h)
- [src/layer/mips/deconvolution_mips.cpp](src/layer/mips/deconvolution_mips.cpp)
- [src/layer/mips/deconvolution_mips.h](src/layer/mips/deconvolution_mips.h)
- [src/layer/mips/deconvolutiondepthwise_mips.cpp](src/layer/mips/deconvolutiondepthwise_mips.cpp)
- [src/layer/mips/deconvolutiondepthwise_mips.h](src/layer/mips/deconvolutiondepthwise_mips.h)
- [src/layer/mips/elu_mips.cpp](src/layer/mips/elu_mips.cpp)
- [src/layer/mips/elu_mips.h](src/layer/mips/elu_mips.h)
- [src/layer/mips/erf_mips.cpp](src/layer/mips/erf_mips.cpp)
- [src/layer/mips/erf_mips.h](src/layer/mips/erf_mips.h)
- [src/layer/mips/gelu_mips.cpp](src/layer/mips/gelu_mips.cpp)
- [src/layer/mips/gelu_mips.h](src/layer/mips/gelu_mips.h)
- [src/layer/mips/hardsigmoid_mips.cpp](src/layer/mips/hardsigmoid_mips.cpp)
- [src/layer/mips/hardswish_mips.cpp](src/layer/mips/hardswish_mips.cpp)
- [src/layer/mips/innerproduct_mips.cpp](src/layer/mips/innerproduct_mips.cpp)
- [src/layer/mips/innerproduct_mips.h](src/layer/mips/innerproduct_mips.h)
- [src/layer/mips/mips_activation.h](src/layer/mips/mips_activation.h)
- [src/layer/mips/mish_mips.cpp](src/layer/mips/mish_mips.cpp)
- [src/layer/mips/mish_mips.h](src/layer/mips/mish_mips.h)
- [src/layer/mips/msa_mathfun.h](src/layer/mips/msa_mathfun.h)
- [src/layer/mips/prelu_mips.cpp](src/layer/mips/prelu_mips.cpp)
- [src/layer/mips/relu_mips.cpp](src/layer/mips/relu_mips.cpp)
- [src/layer/mips/selu_mips.cpp](src/layer/mips/selu_mips.cpp)
- [src/layer/mips/selu_mips.h](src/layer/mips/selu_mips.h)
- [src/layer/mips/sigmoid_mips.cpp](src/layer/mips/sigmoid_mips.cpp)
- [src/layer/mips/sigmoid_mips.h](src/layer/mips/sigmoid_mips.h)
- [src/layer/mips/softmax_mips.cpp](src/layer/mips/softmax_mips.cpp)
- [src/layer/mips/softmax_mips.h](src/layer/mips/softmax_mips.h)
- [src/layer/mips/swish_mips.cpp](src/layer/mips/swish_mips.cpp)
- [src/layer/mips/tanh_mips.cpp](src/layer/mips/tanh_mips.cpp)
- [src/layer/mips/tanh_mips.h](src/layer/mips/tanh_mips.h)
- [src/layer/mips/unaryop_mips.cpp](src/layer/mips/unaryop_mips.cpp)
- [src/layer/riscv/convolution_3x3.h](src/layer/riscv/convolution_3x3.h)
- [src/layer/riscv/convolution_3x3_packn.h](src/layer/riscv/convolution_3x3_packn.h)
- [src/layer/riscv/convolution_3x3_packn_fp16s.h](src/layer/riscv/convolution_3x3_packn_fp16s.h)
- [src/layer/riscv/convolution_riscv.cpp](src/layer/riscv/convolution_riscv.cpp)
- [src/layer/riscv/convolution_riscv.h](src/layer/riscv/convolution_riscv.h)
- [src/layer/riscv/convolution_winograd_transform.h](src/layer/riscv/convolution_winograd_transform.h)
- [src/layer/riscv/convolution_winograd_transform_packn.h](src/layer/riscv/convolution_winograd_transform_packn.h)
- [src/layer/riscv/convolution_winograd_transform_packn_fp16s.h](src/layer/riscv/convolution_winograd_transform_packn_fp16s.h)
- [src/layer/riscv/convolutiondepthwise_riscv.cpp](src/layer/riscv/convolutiondepthwise_riscv.cpp)
- [src/layer/riscv/convolutiondepthwise_riscv.h](src/layer/riscv/convolutiondepthwise_riscv.h)
- [src/layer/riscv/deconvolution_riscv.cpp](src/layer/riscv/deconvolution_riscv.cpp)
- [src/layer/riscv/deconvolution_riscv.h](src/layer/riscv/deconvolution_riscv.h)
- [src/layer/riscv/deconvolutiondepthwise_riscv.cpp](src/layer/riscv/deconvolutiondepthwise_riscv.cpp)
- [src/layer/riscv/deconvolutiondepthwise_riscv.h](src/layer/riscv/deconvolutiondepthwise_riscv.h)
- [src/layer/riscv/gemm_bf16s_fp16s.h](src/layer/riscv/gemm_bf16s_fp16s.h)
- [src/layer/riscv/gemm_fp16s.h](src/layer/riscv/gemm_fp16s.h)
- [src/layer/riscv/gemm_riscv.cpp](src/layer/riscv/gemm_riscv.cpp)
- [src/layer/riscv/gemm_riscv.h](src/layer/riscv/gemm_riscv.h)
- [src/layer/riscv/gemm_riscv_zfh.cpp](src/layer/riscv/gemm_riscv_zfh.cpp)
- [src/layer/riscv/mish_riscv.cpp](src/layer/riscv/mish_riscv.cpp)
- [src/layer/riscv/mish_riscv.h](src/layer/riscv/mish_riscv.h)
- [src/layer/riscv/packing_riscv.cpp](src/layer/riscv/packing_riscv.cpp)
- [src/layer/riscv/packing_riscv.h](src/layer/riscv/packing_riscv.h)
- [src/layer/riscv/padding_packn.h](src/layer/riscv/padding_packn.h)
- [src/layer/riscv/padding_riscv.cpp](src/layer/riscv/padding_riscv.cpp)
- [src/layer/riscv/padding_riscv.h](src/layer/riscv/padding_riscv.h)
- [src/layer/riscv/pooling_riscv.cpp](src/layer/riscv/pooling_riscv.cpp)
- [src/layer/riscv/quantize_riscv.cpp](src/layer/riscv/quantize_riscv.cpp)
- [src/layer/riscv/quantize_riscv.h](src/layer/riscv/quantize_riscv.h)
- [src/layer/riscv/quantize_riscv_zfh.cpp](src/layer/riscv/quantize_riscv_zfh.cpp)
- [src/layer/riscv/riscv_usability.h](src/layer/riscv/riscv_usability.h)
- [src/layer/riscv/rvv_mathfun.h](src/layer/riscv/rvv_mathfun.h)
- [src/layer/riscv/rvv_mathfun_fp16s.h](src/layer/riscv/rvv_mathfun_fp16s.h)
- [src/layer/riscv/sigmoid_riscv.cpp](src/layer/riscv/sigmoid_riscv.cpp)
- [src/layer/riscv/sigmoid_riscv.h](src/layer/riscv/sigmoid_riscv.h)
- [src/layer/riscv/swish_riscv.cpp](src/layer/riscv/swish_riscv.cpp)
- [src/layer/riscv/swish_riscv.h](src/layer/riscv/swish_riscv.h)
- [src/layer/riscv/tanh_riscv.cpp](src/layer/riscv/tanh_riscv.cpp)
- [src/layer/riscv/tanh_riscv.h](src/layer/riscv/tanh_riscv.h)
- [src/layer/riscv/unaryop_riscv.cpp](src/layer/riscv/unaryop_riscv.cpp)
- [src/layer/riscv/unaryop_riscv.h](src/layer/riscv/unaryop_riscv.h)
- [src/layer/riscv/unaryop_riscv_zfh.cpp](src/layer/riscv/unaryop_riscv_zfh.cpp)
- [tests/test_quantize.cpp](tests/test_quantize.cpp)
- [toolchains/k1.llvm.toolchain.cmake](toolchains/k1.llvm.toolchain.cmake)
- [toolchains/k1.toolchain.cmake](toolchains/k1.toolchain.cmake)

</details>



This page documents ncnn's support for RISC-V and other CPU architectures including MIPS, PowerPC, and LoongArch64. These backends provide SIMD-optimized implementations for embedded systems and specialized processors beyond mainstream ARM and x86 platforms.

## Architecture Support Overview

ncnn provides optimized kernels using various vector instruction sets. The build system uses CMake toolchain files to manage cross-compilation for these targets.

| Architecture | SIMD / Vector Extension | Key Macros | Toolchain Files |
|--------------|-------------------------|------------|-----------------|
| **RISC-V** | RVV 1.0, Xtheadvector | `__riscv_vector`, `__riscv_xtheadvector` | `riscv64-linux-gnu.toolchain.cmake`, `c906-v310.toolchain.cmake`, `k1.toolchain.cmake` |
| **MIPS** | MSA, MMI | `__mips_msa`, `__mips_mmi` | `mipsisa64r6el-linux-gnuabi64.toolchain.cmake` |
| **PowerPC** | VSX | `__VSX__` | `powerpc64le-linux-gnu.toolchain.cmake` |
| **LoongArch**| LSX, LASX | `__loongarch_sx`, `__loongarch_asx` | `loongarch64-linux-gnu.toolchain.cmake` |

Sources: [.github/workflows/linux-riscv64.yml:7-14](), [src/layer/riscv/convolution_riscv.cpp:10-14]()

## RISC-V Vector (RVV) Implementation

ncnn's RISC-V backend heavily utilizes the RISC-V Vector (RVV) extension. The implementation is designed to be **VLEN-agnostic**, meaning the same code can run on hardware with different vector register widths (e.g., 128-bit or 256-bit).

### Data Flow and Packing
The RVV backend uses a "packn" strategy where `n` is determined at runtime by the hardware's `vlenb` (vector length in bytes). For 32-bit floats, `packn = vlenb / 4`.

**RISC-V Convolution Dispatch Logic**
```mermaid
graph TD
    subgraph "Natural_Language_Inference_Request"
        REQ["Execute Convolution on RISC-V"]
    end

    subgraph "Code_Entity_Layer_Initialization"
        CV_RV["Convolution_riscv"]
        CP["Convolution_riscv::create_pipeline"]
        VLEN["csrr_vlenb()"]
    end

    subgraph "Code_Entity_Kernel_Selection"
        SGEMM["convolution_sgemm_packn_rvv"]
        WINO["conv3x3s1_winograd63_transform_kernel_packn_rvv"]
        DIR3x3["conv3x3s1_packn_rvv"]
    end

    REQ --> CV_RV
    CV_RV --> CP
    CP --> VLEN
    VLEN -- "Determine packn" --> SGEMM
    VLEN -- "Determine packn" --> WINO
    VLEN -- "Determine packn" --> DIR3x3
```
Sources: [src/layer/riscv/convolution_riscv.cpp:44-58](), [src/layer/riscv/convolution_riscv.cpp:118-120](), [src/layer/riscv/riscv_usability.h:83-91]()

### Key RVV Functions and Utilities
The header `riscv_usability.h` provides low-level wrappers for RISC-V CSR (Control and Status Register) access and vector manipulation.

*   `csrr_vlenb()`: Returns the vector register length in bytes [src/layer/riscv/riscv_usability.h:83-91]().
*   `__riscv_vle32_v_f32m8_f32m1()`: A specialized load function that handles indexed loads to work around hardware-specific limitations (like those on the Allwinner D1/C906) [src/layer/riscv/riscv_usability.h:93-127]().
*   `transpose8x8_ps()`: Uses RVV segment stores (`__riscv_vsseg8e32_v_f32m1x8`) to perform efficient matrix transposition [src/layer/riscv/riscv_usability.h:167-198]().

### Optimized Math Functions
RVV-specific math functions (sin, cos, log, exp) are implemented using Taylor series or minimax approximations in `rvv_mathfun.h` and `rvv_mathfun_fp16s.h`. These utilize RVV intrinsics for massive parallelism.

Example: `log_ps` implementation uses `__riscv_vsetvl_e32m8` (via `_RVV_FLOAT32_LOG_OP` macro) and various vector arithmetic operations [src/layer/riscv/rvv_mathfun.h:23-74]().

## RISC-V Specialized Backends

### Xuantie (T-Head) Support
ncnn supports the Xuantie C906, C907, C908, and C910 cores. These often use the `xtheadvector` extension, which is a pre-0.7.1 version of the RVV spec.
*   **C906/C910**: Often configured with `XTHEADVECTOR: ON` and `RVV: OFF` [.github/workflows/linux-riscv64.yml:104-105]().
*   **C907/C908**: Support standard `RVV: ON` and half-precision `ZVFH: ON` [.github/workflows/linux-riscv64.yml:106-107]().

### Spacemit K1
Support for the Spacemit K1 (X60 core) is integrated with a specific toolchain and utilizes RVV 1.0 with a 256-bit vector length (`vlen=256`) [.github/workflows/linux-riscv64.yml:132-140]().

## MIPS MSA Backend

The MIPS backend uses the **MIPS SIMD Architecture (MSA)** for 128-bit vector acceleration.

### Implementation Logic
Layers such as `ConvolutionDepthWise_mips` utilize MSA intrinsics like `__msa_ld_w` and `__msa_fmadd_w` to process 4 floats at once in optimized kernels like `convdw3x3s1_pack4_msa` [src/layer/mips/convolutiondepthwise_mips.cpp:250-255]().

**MIPS InnerProduct Dispatch**
```mermaid
graph TD
    subgraph "MIPS_MSA_Entity_Space"
        IP_MIPS["InnerProduct_mips"]
        CP_MIPS["InnerProduct_mips::create_pipeline"]
        FW_MIPS["InnerProduct_mips::forward"]
        MSA_LD["__msa_ld_w"]
        MSA_FMADD["__msa_fmadd_w"]
    end

    subgraph "Execution_Logic"
        PACK["Check elempack == 4"]
        BIAS["Handle bias_term"]
        VEC_MUL["Vector-Matrix Mult"]
    end

    IP_MIPS --> CP_MIPS
    CP_MIPS --> FW_MIPS
    FW_MIPS --> PACK
    PACK --> BIAS
    BIAS --> VEC_MUL
    VEC_MUL --> MSA_LD
    VEC_MUL --> MSA_FMADD
```
Sources: [src/layer/mips/innerproduct_mips.cpp:17-24](), [src/layer/mips/innerproduct_mips.cpp:149-186]()

## Testing with QEMU Emulation

Since RISC-V and MIPS hardware is less common in CI environments, ncnn uses **QEMU User Mode Emulation** to run tests.

**QEMU Testing Pipeline**
```mermaid
graph LR
    subgraph "Build_Environment_x86_64"
        GCC["riscv64-linux-gnu-g++"]
        BIN["Test Executable"]
    end

    subgraph "Execution_Environment_QEMU"
        QEMU["qemu-riscv64"]
        CPU_FLAG["-cpu c908v / rv64,v=true"]
        SYSROOT["-L /usr/riscv64-linux-gnu"]
    end

    GCC --> BIN
    BIN --> QEMU
    CPU_FLAG --> QEMU
    SYSROOT --> QEMU
    QEMU -- "ctest" --> RESULT["Pass/Fail"]
```

**Key CI Configurations:**
*   **Generic RVV**: Uses `qemu-riscv64` with `-cpu max,vlen=256` [.github/workflows/linux-riscv64.yml:139]().
*   **Xuantie C906**: Uses a patched QEMU to expose specific ISA bits [.github/workflows/linux-riscv64.yml:75-77]().
*   **RISC-V 32-bit**: ncnn also supports 32-bit RISC-V (RV32) tested via `qemu-riscv32` [.github/workflows/linux-riscv32.yml:59-62]().

Sources: [.github/workflows/linux-riscv64.yml:93-95](), [.github/workflows/linux-riscv64.yml:130](), [.github/workflows/linux-riscv32.yml:59-62]()

## Precision Modes

### FP16 Support (ZFH/ZVFH)
On RISC-V, ncnn supports scalar half-precision (`ZFH`) and vector half-precision (`ZVFH`).
*   `support_fp16_storage` is determined by `cpu_support_riscv_zvfh()` or `cpu_support_riscv_zfh()` [src/layer/riscv/convolution_riscv.cpp:49-55]().
*   Optimized kernels provide the actual implementation when `opt.use_fp16_storage` is enabled [src/layer/riscv/convolution_riscv.cpp:111-116]().

### GEMM and InnerProduct Optimizations
The RISC-V backend provides optimized matrix multiplication through the `Gemm_riscv` class.

*   **Packing Strategy**: `pack_A_tile` and `pack_B_tile` reorganize matrices into hardware-friendly tiles using RVV segment loads like `__riscv_vsseg2e32_v_f32m1x2` [src/layer/riscv/gemm_riscv.cpp:84-90]().
*   **A Tile Loading**: Supports loading A tiles with hardware-specific `packn` using `__riscv_vle32_v_f32m1` or strided loads `__riscv_vlse32_v_f32m1` [src/layer/riscv/gemm_riscv.cpp:49-74]().

### Unary Operations
Unary operations (abs, neg, sqrt, exp, etc.) are parallelized across vector lanes using functors in `UnaryOp_riscv`. These use high-level RVV arithmetic like `__riscv_vfsqrt_v_f32m8` for standard operations and specialized math functions for transcendental ones [src/layer/riscv/unaryop_riscv.cpp:108-114]().

Sources: [src/layer/riscv/gemm_riscv.cpp:16-32](), [src/layer/riscv/unaryop_riscv.cpp:17-29]()

---

# Page: Model Conversion and Optimization

# Model Conversion and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer-guide/operators.md](docs/developer-guide/operators.md)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tools/caffe/caffe.proto](tools/caffe/caffe.proto)
- [tools/caffe/caffe2ncnn.cpp](tools/caffe/caffe2ncnn.cpp)
- [tools/modelwriter.h](tools/modelwriter.h)
- [tools/mxnet/mxnet2ncnn.cpp](tools/mxnet/mxnet2ncnn.cpp)
- [tools/ncnnoptimize.cpp](tools/ncnnoptimize.cpp)
- [tools/onnx/onnx2ncnn.cpp](tools/onnx/onnx2ncnn.cpp)
- [tools/pnnx/README.md](tools/pnnx/README.md)
- [tools/pnnx/src/CMakeLists.txt](tools/pnnx/src/CMakeLists.txt)
- [tools/pnnx/src/ir.cpp](tools/pnnx/src/ir.cpp)
- [tools/pnnx/src/pass_level3.cpp](tools/pnnx/src/pass_level3.cpp)
- [tools/pnnx/src/pass_level3.h](tools/pnnx/src/pass_level3.h)
- [tools/pnnx/src/pass_level3/fuse_expression.cpp](tools/pnnx/src/pass_level3/fuse_expression.cpp)
- [tools/pnnx/src/pass_level3/fuse_expression.h](tools/pnnx/src/pass_level3/fuse_expression.h)
- [tools/pnnx/src/pass_level5.cpp](tools/pnnx/src/pass_level5.cpp)
- [tools/pnnx/src/pass_level5/eliminate_reshape_shape_expression.cpp](tools/pnnx/src/pass_level5/eliminate_reshape_shape_expression.cpp)
- [tools/pnnx/src/pass_level5/eval_expression.cpp](tools/pnnx/src/pass_level5/eval_expression.cpp)
- [tools/pnnx/src/pass_level5/fold_constants.cpp](tools/pnnx/src/pass_level5/fold_constants.cpp)
- [tools/pnnx/src/pass_ncnn.cpp](tools/pnnx/src/pass_ncnn.cpp)
- [tools/pnnx/src/pass_ncnn/expand_expression.cpp](tools/pnnx/src/pass_ncnn/expand_expression.cpp)
- [tools/pnnx/tests/CMakeLists.txt](tools/pnnx/tests/CMakeLists.txt)
- [tools/pnnx/tests/ncnn/CMakeLists.txt](tools/pnnx/tests/ncnn/CMakeLists.txt)
- [tools/pnnx/tests/test_Tensor_index_put.py](tools/pnnx/tests/test_Tensor_index_put.py)
- [tools/quantize/ncnn2int8.cpp](tools/quantize/ncnn2int8.cpp)

</details>



This page describes the toolchain for converting trained models from external frameworks into ncnn's native format and for subsequently optimizing those models before deployment. It covers the available converter tools, the ncnn model file format, optimization passes in `ncnnoptimize`, INT8 quantization via `ncnn2int8`, and binary embedding via `ncnn2mem`.

For runtime details on how the resulting `.param` and `.bin` files are loaded and executed, see [Core Runtime Architecture](#2) and [Network Loading and Inference Pipeline](#2.1). For the internal PNNX IR and its detailed pass pipeline, see [PNNX PyTorch Converter Architecture](#6.2) and [PNNX Intermediate Representation](#6.3). For the post-training quantization tools in depth, see [Post-Training Quantization Tools](#8.2).

---

## Overview

ncnn models consist of two files:

| File | Content |
|------|---------|
| `.param` | Text file describing the layer graph — layer types, names, input/output blob names, and per-layer parameters |
| `.bin` | Binary file containing all weight data in row-major order |

Every `.param` file begins with the magic number `7767517` [tools/caffe/caffe2ncnn.cpp:100](). The header is followed by a line containing the total layer count and blob count [tools/caffe/caffe2ncnn.cpp:167](). Each subsequent line describes one layer:

```
7767517
<layer_count> <blob_count>
<LayerType> <LayerName> <bottom_count> <top_count> <bottoms...> <tops...> [param_id=value ...]
```

This format is written by all converters and consumed by `ncnn::Net::load_param` at runtime. The parameters are stored in a `ParamDict` [src/paramdict.h:17-62](), which supports up to 32 parameters per layer [src/paramdict.h:10-10]().

Sources: [tools/caffe/caffe2ncnn.cpp:99-167](), [tools/mxnet/mxnet2ncnn.cpp:959-984](), [tools/onnx/onnx2ncnn.cpp:1-42](), [tools/modelwriter.h:208-244](), [src/paramdict.h:10-62]()

---

## Conversion Tool Landscape

**Conversion pipeline diagram**

```mermaid
flowchart TD
    PT["PyTorch / TorchScript (.pt)"]
    ONNX["ONNX (.onnx)"]
    CF["Caffe (.prototxt + .caffemodel)"]
    MX["MXNet (.json + .params)"]

    PNNX["pnnx\n(tools/pnnx/src/main.cpp)"]
    O2N["onnx2ncnn\n(tools/onnx/onnx2ncnn.cpp)"]
    C2N["caffe2ncnn\n(tools/caffe/caffe2ncnn.cpp)"]
    M2N["mxnet2ncnn\n(tools/mxnet/mxnet2ncnn.cpp)"]

    PARAM[".param (graph)"]
    BIN[".bin (weights)"]

    OPT["ncnnoptimize\n(tools/ncnnoptimize.cpp)"]
    INT8["ncnn2int8\n(tools/quantize/ncnn2int8.cpp)"]
    MEM["ncnn2mem\n(tools/ncnn2mem.cpp)"]

    RUNTIME["ncnn::Net\n(runtime)"]

    PT --> PNNX
    ONNX --> PNNX
    ONNX --> O2N
    CF --> C2N
    MX --> M2N

    PNNX --> PARAM
    PNNX --> BIN
    O2N --> PARAM
    O2N --> BIN
    C2N --> PARAM
    C2N --> BIN
    M2N --> PARAM
    M2N --> BIN

    PARAM --> OPT --> PARAM2[".param (optimized)"]
    BIN --> OPT --> BIN2[".bin (optimized)"]
    PARAM2 --> INT8 --> PARAM3[".param (INT8)"]
    BIN2 --> INT8 --> BIN3[".bin (INT8)"]
    PARAM2 --> MEM --> PARAMBINC[".param.bin + id.h (C array)"]

    PARAM3 --> RUNTIME
    BIN3 --> RUNTIME
    PARAM2 --> RUNTIME
```

Sources: [tools/onnx/onnx2ncnn.cpp:1-43](), [tools/caffe/caffe2ncnn.cpp:65-100](), [tools/mxnet/mxnet2ncnn.cpp:959-984](), [tools/ncnnoptimize.cpp:36-78](), [tools/quantize/ncnn2int8.cpp:108-131](), [tools/ncnn2mem.cpp:1-100]()

---

## PNNX (Recommended Converter)

PNNX (PyTorch Neural Network Exchange) is the modern, recommended tool for converting PyTorch models. It accepts a TorchScript `.pt` file or an ONNX file and emits both PNNX-format intermediate files and ncnn-format output files.

### PNNX Multi-Pass Optimization Pipeline

PNNX applies transformations in six distinct levels (0-5). Each level performs specific graph rewriting tasks before proceeding to the next.

**PNNX multi-level pass architecture**

```mermaid
flowchart TD
    INPUT["TorchScript/ONNX\nload_torchscript()\nload_onnx()"]
    L0["Level 0: Preparation\n(pass_level0/*.cpp)\n- shape_inference\n- flatten_input\n- convert_half_to_float\n- inline_block\n- reset_device"]
    L1["Level 1: Module Fusion\n(pass_level1/*.cpp)\n- nn_Conv2d, nn_BatchNorm2d\n- nn_Linear, nn_ReLU, etc."]
    L2["Level 2: Functionize\n(pass_level2/*.cpp)\n- F_conv2d, F_relu\n- torch_cat, torch_add\n- Tensor_reshape, Tensor_view"]
    L3["Level 3: Expression Fusion\n(pass_level3/*.cpp)\n- fuse_expression\n- eliminate_noop_math"]
    L4["Level 4: Canonicalize\n(pass_level4/*.cpp)\n- dead_code_elimination\n- attribute_pooling"]
    L5["Level 5: Final Optimization\n(pass_level5/*.cpp)\n- fold_constants\n- fuse_conv2d_batchnorm2d"]
    NCNN["NCNN Backend Pass\n(pass_ncnn.cpp)\n- solve_batch_index\n- convert_torch_cat\n- insert_split"]
    SAVE["save_ncnn()\nWrite .param/.bin"]
    OUTPUT["model.ncnn.param\nmodel.ncnn.bin"]

    INPUT --> L0 --> L1 --> L2 --> L3 --> L4 --> L5 --> NCNN --> SAVE --> OUTPUT
```

**Level 0 passes** (`pass_level0/`):
- `shape_inference.cpp` — Propagate tensor shapes through the graph [tools/pnnx/src/CMakeLists.txt:10]().
- `flatten_input.cpp` — Convert input tuple to individual tensors [tools/pnnx/src/CMakeLists.txt:9]().
- `convert_half_to_float.cpp` — Convert FP16 constants to FP32 [tools/pnnx/src/CMakeLists.txt:6]().

**Level 1 passes** (`pass_level1/`):
Module-level operator recognition. Patterns match PyTorch `nn.Module` calls. Examples:
- `nn_Conv2d.cpp` [tools/pnnx/src/CMakeLists.txt:35]().
- `nn_BatchNorm2d.cpp` [tools/pnnx/src/CMakeLists.txt:27]().
- `nn_Linear.cpp` [tools/pnnx/src/CMakeLists.txt:59]().

**Level 2 passes** (`pass_level2/`):
Functional API and tensor method recognition. Examples:
- `F_conv2d.cpp` [tools/pnnx/src/CMakeLists.txt:132]().
- `torch_cat.cpp` [tools/pnnx/src/CMakeLists.txt:214]().
- `Tensor_reshape.cpp` [tools/pnnx/src/CMakeLists.txt:203]().

**Level 5 passes** (`pass_level5/`):
Final optimization and layer fusion, such as `fold_constants.cpp` [tools/pnnx/src/pass_level5/fold_constants.cpp:1-50]() and expression evaluation [tools/pnnx/src/pass_level5/eval_expression.cpp:1-50]().

**NCNN backend passes**:
Handled in `pass_ncnn.cpp` [tools/pnnx/src/pass_ncnn.cpp:1-50]() to convert PNNX IR to ncnn-compatible format, including resolving batch indices and inserting split layers.

For details, see [PNNX PyTorch Converter Architecture](#6.2) and [PNNX Intermediate Representation](#6.3).

Sources: [tools/pnnx/src/CMakeLists.txt:4-245](), [tools/pnnx/src/pass_level5/fold_constants.cpp:1-50](), [tools/pnnx/src/pass_ncnn.cpp:1-50]()

---

## Legacy Converters

### onnx2ncnn

Located at `tools/onnx/onnx2ncnn.cpp`. Parses an ONNX binary protobuf via `read_proto_from_binary` [tools/onnx/onnx2ncnn.cpp:19-42](). It extracts operator parameters using helper functions:
- `get_node_attr_i` for integer attributes [tools/onnx/onnx2ncnn.cpp:101-113]().
- `get_node_attr_f` for float attributes [tools/onnx/onnx2ncnn.cpp:115-127]().
- `get_node_attr_from_input_ai` for array attributes from inputs [tools/onnx/onnx2ncnn.cpp:226-251]().

Sources: [tools/onnx/onnx2ncnn.cpp:1-251]()

### caffe2ncnn

Located at `tools/caffe/caffe2ncnn.cpp`. Reads Caffe `.prototxt` and `.caffemodel`. Maps Caffe layer types to ncnn:
- `Convolution` (with group != 1) → `ConvolutionDepthWise` [tools/caffe/caffe2ncnn.cpp:184-188]().
- `MemoryData` → `Input` [tools/caffe/caffe2ncnn.cpp:202-205]().
- `ReLU6` → `Clip` [tools/caffe/caffe2ncnn.cpp:215-218]().

Sources: [tools/caffe/caffe2ncnn.cpp:65-227]()

### mxnet2ncnn

Located at `tools/mxnet/mxnet2ncnn.cpp`. Uses `MXNetNode` [tools/mxnet/mxnet2ncnn.cpp:14-79]() and `MXNetParam` [tools/mxnet/mxnet2ncnn.cpp:81-87]() classes to parse the MXNet model structure. It converts attributes via `attr_i`, `attr_f`, and `attr_ai` [tools/mxnet/mxnet2ncnn.cpp:107-200]().

Sources: [tools/mxnet/mxnet2ncnn.cpp:1-200]()

For more details on legacy tools, see [ONNX, MXNet, Caffe, Darknet, and MLIR Converters](#6.4).

---

## ncnnoptimize

`ncnnoptimize` (implemented in `tools/ncnnoptimize.cpp`) applies structural fusion and elimination passes. The `NetOptimize` class inherits from `ModelWriter` [tools/ncnnoptimize.cpp:36-78]().

**Fusion passes**:
- `fuse_batchnorm_scale` — `BatchNorm – Scale` → `BatchNorm` [tools/ncnnoptimize.cpp:85-144]().
- `fuse_convolution_batchnorm` — `Convolution – BatchNorm` → `Convolution` [tools/ncnnoptimize.cpp:146-227]().
- `fuse_convolution_activation` — Appends activation into convolution [tools/ncnnoptimize.cpp:56]().
- `fuse_binaryop_eltwise` — Merges binary operations with elementwise layers [tools/ncnnoptimize.cpp:62]().

**Elimination passes**:
- `eliminate_dropout` — Removes `Dropout` layers [tools/ncnnoptimize.cpp:64]().
- `eliminate_noop` — Removes `Noop` layers [tools/ncnnoptimize.cpp:66]().
- `eliminate_flatten_after_global_pooling` — Optimizes output shapes [tools/ncnnoptimize.cpp:69]().

Sources: [tools/ncnnoptimize.cpp:36-227]()

---

## INT8 Post-Training Quantization

### ncnn2table and ncnn2int8

The quantization workflow involves generating a calibration table and then applying it to the model.

**Quantization logic association**

```mermaid
classDiagram
    class QuantNet {
        +vector input_blobs
        +vector conv_layers
        +quantize_KL()
        +quantize_ACIQ()
        +save_table(tablepath)
    }
    class NetQuantize {
        +map blob_int8scale_table
        +map weight_int8scale_table
        +quantize_convolution()
        +fuse_requantize()
    }
    class ModelWriter {
        +save(parampath, binpath)
        +fwrite_weight_data()
    }
    QuantNet --|> Net
    NetQuantize --|> ModelWriter
    ModelWriter --|> Net
```

- **`ncnn2table`**: Computes quantization scales using methods like KL divergence (`quantize_KL`) or ACIQ (`quantize_ACIQ`) and saves them to a `.table` file [tools/quantize/ncnn2table.cpp:85-87]().
- **`ncnn2int8`**: Loads the scale table via `read_int8scale_table` [tools/quantize/ncnn2int8.cpp:37-106]() and converts weights to INT8 using `quantize_convolution` [tools/quantize/ncnn2int8.cpp:138-194](). It also handles specialized layers like `quantize_multiheadattention` [tools/quantize/ncnn2int8.cpp:127]() and `quantize_sdpa` [tools/quantize/ncnn2int8.cpp:128]().

For details, see [Model Optimization Tools](#6.5) and [Post-Training Quantization Tools](#8.2).

Sources: [tools/quantize/ncnn2table.cpp:64-184](), [tools/quantize/ncnn2int8.cpp:37-220](), [tools/modelwriter.h:208-244]()

---

## Recommended Workflow

1. **PyTorch model** → `pnnx` → `ncnnoptimize`
2. **ONNX model** → `pnnx` (ONNX input) or `onnx2ncnn` → `ncnnoptimize`
3. **Caffe model** → `caffe2ncnn` → `ncnnoptimize`
4. **MXNet model** → `mxnet2ncnn` → `ncnnoptimize`

For details, see [Model Conversion Overview](#6.1). For quantization, see [Model Optimization Tools](#6.5).

Sources: [tools/ncnnoptimize.cpp:36-78](), [tools/quantize/ncnn2int8.cpp:108-131]()

---

# Page: Model Conversion Overview

# Model Conversion Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/model-convert.md](.github/ISSUE_TEMPLATE/model-convert.md)
- [.github/ISSUE_TEMPLATE/others.md](.github/ISSUE_TEMPLATE/others.md)
- [.github/ISSUE_TEMPLATE/quantization.md](.github/ISSUE_TEMPLATE/quantization.md)
- [docs/how-to-use-and-FAQ/use-ncnn-with-pytorch-or-onnx.md](docs/how-to-use-and-FAQ/use-ncnn-with-pytorch-or-onnx.md)
- [tools/caffe/caffe.proto](tools/caffe/caffe.proto)
- [tools/caffe/caffe2ncnn.cpp](tools/caffe/caffe2ncnn.cpp)
- [tools/modelwriter.h](tools/modelwriter.h)
- [tools/mxnet/mxnet2ncnn.cpp](tools/mxnet/mxnet2ncnn.cpp)
- [tools/ncnnoptimize.cpp](tools/ncnnoptimize.cpp)
- [tools/onnx/README.md](tools/onnx/README.md)
- [tools/onnx/onnx2ncnn.cpp](tools/onnx/onnx2ncnn.cpp)
- [tools/pytorch/README.md](tools/pytorch/README.md)
- [tools/quantize/ncnn2int8.cpp](tools/quantize/ncnn2int8.cpp)

</details>



## Purpose and Scope

This document introduces the model conversion system in ncnn, which transforms trained neural network models from various deep learning frameworks (PyTorch, ONNX, Caffe, MXNet) into ncnn's optimized `.param` and `.bin` format. This conversion enables high-performance inference on mobile and edge devices by mapping framework-specific operators to ncnn's optimized layer implementations.

For detailed information on specific converters, see:
- PNNX converter architecture: [6.2]()
- PNNX intermediate representation: [6.3]()  
- Legacy converters (ONNX, Caffe, MXNet): [6.4]()
- Post-conversion optimization tools: [6.5]()

## ncnn Model Format

ncnn models consist of two files that work together to define the network structure and weights. The separation of graph topology from weight data allows for flexible loading strategies, such as memory-mapping weights while parsing the graph.

### .param File Structure

The `.param` file contains the network graph definition, including layer types, connections, and parameters.

**Text Format:**
The human-readable version starts with a specific magic number and defines the network dimensions before listing layers.
```text
7767517                    # Magic number (NCNN_PROTOTXT_MAGIC)
<layer_count> <blob_count> # Total layers and unique data blobs
<layer_definition_lines>   # One per layer
```

Each layer definition follows this structure:
```text
<layer_type> <layer_name> <bottom_count> <top_count> <bottom_blobs> <top_blobs> <params>
```
The `<params>` section uses a key-value pair system (e.g., `0=64 1=3`) where keys correspond to specific layer attributes. In the conversion tools, these are managed by `ModelWriter` which facilitates writing these parameters to disk [tools/modelwriter.h:161-200](). The `CustomLayer::write_param` function iterates through the `ParamDict` to serialize integers, floats, and arrays [tools/modelwriter.h:161-200]().

**Binary Format:**
For production deployments, the param file can be converted to binary format for faster loading and smaller size. Legacy converters like `caffe2ncnn` directly write the magic number and layer counts to the output stream [tools/caffe/caffe2ncnn.cpp:100-167]().

Sources: [tools/caffe/caffe2ncnn.cpp:99-167](), [tools/modelwriter.h:161-200]()

### .bin File Structure

The `.bin` file stores the trained weights and biases. Data is written via the `ModelWriter` class in conversion tools [tools/modelwriter.h:208-244](). Weights are stored sequentially, often with specific tags to indicate precision.

| Component | Description |
|-----------|-------------|
| **Quantization Tag** | A flag indicating data type (e.g., FP32, FP16, or INT8) [tools/modelwriter.h:240-241](). |
| **Weight Data** | Actual parameter values (weights, bias, scales) in the specified precision. |
| **Storage Type** | The `ModelWriter` supports different storage types, such as `0=fp32` or `1=fp16` [tools/modelwriter.h:221-222](). |

Sources: [tools/modelwriter.h:208-244](), [tools/quantize/ncnn2int8.cpp:188-190]()

## Conversion Paths

The following diagram maps high-level framework concepts to the specific code entities responsible for their conversion.

```mermaid
graph TB
    subgraph "Natural Language Space (Frameworks)"
        PyTorch["PyTorch (.pt / .pth)"]
        ONNX["ONNX (.onnx)"]
        Caffe["Caffe (.prototxt / .caffemodel)"]
        MXNet["MXNet (.json / .params)"]
    end
    
    subgraph "Code Entity Space (Converters)"
        PNNX_EXPORT["pnnx.export (Python)"]
        ONNX2NCNN["onnx2ncnn.cpp"]
        CAFFE2NCNN["caffe2ncnn.cpp"]
        MXNET2NCNN["mxnet2ncnn.cpp"]
    end
    
    subgraph "Implementation Entities"
        ONNX_PROTO["onnx::ModelProto"]
        CAFFE_PROTO["caffe::NetParameter"]
        MXNET_NODE["MXNetNode"]
    end
    
    PyTorch --> PNNX_EXPORT
    ONNX --> PNNX_EXPORT
    ONNX -.Legacy.-> ONNX2NCNN
    Caffe --> CAFFE2NCNN
    MXNet --> MXNET2NCNN
    
    ONNX2NCNN --> ONNX_PROTO
    CAFFE2NCNN --> CAFFE_PROTO
    MXNET2NCNN --> MXNET_NODE
```
**Diagram: Model Conversion Paths**
Sources: [tools/onnx/onnx2ncnn.cpp:19-42](), [tools/caffe/caffe2ncnn.cpp:78-82](), [tools/mxnet/mxnet2ncnn.cpp:14-79](), [docs/how-to-use-and-FAQ/use-ncnn-with-pytorch-or-onnx.md:30-46]()

### PNNX (Modern Path)

**PNNX** (PyTorch Neural Network eXchange) is the highly recommended converter for all modern projects [docs/how-to-use-and-FAQ/use-ncnn-with-pytorch-or-onnx.md:14-23](). Unlike legacy converters that map simple operators, PNNX reconstructs high-level graph structures.

**Key Features:**
- **Direct PyTorch support**: Bypasses ONNX by using `pnnx.export` directly on `torch.nn.Module` objects [docs/how-to-use-and-FAQ/use-ncnn-with-pytorch-or-onnx.md:30-46]().
- **Graph Reconstruction**: Preserves original model structural information for cleaner ncnn graphs [docs/how-to-use-and-FAQ/use-ncnn-with-pytorch-or-onnx.md:22-23]().
- **Unified Experience**: Supports both PyTorch and ONNX as frontends [tools/onnx/README.md:5-13]().

Sources: [docs/how-to-use-and-FAQ/use-ncnn-with-pytorch-or-onnx.md:14-46](), [tools/onnx/README.md:5-13]()

### Legacy Converters

Legacy converters provide direct framework-to-ncnn conversion by parsing the original framework's definitions (often using Protobuf).

| Converter | Framework | Implementation Logic |
|-----------|-----------|----------------------|
| `onnx2ncnn` | ONNX | Uses `onnx::ModelProto` and `read_proto_from_binary` [tools/onnx/onnx2ncnn.cpp:19-42](). |
| `caffe2ncnn` | Caffe | Parses `caffe::NetParameter` and handles layer renaming [tools/caffe/caffe2ncnn.cpp:78-103](). |
| `mxnet2ncnn` | MXNet | Uses `MXNetNode` and `MXNetParam` classes to parse JSON/binary [tools/mxnet/mxnet2ncnn.cpp:14-87](). |

Sources: [tools/onnx/onnx2ncnn.cpp:19-42](), [tools/caffe/caffe2ncnn.cpp:78-103](), [tools/mxnet/mxnet2ncnn.cpp:14-87]()

## General Conversion Workflow

The conversion process typically involves three stages: initial conversion, graph optimization, and optional quantization.

```mermaid
graph TB
    subgraph "Conversion Step"
        In["Input Model"]
        Convert["Converter (e.g. onnx2ncnn)"]
    end
    
    subgraph "Optimization Step"
        Opt["NetOptimize (tools/ncnnoptimize.cpp)"]
        FuseBN["fuse_convolution_batchnorm"]
        ElimNoop["eliminate_noop"]
    end
    
    subgraph "Quantization Step"
        Quant["NetQuantize (tools/quantize/ncnn2int8.cpp)"]
        ScaleTable["read_int8scale_table"]
        QuantConv["quantize_convolution"]
    end
    
    In --> Convert
    Convert --> Opt
    Opt --> FuseBN
    Opt --> ElimNoop
    ElimNoop --> Quant
    Quant --> ScaleTable
    ScaleTable --> QuantConv
```
**Diagram: Model Conversion Workflow**
Sources: [tools/ncnnoptimize.cpp:36-78](), [tools/quantize/ncnn2int8.cpp:108-131]()

### Step-by-Step Process

**1. Model Conversion**
Convert the source model to ncnn's format. Legacy tools like `onnx2ncnn` parse the graph into an internal Protobuf representation before writing `.param` and `.bin` files [tools/onnx/onnx2ncnn.cpp:37-42]().

**2. Graph Optimization**
The `ncnnoptimize` tool uses the `NetOptimize` class to perform fusions. Key fusions include `fuse_convolution_batchnorm` [tools/ncnnoptimize.cpp:146-227]() and `fuse_batchnorm_scale` [tools/ncnnoptimize.cpp:85-144](). It also eliminates unnecessary layers like `Dropout` [tools/ncnnoptimize.cpp:64-64]() and `Noop` [tools/ncnnoptimize.cpp:66-66]().

**3. Quantization (Optional)**
For INT8 inference, `ncnn2int8` utilizes `NetQuantize` to transform FP32 weights. It reads calibration scales via `read_int8scale_table` [tools/quantize/ncnn2int8.cpp:37-106]() and applies them to layers like `Convolution` [tools/quantize/ncnn2int8.cpp:138-194]() and `ConvolutionDepthWise` [tools/quantize/ncnn2int8.cpp:196-240]().

Sources: [tools/ncnnoptimize.cpp:36-78](), [tools/quantize/ncnn2int8.cpp:37-240]()

## Key Conversion Classes and Tools

### ModelWriter
`ModelWriter` (inheriting from `ncnn::Net`) is a foundational class for tools that modify and save ncnn models [tools/modelwriter.h:208-244](). It provides:
- **Parameter Serialization**: `CustomLayer::write_param` handles the export of `ParamDict` keys [tools/modelwriter.h:161-200]().
- **Weight Export**: `fwrite_weight_data` handles the binary writing of tensor data [tools/modelwriter.h:241-241]().

### NetOptimize
`NetOptimize` implements the logic for graph simplification [tools/ncnnoptimize.cpp:36-78]().
- **Fusions**: Implements numerous fusion patterns, such as merging `BatchNorm` into `Convolution` [tools/ncnnoptimize.cpp:146-177]().
- **Redundancy Removal**: Identifies and removes layers like `Flatten` or `Reshape` after global pooling [tools/ncnnoptimize.cpp:69-70]().

### NetQuantize
`NetQuantize` manages the transition from floating-point to quantized models [tools/quantize/ncnn2int8.cpp:108-131]().
- **Scale Management**: Maintains `blob_int8scale_table` and `weight_int8scale_table` [tools/quantize/ncnn2int8.cpp:113-114]().
- **Weight Quantization**: Uses `ncnn::quantize_to_int8` to convert weight data in layers like `Convolution` [tools/quantize/ncnn2int8.cpp:181-185]().

Sources: [tools/modelwriter.h:208-244](), [tools/ncnnoptimize.cpp:36-78](), [tools/quantize/ncnn2int8.cpp:108-131]()

---

# Page: PNNX PyTorch Converter Architecture

# PNNX PyTorch Converter Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer-guide/operators.md](docs/developer-guide/operators.md)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tools/pnnx/README.md](tools/pnnx/README.md)
- [tools/pnnx/src/CMakeLists.txt](tools/pnnx/src/CMakeLists.txt)
- [tools/pnnx/src/ir.cpp](tools/pnnx/src/ir.cpp)
- [tools/pnnx/src/ir.h](tools/pnnx/src/ir.h)
- [tools/pnnx/src/load_tnn.cpp](tools/pnnx/src/load_tnn.cpp)
- [tools/pnnx/src/load_tnn.h](tools/pnnx/src/load_tnn.h)
- [tools/pnnx/src/load_torchscript.cpp](tools/pnnx/src/load_torchscript.cpp)
- [tools/pnnx/src/load_torchscript.h](tools/pnnx/src/load_torchscript.h)
- [tools/pnnx/src/main.cpp](tools/pnnx/src/main.cpp)
- [tools/pnnx/src/model_stat.cpp](tools/pnnx/src/model_stat.cpp)
- [tools/pnnx/src/model_stat.h](tools/pnnx/src/model_stat.h)
- [tools/pnnx/src/pass_level0.cpp](tools/pnnx/src/pass_level0.cpp)
- [tools/pnnx/src/pass_level0.h](tools/pnnx/src/pass_level0.h)
- [tools/pnnx/src/pass_level0/inline_block.cpp](tools/pnnx/src/pass_level0/inline_block.cpp)
- [tools/pnnx/src/pass_level0/shape_inference.cpp](tools/pnnx/src/pass_level0/shape_inference.cpp)
- [tools/pnnx/src/pass_level0/shape_inference.h](tools/pnnx/src/pass_level0/shape_inference.h)
- [tools/pnnx/src/pass_level1.cpp](tools/pnnx/src/pass_level1.cpp)
- [tools/pnnx/src/pass_level1.h](tools/pnnx/src/pass_level1.h)
- [tools/pnnx/src/pass_level1/fuse_module_pass.cpp](tools/pnnx/src/pass_level1/fuse_module_pass.cpp)
- [tools/pnnx/src/pass_level1/fuse_module_pass.h](tools/pnnx/src/pass_level1/fuse_module_pass.h)
- [tools/pnnx/src/pass_level1/nn_AdaptiveAvgPool1d.cpp](tools/pnnx/src/pass_level1/nn_AdaptiveAvgPool1d.cpp)
- [tools/pnnx/src/pass_level1/nn_AdaptiveAvgPool2d.cpp](tools/pnnx/src/pass_level1/nn_AdaptiveAvgPool2d.cpp)
- [tools/pnnx/src/pass_level1/nn_AdaptiveAvgPool3d.cpp](tools/pnnx/src/pass_level1/nn_AdaptiveAvgPool3d.cpp)
- [tools/pnnx/src/pass_level1/nn_MultiheadAttention.cpp](tools/pnnx/src/pass_level1/nn_MultiheadAttention.cpp)
- [tools/pnnx/src/pass_level3.cpp](tools/pnnx/src/pass_level3.cpp)
- [tools/pnnx/src/pass_level3.h](tools/pnnx/src/pass_level3.h)
- [tools/pnnx/src/pass_level3/eliminate_noop_math.cpp](tools/pnnx/src/pass_level3/eliminate_noop_math.cpp)
- [tools/pnnx/src/pass_level3/fuse_expression.cpp](tools/pnnx/src/pass_level3/fuse_expression.cpp)
- [tools/pnnx/src/pass_level3/fuse_expression.h](tools/pnnx/src/pass_level3/fuse_expression.h)
- [tools/pnnx/src/pass_level5.cpp](tools/pnnx/src/pass_level5.cpp)
- [tools/pnnx/src/pass_level5.h](tools/pnnx/src/pass_level5.h)
- [tools/pnnx/src/pass_level5/eliminate_reshape_shape_expression.cpp](tools/pnnx/src/pass_level5/eliminate_reshape_shape_expression.cpp)
- [tools/pnnx/src/pass_level5/eval_expression.cpp](tools/pnnx/src/pass_level5/eval_expression.cpp)
- [tools/pnnx/src/pass_level5/fold_constants.cpp](tools/pnnx/src/pass_level5/fold_constants.cpp)
- [tools/pnnx/src/pass_level5/fold_constants.h](tools/pnnx/src/pass_level5/fold_constants.h)
- [tools/pnnx/src/pass_level5/fuse_multiheadattention.cpp](tools/pnnx/src/pass_level5/fuse_multiheadattention.cpp)
- [tools/pnnx/src/pass_level5/fuse_static_prelu.cpp](tools/pnnx/src/pass_level5/fuse_static_prelu.cpp)
- [tools/pnnx/src/pass_ncnn.cpp](tools/pnnx/src/pass_ncnn.cpp)
- [tools/pnnx/src/pass_ncnn/expand_expression.cpp](tools/pnnx/src/pass_ncnn/expand_expression.cpp)
- [tools/pnnx/src/utils.cpp](tools/pnnx/src/utils.cpp)
- [tools/pnnx/src/utils.h](tools/pnnx/src/utils.h)
- [tools/pnnx/tests/CMakeLists.txt](tools/pnnx/tests/CMakeLists.txt)
- [tools/pnnx/tests/ncnn/CMakeLists.txt](tools/pnnx/tests/ncnn/CMakeLists.txt)
- [tools/pnnx/tests/ncnn/test_F_prelu.py](tools/pnnx/tests/ncnn/test_F_prelu.py)
- [tools/pnnx/tests/onnx/test_pnnx_input_npy.py](tools/pnnx/tests/onnx/test_pnnx_input_npy.py)
- [tools/pnnx/tests/test_F_prelu.py](tools/pnnx/tests/test_F_prelu.py)
- [tools/pnnx/tests/test_Tensor_index_put.py](tools/pnnx/tests/test_Tensor_index_put.py)
- [tools/pnnx/tests/test_pnnx_fuse_multiheadattention.py](tools/pnnx/tests/test_pnnx_fuse_multiheadattention.py)
- [tools/pnnx/tests/test_pnnx_model_stat.py](tools/pnnx/tests/test_pnnx_model_stat.py)

</details>



This document describes the internal architecture of the PNNX (PyTorch Neural Network eXchange) converter, which transforms PyTorch models into the PNNX intermediate representation and subsequently into ncnn format. This page focuses on the multi-level pass system that progressively optimizes and converts neural network graphs.

For information about the PNNX intermediate representation data structures, see [PNNX Intermediate Representation](#6.3). For details on other model converters (ONNX, Caffe, MXNet), see [ONNX, MXNet, Caffe, Darknet, and MLIR Converters](#6.4). For graph optimization tools, see [Model Optimization Tools](#6.5).

## main.cpp Entry Point and Command Line Interface

The PNNX converter entry point is `main()` in [tools/pnnx/src/main.cpp:226-430](). It handles command line parsing, model loading, pass execution, and output generation.

**main() Execution Flow**

```mermaid
graph TB
    main["main(argc, argv)"]
    
    main --> parse["Parse command line<br/>get_basename()<br/>parse_shape_list()<br/>parse_string_list()"]
    
    parse --> detect["Model type detection<br/>model_file_maybe_torchscript()<br/>model_file_maybe_tnnproto()"]
    
    detect --> load["Model loading"]
    
    load --> torchscript["load_torchscript()<br/>ptpath, pnnx_graph,<br/>device, input_shapes,<br/>customop_modules"]
    load --> onnx["load_onnx()<br/>ptpath, pnnx_graph,<br/>input_shapes"]
    load --> tnn["load_tnn()<br/>ptpath, pnnx_graph"]
    
    torchscript --> level2["pass_level2(pnnx_graph)"]
    onnx --> level2
    tnn --> level2
    
    level2 --> opt1{"optlevel >= 1"}
    opt1 -->|"Yes"| level3["pass_level3(pnnx_graph,<br/>foldable_constants,<br/>foldable_constants_zippath)"]
    opt1 -->|"No"| save
    
    level3 --> level4["pass_level4(pnnx_graph)"]
    
    level4 --> opt2{"optlevel >= 2"}
    opt2 -->|"Yes"| level5["pass_level5(pnnx_graph,<br/>foldable_constants,<br/>foldable_constants_zippath)"]
    opt2 -->|"No"| save
    
    level5 --> save["pnnx_graph.save()<br/>pnnx_graph.python()<br/>save_onnx()"]
    
    save --> ncnn["pass_ncnn(pnnx_graph,<br/>module_operators)"]
    
    ncnn --> savencnn["save_ncnn(pnnx_graph,<br/>ncnnparampath, ncnnbinpath,<br/>ncnnpypath, input_shapes, fp16)"]
```

**Command Line Parameters**

The converter accepts these command line options defined in [tools/pnnx/src/main.cpp:201-224]():

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `pnnxparam` | `*.pnnx.param` | PNNX graph definition output |
| `pnnxbin` | `*.pnnx.bin` | PNNX model weights output |
| `pnnxpy` | `*_pnnx.py` | Python inference script output |
| `pnnxonnx` | `*.pnnx.onnx` | ONNX format output |
| `ncnnparam` | `*.ncnn.param` | ncnn graph definition output |
| `ncnnbin` | `*.ncnn.bin` | ncnn model weights output |
| `ncnnpy` | `*_ncnn.py` | pyncnn inference script output |
| `fp16` | `1` | Save ncnn weights in fp16 format |
| `optlevel` | `2` | Optimization level (0, 1, or 2) |
| `device` | `cpu` | Device for TorchScript input (cpu/gpu) |
| `inputshape` | - | Model input shapes for shape inference |
| `inputshape2` | - | Alternative input shapes for dynamic shape resolution |
| `customop` | - | Custom operator library paths (comma-separated) |
| `moduleop` | - | Module types to preserve as operators (comma-separated) |

Sources: [tools/pnnx/src/main.cpp:226-430](), [tools/pnnx/src/main.cpp:62-153](), [tools/pnnx/src/main.cpp:201-224]()

## Overall Conversion Pipeline

The conversion pipeline in `main()` executes passes conditionally based on `optlevel` [tools/pnnx/src/main.cpp:259-422]():

**Pipeline Architecture Diagram**

```mermaid
graph TB
    Input["PyTorch .pt file"]
    
    Input --> Load["load_torchscript()<br/>+ pass_level0<br/>+ pass_level1"]
    
    Load --> L2["pass_level2(g)<br/>Always executed<br/>215 rewriter passes"]
    
    L2 --> OptCheck{"optlevel >= 1"}
    OptCheck -->|"Yes"| L3["pass_level3(g,<br/>foldable_constants,<br/>foldable_constants_zippath)<br/>14 passes"]
    OptCheck -->|"No"| SavePNNX
    
    L3 --> L4["pass_level4(g)<br/>4 passes"]
    
    L4 --> OptCheck2{"optlevel >= 2"}
    OptCheck2 -->|"Yes"| L5["pass_level5(g,<br/>foldable_constants,<br/>foldable_constants_zippath)<br/>70 passes"]
    OptCheck2 -->|"No"| SavePNNX
    
    L5 --> SavePNNX["g.save(pnnxparampath, pnnxbinpath)<br/>g.python(pnnxpypath)<br/>save_onnx(g, pnnxonnxpath)"]
    
    SavePNNX --> PassNCNN["pass_ncnn(g, module_operators)<br/>167 passes"]
    
    PassNCNN --> SaveNCNN["save_ncnn(g, ncnnparampath,<br/>ncnnbinpath, ncnnpypath,<br/>input_shapes, fp16)"]
```

**Pass Execution Table**

| Pass Function | File | Condition | Pass Count | Key Operations |
|---------------|------|-----------|------------|----------------|
| `load_torchscript()` | [tools/pnnx/src/load_torchscript.cpp]() | Always | - | Load TorchScript, pass_level0, pass_level1 |
| `pass_level2(g)` | [tools/pnnx/src/pass_level2.cpp:1026-1055]() | Always | 215 | Graph rewriting to PNNX operators |
| `pass_level3(g, fc, fcz)` | [tools/pnnx/src/pass_level3.cpp:35-60]() | optlevel >= 1 | 14 | Expression fusion, tuple elimination |
| `pass_level4(g)` | [tools/pnnx/src/pass_level4.cpp:11-24]() | optlevel >= 1 | 4 | Canonicalization, DCE, custom op fusion |
| `pass_level5(g, fc, fcz)` | [tools/pnnx/src/pass_level5.cpp:68-164]() | optlevel >= 2 | 70 | Constant folding, operator fusion |
| `pass_ncnn(g, mo)` | [tools/pnnx/src/pass_ncnn.cpp:75-159]() | Always | 167 | ncnn backend conversion |

Sources: [tools/pnnx/src/main.cpp:259-422](), [tools/pnnx/src/pass_level2.cpp:1026-1055](), [tools/pnnx/src/pass_level3.cpp:35-60](), [tools/pnnx/src/pass_level4.cpp:11-24](), [tools/pnnx/src/pass_level5.cpp:68-164](), [tools/pnnx/src/pass_ncnn.cpp:75-159]()

## Core Intermediate Representation

PNNX uses a graph-based IR defined in [tools/pnnx/src/ir.h](). The main classes are `Graph`, `Operator`, `Operand`, `Parameter`, and `Attribute`.

**IR Class Structure**

```mermaid
graph TB
    Graph["class Graph<br/>{<br/>  vector&lt;Operator*&gt; ops;<br/>  vector&lt;Operand*&gt; operands;<br/>  Operator* new_operator();<br/>  Operand* new_operand();<br/>  int load(param, bin);<br/>  int save(param, bin);<br/>}"]
    
    Operator["class Operator<br/>{<br/>  string type, name;<br/>  vector&lt;Operand*&gt; inputs;<br/>  vector&lt;Operand*&gt; outputs;<br/>  map&lt;string,Parameter&gt; params;<br/>  map&lt;string,Attribute&gt; attrs;<br/>  vector&lt;string&gt; inputnames;<br/>}"]
    
    Operand["class Operand<br/>{<br/>  Operator* producer;<br/>  vector&lt;Operator*&gt; consumers;<br/>  string name;<br/>  vector&lt;int&gt; shape;<br/>  int type;<br/>  map&lt;string,Parameter&gt; params;<br/>}"]
    
    Parameter["class Parameter<br/>{<br/>  int type; // 0-11<br/>  bool b; int i; float f;<br/>  string s;<br/>  vector&lt;int&gt; ai;<br/>  vector&lt;float&gt; af;<br/>  vector&lt;string&gt; as;<br/>  complex&lt;float&gt; c;<br/>  vector&lt;complex&lt;float&gt;&gt; ac;<br/>}"]
    
    Attribute["class Attribute<br/>{<br/>  vector&lt;int&gt; shape;<br/>  int type; // dtype<br/>  vector&lt;char&gt; data;<br/>  size_t elemsize();<br/>  int elemcount();<br/>}"]
    
    Graph -->|"ops[]"| Operator
    Graph -->|"operands[]"| Operand
    Operator -->|"inputs[], outputs[]"| Operand
    Operator -->|"params{}"| Parameter
    Operator -->|"attrs{}"| Attribute
    Operand -->|"producer"| Operator
    Operand -->|"consumers[]"| Operator
```

**IR Class Descriptions**

| Class | File | Purpose | Key Members |
|-------|------|---------|-------------|
| `Graph` | [tools/pnnx/src/ir.h:262-319]() | Top-level graph container | `ops[]`, `operands[]`, `load()`, `save()`, `python()` |
| `Operator` | [tools/pnnx/src/ir.h:198-222]() | Single operation node | `type`, `name`, `inputs[]`, `outputs[]`, `params{}`, `attrs{}` |
| `Operand` | [tools/pnnx/src/ir.h:171-196]() | Tensor/value edge | `name`, `shape`, `type`, `producer`, `consumers[]` |
| `Parameter` | [tools/pnnx/src/ir.h:46-93]() | Hyperparameters | `type`, `b/i/f/s/ai/af/as/c/ac` (union of types 0-11) |
| `Attribute` | [tools/pnnx/src/ir.h:95-126]() | Weight tensors | `shape`, `type`, `data[]`, `elemsize()`, `elemcount()` |

**Graph Serialization Format**

The `Graph::save()` and `Graph::load()` methods in [tools/pnnx/src/ir.cpp:685-930]() use a custom text format:

```
7767517                           # magic number
<op_count> <operand_count>        # counts
<type> <name> <in_count> <out_count> <in_names> <out_names> <params>
```

Sources: [tools/pnnx/src/ir.h:44-319](), [tools/pnnx/src/ir.cpp:685-930]()

## Pass Level 0: TorchScript Preprocessing

Pass Level 0 prepares the TorchScript graph for conversion by inlining blocks, handling constants, and performing shape inference. This pass is integrated into the TorchScript loading process.

```mermaid
graph TD
    TS["TorchScript Graph<br/>torch::jit::Graph"]
    
    TS --> IB["inline_block()<br/>Inline function blocks"]
    IB --> CU["constant_unpooling()<br/>Restore prim::Constant nodes"]
    CU --> RD["reset_device()<br/>Normalize device placement"]
    RD --> FI["flatten_input()<br/>Flatten nested inputs"]
    FI --> SI["shape_inference()<br/>Propagate tensor shapes"]
    SI --> H2F["convert_half_to_float()<br/>Handle fp16 tensors"]
    
    H2F --> Level1["Pass Level 1"]
```

**Pass Level 0 Components**

| Pass | Source File | Purpose |
|------|-------------|---------|
| `inline_block()` | [tools/pnnx/src/pass_level0/inline_block.cpp:1-166]() | Inlines `prim::CallFunction` and `prim::CallMethod` nodes by replacing them with their function body |
| `constant_unpooling()` | [tools/pnnx/src/pass_level0/constant_unpooling.cpp]() | Restores `prim::Constant` nodes from constant pool |
| `reset_device()` | [tools/pnnx/src/pass_level0/reset_device.cpp]() | Normalizes device placement information |
| `flatten_input()` | [tools/pnnx/src/pass_level0/flatten_input.cpp]() | Flattens nested input structures |
| `shape_inference()` | [tools/pnnx/src/pass_level0/shape_inference.cpp:140-270]() | Propagates shape information through the graph using `torch::jit::PropagateInputShapes()` and handles foldable constants |
| `convert_half_to_float()` | [tools/pnnx/src/pass_level0/convert_half_to_float.cpp]() | Converts fp16 constants to fp32 |

Sources: [tools/pnnx/src/CMakeLists.txt:4-11](), [tools/pnnx/src/pass_level0/inline_block.cpp:1-166](), [tools/pnnx/src/pass_level0/shape_inference.cpp:140-270]()

## Pass Level 1: Module Fusion

Pass Level 1 converts PyTorch `nn.Module` instances into PNNX operators by fusing module parameters and operations. This pass recognizes 100+ PyTorch module types.

```mermaid
graph TB
    TSGraph["TorchScript Graph<br/>with prim::CallMethod"]
    
    TSGraph --> FMP["fuse_module_pass()<br/>Match module patterns"]
    
    FMP --> Conv["nn.Conv2d<br/>weight, bias → @weight, @bias"]
    FMP --> BN["nn.BatchNorm2d<br/>running_mean, running_var → attrs"]
    FMP --> Linear["nn.Linear<br/>weight, bias → @weight, @bias"]
    FMP --> GRU["nn.GRU / nn.LSTM / nn.RNN<br/>weight_ih, weight_hh → attrs"]
    FMP --> MHA["nn.MultiheadAttention<br/>Complex parameter fusion"]
    FMP --> Others["100+ other modules"]
    
    Conv --> PNNX["PNNX IR with<br/>module operators"]
    BN --> PNNX
    Linear --> PNNX
    GRU --> PNNX
    MHA --> PNNX
    Others --> PNNX
```

**Module Fusion Strategy**

Pass Level 1 uses the `FuseModulePass` base class to match module patterns:

1. **Pattern Matching**: Identifies `prim::CallMethod` nodes calling forward on modules [tools/pnnx/src/pass_level1/fuse_module_pass.cpp:13-146]()
2. **Module Traversal**: Traverses PyTorch module hierarchy to extract parameters and attributes [tools/pnnx/src/pass_level1.cpp]()
3. **Parameter Extraction**: Converts `torch.nn.Parameter` to PNNX `Attribute` [tools/pnnx/src/pass_level1.cpp]()
4. **Graph Rewriting**: Replaces `prim::CallMethod` subgraphs with single PNNX operator [tools/pnnx/src/pass_level1.cpp]()

**Example Module Types Handled**

- Convolution: `nn.Conv1d`, `nn.Conv2d`, `nn.Conv3d`, `nn.ConvTranspose*` [tools/pnnx/src/CMakeLists.txt:34-39]()
- Normalization: `nn.BatchNorm*`, `nn.GroupNorm`, `nn.LayerNorm`, `nn.InstanceNorm*`, `nn.RMSNorm` [tools/pnnx/src/CMakeLists.txt:26-28,48,57,82]()
- Pooling: `nn.MaxPool*`, `nn.AvgPool*`, `nn.AdaptiveMaxPool*`, `nn.AdaptiveAvgPool*` [tools/pnnx/src/CMakeLists.txt:16-25,66-69]()
- Recurrent: `nn.GRU`, `nn.LSTM`, `nn.RNN` [tools/pnnx/src/CMakeLists.txt:49,65,83]()
- Attention: `nn.MultiheadAttention` [tools/pnnx/src/CMakeLists.txt:71]()

Sources: [tools/pnnx/src/CMakeLists.txt:13-110](), [tools/pnnx/src/pass_level1.cpp](), [tools/pnnx/src/pass_level1/fuse_module_pass.cpp:13-146]()

## Pass Level 2: Graph Rewriting to PNNX Operators

The `pass_level2()` function in [tools/pnnx/src/pass_level2.cpp:1026-1055]() transforms low-level TorchScript operators into high-level PNNX operators using 215+ `GraphRewriterPass` implementations.

**pass_level2() Execution Flow**

```mermaid
graph TB
    Input["pnnx::Graph g<br/>from load_torchscript()"]
    
    Input --> Preprocess["Preprocessing passes:<br/>eliminate_contiguous(g)<br/>eliminate_size_numtotensor_int(g)<br/>fuse_constantlist(g)<br/>functionize(g)"]
    
    Preprocess --> Rewrite["Graph rewriting loop:<br/>for (auto x : g_global_pnnx_graph_rewriter_passes)<br/>  pnnx_graph_rewrite(g, rewriter, opindex)"]
    
    Rewrite --> Categories["215+ rewriter classes:<br/>F_conv2d, F_relu, F_interpolate (80+)<br/>Tensor_reshape, Tensor_permute (30+)<br/>torch_cat, torch_matmul, torch_sum (100+)<br/>nn_GRU, nn_LSTM (dynamic modules)"]
    
    Categories --> Output["PNNX IR with<br/>high-level operators"]
```

**GraphRewriterPass Framework**

The pattern matching framework is defined in [tools/pnnx/src/pass_level2.cpp]():

```mermaid
graph TB
    Pass["class GraphRewriterPass<br/>{<br/>  virtual const char* match_pattern_graph();<br/>  virtual bool match(captured_params);<br/>  virtual const char* replace_pattern_graph();<br/>  virtual void write(op, captured_params);<br/>  virtual const char* type_str();<br/>  virtual const char* name_str();<br/>}"]
    
    Engine["pnnx_graph_rewrite(g, pass, opindex)<br/>{<br/>  parse match_pattern_graph()<br/>  find matching subgraphs<br/>  validate with match()<br/>  apply replacement<br/>  call write() to set params<br/>}"]
    
    Registry["static map&lt;int, vector&lt;GraphRewriterPass*&gt;&gt;<br/>g_global_pnnx_graph_rewriter_passes"]
    
    Pass --> Engine
    Registry --> Engine
    Engine --> NewOp["New Operator in Graph"]
```

**Pattern Matching DSL**

Pattern graphs use PNNX param format [tools/pnnx/src/pass_level2.cpp]():

```
7767517
<op_count> <operand_count>
<type> <name> <in_count> <out_count> [inputs] [outputs] [params]
```

Example from `torch_norm.cpp`:

```cpp
const char* torch_norm::match_pattern_graph() const {
    return R"PNNXIR(7767517
3 3
pnnx.Input   input   0 1 input
aten::norm   op_0    1 1 input out p=%p dim=%dim keepdim=%keepdim
pnnx.Output  output  1 0 out
)PNNXIR";
}
```

Sources: [tools/pnnx/src/pass_level2.cpp:1-1079](), [tools/pnnx/src/CMakeLists.txt:112-327]()

## Pass Level 3: Expression Fusion

The `pass_level3()` function in [tools/pnnx/src/pass_level3.cpp:35-60]() fuses mathematical operation chains into `pnnx.Expression` operators using transformation passes.

**pass_level3() Implementation**

```cpp
void pass_level3(Graph& g, const set<string>& foldable_constants, 
                 const string& foldable_constants_zippath)
{
    assign_unique_name(g);
    eliminate_noop_math(g);
    eliminate_squeeze_unsqueeze_pair(g);
    eliminate_tuple_pair(g);
    expand_quantization_modules(g);
    fuse_opnto1_tensors(g);
    fuse_op1ton_unpack(g);
    fuse_dynamic_adaptive_pool(g);
    fuse_einsum_operands(g);
    fuse_expression(g, foldable_constants, foldable_constants_zippath);
    fuse_index_expression(g);
    fuse_maxpool_unpack(g);
    fuse_multiheadattention_unpack(g);
    fuse_rnn_unpack(g);
    rename_F_dropoutnd(g);
}
```

**fuse_expression() Algorithm**

The core expression fusion logic in [tools/pnnx/src/pass_level3/fuse_expression.cpp:181-848]():

```mermaid
graph TB
    Start["For each operator in graph"]
    
    Start --> Check["operand_maybe_tensor(operand)<br/>Check if operand can be fused"]
    
    Check -->|"No"| Skip["Keep as separate operator"]
    Check -->|"Yes"| Detect["Single consumer check:<br/>if (outputs.size() > 1 ||<br/>    outputs[0]->consumers.size() > 1)<br/>  goto DEFAULT"]
    
    Detect --> Build["fuse_expression(graph, operand,<br/>  expr, inputs, foldable_constants, zip)<br/>{<br/>  if (op->type == 'prim::Constant')<br/>    append constant to expr<br/>  else if (op->type == 'aten::add')<br/>    expr = 'add(' + a + ',' + b + ')'<br/>  else if (fusible unary/binary op)<br/>    recursively build expr<br/>}"]
    
    Build --> Replace["Replace subgraph with:<br/>Operator* new_op = graph.new_operator_before(<br/>  'pnnx.Expression', ..., op);<br/>new_op->params['expr'] = expr;<br/>new_op->inputs = collected_inputs;"]
```

Sources: [tools/pnnx/src/pass_level3.cpp:35-60](), [tools/pnnx/src/pass_level3/fuse_expression.cpp:181-848](), [tools/pnnx/src/CMakeLists.txt:329-345]()

## Pass Level 5: Constant Folding and Final Optimizations

The `pass_level5()` function in [tools/pnnx/src/pass_level5.cpp:68-164]() performs 70+ optimization passes including constant folding, operator fusion, and no-op elimination.

**pass_level5() Implementation Highlights**

```cpp
void pass_level5(Graph& g, const std::set<std::string>& foldable_constants, const std::string& foldable_constants_zippath)
{
    eval_expression(g);
    fuse_constant_expression(g);
    fold_constants(g, foldable_constants, foldable_constants_zippath);
    eliminate_noop_expression(g);
    // ... fusion passes ...
    fuse_static_batchnorm(g);
    fuse_static_conv(g);
    fuse_conv1d_batchnorm1d(g);
    // ...
    dead_code_elimination(g);
    canonicalize(g);
}
```

**eval_expression() Details**

The expression evaluator in [tools/pnnx/src/pass_level5/eval_expression.cpp:63-1079]() handles:

| Operation | Implementation | Example |
|-----------|----------------|---------|
| `size(@i,dim)` | Query `op->inputs[i]->shape[dim]` | `size(@0,0)` → `8` if shape is `[8,256]` |
| Arithmetic | Execute C++ operators | `2+3*4` → `14` |
| Type cast | Convert types | `int(3.7)` → `3` |
| Math functions | Use `<cmath>` | `ceil(3.2)` → `4` |

Sources: [tools/pnnx/src/pass_level5.cpp:68-164](), [tools/pnnx/src/pass_level5/eval_expression.cpp:63-1079](), [tools/pnnx/src/CMakeLists.txt:354-412]()

## Pass NCNN: Backend Conversion

The `pass_ncnn()` function in [tools/pnnx/src/pass_ncnn.cpp:75-159]() converts PNNX IR to ncnn format using 167+ passes and graph rewriters.

**ncnn-Specific Transformations**

| Transformation | File | Purpose |
|----------------|------|---------|
| `expand_expression` | [tools/pnnx/src/pass_ncnn/expand_expression.cpp:54-1043]() | Expand `pnnx.Expression` to ncnn primitive ops (BinaryOp, UnaryOp) |
| `solve_batch_index` | [tools/pnnx/src/pass_ncnn/solve_batch_index.cpp:123-482]() | Track batch dimension index through graph, insert permute when needed |

**solve_batch_index() Algorithm**

ncnn assumes batch dimension at index 0. The solver in [tools/pnnx/src/pass_ncnn/solve_batch_index.cpp:123-482]() propagates batch index:

```mermaid
graph TB
    Start["For each operand with __batch_index"]
    
    Start --> Forward["solve_batch_index_forward(operand)<br/>{<br/>  for each consumer op:<br/>    if (Tensor.permute)<br/>      batch_index_permuted = dims[batch_index]<br/>    else if (torch.transpose)<br/>      swap batch_index with transposed dim<br/>    else if (Tensor.reshape)<br/>      infer new batch_index from shape<br/>}"]
    
    Forward --> Backward["solve_batch_index_backward(operand)<br/>{<br/>  for each producer op:<br/>    propagate batch_index in reverse<br/>}"]
```

Sources: [tools/pnnx/src/pass_ncnn.cpp:75-159](), [tools/pnnx/src/pass_ncnn/solve_batch_index.cpp:123-482](), [tools/pnnx/src/pass_ncnn/expand_expression.cpp:54-1043](), [tools/pnnx/src/CMakeLists.txt:414-625]()

---

# Page: PNNX Intermediate Representation

# PNNX Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/developer-guide/operators.md](docs/developer-guide/operators.md)
- [python/tests/test_extractor.py](python/tests/test_extractor.py)
- [src/layer/convolution1d.cpp](src/layer/convolution1d.cpp)
- [src/layer/convolutiondepthwise1d.cpp](src/layer/convolutiondepthwise1d.cpp)
- [src/layer/convolutiondepthwise1d.h](src/layer/convolutiondepthwise1d.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test_convolutiondepthwise1d.cpp](tests/test_convolutiondepthwise1d.cpp)
- [tools/pnnx/README.md](tools/pnnx/README.md)
- [tools/pnnx/python/README.md](tools/pnnx/python/README.md)
- [tools/pnnx/python/examples/convert.py](tools/pnnx/python/examples/convert.py)
- [tools/pnnx/python/examples/export.py](tools/pnnx/python/examples/export.py)
- [tools/pnnx/python/pnnx/__init__.py](tools/pnnx/python/pnnx/__init__.py)
- [tools/pnnx/python/pnnx/utils/__init__.py](tools/pnnx/python/pnnx/utils/__init__.py)
- [tools/pnnx/python/pnnx/utils/convert.py](tools/pnnx/python/pnnx/utils/convert.py)
- [tools/pnnx/python/pnnx/utils/export.py](tools/pnnx/python/pnnx/utils/export.py)
- [tools/pnnx/python/pnnx/utils/utils.py](tools/pnnx/python/pnnx/utils/utils.py)
- [tools/pnnx/python/requirements.txt](tools/pnnx/python/requirements.txt)
- [tools/pnnx/python/setup.py](tools/pnnx/python/setup.py)
- [tools/pnnx/python/tests/test_convert.py](tools/pnnx/python/tests/test_convert.py)
- [tools/pnnx/python/tests/test_dynamicinput_convert.py](tools/pnnx/python/tests/test_dynamicinput_convert.py)
- [tools/pnnx/python/tests/test_dynamicinput_export.py](tools/pnnx/python/tests/test_dynamicinput_export.py)
- [tools/pnnx/python/tests/test_export.py](tools/pnnx/python/tests/test_export.py)
- [tools/pnnx/python/tests/test_naiveinput_convert.py](tools/pnnx/python/tests/test_naiveinput_convert.py)
- [tools/pnnx/python/tests/test_naiveinput_export.py](tools/pnnx/python/tests/test_naiveinput_export.py)
- [tools/pnnx/src/CMakeLists.txt](tools/pnnx/src/CMakeLists.txt)
- [tools/pnnx/src/ir.cpp](tools/pnnx/src/ir.cpp)
- [tools/pnnx/src/load_onnx.cpp](tools/pnnx/src/load_onnx.cpp)
- [tools/pnnx/src/pass_level1/nn_Upsample.cpp](tools/pnnx/src/pass_level1/nn_Upsample.cpp)
- [tools/pnnx/src/pass_level2.cpp](tools/pnnx/src/pass_level2.cpp)
- [tools/pnnx/src/pass_level2/F_gelu.cpp](tools/pnnx/src/pass_level2/F_gelu.cpp)
- [tools/pnnx/src/pass_level2/F_grid_sample.cpp](tools/pnnx/src/pass_level2/F_grid_sample.cpp)
- [tools/pnnx/src/pass_level2/F_group_norm.cpp](tools/pnnx/src/pass_level2/F_group_norm.cpp)
- [tools/pnnx/src/pass_level2/F_hardsigmoid.cpp](tools/pnnx/src/pass_level2/F_hardsigmoid.cpp)
- [tools/pnnx/src/pass_level2/F_hardswish.cpp](tools/pnnx/src/pass_level2/F_hardswish.cpp)
- [tools/pnnx/src/pass_level2/F_hardtanh.cpp](tools/pnnx/src/pass_level2/F_hardtanh.cpp)
- [tools/pnnx/src/pass_level2/F_instance_norm.cpp](tools/pnnx/src/pass_level2/F_instance_norm.cpp)
- [tools/pnnx/src/pass_level2/F_interpolate.cpp](tools/pnnx/src/pass_level2/F_interpolate.cpp)
- [tools/pnnx/src/pass_level2/F_leaky_relu.cpp](tools/pnnx/src/pass_level2/F_leaky_relu.cpp)
- [tools/pnnx/src/pass_level2/F_linear.cpp](tools/pnnx/src/pass_level2/F_linear.cpp)
- [tools/pnnx/src/pass_level2/F_local_response_norm.cpp](tools/pnnx/src/pass_level2/F_local_response_norm.cpp)
- [tools/pnnx/src/pass_level2/F_mish.cpp](tools/pnnx/src/pass_level2/F_mish.cpp)
- [tools/pnnx/src/pass_level2/F_pad.cpp](tools/pnnx/src/pass_level2/F_pad.cpp)
- [tools/pnnx/src/pass_level2/F_relu.cpp](tools/pnnx/src/pass_level2/F_relu.cpp)
- [tools/pnnx/src/pass_level2/F_relu6.cpp](tools/pnnx/src/pass_level2/F_relu6.cpp)
- [tools/pnnx/src/pass_level2/F_rms_norm.cpp](tools/pnnx/src/pass_level2/F_rms_norm.cpp)
- [tools/pnnx/src/pass_level2/Tensor_size.cpp](tools/pnnx/src/pass_level2/Tensor_size.cpp)
- [tools/pnnx/src/pass_level2/Tensor_slice.cpp](tools/pnnx/src/pass_level2/Tensor_slice.cpp)
- [tools/pnnx/src/pass_level2/torch_bmm.cpp](tools/pnnx/src/pass_level2/torch_bmm.cpp)
- [tools/pnnx/src/pass_level2/torch_clamp.cpp](tools/pnnx/src/pass_level2/torch_clamp.cpp)
- [tools/pnnx/src/pass_level2/torch_max.cpp](tools/pnnx/src/pass_level2/torch_max.cpp)
- [tools/pnnx/src/pass_level2/torch_mean.cpp](tools/pnnx/src/pass_level2/torch_mean.cpp)
- [tools/pnnx/src/pass_level2/torch_min.cpp](tools/pnnx/src/pass_level2/torch_min.cpp)
- [tools/pnnx/src/pass_level2/torch_mm.cpp](tools/pnnx/src/pass_level2/torch_mm.cpp)
- [tools/pnnx/src/pass_level2/torch_normal.cpp](tools/pnnx/src/pass_level2/torch_normal.cpp)
- [tools/pnnx/src/pass_level2/torch_prod.cpp](tools/pnnx/src/pass_level2/torch_prod.cpp)
- [tools/pnnx/src/pass_level2/torch_sum.cpp](tools/pnnx/src/pass_level2/torch_sum.cpp)
- [tools/pnnx/src/pass_level3.cpp](tools/pnnx/src/pass_level3.cpp)
- [tools/pnnx/src/pass_level3.h](tools/pnnx/src/pass_level3.h)
- [tools/pnnx/src/pass_level3/assign_unique_name.cpp](tools/pnnx/src/pass_level3/assign_unique_name.cpp)
- [tools/pnnx/src/pass_level3/assign_unique_name.h](tools/pnnx/src/pass_level3/assign_unique_name.h)
- [tools/pnnx/src/pass_level3/fuse_expression.cpp](tools/pnnx/src/pass_level3/fuse_expression.cpp)
- [tools/pnnx/src/pass_level3/fuse_expression.h](tools/pnnx/src/pass_level3/fuse_expression.h)
- [tools/pnnx/src/pass_level5.cpp](tools/pnnx/src/pass_level5.cpp)
- [tools/pnnx/src/pass_level5/eliminate_reshape_shape_expression.cpp](tools/pnnx/src/pass_level5/eliminate_reshape_shape_expression.cpp)
- [tools/pnnx/src/pass_level5/eval_expression.cpp](tools/pnnx/src/pass_level5/eval_expression.cpp)
- [tools/pnnx/src/pass_level5/fold_constants.cpp](tools/pnnx/src/pass_level5/fold_constants.cpp)
- [tools/pnnx/src/pass_level5/fuse_channel_shuffle.cpp](tools/pnnx/src/pass_level5/fuse_channel_shuffle.cpp)
- [tools/pnnx/src/pass_level5/fuse_layernorm.cpp](tools/pnnx/src/pass_level5/fuse_layernorm.cpp)
- [tools/pnnx/src/pass_level5/fuse_scaled_dot_product_attention.cpp](tools/pnnx/src/pass_level5/fuse_scaled_dot_product_attention.cpp)
- [tools/pnnx/src/pass_level5/fuse_select_to_unbind.cpp](tools/pnnx/src/pass_level5/fuse_select_to_unbind.cpp)
- [tools/pnnx/src/pass_level5/fuse_slice_copy.cpp](tools/pnnx/src/pass_level5/fuse_slice_copy.cpp)
- [tools/pnnx/src/pass_level5/fuse_slice_indices.cpp](tools/pnnx/src/pass_level5/fuse_slice_indices.cpp)
- [tools/pnnx/src/pass_ncnn.cpp](tools/pnnx/src/pass_ncnn.cpp)
- [tools/pnnx/src/pass_ncnn/F_conv1d.cpp](tools/pnnx/src/pass_ncnn/F_conv1d.cpp)
- [tools/pnnx/src/pass_ncnn/F_interpolate.cpp](tools/pnnx/src/pass_ncnn/F_interpolate.cpp)
- [tools/pnnx/src/pass_ncnn/F_scaled_dot_product_attention.cpp](tools/pnnx/src/pass_ncnn/F_scaled_dot_product_attention.cpp)
- [tools/pnnx/src/pass_ncnn/convert_Tensor_slice.cpp](tools/pnnx/src/pass_ncnn/convert_Tensor_slice.cpp)
- [tools/pnnx/src/pass_ncnn/convert_Tensor_slice_copy.cpp](tools/pnnx/src/pass_ncnn/convert_Tensor_slice_copy.cpp)
- [tools/pnnx/src/pass_ncnn/convert_attribute.cpp](tools/pnnx/src/pass_ncnn/convert_attribute.cpp)
- [tools/pnnx/src/pass_ncnn/expand_expression.cpp](tools/pnnx/src/pass_ncnn/expand_expression.cpp)
- [tools/pnnx/src/pass_ncnn/fuse_convert_shufflechannel_slice.cpp](tools/pnnx/src/pass_ncnn/fuse_convert_shufflechannel_slice.cpp)
- [tools/pnnx/src/pass_ncnn/nn_Upsample.cpp](tools/pnnx/src/pass_ncnn/nn_Upsample.cpp)
- [tools/pnnx/src/pass_ncnn/solve_batch_index.cpp](tools/pnnx/src/pass_ncnn/solve_batch_index.cpp)
- [tools/pnnx/src/pass_ncnn/torch_bmm.cpp](tools/pnnx/src/pass_ncnn/torch_bmm.cpp)
- [tools/pnnx/src/pass_ncnn/torch_max.cpp](tools/pnnx/src/pass_ncnn/torch_max.cpp)
- [tools/pnnx/src/pass_ncnn/torch_min.cpp](tools/pnnx/src/pass_ncnn/torch_min.cpp)
- [tools/pnnx/src/pass_ncnn/torch_mm.cpp](tools/pnnx/src/pass_ncnn/torch_mm.cpp)
- [tools/pnnx/src/pass_onnx.cpp](tools/pnnx/src/pass_onnx.cpp)
- [tools/pnnx/src/pass_onnx/dead_code_elimination.cpp](tools/pnnx/src/pass_onnx/dead_code_elimination.cpp)
- [tools/pnnx/src/pass_onnx/eliminate_noop.cpp](tools/pnnx/src/pass_onnx/eliminate_noop.cpp)
- [tools/pnnx/src/pass_onnx/eliminate_noop.h](tools/pnnx/src/pass_onnx/eliminate_noop.h)
- [tools/pnnx/src/pass_onnx/fold_constants.cpp](tools/pnnx/src/pass_onnx/fold_constants.cpp)
- [tools/pnnx/src/pass_onnx/fold_constants.h](tools/pnnx/src/pass_onnx/fold_constants.h)
- [tools/pnnx/src/pass_onnx/fuse_constant_as_attribute.cpp](tools/pnnx/src/pass_onnx/fuse_constant_as_attribute.cpp)
- [tools/pnnx/src/pass_onnx/shape_inference.cpp](tools/pnnx/src/pass_onnx/shape_inference.cpp)
- [tools/pnnx/src/save_ncnn.cpp](tools/pnnx/src/save_ncnn.cpp)
- [tools/pnnx/src/save_ncnn.h](tools/pnnx/src/save_ncnn.h)
- [tools/pnnx/src/save_onnx.cpp](tools/pnnx/src/save_onnx.cpp)
- [tools/pnnx/src/save_onnx.h](tools/pnnx/src/save_onnx.h)
- [tools/pnnx/tests/CMakeLists.txt](tools/pnnx/tests/CMakeLists.txt)
- [tools/pnnx/tests/ncnn/CMakeLists.txt](tools/pnnx/tests/ncnn/CMakeLists.txt)
- [tools/pnnx/tests/ncnn/test_Tensor_slice_copy.py](tools/pnnx/tests/ncnn/test_Tensor_slice_copy.py)
- [tools/pnnx/tests/ncnn/test_nn_Upsample.py](tools/pnnx/tests/ncnn/test_nn_Upsample.py)
- [tools/pnnx/tests/ncnn/test_torch_mm.py](tools/pnnx/tests/ncnn/test_torch_mm.py)
- [tools/pnnx/tests/onnx/CMakeLists.txt](tools/pnnx/tests/onnx/CMakeLists.txt)
- [tools/pnnx/tests/onnx/test_F_group_norm.py](tools/pnnx/tests/onnx/test_F_group_norm.py)
- [tools/pnnx/tests/onnx/test_F_hardshrink.py](tools/pnnx/tests/onnx/test_F_hardshrink.py)
- [tools/pnnx/tests/onnx/test_F_hardsigmoid.py](tools/pnnx/tests/onnx/test_F_hardsigmoid.py)
- [tools/pnnx/tests/onnx/test_F_hardswish.py](tools/pnnx/tests/onnx/test_F_hardswish.py)
- [tools/pnnx/tests/onnx/test_F_interpolate.py](tools/pnnx/tests/onnx/test_F_interpolate.py)
- [tools/pnnx/tests/onnx/test_nn_Hardshrink.py](tools/pnnx/tests/onnx/test_nn_Hardshrink.py)
- [tools/pnnx/tests/onnx/test_nn_Hardsigmoid.py](tools/pnnx/tests/onnx/test_nn_Hardsigmoid.py)
- [tools/pnnx/tests/onnx/test_nn_Upsample.py](tools/pnnx/tests/onnx/test_nn_Upsample.py)
- [tools/pnnx/tests/onnx/test_onnx_activation_ops.py](tools/pnnx/tests/onnx/test_onnx_activation_ops.py)
- [tools/pnnx/tests/onnx/test_onnx_layout_ops.py](tools/pnnx/tests/onnx/test_onnx_layout_ops.py)
- [tools/pnnx/tests/onnx/test_onnx_normalize_ops.py](tools/pnnx/tests/onnx/test_onnx_normalize_ops.py)
- [tools/pnnx/tests/onnx/test_onnx_opset21_ops.py](tools/pnnx/tests/onnx/test_onnx_opset21_ops.py)
- [tools/pnnx/tests/test_F_gelu.py](tools/pnnx/tests/test_F_gelu.py)
- [tools/pnnx/tests/test_F_hardsigmoid.py](tools/pnnx/tests/test_F_hardsigmoid.py)
- [tools/pnnx/tests/test_F_hardswish.py](tools/pnnx/tests/test_F_hardswish.py)
- [tools/pnnx/tests/test_F_interpolate.py](tools/pnnx/tests/test_F_interpolate.py)
- [tools/pnnx/tests/test_Tensor_index_put.py](tools/pnnx/tests/test_Tensor_index_put.py)
- [tools/pnnx/tests/test_Tensor_slice_copy.py](tools/pnnx/tests/test_Tensor_slice_copy.py)
- [tools/pnnx/tests/test_nn_Upsample.py](tools/pnnx/tests/test_nn_Upsample.py)
- [tools/pnnx/tests/test_torch_mm.py](tools/pnnx/tests/test_torch_mm.py)

</details>



This page documents the internal graph IR used by the PNNX converter: the C++ classes that represent the computation graph in memory, the `.pnnx.param` and `.pnnx.bin` on-disk serialization formats, Python script generation via `Graph::python`, and the ncnn output path via `save_ncnn`. PNNX provides an open model format for PyTorch, defining a computation graph and high-level operators that strictly match PyTorch's Python API [tools/pnnx/README.md:1-2]().

---

## Core IR Classes

All IR classes live in the `pnnx` namespace and are declared in [tools/pnnx/src/ir.h]() and implemented in [tools/pnnx/src/ir.cpp]().

**Class relationship overview:**

```mermaid
classDiagram
    class "Graph" {
        +ops : vector~Operator*~
        +operands : vector~Operand*~
        +load(parampath, binpath) int
        +save(parampath, binpath) int
        +python(pypath, binpath, input_shapes) int
        +new_operator(type, name) Operator*
        +get_operator(name) Operator*
        +new_operand(name) Operand*
        +get_operand(name) Operand*
    }
    class "Operator" {
        +type : string
        +name : string
        +inputs : vector~Operand*~
        +outputs : vector~Operand*~
        +inputnames : vector~string~
        +params : map~string, Parameter~
        +attrs : map~string, Attribute~
        +has_param(key) bool
        +has_attr(key) bool
        +has_input(key) bool
        +named_input(key) Operand*
    }
    class "Operand" {
        +producer : Operator*
        +consumers : vector~Operator*~
        +name : string
        +type : int
        +shape : vector~int~
        +params : map~string, Parameter~
    }
    class "Parameter" {
        +type : int
        +b : bool
        +i : int
        +f : float
        +s : string
        +ai : vector~int~
        +af : vector~float~
        +as : vector~string~
        +c : complex~float~
        +ac : vector~complex~float~~
        +parse_from_string(value) Parameter
        +encode_to_string(param) string
    }
    class "Attribute" {
        +type : int
        +shape : vector~int~
        +data : vector~char~
        +elemsize() size_t
        +elemcount() int
        +get_float32_data() vector~float~
        +set_float32_data(data) void
    }
    "Graph" "1" --> "*" "Operator" : owns (ops)
    "Graph" "1" --> "*" "Operand" : owns (operands)
    "Operator" --> "*" "Operand" : inputs / outputs
    "Operator" --> "*" "Parameter" : params map
    "Operator" --> "*" "Attribute" : attrs map
    "Operand" --> "Operator" : producer
    "Operand" --> "*" "Operator" : consumers
    "Operand" --> "*" "Parameter" : params map (metadata)
```

Sources: [tools/pnnx/src/ir.h:46-243](), [tools/pnnx/src/ir.cpp:1-627]()

---

### Parameter

`Parameter` stores a scalar or array value associated with an operator (e.g., `kernel_size=(3,3)`, `groups=1`). The active field is determined by the `type` discriminant [tools/pnnx/src/ir.h:46-73]().

| `type` | C++ field | Description | Serialized example |
|--------|-----------|-------------|-------------------|
| `0` | — | None / absent | `None` |
| `1` | `b` | bool | `True` / `False` |
| `2` | `i` | int | `3` |
| `3` | `f` | float | `1.000000e+00` |
| `4` | `s` | string (or `%%-prefixed symbolic ref) | `nearest` |
| `5` | `ai` | vector\<int\> | `(1,2,3)` |
| `6` | `af` | vector\<float\> | `(1.0,2.0)` |
| `7` | `as` | vector\<string\> | `(a,b,c)` |
| `10` | `c` | complex\<float\> | `1.0e+00+2.0e+00j` |
| `11` | `ac` | vector\<complex\<float\>\> | `(1.0e+00+2.0e+00j,...)` |

**Parsing and encoding:**

- `Parameter::parse_from_string(const std::string& value)` [tools/pnnx/src/ir.cpp:316-395](): Parses serialized string representations into `Parameter` objects.
- `Parameter::encode_to_string(const Parameter& param)` [tools/pnnx/src/ir.cpp:397-481](): Converts `Parameter` back to string form for the `.pnnx.param` file.

Sources: [tools/pnnx/src/ir.h:46-130](), [tools/pnnx/src/ir.cpp:316-481]()

---

### Attribute

`Attribute` stores named tensors like weights and biases. Data is held as a raw `vector<char>` buffer with a separate `shape` and integer `type` code [tools/pnnx/src/ir.h:132-154]().

| `type` | String | `elemsize` (bytes) | NumPy dtype |
|--------|--------|--------------------| ------------|
| `1` | `f32` | 4 | `float32` |
| `2` | `f64` | 8 | `float64` |
| `3` | `f16` | 2 | `float16` |
| `4` | `i32` | 4 | `int32` |
| `5` | `i64` | 8 | `int64` |
| `13` | `bf16` | 2 | `bfloat16` |

**Key methods:**

- `elemsize()` [tools/pnnx/src/ir.cpp:93-109](): Returns bytes per element.
- `elemcount()` [tools/pnnx/src/ir.cpp:184-196](): Returns total number of elements.
- `get_float32_data()` [tools/pnnx/src/ir.cpp:198-230](): Extracts data as `vector<float>`, performing type conversion if necessary.
- `set_float32_data()` [tools/pnnx/src/ir.cpp:232-262](): Writes data from `vector<float>` to the internal buffer.

Sources: [tools/pnnx/src/ir.h:132-181](), [tools/pnnx/src/ir.cpp:39-314]()

---

### Operand

`Operand` represents a tensor value flowing between operators [tools/pnnx/src/ir.h:183-206]().

- `producer`: the `Operator*` that creates this value.
- `consumers`: list of `Operator*` that use this value.
- `name`: unique identifier.
- `type`: element data type code [tools/pnnx/src/ir.cpp:111-127]().
- `shape`: dimension list.
- `params`: metadata map, used for batch index resolution and symbolic shape names.

Sources: [tools/pnnx/src/ir.h:183-206](), [tools/pnnx/src/ir.cpp:565-627]()

---

### Operator

`Operator` is a computation node [tools/pnnx/src/ir.h:208-232]().

- `type`: string identifying the operation (e.g., `nn.Conv2d`, `pnnx.Expression`).
- `name`: unique instance name.
- `inputs` / `outputs`: ordered lists of `Operand*`.
- `params`: operator hyperparameters (stored as `Parameter`).
- `attrs`: weight tensors (stored as `Attribute`).

Sources: [tools/pnnx/src/ir.h:208-232](), [tools/pnnx/src/ir.cpp:483-518]()

---

## Pattern Matching and Expression Fusion

PNNX preserves complex math expressions as single `pnnx.Expression` operators. This is handled by the `fuse_expression` pass and the `eval_expression` utility.

**Expression logic:**
- `operand_maybe_tensor`: Predicate used to determine if an operand should be part of a fused expression or remain a distinct tensor operation [tools/pnnx/src/pass_level3/fuse_expression.cpp:30-179]().
- `eval_expression`: Simplifies constant expressions (e.g., `size(input, 0) + 1`) during level 5 passes. It supports standard math functions like `ceil`, `floor`, `round`, and `trunc` [tools/pnnx/src/pass_level5/eval_expression.cpp:220-263]().

The level 5 pass orchestrates various fusions including `fuse_constant_expression`, `fuse_channel_shuffle`, and `fuse_multiheadattention` [tools/pnnx/src/pass_level5.cpp:72-153]().

Sources: [tools/pnnx/src/pass_level3/fuse_expression.cpp:181-233](), [tools/pnnx/src/pass_level5/eval_expression.cpp:63-263](), [tools/pnnx/src/pass_level5.cpp:68-164]()

---

## ncnn Backend Conversion and Batch Index Resolution

The final stage involves lowering PNNX IR to ncnn-specific operators via `pass_ncnn`.

**Batch Index Resolution:**
The `solve_batch_index.cpp` pass propagates batch dimension information through the graph.
- `is_known_operator_with_batch_index_0`: Identifies operators like `F.conv2d`, `nn.BatchNorm2d`, and `nn.Linear` that strictly follow batch-first conventions [tools/pnnx/src/pass_ncnn/solve_batch_index.cpp:12-116]().
- `solve_batch_index_forward`: Propagates the `__batch_index` parameter, accounting for transformations like `Tensor.permute` or `torch.transpose` [tools/pnnx/src/pass_ncnn/solve_batch_index.cpp:124-202]().

**ONNX Frontend:**
PNNX can also load models from ONNX. The `load_onnx.cpp` frontend parses ONNX nodes and maps them into PNNX IR, followed by specific ONNX optimization passes like `pass_onnx/fold_constants.cpp` and `pass_onnx/shape_inference.cpp`.

Sources: [tools/pnnx/src/pass_ncnn/solve_batch_index.cpp:1-202](), [tools/pnnx/src/pass_onnx.cpp:1-50](), [tools/pnnx/src/CMakeLists.txt:4-110]()

---

## Conversion Pipeline Flow

The diagram below maps the full lifecycle of the `Graph` object through the conversion steps:

```mermaid
flowchart TD
    init["pnnx::Graph pnnx_graph"]
    load_ts["load_torchscript(...)"]
    load_onnx["load_onnx(...)"]
    pl0["pass_level0 (Shape Inference)"]
    pl1["pass_level1 (Module Fusion)"]
    pl2["pass_level2 (Functionization)"]
    pl3["pass_level3 (Expression Fusion)"]
    pl5["pass_level5 (Graph Optimization)"]
    save_pnnx["pnnx_graph.save(.pnnx.param)"]
    pass_ncnn_fn["pass_ncnn (ncnn conversion)"]
    solve_batch["solve_batch_index"]
    save_ncnn_fn["save_ncnn(.ncnn.param)"]

    init --> load_ts
    init --> load_onnx
    load_ts --> pl0
    load_onnx --> pl0
    pl0 --> pl1
    pl1 --> pl2
    pl2 --> pl3
    pl3 --> pl5
    pl5 --> save_pnnx
    pl5 --> pass_ncnn_fn
    pass_ncnn_fn --> solve_batch
    solve_batch --> save_ncnn_fn
```

Sources: [tools/pnnx/src/CMakeLists.txt:4-160](), [tools/pnnx/src/pass_level5.cpp:68-164](), [tools/pnnx/src/pass_ncnn/solve_batch_index.cpp:4-10]()

---

# Page: ONNX, MXNet, Caffe, Darknet, and MLIR Converters

# ONNX, MXNet, Caffe, Darknet, and MLIR Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/efficientnetv2_b0.param](benchmark/efficientnetv2_b0.param)
- [benchmark/yolov4-tiny.param](benchmark/yolov4-tiny.param)
- [build-android.cmd](build-android.cmd)
- [docs/Home.md](docs/Home.md)
- [docs/developer-guide/layer-feat-mask.md](docs/developer-guide/layer-feat-mask.md)
- [docs/how-to-use-and-FAQ/build-minimal-library.md](docs/how-to-use-and-FAQ/build-minimal-library.md)
- [docs/how-to-use-and-FAQ/use-ncnn-with-alexnet.md](docs/how-to-use-and-FAQ/use-ncnn-with-alexnet.md)
- [docs/how-to-use-and-FAQ/use-ncnn-with-alexnet.zh.md](docs/how-to-use-and-FAQ/use-ncnn-with-alexnet.zh.md)
- [examples/synset_words.txt](examples/synset_words.txt)
- [examples/yolov4.cpp](examples/yolov4.cpp)
- [tools/caffe/caffe.proto](tools/caffe/caffe.proto)
- [tools/caffe/caffe2ncnn.cpp](tools/caffe/caffe2ncnn.cpp)
- [tools/darknet/README.md](tools/darknet/README.md)
- [tools/darknet/darknet2ncnn.cpp](tools/darknet/darknet2ncnn.cpp)
- [tools/keras/readme.md](tools/keras/readme.md)
- [tools/mlir/CMakeLists.txt](tools/mlir/CMakeLists.txt)
- [tools/mlir/fix_td.sh](tools/mlir/fix_td.sh)
- [tools/mlir/mlir2ncnn.cpp](tools/mlir/mlir2ncnn.cpp)
- [tools/mlir/ncnn_dialect.cpp](tools/mlir/ncnn_dialect.cpp)
- [tools/mlir/ncnn_dialect.h](tools/mlir/ncnn_dialect.h)
- [tools/mlir/ncnn_ops.td](tools/mlir/ncnn_ops.td)
- [tools/mlir/ncnn_rewriter.cpp](tools/mlir/ncnn_rewriter.cpp)
- [tools/mlir/ncnn_rewriter.td](tools/mlir/ncnn_rewriter.td)
- [tools/mlir/tf_attributes.cc](tools/mlir/tf_attributes.cc)
- [tools/mlir/tf_attributes.h](tools/mlir/tf_attributes.h)
- [tools/mlir/tf_dialect.cpp](tools/mlir/tf_dialect.cpp)
- [tools/mlir/tf_dialect.h](tools/mlir/tf_dialect.h)
- [tools/mlir/tf_generated_ops.td](tools/mlir/tf_generated_ops.td)
- [tools/mlir/tf_op_base.td](tools/mlir/tf_op_base.td)
- [tools/mlir/tf_ops.td](tools/mlir/tf_ops.td)
- [tools/mlir/tf_side_effects.h](tools/mlir/tf_side_effects.h)
- [tools/mlir/tf_traits.h](tools/mlir/tf_traits.h)
- [tools/mlir/tf_types.cc](tools/mlir/tf_types.cc)
- [tools/mlir/tf_types.h](tools/mlir/tf_types.h)
- [tools/modelwriter.h](tools/modelwriter.h)
- [tools/mxnet/mxnet2ncnn.cpp](tools/mxnet/mxnet2ncnn.cpp)
- [tools/ncnnoptimize.cpp](tools/ncnnoptimize.cpp)
- [tools/onnx/onnx2ncnn.cpp](tools/onnx/onnx2ncnn.cpp)
- [tools/quantize/ncnn2int8.cpp](tools/quantize/ncnn2int8.cpp)

</details>



## Purpose and Scope

This document describes the legacy model converters that translate trained neural networks from external frameworks (ONNX, MXNet, Caffe, Darknet, and MLIR) into ncnn's native format. These converters parse framework-specific model representations, perform graph-level optimizations through fusion passes, and emit ncnn `.param` (text configuration) and `.bin` (binary weights) files.

For modern PyTorch model conversion, see [6.2 PNNX PyTorch Converter Architecture](). For post-conversion optimization, see [6.5 Model Optimization Tools]().

---

## Converter Architecture

The legacy converters share a common pipeline: parsing framework-specific formats (Protobuf, JSON, CFG, or MLIR IR), building an internal graph representation, performing fusion optimizations, and serializing to ncnn formats using classes like `ModelWriter`.

**Converter Pipeline Architecture**

```mermaid
graph TB
    subgraph Input["Input Model Formats"]
        OnnxModel[".onnx file<br/>onnx::ModelProto"]
        MXNetModel[".json + .params<br/>MXNetNode MXNetParam"]
        CaffeModel[".prototxt + .caffemodel<br/>caffe::NetParameter"]
        DarknetModel[".cfg + .weights<br/>Section structures"]
        MLIRModel[".mlir file<br/>mlir::OwningModuleRef"]
    end
    
    subgraph Parsing["Format-Specific Parsing"]
        OnnxParser["read_proto_from_binary<br/>onnx2ncnn.cpp:19"]
        MXNetParser["read_mxnet_json<br/>mxnet2ncnn.cpp:342"]
        CaffeParser["read_proto_from_text:23<br/>read_proto_from_binary:40"]
        DarknetParser["load_cfg<br/>darknet2ncnn.cpp:198"]
        MLIRParser["mlir::parseSourceFile<br/>mlir2ncnn.cpp:253"]
    end
    
    subgraph GraphRep["Internal Graph Representation"]
        OnnxGraph["std::map weights<br/>std::map node_reference<br/>std::set blob_names"]
        MXNetGraph["std::vector MXNetNode<br/>std::vector MXNetParam"]
        CaffeGraph["caffe::NetParameter proto<br/>caffe::NetParameter net"]
        DarknetGraph["std::deque Section* dnet"]
        MLIRGraph["mlir::FuncOp main_fn<br/>mlir::Block bb"]
    end
    
    subgraph Fusion["Graph Fusion Optimizations"]
        OnnxFuse["fuse_shufflechannel:524<br/>fuse_hardswish:729<br/>fuse_swish:1018"]
        MXNetFuse["fuse_shufflechannel:795<br/>fuse_hardsigmoid_hardswish:873"]
        CaffeFuse["bottom_reference counting<br/>Split layer insertion"]
        MLIRFuse["createNCNNOptimizePass<br/>mlir2ncnn.cpp:257"]
    end
    
    subgraph Output["NCNN Output Files"]
        ParamFile["ncnn.param<br/>7767517 magic"]
        BinFile["ncnn.bin<br/>binary weight data"]
    end
    
    OnnxModel --> OnnxParser
    MXNetModel --> MXNetParser
    CaffeModel --> CaffeParser
    DarknetModel --> DarknetParser
    MLIRModel --> MLIRParser
    
    OnnxParser --> OnnxGraph
    MXNetParser --> MXNetGraph
    CaffeParser --> CaffeGraph
    DarknetParser --> DarknetGraph
    MLIRParser --> MLIRGraph
    
    OnnxGraph --> OnnxFuse
    MXNetGraph --> MXNetFuse
    MLIRGraph --> MLIRFuse
    
    OnnxFuse --> Output
    MXNetFuse --> Output
    CaffeFuse --> Output
    MLIRFuse --> Output
```

Sources: [tools/onnx/onnx2ncnn.cpp:19-42](), [tools/mxnet/mxnet2ncnn.cpp:342-383](), [tools/caffe/caffe2ncnn.cpp:23-63](), [tools/darknet/darknet2ncnn.cpp:198-237](), [tools/mlir/mlir2ncnn.cpp:235-262]()

---

## ONNX Converter (onnx2ncnn)

### Attribute Extraction
The converter provides helper functions to extract typed attributes from `onnx::NodeProto` and `onnx::TensorProto`.

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_node_attr_i` | Extract integer attribute | `int` |
| `get_node_attr_f` | Extract float attribute | `float` |
| `get_node_attr_ai` | Extract integer array | `std::vector<int>` |
| `get_node_attr_af` | Extract float array | `std::vector<float>` |
| `get_node_attr_from_input_f` | Extract scalar from TensorProto | `float` |
| `get_node_attr_from_input_ai` | Extract int array from TensorProto | `std::vector<int>` |

Sources: [tools/onnx/onnx2ncnn.cpp:44-64](), [tools/onnx/onnx2ncnn.cpp:79-99](), [tools/onnx/onnx2ncnn.cpp:101-113](), [tools/onnx/onnx2ncnn.cpp:157-224](), [tools/onnx/onnx2ncnn.cpp:226-277]()

### ONNX-Specific Fusion Passes
`onnx2ncnn` performs graph-rewriting passes to map complex ONNX sequences to optimized ncnn layers.

*   **Weight Reshape/Transpose**: Fuses Reshape [tools/onnx/onnx2ncnn.cpp:404-451]() or Transpose [tools/onnx/onnx2ncnn.cpp:453-522]() operations directly into the constant weight data.
*   **ShuffleChannel**: Detects the `Reshape -> Transpose -> Reshape` pattern and converts it to a single `ShuffleChannel` layer [tools/onnx/onnx2ncnn.cpp:524-650]().
*   **HardSwish/HardSigmoid**: Detects sequences like `Add(+3) -> Clip(0,6) -> Mul(x) -> Div(6)` and converts them to `HardSwish` [tools/onnx/onnx2ncnn.cpp:729-902]().
*   **Swish**: Fuses `Sigmoid -> Mul` into a `Swish` layer [tools/onnx/onnx2ncnn.cpp:1018-1059]().

---

## MXNet Converter (mxnet2ncnn)

### Internal Representation
MXNet models are parsed into `MXNetNode` and `MXNetParam` structures. The `MXNetNode` class includes an `AttrProxy` for convenient attribute access [tools/mxnet/mxnet2ncnn.cpp:20-50]().

**MXNet Converter Entity Mapping**

```mermaid
classDiagram
    class MXNetNode {
        +string op
        +string name
        +map~string,string~ attrs
        +vector~int~ inputs
        +attr_i(char* key) int
        +attr_f(char* key) float
        +attr_ai(char* key) vector~int~
        +weight(int i) vector~float~
    }
    class MXNetParam {
        +string name
        +vector~float~ data
        +string init
    }
    class AttrProxy {
        +MXNetNode* _n
        +char* _key
        +operator int()
        +operator float()
    }
    MXNetNode *-- AttrProxy : creates
    MXNetNode ..> MXNetParam : links weights via name
```

Sources: [tools/mxnet/mxnet2ncnn.cpp:14-87]()

---

## Caffe Converter (caffe2ncnn)

### In-Place Operation Handling
Caffe allows layers to have the same name for input (bottom) and output (top) blobs. ncnn requires unique blob names for non-in-place operations. `caffe2ncnn` tracks `bottom_reference` counts [tools/caffe/caffe2ncnn.cpp:106-134]() and automatically inserts `splitncnn` layers when a blob is consumed by multiple layers [tools/caffe/caffe2ncnn.cpp:152-167]().

### Operator Mapping and Weight Reordering
*   **Deconvolution**: Reorders weights from Caffe's `[inch][outch][h][w]` to ncnn's `[outch][inch][h][w]` [tools/caffe/caffe2ncnn.cpp:455-531]().
*   **BatchNorm**: Fuses the Caffe `scale_factor` into the `mean` and `variance` data during conversion [tools/caffe/caffe2ncnn.cpp:278-321]().

Sources: [tools/caffe/caffe2ncnn.cpp:172-226]()

---

## Darknet Converter (darknet2ncnn)

### CFG Parsing
Darknet models are defined in `.cfg` files, which are parsed into a sequence of `Section` structures [tools/darknet/darknet2ncnn.cpp:45-68](). Each section represents a layer (e.g., `[convolutional]`, `[shortcut]`, `[yolo]`).

### Weight Loading
Weights are loaded from binary `.weights` files. The converter handles Darknet's specific weight ordering, especially for `batch_normalize` layers where it reads `bias`, `scales`, `rolling_mean`, and `rolling_variance` sequentially [tools/darknet/darknet2ncnn.cpp:62]().

Sources: [tools/darknet/darknet2ncnn.cpp:127-196](), [tools/darknet/darknet2ncnn.cpp:198-237]()

---

## MLIR Converter (mlir2ncnn)

### Dialect Support
The `mlir2ncnn` tool utilizes the MLIR framework to convert models. It specifically supports the `TensorFlowDialect` and a custom `NCNNDialect` [tools/mlir/mlir2ncnn.cpp:249-251]().

### Optimization Passes
It employs a nested optimization pass `createNCNNOptimizePass` to canonicalize and optimize the MLIR graph before emitting ncnn files [tools/mlir/mlir2ncnn.cpp:257]().

### Value Identification
MLIR values are tracked using unique IDs generated from file locations (line and column) to ensure consistency during the conversion process [tools/mlir/mlir2ncnn.cpp:19-37]().

Sources: [tools/mlir/mlir2ncnn.cpp:181-233](), [tools/mlir/mlir2ncnn.cpp:247-262]()

---

## Weight Serialization (ModelWriter)

The `ModelWriter` class provides the standard logic for writing ncnn binary files.

**ModelWriter and Serialization Entities**

```mermaid
graph LR
    subgraph CoreEntities["Core Writer Entities"]
        MW["ModelWriter"]
        CL["CustomLayer"]
        PD["ParamDict"]
    end

    subgraph Output["Serialization Targets"]
        Param[".param text file"]
        Bin[".bin binary file"]
    end

    MW -- "save()" --> Param
    MW -- "save()" --> Bin
    CL -- "write_param()" --> Param
    PD -- "load_param()" --> MW
    
    subgraph WeightTags["Weight Tags (Big Endian Safe)"]
        Tag32["0x0002C056 (FP32)"]
        Tag16["0x01306B47 (FP16)"]
        Tag8["0x000D4B38 (INT8)"]
    end
    
    MW -.-> WeightTags
```

### Weight Tagging
Weights are written with a 4-byte tag indicating the storage type:
*   `0x0002C056`: FP32 raw data [tools/modelwriter.h:241]().
*   `0x01306B47`: FP16 (half-precision) data [tools/modelwriter.h:241]().
*   `0x000D4B38`: INT8 quantized data [tools/modelwriter.h:241]().

Sources: [tools/modelwriter.h:208-244]()

---

## Optimization and Quantization

### ncnnoptimize
The `NetOptimize` class implements post-conversion graph fusions to improve performance:
*   **BatchNorm Fusion**: Fuses `BatchNorm` and `Scale` [tools/ncnnoptimize.cpp:85-144](), or `Convolution` and `BatchNorm` [tools/ncnnoptimize.cpp:146-227]().
*   **Activation Fusion**: Fuses `Convolution` with subsequent `ReLU`, `Clip`, or `Sigmoid` [tools/ncnnoptimize.cpp:230-300]().

### ncnn2int8
The `NetQuantize` class handles converting FP32 weights to INT8 based on a calibration table.

| Method | Implementation |
|--------|----------------|
| `quantize_convolution` | Reshapes and quantizes weight data using `ncnn::quantize_to_int8` [tools/quantize/ncnn2int8.cpp:138-191]() |
| `quantize_innerproduct` | Quantizes fully connected weights with per-channel or per-layer scales [tools/quantize/ncnn2int8.cpp:303-356]() |

Sources: [tools/ncnnoptimize.cpp:36-78](), [tools/quantize/ncnn2int8.cpp:108-131]()

---

# Page: Model Optimization Tools

# Model Optimization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cmake/ncnnConfig.cmake.in](cmake/ncnnConfig.cmake.in)
- [docs/how-to-use-and-FAQ/quantized-int8-inference.md](docs/how-to-use-and-FAQ/quantized-int8-inference.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/arcface.cpp](examples/arcface.cpp)
- [examples/piper.cpp](examples/piper.cpp)
- [examples/whisper.cpp](examples/whisper.cpp)
- [src/benchmark.cpp](src/benchmark.cpp)
- [src/benchmark.h](src/benchmark.h)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/caffe/CMakeLists.txt](tools/caffe/CMakeLists.txt)
- [tools/caffe/caffe.proto](tools/caffe/caffe.proto)
- [tools/caffe/caffe2ncnn.cpp](tools/caffe/caffe2ncnn.cpp)
- [tools/darknet/CMakeLists.txt](tools/darknet/CMakeLists.txt)
- [tools/modelwriter.h](tools/modelwriter.h)
- [tools/mxnet/CMakeLists.txt](tools/mxnet/CMakeLists.txt)
- [tools/mxnet/mxnet2ncnn.cpp](tools/mxnet/mxnet2ncnn.cpp)
- [tools/ncnnoptimize.cpp](tools/ncnnoptimize.cpp)
- [tools/onnx/CMakeLists.txt](tools/onnx/CMakeLists.txt)
- [tools/onnx/onnx.proto](tools/onnx/onnx.proto)
- [tools/onnx/onnx2ncnn.cpp](tools/onnx/onnx2ncnn.cpp)
- [tools/quantize/CMakeLists.txt](tools/quantize/CMakeLists.txt)
- [tools/quantize/README.md](tools/quantize/README.md)
- [tools/quantize/ncnn2int8.cpp](tools/quantize/ncnn2int8.cpp)
- [tools/quantize/ncnn2table.cpp](tools/quantize/ncnn2table.cpp)
- [tools/quantize/npy.hpp](tools/quantize/npy.hpp)

</details>



## Purpose and Scope

This page documents the post-conversion optimization tools that operate on ncnn format models to improve performance and deployment characteristics. These tools perform graph-level optimizations including layer fusion, dead code elimination, binary embedding, and post-training quantization. For converting models from other frameworks to ncnn format, see [6.1 Model Conversion Overview]().

## Overview

The ncnn optimization toolchain consists of several primary tools that operate on `.param` and `.bin` model files after initial conversion:

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| `ncnnoptimize` | Graph optimization via fusion/elimination and FP16 conversion | `.param` + `.bin` | Optimized `.param` + `.bin` |
| `ncnn2table` | Calibration for post-training quantization | `.param` + `.bin` + Images/NPY | Calibration table |
| `ncnn2int8` | Quantize model weights to INT8 | `.param` + `.bin` + Table | INT8 `.param` + `.bin` |
| `ncnn2mem` | Binary embedding into C++ headers | `.param` + `.bin` | C++ header files |

### Optimization Data Flow

The following diagram illustrates the flow from raw ncnn model files through various optimization stages to the final deployment artifacts.

Title: ncnn Model Optimization Pipeline
```mermaid
graph LR
    subgraph "Input_Models"
        P1["model.param<br/>Definition"]
        B1["model.bin<br/>Weights"]
    end
    
    subgraph "ncnnoptimize_Passes"
        Fuse["Layer Fusion<br/>NetOptimize::fuse_*"]
        Elim["Layer Elimination<br/>NetOptimize::eliminate_*"]
        FP16["FP16 Conversion<br/>storage_type=1"]
        
        Fuse --> Elim --> FP16
    end
    
    subgraph "Quantization_Pipeline"
        T["ncnn2table<br/>QuantNet::init"]
        I["ncnn2int8<br/>NetQuantize::quantize_*"]
        T --> I
    end
    
    subgraph "ncnn2mem_Embedding"
        DumpParam["dump_param()<br/>ncnn::layer_to_index"]
        WriteMem["write_memcpp()<br/>static const unsigned char"]
        
        DumpParam --> WriteMem
    end
    
    subgraph "Output_Artifacts"
        P2["opt.param"]
        B2["opt.bin"]
        H1["_id.h<br/>Layer/Blob IDs"]
        H2["_mem.h<br/>Embedded Bytes"]
    end
    
    P1 --> Fuse
    B1 --> Fuse
    
    FP16 --> P2
    FP16 --> B2
    
    P2 -.-> T
    B2 -.-> T
    
    P2 -.-> DumpParam
    B2 -.-> DumpParam
    
    WriteMem --> H1
    WriteMem --> H2
```

**Sources:** [tools/ncnnoptimize.cpp:36-78](), [tools/quantize/ncnn2table.cpp:64-99](), [tools/quantize/ncnn2int8.cpp:108-131]()

---

## ncnnoptimize

### Architecture

The `ncnnoptimize` tool implements graph optimization passes through the `NetOptimize` class [tools/ncnnoptimize.cpp:36-78](), which extends `ModelWriter` [tools/modelwriter.h:208-244]() to access and modify the model graph structure. It uses a `DataReaderFromEmpty` [tools/ncnnoptimize.cpp:22-34]() to initialize layers without actual weight data when performing structural-only passes.

Title: NetOptimize Class Structure
```mermaid
graph TB
    subgraph "NetOptimize_Entity"
        NW["NetOptimize : ModelWriter"]
        
        NW --> FusionGroup["Fusion Methods"]
        NW --> EliminationGroup["Elimination Methods"]
        NW --> ReplacementGroup["Replacement Methods"]
        
        FusionGroup --> F1["fuse_batchnorm_scale()"]
        FusionGroup --> F2["fuse_convolution_batchnorm()"]
        FusionGroup --> F3["fuse_convolution_activation()"]
        
        EliminationGroup --> E1["eliminate_dropout()"]
        EliminationGroup --> E2["eliminate_noop()"]
        EliminationGroup --> E3["eliminate_split()"]
        
        ReplacementGroup --> R1["replace_reduction_with_global_pooling()"]
        ReplacementGroup --> R2["replace_prelu_with_leaky_relu()"]
    end
    
    subgraph "ncnn_Net_Core"
        MW["layers: std::vector&lt;Layer*&gt;"]
        MW2["blobs: std::vector&lt;Blob&gt;"]
    end
    
    NW -- "mutates" --> MW
    NW -- "mutates" --> MW2
```

**Sources:** [tools/ncnnoptimize.cpp:36-78](), [tools/modelwriter.h:208-244](), [tools/ncnnoptimize.cpp:85-144]()

### Fusion Passes

Fusion passes combine multiple sequential layers into single optimized layers. This reduces memory traffic and eliminates intermediate allocations.

| Fusion Type | Method | Implementation Logic |
|-------------|--------|----------------------|
| BatchNorm-Scale | `fuse_batchnorm_scale()` | Combines `slope` and `bias` of Scale into BatchNorm's parameters [tools/ncnnoptimize.cpp:85-144]() |
| Conv-BatchNorm | `fuse_convolution_batchnorm()` | Folds BN mean, variance, slope, and bias into Convolution weights and bias [tools/ncnnoptimize.cpp:146-227]() |
| Conv-Activation | `fuse_convolution_activation()` | Sets `activation_type` and `activation_params` in the Convolution layer [tools/ncnnoptimize.cpp:928-1004]() |
| BinaryOp-Eltwise | `fuse_binaryop_eltwise()` | Converts sequential BinaryOps into an Eltwise layer if possible [tools/ncnnoptimize.cpp:1316-1355]() |

### FP16 Conversion

`ncnnoptimize` can convert models to FP16 storage to reduce file size and memory footprint. This is controlled by the `storage_type` member in `ModelWriter` [tools/modelwriter.h:222](). When `storage_type` is 1, `ModelWriter::fwrite_weight_data` [tools/modelwriter.h:241]() converts 32-bit floats to 16-bit floats before writing to the `.bin` file.

**Sources:** [tools/ncnnoptimize.cpp:85-1355](), [tools/modelwriter.h:222-243]()

---

## Post-Training Quantization

The quantization pipeline consists of `ncnn2table` for calibration and `ncnn2int8` for the actual weight transformation.

### ncnn2table (Calibration)

`ncnn2table` implements the `QuantNet` class [tools/quantize/ncnn2table.cpp:64-99]() to find optimal scaling factors. It supports multiple calibration algorithms:
- **KL Divergence**: Minimizes information loss between FP32 and INT8 distributions via histogram analysis [tools/quantize/ncnn2table.cpp:85]().
- **ACIQ**: Analytical Clipping Intensity Quantization [tools/quantize/ncnn2table.cpp:86]().
- **EQ**: EasyQuant [tools/quantize/ncnn2table.cpp:87]().

It processes a set of calibration images, performs inference, and tracks statistics in `QuantBlobStat` [tools/quantize/ncnn2table.cpp:42-62]().

### ncnn2int8 (Quantization)

`ncnn2int8` reads the calibration table generated by `ncnn2table` [tools/quantize/ncnn2int8.cpp:37-106]() and performs the weight transformation via `NetQuantize` [tools/quantize/ncnn2int8.cpp:108-131]().

The tool iterates through layers and applies `ncnn::quantize_to_int8` to the weight data [tools/quantize/ncnn2int8.cpp:181](). It also sets `int8_scale_term = 2` for the layer to indicate INT8 execution at runtime [tools/quantize/ncnn2int8.cpp:188]().

**Sources:** [tools/quantize/ncnn2table.cpp:42-105](), [tools/quantize/ncnn2int8.cpp:108-194]()

---

## ncnn2mem

The `ncnn2mem` tool embeds ncnn model files directly into C++ source code as byte arrays for static linking. This is often used for deploying models on embedded systems or mobile apps to avoid shipping separate asset files.

### Conversion Pipeline

1. **Binary Param Generation**: It converts the text-based `.param` file into a binary `.param.bin` file for more efficient loading.
2. **C++ Source Generation**: It writes the binary data into C++ files using `static const unsigned char` arrays.
3. **ID Header Generation**: It generates an ID header file that defines constants for every layer and blob name in the model.

**Sources:** [tools/CMakeLists.txt:25-29](), [tools/ncnn2mem.cpp:1-100]()

---

## ModelWriter Base Class

`ModelWriter` [tools/modelwriter.h:208-244]() is the core utility class used by optimization tools to modify and save models. It inherits from `ncnn::Net` and provides:
- **Mutable access**: `mutable_blobs()` and `mutable_layers()` [tools/modelwriter.h:247]().
- **Weight Writing**: `fwrite_weight_data` [tools/modelwriter.h:241]() handles quantization tags and data alignment.
- **Shape Inference**: `shape_inference()` [tools/modelwriter.h:233]() to update blob dimensions after graph changes.

Title: ModelWriter Data Access
```mermaid
graph LR
    subgraph "ModelWriter_Class"
        MW["ModelWriter"]
        MW --> MB["mutable_blobs()"]
        MW --> ML["mutable_layers()"]
    end
    
    subgraph "ncnn_Net_Storage"
        NB["blobs: std::vector&lt;Blob&gt;"]
        NL["layers: std::vector&lt;Layer*&gt;"]
    end
    
    MB -- "returns ref" --> NB
    ML -- "returns ref" --> NL
```

**Sources:** [tools/modelwriter.h:208-260]()

---

# Page: APIs and Integration

# APIs and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [pyproject.toml](pyproject.toml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/README.md](python/README.md)
- [python/setup.py.i](python/setup.py.i)
- [python/src/main.cpp](python/src/main.cpp)
- [python/src/pybind11_allocator.h](python/src/pybind11_allocator.h)
- [python/src/pybind11_datareader.h](python/src/pybind11_datareader.h)
- [python/src/pybind11_layer.h](python/src/pybind11_layer.h)
- [python/src/pybind11_mat.h](python/src/pybind11_mat.h)
- [python/src/pybind11_modelbin.h](python/src/pybind11_modelbin.h)
- [python/tests/benchmark.py](python/tests/benchmark.py)
- [python/tests/custom_layer.param](python/tests/custom_layer.param)
- [python/tests/test_blob.py](python/tests/test_blob.py)
- [python/tests/test_mat.py](python/tests/test_mat.py)
- [python/tests/test_net.py](python/tests/test_net.py)
- [python/tests/test_option.py](python/tests/test_option.py)
- [python/tests/test_paramdict.py](python/tests/test_paramdict.py)
- [setup.py](setup.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.h](src/net.h)
- [src/platform.h.in](src/platform.h.in)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



This page provides an overview of the APIs and integration methods available for using ncnn in applications. ncnn offers multiple API layers to support different languages and use cases: a native C++ API, a C wrapper API, and Python bindings. This document explains the architecture of these APIs, their relationship to each other, and common integration patterns.

For detailed C++ class reference documentation, see [C++ API Reference](#7.1). For C API and Python binding specifics, see [C API and Python Bindings](#7.2).

## API Layer Architecture

ncnn provides three primary API layers that build upon each other:

Title: ncnn API Layer Hierarchy
```mermaid
graph TB
    subgraph "Application_Layer"
        CppApp["C++ Application"]
        CApp["C Application"]
        PyApp["Python Application"]
    end
    
    subgraph "API_Layers"
        CppAPI["C++ API<br/>ncnn::Net<br/>ncnn::Extractor<br/>ncnn::Mat<br/>ncnn::Option"]
        CAPI["C API<br/>ncnn_net_t<br/>ncnn_extractor_t<br/>ncnn_mat_t<br/>ncnn_option_t"]
        PyAPI["Python Bindings<br/>ncnn.Net<br/>ncnn.Extractor<br/>ncnn.Mat<br/>ncnn.Option"]
    end
    
    subgraph "ncnn_Core"
        NetPrivate["Net/NetPrivate<br/>Model orchestration"]
        Layers["Layer Registry<br/>CPU/GPU implementations"]
        Memory["Memory Management<br/>Allocators, Mat/VkMat"]
        Vulkan["Vulkan Backend<br/>GPU compute"]
    end
    
    CppApp --> CppAPI
    CApp --> CAPI
    PyApp --> PyAPI
    
    CAPI --> CppAPI
    PyAPI --> CppAPI
    
    CppAPI --> NetPrivate
    CppAPI --> Layers
    CppAPI --> Memory
    CppAPI --> Vulkan
    
    NetPrivate --> Layers
    NetPrivate --> Memory
    Layers --> Memory
    Layers --> Vulkan
```
Sources: [src/c_api.cpp:22-31](), [src/c_api.h:1-150](), [python/src/main.cpp:106-160]()

The C API wraps C++ objects in opaque handles such as `ncnn_net_t` [src/c_api.h:21-80](), while Python bindings use `pybind11` to expose C++ classes directly to Python [python/src/main.cpp:4-21](). Both higher-level APIs ultimately invoke the native C++ implementation, ensuring consistent behavior across all interfaces.

## C++ API Overview

The C++ API is the primary interface to ncnn and provides the most direct access to all features. The core classes are defined in the `ncnn` namespace [src/platform.h.in:96-96]().

| Class | Purpose | Source Reference |
|-------|---------|-------------|
| `ncnn::Net` | Network model container and loader | [src/net.h:27-164]() |
| `ncnn::Extractor` | Inference execution state | [src/net.h:167-240]() |
| `ncnn::Mat` | CPU tensor data structure | [src/c_api.cpp:27-27]() |
| `ncnn::Option` | Runtime configuration (threads, precision, GPU) | [src/c_api.cpp:30-30]() |
| `ncnn::Layer` | Base class for all layer implementations | [src/layer.h:20-141]() |
| `ncnn::Allocator` | Memory allocation interface | [src/c_api.cpp:22-22]() |

Title: C++ Inference Sequence
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Net as "ncnn::Net"
    participant Ext as "ncnn::Extractor"
    participant Mat as "ncnn::Mat"
    
    App->>Net: "construct Net()"
    App->>Net: "opt.use_vulkan_compute = true"
    App->>Net: "load_param(protopath)"
    App->>Net: "load_model(modelpath)"
    App->>Net: "create_extractor()"
    Net-->>Ext: "return Extractor"
    
    App->>Mat: "from_pixels(pixels, type, w, h)"
    Mat-->>App: "return Mat"
    
    App->>Ext: "input(blob_name, mat)"
    App->>Ext: "extract(blob_name, out_mat)"
    Ext-->>App: "return result"
```
Sources: [src/net.h:27-164](), [src/net.h:167-240]()

The C++ API supports multiple model loading methods including file paths, memory pointers, and framework-specific platform APIs like Android `AAssetManager` [src/net.h:67-125]().

## C API Wrapper

The C API provides a language-agnostic interface suitable for FFI bindings and non-C++ applications. All C++ objects are wrapped as opaque pointers [src/c_api.h:22-80]().

| C++ Type | C Type Opaque Handle | Creation Function |
|----------|----------------------|-------------------|
| `ncnn::Net` | `ncnn_net_t` | `ncnn_net_create()` |
| `ncnn::Extractor` | `ncnn_extractor_t` | `ncnn_extractor_create()` |
| `ncnn::Mat` | `ncnn_mat_t` | `ncnn_mat_create()` |
| `ncnn::Option` | `ncnn_option_t` | `ncnn_option_create()` |

Sources: [src/c_api.h:36-150](), [src/c_api.cpp:142-145](), [src/c_api.cpp:520-523]()

Key C API features:
- Explicit lifetime management via `destroy` functions such as `ncnn_net_destroy` [src/c_api.h:39-139]().
- Pixel format conversion utilities like `ncnn_mat_from_pixels` [src/c_api.h:130-140]().
- Support for custom allocators via function pointers in `__ncnn_allocator_t` [src/c_api.h:23-29]().

Example usage is demonstrated in the `squeezenet_c_api.cpp` example [examples/squeezenet_c_api.cpp]().

## Python Bindings

ncnn's Python bindings use `pybind11` to expose C++ classes with Pythonic interfaces. The bindings preserve the C++ object model while adding integration with NumPy [python/src/main.cpp:4-7]().

Title: Python Binding Components
```mermaid
graph TB
    subgraph "Python_Module_ncnn"
        PyNet["ncnn.Net"]
        PyExt["ncnn.Extractor"]
        PyMat["ncnn.Mat"]
        PyOpt["ncnn.Option"]
        PyLayer["ncnn.Layer"]
    end
    
    subgraph "pybind11_Bridge"
        PybindMat["pybind11_mat.h<br/>NumPy conversion"]
        PybindLayer["pybind11_layer.h<br/>Custom layer support"]
        PybindAlloc["pybind11_allocator.h"]
    end
    
    subgraph "Core_Entities"
        CoreNet["ncnn::Net"]
        CoreMat["ncnn::Mat"]
    end
    
    PyNet --> CoreNet
    PyMat --> PybindMat
    PybindMat --> CoreMat
    PyLayer --> PybindLayer
```
Sources: [python/src/main.cpp:106-200](), [python/src/pybind11_mat.h](), [python/src/pybind11_layer.h]()

Python-specific features:
- **NumPy Integration**: Automatic conversion between `numpy.ndarray` and `ncnn.Mat` [python/src/pybind11_mat.h]().
- **Custom Layers**: Python classes can provide custom logic via `LayerFactory` mechanics [python/src/main.cpp:39-75]().
- **Context Management**: Support for automatic resource cleanup via atexit registrations [python/src/main.cpp:108-115]().

## Configuration with Option

The `ncnn::Option` class centralizes runtime configuration for both CPU and GPU execution [src/c_api.cpp:142-231]().

| Parameter | Purpose | Source Reference |
|-----------|---------|---------|
| `num_threads` | CPU thread count | [src/c_api.cpp:152-160]() |
| `use_vulkan_compute` | Enable GPU acceleration | [src/c_api.cpp:172-180]() |
| `use_winograd_convolution` | Enable Winograd optimization | [src/c_api.cpp:187-190]() |
| `use_fp16_storage` | Enable FP16 storage | [src/c_api.cpp:208-211]() |
| `use_int8_arithmetic` | Enable quantized math | [src/c_api.cpp:227-230]() |

Sources: [src/c_api.cpp:152-250](), [src/c_api.h:41-77]()

## Custom Layer Registration

Applications can extend ncnn by registering custom layers. This is handled via factory functions [src/layer.cpp:143-157]().

1. **C++**: Custom layers are registered through `Net::register_custom_layer` [src/net.h:52-57]().
2. **C**: Use `ncnn_net_register_custom_layer_by_type` [src/c_api.cpp:644-647]().
3. **Python**: Define a class inheriting from `ncnn.Layer` and register it using the factory system [python/src/main.cpp:64-104]().

Title: Layer Registry Priority
```mermaid
graph LR
    NetLoad["Net::load_param"] --> SearchOverwrite["1. Overwrite Registry"]
    SearchOverwrite -- Not Found --> SearchCustom["2. Custom Registry"]
    SearchCustom -- Not Found --> SearchBuiltin["3. Built-in Registry"]
    SearchBuiltin -- Found --> Create["Instantiate Layer"]
```
Sources: [src/layer.cpp:143-196](), [src/CMakeLists.txt:65-175]()

## Build System Integration

ncnn uses a CMake-based build system [CMakeLists.txt:46-47](). Integration is typically handled via `find_package(ncnn)` or by including ncnn as a subproject.

**Key CMake Options:**
- `NCNN_VULKAN`: Enable Vulkan GPU support [CMakeLists.txt:81]().
- `NCNN_C_API`: Build the C wrapper [CMakeLists.txt:73]().
- `NCNN_PYTHON`: Build Python bindings [CMakeLists.txt:90]().
- `NCNN_SHARED_LIB`: Build as a shared library [CMakeLists.txt:61]().
- `NCNN_RUNTIME_CPU`: Enable runtime CPU feature detection and dispatch [CMakeLists.txt:84]().

Sources: [CMakeLists.txt:61-94](), [src/CMakeLists.txt:192-196](), [src/CMakeLists.txt:66-175]()

For details, see [C++ API Reference](#7.1) and [C API and Python Bindings](#7.2).

---

# Page: C++ API Reference

# C++ API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/developer-guide/aarch64-mix-assembly-and-intrinsic.md](docs/developer-guide/aarch64-mix-assembly-and-intrinsic.md)
- [docs/developer-guide/add-custom-layer.zh.md](docs/developer-guide/add-custom-layer.zh.md)
- [docs/developer-guide/armv7-mix-assembly-and-intrinsic.md](docs/developer-guide/armv7-mix-assembly-and-intrinsic.md)
- [docs/developer-guide/custom-allocator.md](docs/developer-guide/custom-allocator.md)
- [docs/developer-guide/element-packing.md](docs/developer-guide/element-packing.md)
- [docs/developer-guide/how-to-implement-custom-layer-step-by-step.md](docs/developer-guide/how-to-implement-custom-layer-step-by-step.md)
- [docs/developer-guide/low-level-operation-api.md](docs/developer-guide/low-level-operation-api.md)
- [docs/developer-guide/new-model-load-api.md](docs/developer-guide/new-model-load-api.md)
- [docs/developer-guide/new-param-load-api.md](docs/developer-guide/new-param-load-api.md)
- [docs/developer-guide/param-and-model-file-structure.md](docs/developer-guide/param-and-model-file-structure.md)
- [docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md](docs/how-to-use-and-FAQ/FAQ-ncnn-produce-wrong-result.md)
- [docs/how-to-use-and-FAQ/FAQ-ncnn-throw-error.md](docs/how-to-use-and-FAQ/FAQ-ncnn-throw-error.md)
- [docs/how-to-use-and-FAQ/FAQ-ncnn-vulkan.md](docs/how-to-use-and-FAQ/FAQ-ncnn-vulkan.md)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/datareader.cpp](src/datareader.cpp)
- [src/datareader.h](src/datareader.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer/arm/cast_arm.cpp](src/layer/arm/cast_arm.cpp)
- [src/layer/arm/cast_arm.h](src/layer/arm/cast_arm.h)
- [src/layer/cast.cpp](src/layer/cast.cpp)
- [src/layer/cast.h](src/layer/cast.h)
- [src/layer/memorydata.cpp](src/layer/memorydata.cpp)
- [src/layer/memorydata.h](src/layer/memorydata.h)
- [src/layer/vulkan/absval_vulkan.cpp](src/layer/vulkan/absval_vulkan.cpp)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/mat.cpp](src/mat.cpp)
- [src/mat.h](src/mat.h)
- [src/mat_pixel.cpp](src/mat_pixel.cpp)
- [src/mat_pixel_android.cpp](src/mat_pixel_android.cpp)
- [src/mat_pixel_drawing.cpp](src/mat_pixel_drawing.cpp)
- [src/mat_pixel_drawing_font.h](src/mat_pixel_drawing_font.h)
- [src/mat_pixel_resize.cpp](src/mat_pixel_resize.cpp)
- [src/modelbin.cpp](src/modelbin.cpp)
- [src/modelbin.h](src/modelbin.h)
- [src/net.h](src/net.h)
- [src/paramdict.cpp](src/paramdict.cpp)
- [src/paramdict.h](src/paramdict.h)
- [src/platform.h.in](src/platform.h.in)
- [src/simplestl.cpp](src/simplestl.cpp)
- [src/simplestl.h](src/simplestl.h)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_mat_pixel.cpp](tests/test_mat_pixel.cpp)
- [tests/test_mat_pixel_resize.cpp](tests/test_mat_pixel_resize.cpp)
- [tests/test_paramdict.cpp](tests/test_paramdict.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)
- [tools/ncnn2mem.cpp](tools/ncnn2mem.cpp)

</details>



This document provides comprehensive reference documentation for the ncnn C++ API. It covers the primary classes and methods used to load models, configure inference, and execute neural networks.

## Core API Classes

The ncnn C++ API consists of several key classes that work together to provide neural network inference capabilities. The design follows a clear separation between network definition, execution sessions, and data storage.

**Core C++ API Class Relationships**

```mermaid
graph TB
    subgraph ModelLoading["Model Definition & Loading"]
        Net["ncnn::Net<br/>src/net.h:27-164<br/>Network container"]
        DataReader["ncnn::DataReader<br/>src/datareader.h<br/>Abstract I/O interface"]
        ModelBin["ncnn::ModelBin<br/>src/modelbin.h<br/>Weight loading"]
        ParamDict["ncnn::ParamDict<br/>src/paramdict.h<br/>Layer parameters"]
        Blob["ncnn::Blob<br/>src/blob.h<br/>Blob metadata"]
    end
    
    subgraph Execution["Inference Execution"]
        Extractor["ncnn::Extractor<br/>src/net.h:167-248<br/>Inference session"]
        Option["ncnn::Option<br/>src/option.h<br/>Runtime config"]
    end
    
    subgraph DataStructures["Tensor Data Structures"]
        Mat["ncnn::Mat<br/>src/mat.h:50-336<br/>CPU tensor<br/>void* data<br/>dims, w, h, d, c<br/>elemsize, elempack, cstep"]
        VkMat["ncnn::VkMat<br/>src/mat.h:45<br/>GPU buffer tensor"]
        VkImageMat["ncnn::VkImageMat<br/>src/mat.h:46<br/>GPU image tensor"]
    end
    
    subgraph LayerSystem["Layer System"]
        Layer["ncnn::Layer<br/>src/layer.h:20-141<br/>Base layer class"]
        LayerRegistry["layer_registry[]<br/>src/layer_registry.h.in<br/>Layer factory array"]
        LayerCreator["layer_creator_func<br/>src/layer.h:144<br/>Factory function"]
    end
    
    subgraph Memory["Memory Management"]
        Allocator["ncnn::Allocator<br/>src/allocator.h<br/>Abstract allocator"]
        PoolAllocator["ncnn::PoolAllocator<br/>src/allocator.h<br/>Thread-safe pool"]
        UnlockedPoolAllocator["ncnn::UnlockedPoolAllocator<br/>src/allocator.h<br/>Lock-free pool"]
    end
    
    Net -->|"create_extractor()"| Extractor
    Net -->|uses| LayerRegistry
    Net -->|creates| Layer
    Net -->|"load_param()"| DataReader
    Net -->|"load_model()"| ModelBin
    Net -->|contains| Blob
    
    Extractor -->|"input()/extract()"| Mat
    Extractor -->|configured by| Option
    Extractor -->|"set_blob_allocator()"| Allocator
    
    Layer -->|"load_param()"| ParamDict
    Layer -->|"load_model()"| ModelBin
    Layer -->|"forward()"| Mat
    
    Mat -->|"allocator"| Allocator
    
    Allocator <|-- PoolAllocator
    Allocator <|-- UnlockedPoolAllocator
    
    Option -->|"blob_allocator"| Allocator
    Option -->|"workspace_allocator"| Allocator
    
    LayerRegistry -->|stores| LayerCreator
    LayerCreator -->|creates| Layer
```

Sources: [src/net.h:27-164](), [src/net.h:167-248](), [src/mat.h:50-336](), [src/layer.h:20-141](), [src/c_api.cpp:48-130]()

## ncnn::Net Class

The `ncnn::Net` class is the primary container for neural network models. It manages the network structure (layers and blobs), provides methods for loading model files, and creates `Extractor` objects for inference.

### Class Definition

**ncnn::Net Class Structure**

```mermaid
classDiagram
    class Net {
        +Option opt
        -NetPrivate* d
        +Net()
        +~Net()
        +load_param(const DataReader&) int
        +load_param_bin(const DataReader&) int
        +load_model(const DataReader&) int
        +load_param(FILE*) int
        +load_param(const char*) int
        +load_param_bin(FILE*) int
        +load_param_bin(const char*) int
        +load_model(FILE*) int
        +load_model(const char*) int
        +load_param_mem(const char*) int
        +load_param(const unsigned char*) size_t
        +load_model(const unsigned char*) size_t
        +clear() void
        +create_extractor() Extractor
        +register_custom_layer(const char*, layer_creator_func, layer_destroyer_func, void*) int
        +register_custom_layer(int, layer_creator_func, layer_destroyer_func, void*) int
        +set_vulkan_device(int) void
        +set_vulkan_device(const VulkanDevice*) void
        +vulkan_device() const VulkanDevice*
        +input_indexes() const vector~int~&
        +output_indexes() const vector~int~&
        +input_names() const vector~const char*~&
        +output_names() const vector~const char*~&
        +blobs() const vector~Blob~&
        +layers() const vector~Layer*~&
        +mutable_blobs() vector~Blob~&
        +mutable_layers() vector~Layer*~&
        #find_blob_index_by_name(const char*) int
        #find_layer_index_by_name(const char*) int
        #create_custom_layer(const char*) Layer*
        #create_custom_layer(int) Layer*
    }
    
    class Extractor {
        -ExtractorPrivate* d
        +~Extractor()
        +Extractor(const Extractor&)
        +operator=(const Extractor&) Extractor&
        +clear() void
        +set_light_mode(bool) void
        +set_blob_allocator(Allocator*) void
        +set_workspace_allocator(Allocator*) void
        +input(const char*, const Mat&) int
        +input(int, const Mat&) int
        +extract(const char*, Mat&, int) int
        +extract(int, Mat&, int) int
    }
    
    Net "1" --> "0..*" Extractor : creates
```

### Loading Models

Models in ncnn consist of two parts: the network structure (`.param`) and weights (`.bin`).

| Method | Purpose | Source |
|--------|---------|--------|
| `load_param(const char*)` | Load text parameter file | [src/net.h:72]() |
| `load_param_bin(const char*)` | Load binary parameter file | [src/net.h:84]() |
| `load_model(const char*)` | Load weight binary file | [src/net.h:92]() |
| `load_param(const unsigned char*)` | Load from memory, returns bytes consumed | [src/net.h:101]() |
| `load_model(const unsigned char*)` | Reference weights from memory (zero-copy) | [src/net.h:108]() |

### Vulkan and Custom Layers

When `NCNN_VULKAN` is enabled via CMake [src/CMakeLists.txt:81](), GPU devices can be assigned to the network.

| Method | Purpose | Source |
|--------|---------|--------|
| `set_vulkan_device(int)` | Set GPU by index | [src/net.h:41]() |
| `register_custom_layer(const char*, ...)` | Register or override layer by name | [src/net.h:52]() |
| `create_extractor()` | Construct an `Extractor` for inference | [src/net.h:131]() |

Sources: [src/net.h:27-164](), [src/net.cpp:1-45]()

## ncnn::Extractor Class

The `ncnn::Extractor` class represents an inference session. It manages intermediate blob storage and provides the interface for setting inputs and retrieving outputs.

### Inference Session Lifecycle

```mermaid
graph LR
    Net["ncnn::Net"] -->|"create_extractor()"| Extractor["ncnn::Extractor"]
    Extractor -->|"input()"| BlobSet["Set Input Blobs"]
    BlobSet -->|"extract()"| Inference["Run Inference"]
    Inference -->|"extract()"| Output["Get Output Blobs"]
    Output -->|"clear()"| Cleanup["Clear Blob Mats"]
    Cleanup -->|Reuse| BlobSet
```

| Method | Purpose | Source |
|--------|---------|--------|
| `set_light_mode(bool)` | Enable intermediate blob recycling (default: true) | [src/net.h:184]() |
| `input(const char*, const Mat&)` | Set input by blob name | [src/net.h:203]() |
| `extract(const char*, Mat&, int)` | Get result by blob name | [src/net.h:209]() |
| `set_blob_allocator(Allocator*)` | Set custom memory allocator for blobs | [src/net.h:187]() |

Sources: [src/net.h:167-248](), [src/c_api.cpp:21-31]()

## ncnn::Mat Class

The `ncnn::Mat` class is the primary CPU tensor structure. It supports flexible dimensions (1D-4D) and element packing for SIMD optimization.

### Memory Layout and Structure

```mermaid
graph TB
    subgraph MatStruct["ncnn::Mat Structure (src/mat.h:50-336)"]
        Mat["ncnn::Mat instance"]
        Mat --> data["void* data<br/>Line 305<br/>Pointer to tensor data"]
        Mat --> refcount["int* refcount<br/>Line 309<br/>Reference counter"]
        Mat --> dims["int dims<br/>Line 328<br/>1=vec, 2=image, 3=feature, 4=volume"]
        Mat --> w["int w<br/>Line 330<br/>Width"]
        Mat --> h["int h<br/>Line 331<br/>Height"]
        Mat --> c["int c<br/>Line 333<br/>Channels"]
        Mat --> elemsize["size_t elemsize<br/>Line 316<br/>4=fp32, 2=fp16, 1=int8"]
        Mat --> elempack["int elempack<br/>Line 322<br/>Packing count (1, 4, 8, 16)"]
        Mat --> cstep["size_t cstep<br/>Line 335<br/>Channel stride (16-byte aligned)"]
    end
```

### Key Methods

| Method | Purpose | Source |
|--------|---------|--------|
| `create(int w, int h, int c, ...)` | Allocate 3D feature map | [src/mat.h:153]() |
| `reshape(int w, int h, int c, ...)` | Change view without copying if possible | [src/mat.h:145]() |
| `channel(int c)` | Get pointer to specific channel | [src/mat.h:187]() |
| `clone()` | Perform a deep copy of the matrix | [src/mat.cpp:19-53]() |
| `from_pixels(...)` | Static-like C-API for pixel conversion | [src/c_api.h:130]() |

Sources: [src/mat.h:50-336](), [src/mat.cpp:1-53](), [src/c_api.h:130]()

## ncnn::Option Class

The `Option` class centralizes runtime configuration. It is usually set on `Net::opt` before loading the model.

| Field | Type | Description | Source |
|-------|------|-------------|--------|
| `num_threads` | `int` | Thread count for OpenMP | [src/c_api.cpp:154]() |
| `use_vulkan_compute`| `int` | Enable GPU acceleration (Vulkan) | [src/c_api.cpp:172]() |
| `use_fp16_packed` | `int` | Enable FP16 packing optimization | [src/c_api.cpp:202]() |
| `use_winograd_convolution` | `int` | Enable Winograd algorithm | [src/c_api.cpp:187]() |
| `blob_allocator` | `Allocator*` | Custom allocator for blobs | [src/c_api.cpp:164]() |

Sources: [src/c_api.cpp:142-260](), [src/option.cpp:36]()

## ncnn::Layer Class

The base class for all layer implementations. It supports both CPU and Vulkan execution paths. The runtime uses a factory pattern via `layer_registry` to create specific layer instances.

| Method | Purpose | Source |
|--------|---------|--------|
| `load_param(const ParamDict&)` | Load layer-specific parameters | [src/layer.cpp:44]() |
| `forward(const Mat&, Mat&, ...)` | Standard CPU forward pass | [src/layer.cpp:80]() |
| `forward_inplace(Mat&, ...)` | Inplace CPU forward pass | [src/layer.cpp:97]() |
| `support_vulkan` | `bool` | Flag for Vulkan support | [src/layer.cpp:18]() |

Sources: [src/layer.h:20-141](), [src/layer.cpp:1-141]()

## CPU Feature Detection

ncnn provides a runtime CPU detection system to dispatch optimized kernels (NEON, AVX, RVV, etc.).

| Function | Purpose | Source |
|----------|---------|--------|
| `cpu_support_arm_neon()` | Detect ARM NEON / ASIMD | [src/cpu.h:47]() |
| `cpu_support_x86_avx2()` | Detect x86 AVX2 + FMA | [src/cpu.h:82]() |
| `set_cpu_powersave(int)` | Bind threads to little/big cores | [src/cpu.h:143]() |
| `set_omp_num_threads(int)`| Set OpenMP thread count | [src/cpu.h:156]() |

Sources: [src/cpu.h:1-175](), [src/cpu.cpp:1-246]()

## Memory Allocators

ncnn provides several allocators for different performance needs, including pooled and platform-specific variants.

| Class | Description | Source |
|-------|-------------|--------|
| `PoolAllocator` | Thread-safe pooled allocator for CPU | [src/c_api.cpp:48]() |
| `UnlockedPoolAllocator`| Lock-free pooled allocator | [src/c_api.cpp:81]() |
| `Allocator` | Base class for memory management | [src/c_api.cpp:22]() |

Sources: [src/c_api.cpp:47-139](), [src/CMakeLists.txt:18]()

---

# Page: C API and Python Bindings

# C API and Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [pyproject.toml](pyproject.toml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/README.md](python/README.md)
- [python/examples/nanodet.py](python/examples/nanodet.py)
- [python/examples/yolov8.py](python/examples/yolov8.py)
- [python/ncnn/model_zoo/model_store.py](python/ncnn/model_zoo/model_store.py)
- [python/ncnn/model_zoo/model_zoo.py](python/ncnn/model_zoo/model_zoo.py)
- [python/ncnn/model_zoo/nanodet.py](python/ncnn/model_zoo/nanodet.py)
- [python/ncnn/model_zoo/yolact.py](python/ncnn/model_zoo/yolact.py)
- [python/ncnn/model_zoo/yolov5.py](python/ncnn/model_zoo/yolov5.py)
- [python/ncnn/model_zoo/yolov7.py](python/ncnn/model_zoo/yolov7.py)
- [python/ncnn/model_zoo/yolov8.py](python/ncnn/model_zoo/yolov8.py)
- [python/ncnn/utils/functional.py](python/ncnn/utils/functional.py)
- [python/requirements.txt](python/requirements.txt)
- [python/setup.py.i](python/setup.py.i)
- [python/src/main.cpp](python/src/main.cpp)
- [python/src/pybind11_allocator.h](python/src/pybind11_allocator.h)
- [python/src/pybind11_datareader.h](python/src/pybind11_datareader.h)
- [python/src/pybind11_layer.h](python/src/pybind11_layer.h)
- [python/src/pybind11_mat.h](python/src/pybind11_mat.h)
- [python/src/pybind11_modelbin.h](python/src/pybind11_modelbin.h)
- [python/tests/benchmark.py](python/tests/benchmark.py)
- [python/tests/custom_layer.param](python/tests/custom_layer.param)
- [python/tests/test_blob.py](python/tests/test_blob.py)
- [python/tests/test_mat.py](python/tests/test_mat.py)
- [python/tests/test_net.py](python/tests/test_net.py)
- [python/tests/test_option.py](python/tests/test_option.py)
- [python/tests/test_paramdict.py](python/tests/test_paramdict.py)
- [setup.py](setup.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.h](src/net.h)
- [src/platform.h.in](src/platform.h.in)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



This page documents ncnn's C API wrapper and Python bindings, which enable integration with non-C++ codebases and provide convenient Python interfaces for neural network inference. For the core C++ API, see [C++ API Reference](7.1). For model conversion and loading, see [Model Conversion Overview](6.1).

## Overview

The ncnn framework provides two language binding mechanisms:

**C API**: A thin C wrapper around the C++ core API that exposes neural network inference capabilities through C-compatible function interfaces. This enables integration with languages that have C FFI support and allows usage in environments where C++ ABIs are problematic. It is defined in `c_api.h` [src/c_api.h:5-10]() and implemented in `c_api.cpp` [src/c_api.cpp:8-21]().

**Python Bindings**: Built on top of the C++ core using `pybind11`, providing Pythonic interfaces for model loading and inference. The bindings are defined in `python/src/main.cpp` [python/src/main.cpp:106-115]() and include support for NumPy array interop.

The C API is controlled by the `NCNN_C_API` CMake option [CMakeLists.txt:73]() and is enabled by default. Python bindings are controlled by `NCNN_PYTHON` [CMakeLists.txt:90]() and are built using the source in `python/src`.

Sources: [src/c_api.h:1-15](), [src/c_api.cpp:1-21](), [CMakeLists.txt:73-90](), [python/src/main.cpp:106-115]()

## C API Architecture

### Opaque Pointer Design Pattern

The C API uses opaque pointers to hide C++ implementation details while maintaining type safety. Each C API type is typedef'd to a pointer to an incomplete struct, which is internally cast to the corresponding C++ class.

Title: C API to C++ Core Mapping
```mermaid
graph TB
    subgraph "C API Layer (c_api.h)"
        ncnn_mat_t["ncnn_mat_t<br/>(opaque pointer)"]
        ncnn_net_t["ncnn_net_t<br/>(opaque pointer)"]
        ncnn_extractor_t["ncnn_extractor_t<br/>(opaque pointer)"]
        ncnn_option_t["ncnn_option_t<br/>(opaque pointer)"]
        ncnn_allocator_t["ncnn_allocator_t<br/>(struct with pthis + callbacks)"]
    end
    
    subgraph "C++ Core Layer"
        Mat["ncnn::Mat class"]
        Net["ncnn::Net class"]
        Extractor["ncnn::Extractor class"]
        Option["ncnn::Option class"]
        Allocator["ncnn::Allocator class"]
        PoolAllocator["ncnn::PoolAllocator"]
    end
    
    subgraph "Wrapper Implementation (c_api.cpp)"
        PoolAllocator_c_api["PoolAllocator_c_api<br/>(wrapper class)"]
    end
    
    ncnn_mat_t -->|"casts to"| Mat
    ncnn_net_t -->|"casts to"| Net
    ncnn_extractor_t -->|"casts to"| Extractor
    ncnn_option_t -->|"casts to"| Option
    ncnn_allocator_t -->|"pthis points to"| PoolAllocator_c_api
    PoolAllocator_c_api -->|"inherits"| PoolAllocator
    PoolAllocator -->|"inherits"| Allocator
    
    ncnn_allocator_t -->|"fast_malloc callback"| PoolAllocator_c_api
    ncnn_allocator_t -->|"fast_free callback"| PoolAllocator_c_api
```

For example, `ncnn_net_t` is cast to `ncnn::Net` within the implementation [src/c_api.cpp:29](). The allocator interface uses a different pattern with explicit function pointers in the struct `__ncnn_allocator_t` [src/c_api.h:23-29]() to enable custom memory management from C code.

Sources: [src/c_api.h:22-54](), [src/c_api.cpp:22-31](), [src/c_api.cpp:48-139]()

### API Surface Organization

Title: C API Functional Modules
```mermaid
graph LR
    subgraph "Version API"
        ncnn_version["ncnn_version()"]
        ncnn_version_number["ncnn_version_number()"]
    end
    
    subgraph "Core Data Structures"
        AllocatorAPI["Allocator API<br/>ncnn_allocator_*"]
        OptionAPI["Option API<br/>ncnn_option_*"]
        MatAPI["Mat API<br/>ncnn_mat_*"]
    end
    
    subgraph "Model Loading"
        NetAPI["Net API<br/>ncnn_net_*"]
        DataReaderAPI["DataReader API<br/>ncnn_datareader_*"]
    end
    
    subgraph "Inference"
        ExtractorAPI["Extractor API<br/>ncnn_extractor_*"]
    end
    
    NetAPI --> ExtractorAPI
    OptionAPI --> NetAPI
    OptionAPI --> ExtractorAPI
    AllocatorAPI --> OptionAPI
    AllocatorAPI --> MatAPI
    MatAPI --> ExtractorAPI
```

The C API is organized into logical groups of functions, each prefixed with `ncnn_` followed by the type name. All object creation functions return heap-allocated pointers that must be freed with corresponding `destroy` functions.

Sources: [src/c_api.h:18-197](), [src/c_api.cpp:37-45]()

## Core C API Components

### Allocator API
The allocator interface enables custom memory management strategies from C code. The implementation provides `PoolAllocator_c_api` and `UnlockedPoolAllocator_c_api` [src/c_api.cpp:48-130]() which wrap the C++ allocators.

| Function | Purpose |
|----------|---------|
| `ncnn_allocator_create_pool_allocator()` | Creates thread-safe pooled allocator [src/c_api.cpp:114]() |
| `ncnn_allocator_create_unlocked_pool_allocator()` | Creates non-thread-safe pooled allocator [src/c_api.cpp:123]() |
| `ncnn_allocator_destroy(allocator)` | Frees allocator resources [src/c_api.cpp:132]() |

The `pthis` member holds a pointer to the actual C++ allocator implementation [src/c_api.h:25](). Wrapper classes override `fastMalloc`/`fastFree` to invoke the function pointers stored in the `ncnn_allocator_t` struct [src/c_api.cpp:57-65]().

Sources: [src/c_api.h:22-33](), [src/c_api.cpp:48-139]()

### Option API
Configuration object for inference behavior. It maps directly to the `ncnn::Option` class [src/c_api.cpp:30]().

| Function | Purpose |
|----------|---------|
| `ncnn_option_create()` | Creates default option object [src/c_api.cpp:142]() |
| `ncnn_option_set_num_threads(opt, n)` | Sets thread pool size [src/c_api.cpp:157]() |
| `ncnn_option_set_use_vulkan_compute(opt, flag)` | Enables GPU acceleration [src/c_api.cpp:262]() |
| `ncnn_option_destroy(opt)` | Frees option object [src/c_api.cpp:147]() |

Sources: [src/c_api.h:36-77](), [src/c_api.cpp:142-200]()

### Mat API
Tensor container with support for 1D, 2D, 3D, and 4D arrays [src/c_api.h:80-98]().

**Creation Functions**:
- `ncnn_mat_create()`: Empty mat [src/c_api.cpp:203]().
- `ncnn_mat_create_3d(w, h, c, allocator)`: 3D mat (w×h×c channels) [src/c_api.cpp:227]().
- `ncnn_mat_create_external_3d(...)`: Wraps external data buffer [src/c_api.cpp:263]().

**Pixel Format Conversion**:
If `NCNN_PIXEL` is enabled [src/c_api.h:121](), functions like `ncnn_mat_from_pixels` and `ncnn_mat_to_pixels` are available.

Title: Pixel to Mat Data Flow
```mermaid
graph LR
    PixelBuffer["unsigned char* pixels<br/>(RGB/BGR/GRAY/RGBA)"]
    
    ncnn_mat_from_pixels["ncnn_mat_from_pixels()"]
    ncnn_mat_from_pixels_resize["ncnn_mat_from_pixels_resize()"]
    
    MatNCNN["ncnn_mat_t<br/>(float32, CHW layout)"]
    
    ncnn_mat_to_pixels["ncnn_mat_to_pixels()"]
    
    PixelBuffer --> ncnn_mat_from_pixels
    PixelBuffer --> ncnn_mat_from_pixels_resize
    
    ncnn_mat_from_pixels --> MatNCNN
    ncnn_mat_from_pixels_resize --> MatNCNN
    
    MatNCNN --> ncnn_mat_to_pixels
    
    ncnn_mat_to_pixels --> PixelBuffer
```

Sources: [src/c_api.h:80-130](), [src/c_api.cpp:203-506]()

### Net and Extractor API
The `Net` manages the model graph, while `Extractor` handles a specific inference pass.

| Function | Purpose |
|----------|---------|
| `ncnn_net_create()` | Allocates empty Net [src/c_api.cpp:525]() |
| `ncnn_net_load_param(net, path)` | Loads `.param` file [src/c_api.cpp:542]() |
| `ncnn_net_load_model(net, path)` | Loads `.bin` file [src/c_api.cpp:611]() |
| `ncnn_extractor_input(ex, name, mat)` | Sets named input blob [src/c_api.cpp:765]() |
| `ncnn_extractor_extract(ex, name, mat)` | Retrieves named output blob [src/c_api.cpp:795]() |

Sources: [src/c_api.h:127-197](), [src/c_api.cpp:525-873]()

## Python Bindings

The Python bindings are implemented using `pybind11` in `python/src/main.cpp`.

### Code Entity Mapping

Title: Python to C++ Entity Association
```mermaid
graph TB
    subgraph "Python Entity (ncnn module)"
        PyNet["ncnn.Net"]
        PyMat["ncnn.Mat"]
        PyExtractor["ncnn.Extractor"]
        PyOption["ncnn.Option"]
    end

    subgraph "C++ Entity (ncnn namespace)"
        Net["ncnn::Net"]
        Mat["ncnn::Mat"]
        Extractor["ncnn::Extractor"]
        Option["ncnn::Option"]
    end

    subgraph "Binding Code (python/src/main.cpp)"
        BindNet["py::class_<Net>"]
        BindMat["py::class_<Mat>"]
        BindEx["py::class_<Extractor>"]
        BindOpt["py::class_<Option>"]
    end

    PyNet -- "Bound by" --> BindNet
    BindNet -- "Wraps" --> Net
    
    PyMat -- "Bound by" --> BindMat
    BindMat -- "Wraps" --> Mat
    
    PyExtractor -- "Bound by" --> BindEx
    BindEx -- "Wraps" --> Extractor

    PyOption -- "Bound by" --> BindOpt
    BindOpt -- "Wraps" --> Option
```

### Key Bindings Implementation
The Python module is defined as `ncnn` [python/src/main.cpp:106]().

- **Net**: Bound with methods like `load_param`, `load_model`, and `create_extractor` [python/src/main.cpp:258-348]().
- **Mat**: Supports NumPy array conversion and provides constructors for various dimensions [python/src/main.cpp:457-550]().
- **Extractor**: Provides `input` and `extract` methods [python/src/main.cpp:350-410]().
- **Option**: Exposes performance tuning parameters like `num_threads`, `use_vulkan_compute`, and precision modes [python/src/main.cpp:203-256]().

### Custom Layer Support in Python
The Python bindings provide a mechanism to register custom layers implemented in Python or C++. A `LayerFactory` system is used to bridge Python-side layer creation with the ncnn registry [python/src/main.cpp:39-75](). This involves `LayerFactoryDeclear` and `LayerFactoryDefine` macros to generate static creator/destroyer functions for up to 10 custom layers [python/src/main.cpp:49-104]().

### Build Configuration
The bindings are built when `NCNN_PYTHON` is enabled [CMakeLists.txt:90](). The build system handles platform-specific details and generates the shared library required for the Python module. It relies on `pybind11` for seamless C++ and Python interop [python/src/main.cpp:4-7]().

Sources: [python/src/main.cpp:39-600](), [CMakeLists.txt:90](), [src/platform.h.in:15]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [benchmark/CMakeLists.txt](benchmark/CMakeLists.txt)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/RankCards/CMakeLists.txt](benchmark/RankCards/CMakeLists.txt)
- [benchmark/RankCards/README.md](benchmark/RankCards/README.md)
- [benchmark/RankCards/Rcards.h](benchmark/RankCards/Rcards.h)
- [benchmark/RankCards/main.cpp](benchmark/RankCards/main.cpp)
- [benchmark/benchncnn.cpp](benchmark/benchncnn.cpp)
- [benchmark/benchncnn_param_data.h.in](benchmark/benchncnn_param_data.h.in)
- [cmake/ncnnConfig.cmake.in](cmake/ncnnConfig.cmake.in)
- [cmake/ncnn_add_param.cmake](cmake/ncnn_add_param.cmake)
- [cmake/ncnn_generate_param_header.cmake](cmake/ncnn_generate_param_header.cmake)
- [docs/how-to-use-and-FAQ/quantized-int8-inference.md](docs/how-to-use-and-FAQ/quantized-int8-inference.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/arcface.cpp](examples/arcface.cpp)
- [examples/piper.cpp](examples/piper.cpp)
- [examples/whisper.cpp](examples/whisper.cpp)
- [src/benchmark.cpp](src/benchmark.cpp)
- [src/benchmark.h](src/benchmark.h)
- [toolchains/mips32r2-linux-gnu.toolchain.cmake](toolchains/mips32r2-linux-gnu.toolchain.cmake)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/caffe/CMakeLists.txt](tools/caffe/CMakeLists.txt)
- [tools/darknet/CMakeLists.txt](tools/darknet/CMakeLists.txt)
- [tools/mxnet/CMakeLists.txt](tools/mxnet/CMakeLists.txt)
- [tools/onnx/CMakeLists.txt](tools/onnx/CMakeLists.txt)
- [tools/onnx/onnx.proto](tools/onnx/onnx.proto)
- [tools/quantize/CMakeLists.txt](tools/quantize/CMakeLists.txt)
- [tools/quantize/README.md](tools/quantize/README.md)
- [tools/quantize/ncnn2table.cpp](tools/quantize/ncnn2table.cpp)
- [tools/quantize/npy.hpp](tools/quantize/npy.hpp)

</details>



This page provides an overview of the standalone executable tools and example applications shipped alongside the ncnn library. These tools cover benchmarking, post-training quantization, model optimization, and real-world application patterns. They are separate binaries that consume or produce ncnn model files (`.param` / `.bin`).

For detailed coverage of specific tool groups, see:
- [Benchmarking System](#8.1) — Explain `benchncnn` tool for performance measurement, including embedded model parameters, Vulkan/CPU comparison, and power mode testing.
- [Post-Training Quantization Tools](#8.2) — Detail `ncnn2int8` for INT8 quantization calibration, `ncnn2table` for scale generation, and the quantization pipeline.
- [Example Applications](#8.3) — Showcase example applications demonstrating common use cases, C API usage (`squeezenet_c_api`), and integration patterns.
- [Model Conversion and Optimization](#6) — Overview of converting models from PyTorch (PNNX), ONNX, Caffe, and MXNet to ncnn format.

Sources: [tools/CMakeLists.txt:1-46](), [benchmark/CMakeLists.txt:1-69](), [examples/CMakeLists.txt:1-93]()

---

## Tool Inventory

The following table summarizes all tools and example applications built from the ncnn repository, their source locations, and primary functions.

| Tool | Source Location | Purpose | CMake Target |
|---|---|---|---|
| **Benchmarking Tools** | | | |
| `benchncnn` | [benchmark/benchncnn.cpp:246-467]() | Measure inference latency across CPU and Vulkan GPU | `benchncnn` |
| `RankCards` | [benchmark/RankCards/main.cpp:1-50]() | Parse benchmark results and rank hardware by speed | `RankCards` |
| **Quantization Tools** | | | |
| `ncnn2table` | [tools/quantize/ncnn2table.cpp:1-184]() | Generate INT8 calibration table using KL/ACIQ/EQ methods | `ncnn2table` |
| `ncnn2int8` | [tools/quantize/ncnn2int8.cpp:1-136]() | Apply calibration table to produce INT8 quantized model | `ncnn2int8` |
| **Optimization Tools** | | | |
| `ncnnoptimize` | [tools/ncnnoptimize.cpp:31-35]() | Layer fusion, FP16 weight conversion, graph pruning | `ncnnoptimize` |
| `ncnn2mem` | [tools/ncnn2mem.cpp:25-29]() | Convert `.param` / `.bin` files into C byte arrays | `ncnn2mem` |
| `ncnnmerge` | [tools/ncnnmerge.cpp:37-37]() | Merge multiple ncnn models into one | `ncnnmerge` |
| **Model Converters** | | | |
| `caffe2ncnn` | [tools/caffe/caffe2ncnn.cpp:24-32]() | Convert Caffe models (requires Protobuf) | `caffe2ncnn` |
| `onnx2ncnn` | [tools/onnx/onnx2ncnn.cpp:24-32]() | Convert ONNX models (requires Protobuf) | `onnx2ncnn` |
| **Example Applications** | | | |
| `yolov5`, `yolo11`, etc. | [examples/CMakeLists.txt:51-64]() | Object detection examples (OpenCV/SimpleOCV) | Multiple targets |
| `whisper` | [examples/whisper.cpp:78-78]() | Speech recognition using Transformer models | `whisper` |
| `arcface` | [examples/arcface.cpp:44-44]() | Face recognition example | `arcface` |
| `piper` | [examples/piper.cpp:77-77]() | Text-to-speech (TTS) implementation | `piper` |

Sources: [tools/CMakeLists.txt:1-46](), [benchmark/CMakeLists.txt:1-69](), [tools/quantize/CMakeLists.txt:1-43](), [examples/CMakeLists.txt:1-93]()

---

## Tool Relationships in the Deployment Pipeline

The diagram below maps the relationship between command-line utilities and the underlying code entities that facilitate model transformation.

**Diagram: Tools in the ncnn deployment workflow**

```mermaid
flowchart TD
    A["Training Framework\n(PyTorch / ONNX / Caffe)"]
    A --> B["caffe2ncnn / onnx2ncnn /\npnnx"]
    B --> C[".param + .bin\n(float32 model)"]
    C --> D["ncnnoptimize\n(ncnnoptimize.cpp)"]
    D --> E[".param + .bin\n(optimized float32)"]
    E --> F["ncnn2table\n(QuantNet class)"]
    F --> G[".table\n(calibration data)"]
    G --> H["ncnn2int8\n(ncnn2int8.cpp)"]
    E --> H
    H --> I[".param + .bin\n(INT8 model)"]
    E --> J["ncnn2mem\n(ncnn2mem.cpp)"]
    I --> J
    J --> K["C array header\n(.id.h)"]
    E --> L["benchncnn\n(benchncnn.cpp)"]
    I --> L
    K --> L
    L --> M["Latency report\nmin / max / avg ms"]
```

Sources: [tools/CMakeLists.txt:25-45](), [tools/quantize/ncnn2table.cpp:64-99](), [tools/quantize/CMakeLists.txt:37-43](), [benchmark/README.md:1-30]()

---

## benchncnn

`benchncnn` is the primary tool for performance profiling. It uses a specialized `DataReaderFromEmpty` class [benchmark/benchncnn.cpp:24-36]() which bypasses the need for large binary weight files by filling buffers with zeros during `net.load_model(dr)` [benchmark/benchncnn.cpp:92-93](). This allows for rapid testing of network architectures using only the `.param` file.

**Command-line signature:**
```shell
./benchncnn [loop count] [num threads] [powersave] [gpu device] [cooling down] [(key=value)...]
  param=model.param
  shape=[227,227,3],..
```

**Internal Execution Flow:**

```mermaid
flowchart TD
    M["main()"]
    M --> OPT["ncnn::Option opt\n(.use_vulkan_compute\n.lightmode\n.num_threads)"]
    M --> BM["benchmark(comment, Mat, opt,\nmodel_param_data)"]
    BM --> NET["ncnn::Net net"]
    NET --> NL["net.load_param()\nor load_param_mem()"]
    NET --> DR["DataReaderFromEmpty::read()\n-- fills weights with 0 --"]
    BM --> WU["Warm-up loop\n(g_warmup_loop_count=8)"]
    WU --> EX["ncnn::Extractor ex\nex.input()\nex.extract()"]
    BM --> TL["Timed loop\n(g_loop_count=4)"]
    TL --> TIME["ncnn::get_current_time()"]
    TIME --> OUT["fprintf(stderr,\nmin / max / avg ms)"]
```

Sources: [benchmark/benchncnn.cpp:51-168](), [benchmark/benchncnn.cpp:246-467](), [benchmark/README.md:23-64](), [src/benchmark.cpp:44-65]()

---

## Post-Training Quantization Tools

The INT8 quantization suite consists of `ncnn2table` for calibration and `ncnn2int8` for model generation.

### ncnn2table
This tool extends the core `ncnn::Net` via the `QuantNet` class [tools/quantize/ncnn2table.cpp:64-99]() to collect activation statistics. It parses image or `.npy` datasets [tools/quantize/ncnn2table.cpp:204-249]() and supports multiple calibration algorithms:
* **KL Divergence**: Entropy-based calibration via `QuantNet::quantize_KL()` [tools/quantize/ncnn2table.cpp:85]().
* **ACIQ**: Analytical Clipping for Integer Quantization via `QuantNet::quantize_ACIQ()` [tools/quantize/ncnn2table.cpp:86]().
* **Equalization**: Signal-to-noise ratio optimization via `QuantNet::quantize_EQ()` [tools/quantize/ncnn2table.cpp:87]().

### ncnn2int8
Once a `.table` file is generated, `ncnn2int8` applies these scales to the model weights and parameters. It targets layers like `Convolution` [tools/quantize/ncnn2table.cpp:123](), `ConvolutionDepthWise` [tools/quantize/ncnn2table.cpp:123](), and `InnerProduct` [tools/quantize/ncnn2table.cpp:123](). The tool generates an INT8 version of the model which the ncnn library uses automatically during inference [docs/how-to-use-and-FAQ/quantized-int8-inference.md:104-112]().

Sources: [tools/quantize/ncnn2table.cpp:1-184](), [tools/quantize/CMakeLists.txt:37-43](), [docs/how-to-use-and-FAQ/quantized-int8-inference.md:1-102]()

---

## Example Applications

The `examples/` directory contains reference implementations of popular computer vision and audio models.

* **Vision Examples**: Implementations for YOLO (v2 through v11), RetinaFace, and MobileNet-SSD. These utilize either `OpenCV` or the lightweight `NCNN_SIMPLEOCV` for image processing [examples/CMakeLists.txt:3-9]().
* **Audio Examples**: `whisper.cpp` demonstrates a complex Transformer-based speech recognition pipeline [examples/CMakeLists.txt:78]().
* **C API Reference**: `squeezenet_c_api.cpp` serves as a template for integrating ncnn into projects using the pure C wrapper [examples/CMakeLists.txt:46]().

Sources: [examples/CMakeLists.txt:42-86](), [examples/whisper.cpp:78-78]()

---

# Page: Benchmarking System

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/CMakeLists.txt](benchmark/CMakeLists.txt)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/RankCards/CMakeLists.txt](benchmark/RankCards/CMakeLists.txt)
- [benchmark/RankCards/README.md](benchmark/RankCards/README.md)
- [benchmark/RankCards/Rcards.h](benchmark/RankCards/Rcards.h)
- [benchmark/RankCards/main.cpp](benchmark/RankCards/main.cpp)
- [benchmark/alexnet.param](benchmark/alexnet.param)
- [benchmark/benchncnn.cpp](benchmark/benchncnn.cpp)
- [benchmark/benchncnn_param_data.h.in](benchmark/benchncnn_param_data.h.in)
- [benchmark/googlenet.param](benchmark/googlenet.param)
- [benchmark/mnasnet.param](benchmark/mnasnet.param)
- [benchmark/mobilenet.param](benchmark/mobilenet.param)
- [benchmark/mobilenet_ssd.param](benchmark/mobilenet_ssd.param)
- [benchmark/mobilenet_v2.param](benchmark/mobilenet_v2.param)
- [benchmark/mobilenet_yolo.param](benchmark/mobilenet_yolo.param)
- [benchmark/proxylessnasnet.param](benchmark/proxylessnasnet.param)
- [benchmark/resnet18.param](benchmark/resnet18.param)
- [benchmark/shufflenet.param](benchmark/shufflenet.param)
- [benchmark/squeezenet.param](benchmark/squeezenet.param)
- [benchmark/squeezenet_ssd.param](benchmark/squeezenet_ssd.param)
- [benchmark/vgg16.param](benchmark/vgg16.param)
- [cmake/ncnn_add_param.cmake](cmake/ncnn_add_param.cmake)
- [cmake/ncnn_generate_param_header.cmake](cmake/ncnn_generate_param_header.cmake)
- [toolchains/mips32r2-linux-gnu.toolchain.cmake](toolchains/mips32r2-linux-gnu.toolchain.cmake)

</details>



The Benchmarking System provides tools for measuring neural network inference performance across different hardware platforms and configurations. The primary component is `benchncnn`, a command-line tool that executes inference on a suite of standard models or custom user models, reporting timing statistics for CPU and GPU execution paths.

For information about building ncnn, see [Platform Support and Build System](#1.1). For details on the runtime execution architecture being benchmarked, see [Core Runtime Architecture](#2).

## Overview

The benchmarking system consists of three main components:

1.  **benchncnn tool**: Command-line utility that measures inference performance on built-in or custom models [benchmark/benchncnn.cpp:1-50]().
2.  **Model embedding system**: Build-time mechanism for embedding model definitions as C arrays [benchmark/CMakeLists.txt:48-54]().
3.  **RankCards tool**: Post-processing utility that ranks hardware platforms by performance based on benchmark results [benchmark/RankCards/README.md]().

### System Data Flow

The following diagram illustrates the lifecycle of a benchmark, from model definition to final ranking.

Title: Benchmarking Data Flow and Toolchain
```mermaid
graph TB
    subgraph "Build_Time"
        ParamFiles["Model .param Files<br/>(alexnet.param, mobilenet.param, etc.)"]
        ParamMacro["ncnn_add_param.cmake<br/>CMake macro"]
        GenerateScript["ncnn_generate_param_header.cmake<br/>Conversion script"]
        
        ParamFiles --> ParamMacro
        ParamMacro --> GenerateScript
        GenerateScript --> ParamHeaders["Generated .hex.h Files<br/>(C array headers)"]
        ParamHeaders --> BenchBinary["benchncnn Executable"]
    end
    
    subgraph "Runtime_Execution_Space"
        BenchBinary --> Execution["benchmark() function"]
        UserModel["User .param File<br/>(optional)"]
        UserModel --> Execution
        
        Execution --> RandomWeights["DataReaderFromEmpty<br/>Generate random weights"]
        RandomWeights --> NetLoad["Net::load_param/load_model"]
        NetLoad --> Inference["Multiple inference loops<br/>with high_resolution_clock"]
        Inference --> Results["Performance Statistics<br/>(min/max/avg ms)"]
    end
    
    subgraph "Analysis"
        Results --> README["benchmark/README.md<br/>Published results"]
        README --> RankCards["RankCards Tool"]
        RankCards --> Rankings["Performance Rankings<br/>Weighted Ratio vs reference board"]
    end
```

Sources: [benchmark/README.md:1-7](), [benchmark/benchncnn.cpp:51-168](), [benchmark/CMakeLists.txt:10-56](), [cmake/ncnn_add_param.cmake:2-37]()

## benchncnn Tool Architecture

The `benchncnn` tool measures inference performance by running models with randomly generated weights. This approach exercises the full compute pipeline (Convolution, Pooling, etc.) without requiring large binary weight files [benchmark/README.md:1-5]().

### Command-Line Interface and Parameters

The tool accepts positional arguments followed by optional key-value pairs for custom models [benchmark/benchncnn.cpp:179-182]().

Title: benchncnn CLI Parameter Mapping
```mermaid
graph LR
    CLI["Command Line Arguments<br/>argv[]"]
    
    CLI --> LoopCount["loop_count<br/>Default: 4"]
    CLI --> NumThreads["num_threads<br/>Default: get_physical_big_cpu_count()"]
    CLI --> Powersave["powersave<br/>0=all, 1=little, 2=big cores"]
    CLI --> GPUDevice["gpu_device<br/>-1=CPU, 0+=GPU index"]
    CLI --> CoolingDown["cooling_down<br/>0=disabled, 1=enabled"]
    CLI --> KeyValue["Optional (key=value)"]
    
    KeyValue --> ParamPath["param=model.param"]
    KeyValue --> ShapeSpec["shape=[w,h,c],..."]
```

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `loop_count` | int | 4 | Number of inference iterations for statistics [benchmark/benchncnn.cpp:39]() |
| `num_threads` | int | physical_big_cpu_count | Thread pool size for OpenMP [benchmark/benchncnn.cpp:249]() |
| `powersave` | int | 2 | CPU core selection (0=all, 1=little, 2=big) [benchmark/benchncnn.cpp:250]() |
| `gpu_device` | int | -1 | GPU device index (-1 for CPU-only) [benchmark/benchncnn.cpp:251]() |
| `cooling_down` | int | 1 | Enable 10s sleep between tests to prevent throttling [benchmark/benchncnn.cpp:252]() |
| `param` | string | - | Path to a custom `.param` file [benchmark/benchncnn.cpp:305]() |
| `shape` | string | - | Input tensor shapes in `[w,h,c]` format [benchmark/benchncnn.cpp:309]() |

Sources: [benchmark/benchncnn.cpp:177-182](), [benchmark/benchncnn.cpp:246-313](), [benchmark/README.md:53-63]()

### Memory and Device Management

The tool utilizes global allocators to manage memory during benchmarking. These are cleared between model runs to ensure a clean state [benchmark/benchncnn.cpp:61-70]().

*   **CPU Allocators**: `g_blob_pool_allocator` (of type `ncnn::UnlockedPoolAllocator`) and `g_workspace_pool_allocator` (of type `ncnn::PoolAllocator`) [benchmark/benchncnn.cpp:42-43]().
*   **GPU Allocators**: `g_blob_vkallocator` and `g_staging_vkallocator` are used when `NCNN_VULKAN` is enabled [benchmark/benchncnn.cpp:45-49]().

Sources: [benchmark/benchncnn.cpp:42-49](), [benchmark/benchncnn.cpp:61-70]()

### DataReaderFromEmpty Class

To simulate weight loading without disk I/O, `benchncnn` defines `DataReaderFromEmpty` [benchmark/benchncnn.cpp:24-36](). It implements the `ncnn::DataReader` interface, where the `read` function simply fills the buffer with zeros using `memset` to simulate valid but empty model weights [benchmark/benchncnn.cpp:31-35]().

Sources: [benchmark/benchncnn.cpp:24-36](), [benchmark/benchncnn.cpp:92-93]()

## Benchmark Execution Flow

The core logic resides in the `benchmark()` function, which handles network initialization, warmup, and timing loops [benchmark/benchncnn.cpp:51-168]().

### Execution Logic

1.  **Skip Check**: If the model name contains "int8" and `opt.use_vulkan_compute` is true, the test is skipped as INT8 is currently not supported on GPU [benchmark/benchncnn.cpp:53-59]().
2.  **Net Setup**: An `ncnn::Net` instance is created and configured with `ncnn::Option` [benchmark/benchncnn.cpp:72-74]().
3.  **Model Loading**: Parameters are loaded via `net.load_param()`. Weights are "loaded" via `net.load_model(dr)` using the `DataReaderFromEmpty` instance [benchmark/benchncnn.cpp:83-93]().
4.  **Cooling Down**: If `g_enable_cooling_down` is true, the system calls `ncnn::sleep(10000)` before starting to avoid thermal throttling [benchmark/benchncnn.cpp:98-102]().
5.  **Warmup**: The model runs for `g_warmup_loop_count` iterations to prime the instruction cache [benchmark/benchncnn.cpp:118-132]().
6.  **Timing Loop**: The model runs for `g_loop_count` iterations. Start and end times are captured using `ncnn::get_current_time()` [benchmark/benchncnn.cpp:138-163]().

Sources: [benchmark/benchncnn.cpp:51-168](), [benchmark/README.md:98-101]()

### High-Precision Timing

The `ncnn::get_current_time()` function is utilized to provide millisecond-resolution timestamps during the timing loop [benchmark/benchncnn.cpp:140-156](). Implementation varies by platform, using `std::chrono` for C++11, `QueryPerformanceCounter` for Windows, or `gettimeofday` for Unix.

Sources: [benchmark/benchncnn.cpp:140]().

## Model Embedding System

ncnn embeds a standard suite of models directly into the `benchncnn` binary [benchmark/CMakeLists.txt:10-54]().

### Build-time Generation

The `benchmark/CMakeLists.txt` file defines a list of `.param` files in `benchncnn_PARAMS` [benchmark/CMakeLists.txt:10-46](). For each file, the `ncnn_add_param` macro is invoked [benchmark/CMakeLists.txt:48-50]().

1.  **Conversion**: The macro calls `ncnn_generate_param_header.cmake`, which reads the text `.param` file and converts it into a C-style hexadecimal array [cmake/ncnn_add_param.cmake:2-37]().
2.  **Header Generation**: These arrays are saved as `.hex.h` files and aggregated into `benchncnn_param_data.h` via `configure_file` [benchmark/CMakeLists.txt:54]().
3.  **Inclusion**: `benchncnn.cpp` includes this generated header to access model definitions via memory pointers [benchmark/benchncnn.cpp:18]().

Sources: [benchmark/CMakeLists.txt:10-54](), [cmake/ncnn_add_param.cmake:2-37](), [benchmark/benchncnn.cpp:18]()

### Built-in Models

The system includes 40+ models, including standard FP32 versions and optimized INT8 variants such as `googlenet_int8`, `mobilenet_int8`, and `resnet50_int8` [benchmark/CMakeLists.txt:10-46](). It also includes modern architectures like `vision_transformer.param` [benchmark/CMakeLists.txt:42]().

Sources: [benchmark/CMakeLists.txt:10-46]().

## Custom Model Benchmarking

Users can benchmark external models using the `param=` and `shape=` arguments [benchmark/benchncnn.cpp:179-182]().

### Shape Parsing

The `parse_shape_list` function processes the `shape` string using `strtok` and `sscanf`, supporting 1D to 4D tensors [benchmark/benchncnn.cpp:184-244]().

Title: Shape String Parsing Logic
```mermaid
graph TD
    InputStr["shape=[224,224,3]"] --> Tokenize["strtok(s, '[]')"]
    Tokenize --> Sscanf["sscanf(pch, '%d%n')"]
    Sscanf --> MatCreation["ncnn::Mat(shape[0], shape[1], shape[2])"]
```

Sources: [benchmark/benchncnn.cpp:184-244](), [benchmark/benchncnn.cpp:309-318]()

## RankCards: Performance Analysis

`RankCards` is a utility located in `benchmark/RankCards` that processes benchmark results to produce a ranked list of hardware performance [benchmark/RankCards/README.md]().

### Logic and Weighting

`RankCards` parses the output of `benchncnn` runs and calculates a performance ratio for each board relative to a reference board [benchmark/RankCards/Rcards.h:38-171]().

*   **Ratio Calculation**: It uses a weighted average of ratios across all models [benchmark/RankCards/Rcards.h:160-170]().
*   **Logarithmic Weighting**: The weight for each model is based on the log of the reference execution time (`log(time_ref)`), giving more importance to models that are more computationally intensive [benchmark/RankCards/Rcards.h:164]().

Sources: [benchmark/RankCards/Rcards.h:38-171](), [benchmark/RankCards/main.cpp:22-172](), [benchmark/RankCards/README.md]()

## Usage and Platform Optimization

### Android Performance Mode

For accurate results on Android, it is recommended to set the CPU/GPU to "performance" mode to lock frequencies [benchmark/README.md:65-88]().

```bash
# Set CPU performance mode
echo "performance" > /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor
# Set GPU performance mode (Adreno)
echo "performance" > /sys/class/kgsl/kgsl-3d0/devfreq/governor
```

Sources: [benchmark/README.md:65-88]()

### Typical Output

The tool outputs the minimum, maximum, and average time in milliseconds for each model [benchmark/README.md:102-134]().

```text
          squeezenet  min =   11.66  max =   11.80  avg =   11.74
           mobilenet  min =   19.56  max =   19.73  avg =   19.65
```

Sources: [benchmark/README.md:102-104](), [benchmark/benchncnn.cpp:167]()

---

# Page: Post-Training Quantization Tools

# Post-Training Quantization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cmake/ncnnConfig.cmake.in](cmake/ncnnConfig.cmake.in)
- [docs/how-to-use-and-FAQ/quantized-int8-inference.md](docs/how-to-use-and-FAQ/quantized-int8-inference.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/arcface.cpp](examples/arcface.cpp)
- [examples/piper.cpp](examples/piper.cpp)
- [examples/whisper.cpp](examples/whisper.cpp)
- [src/benchmark.cpp](src/benchmark.cpp)
- [src/benchmark.h](src/benchmark.h)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/caffe/CMakeLists.txt](tools/caffe/CMakeLists.txt)
- [tools/caffe/caffe.proto](tools/caffe/caffe.proto)
- [tools/caffe/caffe2ncnn.cpp](tools/caffe/caffe2ncnn.cpp)
- [tools/darknet/CMakeLists.txt](tools/darknet/CMakeLists.txt)
- [tools/modelwriter.h](tools/modelwriter.h)
- [tools/mxnet/CMakeLists.txt](tools/mxnet/CMakeLists.txt)
- [tools/mxnet/mxnet2ncnn.cpp](tools/mxnet/mxnet2ncnn.cpp)
- [tools/ncnnoptimize.cpp](tools/ncnnoptimize.cpp)
- [tools/onnx/CMakeLists.txt](tools/onnx/CMakeLists.txt)
- [tools/onnx/onnx.proto](tools/onnx/onnx.proto)
- [tools/onnx/onnx2ncnn.cpp](tools/onnx/onnx2ncnn.cpp)
- [tools/quantize/CMakeLists.txt](tools/quantize/CMakeLists.txt)
- [tools/quantize/README.md](tools/quantize/README.md)
- [tools/quantize/ncnn2int8.cpp](tools/quantize/ncnn2int8.cpp)
- [tools/quantize/ncnn2table.cpp](tools/quantize/ncnn2table.cpp)
- [tools/quantize/npy.hpp](tools/quantize/npy.hpp)

</details>



## Purpose and Scope

This document describes ncnn's post-training quantization (PTQ) toolchain for converting FP32 models to INT8 format. The tools enable INT8 inference on mobile devices with minimal accuracy loss through careful calibration. Two primary tools are covered:

- **`ncnn2table`**: Generates quantization calibration tables using KL divergence, ACIQ, or EQ methods.
- **`ncnn2int8`**: Applies calibration tables to quantize FP32 models to INT8 by transforming weights and updating layer parameters.

For information about INT8 runtime execution and layer implementations, see [INT8 Quantization and Precision Modes](#5.4). For model optimization before quantization, see [Model Optimization Tools](#6.5).

Sources: [tools/quantize/ncnn2table.cpp:1-100](), [tools/quantize/ncnn2int8.cpp:1-20]()

---

## Quantization Workflow Overview

```mermaid
graph TB
    FP32Model["FP32 Model<br/>.param + .bin"]
    CalibData["Calibration Dataset<br/>Images or NPY files"]
    
    OptModel["Optimized Model<br/>(optional)<br/>ncnnoptimize"]
    
    ncnn2table["ncnn2table Tool<br/>Calibration Engine"]
    
    TableFile[".table File<br/>Quantization Scales"]
    
    ncnn2int8["ncnn2int8 Tool<br/>Model Quantizer"]
    
    INT8Model["INT8 Model<br/>.param + .bin"]
    
    subgraph "Calibration Methods"
        KLMethod["KL Divergence<br/>Histogram-based<br/>2048 bins"]
        ACIQMethod["ACIQ<br/>Gaussian clipping<br/>alpha_gaussian"]
        EQMethod["EQ<br/>Cosine similarity<br/>Layer-by-layer"]
    end
    
    FP32Model --> OptModel
    OptModel --> ncnn2table
    CalibData --> ncnn2table
    
    ncnn2table --> KLMethod
    ncnn2table --> ACIQMethod
    ncnn2table --> EQMethod
    
    KLMethod --> TableFile
    ACIQMethod --> TableFile
    EQMethod --> TableFile
    
    TableFile --> ncnn2int8
    OptModel --> ncnn2int8
    
    ncnn2int8 --> INT8Model
```

**Quantization Workflow Diagram**: The complete PTQ pipeline from FP32 model to INT8 deployment.

The quantization process consists of two distinct phases:

1. **Calibration Phase** (`ncnn2table`): Runs FP32 model inference on calibration data to collect activation statistics and compute optimal quantization scales.
2. **Quantization Phase** (`ncnn2int8`): Applies the calibration scales to convert model weights and activations to INT8 representation.

Sources: [tools/quantize/ncnn2table.cpp:64-99](), [tools/quantize/ncnn2int8.cpp:108-131]()

---

## QuantNet Architecture

```mermaid
graph TB
    QuantNet["QuantNet Class<br/>Extends ncnn::Net"]
    
    subgraph "Member Variables"
        InputBlobs["input_blobs<br/>vector&lt;int&gt;<br/>Input layer indices"]
        ConvLayers["conv_layers<br/>vector&lt;int&gt;<br/>Quantizable layer indices"]
        ConvBottomBlobs["conv_bottom_blobs<br/>vector&lt;int&gt;<br/>Input blob indices"]
        ConvTopBlobs["conv_top_blobs<br/>vector&lt;int&gt;<br/>Output blob indices"]
        
        QuantBlobStats["quant_blob_stats<br/>vector&lt;QuantBlobStat&gt;<br/>Per-blob statistics"]
        WeightScales["weight_scales<br/>vector&lt;ncnn::Mat&gt;<br/>Per-channel scales"]
        BlobScales["bottom_blob_scales<br/>vector&lt;ncnn::Mat&gt;<br/>Activation scales"]
    end
    
    subgraph "Configuration"
        ListsPaths["listspaths<br/>Input file lists"]
        MeansNorms["means/norms<br/>Preprocessing params"]
        Shapes["shapes<br/>Input dimensions"]
        TypeToPixels["type_to_pixels<br/>Pixel format"]
        FileType["file_type<br/>0=image, 1=npy"]
    end
    
    subgraph "Methods"
        Init["init()<br/>Find quantizable layers"]
        QuantKL["quantize_KL()<br/>Histogram + KL divergence"]
        QuantACIQ["quantize_ACIQ()<br/>Gaussian clipping"]
        QuantEQ["quantize_EQ()<br/>Cosine similarity"]
        SaveTable["save_table()<br/>Write .table file"]
    end
    
    QuantNet --> InputBlobs
    QuantNet --> ConvLayers
    QuantNet --> ConvBottomBlobs
    QuantNet --> ConvTopBlobs
    QuantNet --> QuantBlobStats
    QuantNet --> WeightScales
    QuantNet --> BlobScales
    
    QuantNet --> ListsPaths
    QuantNet --> MeansNorms
    QuantNet --> Shapes
    QuantNet --> TypeToPixels
    QuantNet --> FileType
    
    QuantNet --> Init
    QuantNet --> QuantKL
    QuantNet --> QuantACIQ
    QuantNet --> QuantEQ
    QuantNet --> SaveTable
```

**QuantNet Class Structure**: The `QuantNet` class orchestrates calibration by extending `ncnn::Net` with quantization-specific functionality.

The `QuantNet` class inherits from `ncnn::Net` [tools/quantize/ncnn2table.cpp:64-65]() and provides direct access to internal structures through member references `blobs` and `layers` [tools/quantize/ncnn2table.cpp:69-70](). The `init()` method identifies all quantizable layers (`Convolution`, `ConvolutionDepthWise`, `InnerProduct`) and their input/output blob indices [tools/quantize/ncnn2table.cpp:107-139]().

Sources: [tools/quantize/ncnn2table.cpp:42-139]()

---

## QuantBlobStat Data Structure

```mermaid
graph LR
    QuantBlobStat["QuantBlobStat"]
    
    subgraph "Common Fields"
        Threshold["threshold: float<br/>Final quantization threshold"]
        Absmax["absmax: float<br/>Maximum absolute value"]
    end
    
    subgraph "ACIQ Fields"
        Total["total: int<br/>Total element count"]
    end
    
    subgraph "KL Fields"
        Histogram["histogram: vector&lt;uint64_t&gt;<br/>2048 bins"]
        HistNormed["histogram_normed: vector&lt;float&gt;<br/>Normalized distribution"]
    end
    
    QuantBlobStat --> Threshold
    QuantBlobStat --> Absmax
    QuantBlobStat --> Total
    QuantBlobStat --> Histogram
    QuantBlobStat --> HistNormed
```

**QuantBlobStat Structure**: Per-blob statistics storage for different quantization methods.

Each blob tracked for quantization maintains a `QuantBlobStat` instance [tools/quantize/ncnn2table.cpp:42-43](). The `threshold` field stores the final quantization threshold, from which the scale is computed as `scale = 127 / threshold` [tools/quantize/ncnn2table.cpp:192](). The `absmax` field records the maximum absolute activation value observed across all calibration samples [tools/quantize/ncnn2table.cpp:48]().

Sources: [tools/quantize/ncnn2table.cpp:42-62]()

---

## Calibration Input Processing

### Image Input Processing

The `read_and_resize_image()` function [tools/quantize/ncnn2table.cpp:260]() supports flexible resizing modes: exact dimensions when both width and height are positive, no resizing when both are non-positive, or aspect-ratio-preserving scaling when only one dimension is specified [tools/quantize/ncnn2table.cpp:252-258](). Pixel format conversion occurs via `ncnn::Mat::PIXEL_BGR/RGB/GRAY` constants combined with target formats.

Sources: [tools/quantize/ncnn2table.cpp:251-260]()

### NPY Input Processing

NPY input supports models with arbitrary input dimensions (1D to 4D) [tools/quantize/ncnn2table.cpp:235-248](). The `read_npy` function [tools/quantize/ncnn2table.cpp:204-205]() validates that the file dimensions match the expected input shape exactly [tools/quantize/ncnn2table.cpp:220-233]().

Sources: [tools/quantize/ncnn2table.cpp:204-249]()

---

## ncnn2int8 Tool

The `ncnn2int8` tool applies the calibration table to convert an FP32 model to INT8 format. It inherits from `ModelWriter` [tools/quantize/ncnn2int8.cpp:108-109]() to handle model serialization.

```mermaid
graph TB
    NetQuantize["NetQuantize Class<br/>Extends ModelWriter"]
    
    subgraph "Member Tables"
        BlobTable["blob_int8scale_table<br/>map&lt;string, ncnn::Mat&gt;"]
        WeightTable["weight_int8scale_table<br/>map&lt;string, ncnn::Mat&gt;"]
    end
    
    subgraph "Quantization Logic"
        QuantConv["quantize_convolution()<br/>Quantize weight + set scales"]
        QuantConvDW["quantize_convolutiondepthwise()"]
        QuantIP["quantize_innerproduct()"]
        QuantRNN["quantize_rnn()"]
        QuantLSTM["quantize_lstm()"]
        QuantGRU["quantize_gru()"]
        QuantEmbed["quantize_embed()"]
        QuantGEMM["quantize_gemm()"]
        QuantMHA["quantize_multiheadattention()"]
        QuantSDPA["quantize_sdpa()"]
        FuseReq["fuse_requantize()<br/>Optimization pass"]
    end
    
    NetQuantize --> BlobTable
    NetQuantize --> WeightTable
    NetQuantize --> QuantConv
    NetQuantize --> QuantConvDW
    NetQuantize --> QuantIP
    NetQuantize --> QuantRNN
    NetQuantize --> QuantLSTM
    NetQuantize --> QuantGRU
    NetQuantize --> QuantEmbed
    NetQuantize --> QuantGEMM
    NetQuantize --> QuantMHA
    NetQuantize --> QuantSDPA
    NetQuantize --> FuseReq
```

**NetQuantize Implementation**: The class responsible for the actual bit-depth conversion and model parameter updates.

### Key Implementation Details

- **Scale Table Reading**: The `read_int8scale_table` function [tools/quantize/ncnn2int8.cpp:37-38]() parses the `.table` file into internal maps. It identifies weight scales by searching for the `_param_` suffix in keys [tools/quantize/ncnn2int8.cpp:91-94]().
- **Weight Quantization**: In `quantize_convolution` [tools/quantize/ncnn2int8.cpp:138-139](), weights are reshaped and converted using `ncnn::quantize_to_int8` [tools/quantize/ncnn2int8.cpp:181-183]().
- **Scale Term**: The tool sets `int8_scale_term = 2` [tools/quantize/ncnn2int8.cpp:188]() in the layer parameters (e.g., `ncnn::Convolution`) to notify the runtime to use INT8 execution paths.
- **Extended Layer Support**: Beyond standard convolutions, the tool supports quantizing complex layers including RNN [tools/quantize/ncnn2int8.cpp:121](), LSTM [tools/quantize/ncnn2int8.cpp:122](), and attention mechanisms like SDPA [tools/quantize/ncnn2int8.cpp:128]().

Sources: [tools/quantize/ncnn2int8.cpp:37-194](), [tools/modelwriter.h:208-212]()

---

## Build System Configuration

The quantization tools are conditionally built based on CMake flags in `tools/CMakeLists.txt` and `tools/quantize/CMakeLists.txt`:

| Flag | Purpose |
|------|---------|
| `NCNN_INT8` | Master toggle for building `ncnn2table` and `ncnn2int8` [tools/CMakeLists.txt:19-23](). |
| `NCNN_PIXEL` | Required for `ncnn2table` image processing support [tools/quantize/CMakeLists.txt:2-3](). |
| `NCNN_SIMPLEOCV` | Enables built-in minimal image loading if OpenCV is not found [tools/quantize/CMakeLists.txt:23-26](). |

Sources: [tools/CMakeLists.txt:19-23](), [tools/quantize/CMakeLists.txt:1-44]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cmake/ncnnConfig.cmake.in](cmake/ncnnConfig.cmake.in)
- [docs/how-to-use-and-FAQ/quantized-int8-inference.md](docs/how-to-use-and-FAQ/quantized-int8-inference.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/arcface.cpp](examples/arcface.cpp)
- [examples/fasterrcnn.cpp](examples/fasterrcnn.cpp)
- [examples/mobilenetssd.cpp](examples/mobilenetssd.cpp)
- [examples/mobilenetv2ssdlite.cpp](examples/mobilenetv2ssdlite.cpp)
- [examples/nanodet.cpp](examples/nanodet.cpp)
- [examples/nanodetplus_pnnx.cpp](examples/nanodetplus_pnnx.cpp)
- [examples/peleenetssd_seg.cpp](examples/peleenetssd_seg.cpp)
- [examples/piper.cpp](examples/piper.cpp)
- [examples/retinaface.cpp](examples/retinaface.cpp)
- [examples/rfcn.cpp](examples/rfcn.cpp)
- [examples/shufflenetv2.cpp](examples/shufflenetv2.cpp)
- [examples/simplepose.cpp](examples/simplepose.cpp)
- [examples/squeezenet.cpp](examples/squeezenet.cpp)
- [examples/squeezenetssd.cpp](examples/squeezenetssd.cpp)
- [examples/whisper.cpp](examples/whisper.cpp)
- [examples/yolact.cpp](examples/yolact.cpp)
- [examples/yolov2.cpp](examples/yolov2.cpp)
- [examples/yolov3.cpp](examples/yolov3.cpp)
- [examples/yolov5.cpp](examples/yolov5.cpp)
- [examples/yolov5_pnnx.cpp](examples/yolov5_pnnx.cpp)
- [examples/yolov7.cpp](examples/yolov7.cpp)
- [examples/yolov7_pnnx.cpp](examples/yolov7_pnnx.cpp)
- [examples/yolox.cpp](examples/yolox.cpp)
- [src/benchmark.cpp](src/benchmark.cpp)
- [src/benchmark.h](src/benchmark.h)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/caffe/CMakeLists.txt](tools/caffe/CMakeLists.txt)
- [tools/darknet/CMakeLists.txt](tools/darknet/CMakeLists.txt)
- [tools/mxnet/CMakeLists.txt](tools/mxnet/CMakeLists.txt)
- [tools/onnx/CMakeLists.txt](tools/onnx/CMakeLists.txt)
- [tools/onnx/onnx.proto](tools/onnx/onnx.proto)
- [tools/quantize/CMakeLists.txt](tools/quantize/CMakeLists.txt)
- [tools/quantize/README.md](tools/quantize/README.md)
- [tools/quantize/ncnn2table.cpp](tools/quantize/ncnn2table.cpp)
- [tools/quantize/npy.hpp](tools/quantize/npy.hpp)

</details>



This document describes the example applications included in the ncnn repository that demonstrate practical usage patterns for various computer vision, speech processing, and text-to-speech tasks. These examples serve as reference implementations showing how to integrate ncnn into real-world applications.

For information about model conversion and optimization prior to deployment, see [Model Conversion and Optimization](#6). For benchmarking tools, see [Benchmarking System](#8.1). For post-training quantization, see [Post-Training Quantization Tools](#8.2).

## Build System Integration

The example applications are organized under the `examples/` directory and built conditionally based on configuration options. The build system requires either OpenCV or `NCNN_SIMPLEOCV` for image processing capabilities.

Title: Example Build Logic
```mermaid
graph TB
    subgraph "Build Configuration"
        NCNN_PIXEL["NCNN_PIXEL<br/>CMake Option"]
        OpenCV_Found["OpenCV Found"]
        NCNN_SIMPLEOCV["NCNN_SIMPLEOCV<br/>CMake Option"]
        
        NCNN_PIXEL --> CheckOpenCV{Check OpenCV}
        CheckOpenCV -->|Found| OpenCV_Found
        CheckOpenCV -->|Not Found| CheckSimpleOCV{Check SIMPLEOCV}
        CheckSimpleOCV -->|Enabled| NCNN_SIMPLEOCV
        CheckSimpleOCV -->|Disabled| SkipExamples["Skip Examples<br/>Warning Message"]
    end
    
    subgraph "Example Categories"
        OpenCV_Found --> BuildAll["Build All Examples"]
        NCNN_SIMPLEOCV --> BuildMost["Build Most Examples"]
        
        BuildAll --> CV["Computer Vision<br/>Object Detection<br/>Classification<br/>Segmentation"]
        BuildAll --> OCR["Optical Character<br/>Recognition<br/>ppocrv5"]
        BuildAll --> Advanced["Advanced CV<br/>rvm, p2pnet"]
        
        BuildMost --> BasicCV["Basic CV Examples"]
        BuildMost --> Speech["Speech & Audio<br/>whisper"]
        BuildMost --> TTS["Text-to-Speech<br/>piper"]
        BuildMost --> FaceRec["Face Recognition<br/>arcface"]
    end
    
    subgraph "ncnn_add_example Macro"
        Macro["ncnn_add_example(name)"]
        Macro --> CreateExec["add_executable(name name.cpp)"]
        CreateExec --> LinkLibs{Has OpenCV?}
        LinkLibs -->|Yes| LinkOpenCV["Link ncnn + OpenCV"]
        LinkLibs -->|No SIMPLEOCV| LinkSimple["Link ncnn<br/>Define USE_NCNN_SIMPLEOCV"]
        
        LinkOpenCV --> SetFolder["Set FOLDER Property<br/>examples"]
        LinkSimple --> SetFolder
    end
```

The build system utilizes a `ncnn_add_example` macro defined in `examples/CMakeLists.txt` to standardize the compilation of example source files. Each example is compiled as a standalone executable. When standard OpenCV is not available, ncnn provides a minimal implementation called `SimpleOCV` which implements core structures like `cv::Mat`, `cv::Rect`, and `cv::Point` to maintain source compatibility.

**Sources:** [examples/CMakeLists.txt:1-13](), [examples/CMakeLists.txt:15-30](), [examples/CMakeLists.txt:79-86]()

### Example Application List

| Category | Examples | Description |
|----------|----------|-------------|
| **Classification** | `squeezenet`, `shufflenetv2`, `yolov8_cls` | Image classification networks |
| **Object Detection** | `yolov2`, `yolov3`, `yolov5`, `yolov7`, `yolox`, `yolo11` | High-performance object detectors |
| | `mobilenetssd`, `squeezenetssd`, `mobilenetv2ssdlite`, `nanodet` | Mobile-optimized detectors |
| **Face Detection** | `retinaface`, `scrfd` | Face detection and landmark estimation |
| **Segmentation** | `yolact`, `yolov8_seg`, `peleenetssd_seg` | Instance and semantic segmentation |
| **Pose Estimation** | `simplepose`, `yolov8_pose`, `yolo11_pose` | Human pose estimation and keypoint detection |
| **Audio/Speech** | `whisper`, `piper` | Speech-to-text and Text-to-speech |
| **Face Recognition** | `arcface` | Face feature extraction and recognition |

**Sources:** [examples/CMakeLists.txt:44-78](), [examples/CMakeLists.txt:80-85]()

## Common Usage Patterns

All example applications follow a consistent pattern for neural network inference using ncnn. The typical workflow involves model loading, input preprocessing, inference execution, and output post-processing.

Title: Inference Data Flow
```mermaid
graph LR
    subgraph "Initialization Phase"
        LoadParam["net.load_param()<br/>Load .param file"]
        LoadModel["net.load_model()<br/>Load .bin file"]
        SetOptions["Configure ncnn::Option<br/>Vulkan, threading, etc."]
        
        SetOptions --> LoadParam
        LoadParam --> LoadModel
    end
    
    subgraph "Input Preparation"
        RawInput["Raw Input<br/>Image/Audio/Text"]
        Preprocess["Preprocessing<br/>Resize, Normalize<br/>Color Conversion"]
        CreateMat["ncnn::Mat::from_pixels_resize"]
        SubtractNorm["substract_mean_normalize"]
        
        RawInput --> Preprocess
        Preprocess --> CreateMat
        CreateMat --> SubtractNorm
    end
    
    subgraph "Inference Execution"
        CreateExtractor["net.create_extractor()"]
        InputBlob["ex.input(blob_name, mat)"]
        Extract["ex.extract(blob_name, out)"]
        
        SubtractNorm --> CreateExtractor
        CreateExtractor --> InputBlob
        InputBlob --> Extract
    end
    
    subgraph "Output Processing"
        ParseOutput["Parse Output Blob<br/>Apply activation<br/>Decode predictions"]
        PostProcess["Post-processing<br/>NMS, Softmax<br/>Threshold filtering"]
        Results["Application Results"]
        
        Extract --> ParseOutput
        ParseOutput --> PostProcess
        PostProcess --> Results
    end
```

**Sources:** [examples/yolov2.cpp:25-58](), [examples/yolact.cpp:115-151](), [examples/yolov5.cpp:323-360]()

### Model Loading and Configuration

Applications initialize the `ncnn::Net` object and configure runtime options through the `ncnn::Option` member `opt`. Common configurations include enabling Vulkan GPU acceleration via `use_vulkan_compute`.

```cpp
ncnn::Net net;
net.opt.use_vulkan_compute = true;
if (net.load_param("model.param")) exit(-1);
if (net.load_model("model.bin")) exit(-1);
```

**Sources:** [examples/yolov2.cpp:25-36](), [examples/yolact.cpp:115-125]()

### C API Usage (squeezenet_c_api)

ncnn provides a C-compatible API for integration with languages like C, Go, or Rust. The `squeezenet_c_api.cpp` example demonstrates the usage of the C wrapper functions.

*   **Network Lifecycle**: Handled via `ncnn_net_create()` and `ncnn_net_destroy()`.
*   **Inference**: Uses `ncnn_extractor_create()`, `ncnn_extractor_input()`, and `ncnn_extractor_extract()`.
*   **Data Handling**: Tensors are managed through `ncnn_mat_t` wrappers.

**Sources:** [examples/CMakeLists.txt:46]()

## Object Detection Implementations

The repository contains diverse object detection examples, showcasing different post-processing strategies for bounding box generation and non-maximum suppression (NMS).

### YOLO Family (v2, v5, v8, 11)

YOLO detectors in ncnn typically use specific output parsing logic or manual proposal generation.

Title: YOLO Proposal Generation Logic
```mermaid
graph TD
    subgraph "Code Entities"
        Sigmoid["static inline float sigmoid(float x)"]
        GenerateProposals["generate_proposals(...)"]
        NMS["nms_sorted_bboxes(...)"]
        Object["struct Object"]
    end

    subgraph "Data Flow"
        FeatBlob["ncnn::Mat feat_blob"]
        FeatBlob --> Sigmoid
        Sigmoid --> GenerateProposals
        GenerateProposals -->|Vector of Objects| NMS
        NMS --> FinalDetections["std::vector<int> picked"]
    end
```

1.  **YOLOv2**: Utilizes a `detection_out` layer within the network, allowing the application to simply `extract` the final results as a list of bounding boxes from the output `ncnn::Mat`.
2.  **YOLOv5/YOLO11**: These examples demonstrate the registration of custom layers (like `YoloV5Focus`) using `DEFINE_LAYER_CREATOR`. They implement manual logic in `generate_proposals` to decode multi-scale feature maps using sigmoid activations and anchor grids.

**Sources:** [examples/yolov2.cpp:52-71](), [examples/yolov5.cpp:25-71](), [examples/yolov5.cpp:174-230]()

## Segmentation and Speech

### YOLACT Instance Segmentation

YOLACT demonstrates complex post-processing where detection results are combined with mask prototypes.
1.  **PriorBox Generation**: The application manually calculates anchor boxes for different scales and aspect ratios in `detect_yolact` to match the model's expected input.
2.  **Mask Assembly**: Prototype masks are extracted from the `maskmaps` blob and combined with predicted mask coefficients using linear combinations.

**Sources:** [examples/yolact.cpp:147-205](), [examples/yolact.cpp:333-380]()

### Speech Recognition (Whisper)

The `whisper.cpp` example demonstrates the integration of the OpenAI Whisper model for speech-to-text tasks. It involves complex sequence-to-sequence inference logic using ncnn's `Net` and `Extractor`.

**Sources:** [examples/CMakeLists.txt:78]()

## Post-Training Quantization Tools

The `tools/quantize` directory provides utilities for converting float32 models to INT8 models for high-performance inference on mobile CPUs.

Title: INT8 Quantization Toolchain
```mermaid
graph TD
    subgraph "User Workflow"
        Optimize["1. ncnnoptimize<br/>(Fusion & FP16)"]
        Table["2. ncnn2table<br/>(Calibration)"]
        Int8["3. ncnn2int8<br/>(Quantization)"]
    end

    subgraph "Code Components"
        QuantNet["class QuantNet : public ncnn::Net"]
        QuantBlobStat["class QuantBlobStat"]
        SaveTable["QuantNet::save_table"]
    end

    Optimize --> Table
    Table --> Int8
    Table -.-> QuantNet
    QuantNet --> QuantBlobStat
    QuantBlobStat --> SaveTable
```

*   **ncnn2table**: Generates a calibration table by running inference on a calibration dataset (images or `.npy` files). It uses `QuantNet` to collect statistics like `absmax` and histograms to determine optimal scaling factors via KL-divergence or ACIQ algorithms.
*   **ncnn2int8**: Consumes the calibration table produced by `ncnn2table` to produce the final quantized model.

**Sources:** [tools/quantize/ncnn2table.cpp:64-99](), [tools/quantize/ncnn2table.cpp:141-184](), [docs/how-to-use-and-FAQ/quantized-int8-inference.md:1-48]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/compare-binary-size-pr-comment.yml](.github/workflows/compare-binary-size-pr-comment.yml)
- [.github/workflows/compare-binary-size.yml](.github/workflows/compare-binary-size.yml)
- [.github/workflows/esp32.yml](.github/workflows/esp32.yml)
- [.github/workflows/harmonyos.yml](.github/workflows/harmonyos.yml)
- [.github/workflows/ios.yml](.github/workflows/ios.yml)
- [.github/workflows/linux-aarch64.yml](.github/workflows/linux-aarch64.yml)
- [.github/workflows/linux-arm.yml](.github/workflows/linux-arm.yml)
- [.github/workflows/linux-mips.yml](.github/workflows/linux-mips.yml)
- [.github/workflows/linux-mips64.yml](.github/workflows/linux-mips64.yml)
- [.github/workflows/linux-ppc64.yml](.github/workflows/linux-ppc64.yml)
- [.github/workflows/linux-x64-cpu-clang.yml](.github/workflows/linux-x64-cpu-clang.yml)
- [.github/workflows/linux-x64-cpu-gcc.yml](.github/workflows/linux-x64-cpu-gcc.yml)
- [.github/workflows/linux-x64-gpu-clang.yml](.github/workflows/linux-x64-gpu-clang.yml)
- [.github/workflows/linux-x64-gpu-gcc.yml](.github/workflows/linux-x64-gpu-gcc.yml)
- [.github/workflows/linux-x86-cpu-clang.yml](.github/workflows/linux-x86-cpu-clang.yml)
- [.github/workflows/linux-x86-cpu-gcc.yml](.github/workflows/linux-x86-cpu-gcc.yml)
- [.github/workflows/mac-catalyst.yml](.github/workflows/mac-catalyst.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/pnnx.yml](.github/workflows/pnnx.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-coverage.yml](.github/workflows/test-coverage.yml)
- [.github/workflows/tvos.yml](.github/workflows/tvos.yml)
- [.github/workflows/visionos.yml](.github/workflows/visionos.yml)
- [.github/workflows/watchos.yml](.github/workflows/watchos.yml)
- [.github/workflows/web-assembly.yml](.github/workflows/web-assembly.yml)
- [.github/workflows/windows-arm.yml](.github/workflows/windows-arm.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [toolchains/esp32.toolchain.cmake](toolchains/esp32.toolchain.cmake)
- [tools/pnnx/tests/onnx/test_transformers_funnel_attention.py](tools/pnnx/tests/onnx/test_transformers_funnel_attention.py)

</details>



This document provides an overview of ncnn's development practices and testing infrastructure. It covers the testing framework, continuous integration pipelines, and development workflows for contributors. For detailed information about specific topics, see:
- Testing framework and test types: [Testing Framework](#9.1)
- CI/CD workflows and automation: [CI/CD Pipeline](#9.2)
- Release automation and packaging: [Release Process](#9.3)

## Purpose and Scope

ncnn maintains a comprehensive testing infrastructure to ensure correctness across diverse platforms, architectures, and hardware configurations. The development workflow emphasizes:

- **Multi-platform validation**: Native testing on Linux, Windows, macOS, Android, iOS, HarmonyOS, and WebAssembly [.github/workflows/harmonyos.yml:1-5](), [.github/workflows/web-assembly.yml:1-5]().
- **Cross-architecture coverage**: Testing ARM (v7, v8.x variants), x86 (SSE2 through AVX-512VNNI), RISC-V, LoongArch, POWER, and MIPS architectures [.github/workflows/test-coverage.yml:74-79](), [.github/workflows/linux-mips.yml:1-5]().
- **Hardware acceleration testing**: Both real GPU hardware (NVIDIA T4) and software Vulkan renderers (SwiftShader, llvmpipe) [.github/workflows/test-coverage.yml:30-31](), [.github/workflows/linux-x64-gpu-gcc.yml:47-52]().
- **Code quality enforcement**: Coverage tracking with `lcov`, sanitizer checks (ASAN), binary size monitoring, and cross-compiler validation [.github/workflows/test-coverage.yml:49-56](), [.github/workflows/linux-x64-cpu-gcc.yml:87-95](), [.github/workflows/compare-binary-size.yml:1-5]().

## Testing Infrastructure Overview

ncnn's test suite consists of multiple test types organized under `tests/`. These tests utilize a utility library `ncnntestutil` which provides common testing functions.

| Test Category | Purpose | Examples |
|---------------|---------|----------|
| **Layer tests** | Validate individual layer implementations against reference | `test_convolution.cpp`, `test_batchnorm.cpp` |
| **Architecture tests** | Test specialized SIMD paths | `test_convolution_arm`, `test_convolution_x86` |
| **Integration tests** | End-to-end model inference validation | `test_squeezenet` |
| **Quantization tests** | Validate low-precision arithmetic | `test_quantize`, `test_requantize` |

All tests follow a common pattern:
1. Build the test with CMake option `-DNCNN_BUILD_TESTS=ON` [.github/workflows/test-coverage.yml:43]().
2. Execute via CTest: `ctest --output-on-failure -j <parallel_count>` [.github/workflows/test-coverage.yml:48]().
3. Tests compare optimized implementations (CPU SIMD or Vulkan GPU) against a "naive" reference implementation.

**Sources:** [.github/workflows/test-coverage.yml:43-48](), [.github/workflows/linux-x64-cpu-gcc.yml:49-52]()

### Test Execution Flow

**Test Execution and Validation Pipeline**

```mermaid
graph TB
    CTest["ctest command<br/>from build/ directory"]
    Discover["Test Discovery<br/>ncnn_add_test / ncnn_add_layer_test"]
    Loader{"Executable Loader<br/>Needed?"}
    
    CTest --> Discover
    Discover --> Loader
    
    Loader -->|"Native execution"| NativeRun["./tests/test_convolution"]
    Loader -->|"Cross-architecture"| EmulRun["$TESTS_EXECUTABLE_LOADER<br/>qemu-aarch64-static / sde64"]
    
    subgraph "Test Binary Execution"
        NativeRun --> CPUDetect["Runtime CPU Dispatch<br/>AVX2 / NEON / RVV"]
        EmulRun --> CPUDetect
        
        CPUDetect --> LayerSelect["ncnn::create_layer()"]
        LayerSelect --> TestImpl["testutil.cpp<br/>RandomMat() / CompareMat()"]
        
        TestImpl --> Reference["Naive Implementation<br/>Reference C++ code"]
        TestImpl --> Optimized["Optimized Path<br/>SIMD or Vulkan layers"]
        
        Reference --> Compare["CompareMat(a, b, epsilon)"]
        Optimized --> Compare
        
        Compare -->|"Pass"| Success["return 0"]
        Compare -->|"Fail"| Failure["fprintf stderr<br/>return 1"]
    end
    
    Success --> Report["CTest aggregates results"]
    Failure --> Report
```

**Sources:** [.github/workflows/test-coverage.yml:48-56](), [.github/workflows/test-coverage.yml:181-185](), [.github/workflows/web-assembly.yml:54-76]()

## CI/CD Architecture

ncnn uses GitHub Actions for continuous integration with self-hosted and GitHub-hosted runners. The CI system validates every pull request and push to master across platforms.

### Workflow Organization

**CI/CD Workflow Structure and Job Dependencies**

```mermaid
graph TB
    subgraph "test-coverage.yml"
        CovGPU["linux-gcc-gpu-t4<br/>runs-on: [self-hosted, linux, t4]"]
        CovX64["linux-gcc-x64<br/>runs-on: [self-hosted, linux, ubuntu25]"]
        CovSDE["linux-gcc-x64-sde<br/>matrix: hsw/adl/arl/spr"]
        CovSimp["linux-gcc-x64-simplestl-simplemath"]
    end
    
    subgraph "Platform-Specific Workflows"
        LinuxGPU["linux-x64-gpu-gcc.yml / linux-x64-gpu-clang.yml"]
        Windows["windows.yml<br/>matrix: vs2015 to vs2022"]
        PNNX["pnnx.yml<br/>PyTorch/ONNX conversion tests"]
        Size["compare-binary-size.yml<br/>libncnn.so footprint tracking"]
    end
    
    subgraph "Quality Reporting"
        CodeCov["codecov/codecov-action@v6<br/>token: CODECOV_TOKEN"]
        TestResults["ctest --output-on-failure"]
    end
    
    CovGPU --> CodeCov
    CovX64 --> CodeCov
    CovSDE --> CodeCov
    CovSimp --> CodeCov
    
    LinuxGPU --> TestResults
    Windows --> TestResults
    PNNX --> TestResults
    Size --> TestResults
```

**Sources:** [.github/workflows/test-coverage.yml:30-185](), [.github/workflows/linux-x64-gpu-gcc.yml:40-128](), [.github/workflows/windows.yml:40-173](), [.github/workflows/pnnx.yml:32-67](), [.github/workflows/compare-binary-size.yml:44-92]()

### Key Workflow Jobs

The `test-coverage.yml` workflow provides the most comprehensive validation:

| Job | Runner | Key Features |
|-----|--------|--------------|
| `linux-gcc-gpu-t4` | `[self-hosted, linux, t4]` | Real NVIDIA T4 GPU validation with `-DNCNN_VULKAN=ON` [.github/workflows/test-coverage.yml:43]() |
| `linux-gcc-x64` | `[self-hosted, linux, ubuntu25]` | Matrix testing for `SSE2`, `AVX`, `AVX2`, `AVX512` [.github/workflows/test-coverage.yml:74-79]() |
| `linux-gcc-x64-sde` | `[self-hosted, linux, ubuntu25]` | Emulates future CPUs using Intel SDE (`SDE_PATH`) [.github/workflows/test-coverage.yml:185]() |
| `linux-gcc-x64-simplestl-simplemath` | `[self-hosted, linux, ubuntu25]` | Validates `-DNCNN_SIMPLESTL=ON` and `-DNCNN_SIMPLEMATH=ON` [.github/workflows/test-coverage.yml:158-159]() |

**Sources:** [.github/workflows/test-coverage.yml:30-194]()

## Code Coverage Collection

ncnn collects code coverage using `lcov` and uploads results to Codecov. The coverage build uses specific compiler flags enabled by `-DNCNN_COVERAGE=ON`.

```mermaid
graph TB
    Build["cmake -DNCNN_COVERAGE=ON<br/>-DCMAKE_BUILD_TYPE=debug"]
    Compile["cmake --build ."]
    Test["ctest --output-on-failure"]
    
    Build --> Compile
    Compile --> Test
    
    Test --> Collect["lcov -d ./src -c -o lcov.info"]
    
    Collect --> Filter["lcov -r lcov.info '/usr/*'<br/>-r '*/build/*'"]
    Filter --> Upload["codecov/codecov-action@v6"]
```

**Sources:** [.github/workflows/test-coverage.yml:49-65](), [.github/workflows/test-coverage.yml:103-109](), [.github/workflows/test-coverage.yml:133-147]()

## Cross-Architecture and GPU Testing

### Intel SDE and QEMU
ncnn validates newer instruction sets (like AVX-512 VNNI) using Intel SDE [.github/workflows/test-coverage.yml:181-194](). For other architectures, toolchains like `arm-linux-gnueabihf` or `aarch64-linux-gnu` are used for cross-compilation validation and binary size tracking [.github/workflows/compare-binary-size.yml:42-49]().

### Vulkan and SwiftShader
GPU testing is performed on real hardware (T4) and via **SwiftShader**, a software Vulkan implementation. CI workflows build SwiftShader from source, then set `VK_ICD_FILENAMES` to point to the SwiftShader ICD for `ctest` execution [.github/workflows/linux-x64-gpu-gcc.yml:47-80]().

**Sources:** [.github/workflows/linux-x64-gpu-gcc.yml:47-80](), [.github/workflows/test-coverage.yml:181-194](), [.github/workflows/compare-binary-size.yml:42-49]()

## Release Process

The release process is automated via GitHub Actions and triggered by tags [.github/workflows/release.yml:3-5]().

1. **Python Wheels**: Built using `cibuildwheel` for 32+ variants across Linux (manylinux/musllinux), Windows (x86/AMD64/ARM64), and macOS (Intel/Apple Silicon) [.github/workflows/release-python.yml:50-67]().
2. **Native Libraries**: Packaged for platforms including Ubuntu, macOS, iOS, Android, watchOS, and Windows [.github/workflows/release.yml:56-189](). Fat libraries are created for Apple platforms using `lipo` [.github/workflows/release.yml:156-159]().
3. **PNNX**: Binaries are built with LibTorch, TorchVision, and ONNXRuntime dependencies [.github/workflows/pnnx.yml:68-376]().

**Sources:** [.github/workflows/release.yml:1-189](), [.github/workflows/release-python.yml:1-155](), [.github/workflows/pnnx.yml:1-376]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/esp32.yml](.github/workflows/esp32.yml)
- [.github/workflows/linux-aarch64.yml](.github/workflows/linux-aarch64.yml)
- [.github/workflows/linux-arm.yml](.github/workflows/linux-arm.yml)
- [.github/workflows/linux-mips.yml](.github/workflows/linux-mips.yml)
- [.github/workflows/linux-mips64.yml](.github/workflows/linux-mips64.yml)
- [.github/workflows/linux-ppc64.yml](.github/workflows/linux-ppc64.yml)
- [.github/workflows/linux-x64-cpu-clang.yml](.github/workflows/linux-x64-cpu-clang.yml)
- [.github/workflows/linux-x64-cpu-gcc.yml](.github/workflows/linux-x64-cpu-gcc.yml)
- [.github/workflows/linux-x64-gpu-clang.yml](.github/workflows/linux-x64-gpu-clang.yml)
- [.github/workflows/linux-x64-gpu-gcc.yml](.github/workflows/linux-x64-gpu-gcc.yml)
- [.github/workflows/linux-x86-cpu-clang.yml](.github/workflows/linux-x86-cpu-clang.yml)
- [.github/workflows/linux-x86-cpu-gcc.yml](.github/workflows/linux-x86-cpu-gcc.yml)
- [.github/workflows/test-coverage.yml](.github/workflows/test-coverage.yml)
- [.github/workflows/web-assembly.yml](.github/workflows/web-assembly.yml)
- [src/layer/arm/convolutiondepthwise_3x3_pack8_fp16s.h](src/layer/arm/convolutiondepthwise_3x3_pack8_fp16s.h)
- [src/layer/vulkan/shader/padding.comp](src/layer/vulkan/shader/padding.comp)
- [src/layer/vulkan/shader/padding_pack1to4.comp](src/layer/vulkan/shader/padding_pack1to4.comp)
- [src/layer/vulkan/shader/padding_pack4.comp](src/layer/vulkan/shader/padding_pack4.comp)
- [src/layer/vulkan/shader/padding_pack4to1.comp](src/layer/vulkan/shader/padding_pack4to1.comp)
- [src/layer/x86/deconvolution_x86.cpp](src/layer/x86/deconvolution_x86.cpp)
- [src/layer/x86/sdpa_x86.cpp](src/layer/x86/sdpa_x86.cpp)
- [src/layer/x86/sdpa_x86.h](src/layer/x86/sdpa_x86.h)
- [tests/test_convolution.cpp](tests/test_convolution.cpp)
- [tests/test_convolutiondepthwise.cpp](tests/test_convolutiondepthwise.cpp)
- [tests/test_deconvolution.cpp](tests/test_deconvolution.cpp)
- [tests/test_deconvolutiondepthwise.cpp](tests/test_deconvolutiondepthwise.cpp)
- [tests/test_flatten.cpp](tests/test_flatten.cpp)
- [tests/test_gemm_2.h](tests/test_gemm_2.h)
- [tests/test_gemm_2e.cpp](tests/test_gemm_2e.cpp)
- [tests/test_gemm_3.cpp](tests/test_gemm_3.cpp)
- [tests/test_gemm_4.cpp](tests/test_gemm_4.cpp)
- [tests/test_gemm_5.cpp](tests/test_gemm_5.cpp)
- [tests/test_gemm_nt.cpp](tests/test_gemm_nt.cpp)
- [tests/test_gemm_oom.cpp](tests/test_gemm_oom.cpp)
- [tests/test_innerproduct.cpp](tests/test_innerproduct.cpp)
- [tests/test_padding.cpp](tests/test_padding.cpp)
- [tests/test_requantize.cpp](tests/test_requantize.cpp)
- [tests/testutil.cpp](tests/testutil.cpp)
- [tests/testutil.h](tests/testutil.h)
- [toolchains/esp32.toolchain.cmake](toolchains/esp32.toolchain.cmake)

</details>



This document describes ncnn's comprehensive testing infrastructure, which validates functionality across 20+ platforms, multiple SIMD instruction sets, and various GPU backends. The testing system uses CMake/CTest for test organization, QEMU for cross-compilation validation, Intel SDE for CPU emulation, and software GPU implementations (SwiftShader) for Vulkan testing. Coverage data is collected via `lcov` and reported to Codecov.

For information about the CI/CD pipeline that orchestrates these tests, see [CI/CD Pipeline](#9.2). For details on the release process, see [Release Process](#9.3).

---

## Test Organization and Implementation

The ncnn test suite is located in the `tests/` directory and is built when `NCNN_BUILD_TESTS=ON` is specified [[.github/workflows/test-coverage.yml:43]](). The framework relies on a set of utility functions in `testutil.h` and `testutil.cpp` to provide standardized data generation and layer validation.

### Core Testing Utilities

The testing framework provides a robust set of tools for generating random input data and comparing results between different execution paths (e.g., Naive CPU vs. Optimized CPU vs. GPU).

| Function / Class | File | Purpose |
|------------------|------|---------|
| `SRAND(int seed)` | [[tests/testutil.h:21]]() | Seeds the PRNG for reproducible test runs. |
| `RandomMat(...)` | [[tests/testutil.h:37-43]]() | Creates `ncnn::Mat` objects with random float values [[tests/testutil.cpp:83-109]](). |
| `RandomIntMat(...)` | [[tests/testutil.h:45-51]]() | Creates `ncnn::Mat` objects with random integer values [[tests/testutil.cpp:111-137]](). |
| `CompareMat(...)` | [[tests/testutil.h:67-69]]() | Compares two `ncnn::Mat` objects, handling different `elempack` and `elemsize` [[tests/testutil.cpp:250-296]](). |
| `test_layer(...)` | [[tests/testutil.h:79-89]]() | Primary entry point for testing a layer across enabled backends. |
| `scales_mat(...)` | [[tests/testutil.h:61]]() | Calculates quantization scales for INT8 testing [[tests/testutil.cpp:167-189]](). |

### Test Data Flow and Validation

The `test_layer` function implements a multi-path validation strategy. It executes the layer using a "naive" implementation (often the baseline C++ version) and compares the output against optimized CPU and GPU implementations.

**Test Execution Logic Diagram**

```mermaid
graph TD
    subgraph "Data_Preparation"
        Input["ncnn::Mat<br/>RandomMat()"]
        Weights["std::vector<ncnn::Mat><br/>RandomMat()"]
        ParamDict["ncnn::ParamDict<br/>Layer Configuration"]
    end

    subgraph "Execution_Paths"
        Naive["test_layer_naive<br/>Reference Baseline"]
        CPU["test_layer_cpu<br/>Optimized SIMD Path"]
        GPU["test_layer_gpu<br/>Vulkan Compute Path"]
    end

    subgraph "Verification"
        Comp1["CompareMat<br/>Naive vs CPU"]
        Comp2["CompareMat<br/>Naive vs GPU"]
        Result["Return ret"]
    end

    Input --> Naive & CPU & GPU
    Weights --> Naive & CPU & GPU
    ParamDict --> Naive & CPU & GPU

    Naive --> Comp1 & Comp2
    CPU --> Comp1
    GPU --> Comp2

    Comp1 & Comp2 --> Result
```

**Sources:** [[tests/testutil.h:1-110]](), [[tests/test_convolution.cpp:1-170]](), [[tests/testutil.cpp:1-296]]()

---

## Architecture-Specific Testing

### Intel SDE CPU Emulation

Intel Software Development Emulator (SDE) enables testing of x86 instruction sets that are newer than the host CPU supports. This validates AVX-VNNI, AVX-512 variants (VNNI, BF16, FP16), and future instruction set extensions.

**SDE CPU Model Mapping**

| CPU Model Code | Microarchitecture | Key Features Tested |
|----------------|-------------------|----------------------|
| `hsw` | Haswell | AVX2, FMA, F16C [[.github/workflows/test-coverage.yml:190]]() |
| `adl` | Alder Lake | AVX-VNNI [[.github/workflows/test-coverage.yml:191]]() |
| `spr` | Sapphire Rapids | AVX-512 VNNI/BF16/FP16 [[.github/workflows/test-coverage.yml:193]]() |

**Sources:** [[.github/workflows/test-coverage.yml:181-231]](), [[.github/workflows/linux-x64-cpu-gcc.yml:132-149]]()

### Cross-Compilation Testing

The framework supports extensive cross-compilation testing using QEMU for architectures like ARM, RISC-V, MIPS, LoongArch, and PowerPC. For instance, WebAssembly tests are executed using `node` as the `TESTS_EXECUTABLE_LOADER` [[.github/workflows/web-assembly.yml:54]]().

**Cross-Architecture Entity Mapping**

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        TOOLCHAIN["CMAKE_TOOLCHAIN_FILE"]
        LOADER["TESTS_EXECUTABLE_LOADER"]
        FLAGS["NCNN_SSE2 / NCNN_AVX2"]
    end

    subgraph "Natural_Language_Space"
        WASM["WebAssembly Environment"]
        X86_SIMD["x86 SIMD Features"]
        GCC_TC["GCC Toolchain"]
    end

    TOOLCHAIN --- WASM
    LOADER --- WASM
    FLAGS --- X86_SIMD
    TOOLCHAIN --- GCC_TC
```

**Sources:** [[.github/workflows/web-assembly.yml:49-76]](), [[.github/workflows/linux-x64-cpu-gcc.yml:108-120]](), [[.github/workflows/test-coverage.yml:157-159]]()

---

## GPU Testing with SwiftShader

ncnn's Vulkan implementation is validated using SwiftShader, a CPU-based implementation of the Vulkan API. This allows GPU-specific code paths (GLSL shaders, pipeline creation) to be tested in environments without physical GPUs.

**SwiftShader Integration Details:**
- **ICD Configuration:** The `VK_ICD_FILENAMES` environment variable points the Vulkan loader to the SwiftShader JSON descriptor [[.github/workflows/linux-x64-gpu-gcc.yml:79-80]]().
- **Threading Control:** A `SwiftShader.ini` file is generated to limit SwiftShader to a single thread during coverage collection to ensure data consistency [[.github/workflows/linux-x64-gpu-gcc.yml:78]]().
- **Shader Compilation:** Relies on the `glslang` submodule to compile shaders into SPIR-V at runtime or build-time [[.github/workflows/linux-x64-gpu-gcc.yml:100]]().

**Sources:** [[.github/workflows/linux-x64-gpu-gcc.yml:47-86]](), [[.github/workflows/linux-x64-gpu-clang.yml:47-83]]()

---

## Coverage Collection with lcov

ncnn uses `lcov` to aggregate coverage data across multiple test runs and architectures. Coverage is enabled via the `-DNCNN_COVERAGE=ON` CMake flag [[.github/workflows/test-coverage.yml:43]]().

### Coverage Pipeline

1.  **Instrumentation:** Code is compiled with debug info and coverage enabled [[.github/workflows/test-coverage.yml:43]]().
2.  **Execution:** CTest runs the suite, generating coverage data [[.github/workflows/test-coverage.yml:48]]().
3.  **Collection:** `lcov` captures raw data from `./src` [[.github/workflows/test-coverage.yml:52]]().
4.  **Filtering:** System headers (`/usr/*`), build directories, and third-party code are removed [[.github/workflows/test-coverage.yml:53-55]]().
5.  **Reporting:** The final `lcov.info` is uploaded to Codecov [[.github/workflows/test-coverage.yml:58-65]]().

**Handling Inconsistencies:**
When merging coverage from different SIMD builds (e.g., an AVX2 build and an AVX-512 build), the `--ignore-errors inconsistent` flag is used to manage source file line mismatches caused by conditional compilation [[.github/workflows/test-coverage.yml:106-109]]().

**Sources:** [[.github/workflows/test-coverage.yml:1-147]]()

---

## Example: Layer-Specific Test Implementation

Layers like `Convolution`, `Deconvolution`, and `InnerProduct` are tested across a matrix of parameters.

### Convolution Test Matrix
The `test_convolution` function in `tests/test_convolution.cpp` validates:
- **Layouts:** Standard vs. Packed layouts [[tests/test_convolution.cpp:43-58]]().
- **Precision:** FP32 vs. FP16 storage/arithmetic [[tests/test_convolution.cpp:60-78]]().
- **Architecture Optimization:** ARM A53/A55 specific kernels [[tests/test_convolution.cpp:80-93]]().
- **Activation Fusion:** Randomly selects activation types (ReLU, LeakyReLU, etc.) to test fusion logic [[tests/test_convolution.cpp:19-24]]().

### InnerProduct and GEMM Testing
The `InnerProduct` layer is tested for standard inference and GEMM-like behavior:
- **Parameter Variation:** Tests different `outch`, `bias`, and activation parameters [[tests/test_innerproduct.cpp:6-32]]().
- **INT8 Quantization:** Validates symmetric quantization using `scales_mat` to generate `weight_scales` and `input_scales` [[tests/test_innerproduct.cpp:94-110]]().
- **GEMM Paths:** Specialized tests for `test_innerproduct_gemm` to cover matrix-matrix multiplication scenarios [[tests/test_innerproduct.cpp:139-165]]().

### Padding and Deconvolution
- **Padding:** Validates various padding types (Constant, Reflect, Edge) and per-channel padding data [[tests/test_padding.cpp:6-30]]().
- **Deconvolution:** Tests standard deconvolution and depthwise variants across multiple kernel sizes, strides, and dilations [[tests/test_deconvolution.cpp:6-88]]() [[tests/test_convolutiondepthwise.cpp:6-38]]().

**Sources:** [[tests/test_convolution.cpp:1-170]](), [[tests/test_innerproduct.cpp:1-185]](), [[tests/test_deconvolution.cpp:1-165]](), [[tests/test_padding.cpp:6-126]](), [[tests/testutil.cpp:167-189]]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/compare-binary-size-pr-comment.yml](.github/workflows/compare-binary-size-pr-comment.yml)
- [.github/workflows/compare-binary-size.yml](.github/workflows/compare-binary-size.yml)
- [.github/workflows/esp32.yml](.github/workflows/esp32.yml)
- [.github/workflows/harmonyos.yml](.github/workflows/harmonyos.yml)
- [.github/workflows/ios.yml](.github/workflows/ios.yml)
- [.github/workflows/linux-aarch64.yml](.github/workflows/linux-aarch64.yml)
- [.github/workflows/linux-arm.yml](.github/workflows/linux-arm.yml)
- [.github/workflows/linux-mips.yml](.github/workflows/linux-mips.yml)
- [.github/workflows/linux-mips64.yml](.github/workflows/linux-mips64.yml)
- [.github/workflows/linux-ppc64.yml](.github/workflows/linux-ppc64.yml)
- [.github/workflows/linux-riscv32.yml](.github/workflows/linux-riscv32.yml)
- [.github/workflows/linux-riscv64.yml](.github/workflows/linux-riscv64.yml)
- [.github/workflows/linux-x64-cpu-clang.yml](.github/workflows/linux-x64-cpu-clang.yml)
- [.github/workflows/linux-x64-cpu-gcc.yml](.github/workflows/linux-x64-cpu-gcc.yml)
- [.github/workflows/linux-x64-gpu-clang.yml](.github/workflows/linux-x64-gpu-clang.yml)
- [.github/workflows/linux-x64-gpu-gcc.yml](.github/workflows/linux-x64-gpu-gcc.yml)
- [.github/workflows/linux-x86-cpu-clang.yml](.github/workflows/linux-x86-cpu-clang.yml)
- [.github/workflows/linux-x86-cpu-gcc.yml](.github/workflows/linux-x86-cpu-gcc.yml)
- [.github/workflows/mac-catalyst.yml](.github/workflows/mac-catalyst.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/pnnx.yml](.github/workflows/pnnx.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-coverage.yml](.github/workflows/test-coverage.yml)
- [.github/workflows/tvos.yml](.github/workflows/tvos.yml)
- [.github/workflows/visionos.yml](.github/workflows/visionos.yml)
- [.github/workflows/watchos.yml](.github/workflows/watchos.yml)
- [.github/workflows/web-assembly.yml](.github/workflows/web-assembly.yml)
- [.github/workflows/windows-arm.yml](.github/workflows/windows-arm.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [src/layer/riscv/gemm_bf16s_fp16s.h](src/layer/riscv/gemm_bf16s_fp16s.h)
- [src/layer/riscv/gemm_fp16s.h](src/layer/riscv/gemm_fp16s.h)
- [src/layer/riscv/gemm_riscv.cpp](src/layer/riscv/gemm_riscv.cpp)
- [src/layer/riscv/gemm_riscv.h](src/layer/riscv/gemm_riscv.h)
- [src/layer/riscv/gemm_riscv_zfh.cpp](src/layer/riscv/gemm_riscv_zfh.cpp)
- [src/layer/riscv/quantize_riscv.cpp](src/layer/riscv/quantize_riscv.cpp)
- [src/layer/riscv/quantize_riscv.h](src/layer/riscv/quantize_riscv.h)
- [src/layer/riscv/quantize_riscv_zfh.cpp](src/layer/riscv/quantize_riscv_zfh.cpp)
- [src/layer/riscv/riscv_usability.h](src/layer/riscv/riscv_usability.h)
- [tests/test_quantize.cpp](tests/test_quantize.cpp)
- [toolchains/esp32.toolchain.cmake](toolchains/esp32.toolchain.cmake)
- [toolchains/k1.llvm.toolchain.cmake](toolchains/k1.llvm.toolchain.cmake)
- [toolchains/k1.toolchain.cmake](toolchains/k1.toolchain.cmake)
- [tools/pnnx/tests/onnx/test_transformers_funnel_attention.py](tools/pnnx/tests/onnx/test_transformers_funnel_attention.py)

</details>



This document describes the continuous integration and continuous deployment infrastructure for ncnn. The CI/CD system tests across an extensive platform matrix covering Linux, Windows, Android, HarmonyOS, ESP32, and all Apple platforms with various CPU instruction set levels and GPU backends, collects code coverage metrics, and handles automated releases of Python wheels and native library packages.

For information about the testing framework itself, see [9.1](). For the release process and artifact distribution, see [9.3]().

---

## Overview

The ncnn CI/CD pipeline is implemented entirely through GitHub Actions workflows located in `.github/workflows/`. The system serves three primary purposes:

1.  **Continuous Testing**: Validates code changes on every push and pull request across 20+ platform configurations including mobile and embedded targets.
2.  **Coverage Analysis**: Collects code coverage data and reports to Codecov for quality monitoring.
3.  **Automated Releases**: Builds and distributes Python wheels (32+ variants) and native libraries when version tags are pushed.

All workflows use self-hosted runners for intensive builds (Linux with specialized hardware like T4 GPUs, RISC-V toolchains) and GitHub-hosted runners for standard platforms.

**Sources:** [.github/workflows/test-coverage.yml:1-14](), [.github/workflows/linux-x64-gpu-gcc.yml:1-32](), [.github/workflows/release-python.yml:1-7]()

---

## Workflow Triggers and Concurrency Control

### Trigger Events and Concurrency
Each test workflow defines a concurrency group using the pattern `group: workflow-name-${{ github.ref }}` with `cancel-in-progress: true`. This ensures that when new commits are pushed, outdated test runs are automatically canceled to conserve resources.

**Trigger Configuration Diagram**
```mermaid
graph TB
    subgraph "Trigger_Events"
        Push["Push to master<br/>branches: [master]"]
        PR["Pull Request<br/>branches: [master]"]
        Tag["Tag Push<br/>tags: ['*']"]
        Manual["workflow_dispatch<br/>(Manual Trigger)"]
    end
    
    subgraph "Trigger_Filters"
        PathFilter["Path Filters<br/>CMakeLists.txt<br/>src/**<br/>tests/**<br/>glslang"]
    end
    
    subgraph "Concurrency_Groups"
        TestGroup["Test Workflows<br/>group: workflow-name-${{github.ref}}<br/>cancel-in-progress: true"]
        ReleaseGroup["Release Workflows<br/>No cancellation"]
    end
    
    subgraph "Workflow_Execution"
        CITests["CI Test Workflows<br/>linux-x64-gpu-gcc<br/>windows<br/>macos<br/>linux-riscv64<br/>pnnx<br/>etc."]
        Coverage["Coverage Workflow<br/>test-coverage"]
        PyRelease["Python Release<br/>release-python"]
        NativeRelease["Native Release<br/>release"]
    end
    
    Push --> PathFilter
    PR --> PathFilter
    PathFilter --> TestGroup
    TestGroup --> CITests
    TestGroup --> Coverage
    
    Tag --> ReleaseGroup
    Manual --> ReleaseGroup
    ReleaseGroup --> PyRelease
    ReleaseGroup --> NativeRelease
```

**Sources:** [.github/workflows/linux-x64-gpu-gcc.yml:33-35](), [.github/workflows/test-coverage.yml:23-25](), [.github/workflows/pnnx.yml:17-19](), [.github/workflows/windows.yml:34-36]()

---

## Testing Workflows Architecture

### Linux and Multi-Architecture Testing Matrix
The Linux testing infrastructure uses self-hosted runners with specific configurations for high-performance instruction sets and hardware, as well as QEMU for cross-architecture validation.

**Architecture and Feature Matrix**
```mermaid
graph TB
    subgraph "Native_Linux_Jobs"
        X64AVX2["x64-avx2<br/>AVX2 with F16C/FMA"]
        X64AVX512["x64-avx512<br/>AVX512 without VNNI"]
        Aarch64Native["aarch64-native<br/>Ubuntu 24.04 ARM"]
    end
    
    subgraph "QEMU_Emulated_Testing"
        QEMU_RISCV["QEMU RISC-V<br/>qemu-riscv64"]
        QEMU_Xuantie["QEMU Xuantie<br/>c906/c908/c910"]
        QEMU_Spacemit["QEMU Spacemit<br/>k1/x60"]
    end
    
    subgraph "Specialized_Hardware_Software"
        T4["T4 GPU<br/>Real NVIDIA GPU"]
        SDE["Intel SDE<br/>Emulated Instruction Sets"]
        SwiftShader["SwiftShader<br/>Software Vulkan"]
    end
    
    X64AVX2 --> SDE
    T4 --> SwiftShader
    QEMU_RISCV --> QEMU_Xuantie
```

**x64 CPU Feature Testing** ([.github/workflows/test-coverage.yml:67-79]()):
*   Tests 6 SIMD levels from none to AVX512VNNI.
*   Each variant compiled with `DNCNN_RUNTIME_CPU=OFF` to test static dispatch.
*   Tests run both with and without OpenMP (`DNCNN_OPENMP=ON/OFF`).

**Intel SDE (Software Development Emulator)** ([.github/workflows/test-coverage.yml:181-193]()):
*   Located at `/data/action/osd/sde-external-9.33.0-2024-01-07-lin`.
*   Tests newer instruction sets (AVXVNNI, AVXVNNIINT8, AVXNECONVERT, AVX512BF16, AVX512FP16) not available on CI hardware.
*   Runs via `TESTS_EXECUTABLE_LOADER=$SDE_PATH/sde64`.

**RISC-V Emulation and Testing**:
*   **Generic RISC-V**: Uses `qemu-riscv64` with `riscv64-linux-gnu-gcc` ([.github/workflows/linux-riscv64.yml:81-95]()).
*   **Xuantie Cores**: Validates specialized instructions (XTHEADVECTOR, ZFH, ZVFH) for C906, C908, and C910 using custom QEMU and toolchains ([.github/workflows/linux-riscv64.yml:104-130]()).
*   **Spacemit (K1)**: Tests RVV 1.0 on emulated Spacemit X60 cores using both GCC and LLVM toolchains ([.github/workflows/linux-riscv64.yml:139-171]()).

**Sources:** [.github/workflows/test-coverage.yml:67-200](), [.github/workflows/linux-riscv64.yml:48-171](), [.github/workflows/linux-x64-cpu-gcc.yml:132-148]()

---

### Windows and PNNX Testing
Windows testing covers multiple Visual Studio versions and architectures, while PNNX testing ensures model conversion stability.

**Windows Build Matrix** ([.github/workflows/windows.yml:40-57]()):
*   Supports VS2015 (v140), VS2017 (v141), VS2019 (v142), and VS2022 (v143).
*   Tests `x64`, `x64-sse2`, and `x64-avx` configurations ([.github/workflows/windows.yml:136-158]()).
*   Uses `GuillaumeFalourd/setup-windows10-sdk-action` to manage SDK versions ([.github/workflows/windows.yml:87-89]()).

**PNNX (PyTorch Neural Network Exchange)** ([.github/workflows/pnnx.yml:32-67]()):
*   Performs quick tests on Ubuntu, macOS, and Windows.
*   Requires `libtorch`, `torchvision`, and `onnxruntime` ([.github/workflows/pnnx.yml:24-27]()).
*   Builds PNNX with `cmake -DCMAKE_BUILD_TYPE=Release` and runs `ctest` for specific ops like `test_nn_Conv` ([.github/workflows/pnnx.yml:55-66]()).

**Sources:** [.github/workflows/windows.yml:40-158](), [.github/workflows/pnnx.yml:32-67]()

---

### GPU and SwiftShader Setup

The pipeline validates Vulkan support using both physical hardware and software implementations.

**GPU Validation Stack**
```mermaid
graph TB
    subgraph "Vulkan_Backends"
        T4["NVIDIA T4<br/>Self-hosted runner<br/>Real hardware"]
        SwiftShader["SwiftShader<br/>Software Vulkan<br/>Subzero JIT"]
    end
    
    subgraph "Implementation_Details"
        ICD["VK_ICD_FILENAMES<br/>vk_swiftshader_icd.json"]
        INI["SwiftShader.ini<br/>ThreadCount=1"]
        LD_PATH["LD_LIBRARY_PATH<br/>/data/action/install/lib64"]
    end
    
    T4 --> LD_PATH
    SwiftShader --> ICD
    SwiftShader --> INI
```

**SwiftShader Build and Caching** ([.github/workflows/linux-x64-gpu-gcc.yml:47-69]()):
*   Built from source (commit `930d46d31b5d637f313fd5ef55da2bbf053c26c1`).
*   Configured with `-DREACTOR_BACKEND=Subzero` for software rendering performance ([.github/workflows/linux-x64-gpu-gcc.yml:66]()).
*   Cached with key `swiftshader-linux-install-20250508`.
*   Testing uses `VK_ICD_FILENAMES` to point to the built `vk_swiftshader_icd.json` and sets `ThreadCount=1` in `SwiftShader.ini` ([.github/workflows/linux-x64-gpu-gcc.yml:78-79]()).

**Sources:** [.github/workflows/linux-x64-gpu-gcc.yml:47-86](), [.github/workflows/linux-x64-gpu-clang.yml:47-83](), [.github/workflows/windows.yml:107-135]()

---

### Coverage Reporting to Codecov

Coverage collection is performed on Linux using `lcov` and reported to Codecov.

**Coverage Pipeline** ([.github/workflows/test-coverage.yml:49-65]()):
1.  **Build**: Compiled with `-DNCNN_COVERAGE=ON -DCMAKE_BUILD_TYPE=debug` and specific SIMD flags ([.github/workflows/test-coverage.yml:43]()).
2.  **Test**: Run `ctest` to generate `.gcda` files ([.github/workflows/test-coverage.yml:48]()).
3.  **Collect**: `lcov -d ./src -c -o lcov.info` ([.github/workflows/test-coverage.yml:52]()).
4.  **Filter**: Remove system and build-specific headers using `lcov -r` ([.github/workflows/test-coverage.yml:53-55]()).
5.  **Upload**: Use `codecov/codecov-action` to send `lcov.info` to Codecov ([.github/workflows/test-coverage.yml:58-65]()).

**Sources:** [.github/workflows/test-coverage.yml:29-66](), [.github/workflows/test-coverage.yml:103-148]()

---

## Binary Size Monitoring

To prevent regression in binary footprint, ncnn implements a comparison workflow that reports size changes on Pull Requests.

**Implementation Details**:
*   **Toolchains**: Uses `arm-linux-gnueabihf.toolchain.cmake` and `aarch64-linux-gnu.toolchain.cmake` for cross-compilation ([.github/workflows/compare-binary-size.yml:61-63]()).
*   **Measurement**: Builds `libncnn.so` with `DNCNN_SHARED_LIB=ON` and `DNCNN_VULKAN=ON` ([.github/workflows/compare-binary-size.yml:46]()).
*   **Comparison**: Compares the stat size of the PR branch against the base branch and generates a markdown table with warnings for size increases ([.github/workflows/compare-binary-size.yml:52-92]()).

**Sources:** [.github/workflows/compare-binary-size.yml:21-101]()

---

## Python Wheel Distribution

Automated builds for Python wheels are managed via `cibuildwheel` across a matrix of 17+ OS/Architecture combinations.

**Wheel Build Matrix** ([.github/workflows/release-python.yml:48-67]()):
*   **Linux**: `manylinux` and `musllinux` for `x86_64`, `i686`, `armv7l`, and `aarch64`.
*   **Windows**: `AMD64`, `x86`, and `ARM64`.
*   **macOS**: `x86_64` and `arm64`.

**Build Process**:
*   Uses `pypa/cibuildwheel@v3.3.1` to orchestrate the builds ([.github/workflows/release-python.yml:90]()).
*   On Windows, `delvewheel` is used to repair wheels and bundle necessary DLLs ([.github/workflows/release-python.yml:137-138]()).
*   The pipeline supports building wheels for multiple Python versions (e.g., 3.9, 3.12) and validates them with `pytest` ([.github/workflows/python.yml:46-127]()).
*   Supports building fat libraries for macOS by building `x86_64` and `arm64` and merging with `lipo` ([.github/workflows/release-python.yml:156-159]()).

**Sources:** [.github/workflows/release-python.yml:43-195](), [.github/workflows/python.yml:42-127]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/compare-binary-size-pr-comment.yml](.github/workflows/compare-binary-size-pr-comment.yml)
- [.github/workflows/compare-binary-size.yml](.github/workflows/compare-binary-size.yml)
- [.github/workflows/harmonyos.yml](.github/workflows/harmonyos.yml)
- [.github/workflows/ios.yml](.github/workflows/ios.yml)
- [.github/workflows/mac-catalyst.yml](.github/workflows/mac-catalyst.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/pnnx.yml](.github/workflows/pnnx.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tvos.yml](.github/workflows/tvos.yml)
- [.github/workflows/visionos.yml](.github/workflows/visionos.yml)
- [.github/workflows/watchos.yml](.github/workflows/watchos.yml)
- [.github/workflows/windows-arm.yml](.github/workflows/windows-arm.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [tools/pnnx/tests/onnx/test_transformers_funnel_attention.py](tools/pnnx/tests/onnx/test_transformers_funnel_attention.py)

</details>



The ncnn release process automates the building, packaging, and distribution of native libraries and Python wheels across 20+ platforms. This document describes the automated release workflows, build matrices, platform-specific configurations, and distribution channels.

For information about continuous integration testing, see [9.2 CI/CD Pipeline](). For post-release optimization tools, see [6.5 Model Optimization Tools]().

---

## Release Trigger Mechanism

The release process is initiated by pushing a git tag to the repository. Two GitHub Actions workflows orchestrate the entire release:

- **`release-python.yml`**: Builds and publishes Python wheels to PyPI [[.github/workflows/release-python.yml:1-6]()]
- **`release.yml`**: Builds and packages native libraries for GitHub Releases [[.github/workflows/release.yml:1-5]()]

Both workflows trigger on the same event:

```yaml
on:
  push:
    tags:
      - '*'
  workflow_dispatch:
```

The `workflow_dispatch` trigger allows manual releases without creating a tag [[.github/workflows/release-python.yml:6]()]. Version extraction occurs in the `setup` job using shell parameter expansion to strip the `refs/tags/` prefix [[.github/workflows/release.yml:32-34]()]:

```bash
run: echo "VERSION=${GITHUB_REF/refs\/tags\//}" >> $GITHUB_OUTPUT
```

**Sources:** [.github/workflows/release-python.yml:1-6](), [.github/workflows/release.yml:1-34]()

---

## Release Pipeline Architecture

### Release Workflow Data Flow
The diagram below illustrates how a tag trigger flows through the build matrix to final distribution endpoints.

Title: Release Pipeline Data Flow
```mermaid
graph TB
    subgraph "Trigger"
        GitTag["Git Tag Push<br/>(e.g., 20250315)"]
        Manual["Manual Workflow Dispatch"]
    end
    
    subgraph "Version Extraction"
        Setup["setup job<br/>Extract VERSION from tag"]
    end
    
    subgraph "Python Release Pipeline"
        BuildSDist["build_sdist<br/>Build source distribution"]
        BuildWheels["build_wheels<br/>cibuildwheel matrix<br/>32+ wheel variants"]
        BuildQEMU["build_wheels_qemu_cp<br/>RISC-V wheels<br/>with QEMU emulation"]
        UploadPyPI["upload_all<br/>Publish to PyPI"]
    end
    
    subgraph "Native Library Pipeline"
        FullSource["full-source<br/>Package complete source"]
        Ubuntu["ubuntu<br/>Static + Shared libs<br/>Ubuntu 22.04/24.04"]
        OpenMPMac["openmp-macos<br/>Build OpenMP 18.1.2<br/>Universal binary"]
        MacOS["macos<br/>Static libs + frameworks<br/>x86_64 + arm64"]
        Android["android<br/>Static + Shared libs<br/>All ABIs"]
        Windows["windows<br/>Static + Shared libs<br/>x86/x64/ARM64"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI Repository<br/>pip install ncnn"]
        GHReleases["GitHub Releases<br/>ncnn-VERSION-*.zip"]
    end
    
    GitTag --> Setup
    Manual --> Setup
    
    Setup --> BuildSDist
    Setup --> BuildWheels
    Setup --> BuildQEMU
    Setup --> FullSource
    Setup --> Ubuntu
    Setup --> OpenMPMac
    
    BuildSDist --> UploadPyPI
    BuildWheels --> UploadPyPI
    BuildQEMU --> UploadPyPI
    
    OpenMPMac --> MacOS
    
    UploadPyPI --> PyPI
    
    FullSource --> GHReleases
    Ubuntu --> GHReleases
    MacOS --> GHReleases
    Android --> GHReleases
    Windows --> GHReleases
```

**Sources:** [.github/workflows/release-python.yml:16-67](), [.github/workflows/release.yml:23-93]()

---

## Python Wheel Build Matrix

The Python release uses `cibuildwheel` to build wheels across multiple platforms, architectures, and Python versions. The build matrix is extensive to ensure compatibility.

### Standard Build Matrix

The `build_wheels` job uses a matrix strategy to build wheels for:

| Platform | Architectures | Python Variants | Libc Variants |
|----------|--------------|-----------------|---------------|
| **Linux (ubuntu-24.04)** | x86_64, i686 | CPython, PyPy | manylinux, musllinux |
| **Linux ARM (ubuntu-24.04-arm)** | armv7l, aarch64 | CPython, PyPy | manylinux, musllinux |
| **Windows (windows-2025)** | x86, AMD64 | CPython, PyPy | N/A |
| **Windows ARM (windows-11-arm)** | ARM64 | CPython | N/A |
| **macOS Intel (macos-15-intel)** | x86_64 | CPython | N/A |
| **macOS ARM (macos-15)** | arm64 | CPython | N/A |

The matrix produces approximately **32+ wheel variants** covering combinations of platform, architecture, Python version (cp38-cp314, pp*), and libc type (manylinux/musllinux) [[.github/workflows/release-python.yml:43-67]()].

**Sources:** [.github/workflows/release-python.yml:43-67]()

### Platform-Specific Configurations

#### Linux ARMv7l
For ARMv7l, NEON is explicitly enabled in the environment [[.github/workflows/release-python.yml:110]()]:
```yaml
CIBW_ENVIRONMENT: CMAKE_BUILD_PARALLEL_LEVEL=4
  CFLAGS="-mfpu=neon" CXXFLAGS="-mfpu=neon"
```

#### Windows Dependency Bundling
Windows builds use `delvewheel` to repair wheels by bundling dependencies [[.github/workflows/release-python.yml:137-138]()]:
```yaml
CIBW_BEFORE_BUILD: pip install delvewheel
CIBW_REPAIR_WHEEL_COMMAND: delvewheel repair -w {dest_dir} {wheel}
```

For ARM64, specific system DLLs are excluded from bundling to avoid conflicts [[.github/workflows/release-python.yml:152]()]:
```yaml
CIBW_REPAIR_WHEEL_COMMAND: delvewheel repair -w {dest_dir} {wheel} --no-dll "msvcp140.dll;vcomp140.dll"
```

**Sources:** [.github/workflows/release-python.yml:88-154]()

---

## Native Library Build Pipeline

The native library release builds static and shared libraries for all supported platforms, packages them as `.zip` files with headers and tools, and uploads them to GitHub Releases.

### Build and Package Logic
The diagram below maps the release steps to specific build flags and packaging commands used in `release.yml`.

Title: Native Library Build & Packaging Workflow
```mermaid
graph LR
    subgraph "CMake Configuration"
        Config["cmake -DNCNN_VULKAN=ON<br/>-DNCNN_BUILD_TOOLS=ON<br/>-DNCNN_SHARED_LIB=..."]
    end
    
    subgraph "Build & Strip"
        Build["cmake --build . -j $(nproc)"]
        Strip["cmake --build . --target install/strip"]
    end
    
    subgraph "Packaging"
        Zip["zip -9 -y -r"]
    end
    
    Config --> Build
    Build --> Strip
    Strip --> Zip
```

**Sources:** [.github/workflows/release.yml:78-88]()

### OpenMP Dependency Management
All Apple platform builds (macOS, iOS, tvOS, watchOS, visionOS) require a custom OpenMP build since Apple Clang doesn't include it by default [[.github/workflows/release.yml:95-164]()].

1. **Build Process**: Builds LLVM OpenMP 18.1.2 [[.github/workflows/release.yml:98]()] with custom patches for mobile compatibility [[.github/workflows/release.yml:129-132]()].
2. **Universal Binary**: Uses `lipo -create` to merge x86_64 and arm64 architectures into a single `libomp.a` [[.github/workflows/release.yml:156-159]()].
3. **SDK Integration**: Installs headers and libraries into Xcode SDK paths [[.github/workflows/macos.yml:132-133]()].

**Sources:** [.github/workflows/release.yml:95-164](), [.github/workflows/macos.yml:93-128]()

---

## PNNX Binary Builds

PNNX (PyTorch Neural Network Exchange) binaries are built as part of the release process to provide standalone converters for PyTorch/ONNX models.

### PNNX Build Dependencies
The PNNX build requires several large dependencies, which are managed via GitHub Actions caching [[.github/workflows/pnnx.yml:74-114]()]:
- **LibTorch**: PNNX uses the TorchScript IR [[.github/workflows/pnnx.yml:123-161]()].
- **TorchVision**: Required for vision-specific operations [[.github/workflows/pnnx.yml:163-178]()].
- **ONNXRuntime**: Used for ONNX model parsing and optimization [[.github/workflows/pnnx.yml:180-210]()].

### Build Strategy
The `pnnx.yml` workflow performs a `quick-test` on every push to master across Linux, macOS, and Windows [[.github/workflows/pnnx.yml:32-67]()]. For full releases, it performs an optimized build using `MinSizeRel` to keep binary sizes manageable [[.github/workflows/pnnx.yml:137]()].

Title: PNNX Build System Components
```mermaid
graph TD
    subgraph "PNNX Build Environment"
        GH["GitHub Actions Runner"]
        Cache["Local/Actions Cache"]
    end

    subgraph "Core Dependencies"
        LT["LibTorch v2.11.0"]
        TV["TorchVision v0.26.0"]
        ORT["ONNXRuntime v1.25.1"]
        PB["Protobuf v21.12"]
    end

    subgraph "Build Process"
        CMake["cmake -DCMAKE_BUILD_TYPE=MinSizeRel"]
        Make["cmake --build . --target install/strip"]
    end

    GH --> Cache
    Cache --> LT
    Cache --> TV
    Cache --> ORT
    
    LT --> CMake
    TV --> CMake
    ORT --> CMake
    PB --> CMake
    
    CMake --> Make
    Make --> PNNX_Bin["pnnx binary"]
```

**Sources:** [.github/workflows/pnnx.yml:24-210]()

---

## Binary Size Monitoring

To prevent release bloat, ncnn employs a binary size comparison tool for Pull Requests.

### Comparison Workflow
The `compare-binary-size.yml` workflow builds `libncnn.so` for `x86_64`, `armhf`, and `aarch64` [[.github/workflows/compare-binary-size.yml:49-56]()] and compares the size against the base branch [[.github/workflows/compare-binary-size.yml:84-92]()].

### Automated PR Comments
Results are posted back to PRs via the `compare-binary-size-pr-comment.yml` workflow [[.github/workflows/compare-binary-size-pr-comment.yml:1-12]()]. This workflow:
1. Validates that the run is associated with a PR [[.github/workflows/compare-binary-size-pr-comment.yml:33-37]()].
2. Downloads the size comparison artifact [[.github/workflows/compare-binary-size-pr-comment.yml:71-72]()].
3. Updates or creates a comment using a unique marker `<!-- compare-binary-size-bot -->` [[.github/workflows/compare-binary-size-pr-comment.yml:115-148]()].

**Sources:** [.github/workflows/compare-binary-size.yml:49-92](), [.github/workflows/compare-binary-size-pr-comment.yml:1-152]()

---

## Distribution Channels

### PyPI Publishing
Python wheels are published to PyPI. The process involves building an SDist (Source Distribution) [[.github/workflows/release-python.yml:17-34]()] and verifying metadata with `twine` [[.github/workflows/release-python.yml:36]()] before final upload.

### GitHub Releases
Native artifacts (static/shared libraries, headers, and PNNX tools) are uploaded to the GitHub Release associated with the tag. Artifacts include full source archives [[.github/workflows/release.yml:40]()] and platform-specific ZIP packages [[.github/workflows/release.yml:67]()].

**Sources:** [.github/workflows/release-python.yml:1-41](), [.github/workflows/release.yml:40-93]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [benchmark/CMakeLists.txt](benchmark/CMakeLists.txt)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/RankCards/CMakeLists.txt](benchmark/RankCards/CMakeLists.txt)
- [benchmark/RankCards/README.md](benchmark/RankCards/README.md)
- [benchmark/RankCards/Rcards.h](benchmark/RankCards/Rcards.h)
- [benchmark/RankCards/main.cpp](benchmark/RankCards/main.cpp)
- [benchmark/benchncnn.cpp](benchmark/benchncnn.cpp)
- [benchmark/benchncnn_param_data.h.in](benchmark/benchncnn_param_data.h.in)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [cmake/ncnn_add_param.cmake](cmake/ncnn_add_param.cmake)
- [cmake/ncnn_generate_param_header.cmake](cmake/ncnn_generate_param_header.cmake)
- [docs/developer-guide/kvcache.md](docs/developer-guide/kvcache.md)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/allocator.cpp](src/allocator.cpp)
- [src/allocator.h](src/allocator.h)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/command.cpp](src/command.cpp)
- [src/command.h](src/command.h)
- [src/convert_ycbcr.comp](src/convert_ycbcr.comp)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/datareader.cpp](src/datareader.cpp)
- [src/datareader.h](src/datareader.h)
- [src/gpu.cpp](src/gpu.cpp)
- [src/gpu.h](src/gpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer/arm/cast_arm.cpp](src/layer/arm/cast_arm.cpp)
- [src/layer/arm/cast_arm.h](src/layer/arm/cast_arm.h)
- [src/layer/arm/multiheadattention_arm.cpp](src/layer/arm/multiheadattention_arm.cpp)
- [src/layer/cast.cpp](src/layer/cast.cpp)
- [src/layer/cast.h](src/layer/cast.h)
- [src/layer/memorydata.cpp](src/layer/memorydata.cpp)
- [src/layer/memorydata.h](src/layer/memorydata.h)
- [src/layer/multiheadattention.cpp](src/layer/multiheadattention.cpp)
- [src/layer/multiheadattention.h](src/layer/multiheadattention.h)
- [src/layer/sdpa.cpp](src/layer/sdpa.cpp)
- [src/layer/sdpa.h](src/layer/sdpa.h)
- [src/layer/vulkan/absval_vulkan.cpp](src/layer/vulkan/absval_vulkan.cpp)
- [src/layer/vulkan/multiheadattention_vulkan.cpp](src/layer/vulkan/multiheadattention_vulkan.cpp)
- [src/layer/vulkan/multiheadattention_vulkan.h](src/layer/vulkan/multiheadattention_vulkan.h)
- [src/layer/x86/multiheadattention_x86.cpp](src/layer/x86/multiheadattention_x86.cpp)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/mat.cpp](src/mat.cpp)
- [src/mat.h](src/mat.h)
- [src/mat_pixel.cpp](src/mat_pixel.cpp)
- [src/mat_pixel_android.cpp](src/mat_pixel_android.cpp)
- [src/mat_pixel_drawing.cpp](src/mat_pixel_drawing.cpp)
- [src/mat_pixel_drawing_font.h](src/mat_pixel_drawing_font.h)
- [src/mat_pixel_resize.cpp](src/mat_pixel_resize.cpp)
- [src/modelbin.cpp](src/modelbin.cpp)
- [src/modelbin.h](src/modelbin.h)
- [src/net.cpp](src/net.cpp)
- [src/net.h](src/net.h)
- [src/option.cpp](src/option.cpp)
- [src/option.h](src/option.h)
- [src/paramdict.cpp](src/paramdict.cpp)
- [src/paramdict.h](src/paramdict.h)
- [src/pipeline.cpp](src/pipeline.cpp)
- [src/pipeline.h](src/pipeline.h)
- [src/platform.h.in](src/platform.h.in)
- [src/simplestl.cpp](src/simplestl.cpp)
- [src/simplestl.h](src/simplestl.h)
- [src/vulkan_header_fix.h](src/vulkan_header_fix.h)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_mat_pixel.cpp](tests/test_mat_pixel.cpp)
- [tests/test_mat_pixel_resize.cpp](tests/test_mat_pixel_resize.cpp)
- [tests/test_multiheadattention.cpp](tests/test_multiheadattention.cpp)
- [tests/test_multiheadattention_kvcache.cpp](tests/test_multiheadattention_kvcache.cpp)
- [tests/test_paramdict.cpp](tests/test_paramdict.cpp)
- [tests/test_sdpa.cpp](tests/test_sdpa.cpp)
- [tests/test_sdpa_kvcache.cpp](tests/test_sdpa_kvcache.cpp)
- [tests/test_sdpa_oom.cpp](tests/test_sdpa_oom.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)
- [toolchains/mips32r2-linux-gnu.toolchain.cmake](toolchains/mips32r2-linux-gnu.toolchain.cmake)
- [tools/ncnn2mem.cpp](tools/ncnn2mem.cpp)
- [tools/pnnx/tests/ncnn/test_F_scaled_dot_product_attention.py](tools/pnnx/tests/ncnn/test_F_scaled_dot_product_attention.py)
- [tools/pnnx/tests/test_F_scaled_dot_product_attention.py](tools/pnnx/tests/test_F_scaled_dot_product_attention.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the ncnn framework. It serves as a technical reference for onboarding engineers to understand the internal nomenclature and how these concepts map to specific code entities.

## Core Data Structures

### Mat
The primary CPU data structure for representing multi-dimensional tensors. It supports 1D, 2D, 3D, and 4D data layouts [src/mat.h:50-88]().
*   **Memory Layout**: Data is typically stored in Channel-Height-Width (CHW) order.
*   **Reference Counting**: `ncnn::Mat` uses an internal reference counter (`refcount`) to manage memory lifecycle, allowing for shallow copies [src/mat.h:172-175]().
*   **Packing**: Supports SIMD-friendly packing (**elempack**) via the `elempack` member, where multiple elements are grouped together (e.g., pack4, pack8) to match vector register widths [src/mat.h:63-70]().
*   **cstep**: The channel step, representing the number of elements between two consecutive channels in memory [src/mat.h:696]().
*   **elemsize**: The size of a single element in bytes, accounting for the `elempack` [src/mat.h:695]().
*   **elemtype**: The data type identifier (e.g., float32, float16, int8) stored within the `Mat` [src/mat.h:697]().

### VkMat & VkImageMat
GPU-side equivalents of `Mat` used in Vulkan-accelerated inference.
*   **VkMat**: Represents data stored in a `VkBuffer`. It is used for general-purpose compute shaders [src/mat.h:45]().
*   **VkImageMat**: Represents data stored in a `VkImage`, leveraging hardware texture sampling and hardware-specific layouts [src/mat.h:46]().

### Option
A configuration container that controls runtime behavior such as thread count, memory allocation strategies, and precision modes (FP16, BF16, INT8) [src/option.h:21-70]().
*   **Featmask**: A bitmask used to override specific options for individual layers, such as forcing a layer to run on CPU even if GPU is enabled [src/net.cpp:100-121]().
*   **lightmode**: A mode that enables aggressive memory recycling for intermediate blobs to reduce memory footprint [src/option.h:26]().

**Sources:**
* [src/mat.h:43-175]()
* [src/option.h:21-70]()
* [src/net.cpp:100-121]()

---

## Runtime Architecture

### Net
The top-level class representing a neural network. It manages the lifecycle of `Layer` and `Blob` objects [src/net.h:27-150]().
*   **param/bin files**: Networks are loaded from `.param` (plain text graph definition) and `.bin` (binary weight data) files [src/net.cpp:5-15]().
*   **Forward**: The process of executing inference. The `Net` class handles the dependency graph to ensure layers are executed in the correct order [src/net.cpp:123-189]().
*   **ParamDict**: A dictionary-like structure used to parse and store layer parameters from the `.param` file [src/paramdict.h:24-40]().
*   **ModelBin**: An abstraction for reading binary weight data from the `.bin` file [src/modelbin.h:25-45]().

### Extractor
A lightweight proxy object created from a `Net` instance to perform a single inference pass. It maintains the state of intermediate tensors (`blob_mats`) for a specific execution thread [src/net.h:153-200]().

### Layer
The fundamental unit of computation. Every operation (Convolution, ReLU, Pooling) is implemented as a class inheriting from `ncnn::Layer` [src/layer.h:32-150]().
*   **Layer Registry**: A factory mechanism that maps layer type strings (e.g., "Convolution") to their respective implementation classes [src/net.cpp:66-67]().
*   **blob**: Represents the connection between layers, essentially the edges in the computation graph [src/net.h:17-25]().
*   **dynamic_weight**: A feature allowing weights to be passed as input blobs rather than being static attributes, useful for models like dynamic convolutions [src/layer.h:105]().

### DataReader
An interface for loading model data [src/datareader.h:1-20](). Specialized versions include `DataReaderFromEmpty` (used in benchmarks to generate random weights) [benchmark/benchncnn.cpp:24-36]().

### Architecture Mapping: Natural Language to Code Entities

**Inference Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Concept"
        A["Neural_Network_Model"]
        B["Inference_Session"]
        C["Computational_Op"]
        D["Tensor_Data"]
        E["Intermediate_Connection"]
    end

    subgraph "Code_Entity_Space"
        A1["ncnn::Net"]
        B1["ncnn::Extractor"]
        C1["ncnn::Layer"]
        D1["ncnn::Mat"]
        E1["ncnn::Blob"]
    end

    A -- "Implemented_by" --> A1
    B -- "Managed_by" --> B1
    C -- "Abstracted_as" --> C1
    D -- "Represented_by" --> D1
    E -- "Defined_as" --> E1

    A1 -- "loads_params_via" --> PD["ncnn::ParamDict"]
    A1 -- "loads_weights_via" --> MB["ncnn::ModelBin"]
    B1 -- "holds_state" --> DM["blob_mats"]
    C1 -- "executes" --> CF["forward()"]
```

**Sources:**
* [src/net.h:27-200]()
* [src/net.cpp:5-189]()
* [src/layer.h:32-150]()
* [src/datareader.h:1-20]()
* [benchmark/benchncnn.cpp:24-36]()

---

## Vulkan & GPU Acceleration

### VkCompute & VkTransfer
*   **VkCompute**: A wrapper around Vulkan command buffers used to record and dispatch compute shaders [src/command.h:25-100]().
*   **VkTransfer**: Specializes in recording data transfer commands between CPU and GPU memory (staging buffers) [src/command.h:102-140]().

### Pipeline & GpuInfo
*   **Pipeline**: Encapsulates the shader code and state [src/pipeline.h:20-50](). `PipelineCache` is used to avoid redundant recompilation of SPIR-V shaders [src/pipelinecache.h:22-50]().
*   **GpuInfo**: A structure populated during `create_gpu_instance()` that contains hardware capabilities, such as support for FP16, subgroup operations, and memory limits [src/gpu.h:130-150]().
*   **VulkanDevice**: A high-level wrapper representing a physical GPU and its associated queues and allocators [src/gpu.h:160-180]().
*   **cooperative matrix (CM)**: A Vulkan extension (`VK_KHR_cooperative_matrix`) supported by ncnn to accelerate matrix multiplications on hardware like NVIDIA Tensor Cores [src/gpu.h:142]().

### GPU Resource Mapping

**Vulkan Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "Vulkan_Concept"
        VK_INST["Vulkan_Instance"]
        VK_DEV["Physical_Device"]
        VK_CMD["Command_Buffer"]
        VK_SHAD["Compute_Shader"]
    end

    subgraph "ncnn_Code_Entities"
        HOLDER["__ncnn_vulkan_instance_holder"]
        DEV_WRAP["ncnn::VulkanDevice"]
        CMD_WRAP["ncnn::VkCompute"]
        PIPE["ncnn::Pipeline"]
    end

    VK_INST -- "Held_by" --> HOLDER
    VK_DEV -- "Wrapped_by" --> DEV_WRAP
    VK_CMD -- "Managed_by" --> CMD_WRAP
    VK_SHAD -- "Encapsulated_in" --> PIPE

    CMD_WRAP -- "records_to" --> VK_CMD
    DEV_WRAP -- "provides" --> VK_DEV
```

**Sources:**
* [src/gpu.cpp:37-78]()
* [src/gpu.h:130-180]()
* [src/command.h:25-140]()
* [src/pipelinecache.h:22-50]()

---

## Model Conversion and Optimization

### PNNX (PyTorch Neural Network Exchange)
The modern model converter designed for PyTorch. It converts TorchScript graphs into ncnn-compatible representations.
*   **PNNX IR**: The intermediate representation used by PNNX before lowering to ncnn.
*   **pass_level0-5**: Optimization levels in PNNX. Level 0 handles basic graph cleaning (e.g., shape inference), while higher levels perform complex module fusion and lowering to ncnn.
*   **solve_batch_index**: A specific PNNX pass that resolves batch dimensions during the ncnn conversion.

### Optimization Tools
*   **INT8 quantization**: Post-training quantization process using tools like `ncnn2int8` to generate scale tables for fixed-point inference [CMakeLists.txt:91]().
*   **benchncnn**: The standard benchmarking utility for measuring inference speed across different platforms [benchmark/benchncnn.cpp:246-320]().
*   **ncnn2mem**: Tool for converting model param/bin files into C++ source code for embedding models into binaries [tools/ncnn2mem.cpp:1-50]().

**Sources:**
* [CMakeLists.txt:89-91]()
* [tools/ncnn2mem.cpp:1-50]()
* [benchmark/benchncnn.cpp:246-320]()

---

## Domain Concepts & Algorithms

### Inference Techniques
*   **Winograd**: An algorithm used to accelerate small-kernel convolutions (e.g., 3x3) by reducing the number of multiplications [src/net.cpp:115]().
*   **im2col+GEMM**: A general convolution strategy that transforms the input image into a matrix (im2col) and performs a General Matrix Multiplication [src/net.cpp:114]().
*   **SDPA & KV-cache**: Components used in transformer models. **SDPA** (Scaled Dot Product Attention) is a core layer [src/CMakeLists.txt:174](), and **KV-cache** is used to speed up autoregressive decoding [tests/test_sdpa_kvcache.cpp:1-50]().

### Precision & Hardware
*   **FP16/BF16**: Half-precision floating-point formats used to reduce memory bandwidth and increase throughput [src/option.h:35-42]().
*   **big.LITTLE & powersave**: CPU scheduling concepts. `powersave` modes allow ncnn to bind threads to specific core types (0=all, 1=little, 2=big) [src/cpu.cpp:184-187]().
*   **SimpleOCV / SimpleST**: Minimal internal emulations of OpenCV and C++ STL headers to remove external dependencies [src/CMakeLists.txt:67-69]().

### Platform SIMD Extensions
| Abbreviation | Meaning | Context |
| :--- | :--- | :--- |
| **RVV** | RISC-V Vector Extension | RISC-V specific optimizations [src/cpu.cpp:241-245]() |
| **MSA** | MIPS SIMD Architecture | MIPS specific optimizations [src/mat.h:18-20]() |
| **LASX/LSX** | LoongArch SIMD Extensions | Loongson specific optimizations [src/mat.h:21-23]() |
| **NEON** | ARM SIMD Extension | ARM specific optimizations [src/mat.h:9-11]() |

**Sources:**
* [src/cpu.cpp:184-245]()
* [src/CMakeLists.txt:67-174]()
* [src/mat.h:1-23]()
* [src/net.cpp:114-115]()
* [tests/test_sdpa_kvcache.cpp:1-50]()