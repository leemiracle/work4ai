<!-- source: DeepWiki mcp.deepwiki.com · repo onnxsim/onnxsim · page 2 Python API · fetched 2026-11-17 -->

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnxsim/__init__.py](onnxsim/__init__.py)
- [onnxsim/__main__.py](onnxsim/__main__.py)
- [onnxsim/model_checking.py](onnxsim/model_checking.py)
- [onnxsim/onnx_simplifier.py](onnxsim/onnx_simplifier.py)

</details>



This page describes the public surface of the `onnxsim` Python package: what symbols are exported, what happens when the package is imported, and how the key entry points (`simplify` and `main`) are reached from user code. For a full parameter-by-parameter reference for `simplify()`, see [simplify() Function Reference](#2.1). For details on model validation logic, see [Model Validation and Output Comparison](#2.2). For the CLI interface, see [CLI Reference](#3).

---

## Package Exports

The package exposes two public symbols at the top level, both re-exported from `onnxsim/__init__.py`:

| Symbol | Origin | Description |
|---|---|---|
| `simplify` | `onnxsim.onnx_simplifier.simplify` | Simplifies an ONNX model; main user-facing API |
| `main` | `onnxsim.onnx_simplifier.main` | CLI entry point; also invoked by `python -m onnxsim` |
| `__version__` | `onnxsim.version.version` | Package version string |

[onnxsim/__init__.py:1-15]()

Typical usage:

```python
import onnx
from onnxsim import simplify

model = onnx.load("model.onnx")
simplified_model, check_ok = simplify(model)
```

---

## Import-Time Initialization

Importing `onnxsim` does more than re-export names. The package initializes the Python-C++ bridge as a side effect at import time.

**Diagram: Import-time initialization sequence**

```mermaid
sequenceDiagram
    participant U as "User code"
    participant INIT as "onnxsim/__init__.py"
    participant SIM as "onnxsim/onnx_simplifier.py"
    participant EXT as "onnxsim_cpp2py_export (C++)"

    U->>INIT: "import onnxsim"
    INIT->>SIM: "import simplify, main"
    INIT->>EXT: "import onnxsim_cpp2py_export"
    INIT->>SIM: "x = PyModelExecutor()"
    INIT->>EXT: "_set_model_executor(x)"
    Note over EXT: "C++ shared_ptr owns the instance"
    INIT->>INIT: "del x (Python ref dropped)"
    INIT->>INIT: "atexit.register(_set_model_executor(None))"
    U->>INIT: "...use simplify()..."
    U-->>INIT: "interpreter shutdown"
    INIT->>EXT: "_set_model_executor(None) [atexit]"
    Note over EXT: "C++ reference released before nanobind teardown"
```

Sources: [onnxsim/__init__.py:1-15]()

The key steps are:

1. **`PyModelExecutor` instantiation**: A single instance of `PyModelExecutor` is created. This class inherits from the C++ `ModelExecutor` abstract class and provides the ONNX Runtime inference backend used during constant folding.
2. **`_set_model_executor(x)`**: The instance is handed to the C++ layer via `onnxsim_cpp2py_export._set_model_executor`. After this call, the C++ side holds a `shared_ptr` to the object. The Python reference `x` is then deleted—the C++ `shared_ptr` keeps the object alive.
3. **`atexit` cleanup**: A handler is registered to call `_set_model_executor(None)` at interpreter shutdown. This releases the C++ `shared_ptr` before nanobind's module teardown runs, preventing "leaked instances/types" warnings.

For more on the `PyModelExecutor` and `ModelExecutor` abstract class, see [Python-C++ Bridge](#5.2).

---

## Module Layout

**Diagram: Python package module relationships**

```mermaid
graph TD
    PKG["onnxsim/__init__.py\n(package entry)"]
    SIMP["onnxsim/onnx_simplifier.py\nsimplify()\nmain()\nPyModelExecutor"]
    CHECK["onnxsim/model_checking.py\ncompare()"]
    INFO["onnxsim/model_info.py\nprint_simplifying_info()"]
    VER["onnxsim/version.py\nversion"]
    MAIN["onnxsim/__main__.py\n(python -m onnxsim)"]
    EXT["onnxsim_cpp2py_export\n(C++ extension .so/.pyd)"]

    PKG -->|"re-exports simplify, main"| SIMP
    PKG -->|"re-exports __version__"| VER
    SIMP -->|"model_checking.compare()"| CHECK
    SIMP -->|"model_info.print_simplifying_info()"| INFO
    SIMP -->|"C.simplify()\nC.simplify_path()\n_set_model_executor()"| EXT
    MAIN -->|"from . import main"| PKG
```

Sources: [onnxsim/__init__.py:1-15](), [onnxsim/onnx_simplifier.py:1-32](), [onnxsim/__main__.py:1-5]()

---

## `simplify()` Function

Defined in [onnxsim/onnx_simplifier.py:100-235](), `simplify()` is the primary entry point for model simplification. It accepts an `onnx.ModelProto` or a file path, runs the C++ simplification pipeline, optionally validates the result, and returns the simplified model along with a boolean indicating whether validation passed.

**Diagram: simplify() internal call flow**

```mermaid
flowchart TD
    A["simplify(model, ...)"]
    B["check_and_update_input_shapes()"]
    C["remove_unused_output()"]
    D["remove_initializer_from_input()"]
    E["model.SerializeToString()"]
    F["C.simplify(model_bytes, ...)"]
    G{"len(result) == 0?\n(>2GB)"}
    H["onnx.load_from_string()"]
    I["model_checking.compare()"]
    J["return (model_opt, check_ok)"]
    K["onnx.save(..., external_data=True)"]
    L["C.simplify_path(...)"]

    A --> B --> C --> D --> E --> F --> G
    G -->|"no"| H --> I --> J
    G -->|"yes (ValueError)"| K --> L --> I --> J
```

Sources: [onnxsim/onnx_simplifier.py:100-235]()

The function handles two code paths:

- **Normal path** (model ≤ 2 GB): serializes the `ModelProto` to bytes, calls `C.simplify()` (the C++ binding), deserializes the result, then runs `model_checking.compare()`.
- **Large model path** (model > 2 GB): falls back to saving the model with external data to a temporary directory, then calls `C.simplify_path()` which operates on file paths rather than in-memory bytes. This avoids the protobuf 2 GB serialization limit.

For the full parameter reference, see [simplify() Function Reference](#2.1).

---

## `PyModelExecutor` Class

Defined in [onnxsim/onnx_simplifier.py:238-266](), `PyModelExecutor` is a Python subclass of the C++ abstract base class `C.ModelExecutor` (bound via nanobind in `cpp2py_export.cc`).

Its sole method, `Run(model_str, inputs_str)`, is called by the C++ constant-folding loop when it needs to execute an isolated subgraph:

1. Deserializes the `model_str` bytes into an `onnx.ModelProto`.
2. Deserializes each element of `inputs_str` into an `onnx.TensorProto`, converts to `numpy` arrays.
3. Runs the model using `onnxruntime.InferenceSession` with `CPUExecutionProvider` and graph optimization disabled (`GraphOptimizationLevel(0)`).
4. Serializes output arrays back to `TensorProto` bytes and returns them.

This design lets the C++ core call back into Python/ONNX Runtime for inference without the C++ layer having a hard dependency on the Python ONNX Runtime package.

**Diagram: PyModelExecutor call direction during constant folding**

```mermaid
sequenceDiagram
    participant CPP as "C++ Simplify() loop\n(onnxsim.cpp)"
    participant BINDING as "cpp2py_export.cc\nPyModelExecutorTrampoline"
    participant PY as "PyModelExecutor.Run()\n(onnx_simplifier.py)"
    participant ORT as "onnxruntime.InferenceSession"

    CPP->>BINDING: "modelExecutor->Run(model_str, inputs_str)"
    BINDING->>PY: "Python virtual dispatch"
    PY->>PY: "ParseFromString (ModelProto)"
    PY->>PY: "ParseFromString (TensorProto x N)"
    PY->>ORT: "InferenceSession.run()"
    ORT-->>PY: "numpy arrays"
    PY->>PY: "numpy_helper.from_array().SerializeToString()"
    PY-->>BINDING: "List[bytes]"
    BINDING-->>CPP: "serialized TensorProto results"
```

Sources: [onnxsim/onnx_simplifier.py:238-266](), [onnxsim/__init__.py:7-9]()

---

## `main()` Function

Defined in [onnxsim/onnx_simplifier.py:269-536](), `main()` is the CLI entry point invoked either by the `onnxsim` script or by `python -m onnxsim`.

- `python -m onnxsim` → `onnxsim/__main__.py` → `from . import main` → `main()` [onnxsim/__main__.py:1-5]()
- The `onnxsim` console script (installed by `setup.py`) points directly to `onnxsim.onnx_simplifier:main`.

`main()` uses `argparse` to parse CLI arguments, then calls `simplify()` with the resulting options and saves the output with `onnx.save()`. For the full CLI argument reference, see [CLI Reference](#3).

---

## Supporting Modules

| Module | Key symbol | Role |
|---|---|---|
| `onnxsim/model_checking.py` | `compare(model_opt, model_ori, n_times, ...)` | Runs both models with random (or provided) inputs `n_times` and checks `np.allclose` on all outputs |
| `onnxsim/model_info.py` | `print_simplifying_info(model, model_opt)` | Prints a before/after table of op counts and model size |
| `onnxsim/version.py` | `version` | Version string, resolved from git tags or `ONNXSIM_RELEASE` env var at build time |

Sources: [onnxsim/model_checking.py:15-185](), [onnxsim/onnx_simplifier.py:29-31]()

---

