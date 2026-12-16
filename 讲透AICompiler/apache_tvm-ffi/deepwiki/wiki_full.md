# Page: TVM-FFI Overview

# TVM-FFI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.claude/launch.json](.claude/launch.json)
- [.claude/skills/devtools/SKILL.md](.claude/skills/devtools/SKILL.md)
- [.markdownlint-cli2.yaml](.markdownlint-cli2.yaml)
- [.yamllint.yaml](.yamllint.yaml)
- [CLAUDE.md](CLAUDE.md)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [cmake/Utils/Library.cmake](cmake/Utils/Library.cmake)
- [docs/README.md](docs/README.md)
- [docs/_stubs/cpp_index.rst](docs/_stubs/cpp_index.rst)
- [docs/concepts/containers.rst](docs/concepts/containers.rst)
- [docs/dev/doc_build.rst](docs/dev/doc_build.rst)
- [docs/dev/release_process.rst](docs/dev/release_process.rst)
- [docs/dev/source_build.rst](docs/dev/source_build.rst)
- [docs/guides/cpp_lang_guide.md](docs/guides/cpp_lang_guide.md)
- [docs/guides/python_lang_guide.md](docs/guides/python_lang_guide.md)
- [docs/reference/cpp/index.rst](docs/reference/cpp/index.rst)
- [examples/quickstart/raw_compile.sh](examples/quickstart/raw_compile.sh)
- [include/tvm/ffi/tvm_ffi.h](include/tvm/ffi/tvm_ffi.h)
- [pyproject.toml](pyproject.toml)
- [python/tvm_ffi/__init__.py](python/tvm_ffi/__init__.py)
- [src/ffi/testing/testing.cc](src/ffi/testing/testing.cc)
- [tests/cpp/test_base.cc](tests/cpp/test_base.cc)
- [tests/docker/Dockerfile](tests/docker/Dockerfile)
- [tests/python/test_load_inline.py](tests/python/test_load_inline.py)

</details>



## Purpose and Scope

TVM-FFI is an open Foreign Function Interface (FFI) and Application Binary Interface (ABI) designed specifically for machine learning systems [README.md:18-22](). It provides a minimal, framework-agnostic convention for interoperability between kernel libraries, DSLs, and runtimes [README.md:22-29](). The project offers a stable C ABI, a C++17 API, and multi-language bindings including Python (via Cython) and Rust [CLAUDE.md:22-25]().

TVM-FFI enables zero-copy data interchange across major frameworks like PyTorch, JAX, and NumPy using the DLPack protocol [README.md:33-36](). It is designed to support modern Python features, including the experimental free-threaded (nogil) Python 3.14 [pyproject.toml:237-238]().

**Sources:** [README.md:18-36](), [CLAUDE.md:22-25](), [pyproject.toml:237-238]()

## System Architecture

TVM-FFI employs a layered architecture to bridge high-level languages with high-performance C++ implementations while maintaining a stable binary boundary.

```mermaid
graph TB
    subgraph PythonLayer["Python API Layer (python/tvm_ffi/)"]
        PyInit["__init__.py<br/>Public API exports"]
        PyTensor["_tensor.py<br/>Tensor & Device"]
        PyRegistry["registry.py<br/>Global registration"]
        PyModule["module.py<br/>Module loading"]
    end
    
    subgraph CythonBridge["Cython Bridge Layer (.pyx / .pxi)"]
        CorePyx["core.pyx<br/>Type conversions"]
        FuncPxi["function.pxi<br/>Packed call logic"]
        ObjPxi["object.pxi<br/>Ref-count bridge"]
    end
    
    subgraph CAPILayer["C API Layer (include/tvm/ffi/c_api.h)"]
        CAPI["Stable C ABI<br/>TVMFFIFunctionCall<br/>TVMFFIAny<br/>TVMFFIObject"]
    end
    
    subgraph CppCore["C++ Implementation (src/ffi/)"]
        ObjCC["object.cc<br/>Object & RefCount"]
        FuncCC["function.cc<br/>PackedFunc Registry"]
        TensorCC["tensor.cc<br/>DLPack Integration"]
        ContCC["container.cc<br/>Array/Map/Dict"]
    end
    
    PyInit --> CythonBridge
    PyTensor --> CythonBridge
    PyRegistry --> CythonBridge
    
    CythonBridge --> CAPI
    CAPI --> CppCore
```

**Sources:** [CLAUDE.md:29-41](), [python/tvm_ffi/__init__.py:54-89](), [CMakeLists.txt:63-73]()

## Core Components and Code Mapping

### Object System

The object system is the foundation of TVM-FFI, providing reference-counted heap objects with runtime type information (RTTI). It follows a pattern of `FooObj` (the data container) and `Foo` (the `ObjectRef` handle).

```mermaid
graph LR
    subgraph PythonSide["Python Space"]
        PyObj["Object<br/>(tvm_ffi.Object)"]
        PyReg["@register_object<br/>(registry.py)"]
    end
    
    subgraph CAPISpace["C ABI Space"]
        C_Obj["TVMFFIObject<br/>(Opaque handle)"]
        C_Any["TVMFFIAny<br/>(Type-erased value)"]
    end
    
    subgraph CppSpace["C++ Space"]
        Cpp_Obj["tvm::ffi::Object<br/>(object.cc)"]
        Cpp_Ref["tvm::ffi::ObjectRef<br/>(object.h)"]
        Cpp_Ptr["tvm::ffi::ObjectPtr<T><br/>(memory.h)"]
        Cpp_Reg["TVM_FFI_DECLARE_OBJECT_INFO<br/>(object.h)"]
    end
    
    PyObj -- "wraps" --> C_Obj
    C_Obj -- "points to" --> Cpp_Obj
    Cpp_Ref -- "manages" --> Cpp_Ptr
    Cpp_Ptr -- "owns" --> Cpp_Obj
    PyReg -- "mirrors" --> Cpp_Reg
```

**Key Code Entities:**
- **C++ Base:** `tvm::ffi::Object` manages the 64-bit atomic `combined_ref_count` [src/ffi/object.cc:60-69]().
- **Reference Wrapper:** `ObjectRef` provides a safe handle for `ObjectPtr` [CLAUDE.md:134-137]().
- **Type Declaration:** `TVM_FFI_DECLARE_OBJECT_INFO` macro defines type keys and parent-child relationships [src/ffi/testing/testing.cc:56]().
- **Python Binding:** `tvm_ffi.Object` provides the Python-side interface for these native objects [python/tvm_ffi/__init__.py:69]().

**Sources:** [CLAUDE.md:130-137](), [src/ffi/object.cc:60-69](), [src/ffi/testing/testing.cc:47-71](), [python/tvm_ffi/__init__.py:60-70]()

### Function and Module System

Functions in TVM-FFI are "Packed Functions" that use a uniform calling convention: they accept an array of type-erased `AnyView` arguments and return a value via an `Any` output pointer [CLAUDE.md:158-160]().

| Component | Description | Code Pointer |
| :--- | :--- | :--- |
| **Global Registry** | A singleton map of string names to `PackedFunc`. | [src/ffi/function.cc:68]() |
| **Module** | A container for functions, often backed by a shared library. | [python/tvm_ffi/module.py]() |
| **System Lib** | A special module for functions linked into the executable. | [python/tvm_ffi/__init__.py:76]() |
| **load_inline** | JIT compiles C++/CUDA code into a `Module`. | [tests/python/test_load_inline.py:32-50]() |

**Sources:** [CLAUDE.md:158-167](), [python/tvm_ffi/__init__.py:76](), [src/ffi/function.cc:68](), [tests/python/test_load_inline.py:32-50]()

### Tensor and DLPack Integration

TVM-FFI uses [DLPack](https://github.com/dmlc/dlpack) as its primary tensor exchange format. The `TensorObj` in C++ is binary-compatible with `DLTensor` [src/ffi/tensor.cc:69]().

```mermaid
graph TB
    subgraph PyFrameworks["Framework Tensors"]
        Torch["torch.Tensor"]
        NP["numpy.ndarray"]
    end
    
    subgraph TVMFFI["TVM-FFI Layer"]
        PyTensor["tvm_ffi.Tensor"]
        FromDLP["from_dlpack()"]
        CppTensor["tvm::ffi::TensorObj"]
    end
    
    subgraph Standard["DLPack Standard"]
        DLT["DLTensor"]
        DLMT["DLManagedTensor"]
    end
    
    Torch -- "to_dlpack" --> DLMT
    NP -- "__dlpack__" --> DLMT
    DLMT -- "import" --> FromDLP
    FromDLP --> PyTensor
    PyTensor -- "view" --> CppTensor
    CppTensor -- "is a" --> DLT
```

**Key Features:**
- **Zero-copy:** Data is shared, not copied, between frameworks [README.md:34]().
- **Fast Path:** `_optional_torch_c_dlpack` provides optimized exchange for PyTorch [python/tvm_ffi/__init__.py:91]().
- **DType System:** Supports standard types plus ML-specific ones like `bfloat16` and `float8` [python/tvm_ffi/__init__.py:94-114]().

**Sources:** [README.md:34](), [python/tvm_ffi/__init__.py:72-73, 91-114](), [src/ffi/tensor.cc:69-70]()

## Build System Architecture

TVM-FFI uses `scikit-build-core` as the build backend to coordinate CMake and Cython [pyproject.toml:102-104]().

- **CMake Targets:**
    - `tvm_ffi_header`: Interface library for headers [CMakeLists.txt:40]().
    - `tvm_ffi_objs`: Object library containing core logic [CMakeLists.txt:94]().
    - `tvm_ffi_shared`: The primary shared library (`libtvm_ffi.so/dll`) [CMakeLists.txt:127]().
    - `tvm_ffi_testing`: Separate library for test-only registrations [CMakeLists.txt:163-167]().
- **Python Integration:** The build produces a Cython extension that links against `tvm_ffi_shared` [pyproject.toml:127]().
- **JIT Support:** Uses `ninja` for background compilation of inline C++ code [pyproject.toml:42]().

**Sources:** [pyproject.toml:42, 102-104, 127](), [CMakeLists.txt:40, 94, 127, 163-167]()

---

# Page: Getting Started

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

# Page: Installation & Build System

# Installation & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cmake-format.json](.cmake-format.json)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Utils/AddGoogleTest.cmake](cmake/Utils/AddGoogleTest.cmake)
- [cmake/Utils/AddLibbacktrace.cmake](cmake/Utils/AddLibbacktrace.cmake)
- [cmake/Utils/CxxWarning.cmake](cmake/Utils/CxxWarning.cmake)
- [cmake/Utils/DetectTargetTriple.cmake](cmake/Utils/DetectTargetTriple.cmake)
- [cmake/Utils/EmbedCubin.cmake](cmake/Utils/EmbedCubin.cmake)
- [cmake/Utils/Library.cmake](cmake/Utils/Library.cmake)
- [cmake/Utils/Sanitizer.cmake](cmake/Utils/Sanitizer.cmake)
- [cmake/tvm_ffi-config.cmake](cmake/tvm_ffi-config.cmake)
- [docs/get_started/quickstart.rst](docs/get_started/quickstart.rst)
- [docs/get_started/stable_c_abi.rst](docs/get_started/stable_c_abi.rst)
- [docs/packaging/cpp_tooling.rst](docs/packaging/cpp_tooling.rst)
- [docs/packaging/python_packaging.rst](docs/packaging/python_packaging.rst)
- [examples/cubin_launcher/dynamic_cubin/CMakeLists.txt](examples/cubin_launcher/dynamic_cubin/CMakeLists.txt)
- [include/tvm/ffi/tvm_ffi.h](include/tvm/ffi/tvm_ffi.h)
- [src/ffi/testing/testing.cc](src/ffi/testing/testing.cc)
- [tests/cpp/CMakeLists.txt](tests/cpp/CMakeLists.txt)

</details>



## Purpose and Scope

This page provides a detailed technical guide to installing TVM-FFI and understanding its build system architecture. It covers building from source using both CMake and Python packaging tools (scikit-build-core), configuring build options, and platform-specific considerations for Linux, macOS, and Windows.

---

## Build System Architecture Overview

TVM-FFI uses a **dual-layered build system** that combines CMake for native C++ compilation with `scikit-build-core` for Python packaging. This architecture enables both standalone C++ library usage and seamless Python integration.

### High-Level Build Pipeline

```mermaid
flowchart TB
    subgraph "Configuration"
        Pyproject["pyproject.toml<br/>Python packaging config"]
        CMakeConfig["CMakeLists.txt<br/>C++ build config"]
    end
    
    subgraph "Build Tools"
        ScikitBuild["scikit-build-core<br/>Build backend"]
        CMake["CMake 3.18+<br/>Build generator"]
        Ninja["Ninja<br/>Build executor"]
        Cython["Cython<br/>Transpiler"]
    end
    
    subgraph "Compilation"
        CythonTranspile["Transpile .pyx → .cpp"]
        CMakeBuild["Compile C++ sources"]
    end
    
    subgraph "Artifacts"
        LibShared["libtvm_ffi.so/.dll<br/>Shared library"]
        LibStatic["libtvm_ffi_static.a/.lib<br/>Static library"]
        LibTesting["libtvm_ffi_testing.so<br/>Test utilities"]
        CoreModule["core.*.so<br/>Python extension"]
    end
    
    subgraph "Distribution"
        Wheel["apache-tvm-ffi-*.whl<br/>Binary wheel"]
        SDist["Source distribution<br/>.tar.gz"]
    end
    
    Pyproject --> ScikitBuild
    CMakeConfig --> CMake
    ScikitBuild --> CMake
    ScikitBuild --> Cython
    
    CMake --> Ninja
    Cython --> CythonTranspile
    
    CythonTranspile --> CMakeBuild
    Ninja --> CMakeBuild
    
    CMakeBuild --> LibShared
    CMakeBuild --> LibStatic
    CMakeBuild --> LibTesting
    CMakeBuild --> CoreModule
    
    LibShared --> Wheel
    CoreModule --> Wheel
    LibTesting --> Wheel
    
    CMakeConfig --> SDist
    Pyproject --> SDist
```

**Sources:** [CMakeLists.txt:18-175](), [docs/packaging/python_packaging.rst:50-89]()

### Build Entity Mapping

This diagram maps high-level build concepts to specific files and CMake targets within the codebase.

```mermaid
classDiagram
    class CMakeTargets {
        <<Target>>
        tvm_ffi_header
        tvm_ffi_objs
        tvm_ffi_shared
        tvm_ffi_static
        tvm_ffi_testing
    }
    class BuildUtils {
        <<CMake Module>>
        Library.cmake
        AddLibbacktrace.cmake
        DetectTargetTriple.cmake
    }
    class PythonPackaging {
        <<Configuration>>
        pyproject.toml
        scikit-build-core
    }

    tvm_ffi_header : INTERFACE library
    tvm_ffi_objs : OBJECT library
    tvm_ffi_shared : SHARED library
    tvm_ffi_testing : SHARED testing utils

    BuildUtils --|> CMakeTargets : Configures
    PythonPackaging --|> BuildUtils : Invokes via CMake
```

**Sources:** [CMakeLists.txt:40-167](), [cmake/Utils/Library.cmake:89-144]()

---

## Prerequisites

### Required Build Tools

- **Python**: 3.9 or newer (required for `tvm-ffi-config` helpers) [docs/packaging/python_packaging.rst:38]()
- **CMake**: 3.18 or newer [CMakeLists.txt:18]()
- **Compiler**: C++17-capable toolchain (GCC, Clang, or MSVC) [docs/get_started/quickstart.rst:39]()
- **Build Backend**: `scikit-build-core` for Python wheel generation [docs/packaging/python_packaging.rst:54]()

---

## Building from Source

### 1. Python Installation (Recommended)

The easiest way to install TVM-FFI is via `pip`, which handles the CMake orchestration automatically through `scikit-build-core`.

```bash
# Standard installation
pip install apache-tvm-ffi

# From source with build isolation
pip install .

# Editable install for developers
pip install -e .
```

**Sources:** [docs/packaging/python_packaging.rst:44](), [docs/packaging/python_packaging.rst:95-105]()

### 2. C++ Build with CMake

For C++ developers who want to link against TVM-FFI without Python, use standard CMake workflows.

```bash
cmake -B build -S . -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

This produces `libtvm_ffi.so` (Linux), `libtvm_ffi.dylib` (macOS), or `tvm_ffi.dll` (Windows) in the `build/lib` directory.

**Sources:** [cmake/Utils/Library.cmake:92-107](), [docs/get_started/quickstart.rst:139-170]()

---

## Build Configuration

### CMake Options

The build system can be customized using the following CMake options:

| Option | Default | Description |
|--------|---------|-------------|
| `TVM_FFI_USE_LIBBACKTRACE` | `ON` | Enable libbacktrace for detailed stack traces [CMakeLists.txt:22]() |
| `TVM_FFI_USE_EXTRA_CXX_API` | `ON` | Enable extra C++ APIs (Serialization, Modules, EnvContext) [CMakeLists.txt:23]() |
| `TVM_FFI_USE_THREADS` | `ON` | Link against system thread libraries [CMakeLists.txt:24]() |
| `TVM_FFI_BACKTRACE_ON_SEGFAULT` | `ON` | Print backtraces automatically on segmentation faults [CMakeLists.txt:26]() |

### MSVC (Windows) Specifics

On Windows, the build system automatically applies several flags to ensure compatibility with MSVC:
- `/bigobj`: Handles heavy template instantiations in reflection code [cmake/Utils/Library.cmake:76]().
- `/DEBUG`: Produces PDB files for the shared library [CMakeLists.txt:155]().
- Links against `DbgHelp.lib` for stack trace support [CMakeLists.txt:150]().

---

## Integration Utilities

TVM-FFI provides CMake functions to simplify integrating the FFI into downstream projects. These are defined in `cmake/Utils/Library.cmake`.

### `tvm_ffi_configure_target`

This function automates the boilerplate of linking against TVM-FFI and setting up platform-specific features like Apple dSYMs or MSVC flags.

```cmake
tvm_ffi_configure_target(
    my_target
    STUB_DIR "python"   # Enable Python stub generation
    STUB_INIT ON        # Generate __init__.py
)
```

**Sources:** [cmake/Utils/Library.cmake:148-161](), [docs/packaging/cpp_tooling.rst:88-121]()

### `tvm-ffi-config` CLI

For non-CMake build systems (like raw `g++` or `nvcc`), the `tvm-ffi-config` tool provides necessary flags.

```bash
# Get include directories
tvm-ffi-config --cxxflags

# Get library linking flags
tvm-ffi-config --libs
```

**Sources:** [docs/packaging/cpp_tooling.rst:160-185]()

---

## Platform-Specific Considerations

### macOS (Apple)
The build system automatically runs `dsymutil` post-build to generate debug symbols, which are required for meaningful backtraces on macOS.
**Sources:** [cmake/Utils/Library.cmake:41-54]()

### Linux (Auditwheel)
When packaging for Linux, it is recommended to exclude `libtvm_ffi.so` from the wheel audit process if it is provided by the base `apache-tvm-ffi` package.
```bash
auditwheel repair --exclude libtvm_ffi.so dist/*.whl
```
**Sources:** [docs/packaging/python_packaging.rst:118-130]()

### Endianness
The build system detects system endianness and sets `TVM_FFI_CMAKE_LITTLE_ENDIAN` accordingly for correct data serialization.
**Sources:** [CMakeLists.txt:44-50]()

---

## Build Artifacts Summary

| Target | File Type | Purpose |
|--------|-----------|---------|
| `tvm_ffi_header` | Interface | Header-only dependency for deferred linking [CMakeLists.txt:40]() |
| `tvm_ffi_shared` | Shared Lib | Main runtime library [cmake/Utils/Library.cmake:99]() |
| `tvm_ffi_static` | Static Lib | Archive for static linking [cmake/Utils/Library.cmake:90]() |
| `tvm_ffi_testing`| Shared Lib | Utilities for unit testing (not in main lib) [CMakeLists.txt:164-167]() |

**Sources:** [CMakeLists.txt:40-167](), [cmake/Utils/Library.cmake:89-115]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python_packaging/pyproject.toml](examples/python_packaging/pyproject.toml)
- [examples/python_packaging/src/extension.cc](examples/python_packaging/src/extension.cc)
- [examples/quickstart/CMakeLists.txt](examples/quickstart/CMakeLists.txt)
- [examples/quickstart/README.md](examples/quickstart/README.md)
- [examples/quickstart/compile/add_one_cpu.cc](examples/quickstart/compile/add_one_cpu.cc)
- [examples/quickstart/compile/add_one_cuda.cu](examples/quickstart/compile/add_one_cuda.cu)
- [examples/quickstart/load/load_cpp.cc](examples/quickstart/load/load_cpp.cc)
- [examples/quickstart/load/load_cuda.cc](examples/quickstart/load/load_cuda.cc)
- [examples/quickstart/load/load_paddle.py](examples/quickstart/load/load_paddle.py)
- [examples/quickstart/run_all_cpu.bat](examples/quickstart/run_all_cpu.bat)
- [examples/quickstart/run_all_cuda.sh](examples/quickstart/run_all_cuda.sh)
- [examples/stable_c_abi/CMakeLists.txt](examples/stable_c_abi/CMakeLists.txt)
- [examples/stable_c_abi/README.md](examples/stable_c_abi/README.md)
- [examples/stable_c_abi/raw_compile.sh](examples/stable_c_abi/raw_compile.sh)
- [examples/stable_c_abi/run_all.bat](examples/stable_c_abi/run_all.bat)
- [examples/stable_c_abi/run_all.sh](examples/stable_c_abi/run_all.sh)
- [examples/stable_c_abi/src/add_one_cpu.c](examples/stable_c_abi/src/add_one_cpu.c)

</details>



This page provides practical examples for using TVM-FFI to bridge C++, CUDA, and Python. It covers the fundamental patterns for function registration, object definition, and tensor manipulation across the FFI boundary.

For a deep dive into the underlying mechanics, see [FFI Architecture & Layers](#3.1). For details on the C ABI used in these examples, see [C API Layer](#5.1).

---

## 1. Defining and Exporting Functions

TVM-FFI allows you to export C++ functions to be callable from other languages (like Python) or other shared libraries.

### C++ Typed Function Export
The `TVM_FFI_DLL_EXPORT_TYPED_FUNC` macro is the simplest way to export a C++ function with a stable ABI. It automatically handles argument conversion and error propagation.

```cpp
// File: examples/quickstart/compile/add_one_cpu.cc
#include <tvm/ffi/tvm_ffi.h>

namespace tvm_ffi_example_cpu {
void AddOne(tvm::ffi::TensorView x, tvm::ffi::TensorView y) {
  int64_t n = x.size(0);
  float* x_data = static_cast<float*>(x.data_ptr());
  float* y_data = static_cast<float*>(y.data_ptr());
  for (int64_t i = 0; i < n; ++i) {
    y_data[i] = x_data[i] + 1;
  }
}

// Exports the function as "add_one_cpu"
TVM_FFI_DLL_EXPORT_TYPED_FUNC(add_one_cpu, tvm_ffi_example_cpu::AddOne)
}
```

### Global Function Registration
You can also register functions into a global registry using `GlobalDef`, which makes them discoverable via string keys.

```cpp
// File: examples/python_packaging/src/extension.cc
static int AddOne(int x) { return x + 1; }

TVM_FFI_STATIC_INIT_BLOCK() {
  namespace refl = tvm::ffi::reflection;
  refl::GlobalDef()
      .def("my_ffi_extension.add_one", AddOne);
}
```

**Sources:** [examples/quickstart/compile/add_one_cpu.cc:21-37](), [examples/python_packaging/src/extension.cc:37-45]()

---

## 2. Working with the Object System

TVM-FFI includes a reference-counted object system that supports reflection, allowing C++ objects to be manipulated directly from Python.

### Defining a Custom Object
To define a new object type, inherit from `tvm::ffi::Object` and use the `TVM_FFI_DECLARE_OBJECT_INFO_FINAL` macro.

```cpp
// File: examples/python_packaging/src/extension.cc
class IntPairObj : public ffi::Object {
 public:
  int64_t a;
  int64_t b;

  IntPairObj(int64_t a, int64_t b) : a(a), b(b) {}
  int64_t Sum() const { return a + b; }

  static constexpr bool _type_mutable = true;
  TVM_FFI_DECLARE_OBJECT_INFO_FINAL("my_ffi_extension.IntPair", IntPairObj, ffi::Object);
};

// Register fields and methods for reflection
TVM_FFI_STATIC_INIT_BLOCK() {
  namespace refl = tvm::ffi::reflection;
  refl::ObjectDef<IntPairObj>()
      .def(refl::init<int64_t, int64_t>())
      .def_rw("a", &IntPairObj::a)
      .def_rw("b", &IntPairObj::b)
      .def("sum", &IntPairObj::Sum);
}
```

**Sources:** [examples/python_packaging/src/extension.cc:68-93]()

---

## 3. Tensor Operations and CUDA

TVM-FFI provides `TensorView` for lightweight access to tensor data and metadata. It integrates with CUDA streams via the `TVMFFIEnvGetStream` API.

### CUDA Kernel Execution
This example demonstrates launching a CUDA kernel using the stream managed by the TVM-FFI environment.

```cpp
// File: examples/quickstart/compile/add_one_cuda.cu
void AddOne(tvm::ffi::TensorView x, tvm::ffi::TensorView y) {
  int64_t n = x.size(0);
  float* x_data = static_cast<float*>(x.data_ptr());
  float* y_data = static_cast<float*>(y.data_ptr());
  
  // Get the current stream for the device
  cudaStream_t stream = static_cast<cudaStream_t>(
      TVMFFIEnvGetStream(x.device().device_type, x.device().device_id));
      
  AddOneKernel<<<blocks, threads, 0, stream>>>(x_data, y_data, n);
}
```

**Sources:** [examples/quickstart/compile/add_one_cuda.cu:34-45]()

---

## 4. Loading and Calling Libraries

TVM-FFI supports dynamic loading of shared libraries in both C++ and Python.

### C++ Library Loading
The `ffi::Module` class is used to load shared objects and retrieve functions.

```cpp
// File: examples/quickstart/load/load_cpp.cc
void Run(tvm::ffi::TensorView x, tvm::ffi::TensorView y) {
  // Load the shared library
  ffi::Module mod = ffi::Module::LoadFromFile("build/add_one_cpu.so");
  
  // Look up the exported function
  ffi::Function add_one_cpu = mod->GetFunction("add_one_cpu").value();
  
  // Call the function directly with tensors
  add_one_cpu(x, y);
}
```

### Data Flow: Python to C++ Library
The following diagram illustrates how a Python call reaches a dynamically loaded C++ function in a `.so` file.

```mermaid
graph LR
    subgraph "Python Space"
        PyTensor["torch.Tensor / np.ndarray"]
        PyModule["tvm_ffi.load_module('add_one.so')"]
        PyFunc["PyModule.add_one_cpu(PyTensor)"]
    end

    subgraph "Bridge (Cython/C API)"
        DLPack["DLPack / TVMFFIAny"]
        FuncCall["TVMFFIFunctionCall"]
    end

    subgraph "Native Library (add_one.so)"
        TypedFunc["TVM_FFI_DLL_EXPORT_TYPED_FUNC"]
        CppImpl["tvm_ffi_example_cpu::AddOne"]
    end

    PyTensor --> DLPack
    PyFunc --> FuncCall
    FuncCall --> TypedFunc
    TypedFunc --> CppImpl
```

**Sources:** [examples/quickstart/load/load_cpp.cc:31-38](), [examples/quickstart/load/load_cuda.cc:31-38]()

---

## 5. Stable C ABI Example

For maximum compatibility (e.g., when the compiler version of the library doesn't match the loader), TVM-FFI provides a stable C ABI.

### Implementing a C Kernel
In C, functions follow a specific signature using `TVMFFIAny` arguments and return an integer error code.

```c
// File: examples/stable_c_abi/src/add_one_cpu.c
TVM_FFI_DLL_EXPORT int __tvm_ffi_add_one_cpu(void* handle, const TVMFFIAny* args,
                                             int32_t num_args, TVMFFIAny* result) {
  // Extract DLTensor from Any arguments
  DLTensor* x = (DLTensor*)(args[0].v_ptr);
  DLTensor* y = (DLTensor*)(args[1].v_ptr);

  for (int64_t i = 0; i < x->shape[0]; ++i) {
    ((float*)y->data)[i] = ((float*)x->data)[i] + 1.0f;
  }
  return 0; // Success
}
```

**Sources:** [examples/stable_c_abi/src/add_one_cpu.c:27-53]()

---

## 6. Build and Packaging

TVM-FFI integrates with CMake and `scikit-build-core` for seamless Python packaging.

### Build System Integration
The following diagram shows how the build system entities relate to the generated artifacts.

```mermaid
graph TD
    subgraph "Source Code"
        ExtCC["extension.cc"]
        PyProj["pyproject.toml"]
        CMakeLists["CMakeLists.txt"]
    end

    subgraph "Build Tools"
        SBC["scikit-build-core"]
        CM["CMake"]
    end

    subgraph "Output Artifacts"
        SO["extension.so (Shared Library)"]
        WHL["Python Wheel (.whl)"]
    end

    PyProj -- "configures" --> SBC
    SBC -- "invokes" --> CM
    CMakeLists -- "defines targets" --> CM
    ExtCC -- "compiled by" --> CM
    CM -- "links tvm_ffi::shared" --> SO
    SO -- "packaged into" --> WHL
```

### pyproject.toml Example
```toml
# File: examples/python_packaging/pyproject.toml
[build-system]
requires = ["scikit-build-core>=0.10.0", "apache-tvm-ffi"]
build-backend = "scikit_build_core.build"

[tool.scikit-build]
wheel.packages = ["python/my_ffi_extension"]
cmake.build-type = "Release"
```

**Sources:** [examples/python_packaging/pyproject.toml:37-54](), [examples/quickstart/CMakeLists.txt:48-64](), [examples/stable_c_abi/CMakeLists.txt:45-61]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/any.h](include/tvm/ffi/any.h)
- [include/tvm/ffi/c_api.h](include/tvm/ffi/c_api.h)
- [include/tvm/ffi/function.h](include/tvm/ffi/function.h)
- [include/tvm/ffi/object.h](include/tvm/ffi/object.h)
- [include/tvm/ffi/string.h](include/tvm/ffi/string.h)
- [include/tvm/ffi/type_traits.h](include/tvm/ffi/type_traits.h)
- [rust/tvm-ffi-sys/src/c_api.rs](rust/tvm-ffi-sys/src/c_api.rs)
- [src/ffi/container.cc](src/ffi/container.cc)
- [src/ffi/object.cc](src/ffi/object.cc)
- [tests/cpp/test_function.cc](tests/cpp/test_function.cc)
- [tests/cpp/test_object.cc](tests/cpp/test_object.cc)
- [tests/cpp/test_reflection.cc](tests/cpp/test_reflection.cc)
- [tests/cpp/test_string.cc](tests/cpp/test_string.cc)
- [tests/cpp/testing_object.h](tests/cpp/testing_object.h)
- [tests/python/test_string.py](tests/python/test_string.py)

</details>



## Purpose and Scope

This page introduces the fundamental concepts underlying TVM-FFI's design and operation. It provides an overview of the multi-layered architecture, the type system, object lifecycle management, and data representation strategies that enable efficient foreign function interface (FFI) operations between Python, C, and C++.

For detailed information about specific aspects:
- FFI architecture and layer interactions: see [FFI Architecture & Layers](#3.1)
- Type registration and reflection: see [Type System & Registration](#3.2)
- Reference counting and smart pointers: see [Object Lifecycle & Memory Management](#3.3)

## The FFI Boundary

TVM-FFI enables interoperability between Python and C++/C code through a carefully designed boundary layer. The core challenge is to safely marshal data structures and function calls across language boundaries while maintaining efficiency and type safety.

Title: FFI Boundary and Object Mapping
```mermaid
graph TB
    subgraph "Python_Space"
        PyObjects["Python Objects<br/>(PyObject*)"]
        PyAPI["Python API Functions"]
    end
    
    subgraph "FFI_Boundary"
        TVMFFIAny["TVMFFIAny<br/>16-byte union type"]
        TVMFFIObject["TVMFFIObject<br/>Reference-counted header"]
    end
    
    subgraph "CPP_Space"
        ObjectRef["ObjectRef<br/>Smart reference wrapper"]
        Object["Object<br/>Base class with header_"]
        ObjectPtr["ObjectPtr[T]<br/>Strong reference"]
    end
    
    PyObjects -->|"Conversion"| TVMFFIAny
    TVMFFIAny -->|"Type dispatch"| ObjectRef
    ObjectRef -->|"Wraps"| ObjectPtr
    ObjectPtr -->|"Points to"| Object
    Object -->|"Inherits from"| TVMFFIObject
    
    PyAPI -->|"Calls via Cython"| TVMFFIAny
    TVMFFIAny -->|"Safe function calls"| ObjectRef
```
Sources: [include/tvm/ffi/c_api.h:257-302](), [include/tvm/ffi/object.h:163-220]()

### Universal Type Representation

At the heart of the FFI boundary is `TVMFFIAny`, a 16-byte structure that can represent any value crossing the FFI:

| Field | Size | Purpose |
|-------|------|---------|
| `type_index` | 4 bytes | Runtime type identifier (see `TVMFFITypeIndex`) |
| `zero_padding` / `small_str_len` | 4 bytes | Padding for alignment, or small string length |
| Value union | 8 bytes | Holds `v_int64`, `v_float64`, `v_obj`, `v_device`, or small byte arrays |

The type index determines how to interpret the 8-byte value field. This design allows efficient on-stack storage for small values while supporting arbitrary heap-allocated objects through pointers.

Sources: [include/tvm/ffi/c_api.h:257-302]()

## Type Index System

Every value in TVM-FFI has a runtime type index that identifies its type. Type indices fall into several categories defined in the `TVMFFITypeIndex` enum.

Title: Type Index Categories
```mermaid
graph LR
    subgraph "Type_Index_Space"
        POD["POD Types<br/>[0, 64)<br/>kTVMFFINone=0<br/>kTVMFFIInt=1<br/>kTVMFFIFloat=3"]
        Static["Static Object Types<br/>[64, 128)<br/>kTVMFFIObject=64<br/>kTVMFFIStr=65<br/>kTVMFFIFunction=68<br/>kTVMFFITensor=70"]
        Dynamic["Dynamic Object Types<br/>[128, ∞)<br/>User-defined types<br/>Allocated at runtime"]
    end
    
    POD -->|"Compile-time fixed"| Static
    Static -->|"Can extend"| Dynamic
```
Sources: [include/tvm/ffi/c_api.h:84-192]()

### Type Categories

1. **Plain Old Data (POD) Types** (`[0, kTVMFFIStaticObjectBegin)`):
   - `kTVMFFINone` (0): Null/None value [include/tvm/ffi/c_api.h:105-106]()
   - `kTVMFFIInt` (1): 64-bit integer [include/tvm/ffi/c_api.h:107-108]()
   - `kTVMFFIBool` (2): Boolean value [include/tvm/ffi/c_api.h:109-110]()
   - `kTVMFFIFloat` (3): 64-bit floating point [include/tvm/ffi/c_api.h:111-112]()
   - `kTVMFFIDevice` (6): DLPack device descriptor [include/tvm/ffi/c_api.h:117-118]()
   - `kTVMFFISmallStr` (11): Small string (≤7 bytes) stored inline [include/tvm/ffi/c_api.h:127-128]()

2. **Static Object Types** (`[kTVMFFIStaticObjectBegin, kTVMFFIDynObjectBegin)`):
   - Pre-allocated indices for built-in object types.
   - `kTVMFFIObject` (64): Base object type [include/tvm/ffi/c_api.h:133-137]()
   - `kTVMFFIStr` (65): String object [include/tvm/ffi/c_api.h:138-141]()
   - `kTVMFFIFunction` (68): Function object [include/tvm/ffi/c_api.h:148-149]()
   - `kTVMFFITensor` (70): Tensor object [include/tvm/ffi/c_api.h:154-157]()
   - `kTVMFFIArray` (71): Array container [include/tvm/ffi/c_api.h:158-159]()

3. **Dynamic Object Types** (`[kTVMFFIDynObjectBegin, ∞)`):
   - Allocated at runtime for user-defined types.
   - Type index assigned via `GetOrAllocTypeIndex` in the `TypeTable`. [src/ffi/object.cc:122-124]()

Sources: [include/tvm/ffi/c_api.h:84-192](), [src/ffi/object.cc:122-186]()

## Type Registration and Hierarchy

Types are registered in a global `TypeTable` that maintains metadata about each type including its type key (string identifier), parent type, and reflection information.

Title: Type Registration Hierarchy
```mermaid
graph TB
    subgraph "TypeTable_Global_Registry"
        TypeKey["Type Key String<br/>e.g., 'ffi.Object'<br/>'test.Int'"]
        TypeIndex["Type Index<br/>Runtime integer ID"]
        TypeInfo["TVMFFITypeInfo Structure<br/>- type_key<br/>- type_depth<br/>- type_ancestors[]<br/>- num_fields<br/>- fields[]<br/>- methods[]"]
    end
    
    subgraph "Type_Hierarchy_Example"
        Object["Object<br/>index=64, depth=0"]
        TNumber["TNumberObj<br/>index=dynamic, depth=1"]
        TInt["TIntObj<br/>index=dynamic, depth=2"]
        TFloat["TFloatObj<br/>index=dynamic, depth=2"]
    end
    
    TypeKey -->|"Maps to"| TypeIndex
    TypeIndex -->|"Indexes into"| TypeInfo
    
    Object -->|"Parent"| TNumber
    TNumber -->|"Parent"| TInt
    TNumber -->|"Parent"| TFloat
    
    TypeInfo -->|"Describes hierarchy"| Object
```
Sources: [src/ffi/object.cc:60-116](), [include/tvm/ffi/c_api.h:943-980]()

### Type Depth and Ancestors

Each type stores its depth in the inheritance hierarchy and an array of ancestor types. This enables efficient runtime type checking via the `TVMFFITypeInfo` structure. [include/tvm/ffi/c_api.h:943-980]()

In `TypeTable::Entry`, ancestors are copied from the parent and the parent itself is added as the last ancestor. [src/ffi/object.cc:91-101]() This allows O(1) type checking by verifying if a target type's index appears at the correct depth in the object's ancestor list.

Sources: [src/ffi/object.cc:63-116](), [include/tvm/ffi/c_api.h:943-980]()

## Object System Architecture

All heap-allocated objects in TVM-FFI inherit from the `Object` base class, which provides intrusive reference counting and runtime type information.

Title: Object Model and Lifecycle
```mermaid
graph TB
    subgraph "CPP_Object_Model"
        Object["Object<br/>- header_: TVMFFIObject<br/>- type_index()<br/>- use_count()"]
        CustomObj["CustomObj : Object<br/>- custom fields<br/>- _type_key<br/>- _type_index"]
    end
    
    subgraph "Smart_Pointer_Wrappers"
        ObjectPtr["ObjectPtr[T]<br/>Strong reference<br/>Calls IncRef/DecRef"]
        WeakObjectPtr["WeakObjectPtr[T]<br/>Weak reference<br/>Can expire"]
        ObjectRef["ObjectRef<br/>Base wrapper class<br/>data_: ObjectPtr[Object]"]
    end
    
    subgraph "Reference_Counting"
        Header["TVMFFIObject header_<br/>- combined_ref_count: uint64_t<br/>  [0:31] strong count<br/>  [32:63] weak count<br/>- type_index: int32_t<br/>- deleter: function pointer"]
    end
    
    Object -->|"Contains"| Header
    CustomObj -->|"Inherits"| Object
    ObjectPtr -->|"Manages"| Object
    WeakObjectPtr -->|"Observes"| Object
    ObjectRef -->|"Wraps"| ObjectPtr
    Header -->|"Atomic operations"| ObjectPtr
```
Sources: [include/tvm/ffi/object.h:163-220](), [include/tvm/ffi/c_api.h:203-249]()

### Object Header Structure

Every object begins with a `TVMFFIObject` header that contains all the metadata needed for lifecycle management:

| Field | Type | Purpose |
|-------|------|---------|
| `combined_ref_count` | `uint64_t` | Combined strong (lower 32 bits) and weak (upper 32 bits) reference counts [include/tvm/ffi/object.h:141-147]() |
| `type_index` | `int32_t` | Runtime type identifier [include/tvm/ffi/c_api.h:239-240]() |
| `deleter` | Function pointer | Called when reference counts reach zero [include/tvm/ffi/c_api.h:244-245]() |

The combined reference count enables atomic operations on both counts simultaneously, which is critical for the weak pointer promotion algorithm. [include/tvm/ffi/object.h:141-147]()

Sources: [include/tvm/ffi/c_api.h:232-249](), [include/tvm/ffi/object.h:141-147]()

## Memory Management Model

TVM-FFI uses intrusive reference counting with support for both strong and weak references.

Title: Reference Counting State Transitions
```mermaid
stateDiagram-v2
    [*] --> Created: make_object[T]()
    Created --> StrongRef: strong_count=1, weak_count=1
    
    StrongRef --> StrongRef: IncRef / DecRef
    StrongRef --> WeakOnly: DecRef (strong to 0)
    StrongRef --> Deleted: DecRef (both to 0)
    
    WeakOnly --> WeakOnly: IncWeakRef / DecWeakRef
    WeakOnly --> MemoryFreed: DecWeakRef (weak to 0)
    WeakOnly --> StrongRef: TryPromoteWeakPtr (success)
    
    Deleted --> MemoryFreed: DecWeakRef (weak to 0)
    MemoryFreed --> [*]
    
    note right of WeakOnly
        Strong deleter called
        Object destroyed but
        memory block retained
    end note
    
    note right of MemoryFreed
        Weak deleter called
        Memory block freed
    end note
```
Sources: [include/tvm/ffi/c_api.h:201-225](), logic inferred from `TVMFFIObjectDeleterFlagBitMask`

### Two-Phase Deletion

When an object's strong reference count reaches zero:

1. **Strong Deletion Phase**: The object's destructor is called via the strong deleter flag (`kTVMFFIObjectDeleterFlagBitMaskStrong`). This destroys the object's contents but does not free the memory block. [include/tvm/ffi/c_api.h:209-210]()

2. **Weak Deletion Phase**: When the weak reference count subsequently reaches zero, the weak deleter flag (`kTVMFFIObjectDeleterFlagBitMaskWeak`) triggers memory deallocation. [include/tvm/ffi/c_api.h:211-212]()

Sources: [include/tvm/ffi/c_api.h:201-225]()

## Data Flow Across the FFI Boundary

When a function call crosses the FFI boundary, arguments and return values are converted through `TVMFFIAny` and `AnyView`.

Title: FFI Function Call Sequence
```mermaid
sequenceDiagram
    participant Python as Python Layer
    participant Setter as TVMFFIPyArgSetter
    participant Any as TVMFFIAny
    participant C_API as TVMFFIFunctionCall
    participant Traits as TypeTraits[T]
    participant Cpp as C++ Implementation
    
    Python->>Setter: Python object
    Setter->>Any: Convert to TVMFFIAny
    Note over Any: type_index + value union
    
    Python->>C_API: Call with args[]
    C_API->>Traits: TryCastFromAnyView
    Traits->>Cpp: Reconstructed C++ type
    Cpp->>Cpp: Function execution
    Cpp->>Traits: Result T
    Traits->>Any: MoveToAny
    Any->>Python: Return to Python
```
Sources: [include/tvm/ffi/type_traits.h:42-67](), [include/tvm/ffi/function.h:113-149]()

### Type Dispatch Mechanism

The conversion from `TVMFFIAny` to concrete C++ types is handled by `TypeTraits<T>` specializations. Each type provides:

- `CopyToAnyView`: Convert a value T to `AnyView`. [include/tvm/ffi/type_traits.h:46-46]()
- `TryCastFromAnyView`: Convert an `AnyView` to a T, applying type conversion if necessary. [include/tvm/ffi/type_traits.h:51-51]()
- `CheckAnyStrict`: Check if an `Any` stores a result of `CopyToAnyView` of current T. [include/tvm/ffi/type_traits.h:48-48]()

Sources: [include/tvm/ffi/type_traits.h:42-114]()

## Reflection and Metadata

Types can register reflection metadata that enables runtime introspection, serialization, and dynamic property access.

| Metadata Type | Code Entity | Purpose |
|---------------|-------------|---------|
| Fields | `TVMFFIFieldInfo` | Field name, offset, flags, and default values. [include/tvm/ffi/c_api.h:721-744]() |
| Methods | `TVMFFIMethodInfo` | Method name, function handle, and docstrings. [include/tvm/ffi/c_api.h:764-783]() |
| Type Metadata | `TVMFFITypeMetadata` | Size, alignment, and structural equality/hash kinds. [include/tvm/ffi/c_api.h:925-941]() |

The reflection system enables Python to dynamically access C++ object fields via `FieldGetter` and `FieldSetter` without manual binding code. [tests/cpp/test_reflection.cc:89-104]()

Sources: [include/tvm/ffi/c_api.h:694-941](), [src/ffi/object.cc:196-271]()

### Example: Field Registration

In C++, types use `ObjectDef` to register their structure:

```cpp
refl::ObjectDef<TIntObj>()
    .def_ro("value", &TIntObj::value)  // Read-only field
    .def_static("static_add", &TInt::StaticAdd, "static add method");
```
Sources: [tests/cpp/testing_object.h:92-94]()

This registration populates the `TVMFFITypeInfo` fields and methods arrays, allowing the FFI to discover these properties at runtime. [src/ffi/object.cc:196-271]()

## Summary

The core concepts of TVM-FFI revolve around:

1. **Universal Representation**: `TVMFFIAny` acts as the standard exchange format.
2. **Global Type Registry**: `TypeTable` manages the hierarchy and reflection data.
3. **Intrusive Memory Management**: `TVMFFIObject` provides atomic reference counting for shared ownership.
4. **Extensible Reflection**: Automatic binding of fields and methods via metadata registration.

For details, see [FFI Architecture & Layers](#3.1), [Type System & Registration](#3.2), and [Object Lifecycle & Memory Management](#3.3).

---

# Page: FFI Architecture & Layers

# FFI Architecture & Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/base_details.h](include/tvm/ffi/base_details.h)
- [include/tvm/ffi/c_api.h](include/tvm/ffi/c_api.h)
- [include/tvm/ffi/function_details.h](include/tvm/ffi/function_details.h)
- [include/tvm/ffi/rvalue_ref.h](include/tvm/ffi/rvalue_ref.h)
- [src/ffi/object.cc](src/ffi/object.cc)

</details>



## Purpose and Scope

This document describes the multi-layer architecture of TVM-FFI, explaining how the Foreign Function Interface bridges Python, C, and C++ code. It covers the responsibilities of each layer, the data structures used for inter-layer communication, and the flow of function calls through the system. For information about object lifecycle and reference counting, see [Object Lifecycle & Memory Management](). For the runtime type system, see [Type System & Registration](). For Python-specific usage patterns, see [Functions & Calling Convention]().

**Sources:** [include/tvm/ffi/c_api.h:1-100]()

## Architectural Overview

TVM-FFI employs a multi-layer architecture to enable cross-language interoperability while maintaining a stable C ABI. Each layer has distinct responsibilities and uses specific data structures for communication.

```mermaid
graph TB
    subgraph UserLayer["User Layer"]
        PyUser["Python User Code<br/>import tvm_ffi"]
        CppUser["C++ User Code<br/>#include &lt;tvm/ffi/...&gt;"]
        RustUser["Rust Bindings<br/>via C API"]
    end
    
    subgraph PythonAPILayer["Python API Layer"]
        PyInit["__init__.py<br/>Public API exports"]
        PyModules["High-level modules:<br/>registry.py, _convert.py<br/>module.py, stream.py"]
    end
    
    subgraph CythonBridge["Cython Bridge Layer"]
        FunctionPxi["function.pxi<br/>TVMFFIPyArgSetterFactory_<br/>Function.__call__"]
        ObjectPxi["object.pxi<br/>Object lifecycle"]
        TensorPxi["tensor.pxi<br/>DLPack conversion"]
        BasePxi["base.pxi<br/>C struct bindings"]
        PythonHelpers["tvm_ffi_python_helpers.h<br/>TVMFFIPyCallManager<br/>TVMFFIPyArgSetter"]
    end
    
    subgraph CAPILayer["C API Layer (Stable ABI)"]
        CAPI["c_api.h<br/>TVMFFIAny<br/>TVMFFIObject<br/>TVMFFIFunctionCall"]
        EnvAPI["c_env_api.h<br/>TVMFFIEnvSetStream<br/>TVMFFIEnvGetStream"]
    end
    
    subgraph CppCore["C++ Core Implementation"]
        ObjectCC["object.cc<br/>TypeTable<br/>OpaqueObjectImpl"]
        FunctionCC["function.cc<br/>Function registry"]
        ContainerCC["Container implementations<br/>Map, Array, Tensor"]
    end
    
    PyUser --> PyInit
    CppUser --> CppCore
    RustUser --> CAPILayer
    
    PyInit --> PyModules
    PyModules --> CythonBridge
    
    FunctionPxi --> PythonHelpers
    ObjectPxi --> BasePxi
    TensorPxi --> BasePxi
    
    PythonHelpers --> CAPI
    BasePxi --> CAPI
    
    CAPI --> ObjectCC
    EnvAPI --> ObjectCC
    CAPI --> FunctionCC
    CAPI --> ContainerCC
```

**Sources:** [include/tvm/ffi/c_api.h:24-100](), [src/ffi/object.cc:1-48]()

## Layer 1: User Layer

The user layer represents the entry points where developers interact with TVM-FFI. There are three primary user interfaces:

| Interface | Entry Point | Use Case |
|-----------|-------------|----------|
| Python | `import tvm_ffi` | Python applications and scripting |
| C++ | `#include <tvm/ffi/...>` | Native extensions and performance-critical code |
| Rust (via C) | C API bindings | Rust applications needing FFI functionality |

**Sources:** [include/tvm/ffi/c_api.h:1-100]()

## Layer 2: Python API Layer

### High-Level Python API

The Python API layer provides Pythonic interfaces to FFI functionality. The `__init__.py` module serves as the primary entry point and aggregates exports from multiple submodules. It handles optional imports like PyTorch to avoid symbol conflicts and provides a unified namespace for users.

### Core Data Types

The Python API exposes several core types that wrap FFI objects, including `Object`, `Function`, `Tensor`, `Array`, `Map`, `Device`, and `dtype`.

## Layer 3: Cython Bridge Layer

### Function Call Dispatcher

The Cython bridge is the performance-critical layer that converts between Python objects and C representations. The core of this layer is `TVMFFIPyArgSetterFactory_`, which creates type-specific converters.

```mermaid
graph TB
    FuncCall["Function.__call__(*args)"]
    PyFuncCall["TVMFFIPyFuncCall"]
    CallManager["TVMFFIPyCallManager<br/>Thread-local dispatcher"]
    Factory["TVMFFIPyArgSetterFactory_<br/>Type dispatch factory"]
    
    subgraph Setters["Type-Specific Setters"]
        SetterInt["TVMFFIPyArgSetterInt_"]
        SetterFloat["TVMFFIPyArgSetterFloat_"]
        SetterObject["TVMFFIPyArgSetterObject_"]
        SetterTensor["TVMFFIPyArgSetterTensor_"]
        SetterDLPack["TVMFFIPyArgSetterDLPackExchangeAPI_"]
        SetterTorch["TVMFFIPyArgSetterTorchFallback_"]
        SetterStr["TVMFFIPyArgSetterStr_"]
        SetterFallback["TVMFFIPyArgSetterFallback_"]
    end
    
    DispatchMap["dispatch_map_<br/>PyTypeObject* → TVMFFIPyArgSetter<br/>Cached for performance"]
    
    PackedArgs["TVMFFIAny[num_args]<br/>Converted arguments"]
    
    CAPICall["TVMFFIFunctionCall"]
    
    FuncCall --> PyFuncCall
    PyFuncCall --> CallManager
    CallManager --> Factory
    
    Factory --> DispatchMap
    DispatchMap -.cached.-> Setters
    Factory -.create new.-> Setters
    
    Setters --> PackedArgs
    PackedArgs --> CAPICall
```

### Argument Conversion Pipeline

The argument conversion follows a specific order of checks to handle Python objects efficiently:

1. **Native FFI types**: `None` (`kTVMFFINone`), `Tensor` (`kTVMFFITensor`), `Object` (`kTVMFFIObject`), and `RValueRef` (`kTVMFFIObjectRValueRef`).
2. **Protocol-based conversion**: `__tvm_ffi_object__`, `__c_dlpack_exchange_api__`, `__cuda_stream__`, and `__dlpack__`.
3. **Python primitives**: `bool` (`kTVMFFIBool`), `int` (`kTVMFFIInt`), `float` (`kTVMFFIFloat`), `str` (`kTVMFFISmallStr`/`kTVMFFIStr`), and `bytes` (`kTVMFFISmallBytes`/`kTVMFFIBytes`).
4. **Collections**: `tuple`/`list` (`kTVMFFIArray`) and `dict` (`kTVMFFIMap`).
5. **Fallback**: `callable` (`kTVMFFIFunction`) and others (`kTVMFFIOpaquePyObject`).

**Sources:** [include/tvm/ffi/c_api.h:97-179](), [include/tvm/ffi/rvalue_ref.h:95-101]()

### Call Context Management

`TVMFFIPyCallManager` maintains thread-local state for function calls, including a `CallStack` for argument storage, a `dispatch_map_` for caching type setters, and a `temp_stack_` to avoid heap allocations.

## Layer 4: C API Layer (Stable ABI)

### Core Data Structures

The C API layer defines a stable ABI using pure C structures.

#### TVMFFIAny

`TVMFFIAny` is the universal value container used for all FFI communication:

```c
typedef struct {
  int32_t type_index;      // Runtime type identifier
  uint32_t zero_padding;   // Must be zero (or small_str_len)
  union {
    int64_t v_int64;       // Integer values
    double v_float64;      // Float values
    void* v_ptr;           // Opaque pointers
    TVMFFIObject* v_obj;   // Object references
    DLDataType v_dtype;    // Data types
    DLDevice v_device;     // Device descriptors
    char v_bytes[8];       // Small strings/bytes (up to 7 bytes)
  };
} TVMFFIAny;
```

**Sources:** [include/tvm/ffi/c_api.h:252-302]()

#### TVMFFIObject

All heap-allocated objects share a common header:

```c
typedef struct {
  uint64_t combined_ref_count;  // [31:0]=strong, [63:32]=weak
  int32_t type_index;           // Runtime type identifier
  uint32_t __padding;           // Alignment padding
  void (*deleter)(void* self, int flags);  // Destructor callback
} TVMFFIObject;
```

**Sources:** [include/tvm/ffi/c_api.h:203-249]()

### Type Index System

The type index system provides a runtime type hierarchy:

| Range | Category | Description |
|-------|----------|-------------|
| -1 | `kTVMFFIAny` | Meta-type for annotations [include/tvm/ffi/c_api.h:97]() |
| 0-63 | POD types | On-stack primitives: `None`, `Int`, `Float`, `Bool`, etc. [include/tvm/ffi/c_api.h:106-131]() |
| 64-127 | Static objects | Predefined objects: `Object`, `Str`, `Function`, `Tensor`, etc. [include/tvm/ffi/c_api.h:137-163]() |
| 128+ | Dynamic objects | Runtime-allocated indices [include/tvm/ffi/c_api.h:186]() |

**Sources:** [include/tvm/ffi/c_api.h:84-192]()

### Function Calling Convention

The C API uses a uniform calling convention: `TVMFFISafeCallType`. It returns `0` for success, `-1` for errors stored in TLS, and `-2` for frontend errors.

**Sources:** [include/tvm/ffi/c_api.h:380-412]()

## Layer 5: C++ Core Implementation

### TypeTable

The `TypeTable` class manages the global type registry and reflection metadata.

```mermaid
graph TB
    TypeKey["Type key string<br/>e.g. 'testing.TInt'"]
    TypeIndex["Type index integer<br/>Runtime identifier"]
    
    subgraph TypeTableEntry["TypeTable::Entry"]
        EntryData["type_key_data: String<br/>type_ancestors_data: vector<br/>type_fields_data: vector<br/>type_methods_data: vector"]
        TypeInfo["TypeInfo header:<br/>type_index<br/>type_depth<br/>type_ancestors*<br/>fields*<br/>methods*"]
    end
    
    KeyToIndex["type_key2index_<br/>Map<String, int64_t>"]
    TypeArray["type_table_<br/>vector<unique_ptr<Entry>>"]
    
    TypeKey --> KeyToIndex
    KeyToIndex --> TypeIndex
    TypeIndex --> TypeArray
    TypeArray --> TypeTableEntry
    
    EntryData -.provides storage.-> TypeInfo
```

**Sources:** [src/ffi/object.cc:60-116](), [src/ffi/object.cc:122-225]()

### Object Creation and Lifecycle

Objects are created via `make_object` and managed via intrusive reference counting. The implementation handles memory allocation, C++ construction, type assignment, and a two-phase deletion process (strong vs weak counts).

**Sources:** [src/ffi/object.cc:408-460]()

## Performance Optimizations

### Small String Optimization

Strings and bytes up to 7 bytes are stored directly in `TVMFFIAny.v_bytes` to avoid heap allocations.

**Sources:** [include/tvm/ffi/c_api.h:266-296]()

### RValue Reference Support

`RValueRef<T>` allows the FFI to leverage move semantics for parameters, particularly useful for copy-on-write scenarios in containers like `Array`.

**Sources:** [include/tvm/ffi/rvalue_ref.h:37-68](), [include/tvm/ffi/rvalue_ref.h:95-101]()

### Static Initialization

TVM-FFI uses `TVM_FFI_STATIC_INIT_BLOCK` to perform registration tasks during library loading, ensuring that functions and types are available before the first call.

**Sources:** [include/tvm/ffi/base_details.h:92-121]()

---

# Page: Type System & Registration

# Type System & Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/c_api.h](include/tvm/ffi/c_api.h)
- [include/tvm/ffi/object.h](include/tvm/ffi/object.h)
- [include/tvm/ffi/reflection/accessor.h](include/tvm/ffi/reflection/accessor.h)
- [include/tvm/ffi/reflection/registry.h](include/tvm/ffi/reflection/registry.h)
- [include/tvm/ffi/type_traits.h](include/tvm/ffi/type_traits.h)
- [python/tvm_ffi/core.pyi](python/tvm_ffi/core.pyi)
- [python/tvm_ffi/cython/core.pyx](python/tvm_ffi/cython/core.pyx)
- [python/tvm_ffi/cython/object.pxi](python/tvm_ffi/cython/object.pxi)
- [rust/tvm-ffi-sys/src/c_api.rs](rust/tvm-ffi-sys/src/c_api.rs)
- [src/ffi/container.cc](src/ffi/container.cc)
- [src/ffi/extra/dataclass.cc](src/ffi/extra/dataclass.cc)
- [src/ffi/object.cc](src/ffi/object.cc)
- [tests/cpp/test_object.cc](tests/cpp/test_object.cc)
- [tests/cpp/test_reflection.cc](tests/cpp/test_reflection.cc)
- [tests/cpp/testing_object.h](tests/cpp/testing_object.h)
- [tests/python/test_object.py](tests/python/test_object.py)

</details>



## Purpose and Scope

This page describes TVM-FFI's runtime type system, which enables cross-language type identification, reflection, and dynamic dispatch. The system maintains a global registry (`TypeTable`) that maps type keys (strings like `"testing.TInt"`) to numeric type indices, stores inheritance hierarchies, and provides reflection metadata (fields, methods, documentation).

For information about object lifecycle and memory management, see [Object Lifecycle & Memory Management](#3.3). For C++ API usage of objects, see [Object System in C++](#5.2). For Python API usage, see [Object System](#4.2).

---

## Type Indices: Runtime Type Identification

Every FFI object has a runtime type identified by a 32-bit `type_index` stored in its header. Type indices fall into three categories:

| Category | Range | Description | Examples |
|----------|-------|-------------|----------|
| **POD/Special** | `[0, 64)` | On-stack primitive types | `kTVMFFIInt=1`, `kTVMFFIFloat=3`, `kTVMFFIBool=2` |
| **Static Objects** | `[64, 128)` | Statically allocated builtin object types | `kTVMFFIStr=65`, `kTVMFFIFunction=68`, `kTVMFFITensor=70` |
| **Dynamic Objects** | `[128, ∞)` | Runtime-allocated user-defined types | Allocated by `TypeTable::GetOrAllocTypeIndex` |

**POD Type Indices** (Non-object types)

```mermaid
graph LR
    subgraph "POD Type Indices (0-63)"
        None["kTVMFFINone=0"]
        Int["kTVMFFIInt=1"]
        Bool["kTVMFFIBool=2"]
        Float["kTVMFFIFloat=3"]
        OpaquePtr["kTVMFFIOpaquePtr=4"]
        DataType["kTVMFFIDataType=5"]
        Device["kTVMFFIDevice=6"]
        DLTensorPtr["kTVMFFIDLTensorPtr=7"]
        RawStr["kTVMFFIRawStr=8"]
        SmallStr["kTVMFFISmallStr=11"]
        SmallBytes["kTVMFFISmallBytes=12"]
    end
    
    subgraph "Static Object Indices (64-127)"
        Object["kTVMFFIObject=64"]
        Str["kTVMFFIStr=65"]
        Bytes["kTVMFFIBytes=66"]
        Function["kTVMFFIFunction=68"]
        Tensor["kTVMFFITensor=70"]
        Array["kTVMFFIArray=71"]
        Map["kTVMFFIMap=72"]
    end
    
    subgraph "Dynamic Object Indices (128+)"
        DynBegin["kTVMFFIDynObjectBegin=128"]
        UserType1["User-defined types..."]
    end
    
    Object --> Str
    Object --> Bytes
    Object --> Function
    Object --> Tensor
    Object --> Array
    Object --> Map
```

**Sources:** [include/tvm/ffi/c_api.h:86-186]()

---

## Type Keys: String-Based Type Identification

Each type has a unique **type key** string (e.g., `"testing.TInt"`, `"ffi.Array"`) that serves as its canonical identifier. The `TypeTable` maintains a bidirectional mapping between type keys and type indices.

**Type Key to Index Conversion:**

```mermaid
graph LR
    TypeKey["Type Key String<br/>'testing.TInt'"]
    CFunc["TVMFFITypeKeyToIndex()"]
    TypeTable["TypeTable::Global()<br/>type_key2index_: Map&lt;String, int64_t&gt;"]
    TypeIndex["Type Index<br/>e.g., 130"]
    
    TypeKey --> CFunc
    CFunc --> TypeTable
    TypeTable --> TypeIndex
    
    TypeKey2["'ffi.String'"] --> TypeTable
    TypeTable --> StaticIndex["Static Index: 65<br/>(kTVMFFIStr)"]
```

**API Functions:**
- C API: `TVMFFITypeKeyToIndex(const TVMFFIByteArray* type_key, int32_t* out_tindex)` [include/tvm/ffi/c_api.h:493-494]()
- C++ Implementation: `TypeTable::GetOrAllocTypeIndex()` [src/ffi/object.cc:122-128]()
- Python: `_object_type_key_to_index(type_key)` [python/tvm_ffi/core.pyi:75-75]()

**Sources:** [include/tvm/ffi/c_api.h:493-494](), [src/ffi/object.cc:122-128](), [python/tvm_ffi/core.pyi:75-75]()

---

## TypeTable: Central Type Registry

The `TypeTable` class is a global singleton that manages all type information at runtime. It is **not thread-safe** by design—type registration is expected during initialization or module loading, while queries are thread-safe since they only read immutable data.

**TypeTable Architecture:**

```mermaid
graph TB
    subgraph "TypeTable Singleton"
        TypeCounter["type_counter_: int64_t<br/>Next available index"]
        TypeTableVec["type_table_: vector&lt;unique_ptr&lt;Entry&gt;&gt;<br/>Indexed by type_index"]
        TypeKeyMap["type_key2index_: Map&lt;String, int64_t&gt;<br/>String to index lookup"]
        AttrColumns["type_attr_columns_: vector&lt;TypeAttrColumnData&gt;<br/>Extra type attributes"]
    end
    
    subgraph "TypeTable::Entry extends TypeInfo"
        TypeIndex["type_index: int32_t"]
        TypeDepth["type_depth: int32_t"]
        TypeKey["type_key: TVMFFIByteArray"]
        TypeAncestors["type_ancestors: const TVMFFITypeInfo**"]
        NumSlots["num_slots: int32_t<br/>Reserved slots for children"]
        AllocatedSlots["allocated_slots: int32_t<br/>Used child slots"]
        FieldsData["type_fields_data: vector&lt;TVMFFIFieldInfo&gt;"]
        MethodsData["type_methods_data: vector&lt;TVMFFIMethodInfo&gt;"]
    end
    
    TypeTableVec --> TypeIndex
    TypeKeyMap --> TypeIndex
    
    GetOrAllocTypeIndex["GetOrAllocTypeIndex()<br/>Allocate new type index"]
    RegisterTypeField["RegisterTypeField()<br/>Add field metadata"]
    RegisterTypeMethod["RegisterTypeMethod()<br/>Add method metadata"]
    
    GetOrAllocTypeIndex --> TypeTableVec
    RegisterTypeField --> FieldsData
    RegisterTypeMethod --> MethodsData
```

**Sources:** [src/ffi/object.cc:60-116](), [src/ffi/object.cc:122-185]()

---

## Type Allocation and Slot Reservation

The `TypeTable` uses a hierarchical slot allocation strategy to enable fast subtype checking. Each type reserves a contiguous range of indices `[index, index + num_slots)` for itself and its descendants.

**Slot Allocation Strategy:**

```mermaid
graph TB
    subgraph "Type Index Space"
        Object["Object<br/>index=64<br/>num_slots=64"]
        String["String<br/>index=65<br/>num_slots=1"]
        Function["Function<br/>index=68<br/>num_slots=1"]
        Array["Array<br/>index=71<br/>num_slots=1"]
        
        DynBegin["Dynamic Types Start<br/>index=128"]
        
        Parent["ParentType<br/>index=130<br/>num_slots=10"]
        Child1["ChildA<br/>index=131<br/>num_slots=4"]
        Child2["ChildB<br/>index=135<br/>num_slots=3"]
        GrandChild["GrandChildA1<br/>index=132<br/>num_slots=1"]
        
        Overflow["Overflow Types<br/>index=150+"]
    end
    
    Object --> String
    Object --> Function
    Object --> Array
    
    Parent --> Child1
    Parent --> Child2
    Child1 --> GrandChild
    
    Parent -.->|"If parent.num_slots exceeded"| Overflow
```

**Allocation Algorithm:** [src/ffi/object.cc:140-171]()

1. **Static Allocation**: If `static_type_index >= 0`, use that exact index.
2. **Parent Pool Allocation**: Try to allocate from parent's reserved `num_slots`.
3. **Overflow Allocation**: If parent's pool is full and `child_slots_can_overflow=true`, allocate from end of table.

**Subtype Checking**: Because child indices fall within `[parent_index, parent_index + parent_num_slots)`, checking if type A is a subtype of type B is a simple range check.

**Sources:** [src/ffi/object.cc:140-171]()

---

## TVMFFITypeInfo: Reflection Metadata Structure

`TVMFFITypeInfo` is the C struct that stores all reflection metadata for a type. It's exposed through the C API and populated during type registration.

**TVMFFITypeInfo Structure:**

```c
struct TVMFFITypeInfo {
  int32_t type_index;              // Runtime type identifier
  int32_t type_depth;              // Depth in inheritance tree (Object=0)
  TVMFFIByteArray type_key;        // Unique type name string
  const TVMFFITypeInfo** type_ancestors;  // Array of ancestor type infos
  uint64_t type_key_hash;          // Cached hash for structural equality
  
  // Reflection data
  int32_t num_fields;
  int32_t num_methods;
  const TVMFFIFieldInfo* fields;   // Array of field metadata
  const TVMFFIMethodInfo* methods; // Array of method metadata
  const TVMFFITypeMetadata* metadata;
};
```

**Field Information (`TVMFFIFieldInfo`):**

```c
struct TVMFFIFieldInfo {
  TVMFFIByteArray name;            // Field name
  TVMFFIByteArray doc;             // Documentation string
  TVMFFIByteArray metadata;        // JSON metadata (type_schema, etc.)
  int64_t flags;                   // Writable, has_default, etc.
  int64_t size;                    // sizeof(field)
  int64_t alignment;               // alignof(field)
  int64_t offset;                  // offsetof(field)
  TVMFFIFieldGetter getter;        // Function pointer to read field
  TVMFFIFieldSetter setter;        // Function pointer to write field
  TVMFFIAny default_value_or_factory; // Default value or factory function
  int32_t field_static_type_index; // Type hint for field
};
```

**Sources:** [include/tvm/ffi/c_api.h:943-980](), [include/tvm/ffi/c_api.h:817-866]()

---

## Type Registration: C++ to Runtime

Types are registered in C++ using macros and registration functions. The process populates the `TypeTable` with type information.

**Type Registration Flow:**

```mermaid
sequenceDiagram
    participant CPP as "C++ Code"
    participant Macro as "TVM_FFI_DECLARE_OBJECT_INFO"
    participant GetOrAlloc as "TVMFFITypeGetOrAllocIndex()"
    participant TypeTable as "TypeTable::Global()"
    participant RegField as "TVMFFITypeRegisterField()"
    participant RegMethod as "TVMFFITypeRegisterMethod()"
    
    CPP->>Macro: Define TIntObj : Object
    Macro->>Macro: _type_key = "test.Int"<br/>_type_index = -1 (dynamic)
    Macro->>GetOrAlloc: Allocate type index
    GetOrAlloc->>TypeTable: GetOrAllocTypeIndex()
    TypeTable-->>GetOrAlloc: type_index = 130
    
    CPP->>RegField: Register "value" field
    RegField->>TypeTable: RegisterTypeField(130, FieldInfo)
    
    CPP->>RegMethod: Register "static_add" method
    RegMethod->>TypeTable: RegisterTypeMethod(130, MethodInfo)
```

**Registration APIs:**
- `TVMFFITypeGetOrAllocIndex()` - Allocate type index [include/tvm/ffi/c_api.h:1164-1168]()
- `TVMFFITypeRegisterField()` - Add field metadata [include/tvm/ffi/c_api.h:1008-1009]()
- `TVMFFITypeRegisterMethod()` - Add method metadata [include/tvm/ffi/c_api.h:1014-1015]()

**Example Registration (C++):**

A typical C++ object type declares static members via `TVM_FFI_DECLARE_OBJECT_INFO` [include/tvm/ffi/object.h:189-216](). Reflection is then registered using `ObjectDef` in a `TVM_FFI_STATIC_INIT_BLOCK` [tests/cpp/testing_object.h:90-110]().

**Sources:** [include/tvm/ffi/object.h:189-216](), [tests/cpp/testing_object.h:90-110](), [include/tvm/ffi/c_api.h:1164-1168]()

---

## Python Type Reflection: TypeInfo Dataclass

On the Python side, type information is represented as a `TypeInfo` dataclass that mirrors the C API structures with added Python-friendly interfaces.

**Python TypeInfo Structure:**

```mermaid
classDiagram
    class TypeInfo {
        +type type_cls
        +int type_index
        +str type_key
        +list fields
        +list methods
    }
    
    class TypeField {
        +str name
        +str doc
        +int offset
        +FieldGetter getter
        +FieldSetter setter
    }
    
    class TypeMethod {
        +str name
        +str doc
        +object func
        +bool is_static
    }
    
    TypeInfo --> TypeField
    TypeInfo --> TypeMethod
```

**Creation from C API:** [python/tvm_ffi/core.pyi:74-80]()

The Python runtime queries the C API to construct `TypeInfo` objects. These are stored in global registries to allow O(1) lookups during object conversion.

**Sources:** [python/tvm_ffi/core.pyi:74-80](), [python/tvm_ffi/cython/object.pxi:336-403]()

---

## Type Registration: Runtime to Python

When Python encounters an object with an unregistered type, it dynamically generates a fallback class using reflection metadata.

**Dynamic Class Generation Flow:**

```mermaid
graph TB
    ReturnObj["Function returns object<br/>type_index=150 (unregistered)"]
    CheckRegistry["Check TYPE_INDEX_TO_CLS[150]"]
    NotFound["Not found → slow path"]
    
    FallbackGen["make_fallback_cls_for_type_index(150)"]
    GetTypeKey["_type_index_to_key(150)"]
    LookupInfo["_lookup_or_register_type_info_from_type_key()"]
    
    CreateClass["class CustomType(ParentClass):<br/>  field1 = property(...)<br/>  method1 = ..."]
    UpdateRegistry["Update TYPE_INDEX_TO_CLS[150] = CustomType"]
    
    ReturnObj --> CheckRegistry
    CheckRegistry --> NotFound
    NotFound --> FallbackGen
    FallbackGen --> GetTypeKey
    GetTypeKey --> LookupInfo
    LookupInfo --> CreateClass
    CreateClass --> UpdateRegistry
```

**Fallback Class Attributes:** [python/tvm_ffi/cython/object.pxi:266-327]()

The generated class includes properties for each field and wrappers for each method, all derived from the `TypeInfo` metadata.

**Sources:** [python/tvm_ffi/cython/object.pxi:266-327](), [tests/python/test_object.py:209-220]()

---

## Type Hierarchy and Ancestors

The type system maintains a single-inheritance hierarchy rooted at `Object` (type_index=64, type_depth=0). Each type stores its depth and an array of ancestor type infos.

**Inheritance Tree Example:**

```mermaid
graph TB
    Object["Object<br/>index=64, depth=0"]
    
    String["String<br/>index=65, depth=1"]
    Function["Function<br/>index=68, depth=1"]
    Array["Array<br/>index=71, depth=1"]
    
    BaseObj["BaseObject<br/>index=130, depth=1"]
    DerivedObj["DerivedObject<br/>index=131, depth=2"]
    
    Object --> String
    Object --> Function
    Object --> Array
    Object --> BaseObj
    BaseObj --> DerivedObj
```

**Ancestor Array Layout:** [src/ffi/object.cc:91-101]()

For a type at depth D:
- `type_ancestors[0]` to `type_ancestors[D-1]` store the pointers to parent `TVMFFITypeInfo` entries.

**Subtype Checking:** [src/ffi/object.cc:188-202]()

To check if `obj` is an instance of type `T`, the system verifies if `obj->type_index` falls within the range `[T_index, T_index + T_num_slots)`.

**Sources:** [src/ffi/object.cc:91-101](), [src/ffi/object.cc:188-202]()

---

## Type Attributes: Extensible Metadata

Beyond fields/methods, types can have arbitrary **type attributes** registered as key-value pairs. These are stored in column arrays indexed by `type_index`.

**Type Attribute System:**

```mermaid
graph TB
    subgraph "TypeTable"
        AttrNameMap["type_attr_name_to_column_index_"]
        AttrColumns["type_attr_columns_"]
    end
    
    subgraph "TypeAttrColumnData"
        Data["data_: vector&lt;Any&gt;<br/>Indexed by type_index"]
    end
    
    RegisterAttr["TVMFFITypeRegisterAttr()"]
    GetColumn["TVMFFIGetTypeAttrColumn()"]
    
    RegisterAttr --> AttrColumns
    GetColumn --> AttrColumns
```

**APIs:**
- `TVMFFITypeRegisterAttr(type_index, attr_name, attr_value)` [include/tvm/ffi/c_api.h:1026-1027]()
- `TVMFFIGetTypeAttrColumn(attr_name)` [include/tvm/ffi/c_api.h:1034]()

Commonly used attributes include `kAnyHash` and `kAnyEqual` for structural comparison [src/ffi/container.cc:104-105]().

**Sources:** [src/ffi/object.cc:241-271](), [include/tvm/ffi/c_api.h:1026-1034](), [src/ffi/container.cc:104-105]()

---

## Summary: Type System Components

**Component Relationship Map:**

```mermaid
graph TB
    subgraph "C++ Runtime"
        TT["TypeTable::Global()"]
        Entry["TypeTable::Entry"]
        Object["Object base class"]
    end
    
    subgraph "C API"
        CAPI_TypeInfo["TVMFFITypeInfo struct"]
        CAPI_GetInfo["TVMFFIGetTypeInfo()"]
        CAPI_KeyToIndex["TVMFFITypeKeyToIndex()"]
    end
    
    subgraph "Python Runtime"
        PyTypeInfo["TypeInfo dataclass"]
        PyRegistry["TYPE_INDEX_TO_CLS"]
        PyFallback["make_fallback_cls_for_type_index()"]
    end
    
    TT --> Entry
    Entry --> CAPI_TypeInfo
    Object --> CAPI_GetInfo
    CAPI_KeyToIndex --> TT
    
    CAPI_GetInfo --> PyTypeInfo
    PyTypeInfo --> PyRegistry
    PyTypeInfo --> PyFallback
```

**Key Design Principles:**

1. **Single Source of Truth**: `TypeTable` in C++ runtime owns all type information.
2. **Lazy Initialization**: Python classes generated on-demand via fallback mechanism.
3. **Fast Path Optimization**: Slot-based range checks enable O(1) subtype testing.
4. **Reflection-Driven**: Fields/methods accessible through function pointers in metadata.

**Sources:** [src/ffi/object.cc:60-116](), [include/tvm/ffi/c_api.h:943-980](), [python/tvm_ffi/cython/object.pxi:266-447]()

---

# Page: Object Lifecycle & Memory Management

# Object Lifecycle & Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/c_api.h](include/tvm/ffi/c_api.h)
- [include/tvm/ffi/cast.h](include/tvm/ffi/cast.h)
- [include/tvm/ffi/memory.h](include/tvm/ffi/memory.h)
- [include/tvm/ffi/object.h](include/tvm/ffi/object.h)
- [include/tvm/ffi/optional.h](include/tvm/ffi/optional.h)
- [include/tvm/ffi/type_traits.h](include/tvm/ffi/type_traits.h)
- [rust/tvm-ffi-sys/src/c_api.rs](rust/tvm-ffi-sys/src/c_api.rs)
- [src/ffi/container.cc](src/ffi/container.cc)
- [src/ffi/object.cc](src/ffi/object.cc)
- [tests/cpp/test_object.cc](tests/cpp/test_object.cc)
- [tests/cpp/test_reflection.cc](tests/cpp/test_reflection.cc)
- [tests/cpp/testing_object.h](tests/cpp/testing_object.h)

</details>



## Purpose and Scope

This document explains how TVM-FFI manages object lifecycle and memory through reference counting. It covers the intrusive reference counting mechanism, strong and weak pointers, object creation and destruction protocols, and RAII patterns.

For information about object type registration and reflection, see [3.2 Type System & Registration](). For detailed C++ API usage, see [5.2 Object System in C++](). For Python API usage, see [4.2 Object System]().

---

## Reference Counting Architecture

TVM-FFI uses **intrusive reference counting** where reference count metadata is embedded directly in the object header. This enables efficient cross-language memory management between C++ and Python without requiring external tracking structures.

### The Object Header Structure

Every object in TVM-FFI inherits from the `Object` base class, which contains a `TVMFFIObject` header as its first field. In the C API, this is represented as a `TVMFFIObject` struct.

```cpp
// include/tvm/ffi/object.h
class Object {
 public:
  // ...
  TVMFFIObject header_;
};
```

The `TVMFFIObject` structure contains:
- `combined_ref_count`: A 64-bit atomic field storing both strong and weak reference counts.
- `type_index`: Runtime type identifier.
- `deleter`: Function pointer of type `FObjectDeleter` for cleanup operations.

**Sources:** [include/tvm/ffi/c_api.h:232-243](), [include/tvm/ffi/object.h:201-212]()

### Combined Reference Count Format

The reference counting system uses a single 64-bit atomic integer to store both strong and weak reference counts. This design enables atomic manipulation of both counts and efficient checking of the common case where both counts are 1.

| Constant | Value | Purpose |
|----------|-------|---------|
| `kCombinedRefCountStrongOne` | `1` | Increment strong count by 1 |
| `kCombinedRefCountWeakOne` | `1 << 32` | Increment weak count by 1 |
| `kCombinedRefCountBothOne` | `(1 << 32) \| 1` | Both counts = 1 (Initial state) |
| `kCombinedRefCountMaskUInt32` | `(1 << 32) - 1` | Mask for lower 32 bits (Strong count) |

**Sources:** [include/tvm/ffi/object.h:141-147](), [rust/tvm-ffi-sys/src/c_api.rs:98-103]()

---

## Strong References: ObjectPtr<T>

`ObjectPtr<T>` is a smart pointer that manages strong references to objects. As long as at least one strong reference exists, the object remains valid.

### ObjectPtr Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> Null: "Default constructor"
    [*] --> OwnedStrong: "make_object<T>()"
    Null --> OwnedStrong: "Copy from existing"
    OwnedStrong --> OwnedStrong: "Copy (IncRef)"
    OwnedStrong --> TransferOwnership: "Move constructor"
    TransferOwnership --> OwnedStrong: "Target receives"
    OwnedStrong --> CheckRefCount: "Destructor / reset()"
    CheckRefCount --> Null: "DecRef"
    CheckRefCount --> TriggerDeletion: "Strong count -> 0"
    TriggerDeletion --> [*]: "Object destroyed"
```

**Sources:** [include/tvm/ffi/object.h:474-604]()

### Reference Count Operations

The `ObjectPtr` class implements RAII to ensure proper reference counting.

- **IncRef**: Uses `__atomic_fetch_add` with `RELAXED` ordering to increment the strong count. It is relaxed because the caller already holds a strong reference, preventing deletion during the increment.
- **DecRef**: Uses `__atomic_fetch_sub` with `RELEASE` ordering. If the strong count becomes zero, it invokes the `deleter`.

**Sources:** [include/tvm/ffi/object.h:319-326](), [include/tvm/ffi/object.h:373-383]()

---

## Weak References: WeakObjectPtr<T>

`WeakObjectPtr<T>` provides non-owning observation. It increments the upper 32 bits of the `combined_ref_count`.

### TryPromoteWeakPtr Algorithm

To use an object held by a weak pointer, it must be "locked" into an `ObjectPtr`. This requires atomically checking if the strong count is non-zero and incrementing it.

```mermaid
flowchart TD
    Start["lock() called"] --> Load["Atomic Load combined_ref_count"]
    Load --> CheckStrong{"(count & Mask) == 0?"}
    CheckStrong -- "Yes (Expired)" --> Fail["Return nullptr"]
    CheckStrong -- "No (Alive)" --> CAS["Atomic CAS (old, old + 1)"]
    CAS -- "Success" --> Success["Return ObjectPtr"]
    CAS -- "Fail (Race)" --> Load
```

**Sources:** [include/tvm/ffi/object.h:332-360](), [include/tvm/ffi/object.h:698-706]()

---

## Object Creation and Destruction

### Object Creation: make_object

Objects are created via `make_object<T>`, which uses an `ObjAllocatorBase`. The default implementation is `SimpleObjAllocator`, which uses `AlignedAlloc` and `placement new`.

1. **Allocation**: Memory is allocated with alignment `alignof(T)`.
2. **Construction**: Constructor `T(args...)` is called.
3. **Header Init**: `combined_ref_count` is set to `kCombinedRefCountBothOne`. `type_index` is set using `T::RuntimeTypeIndex()`.
4. **Deleter**: The `Handler::Deleter()` is assigned to the header.

**Sources:** [include/tvm/ffi/memory.h:110-121](), [include/tvm/ffi/memory.h:171-173]()

### Two-Phase Deletion Protocol

The `deleter` function handles both destruction and memory deallocation based on `TVMFFIObjectDeleterFlagBitMask`.

| Flag | Meaning |
|------|---------|
| `kTVMFFIObjectDeleterFlagBitMaskStrong` | Call the C++ destructor `~T()`. |
| `kTVMFFIObjectDeleterFlagBitMaskWeak` | Free the raw memory block via `AlignedFree`. |
| `kTVMFFIObjectDeleterFlagBitMaskBoth` | Perform both operations. |

```mermaid
sequenceDiagram
    participant P as ObjectPtr
    participant O as Object Header
    participant D as Deleter Function
    participant M as Memory System

    P->>O: DecRef() (Strong count -> 0)
    Note over O: Weak count > 0
    O->>D: Deleter(STRONG_FLAG)
    D->>O: Run ~T()
    Note over O: Object fields destroyed
    O->>O: DecWeakRef() (Weak count -> 0)
    O->>D: Deleter(WEAK_FLAG)
    D->>M: AlignedFree(ptr)
```

**Sources:** [include/tvm/ffi/c_api.h:201-225](), [include/tvm/ffi/memory.h:179-192](), [include/tvm/ffi/object.h:385-437]()

---

## Memory Ordering and Thread Safety

TVM-FFI uses C++11 atomic memory ordering to ensure thread safety without heavy locks.

| Operation | Ordering | Rationale |
|-----------|----------|-----------|
| `IncRef` | `RELAXED` | Object guaranteed alive by caller's existing reference. |
| `DecRef` | `RELEASE` | Synchronizes with the `ACQUIRE` fence in the deleter to ensure all writes to the object are visible before destruction. |
| `Deleter` | `ACQUIRE` (fence) | Pairs with `RELEASE` from `DecRef` to safely access object state during destruction. |
| `CAS` (Promote) | `ACQ_REL` | Ensures visibility of object state when a weak pointer is successfully upgraded to a strong pointer. |

**Sources:** [include/tvm/ffi/object.h:319-326](), [include/tvm/ffi/object.h:376-382](), [include/tvm/ffi/object.h:444-451]()

---

## RAII and Exception Safety

### UnsafeInit Pattern
The `UnsafeInit` tag allows creating an `ObjectRef` (a wrapper around `ObjectPtr`) without immediately allocating an object. This is used in serialization and reflection where fields are set manually after construction.

**Sources:** [include/tvm/ffi/object.h:63-64](), [tests/cpp/test_object.cc:100-106]()

### GetRef and GetObjectPtr
Helper functions facilitate moving between raw pointers and managed pointers while maintaining correct reference counts.
- `GetRef<RefType>(ptr)`: Creates a strong reference from a raw pointer.
- `GetObjectPtr<BaseType>(ptr)`: Wraps a raw pointer in an `ObjectPtr` without incrementing (assumes ownership or existing reference).

**Sources:** [include/tvm/ffi/cast.h:45-61](), [include/tvm/ffi/cast.h:71-76]()

---

# Page: Python API Reference

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [python/tvm_ffi/__init__.py](python/tvm_ffi/__init__.py)
- [python/tvm_ffi/_dunder.py](python/tvm_ffi/_dunder.py)
- [python/tvm_ffi/core.pyi](python/tvm_ffi/core.pyi)
- [python/tvm_ffi/cython/core.pyx](python/tvm_ffi/cython/core.pyx)
- [python/tvm_ffi/cython/object.pxi](python/tvm_ffi/cython/object.pxi)
- [python/tvm_ffi/registry.py](python/tvm_ffi/registry.py)
- [tests/python/test_dataclass_init.py](tests/python/test_dataclass_init.py)
- [tests/python/test_load_inline.py](tests/python/test_load_inline.py)
- [tests/python/test_object.py](tests/python/test_object.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the TVM-FFI Python API, which exposes the C++ FFI functionality to Python users through a carefully designed multi-layer architecture. The Python API provides high-level abstractions for working with FFI objects, functions, containers, tensors, and modules while maintaining low overhead through Cython-based bridging.

This document covers the overall structure and organization of the Python API. For detailed information on specific subsystems, see:
- Functions and calling conventions: [Functions & Calling Convention](#4.1)
- Object system and lifecycle: [Object System](#4.2)
- Container types (Array, Map, Tuple): [Container Types](#4.3)
- Tensors and device management: [Tensors & Device Management](#4.4)
- Data type system: [Data Types & Conversion](#4.5)
- Module loading and management: [Module System](#4.6)

For C++ API reference, see [C++ API Reference](#5).

## API Structure and Module Organization

The Python API is organized into several key modules that expose different aspects of TVM-FFI functionality:

```mermaid
graph TB
    subgraph "python/tvm_ffi/__init__.py"
        Init["Package Entry Point"]
    end
    
    subgraph "Core Modules"
        Core["core.py<br/>Object, ObjectConvertible, Function"]
        Base["base.py<br/>Library loading, error handling"]
        Registry["registry.py<br/>register_object, register_global_func<br/>get_global_func, init_ffi_api"]
    end
    
    subgraph "Type System"
        Dtype["_dtype.py<br/>dtype class<br/>DataTypeCode enum"]
        Tensor["_tensor.py<br/>Device, Tensor, Shape<br/>from_dlpack, DLDeviceType"]
        Container["container.py<br/>Array, Map"]
    end
    
    subgraph "Advanced Features"
        Module["module.py<br/>Module, system_lib<br/>load_module"]
        Stream["stream.py<br/>StreamContext<br/>use_torch_stream, use_raw_stream"]
        Convert["_convert.py<br/>convert function<br/>Type conversions"]
        Serialization["serialization.py<br/>Pickle support"]
        Dataclasses["dataclasses/py_class.py<br/>Reflection-driven classes"]
    end
    
    subgraph "Cython Bridge Layer"
        ObjectPxi["cython/object.pxi<br/>Object lifecycle, TypeInfo"]
        FunctionPxi["cython/function.pxi<br/>Function calls, arg conversion"]
        TensorPxi["cython/tensor.pxi<br/>DLPack, tensor conversion"]
        StringPxi["cython/string.pxi<br/>String, Bytes classes"]
        DtypePxi["cython/dtype.pxi<br/>Type conversion"]
        DevicePxi["cython/device.pxi<br/>Device management"]
    end
    
    subgraph "Optional Integrations"
        TorchDlpack["_optional_torch_c_dlpack.py<br/>JIT-compiled PyTorch integration"]
    end
    
    Init --> Core
    Init --> Base
    Init --> Registry
    Init --> Dtype
    Init --> Tensor
    Init --> Container
    Init --> Module
    Init --> Stream
    Init --> Convert
    Init --> Serialization
    Init --> Dataclasses
    Init --> TorchDlpack
    
    Core --> ObjectPxi
    Registry --> FunctionPxi
    Tensor --> TensorPxi
    Tensor --> DevicePxi
    Dtype --> DtypePxi
    Container --> ObjectPxi
    Module --> FunctionPxi
    Convert --> FunctionPxi
    Convert --> StringPxi
```

**Sources:** [python/tvm_ffi/__init__.py:54-91](), [python/tvm_ffi/cython/object.pxi:91-187]()

## Layered Architecture

The Python API is built on a multi-layer architecture that progressively bridges high-level Python code to low-level C++ implementations. A significant feature of this architecture is the reflection-driven dunder method installation, which allows Python classes to automatically support constructors and serialization based on C++ metadata.

```mermaid
graph TB
    subgraph "Layer 1: Python High-Level API"
        PyCode["User Python Code"]
        PyAPI_Registry["@register_object<br/>register_global_func"]
        PyAPI_Dunder["_dunder.py<br/>_make_init, _make_copy<br/>Signature generation"]
    end
    
    subgraph "Layer 2: Cython Bridge"
        Cython_Object["object.pxi<br/>cdef class CObject<br/>void* chandle, __dealloc__"]
        Cython_Function["function.pxi<br/>TVMFFIPyCallManager"]
        Cython_TypeInfo["type_info.pxi<br/>TypeInfo, TypeField, TypeMethod"]
    end
    
    subgraph "Layer 3: C API Boundary"
        CAPI_Obj["TVMFFIObjectDecRef"]
        CAPI_Func["TVMFFIFunctionCall"]
        CAPI_Attr["TVMFFIGetTypeAttr"]
    end
    
    subgraph "Layer 4: C++ Implementation"
        CPP_Obj["ObjectPtr, ObjectRef"]
        CPP_Type["TypeTable, TypeInfo"]
        CPP_Reflection["TypeAttrColumn<br/>__ffi_init__, __ffi_shallow_copy__"]
    end
    
    PyCode --> PyAPI_Registry
    PyAPI_Registry --> PyAPI_Dunder
    PyAPI_Dunder --> Cython_TypeInfo
    
    PyAPI_Dunder --> Cython_Object
    Cython_Object --> CAPI_Obj
    Cython_Function --> CAPI_Func
    Cython_TypeInfo --> CAPI_Attr
    
    CAPI_Obj --> CPP_Obj
    CAPI_Func --> CPP_Obj
    CAPI_Attr --> CPP_Type
```

**Sources:** [python/tvm_ffi/_dunder.py:31-104](), [python/tvm_ffi/registry.py:36-90](), [python/tvm_ffi/cython/object.pxi:91-116]()

## Core API Components

The following table summarizes the main components exposed by the Python API:

| Component | Module | Key Classes/Functions | Purpose |
|-----------|--------|----------------------|---------|
| **Object System** | `core`, `object.pxi` | `Object`, `ObjectConvertible`, `OpaquePyObject` | Base class for all FFI objects, lifecycle management |
| **Functions** | `core`, `function.pxi` | `Function`, `register_global_func`, `get_global_func` | Function calls, argument conversion, global registry |
| **Reflection** | `_dunder.py`, `dataclasses` | `_make_init`, `py_class`, `method` | Auto-generation of `__init__`, `__copy__`, and methods from C++ |
| **Type System** | `_dtype.py`, `dtype.pxi` | `dtype`, `DataType` | Data type representation (bits, lanes, type_code) |
| **Devices** | `_tensor.py`, `device.pxi` | `Device`, `device()`, `DLDeviceType` | Device abstraction (CPU, CUDA, etc.) |
| **Tensors** | `_tensor.py`, `tensor.pxi` | `Tensor`, `Shape`, `from_dlpack()` | Multi-dimensional arrays with DLPack support |
| **Containers** | `container.py`, `object.pxi` | `Array`, `Map`, `Dict`, `List` | Dynamic containers with copy-on-write semantics |
| **Modules** | `module.py` | `Module`, `load_module()`, `system_lib()` | Dynamic library loading and function discovery |
| **Streams** | `stream.py` | `StreamContext`, `use_torch_stream()` | CUDA stream management and synchronization |

**Sources:** [python/tvm_ffi/__init__.py:60-114](), [python/tvm_ffi/core.pyi:37-185]()

## Import and Initialization Flow

The package initialization ensures that the C++ library is loaded and the core Cython types are registered before any high-level API usage.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Init as "__init__.py"
    participant Libinfo as "libinfo.py"
    participant CorePyx as "core.pyx (Cython)"
    participant Registry as "registry.py"
    
    User->>Init: import tvm_ffi
    Init->>Libinfo: load_lib_ctypes("apache-tvm-ffi", ...)
    Libinfo-->>Init: LIB (ctypes handle)
    
    Init->>CorePyx: from .core import Object, ...
    Note over CorePyx: _register_object_by_index(kTVMFFIObject, Object)
    Note over CorePyx: _register_object_by_index(kTVMFFIDataType, DataType)
    
    Init->>Registry: from .registry import register_object, ...
    
    Init->>Init: from ._tensor import Tensor, Device
    Init->>Init: from .container import Array, Map
    
    Init-->>User: tvm_ffi ready
```

**Sources:** [python/tvm_ffi/__init__.py:54-77](), [python/tvm_ffi/cython/core.pyx:24-40]()

## Common Usage Patterns

### Reflection-Driven Object Creation
TVM-FFI can automatically generate Python `__init__` methods by inspecting C++ reflection metadata. This includes support for positional arguments, keyword-only arguments, and default values.

```python
import tvm_ffi.testing

# TestIntPair is a registered C++ object with reflection
# The Python __init__ is automatically generated to accept (a, b)
pair = tvm_ffi.testing.TestIntPair(3, 7)
assert pair.a == 3
assert pair.b == 7
```

**Sources:** [tests/python/test_object.py:156-170](), [python/tvm_ffi/_dunder.py:107-158]()

### Inline C++ Compilation
The Python API allows JIT compilation of C++ and CUDA code into FFI modules, which can then be called as standard Python functions.

```python
import tvm_ffi.cpp
import numpy as np

mod = tvm_ffi.cpp.load_inline(
    name="my_lib",
    cpp_sources="void add(tvm::ffi::TensorView x, tvm::ffi::TensorView y) { ... }",
    functions=["add"]
)

x = np.array([1, 2, 3], dtype="float32")
y = np.empty_like(x)
mod.add(x, y)
```

**Sources:** [tests/python/test_load_inline.py:32-55]()

### Global Function Registry
Functions registered on the C++ side (or Python side) can be retrieved and called by name.

```python
import tvm_ffi

# Retrieve a function registered in C++
f = tvm_ffi.get_global_func("testing.echo")
result = f("Hello FFI")

# Register a Python function for C++ to call
@tvm_ffi.register_global_func("my_py_func")
def my_func(x):
    return x + 1
```

**Sources:** [python/tvm_ffi/registry.py:109-159](), [python/tvm_ffi/registry.py:184-220]()

## Next Steps

For detailed information on specific subsystems:

- **Function calling and argument conversion:** [Functions & Calling Convention](#4.1)
- **Object system and custom types:** [Object System](#4.2)
- **Container types (Array, Map):** [Container Types](#4.3)
- **Tensors and DLPack integration:** [Tensors & Device Management](#4.4)
- **Data type system:** [Data Types & Conversion](#4.5)
- **Module loading and compilation:** [Module System](#4.6)

For C++ API reference: [C++ API Reference](#5)

For advanced topics like PyTorch integration and stream management: [PyTorch Integration](#6.2), [Stream Management & Environment Context](#6.5)

---

# Page: Functions & Calling Convention

# Functions & Calling Convention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/any.h](include/tvm/ffi/any.h)
- [include/tvm/ffi/function.h](include/tvm/ffi/function.h)
- [include/tvm/ffi/string.h](include/tvm/ffi/string.h)
- [python/tvm_ffi/_dunder.py](python/tvm_ffi/_dunder.py)
- [python/tvm_ffi/cython/base.pxi](python/tvm_ffi/cython/base.pxi)
- [python/tvm_ffi/cython/function.pxi](python/tvm_ffi/cython/function.pxi)
- [python/tvm_ffi/cython/tensor.pxi](python/tvm_ffi/cython/tensor.pxi)
- [python/tvm_ffi/cython/tvm_ffi_python_helpers.h](python/tvm_ffi/cython/tvm_ffi_python_helpers.h)
- [python/tvm_ffi/registry.py](python/tvm_ffi/registry.py)
- [tests/cpp/test_function.cc](tests/cpp/test_function.cc)
- [tests/cpp/test_string.cc](tests/cpp/test_string.cc)
- [tests/python/test_dataclass_init.py](tests/python/test_dataclass_init.py)
- [tests/python/test_function.py](tests/python/test_function.py)
- [tests/python/test_string.py](tests/python/test_string.py)

</details>



This page describes how TVM-FFI functions are called from Python, including the argument conversion system, return value processing, stream management, and GIL handling. This covers the critical path from Python function invocation to C++ execution and back.

For information about the C++ side function implementation, see [C API Layer](#5.1). For details on the type system and object lifecycle, see [Type System & Registration](#3.2) and [Object Lifecycle & Memory Management](#3.3).

---

## Overview

TVM-FFI provides a high-performance function calling mechanism that bridges Python and C++ code. The system handles automatic type conversion, temporary object management, CUDA stream context propagation, and Python GIL management.

**Key Components:**
- **Function Object**: Python wrapper around C function handles.
- **Argument Conversion System**: Type-based dispatching with a factory pattern and caching.
- **Call Manager**: Thread-local state and stack management via `TVMFFIPyCallContext`.
- **Stream Management**: Automatic device stream propagation through the DLPack Exchange API.
- **GIL Management**: Optional GIL release for long-running operations.

Sources: [python/tvm_ffi/cython/function.pxi:1-106](), [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:1-89]()

---

## The Function Object

The `Function` class ([python/tvm_ffi/cython/function.pxi:716-811]()) is a Python wrapper that inherits from `Object` and represents a callable FFI function. Each `Function` instance holds a C function handle and provides Python's `__call__` interface.

```mermaid
graph TB
    subgraph "Python Layer"
        PyFunc["Function instance<br/>(Python object)"]
        PyCall["__call__(*args)<br/>Python method"]
        ReleaseGIL["release_gil property<br/>Default: True"]
    end
    
    subgraph "Cython Bridge"
        FuncCall["TVMFFIPyFuncCall<br/>C++ call dispatcher"]
        Result["TVMFFIAny result<br/>Return value storage"]
    end
    
    subgraph "C API Layer"
        CHandle["TVMFFIObjectHandle chandle<br/>C function pointer"]
        SafeCall["TVMFFISafeCallType<br/>C function signature"]
    end
    
    PyFunc -->|"stores"| CHandle
    PyFunc -->|"implements"| PyCall
    PyFunc -->|"has"| ReleaseGIL
    PyCall -->|"invokes"| FuncCall
    FuncCall -->|"calls"| SafeCall
    FuncCall -->|"returns"| Result
    Result -->|"make_ret()"| PyCall
```

**Function Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `chandle` | `TVMFFIObjectHandle` | C function handle (inherited from `CObject`). |
| `release_gil` | `bool` | Whether to release Python GIL during execution. |

The `release_gil` property defaults to the value of `TVM_FFI_RELEASE_GIL_BY_DEFAULT` (usually 1). It can be toggled to control whether the Global Interpreter Lock is released during function execution.

Sources: [python/tvm_ffi/cython/function.pxi:47-49](), [python/tvm_ffi/cython/function.pxi:716-759](), [python/tvm_ffi/cython/base.pxi:157-164]()

---

## Argument Conversion Architecture

The argument conversion system uses a factory pattern with per-type caching to minimize overhead. The `TVMFFIPyArgSetterFactory_` analyzes Python argument types and creates appropriate setters that convert Python objects to `TVMFFIAny` structures.

```mermaid
graph TB
    subgraph "Type Analysis Layer"
        Factory["TVMFFIPyArgSetterFactory_<br/>function.pxi:579-710"]
        TypeCheck["Type checking order:<br/>1. None, Tensor, Object<br/>2. DLPackExchangeAPI<br/>3. torch.Tensor, __dlpack__<br/>4. Primitives (int, float, bool)<br/>5. str, bytes, tuple, dict<br/>6. Callable, Exception<br/>7. Fallback (OpaquePyObject)"]
    end
    
    subgraph "Setter Functions"
        SetterInt["TVMFFIPyArgSetterInt_<br/>Convert Python int to int64"]
        SetterFloat["TVMFFIPyArgSetterFloat_<br/>Convert Python float to double"]
        SetterTensor["TVMFFIPyArgSetterTensor_<br/>Extract DLTensor pointer"]
        SetterStr["TVMFFIPyArgSetterStr_<br/>UTF-8 encode string"]
        SetterFallback["TVMFFIPyArgSetterFallback_<br/>Wrap as OpaquePyObject"]
    end
    
    subgraph "Dispatch Cache"
        DispatchMap["dispatch_map_<br/>PyTypeObject* → TVMFFIPyArgSetter"]
        KeepAlive["_DISPATCH_TYPE_KEEP_ALIVE<br/>Prevent type GC"]
    end
    
    Factory -->|"creates"| SetterInt
    Factory -->|"creates"| SetterFloat
    Factory -->|"creates"| SetterTensor
    Factory -->|"creates"| SetterStr
    Factory -->|"creates"| SetterFallback
    
    SetterInt -->|"cached in"| DispatchMap
    SetterFloat -->|"cached in"| DispatchMap
    SetterTensor -->|"cached in"| DispatchMap
    
    Factory -->|"registers type in"| KeepAlive
```

**Setter Creation Process:**

1. **Type Analysis**: `TVMFFIPyArgSetterFactory_` examines the Python argument type.
2. **Setter Selection**: Based on type checks, selects appropriate setter function.
3. **Caching**: Stores the setter in a thread-local dispatch map keyed by `PyTypeObject*`.
4. **Type Keep-Alive**: Adds type to `_DISPATCH_TYPE_KEEP_ALIVE` to prevent GC issues.

The dispatch map is thread-local, avoiding locking overhead. The type keep-alive mechanism prevents memory address reuse issues that could lead to incorrect dispatch.

Sources: [python/tvm_ffi/cython/function.pxi:579-710](), [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:179-204]()

---

## Argument Setter Types

The system provides specialized setters for different Python types. Each setter follows the signature defined by `TVMFFIPyArgSetter` and converts Python objects to `TVMFFIAny` structures.

**Common Setter Functions:**

| Setter Function | Source Type | Target Type | Special Handling |
|----------------|-------------|-------------|------------------|
| `TVMFFIPyArgSetterInt_` | Python `int` | `kTVMFFIInt` | Overflow detection. |
| `TVMFFIPyArgSetterFloat_` | Python `float` | `kTVMFFIFloat` | Direct conversion. |
| `TVMFFIPyArgSetterBool_` | Python `bool` | `kTVMFFIBool` | Must check before `int`. |
| `TVMFFIPyArgSetterStr_` | Python `str` | `kTVMFFISmallStr` or `kTVMFFIStr` | Small string optimization. |
| `TVMFFIPyArgSetterTensor_` | `Tensor` | `kTVMFFITensor` | Extracts `chandle` or `cdltensor`. |
| `TVMFFIPyArgSetterObject_` | `Object` | Object type index | Extracts `chandle`. |
| `TVMFFIPyArgSetterContainerObject_` | `Array`, `Map` | Container type index | Propagates DLPack API and streams. |

**Tensor Conversion Path:**

The tensor conversion has multiple fast paths optimized for different frameworks:

```mermaid
graph TB
    PyArg["Python Argument"]
    
    IsTensor{"Is tvm_ffi.Tensor?"}
    HasExchange{"Has __c_dlpack_exchange_api__?"}
    HasDLPack{"Has __dlpack__?"}
    
    DirectConvert["TVMFFIPyArgSetterTensor_<br/>Direct handle extraction"]
    ExchangeAPI["TVMFFIPyArgSetterDLPackExchangeAPI_<br/>Struct-based fast path"]
    DLPackProtocol["TVMFFIPyArgSetterDLPack_<br/>__dlpack__() protocol"]
    
    PyArg --> IsTensor
    IsTensor -->|Yes| DirectConvert
    IsTensor -->|No| HasExchange
    HasExchange -->|Yes| ExchangeAPI
    HasExchange -->|No| HasDLPack
    HasDLPack -->|Yes| DLPackProtocol
```

The `__c_dlpack_exchange_api__` path is highly optimized to avoid Python attribute lookup overhead and enables zero-copy, synchronization-aware tensor exchange.

Sources: [python/tvm_ffi/cython/function.pxi:133-182](), [python/tvm_ffi/cython/function.pxi:263-356]()

---

## Function Call Flow

The complete function call flow involves multiple layers of abstraction, from Python's `__call__` through Cython to C++ and finally to the C API.

**Call Stack Management:**

The `TVMFFIPyCallContext` class ([python/tvm_ffi/cython/tvm_ffi_python_helpers.h:94-176]()) uses RAII to manage temporary objects and stack allocation:

- **Stack Allocation**: Tries to allocate from thread-local `TVMFFIPyCallStack` (4KB default).
- **Heap Fallback**: Allocates from heap if stack is insufficient.
- **Temporary Tracking**: Maintains arrays `temp_ffi_objects` and `temp_py_objects`.
- **Automatic Cleanup**: Destructor decrements reference counts of all temporary objects.

The temporary object mechanism is critical for nested conversions, such as converting a Python `list` to an `Array`.

Sources: [python/tvm_ffi/cython/function.pxi:737-758](), [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:118-168]()

---

## Return Value Processing

The `make_ret` function ([python/tvm_ffi/cython/function.pxi:65-106]()) converts `TVMFFIAny` results back to Python objects using type-based dispatch.

**Return Type Conversion Table:**

| TVMFFITypeIndex | Python Type | Conversion Method |
|-----------------|-------------|-------------------|
| `kTVMFFINone` | `None` | Direct return. |
| `kTVMFFIInt` | `int` | `result.v_int64`. |
| `kTVMFFIBool` | `bool` | `bool(result.v_int64)`. |
| `kTVMFFIFloat` | `float` | `result.v_float64`. |
| `kTVMFFISmallStr` | `str` | `make_ret_small_str`. |
| `kTVMFFITensor` | `Tensor` | `make_tensor_from_any`. |
| `kTVMFFIOpaquePyObject` | Original Python object | `make_ret_opaque_object`. |
| `>= kTVMFFIStaticObjectBegin` | `Object` subclass | `make_ret_object`. |

The function raises `ValueError` for invalid return types like `kTVMFFIObjectRValueRef` or `kTVMFFIRawStr`, which are only intended for argument passing.

Sources: [python/tvm_ffi/cython/function.pxi:51-106]()

---

## Stream Management and Environment Context

TVM-FFI automatically manages device streams to ensure correct execution ordering when tensors from different frameworks are passed as arguments.

**Stream Propagation Flow:**

1. **Detection**: During argument conversion, if a tensor has a `DLPackExchangeAPI` with `current_work_stream`, the stream is queried.
2. **Setting**: Before the C function call, the stream is set in the environment context via `TVMFFIEnvSetStream`.
3. **Execution**: The C++ function can query the current stream using `TVMFFIEnvGetStream`.
4. **Restoration**: After the call, the `TVMFFIPyCallContext` destructor restores the original stream if it was modified.

This mechanism ensures that when passing a PyTorch CUDA tensor, the function executes on the correct CUDA stream, maintaining synchronization.

Sources: [python/tvm_ffi/cython/function.pxi:155-182](), [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:101-105]()

---

## GIL Management

The Python Global Interpreter Lock (GIL) is managed based on the `release_gil` property of `Function` objects.

**GIL Release Implementation:**

The GIL release happens within the call dispatcher ([python/tvm_ffi/cython/tvm_ffi_python_helpers.h:279-286]()):

```cpp
if (release_gil) {
    Py_BEGIN_ALLOW_THREADS;
    c_api_ret_code[0] = TVMFFIFunctionCall(func_handle, ctx.packed_args, num_args, result);
    Py_END_ALLOW_THREADS;
} else {
    c_api_ret_code[0] = TVMFFIFunctionCall(func_handle, ctx.packed_args, num_args, result);
}
```

On free-threaded Python builds (3.13+), the `TVMFFIPyWithAttachedThreadState` RAII guard ensures a thread state is attached before manipulating Python refcounts, even when no process-wide GIL is present.

Sources: [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:57-64](), [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:279-286]()

---

## Global Function Registry

TVM-FFI maintains a global registry of named functions that can be accessed from any language binding.

**Registry Operations:**

- `register_global_func`: Registers a Python callable or `Function` object by name.
- `get_global_func`: Retrieves a `Function` object by name from the C API.
- `list_global_func_names`: Lists all registered global functions.

The registry uses `core._register_global_func` and `core._get_global_func` to interact with the underlying C++ global table.

Sources: [python/tvm_ffi/registry.py:109-173](), [python/tvm_ffi/registry.py:184-220]()

---

## Python Callbacks

Python functions can be converted to FFI functions and called from C++ using a callback mechanism.

**Callback Execution Flow:**

1. **Conversion**: `_convert_to_ffi_func` wraps a Python callable in a `Function` object.
2. **Reference Management**: `Py_INCREF` ensures the Python object stays alive.
3. **Callback Invocation**: When called from C++, `tvm_ffi_callback` is invoked.
4. **GIL Re-acquisition**: The callback uses `with gil` to ensure the Python GIL is held.
5. **Argument Conversion**: `TVMFFIAny` arguments are converted to Python using `make_ret`.
6. **Execution**: The Python callable is invoked.
7. **Result Conversion**: The return value is converted back to `TVMFFIAny`.

The `tvm_ffi_callback` function ([python/tvm_ffi/cython/function.pxi:899-925]()) serves as the bridge for this process.

Sources: [python/tvm_ffi/cython/function.pxi:899-947]()

---

## Performance Optimizations

The FFI calling mechanism includes several optimizations to minimize overhead:

- **Dispatch Map Caching**: Caches setter functions by type pointer in thread-local storage.
- **Stack Allocation**: Uses a 4KB thread-local stack buffer for argument passing to avoid heap allocations.
- **Small String Optimization**: Inline storage for short strings (≤ 7 bytes) within the `TVMFFIAny` structure.
- **DLPack Exchange API**: Struct-based protocol to avoid expensive Python attribute lookups during tensor exchange.
- **RAII Resource Management**: Ensures prompt cleanup of temporary Python and FFI objects.

Sources: [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:82-89](), [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:118-140](), [include/tvm/ffi/string.h:207-217]()

---

# Page: Object System

# Object System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm_ffi/_convert.py](python/tvm_ffi/_convert.py)
- [python/tvm_ffi/_dtype.py](python/tvm_ffi/_dtype.py)
- [python/tvm_ffi/_dunder.py](python/tvm_ffi/_dunder.py)
- [python/tvm_ffi/core.pyi](python/tvm_ffi/core.pyi)
- [python/tvm_ffi/cython/core.pyx](python/tvm_ffi/cython/core.pyx)
- [python/tvm_ffi/cython/object.pxi](python/tvm_ffi/cython/object.pxi)
- [python/tvm_ffi/error.py](python/tvm_ffi/error.py)
- [python/tvm_ffi/libinfo.py](python/tvm_ffi/libinfo.py)
- [python/tvm_ffi/registry.py](python/tvm_ffi/registry.py)
- [python/tvm_ffi/serialization.py](python/tvm_ffi/serialization.py)
- [python/tvm_ffi/stream.py](python/tvm_ffi/stream.py)
- [tests/python/test_dataclass_init.py](tests/python/test_dataclass_init.py)
- [tests/python/test_dtype.py](tests/python/test_dtype.py)
- [tests/python/test_object.py](tests/python/test_object.py)
- [tests/python/test_stream.py](tests/python/test_stream.py)

</details>



This page describes the Python API for working with TVM-FFI objects, including the base `Object` class, object protocols, opaque Python object wrapping, and dynamic type reflection. For the C++ implementation details of the object system, see [Object System in C++](#5.2). For type registration and metadata, see [Type System & Registration](#3.2).

## Overview

The TVM-FFI object system provides a unified interface for passing structured data between Python and C++. All TVM-FFI managed objects inherit from the `Object` base class, which provides reference counting, type information, and serialization support. The system includes several specialized object types and protocols for different use cases.

**Key Components:**
- **Object**: Base class for all TVM-FFI managed objects. [python/tvm_ffi/cython/object.pxi:91-187]()
- **ObjectConvertible**: Protocol for types that can be converted to objects via `asobject()`. [python/tvm_ffi/cython/object.pxi:50-70]()
- **ObjectRValueRef**: Support for move semantics. [python/tvm_ffi/cython/object.pxi:72-89]()
- **OpaquePyObject**: Wrapper for arbitrary Python objects. [python/tvm_ffi/cython/object.pxi:242-258]()
- **PyNativeObject**: Base for objects that subclass Python built-in types. [python/tvm_ffi/cython/object.pxi:261-283]()
- **Dynamic class creation**: Automatic Python class generation for unregistered C++ types using `TypeInfo`. [python/tvm_ffi/cython/object.pxi:310-351]()

Sources: [python/tvm_ffi/cython/object.pxi:1-351](), [python/tvm_ffi/core.pyi:37-92]()

## Core Object Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        PyObject["Object<br/>(Cython class)"]
        PyCObject["CObject<br/>(Base extension type)"]
        OpaquePy["OpaquePyObject<br/>(wraps Python objects)"]
        PyNative["PyNativeObject<br/>(String, Bytes, etc.)"]
        ObjectConv["ObjectConvertible<br/>(protocol)"]
    end
    
    subgraph "Internal State (chandle)"
        CHandle["chandle: void*<br/>(C++ Object pointer)"]
        RefCount["ref_count<br/>(64-bit atomic)"]
        TypeIndex["type_index: int32_t"]
    end
    
    subgraph "Type Registry"
        TypeIdxToCls["TYPE_INDEX_TO_CLS<br/>(list)"]
        TypeIdxToInfo["TYPE_INDEX_TO_INFO<br/>(list)"]
    end
    
    subgraph "Memory Management"
        DecRef["TVMFFIObjectDecRef<br/>(decrement & delete)"]
    end
    
    PyCObject -->|"contains"| CHandle
    PyObject --|> PyCObject
    CHandle -->|"points to"| RefCount
    CHandle -->|"points to"| TypeIndex
    
    PyCObject -->|"__dealloc__ calls"| DecRef
    
    TypeIndex -->|"indexes into"| TypeIdxToCls
    TypeIndex -->|"indexes into"| TypeIdxToInfo
    
    OpaquePy --|> PyObject
    PyNative -->|"mixin with"| PyObject
    ObjectConv -->|"protocol to create"| PyObject
```

**Object Class Structure**

The Python `Object` class inherits from `CObject`, a Cython extension type that wraps a C++ `void* chandle`. Each instance maintains this pointer to the underlying C++ object. When the Python object is deallocated, it calls `TVMFFIObjectDecRef` to manage the reference count.

Sources: [python/tvm_ffi/cython/object.pxi:91-109](), [python/tvm_ffi/core.pyi:37-57]()

## Object Lifecycle and Reference Counting

The object system uses reference counting to manage memory. In Python, this is handled primarily in the `__dealloc__` method of the `CObject` class.

| Operation | Implementation | Description |
|-----------|----------------|-------------|
| Creation | `__init_handle_by_constructor__` | Initializes `chandle` using a C++ constructor function. [python/tvm_ffi/cython/object.pxi:179-187]() |
| Deletion | `__dealloc__` | Calls `TVMFFIObjectDecRef(self.chandle)` to release ownership. [python/tvm_ffi/cython/object.pxi:105-108]() |
| Moving | `__move_handle_from__` | Transfers `chandle` from one `CObject` to another, setting the source to `NULL`. [python/tvm_ffi/cython/object.pxi:175-177]() |

Sources: [python/tvm_ffi/cython/object.pxi:100-187](), [python/tvm_ffi/core.pyi:37-54]()

## Object Creation and Initialization

### Initialization Flow

The system supports reflection-driven auto-generated initialization. The `register_object` decorator installs an `__init__` method that delegates to the C++ `__ffi_init__`.

```mermaid
flowchart TD
    Start["Python: obj = TestIntPair(1, 2)"]
    PyInit["__init__ (generated by _make_init)"]
    Lookup["_lookup_type_attr(idx, '__ffi_init__')"]
    InitHandle["__init_handle_by_constructor__"]
    Constructor["ConstructorCall (Cython/C)"]
    MakeObject["C++ make_object<T>()"]
    SetHandle["Set self.chandle"]
    
    Start --> PyInit
    PyInit --> Lookup
    Lookup --> InitHandle
    InitHandle --> Constructor
    Constructor --> MakeObject
    MakeObject --> SetHandle
```

The `_make_init` factory creates a Python `__init__` that packages positional and keyword arguments (using the `KWARGS` protocol) and calls `self.__init_handle_by_constructor__`.

Sources: [python/tvm_ffi/_dunder.py:31-104](), [python/tvm_ffi/registry.py:88-90](), [tests/python/test_dataclass_init.py:56-61]()

## Object Protocols

### ObjectConvertible and __tvm_ffi_object__

The `ObjectConvertible` base class defines an `asobject()` interface. Additionally, the `convert` utility checks for the `__tvm_ffi_object__` method to allow custom Python wrappers to be passed into FFI calls.

**Example Implementation:**
```python
class CompactObject:
    def __init__(self, backend_obj):
        self.backend_obj = backend_obj
    def __tvm_ffi_object__(self):
        return self.backend_obj
```

Sources: [python/tvm_ffi/cython/object.pxi:50-70](), [python/tvm_ffi/_convert.py:106-107, 125-126](), [tests/python/test_object.py:193-207]()

### Move Semantics with ObjectRValueRef

The `_move()` method creates an `ObjectRValueRef` that signals to the FFI layer that ownership of the underlying handle can be transferred.

| Method | Returns | Side Effect |
|--------|---------|-------------|
| `obj._move()` | `ObjectRValueRef(obj)` | Signals move semantics for the handle. [python/tvm_ffi/core.pyi:52]() |

Sources: [python/tvm_ffi/cython/object.pxi:72-89]()

## OpaquePyObject: Wrapping Arbitrary Python Objects

`OpaquePyObject` allows arbitrary Python objects to be passed through the FFI layer by wrapping them in a TVM-FFI object.

| Method | Description |
|--------|-------------|
| `pyobject()` | Retrieves the original Python object from the wrapper. [python/tvm_ffi/cython/object.pxi:253-258]() |
| `_convert_to_opaque_object(val)` | Internal helper to create the wrapper. [python/tvm_ffi/_convert.py:140]() |

Sources: [python/tvm_ffi/cython/object.pxi:242-258](), [tests/python/test_object.py:111-126]()

## Dynamic Class Creation and Reflection

When an object is returned from C++ with a type index not yet registered in Python, the system uses `TypeInfo` metadata to dynamically create a Python class.

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["'I want to access field A on my C++ object'"]
    end
    
    subgraph "Code Entity Space"
        TInfo["TypeInfo (core.pyi)"]
        TField["TypeField (type_info.pxi)"]
        FGet["FieldGetter (type_info.pxi)"]
        FSet["FieldSetter (type_info.pxi)"]
        RegObj["_register_object_by_index (object.pxi)"]
    end
    
    User -->|"triggers"| RegObj
    RegObj -->|"populates"| TInfo
    TInfo -->|"contains"| TField
    TField -->|"provides"| FGet
    TField -->|"provides"| FSet
    FGet -->|"calls C++"| CppGetter["FieldGetter::operator()"]
```

**Type Reflection Metadata:**
- **TypeField**: Contains `name`, `doc`, `metadata`, and accessors (`getter`/`setter`). [python/tvm_ffi/cython/type_info.pxi:58-106]()
- **TypeMethod**: Contains `name`, `doc`, `metadata`, and the FFI `Function`. [python/tvm_ffi/cython/type_info.pxi:110-154]()

Sources: [python/tvm_ffi/cython/object.pxi:310-351](), [python/tvm_ffi/cython/type_info.pxi:58-154]()

## Serialization

TVM-FFI objects support serialization via JSON graph strings.

- **`__getstate__`**: Calls `ffi.ToJSONGraphString` to serialize the object handle. [python/tvm_ffi/cython/object.pxi:131-138]()
- **`__setstate__`**: Calls `ffi.FromJSONGraphString` to restore the object handle. [python/tvm_ffi/cython/object.pxi:140-148]()

Sources: [python/tvm_ffi/cython/object.pxi:127-149](), [python/tvm_ffi/serialization.py:1-24]()

## Object Identity and Equality

- **`id_`**: Returns the integer address of the underlying FFI handle. [python/tvm_ffi/cython/object.pxi:117-125]()
- **`same_as(other)` / `is_(other)`**: Checks if two Python objects point to the same C++ handle. [python/tvm_ffi/cython/object.pxi:163-173]()
- **`__eq__`**: Defaults to `same_as` for handle identity. [python/tvm_ffi/cython/object.pxi:153-154]()
- **`__hash__`**: Returns the integer value of the `chandle`. [python/tvm_ffi/cython/object.pxi:159-161]()

Sources: [python/tvm_ffi/cython/object.pxi:117-173](), [tests/python/test_object.py:176-191]()

---

# Page: Container Types

# Container Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/container/array.h](include/tvm/ffi/container/array.h)
- [include/tvm/ffi/container/container_details.h](include/tvm/ffi/container/container_details.h)
- [include/tvm/ffi/container/dict.h](include/tvm/ffi/container/dict.h)
- [include/tvm/ffi/container/list.h](include/tvm/ffi/container/list.h)
- [include/tvm/ffi/container/map.h](include/tvm/ffi/container/map.h)
- [include/tvm/ffi/container/map_base.h](include/tvm/ffi/container/map_base.h)
- [include/tvm/ffi/container/seq_base.h](include/tvm/ffi/container/seq_base.h)
- [include/tvm/ffi/container/tuple.h](include/tvm/ffi/container/tuple.h)
- [include/tvm/ffi/container/variant.h](include/tvm/ffi/container/variant.h)
- [include/tvm/ffi/dtype.h](include/tvm/ffi/dtype.h)
- [include/tvm/ffi/extra/stl.h](include/tvm/ffi/extra/stl.h)
- [python/tvm_ffi/access_path.py](python/tvm_ffi/access_path.py)
- [python/tvm_ffi/container.py](python/tvm_ffi/container.py)
- [python/tvm_ffi/module.py](python/tvm_ffi/module.py)
- [tests/python/cpp_src/test_stl.cc](tests/python/cpp_src/test_stl.cc)
- [tests/python/test_container.py](tests/python/test_container.py)
- [tests/python/test_stl.py](tests/python/test_stl.py)

</details>



## Purpose and Scope

This page documents the Python API for TVM-FFI's container types: `Array`, `Map`, `List`, `Dict`, and `Tuple`. These containers provide efficient, reference-counted storage for FFI objects and implement copy-on-write semantics for safe mutation. This page covers Python-level usage, conversion from native Python types, iteration, serialization, and performance considerations.

For C++ implementation details of these containers, see [5.3 Container Types in C++](). For the underlying object system that enables reference counting, see [4.2 Object System]().

---

## Container Type Overview

TVM-FFI provides primary container types that bridge Python and C++:

| Container | Python Analog | C++ Implementation | Use Case |
|-----------|---------------|-------------------|----------|
| `Array` | `list` / `tuple` | `ArrayObj` | Ordered sequence of heterogeneous elements |
| `Map` | `dict` | `MapObj` (SmallMapObj/DenseMapObj) | Key-value associative storage |
| `List` | `list` | `ListObj` | Mutable sequence of values |
| `Dict` | `dict` | `DictObj` | Mutable key-value storage |
| `Tuple` | `tuple` | `ArrayObj` (typed wrapper) | Fixed-size typed tuple |

All containers:
- Store elements as `Any` (type-erased values) [include/tvm/ffi/any.h:27-35]()
- Support reference counting via `Object` base class [python/tvm_ffi/container.py:171-171]()
- Implement copy-on-write semantics for mutations [include/tvm/ffi/container/array.h:200-208]()
- Are picklable for serialization [python/tvm_ffi/container.py:205-206]()
- Can contain nested containers and opaque Python objects [tests/python/test_container.py:66-74]()

**Container Type Hierarchy**

```mermaid
graph TB
    subgraph "Python Layer"
        PyList["list"]
        PyDict["dict"]
        PyTuple["tuple"]
        PyStr["str"]
    end
    
    subgraph "TVM-FFI Container Layer"
        Array["Array (python/tvm_ffi/container.py)"]
        Map["Map (python/tvm_ffi/container.py)"]
        Tuple["Tuple (include/tvm/ffi/container/tuple.h)"]
        String["String (include/tvm/ffi/string.h)"]
    end
    
    subgraph "C++ Object Layer"
        ArrayObj["ArrayObj (include/tvm/ffi/container/array.h)"]
        MapObj["MapObj (include/tvm/ffi/container/map.h)"]
        SmallMapObj["SmallMapObj (include/tvm/ffi/container/map_base.h)"]
        DenseMapObj["DenseMapObj (include/tvm/ffi/container/map_base.h)"]
        Object["Object (include/tvm/ffi/object.h)"]
    end
    
    PyList -->|"convert()"| Array
    PyDict -->|"convert()"| Map
    PyTuple -->|"convert()"| Tuple
    PyStr -->|"automatic"| String
    
    Array -->|"inherits"| Object
    Map -->|"inherits"| Object
    
    Array -->|"data_"| ArrayObj
    Map -->|"data_"| MapObj
    MapObj --> SmallMapObj
    MapObj --> DenseMapObj
    ArrayObj -->|"inherits"| Object
```
Sources: [python/tvm_ffi/container.py:171-171](), [include/tvm/ffi/container/array.h:46-46](), [include/tvm/ffi/container/map.h:40-40](), [include/tvm/ffi/container/tuple.h:45-46]()

---

## Array

`Array` is an ordered, dynamically-sized container analogous to Python's `list`. It represents a sequence of values in the FFI [python/tvm_ffi/container.py:171-172]().

### Creation and Conversion

Arrays can be created by converting Python sequences using `tvm_ffi.convert()` or by passing an iterable to the constructor [python/tvm_ffi/container.py:208-210]():

```python
import tvm_ffi

# From list
arr = tvm_ffi.convert([1, 2, 3])
assert isinstance(arr, tvm_ffi.Array)

# Direct constructor
arr2 = tvm_ffi.Array([4, 5, 6])
```

Arrays automatically handle nested structures, including maps and other arrays [tests/python/test_container.py:66-74]().

### Indexing and Slicing

`Array` supports standard Python indexing and slicing. Slicing returns a Python `list` rather than a new `Array` [python/tvm_ffi/container.py:221-222](), [tests/python/test_container.py:44-44]().

```python
arr = tvm_ffi.convert([10, 20, 30, 40])

# Positive and negative indexing
assert arr[0] == 10
assert arr[-1] == 40

# Slicing returns Python list
slice_result = arr[1:3]
assert isinstance(slice_result, list)
```

Indexing is handled by `getitem_helper` which performs bounds checking and index normalization [python/tvm_ffi/container.py:121-167]().

### Concatenation

Arrays support concatenation with other `Array` objects or Python sequences using the `+` operator [tests/python/test_container.py:202-211]().

```python
a = tvm_ffi.Array([1, 2, 3])
b = [4, 5, 6]
c = a + b # Results in a new Array
```

Sources: [python/tvm_ffi/container.py:218-222](), [tests/python/test_container.py:147-201]()

---

## Map

`Map` is an associative container for `NodeRef` pairs. It implements copy-on-write semantics [include/tvm/ffi/container/map.h:54-56]().

### Implementation: Small vs Dense

TVM-FFI uses two internal implementations for maps based on size:
1. **SmallMapObj**: Optimized for maps with very few elements (typically $\le 4$).
2. **DenseMapObj**: A hash-table based implementation for larger maps.

The transition between these implementations is handled automatically by the C++ layer [include/tvm/ffi/container/map.h:208-215]().

### Key-Value Access

Maps provide dictionary-like access in Python. Accessing a missing key raises a `KeyError` [tests/python/test_container.py:126-129]().

```python
amap = tvm_ffi.convert({3: 2, 4: 3})
assert 3 in amap
assert amap[3] == 2

# get() with default support
val = amap.get(5, -1)
```

Sources: [include/tvm/ffi/container/map.h:197-205](), [tests/python/test_container.py:77-87]()

---

## Tuple

`Tuple` is a typed container similar to `std::tuple`, backed by an `ArrayObj` [include/tvm/ffi/container/tuple.h:22-23](). It is used for fixed-size sequences where types are known at compile-time in C++.

### C++ Interface
In C++, elements are accessed via the `get<I>()` method [include/tvm/ffi/container/tuple.h:145-151]().

```cpp
// C++ Example
tvm::ffi::Tuple<int, float> t(1, 2.5f);
int i = t.get<0>();
```

### Python Interface
In Python, these are typically converted to or from Python `tuple` objects during FFI calls [tests/python/test_stl.py:33-33]().

Sources: [include/tvm/ffi/container/tuple.h:45-46](), [include/tvm/ffi/container/tuple.h:145-151]()

---

## Copy-on-Write (COW) Semantics

Containers implement **In-place Copy-on-Write**. A method that would mutate the container first checks if the reference count is exactly 1 [include/tvm/ffi/container/array.h:200-208]().

1. **Unique Reference**: If `ref_count == 1`, the container is updated in-place.
2. **Shared Reference**: If `ref_count > 1`, a new copy of the underlying `Object` is created before mutation.

This optimization ensures that mutation is safe (doesn't affect other references) while remaining efficient for uniquely owned containers [include/tvm/ffi/container/array.h:205-208]().

**COW Flow in C++**
```mermaid
sequenceDiagram
    participant Ref as ObjectRef (Array/Map)
    participant Obj as Underlying Obj (ArrayObj/MapObj)
    
    Ref->>Ref: Mutate Operation (e.g. Set)
    Ref->>Ref: CopyIfNotUnique()
    Note over Ref: Check ref_count
    alt ref_count > 1
        Ref->>Obj: CopyFrom()
        Obj-->>Ref: New Object Instance
        Ref->>Ref: data_ = new_instance
    else ref_count == 1
        Note over Ref: Continue in-place
    end
    Ref->>Obj: Perform Mutation
```
Sources: [include/tvm/ffi/container/array.h:569-583](), [include/tvm/ffi/container/map.h:218-228]()

---

## Serialization

Containers are integrated with Python's `pickle` module and TVM-FFI's deep copy mechanism.

- **Deep Copy**: Arrays and Maps support `__deepcopy__` via `_ffi_api.DeepCopy` [python/tvm_ffi/container.py:205-206]().
- **Pickle**: Containers can be serialized and restored, preserving their structure [tests/python/test_container.py:141-145]().

```python
import pickle
a = tvm_ffi.convert([1, 2, 3])
b = pickle.loads(pickle.dumps(a))
assert str(b) == "(1, 2, 3)"
```

Sources: [python/tvm_ffi/container.py:205-206](), [tests/python/test_container.py:141-145]()

---

## Conversion from Python Types

The `tvm_ffi.convert` function is the primary entry point for mapping Python types to FFI containers [python/tvm_ffi/container.py:173-174]().

| Python Type | FFI Target | Logic |
| :--- | :--- | :--- |
| `list` | `Array` | Recursive conversion of elements [python/tvm_ffi/container.py:173-174]() |
| `tuple` | `Array` | Mapped to `Array` in most contexts [python/tvm_ffi/container.py:173-174]() |
| `dict` | `Map` | Mapped to `Map` (or `Dict` if mutable) [tests/python/test_container.py:102-109]() |
| `str` | `String` | Handled via `PyNativeObject` [include/tvm/ffi/dtype.h:135-139]() |

**Opaque Object Handling**: Python objects that do not have a direct FFI mapping can still be stored in containers as opaque objects [tests/python/test_container.py:89-109]().

Sources: [python/tvm_ffi/container.py:171-174](), [tests/python/test_container.py:89-109]()

---

# Page: Tensors & Device Management

# Tensors & Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/abi_overview.rst](docs/concepts/abi_overview.rst)
- [docs/concepts/any.rst](docs/concepts/any.rst)
- [docs/concepts/exception_handling.rst](docs/concepts/exception_handling.rst)
- [docs/concepts/func_module.rst](docs/concepts/func_module.rst)
- [docs/concepts/object_and_class.rst](docs/concepts/object_and_class.rst)
- [docs/concepts/tensor.rst](docs/concepts/tensor.rst)
- [examples/abi_overview/example_code.c](examples/abi_overview/example_code.c)
- [include/tvm/ffi/container/shape.h](include/tvm/ffi/container/shape.h)
- [include/tvm/ffi/container/tensor.h](include/tvm/ffi/container/tensor.h)
- [python/tvm_ffi/_tensor.py](python/tvm_ffi/_tensor.py)
- [python/tvm_ffi/cython/base.pxi](python/tvm_ffi/cython/base.pxi)
- [python/tvm_ffi/cython/function.pxi](python/tvm_ffi/cython/function.pxi)
- [python/tvm_ffi/cython/tensor.pxi](python/tvm_ffi/cython/tensor.pxi)
- [python/tvm_ffi/cython/tvm_ffi_python_helpers.h](python/tvm_ffi/cython/tvm_ffi_python_helpers.h)
- [src/ffi/tensor.cc](src/ffi/tensor.cc)
- [tests/cpp/test_tensor.cc](tests/cpp/test_tensor.cc)
- [tests/python/test_device.py](tests/python/test_device.py)
- [tests/python/test_function.py](tests/python/test_function.py)
- [tests/python/test_tensor.py](tests/python/test_tensor.py)
- [tests/scripts/benchmark_dlpack.py](tests/scripts/benchmark_dlpack.py)

</details>



This page covers working with tensors and devices in TVM-FFI. It explains the `Tensor`, `Device`, and `Shape` classes, the DLPack protocol for cross-framework tensor exchange, and device-specific operations including stream management.

**Scope**: This page focuses on the Python and C++ APIs for tensor and device operations. For DLPack integration details, see [6.1](). For PyTorch-specific optimizations, see [6.2]().

## Core Tensor System Architecture

The tensor system consists of three primary Python classes that wrap underlying C++ objects and standard DLPack structures.

```mermaid
graph TB
    subgraph "Python Layer"
        PyTensor["Tensor<br/>(ObjectRef wrapper)"]
        PyDevice["Device<br/>(cdef class)"]
        PyShape["Shape<br/>(tuple subclass)"]
    end
    
    subgraph "C++ Layer"
        TensorObj["TensorObj<br/>(inherits Object & DLTensor)"]
        DLTensor["DLTensor struct<br/>(DLPack standard)"]
        DLDevice["DLDevice struct<br/>(device_type, device_id)"]
    end
    
    subgraph "DLPack Protocol"
        DLManagedTensor["DLManagedTensor<br/>(pre-v1.0)"]
        DLManagedTensorVersioned["DLManagedTensorVersioned<br/>(v1.0+)"]
    end
    
    PyTensor --> TensorObj
    TensorObj --|"inherits"| DLTensor
    PyDevice --> DLDevice
    PyShape --> TensorObj
    
    TensorObj --> DLManagedTensor
    TensorObj --> DLManagedTensorVersioned
    
    DLTensor --> DLDevice
```

**Sources**: [python/tvm_ffi/_tensor.py:1-114](), [include/tvm/ffi/container/tensor.h:125-175](), [python/tvm_ffi/cython/base.pxi:27-124]()

## Device Class

### Device Representation

The `Device` class represents a compute device. It wraps a `DLDevice` struct from the DLPack standard, consisting of a `device_type` (integer code) and `device_id` (device index).

```mermaid
graph LR
    subgraph "Device Creation Space"
        StringInput["'cuda:0'<br/>'cpu'<br/>'rocm:1'"]
        IntInput["device_type: int<br/>device_id: int"]
        EnumInput["DLDeviceType enum"]
    end
    
    subgraph "Code Entity Space"
        DeviceInit["Device.__init__"]
        Parser["_DEVICE_NAME_TO_TYPE"]
        DLDeviceStruct["DLDevice struct"]
    end
    
    StringInput --> DeviceInit
    IntInput --> DeviceInit
    EnumInput --> DeviceInit
    
    DeviceInit --> Parser
    Parser --> DLDeviceStruct
    
    DLDeviceStruct --> Properties["Properties:<br/>.type (str)<br/>.index (int)<br/>.dlpack_device_type()"]
```

**Sources**: [python/tvm_ffi/cython/base.pxi:54-56](), [python/tvm_ffi/_tensor.py:81-110]()

### Creating Devices

The `device()` function provides a convenient way to construct `Device` objects in Python:

```python
# String notation (device_type:device_id)
dev = tvm_ffi.device("cuda:0")
dev = tvm_ffi.device("cpu")  # device_id defaults to 0

# Explicit device type and index
dev = tvm_ffi.device("cuda", 0)
dev = tvm_ffi.device(tvm_ffi.DLDeviceType.kDLCUDA, 0)
```

**Sources**: [python/tvm_ffi/_tensor.py:81-110](), [tests/python/test_function.py:62-69]()

### Device Type Enumeration

The `DLDeviceType` enum maps device type names to integer codes defined by the DLPack standard [python/tvm_ffi/cython/base.pxi:31-47]():

| Device Type | Integer Code | Description |
|-------------|--------------|-------------|
| `kDLCPU` | 1 | CPU device |
| `kDLCUDA` | 2 | NVIDIA CUDA GPU |
| `kDLCUDAHost` | 3 | CUDA pinned host memory |
| `kDLOpenCL` | 4 | OpenCL device |
| `kDLVulkan` | 7 | Vulkan device |
| `kDLMetal` | 8 | Apple Metal |
| `kDLROCM` | 10 | AMD ROCm GPU |
| `kDLCUDAManaged` | 13 | CUDA unified memory |

**Sources**: [python/tvm_ffi/cython/base.pxi:31-47]()

## Shape Class

The `Shape` class is a tuple subclass that represents tensor dimensions. It maintains a cached FFI object representation to avoid repeated conversions during FFI calls.

```python
# Create from tuple
shape = tvm_ffi.Shape((10, 8, 4, 2))

# Acts as a tuple
assert isinstance(shape, tuple)
assert shape[0] == 10
```

When a `Shape` object is returned from an FFI call, it is automatically constructed via `__from_tvm_ffi_object__`, which extracts the Python tuple and caches the original FFI object [python/tvm_ffi/_tensor.py:73-78]().

**Sources**: [python/tvm_ffi/_tensor.py:37-79](), [tests/python/test_tensor.py:50-64]()

## Tensor Class

### Tensor Overview

The `Tensor` class is the primary container for n-dimensional array data. In C++, `TensorObj` inherits from both `Object` (for lifecycle management) and `DLTensor` (for DLPack compatibility) [include/tvm/ffi/container/tensor.h:125-126]().

```mermaid
graph TB
    subgraph "Tensor Data Structure"
        TensorObj["TensorObj"]
        DLTensorStruct["DLTensor"]
    end
    
    subgraph "DLTensor Fields [dlpack/dlpack.h]"
        Data["void* data"]
        Device["DLDevice device"]
        Ndim["int ndim"]
        Dtype["DLDataType dtype"]
        Shape["int64_t* shape"]
        Strides["int64_t* strides"]
        ByteOffset["uint64_t byte_offset"]
    end
    
    TensorObj --|"is a"| DLTensorStruct
    
    DLTensorStruct --> Data
    DLTensorStruct --> Device
    DLTensorStruct --> Ndim
    DLTensorStruct --> Dtype
    DLTensorStruct --> Shape
    DLTensorStruct --> Strides
    DLTensorStruct --> ByteOffset
```

**Sources**: [include/tvm/ffi/container/tensor.h:125-175](), [python/tvm_ffi/cython/base.pxi:58-65]()

### Tensor Properties (C++)

The `Tensor` class provides several utility methods for metadata inspection:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `data_ptr()` | `void*` | Base pointer to the tensor's data |
| `dtype()` | `DLDataType` | Element data type |
| `device()` | `DLDevice` | Device type and ID |
| `shape()` | `ShapeView` | View of the shape array |
| `strides()` | `ShapeView` | View of the strides array |
| `numel()` | `int64_t` | Total number of elements |
| `ndim()` | `int32_t` | Number of dimensions |
| `IsContiguous()` | `bool` | Check if memory layout is contiguous |

**Sources**: [include/tvm/ffi/container/tensor.h:264-340](), [tests/cpp/test_tensor.cc:52-92]()

### Tensor Creation Methods

Tensors can be created through multiple paths depending on the data source and allocation strategy.

#### Custom Allocators (C++)
The `FromNDAlloc` static method allows creating tensors with custom allocation strategies:

```cpp
struct CPUNDAlloc {
  void AllocData(DLTensor* tensor) { tensor->data = malloc(GetDataSize(*tensor)); }
  void FreeData(DLTensor* tensor) { free(tensor->data); }
};

Tensor nd = Tensor::FromNDAlloc(CPUNDAlloc(), {1, 2, 3}, dtype, device);
```

**Sources**: [include/tvm/ffi/container/tensor.h:352-360](), [tests/cpp/test_tensor.cc:26-33]()

#### Environment Allocator (C++)
`FromEnvAlloc` uses the framework's registered allocator (e.g., PyTorch's allocator when running inside a PyTorch environment) [include/tvm/ffi/container/tensor.h:384-395]().

```cpp
Tensor tensor = Tensor::FromEnvAlloc(TVMFFIEnvTensorAlloc, {1, 2, 3}, dtype, device);
```

**Sources**: [include/tvm/ffi/container/tensor.h:384-395](), [tests/cpp/test_tensor.cc:149-173]()

### DLPack Integration

TVM-FFI standardizes on **DLPack** for cross-library tensor interchange.

#### Import from Python
Tensors can be imported from NumPy, PyTorch, or any object implementing the `__dlpack__` protocol [python/tvm_ffi/cython/tensor.pxi:127-183]().

```python
import numpy as np
import tvm_ffi

data = np.zeros((10, 8), dtype="int16")
x = tvm_ffi.from_dlpack(data)
```

#### Export from C++
A `TensorObj` can be moved to a `DLManagedTensor` or `DLManagedTensorVersioned` for export to other frameworks [include/tvm/ffi/container/tensor.h:136-160]().

```cpp
DLManagedTensor* dlpack = tensor.ToDLPack();
DLManagedTensorVersioned* dlpack_v = tensor.ToDLPackVersioned();
```

**Sources**: [include/tvm/ffi/container/tensor.h:136-160](), [python/tvm_ffi/cython/tensor.pxi:127-183](), [tests/python/test_tensor.py:35-48]()

## TensorView Class

`TensorView` is a non-owning view of tensor data. It stores only the `DLTensor` struct by value, without maintaining a reference count. This is ideal for function parameters where ownership transfer is not required [docs/concepts/tensor.rst:48-52]().

```cpp
void MyKernel(tvm::ffi::TensorView input, tvm::ffi::TensorView output) {
  float* in_ptr = static_cast<float*>(input.data_ptr());
  // ... process data ...
}
```

**Sources**: [include/tvm/ffi/container/tensor.h:487-628](), [docs/concepts/tensor.rst:77-88]()

## Stream Management

TVM-FFI provides thread-local stream management to coordinate device-specific operations.

```mermaid
graph TB
    subgraph "Stream Management Entities"
        PyStreamCtx["StreamContext (Python)"]
        TorchStreamCtx["use_torch_stream (Python)"]
        EnvSetStream["TVMFFIEnvSetStream (C API)"]
        EnvContext["EnvContext (C++ ThreadLocal)"]
    end
    
    PyStreamCtx --> EnvSetStream
    TorchStreamCtx --> PyStreamCtx
    EnvSetStream --> EnvContext
    
    EnvContext -->|"manages"| StreamTable["stream_table_[device_type][device_id]"]
```

**Sources**: [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:94-116](), [python/tvm_ffi/cython/function.pxi:165-184]()

### Python Stream Contexts

The `StreamContext` class manages stream setup and restoration in a thread-safe manner.

```python
from tvm_ffi import StreamContext, device

dev = device("cuda:0")
with StreamContext(dev, raw_stream_handle):
    # Operations in this block use the specified stream
    pass
```

For PyTorch integration, `use_torch_stream` automatically synchronizes the current PyTorch stream with the TVM-FFI environment [python/tvm_ffi/cython/function.pxi:168-184]().

**Sources**: [python/tvm_ffi/cython/function.pxi:165-184](), [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:94-116]()

## Utility Functions

### Data Size Calculation
`GetDataSize` computes the bytes required for a tensor, handling sub-byte types (like `uint1`/bool) specifically [include/tvm/ffi/container/tensor.h:99-108]().

```cpp
inline size_t GetDataSize(size_t numel, DLDataType dtype) {
  if (dtype.code == kDLUInt && dtype.bits == 1 && dtype.lanes == 1) {
    return numel; // bool usually stored as uint8_t
  }
  return static_cast<size_t>((static_cast<uint64_t>(numel) * dtype.bits * dtype.lanes + 7) / 8);
}
```

**Sources**: [include/tvm/ffi/container/tensor.h:99-122]()

### Alignment Check
`IsAligned` checks if the tensor data pointer is aligned to a given boundary, accounting for the `byte_offset` [include/tvm/ffi/container/tensor.h:83-90]().

```cpp
inline bool IsAligned(const DLTensor& arr, size_t alignment) {
  if (IsDirectAddressDevice(arr.device)) {
    return (reinterpret_cast<size_t>(static_cast<char*>(arr.data) + arr.byte_offset) % alignment == 0);
  } else {
    return arr.byte_offset % alignment == 0;
  }
}
```

**Sources**: [include/tvm/ffi/container/tensor.h:83-90](), [include/tvm/ffi/container/tensor.h:47-50]()

---

# Page: Data Types & Conversion

# Data Types & Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm_ffi/_convert.py](python/tvm_ffi/_convert.py)
- [python/tvm_ffi/_dtype.py](python/tvm_ffi/_dtype.py)
- [python/tvm_ffi/cython/device.pxi](python/tvm_ffi/cython/device.pxi)
- [python/tvm_ffi/cython/dtype.pxi](python/tvm_ffi/cython/dtype.pxi)
- [python/tvm_ffi/cython/error.pxi](python/tvm_ffi/cython/error.pxi)
- [python/tvm_ffi/cython/string.pxi](python/tvm_ffi/cython/string.pxi)
- [python/tvm_ffi/error.py](python/tvm_ffi/error.py)
- [python/tvm_ffi/libinfo.py](python/tvm_ffi/libinfo.py)
- [python/tvm_ffi/serialization.py](python/tvm_ffi/serialization.py)
- [python/tvm_ffi/stream.py](python/tvm_ffi/stream.py)
- [src/ffi/dtype.cc](src/ffi/dtype.cc)
- [tests/cpp/test_dtype.cc](tests/cpp/test_dtype.cc)
- [tests/python/test_dtype.py](tests/python/test_dtype.py)
- [tests/python/test_stream.py](tests/python/test_stream.py)

</details>



## Purpose and Scope

This document describes the data type system in TVM-FFI, which provides a unified representation of data types across different frameworks (NumPy, PyTorch, ml_dtypes) using the DLPack `DLDataType` standard. It covers the `DataType` Python class, the `DataTypeCode` enumeration, cross-framework conversions, and the `TypeSchema` system used for type reflection and metadata.

For information about tensors that use these data types, see [Tensors & Device Management](#4.4). For type reflection and metadata on Object types, see [Type Reflection & Metadata](#6.4).

---

## Data Type Architecture

The TVM-FFI data type system bridges Python type representations with the DLPack `DLDataType` C struct, enabling zero-copy interoperability across frameworks.

Title: Data Type Conversion and Flow
```mermaid
graph TB
    subgraph "Framework Types"
        NPDtype["numpy.dtype"]
        TorchDtype["torch.dtype"]
        MLDtype["ml_dtypes types"]
    end
    
    subgraph "TVM-FFI Type Layer"
        DataType["DataType (Cython)"]
        dtype_wrapper["dtype (Python wrapper)"]
        DLDataType["DLDataType (C struct)"]
        DataTypeCode["DataTypeCode enum"]
    end
    
    subgraph "Conversion Tables"
        NPTable["NUMPY_DTYPE_TO_DL_DATA_TYPE"]
        TorchTable["TORCH_DTYPE_TO_DL_DATA_TYPE"]
        MLTable["MLDTYPES_DTYPE_TO_DL_DATA_TYPE"]
    end
    
    subgraph "C API"
        FromString["TVMFFIDataTypeFromString"]
        ToString["TVMFFIDataTypeToString"]
    end
    
    NPDtype -->|"_convert_numpy_dtype_to_ffi_dtype"| NPTable
    TorchDtype -->|"_convert_torch_dtype_to_ffi_dtype"| TorchTable
    MLDtype -->|ml_dtypes conversion| MLTable
    
    NPTable --> DataType
    TorchTable --> DataType
    MLTable --> DataType
    
    dtype_wrapper -->|"holds"| DataType
    DataType -->|"wraps"| DLDataType
    DLDataType -->|"code field"| DataTypeCode
    
    FromString --> DLDataType
    DLDataType --> ToString
    
    DataType -->|"str() calls"| ToString
    DataType -->|"__init__ calls"| FromString
```

**Sources:** [python/tvm_ffi/cython/dtype.pxi:64-234](), [python/tvm_ffi/_dtype.py:50-97]()

---

## DLDataType Structure

The `DLDataType` struct from the DLPack specification consists of three fields. In TVM-FFI, this is managed via the `DataType` Cython class [python/tvm_ffi/cython/dtype.pxi:64-83]().

| Field | Type | Description |
|-------|------|-------------|
| `code` | `uint8_t` | Type code identifying the data type category [python/tvm_ffi/cython/dtype.pxi:112]() |
| `bits` | `uint8_t` | Number of bits per element [python/tvm_ffi/cython/dtype.pxi:117]() |
| `lanes` | `uint16_t` | Number of vector lanes (1 for scalar, >1 for SIMD) [python/tvm_ffi/cython/dtype.pxi:122]() |

Example representations:
- `float32`: code=2 (floating point), bits=32, lanes=1
- `float32x4`: code=2, bits=32, lanes=4 (SIMD vector)
- `int8`: code=0 (signed int), bits=8, lanes=1
- `bool`: code=6, bits=8, lanes=1

**Sources:** [python/tvm_ffi/cython/dtype.pxi:110-123](), [python/tvm_ffi/_dtype.py:28-48]()

---

## DataType Class

TVM-FFI provides two levels of data type representation:
1. `tvm_ffi.core.DataType`: A low-level Cython wrapper around `DLDataType` [python/tvm_ffi/cython/dtype.pxi:64]().
2. `tvm_ffi.dtype`: A user-facing Python class that subclasses `str` and carries the internal FFI representation [python/tvm_ffi/_dtype.py:50]().

### Construction

Title: DataType Initialization Sequence
```mermaid
graph LR
    StringInput["dtype string<br/>'float32'"]
    ByteArrayArg["ByteArrayArg"]
    CAPI["TVMFFIDataTypeFromString"]
    DLDataType["DLDataType struct"]
    DataTypeObj["DataType instance"]
    
    StringInput --> ByteArrayArg
    ByteArrayArg --> CAPI
    CAPI --> DLDataType
    DLDataType --> DataTypeObj
```

The `DataType.__init__` method parses a dtype string (e.g., `"float32"`, `"int8x4"`) via the C API function `TVMFFIDataTypeFromString` [python/tvm_ffi/cython/dtype.pxi:85-87](). Users should typically use `tvm_ffi.dtype(string)` which performs this lookup [python/tvm_ffi/_dtype.py:93-97]().

**Sources:** [python/tvm_ffi/cython/dtype.pxi:85-88](), [python/tvm_ffi/_dtype.py:93-97]()

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `type_code` | `int` | The integer `DLDataTypeCode` [python/tvm_ffi/_dtype.py:216-240]() |
| `bits` | `int` | Number of bits of the scalar base type [python/tvm_ffi/_dtype.py:242-264]() |
| `lanes` | `int` | Number of lanes (for vector types) [python/tvm_ffi/_dtype.py:266-288]() |
| `itemsize` | `int` | Size in bytes: `(bits * lanes + 7) // 8` [python/tvm_ffi/cython/dtype.pxi:139]() |

**Note:** `itemsize` raises `ValueError` for scalable vector types where lanes < 0 [python/tvm_ffi/cython/dtype.pxi:137-138]().

**Sources:** [python/tvm_ffi/cython/dtype.pxi:110-140](), [python/tvm_ffi/_dtype.py:187-288]()

### String Representation

The `DataType.__str__` method calls `TVMFFIDataTypeToString` to produce canonical string representations [python/tvm_ffi/cython/dtype.pxi:141-155](). The C++ implementation in `src/ffi/dtype.cc` handles the formatting of base types and vector suffixes like `x4` or `xvscalexN` [src/ffi/dtype.cc:162-189]().

**Sources:** [python/tvm_ffi/cython/dtype.pxi:141-155](), [src/ffi/dtype.cc:162-189]()

---

## DataTypeCode Enumeration

The `DataTypeCode` identifies the category of the data type. TVM-FFI supports standard DLPack codes and several extended float formats.

| Code | Enum Name | Description |
|------|-----------|-------------|
| 0 | `INT` | Signed integer [python/tvm_ffi/_dtype.py:31]() |
| 1 | `UINT` | Unsigned integer [python/tvm_ffi/_dtype.py:32]() |
| 2 | `FLOAT` | IEEE floating point [python/tvm_ffi/_dtype.py:33]() |
| 3 | `HANDLE` | Opaque handle [python/tvm_ffi/_dtype.py:34]() |
| 4 | `BFLOAT` | BFloat16 [python/tvm_ffi/_dtype.py:35]() |
| 6 | `BOOL` | Boolean [python/tvm_ffi/_dtype.py:36]() |
| 7-17 | Float8/6/4 | Specialized formats (e.g., `Float8E4M3FN`, `Float4E2M1FN`) [python/tvm_ffi/_dtype.py:37-47]() |

**Sources:** [python/tvm_ffi/_dtype.py:28-47](), [src/ffi/dtype.cc:77-153]()

---

## Cross-Framework Type Conversion

TVM-FFI provides automatic conversion from NumPy, PyTorch, and ml_dtypes to `tvm_ffi.dtype` via the `convert` utility [python/tvm_ffi/_convert.py:40]().

### Conversion Logic

The `convert` function handles dtypes as follows:
1. **PyTorch**: If the value is a `torch.dtype`, it calls `_convert_torch_dtype_to_ffi_dtype` [python/tvm_ffi/_convert.py:114-115]().
2. **NumPy**: If the value is a `numpy.dtype`, it calls `_convert_numpy_dtype_to_ffi_dtype` [python/tvm_ffi/_convert.py:116-117]().
3. **DLPack Protocol**: If the object has `__dlpack_data_type__`, it constructs a `DataType` from the returned tuple [python/tvm_ffi/_convert.py:118-122]().

### Framework Mapping Tables

TVM-FFI maintains internal mapping dictionaries in `dtype.pxi`:
- `TORCH_DTYPE_TO_DL_DATA_TYPE` [python/tvm_ffi/cython/dtype.pxi:170]()
- `NUMPY_DTYPE_TO_DL_DATA_TYPE` [python/tvm_ffi/cython/dtype.pxi:171]()
- `MLDTYPES_DTYPE_TO_DL_DATA_TYPE` [python/tvm_ffi/cython/dtype.pxi:172]()

Title: Framework DType Mapping Entities
```mermaid
graph TD
    subgraph "Framework Entities"
        torch_dt["torch.float32"]
        numpy_dt["numpy.dtype('int32')"]
        ml_dt["ml_dtypes.bfloat16"]
    end

    subgraph "Conversion Logic (dtype.pxi)"
        conv_torch["_convert_torch_dtype_to_ffi_dtype"]
        conv_np["_convert_numpy_dtype_to_ffi_dtype"]
        make_dl["make_dtype_from_dl_data_type"]
    end

    subgraph "FFI Result"
        ffi_dt["tvm_ffi.dtype"]
    end

    torch_dt --> conv_torch
    numpy_dt --> conv_np
    ml_dt --> conv_np
    conv_torch --> make_dl
    conv_np --> make_dl
    make_dl --> ffi_dt
```

**Sources:** [python/tvm_ffi/cython/dtype.pxi:170-234](), [python/tvm_ffi/_convert.py:114-122]()

---

## TypeSchema System

The `TypeSchema` system (defined in `python/tvm_ffi/cython/type_info.pxi`) is used for runtime reflection of function signatures and object fields.

### Structure and Representation
A `TypeSchema` consists of an `origin` (the base type name) and optional `args` (for generic types like `list[int]`) [python/tvm_ffi/cython/type_info.pxi:89-105]().

Common origin mappings from C++ to Python include:
- `ffi.Array` -> `list`
- `ffi.Map` -> `dict`
- `ffi.Function` -> `Callable`
- `DataType` -> `dtype`

**Sources:** [python/tvm_ffi/cython/type_info.pxi:62-151]()

---

## Usage Examples

### Creating and Manipulating DTypes
```python
import tvm_ffi

# Create from string
f32 = tvm_ffi.dtype("float32")
assert f32.bits == 32

# Create vector type
v4f32 = f32.with_lanes(4)
assert str(v4f32) == "float32x4"
assert v4f32.itemsize == 16

# Create from DLPack triple (code, bits, lanes)
f16 = tvm_ffi.dtype.from_dlpack_data_type((2, 16, 1))
assert f16 == "float16"
```

### Automatic Conversion in FFI Calls
When calling a global function, Python types are automatically converted to FFI-compatible dtypes:
```python
import torch
import tvm_ffi

fecho = tvm_ffi.get_global_func("testing.echo")
# torch.int32 is converted to tvm_ffi.dtype("int32") inside the FFI layer
result = fecho(torch.int32)
assert isinstance(result, tvm_ffi.dtype)
assert result == "int32"
```

**Sources:** [python/tvm_ffi/_dtype.py:64-81](), [python/tvm_ffi/_dtype.py:146-169](), [tests/python/test_dtype.py:103-123]()

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/extra/module.h](include/tvm/ffi/extra/module.h)
- [python/tvm_ffi/access_path.py](python/tvm_ffi/access_path.py)
- [python/tvm_ffi/container.py](python/tvm_ffi/container.py)
- [python/tvm_ffi/module.py](python/tvm_ffi/module.py)
- [src/ffi/extra/env_c_api.cc](src/ffi/extra/env_c_api.cc)
- [src/ffi/extra/library_module.cc](src/ffi/extra/library_module.cc)
- [src/ffi/extra/library_module_dynamic_lib.cc](src/ffi/extra/library_module_dynamic_lib.cc)
- [src/ffi/extra/library_module_system_lib.cc](src/ffi/extra/library_module_system_lib.cc)
- [src/ffi/extra/module.cc](src/ffi/extra/module.cc)
- [src/ffi/extra/module_internal.h](src/ffi/extra/module_internal.h)
- [src/ffi/function.cc](src/ffi/function.cc)
- [tests/python/test_container.py](tests/python/test_container.py)

</details>



## Purpose and Scope

The Module System provides mechanisms for loading and executing dynamically linked code in TVM-FFI. This includes loading pre-compiled shared libraries (`.so`, `.dll`, `.dylib`), accessing system-wide libraries, and dynamically compiling inline C++/CUDA source code at runtime. The system manages function discovery, module properties, and integration with the execution environment.

**Sources:** [python/tvm_ffi/module.py:1-334](), [src/ffi/extra/module.h:1-210](), [src/ffi/extra/module.cc:1-198]()

---

## System Architecture

The Module System operates by wrapping platform-specific dynamic library loading (DSO) or system symbol registries into a unified `Module` object.

### Logic Flow for Module Loading and Discovery

```mermaid
graph TB
    subgraph "Input Sources"
        PreCompiled["Pre-compiled Library<br/>.so / .dll / .dylib"]
        SystemSym["System Symbols<br/>TVMFFIEnvModRegisterSystemLibSymbol"]
        InlineSrc["Inline Source<br/>C++/CUDA Strings"]
    end
    
    subgraph "Loading Logic"
        LoadModule["load_module(path)<br/>python/tvm_ffi/module.py:308"]
        LoadFromFile["Module::LoadFromFile<br/>src/ffi/extra/module.cc:138"]
        DSOLoad["DSOLibrary::Load<br/>src/ffi/extra/library_module_dynamic_lib.cc:89"]
        SysLib["system_lib(prefix)<br/>python/tvm_ffi/module.py:283"]
    end
    
    subgraph "Core Entities"
        ModuleObj["ModuleObj (C++)<br/>src/ffi/extra/module.h:43"]
        Library["Library (C++)<br/>src/ffi/extra/module_internal.h:42"]
        GlobalFuncTable["GlobalFunctionTable<br/>src/ffi/function.cc:51"]
    end
    
    subgraph "Function Discovery"
        GetFunc["GetFunction(name)<br/>src/ffi/extra/library_module.cc:45"]
        LookupImports["TVMFFIEnvModLookupFromImports<br/>src/ffi/extra/module_internal.h:69"]
        Metadata["GetFunctionMetadata<br/>src/ffi/extra/library_module.cc:61"]
    end

    PreCompiled --> LoadModule
    LoadModule --> LoadFromFile
    LoadFromFile --> DSOLoad
    DSOLoad --> Library
    SystemSym --> Library
    InlineSrc --> LoadModule
    
    Library --> ModuleObj
    ModuleObj --> GetFunc
    GetFunc --> LookupImports
    LookupImports --> GlobalFuncTable
    ModuleObj --> Metadata
```

**Sources:** [python/tvm_ffi/module.py:308-334](), [src/ffi/extra/module.cc:138-162](), [src/ffi/extra/module_internal.h:42-64](), [src/ffi/extra/library_module.cc:45-83]()

---

## Module Class

The `Module` class is the primary interface for working with dynamically loaded code. It is registered as `"ffi.Module"` in the TVM-FFI type system [python/tvm_ffi/module.py:50-51]().

### Core Properties

| Property | Type | Description | Source |
|----------|------|-------------|--------|
| `kind` | `str` | Module type identifier (e.g., `"library"`, `"cuda"`) | [python/tvm_ffi/module.py:120-123]() |
| `imports` | `list[Module]` | List of imported dependency modules | [python/tvm_ffi/module.py:125-134]() |
| `entry_name` | `str` | Constant name for entry function (`"main"`) | [python/tvm_ffi/module.py:116]() |

### Function Access and Discovery

The `Module` object exposes functions through several mechanisms:

1.  **Attribute Access**: `mod.func_name` calls `__getattr__`, which performs a lookup and caches the resulting `Function` object [python/tvm_ffi/module.py:163-170]().
2.  **Explicit Lookup**: `get_function(name, query_imports=False)` retrieves a function by name [python/tvm_ffi/module.py:172-193]().
3.  **Implementation Check**: `implements_function(name)` returns a boolean indicating if the function is defined [python/tvm_ffi/module.py:136-161]().

**Data Flow for Function Discovery:**
When `GetFunction` is called on a `LibraryModuleObj`, it attempts to find the symbol in the underlying `Library` using `GetSymbolWithSymbolPrefix` [src/ffi/extra/library_module.cc:45-48](). If not found and `query_imports` is true, it recursively searches all modules in the `imports_` list [src/ffi/extra/module.cc:61-73]().

**Sources:** [python/tvm_ffi/module.py:136-193](), [src/ffi/extra/library_module.cc:45-59](), [src/ffi/extra/module.cc:61-73]()

---

## Module Properties

Modules expose capabilities via a `ModulePropertyMask` [python/tvm_ffi/module.py:42-48]().

| Property Bit | Mask | Description |
|--------------|------|-------------|
| `BINARY_SERIALIZABLE` | `0b001` | Module can be saved to bytes and reloaded |
| `RUNNABLE` | `0b010` | Module contains executable functions |
| `COMPILATION_EXPORTABLE` | `0b100` | Module source/binary can be exported to file |

**Sources:** [python/tvm_ffi/module.py:42-48](), [src/ffi/extra/library_module.cc:43]()

---

## System Library and Global Registry

The `system_lib` provides access to functions that are statically linked into the executable or registered globally via the C API.

### System Library Architecture

```mermaid
graph LR
    subgraph "C API Registration"
        RegSym["TVMFFIEnvModRegisterSystemLibSymbol<br/>src/ffi/extra/library_module_system_lib.cc:141"]
    end

    subgraph "Internal Registry"
        SymReg["SystemLibSymbolRegistry<br/>src/ffi/extra/library_module_system_lib.cc:38"]
        ModReg["SystemLibModuleRegistry<br/>src/ffi/extra/library_module_system_lib.cc:100"]
    end

    subgraph "Python API"
        PySysLib["system_lib(prefix)<br/>python/tvm_ffi/module.py:283"]
    end

    RegSym --> SymReg
    PySysLib --> ModReg
    ModReg --> SymReg
    SymReg --> Module["Module (kind='library')"]
```

**Key Components:**
- **`SystemLibSymbolRegistry`**: A global singleton mapping string names to function pointers (`void*`) [src/ffi/extra/library_module_system_lib.cc:38-66]().
- **`SystemLibrary`**: A C++ `Library` implementation that queries the symbol registry, supporting optional prefixes [src/ffi/extra/library_module_system_lib.cc:68-98]().
- **`system_lib`**: Python function that returns a module backed by the `SystemLibrary` [python/tvm_ffi/module.py:283-305]().

**Sources:** [src/ffi/extra/library_module_system_lib.cc:38-145](), [python/tvm_ffi/module.py:283-305]()

---

## Function Metadata and Documentation

TVM-FFI supports retrieving structured metadata and docstrings for functions exported from a module.

- **Metadata**: Retrieved via `get_function_metadata(name)`. In a library module, this looks for a symbol with the prefix `__tvm_ffi__metadata_` [src/ffi/extra/library_module.cc:61-71]().
- **Documentation**: Retrieved via `get_function_doc(name)`. This looks for a symbol with the prefix `__tvm_ffi__doc_` [src/ffi/extra/library_module.cc:73-83]().

The metadata is typically returned as a JSON string containing type schema information [python/tvm_ffi/module.py:194-213]().

**Sources:** [src/ffi/extra/library_module.cc:61-83](), [python/tvm_ffi/module.py:194-213]()

---

## Module Lifecycle and Safety

Modules manage the lifecycle of the code they contain. When a `Module` object is destroyed, it may unload the underlying shared library (e.g., calling `dlclose` or `FreeLibrary`) [src/ffi/extra/library_module_dynamic_lib.cc:48-50]().

**Safety Warning:**
If a function in a module returns an object, that object might contain a deleter function that resides within the module's code. If the module is unloaded while the object is still alive, calling the deleter will result in a segmentation fault.

**Safe Usage Pattern:**
```python
def safe_call():
    mod = tvm_ffi.load_module("lib.so")
    # Keep mod in scope as long as objects returned by it are alive
    obj = mod.create_object()
    return obj, mod # Return both to ensure mod lifecycle covers obj
```

**Sources:** [python/tvm_ffi/module.py:78-108](), [src/ffi/extra/library_module_dynamic_lib.cc:48-50]()

---

## Serialization and Binary Modules

Modules can be serialized into a binary format that includes an import tree.

### Library Binary Layout
The binary representation of a library-based module follows this structure:
1.  **Header**: `nbytes` (u64) [src/ffi/extra/library_module.cc:120-124]().
2.  **Import Tree**: CSR-encoded indices (`indptr` and `child_indices`) [src/ffi/extra/library_module.cc:127-130]().
3.  **Modules**: A sequence of module entries. Entries with kind `"_lib"` represent the dynamic library itself [src/ffi/extra/library_module.cc:135-153]().

**Sources:** [src/ffi/extra/library_module.cc:109-163]()

---

# Page: C++ API Reference

# C++ API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/any.h](include/tvm/ffi/any.h)
- [include/tvm/ffi/c_api.h](include/tvm/ffi/c_api.h)
- [include/tvm/ffi/function.h](include/tvm/ffi/function.h)
- [include/tvm/ffi/object.h](include/tvm/ffi/object.h)
- [include/tvm/ffi/string.h](include/tvm/ffi/string.h)
- [include/tvm/ffi/type_traits.h](include/tvm/ffi/type_traits.h)
- [rust/tvm-ffi-sys/src/c_api.rs](rust/tvm-ffi-sys/src/c_api.rs)
- [src/ffi/container.cc](src/ffi/container.cc)
- [src/ffi/object.cc](src/ffi/object.cc)
- [tests/cpp/test_function.cc](tests/cpp/test_function.cc)
- [tests/cpp/test_object.cc](tests/cpp/test_object.cc)
- [tests/cpp/test_reflection.cc](tests/cpp/test_reflection.cc)
- [tests/cpp/test_string.cc](tests/cpp/test_string.cc)
- [tests/cpp/testing_object.h](tests/cpp/testing_object.h)
- [tests/python/test_string.py](tests/python/test_string.py)

</details>



## Purpose and Scope

This document provides an overview of the C++ API for TVM-FFI. It covers the architecture, core components, and common usage patterns for working with TVM-FFI from C++. The C++ API is built as a type-safe, RAII-compliant wrapper over a stable C API layer, enabling cross-language interoperability while providing modern C++ conveniences.

For detailed information about specific components, see:
- C API Layer: [C API Layer](#5.1)
- Object System in C++: [Object System in C++](#5.2)
- Container Types in C++: [Container Types in C++](#5.3)
- Tensor API in C++: [Tensor API in C++](#5.4)

For Python API usage, see [Python API Reference](#4).

## Architecture Layers

The TVM-FFI C++ API is structured in two primary layers:

Title: TVM-FFI C++ Architecture Layers
```mermaid
graph TB
    subgraph "C++ User Code"
        UserCode["User Application<br/>make_object, ObjectRef, Array, Map"]
    end
    
    subgraph "C++ Wrapper Layer"
        ObjectRef["ObjectRef<br/>include/tvm/ffi/object.h:754"]
        ObjectPtr["ObjectPtr&lt;T&gt;<br/>include/tvm/ffi/object.h:475"]
        WeakObjectPtr["WeakObjectPtr&lt;T&gt;<br/>include/tvm/ffi/object.h:612"]
        Array["Array&lt;T&gt;<br/>include/tvm/ffi/container/array.h"]
        Map["Map&lt;K,V&gt;<br/>include/tvm/ffi/container/map.h"]
        String["String<br/>include/tvm/ffi/string.h"]
        Function["Function<br/>include/tvm/ffi/function.h"]
        Tensor["Tensor<br/>include/tvm/ffi/container/tensor.h"]
    end
    
    subgraph "C API Layer (Stable ABI)"
        TVMFFIAny["TVMFFIAny<br/>include/tvm/ffi/c_api.h:257"]
        TVMFFIObject["TVMFFIObject<br/>include/tvm/ffi/c_api.h:203"]
        TVMFFITypeIndex["TVMFFITypeIndex<br/>include/tvm/ffi/c_api.h:86"]
        TVMFFITypeInfo["TVMFFITypeInfo<br/>include/tvm/ffi/c_api.h:944"]
        CFunctions["C API Functions<br/>TVMFFIObjectIncRef<br/>TVMFFIObjectDecRef<br/>TVMFFIFunctionCall"]
    end
    
    subgraph "Core Implementation"
        TypeTable["TypeTable<br/>src/ffi/object.cc:60"]
        Object["Object<br/>include/tvm/ffi/object.h:201"]
        RefCounting["Reference Counting<br/>IncRef/DecRef/combined_ref_count"]
    end
    
    UserCode --> ObjectRef
    UserCode --> Array
    UserCode --> Map
    
    ObjectRef --> ObjectPtr
    ObjectPtr --> Object
    Array --> ObjectRef
    Map --> ObjectRef
    String --> ObjectRef
    Function --> ObjectRef
    Tensor --> ObjectRef
    
    ObjectPtr --> TVMFFIObject
    Object --> TVMFFIObject
    Object --> RefCounting
    
    TVMFFIObject --> CFunctions
    TVMFFITypeIndex --> TVMFFITypeInfo
    CFunctions --> TypeTable
    
    TypeTable --> TVMFFITypeInfo
```

**Sources:** [include/tvm/ffi/c_api.h:19-1196](), [include/tvm/ffi/object.h:1-1205](), [src/ffi/object.cc:1-533]()

### C API Layer (Stable ABI)

The C API layer provides a stable binary interface defined in [include/tvm/ffi/c_api.h]():

| Construct | Description | Location |
|-----------|-------------|----------|
| `TVMFFIAny` | Universal value type for FFI (16 bytes) | [include/tvm/ffi/c_api.h:257-302]() |
| `TVMFFIObject` | Object header with ref counting | [include/tvm/ffi/c_api.h:203-249]() |
| `TVMFFITypeIndex` | Runtime type identifier enum | [include/tvm/ffi/c_api.h:86-192]() |
| `TVMFFITypeInfo` | Runtime type metadata | [include/tvm/ffi/c_api.h:944-980]() |
| `TVMFFISafeCallType` | Function call signature | [include/tvm/ffi/c_api.h:411-412]() |

Key characteristics:
- **Stable ABI**: Can be called across different compilers and language boundaries.
- **Plain C types**: Uses only POD types and function pointers.
- **Error handling**: Managed via thread-local storage (`TVMFFIErrorMoveFromRaised`) [include/tvm/ffi/c_api.h:543]().
- **Type-agnostic**: `TVMFFIAny` is a discriminated union holding any value [include/tvm/ffi/c_api.h:257]().

**Sources:** [include/tvm/ffi/c_api.h:19-1196]()

### C++ Wrapper Layer (Type-Safe, RAII)

The C++ layer provides type safety, automatic memory management, and modern C++ idioms:

Title: C++ Smart Pointer and Reference Hierarchy
```mermaid
graph LR
    subgraph "Smart Pointers"
        ObjectPtr["ObjectPtr&lt;T&gt;<br/>Strong ownership"]
        WeakObjectPtr["WeakObjectPtr&lt;T&gt;<br/>Weak reference"]
    end
    
    subgraph "Reference Types"
        ObjectRef["ObjectRef<br/>Base reference"]
        Array["Array&lt;T&gt;"]
        Map["Map&lt;K,V&gt;"]
        String["String"]
    end
    
    subgraph "Object Types"
        Object["Object<br/>Base class"]
        CustomObj["CustomObj<br/>User-defined"]
    end
    
    ObjectRef -->|"contains"| ObjectPtr
    Array -->|"inherits"| ObjectRef
    Map -->|"inherits"| ObjectRef
    String -->|"inherits"| ObjectRef
    
    ObjectPtr -->|"points to"| Object
    WeakObjectPtr -->|"weak ref to"| Object
    CustomObj -->|"inherits"| Object
```

**Sources:** [include/tvm/ffi/object.h:475-741]()

## Core Components

### Type System and Registration

The type system uses a global `TypeTable` [src/ffi/object.cc:60]() to manage runtime type information:

Title: Type Registration and Allocation Flow
```mermaid
graph TB
    subgraph "Type Registration Flow"
        TypeKey["Type Key String<br/>'test.Int'"]
        Macro["TVM_FFI_DECLARE_OBJECT_INFO<br/>include/tvm/ffi/object.h:982"]
        GetOrAlloc["_GetOrAllocRuntimeTypeIndex<br/>Macro-generated method"]
        TVMFFITypeGetOrAllocIndex["TVMFFITypeGetOrAllocIndex<br/>include/tvm/ffi/c_api.h:1085"]
        TypeTable["TypeTable::GetOrAllocTypeIndex<br/>src/ffi/object.cc:122"]
        TypeIndex["Allocated TypeIndex<br/>Runtime identifier"]
    end
    
    subgraph "Type Information Storage"
        TypeTableEntry["TypeTable::Entry<br/>src/ffi/object.cc:63"]
        TypeInfo["TVMFFITypeInfo<br/>Fields, methods, ancestors"]
        TypeAncestors["type_ancestors[]<br/>Inheritance chain"]
    end
    
    TypeKey --> Macro
    Macro --> GetOrAlloc
    GetOrAlloc --> TVMFFITypeGetOrAllocIndex
    TVMFFITypeGetOrAllocIndex --> TypeTable
    TypeTable --> TypeIndex
    
    TypeTable --> TypeTableEntry
    TypeTableEntry --> TypeInfo
    TypeInfo --> TypeAncestors
```

**Example Usage:**

```cpp
// Declare a custom object type
class MyObj : public Object {
 public:
  int value;
  
  // Type declaration macro
  TVM_FFI_DECLARE_OBJECT_INFO_FINAL("my.Type", MyObj, Object);
};
```

**Sources:** [include/tvm/ffi/object.h:918-1001](), [src/ffi/object.cc:60-406]()

### Memory Management

TVM-FFI uses intrusive reference counting with combined strong/weak counters:

| Component | Location | Description |
|-----------|----------|-------------|
| `combined_ref_count` | [include/tvm/ffi/c_api.h:223]() | 64-bit atomic: lower 32 bits = strong, upper 32 bits = weak |
| `IncRef()` | [include/tvm/ffi/object.h:319-326]() | Atomic increment of strong count |
| `DecRef()` | [include/tvm/ffi/object.h:374-437]() | Atomic decrement with two-phase deletion |
| `TryPromoteWeakPtr()` | [include/tvm/ffi/object.h:332-360]() | CAS-based weak-to-strong promotion |
| `deleter` | [include/tvm/ffi/c_api.h:240]() | Function pointer for custom destruction |

**Reference Count Layout:**

```
combined_ref_count (64 bits):
┌──────────────────┬──────────────────┐
│  Weak (32 bits)  │ Strong (32 bits) │
└──────────────────┴──────────────────┘
```

**Deletion Flags:**

- `kTVMFFIObjectDeleterFlagBitMaskStrong` (0x1): Call destructor [include/tvm/ffi/c_api.h:209]().
- `kTVMFFIObjectDeleterFlagBitMaskWeak` (0x2): Free memory [include/tvm/ffi/c_api.h:213]().
- `kTVMFFIObjectDeleterFlagBitMaskBoth` (0x3): Both operations [include/tvm/ffi/c_api.h:219]().

**Sources:** [include/tvm/ffi/object.h:201-467](), [include/tvm/ffi/c_api.h:203-249]()

### Object Creation Pattern

Title: Object Creation Sequence
```mermaid
graph LR
    subgraph "Creation Flow"
        make_object["make_object&lt;T&gt;(args)<br/>include/tvm/ffi/memory.h"]
        Allocate["Allocate memory<br/>SimpleObjAllocator"]
        Construct["Placement new<br/>T::T(args)"]
        SetHeader["Set TVMFFIObject header<br/>type_index, deleter"]
        ObjectPtr["Return ObjectPtr&lt;T&gt;<br/>ref_count = 1"]
    end
    
    make_object --> Allocate
    Allocate --> Construct
    Construct --> SetHeader
    SetHeader --> ObjectPtr
```

**Sources:** [include/tvm/ffi/memory.h]()

## Common Usage Patterns

### Declaring a Custom Object Type

[tests/cpp/testing_object.h:59-88]() demonstrates the complete pattern:

```cpp
// Object container (storage class)
class TIntObj : public TNumberObj {
 public:
  int64_t value;
  
  TIntObj(int64_t value) : value(value) {}
  
  // Reflection registration
  inline static void RegisterReflection();
  
  // Type info declaration - FINAL means no subclasses
  TVM_FFI_DECLARE_OBJECT_INFO_FINAL("test.Int", TIntObj, TNumberObj);
};

// Reference wrapper (handle class)
class TInt : public TNumber {
 public:
  explicit TInt(int64_t value) {
    data_ = make_object<TIntObj>(value);
  }
  
  // Define ObjectRef methods
  TVM_FFI_DEFINE_OBJECT_REF_METHODS_NOTNULLABLE(TInt, TNumber, TIntObj);
};
```

**Sources:** [tests/cpp/testing_object.h:59-88]()

### Type Checking and Casting

Title: Type Checking Logic
```mermaid
graph TB
    subgraph "Type Check Methods"
        IsInstance["obj->IsInstance&lt;T&gt;()<br/>include/tvm/ffi/object.h:219"]
        Fast["Fast path: type_index check<br/>If within reserved slots"]
        Slow["Slow path: TypeInfo lookup<br/>Check type_ancestors array"]
    end
    
    subgraph "Casting Methods"
        RefAs["ObjectRef::as&lt;T&gt;()<br/>include/tvm/ffi/object.h:824"]
        PtrCast["static_cast&lt;T*&gt;(ptr)"]
    end
    
    IsInstance --> Fast
    IsInstance --> Slow
    RefAs --> IsInstance
    RefAs --> PtrCast
```

**Sources:** [include/tvm/ffi/object.h:155-161](), [include/tvm/ffi/object.h:1046-1082]()

### Inheritance Hierarchy Example

Title: Type Hierarchy Example
```mermaid
graph TB
    Object["Object<br/>_type_index = 64<br/>_type_depth = 0"]
    TNumberObj["TNumberObj<br/>_type_depth = 1<br/>_type_child_slots = 1"]
    TIntObj["TIntObj<br/>_type_depth = 2<br/>_type_final = true"]
    TFloatObj["TFloatObj<br/>_type_depth = 2<br/>_type_final = true"]
    
    Object --> TNumberObj
    TNumberObj --> TIntObj
    TNumberObj --> TFloatObj
```

**Type Index Allocation:**
- Parent allocates slots: `type_index` to `type_index + _type_child_slots` [src/ffi/object.cc:150]().
- Children allocated within parent's range when possible [src/ffi/object.cc:153]().
- Overflow allowed if `child_slots_can_overflow` is true [src/ffi/object.cc:159]().

**Sources:** [tests/cpp/testing_object.h:46-126](), [src/ffi/object.cc:122-178]()

## Key Header Files

| Header | Description | Key Types |
|--------|-------------|-----------|
| [include/tvm/ffi/c_api.h]() | C API definitions | `TVMFFIAny`, `TVMFFIObject`, `TVMFFITypeIndex` |
| [include/tvm/ffi/object.h]() | Object system | `Object`, `ObjectRef`, `ObjectPtr`, `WeakObjectPtr` |
| [include/tvm/ffi/memory.h]() | Object allocation | `make_object`, `make_inplace_array_object` |
| [include/tvm/ffi/container/array.h]() | Array container | `Array<T>`, `ArrayObj` |
| [include/tvm/ffi/container/map.h]() | Map container | `Map<K,V>`, `MapObj` |
| [include/tvm/ffi/string.h]() | String type | `String`, `Bytes` |
| [include/tvm/ffi/function.h]() | Function objects | `Function`, `TypedFunction` |
| [include/tvm/ffi/container/tensor.h]() | Tensor type | `Tensor`, `TensorObj` |
| [include/tvm/ffi/error.h]() | Error handling | `Error`, exception macros |
| [include/tvm/ffi/reflection/registry.h]() | Type reflection | `ObjectDef`, `TypeAttrDef` |

**Sources:** [include/tvm/ffi/]()

## Type Declaration Macros

| Macro | Purpose | Usage |
|-------|---------|-------|
| `TVM_FFI_DECLARE_OBJECT_INFO` | Declare dynamic type with subclasses | [include/tvm/ffi/object.h:982-984]() |
| `TVM_FFI_DECLARE_OBJECT_INFO_FINAL` | Declare final type (no subclasses) | [include/tvm/ffi/object.h:998-1001]() |
| `TVM_FFI_DECLARE_OBJECT_INFO_STATIC` | Declare static type index | [include/tvm/ffi/object.h:931-946]() |
| `TVM_FFI_DEFINE_OBJECT_REF_METHODS_NULLABLE` | Define nullable ObjectRef | [include/tvm/ffi/object.h:1013-1024]() |
| `TVM_FFI_DEFINE_OBJECT_REF_METHODS_NOTNULLABLE` | Define non-nullable ObjectRef | [include/tvm/ffi/object.h:1033-1042]() |

**Static Type Index Range:**
- `[0, 64)`: POD types (`int`, `float`, `bool`, etc.) [include/tvm/ffi/c_api.h:98]().
- `[64, 128)`: Built-in object types (`String`, `Array`, `Map`, etc.) [include/tvm/ffi/c_api.h:132]().
- `[128, ∞)`: Dynamically allocated types [include/tvm/ffi/c_api.h:186]().

**Sources:** [include/tvm/ffi/object.h:931-1042](), [include/tvm/ffi/c_api.h:86-192]()

## Object Lifecycle Diagram

Title: Object Lifecycle and Reference Counting
```mermaid
stateDiagram-v2
    [*] --> Allocated: make_object&lt;T&gt;()
    Allocated --> StrongRef1: Initial ref_count = 1
    
    StrongRef1 --> StrongRefN: Copy ObjectPtr/ObjectRef
    StrongRefN --> StrongRef1: Destructor
    
    StrongRefN --> WeakRefs: Create WeakObjectPtr
    WeakRefs --> StrongRefN: lock() succeeds
    WeakRefs --> WeakRefsOnly: Last strong ref destroyed
    
    StrongRef1 --> WeakRefsOnly: Last strong ref destroyed
    WeakRefsOnly --> [*]: Last weak ref destroyed
    
    StrongRef1 --> [*]: No weak refs
    
    note right of Allocated
        combined_ref_count = 0x100000001
        (strong=1, weak=1)
    end note
    
    note right of WeakRefsOnly
        DeleterFlag::Strong called
        Object destroyed
        Memory still allocated
    end note
    
    note right of [*]
        DeleterFlag::Weak called
        Memory freed
    end note
```

**Sources:** [include/tvm/ffi/object.h:319-459]()

## Reflection System

The reflection system enables runtime introspection and Python binding generation:

Title: Reflection Registration and Metadata Flow
```mermaid
graph TB
    subgraph "Reflection Registration"
        RegisterReflection["T::RegisterReflection()<br/>tests/cpp/testing_object.h:90"]
        ObjectDef["ObjectDef&lt;T&gt;()<br/>reflection/registry.h"]
        DefField["def_ro/def_rw<br/>Field registration"]
        DefMethod["def<br/>Method registration"]
        TypeAttrDef["TypeAttrDef&lt;T&gt;()<br/>Custom attributes"]
    end
    
    subgraph "Stored Metadata"
        TVMFFIFieldInfo["TVMFFIFieldInfo<br/>include/tvm/ffi/c_api.h:817"]
        TVMFFIMethodInfo["TVMFFIMethodInfo<br/>include/tvm/ffi/c_api.h:871"]
        TVMFFITypeAttrColumn["TVMFFITypeAttrColumn<br/>include/tvm/ffi/c_api.h:933"]
    end
    
    RegisterReflection --> ObjectDef
    ObjectDef --> DefField
    ObjectDef --> DefMethod
    RegisterReflection --> TypeAttrDef
    
    DefField --> TVMFFIFieldInfo
    DefMethod --> TVMFFIMethodInfo
    TypeAttrDef --> TVMFFITypeAttrColumn
```

**Example Reflection Registration:**

[tests/cpp/testing_object.h:90-110]() shows field, method, and attribute registration:

```cpp
inline void TIntObj::RegisterReflection() {
  namespace refl = tvm::ffi::reflection;
  refl::ObjectDef<TIntObj>()
      .def_ro("value", &TIntObj::value)
      .def_static("static_add", &TInt::StaticAdd, "static add method");
  
  // define extra type attributes
  refl::TypeAttrDef<TIntObj>()
      .def("test.GetValue", &TIntObj::GetValue)
      .attr("test.size", sizeof(TIntObj));
}
```

**Sources:** [include/tvm/ffi/c_api.h:817-980](), [tests/cpp/testing_object.h:90-110]()

## Error Handling

TVM-FFI uses a thread-local storage (TLS) based error propagation mechanism:

| Function | Location | Purpose |
|----------|----------|---------|
| `TVMFFIErrorSetRaised` | [include/tvm/ffi/c_api.h:549]() | Set error in TLS |
| `TVMFFIErrorMoveFromRaised` | [include/tvm/ffi/c_api.h:543]() | Retrieve and clear TLS error |
| `TVM_FFI_SAFE_CALL_BEGIN/END` | [include/tvm/ffi/function.h:72-89]() | Safe call wrapper macros |
| `TVM_FFI_CHECK_SAFE_CALL` | [include/tvm/ffi/function.h:101-107]() | Check ret code and raise exception |

**Error Flow:**

Title: Cross-Language Error Propagation
```mermaid
sequenceDiagram
    participant CPP as C++ Code
    participant TLS as Thread-Local Storage
    participant CAPI as C API
    participant Caller as Caller
    
    CPP->>CPP: Exception thrown
    CPP->>TLS: TVMFFIErrorSetRaised(error_obj)
    CPP->>CAPI: return -1
    CAPI->>Caller: return -1
    Caller->>TLS: TVMFFIErrorMoveFromRaised()
    TLS->>Caller: error_obj (TLS cleared)
    Caller->>Caller: Handle or propagate error
```

**Sources:** [include/tvm/ffi/c_api.h:543-583](), [include/tvm/ffi/function.h:72-107]()

---

# Page: C API Layer

# C API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/c_api.h](include/tvm/ffi/c_api.h)
- [include/tvm/ffi/error.h](include/tvm/ffi/error.h)
- [src/ffi/backtrace_utils.h](src/ffi/backtrace_utils.h)
- [src/ffi/error.cc](src/ffi/error.cc)
- [src/ffi/object.cc](src/ffi/object.cc)
- [tests/cpp/test_error.cc](tests/cpp/test_error.cc)

</details>



## Purpose and Scope

The C API Layer provides a stable Application Binary Interface (ABI) that serves as the bridge between higher-level language bindings (Python, Rust) and the C++ implementation. This layer is defined in [include/tvm/ffi/c_api.h]() and implemented across multiple source files in [src/ffi/]().

The C API Layer is designed for:
- **ABI Stability**: Uses C-compatible types and calling conventions to ensure binary compatibility across compiler versions and language boundaries.
- **Language Interoperability**: Provides a common interface that can be called from Python (via Cython), Rust, and other languages.
- **Type Safety**: Maintains runtime type information through `TVMFFITypeIndex` and type checking mechanisms.
- **Error Propagation**: Uses thread-local storage (TLS) for efficient error handling across FFI boundaries.

**Sources:** [include/tvm/ffi/c_api.h:21-25](), [include/tvm/ffi/c_api.h:68-70]()

---

## Core Data Structures

### TVMFFIAny - Universal Value Container

`TVMFFIAny` is the universal value container that can hold any FFI-compatible value on the stack. It uses a tagged union design with a 16-byte layout optimized for cache efficiency.

```mermaid
graph TB
    TVMFFIAny["TVMFFIAny (16 bytes)"]
    TypeIndex["type_index: int32_t<br/>(4 bytes)"]
    Padding["zero_padding / small_str_len<br/>(4 bytes)"]
    Union["Value Union (8 bytes)"]
    
    Int["v_int64: int64_t"]
    Float["v_float64: double"]
    Ptr["v_ptr: void*"]
    Obj["v_obj: TVMFFIObject*"]
    DType["v_dtype: DLDataType"]
    Device["v_device: DLDevice"]
    Bytes["v_bytes: char[8]"]
    
    TVMFFIAny --> TypeIndex
    TVMFFIAny --> Padding
    TVMFFIAny --> Union
    Union -.-> Int
    Union -.-> Float
    Union -.-> Ptr
    Union -.-> Obj
    Union -.-> DType
    Union -.-> Device
    Union -.-> Bytes
```

The `type_index` field determines which union member is active. `kTVMFFIRawStr` is a special case where `AnyView::type_index` can be a raw pointer, but `Any::type_index` (owned) is never raw.

| Type Index | Value Field | Description |
|-----------|-------------|-------------|
| `kTVMFFINone` | - | None/nullptr value |
| `kTVMFFIInt` | `v_int64` | 64-bit signed integer |
| `kTVMFFIFloat` | `v_float64` | 64-bit floating point |
| `kTVMFFIBool` | `v_int64` | Boolean (stored as int64) |
| `kTVMFFIOpaquePtr` | `v_ptr` | Opaque pointer |
| `kTVMFFIDataType` | `v_dtype` | DLPack data type |
| `kTVMFFIDevice` | `v_device` | DLPack device |
| `kTVMFFIDLTensorPtr` | `v_ptr` | DLTensor pointer |
| `kTVMFFIRawStr` | `v_ptr` | C-string (not owned) |
| `kTVMFFISmallStr` | `v_bytes` | Small string (≤7 bytes) |
| `kTVMFFIObject` and above | `v_obj` | Reference-counted object |

**Sources:** [include/tvm/ffi/c_api.h:252-302](), [include/tvm/ffi/c_api.h:98-104]()

### TVMFFIObject - Object Header

All heap-allocated FFI objects start with a `TVMFFIObject` header, providing intrusive reference counting and runtime type information.

```mermaid
graph LR
    subgraph "TVMFFIObject Header (24 bytes)"
        RefCount["combined_ref_count: uint64_t<br/>(strong:32 | weak:32)"]
        TypeIdx["type_index: int32_t"]
        Padding["__padding: uint32_t"]
        Deleter["deleter: function pointer"]
    end
    
    subgraph "Memory Layout"
        Header["TVMFFIObject"]
        Body["Object-specific data<br/>(e.g., TVMFFIFunctionCell,<br/>TVMFFIByteArray, DLTensor)"]
    end
    
    Header --> Body
    RefCount --> Header
    TypeIdx --> Header
    Padding --> Header
    Deleter --> Header
```

The `combined_ref_count` field packs both strong and weak reference counts into a single 64-bit atomic value. This design enables atomic operations on the reference count and efficient detection of object destruction conditions.

**Sources:** [include/tvm/ffi/c_api.h:203-249]()

### TVMFFIByteArray - Length-Prefixed Byte Array

`TVMFFIByteArray` represents a view into a byte array with explicit length, used for strings, error messages, and binary data.

```c
typedef struct {
  const char* data;  // Pointer to data
  size_t size;       // Number of bytes
} TVMFFIByteArray;
```

**Sources:** [include/tvm/ffi/c_api.h:315-320]()

---

## Type System

### Type Index Hierarchy

The type system uses `TVMFFITypeIndex` to identify types at runtime. Type indices are organized into three ranges:

```mermaid
graph TB
    subgraph "Type Index Ranges"
        POD["POD Types<br/>[0, 64)<br/>kTVMFFINone, kTVMFFIInt, kTVMFFIFloat,<br/>kTVMFFIBool, kTVMFFIOpaquePtr,<br/>kTVMFFIDataType, kTVMFFIDevice, etc."]
        Static["Static Object Types<br/>[64, 128)<br/>kTVMFFIObject, kTVMFFIStr, kTVMFFIBytes,<br/>kTVMFFIError, kTVMFFIFunction,<br/>kTVMFFIShape, kTVMFFITensor,<br/>kTVMFFIArray, kTVMFFIMap, kTVMFFIModule"]
        Dynamic["Dynamic Object Types<br/>[128, ∞)<br/>User-defined types allocated at runtime"]
    end
    
    POD --> Static
    Static --> Dynamic
```

**Key Type Indices:**

| Category | Type Index | Name | Description |
|----------|-----------|------|-------------|
| Special | -1 | `kTVMFFIAny` | Root type (never stored in `Any::type_index`) |
| POD | 0 | `kTVMFFINone` | None/nullptr |
| POD | 1 | `kTVMFFIInt` | 64-bit integer |
| POD | 2 | `kTVMFFIBool` | Boolean |
| POD | 3 | `kTVMFFIFloat` | 64-bit float |
| POD | 8 | `kTVMFFIRawStr` | Raw C-string (not owned) |
| POD | 11 | `kTVMFFISmallStr` | Small string (≤7 bytes) |
| Object | 64 | `kTVMFFIObject` | Base object type |
| Object | 65 | `kTVMFFIStr` | String object |
| Object | 68 | `kTVMFFIFunction` | Function object |
| Object | 70 | `kTVMFFITensor` | Tensor object |
| Object | 74 | `kTVMFFIOpaquePyObject` | Opaque Python object |

**Sources:** [include/tvm/ffi/c_api.h:84-192]()

### Type Registration and TypeTable

Type registration happens through `TVMFFITypeGetOrAllocIndex`, which maintains a global `TypeTable`. Each type has associated `TVMFFITypeInfo` containing metadata.

```mermaid
graph TB
    TypeKey["Type Key String<br/>e.g., 'ffi.Object', 'testing.TInt'"]
    GetOrAlloc["TVMFFITypeGetOrAllocIndex"]
    TypeTable["Global TypeTable<br/>(TypeTable::Global())"]
    Entry["TypeTable::Entry"]
    TypeInfo["TVMFFITypeInfo"]
    
    TypeKey -->|"Input"| GetOrAlloc
    GetOrAlloc -->|"Lookup/Allocate"| TypeTable
    TypeTable -->|"Contains"| Entry
    Entry -->|"Stores"| TypeInfo
    
    subgraph "TVMFFITypeInfo Contents"
        TI_Index["type_index"]
        TI_Depth["type_depth"]
        TI_Key["type_key"]
        TI_Ancestors["type_ancestors"]
        TI_Fields["fields[]"]
        TI_Methods["methods[]"]
        TI_Metadata["metadata"]
    end
    
    TypeInfo --> TI_Index
    TypeInfo --> TI_Depth
    TypeInfo --> TI_Key
    TypeInfo --> TI_Ancestors
    TypeInfo --> TI_Fields
    TypeInfo --> TI_Methods
    TypeInfo --> TI_Metadata
```

**Type Registration Process:**
1. **Allocation**: `GetOrAllocTypeIndex` handles static and dynamic indices [src/ffi/object.cc:122-171]().
2. **Slot Reservation**: Types can reserve slots for child types to ensure contiguous indices [src/ffi/object.cc:74-81]().
3. **Hierarchy**: `type_ancestors_data` stores parent pointers for inheritance checks [src/ffi/object.cc:91-101]().

**Sources:** [src/ffi/object.cc:60-185](), [include/tvm/ffi/c_api.h:1085-1089]()

---

## Function Calling Convention

### TVMFFISafeCallType - Exception-Safe Calls

All FFI functions use the `TVMFFISafeCallType` signature to provide exception safety across language boundaries:

```c
typedef int (*TVMFFISafeCallType)(
    void* handle,              // Function context/self
    const TVMFFIAny* args,     // Input arguments array
    int32_t num_args,          // Number of arguments
    TVMFFIAny* result          // Output result
);
```

**Return Values:**
- `0`: Success
- `-1`: Error occurred, retrieve via `TVMFFIErrorMoveFromRaised` [src/ffi/error.cc:109-111]()
- `-2`: Frontend error (recorded in frontend, not in TLS)

```mermaid
sequenceDiagram
    participant Caller
    participant TVMFFIFunctionCall
    participant SafeCall["TVMFFISafeCallType"]
    participant TLS["SafeCallContext::ThreadLocal"]
    participant Function["Native Function"]
    
    Caller->>TVMFFIFunctionCall: func, args[], num_args, result
    TVMFFIFunctionCall->>SafeCall: Invoke function cell
    SafeCall->>Function: Execute (may throw)
    
    alt Success
        Function-->>SafeCall: Return value
        SafeCall-->>TVMFFIFunctionCall: 0 (success)
        TVMFFIFunctionCall-->>Caller: result populated
    else Exception Thrown
        Function-->>SafeCall: C++ exception
        SafeCall->>TLS: SetRaised(error)
        SafeCall-->>TVMFFIFunctionCall: -1 (error)
        TVMFFIFunctionCall->>TLS: MoveFromRaised()
        TLS-->>TVMFFIFunctionCall: Error object handle
        TVMFFIFunctionCall-->>Caller: Propagate error
    end
```

**Sources:** [include/tvm/ffi/c_api.h:379-412](), [src/ffi/error.cc:31-73]()

### Function Object Structure

Function objects consist of a `TVMFFIObject` header followed by `TVMFFIFunctionCell`:

```c
typedef struct {
  TVMFFISafeCallType safe_call;  // Exception-catching C call
  void* cpp_call;                // Direct C++ call (may be NULL)
} TVMFFIFunctionCell;
```

**Sources:** [include/tvm/ffi/c_api.h:415-433]()

---

## Error Handling

### TLS-Based Error Propagation

The C API uses `SafeCallContext::ThreadLocal()` to propagate errors across FFI boundaries without passing error pointers through every function call.

```mermaid
graph TB
    subgraph "Error Creation"
        Exception["C++ Exception Thrown"]
        Catch["Catch in safe_call wrapper"]
        SetRaised["TVMFFIErrorSetRaised"]
        TLS["SafeCallContext::ThreadLocal"]
    end
    
    subgraph "Error Retrieval"
        ReturnCode["-1 Return Code"]
        MoveFrom["TVMFFIErrorMoveFromRaised"]
        ErrorObj["Error Object Handle"]
    end
    
    Exception --> Catch
    Catch --> SetRaised
    SetRaised --> TLS
    TLS -.-> ReturnCode
    
    ReturnCode --> MoveFrom
    MoveFrom --> TLS
    TLS --> ErrorObj
```

**Error API Functions:**

| Function | Purpose |
|----------|---------|
| `TVMFFIErrorSetRaisedFromCStr` | Store error from C strings [src/ffi/error.cc:78-82]() |
| `TVMFFIErrorSetRaisedFromCStrParts` | Store error from multiple string parts [src/ffi/error.cc:84-89]() |
| `TVMFFIErrorMoveFromRaised` | Retrieve and clear error from TLS [src/ffi/error.cc:95-97]() |
| `TVMFFIErrorCreate` | Construct a managed Error object [src/ffi/error.cc:99-113]() |

**Sources:** [src/ffi/error.cc:31-145](), [include/tvm/ffi/error.h:60-125]()

### Error Object Structure

Error objects contain `TVMFFIObject` header followed by `TVMFFIErrorCell`:

```c
typedef struct {
  TVMFFIByteArray kind;        // Error type (e.g., "RuntimeError")
  TVMFFIByteArray message;     // Error message
  TVMFFIByteArray backtrace;   // Stack trace
  void (*update_backtrace)(    // Function to update backtrace
      TVMFFIObjectHandle self,
      const TVMFFIByteArray* backtrace,
      int32_t update_mode
  );
  TVMFFIObjectHandle cause_chain; // Pointer to cause Error
  TVMFFIObjectHandle extra_context; // Opaque context
} TVMFFIErrorCell;
```

**Sources:** [include/tvm/ffi/c_api.h:348-376](), [include/tvm/ffi/error.h:66-86]()

---

## Memory Management

### Reference Counting Protocol

The C API provides explicit reference counting operations for object handles. The `deleter` flag determines if the destructor or the memory free operation is performed.

```c
int TVMFFIObjectIncRef(TVMFFIObjectHandle obj);
int TVMFFIObjectDecRef(TVMFFIObjectHandle obj);
```

**Deleter Flags:**
- `kTVMFFIObjectDeleterFlagBitMaskStrong`: Call destructor but do not free memory block [include/tvm/ffi/c_api.h:209-210]().
- `kTVMFFIObjectDeleterFlagBitMaskWeak`: Free the memory block [include/tvm/ffi/c_api.h:213-214]().
- `kTVMFFIObjectDeleterFlagBitMaskBoth`: Common case; both actions [include/tvm/ffi/c_api.h:219-220]().

**Sources:** [include/tvm/ffi/c_api.h:201-225](), [include/tvm/ffi/c_api.h:446-459]()

### Opaque Object Creation

`TVMFFIObjectCreateOpaque` wraps arbitrary handles (like `PyObject*`) as FFI objects with a custom deleter.

**Sources:** [include/tvm/ffi/c_api.h:461-486](), [src/ffi/object.cc:446-460]()

---

## Type Reflection and Metadata

The C API provides runtime reflection for object types, enabling introspection of fields and methods.

| Structure | Purpose |
|-----------|---------|
| `TVMFFIFieldInfo` | Metadata for object fields (offset, getter, setter) [include/tvm/ffi/c_api.h:834-866]() |
| `TVMFFIMethodInfo` | Metadata for object methods [include/tvm/ffi/c_api.h:868-888]() |
| `TVMFFITypeMetadata` | General type info (creator, total_size) [include/tvm/ffi/c_api.h:890-921]() |

**Sources:** [include/tvm/ffi/c_api.h:694-921]()

---

## Utility Functions

### Inline Helper Functions

Inline helpers provide zero-cost access to internal structures for performance-critical code.

- `TVMFFIObjectGetTypeIndex`: Get type index from handle [include/tvm/ffi/c_api.h:1110-1112]().
- `TVMFFITensorGetDLTensorPtr`: Get `DLTensor*` from a tensor object [include/tvm/ffi/c_api.h:1155-1157]().
- `TVMFFIFunctionGetCellPtr`: Access `TVMFFIFunctionCell` [include/tvm/ffi/c_api.h:1134-1136]().

**Sources:** [include/tvm/ffi/c_api.h:1110-1193]()

---

# Page: Object System in C++

# Object System in C++

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/cast.h](include/tvm/ffi/cast.h)
- [include/tvm/ffi/memory.h](include/tvm/ffi/memory.h)
- [include/tvm/ffi/object.h](include/tvm/ffi/object.h)
- [include/tvm/ffi/optional.h](include/tvm/ffi/optional.h)
- [include/tvm/ffi/reflection/accessor.h](include/tvm/ffi/reflection/accessor.h)
- [include/tvm/ffi/reflection/registry.h](include/tvm/ffi/reflection/registry.h)
- [include/tvm/ffi/type_traits.h](include/tvm/ffi/type_traits.h)
- [rust/tvm-ffi-sys/src/c_api.rs](rust/tvm-ffi-sys/src/c_api.rs)
- [src/ffi/container.cc](src/ffi/container.cc)
- [src/ffi/extra/dataclass.cc](src/ffi/extra/dataclass.cc)
- [tests/cpp/test_object.cc](tests/cpp/test_object.cc)
- [tests/cpp/test_reflection.cc](tests/cpp/test_reflection.cc)
- [tests/cpp/testing_object.h](tests/cpp/testing_object.h)

</details>



## Purpose and Scope

This document describes the C++ object system in TVM-FFI, which provides managed memory and runtime type information for C++ objects that can cross language boundaries. The object system implements intrusive reference counting with support for weak references, dynamic type registration, and runtime type checking.

For information about the C API layer underlying this system, see [C API Layer](). For container types built on this object system, see [Container Types in C++](). For Python-side object interaction, see [Object System]().

**Sources**: [include/tvm/ffi/object.h:19-25](), [include/tvm/ffi/c_api.h:19-27]()

---

## Object Base Class

The `Object` class is the root of the TVM-FFI object hierarchy. All managed objects must inherit from `Object`. Each object contains a `TVMFFIObject` header that stores reference counts, type information, and a deleter function pointer.

### Object Header Structure

```mermaid
classDiagram
    class TVMFFIObject {
        +AtomicU64 combined_ref_count
        +int32_t type_index
        +uint32_t __padding
        +TVMFFIObjectDeleter deleter
    }
    
    class Object {
        #TVMFFIObject header_
        +bool IsInstance~T~()
        +int32_t type_index()
        +string GetTypeKey()
        +uint64_t use_count()
        +bool unique()
        #void IncRef()
        #void DecRef()
        #void IncWeakRef()
        #void DecWeakRef()
    }
    
    class CustomObject {
        +CustomFields...
    }
    
    TVMFFIObject --* Object : contains
    Object <|-- CustomObject : inherits
```

**Key Fields**:

| Field | Type | Purpose |
|-------|------|---------|
| `combined_ref_count` | `AtomicU64` | Lower 32 bits: strong ref count. Upper 32 bits: weak ref count. [include/tvm/ffi/object.h:142-147]() |
| `type_index` | `int32_t` | Runtime type identifier. [include/tvm/ffi/c_api.h:207]() |
| `deleter` | `FObjectDeleter` | Called when reference counts reach zero. [include/tvm/ffi/memory.h:36]() |

The combined reference counter enables atomic operations on both strong and weak counts simultaneously, optimizing the common case where both counts go to zero at once.

**Sources**: [include/tvm/ffi/object.h:201-467](), [include/tvm/ffi/c_api.h:203-249](), [rust/tvm-ffi-sys/src/c_api.rs:105-114]()

### Type Configuration Fields

Each `Object` subclass declares static configuration fields:

```cpp
class MyCustomObj : public Object {
 public:
  static constexpr const char* _type_key = "my.Custom";
  static constexpr int32_t _type_index = -1;  // -1 for dynamic allocation
  static constexpr int32_t _type_depth = 1;   // depth in hierarchy
  static constexpr uint32_t _type_child_slots = 16;
  static constexpr bool _type_child_slots_can_overflow = true;
  static constexpr bool _type_final = false;  // can be subclassed
  static constexpr bool _type_mutable = false; // const access only
  static constexpr TVMFFISEqHashKind _type_s_eq_hash_kind = kTVMFFISEqHashKindTreeNode;
  
  TVM_FFI_DECLARE_OBJECT_INFO("my.Custom", MyCustomObj, Object);
};
```

| Field | Purpose |
|-------|---------|
| `_type_key` | Unique string identifier for the type. [include/tvm/ffi/object.h:172]() |
| `_type_index` | Static type index (-1 for dynamic allocation). [include/tvm/ffi/object.h:168]() |
| `_type_depth` | Distance from `Object` in inheritance hierarchy. [include/tvm/ffi/object.h:182]() |
| `_type_child_slots` | Pre-allocated indices for subclasses (optimization). [include/tvm/ffi/object.h:187]() |
| `_type_child_slots_can_overflow` | Allow subclasses beyond reserved slots. [include/tvm/ffi/object.h:191]() |
| `_type_final` | If true, no subclasses allowed (enables optimization). [include/tvm/ffi/object.h:174]() |
| `_type_mutable` | If true, expose mutable pointer access. [include/tvm/ffi/object.h:179]() |
| `_type_s_eq_hash_kind` | Structural equality/hashing behavior. [tests/cpp/testing_object.h:50]() |

**Sources**: [include/tvm/ffi/object.h:163-195](), [tests/cpp/testing_object.h:46-52]()

---

## Reference Counting

TVM-FFI implements intrusive reference counting with both strong and weak references. The counts are packed into a single 64-bit atomic value for efficiency.

### Combined Reference Counter Layout

```mermaid
graph LR
    subgraph "combined_ref_count (64-bit)"
        A["Bits 0-31<br/>Strong Count (kCombinedRefCountStrongOne)"]
        B["Bits 32-63<br/>Weak Count (kCombinedRefCountWeakOne)"]
    end
    
    A -->|"= 0"| C["Call deleter with<br/>kTVMFFIObjectDeleterFlagBitMaskStrong"]
    B -->|"= 0"| D["Call deleter with<br/>kTVMFFIObjectDeleterFlagBitMaskWeak"]
    C --> E["Destroy object (T::~T)"]
    D --> F["Free memory (AlignedFree)"]
```

### Reference Count Operations

**IncRef (Strong)**: Atomically add 1 to the lower 32 bits. [include/tvm/ffi/object.h:319-322]()

**DecRef (Strong)**: Atomically subtract 1, check if zero, call deleter if needed. [include/tvm/ffi/object.h:324-343]()

**IncWeakRef**: Atomically add `kCombinedRefCountWeakOne` (1 << 32). [include/tvm/ffi/object.h:345-348]()

**DecWeakRef**: Atomically subtract `kCombinedRefCountWeakOne`, free memory if zero. [include/tvm/ffi/object.h:350-363]()

**Sources**: [include/tvm/ffi/object.h:142-148](), [include/tvm/ffi/object.h:319-363](), [include/tvm/ffi/memory.h:179-192]()

### Two-Phase Deletion

```mermaid
sequenceDiagram
    participant User as User Code
    participant Obj as Object
    participant Deleter as Deleter Function
    
    User->>Obj: DecRef() (strong count -> 0)
    Obj->>Deleter: Deleter_(kTVMFFIObjectDeleterFlagBitMaskStrong)
    Deleter->>Obj: Call tptr->T::~T()
    Note over Obj: Object destroyed, memory still allocated
    
    alt Weak count > 0
        Note over Obj: Weak pointers still exist
        Obj-->>User: Wait for weak refs
    else Weak count == 0
        Obj->>Deleter: Deleter_(kTVMFFIObjectDeleterFlagBitMaskWeak)
        Deleter->>Obj: AlignedFree(memory)
        Note over Obj: Memory deallocated
    end
```

This two-phase approach allows weak pointers to remain valid until explicitly released, preventing use-after-free bugs.

**Sources**: [include/tvm/ffi/object.h:324-343](), [include/tvm/ffi/memory.h:179-192]()

---

## Smart Pointers

TVM-FFI provides two smart pointer types for managing object lifetimes.

### ObjectPtr\<T\>

`ObjectPtr<T>` is a strong reference smart pointer similar to `std::shared_ptr`. It manages the strong reference count and automatically calls `DecRef()` on destruction.

```mermaid
classDiagram
    class ObjectPtr~T~ {
        -Object* data_
        +T* get()
        +T* operator->()
        +T& operator*()
        +bool unique()
        +int use_count()
        +void reset()
        +void swap(ObjectPtr&)
    }
    
    class Object {
        +void IncRef()
        +void DecRef()
    }
    
    ObjectPtr~T~ --> Object : manages lifetime
```

**Key Operations**:

| Operation | Effect |
|-----------|--------|
| Constructor (copy) | `IncRef()` on source. [include/tvm/ffi/object.h:495]() |
| Constructor (move) | Transfer ownership without ref count change. [include/tvm/ffi/object.h:502]() |
| Destructor | `DecRef()` if not null. [include/tvm/ffi/object.h:515]() |
| `reset()` | `DecRef()` and set to null. [include/tvm/ffi/object.h:553]() |

**Sources**: [include/tvm/ffi/object.h:474-604]()

### WeakObjectPtr\<T\>

`WeakObjectPtr<T>` is a weak reference smart pointer that does not prevent object destruction. It must be "locked" to obtain a strong `ObjectPtr<T>`.

**Lock Operation**:

The `lock()` method attempts to promote a weak pointer to a strong pointer:

```cpp
ObjectPtr<T> lock() const {
  if (data_ != nullptr && data_->TryPromoteWeakPtr()) {
    ObjectPtr<T> ret;
    ret.data_ = data_;  // Already incremented by TryPromoteWeakPtr
    return ret;
  }
  return nullptr;  // Object has been destroyed
}
```

`TryPromoteWeakPtr()` uses compare-and-swap to atomically check if the strong count is non-zero and increment it if so. [include/tvm/ffi/object.h:373-398]()

**Sources**: [include/tvm/ffi/object.h:612-741]()

---

## ObjectRef Wrapper

`ObjectRef` is a reference-counted wrapper around `ObjectPtr<Object>`. Most user-facing types inherit from `ObjectRef` rather than directly using `ObjectPtr`.

### ObjectRef Design

```mermaid
classDiagram
    class ObjectRef {
        #ObjectPtr~Object~ data_
        +bool defined()
        +bool same_as(ObjectRef)
        +bool unique()
        +int use_count()
        +const Object* get()
        +T* as~T~()
        +optional~T~ as~T~()
        +int32_t type_index()
        +string GetTypeKey()
    }
    
    class CustomRef {
        +CustomRef()
        +CustomRefObj* get()
        +CustomRefObj* operator->()
    }
    
    class ObjectPtr~Object~ {
        -Object* data_
    }
    
    ObjectRef *-- ObjectPtr~Object~ : contains
    ObjectRef <|-- CustomRef : inherits
```

**Key Methods**:

| Method | Purpose |
|--------|---------|
| `defined()` | Returns true if not null. [include/tvm/ffi/object.h:774]() |
| `same_as(other)` | Pointer equality check. [include/tvm/ffi/object.h:779]() |
| `as<T>()` | Downcast to `const T*` (returns nullptr if fails). [include/tvm/ffi/object.h:824]() |
| `as<ObjectRefType>()` | Downcast to `std::optional<ObjectRefType>`. [include/tvm/ffi/object.h:842]() |

**Sources**: [include/tvm/ffi/object.h:754-886]()

### Custom ObjectRef Types

Custom reference types inherit from `ObjectRef` and use macros to define constructors and accessors:

```cpp
class MyCustom : public ObjectRef {
 public:
  TVM_FFI_DEFINE_OBJECT_REF_METHODS_NULLABLE(MyCustom, ObjectRef, MyCustomObj);
};
```

**Sources**: [include/tvm/ffi/object.h:1013-1042](), [tests/cpp/testing_object.h:54-57]()

---

## Type Registration System

The type system provides runtime type information (RTTI) with type indices, keys, and inheritance hierarchies.

### TypeTable Architecture

```mermaid
graph TB
    subgraph "TypeTable (Singleton)"
        A["type_table_<br/>vector&lt;Entry*&gt;"]
        B["type_key2index_<br/>Map&lt;String, int&gt;"]
    end
    
    subgraph "TypeTable::Entry"
        D["type_index: int32_t"]
        E["type_depth: int32_t"]
        F["type_key_data: String"]
        G["type_ancestors_data: vector&lt;TypeInfo*&gt;"]
    end
    
    A --> D
    B --> A
```

**Sources**: [src/ffi/object.cc:49-100]()

### Type Index Allocation

**Type Index Ranges**:

| Range | Purpose |
|-------|---------|
| `[0, 64)` | POD types and special types (int, float, bool, etc.). [rust/tvm-ffi-sys/src/c_api.rs:32-60]() |
| `[64, 128)` | Static object types (String, Array, Map, etc.). [rust/tvm-ffi-sys/src/c_api.rs:60-84]() |
| `[128, ∞)` | Dynamic object types allocated at runtime. [src/ffi/object.cc:111]() |

**Sources**: [src/ffi/object.cc:111-178](), [rust/tvm-ffi-sys/src/c_api.rs:30-84]()

---

## Creating Custom Objects

### make_object Template

The `make_object<T>(args...)` function template:

1. Allocates memory for type `T` using `AlignedAlloc`. [include/tvm/ffi/memory.h:171]()
2. Calls placement new with constructor arguments. [include/tvm/ffi/memory.h:172]()
3. Initializes the object header:
   - Sets `type_index` to `T::RuntimeTypeIndex()`. [include/tvm/ffi/memory.h:117]()
   - Sets `combined_ref_count` to `kCombinedRefCountBothOne`. [include/tvm/ffi/memory.h:116]()
   - Sets `deleter` to `Handler::Deleter()`. [include/tvm/ffi/memory.h:119]()
4. Returns an `ObjectPtr<T>`.

**Sources**: [include/tvm/ffi/memory.h:101-121](), [include/tvm/ffi/memory.h:151-174]()

### Example: Defining a Custom Object

```cpp
class TIntObj : public TNumberObj {
 public:
  int64_t value;
  TIntObj(int64_t value) : value(value) {}
  TVM_FFI_DECLARE_OBJECT_INFO_FINAL("test.Int", TIntObj, TNumberObj);
};

inline void TIntObj::RegisterReflection() {
  namespace refl = tvm::ffi::reflection;
  refl::ObjectDef<TIntObj>()
      .def_ro("value", &TIntObj::value);
}
```

**Sources**: [tests/cpp/testing_object.h:59-71](), [tests/cpp/testing_object.h:90-110]()

---

## Type Checking and Casting

### IsInstance Template

The `IsInstance<T>()` method checks if an object is an instance of type `T`. It uses optimized checks for final types and range-based checks for types with reserved child slots. [include/tvm/ffi/object.h:1046-1082]()

**Sources**: [include/tvm/ffi/object.h:1046-1082]()

### Reflection Accessors

TVM-FFI provides `FieldGetter` and `FieldSetter` for reflection-based access:

| Class | Purpose |
|-------|---------|
| `FieldGetter` | Obtains field value by name/type key. [include/tvm/ffi/reflection/accessor.h:86-121]() |
| `FieldSetter` | Sets field value by name/type key. [include/tvm/ffi/reflection/accessor.h:126-161]() |
| `TypeAttrColumn` | Accesses metadata columns like `kInit` or `kAnyHash`. [include/tvm/ffi/reflection/accessor.h:166-195]() |

**Sources**: [include/tvm/ffi/reflection/accessor.h:86-195]()

---

## Key Macros Reference

| Macro | Purpose |
|-------|---------|
| `TVM_FFI_DECLARE_OBJECT_INFO` | Declare type info with dynamic type index. [include/tvm/ffi/object.h:931]() |
| `TVM_FFI_DECLARE_OBJECT_INFO_FINAL` | Declare final type (no subclasses allowed). [include/tvm/ffi/object.h:956]() |
| `TVM_FFI_DEFINE_OBJECT_REF_METHODS_NULLABLE` | Define ObjectRef methods (nullable). [include/tvm/ffi/object.h:1013]() |
| `TVM_FFI_DEFINE_OBJECT_REF_METHODS_NOTNULLABLE` | Define ObjectRef methods (non-nullable). [include/tvm/ffi/object.h:1027]() |

**Sources**: [include/tvm/ffi/object.h:931-1042]()

---

# Page: Container Types in C++

# Container Types in C++

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/container/array.h](include/tvm/ffi/container/array.h)
- [include/tvm/ffi/container/container_details.h](include/tvm/ffi/container/container_details.h)
- [include/tvm/ffi/container/dict.h](include/tvm/ffi/container/dict.h)
- [include/tvm/ffi/container/list.h](include/tvm/ffi/container/list.h)
- [include/tvm/ffi/container/map.h](include/tvm/ffi/container/map.h)
- [include/tvm/ffi/container/map_base.h](include/tvm/ffi/container/map_base.h)
- [include/tvm/ffi/container/seq_base.h](include/tvm/ffi/container/seq_base.h)
- [include/tvm/ffi/container/tuple.h](include/tvm/ffi/container/tuple.h)
- [include/tvm/ffi/container/variant.h](include/tvm/ffi/container/variant.h)
- [include/tvm/ffi/dtype.h](include/tvm/ffi/dtype.h)
- [include/tvm/ffi/extra/stl.h](include/tvm/ffi/extra/stl.h)
- [tests/cpp/test_map.cc](tests/cpp/test_map.cc)
- [tests/python/cpp_src/test_stl.cc](tests/python/cpp_src/test_stl.cc)
- [tests/python/test_stl.py](tests/python/test_stl.py)

</details>



This document describes the C++ container types (`Map`, `Array`, `Tuple`, and `Dict`) used in TVM-FFI for storing collections of objects. These containers provide copy-on-write semantics, efficient memory layouts, and seamless integration with the type system. For Python-side container usage, see [4.3](). For the underlying object system, see [5.2]().

## Overview

TVM-FFI provides four main container types in C++:

- **Map<K,V>**: Immutable-by-default hash map with copy-on-write semantics. Uses `SmallMapObj` (≤4 elements) or `DenseMapObj` (larger sizes).
- **Dict<K,V>**: Mutable dictionary with shared reference semantics. Mutations are visible across all handles.
- **Array<T>**: Dynamic array with contiguous storage and copy-on-write optimization.
- **Tuple<Types...>**: Fixed-size typed tuple backed by `ArrayObj`.

All containers store elements as `Any` (type-erased values) and inherit from `Object` for reference counting.

```mermaid
graph TB
    Object["Object<br/>(include/tvm/ffi/object.h)"]
    MapBaseObj["MapBaseObj<br/>(include/tvm/ffi/container/map_base.h:57)"]
    MapObj["MapObj<br/>(include/tvm/ffi/container/map.h:40)"]
    DictObj["DictObj<br/>(include/tvm/ffi/container/dict.h:42)"]
    ArrayObj["ArrayObj<br/>(include/tvm/ffi/container/array.h:46)"]
    
    MapRef["Map&lt;K,V&gt;<br/>(include/tvm/ffi/container/map.h:65)"]
    DictRef["Dict&lt;K,V&gt;<br/>(include/tvm/ffi/container/dict.h:69)"]
    ArrayRef["Array&lt;T&gt;<br/>(include/tvm/ffi/container/array.h:215)"]
    TupleRef["Tuple&lt;Types...&gt;<br/>(include/tvm/ffi/container/tuple.h:46)"]
    
    ObjectRef["ObjectRef<br/>(include/tvm/ffi/object.h)"]
    
    Object --> MapBaseObj
    Object --> ArrayObj
    MapBaseObj --> MapObj
    MapBaseObj --> DictObj
    
    ObjectRef --> MapRef
    ObjectRef --> DictRef
    ObjectRef --> ArrayRef
    ObjectRef --> TupleRef
    
    MapRef -.references.-> MapObj
    DictRef -.references.-> DictObj
    ArrayRef -.references.-> ArrayObj
    TupleRef -.references.-> ArrayObj
```

**Sources:** [include/tvm/ffi/container/map.h:40-65](), [include/tvm/ffi/container/dict.h:42-69](), [include/tvm/ffi/container/array.h:46-215](), [include/tvm/ffi/container/tuple.h:46-194](), [include/tvm/ffi/container/map_base.h:57-191]()

## Map and Dict Architecture

Both `Map` and `Dict` share a common foundation in `MapBaseObj`. The primary difference is the reference semantics: `Map` uses copy-on-write for an "immutable" feel, while `Dict` allows shared mutation.

### MapBaseObj

`MapBaseObj` defines the common data layout and abstract interface for the hash map implementation. It is transparent to the FFI type system (no type index) [include/tvm/ffi/container/map_base.h:51-57]().

**Memory Layout:**
- `KVType = std::pair<Any, Any>`: Standard layout, 32 bytes [include/tvm/ffi/container/map_base.h:64-76]().
- `size_`: Number of elements [include/tvm/ffi/container/map_base.h:82]().
- `slots_`: Total capacity. The Most Significant Bit (MSB) is used as a tag: 1 for `SmallMapObj` and 0 for `DenseMapObj` [include/tvm/ffi/container/map_base.h:43-48]().

### SmallMapObj vs. DenseMapObj

The implementation automatically switches strategies based on size:
1. **SmallMapObj**: Inline storage for up to 4 elements. Uses linear scan for lookups to avoid hashing overhead for small collections [include/tvm/ffi/container/map.h:252-456]().
2. **DenseMapObj**: Array-based hash map using Fibonacci hashing and quadratic probing [include/tvm/ffi/container/map.h:516-1216]().

**DenseMap Features:**
- **Block Structure**: Organized into blocks of 16 elements [include/tvm/ffi/container/map.h:519]().
- **Metadata**: 1 byte per slot stores collision chain jump indices [include/tvm/ffi/container/map.h:476-482]().
- **Insertion Order**: Maintains an internal linked list (`iter_list_head_`, `iter_list_tail_`) to preserve insertion order during iteration [include/tvm/ffi/container/map.h:1171-1173]().

**Sources:** [include/tvm/ffi/container/map.h:252-456](), [include/tvm/ffi/container/map.h:516-1216](), [include/tvm/ffi/container/map_base.h:57-191]()

## Array Container

`Array<T>` is a contiguous sequence of `Any` objects. It implements copy-on-write: if the reference count is > 1, any mutating operation will first copy the underlying `ArrayObj` [include/tvm/ffi/container/array.h:198-210]().

### ArrayObj Layout

```mermaid
graph LR
    ArrayObj["ArrayObj Header"]
    DataPtr["data<br/>char*"]
    Size["size<br/>int64_t"]
    Cap["capacity<br/>int64_t"]
    Deleter["data_deleter<br/>void(*)(void*)"]
    Elements["Elements Area<br/>Any[capacity]"]

    ArrayObj --> DataPtr
    ArrayObj --> Size
    ArrayObj --> Cap
    ArrayObj --> Deleter
    DataPtr -.points to.-> Elements
```

- **Inplace Allocation**: `ArrayObj` is typically allocated using `make_inplace_array_object`, where the `Any` elements immediately follow the object header in memory [include/tvm/ffi/container/array.h:121-128]().
- **Growth**: Uses an expansion factor of 2 (`kIncFactor`) when capacity is exceeded [include/tvm/ffi/container/array.h:152]().

**Sources:** [include/tvm/ffi/container/array.h:46-166]()

## Tuple Container

`Tuple<Types...>` is a typed wrapper around `ArrayObj`. It provides compile-time type safety for fixed-size sequences [include/tvm/ffi/container/tuple.h:39-46]().

- **Access**: Uses `get<I>()` which returns the I-th element cast to the appropriate type from the template pack [include/tvm/ffi/container/tuple.h:145-151]().
- **Mutation**: `Set<I>(value)` triggers copy-on-write before updating the underlying `Any` slot [include/tvm/ffi/container/tuple.h:184-191]().

**Sources:** [include/tvm/ffi/container/tuple.h:46-213]()

## Variant Container

`Variant<V...>` provides a type-safe union.
- If all types `V...` are derived from `ObjectRef`, the `Variant` is backed by a single `ObjectPtr<Object>` [include/tvm/ffi/container/variant.h:65-94]().
- Otherwise, it is backed by an `Any` object [include/tvm/ffi/container/variant.h:43-61]().

**Sources:** [include/tvm/ffi/container/variant.h:98-215]()

## STL Integration

The header `tvm/ffi/extra/stl.h` provides `TypeTraits` for standard C++ containers, allowing them to be used directly in FFI-exported functions.

| STL Type | FFI Equivalent | Logic |
|---|-|---|
| `std::vector<T>` | `Array<T>` | Copied to/from `ArrayObj` [include/tvm/ffi/extra/stl.h:136-146]() |
| `std::map<K, V>` | `Map<K, V>` | Copied to/from `MapObj` [include/tvm/ffi/extra/stl.h:177-180]() |
| `std::tuple<...>` | `Tuple<...>` | Copied to/from `ArrayObj` [include/tvm/ffi/extra/stl.h:121-134]() |
| `std::variant<...>`| `Variant<...>`| Mapped to FFI `Variant` [include/tvm/ffi/extra/stl.h:216-235]() |

**Note**: STL types are converted by copying. For performance-critical boundaries, prefer using `tvm::ffi` native containers [include/tvm/ffi/extra/stl.h:26-32]().

**Sources:** [include/tvm/ffi/extra/stl.h:1-235](), [tests/python/cpp_src/test_stl.cc:34-97]()

## Type Traits and Casting

Containers use `TypeTraits` for runtime type checking and conversion.

```mermaid
sequenceDiagram
    participant Caller
    participant AnyView
    participant Traits as TypeTraits<Array<T>>
    
    Caller->>AnyView: cast<Array<T>>()
    AnyView->>Traits: TryCastFromAnyView(src)
    Traits->>Traits: Check type_index == kTVMFFIArray
    alt Success
        Traits->>Traits: Element-wise Check (CheckAnyStrict)
        Traits-->>Caller: return Array<T>
    else Failure
        Traits-->>Caller: throw TypeError
    end
```

- **Strict Check**: `CheckAnyStrict` validates that every element in the container matches the expected template type `T` [include/tvm/ffi/container/array.h:1093-1104]().
- **Implicit Conversion**: `TryCastFromAnyView` allows for "shallow" copies or conversions if the underlying storage is compatible (e.g., casting `Map<Any, Any>` to `Map<String, int>`) [include/tvm/ffi/container/map.h:1737-1763]().

**Sources:** [include/tvm/ffi/container/map.h:1712-1763](), [include/tvm/ffi/container/array.h:1093-1135](), [include/tvm/ffi/container/tuple.h:250-287]()

---

# Page: Tensor API in C++

# Tensor API in C++

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/container/shape.h](include/tvm/ffi/container/shape.h)
- [include/tvm/ffi/container/tensor.h](include/tvm/ffi/container/tensor.h)
- [include/tvm/ffi/extra/c_env_api.h](include/tvm/ffi/extra/c_env_api.h)
- [rust/tvm-ffi-macros/src/utils.rs](rust/tvm-ffi-macros/src/utils.rs)
- [rust/tvm-ffi-sys/src/c_env_api.rs](rust/tvm-ffi-sys/src/c_env_api.rs)
- [src/ffi/extra/env_context.cc](src/ffi/extra/env_context.cc)
- [src/ffi/init_once.cc](src/ffi/init_once.cc)
- [src/ffi/tensor.cc](src/ffi/tensor.cc)
- [tests/cpp/extra/test_c_env_api.cc](tests/cpp/extra/test_c_env_api.cc)
- [tests/cpp/test_tensor.cc](tests/cpp/test_tensor.cc)

</details>



## Purpose and Scope

This page documents the C++ API for working with tensors in TVM-FFI. The tensor system provides a reference-counted, n-dimensional array abstraction that is compatible with the DLPack standard for zero-copy tensor exchange between frameworks. It includes specialized support for environment-based allocation and thread-local stream management.

For Python tensor usage, see [Tensors & Device Management](#4.4). For DLPack integration details, see [DLPack Integration](#6.1). For stream management, see [Stream Management & Environment Context](#6.5).

## Core Tensor Classes

The tensor system consists of three primary classes, each serving a distinct purpose:

```mermaid
graph TB
    Object["Object<br/>(Base class)"]
    DLTensor["DLTensor<br/>(DLPack struct)"]
    TensorObj["TensorObj<br/>Inherits Object + DLTensor"]
    Tensor["Tensor<br/>(ObjectRef wrapper)"]
    TensorView["TensorView<br/>(Non-owning view)"]
    ObjectRef["ObjectRef<br/>(Smart pointer base)"]
    
    Object --> TensorObj
    DLTensor --> TensorObj
    ObjectRef --> Tensor
    TensorObj --> Tensor
    TensorObj -.->|"Non-owning reference"| TensorView
    Tensor -.->|"Can create"| TensorView
    
    DLTensor2["DLTensor*"]
    DLTensor2 -.->|"Can create"| TensorView
    
    style TensorObj fill:#f9f9f9
    style Tensor fill:#f9f9f9
    style TensorView fill:#f9f9f9
```

**Diagram: Tensor Class Hierarchy and Relationships**

Sources: [include/tvm/ffi/container/tensor.h:123-173](), [include/tvm/ffi/container/tensor.h:244-485](), [include/tvm/ffi/container/tensor.h:502-628]()

### TensorObj

`TensorObj` is the underlying storage class for tensors. It inherits from both `Object` (for reference counting) and `DLTensor` (for DLPack compatibility), making it binary-compatible with the DLPack standard.

| Property | Description |
|----------|-------------|
| **Type Index** | `kTVMFFITensor` (static value: 70) |
| **Inheritance** | `Object`, `DLTensor` |
| **Memory Layout** | Reference count + DLTensor fields |
| **Thread Safety** | Reference counting is atomic |

Key methods:
- `ToDLPack()`: Convert to `DLManagedTensor` for legacy DLPack [include/tvm/ffi/container/tensor.h:134-142]().
- `ToDLPackVersioned()`: Convert to `DLManagedTensorVersioned` for DLPack v1.0+ [include/tvm/ffi/container/tensor.h:148-158]().

Sources: [include/tvm/ffi/container/tensor.h:123-173]()

### Tensor

`Tensor` is the primary user-facing class, providing an `ObjectRef`-style smart pointer to `TensorObj`. It manages ownership through reference counting and provides convenient accessor methods.

**Common Accessors:**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `data_ptr()` | `void*` | Pointer to tensor data |
| `device()` | `DLDevice` | Device where tensor resides |
| `ndim()` | `int32_t` | Number of dimensions |
| `dtype()` | `DLDataType` | Data type of elements |
| `shape()` | `ShapeView` | Shape of tensor |
| `strides()` | `ShapeView` | Strides of tensor |
| `numel()` | `int64_t` | Total number of elements |
| `byte_offset()` | `uint64_t` | Byte offset in data buffer |
| `IsContiguous()` | `bool` | Check if memory is contiguous |
| `IsAligned(size_t)` | `bool` | Check data alignment |

Sources: [include/tvm/ffi/container/tensor.h:244-485]()

### TensorView

`TensorView` is a lightweight, non-owning view of a tensor. It stores a copy of the `DLTensor` struct but does not hold a reference to the underlying memory. This is useful for passing tensors to functions without extending their lifetime.

**Important:** The caller must ensure the underlying tensor outlives the `TensorView`. This includes the memory pointed to by `shape` and `strides`, not just the data buffer.

```mermaid
graph LR
    Tensor["Tensor<br/>(Owned)"]
    TensorView["TensorView<br/>(Non-owning)"]
    DLTensorPtr["DLTensor*<br/>(Raw pointer)"]
    TensorObjData["TensorObj<br/>(Actual data)"]
    
    Tensor -->|"Strong reference"| TensorObjData
    Tensor -->|"Implicit conversion"| TensorView
    DLTensorPtr -->|"Explicit constructor"| TensorView
    TensorView -.->|"Does NOT extend lifetime"| TensorObjData
    
    style TensorView fill:#f9f9f9
```

**Diagram: TensorView Lifetime Management**

Sources: [include/tvm/ffi/container/tensor.h:502-628]()

## Tensor Creation Methods

The `Tensor` class provides multiple static factory methods for creating tensors from different sources:

```mermaid
graph TB
    subgraph "Creation Methods"
        FromNDAlloc["Tensor::FromNDAlloc<br/>(Custom allocator)"]
        FromEnvAlloc["Tensor::FromEnvAlloc<br/>(Environment allocator)"]
        FromDLPack["Tensor::FromDLPack<br/>(Legacy DLPack)"]
        FromDLPackVersioned["Tensor::FromDLPackVersioned<br/>(DLPack v1.0+)"]
    end
    
    subgraph "Allocator Sources"
        CustomAlloc["User-defined NDAllocator<br/>AllocData/FreeData methods"]
        EnvAllocator["TVMFFIEnvTensorAlloc<br/>Thread-local allocator"]
        DLManaged["DLManagedTensor*<br/>External framework"]
        DLManagedV["DLManagedTensorVersioned*<br/>External framework"]
    end
    
    subgraph "Created Objects"
        TensorObjNDAlloc["TensorObjFromNDAlloc<TNDAlloc>"]
        TensorObjDLPack["TensorObjFromDLPack<DLManagedTensor>"]
        TensorObjDLPackV["TensorObjFromDLPack<DLManagedTensorVersioned>"]
    end
    
    CustomAlloc --> FromNDAlloc
    EnvAllocator --> FromEnvAlloc
    DLManaged --> FromDLPack
    DLManagedV --> FromDLPackVersioned
    
    FromNDAlloc --> TensorObjNDAlloc
    FromEnvAlloc --> TensorObjDLPack
    FromDLPack --> TensorObjDLPack
    FromDLPackVersioned --> TensorObjDLPackV
    
    style FromNDAlloc fill:#f9f9f9
    style FromEnvAlloc fill:#f9f9f9
    style FromDLPack fill:#f9f9f9
    style FromDLPackVersioned fill:#f9f9f9
```

**Diagram: Tensor Creation Pathways**

### FromNDAlloc: Custom Allocators

`Tensor::FromNDAlloc` creates a tensor using a user-provided allocator. The allocator must implement two methods:

```cpp
struct NDAllocator {
  void AllocData(DLTensor* tensor, ...extra_args);
  void FreeData(DLTensor* tensor);
};
```

**Signature:**
```cpp
template <typename TNDAlloc, typename... ExtraArgs>
static Tensor FromNDAlloc(TNDAlloc alloc, ShapeView shape, 
                          DLDataType dtype, DLDevice device,
                          ExtraArgs&&... extra_args);
```

**Memory Layout:** The created object allocates space for `TensorObjFromNDAlloc<TNDAlloc>` followed by `shape.size() * 2` int64_t values for shape and strides [include/tvm/ffi/container/tensor.h:197-198]().

Sources: [include/tvm/ffi/container/tensor.h:352-360](), [include/tvm/ffi/container/tensor.h:181-207]()

### FromEnvAlloc: Environment Allocator

`Tensor::FromEnvAlloc` creates a tensor using the allocator registered in the thread-local environment context. This is the recommended method when integrating with frameworks like PyTorch.

**Signature:**
```cpp
static Tensor FromEnvAlloc(
    int (*env_alloc)(DLTensor*, TVMFFIObjectHandle*),
    ShapeView shape, DLDataType dtype, DLDevice device);
```

**Usage Pattern:**
```cpp
ffi::Tensor tensor = ffi::Tensor::FromEnvAlloc(
    TVMFFIEnvTensorAlloc, {1, 2, 3}, 
    DLDataType({kDLFloat, 32, 1}), 
    DLDevice({kDLCPU, 0})
);
```

The function pointer is typically `TVMFFIEnvTensorAlloc` from [include/tvm/ffi/extra/c_env_api.h:99](), which uses the `EnvContext` to resolve the allocator [src/ffi/extra/env_context.cc:129-158]().

Sources: [include/tvm/ffi/container/tensor.h:384-395](), [tests/cpp/test_tensor.cc:151-173]()

### FromDLPack: Legacy Import

`Tensor::FromDLPack` imports a tensor from the legacy DLPack `DLManagedTensor` structure (pre-v1.0).

**Signature:**
```cpp
static Tensor FromDLPack(DLManagedTensor* tensor,
                         size_t require_alignment = 0,
                         bool require_contiguous = false);
```

**Parameters:**
- `require_alignment`: Minimum alignment required for `data + byte_offset`. Throws if not satisfied.
- `require_contiguous`: If true, throws if tensor is not contiguous.

**Stride Handling:** If the input tensor has `strides == nullptr`, the created tensor allocates extra space for computed strides [include/tvm/ffi/container/tensor.h:225-228]().

Sources: [include/tvm/ffi/container/tensor.h:404-421]()

### FromDLPackVersioned: Modern Import

`Tensor::FromDLPackVersioned` imports a tensor from DLPack v1.0+ `DLManagedTensorVersioned` structure.

**Additional Features:**
- Checks `flags & DLPACK_FLAG_BITMASK_IS_SUBBYTE_TYPE_PADDED` and throws if set (not yet supported) [include/tvm/ffi/container/tensor.h:436-440]().
- Otherwise similar to `FromDLPack`.

Sources: [include/tvm/ffi/container/tensor.h:430-451]()

## DLPack Conversion

Tensors can be converted to DLPack structures for export to other frameworks:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ToDLPack()` | `DLManagedTensor*` | Legacy DLPack (pre-v1.0) |
| `ToDLPackVersioned()` | `DLManagedTensorVersioned*` | DLPack v1.0+ |

Both methods:
1. Allocate a new managed tensor structure (`new DLManagedTensor()`).
2. Copy the `DLTensor` fields.
3. Store a pointer to the `TensorObj` in `manager_ctx`.
4. Increment the reference count via `IncRefObjectHandle`.
5. Register a deleter that decrements the reference count via `DecRefObjectHandle`.

The returned pointer is owned by the caller and must be deleted via the provided deleter.

Sources: [include/tvm/ffi/container/tensor.h:134-158](), [include/tvm/ffi/container/tensor.h:457-463]()

## Environment Context and Allocators

The environment context provides thread-local state for managing device streams and tensor allocators.

```mermaid
graph TB
    subgraph "Thread-Local Context"
        EnvContext["EnvContext<br/>(Thread-local singleton)"]
        StreamTable["stream_table_<br/>(2D vector by device_type/device_id)"]
        DLPackAlloc["dlpack_allocator_<br/>(DLPackManagedTensorAllocator)"]
    end
    
    subgraph "Global Context"
        GlobalAlloc["GlobalTensorAllocator()<br/>(Static function variable)"]
    end
    
    subgraph "C API Functions"
        SetStream["TVMFFIEnvSetStream"]
        GetStream["TVMFFIEnvGetStream"]
        SetAllocator["TVMFFIEnvSetDLPackManagedTensorAllocator"]
        GetAllocator["TVMFFIEnvGetDLPackManagedTensorAllocator"]
        TensorAlloc["TVMFFIEnvTensorAlloc"]
    end
    
    SetStream --> StreamTable
    GetStream --> StreamTable
    SetAllocator --> DLPackAlloc
    SetAllocator -.->|"write_to_global_context=1"| GlobalAlloc
    GetAllocator --> DLPackAlloc
    GetAllocator -.->|"Fallback if TLS is null"| GlobalAlloc
    TensorAlloc --> GetAllocator
    
    EnvContext --> StreamTable
    EnvContext --> DLPackAlloc
    
    style EnvContext fill:#f9f9f9
```

**Diagram: Environment Context Architecture**

Sources: [src/ffi/extra/env_context.cc:34-91](), [include/tvm/ffi/extra/c_env_api.h:38-99]()

### Stream Management

Streams are managed per-device through a 2D table indexed by `[device_type][device_id]`:

| Function | Purpose |
|----------|---------|
| `TVMFFIEnvSetStream(device_type, device_id, stream, out_original)` | Set current stream, optionally retrieve previous [src/ffi/extra/env_context.cc:36-48](). |
| `TVMFFIEnvGetStream(device_type, device_id)` | Get current stream (returns `nullptr` if not set) [src/ffi/extra/env_context.cc:50-56](). |

Sources: [include/tvm/ffi/extra/c_env_api.h:52-63](), [src/ffi/extra/env_context.cc:36-56]()

### Allocator Management

The allocator is a function pointer with signature:
```cpp
typedef int (*DLPackManagedTensorAllocator)(
    DLTensor* prototype,
    DLManagedTensorVersioned** out,
    void* error_ctx,
    void (*set_error)(void* ctx, const char* kind, const char* msg)
);
```

| Function | Purpose |
|----------|---------|
| `TVMFFIEnvSetDLPackManagedTensorAllocator(allocator, write_to_global, out_original)` | Set allocator in TLS and optionally global context [src/ffi/extra/env_context.cc:65-76](). |
| `TVMFFIEnvGetDLPackManagedTensorAllocator()` | Get allocator (TLS first, then global) [src/ffi/extra/env_context.cc:58-63](). |
| `TVMFFIEnvTensorAlloc(prototype, out)` | Allocate tensor using current allocator [src/ffi/extra/env_context.cc:129-158](). |

**Allocator Resolution:** `TVMFFIEnvGetDLPackManagedTensorAllocator` first checks the thread-local allocator, then falls back to the global allocator if TLS is `nullptr` [src/ffi/extra/env_context.cc:58-63]().

Sources: [include/tvm/ffi/extra/c_env_api.h:73-99](), [src/ffi/extra/env_context.cc:58-76](), [src/ffi/extra/env_context.cc:129-156]()

## Helper Functions

The tensor API provides several utility functions for working with tensor metadata:

### IsContiguous

```cpp
inline bool IsContiguous(const DLTensor& arr);
```

Checks if a tensor's memory layout is contiguous. Returns `true` if:
- `strides == nullptr`, or
- Strides follow the expected pattern for row-major layout.

**Special case:** Dimensions with `shape[k] == 1` are always considered contiguous regardless of stride value [include/tvm/ffi/container/tensor.h:62-69]().

Sources: [include/tvm/ffi/container/tensor.h:56-74]()

### IsAligned

```cpp
inline bool IsAligned(const DLTensor& arr, size_t alignment);
```

Checks if the data pointer (including `byte_offset`) is aligned to the specified boundary.

**Device Handling:**
- For direct-address devices (CPU, CUDA, ROCm): Checks actual pointer address [include/tvm/ffi/container/tensor.h:84-86]().
- For other devices: Only checks `byte_offset` [include/tvm/ffi/container/tensor.h:88]().

Sources: [include/tvm/ffi/container/tensor.h:82-89]()

### IsDirectAddressDevice

```cpp
inline bool IsDirectAddressDevice(const DLDevice& device);
```

Returns `true` for devices where the data pointer's address indicates alignment:
- `kDLCPU`, `kDLCUDAHost`, `kDLCUDAManaged`, `kDLROCM`, `kDLROCMHost` [include/tvm/ffi/container/tensor.h:48-49]().

Sources: [include/tvm/ffi/container/tensor.h:46-49]()

### GetDataSize

```cpp
inline size_t GetDataSize(const DLTensor& arr);
inline size_t GetDataSize(size_t numel, DLDataType dtype);
inline size_t GetDataSize(const Tensor& tensor);
inline size_t GetDataSize(const TensorView& tensor);
```

Computes the total number of bytes needed to store tensor data.

**Special handling:**
- `uint1` (boolean) types: Stored as one byte per element [include/tvm/ffi/container/tensor.h:102-104]().
- Other sub-byte types: Packed bitwise [include/tvm/ffi/container/tensor.h:107]().

Sources: [include/tvm/ffi/container/tensor.h:98-120](), [include/tvm/ffi/container/tensor.h:635-646]()

## Memory Management and Lifetime

### TensorObjFromNDAlloc

This internal template class manages the lifetime of tensors created from custom allocators:

**Layout:**
```
[TensorObjFromNDAlloc<TNDAlloc>][int64_t shape[ndim]][int64_t strides[ndim]]
```

**Lifecycle:**
1. Constructor calls `alloc.AllocData(&dl_tensor, extra_args...)` [include/tvm/ffi/container/tensor.h:202]().
2. Destructor calls `alloc.FreeData(&dl_tensor)` [include/tvm/ffi/container/tensor.h:205]().

Sources: [include/tvm/ffi/container/tensor.h:181-207]()

### TensorObjFromDLPack

This internal template class wraps imported DLPack tensors:

**Lifecycle:**
1. Constructor stores pointer to `DLManagedTensor(Versioned)` and copies `DLTensor` fields [include/tvm/ffi/container/tensor.h:221-223]().
2. Destructor calls the DLPack deleter: `tensor->deleter(tensor)` [include/tvm/ffi/container/tensor.h:232]().

Sources: [include/tvm/ffi/container/tensor.h:210-235]()

## C API Functions

The C API provides DLPack conversion functions accessible from the C layer:

| Function | Purpose |
|----------|---------|
| `TVMFFITensorFromDLPack` | Import from legacy DLPack [src/ffi/tensor.cc:79-86](). |
| `TVMFFITensorToDLPack` | Export to legacy DLPack [src/ffi/tensor.cc:97-103](). |
| `TVMFFITensorFromDLPackVersioned` | Import from DLPack v1.0+ [src/ffi/tensor.cc:88-95](). |
| `TVMFFITensorToDLPackVersioned` | Export to DLPack v1.0+ [src/ffi/tensor.cc:105-111](). |

All functions return `0` on success, non-zero on failure. Errors are propagated via the TLS error mechanism using `TVM_FFI_SAFE_CALL_BEGIN/END`.

Sources: [src/ffi/tensor.cc:49-112]()

## Type Traits

The tensor system integrates with TVM-FFI's type system through `TypeTraits` specializations:

### TensorView Type Traits

`TensorView` has a specialized `TypeTraits` implementation that allows implicit conversion from `DLTensor*`:

**Key Properties:**
- `field_static_type_index = kTVMFFIDLTensorPtr` [include/tvm/ffi/container/tensor.h:652]().
- `storage_enabled = false` (cannot be stored in `Any`, only `AnyView`) [include/tvm/ffi/container/tensor.h:654]().
- Supports implicit conversion from both `kTVMFFIDLTensorPtr` and `kTVMFFITensor` type indices [include/tvm/ffi/container/tensor.h:661-664]().

Sources: [include/tvm/ffi/container/tensor.h:650-683]()

## Usage Examples

### Creating a Tensor with Custom Allocator

```cpp
// Define allocator
struct CPUAllocator {
  void AllocData(DLTensor* tensor) {
    tensor->data = malloc(GetDataSize(*tensor));
  }
  void FreeData(DLTensor* tensor) {
    free(tensor->data);
  }
};

// Create tensor
Tensor tensor = Tensor::FromNDAlloc(
    CPUAllocator(), 
    {1, 2, 3}, 
    DLDataType({kDLFloat, 32, 1}), 
    DLDevice({kDLCPU, 0})
);
```

Sources: [tests/cpp/test_tensor.cc:26-33](), [tests/cpp/test_tensor.cc:52-63]()

### Using Environment Allocator

```cpp
// Set up allocator
TVMFFIEnvSetDLPackManagedTensorAllocator(my_allocator, 0, nullptr);

// Create tensor using environment allocator
Tensor tensor = Tensor::FromEnvAlloc(
    TVMFFIEnvTensorAlloc,
    {1, 2, 3},
    DLDataType({kDLFloat, 32, 1}),
    DLDevice({kDLCPU, 0})
);
```

Sources: [tests/cpp/extra/test_c_env_api.cc:62-75]()

### DLPack Roundtrip

```cpp
// Export to DLPack
Tensor tensor1 = /* ... */;
DLManagedTensor* dlpack = tensor1.ToDLPack();

// Import from DLPack
Tensor tensor2 = Tensor::FromDLPack(dlpack);

// Both tensors share the same underlying data
assert(tensor1.data_ptr() == tensor2.data_ptr());
```

Sources: [tests/cpp/test_tensor.cc:94-119]()

### Using TensorView

```cpp
void ProcessTensor(TensorView view) {
  // Access tensor properties without taking ownership
  std::cout << "Shape: " << view.shape().size() << std::endl;
}

Tensor tensor = /* ... */;
ProcessTensor(tensor);  // Implicit conversion to TensorView
```

Sources: [tests/cpp/test_tensor.cc:185-200]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/reflection/creator.h](include/tvm/ffi/reflection/creator.h)
- [include/tvm/ffi/reflection/overload.h](include/tvm/ffi/reflection/overload.h)
- [pyproject.toml](pyproject.toml)
- [python/tvm_ffi/__init__.py](python/tvm_ffi/__init__.py)
- [python/tvm_ffi/_optional_torch_c_dlpack.py](python/tvm_ffi/_optional_torch_c_dlpack.py)
- [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py](python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py)
- [src/ffi/extra/reflection_extra.cc](src/ffi/extra/reflection_extra.cc)
- [src/ffi/extra/serialization.cc](src/ffi/extra/serialization.cc)
- [tests/python/test_container_dlpack_conversion.py](tests/python/test_container_dlpack_conversion.py)
- [tests/python/test_current_work_stream_gpu.py](tests/python/test_current_work_stream_gpu.py)
- [tests/python/test_dlpack_exchange_api.py](tests/python/test_dlpack_exchange_api.py)
- [tests/python/test_load_inline.py](tests/python/test_load_inline.py)
- [tests/python/test_optional_torch_c_dlpack.py](tests/python/test_optional_torch_c_dlpack.py)

</details>



This section covers advanced features and integration patterns in TVM-FFI that enable high-performance interoperability with external frameworks, dynamic code compilation, runtime type introspection, and device stream management. These topics are intended for users who need to extend TVM-FFI's capabilities or integrate it deeply with existing systems.

**Scope**: This page provides a high-level overview of advanced features. For implementation details:
- Cross-framework tensor exchange: see [DLPack Integration](#6.1)
- PyTorch-specific optimizations: see [PyTorch Integration](#6.2)
- JIT compilation of C++/CUDA code: see [Dynamic Module Compilation](#6.3)
- Runtime type introspection: see [Type Reflection & Metadata](#6.4)
- Device stream coordination: see [Stream Management & Environment Context](#6.5)
- Rust ecosystem support: see [Rust Bindings](#6.6)
- LLVM-based JIT execution: see [OrcJIT Addon](#6.7)

## Overview of Advanced Features

TVM-FFI provides several key advanced capabilities that distinguish it from basic FFI systems:

**Cross-Framework Tensor Exchange**: Zero-copy tensor sharing with PyTorch, JAX, NumPy, and other frameworks via the DLPack protocol. The system supports both legacy `__dlpack__` methods and the optimized `DLPackExchangeAPI` struct-based protocol for minimal overhead [python/tvm_ffi/_optional_torch_c_dlpack.py:47-70]().

**Optimized Framework Integration**: Framework-specific fast paths, particularly for PyTorch, using JIT-compiled C++ extensions that bypass Python overhead. The `_optional_torch_c_dlpack` module provides a `TorchDLPackExchangeAPI` implementation compiled against PyTorch's internal APIs [python/tvm_ffi/_optional_torch_c_dlpack.py:92-185]().

**Dynamic Code Compilation**: JIT compilation of inline C++ and CUDA source code with automatic caching, enabling runtime kernel generation and optimization. Functions like `load_inline` and `build_inline` manage the compilation pipeline using Ninja for fast parallel builds [tests/python/test_load_inline.py:32-50]().

**Runtime Type Introspection**: Complete reflection capabilities for FFI objects, including field access, method discovery, and type hierarchy traversal. The `TVMFFITypeInfo` structure exposes metadata about registered types at runtime [src/ffi/extra/reflection_extra.cc:44-90]().

**Stream Context Management**: Thread-local environment state for coordinating device streams across FFI boundaries. Functions like `use_torch_stream` and `StreamContext` enable automatic stream synchronization during FFI calls [python/tvm_ffi/stream.py:29-69]().

### Advanced Feature Architecture

```mermaid
graph TB
    subgraph "External Frameworks"
        PyTorch["PyTorch<br/>torch.Tensor"]
        JAX["JAX<br/>jax.Array"]
        NumPy["NumPy<br/>ndarray"]
    end
    
    subgraph "Tensor Exchange Layer"
        DLPackStd["DLPack Standard<br/>DLManagedTensorVersioned"]
        ExchangeAPI["DLPackExchangeAPI<br/>Struct-based protocol"]
        TorchAPI["TorchDLPackExchangeAPI<br/>JIT-compiled extension"]
    end
    
    subgraph "FFI Call Context"
        CallMgr["TVMFFIPyCallManager<br/>Thread-local dispatcher"]
        CallCtx["TVMFFIPyCallContext<br/>device_type, stream, temp objects"]
        ArgFactory["TVMFFIPyArgSetterFactory_<br/>Type dispatch cache"]
    end
    
    subgraph "Environment Management"
        EnvAPI["Environment Context API<br/>TVMFFIEnvSetStream/GetStream"]
        StreamCtx["StreamContext<br/>Python context manager"]
        TensorAlloc["Tensor Allocator<br/>TVMFFIEnvTensorAlloc"]
    end
    
    subgraph "Dynamic Compilation"
        LoadInline["load_inline<br/>JIT C++/CUDA compilation"]
        BuildCache["Build Cache<br/>~/.cache/tvm-ffi"]
        NinjaBuild["Ninja Build System<br/>Parallel compilation"]
    end
    
    subgraph "Type System"
        TypeInfo["TVMFFITypeInfo<br/>Type metadata"]
        TypeTable["TypeTable<br/>Global registry"]
        FieldGetter["FieldGetter/FieldSetter<br/>Property access"]
    end
    
    PyTorch -->|"__c_dlpack_exchange_api__"| TorchAPI
    JAX -->|"__dlpack__"| DLPackStd
    NumPy -->|"__dlpack__"| DLPackStd
    
    TorchAPI --> ExchangeAPI
    DLPackStd --> ExchangeAPI
    
    ExchangeAPI --> ArgFactory
    ArgFactory --> CallCtx
    CallCtx --> CallMgr
    
    CallMgr -->|"Detects device/stream"| EnvAPI
    EnvAPI --> StreamCtx
    EnvAPI --> TensorAlloc
    
    LoadInline --> BuildCache
    BuildCache --> NinjaBuild
    NinjaBuild -->|"Produces"| Module["Module<br/>Shared library"]
    
    TypeTable --> TypeInfo
    TypeInfo --> FieldGetter
```

**Diagram**: Advanced feature architecture showing how external frameworks integrate with TVM-FFI's call context, environment management, and compilation systems.

Sources: [python/tvm_ffi/_optional_torch_c_dlpack.py:73-89](), [python/tvm_ffi/module.py:41-281](), [python/tvm_ffi/stream.py:29-69]()

## Integration Points and Data Flow

The advanced features work together during FFI function calls. Understanding this flow is essential for implementing custom integrations or debugging performance issues.

### Call Flow with Advanced Features

```mermaid
sequenceDiagram
    participant PyCode as "Python Code"
    participant ArgFactory as "TVMFFIPyArgSetterFactory_"
    participant Setter as "Argument Setter<br/>(e.g., DLPackExchangeAPI)"
    participant CallCtx as "TVMFFIPyCallContext"
    participant EnvAPI as "Environment API<br/>(TVMFFIEnvSetStream)"
    participant FFIFunc as "C++ FFI Function"
    participant TensorAlloc as "Tensor Allocator"
    
    PyCode->>ArgFactory: Pass torch.Tensor argument
    ArgFactory->>ArgFactory: Lookup cached setter for torch.Tensor
    
    alt Has __c_dlpack_exchange_api__
        ArgFactory->>Setter: Use TVMFFIPyArgSetterDLPackExchangeAPI_
    else Fallback
        ArgFactory->>Setter: Use TVMFFIPyArgSetterTorchFallback_
    end
    
    Setter->>CallCtx: Convert tensor, detect device/stream
    CallCtx->>CallCtx: Store device_type, device_id, stream
    CallCtx->>CallCtx: Store c_dlpack_exchange_api pointer
    
    Note over CallCtx: All args converted
    
    CallCtx->>EnvAPI: TVMFFIEnvSetStream(device, stream)
    EnvAPI->>EnvAPI: Save previous stream
    
    opt Exchange API has allocator
        CallCtx->>TensorAlloc: Set managed_tensor_allocator
    end
    
    CallCtx->>FFIFunc: Call with prepared args
    FFIFunc-->>CallCtx: Return result
    
    CallCtx->>EnvAPI: TVMFFIEnvSetStream(device, prev_stream)
    
    opt Allocator was set
        CallCtx->>TensorAlloc: Restore previous allocator
    end
    
    CallCtx->>CallCtx: Cleanup temp objects (DecRef)
    CallCtx-->>PyCode: Return converted result
```

**Diagram**: Sequence diagram showing how advanced features (DLPack exchange, stream management, tensor allocation) integrate into a single FFI call.

Sources: [python/tvm_ffi/_optional_torch_c_dlpack.py:169-176](), [tests/python/test_dlpack_exchange_api.py:66-86](), [python/tvm_ffi/stream.py:77-80]()

**Key Observations**:

1. **Type Dispatch Caching**: The FFI system maintains a dispatch map that caches setters by Python type. First-time type analysis (e.g., checking for DLPack protocols) is expensive; subsequent calls are O(1) lookups.

2. **Stream Detection**: When converting tensor arguments, the system detects the device and stream. For example, `TorchDLPackExchangeAPI` provides a `current_work_stream` function pointer to retrieve the active stream from the framework [tests/python/test_dlpack_exchange_api.py:84-85]().

3. **RAII Cleanup**: The call context ensures proper cleanup even if exceptions occur. Temporary FFI objects are decremented, and the stream/allocator are restored upon completion.

4. **Allocator Propagation**: If the `DLPackExchangeAPI` struct provides a `managed_tensor_allocator` function pointer, it's registered in the environment so that C++ code can allocate tensors using the framework's internal allocator [tests/python/test_dlpack_exchange_api.py:76-77]().

Sources: [python/tvm_ffi/_optional_torch_c_dlpack.py:173-176](), [tests/python/test_dlpack_exchange_api.py:105-119]()

## Code Entity Map: Key Classes and Functions

The following table maps high-level concepts to specific code entities. Use these as entry points when exploring the codebase.

| Concept | Primary Code Entity | Location | Description |
|---------|-------------------|----------|-------------|
| **Tensor Exchange** | `DLPackExchangeAPI` | [tests/python/test_dlpack_exchange_api.py:67]() | C++ struct for high-speed tensor and stream exchange |
| **PyTorch Integration** | `TorchDLPackExchangeAPIPtr` | [python/tvm_ffi/_optional_torch_c_dlpack.py:170]() | Entry point for retrieving the PyTorch-specific exchange API |
| **Dynamic Compilation** | `load_inline` | [tests/python/test_load_inline.py:33]() | JIT-compiles C++/CUDA source strings into a callable Module |
| **Type Reflection** | `TVMFFITypeInfo` | [src/ffi/extra/reflection_extra.cc:44]() | C struct containing type metadata (fields, methods, ancestors) |
| | `MakeObjectFromPackedArgs` | [src/ffi/extra/reflection_extra.cc:33]() | Creates FFI objects dynamically using reflection metadata |
| **Stream Management** | `StreamContext` | [python/tvm_ffi/stream.py:29]() | Python context manager for stream scoping |
| | `use_torch_stream` | [python/tvm_ffi/stream.py:77]() | Synchronizes TVM-FFI with the current PyTorch stream |
| **Serialization** | `ObjectGraphSerializer` | [src/ffi/extra/serialization.cc:44]() | Reflection-based utility for serializing complex object graphs to JSON |

Sources: Multiple files as cited in table above.

## Performance Considerations

Advanced features introduce performance trade-offs. Understanding these helps in making informed design decisions.

**JIT Compilation Overhead**: The first call to `load_torch_c_dlpack_extension` or `load_inline` will trigger a compilation process using Ninja [python/tvm_ffi/_optional_torch_c_dlpack.py:139-165](). While subsequent calls are fast due to caching in `TVM_FFI_CACHE_DIR`, the initial latency can be significant.

**GIL Management**: Long-running C++ functions compiled via `load_inline` or loaded via `Module` can release the Python Global Interpreter Lock (GIL) to enable parallelism. This is controlled via calling conventions in the Cython bridge.

**DLPack Conversion Paths**:
- **Fastest**: `DLPackExchangeAPI` struct-based protocol (PyTorch with JIT extension) - direct C++ calls, no Python overhead [python/tvm_ffi/_optional_torch_c_dlpack.py:173-176]().
- **Standard**: Legacy `__dlpack__` with versioned tensors - requires Python method calls and capsule management.
- **Fallback**: Python-based conversion using `to_dlpack()` - highest overhead due to multiple Python-to-C transitions.

Sources: [python/tvm_ffi/_optional_torch_c_dlpack.py:29-31](), [python/tvm_ffi/_optional_torch_c_dlpack.py:121-123]()

## Environment API and Thread-Local State

TVM-FFI maintains thread-local state for device streams and tensor allocators. This enables implicit context passing without explicit arguments.

```mermaid
graph LR
    subgraph "Thread 1"
        Ctx1["EnvContext<br/>Thread-local storage"]
        StreamTable1["Stream Table<br/>map[device] → stream"]
        Alloc1["Allocator<br/>Function pointer"]
    end
    
    subgraph "Thread 2"
        Ctx2["EnvContext<br/>Thread-local storage"]
        StreamTable2["Stream Table<br/>map[device] → stream"]
        Alloc2["Allocator<br/>Function pointer"]
    end
    
    PyFunc1["Python Function<br/>thread 1"]
    PyFunc2["Python Function<br/>thread 2"]
    
    PyFunc1 -->|"with StreamContext"| Ctx1
    PyFunc2 -->|"with StreamContext"| Ctx2
    
    Ctx1 --> StreamTable1
    Ctx1 --> Alloc1
    Ctx2 --> StreamTable2
    Ctx2 --> Alloc2
```

**Diagram**: Thread-local environment state structure. Each thread maintains independent stream tables and allocator configurations.

Sources: [python/tvm_ffi/stream.py:29-69](), [tests/python/test_current_work_stream_gpu.py:93-96]()

**Key Capabilities**:

- **Stream Scoping**: `StreamContext` allows users to define a block of code where all FFI calls use a specific device stream [python/tvm_ffi/stream.py:29-69]().
- **Framework Sync**: `use_torch_stream` automatically detects the current PyTorch stream and sets it as the active stream in the TVM-FFI environment [python/tvm_ffi/stream.py:77-80]().
- **Implicit Allocation**: C++ code can allocate tensors via the environment, which might delegate to a framework allocator (like PyTorch's caching allocator) if registered via the exchange API [tests/python/test_dlpack_exchange_api.py:105-107]().

Sources: [python/tvm_ffi/stream.py:57-68](), [tests/python/test_dlpack_exchange_api.py:88-119]()

## Next Steps

This overview introduced the advanced features. For detailed implementation guidance:

- **[DLPack Integration](#6.1)**: DLTensor structures, managed tensor lifecycle, and cross-framework compatibility.
- **[PyTorch Integration](#6.2)**: JIT compilation process, `TorchDLPackExchangeAPI` implementation, and stream extraction.
- **[Dynamic Module Compilation](#6.3)**: `load_inline` API, cache management, and Ninja build system.
- **[Type Reflection & Metadata](#6.4)**: Querying `TypeInfo`, field access, and serialization.
- **[Stream Management & Environment Context](#6.5)**: `StreamContext` usage and device stream coordination.
- **[Rust Bindings](#6.6)**: Experimental support for safe Rust wrappers around the FFI.
- **[OrcJIT Addon](#6.7)**: Integration with LLVM ORC JIT for dynamic symbol loading and execution.

---

# Page: DLPack Integration

# DLPack Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/container/shape.h](include/tvm/ffi/container/shape.h)
- [include/tvm/ffi/container/tensor.h](include/tvm/ffi/container/tensor.h)
- [python/tvm_ffi/cython/base.pxi](python/tvm_ffi/cython/base.pxi)
- [python/tvm_ffi/cython/function.pxi](python/tvm_ffi/cython/function.pxi)
- [python/tvm_ffi/cython/tensor.pxi](python/tvm_ffi/cython/tensor.pxi)
- [python/tvm_ffi/cython/tvm_ffi_python_helpers.h](python/tvm_ffi/cython/tvm_ffi_python_helpers.h)
- [src/ffi/tensor.cc](src/ffi/tensor.cc)
- [tests/cpp/test_tensor.cc](tests/cpp/test_tensor.cc)
- [tests/python/test_function.py](tests/python/test_function.py)

</details>



## Purpose and Scope

This page documents TVM-FFI's integration with the [DLPack](https://dmlc.github.io/dlpack/latest/) standard for zero-copy tensor exchange across frameworks. DLPack enables efficient interoperability between TVM-FFI and external frameworks like PyTorch, NumPy, JAX, and others without requiring data copies.

**Related pages:**
- For general tensor operations and the `Tensor` class API, see [Tensors & Device Management](4.4)
- For PyTorch-specific optimizations including stream synchronization, see [PyTorch Integration](6.2)
- For the C++ `Tensor` API, see [Tensor API in C++](5.3)

---

## DLPack Standard Overview

DLPack provides a minimal in-memory tensor structure specification. TVM-FFI supports multiple versions of the DLPack protocol, including the versioned managed tensor introduced in DLPack v1.0.

```mermaid
graph TB
    subgraph "DLPack Structures"
        DLTensor["DLTensor<br/>(Core layout spec)"]
        DLManaged["DLManagedTensor<br/>(Pre-v1.0)"]
        DLVersioned["DLManagedTensorVersioned<br/>(v1.0+)"]
        DLPackAPI["DLPackExchangeAPI<br/>(Struct-based protocol)"]
    end
    
    subgraph "TVM-FFI Implementation"
        TensorObj["TensorObj<br/>(Inherits DLTensor)"]
        TensorPtr["Tensor ObjectRef"]
    end
    
    DLTensor -->|"Used in"| DLManaged
    DLTensor -->|"Used in"| DLVersioned
    DLTensor -->|"Base class"| TensorObj
    TensorObj -->|"Wrapped by"| TensorPtr
    
    DLManaged -->|"Exports to"| TensorObj
    DLVersioned -->|"Imports from"| TensorObj
    DLPackAPI -->|"Fast path"| TensorObj
```

Sources: [python/tvm_ffi/cython/base.pxi:58-123](), [include/tvm/ffi/container/tensor.h:125-175]()

### Core Structures

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `DLTensor` | Layout specification | `data`, `device`, `ndim`, `dtype`, `shape`, `strides`, `byte_offset` |
| `DLManagedTensor` | Pre-v1.0 managed tensor | `dl_tensor`, `manager_ctx`, `deleter` |
| `DLManagedTensorVersioned` | v1.0+ with metadata | `version`, `dl_tensor`, `manager_ctx`, `deleter`, `flags` |
| `DLPackExchangeAPI` | Struct-based protocol | Function pointers for fast conversion |

Sources: [python/tvm_ffi/cython/base.pxi:58-123]()

---

## Tensor Import Protocols

TVM-FFI supports three import mechanisms, tried in order of preference during argument setting in the Python FFI.

```mermaid
graph TD
    PyArg["Python Argument"]
    Factory["TVMFFIPyArgSetterFactory_"]
    
    CheckAPI{"Has __dlpack_c_<br/>exchange_api__?"}
    CheckDLPack{"Has __dlpack__?"}
    CheckCapsule{"Is PyCapsule?"}
    
    SetterAPI["_from_dlpack_exchange_api"]
    SetterDLPack["_from_dlpack / _from_dlpack_versioned"]
    
    ConvertAPI["managed_tensor_<br/>from_py_object_no_sync"]
    ConvertDLPack["arg.__dlpack__()"]
    
    TensorFFI["TensorObj"]
    
    PyArg --> Factory
    Factory --> CheckAPI
    CheckAPI -->|"Yes"| SetterAPI
    CheckAPI -->|"No"| CheckDLPack
    CheckDLPack -->|"Yes"| SetterDLPack
    CheckDLPack -->|"No"| CheckCapsule
    
    SetterAPI --> ConvertAPI
    SetterDLPack --> ConvertDLPack
    
    ConvertAPI --> TensorFFI
    ConvertDLPack --> TensorFFI
```

Sources: [python/tvm_ffi/cython/tensor.pxi:127-185](), [python/tvm_ffi/cython/function.pxi:155-181]()

### Protocol 1: DLPackExchangeAPI (Preferred)

The struct-based `DLPackExchangeAPI` protocol provides the fastest conversion path. Frameworks expose a struct with function pointers that allow for non-synchronizing tensor exchange and stream querying.

```mermaid
graph LR
    subgraph "DLPackExchangeAPI Struct"
        Header["header: version, prev_api"]
        Alloc["managed_tensor_allocator"]
        FromPy["managed_tensor_from_<br/>py_object_no_sync"]
        ToPy["managed_tensor_to_<br/>py_object_no_sync"]
        DLFrom["dltensor_from_<br/>py_object_no_sync"]
        Stream["current_work_stream"]
    end
    
    PyObj["PyObject*"]
    DLPack["DLManagedTensor<br/>Versioned*"]
    StreamPtr["void* stream"]
    
    PyObj -->|"FromPy"| DLPack
    DLPack -->|"ToPy"| PyObj
    PyObj -->|"DLFrom"| DLTensor
    Device["Device info"] -->|"Stream"| StreamPtr
```

The setter checks for `__dlpack_c_exchange_api__` or `__c_dlpack_exchange_api__`:

- **Exchange Implementation**: [python/tvm_ffi/cython/tensor.pxi:107-125]()
- **Context Handling**: [python/tvm_ffi/cython/function.pxi:168-181]() propagates the exchange API tag and scans for stream context during argument packing.

Sources: [python/tvm_ffi/cython/base.pxi:112-123](), [python/tvm_ffi/cython/function.pxi:155-181]()

### Protocol 2: Standard __dlpack__

The standard DLPack protocol uses the `__dlpack__` method. TVM-FFI supports both the legacy version (returning `DLManagedTensor`) and the versioned variant (returning `DLManagedTensorVersioned`).

- **Universal Helper**: `_from_dlpack_universal` [python/tvm_ffi/cython/tensor.pxi:127-185]() handles the logic of calling `__dlpack__` with version constraints.
- **Legacy Path**: `_from_dlpack` [python/tvm_ffi/cython/tensor.pxi:66-83]() consumes a PyCapsule named `"dltensor"`.
- **Versioned Path**: `_from_dlpack_versioned` [python/tvm_ffi/cython/tensor.pxi:86-105]() consumes a PyCapsule named `"dltensor_versioned"`.

Sources: [python/tvm_ffi/cython/tensor.pxi:66-185]()

---

## Tensor Export Path

TVM-FFI tensors can be exported to DLPack format via the `TensorObj` methods.

```mermaid
graph TB
    TensorObj["TensorObj<br/>(Inherits DLTensor)"]
    
    ToDLPack["ToDLPack()"]
    ToDLPackV["ToDLPackVersioned()"]
    
    DLManaged["DLManagedTensor*<br/>(Pre-v1.0)"]
    DLVersioned["DLManagedTensorVersioned*<br/>(v1.0+)"]
    
    IncRef["IncRefObjectHandle()"]
    Deleter["DLManagedTensorDeleter"]
    
    TensorObj --> ToDLPack
    TensorObj --> ToDLPackV
    
    ToDLPack --> DLManaged
    ToDLPackV --> DLVersioned
    
    ToDLPack --> IncRef
    ToDLPackV --> IncRef
    
    DLManaged -.->|"On deleter call"| Deleter
    DLVersioned -.->|"On deleter call"| Deleter
    Deleter --> DecRef["DecRefObjectHandle()"]
```

Sources: [include/tvm/ffi/container/tensor.h:136-160]()

### Export Implementation

**Pre-v1.0 Export**: [include/tvm/ffi/container/tensor.h:136-144]()
- Allocates a `DLManagedTensor`.
- Sets `manager_ctx` to the `TensorObj` itself.
- Increments the FFI object reference count to ensure the tensor stays alive while the external framework holds the DLPack pointer.

**v1.0+ Export**: [include/tvm/ffi/container/tensor.h:150-160]()
- Allocates a `DLManagedTensorVersioned`.
- Sets the `version` field using `DLPACK_MAJOR_VERSION` and `DLPACK_MINOR_VERSION`.
- Increments the FFI object reference count.

Sources: [include/tvm/ffi/container/tensor.h:136-160](), [include/tvm/ffi/container/tensor.h:167-172]()

---

## Stream Context Detection

During tensor import via `TVMFFIPyArgSetterContainerObject_`, TVM-FFI automatically detects the current stream for device synchronization if the exchange API is present.

- **Detection**: [python/tvm_ffi/cython/function.pxi:172-181]() queries the `current_work_stream` from the exchange API for non-CPU devices.
- **Application**: The detected `device_type`, `device_id`, and `stream` are stored in `TVMFFIPyCallContext` [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:94-115]().
- **Environment Setup**: Before the actual C function call, the stream is set in the thread-local environment using `TVMFFIEnvSetStream` [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:266-270]().

Sources: [python/tvm_ffi/cython/function.pxi:155-181](), [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:94-115](), [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:266-270]()

---

## Tensor Lifecycle and Memory Management

Memory management is handled via the DLPack `deleter` callback, which bridges the external framework's lifecycle with TVM-FFI's reference counting.

- **Import Lifecycle**: When a `Tensor` is created from DLPack, it wraps the `DLManagedTensor` and its deleter [include/tvm/ffi/container/tensor.h:209-234]().
- **Export Lifecycle**: When a `Tensor` is exported, `DLManagedTensorDeleter` [include/tvm/ffi/container/tensor.h:167-172]() is used. It calls `DecRefObjectHandle` on the `TensorObj` once the external framework releases the tensor.

Sources: [include/tvm/ffi/container/tensor.h:167-172](), [include/tvm/ffi/container/tensor.h:209-234]()

---

## C API Implementation

The core implementation for DLPack conversion resides in the C++ layer, exposed via the stable C ABI.

| Function | Purpose |
|----------|---------|
| `TVMFFITensorFromDLPack` | Converts `DLManagedTensor` to FFI `Tensor` |
| `TVMFFITensorFromDLPackVersioned` | Converts `DLManagedTensorVersioned` to FFI `Tensor` |
| `TVMFFITensorToDLPack` | Generates `DLManagedTensor` from FFI `Tensor` |
| `TVMFFITensorToDLPackVersioned` | Generates `DLManagedTensorVersioned` from FFI `Tensor` |

Sources: [src/ffi/tensor.cc:79-111]()

### Layout Validation
During import, TVM-FFI can enforce specific layout constraints:
- **Alignment**: `IsAligned` [include/tvm/ffi/container/tensor.h:83-90]() checks if the data pointer respects a required alignment.
- **Contiguity**: `IsContiguous` [include/tvm/ffi/container/tensor.h:57-75]() verifies that the strides match a row-major contiguous layout.

Sources: [include/tvm/ffi/container/tensor.h:57-90](), [src/ffi/tensor.cc:79-95]()

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/torch_c_dlpack_ext/README.md](addons/torch_c_dlpack_ext/README.md)
- [addons/torch_c_dlpack_ext/build_backend.py](addons/torch_c_dlpack_ext/build_backend.py)
- [addons/torch_c_dlpack_ext/pyproject.toml](addons/torch_c_dlpack_ext/pyproject.toml)
- [addons/torch_c_dlpack_ext/torch_c_dlpack_ext/__init__.py](addons/torch_c_dlpack_ext/torch_c_dlpack_ext/__init__.py)
- [addons/torch_c_dlpack_ext/torch_c_dlpack_ext/core.py](addons/torch_c_dlpack_ext/torch_c_dlpack_ext/core.py)
- [python/tvm_ffi/_optional_torch_c_dlpack.py](python/tvm_ffi/_optional_torch_c_dlpack.py)
- [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py](python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py)
- [tests/python/test_container_dlpack_conversion.py](tests/python/test_container_dlpack_conversion.py)
- [tests/python/test_current_work_stream_gpu.py](tests/python/test_current_work_stream_gpu.py)
- [tests/python/test_dlpack_exchange_api.py](tests/python/test_dlpack_exchange_api.py)
- [tests/python/test_optional_torch_c_dlpack.py](tests/python/test_optional_torch_c_dlpack.py)

</details>



## Purpose and Scope

This page documents TVM-FFI's optimized PyTorch integration, which provides zero-copy tensor exchange and automatic stream synchronization between PyTorch and TVM-FFI. The integration is designed to minimize overhead when passing `torch.Tensor` objects to TVM-FFI functions and automatically synchronize CUDA/ROCm streams to ensure correct asynchronous execution.

**Key Features:**
- **Zero-copy exchange:** Uses the `__dlpack_c_exchange_api__` (or legacy `__c_dlpack_exchange_api__`) protocol for struct-level communication [python/tvm_ffi/_optional_torch_c_dlpack.py:73-89]().
- **JIT Compilation:** Automatically builds a C++ extension to bridge PyTorch and TVM-FFI if a pre-built one is not found [python/tvm_ffi/_optional_torch_c_dlpack.py:120-167]().
- **Stream Synchronization:** Automatically detects the current PyTorch stream and sets it in the TVM-FFI environment [tests/python/test_current_work_stream_gpu.py:45-97]().
- **Lazy Container Conversion:** Supports returning FFI containers (Array, Map) that lazily convert internal tensors to `torch.Tensor` upon access [tests/python/test_container_dlpack_conversion.py:18-125]().

---

## Architecture Overview

The integration bridges the gap between PyTorch's `ATen` library and TVM-FFI's DLPack-based system. It primarily operates by patching the `torch.Tensor` class with a C-API pointer wrapped in a `PyCapsule`.

### Component Association Diagram

This diagram maps the high-level integration concepts to specific code entities and file locations.

```mermaid
graph TB
    subgraph "Python Layer [python/tvm_ffi/]"
        OptionalTorch["_optional_torch_c_dlpack.py"]
        BuildScript["utils/_build_optional_torch_c_dlpack.py"]
        StreamAPI["stream.py"]
    end
    
    subgraph "C++ Extension [addons/torch_c_dlpack_ext/]"
        CppSource["cpp_source (string in build script)"]
        ExchangeAPI["struct DLPackExchangeAPI"]
        TorchExchange["struct TorchDLPackExchangeAPI"]
    end
    
    subgraph "Patched Runtime"
        TorchTensor["torch.Tensor"]
        Attr1["__dlpack_c_exchange_api__"]
        Attr2["__c_dlpack_exchange_api__"]
    end

    OptionalTorch -- "Invokes" --> BuildScript
    BuildScript -- "Compiles" --> CppSource
    CppSource -- "Implements" --> TorchExchange
    TorchExchange -- "Cast to" --> ExchangeAPI
    OptionalTorch -- "Patches" --> TorchTensor
    TorchTensor -- "Holds" --> Attr1
    TorchTensor -- "Holds" --> Attr2
    
    style OptionalTorch fill:none
    style BuildScript fill:none
    style CppSource fill:none
```

**Sources:** [python/tvm_ffi/_optional_torch_c_dlpack.py:17-31](), [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:40-54](), [addons/torch_c_dlpack_ext/torch_c_dlpack_ext/core.py:42-81]()

---

## DLPack Exchange API Protocol

The core of the optimization is the `DLPackExchangeAPI`. Instead of calling Python-level `__dlpack__` methods which involve GIL overhead and multiple object allocations, TVM-FFI retrieves a C function pointer struct from the `torch.Tensor` class.

### The Exchange API Struct

The extension implements several critical function pointers defined in the DLPack standard:

| Function Pointer | Implementation Logic | Source |
| :--- | :--- | :--- |
| `managed_tensor_allocator` | Calls `at::empty` to allocate a new PyTorch tensor as a DLManagedTensor. | [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:207-221]() |
| `managed_tensor_from_py_object_no_sync` | Converts a `PyObject*` (torch.Tensor) to `DLManagedTensorVersioned*` without stream sync. | [tests/python/test_dlpack_exchange_api.py:121-142]() |
| `current_work_stream` | Queries PyTorch's `c10::cuda::getCurrentCUDAStream` or HIP equivalent. | [tests/python/test_current_work_stream_gpu.py:59-78]() |

### Implementation Flow: Natural Language to Code

```mermaid
sequenceDiagram
    participant P as Python (tvm_ffi)
    participant C as ctypes/CDLL
    participant E as C++ Extension (torch_c_dlpack_ext)
    participant T as torch.Tensor Class

    Note over P: load_torch_c_dlpack_extension()
    P->>C: Load libtorch_c_dlpack_addon_torchXX-device.so
    C->>E: Call TorchDLPackExchangeAPIPtr()
    E-->>C: Returns uint64_t (raw pointer to API struct)
    C-->>P: Pointer as Integer
    P->>P: _create_dlpack_exchange_api_capsule(ptr)
    P->>T: setattr(torch.Tensor, "__dlpack_c_exchange_api__", capsule)
    Note over T: All Tensor instances now have C-level access
```

**Sources:** [python/tvm_ffi/_optional_torch_c_dlpack.py:47-70](), [python/tvm_ffi/_optional_torch_c_dlpack.py:120-177](), [addons/torch_c_dlpack_ext/torch_c_dlpack_ext/core.py:42-81]()

---

## JIT Compilation Mechanism

If the pre-built `torch-c-dlpack-ext` package is not installed, TVM-FFI attempts to JIT-compile the extension on the fly.

1.  **Detection:** Checks if `torch.Tensor` already has the attribute [python/tvm_ffi/_optional_torch_c_dlpack.py:98-102]().
2.  **Environment Check:** Determines if the environment is CPU, CUDA, or ROCm (HIP) [python/tvm_ffi/_optional_torch_c_dlpack.py:127-135]().
3.  **Build Execution:** Runs `utils/_build_optional_torch_c_dlpack.py` as a subprocess [python/tvm_ffi/_optional_torch_c_dlpack.py:141-158]().
4.  **Caching:** Stores the resulting shared library in `~/.cache/tvm-ffi` [python/tvm_ffi/_optional_torch_c_dlpack.py:122-138]().

The build script uses `torch.utils.cpp_extension` to handle the complexities of finding ATen headers and matching the PyTorch ABI [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:31-33]().

**Sources:** [python/tvm_ffi/_optional_torch_c_dlpack.py:92-185](), [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:1-35]()

---

## Stream and Device Management

The integration ensures that TVM-FFI kernels execute on the same stream PyTorch is currently using.

### Stream Synchronization Logic
The extension's `current_work_stream` implementation bridges PyTorch's internal stream management to TVM-FFI:
- **CUDA:** Uses `c10::cuda::getCurrentCUDAStream` [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:46-48]().
- **ROCm:** Uses `c10::hip::getCurrentHIPStream` and handles "HIP masquerading as CUDA" logic if necessary [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:49-52]().

### Device Mapping
The integration provides a robust mapping between `at::Device` and `DLDevice`:
- Supports CPU, CUDA, ROCm (HIP), OpenCL, XPU (OneAPI), MAIA, and MPS [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:137-179]().
- Handles device indexing, especially for XPU which uses `at::detail::getXPUHooks()` [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:161-164]().

**Sources:** [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:137-179](), [tests/python/test_current_work_stream_gpu.py:59-78]()

---

## Lazy Container Conversion

A powerful feature of the PyTorch integration is the ability for TVM-FFI containers (like `Array` or `Map`) to return `torch.Tensor` objects instead of `tvm_ffi.Tensor` objects when the Exchange API is active.

### Data Flow for Container Conversion

```mermaid
graph LR
    subgraph "C++ Side"
        FFIArr["Array<Tensor>"]
    end
    
    subgraph "Python Bridge"
        PyArr["tvm_ffi.Array"]
        GetItem["__getitem__"]
    end
    
    subgraph "PyTorch Integration"
        ExAPI["DLPackExchangeAPI"]
        ToPy["managed_tensor_to_py_object_no_sync"]
    end

    FFIArr -- "Wrapped as" --> PyArr
    PyArr -- "Index Access" --> GetItem
    GetItem -- "Check Exchange API" --> ExAPI
    ExAPI -- "Convert Pointer" --> ToPy
    ToPy -- "Returns" --> TorchT["torch.Tensor"]
```

**Key Behaviors:**
- **Identity Preservation:** Accessing the same element multiple times returns the same PyTorch tensor view (zero-copy) [tests/python/test_container_dlpack_conversion.py:187-196]().
- **Nested Support:** Works recursively for `Array<Array<Tensor>>` or `Map<String, Tensor>` [tests/python/test_container_dlpack_conversion.py:63-82]().
- **Fallback:** If no PyTorch input was detected in the current call context, it falls back to returning standard `tvm_ffi.Tensor` objects [tests/python/test_container_dlpack_conversion.py:155-163]().

**Sources:** [tests/python/test_container_dlpack_conversion.py:1-125]()

---

## Dtype Support

The integration supports a wide range of PyTorch scalar types, mapping them to DLPack data types.

| PyTorch ScalarType | DLPack Code | Notes |
| :--- | :--- | :--- |
| `Float8_e5m2`, `Float8_e4m3fn`, etc. | `kDLFloat8_...` | Requires PyTorch >= 2.6 [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:107-118]() |
| `BFloat16` | `kDLBfloat` | [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:104-106]() |
| `Bool` | `kDLBool` | [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:96-98]() |
| `ComplexHalf/Float/Double` | `kDLComplex` | [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:99-103]() |
| `Float4_e2m1fn_x2` | `kDLFloat4_e2m1fn` | Lanes=2, Bits=4; Requires PyTorch >= 2.8 [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:124-130]() |

**Sources:** [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py:58-135]()

---

# Page: Dynamic Module Compilation

# Dynamic Module Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/inline_module/main.py](examples/inline_module/main.py)
- [pyproject.toml](pyproject.toml)
- [python/tvm_ffi/__init__.py](python/tvm_ffi/__init__.py)
- [python/tvm_ffi/cpp/extension.py](python/tvm_ffi/cpp/extension.py)
- [python/tvm_ffi/utils/embed_cubin.py](python/tvm_ffi/utils/embed_cubin.py)
- [rust/tvm-ffi/scripts/generate_example_lib.py](rust/tvm-ffi/scripts/generate_example_lib.py)
- [tests/python/test_build.cc](tests/python/test_build.cc)
- [tests/python/test_build.py](tests/python/test_build.py)
- [tests/python/test_build_inline.py](tests/python/test_build_inline.py)
- [tests/python/test_load_inline.py](tests/python/test_load_inline.py)

</details>



This page describes the JIT (Just-In-Time) compilation system for dynamically compiling C++ and CUDA source code into loadable TVM-FFI modules. This system enables users to write inline C++/CUDA code in Python and have it automatically compiled, cached, and loaded as a module.

For information about loading pre-compiled modules, see [Module System](#4.6). For information about the module object API, see [Module System](#4.6).

## Overview

The dynamic module compilation system provides two primary functions in [python/tvm_ffi/cpp/extension.py]():

- `load_inline()` - Compiles source code and returns a loaded `Module` object.
- `build_inline()` - Compiles source code and returns the path to the compiled shared library.
- `build()` - Compiles source files (from paths) into object files or shared libraries.

These functions accept C++ and/or CUDA source code as strings or file paths, compile them using the Ninja build system, and cache the results to avoid recompilation. The compiled modules can then call TVM-FFI functions, work with tensors, and integrate with PyTorch/NumPy.

**Sources:** [python/tvm_ffi/cpp/extension.py:17-34](), [python/tvm_ffi/cpp/extension.py:844-934]()

## Compilation Pipeline

The following diagram illustrates the end-to-end compilation flow from source code to a loaded module:

```mermaid
flowchart TB
    UserCode["Python Code<br/>tvm_ffi.cpp.load_inline()"]
    
    subgraph Input
        CppSrc["cpp_sources<br/>String or List[String]"]
        CudaSrc["cuda_sources<br/>String or List[String]"]
        FuncSpec["functions<br/>Mapping or List"]
        ExtraFlags["extra_cflags<br/>extra_cuda_cflags<br/>extra_ldflags"]
    end
    
    subgraph "Source Processing"
        Concat["Concatenate Sources"]
        Decorate["_decorate_with_tvm_ffi()<br/>Add export macros"]
        Hash["_hash_sources()<br/>SHA256 digest"]
    end
    
    subgraph "Cache Management"
        CacheDir["Cache Directory<br/>~/.cache/tvm-ffi/name_hash/"]
        CacheCheck{Cache Hit?}
        Lock["FileLock<br/>Ensure atomic build"]
    end
    
    subgraph "Build Generation"
        WriteMain["Write main.cpp"]
        WriteCuda["Write cuda.cu<br/>(if CUDA enabled)"]
        GenNinja["_generate_ninja_build()<br/>Generate build.ninja"]
    end
    
    subgraph "Platform Detection"
        DetectCUDA["_find_cuda_home()<br/>Detect CUDA"]
        GetArch["_get_cuda_target()<br/>nvidia-smi query"]
        DetectMSVC["Check IS_WINDOWS<br/>Setup MSVC env"]
    end
    
    subgraph "Compilation"
        RunNinja["_build_ninja()<br/>Execute ninja"]
        CompileCpp["Compile main.o"]
        CompileCuda["Compile cuda.o<br/>(if CUDA)"]
        Link["Link to .so/.dll"]
    end
    
    subgraph Output
        LibPath["Shared Library Path<br/>name.so or name.dll"]
        LoadMod["load_module(lib_path)<br/>Return Module object"]
    end
    
    UserCode --> CppSrc
    UserCode --> CudaSrc
    UserCode --> FuncSpec
    UserCode --> ExtraFlags
    
    CppSrc --> Concat
    CudaSrc --> Concat
    Concat --> Decorate
    FuncSpec --> Decorate
    
    Decorate --> Hash
    ExtraFlags --> Hash
    
    Hash --> CacheDir
    CacheDir --> CacheCheck
    
    CacheCheck -->|Hit| LibPath
    CacheCheck -->|Miss| Lock
    
    Lock --> WriteMain
    Lock --> WriteCuda
    Lock --> GenNinja
    
    GenNinja --> DetectCUDA
    GenNinja --> GetArch
    GenNinja --> DetectMSVC
    
    DetectCUDA --> RunNinja
    GetArch --> RunNinja
    DetectMSVC --> RunNinja
    
    RunNinja --> CompileCpp
    RunNinja --> CompileCuda
    CompileCpp --> Link
    CompileCuda --> Link
    
    Link --> LibPath
    LibPath --> LoadMod
    LoadMod --> UserCode
```

**Sources:** [python/tvm_ffi/cpp/extension.py:65-117](), [python/tvm_ffi/cpp/extension.py:534-640](), [python/tvm_ffi/cpp/extension.py:732-842]()

## Source Code Processing

### Concatenation and Decoration

When multiple source files are provided, they are concatenated into single strings for C++ and CUDA respectively. The `_decorate_with_tvm_ffi()` function adds necessary includes and export macros:

```cpp
#include <tvm/ffi/container/tensor.h>
#include <tvm/ffi/dtype.h>
#include <tvm/ffi/error.h>
#include <tvm/ffi/extra/c_env_api.h>
#include <tvm/ffi/function.h>

// User source code here

TVM_FFI_DLL_EXPORT_TYPED_FUNC(function_name, function_name);
```

The `TVM_FFI_DLL_EXPORT_TYPED_FUNC` macro registers each specified function with the module's function registry, making it callable from Python.

**Sources:** [python/tvm_ffi/cpp/extension.py:511-532](), [python/tvm_ffi/cpp/extension.py:651-700]()

### Content Hashing

The `_hash_sources()` function generates a unique hash from:
- C++ source code and file paths
- CUDA source code and file paths
- Function specifications
- Compiler flags (`extra_cflags`, `extra_cuda_cflags`, `extra_ldflags`)
- Include paths
- Embedded CUBIN data (if any)

This hash is used to create a unique cache directory name: `{name}_{hash[:16]}`.

**Sources:** [python/tvm_ffi/cpp/extension.py:65-117](), [python/tvm_ffi/cpp/extension.py:756-768]()

## Caching System

### Cache Directory Structure

```
~/.cache/tvm-ffi/              (or $TVM_FFI_CACHE_DIR)
└── hello_a1b2c3d4e5f6g7h8/    (module_name + hash)
    ├── lock                    (File lock for concurrent builds)
    ├── main.cpp                (Generated C++ source)
    ├── cuda.cu                 (Generated CUDA source, if applicable)
    ├── build.ninja             (Ninja build file)
    ├── main.o                  (Compiled object file)
    ├── cuda.o                  (Compiled CUDA object, if applicable)
    └── hello.so                (Final shared library)
```

The cache mechanism:
1. Computes hash of all inputs via `_hash_sources`.
2. Checks if `{cache_dir}/{name}_{hash}/` exists.
3. If cache hit and library exists, skips compilation.
4. If cache miss, acquires `FileLock` and builds.

The `FileLock` at [python/tvm_ffi/cpp/extension.py:785]() ensures that concurrent processes don't simultaneously attempt to build the same module.

**Sources:** [python/tvm_ffi/cpp/extension.py:34-35](), [python/tvm_ffi/cpp/extension.py:756-795]()

## Ninja Build File Generation

### Build File Structure

The `_generate_ninja_build()` function creates a `build.ninja` file with the following structure:

```mermaid
graph TB
    subgraph "Ninja Variables"
        NinjaVer["ninja_required_version = 1.3"]
        CxxVar["cxx = c++ or cl"]
        CFlags["cflags = -std=c++17 -fPIC -O2 ..."]
        NvccVar["nvcc = /path/to/nvcc"]
        CudaFlags["cuda_cflags = -Xcompiler -fPIC ..."]
        LdFlags["ldflags = -shared -L... -ltvm_ffi"]
    end
    
    subgraph "Ninja Rules"
        CompileRule["rule compile<br/>compile .cpp to .o"]
        CudaRule["rule compile_cuda<br/>compile .cu to .o"]
        LinkRule["rule link<br/>link objects to .so/.dll"]
    end
    
    subgraph "Build Targets"
        MainObj["build main.o:<br/>compile main.cpp"]
        CudaObj["build cuda.o:<br/>compile_cuda cuda.cu"]
        SharedLib["build name.so:<br/>link main.o cuda.o"]
        Default["default name.so"]
    end
    
    NinjaVer --> CompileRule
    CxxVar --> CompileRule
    CFlags --> CompileRule
    NvccVar --> CudaRule
    CudaFlags --> CudaRule
    LdFlags --> LinkRule
    
    CompileRule --> MainObj
    CudaRule --> CudaObj
    LinkRule --> SharedLib
    
    MainObj --> SharedLib
    CudaObj --> SharedLib
    SharedLib --> Default
```

### Platform-Specific Flags

| Platform | Compiler | Default C++ Flags | Default Linker Flags |
|----------|----------|-------------------|---------------------|
| Linux/macOS | `c++` | `-std=c++17 -fPIC -O2` | `-shared -L{lib_path} -ltvm_ffi` |
| Windows | `cl` | `/std:c++17 /MD /EHsc` | `/DLL /LIBPATH:{lib_path} tvm_ffi.lib` |

The include paths automatically added:
- `find_include_path()` - TVM-FFI headers.
- `find_dlpack_include_path()` - DLPack headers.

**Sources:** [python/tvm_ffi/cpp/extension.py:276-466](), [python/tvm_ffi/cpp/extension.py:32-33]()

## Platform-Specific Compilation

### Windows MSVC Environment

On Windows, the system must locate and initialize the MSVC Developer Command Prompt environment. The `_run_command_in_dev_prompt()` function:

1. Uses `vswhere.exe` to locate Visual Studio installation.
2. Finds `VsDevCmd.bat` in the installation path.
3. Executes commands within the developer environment via `cmd.exe`.

```mermaid
sequenceDiagram
    participant Build as "_build_ninja()"
    participant MSVC as "_run_command_in_dev_prompt()"
    participant VsWhere as "vswhere.exe"
    participant VsDevCmd as "VsDevCmd.bat"
    participant Ninja as "ninja.exe"
    
    Build->>MSVC: Execute ninja command
    MSVC->>VsWhere: Find VS installation
    VsWhere-->>MSVC: Return install path
    MSVC->>VsDevCmd: Initialize dev environment
    VsDevCmd-->>MSVC: Environment ready
    MSVC->>Ninja: Run ninja build
    Ninja-->>MSVC: Build output
    MSVC-->>Build: Return status
```

The generated command:
```cmd
"C:\...\VsDevCmd.bat" -arch=x64 & ninja -v
```

**Sources:** [python/tvm_ffi/cpp/extension.py:204-266](), [python/tvm_ffi/cpp/extension.py:468-509]()

### Linux/macOS Compilation

On Unix-like systems, the build process:
1. Directly invokes `ninja` via `subprocess.run` in `_build_ninja`.
2. Uses `c++` compiler (respects `$CXX` environment variable).
3. Generates dependency files with `-MMD -MF`.
4. Links against `libtvm_ffi.so` in the package's lib directory via `find_libtvm_ffi`.

**Sources:** [python/tvm_ffi/cpp/extension.py:468-509](), [python/tvm_ffi/cpp/extension.py:32-33]()

## GPU Support (CUDA and HIP)

### Backend Detection

The system auto-detects whether to use CUDA or HIP (ROCm) via `_detect_gpu_backend`. It checks:
1. `TVM_FFI_GPU_BACKEND` environment variable.
2. Availability of ROCm home via `_find_rocm_home`.
3. Default to CUDA.

**Sources:** [python/tvm_ffi/cpp/extension.py:40-62]()

### CUDA Detection and Arch

The `_find_cuda_home()` function locates the CUDA installation via `$CUDA_HOME`, `$CUDA_PATH`, or `nvcc` path. Architecture is detected via `nvidia-smi` or `$TVM_FFI_CUDA_ARCH_LIST`.

**Sources:** [python/tvm_ffi/cpp/extension.py:133-158](), [python/tvm_ffi/cpp/extension.py:161-201]()

### CUBIN Embedding

The `embed_cubin` utility allows embedding pre-compiled CUDA binaries into object files. This is used in C++ via the `TVM_FFI_EMBED_CUBIN` macro.

**Sources:** [python/tvm_ffi/utils/embed_cubin.py:50-115]()

## Function Export

Functions are exported using the `TVM_FFI_DLL_EXPORT_TYPED_FUNC` macro. The `functions` parameter accepts three formats:

| Format | Example | Description |
|--------|---------|-------------|
| String | `"add_one"` | Single function, no docstring. |
| Sequence | `["add_one", "add_two"]` | Multiple functions, no docstrings. |
| Mapping | `{"add_one": "Adds one to input"}` | Functions with docstrings. |

**Sources:** [python/tvm_ffi/cpp/extension.py:677-700]()

## API Reference

### load_inline()

```python
def load_inline(
    name: str,
    *,
    cpp_sources: Sequence[str] | str | None = None,
    cuda_sources: Sequence[str] | str | None = None,
    functions: Mapping[str, str] | Sequence[str] | str | None = None,
    extra_cflags: Sequence[str] | None = None,
    extra_cuda_cflags: Sequence[str] | None = None,
    extra_ldflags: Sequence[str] | None = None,
    extra_include_paths: Sequence[str] | None = None,
    build_directory: str | None = None,
    backend: BACKEND_STR | None = None,
) -> Module
```

Compiles, builds, and loads a module from inline source code.

**Sources:** [python/tvm_ffi/cpp/extension.py:844-934]()

### build()

```python
def build(
    name: str,
    sources: Sequence[str],
    *,
    output: str | None = None,
    extra_cflags: Sequence[str] | None = None,
    extra_cuda_cflags: Sequence[str] | None = None,
    extra_ldflags: Sequence[str] | None = None,
    extra_include_paths: Sequence[str] | None = None,
    build_directory: str | None = None,
    backend: BACKEND_STR | None = None,
) -> str
```

Builds a shared library or object file from existing source file paths.

**Sources:** [python/tvm_ffi/cpp/extension.py:534-640]()

## Usage Examples

### Basic CPU-Only Example

```python
import numpy as np
import tvm_ffi.cpp
from tvm_ffi.module import Module

mod: Module = tvm_ffi.cpp.load_inline(
    name="add_example",
    cpp_sources="""
        void add_one_cpu(tvm::ffi::TensorView x, tvm::ffi::TensorView y) {
            TVM_FFI_ICHECK(x.ndim() == 1);
            for (int i = 0; i < x.size(0); ++i) {
                static_cast<float*>(y.data_ptr())[i] = 
                    static_cast<float*>(x.data_ptr())[i] + 1.0f;
            }
        }
    """,
    functions=["add_one_cpu"]
)

x = np.array([1, 2, 3, 4, 5], dtype=np.float32)
y = np.empty_like(x)
mod.add_one_cpu(x, y)
```

**Sources:** [tests/python/test_load_inline.py:32-55]()

### Building Object Files then Linking

```python
# Build a .o file
obj_path = tvm_ffi.cpp.build_inline(
    name="hello_obj",
    cpp_sources="void add_one_cpu(...) { ... }",
    functions=["add_one_cpu"],
    output="hello_obj.o"
)

# Link the .o file into a shared library
lib_path = tvm_ffi.cpp.build(
    name="hello_from_obj",
    sources=[obj_path]
)
```

**Sources:** [tests/python/test_build_inline.py:87-113]()

## Integration with Environment Context

Functions compiled via `load_inline` automatically integrate with TVM-FFI's environment context system:

1. **Stream Management**: CUDA/HIP streams are extracted from tensors and accessed via `TVMFFIEnvGetStream()`.
2. **Tensor Allocation**: Can use `TVMFFIEnvTensorAlloc` to allocate tensors.
3. **Device Context**: Device information is available from `TensorView` arguments.

**Sources:** [examples/inline_module/main.py:61-72](), [tests/python/test_load_inline.py:167-183]()

---

# Page: Type Reflection & Metadata

# Type Reflection & Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/reflection/accessor.h](include/tvm/ffi/reflection/accessor.h)
- [include/tvm/ffi/reflection/creator.h](include/tvm/ffi/reflection/creator.h)
- [include/tvm/ffi/reflection/overload.h](include/tvm/ffi/reflection/overload.h)
- [include/tvm/ffi/reflection/registry.h](include/tvm/ffi/reflection/registry.h)
- [python/tvm_ffi/cython/type_info.pxi](python/tvm_ffi/cython/type_info.pxi)
- [python/tvm_ffi/dataclasses/py_class.py](python/tvm_ffi/dataclasses/py_class.py)
- [src/ffi/extra/dataclass.cc](src/ffi/extra/dataclass.cc)
- [src/ffi/extra/reflection_extra.cc](src/ffi/extra/reflection_extra.cc)
- [src/ffi/extra/serialization.cc](src/ffi/extra/serialization.cc)
- [tests/cpp/test_metadata.cc](tests/cpp/test_metadata.cc)
- [tests/python/test_dataclass_py_class.py](tests/python/test_dataclass_py_class.py)
- [tests/python/test_metadata.py](tests/python/test_metadata.py)

</details>



This page describes TVM-FFI's runtime type reflection and metadata system. This system enables Python code to introspect C++ types at runtime, query their fields and methods, access type hierarchies, and obtain type schema information. The reflection system is the foundation for automatic Python class generation, property accessors, and type-safe function calling.

For information about the underlying object lifecycle and reference counting, see [Object Lifecycle & Memory Management](#3.3). For information about type registration and the TypeTable, see [Type System & Registration](#3.2).

## Purpose and Scope

The type reflection system provides:
- **Runtime type introspection**: Query type hierarchies, fields, and methods at runtime.
- **Automatic property generation**: Create Python properties backed by C++ field getters/setters.
- **Type schema annotations**: Structured type information for generating type hints and validation.
- **Dynamic class generation**: Automatically create Python classes for C++ types using reflection data.
- **Metadata system**: Attach arbitrary JSON metadata to types, fields, methods, and functions for documentation or specialized behavior.
- **Dataclass Semantics**: Support for Python-defined FFI types via the `@py_class` decorator.

## Type Registration and Lookup

The type system maintains a global registry mapping type keys (strings) to type indices (integers) and type information structures. Python accesses this registry through the C API to build reflection metadata.

```mermaid
graph TB
    TypeKey["Type Key String<br/>'testing.TestObjectBase'"]
    TypeIndex["Type Index Integer<br/>Runtime identifier"]
    TypeTable["Global TypeTable<br/>C++ registry"]
    TypeInfo["TVMFFITypeInfo*<br/>C struct with metadata"]
    
    TypeKey -->|"TVMFFITypeKeyToIndex"| TypeIndex
    TypeIndex -->|"TVMFFIGetTypeInfo"| TypeInfo
    TypeTable -->|"Contains"| TypeInfo
    
    TypeInfo -->|"Fields"| FieldInfoArray["TVMFFIFieldInfo[]<br/>name, doc, getter, setter"]
    TypeInfo -->|"Methods"| MethodInfoArray["TVMFFIMethodInfo[]<br/>name, doc, function"]
    TypeInfo -->|"Ancestors"| AncestorArray["TVMFFITypeAncestor[]<br/>Parent type indices"]
    
    PythonTypeInfo["Python TypeInfo<br/>dataclass"]
    TypeKey2["TYPE_KEY_TO_INFO<br/>dict[str, TypeInfo]"]
    TypeIndex2["TYPE_INDEX_TO_INFO<br/>list[TypeInfo]"]
    TypeCls["TYPE_INDEX_TO_CLS<br/>list[type]"]
    
    TypeInfo -->|"_type_info_create_from_type_key"| PythonTypeInfo
    PythonTypeInfo -->|"Stored in"| TypeKey2
    PythonTypeInfo -->|"Stored in"| TypeIndex2
    TypeCls -->|"Maps type_index"| PythonClass["Python Class Object"]
    PythonClass -->|"__tvm_ffi_type_info__"| PythonTypeInfo
```

**Sources:** [python/tvm_ffi/cython/type_info.pxi:220-241](), [include/tvm/ffi/reflection/accessor.h:40-49]()

### Type Key to Index Resolution

The function `_object_type_key_to_index` (or `TypeKeyToIndex` in C++) converts a type key string to its runtime type index. This calls `TVMFFITypeKeyToIndex` in the C API, which looks up the type in the global TypeTable.

**Sources:** [include/tvm/ffi/reflection/accessor.h:43-43]()

### Type Index to Key Resolution

The inverse operation retrieves the type key string from a type index. This calls `TVMFFIGetTypeInfo` to retrieve the `TVMFFITypeInfo*` structure and extracts the `type_key` field.

**Sources:** [include/tvm/ffi/reflection/accessor.h:44-44]()

## TypeInfo Structure

The `TypeInfo` dataclass aggregates all reflection metadata for a single C++ type. It is created by querying the C API and parsing the `TVMFFITypeInfo` structure.

```mermaid
graph TB
    TypeInfo["TypeInfo<br/>dataclass"]
    
    TypeInfo -->|"type_cls"| PythonClass["Optional[type]<br/>Python class or None"]
    TypeInfo -->|"type_index"| TypeIndex["int<br/>Runtime identifier"]
    TypeInfo -->|"type_key"| TypeKey["str<br/>'testing.TestObjectBase'"]
    TypeInfo -->|"type_ancestors"| Ancestors["list[int]<br/>Parent type indices"]
    TypeInfo -->|"fields"| FieldList["list[TypeField]<br/>Field descriptors"]
    TypeInfo -->|"methods"| MethodList["list[TypeMethod]<br/>Method descriptors"]
    TypeInfo -->|"parent_type_info"| ParentInfo["Optional[TypeInfo]<br/>Parent's TypeInfo"]
    
    FieldList -->|"Contains"| TypeField["TypeField<br/>name, doc, getter, setter, metadata"]
    MethodList -->|"Contains"| TypeMethod["TypeMethod<br/>name, doc, func, is_static, metadata"]
```

**Sources:** [python/tvm_ffi/cython/type_info.pxi:220-241]()

## Field Reflection

Fields are exposed as Python properties backed by `FieldGetter` and `FieldSetter` callables.

### Field Accessors (C++)

C++ provides `FieldGetter` and `FieldSetter` wrappers that compute field addresses using offsets and invoke the registered C-level getters/setters.

```cpp
// Example C++ Field Accessor
const TVMFFIFieldInfo* field_info = GetFieldInfo("my.Type", "my_field");
FieldGetter getter(field_info);
Any value = getter(obj_ptr);
```

**Sources:** [include/tvm/ffi/reflection/accessor.h:86-121](), [include/tvm/ffi/reflection/accessor.h:126-160]()

### FieldGetter/Setter Implementation (Cython)

The Cython layer implements `FieldGetter` and `FieldSetter` to bridge Python calls to the C function pointers stored in `TVMFFIFieldInfo`.

```cython
cdef class FieldGetter:
    def __call__(self, CObject obj):
        cdef void* field_ptr = (<char*>obj.chandle) + self.offset
        self.getter(field_ptr, &result)
        return make_ret(result)
```

**Sources:** [python/tvm_ffi/cython/type_info.pxi:31-44](), [python/tvm_ffi/cython/type_info.pxi:47-77]()

## Type Schema System

The `TypeSchema` provides structured type annotations that can be converted to Python type hints. It supports recursive types, optionals, and variants.

### Type Schema Mapping

The `_TYPE_SCHEMA_ORIGIN_CONVERTER` maps C++ and FFI-specific types to Python-native or FFI-canonical types.

| C++ / FFI Origin | Python-space Mapping |
| :--- | :--- |
| `ffi.Array`, `std::vector` | `Array` |
| `ffi.Map`, `std::map` | `Map` |
| `std::optional` | `Optional` |
| `std::variant` | `Union` |
| `std::string`, `const char*` | `str` |
| `DLTensor*`, `ffi.Tensor` | `Tensor` |

**Sources:** [python/tvm_ffi/cython/type_info.pxi:79-118]()

### TypeSchema Rendering

`TypeSchema` can render itself into a Python-compatible string representation, handling `Optional`, `Union`, and generic arguments for containers like `Array` and `Map`.

**Sources:** [python/tvm_ffi/cython/type_info.pxi:158-218]()

## Python-Defined FFI Classes (`@py_class`)

The `@py_class` decorator allows defining FFI-compatible classes directly in Python. This involves a two-phase registration process.

### Registration Phases

1.  **Phase 1 (`_register_type_without_fields`)**: Allocates a C-level type index and inserts the class into the global registry. This allows self-referential annotations to resolve.
2.  **Phase 2 (`_register_fields_into_type`)**: Resolves type hints (via `typing.get_type_hints`), validates field ordering, and registers fields with the Cython layer.

**Sources:** [python/tvm_ffi/dataclasses/py_class.py:42-62](), [python/tvm_ffi/dataclasses/py_class.py:93-112]()

### Field Metadata and Traits (C++)

In C++, `FieldInfoBuilder` and `MethodInfoBuilder` are used to accumulate metadata before final registration. Traits like `DefaultValue` and `Metadata` can be applied to fields.

```cpp
// C++ Field Registration Example
refl::ObjectDef<MyObj>()
    .def_readwrite("my_field", &MyObj::my_field, refl::Metadata({{"doc", "My field documentation"}}));
```

**Sources:** [include/tvm/ffi/reflection/registry.h:59-70](), [include/tvm/ffi/reflection/registry.h:79-140]()

## Reflection-Based Operations

The reflection system enables several high-level operations that work generically across all registered objects.

### Object Creation

`CreateEmptyObject` uses either a native C++ creator or a Python-defined `__ffi_new__` type attribute to allocate a zero-initialized object of a given type.

**Sources:** [include/tvm/ffi/reflection/creator.h:43-67]()

### Serialization

The `ObjectGraphSerializer` uses reflection to traverse object graphs and serialize them to JSON. It handles primitives, containers (`Array`, `Map`, `List`, `Dict`), and arbitrary reflected objects by querying their type keys and fields.

**Sources:** [src/ffi/extra/serialization.cc:44-55](), [src/ffi/extra/serialization.cc:158-167]()

### Dataclass Operations

The `ObjectGraphDFS` base class in C++ provides a framework for iterative deep traversal of object graphs, supporting operations like:
- **Deep Copy**: Creating a structural copy of an object graph.
- **Repr Printing**: Generating a string representation.
- **Recursive Hash/Compare**: Structural equality and hashing based on field values.

**Sources:** [src/ffi/extra/dataclass.cc:115-135](), [src/ffi/extra/dataclass.cc:180-213]()

## Metadata Registry

Arbitrary metadata can be attached to global functions, fields, and methods. This is often used to store documentation or the `type_schema`.

| Code Entity | Metadata Access |
| :--- | :--- |
| **Global Function** | `get_global_func_metadata(name)` |
| **Field** | `TypeField.metadata` |
| **Method** | `TypeMethod.metadata` |

**Sources:** [tests/python/test_metadata.py:82-85](), [tests/python/test_metadata.py:116-119](), [tests/python/test_metadata.py:146-149]()

---

# Page: Stream Management & Environment Context

# Stream Management & Environment Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/ffi/extra/c_env_api.h](include/tvm/ffi/extra/c_env_api.h)
- [python/tvm_ffi/_convert.py](python/tvm_ffi/_convert.py)
- [python/tvm_ffi/_dtype.py](python/tvm_ffi/_dtype.py)
- [python/tvm_ffi/cython/base.pxi](python/tvm_ffi/cython/base.pxi)
- [python/tvm_ffi/cython/function.pxi](python/tvm_ffi/cython/function.pxi)
- [python/tvm_ffi/cython/tensor.pxi](python/tvm_ffi/cython/tensor.pxi)
- [python/tvm_ffi/cython/tvm_ffi_python_helpers.h](python/tvm_ffi/cython/tvm_ffi_python_helpers.h)
- [python/tvm_ffi/error.py](python/tvm_ffi/error.py)
- [python/tvm_ffi/libinfo.py](python/tvm_ffi/libinfo.py)
- [python/tvm_ffi/serialization.py](python/tvm_ffi/serialization.py)
- [python/tvm_ffi/stream.py](python/tvm_ffi/stream.py)
- [rust/tvm-ffi-macros/src/utils.rs](rust/tvm-ffi-macros/src/utils.rs)
- [rust/tvm-ffi-sys/src/c_env_api.rs](rust/tvm-ffi-sys/src/c_env_api.rs)
- [src/ffi/extra/env_context.cc](src/ffi/extra/env_context.cc)
- [src/ffi/init_once.cc](src/ffi/init_once.cc)
- [tests/cpp/extra/test_c_env_api.cc](tests/cpp/extra/test_c_env_api.cc)
- [tests/python/test_dtype.py](tests/python/test_dtype.py)
- [tests/python/test_function.py](tests/python/test_function.py)
- [tests/python/test_stream.py](tests/python/test_stream.py)

</details>



## Purpose and Scope

This page documents TVM-FFI's stream management and environment context system, which provides thread-local state management for device streams (e.g., CUDA streams) and custom tensor allocators. This system enables:

- **Automatic stream synchronization**: Device streams are automatically set/restored during FFI function calls when tensor arguments are detected.
- **Custom tensor allocation**: A pluggable allocator interface allows redirecting tensor allocation to external frameworks (e.g., `torch.empty`).
- **PyTorch CUDA graph integration**: Seamless integration with PyTorch's stream and CUDA graph contexts.

For information about tensor creation and DLPack conversion, see [Tensors & Device Management](#4.4). For PyTorch-specific DLPack optimizations, see [PyTorch Integration](#6.2).

---

## Architecture Overview

The environment context system operates at three levels: C++ core, C API, and Python/language bindings. Thread-local storage maintains per-device stream handles and a tensor allocator function pointer.

### Code Entity Space Bridge

The following diagram maps high-level system components to their specific code identifiers across the stack.

**System Component Mapping**
```mermaid
graph TB
    subgraph "Python Layer (python/tvm_ffi/stream.py)"
        PyStreamCtx["StreamContext class"]
        PyTorchCtx["TorchStreamContext class"]
        PyUseStream["use_raw_stream()"]
        PyUseTorch["use_torch_stream()"]
    end
    
    subgraph "C API Layer (include/tvm/ffi/extra/c_env_api.h)"
        SetStream["TVMFFIEnvSetStream"]
        GetStream["TVMFFIEnvGetStream"]
        SetAlloc["TVMFFIEnvSetDLPackManagedTensorAllocator"]
        GetAlloc["TVMFFIEnvGetDLPackManagedTensorAllocator"]
        TensorAlloc["TVMFFIEnvTensorAlloc"]
    end
    
    subgraph "C++ Implementation (src/ffi/extra/env_context.cc)"
        EnvCtx["EnvContext class"]
        StreamTable["stream_table_ (std::vector)"]
        DLPackAlloc["dlpack_allocator_"]
        GlobalAlloc["GlobalTensorAllocator()"]
        ThreadLocal["EnvContext::ThreadLocal()"]
    end
    
    PyUseStream --> PyStreamCtx
    PyUseTorch --> PyTorchCtx
    PyStreamCtx --> SetStream
    PyTorchCtx --> SetStream
    
    SetStream --> EnvCtx
    GetStream --> EnvCtx
    SetAlloc --> EnvCtx
    GetAlloc --> EnvCtx
    TensorAlloc --> EnvCtx
    
    EnvCtx --> StreamTable
    EnvCtx --> DLPackAlloc
    EnvCtx --> GlobalAlloc
    EnvCtx --> ThreadLocal
```
Sources: [python/tvm_ffi/stream.py:29-183](), [include/tvm/ffi/extra/c_env_api.h:34-100](), [src/ffi/extra/env_context.cc:34-91]()

---

## EnvContext: Thread-Local State Management

The `EnvContext` class in `src/ffi/extra/env_context.cc` maintains thread-local state for stream handles and tensor allocators. Each thread has its own instance, accessed via `EnvContext::ThreadLocal()`.

### Data Structures

| Member | Type | Purpose |
|--------|------|---------|
| `stream_table_` | `std::vector<std::vector<TVMFFIStreamHandle>>` | 2D table indexed by `[device_type][device_id]` storing stream handles [src/ffi/extra/env_context.cc:89](). |
| `dlpack_allocator_` | `DLPackManagedTensorAllocator` | Thread-local tensor allocator function pointer [src/ffi/extra/env_context.cc:90](). |
| `GlobalTensorAllocator()` | `static DLPackManagedTensorAllocator&` | Global allocator fallback, shared across threads [src/ffi/extra/env_context.cc:85-88](). |

### Stream Table Indexing

Streams are stored in a dynamically resized 2D vector. When setting a stream for device `(device_type, device_id)` via `EnvContext::SetStream`:
1. Resize outer vector if `device_type >= stream_table_.size()` [src/ffi/extra/env_context.cc:38-40]().
2. Resize inner vector if `device_id >= stream_table_[device_type].size()` [src/ffi/extra/env_context.cc:41-43]().
3. Store stream handle at `stream_table_[device_type][device_id]` [src/ffi/extra/env_context.cc:47]().

Sources: [src/ffi/extra/env_context.cc:34-91]()

---

## C API Functions

### Stream Management Functions

#### `TVMFFIEnvSetStream`
Sets the current stream for a device and optionally returns the original stream. It uses the `TVM_FFI_SAFE_CALL_BEGIN/END` macros for error propagation [src/ffi/extra/env_context.cc:96-102]().

#### `TVMFFIEnvGetStream`
Retrieves the current stream for a device. Returns `nullptr` if no stream is set [src/ffi/extra/env_context.cc:104-108]().

Sources: [include/tvm/ffi/extra/c_env_api.h:44-63](), [src/ffi/extra/env_context.cc:96-108]()

### Tensor Allocator Management

The allocator system allows redirecting tensor allocation to external frameworks. This is critical for PyTorch integration, where tensors should be allocated via `torch.empty`.

#### `TVMFFIEnvSetDLPackManagedTensorAllocator`
Sets the tensor allocator function for the current thread and optionally the global context [src/ffi/extra/env_context.cc:110-117]().

#### `TVMFFIEnvTensorAlloc`
Allocates a tensor using the environment allocator. It queries the current allocator from `EnvContext` and invokes it to create a `DLManagedTensorVersioned*`, which is then wrapped in a TVM-FFI `Tensor` object [src/ffi/extra/env_context.cc:129-158]().

**Allocation Wrapper Logic**
```mermaid
graph LR
    subgraph "Allocation Logic (src/ffi/extra/env_context.cc)"
        A["TVMFFIEnvTensorAlloc"] --> B["GetDLPackManagedTensorAllocator"]
        B --> C["Invoke allocator callback"]
        C --> D{Check Strides}
        D -->|"Strides present"| E["TensorObjFromDLPack (Standard)"]
        D -->|"No Strides"| F["TensorObjFromDLPack (Inplace Array)"]
        E --> G["MoveObjectPtrToTVMFFIObjectPtr"]
        F --> G
    end
```
Sources: [src/ffi/extra/env_context.cc:129-158](), [include/tvm/ffi/extra/c_env_api.h:66-100]()

---

## Python Stream Context API

### `StreamContext` Class
A context manager that automatically saves and restores the previous stream handle for a specific device using `core._env_set_current_stream` [python/tvm_ffi/stream.py:29-69]().

### PyTorch Integration: `TorchStreamContext`
A specialized context manager that extracts the current CUDA stream from PyTorch and applies it to the TVM-FFI environment context. It also supports PyTorch CUDA graphs [python/tvm_ffi/stream.py:74-131]().

**PyTorch Synchronization Flow**
```mermaid
sequenceDiagram
    participant Py as "Python Script"
    participant TSC as "TorchStreamContext"
    participant Torch as "torch.cuda"
    participant FFI as "FFI EnvContext"
    
    Py->>TSC: "with use_torch_stream():"
    TSC->>Torch: "current_stream()"
    Torch-->>TSC: "torch.cuda.Stream object"
    TSC->>FFI: "TVMFFIEnvSetStream(stream.cuda_stream)"
    Note over FFI: "Thread-local stream updated"
    Py->>Py: "Run FFI functions"
    Py->>TSC: "Exit context"
    TSC->>FFI: "Restore original stream"
```
Sources: [python/tvm_ffi/stream.py:74-131](), [python/tvm_ffi/stream.py:139-183]()

---

## Automatic Stream Management During Function Calls

The FFI system automatically detects tensor arguments and propagates stream information. This logic is implemented in the Cython bridge.

### Argument Scanning
In `python/tvm_ffi/cython/function.pxi`, the `TVMFFIPyArgSetterContainerObject_` function scans container objects (like lists or dicts) to find the first non-CPU tensor device. If found, it extracts the stream from the `DLPackExchangeAPI` associated with that container [python/tvm_ffi/cython/function.pxi:155-188]().

### Call Context
The `TVMFFIPyCallContext` class (defined in C++) tracks the stream, device, and temporary arguments for the duration of a single FFI call [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:94-176]().

Sources: [python/tvm_ffi/cython/function.pxi:155-188](), [python/tvm_ffi/cython/tvm_ffi_python_helpers.h:94-176]()

---

## Usage Patterns

### Pattern 1: Explicit Stream Context
```python
import tvm_ffi
from ctypes import c_void_p

device = tvm_ffi.device("cuda:0")
stream_handle = c_void_p(0x7f8a4c000000)

with tvm_ffi.use_raw_stream(device, stream_handle):
    # FFI calls in this scope use the provided stream handle
    result = some_ffi_function(tensor)
```
Sources: [python/tvm_ffi/stream.py:139-152]()

### Pattern 2: PyTorch Stream Synchronization
```python
import torch
import tvm_ffi

s = torch.cuda.Stream()
with tvm_ffi.use_torch_stream(torch.cuda.stream(s)):
    # Automatically extracts s.cuda_stream and sets it in TVM-FFI
    result = ffi_function(torch_tensor)
```
Sources: [python/tvm_ffi/stream.py:155-183]()

---

## Implementation Details

### Dynamic Table Resizing
The `EnvContext::SetStream` implementation ensures that the internal `stream_table_` is always large enough to hold the requested `device_type` and `device_id` without requiring manual pre-allocation [src/ffi/extra/env_context.cc:38-43]().

### Error Handling in Allocators
When `TVMFFIEnvTensorAlloc` is called, it verifies that an allocator is actually set. If `dlpack_alloc` is `nullptr`, it raises a `RuntimeError` via `TVMFFIErrorSetRaisedFromCStr` [src/ffi/extra/env_context.cc:133-139]().

Sources: [src/ffi/extra/env_context.cc:36-56](), [src/ffi/extra/env_context.cc:129-158]()

---

# Page: Rust Bindings

# Rust Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/reference/rust/index.rst](docs/reference/rust/index.rst)
- [rust/tvm-ffi-sys/build.rs](rust/tvm-ffi-sys/build.rs)
- [rust/tvm-ffi/src/any.rs](rust/tvm-ffi/src/any.rs)
- [rust/tvm-ffi/src/collections/array.rs](rust/tvm-ffi/src/collections/array.rs)
- [rust/tvm-ffi/src/collections/mod.rs](rust/tvm-ffi/src/collections/mod.rs)
- [rust/tvm-ffi/src/collections/tensor.rs](rust/tvm-ffi/src/collections/tensor.rs)
- [rust/tvm-ffi/src/device.rs](rust/tvm-ffi/src/device.rs)
- [rust/tvm-ffi/src/function.rs](rust/tvm-ffi/src/function.rs)
- [rust/tvm-ffi/src/lib.rs](rust/tvm-ffi/src/lib.rs)
- [rust/tvm-ffi/tests/test_array.rs](rust/tvm-ffi/tests/test_array.rs)
- [rust/tvm-ffi/tests/test_device.rs](rust/tvm-ffi/tests/test_device.rs)
- [rust/tvm-ffi/tests/test_function.rs](rust/tvm-ffi/tests/test_function.rs)

</details>



The TVM-FFI Rust bindings provide an experimental, high-performance interface to the TVM-FFI ecosystem. This implementation consists of three primary layers: `tvm-ffi-sys` (raw FFI declarations), `tvm-ffi` (safe, ergonomic wrappers), and `tvm-ffi-macros` (procedural macros for object and function registration). These crates allow Rust developers to interact with the TVM object system, call global functions, and manage tensors with memory safety and RAII semantics.

### Rust Binding Architecture

The Rust bindings bridge the gap between the C-ABI and Rust's ownership model. The architecture is centered around the `Any` and `ObjectArc` types, which mirror the C++ `TVMFFIAny` and `ObjectPtr`.

**Data Flow: Calling a Global Function from Rust**

1.  **Lookup**: `Function::get_global` calls the C API `TVMFFIFunctionGetGlobal` [rust/tvm-ffi/src/function.rs:184-190]().
2.  **Argument Packing**: Arguments are converted into `AnyView` (non-owning) or `Any` (owning) types using the `AnyCompatible` trait [rust/tvm-ffi/src/any.rs:92-104]().
3.  **Execution**: The `Function::call_packed` method invokes the `safe_call` function pointer stored in the `TVMFFIFunctionCell` [rust/tvm-ffi/src/function.rs:108-124]().
4.  **Result Handling**: The C API populates a `TVMFFIAny` result, which Rust wraps in a managed `Any` type [rust/tvm-ffi/src/function.rs:118-122]().

**Entity Relationship: Rust Wrapper to C API**

```mermaid
graph TD
    subgraph "Rust User Space"
        R_Fn["Function"]
        R_Tensor["Tensor"]
        R_Any["Any / AnyView"]
    end

    subgraph "tvm-ffi (Safe Wrapper)"
        R_FnObj["FunctionObj"]
        R_TensObj["TensorObj"]
        R_Arc["ObjectArc&lt;T&gt;"]
    end

    subgraph "tvm-ffi-sys (Raw Bindings)"
        C_Cell["TVMFFIFunctionCell"]
        C_Any["TVMFFIAny"]
        C_Obj["TVMFFIObject"]
    end

    R_Fn --> R_Arc
    R_Arc --> R_FnObj
    R_FnObj --> C_Cell
    R_Tensor --> R_Arc
    R_Arc --> R_TensObj
    R_TensObj --> C_Obj
    R_Any --> C_Any
```
Sources: [rust/tvm-ffi/src/function.rs:30-43](), [rust/tvm-ffi/src/any.rs:25-38](), [rust/tvm-ffi/src/collections/tensor.rs:77-91]()

---

### Core Components

#### 1. The Object System (`Object`, `ObjectArc`, `ObjectRef`)
Rust implements the TVM-FFI object system using a combination of reference-counted pointers and trait-based dispatch.
- **`Object`**: The base header mirroring `TVMFFIObject` [rust/tvm-ffi/src/object.rs:23]().
- **`ObjectArc<T>`**: A smart pointer that manages the reference count via `TVMFFIObjectRetain` and `TVMFFIObjectRelease` [rust/tvm-ffi/src/any.rs:209-226]().
- **`ObjectRef`**: A trait for types that wrap an `ObjectArc`, providing a high-level handle to a specific object type [rust/tvm-ffi/src/derive.rs:20]().

#### 2. Functions and Callbacks
The `Function` type allows calling both C++ registered functions and Rust closures.
- **`from_typed`**: Wraps a Rust closure into a `Function` object that can be called from Python or C++ [rust/tvm-ffi/src/function.rs:223-231]().
- **`into_typed_fn!`**: A macro that provides type-safe wrappers around `Function::call_packed`, allowing users to treat FFI functions like native Rust functions [rust/tvm-ffi/tests/test_function.rs:95-112]().

#### 3. Tensors and Device Management
The `Tensor` type provides an interface to `DLTensor` with CPU slice support.
- **Memory Access**: `data_as_slice` and `data_as_slice_mut` provide safe access to CPU tensor data, performing checks for data type and contiguity [rust/tvm-ffi/src/collections/tensor.rs:125-190]().
- **Stream Management**: `with_stream` allows scoped execution on a specific device stream by manipulating the thread-local environment via `TVMFFIEnvSetStream` [rust/tvm-ffi/src/device.rs:34-58]().

**Function Invocation Logic**

```mermaid
sequenceDiagram
    participant User as Rust Code
    participant Wrapper as Function::call_tuple
    participant Internal as CallbackFunctionObjImpl
    participant C_API as TVMFFI C API

    User->>Wrapper: call_tuple((arg1, arg2))
    Wrapper->>Wrapper: Pack into [AnyView; N]
    Wrapper->>C_API: safe_call(handle, args, num_args, result)
    Note over C_API: Execute Logic (C++ or Rust Callback)
    C_API-->>Wrapper: return code
    Wrapper-->>User: Result&lt;Any&gt;
```
Sources: [rust/tvm-ffi/src/function.rs:126-155](), [rust/tvm-ffi/src/function.rs:74-94]()

---

### Building and Using Rust Bindings

#### Build System Integration
The `tvm-ffi-sys` crate uses a `build.rs` script that relies on a utility named `tvm-ffi-config` to locate the compiled C++ libraries.

1.  **Discovery**: `build.rs` executes `tvm-ffi-config --libdir` to find the library path [rust/tvm-ffi-sys/build.rs:55-70]().
2.  **Linking**: It instructs Cargo to link against `dylib=tvm_ffi` and `dylib=tvm_ffi_testing` [rust/tvm-ffi-sys/build.rs:83-86]().
3.  **Runtime Path**: On Linux/macOS, it attempts to update `LD_LIBRARY_PATH` or `DYLD_LIBRARY_PATH` for the test environment [rust/tvm-ffi-sys/build.rs:26-47]().

#### Usage Example: Typed Functions
The following demonstrates how to export a Rust function to the FFI and call it back through a typed interface.

```rust
// Define a Rust function
fn rust_add(x: i32, y: i32) -> Result<i32> {
    Ok(x + y)
}

// Export it using macros
tvm_ffi_dll_export_typed_func!(rust_add, rust_add);

// Call it via the Function interface
let f = Function::from_typed(rust_add);
let typed_f = into_typed_fn!(f, Fn(i32, i32) -> Result<i32>);
let res = typed_f(10, 20).unwrap(); // returns 30
```
Sources: [rust/tvm-ffi/tests/test_function.rs:57-77](), [rust/tvm-ffi/tests/test_function.rs:134-137]()

---

### Container Types

The Rust bindings support complex containers like `Array<T>`, where `T` must implement `AnyCompatible`.

| Type | Description | File Reference |
| :--- | :--- | :--- |
| `Array<T>` | A reference-counted array of TVM objects or primitives. | [rust/tvm-ffi/src/collections/array.rs:53]() |
| `Shape` | An ABI-stable representation of tensor dimensions. | [rust/tvm-ffi/src/collections/shape.rs]() |
| `Tensor` | Managed wrapper for `DLTensor` with allocation support. | [rust/tvm-ffi/src/collections/tensor.rs:89]() |

**Array Implementation Detail**: `ArrayObj` uses a "small object" optimization where elements are stored in a contiguous buffer following the object header, accessed via `extra_items_mut` [rust/tvm-ffi/src/collections/array.rs:34-49]().

Sources: [rust/tvm-ffi/src/collections/array.rs:34-56](), [rust/tvm-ffi/src/collections/tensor.rs:77-91](), [rust/tvm-ffi/src/device.rs:21-28]()

---

# Page: OrcJIT Addon

# OrcJIT Addon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-orcjit-wheel/action.yml](.github/actions/build-orcjit-wheel/action.yml)
- [.github/workflows/publish_orcjit_wheel.yml](.github/workflows/publish_orcjit_wheel.yml)
- [.github/workflows/publish_wheel.yml](.github/workflows/publish_wheel.yml)
- [.github/workflows/torch_c_dlpack.yml](.github/workflows/torch_c_dlpack.yml)
- [addons/torch_c_dlpack_ext/build_aot_wheels.sh](addons/torch_c_dlpack_ext/build_aot_wheels.sh)
- [addons/tvm_ffi_orcjit/CMakeLists.txt](addons/tvm_ffi_orcjit/CMakeLists.txt)
- [addons/tvm_ffi_orcjit/ORCJIT_PRIMER.md](addons/tvm_ffi_orcjit/ORCJIT_PRIMER.md)
- [addons/tvm_ffi_orcjit/README.md](addons/tvm_ffi_orcjit/README.md)
- [addons/tvm_ffi_orcjit/examples/quick-start/CMakeLists.txt](addons/tvm_ffi_orcjit/examples/quick-start/CMakeLists.txt)
- [addons/tvm_ffi_orcjit/examples/quick-start/README.md](addons/tvm_ffi_orcjit/examples/quick-start/README.md)
- [addons/tvm_ffi_orcjit/examples/quick-start/add.cc](addons/tvm_ffi_orcjit/examples/quick-start/add.cc)
- [addons/tvm_ffi_orcjit/examples/quick-start/add_c.c](addons/tvm_ffi_orcjit/examples/quick-start/add_c.c)

</details>



The `tvm_ffi_orcjit` addon is a specialized extension for TVM-FFI that enables the dynamic loading and execution of compiled object files (`.o`, `.obj`) at runtime using **LLVM ORC JIT v2** [addons/tvm_ffi_orcjit/README.md:18-22](). It provides a flexible JIT execution environment where functions exported via TVM-FFI's stable C ABI can be loaded into isolated symbol namespaces and called directly from Python [addons/tvm_ffi_orcjit/README.md:24-34]().

## Architecture & Data Flow

The addon wraps LLVM's `LLJIT` infrastructure and extends it with custom plugins to handle platform-specific linking requirements like static constructors and Windows DLL imports [addons/tvm_ffi_orcjit/README.md:188-203]().

### Core Components

| Component | Role |
| --- | --- |
| `ExecutionSession` | The root container for the JIT environment, owning the LLVM `ExecutionSession` and `LLJIT` instance [addons/tvm_ffi_orcjit/src/ffi/orcjit_session.h:25-35](). |
| `DynamicLibrary` | Represents a `JITDylib` (symbol namespace). Supports incremental loading of object files and symbol lookup [addons/tvm_ffi_orcjit/src/ffi/orcjit_dylib.h:25-35](). |
| `InitFiniPlugin` | A custom `ObjectLinkingLayer::Plugin` that handles `.init_array`, `__mod_init_func`, and `.CRT$XCU` sections to run constructors at load time [addons/tvm_ffi_orcjit/README.md:192-196](). |

### JIT Execution Flow

The following diagram illustrates the flow from a compiled object file to a callable Python function:

**JIT Loading and Execution Flow**
```mermaid
graph TD
    subgraph "Build Space"
        Source["Source Code (.cc/.c)"] -- "Compiler (Clang/GCC/MSVC)" --> Obj["Object File (.o/.obj)"]
    end

    subgraph "OrcJIT Addon (Code Entity Space)"
        Session["ExecutionSession"] -- "create_library()" --> Lib["DynamicLibrary (JITDylib)"]
        Lib -- "add(path)" --> Linker["JITLink / ObjectLinkingLayer"]
        Linker -- "Relocation & Patching" --> Memory["Executable Memory"]
        
        Lib -- "get_function(name)" --> Symbol["Symbol Lookup"]
        Symbol -- "Wraps Pointer" --> PackedFunc["TVM-FFI Packed Function"]
    end

    subgraph "Python Space"
        PyCall["func(args...)"] --> PackedFunc
    end

    Obj -.-> Lib
```
Sources: [addons/tvm_ffi_orcjit/README.md:106-124](), [addons/tvm_ffi_orcjit/ORCJIT_PRIMER.md:165-185](), [addons/tvm_ffi_orcjit/src/ffi/orcjit_session.cc:1-50]()

## Implementation Details

### Symbol Isolation and Linking
The addon allows for multiple `DynamicLibrary` instances within a single `ExecutionSession`. Each library acts as an independent `JITDylib` namespace [addons/tvm_ffi_orcjit/README.md:127-142](). Libraries can resolve symbols from one another using `set_link_order`, allowing for complex cross-object dependencies [addons/tvm_ffi_orcjit/README.md:144-157]().

### Cross-Platform Support
The implementation addresses several platform-specific challenges in JIT linking:

*   **Linux/macOS**: Full support for C and C++ via the Itanium ABI [addons/tvm_ffi_orcjit/README.md:41-45]().
*   **Windows**: 
    *   **C-Only Strategy**: C++ is restricted on Windows because `try/catch` blocks (used in `TVM_FFI_DLL_EXPORT_TYPED_FUNC`) require Itanium exception symbols not present in MSVC-built host processes [addons/tvm_ffi_orcjit/README.md:47-51]().
    *   **SEH Stripping**: An `ObjectTransformLayer` strips `.pdata` and `.xdata` relocations from COFF objects to avoid JITLink limitations with COMDAT symbols [addons/tvm_ffi_orcjit/README.md:199-202]().
    *   **DLL Import Stubs**: A custom `DefinitionGenerator` resolves host symbols and creates `__imp_*` pointer stubs in JIT memory [addons/tvm_ffi_orcjit/README.md:197-198]().

### Class Relationship Diagram

**Core C++ Classes in tvm_ffi_orcjit**
```mermaid
classDiagram
    class ExecutionSession {
        -unique_ptr~LLJIT~ lljit
        +create_library(name) DynamicLibrary
    }
    class DynamicLibrary {
        -JITDylib& dylib
        +add(object_path) void
        +get_function(name) PackedFunc
        +set_link_order(other_lib) void
    }
    class InitFiniPlugin {
        +onEmitted()
        +onDeallocated()
    }
    ExecutionSession "1" *-- "many" DynamicLibrary
    ExecutionSession "1" *-- "1" InitFiniPlugin : registers to ObjectLinkingLayer
```
Sources: [addons/tvm_ffi_orcjit/src/ffi/orcjit_session.h:25-45](), [addons/tvm_ffi_orcjit/src/ffi/orcjit_dylib.h:25-45](), [addons/tvm_ffi_orcjit/README.md:188-203]()

## Writing JIT-Compatible Functions

Functions intended for use with OrcJIT must follow the TVM-FFI calling convention.

### C++ Variant (Linux/macOS)
Uses the `TVM_FFI_DLL_EXPORT_TYPED_FUNC` macro which provides automatic type marshaling and supports C++ types like `std::string` [addons/tvm_ffi_orcjit/examples/quick-start/add.cc:27-46]().

### Pure C Variant (All Platforms)
Uses the `TVMFFISafeCallType` ABI directly. This is the recommended approach for Windows compatibility as it has zero C++ runtime dependencies [addons/tvm_ffi_orcjit/examples/quick-start/add_c.c:27-45]().

**C-ABI Example Implementation:**
[addons/tvm_ffi_orcjit/examples/quick-start/add_c.c:30-36]()
```c
TVM_FFI_DLL_EXPORT int __tvm_ffi_add(void* self, const TVMFFIAny* args, int32_t num_args,
                                     TVMFFIAny* result) {
  result->type_index = kTVMFFIInt;
  result->v_int64 = args[0].v_int64 + args[1].v_int64;
  return 0;
}
```

## Build and Installation

The addon requires LLVM 22+ development libraries and is built using CMake [addons/tvm_ffi_orcjit/README.md:61-67]().

### Key Build Options
*   `LLVM_PREFIX`: Environment variable to specify the LLVM installation path [addons/tvm_ffi_orcjit/CMakeLists.txt:16-21]().
*   `zlib` and `zstd`: Static versions must be available in the LLVM prefix [addons/tvm_ffi_orcjit/CMakeLists.txt:77-110]().
*   `liborc_rt`: The ORC runtime library is bundled during the build if found, enabling advanced features like initializers [addons/tvm_ffi_orcjit/CMakeLists.txt:144-170]().

Sources: [addons/tvm_ffi_orcjit/README.md](), [addons/tvm_ffi_orcjit/CMakeLists.txt](), [addons/tvm_ffi_orcjit/ORCJIT_PRIMER.md](), [addons/tvm_ffi_orcjit/examples/quick-start/run.py]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/detect-env-vars/action.yml](.github/actions/detect-env-vars/action.yml)
- [.github/actions/detect-skip-ci/action.yaml](.github/actions/detect-skip-ci/action.yaml)
- [.github/workflows/ci_mainline_only.yml](.github/workflows/ci_mainline_only.yml)
- [.github/workflows/ci_test.yml](.github/workflows/ci_test.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Utils/Library.cmake](cmake/Utils/Library.cmake)
- [docs/conf.py](docs/conf.py)
- [docs/dev/ci_cd.rst](docs/dev/ci_cd.rst)
- [docs/guides/dataclass_reflection.rst](docs/guides/dataclass_reflection.rst)
- [docs/guides/export_func_cls.rst](docs/guides/export_func_cls.rst)
- [docs/index.rst](docs/index.rst)
- [include/tvm/ffi/tvm_ffi.h](include/tvm/ffi/tvm_ffi.h)
- [src/ffi/testing/testing.cc](src/ffi/testing/testing.cc)
- [tests/lint/check_version.py](tests/lint/check_version.py)

</details>



This guide is for developers who want to contribute to TVM-FFI itself. It covers setting up a development environment, understanding the build system, running tests, and the contribution workflow.

**Scope**: This page provides an overview of the development infrastructure. For detailed information on specific topics:
- Build system architecture: see [Build System Architecture](#7.1)
- Testing infrastructure and CI: see [Testing & CI](#7.2)
- Documentation generation: see [Documentation System](#7.3)

For information on using TVM-FFI in your projects, see [Getting Started](#2).

## Development Environment Setup

### Prerequisites

**Required Tools:**
- CMake >= 3.18 [CMakeLists.txt:18]()
- C++17 compatible compiler (GCC, Clang, or MSVC) [CMakeLists.txt:20]()
- Python >= 3.8 [.github/workflows/ci_test.yml:134]()
- Git with submodules support

**Optional Tools:**
- Ninja (recommended for faster builds)
- Docker (for reproducible builds)
- Doxygen (for C++ documentation) [docs/conf.py:119]()

### Initial Setup

```bash
# Clone with submodules
git clone --recursive https://github.com/apache/tvm-ffi
cd tvm-ffi

# Install development dependencies using uv (recommended)
uv sync --group dev --no-install-project
```

The environment uses `uv` for dependency management and environment synchronization [.github/workflows/ci_test.yml:74-77]().

**Sources:** [CMakeLists.txt:18-20](), [.github/workflows/ci_test.yml:74-77](), [.github/workflows/ci_test.yml:134]()

## Code Organization

The repository follows a clear separation between C++ core implementation, Cython bindings, and Python API:

### System Component Map
Title: Bridging File Structure to System Components
```mermaid
graph TB
    subgraph "Native Core [src/ffi/]"
        CoreSrc["object.cc, function.cc<br/>tensor.cc, dtype.cc"]
        ExtraSrc["extra/module.cc, serialization.cc<br/>extra/env_context.cc"]
        TestingSrc["testing/testing.cc<br/>Test utilities"]
    end
    
    subgraph "Public Headers [include/tvm/ffi/]"
        CHeaders["c_api.h, object.h, tensor.h<br/>function.h, tvm_ffi.h"]
    end
    
    subgraph "Python Layer [python/tvm_ffi/]"
        PyAPI["device.py, dtype.py<br/>registry.py"]
        DataClasses["dataclasses/_utils.py<br/>field.py"]
        CythonDir["cython/*.pxi files<br/>Bridge layer"]
    end
    
    subgraph "Build & CI"
        CMake["CMakeLists.txt<br/>Main build configuration"]
        Workflows[".github/workflows/ci_test.yml<br/>CI pipelines"]
    end

    CMake -- "Compiles" --> CoreSrc
    CMake -- "Includes" --> CHeaders
    CoreSrc -- "Implements" --> CHeaders
    CythonDir -- "Wraps" --> CHeaders
    PyAPI -- "Exposes" --> CythonDir
    DataClasses -- "Inspects" --> PyAPI
    Workflows -- "Triggers" --> CMake
```

**Key Directories:**

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `include/tvm/ffi/` | Public C++ headers | `c_api.h`, `object.h`, `tvm_ffi.h` [include/tvm/ffi/tvm_ffi.h:30-60]() |
| `src/ffi/` | C++ implementation | `object.cc`, `function.cc`, `tensor.cc` [CMakeLists.txt:63-73]() |
| `src/ffi/extra/` | Optional C++ features | `module.cc`, `serialization.cc`, `env_context.cc` [CMakeLists.txt:75-89]() |
| `src/ffi/testing/` | Test utilities | `testing.cc` [src/ffi/testing/testing.cc:19]() |
| `python/tvm_ffi/` | Python API | `device.py`, `dtype.py` |
| `python/tvm_ffi/dataclasses/` | Type reflection | `_utils.py`, `field.py` |
| `tests/cpp/` | C++ tests | GoogleTest suites [.github/workflows/ci_test.yml:161]() |
| `tests/python/` | Python tests | pytest suites [.github/workflows/ci_test.yml:141]() |
| `cmake/Utils/` | CMake utilities | `Library.cmake` [cmake/Utils/Library.cmake:26]() |

**Sources:** [CMakeLists.txt:63-89](), [include/tvm/ffi/tvm_ffi.h:30-60](), [src/ffi/testing/testing.cc:1-19](), [cmake/Utils/Library.cmake:26-144]()

## Build System Overview

TVM-FFI uses a two-stage build system that combines CMake for native compilation and scikit-build-core for Python packaging.

### Build Targets

The CMake build produces three main artifacts:

### Native Target Flow
Title: Build Target Dependencies and Options
```mermaid
graph LR
    subgraph "Build Targets"
        Objs["tvm_ffi_objs<br/>OBJECT library"]
        Shared["tvm_ffi_shared<br/>libtvm_ffi.so/.dll"]
        Static["tvm_ffi_static<br/>libtvm_ffi.a"]
        Testing["tvm_ffi_testing<br/>libtvm_ffi_testing.so"]
    end
    
    subgraph "Options [CMakeLists.txt]"
        BT["TVM_FFI_USE_LIBBACKTRACE"]
        EX["TVM_FFI_USE_EXTRA_CXX_API"]
        SG["TVM_FFI_BACKTRACE_ON_SEGFAULT"]
    end
    
    BT -.-> Objs
    EX -.-> Objs
    SG -.-> Objs
    
    Objs --> Shared
    Objs --> Static
    Shared --> Testing
```

**Build Target Details:**

| Target | Type | Description | Location |
|--------|------|-------------|----------|
| `tvm_ffi_objs` | OBJECT | Core implementation objects [CMakeLists.txt:94]() | Build intermediate |
| `tvm_ffi_shared` | SHARED | Main shared library exposing C API [CMakeLists.txt:99]() | `lib/libtvm_ffi.so` |
| `tvm_ffi_static` | STATIC | Static library for embedding [CMakeLists.txt:90]() | `lib/libtvm_ffi.a` |
| `tvm_ffi_testing` | SHARED | Testing utilities loaded on demand [CMakeLists.txt:167]() | `lib/libtvm_ffi_testing.so` |

**CMake Configuration Options:**

- `TVM_FFI_USE_LIBBACKTRACE`: Enable libbacktrace for detailed stack traces (default: ON) [CMakeLists.txt:22]()
- `TVM_FFI_USE_EXTRA_CXX_API`: Include extra C++ features like serialization and modules (default: ON) [CMakeLists.txt:23]()
- `TVM_FFI_BACKTRACE_ON_SEGFAULT`: Install signal handler to print backtrace on segfault (default: ON) [CMakeLists.txt:26]()

For more details on the build system, see [Build System Architecture](#7.1).

**Sources:** [CMakeLists.txt:22-26](), [CMakeLists.txt:90-110](), [CMakeLists.txt:167-172](), [cmake/Utils/Library.cmake:89-115]()

## Testing Infrastructure

TVM-FFI has three test suites that run on every commit:

### Running Tests Locally

**C++ Tests:**

```bash
# Configure with tests enabled
cmake . -B build_test -DTVM_FFI_BUILD_TESTS=ON -DCMAKE_BUILD_TYPE=Debug
# Build and run
cmake --build build_test --config Debug --target tvm_ffi_tests
ctest -V -C Debug --test-dir build_test --output-on-failure
```
Sources: [.github/workflows/ci_test.yml:160-162]()

**Python Tests:**

```bash
# Install in editable mode
uv pip install -e .
# Run pytest
uv run pytest -vvs tests/python
```
Sources: [.github/workflows/ci_test.yml:138-141]()

**Rust Tests:**

```bash
cd rust && cargo test
```
Sources: [docs/dev/ci_cd.rst:151]()

### CI/CD Pipeline

The CI system runs on GitHub Actions with a multi-platform test matrix including Ubuntu, Windows, and macOS [.github/workflows/ci_test.yml:132-136]().

**CI Jobs:**
1. **lint**: Runs `ruff`, `clang-format`, and `cython-lint` via `pre-commit` [.github/workflows/ci_test.yml:66-79]().
2. **clang-tidy**: Performs static analysis on changed C++ files [.github/workflows/ci_test.yml:80-103]().
3. **doc**: Builds documentation using Sphinx and Doxygen [.github/workflows/ci_test.yml:104-121]().
4. **test**: Executes native and Python tests across the platform matrix [.github/workflows/ci_test.yml:122-171]().

For more details on the CI infrastructure, see [Testing & CI](#7.2).

**Sources:** [.github/workflows/ci_test.yml:18-171](), [.pre-commit-config.yaml:18-129](), [docs/dev/ci_cd.rst:26-155]()

## Documentation System

TVM-FFI uses Sphinx for Python documentation and Doxygen for C++ API documentation, integrated via Breathe and Exhale [docs/conf.py:59-83]().

### Building Documentation

```bash
# Build HTML documentation
BUILD_CPP_DOCS=1 uv run --group docs sphinx-build -W --keep-going -b html docs docs/_build/html
```
Sources: [.github/workflows/ci_test.yml:120]()

**Documentation Configuration:**
- `docs/conf.py`: Primary Sphinx configuration, including `intersphinx_mapping` for Python, NumPy, and PyTorch [docs/conf.py:155-165]().
- `exhale_args`: Configures the C++ API index generation from Doxygen XML [docs/conf.py:110-119]().
- `myst_parser`: Enables Markdown support for guides [docs/conf.py:61]().

For more details on the documentation infrastructure, see [Documentation System](#7.3).

**Sources:** [docs/conf.py:17-165](), [.github/workflows/ci_test.yml:104-121]()

## Development Workflow

### Code Style and Conventions

**Pre-commit Hooks:**
The project uses `pre-commit` to enforce formatting and linting rules [.pre-commit-config.yaml:18-21]().
- **Python**: `ruff` for formatting and linting [.pre-commit-config.yaml:65-72]().
- **C/C++**: `clang-format` [.pre-commit-config.yaml:81-84]().
- **Cython**: `cython-lint` [.pre-commit-config.yaml:96-102]().
- **CMake**: `cmake-format` [.pre-commit-config.yaml:124-129]().

**Version Consistency:**
A dedicated linter `tests/lint/check_version.py` ensures that C++ macros in `c_api.h` match the project version derived from `setuptools_scm` [tests/lint/check_version.py:17-42]().

**Sources:** [.pre-commit-config.yaml:1-129](), [tests/lint/check_version.py:17-119](), [docs/dev/ci_cd.rst:26-70]()

---

# Page: Build System Architecture

# Build System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cmake-format.json](.cmake-format.json)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Utils/AddGoogleTest.cmake](cmake/Utils/AddGoogleTest.cmake)
- [cmake/Utils/AddLibbacktrace.cmake](cmake/Utils/AddLibbacktrace.cmake)
- [cmake/Utils/CxxWarning.cmake](cmake/Utils/CxxWarning.cmake)
- [cmake/Utils/DetectTargetTriple.cmake](cmake/Utils/DetectTargetTriple.cmake)
- [cmake/Utils/EmbedCubin.cmake](cmake/Utils/EmbedCubin.cmake)
- [cmake/Utils/Library.cmake](cmake/Utils/Library.cmake)
- [cmake/Utils/Sanitizer.cmake](cmake/Utils/Sanitizer.cmake)
- [cmake/tvm_ffi-config.cmake](cmake/tvm_ffi-config.cmake)
- [examples/cubin_launcher/dynamic_cubin/CMakeLists.txt](examples/cubin_launcher/dynamic_cubin/CMakeLists.txt)
- [include/tvm/ffi/tvm_ffi.h](include/tvm/ffi/tvm_ffi.h)
- [src/ffi/testing/testing.cc](src/ffi/testing/testing.cc)
- [tests/cpp/CMakeLists.txt](tests/cpp/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes the build system architecture for TVM-FFI, covering the CMake-based C++ compilation, Python packaging via `scikit-build-core`, Cython transpilation, and cross-platform build configurations. The build system is designed to manage native C++ compilation while bridging to Python's packaging ecosystem through PEP 517.

## Build System Overview

The TVM-FFI build system operates in two parallel pipelines orchestrated by `scikit-build-core`:

```mermaid
graph TB
    subgraph "Source Inputs"
        CPPSrc["C++ Sources<br/>src/ffi/**/*.cc"]
        Headers["C++ Headers<br/>include/tvm/ffi/**/*.h"]
        CythonSrc["Cython Sources<br/>python/tvm_ffi/cython/*.pyx/*.pxi"]
        PySrc["Python Sources<br/>python/tvm_ffi/**/*.py"]
    end
    
    subgraph "Build Configuration"
        CMakeLists["CMakeLists.txt"]
        Pyproject["pyproject.toml"]
        CMakeUtils["cmake/Utils/*.cmake"]
    end
    
    subgraph "CMake Build Pipeline"
        CMakeConfig["CMake Configuration"]
        CythonTranspile["Cython Transpilation"]
        Compile["C++ Compilation<br/>Ninja/MSVC"]
    end
    
    subgraph "Build Artifacts"
        LibHeader["tvm_ffi_header<br/>INTERFACE library"]
        LibObjs["tvm_ffi_objs<br/>OBJECT library"]
        LibShared["tvm_ffi_shared<br/>libtvm_ffi.so/.dylib/.dll"]
        LibStatic["tvm_ffi_static<br/>libtvm_ffi.a"]
        LibTesting["tvm_ffi_testing<br/>libtvm_ffi_testing.so"]
        CythonModule["tvm_ffi_cython<br/>core.*.so"]
    end
    
    subgraph "Python Packaging"
        SkitBuild["scikit-build-core"]
        Wheel["Python Wheel"]
        SDist["Source Distribution"]
    end
    
    CPPSrc --> CMakeConfig
    Headers --> CMakeConfig
    CythonSrc --> CythonTranspile
    CMakeLists --> CMakeConfig
    CMakeUtils --> CMakeConfig
    
    CMakeConfig --> LibHeader
    CMakeConfig --> LibObjs
    CythonTranspile --> Compile
    LibObjs --> Compile
    
    Compile --> LibShared
    Compile --> LibStatic
    Compile --> LibTesting
    Compile --> CythonModule
    
    Pyproject --> SkitBuild
    CMakeLists --> SkitBuild
    SkitBuild --> CMakeConfig
    
    LibShared --> Wheel
    LibTesting --> Wheel
    CythonModule --> Wheel
    PySrc --> Wheel
    
    SkitBuild --> Wheel
    SkitBuild --> SDist
```

Sources: [CMakeLists.txt:18-35](), [CMakeLists.txt:61-94]()

## CMake Build Configuration

### Build Targets

The CMake build system defines several primary targets with specific roles in the ecosystem:

| Target | Type | Purpose | File Reference |
|--------|------|---------|----------------|
| `tvm_ffi_header` | `INTERFACE` | Header-only target providing include paths and C++17 requirements. | [CMakeLists.txt:40-42]() |
| `tvm_ffi_objs` | `OBJECT` | Compiled object files for core and extra FFI functionality. | [CMakeLists.txt:94]() |
| `tvm_ffi_shared` | `SHARED` | Main shared library (e.g., `libtvm_ffi.so`). | [CMakeLists.txt:99-100]() |
| `tvm_ffi_static` | `STATIC` | Static library variant. | [CMakeLists.txt:90-91]() |
| `tvm_ffi_testing` | `SHARED` | Utility library for FFI testing, containing `testing.cc`. | [CMakeLists.txt:164-171]() |

### Target Dependency Graph

The following diagram associates CMake target names with their corresponding source entities:

```mermaid
graph TD
    subgraph "Native Layer"
        H["tvm_ffi_header"]
        O["tvm_ffi_objs"]
        S["tvm_ffi_shared"]
        T["tvm_ffi_testing"]
    end

    subgraph "Source Files"
        CORE["src/ffi/object.cc<br/>src/ffi/function.cc<br/>src/ffi/tensor.cc"]
        EXTRA["src/ffi/extra/module.cc<br/>src/ffi/extra/serialization.cc"]
        TEST["src/ffi/testing/testing.cc"]
    end

    O --> H
    S --> O
    T --> S
    
    CORE --> O
    EXTRA --> O
    TEST --> T
```

Sources: [CMakeLists.txt:63-89](), [CMakeLists.txt:108](), [CMakeLists.txt:167](), [src/ffi/testing/testing.cc:47-71]()

### Build Options

The build system exposes several options to control library features and dependencies:

| Option | Default | Description |
|--------|---------|-------------|
| `TVM_FFI_USE_LIBBACKTRACE` | `ON` | Enable stack trace support via `libbacktrace`. |
| `TVM_FFI_USE_EXTRA_CXX_API` | `ON` | Include Module, JSON, and Serialization APIs. |
| `TVM_FFI_USE_THREADS` | `ON` | Link against system thread libraries. |
| `TVM_FFI_BACKTRACE_ON_SEGFAULT` | `ON` | Set signal handlers to print backtraces. |

Sources: [CMakeLists.txt:22-26](), [CMakeLists.txt:90-92]()

## Python Packaging Integration

### scikit-build-core and pyproject.toml

TVM-FFI uses `scikit-build-core` to bridge CMake and Python. The build backend invokes CMake to compile the native shared libraries and Cython extensions, then packages them into a wheel.

### Cython Transpilation

Cython sources are transpiled to C++ and compiled as a Python extension module. The build system ensures that the Cython module links against the `tvm_ffi_shared` library to access core FFI functionality.

### Stable ABI Strategy

For Python 3.12 and later, TVM-FFI targets the Python Stable ABI (Limited API) to ensure that a single wheel can work across multiple Python versions without recompilation. This is handled by setting `USE_SABI` in the Python library configuration within CMake.

Sources: [CMakeLists.txt:206-214](), [cmake/tvm_ffi-config.cmake:45-61]()

## Cross-Platform Build Support

### Platform Detection

The build system uses `DetectTargetTriple.cmake` to determine the architecture and OS, which is critical for configuring `libbacktrace` and other platform-specific components.

Sources: [cmake/Utils/DetectTargetTriple.cmake:30-41]()

### MSVC (Windows) Specifics

On Windows, the build system applies specific flags to handle MSVC limitations:
- `/bigobj`: Required due to heavy template instantiations in the reflection system.
- `DbgHelp.lib`: Linked for backtrace support.
- `TVM_FFI_EXPORTS`: Defined to handle `__declspec(dllexport)` logic.

Sources: [cmake/Utils/Library.cmake:64-78](), [CMakeLists.txt:149-157]()

### Apple (macOS/iOS) Specifics

On Apple platforms, the build system integrates `dsymutil` to generate debug symbol bundles, which are essential for meaningful backtraces in native code.

Sources: [cmake/Utils/Library.cmake:41-54](), [cmake/Utils/Library.cmake:142-143]()

## Advanced Build Utilities

### CUDA CUBIN/FATBIN Embedding

TVM-FFI provides utilities to compile CUDA code into CUBIN or FATBIN formats and embed them directly into C++ object files. This allows distributing CUDA kernels as part of a shared library without requiring external `.cubin` files.

| Function | Purpose |
|----------|---------|
| `add_tvm_ffi_cubin` | Compiles `.cu` to `.cubin`. |
| `add_tvm_ffi_fatbin` | Compiles `.cu` to `.fatbin`. |
| `tvm_ffi_embed_bin_into` | Embeds a binary file into a CMake target using `tvm_ffi.utils.embed_cubin`. |

Sources: [cmake/Utils/EmbedCubin.cmake:44-61](), [cmake/Utils/EmbedCubin.cmake:116-146]()

### Testing Infrastructure

C++ tests are built as a separate executable `tvm_ffi_tests` which links against both the main shared library and the testing utility library.

```mermaid
graph LR
    subgraph "Test Executable"
        TEST_EXE["tvm_ffi_tests"]
    end
    
    subgraph "Libraries"
        SHARED["tvm_ffi_shared"]
        TEST_LIB["tvm_ffi_testing"]
    end
    
    subgraph "External"
        GTEST["gtest_main"]
    end

    TEST_EXE --> SHARED
    TEST_EXE --> TEST_LIB
    TEST_EXE --> GTEST
```

Sources: [tests/cpp/CMakeLists.txt:8-26](), [cmake/Utils/AddGoogleTest.cmake:85-98]()

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.asf.yaml](.asf.yaml)
- [.github/actions/detect-env-vars/action.yml](.github/actions/detect-env-vars/action.yml)
- [.github/actions/detect-skip-ci/action.yaml](.github/actions/detect-skip-ci/action.yaml)
- [.github/workflows/ci_mainline_only.yml](.github/workflows/ci_mainline_only.yml)
- [.github/workflows/ci_test.yml](.github/workflows/ci_test.yml)
- [.github/workflows/publish_orcjit_wheel.yml](.github/workflows/publish_orcjit_wheel.yml)
- [.github/workflows/publish_wheel.yml](.github/workflows/publish_wheel.yml)
- [.github/workflows/torch_c_dlpack.yml](.github/workflows/torch_c_dlpack.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [addons/torch_c_dlpack_ext/build_aot_wheels.sh](addons/torch_c_dlpack_ext/build_aot_wheels.sh)
- [docs/dev/ci_cd.rst](docs/dev/ci_cd.rst)
- [tests/lint/check_version.py](tests/lint/check_version.py)
- [tests/scripts/task_cpp_tests.sh](tests/scripts/task_cpp_tests.sh)

</details>



This page documents TVM-FFI's testing infrastructure and continuous integration (CI) pipeline. It covers the multi-language test suites (C++, Python, Rust), the specialized testing library, and the GitHub Actions CI workflow that validates changes across multiple platforms and Python versions.

For information about the build system that compiles the tests, see [Build System Architecture](#7.1). For documentation generation and validation, see [Documentation System](#7.3).

---

## Test Infrastructure Overview

TVM-FFI employs a multi-language testing strategy that validates the system at all layers of the FFI stack. The test infrastructure consists of parallel test suites executed by their respective test runners.

### Test Entity Association

The following diagram maps high-level testing concepts to specific code entities and scripts within the repository.

**Diagram: Testing Architecture & Code Mapping**
```mermaid
graph TB
    subgraph "Test_Suites"
        CppTests["C++ Tests<br/>tests/cpp/*.cc<br/>GoogleTest"]
        PyTests["Python Tests<br/>tests/python/*.py<br/>pytest"]
        RustTests["Rust Tests<br/>rust/tests/*.rs<br/>cargo test"]
    end
    
    subgraph "CI_Scripts"
        TaskCpp["task_cpp_tests.sh"]
        ClangTidyPre["clang_tidy_precommit.py"]
        CheckVersion["check_version.py"]
    end
    
    subgraph "Workflow_Entities"
        CI_Test[".github/workflows/ci_test.yml"]
        CI_Main[".github/workflows/ci_mainline_only.yml"]
        PreCommit[".pre-commit-config.yaml"]
    end
    
    CI_Test -- "runs" --> TaskCpp
    TaskCpp -- "executes" --> CppTests
    CI_Test -- "runs" --> PyTests
    CI_Test -- "runs" --> RustTests
    
    PreCommit -- "hooks" --> ClangTidyPre
    PreCommit -- "hooks" --> CheckVersion
    
    style CI_Test fill:#f9f9f9
    style TaskCpp fill:#f9f9f9
```
**Sources:** [.github/workflows/ci_test.yml:122-139](), [tests/scripts/task_cpp_tests.sh:1-29](), [.pre-commit-config.yaml:20-129]()

---

## Linters and Static Analysis

The project enforces code quality through a rigorous linting phase. Most linters are integrated via `pre-commit`, while specialized checks like `clang-tidy` run as standalone CI jobs.

### Pre-commit Configuration
The `.pre-commit-config.yaml` file defines hooks for multiple languages:
- **Python**: `ruff-check` and `ruff-format` for linting and formatting [ .pre-commit-config.yaml:65-72 ]().
- **C/C++**: `clang-format` for consistent code style [ .pre-commit-config.yaml:81-84 ]().
- **Cython**: `cython-lint` to check `.pyx` and `.pxd` files [ .pre-commit-config.yaml:96-101 ]().
- **Version Consistency**: A custom script `tests/lint/check_version.py` ensures that C++ macros, Python package versions, and Rust crate versions are synchronized [ .pre-commit-config.yaml:41-51 ]().

### Clang-Tidy
`clang-tidy` is executed on changed C++ files during PRs and on the full codebase during mainline pushes. It uses a wrapper script `tests/lint/clang_tidy_precommit.py` to manage build directories and job parallelism [ .github/workflows/ci_test.yml:96-102 ](), [ .github/workflows/ci_mainline_only.yml:56-62 ]().

### Version Linter
The `check_version.py` script performs deep inspection of:
- **C++ Macros**: Scans `include/tvm/ffi/c_api.h` for `TVM_FFI_VERSION_MAJOR/MINOR/PATCH` [ tests/lint/check_version.py:40-42 ]().
- **Rust Crates**: Validates `Cargo.toml` files in the `rust/` workspace [ tests/lint/check_version.py:126-131 ]().
- **Consistency**: Compares found versions against the canonical version provided by `setuptools_scm` [ tests/lint/check_version.py:47-48 ]().

**Sources:** [.pre-commit-config.yaml:1-129](), [tests/lint/check_version.py:1-195](), [.github/workflows/ci_test.yml:80-102]()

---

## Multi-Platform CI Matrix

The CI environment validates the FFI across different operating systems, architectures, and Python runtimes.

### Test Matrix Specification
The `test` job in `ci_test.yml` defines a strategy matrix covering:

| OS | Architecture | Python Version | Purpose |
| :--- | :--- | :--- | :--- |
| `ubuntu-latest` | `x86_64` | `3.14t` | Linux testing with free-threaded Python [ .github/workflows/ci_test.yml:133 ]() |
| `ubuntu-24.04-arm`| `aarch64` | `3.8` | ARM64 Linux and legacy Python support [ .github/workflows/ci_test.yml:134 ]() |
| `windows-latest` | `AMD64` | `3.9` | Windows MSVC toolchain validation [ .github/workflows/ci_test.yml:135 ]() |
| `macos-14` | `arm64` | `3.13` | Apple Silicon (M-series) validation [ .github/workflows/ci_test.yml:136 ]() |

### CI Workflow Execution Flow
The following diagram illustrates the data and control flow during a standard CI run.

**Diagram: CI Pipeline Stages**
```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant P as Prepare Job
    participant L as Lint Job
    participant T as Test Job (Matrix)
    
    GH->>P: Trigger (Push/PR)
    P->>P: detect-skip-ci
    Note right of P: Checks for [bypass ci] or docs-only
    P-->>GH: outputs (should_skip)
    
    GH->>L: Start if not skipped
    L->>L: Run pre-commit hooks
    
    GH->>T: Start Matrix (Linux/Win/Mac)
    T->>T: detect-env-vars (CPU count)
    T->>T: cmake build & ctest (C++ tests)
    T->>T: setup-uv & pip install
    T->>T: pytest (Python tests)
    T->>T: cargo test (Rust tests)
```
**Sources:** [.github/workflows/ci_test.yml:29-139](), [.github/actions/detect-skip-ci/action.yaml:18-122]()

---

## Language-Specific Test Suites

### C++ Tests (GoogleTest)
C++ tests are built using CMake when `-DTVM_FFI_BUILD_TESTS=ON` is specified [ tests/scripts/task_cpp_tests.sh:25 ]().
- **Target**: `tvm_ffi_tests` [ tests/scripts/task_cpp_tests.sh:27 ]().
- **Runner**: `ctest` with verbose output [ tests/scripts/task_cpp_tests.sh:28 ]().
- **Windows Support**: On Windows, the CI uses a specialized utility `locate_vsdevcmd_bat.py` to ensure the MSVC environment is correctly initialized for CMake [ .github/workflows/ci_test.yml:173-182 ]().

### Python Tests (pytest)
Python tests are run using `pytest` after the package is installed in editable mode [ docs/dev/ci_cd.rst:138-141 ]().
- **Tooling**: Uses `uv` for high-performance environment management and dependency installation [ .github/workflows/ci_test.yml:185-189 ]().
- **Example Validation**: The `mainline-only` workflow additionally validates the `examples/` directory (e.g., `quickstart`, `stable_c_abi`, `python_packaging`) to ensure user-facing documentation remains functional [ .github/workflows/ci_mainline_only.yml:94-188 ]().

### Rust Tests (cargo)
Rust tests live in the `rust/` directory. They link against the built C++ shared library [ docs/dev/ci_cd.rst:144-161 ]().
- **Execution**: `cargo test` runs across all workspace members (`tvm-ffi`, `tvm-ffi-sys`, `tvm-ffi-macros`) [ docs/dev/ci_cd.rst:151 ]().

**Sources:** [docs/dev/ci_cd.rst:99-161](), [.github/workflows/ci_test.yml:155-189](), [.github/workflows/ci_mainline_only.yml:121-188]()

---

## Specialized Addon Testing & Publishing

### Torch C DLPack Extension
The `torch_c_dlpack_ext` addon has a specialized CI workflow for building "Ahead-of-Time" (AOT) wheels across various PyTorch versions (2.4 to 2.9) [ addons/torch_c_dlpack_ext/build_aot_wheels.sh:114 ]().
- **Matrix**: Builds for multiple Python versions (`cp39` to `cp314`) and architectures [ .github/workflows/torch_c_dlpack.yml:28-33 ]().
- **Docker**: Uses `manylinux_2_28` containers for Linux builds and installs CUDA toolkits for GPU support [ .github/workflows/torch_c_dlpack.yml:47-57 ]().

### OrcJIT Addon
The OrcJIT addon is validated and published via `publish_orcjit_wheel.yml`, using `cibuildwheel` to target Linux, Windows, and macOS [ .github/workflows/publish_orcjit_wheel.yml:28-39 ]().

**Sources:** [.github/workflows/torch_c_dlpack.yml:1-169](), [addons/torch_c_dlpack_ext/build_aot_wheels.sh:1-136](), [.github/workflows/publish_orcjit_wheel.yml:1-84]()

---

## CI Utilities & Actions

The repository uses several composite actions to maintain a clean workflow:
- **`detect-skip-ci`**: Checks for `[bypass ci]` in commit messages or if changes are limited to `docs/` and `.md` files to avoid redundant testing [ .github/actions/detect-skip-ci/action.yaml:89-112 ]().
- **`detect-env-vars`**: Exports the `cpu_count` to `$GITHUB_OUTPUT` to scale build jobs (e.g., `CMAKE_BUILD_PARALLEL_LEVEL`) [ .github/workflows/ci_test.yml:148-152 ]().
- **`build-wheel-for-publish`**: A shared logic for generating wheels and source distributions (sdist) for PyPI [ .github/workflows/publish_wheel.yml:47-54 ]().

**Sources:** [.github/actions/detect-skip-ci/action.yaml:1-122](), [.github/workflows/ci_test.yml:148-152](), [.github/workflows/publish_wheel.yml:47-54]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/guides/dataclass_reflection.rst](docs/guides/dataclass_reflection.rst)
- [docs/guides/export_func_cls.rst](docs/guides/export_func_cls.rst)
- [docs/index.rst](docs/index.rst)
- [docs/packaging/stubgen.rst](docs/packaging/stubgen.rst)
- [docs/reference/python/index.rst](docs/reference/python/index.rst)
- [include/tvm/ffi/extra/dtype.h](include/tvm/ffi/extra/dtype.h)
- [python/tvm_ffi/cpp/__init__.py](python/tvm_ffi/cpp/__init__.py)
- [python/tvm_ffi/cpp/dtype.py](python/tvm_ffi/cpp/dtype.py)

</details>



## Purpose and Scope

This document describes the documentation infrastructure for TVM-FFI, including the Sphinx configuration, Doxygen integration for C++ API documentation, Python API reference generation, and the complete documentation build workflow. The system generates both user-facing guides and comprehensive API references for Python and C++ interfaces.

For information about the build system that compiles the C++ and Python code, see [7.1 Build System Architecture](). For testing infrastructure, see [7.2 Testing & CI]().

---

## Documentation Stack Overview

The TVM-FFI documentation system uses a multi-tool approach to generate comprehensive documentation from multiple source formats.

```mermaid
graph TB
    subgraph "Source Materials"
        PySrc["Python Source Code<br/>python/tvm_ffi/**/*.py"]
        CppHeaders["C++ Headers<br/>include/tvm/ffi/**/*.h"]
        RSTFiles["RST Documentation<br/>docs/**/*.rst"]
        MDFiles["Markdown Documentation<br/>docs/**/*.md"]
        Notebooks["Jupyter Notebooks<br/>docs/**/*.ipynb"]
    end
    
    subgraph "Documentation Tools"
        Sphinx["Sphinx<br/>Main documentation builder"]
        Doxygen["Doxygen<br/>C++ parser"]
        Breathe["Breathe Extension<br/>Bridge Doxygen → Sphinx"]
        Exhale["Exhale Extension<br/>API index generator"]
        MyST["MyST Parser<br/>Markdown → Sphinx"]
        NBSphinx["NBSphinx<br/>Notebook renderer"]
        Autodoc["sphinx.ext.autodoc<br/>Python introspection"]
        Autosummary["sphinx.ext.autosummary<br/>API stub generation"]
        CargoDoc["cargo doc<br/>Rust documentation"]
    end
    
    subgraph "Intermediate Artifacts"
        DoxygenXML["Doxygen XML<br/>_build/doxygen/xml/"]
        AutosummaryStubs["Autosummary Stubs<br/>reference/python/generated/"]
        ExhalePages["Exhale Pages<br/>reference/cpp/generated/"]
        RustDocs["Rust HTML<br/>rust/target/doc/"]
    end
    
    subgraph "Output"
        HTML["HTML Documentation<br/>_build/html/"]
    end
    
    CppHeaders --> Doxygen
    Doxygen --> DoxygenXML
    DoxygenXML --> Breathe
    Breathe --> Exhale
    Exhale --> ExhalePages
    
    PySrc --> Autodoc
    PySrc --> Autosummary
    Autosummary --> AutosummaryStubs
    
    RSTFiles --> Sphinx
    MDFiles --> MyST
    MyST --> Sphinx
    Notebooks --> NBSphinx
    NBSphinx --> Sphinx
    
    Autodoc --> Sphinx
    AutosummaryStubs --> Sphinx
    ExhalePages --> Sphinx
    Breathe --> Sphinx
    
    RustDocs --> Sphinx
    
    Sphinx --> HTML
```

**Documentation Stack Architecture**

The documentation system has three layers: source materials, processing tools, and output artifacts. C++ documentation flows through Doxygen → XML → Breathe → Exhale, while Python documentation uses Sphinx's built-in autodoc and autosummary. Rust documentation is generated via `cargo doc` and integrated into the final output.

Sources: [docs/conf.py:35-84](), [docs/conf.py:190-216]()

---

## Sphinx Configuration

The main Sphinx configuration is in `docs/conf.py`, which orchestrates all documentation tools.

### Core Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `project` | `"tvm-ffi"` | Project name |
| `version` | `setuptools_scm` | Version string derived from git |
| `extensions` | List of 20+ plugins | Feature enablement |
| `breathe_projects` | `./_build/doxygen/xml` | Path to Doxygen XML |

Sources: [docs/conf.py:48-59](), [docs/conf.py:87]()

### Extensions Configuration

The documentation system enables a wide array of Sphinx extensions to support various formats and features:

```python
extensions = [
    "breathe",                    # C++ API bridge
    "myst_parser",                # Markdown support
    "nbsphinx",                   # Jupyter notebooks
    "autodocsumm",                # Summary tables
    "sphinx_design",              # Design components
    "sphinx.ext.autodoc",         # Python API introspection
    "sphinx.ext.autosummary",     # API stub generation
    "sphinxcontrib.mermaid",      # Diagram support
]
```

Sources: [docs/conf.py:59-80]()

### Environment-Based Configuration

The documentation build can be customized via environment variables:
- `BUILD_CPP_DOCS`: If set to `"1"`, enables the `exhale` extension for full C++ API generation [docs/conf.py:35-83]().
- `BUILD_RUST_DOCS`: If set to `"1"`, triggers `cargo doc` execution during the build process [docs/conf.py:36-192]().
- `TVM_FFI_BUILD_DOCS`: Set to `"1"` internally to notify the package that it is being documented [docs/conf.py:33]().

Sources: [docs/conf.py:33-37](), [docs/conf.py:82-83]()

---

## Python API Documentation

```mermaid
sequenceDiagram
    participant RST as "reference/python/index.rst"
    participant Autosummary as "sphinx.ext.autosummary"
    participant PySrc as "Python Source<br/>python/tvm_ffi/"
    participant Autodoc as "sphinx.ext.autodoc"
    participant Stubs as "Stub Files<br/>generated/*.rst"
    participant HTML as "HTML Output"
    
    RST->>Autosummary: Parse autosummary tables
    Autosummary->>PySrc: Import modules
    Autosummary->>Stubs: Generate stub RST files
    
    Stubs->>Autodoc: Render stub directives
    Autodoc->>PySrc: Introspect classes/functions
    Autodoc->>HTML: Render docstrings and signatures
```

**Python API Documentation Flow**

The Python API reference is generated through a two-phase process: `autosummary` creates stub files for high-level organization, then `autodoc` introspects the actual Python objects to generate detailed descriptions.

Sources: [docs/conf.py:167-173](), [docs/reference/python/index.rst:31-137]()

### Autosummary and Stub Generation

The `autosummary_generate` option enables automatic stub generation [docs/conf.py:167](). For complex naming, a map is used to ensure unique filenames:

```python
autosummary_filename_map = {
    "tvm_ffi.device": "tvm_ffi.device_function",
    "tvm_ffi.Device": "tvm_ffi.Device_class",
}
```

Additionally, TVM-FFI provides a CLI tool `tvm-ffi-stubgen` that generates Python type stubs (`.pyi` style) from C++ reflection metadata, which is distinct from the Sphinx documentation build but shares the goal of exposing the C++ API to Python tools [docs/packaging/stubgen.rst:20-25]().

Sources: [docs/conf.py:167-173](), [docs/packaging/stubgen.rst:23-26]()

### Python API Structure

The Python API reference is organized into functional groups in `docs/reference/python/index.rst`:
- **Object**: Core `Object` class [docs/reference/python/index.rst:31-37]().
- **Tensor**: `Tensor`, `Shape`, `Device`, and DLPack utilities [docs/reference/python/index.rst:39-51]().
- **Module & Function**: `Function`, `Module`, and loading utilities like `load_module` [docs/reference/python/index.rst:53-69]().
- **Containers**: `Array` and `Map` [docs/reference/python/index.rst:71-78]().
- **Global Registry**: `register_object`, `register_global_func`, `init_ffi_api` [docs/reference/python/index.rst:80-92]().

Sources: [docs/reference/python/index.rst:31-92]()

---

## C++ API Documentation

C++ documentation generation is a three-stage process: Doxygen parses headers to XML, Breathe provides Sphinx directives for C++ constructs, and Exhale generates a comprehensive API index.

### Doxygen and Exhale Configuration

Exhale executes Doxygen with custom configuration to handle TVM-FFI specific macros:

```python
exhaleDoxygenStdin = """
INPUT = ../include
PREDEFINED             += TVM_FFI_DLL= TVM_FFI_DLL_EXPORT= TVM_FFI_INLINE= \
                          TVM_FFI_EXTRA_CXX_API= TVM_FFI_WEAK= TVM_FFI_DOXYGEN_MODE \
                          __cplusplus=201703
EXCLUDE_SYMBOLS        += *details*  *TypeTraits* std
"""
```

This ensures that macros like `TVM_FFI_DLL` do not confuse the parser and that internal `details` namespaces are hidden from the public API reference.

Sources: [docs/conf.py:89-102](), [docs/conf.py:110-119]()

### C++ ID Attributes

To correctly parse declarations in Sphinx, several macros are registered as ID attributes:

```python
cpp_id_attributes = [
    "TVM_FFI_DLL",
    "TVM_FFI_DLL_EXPORT",
    "TVM_FFI_INLINE",
    "TVM_FFI_EXTRA_CXX_API",
    "TVM_FFI_WEAK",
]
```

Sources: [docs/conf.py:121-127]()

---

## Documentation Build Workflow

### Rust Documentation Integration

The documentation system includes a helper function `_build_rust_docs()` that executes `cargo doc` for the workspace [docs/conf.py:190-192](). It handles:
1. **Clean Rebuilds**: Removes old `target/doc` unless in auto-build mode [docs/conf.py:201-203]().
2. **Environment Setup**: Sets `RUSTDOCFLAGS="--cfg docsrs"` for proper feature documentation [docs/conf.py:210]().
3. **Workspace Support**: Builds documentation for all crates in the `rust/` directory [docs/conf.py:207-209]().

Sources: [docs/conf.py:190-216]()

### Stub File Preparation

Before the Sphinx build starts, `_prepare_stub_files()` ensures that essential entry points for generated documentation exist:

```python
_STUBS = {
    "_stubs/cpp_index.rst": "reference/cpp/generated/index.rst",
}
```

This prevents build failures when the `exhale` output directory has not been populated yet.

Sources: [docs/conf.py:175-188]()

---

## MyST Markdown and Intersphinx

The system supports Markdown through `myst_parser` with several extensions enabled:
- **dollarmath/amsmath**: For LaTeX mathematical notation [docs/conf.py:141-142]().
- **colon_fence**: For using `:::` blocks [docs/conf.py:144]().
- **linkify**: For automatic URL detection [docs/conf.py:146]().

**Intersphinx Mapping** allows linking to external project documentation:
- `python`: `https://docs.python.org/3.12`
- `numpy`: `https://numpy.org/doc/stable`
- `torch`: `https://pytorch.org/docs/stable`
- `dlpack`: `https://dmlc.github.io/dlpack/latest`

Sources: [docs/conf.py:140-149](), [docs/conf.py:155-165]()

---

## Summary of Key Components

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Sphinx Config** | `docs/conf.py` | Central orchestration of all documentation tools. |
| **C++ Bridge** | `breathe` / `exhale` | Converts Doxygen XML into Sphinx-compatible RST pages. |
| **Python Stub Gen** | `tvm-ffi-stubgen` | CLI tool to generate `.pyi` stubs from C++ reflection. |
| **Rust Docs** | `_build_rust_docs` | Function in `conf.py` that invokes `cargo doc`. |
| **C++ Helper** | `tvm_ffi.cpp` | Python module providing helpers for building inline C++ modules. |

Sources: [docs/conf.py:17](), [docs/conf.py:83-110](), [docs/packaging/stubgen.rst:23](), [docs/conf.py:190](), [python/tvm_ffi/cpp/__init__.py:17]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Utils/Library.cmake](cmake/Utils/Library.cmake)
- [include/tvm/ffi/c_api.h](include/tvm/ffi/c_api.h)
- [include/tvm/ffi/object.h](include/tvm/ffi/object.h)
- [include/tvm/ffi/tvm_ffi.h](include/tvm/ffi/tvm_ffi.h)
- [include/tvm/ffi/type_traits.h](include/tvm/ffi/type_traits.h)
- [python/tvm_ffi/_optional_torch_c_dlpack.py](python/tvm_ffi/_optional_torch_c_dlpack.py)
- [python/tvm_ffi/core.pyi](python/tvm_ffi/core.pyi)
- [python/tvm_ffi/cython/base.pxi](python/tvm_ffi/cython/base.pxi)
- [python/tvm_ffi/cython/core.pyx](python/tvm_ffi/cython/core.pyx)
- [python/tvm_ffi/cython/function.pxi](python/tvm_ffi/cython/function.pxi)
- [python/tvm_ffi/cython/object.pxi](python/tvm_ffi/cython/object.pxi)
- [python/tvm_ffi/cython/tensor.pxi](python/tvm_ffi/cython/tensor.pxi)
- [python/tvm_ffi/cython/tvm_ffi_python_helpers.h](python/tvm_ffi/cython/tvm_ffi_python_helpers.h)
- [python/tvm_ffi/cython/type_info.pxi](python/tvm_ffi/cython/type_info.pxi)
- [python/tvm_ffi/dataclasses/py_class.py](python/tvm_ffi/dataclasses/py_class.py)
- [python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py](python/tvm_ffi/utils/_build_optional_torch_c_dlpack.py)
- [rust/tvm-ffi-sys/src/c_api.rs](rust/tvm-ffi-sys/src/c_api.rs)
- [src/ffi/container.cc](src/ffi/container.cc)
- [src/ffi/object.cc](src/ffi/object.cc)
- [src/ffi/testing/testing.cc](src/ffi/testing/testing.cc)
- [tests/cpp/test_object.cc](tests/cpp/test_object.cc)
- [tests/cpp/test_reflection.cc](tests/cpp/test_reflection.cc)
- [tests/cpp/testing_object.h](tests/cpp/testing_object.h)
- [tests/python/test_container_dlpack_conversion.py](tests/python/test_container_dlpack_conversion.py)
- [tests/python/test_current_work_stream_gpu.py](tests/python/test_current_work_stream_gpu.py)
- [tests/python/test_dataclass_py_class.py](tests/python/test_dataclass_py_class.py)
- [tests/python/test_dlpack_exchange_api.py](tests/python/test_dlpack_exchange_api.py)
- [tests/python/test_function.py](tests/python/test_function.py)
- [tests/python/test_object.py](tests/python/test_object.py)
- [tests/python/test_optional_torch_c_dlpack.py](tests/python/test_optional_torch_c_dlpack.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used in TVM-FFI. It serves as a reference for onboarding engineers to understand the internal nomenclature and implementation details.

## FFI Core Terminology

### Any (TVMFFIAny)
The fundamental tagged union used to pass arguments and return values across the C ABI boundary. It can represent POD types (int, float, bool), handles to objects, or raw pointers.
*   **Implementation**: A C struct containing a `type_index` and a union of data fields.
*   **Code Pointers**:
    *   `TVMFFIAny` definition: [include/tvm/ffi/c_api.h:165-175]()
    *   Cython mapping: [python/tvm_ffi/cython/base.pxi:165-175]()

### TypeIndex
A unique integer identifier for every type known to the FFI system.
*   **Static Indices**: Pre-defined for primitive types (e.g., `kTVMFFIInt = 1`) and core objects (e.g., `kTVMFFITensor = 70`).
*   **Dynamic Indices**: Allocated at runtime for user-defined types (starting from 128).
*   **Code Pointers**:
    *   `TVMFFITypeIndex` enum: [include/tvm/ffi/c_api.h:86-192]()
    *   Dynamic allocation logic: [src/ffi/object.cc:122-185]()

### TypeTable
The global registry in C++ that manages the mapping between `type_key` (string) and `type_index` (int), as well as inheritance hierarchies.
*   **Code Pointers**:
    *   `TypeTable` class: [src/ffi/object.cc:60-116]()
    *   `GetOrAllocTypeIndex`: [src/ffi/object.cc:122-124]()

## Object System Concepts

### Object (TVMFFIObject)
The base class for all reference-counted heap objects in TVM-FFI. Every object starts with a header containing the reference count and `type_index`.
*   **Code Pointers**:
    *   C struct definition: [include/tvm/ffi/c_api.h:159-164]()
    *   C++ base class: [include/tvm/ffi/object.h:46-50]()

### ObjectPtr
A C++ smart pointer that manages the reference count of a `TVMFFIObject`. It performs an automatic `IncRef` on copy and `DecRef` on destruction.
*   **Code Pointers**:
    *   `ObjectPtr` implementation: [include/tvm/ffi/object.h:200-300]()

### ObjectRef
The user-facing C++ handle for an object. It wraps an `ObjectPtr` and provides a type-safe interface to the underlying object.
*   **Code Pointers**:
    *   `ObjectRef` base: [include/tvm/ffi/object.h:400-450]()
    *   Macro for defining refs: [include/tvm/ffi/object.h:550-600]()

### ObjectRValueRef
A wrapper used in Python to signal move semantics. When passed to an FFI function, it indicates that the Python side is relinquishing ownership of the handle.
*   **Code Pointers**:
    *   Python class: [python/tvm_ffi/cython/object.pxi:72-90]()
    *   Type index: `kTVMFFIObjectRValueRef` [include/tvm/ffi/c_api.h:125-126]()

## DLPack & Tensor Protocol

### DLPackExchangeAPI
A protocol and C-struct that enables zero-copy tensor sharing and stream synchronization between frameworks (e.g., PyTorch and TVM-FFI) without a direct dependency.
*   **Code Pointers**:
    *   C struct definition: [python/tvm_ffi/cython/base.pxi:116-123]()
    *   PyTorch JIT bridge: [python/tvm_ffi/_optional_torch_c_dlpack.py:73-89]()

### EnvTensorAllocator
A mechanism to intercept tensor allocations within an FFI function and redirect them to a framework's allocator (like PyTorch's caching allocator) via the `DLPackExchangeAPI`.
*   **Code Pointers**:
    *   Usage in JIT: [python/tvm_ffi/_optional_torch_c_dlpack.py:181-184]()

## Python/C++ Bridge

### PyArgSetter
A function pointer type used by the Python bridge to convert a Python `PyObject*` into a `TVMFFIAny` for C API calls.
*   **Code Pointers**:
    *   Setter for Tensors: [python/tvm_ffi/cython/function.pxi:133-144]()
    *   Setter for Objects: [python/tvm_ffi/cython/function.pxi:146-152]()

### py_class
A Python decorator that allows defining new FFI-compatible object types in pure Python with dataclass-like semantics.
*   **Code Pointers**:
    *   Decorator implementation: [python/tvm_ffi/dataclasses/py_class.py:93-112]()
    *   Field registration: [python/tvm_ffi/dataclasses/py_class.py:139-154]()

## System Architecture Diagrams

### Object Type Hierarchy Mapping
This diagram bridges the conceptual "Type System" to the actual C++ and Python entities.

```mermaid
graph TD
    subgraph "C++ Entity Space"
        CPP_Base["tvm::ffi::Object [include/tvm/ffi/object.h]"]
        CPP_Table["tvm::ffi::TypeTable [src/ffi/object.cc]"]
        CPP_Info["tvm::ffi::TypeInfo [include/tvm/ffi/object.h]"]
    end

    subgraph "Python Entity Space"
        PY_Base["tvm_ffi.core.CObject [python/tvm_ffi/cython/object.pxi]"]
        PY_Dec["@py_class [python/tvm_ffi/dataclasses/py_class.py]"]
    end

    CPP_Base -- "Registers in" --> CPP_Table
    CPP_Table -- "Stores" --> CPP_Info
    PY_Base -- "Wraps C Handle" --> CPP_Base
    PY_Dec -- "Allocates Index in" --> CPP_Table
```
Sources: [include/tvm/ffi/object.h:46-50](), [src/ffi/object.cc:60-63](), [python/tvm_ffi/cython/object.pxi:91-98](), [python/tvm_ffi/dataclasses/py_class.py:93-112]()

### FFI Call Data Flow
This diagram traces a function call from Python through the Cython bridge into the C++ implementation.

```mermaid
sequenceDiagram
    participant PY as Python Code
    participant CY as Cython Bridge (function.pxi)
    participant C_API as C ABI (c_api.h)
    participant CPP as C++ Registry (function.cc)

    PY->>CY: Function.__call__(*args)
    Note over CY: TVMFFIPyArgSetterFactory_<br/>converts PyObject to TVMFFIAny
    CY->>C_API: TVMFFIFunctionCall(handle, args, num_args, &result)
    C_API->>CPP: Dispatch to Registered C++ Function
    CPP-->>C_API: Return TVMFFIAny
    C_API-->>CY: Status Code
    Note over CY: make_ret(result)<br/>converts TVMFFIAny to PyObject
    CY-->>PY: Python Object
```
Sources: [python/tvm_ffi/cython/function.pxi:65-79](), [include/tvm/ffi/c_api.h:201-203](), [src/ffi/function.cc:20-30]()

## Build System Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **tvm_ffi_objs** | CMake object library containing the core FFI implementation files. | [CMakeLists.txt:61-94]() |
| **tvm_ffi_header** | Interface library providing the FFI and DLPack headers. | [CMakeLists.txt:40-55]() |
| **scikit-build-core** | The backend used to bridge CMake with Python packaging. | [CMakeLists.txt:1-20]() |
| **libbacktrace** | Optional dependency used to provide detailed C++ backtraces in Error objects. | [CMakeLists.txt:30-32]() |

Sources: [CMakeLists.txt:1-110]()