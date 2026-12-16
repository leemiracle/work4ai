<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm-ffi · page 1 TVM-FFI Overview · fetched 2026-11-17 -->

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

