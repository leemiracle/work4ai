<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/nyxstone · page 3 Language Bindings · fetched 2026-11-16 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/setup.py](bindings/python/setup.py)
- [bindings/rust/src/lib.rs](bindings/rust/src/lib.rs)

</details>



The purpose of this page is to provide a high-level overview of how the `nyxstone` language bindings (Rust and Python) wrap the C++ core engine. Nyxstone vendors copies of its core C++ sources inside each binding directory to facilitate self-contained packaging, compilation, and integration with LLVM. 

For deep technical details on implementation, see the child pages:
- [Rust Bindings](#3.1)
- [Python Bindings](#3.2)

```
Title: Nyxstone Language Binding Architecture

graph TD
    subgraph "Natural Language Space"
        A["Rust Application"] -->|"calls safe API"| B["Nyxstone Struct"]
        C["Python Script"] -->|"imports module"| D["nyxstone Python Package"]
    end

    subgraph "Code Entity Space"
        B -->|"uses cxx bridge"| E["bindings/rust/src/lib.rs"]
        E -->|"calls FFI shim"| F["nyxstone_ffi.hpp"]
        D -->|"uses pybind11"| G["bindings/python/nyxstone-cpp/pynyxstone.cpp"]
        F -->|"wraps core"| H["NyxstoneBuilder"]
        G -->|"wraps core"| H
    end
```
Sources: [bindings/rust/src/lib.rs:31-34](), [bindings/python/setup.py:105-122]()

---

## 3.1 Rust Bindings

The Rust bindings provide a safe, idiomatic Rust API around the C++ core engine using the `cxx` bridge library. The crate defines core types such as `Nyxstone`, `NyxstoneConfig`, `Instruction`, and `Relocation`, translating Rust data structures and error types into safe C++ interoperability calls.

The build process is managed by `build.rs`, which queries `llvm-config`, handles static or dynamic feature flags, respects the `NYXSTONE_LINK_FFI` environment variable, and compiles the vendored core sources located under `bindings/rust/nyxstone`. 

For full details regarding crate layout, safe API methods, FFI shim types (`NyxstoneFFI`), and link scripts, see [Rust Bindings](#3.1).

Sources: [bindings/rust/src/lib.rs:1-46](), [bindings/rust/src/lib.rs:95-108]()

---

## 3.2 Python Bindings

The Python bindings expose the C++ core engine as a Python extension module named `nyxstone_cpp` using `pybind11`. The package wraps assembly and disassembly pipelines into a user-friendly Python API under the `nyxstone` package namespace.

Packaging and compilation are handled via `setup.py`, which includes a `ValidLLVMConfig` helper class to discover LLVM via `NYXSTONE_LLVM_PREFIX` or system `llvm-config`, validate that the detected LLVM major version falls within the supported range (15–20), and dynamically configure static or shared library linking.

For full details regarding the `pybind11` module definition, package structure, and LLVM discovery logic, see [Python Bindings](#3.2).

```
Title: Python Packaging and LLVM Discovery Pipeline

graph TD
    subgraph "Natural Language Space"
        A["Package Installation"] -->|"invokes setup.py"| B["ValidLLVMConfig Class"]
    end

    subgraph "Code Entity Space"
        B -->|"queries binary"| C["llvm-config"]
        C -->|"returns version/libs"| D["Pybind11Extension"]
        D -->|"compiles sources"| E["nyxstone_cpp module"]
        E -->|"bundles core"| F["bindings/python/nyxstone-cpp/src/*.cpp"]
    end
```
Sources: [bindings/python/setup.py:14-37](), [bindings/python/setup.py:105-122]()

---

