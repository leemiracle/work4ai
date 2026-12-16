<!-- source: DeepWiki mcp.deepwiki.com · repo onnxsim/onnxsim · page 5 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnxsim/__init__.py](onnxsim/__init__.py)
- [onnxsim/cpp2py_export.cc](onnxsim/cpp2py_export.cc)
- [onnxsim/onnxsim.cpp](onnxsim/onnxsim.cpp)
- [onnxsim/onnxsim.h](onnxsim/onnxsim.h)

</details>



This page describes how the three runtime layers of onnxsim (Python, native C++ shared library, and WebAssembly binary) fit together, which source files belong to each layer, and how data flows end-to-end. It focuses on structural concerns: module boundaries, interface contracts, and data representation at each boundary.

- For a deep dive into the fixed-point simplification algorithm, see [Simplification Algorithm](#5.1).
- For details on the nanobind bridge and `ModelExecutor` lifecycle, see [Python-C++ Bridge](#5.2).
- For build instructions, see [Building from Source](#6).

---

## Runtime Layers

The codebase is organized into three independent runtime layers that share a single C++ core. Each layer targets a different deployment environment.

**Runtime Layer Summary**

| Layer | Entry Point | Deployment Target | Key Source Files |
|---|---|---|---|
| Python | `from onnxsim import simplify` | CPython interpreter | `onnxsim/__init__.py`, `onnxsim/onnx_simplifier.py`, `onnxsim/model_checking.py` |
| Native C++ | `onnxsim_bin` CLI | Native OS process | `onnxsim/bin/onnxsim_bin.cpp` |
| WebAssembly | Browser / Node.js | Emscripten runtime | `scripts/convertmodel/interface.cpp` |
| C++ Core (shared) | `Simplify()` / `SimplifyPath()` | Called by all three | `onnxsim/onnxsim.cpp`, `onnxsim/onnxsim.h` |
| Python–C++ bridge | `onnxsim_cpp2py_export` | Python only | `onnxsim/cpp2py_export.cc` |

Sources: [onnxsim/onnxsim.h:1-43](), [onnxsim/onnxsim.cpp:1-30](), [onnxsim/cpp2py_export.cc:1-108](), [onnxsim/__init__.py:1-16]()

---

## Layer Diagram

**Layer ownership of source files**

```mermaid
graph TD
    subgraph "Python Layer"
        INIT["onnxsim/__init__.py"]
        SIMP_PY["onnxsim/onnx_simplifier.py"]
        CHECK_PY["onnxsim/model_checking.py"]
        INFO_PY["onnxsim/model_info.py"]
        MAIN_PY["onnxsim/__main__.py"]
    end

    subgraph "Python-C++ Bridge"
        BRIDGE["onnxsim/cpp2py_export.cc\n(nanobind, NB_MODULE onnxsim_cpp2py_export)"]
    end

    subgraph "C++ Core"
        HEADER["onnxsim/onnxsim.h\nModelExecutor / Simplify / SimplifyPath"]
        IMPL["onnxsim/onnxsim.cpp\nSimplify() / SimplifyPath()\nCppModelExecutor / RunOp"]
        BIN["onnxsim/bin/onnxsim_bin.cpp\nmain()"]
        WASM["scripts/convertmodel/interface.cpp\nEmscripten bindings"]
    end

    subgraph "Third-Party C++"
        OPT["third_party/onnx-optimizer\nOptimizeFixed()"]
        ORT["ONNX Runtime\nOrt::Session"]
        ONNX_LIB["onnx\nModelProto / shape_inference"]
    end

    INIT --> SIMP_PY
    SIMP_PY --> BRIDGE
    BRIDGE --> HEADER
    HEADER --> IMPL
    BIN --> HEADER
    WASM --> HEADER
    IMPL --> OPT
    IMPL --> ORT
    IMPL --> ONNX_LIB
```

Sources: [onnxsim/onnxsim.h:1-43](), [onnxsim/onnxsim.cpp:437-532](), [onnxsim/cpp2py_export.cc:65-108](), [onnxsim/__init__.py:1-16]()

---

## C++ Core Public Interface

The entire simplification capability is exposed through two functions declared in `onnxsim/onnxsim.h`:

| Function | Input | Output | Used by |
|---|---|---|---|
| `Simplify()` | `onnx::ModelProto&`, options | `onnx::ModelProto` | Python bridge, CLI, WASM |
| `SimplifyPath()` | file paths + options | writes to disk | CLI (`onnxsim_bin`) |
| `InitEnv()` | — | — | called before first ORT use |

`SimplifyPath()` [onnxsim/onnxsim.cpp:534-545]() is a thin wrapper: it loads the model from disk using `onnx::optimization::loadModel`, calls `Simplify()`, and saves the result with `onnx::optimization::saveModel`.

The `ModelExecutor` struct [onnxsim/onnxsim.h:9-30]() is an abstract singleton used to dispatch inference calls during constant folding. It has two concrete implementations:

| Class | File | Used when |
|---|---|---|
| `CppModelExecutor` | `onnxsim/onnxsim.cpp` | Default; uses `Ort::Session` directly |
| `PyModelExecutor` | `onnxsim/cpp2py_export.cc` | Python layer; serializes via `py::bytes` and calls Python |

Sources: [onnxsim/onnxsim.h:9-43](), [onnxsim/onnxsim.cpp:194-233](), [onnxsim/cpp2py_export.cc:18-63]()

---

## Data Flow: Python API Path

**Data representation at each layer boundary**

```mermaid
flowchart LR
    A["onnx.ModelProto\n(Python object)"]
    B["bytes\n(serialized protobuf)"]
    C["onnx::ModelProto\n(C++ protobuf object)"]
    D["onnx::ModelProto\n(simplified, C++)"]
    E["std::string / py::bytes"]
    F["onnx.ModelProto\n(Python, simplified)"]
    G["bool (check result)"]

    A -->|"model_checking.py\nremove unused outputs"| A
    A -->|"model.SerializeToString()\n(onnx_simplifier.py)"| B
    B -->|"cpp2py_export.cc\nParseProtoFromBytes()"| C
    C -->|"Simplify()\nonnxsim.cpp"| D
    D -->|"result.SerializeToString()\n(cpp2py_export.cc)"| E
    E -->|"onnx.load_from_string()\n(onnxsim_cpp2py_export)"| F
    F -->|"model_checking.py\ncompare() N times"| G
```

Sources: [onnxsim/cpp2py_export.cc:70-84](), [onnxsim/onnxsim.cpp:486-532]()

---

## ModelExecutor Singleton and Python Override

When the `onnxsim` Python package is imported, `__init__.py` [onnxsim/__init__.py:7-8]() immediately constructs a `PyModelExecutor` instance and registers it as the active singleton via `_set_model_executor`. This replaces the default `CppModelExecutor` that is statically registered at C++ startup [onnxsim/onnxsim.cpp:230-233]().

**ModelExecutor selection at startup**

```mermaid
sequenceDiagram
    participant CPP as "onnxsim.cpp\n(static init)"
    participant PY as "__init__.py\n(import time)"
    participant BRIDGE as "cpp2py_export.cc\n(_set_model_executor)"
    participant CORE as "ModelExecutor::instance_"

    CPP->>CORE: "set_instance(CppModelExecutor)"
    PY->>BRIDGE: "_set_model_executor(PyModelExecutor())"
    BRIDGE->>CORE: "set_instance(PyModelExecutor)"
    Note over CORE: "PyModelExecutor now active;\nCppModelExecutor is replaced"
    PY->>BRIDGE: "atexit: _set_model_executor(None)"
    Note over CORE: "Released before nanobind teardown"
```

This design means:
- **CLI / WASM**: `CppModelExecutor` stays active; constant folding runs entirely inside C++ via `Ort::Session`.
- **Python API**: `PyModelExecutor` is active; inference calls cross back to Python (and subsequently back into ONNX Runtime through `onnx_simplifier.py`), allowing Python-side customization via the `model_executor` parameter.

Sources: [onnxsim/__init__.py:1-16](), [onnxsim/onnxsim.cpp:230-233](), [onnxsim/onnxsim.h:9-30](), [onnxsim/cpp2py_export.cc:100-103]()

---

## Key C++ Internal Functions

The following table maps the internal C++ functions in `onnxsim.cpp` to their roles:

| Function | Lines | Role |
|---|---|---|
| `Simplify()` | [onnxsim/onnxsim.cpp:486-532]() | Top-level entry; configures passes, builds fixed-point pipeline |
| `_FoldConstant()` | [onnxsim/onnxsim.cpp:414-435]() | One constant-folding pass over the graph |
| `_InferShapes()` | [onnxsim/onnxsim.cpp:407-412]() | Wraps `onnx::shape_inference::InferShapes` |
| `Optimize()` | [onnxsim/onnxsim.cpp:437-439]() | Calls `onnx::optimization::OptimizeFixed` |
| `FixedPointFn()` | [onnxsim/onnxsim.cpp:441-480]() | Generic fixed-point combinator used to compose the above |
| `GetConstantNodes()` | [onnxsim/onnxsim.cpp:373-405]() | Identifies nodes eligible for folding |
| `RunOp()` | [onnxsim/onnxsim.cpp:242-296]() | Runs a single node in isolation via `ModelExecutor::Run` |
| `RunOpAndAddInitializer()` | [onnxsim/onnxsim.cpp:298-304]() | Calls `RunOp` and injects outputs as initializers |
| `IsOfficialOp()` | [onnxsim/onnxsim.cpp:30-48]() | Guards against experimental/unsupported ops |
| `IsDeterministic()` | [onnxsim/onnxsim.cpp:50-62]() | Excludes random ops from folding |
| `IsQDQ()` | [onnxsim/onnxsim.cpp:64-69]() | Excludes quantize/dequantize ops from folding |
| `HasSubgraph()` | [onnxsim/onnxsim.cpp:306-314]() | Excludes nodes with subgraph attributes |
| `ProduceLargeTensor()` | [onnxsim/onnxsim.cpp:348-371]() | Excludes nodes that would produce oversized tensors |
| `SimplifyPath()` | [onnxsim/onnxsim.cpp:534-545]() | File-based wrapper around `Simplify()` |

For a detailed explanation of the algorithm built from these functions, see [Simplification Algorithm](#5.1).

---

## WASM Layer

The WebAssembly build replaces `onnxsim/bin/onnxsim_bin.cpp` and the Python bridge with `scripts/convertmodel/interface.cpp`, which provides Emscripten bindings over the same `Simplify()` / `SimplifyPath()` C++ core. In the WASM build, `CppModelExecutor` (backed by a bundled ONNX Runtime) remains the active executor throughout — there is no Python layer. The browser-facing interface (`worker.js`) communicates with the compiled `.wasm` module directly.

For more on the web interface, see [Web Interface](#4). For how the WASM binary is built, see [WebAssembly Build](#6.2).

---

## Configuration and Environment Variables

The `Config` struct [onnxsim/onnxsim.cpp:20-26]() is a file-scoped global that carries per-call settings into the simplification pipeline:

| Field | Default | Controlled by |
|---|---|---|
| `optimizer_passes` | all fuse/elimination passes | `skip_optimizers` parameter |
| `tensor_size_threshold` | `SIZE_MAX` | `tensor_size_threshold` parameter |

One environment variable affects runtime behavior:

| Variable | Effect | Default |
|---|---|---|
| `ONNXSIM_FIXED_POINT_ITERS` | Maximum iterations of the fixed-point loop | `50` |

Sources: [onnxsim/onnxsim.cpp:20-26](), [onnxsim/onnxsim.cpp:511-514]()

---

