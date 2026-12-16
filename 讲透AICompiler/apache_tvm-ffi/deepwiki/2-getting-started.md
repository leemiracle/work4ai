<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm-ffi · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/get_started/quickstart.rst](docs/get_started/quickstart.rst)
- [docs/get_started/stable_c_abi.rst](docs/get_started/stable_c_abi.rst)
- [docs/packaging/cpp_tooling.rst](docs/packaging/cpp_tooling.rst)
- [docs/packaging/python_packaging.rst](docs/packaging/python_packaging.rst)
- [examples/quickstart/README.md](examples/quickstart/README.md)
- [examples/quickstart/load/load_paddle.py](examples/quickstart/load/load_paddle.py)
- [examples/quickstart/run_all_cuda.sh](examples/quickstart/run_all_cuda.sh)
- [pyproject.toml](pyproject.toml)
- [python/tvm_ffi/__init__.py](python/tvm_ffi/__init__.py)
- [tests/python/test_load_inline.py](tests/python/test_load_inline.py)

</details>



This page guides you through installing TVM-FFI and verifying your setup. It covers system requirements, installation methods, and basic verification steps to ensure everything is working correctly.

For detailed build configuration and compilation from source, see [Installation & Build System](#2.1). For working code examples demonstrating core features, see [Quick Start Examples](#2.2).

## Overview

TVM-FFI is distributed as the Python package `apache-tvm-ffi`. It provides a stable C ABI designed for cross-language calls and ML compiler codegen [docs/get_started/stable_c_abi.rst:37-45](). The package includes pre-built native libraries for major platforms (Linux x86_64/aarch64, macOS x86_64/arm64, Windows AMD64) with Python 3.8-3.14t support [pyproject.toml:232-245]().

**Sources:** [pyproject.toml:19-35](), [docs/get_started/stable_c_abi.rst:37-45]()

## System Requirements

### Python Environment

| Requirement | Specification |
|------------|---------------|
| Python Version | ≥3.8 (including 3.14t free-threaded) |
| Required Package | `typing-extensions>=4.5` |
| Operating Systems | Linux, macOS, Windows |

**Sources:** [pyproject.toml:34-35](), [pyproject.toml:238-245]()

### Platform Support Matrix

```mermaid
graph LR
    subgraph "Supported Platforms"
        LinuxX64["Linux x86_64<br/>cp38-cp314t"]
        LinuxARM["Linux aarch64<br/>cp38-cp314t"]
        MacX64["macOS x86_64<br/>cp38-cp314t"]
        MacARM["macOS arm64<br/>cp38-cp314t"]
        WinAMD["Windows AMD64<br/>cp38-cp312"]
    end
    
    subgraph "Python Versions"
        Py38["Python 3.8"]
        Py39["Python 3.9"]
        Py310["Python 3.10"]
        Py311["Python 3.11"]
        Py312["Python 3.12"]
        Py314t["Python 3.14t<br/>free-threaded"]
    end
    
    Py38 --> LinuxX64
    Py38 --> LinuxARM
    Py38 --> MacX64
    Py38 --> MacARM
    Py38 --> WinAMD
    
    Py312 --> LinuxX64
    Py312 --> LinuxARM
    Py312 --> MacX64
    Py312 --> MacARM
    Py312 --> WinAMD
    
    Py314t --> LinuxX64
    Py314t --> LinuxARM
    Py314t --> MacX64
    Py314t --> MacARM
```

**Note:** The build system uses `scikit-build-core` and `cibuildwheel` to generate wheels across this matrix [pyproject.toml:103-104](), [pyproject.toml:232-238](). Python 3.12+ wheels target the `cp312` ABI for forward compatibility [pyproject.toml:108]().

**Sources:** [pyproject.toml:103-112](), [pyproject.toml:232-245]()

### Optional Dependencies

The package defines optional dependency groups for specialized workflows:

| Group | Packages | Purpose |
|-------|----------|---------|
| `torch` | `torch`, `setuptools`, `ninja`, `numpy`, `ml_dtypes` | PyTorch tensor integration and optimized DLPack exchange |
| `cpp` | `ninja` | Dynamic C++/CUDA module compilation via `load_inline` |
| `test` | `pytest` (+ `torch` group) | Running the test suite |
| `dev` | `cython`, `cmake`, `ruff`, `clang-format` | Local development and building from source |

**Sources:** [pyproject.toml:41-67]()

## Installation

### From PyPI (Recommended)

Install the base package:

```bash
pip install apache-tvm-ffi
```

Install with optional dependencies:

```bash
# For PyTorch and tensor integration
pip install apache-tvm-ffi[torch]

# For dynamic C++/CUDA compilation (load_inline)
pip install apache-tvm-ffi[cpp]
```

**Sources:** [docs/get_started/quickstart.rst:42-46](), [pyproject.toml:41-52]()

### From Source

TVM-FFI uses `scikit-build-core` as the build backend [pyproject.toml:104](). To install in development mode:

```bash
git clone https://github.com/apache/tvm-ffi
cd tvm-ffi
pip install -e .
```

**Sources:** [pyproject.toml:102-120](), [docs/packaging/python_packaging.rst:95-102]()

## Package Components

The following diagram maps high-level Python components to their underlying implementation entities.

```mermaid
graph TB
    subgraph "Python API Space"
        TVMFFI["tvm_ffi module"]
        Registry["registry.py"]
        ModulePy["module.py"]
        TensorPy["_tensor.py"]
    end
    
    subgraph "Native Code Space"
        LibFFI["libtvm_ffi.so (Shared Library)"]
        CoreExt["core (Cython Extension)"]
        TVMFFIAny["TVMFFIAny (C Struct)"]
    end
    
    TVMFFI -- "loads" --> LibFFI
    Registry -- "binds to" --> LibFFI
    ModulePy -- "uses" --> CoreExt
    TensorPy -- "wraps" --> TVMFFIAny
    
    TVMFFI -- "exports" --> Object["Object"]
    TVMFFI -- "exports" --> Tensor["Tensor"]
    TVMFFI -- "exports" --> Function["Function"]
```

**Sources:** [python/tvm_ffi/__init__.py:55-89](), [docs/get_started/stable_c_abi.rst:72-85]()

### Core Components

| Component | Entity | Role |
|-----------|--------|------|
| **C ABI** | `tvm_ffi_c_abi` | The single stable entry point for all function calls [docs/get_started/stable_c_abi.rst:44-56]() |
| **Type System** | `TVMFFIAny` | A 128-bit tagged union representing all supported types [docs/get_started/stable_c_abi.rst:72-85]() |
| **Tensor Interop** | `TensorView` | Zero-copy C++ class for DLPack-compatible tensors [docs/get_started/quickstart.rst:90-94]() |
| **Module System** | `Module` | Dynamic library container for loading and calling FFI functions [python/tvm_ffi/module.py]() |

**Sources:** [docs/get_started/stable_c_abi.rst:44-85](), [docs/get_started/quickstart.rst:90-94]()

## Verification

### Basic Setup Check

Verify that the library loads correctly and reports the expected version:

```python
import tvm_ffi
print(tvm_ffi.__version__)

# Check if the native library (LIB) is initialized
from tvm_ffi import LIB
print(LIB)
```

**Sources:** [python/tvm_ffi/__init__.py:57](), [python/tvm_ffi/__init__.py:123-128]()

### JIT Compilation Test

The `load_inline` utility provides a quick way to verify the C++ toolchain and FFI bridge:

```python
import tvm_ffi.cpp
import numpy as np

mod = tvm_ffi.cpp.load_inline(
    name="test_mod",
    cpp_sources="void add(float* x, float* y) { *y = *x + 1.0f; }",
    functions=["add"]
)

# Test with numpy
x = np.array([1.0], dtype="float32")
y = np.array([0.0], dtype="float32")
mod.add(x, y)
assert y[0] == 2.0
```

**Sources:** [tests/python/test_load_inline.py:32-55]()

## API Organization

The `tvm_ffi` package organizes its functionality into several key areas:

```mermaid
graph TD
    subgraph "Function & Module"
        LF["load_module"]
        GF["get_global_func"]
        RF["register_global_func"]
    end
    
    subgraph "Data & Tensors"
        T["Tensor"]
        D["Device"]
        DT["dtype"]
        FD["from_dlpack"]
    end
    
    subgraph "Containers"
        A["Array"]
        M["Map"]
        L["List"]
    end

    LF --> Module["Module"]
    T --> TensorObj["TensorView (C++)"]
    A --> ContainerObj["CContainerBase"]
```

**Sources:** [python/tvm_ffi/__init__.py:60-89]()

## Next Steps

- **Quick Start Examples**: Walk through building and shipping a real `add_one` kernel in [Quick Start Examples](#2.2).
- **Build System**: Learn how to integrate TVM-FFI into your own CMake project in [Installation & Build System](#2.1).
- **Packaging**: See how to distribute your FFI extensions as Python wheels in the [Python Packaging guide](docs/packaging/python_packaging.rst).

**Sources:** [docs/get_started/quickstart.rst:18-24](), [docs/packaging/python_packaging.rst:18-29]()

---

