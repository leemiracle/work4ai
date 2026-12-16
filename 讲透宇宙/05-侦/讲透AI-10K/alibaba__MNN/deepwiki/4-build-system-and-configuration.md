<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · page 4 Build System and Configuration · fetched 2026-11-19 -->

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build_lib.sh](build_lib.sh)
- [package_scripts/android/build.sh](package_scripts/android/build.sh)
- [package_scripts/linux/build_lib.sh](package_scripts/linux/build_lib.sh)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)

</details>



This document describes MNN's CMake-based build system architecture, configuration options, and compilation workflow. It covers the core library build configuration, backend selection, feature toggles, platform-specific settings, and the model converter build process.

For information about cross-platform compilation procedures and toolchain setup, see [Cross-Platform Compilation](#4.2). For model conversion tool usage, see [MNNConvert Tool](#5.1).

---

## Build System Overview

MNN uses CMake (minimum version 3.6) as its build system [CMakeLists.txt:1](). The root [CMakeLists.txt:1-906]() orchestrates compilation of core libraries, backend modules, and optional components. Build artifacts include `libMNN` (core runtime), backend plugins (when `MNN_SEP_BUILD=ON`), and `MNNConvert` (model converter).

### CMake Target Architecture

```mermaid
graph TB
    subgraph "Root_Configuration"
        RootCMake["CMakeLists.txt"]
        VersionExtract["MNNDefine.h Extraction"]
        MacrosCMake["cmake/macros.cmake"]
    end
    
    subgraph "OBJECT_Libraries"
        MNNCore["MNNCore<br/>source/core/*"]
        MNNCV["MNNCV<br/>source/cv/*"]
        MNNMath["MNNMath<br/>source/math/*"]
        MNNCPU["MNNCPU<br/>source/backend/cpu/"]
    end
    
    subgraph "Backend_Targets"
        MNNMetal["MNNMetal<br/>source/backend/metal/"]
        MNN_CL["MNN_CL<br/>source/backend/opencl/"]
        MNN_Vulkan["MNN_Vulkan<br/>source/backend/vulkan/"]
        MNN_QNN["MNN_QNN<br/>source/backend/qnn/"]
    end
    
    subgraph "Final_Targets"
        LibMNN["MNN<br/>add_library MNN"]
        MNN_LLM["MNN_LLM<br/>if MNN_BUILD_LLM=ON"]
        MNNConvert["MNNConvert<br/>Executable"]
    end
    
    RootCMake --> VersionExtract
    RootCMake --> MNNCore
    RootCMake --> MNNCPU
    
    MNNCore --> LibMNN
    MNNCPU --> LibMNN
    MNNMetal --> LibMNN
    MNN_CL --> LibMNN
    
    LibMNN --> MNN_LLM
    RootCMake --> MNNConvert
```

**Sources:** [CMakeLists.txt:1-20](), [CMakeLists.txt:463-501](), [CMakeLists.txt:848-866]()

CMake OBJECT libraries are used to organize source code. For instance, ARM-specific code is organized into `MNNARM32` or `MNNARM64` object libraries [source/backend/cpu/arm/CMakeLists.txt:20, 46]().

---

## Version Management

MNN's version is defined in `include/MNN/MNNDefine.h` and extracted by CMake at configuration time [CMakeLists.txt:3-10]().

```mermaid
graph LR
    MNNDefine["MNNDefine.h<br/>MNN_VERSION_MAJOR<br/>MNN_VERSION_MINOR"]
    CMakeExtract["CMakeLists.txt<br/>string REGEX MATCH"]
    CMakeVars["MNN_VERSION Variable"]
    ProjectVer["project(MNN VERSION)"]
    
    MNNDefine --> CMakeExtract
    CMakeExtract --> CMakeVars
    CMakeVars --> ProjectVer
```

**Sources:** [CMakeLists.txt:3-20]()

---

## Core Configuration Options

### Build Type Options

| Option | Default | Description |
|--------|---------|-------------|
| `MNN_BUILD_SHARED_LIBS` | `ON` | Build shared library (.so/.dylib/.dll) [CMakeLists.txt:45]() |
| `MNN_SEP_BUILD` | `ON` | Build backends and expression separately [CMakeLists.txt:65]() |
| `MNN_AAPL_FMWK` | `OFF` | Build MNN.framework for Apple platforms [CMakeLists.txt:68]() |
| `MNN_BUILD_MINI` | `OFF` | Enables `MNN_SKIPBUILD_GEOMETRY` and `MNN_REDUCE_SIZE` [CMakeLists.txt:71]() |
| `MNN_REDUCE_SIZE` | `OFF` | Remove uncommon ops to reduce binary size [CMakeLists.txt:56]() |

**Sources:** [CMakeLists.txt:45-71](), [CMakeLists.txt:93-103]()

### Feature Flags

MNN provides granular control over feature inclusion, particularly for Large Language Models (LLM) and specialized optimizations.

| Option | Default | Description |
|--------|---------|-------------|
| `MNN_BUILD_LLM` | `OFF` | Build LLM library; forces `MNN_LOW_MEMORY` [CMakeLists.txt:77, 118]() |
| `MNN_LOW_MEMORY` | `OFF` | Support low memory for weight quant models [CMakeLists.txt:83]() |
| `MNN_SME2` | `ON` | Use Arm SME2 instructions [CMakeLists.txt:85]() |
| `MNN_SUPPORT_BF16` | `OFF` | Enable BFloat16 operations [CMakeLists.txt:82]() |
| `MNN_KLEIDIAI` | `OFF` | Integration with KleidiAI for ARM acceleration [source/backend/cpu/arm/CMakeLists.txt:32]() |

**Sources:** [CMakeLists.txt:77-86](), [CMakeLists.txt:117-125](), [source/backend/cpu/arm/CMakeLists.txt:32-45]()

---

## Platform-Specific Configuration

### ARM Architecture (AArch32 / AArch64)

The ARM build system detects the architecture and enables specific assembly optimizations.

- **AArch64**: Enables SME2 assembly if `MNN_SME2` is set [source/backend/cpu/arm/CMakeLists.txt:40-45](). It also includes low-memory kernels if `MNN_LOW_MEMORY` is enabled [source/backend/cpu/arm/CMakeLists.txt:14-16]().
- **ARM82**: Supports FP16 extensions. The `MNN_Arm82` target is compiled with `-march=armv8.2-a+fp16` [source/backend/arm82/CMakeLists.txt:7, 26]().

### Windows (MSVC)

For Windows, MNN handles MSVC-specific flags, such as runtime library selection (`/MT` vs `/MD`) [CMakeLists.txt:46, 166-189]().

---

## Build Scripts and Automation

MNN provides several wrapper scripts to simplify the build process across different environments.

### Unified Build Script (`build_lib.sh`)

The root `build_lib.sh` is a comprehensive script for building Android, iOS, HarmonyOS, and Python versions of MNN [build_lib.sh:1-5]().

**Key capabilities:**
- **Android**: Requires `--ndk` path [build_lib.sh:151]().
- **HarmonyOS**: Detects OpenHarmony toolchains [build_lib.sh:168-237]().
- **Python**: Supports dependency options like `llm`, `opencl`, and `cuda` [build_lib.sh:53-54]().

### Platform-Specific Package Scripts

Located in `package_scripts/`, these scripts are used for CI and release packaging.
- **Android**: `package_scripts/android/build.sh` builds both `armeabi-v7a` and `arm64-v8a` variants with OpenCL and Vulkan enabled [package_scripts/android/build.sh:23, 25, 52]().
- **Linux**: `package_scripts/linux/build_lib.sh` supports building combinations of Debug/Release and Static/Dynamic libraries [package_scripts/linux/build_lib.sh:80-110]().

**Sources:** [build_lib.sh:1-150](), [package_scripts/android/build.sh:1-78](), [package_scripts/linux/build_lib.sh:1-113]()

---

## Related Pages
- [CMake Build Configuration](#4.1) — Detailed list of all CMake variables and their impact on the binary.
- [Cross-Platform Compilation](#4.2) — Specific instructions for Android, iOS, and embedded Linux.

---

