<!-- source: DeepWiki mcp.deepwiki.com · repo state-spaces/mamba · page 6 Build System & Packaging · fetched 2026-11-19 -->

# Build System & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of the build infrastructure for the `mamba_ssm` package, covering dependency management, CUDA extension compilation, pre-built wheel distribution, and the integration between local builds and CI/CD systems. 

For detailed information about CI/CD workflows and automated releases, see [CI/CD Pipeline](#7). For specifics on CUDA extension compilation details, see [Extension Building Process](#6.2).

## Overview

The Mamba build system is designed to handle the complexity of distributing GPU-accelerated Python packages across multiple configurations (Python versions, PyTorch versions, CUDA versions, and C++ ABI variants). The system implements a sophisticated caching strategy to avoid rebuilding CUDA extensions when compatible pre-built wheels are available.

**Key Features:**
- Multi-configuration support: 160+ standard build combinations
- Pre-built wheel caching from GitHub Releases
- Dual distribution channels: PyPI (source) and GitHub Releases (binaries)
- Environment variable-based build control
- Support for both CUDA and ROCm (HIP) backends
- C++11 ABI compatibility variants

Sources: [setup.py:1-404](), [pyproject.toml:1-51]()

## Build System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        PYPROJECT["pyproject.toml<br/>Project metadata<br/>Build requirements"]
        SETUP["setup.py<br/>Build orchestration<br/>Extension definitions"]
        ENV_VARS["Environment Variables<br/>MAMBA_FORCE_BUILD<br/>MAMBA_SKIP_CUDA_BUILD<br/>MAMBA_FORCE_CXX11_ABI"]
    end
    
    subgraph "Build Decision Logic"
        FORCE_CHECK{{"FORCE_BUILD<br/>or SKIP_CUDA_BUILD?"}}
        CACHE_CHECK{{"get_wheel_url()<br/>Compatible wheel<br/>exists?"}}
        CACHED_CMD["CachedWheelsCommand<br/>bdist_wheel override"]
    end
    
    subgraph "Build Paths"
        DOWNLOAD["urllib.request.urlretrieve()<br/>Download from BASE_WHEEL_URL"]
        SOURCE_BUILD["BuildExtension<br/>Compile CUDA sources"]
        EXT_MODULE["CUDAExtension<br/>selective_scan_cuda"]
    end
    
    subgraph "Output Artifacts"
        WHEEL["Wheel Package<br/>mamba_ssm-{ver}+{config}.whl"]
        SDIST["Source Distribution<br/>mamba_ssm-{ver}.tar.gz"]
    end
    
    subgraph "Distribution Channels"
        GH_RELEASES["GitHub Releases<br/>Binary wheels<br/>170+ per release"]
        PYPI["PyPI<br/>Source distribution only<br/>pip install mamba-ssm"]
    end
    
    PYPROJECT --> SETUP
    ENV_VARS --> FORCE_CHECK
    SETUP --> CACHED_CMD
    
    CACHED_CMD --> FORCE_CHECK
    FORCE_CHECK -->|"No force flags"| CACHE_CHECK
    FORCE_CHECK -->|"Force or skip"| SOURCE_BUILD
    
    CACHE_CHECK -->|"Found"| DOWNLOAD
    CACHE_CHECK -->|"Not found"| SOURCE_BUILD
    
    SOURCE_BUILD --> EXT_MODULE
    
    DOWNLOAD --> WHEEL
    SOURCE_BUILD --> WHEEL
    SETUP --> SDIST
    
    WHEEL --> GH_RELEASES
    SDIST --> PYPI
    
    style CACHED_CMD stroke-width:2px
    style CACHE_CHECK stroke-width:2px
    style WHEEL stroke-width:2px
```

**Build System Architecture**

The build process is orchestrated by `setup.py`, which implements a custom `bdist_wheel` command (`CachedWheelsCommand`) that intercepts the standard wheel building process. Before compiling from source, the system attempts to download a compatible pre-built wheel from GitHub Releases using `BASE_WHEEL_URL`.

Sources: [setup.py:327-359](), [setup.py:361-403]()

## Package Configuration Files

The package uses two primary configuration files following modern Python packaging standards:

| File | Purpose | Key Responsibilities |
|------|---------|---------------------|
| `pyproject.toml` | PEP 517/518 build configuration | Project metadata, dependency specification, build system requirements |
| `setup.py` | Build orchestration | Extension compilation, wheel caching logic, version detection, platform-specific configuration |

### pyproject.toml Structure

```mermaid
graph LR
    PYPROJECT["pyproject.toml"]
    
    subgraph "Project Metadata"
        META["name: mamba_ssm<br/>description<br/>authors<br/>requires-python >= 3.9"]
    end
    
    subgraph "Dependencies"
        CORE["dependencies:<br/>torch, triton, ninja<br/>einops, transformers<br/>packaging, setuptools"]
        OPT["optional-dependencies:<br/>causal-conv1d<br/>dev (pytest)"]
    end
    
    subgraph "Build System"
        BUILD["build-system:<br/>requires: setuptools, wheel<br/>packaging, ninja<br/>build-backend: setuptools.build_meta"]
    end
    
    PYPROJECT --> META
    PYPROJECT --> CORE
    PYPROJECT --> OPT
    PYPROJECT --> BUILD
```

**pyproject.toml Configuration Structure**

The `[build-system]` section specifies requirements for the build environment. Note that `torch` is intentionally excluded from `requires` to prevent pip from installing a CPU-only version during build isolation [pyproject.toml:40-43](). Users are expected to install a CUDA-enabled PyTorch first and use `--no-build-isolation`.

Sources: [pyproject.toml:1-51]()

### setup.py Responsibilities

The `setup.py` file handles multiple critical functions:

1. **Platform and GPU Backend Detection**: Determines CUDA vs. HIP, version compatibility checks [setup.py:62-100]()
2. **Extension Module Definition**: Creates `CUDAExtension` for `selective_scan_cuda` [setup.py:250-268]()
3. **Wheel URL Construction**: Generates version-stamped wheel URLs [setup.py:282-324]()
4. **Custom Build Command**: Implements `CachedWheelsCommand` [setup.py:327-359]()
5. **Version Management**: Extracts version from `__init__.py` and supports local versions [setup.py:271-279]()

For detailed information about package configuration, see [Package Configuration](#6.1).

Sources: [setup.py:1-404]()

## Dependency Management

### Core Dependencies

The package has a multi-tiered dependency structure:

```mermaid
graph TB
    subgraph "Build-time Dependencies"
        BT_SETUP["setuptools >= 61.0.0"]
        BT_WHEEL["wheel"]
        BT_PKG["packaging"]
        BT_NINJA["ninja"]
    end
    
    subgraph "Runtime Dependencies"
        RT_TORCH["torch<br/>Tensor operations<br/>autograd"]
        RT_TRITON["triton<br/>Custom GPU kernels"]
        RT_NINJA["ninja<br/>Parallel compilation"]
        RT_EINOPS["einops<br/>Tensor rearrangement"]
        RT_TRANS["transformers<br/>Model hub integration"]
        RT_PKG["packaging<br/>Version parsing"]
    end
    
    subgraph "Optional Dependencies"
        OPT_CONV["causal-conv1d >= 1.2.0<br/>Efficient convolutions"]
        OPT_DEV["pytest<br/>Development testing"]
    end
    
    subgraph "Extension Compilation"
        CUDA_EXT["selective_scan_cuda<br/>C++/CUDA extension"]
    end
    
    RT_TORCH --> CUDA_EXT
    BT_NINJA --> CUDA_EXT
    RT_TORCH --> RT_TRITON
    
    style CUDA_EXT stroke-width:2px
```

**Dependency Hierarchy**

### Pinned Versions and Compatibility

**Python Version**: Minimum Python 3.9 required [pyproject.toml:9](), [setup.py:393]()

**PyTorch Version**: Dynamically checked at build time; minimum CUDA 11.6 or ROCm 6.0 required [setup.py:169-173](), [setup.py:149-153]()

**ABI Compatibility**: The system builds separate wheels for `_GLIBCXX_USE_CXX11_ABI=TRUE` and `FALSE` variants to ensure compatibility with different PyTorch distributions [setup.py:207-211]()

Sources: [pyproject.toml:18-26](), [pyproject.toml:40-49](), [setup.py:394-402]()

## Build Process Flow

### Environment Variables

The build process is controlled by several environment variables:

| Variable | Values | Purpose |
|----------|--------|---------|
| `MAMBA_FORCE_BUILD` | `TRUE`/`FALSE` | Skip wheel caching, force source build [setup.py:41]() |
| `MAMBA_SKIP_CUDA_BUILD` | `TRUE`/`FALSE` | Skip CUDA extension compilation (used for sdist) [setup.py:42]() |
| `MAMBA_FORCE_CXX11_ABI` | `TRUE`/`FALSE` | Force C++11 ABI compatibility [setup.py:44]() |
| `MAMBA_LOCAL_VERSION` | string | Appends local version suffix [setup.py:275-279]() |
| `ROCM_PATH` | path | Specifies ROCm installation for HIP builds [setup.py:145]() |

Sources: [setup.py:39-44]()

### Build Decision Tree

```mermaid
graph TD
    START["pip install mamba-ssm"]
    
    SKIP_CHECK{{"MAMBA_SKIP_CUDA_BUILD<br/>== TRUE?"}}
    FORCE_CHECK{{"MAMBA_FORCE_BUILD<br/>== TRUE?"}}
    
    SKIP_BUILD["Create sdist only<br/>No extensions"]
    
    DETECT_ENV["Detect environment:<br/>- Python version<br/>- PyTorch version<br/>- CUDA/HIP version<br/>- CXX11 ABI setting"]
    
    URL_GEN["get_wheel_url()<br/>Construct wheel URL"]
    
    DOWNLOAD{{"urllib.request<br/>.urlretrieve()<br/>Success?"}}
    
    CACHED["Use cached wheel"]
    
    COMPILE["Compile from source:<br/>1. Check CUDA/HIP version<br/>2. Set compiler flags<br/>3. Build CUDAExtension<br/>4. Create wheel"]
    
    INSTALL["Install package"]
    
    START --> SKIP_CHECK
    SKIP_CHECK -->|"Yes"| SKIP_BUILD
    SKIP_CHECK -->|"No"| FORCE_CHECK
    
    FORCE_CHECK -->|"Yes"| COMPILE
    FORCE_CHECK -->|"No"| DETECT_ENV
    
    DETECT_ENV --> URL_GEN
    URL_GEN --> DOWNLOAD
    
    DOWNLOAD -->|"HTTPError"| COMPILE
    DOWNLOAD -->|"Success"| CACHED
    
    SKIP_BUILD --> INSTALL
    CACHED --> INSTALL
    COMPILE --> INSTALL
    
    style DOWNLOAD stroke-width:2px
    style COMPILE stroke-width:2px
```

**Build Decision Flow**

The `CachedWheelsCommand.run()` method implements this decision tree, attempting to download a pre-built wheel before falling back to source compilation [setup.py:335-359]().

Sources: [setup.py:335-359]()

## Distribution Strategy

The Mamba project uses a **dual-channel distribution strategy**:

### PyPI Distribution (Source Only)

**What**: A single source distribution (sdist) containing Python source files without compiled extensions.

**How**: 
- Created with `MAMBA_SKIP_CUDA_BUILD=TRUE` [setup.py:42]().
- Published to PyPI to allow `pip install mamba-ssm`.

### GitHub Releases Distribution (Binary Wheels)

**What**: Pre-compiled wheels for ~160 configurations covering various Python, PyTorch, and CUDA combinations.

**Wheel Naming Convention**:
```
mamba_ssm-{version}+{cuda_or_hip}{gpu_version}torch{torch_version}cxx11abi{abi}-{python_tag}-{python_tag}-{platform}.whl
```

**URL Pattern**:
```python
BASE_WHEEL_URL = "https://github.com/state-spaces/mamba/releases/download/{tag_name}/{wheel_name}"
```

Sources: [setup.py:37](), [setup.py:320-323]()

### Wheel URL Construction Logic

The `get_wheel_url()` function constructs the wheel filename by detecting:

1. **GPU Backend**: CUDA vs HIP [setup.py:286-308]()
2. **GPU Version**: Normalized to major version (e.g., `cu11` for CUDA 11.x) [setup.py:296-306]()
3. **PyTorch Version**: Major.minor extracted from `torch.__version__` [setup.py:284-316]()
4. **Python Version**: Tag format `cp{major}{minor}` [setup.py:310]()
5. **Platform**: Linux, macOS, or Windows [setup.py:47-59]()
6. **ABI**: `TRUE` or `FALSE` from `torch._C._GLIBCXX_USE_CXX11_ABI` [setup.py:317]()

Sources: [setup.py:282-324]()

## Wheel Caching Mechanism

### CachedWheelsCommand Implementation

The `CachedWheelsCommand` class extends `wheel.bdist_wheel.bdist_wheel` to intercept the standard wheel building process [setup.py:327-359]().

**Key Implementation Details**:
- **Registration**: The custom command is registered via `cmdclass` parameter in `setup()` [setup.py:388-392]().
- **Download Logic**: Uses `urllib.request.urlretrieve()` to fetch pre-built wheels [setup.py:342]().
- **Error Handling**: HTTPError during download triggers fallback to source build [setup.py:356-359]().
- **Build Optimization**: When a cached wheel is found, expensive CUDA compilation is skipped, reducing installation time significantly.

Sources: [setup.py:327-359]()

## Extension Module Configuration

The `selective_scan_cuda` extension is defined using PyTorch's `CUDAExtension` [setup.py:250-268]().

**Compiler Configuration**:
- C++ standard: `-std=c++17` [setup.py:216,229]().
- Optimization: `-O3` for both C++ and CUDA [setup.py:216,218,229,232]().
- CUDA threads: `--threads 4` to improve compilation parallelism [setup.py:125-126]().
- Architecture flags: Generated based on CUDA version, supporting compute capabilities from sm_75 up to sm_121 [setup.py:175-204]().

For detailed information about extension building, see [Extension Building Process](#6.2).

Sources: [setup.py:140-268]()

## Version Management

Package versioning follows the pattern: `{major}.{minor}.{patch}[+{local}]`

**Version Detection** [setup.py:271-279]():
1. Extract `__version__` from `mamba_ssm/__init__.py` via regex.
2. Parse as Python literal using `ast.literal_eval()`.
3. Optionally append `MAMBA_LOCAL_VERSION` environment variable.

**Wheel Version Tags**: Wheels include configuration suffix in the version field to distinguish between different builds of the same source version [setup.py:320]().

Sources: [setup.py:271-279](), [setup.py:312-323]()

## Platform Support

| Platform | Status | Notes |
|----------|--------|-------|
| Linux x86_64 | ✅ Full Support | Primary development platform [setup.py:51-52]() |
| CUDA 11.6+ | ✅ Full Support | Minimum version enforced [setup.py:169-173]() |
| ROCm/HIP 6.0+ | ✅ Full Support | Requires patch for ROCm 6.0 [setup.py:154-159]() |
| macOS | ⚠️ CPU Only | No CUDA/HIP support [setup.py:53-55]() |
| Windows | ⚠️ Limited | Supported platform [setup.py:56-57]() |

Sources: [setup.py:47-59](), [setup.py:142-204]()

---

