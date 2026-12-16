<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · extra page Python Native Bindings and Wheels · fetched 2026-11-16 -->

# Python Native Bindings and Wheels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [cpp/bindings/python_bindings.cpp](cpp/bindings/python_bindings.cpp)
- [cpp/bindings/rust_bridge.cpp](cpp/bindings/rust_bridge.cpp)
- [python/VERSION](python/VERSION)
- [python/src/libghidra/known_languages.py](python/src/libghidra/known_languages.py)
- [python/src/libghidra/local.py](python/src/libghidra/local.py)

</details>



This page covers the implementation details of the Python native binding layer for `libghidra`. It details how the C++ offline backend (`LocalClient`) is exposed to Python via nanobind (`cpp/bindings/python_bindings.cpp`), how the Python wrapper layer (`python/src/libghidra/local.py`) translates native records into typed Python dataclasses, and how build scripts and CI pipelines construct ABI3-compliant binary wheels.

---

## 1. Native C++ Bindings (`python_bindings.cpp`)

The native extension `libghidra._libghidra` bridges the C++ SDK core directly to Python without relying on an external RPC server. Implemented using **nanobind**, `cpp/bindings/python_bindings.cpp` exposes data models, status types, and the offline `LocalClient` interface [cpp/bindings/python_bindings.cpp:1-22].

### Core Translation Functions

* **`unwrap(StatusOr<T>&& result)`**: Extracts a value from a C++ `StatusOr<T>` or throws a Python `ValueError` formatted with the error code and message if the operation failed [cpp/bindings/python_bindings.cpp:26-32].
* **`to_dict(...)` Overloads**: Converts C++ record structures (`FunctionRecord`, `SymbolRecord`, `DecompilationRecord`, `MemoryBlockRecord`, etc.) into native `nanobind::dict` objects for consumption by Python [cpp/bindings/python_bindings.cpp:38-223].

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["CppLocalClient"] -->|StatusOr<T>| B["unwrap()"]
        B -->|Success| C["to_dict()"]
        C -->|nanobind::dict| D["PythonRuntime"]
        B -->|Error| E["nb::value_error"]
    end
```
*Figure 1: Native C++ to Python conversion flow.*

Sources: `[cpp/bindings/python_bindings.cpp:1-223]()`

---

## 2. Python Local Wrapper (`local.py`)

The high-level Python interface for offline analysis is encapsulated in `python/src/libghidra/local.py`. It defines `LocalClient` and `LocalClientOptions`, offering an API equivalent to the network-based `GhidraClient` [python/src/libghidra/local.py:7-165].

### Key Components

* **`_require_native()`**: Validates that the `_libghidra` extension module is successfully imported. If missing, it raises an `ImportError` detailing the required CMake build invocation [python/src/libghidra/local.py:86-94].
* **`LocalClient`**: Wraps the native client instance, routing method calls and intercepting `ValueError` exceptions to raise structured `GhidraError` instances carrying proper `ErrorCode` values [python/src/libghidra/local.py:161-191].
* **Deserialization Helpers**: Functions such as `_to_function()`, `_to_symbol()`, and `_to_decompilation()` hydrate strongly-typed Python dataclasses from the raw dictionaries returned by `_libghidra` [python/src/libghidra/local.py:101-155].

```mermaid
graph TD
    subgraph "Code Entity Space"
        LA["LocalClient.open_program"] --> LB["_call()"]
        LB --> LC["_libghidra._LocalClient"]
        LC --> LD["_to_decompilation()"]
        LD --> LE["DecompilationRecord"]
    end
```
*Figure 2: Python wrapper invocation and mapping.*

Sources: `[python/src/libghidra/local.py:1-220]()`

---

## 3. Build Scripts and Packaging Pipeline

Native Python wheels containing the compiled `_libghidra` extension are produced via orchestrating build scripts (`build-python-native.py` and `build-wheels.py`) and standard Python build frontends (`.github/workflows/ci.yml`).

### Build Lifecycle

1. **Environment Configuration**: The build scripts locate the target Python interpreter, verify CMake availability, and resolve headers.
2. **CMake Integration**: CMake configures the SDK with `-DLIBGHIDRA_WITH_LOCAL=ON` and compiles `_libghidra` against nanobind.
3. **Artifact Staging**: The compiled `.pyd` or `.so` binary is placed directly inside the `python/src/libghidra/` package layout.
4. **Wheel Generation**: `python -m build python` packs the package into a standard wheel distribution.

Sources: `[.github/workflows/ci.yml:161-189](), [python/src/libghidra/local.py:62-66]()`

---

## 4. ABI3 Tagging and Stable ABI Integration

To avoid compiling separate binary wheels for every minor Python version, `libghidra` leverages **nanobind's stable ABI support** (ABI3).

* **Single Binary Artifact**: By compiling against the limited Python C API subset (`Py_LIMITED_API`), a single generated extension module binary functions across multiple Python versions (Python 3.12+).
* **Wheel Tag Repair**: Packaging tools tag the resulting wheel with an `abi3` specifier (e.g., `cp312-abi3-...` or generic platform tags), ensuring pip installs the prebuilt extension without triggering source compilation on end-user machines.

Sources: `[cpp/bindings/python_bindings.cpp:7-10]()`

---

