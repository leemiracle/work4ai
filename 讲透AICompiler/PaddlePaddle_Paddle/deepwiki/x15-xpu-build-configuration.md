<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page XPU Build Configuration · fetched 2026-11-17 -->

# XPU Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/cinn.cmake](cmake/cinn.cmake)
- [cmake/cinn/core.cmake](cmake/cinn/core.cmake)
- [cmake/cudnn.cmake](cmake/cudnn.cmake)
- [cmake/external/pocketfft.cmake](cmake/external/pocketfft.cmake)
- [cmake/external/xpu.cmake](cmake/external/xpu.cmake)
- [cmake/generic.cmake](cmake/generic.cmake)
- [cmake/inference_lib.cmake](cmake/inference_lib.cmake)
- [cmake/python_module.cmake](cmake/python_module.cmake)
- [paddle/cinn/CMakeLists.txt](paddle/cinn/CMakeLists.txt)
- [paddle/fluid/distributed/CMakeLists.txt](paddle/fluid/distributed/CMakeLists.txt)
- [paddle/fluid/distributed/common/CMakeLists.txt](paddle/fluid/distributed/common/CMakeLists.txt)
- [paddle/fluid/distributed/common/afs_wrapper.cc](paddle/fluid/distributed/common/afs_wrapper.cc)
- [paddle/fluid/distributed/common/afs_wrapper.h](paddle/fluid/distributed/common/afs_wrapper.h)
- [paddle/fluid/distributed/ps/table/accessor.h](paddle/fluid/distributed/ps/table/accessor.h)
- [paddle/fluid/distributed/ps/table/depends/rocksdb_wrapper.h](paddle/fluid/distributed/ps/table/depends/rocksdb_wrapper.h)
- [paddle/phi/api/profiler/profiler.cc](paddle/phi/api/profiler/profiler.cc)
- [paddle/phi/backends/dynload/dynamic_loader.cc](paddle/phi/backends/dynload/dynamic_loader.cc)
- [paddle/phi/backends/dynload/nvtx.h](paddle/phi/backends/dynload/nvtx.h)
- [paddle/phi/core/platform/CMakeLists.txt](paddle/phi/core/platform/CMakeLists.txt)
- [paddle/phi/core/platform/device/xpu/xpu_profiler.cc](paddle/phi/core/platform/device/xpu/xpu_profiler.cc)
- [paddle/phi/core/platform/device/xpu/xpu_profiler.h](paddle/phi/core/platform/device/xpu/xpu_profiler.h)
- [paddle/phi/core/platform/profiler.cc](paddle/phi/core/platform/profiler.cc)
- [paddle/phi/core/platform/profiler_helper.h](paddle/phi/core/platform/profiler_helper.h)
- [python/env_dict.py.in](python/env_dict.py.in)
- [python/paddle/base/framework.py](python/paddle/base/framework.py)
- [python/setup.py.in](python/setup.py.in)
- [setup.py](setup.py)
- [tools/xpu/pack_paddle_dependence.sh](tools/xpu/pack_paddle_dependence.sh)

</details>



This document describes the CMake build configuration system for Baidu Kunlun XPU (AI accelerator) support in PaddlePaddle. It covers the external dependency management, version configuration, build options, and library linking mechanisms specific to XPU hardware backends.

For XPU operation kernel implementations and device runtime APIs, see [7.2.2](#7.2.2). For general backend architecture including device contexts and memory management, see [7.1](#7.1).

## Overview

The XPU build system manages multiple external library dependencies required for XPU hardware acceleration. These dependencies are downloaded from Baidu's cloud storage, unpacked, and linked into the PaddlePaddle build. The configuration supports multiple XPU hardware generations (XPU2/R200 with XRE4 and XPU3/R300 with XRE5) and various operating system platforms.

Sources: [cmake/external/xpu.cmake:1-423]()

## XPU Dependency Components

The XPU build system integrates seven major library components, each serving a specific role in the XPU software stack:

```mermaid
graph TB
    subgraph "Core Runtime"
        XRE["XRE (XPU Runtime Environment)<br/>libxpurt.so, libxpuml.so"]
    end
    
    subgraph "Compute Libraries"
        XHPC["XHPC (High Performance Computing)<br/>XDNN API"]
        XBLAS["XBLAS<br/>libxpu_blas.so"]
        XFA["XFA (Flash Attention)<br/>libxpu_flash_attention.so"]
        XPUDNN["XPUDNN (DNN primitives)<br/>libxpu_dnn.so"]
        XFFT["XPU FFT<br/>libcufft.so"]
    end
    
    subgraph "Communication"
        XCCL["XCCL/BKCL (Collective Comm)<br/>libbkcl.so"]
    end
    
    subgraph "Optional"
        XFT["XFT (Fast Transformer)<br/>libxft.so"]
        XPTI["XPTI (Profiler Interface)<br/>libxpti.so"]
        XPUTX["XPUTX (Tools Extension)<br/>libxpuToolsExt.so"]
    end
    
    XHPC --> XRE
    XBLAS --> XRE
    XFA --> XRE
    XPUDNN --> XRE
    XFFT --> XRE
    XCCL --> XRE
    XFT --> XHPC
    XPTI --> XRE
    XPUTX --> XRE
```

**XPU Library Component Roles**

| Component | Library Names | Purpose | XRE5 Only |
|-----------|--------------|---------|-----------|
| **XRE** | `libxpurt.so`, `libxpuml.so`, `libcudart.so` | Core runtime environment, device management, memory allocation | No |
| **XHPC-XDNN** | `libxpuapi.so` | High-level neural network operator API | No |
| **XBLAS** | `libxpu_blas.so` | BLAS operations (matrix multiplication, etc.) | Yes |
| **XFA** | `libxpu_flash_attention.so` | Flash attention kernels for transformers | Yes |
| **XPUDNN** | `libxpu_dnn.so`, `libomp.so` | Low-level DNN primitives | Yes |
| **XCCL/BKCL** | `libbkcl.so` | Collective communication for distributed training | No |
| **XFT** | `libxft.so` | Fast transformer inference optimizations | No |
| **XPU FFT** | `libcufft.so` | Fast Fourier Transform operations | Optional |
| **XPTI** | `libxpti.so` | Profiling and tracing interface | Optional |
| **XPUTX** | `libxpuToolsExt.so` | Profiler tools extension | Yes |

Sources: [cmake/external/xpu.cmake:20-33](), [cmake/external/xpu.cmake:347-361]()

## Version Configuration and Base URLs

Version strings and download URLs are configured at the top of the XPU CMake configuration file:

```mermaid
graph LR
    subgraph "Version Variables"
        XRE_VER["XPU_XRE_BASE_VERSION<br/>4.32.0.1 or 5.7.0.0"]
        XHPC_VER["XPU_XHPC_BASE_DATE<br/>dev/20251106"]
        XCCL_VER["XPU_XCCL_BASE_VERSION<br/>2.0.0.1 or 3.0.3.4"]
        XFT_VER["XPU_XFT_BASE_VERSION<br/>20250507/xpu3"]
        XPTI_VER["XPU_XPTI_BASE_VERSION<br/>0.0.1 or 0.2.0"]
        XPUTX_VER["XPU_XPUTX_BASE_VERSION<br/>2.0.2.0"]
        FFT_VER["XPU_FFT_BASE_DATE<br/>20250704"]
    end
    
    subgraph "Base URLs"
        BASE["Base: klx-sdk-release-public.su.bcebos.com"]
        XRE_URL["XRE URL: /xre/release/ or /xre/kl3-release/"]
        XHPC_URL["XHPC URL: /xhpc/"]
        XCCL_URL["XCCL URL: /xccl/release/"]
        XFT_URL["XFT URL: /xft_internal/dev/"]
    end
    
    XRE_VER --> XRE_URL
    XHPC_VER --> XHPC_URL
    XCCL_VER --> XCCL_URL
    XFT_VER --> XFT_URL
    
    BASE --> XRE_URL
    BASE --> XHPC_URL
    BASE --> XCCL_URL
    BASE --> XFT_URL
```

**Default Versions (as of latest code)**

The version selection differs based on XPU hardware generation:

- **XRE**: `4.32.0.1` (XRE4/XPU2) or `5.7.0.0` (XRE5/XPU3)
- **XHPC**: `dev/20251106` (development snapshot)
- **XCCL**: `2.0.0.1` (XRE4) or `3.0.3.4` (XRE5, ARM) or `20251104` (XRE5, x86)
- **XFT**: `20250507/xpu3`
- **XPTI**: `0.0.1` (XRE4) or `0.2.0` (XRE5)
- **XPUTX**: `2.0.2.0` (XRE5 only)
- **XPU FFT**: `20250704` (x86) or `20251017` (ARM)

Sources: [cmake/external/xpu.cmake:37-73](), [cmake/external/xpu.cmake:75-106]()

## Build Options and CMake Flags

The XPU build is controlled by several CMake options defined in the top-level CMakeLists.txt:

```mermaid
graph TD
    subgraph "Primary Options"
        WITH_XPU["WITH_XPU<br/>Enable XPU support"]
        WITH_XPU_XRE5["WITH_XPU_XRE5<br/>Use XRE5 (XPU3) vs XRE4 (XPU2)"]
    end
    
    subgraph "Optional Features"
        WITH_XPU_BKCL["WITH_XPU_BKCL<br/>Enable collective communication"]
        WITH_XPU_XFT["WITH_XPU_XFT<br/>Enable Fast Transformer library"]
        WITH_XPU_FFT["WITH_XPU_FFT<br/>Enable FFT operations"]
        WITH_XPU_PLUGIN["WITH_XPU_PLUGIN<br/>Enable custom plugin support"]
        WITH_XPTI["WITH_XPTI<br/>Enable profiler interface"]
    end
    
    subgraph "Compiler Options"
        WITH_XPU_KP["WITH_XPU_KP<br/>Use XPU compiler (not compatible with GPU)"]
    end
    
    subgraph "CMake Definitions"
        DEF1["PADDLE_WITH_XPU"]
        DEF2["PADDLE_WITH_XPU_XRE5"]
        DEF3["PADDLE_WITH_XPU_BKCL"]
        DEF4["PADDLE_WITH_XPU_XFT"]
        DEF5["PADDLE_WITH_XPU_FFT"]
        DEF6["PADDLE_WITH_XPU_PLUGIN"]
        DEF7["PADDLE_WITH_XPTI"]
        DEF8["XPUAPI_NOT_INCLUDE_DEPRECATED"]
    end
    
    WITH_XPU --> DEF1
    WITH_XPU_XRE5 --> DEF2
    WITH_XPU_BKCL --> DEF3
    WITH_XPU_XFT --> DEF4
    WITH_XPU_FFT --> DEF5
    WITH_XPU_PLUGIN --> DEF6
    WITH_XPTI --> DEF7
    WITH_XPU --> DEF8
```

**Mutual Exclusivity Constraints**

The build system enforces that XPU and GPU cannot be enabled simultaneously:

- `WITH_GPU` and `WITH_XPU` are mutually exclusive
- `WITH_GPU` and `WITH_XPU_KP` are mutually exclusive
- `WITH_GPU` and `WITH_XPU_XFT` are mutually exclusive
- `WITH_GPU` and `WITH_XPU_XRE5` are mutually exclusive
- `WITH_GPU` and `WITH_XPU_FFT` are mutually exclusive

Sources: [CMakeLists.txt:55-60](), [CMakeLists.txt:88-102](), [cmake/external/xpu.cmake:15-16](), [cmake/external/xpu.cmake:35](), [cmake/external/xpu.cmake:216-224]()

## Platform-Specific Directory Naming

The XPU build system supports multiple operating systems and architectures. Directory names for downloaded libraries vary by platform:

```mermaid
graph TB
    subgraph "Platform Detection"
        PLATFORM{Platform?}
    end
    
    subgraph "Ubuntu x86_64 (Default)"
        U_XRE["xre-ubuntu_2004-x86_64-VERSION<br/>(XRE5)"]
        U_XHPC["xhpc-ubuntu2004_x86_64"]
        U_XCCL["xccl_Linux_x86_64"]
        U_XFT["xft_internal_ubuntu2004"]
        U_FFT["kl3/DATE/xpufft_ubuntu2004-x86_64"]
    end
    
    subgraph "BDCentOS x86_64"
        B_XRE["xre-bdcentos-x86_64-VERSION<br/>(XRE5)"]
        B_XHPC["xhpc-bdcentos7_x86_64"]
        B_XCCL["xccl_bdcentos_x86_64"]
        B_XFT["xft_bdcentos6u3_x86_64_gcc82"]
    end
    
    subgraph "Kylin ARM64"
        K_XRE["xre-kylin_v10_server-aarch64-VERSION"]
        K_XHPC["xhpc-kylinv4_aarch64"]
        K_XCCL["xccl_Linux_aarch64"]
        K_FFT["kylin_v10_aarch64/DATE/xpufft_kylinv10_aarch64"]
    end
    
    subgraph "Sunway SW64"
        S_XRE["xre-deepin_sw6_64"]
    end
    
    PLATFORM -->|Ubuntu| U_XRE
    PLATFORM -->|BDCentOS| B_XRE
    PLATFORM -->|Kylin ARM| K_XRE
    PLATFORM -->|Sunway| S_XRE
```

**Platform-Specific Configuration Details**

| Platform | WITH_ARM | WITH_BDCENTOS | WITH_SUNWAY | XRE5 Support | Notes |
|----------|----------|---------------|-------------|--------------|-------|
| **Ubuntu 20.04 x86_64** | OFF | OFF | OFF | Yes | Default platform |
| **BDCentOS 7 x86_64** | OFF | ON | OFF | Yes | Internal Baidu OS |
| **CentOS 7 x86_64** | OFF | OFF | OFF | No | Legacy, XRE4 only |
| **Kylin v10 ARM64** | ON | OFF | OFF | Yes | Chinese domestic OS |
| **Deepin SW64** | OFF | OFF | ON | No | Sunway architecture |

Sources: [cmake/external/xpu.cmake:112-159]()

## Library Download and Organization

The XPU external project uses CMake's `ExternalProject_Add` to download and organize libraries:

```mermaid
graph TD
    EXT["ExternalProject_Add(extern_xpu)"]
    
    subgraph "Download Phase"
        SCRIPT["pack_paddle_dependence.sh"]
        DL_XRE["Download XRE tarball"]
        DL_XHPC["Download XHPC tarball"]
        DL_XCCL["Download XCCL tarball"]
        DL_XFT["get_xft_dependence.sh"]
        DL_XPTI["get_xpti_dependence.sh"]
        DL_XPUTX["get_xputx_dependence.sh"]
        DL_FFT["get_xpufft_dependence.sh"]
    end
    
    subgraph "Install Structure"
        THIRD["THIRD_PARTY_PATH/install/xpu/"]
        INC["include/"]
        LIB["lib/"]
        
        INC_XPU["include/xpu/"]
        INC_XRE["include/xre/"]
        INC_XHPC["include/xhpc/"]
        INC_XBLAS["include/xhpc/xblas/"]
        INC_XFA["include/xhpc/xfa/"]
        INC_XPUDNN["include/xhpc/xpudnn/"]
        INC_XFT["include/xft/"]
        INC_FFT["include/fft/"]
    end
    
    EXT --> SCRIPT
    SCRIPT --> DL_XRE
    SCRIPT --> DL_XHPC
    SCRIPT --> DL_XCCL
    SCRIPT --> DL_XFT
    SCRIPT --> DL_XPTI
    SCRIPT --> DL_XPUTX
    SCRIPT --> DL_FFT
    
    DL_XRE --> THIRD
    DL_XHPC --> THIRD
    DL_XCCL --> THIRD
    
    THIRD --> INC
    THIRD --> LIB
    INC --> INC_XPU
    INC --> INC_XRE
    INC --> INC_XHPC
    INC_XHPC --> INC_XBLAS
    INC_XHPC --> INC_XFA
    INC_XHPC --> INC_XPUDNN
```

**Directory Structure After Build**

The final installation directory structure under `${THIRD_PARTY_PATH}/install/xpu/`:

```
xpu/
├── include/
│   ├── xpu/              # XRE headers (runtime.h, etc.)
│   ├── xre/              # Additional XRE headers
│   ├── xhpc/             # XHPC headers
│   │   ├── xblas/        # XBLAS headers (XRE5 only)
│   │   ├── xfa/          # Flash Attention headers (XRE5 only)
│   │   └── xpudnn/       # XPUDNN headers (XRE5 only)
│   ├── xft/              # XFT headers (if enabled)
│   └── fft/              # FFT headers (if enabled)
└── lib/
    ├── libxpurt.so       # XRE runtime
    ├── libxpuapi.so      # XDNN API
    ├── libxpuml.so       # XPU management library (XRE5)
    ├── libcudart.so      # CUDA-compatible runtime (XRE5)
    ├── libxpu_blas.so    # XBLAS (XRE5)
    ├── libxpu_flash_attention.so  # Flash attention (XRE5)
    ├── libxpu_dnn.so     # XPUDNN (XRE5)
    ├── libomp.so         # OpenMP runtime (XRE5)
    ├── libbkcl.so        # BKCL collective comm (if enabled)
    ├── libxft.so         # XFT (if enabled)
    ├── libxpti.so        # Profiler (if enabled)
    ├── libxpuToolsExt.so # Tools extension (XRE5)
    └── libcufft.so       # FFT (if enabled)
```

Sources: [cmake/external/xpu.cmake:192-209](), [cmake/external/xpu.cmake:266-317](), [cmake/external/xpu.cmake:319-362](), [tools/xpu/pack_paddle_dependence.sh:35-106]()

## Local Development Override

Developers can use local XPU library installations instead of downloading from cloud storage by setting environment variables:

```mermaid
graph LR
    subgraph "Environment Variables"
        ROOT["XPU_LIB_ROOT"]
        XRE_DIR["XPU_XRE_DIR_NAME"]
        XCCL_DIR["XPU_XCCL_DIR_NAME"]
        XHPC_DIR["XPU_XHPC_DIR_NAME"]
        XFT_DIR["XPU_XFT_DIR_NAME"]
        FFT_DIR["XPU_FFT_DIR_NAME"]
    end
    
    subgraph "Override Behavior"
        CHECK{Env vars set?}
        DOWNLOAD["Download from cloud"]
        LOCAL["Use local path"]
    end
    
    ROOT --> CHECK
    XRE_DIR --> CHECK
    CHECK -->|No| DOWNLOAD
    CHECK -->|Yes| LOCAL
```

**Local Override Example**

To use local XPU libraries during development:

```bash
export XPU_LIB_ROOT=/path/to/local/xpu/libs
export XPU_XRE_DIR_NAME=xre-ubuntu_2004-x86_64-5.7.0.0
export XPU_XCCL_DIR_NAME=xccl_Linux_x86_64
export XPU_XHPC_DIR_NAME=xhpc-ubuntu2004_x86_64
export XPU_XFT_DIR_NAME=xft_internal_ubuntu2004
export XPU_FFT_DIR_NAME=kl3/20250704/xpufft_ubuntu2004-x86_64
```

The build system checks for `XPU_LIB_ROOT` environment variable and uses local paths if found, otherwise downloads from cloud URLs.

Sources: [cmake/external/xpu.cmake:226-264](), [tools/xpu/pack_paddle_dependence.sh:116-145]()

## Target Library Linking

The XPU libraries are linked into PaddlePaddle through a dummy static library target called `xpulib`:

```mermaid
graph TB
    subgraph "Library Target Structure"
        DUMMY["xpulib (dummy static lib)"]
        API["shared_xpuapi (IMPORTED SHARED)"]
    end
    
    subgraph "Core Libraries (Always)"
        RT["libxpurt.so"]
        XPUAPI["libxpuapi.so"]
    end
    
    subgraph "XRE5 Libraries"
        CUDART["libcudart.so"]
        XBLAS["libxpu_blas.so"]
        XFA["libxpu_flash_attention.so"]
        XPUDNN["libxpu_dnn.so"]
        ML["libxpuml.so"]
        OMP["libomp.so (or MKL iomp5)"]
    end
    
    subgraph "Optional Libraries"
        BKCL["libbkcl.so"]
        XFT["libxft.so"]
        FFT["libcufft.so"]
        XPTI["libxpti.so"]
    end
    
    DUMMY --> RT
    DUMMY --> XPUAPI
    API -.points to.-> XPUAPI
    
    DUMMY -.XRE5.-> CUDART
    DUMMY -.XRE5.-> XBLAS
    DUMMY -.XRE5.-> XFA
    DUMMY -.XRE5.-> XPUDNN
    DUMMY -.XRE5.-> ML
    DUMMY -.XRE5.-> OMP
    
    DUMMY -.WITH_XPU_BKCL.-> BKCL
    DUMMY -.WITH_XPU_XFT.-> XFT
    DUMMY -.WITH_XPU_FFT.-> FFT
    DUMMY -.WITH_XPTI.-> XPTI
```

**Key Linking Targets**

- **`xpulib`**: Dummy static library that tracks all XPU dependencies
- **`shared_xpuapi`**: Imported shared library target for `libxpuapi.so`
- **`xpu_headers_dummy`**: Ensures XPU headers are available before compilation

The `generate_dummy_static_lib()` function creates `xpulib` with no actual source files - it exists purely to manage dependencies:

```
target_link_libraries(xpulib 
    ${XPU_RT_LIB}           # Always linked
    ${XPU_API_LIB}          # Always linked
    ${XPU_XBLAS_LIB}        # XRE5 only
    ${XPU_XFA_LIB}          # XRE5 only
    ${XPU_XPUDNN_LIB}       # XRE5 only
    ${XPU_ML_LIB}           # XRE5 only
    ${XPU_XPUDNN_OMP_LIB}   # XRE5 only (if not WITH_MKL)
    ${XPU_BKCL_LIB}         # Optional
    ${XPU_XFT_LIB}          # Optional
    ${XPU_FFT_LIB}          # Optional
    ${XPU_XPTI_LIB}         # Optional
)
```

Sources: [cmake/external/xpu.cmake:320-412]()

## Version Exposure to Python

XPU library versions are exposed to Python through the setup.py system:

```mermaid
graph LR
    subgraph "CMake Variables"
        XRE_VER["XPU_XRE_BASE_VERSION"]
        XCCL_VER["XPU_XCCL_BASE_VERSION"]
        XHPC_VER["XPU_XHPC_BASE_DATE"]
    end
    
    subgraph "env_dict.py.in Template"
        ENV_XRE["XPU_XRE_BASE_VERSION: @XPU_XRE_BASE_VERSION@"]
        ENV_XCCL["XPU_XCCL_BASE_VERSION: @XPU_XCCL_BASE_VERSION@"]
        ENV_XHPC["XPU_XHPC_BASE_DATE: @XPU_XHPC_BASE_DATE@"]
    end
    
    subgraph "setup.py Functions"
        GET_XRE["get_xpu_xre_version()"]
        GET_XCCL["get_xpu_xccl_version()"]
        GET_XHPC["get_xpu_xhpc_version()"]
    end
    
    subgraph "paddle.version Module"
        PY_XRE["xpu_xre_version"]
        PY_XCCL["xpu_xccl_version"]
        PY_XHPC["xpu_xhpc_version"]
    end
    
    XRE_VER --> ENV_XRE
    XCCL_VER --> ENV_XCCL
    XHPC_VER --> ENV_XHPC
    
    ENV_XRE --> GET_XRE
    ENV_XCCL --> GET_XCCL
    ENV_XHPC --> GET_XHPC
    
    GET_XRE --> PY_XRE
    GET_XCCL --> PY_XCCL
    GET_XHPC --> PY_XHPC
```

**Python API for Version Checking**

Users can check XPU library versions at runtime:

```python
import paddle

# Show all version information
paddle.version.show()

# Get individual XPU versions
xre_version = paddle.version.xpu_xre()      # e.g., "5.7.0.0"
xccl_version = paddle.version.xpu_xccl()    # e.g., "3.0.3.4"
xhpc_version = paddle.version.xpu_xhpc()    # e.g., "20251106"
```

The version information is written to `paddle/version/__init__.py` during the build:

```
xpu_xre_version  = '5.7.0.0'
xpu_xccl_version = '3.0.3.4'
xpu_xhpc_version = '20251106'
```

Sources: [python/env_dict.py.in:67-108](), [setup.py:393-415](), [python/setup.py.in:94-110](), [setup.py:518-520](), [setup.py:606-609]()

## Build Process Flow

The complete XPU build process follows this sequence:

```mermaid
graph TD
    START[CMake Configure] --> CHECK_FLAGS{WITH_XPU?}
    CHECK_FLAGS -->|No| SKIP[Skip XPU configuration]
    CHECK_FLAGS -->|Yes| SET_VERSIONS[Set version variables]
    
    SET_VERSIONS --> DETECT_PLATFORM{Detect Platform}
    DETECT_PLATFORM -->|Ubuntu| SET_UBUNTU[Set Ubuntu dir names]
    DETECT_PLATFORM -->|BDCentOS| SET_BDCENTOS[Set BDCentOS dir names]
    DETECT_PLATFORM -->|ARM| SET_ARM[Set ARM dir names]
    DETECT_PLATFORM -->|Sunway| SET_SUNWAY[Set Sunway dir names]
    
    SET_UBUNTU --> BUILD_URLS[Construct download URLs]
    SET_BDCENTOS --> BUILD_URLS
    SET_ARM --> BUILD_URLS
    SET_SUNWAY --> BUILD_URLS
    
    BUILD_URLS --> CHECK_LOCAL{Local libs?}
    CHECK_LOCAL -->|Yes| USE_LOCAL[Use XPU_LIB_ROOT path]
    CHECK_LOCAL -->|No| EXTERNAL_PROJECT[ExternalProject_Add]
    
    USE_LOCAL --> ORGANIZE
    EXTERNAL_PROJECT --> DOWNLOAD[Download tarballs]
    DOWNLOAD --> UNPACK[Unpack and organize]
    UNPACK --> ORGANIZE[Organize to install/xpu/]
    
    ORGANIZE --> CREATE_TARGETS[Create library targets]
    CREATE_TARGETS --> LINK_LIBS[Link into xpulib]
    LINK_LIBS --> COMPILE[Compile phi/paddle]
    COMPILE --> EXPORT_VERSION[Export versions to Python]
    EXPORT_VERSION --> END[Build complete]
```

**Critical Build Dependencies**

The XPU build creates several dependencies that other targets rely on:

1. **`extern_xpu`**: External project that downloads/unpacks XPU libraries
2. **`xpulib`**: Dummy target that manages library linking
3. **`xpu_headers_dummy`**: Ensures headers are available before compilation
4. **`shared_xpuapi`**: Imported shared library for runtime loading

All XPU kernel compilations add dependencies on `extern_xpu` and `xpu_headers_dummy`.

Sources: [cmake/external/xpu.cmake:266-317](), [cmake/external/xpu.cmake:319-422]()

## OpenMP Runtime Handling

For XRE5 builds, the OpenMP runtime (`libomp.so`) requires special handling due to potential conflicts with MKL:

```mermaid
graph TD
    XRE5{WITH_XPU_XRE5?}
    MKL{WITH_MKL?}
    
    XRE5 -->|Yes| MKL
    XRE5 -->|No| SKIP[No OpenMP needed]
    
    MKL -->|Yes| USE_MKL[Symlink to MKL libiomp5.so]
    MKL -->|No| USE_XPUDNN[Use XPUDNN libomp.so]
    
    USE_MKL --> LINK["ln -sf mklml/lib/libiomp5.so<br/>xpu/lib/libomp.so"]
    USE_XPUDNN --> COPY[Copy XPUDNN libomp.so]
    COPY --> SYMLINK["ln -sf libomp.so<br/>xpu/lib/libiomp5.so"]
```

**OpenMP Library Precedence**

When `WITH_MKL=ON` and `WITH_XPU_XRE5=ON`:
- PaddlePaddle uses MKL's `libiomp5.so` as the primary OpenMP runtime
- A symlink from `xpu/lib/libomp.so` → `mklml/lib/libiomp5.so` is created
- This avoids linking two different OpenMP implementations

When `WITH_MKL=OFF` and `WITH_XPU_XRE5=ON`:
- XPUDNN's `libomp.so` is used
- A reverse symlink `libiomp5.so` → `libomp.so` is created for compatibility

Sources: [cmake/external/xpu.cmake:390-392](), [tools/xpu/pack_paddle_dependence.sh:95-104]()

## RPATH and Runtime Library Loading

The XPU libraries are configured to use RPATH for runtime library resolution:

```mermaid
graph LR
    subgraph "Build Time"
        CMAKE_RPATH["CMAKE_INSTALL_RPATH += /install/xpu/lib"]
    end
    
    subgraph "Packaging"
        PATCHELF["patchelf --set-rpath '$ORIGIN/'"]
        BKCL["libbkcl.so"]
    end
    
    subgraph "Runtime"
        DYNLOAD["Dynamic Loader"]
        SEARCH["Search order:<br/>1. RPATH<br/>2. LD_LIBRARY_PATH<br/>3. System paths"]
    end
    
    CMAKE_RPATH --> BKCL
    PATCHELF --> BKCL
    BKCL --> DYNLOAD
    DYNLOAD --> SEARCH
```

The BKCL library requires special RPATH patching to ensure it can find XPU runtime libraries:

```bash
patchelf --set-rpath '$ORIGIN/' xpu/lib/libbkcl.so
```

This sets RPATH to `$ORIGIN`, meaning BKCL will look for dependencies in the same directory where `libbkcl.so` is located.

Sources: [cmake/external/xpu.cmake:208](), [tools/xpu/pack_paddle_dependence.sh:113]()

## Integration with CINN

When CINN is enabled with XPU support, additional XPU header paths are configured:

```mermaid
graph TD
    CINN{WITH_CINN?}
    XPU{WITH_XPU?}
    
    CINN -->|Yes| XPU
    XPU -->|Yes| ADD_INCLUDES[Add XPU include directories]
    
    ADD_INCLUDES --> INC_XPU[include_directories xpu/include/xpu]
    ADD_INCLUDES --> INC_XRE[include_directories xpu/include/xre]
    ADD_INCLUDES --> INC_XHPC[include_directories xpu/include/xhpc]
    
    INC_XPU --> COMPILE_CINN[Compile CINN kernels]
    INC_XRE --> COMPILE_CINN
    INC_XHPC --> COMPILE_CINN
```

CINN requires XPU headers to be available during kernel compilation to generate XPU-specific code.

Sources: [cmake/external/xpu.cmake:319](), [cmake/external/xpu.cmake:347-359]()

## Profiling Support (XPTI)

The XPU Profiling Tools Interface (XPTI) provides NVTX-compatible profiling for XPU kernels:

```mermaid
graph LR
    subgraph "Profiler Interface"
        NVTX_H["nvtx.h compatibility layer"]
        XPTI_H["libxpti.so implementation"]
    end
    
    subgraph "PaddlePaddle Profiler"
        PROFILER["platform/profiler.cc"]
        XPU_PROF["device/xpu/xpu_profiler.cc"]
    end
    
    subgraph "XPTI Functions"
        RANGE_PUSH["nvtxRangePushA()"]
        RANGE_POP["nvtxRangePop()"]
        PROFILER_START["cudaProfilerStart()"]
        PROFILER_STOP["cudaProfilerStop()"]
    end
    
    PROFILER --> NVTX_H
    XPU_PROF --> NVTX_H
    NVTX_H --> XPTI_H
    XPTI_H --> RANGE_PUSH
    XPTI_H --> RANGE_POP
    XPTI_H --> PROFILER_START
    XPTI_H --> PROFILER_STOP
```

**XPTI Usage in Code**

The profiler integration uses CUDA-compatible APIs that are redirected to XPTI:

```cpp
#if defined(PADDLE_WITH_CUDA) || defined(PADDLE_WITH_XPU)
#include "paddle/phi/backends/dynload/nvtx.h"

// These calls work for both CUDA and XPU
phi::dynload::nvtxRangePushA("kernel_name");
// ... kernel execution ...
phi::dynload::nvtxRangePop();
#endif
```

When `WITH_XPTI` is enabled, the NVTX calls are dynamically dispatched to `libxpti.so` at runtime.

Sources: [cmake/external/xpu.cmake:89-94](), [cmake/external/xpu.cmake:363-377](), [paddle/phi/backends/dynload/nvtx.h:21-83](), [paddle/phi/core/platform/profiler.cc:30-32](), [paddle/phi/api/profiler/profiler.cc:32-34](), [paddle/phi/core/platform/device/xpu/xpu_profiler.cc:1-28]()

---

