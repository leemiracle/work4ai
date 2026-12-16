<!-- source: DeepWiki mcp.deepwiki.com · repo jax-ml/jax · page 9 Package Structure and Deployment · fetched 2026-11-19 -->

# Package Structure and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [CHANGELOG.md](CHANGELOG.md)
- [WORKSPACE](WORKSPACE)
- [benchmarks/mosaic/BUILD](benchmarks/mosaic/BUILD)
- [benchmarks/mosaic/matmul_bench.py](benchmarks/mosaic/matmul_bench.py)
- [build_wheel.py](build_wheel.py)
- [docs/jax.rst](docs/jax.rst)
- [jax/BUILD](jax/BUILD)
- [jax/__init__.py](jax/__init__.py)
- [jax/_src/config.py](jax/_src/config.py)
- [jax/experimental/jax2tf/tests/BUILD](jax/experimental/jax2tf/tests/BUILD)
- [jax/experimental/mosaic/gpu/examples/BUILD](jax/experimental/mosaic/gpu/examples/BUILD)
- [jax/tools/colab_tpu.py](jax/tools/colab_tpu.py)
- [jax/version.py](jax/version.py)
- [jaxlib/jax.bzl](jaxlib/jax.bzl)
- [jaxlib/jax_python_wheel.bzl](jaxlib/jax_python_wheel.bzl)
- [jaxlib/tools/BUILD.bazel](jaxlib/tools/BUILD.bazel)
- [jaxlib/tools/build_gpu_kernels_wheel.py](jaxlib/tools/build_gpu_kernels_wheel.py)
- [jaxlib/tools/build_gpu_plugin_wheel.py](jaxlib/tools/build_gpu_plugin_wheel.py)
- [jaxlib/tools/build_utils.py](jaxlib/tools/build_utils.py)
- [setup.py](setup.py)
- [tests/BUILD](tests/BUILD)
- [tests/mosaic/BUILD](tests/mosaic/BUILD)
- [tests/pallas/BUILD](tests/pallas/BUILD)
- [tests/version_test.py](tests/version_test.py)

</details>



## Purpose and Scope

This document describes JAX's package organization, public vs private APIs, wheel distribution strategy, and installation options. It covers:

- The separation between the pure Python `jax` package and platform-specific `jaxlib` package
- Public API surface exposed through `jax.*` vs internal `jax._src.*` modules
- Hardware acceleration plugin architecture for CUDA and ROCm
- Version management and compatibility constraints
- Installation extras and dependency configurations

For build system infrastructure details, see [Build System Architecture](#8.2). For version management implementation, see [Configuration and Version Management](#8.1).

---

## Package Architecture Overview

JAX's distribution architecture separates concerns between portable Python code and platform-specific compiled code through a multi-package design.

### Core Package Structure

JAX's distribution consists of three package types:

```mermaid
graph TB
    subgraph "User Installation"
        JaxPackage["jax<br/>Pure Python Package"]
        JaxlibPackage["jaxlib<br/>Platform-specific Package"]
        PluginPackages["Hardware Plugins<br/>jax-cuda12-plugin<br/>jax-cuda13-plugin<br/>jax-rocm7-plugin"]
    end
    
    subgraph "jax Package Contents"
        PublicAPI["Public API<br/>jax/__init__.py exports"]
        JaxNumpy["jax.numpy"]
        JaxRandom["jax.random"]
        JaxLax["jax.lax"]
        JaxSrc["Private Implementation<br/>jax._src/*"]
        JaxExperimental["jax.experimental/*"]
        JaxExtend["jax.extend/*"]
    end
    
    subgraph "jaxlib Package Contents"
        JaxlibCore["_jax.so<br/>XLA Integration"]
        JaxlibMLIR["MLIR Bindings"]
        JaxlibVersion["version.py"]
    end
    
    subgraph "Plugin Package Contents"
        PluginPJRT["PJRT plugins<br/>xla_*_plugin.so"]
        PluginKernels["GPU kernels<br/>_cuda*_kernels.so"]
        MosaicGPU["Mosaic GPU"]
    end
    
    JaxPackage --> PublicAPI
    PublicAPI --> JaxNumpy
    PublicAPI --> JaxRandom
    PublicAPI --> JaxLax
    JaxPackage --> JaxSrc
    JaxPackage --> JaxExperimental
    JaxPackage --> JaxExtend
    
    JaxlibPackage --> JaxlibCore
    JaxlibPackage --> JaxlibMLIR
    JaxlibPackage --> JaxlibVersion
    
    PluginPackages --> PluginPJRT
    PluginPackages --> PluginKernels
    PluginPackages --> MosaicGPU
    
    PublicAPI -.->|"imports"| JaxlibCore
    JaxSrc -.->|"uses"| JaxlibCore
```

**Sources:** [setup.py:51-143](), [jax/BUILD:136-252](), [jax/__init__.py:1-235](), [jaxlib/tools/BUILD.bazel:150-188]()

The `jax` package is platform-independent Python code containing the public API surface and implementation. The `jaxlib` package contains compiled C++ extensions for XLA integration. Hardware-specific plugins provide PJRT interfaces and optimized kernels for GPUs.

---

## Version Management System

JAX maintains strict version compatibility between packages to ensure correct operation across the distributed system.

### Version Calculation Logic

The `_get_version_string()` function in [jax/version.py:33-70]() determines the package version:

```mermaid
graph TD
    Start["_get_version_string()"]
    
    CheckRelease{{"_release_version<br/>is set?"}}
    
    CheckRelease -->|"Yes"| ReturnRelease["Return _release_version<br/>(e.g., '0.9.1')"]
    CheckRelease -->|"No"| CheckEnvSuffix{{"WHEEL_VERSION_SUFFIX<br/>env var set?"}}
    
    CheckEnvSuffix -->|"Yes"| EnvVersion["_version +<br/>WHEEL_VERSION_SUFFIX"]
    CheckEnvSuffix -->|"No"| TryGit["_version_from_git_tree()"]
    
    TryGit --> GitAvailable{{"Git available<br/>and succeeds?"}}
    GitAvailable -->|"Yes"| GitVersion["'{_version}.dev{date}+{hash}'"]
    GitAvailable -->|"No"| DateFallback["_version_from_todays_date()"]
    
    DateFallback --> DateVersion["'{_version}.dev{date}'"]
    
    ReturnRelease --> Output["__version__"]
    EnvVersion --> Output
    GitVersion --> Output
    DateVersion --> Output
```

**Sources:** [jax/version.py:33-70](), [jax/version.py:42-69]()

Version determination follows this priority:
1. **Release builds**: `_release_version` written by build system
2. **Custom suffix**: `_version` + `WHEEL_VERSION_SUFFIX` environment variable
3. **Git-based**: Format `{_version}.dev{date}+{hash}` from git metadata
4. **Date fallback**: Format `{_version}.dev{date}` using current date

### Version Compatibility Requirements

JAX enforces strict version compatibility between packages:

| Package | Current Version | Requirement |
|---------|----------------|-------------|
| `jax` | 0.9.1 ([jax/version.py:24]()) | Base version |
| `jaxlib` | Must match | `>= 0.9.0, <= 0.9.1` |
| CUDA plugins | Must match | `>= 0.9.0, <= 0.9.1` |
| `libtpu` | 0.0.34.* | Exact match required |

**Sources:** [setup.py:22-46](), [jax/version.py:24](), [jax/version.py:159]()

The version constraints from [setup.py:63-69]():
```python
install_requires=[
    f'jaxlib >={_minimum_jaxlib_version}, <={_jax_version}',
    'ml_dtypes>=0.5.0',
    'numpy>=2.0',
    'opt_einsum',
    'scipy>=1.13',
]
```

This ensures:
- `jaxlib` is compatible with `jax` APIs (within same minor version)
- GPU plugins match the `jaxlib` they're designed for
- Core dependencies meet minimum required versions

Mismatched versions cause runtime errors because the Python layer depends on specific C++ API signatures in `jaxlib`.

---

## Wheel Building Infrastructure

JAX uses Bazel with custom macros to build Python wheels for multiple platforms.

### Build Targets and Wheel Types

The build system defines multiple wheel targets:

```mermaid
graph LR
    subgraph "Source Collections"
        JaxSources["jax_sources<br/>(wheel_sources)"]
        JaxlibSources["jaxlib_sources<br/>(wheel_sources)"]
        PluginSources["jax_plugin_sources<br/>(wheel_sources)"]
    end
    
    subgraph "Build Tools"
        BuildWheelTool["build_wheel_tool"]
        BuildGPUKernelsTool["build_gpu_kernels_wheel_tool"]
        BuildGPUPluginTool["build_gpu_plugin_wheel_tool"]
    end
    
    subgraph "Wheel Outputs"
        JaxWheel["jax_wheel<br/>Platform-independent"]
        JaxlibWheel["jaxlib_wheel<br/>Platform-specific"]
        Cuda12PluginWheel["jax_cuda12_plugin_wheel"]
        Cuda12KernelsWheel["jax_cuda12_kernels_wheel"]
        Cuda13Wheels["jax_cuda13_* wheels"]
        RocmWheels["jax_rocm7_* wheels"]
    end
    
    JaxSources --> BuildWheelTool
    BuildWheelTool --> JaxWheel
    
    JaxlibSources --> BuildWheelTool
    BuildWheelTool --> JaxlibWheel
    
    PluginSources --> BuildGPUPluginTool
    BuildGPUPluginTool --> Cuda12PluginWheel
    
    PluginSources --> BuildGPUKernelsTool
    BuildGPUKernelsTool --> Cuda12KernelsWheel
    
    PluginSources --> BuildGPUPluginTool
    BuildGPUPluginTool --> Cuda13Wheels
    
    PluginSources --> BuildGPUPluginTool
    BuildGPUPluginTool --> RocmWheels
```

**Sources:** [BUILD.bazel:28-138](), [jaxlib/tools/BUILD.bazel:138-290](), [build_wheel.py:1-130]()

### Wheel Configuration Flags

The build system supports configuration through Bazel flags:

| Flag | Values | Purpose |
|------|--------|---------|
| `--//jax:build_jax` | `true`, `false`, `wheel` | Controls jax package building |
| `--//jax:build_jaxlib` | `true`, `false`, `wheel` | Controls jaxlib package building |
| `--//jaxlib/tools:output_path` | path string | Output directory for wheels |
| `--//jaxlib/tools:jaxlib_git_hash` | hash string | Git commit identifier |

**Sources:** [jax/BUILD:37-109](), [jaxlib/tools/BUILD.bazel:124-132]()

### Platform-Specific Wheel Tags

```mermaid
graph TB
    subgraph "Platform Detection"
        PlatformCheck{{"platform.system()<br/>+ platform.machine()"}}
    end
    
    subgraph "Linux"
        LinuxX64["Linux x86_64<br/>manylinux_2_27_x86_64"]
        LinuxARM["Linux aarch64<br/>manylinux_2_27_aarch64"]
    end
    
    subgraph "macOS"
        MacX64["macOS x86_64<br/>macosx_11_0_x86_64"]
        MacARM["macOS arm64<br/>macosx_11_0_arm64"]
    end
    
    subgraph "Windows"
        WinAMD64["Windows AMD64<br/>win_amd64"]
    end
    
    PlatformCheck --> LinuxX64
    PlatformCheck --> LinuxARM
    PlatformCheck --> MacX64
    PlatformCheck --> MacARM
    PlatformCheck --> WinAMD64
```

**Sources:** [jaxlib/jax.bzl:62-69](), [jaxlib/tools/build_utils.py:34-35]()

The `PLATFORM_TAGS_DICT` mapping in [jaxlib/jax.bzl:62-69]() defines the wheel platform tags for each OS/architecture combination, ensuring compatibility with Python's wheel installation system.

---

## Public vs Private API Structure

JAX maintains a clear separation between public and private APIs to provide stability guarantees.

### Public API Surface

The public API is explicitly exported through [jax/__init__.py:40-235](). Key modules:

```mermaid
graph TB
    subgraph "jax Package Exports"
        Core["Core Functions<br/>jit, grad, vmap, pmap"]
        ArrayAPI["Array API<br/>Array, ShapeDtypeStruct"]
        Config["Configuration<br/>config, enable_x64"]
        TreeUtil["Tree Utilities<br/>tree, tree_util"]
    end
    
    subgraph "Subpackages"
        NumPy["jax.numpy<br/>NumPy-compatible API"]
        Random["jax.random<br/>PRNG & distributions"]
        Lax["jax.lax<br/>Low-level operations"]
        NN["jax.nn<br/>Neural network ops"]
        SciPy["jax.scipy<br/>SciPy functions"]
        Sharding["jax.sharding<br/>Distribution APIs"]
        Extend["jax.extend<br/>Extension APIs"]
    end
    
    subgraph "Private Implementation"
        JaxSrc["jax._src/*<br/>Internal modules"]
    end
    
    Core -.->|"implemented by"| JaxSrc
    ArrayAPI -.->|"implemented by"| JaxSrc
    NumPy -.->|"implemented by"| JaxSrc
    Random -.->|"implemented by"| JaxSrc
```

**Sources:** [jax/__init__.py:43-190](), [jax/BUILD:136-252]()

### Private Implementation Modules

Internal implementation resides in `jax/_src/`:

| Module | Purpose | Public Access |
|--------|---------|---------------|
| `jax._src.api` | Core transformations | Via `jax.jit`, `jax.grad`, etc. |
| `jax._src.numpy` | NumPy reimplementation | Via `jax.numpy` |
| `jax._src.lax` | LAX primitives | Via `jax.lax` |
| `jax._src.random` | PRNG implementation | Via `jax.random` |
| `jax._src.sharding` | Sharding internals | Via `jax.sharding` |
| `jax._src.config` | Configuration system | Via `jax.config` |

**Sources:** [jax/BUILD:166-246]()

Users should only import from the public `jax.*` namespace. Direct imports from `jax._src` are unsupported and may break between versions.

## Package Dependencies and Extras

The `setup.py` defines required and optional dependencies.

### Core Dependencies

Required packages from [setup.py:63-69]():

```python
install_requires=[
    f'jaxlib >={_minimum_jaxlib_version}, <={_jax_version}',
    'ml_dtypes>=0.5.0',
    'numpy>=2.0',
    'opt_einsum',
    'scipy>=1.13',
]
```

### Installation Extras

Hardware-specific extras bundle additional packages:

| Extra | Packages | Use Case |
|-------|----------|----------|
| `cpu` | None | CPU-only (default) |
| `cuda12` | `jaxlib`, `jax-cuda12-plugin[with-cuda]` | CUDA 12 with bundled libraries |
| `cuda12-local` | `jaxlib`, `jax-cuda12-plugin` | CUDA 12 with system libraries |
| `cuda13` | `jaxlib`, `jax-cuda13-plugin[with-cuda]` | CUDA 13 with bundled libraries |
| `tpu` | `jaxlib`, `libtpu==0.0.34.*`, `requests` | Cloud TPU |
| `rocm` | `jaxlib`, `jax-rocm7-plugin` | AMD ROCm |

**Sources:** [setup.py:70-131]()

The `[with-cuda]` sub-extra includes NVIDIA redistributable CUDA libraries, while `-local` variants expect system-installed CUDA.

### Installation Extra Definitions

The extras provide convenient installation targets:

```python
extras_require = {
    'cpu': [],  # No additional dependencies
    'cuda12': [
        f"jaxlib>={_current_jaxlib_version},<={_jax_version}",
        f"jax-cuda12-plugin[with-cuda]>={_current_jaxlib_version},<={_jax_version}",
    ],
    'cuda12-local': [  # For pre-installed CUDA
        f"jaxlib>={_current_jaxlib_version},<={_jax_version}",
        f"jax-cuda12-plugin>={_current_jaxlib_version},<={_jax_version}",
    ],
    'tpu': [
        f'jaxlib>={_current_jaxlib_version},<={_jax_version}',
        f'libtpu=={_libtpu_version}',
        'requests',
    ],
    # ... additional extras
}
```

**Sources:** [setup.py:70-131]()

The `[with-cuda]` sub-extra on CUDA plugins includes NVIDIA redistributable CUDA libraries, while the `-local` variants assume CUDA is already installed on the system.

---

## Source File Organization

The `wheel_sources` Bazel rule collects files for packaging.

### JAX Wheel Contents

The `jax_sources` target in [BUILD.bazel:28-103]() organizes files:

```mermaid
graph TB
    WheelSources["wheel_sources(name='jax_sources')"]
    
    subgraph "py_srcs (Python Libraries)"
        JaxCore["//jax"]
        Experimental["//jax/experimental:*"]
        Extend["//jax/extend:*"]
        ExampleLibs["//jax/example_libraries:*"]
        Tools["//jax/tools:*"]
        TestUtils["//jax/_src:test_util<br/>//jax/_src:internal_test_*"]
    end
    
    subgraph "data_srcs (Data Files)"
        JaxData["//jax<br/>(py.typed, etc.)"]
    end
    
    subgraph "static_srcs (Metadata)"
        Setup["setup.py"]
        PyProject["pyproject.toml"]
        License["LICENSE"]
        Readme["README.md"]
        PyTyped["py.typed"]
    end
    
    WheelSources --> JaxCore
    WheelSources --> Experimental
    WheelSources --> Extend
    WheelSources --> ExampleLibs
    WheelSources --> Tools
    WheelSources --> TestUtils
    WheelSources --> JaxData
    WheelSources --> Setup
    WheelSources --> PyProject
    WheelSources --> License
    WheelSources --> Readme
    WheelSources --> PyTyped
```

**Sources:** [BUILD.bazel:28-103]()

The `py_srcs` field references `py_library` targets whose sources get included. Test utilities are included to support JAX's public testing infrastructure.

### Jaxlib Wheel Contents

The `jaxlib_sources` target in [jaxlib/tools/BUILD.bazel:152-174]() collects platform-specific files:

```mermaid
graph TB
    JaxlibSources["wheel_sources(name='jaxlib_sources')"]
    
    subgraph "py_srcs (Python)"
        JaxlibPy["//jaxlib"]
    end
    
    subgraph "data_srcs (Binaries)"
        JaxlibBinaries["//jaxlib:jaxlib_binaries"]
        CoreExtension["//jaxlib:_jax<br/>(_jax.so)"]
    end
    
    subgraph "hdr_srcs (Headers)"
        FFIHeaders["@xla//xla/ffi/api:ffi"]
    end
    
    subgraph "static_srcs (Metadata)"
        JaxlibSetup["//jaxlib:setup.py"]
        JaxlibReadme["//jaxlib:README.md"]
        JaxlibLicense["LICENSE.txt"]
        XLAClientPy["//jaxlib:xla_client.py"]
    end
    
    JaxlibSources --> JaxlibPy
    JaxlibSources --> JaxlibBinaries
    JaxlibSources --> CoreExtension
    JaxlibSources --> FFIHeaders
    JaxlibSources --> JaxlibSetup
    JaxlibSources --> JaxlibReadme
    JaxlibSources --> JaxlibLicense
    JaxlibSources --> XLAClientPy
```

**Sources:** [jaxlib/tools/BUILD.bazel:152-174]()

Key components:
- **Python modules**: `//jaxlib` target provides Python API wrappers
- **Binary extensions**: `_jax.so` contains XLA integration
- **FFI headers**: Public headers for JAX FFI from XLA repository
- **Metadata files**: Setup configuration and documentation

---

## Hardware Plugin Architecture

JAX uses a plugin system for hardware acceleration, separating PJRT plugins from kernel libraries.

### Plugin Package Types

JAX distributes two types of GPU plugins:

```mermaid
graph TB
    subgraph "PJRT Plugin Packages"
        Cuda12Plugin["jax-cuda12-plugin<br/>(PJRT interface)"]
        Cuda13Plugin["jax-cuda13-plugin<br/>(PJRT interface)"]
        RocmPlugin["jax-rocm7-plugin<br/>(PJRT interface)"]
    end
    
    subgraph "Kernel Plugin Packages"
        Cuda12Kernels["jax-cuda12-kernels<br/>(Optimized kernels)"]
        Cuda13Kernels["jax-cuda13-kernels<br/>(Optimized kernels)"]
    end
    
    subgraph "PJRT Plugin Contents"
        PJRTPlugin["xla_cuda_plugin.so or<br/>xla_rocm_plugin.so"]
        PluginInit["jax_plugins/xla_cuda*/"]
        PluginVersion["version.py"]
    end
    
    subgraph "Kernel Plugin Contents"
        KernelLib["_cuda*_kernels.so"]
        MosaicGPU["jaxlib/mosaic/gpu"]
        CudaKernels["jaxlib/cuda/*"]
        KernelInit["__init__.py"]
    end
    
    Cuda12Plugin --> PJRTPlugin
    Cuda12Plugin --> PluginInit
    Cuda12Plugin --> PluginVersion
    
    Cuda12Kernels --> KernelLib
    Cuda12Kernels --> MosaicGPU
    Cuda12Kernels --> CudaKernels
    Cuda12Kernels --> KernelInit
```

**Sources:** [jaxlib/tools/BUILD.bazel:211-238](), [jaxlib/tools/build_gpu_plugin_wheel.py:99-174](), [jaxlib/tools/build_gpu_kernels_wheel.py:79-150]()

### Plugin Build Configuration

PJRT plugin wheels are built via [jaxlib/tools/build_gpu_plugin_wheel.py:1-174]():

```python
def prepare_cuda_plugin_wheel(wheel_sources_path, *, cpu, cuda_version, ...):
    """Assembles PJRT plugin wheel sources"""
    plugin_dir = wheel_sources_path / "jax_plugins" / f"xla_cuda{cuda_version}"
    # Copy plugin .so file
    # Write setup.py with CUDA dependencies
    # Configure platform-specific tags
```

Kernel plugin wheels are built via [jaxlib/tools/build_gpu_kernels_wheel.py:1-190]():

```python
def prepare_cuda_kernels_wheel(wheel_sources_path, *, cuda_version, ...):
    """Assembles kernel plugin wheel sources"""
    # Copy kernel .so files
    # Include Mosaic GPU Python code
    # Configure CUDA dependencies
```

**Sources:** [jaxlib/tools/build_gpu_plugin_wheel.py:99-150](), [jaxlib/tools/build_gpu_kernels_wheel.py:79-150]()

### Plugin Build Process

The GPU plugin wheel building process:

1. **Collect sources**: [jaxlib/tools/BUILD.bazel:209-236]() defines `jax_plugin_sources`
2. **Build wheel**: [jaxlib/tools/BUILD.bazel:238-280]() creates platform-specific wheels
3. **Setup configuration**: [jaxlib/tools/build_gpu_kernels_wheel.py:79-87]() writes `setup.cfg` with platform tags

The CUDA plugin setup is updated with NVIDIA dependency information:
```python
build_utils.update_setup_with_cuda_and_nvidia_wheel_versions(
    wheel_sources_path, cuda_version, nvidia_wheel_versions_data
)
```

**Sources:** [jaxlib/tools/build_gpu_kernels_wheel.py:125-127]()

---

## Version Compatibility Enforcement

JAX enforces version compatibility at import time to prevent mismatched packages from causing runtime errors.

### Version Check Implementation

```mermaid
graph TD
    ImportJax["import jax"]
    
    CheckVersion["check_jaxlib_version()<br/>in jax._src.lib"]
    
    GetVersions["Get jaxlib.__version__<br/>Get jax.__version__"]
    
    CompareMin{{"jaxlib_version >=<br/>_minimum_jaxlib_version?"}}
    
    CompareMax{{"jaxlib_version <=<br/>jax_version?"}}
    
    Success["Import succeeds"]
    ErrorMin["Raise RuntimeError:<br/>jaxlib too old"]
    ErrorMax["Raise RuntimeError:<br/>jaxlib too new"]
    
    ImportJax --> CheckVersion
    CheckVersion --> GetVersions
    GetVersions --> CompareMin
    
    CompareMin -->|No| ErrorMin
    CompareMin -->|Yes| CompareMax
    
    CompareMax -->|No| ErrorMax
    CompareMax -->|Yes| Success
```

**Sources:** [tests/version_test.py:1-162]()

The version check logic ensures:
- **Minimum version**: `jaxlib_version >= _minimum_jaxlib_version` from [jax/version.py:155]()
- **Maximum version**: `jaxlib_version <= jax_version` to prevent API mismatches

This is critical because jaxlib exposes C++ APIs that the `jax` Python package depends on, and breaking changes can occur between versions.

---

## Build System Integration

The build configuration coordinates multiple components to produce distributable packages.

### Top-Level Build Targets

| Target | Type | Output | Purpose |
|--------|------|--------|---------|
| `jax_wheel` | `jax_wheel` rule | `jax-*.whl` | Python package wheel |
| `jax_wheel_editable` | `jax_wheel` rule | Editable install | Development mode |
| `jaxlib_wheel` | `jax_wheel` rule | `jaxlib-*.whl` | Platform-specific wheel |
| `jax_cuda12_plugin_wheel` | `jax_wheel` rule | `jax-cuda12-plugin-*.whl` | CUDA 12 plugin |
| `jax_py_import` | `py_import` rule | Unpacked wheel | Bazel test dependency |

**Sources:** [BUILD.bazel:115-161](), [jaxlib/tools/BUILD.bazel:174-290]()

### Wheel Generation Flow

```mermaid
graph LR
    subgraph "Source Collection"
        WheelSources["wheel_sources rule<br/>Collects py_srcs, data, static"]
    end
    
    subgraph "Wheel Building"
        WheelBinary["Wheel builder<br/>py_binary"]
        BuildScript["build_wheel.py or<br/>build_gpu_kernels_wheel.py"]
    end
    
    subgraph "Output"
        WheelFile[".whl file<br/>in output_path"]
        PyImport["py_import<br/>(for testing)"]
    end
    
    WheelSources --> WheelBinary
    BuildScript --> WheelBinary
    WheelBinary --> WheelFile
    WheelFile --> PyImport
```

**Sources:** [jaxlib/jax.bzl:1-600](), [build_wheel.py:1-130]()

The `jax_wheel` macro in [jaxlib/jax.bzl]() orchestrates:
1. Source collection via `wheel_sources`
2. Invocation of wheel builder binary
3. Platform tag determination
4. Output file generation

---

## Distribution and Installation

JAX is distributed through PyPI as multiple packages.

### Installation Commands

Common installation patterns:

| Command | Installed Packages | Use Case |
|---------|-------------------|----------|
| `pip install jax` | `jax`, `jaxlib` | CPU-only usage |
| `pip install jax[cuda12]` | + `jax-cuda12-plugin[with-cuda]` | NVIDIA GPU with bundled CUDA 12 |
| `pip install jax[cuda12-local]` | + `jax-cuda12-plugin` | NVIDIA GPU with system CUDA 12 |
| `pip install jax[cuda13]` | + `jax-cuda13-plugin[with-cuda]` | NVIDIA GPU with bundled CUDA 13 |
| `pip install jax[tpu]` | + `libtpu==0.0.34.*`, `requests` | Google Cloud TPU |
| `pip install jax[rocm]` | + `jax-rocm7-plugin` | AMD GPUs with ROCm 7 |

**Sources:** [setup.py:70-131]()

### Installation with System CUDA

The `-local` extras install plugin packages without bundled CUDA libraries:

```bash
# Requires CUDA 12 installed on system
pip install jax[cuda12-local]
```

This is useful when CUDA is pre-installed or when using conda environments with CUDA packages.

### PyPI Package Relationships

JAX's multi-package structure on PyPI:

```mermaid
graph TB
    subgraph "Base Installation"
        JaxPyPI["jax<br/>(platform-independent)"]
        JaxlibPyPI["jaxlib<br/>(platform-specific)"]
    end
    
    subgraph "CUDA 12 Ecosystem"
        Cuda12PJRT["jax-cuda12-plugin<br/>(PJRT)"]
        Cuda12Kernels["jax-cuda12-kernels<br/>(optimized kernels)"]
        NvidiaDeps["NVIDIA wheels<br/>(cuda-runtime, etc.)"]
    end
    
    subgraph "CUDA 13 Ecosystem"
        Cuda13PJRT["jax-cuda13-plugin"]
        Cuda13Kernels["jax-cuda13-kernels"]
    end
    
    subgraph "Other Backends"
        RocmPlugin["jax-rocm7-plugin"]
        LibTPU["libtpu<br/>(exact version)"]
    end
    
    JaxPyPI -->|"requires"| JaxlibPyPI
    JaxPyPI -.->|"extras[cuda12]"| Cuda12PJRT
    JaxPyPI -.->|"extras[cuda12]"| Cuda12Kernels
    Cuda12PJRT -.->|"[with-cuda]"| NvidiaDeps
    
    JaxPyPI -.->|"extras[cuda13]"| Cuda13PJRT
    JaxPyPI -.->|"extras[rocm]"| RocmPlugin
    JaxPyPI -.->|"extras[tpu]"| LibTPU
```

**Sources:** [setup.py:63-131]()

Version constraints ensure compatibility:
- `jaxlib` version must be `>= 0.9.0` and `<= 0.9.1` for JAX 0.9.1
- Plugin versions must match `jaxlib` version
- `libtpu` requires exact match `0.0.34.*` for Cloud TPU support

---

## Testing Package Builds

The build system includes infrastructure to test both source builds and wheel installations.

### Test Dependency Configuration

```mermaid
graph TB
    subgraph "Test Modes"
        SourceTest["Source Build Test<br/>--//jax:build_jax=true"]
        PyPITest["PyPI Wheel Test<br/>--//jax:build_jax=false"]
        WheelTest["Local Wheel Test<br/>--//jax:build_jax=wheel"]
    end
    
    subgraph "Dependencies"
        JaxSource["//jax (source)"]
        JaxWheel["@pypi_jax//:whl"]
        JaxImport["//jax_py_import"]
        Jaxlib["jaxlib package"]
    end
    
    SourceTest --> JaxSource
    SourceTest --> Jaxlib
    
    PyPITest --> JaxWheel
    PyPITest --> Jaxlib
    
    WheelTest --> JaxImport
    WheelTest --> Jaxlib
```

**Sources:** [jaxlib/jax.bzl:209-239](), [BUILD.bazel:157-170]()

The `_get_jax_test_deps` function in [jaxlib/jax.bzl:209-239]() selects test dependencies based on build configuration:
- **Source build**: Direct dependency on `//jax` package
- **PyPI mode**: Uses wheel from `@pypi_jax`
- **Wheel mode**: Uses locally-built wheel via `py_import`

### Wheel Size Validation

```python
pytype_test(
    name = "jax_wheel_size_test",
    args = [
        "--wheel-path=$(location :jax_wheel)",
        "--max-size-mib=5",
    ],
)
```

**Sources:** [BUILD.bazel:172-185]()

This test ensures the pure Python `jax` wheel remains small (< 5 MiB), preventing accidental inclusion of large files.