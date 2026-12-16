# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [imgs/comparison.png](imgs/comparison.png)
- [imgs/complicated_reshape.png](imgs/complicated_reshape.png)
- [imgs/simple_reshape.png](imgs/simple_reshape.png)

</details>



This page describes what onnxsim is, the problem it solves, the three surfaces through which users interact with it, and how those surfaces relate to the underlying implementation. For detailed usage instructions, see [Getting Started](#1.1). For the full API reference, see [Python API](#2). For architectural internals, see [Architecture](#5).

---

## What onnxsim Does

ONNX models exported from training frameworks (e.g., PyTorch) frequently contain redundant computation. Operations whose inputs are entirely constant at export time are emitted as explicit graph nodes rather than being folded into constant tensors. Shape-manipulation subgraphs that could be expressed as a single `Reshape` node instead appear as sequences of `Shape`, `Gather`, `Unsqueeze`, `Concat`, and `Reshape` nodes.

onnxsim eliminates this redundancy through two complementary mechanisms:

| Mechanism | Description |
|---|---|
| **Constant folding** | Executes nodes whose inputs are all constants using ONNX Runtime; replaces the node and its inputs with a single initializer. |
| **Optimizer passes** | Applies graph-level rewrites from `onnx-optimizer` (e.g., eliminating identity nodes, fusing operations, removing dead subgraphs). |

These two steps are interleaved in a fixed-point loop — repeated until the graph stops changing — implemented in `Simplify()` in [onnxsim/onnxsim.cpp]().

**Motivating example** (from [README.md:13-39]()):

A PyTorch model containing only `x.view(...)` with a static input shape exports to a graph with many intermediate shape-extraction nodes. After simplification, the same computation is expressed as a single `Reshape` node with a constant shape operand.

---

## Three User-Facing Surfaces

**Entry point map:**

```mermaid
graph TD
    subgraph "User Entry Points"
        PY["Python API\n'from onnxsim import simplify'"]
        CLI["CLI\n'onnxsim input.onnx output.onnx'"]
        WEB["Web App\nonnxsim.github.io/onnxsim"]
    end

    subgraph "Python Layer"
        INIT["onnxsim/__init__.py"]
        SIMP_PY["onnxsim/onnx_simplifier.py\nsimplify()"]
    end

    subgraph "C++ Core"
        CORE["onnxsim/onnxsim.cpp\nSimplify() / SimplifyPath()"]
        BIN["onnxsim/bin/onnxsim_bin.cpp\nmain()"]
        WASM_IF["scripts/convertmodel/interface.cpp\nEmscripten bindings"]
    end

    subgraph "Bridge"
        BINDING["onnxsim/cpp2py_export.cc\nnanobind module"]
    end

    PY --> INIT --> SIMP_PY --> BINDING --> CORE
    CLI --> BIN --> CORE
    WEB --> WASM_IF --> CORE
```

Sources: [README.md](), [onnxsim/onnx_simplifier.py](), [onnxsim/__init__.py](), [onnxsim/onnxsim.cpp](), [onnxsim/bin/onnxsim_bin.cpp](), [scripts/convertmodel/interface.cpp](), [onnxsim/cpp2py_export.cc]()

### Python API

Installed via `pip install onnxsim`. The primary entry point is `simplify()`, exported from `onnxsim/__init__.py` and implemented in `onnxsim/onnx_simplifier.py`.

```python
import onnx
from onnxsim import simplify

model = onnx.load(filename)
model_simp, check = simplify(model)
assert check, "Simplified ONNX model could not be validated"
```

`simplify()` returns a `(ModelProto, bool)` tuple. The boolean indicates whether the simplified model's outputs were verified to match the original on random inputs. See [simplify() Function Reference](#2.1).

### CLI

After installation, the `onnxsim` command is available directly:

```
onnxsim input_onnx_model output_onnx_model
```

The CLI binary entry point is `main()` in [onnxsim/bin/onnxsim_bin.cpp](). It parses arguments, calls `Simplify()` or `SimplifyPath()` from the C++ core, and writes the result. See [CLI Reference](#3).

### Web App

Available at `onnxsim.github.io/onnxsim`. Runs entirely in the browser using a WebAssembly build of the same C++ core. No data is transmitted to any server. The WASM interface is defined in [scripts/convertmodel/interface.cpp]() and compiled with Emscripten. See [Web Interface](#4).

---

## Simplification Pipeline (High Level)

The following diagram traces an ONNX model from user input through the fixed-point loop and back.

**Data flow through the simplification pipeline:**

```mermaid
flowchart LR
    IN["onnx.ModelProto\nor file path"]
    SIMP_FUNC["onnx_simplifier.py\nsimplify()"]
    PRE["preprocessed\nModelProto"]
    BINDING["cpp2py_export.cc\nsimplify() binding"]
    CPP_IN["onnx::ModelProto (C++)"]

    IN --> SIMP_FUNC
    SIMP_FUNC -->|"remove unused outputs\ncheck input shapes"| PRE
    PRE -->|"serialize to bytes"| BINDING
    BINDING -->|"ParseFromArray"| CPP_IN

    subgraph LOOP["Simplify() fixed-point loop (max 50 iterations)"]
        direction TB
        OPT_SHAPE["OptAndShape\n- InferShapes\n- Optimize (onnxoptimizer passes)"]
        FOLD["FoldConstant\n- GetConstantNodes\n- RunOp via ORT\n- inject as initializers"]
        CONV{"converged?\n(protobuf equality)"}
        OPT_SHAPE --> FOLD --> CONV
        CONV -->|"no"| OPT_SHAPE
    end

    CPP_IN --> LOOP
    CONV -->|"yes"| CPP_OUT["simplified onnx::ModelProto"]
    CPP_OUT -->|"SerializeToString"| PY_OUT["py::bytes"]
    PY_OUT --> CHECK["model_checking.py\ncompare outputs on random inputs"]
    CHECK --> RESULT["(simplified ModelProto, bool)"]
```

Sources: [onnxsim/onnxsim.cpp](), [onnxsim/onnx_simplifier.py](), [onnxsim/cpp2py_export.cc](), [onnxsim/model_checking.py]()

---

## Key Source Files

The table below maps functional roles to source files.

| Role | File |
|---|---|
| Python `simplify()` entry point | `onnxsim/onnx_simplifier.py` |
| Package export and lifecycle | `onnxsim/__init__.py` |
| Output validation (random inputs) | `onnxsim/model_checking.py` |
| Before/after statistics | `onnxsim/model_info.py` |
| `python -m onnxsim` dispatch | `onnxsim/__main__.py` |
| Python–C++ nanobind bridge | `onnxsim/cpp2py_export.cc` |
| C++ simplification core | `onnxsim/onnxsim.cpp` |
| CLI binary `main()` | `onnxsim/bin/onnxsim_bin.cpp` |
| WebAssembly Emscripten bindings | `scripts/convertmodel/interface.cpp` |
| Optimizer passes (submodule) | `third_party/onnx-optimizer` |

Sources: [README.md](), [onnxsim/onnxsim.cpp](), [onnxsim/cpp2py_export.cc](), [onnxsim/bin/onnxsim_bin.cpp](), [scripts/convertmodel/interface.cpp]()

---

## Runtime Layers

The codebase compiles into three distinct runtime artifacts depending on the target platform.

```mermaid
graph TD
    subgraph "Source"
        SRC_CPP["onnxsim/onnxsim.cpp\nonnxsim/cpp2py_export.cc\nonnxsim/bin/onnxsim_bin.cpp"]
        SRC_WASM["scripts/convertmodel/interface.cpp"]
        THIRD["third_party/onnx-optimizer"]
    end

    subgraph "Native Python Build (setup.py + CMakeLists.txt)"
        PY_EXT["onnxsim_cpp2py_export.so/.pyd\n(nanobind extension)"]
        CLI_BIN["onnxsim CLI binary"]
    end

    subgraph "WASM Build (build_wasm.sh + emcmake)"
        WASM_OUT["onnxsim.js + onnxsim.wasm"]
    end

    SRC_CPP --> PY_EXT
    SRC_CPP --> CLI_BIN
    SRC_CPP --> WASM_OUT
    SRC_WASM --> WASM_OUT
    THIRD --> PY_EXT
    THIRD --> CLI_BIN
    THIRD --> WASM_OUT
```

For build instructions, see [Building from Source](#6).

Sources: [README.md](), [onnxsim/cpp2py_export.cc](), [onnxsim/bin/onnxsim_bin.cpp](), [scripts/convertmodel/interface.cpp]()

---

## Downstream Integrations

The following projects use onnxsim as part of their ONNX export or conversion workflows ([README.md:98-104]()):

| Project | Organization |
|---|---|
| MXNet | Apache |
| MMDetection | OpenMMLab |
| YOLOv5 | Ultralytics |
| ncnn | Tencent |

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [onnxsim/__main__.py](onnxsim/__main__.py)
- [requirements.txt](requirements.txt)

</details>



This page covers the three ways to use ONNX Simplifier immediately: the **Python API**, the **command-line tool**, and the **browser-based web app**. No architecture or internal details are discussed here. For a conceptual overview of what onnxsim does, see [Overview](#1). For full `simplify()` parameter documentation, see [simplify() Function Reference](#2.1). For CLI flags, see [CLI Reference](#3).

---

## Installation

Install via pip. Python 3.8+ is supported.

```
pip3 install -U pip && pip3 install onnxsim
```

The package pulls in the following runtime dependencies ([requirements.txt:1-6]()):

| Dependency | Minimum Version |
|---|---|
| `onnx` | (latest) |
| `onnxoptimizer` | 0.2.5 |
| `onnxruntime` | 1.6.0 |
| `protobuf` | 3.7.0 |
| `rich` | any except 12.1.0 |

The `pip install` step compiles and links a native C++ extension (`onnxsim_cpp2py_export.so`/`.pyd`) that contains the core simplification logic. On supported platforms a pre-built wheel is downloaded automatically; no compiler is needed.

Sources: [requirements.txt:1-6](), [README.md:53-55]()

---

## Python API — Minimal Usage

The single function exported for direct use is `simplify`, importable from the top-level `onnxsim` package.

```python
import onnx
from onnxsim import simplify

model = onnx.load("model.onnx")
model_simp, check = simplify(model)

assert check, "Simplified ONNX model could not be validated"

onnx.save(model_simp, "model_simplified.onnx")
```

**What each step does:**

| Step | Code | Effect |
|---|---|---|
| Load | `onnx.load(filename)` | Reads the ONNX protobuf into an `onnx.ModelProto` object |
| Simplify | `simplify(model)` | Runs constant folding + optimizer passes; returns `(ModelProto, bool)` |
| Validate | `assert check` | Confirms simplified outputs numerically match the original |
| Save | `onnx.save(model_simp, ...)` | Writes the simplified model back to disk |

The `check` boolean is `False` if the output comparison failed. `simplify()` is defined in [onnxsim/onnx_simplifier.py]().

**Diagram: Python API call flow**

```mermaid
flowchart LR
    user["User code"]
    load["onnx.load()"]
    simp["onnxsim.simplify()"]
    binding["onnxsim_cpp2py_export\n(C++ extension)"]
    result["(ModelProto, bool)"]
    save["onnx.save()"]

    user --> load --> simp --> binding --> result --> save
```

Sources: [README.md:79-94](), [onnxsim/__main__.py:1-5]()

---

## Command-Line Interface

After installing the package, the `onnxsim` entry point is available on `PATH`.

**Basic invocation:**

```
onnxsim input_model.onnx output_model.onnx
```

**Show all options:**

```
onnxsim -h
```

The CLI dispatches through [onnxsim/__main__.py:1-5](), which calls `main()` imported from the `onnxsim` package. `main()` parses arguments and invokes the same C++ `Simplify()` function used by the Python API.

**Diagram: CLI dispatch path**

```mermaid
flowchart LR
    shell["\"onnxsim input.onnx output.onnx\"\n(shell)"]
    main_py["onnxsim/__main__.py\nmain()"]
    simp_py["onnxsim/onnx_simplifier.py\nsimplify()"]
    cpp["onnxsim_cpp2py_export\nSimplify() / SimplifyPath()"]
    out["output .onnx file"]

    shell --> main_py --> simp_py --> cpp --> out
```

Sources: [README.md:59-67](), [onnxsim/__main__.py:1-5]()

---

## Web App — No Installation Required

For one-off use or quick inspection, a browser-based version is available at `onnxsim.github.io/onnxsim`. It requires no installation and no server: the model never leaves the browser. The tool runs the same C++ simplification core compiled to WebAssembly.

**Capabilities available in the web app:**

| Mode | Description |
|---|---|
| Simplify | Full constant folding + optimizer passes (default) |
| Optimize | Optimizer passes only, no constant folding |
| Optimize Fixed | Optimizer passes with a fixed iteration count |

For details on how the web app is built and deployed, see [Web Interface](#4).

Sources: [README.md:47-48]()

---

## Choosing the Right Entry Point

```mermaid
flowchart TD
    q1{"Do you want to\nintegrate into a script?"}
    q2{"Is installation\nacceptable?"}
    py["Python API\nfrom onnxsim import simplify"]
    cli["CLI\nonnxsim input.onnx output.onnx"]
    web["Web App\nonnxsim.github.io/onnxsim"]

    q1 -->|"Yes"| py
    q1 -->|"No"| q2
    q2 -->|"Yes"| cli
    q2 -->|"No"| web
```

Sources: [README.md:47-67]()

---

# Page: Python API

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

# Page: simplify() Function Reference

# simplify() Function Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnxsim/model_checking.py](onnxsim/model_checking.py)
- [onnxsim/onnx_simplifier.py](onnxsim/onnx_simplifier.py)
- [tests/test_python_api.py](tests/test_python_api.py)

</details>



This page is a parameter-by-parameter reference for the `simplify()` function, which is the primary Python API entry point for ONNX model simplification. It covers all parameters, return values, common call patterns, and edge cases such as dynamic batch sizes, unused outputs, and models exceeding 2 GB.

For a conceptual description of the simplification algorithm (the fixed-point constant folding loop, optimizer passes, and shape inference), see [Architecture > Simplification Algorithm](#5.1). For how output validation works after simplification, see [Model Validation and Output Comparison](#2.2).

---

## Function Signature

Defined in [onnxsim/onnx_simplifier.py:100-119]().

```python
def simplify(
    model: Union[str, onnx.ModelProto],
    check_n: int = 0,
    perform_optimization: bool = True,
    skip_fuse_bn: bool = False,
    overwrite_input_shapes=None,
    test_input_shapes=None,
    skipped_optimizers: Optional[List[str]] = None,
    skip_constant_folding=False,
    skip_shape_inference=False,
    input_data=None,
    dynamic_input_shape: bool = False,
    custom_lib: Optional[str] = None,
    include_subgraph: bool = False,
    unused_output: Optional[Sequence[str]] = None,
    tensor_size_threshold: str = DEFAULT_TENSOR_SIZE_THRESHOLDHOLD,
    mutable_initializer: bool = False,
    *,
    input_shapes=None,
) -> Tuple[onnx.ModelProto, bool]:
```

**Return value:** `(simplified_model, check_ok)` where `simplified_model` is an `onnx.ModelProto` and `check_ok` is a `bool` indicating whether output validation passed (or `True` if `check_n=0`).

Sources: [onnxsim/onnx_simplifier.py:100-119]()

---

## Call Flow

The diagram below maps the execution path from `simplify()` through preprocessing, the C++ core, and optional validation.

**Diagram: simplify() Execution Flow**

```mermaid
flowchart TD
    A["simplify(model, ...)"]
    B["resolve deprecated args\n(input_shapes → overwrite_input_shapes + test_input_shapes)"]
    C["load model if str\nonnx.load(model)"]
    D["overwrite_input_shapes:\ncheck_and_update_input_shapes()"]
    E["remove_unused_output()\nif unused_output is not None"]
    F["remove_initializer_from_input()\nif not mutable_initializer and ir_version >= 4"]
    G["parse_size(tensor_size_threshold)"]
    H["model.SerializeToString()"]
    I["C.simplify(model_bytes, skipped_optimizers,\n not skip_constant_folding,\n not skip_shape_inference,\n tensor_size_threshold)"]
    J{"len(model_opt_bytes) == 0\nor ValidationError?"}
    K["model_checking.compare(model_opt, model,\n check_n, test_input_shapes,\n input_data, custom_lib)"]
    L["large model path:\nC.simplify_path() via temp dir"]
    M["return (model_opt, check_ok)"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J
    J -->|"no (normal path)"| K --> M
    J -->|"yes (>2GB)"| L --> K --> M
```

Sources: [onnxsim/onnx_simplifier.py:140-235]()

---

## Parameters

### `model`

| Property | Value |
|---|---|
| Type | `Union[str, onnx.ModelProto]` |
| Required | Yes |

Accepts either a filesystem path to an `.onnx` file or an already-loaded `onnx.ModelProto` object. If a string path is given, the function calls `onnx.load(model)` internally before processing. Passing a path is preferred for models larger than 2 GB, since the function has a separate large-model code path that routes through `C.simplify_path()` via a temporary directory.

Sources: [onnxsim/onnx_simplifier.py:165-166](), [onnxsim/onnx_simplifier.py:215-234]()

---

### `check_n`

| Property | Value |
|---|---|
| Type | `int` |
| Default | `0` |

Number of random-input inference passes used to validate that the simplified model produces outputs numerically equivalent to the original. Setting `check_n=0` skips validation entirely and always returns `check_ok=True`. Setting `check_n=3` (used throughout the test suite) runs three independent inference comparisons.

Each check generates a fresh random input via `model_checking.compare()` → `generate_rand_input()`. Outputs are compared with `np.allclose(rtol=1e-4, atol=1e-5)`.

Sources: [onnxsim/onnx_simplifier.py:199-233](), [onnxsim/model_checking.py:162-184](), [tests/test_python_api.py:35]()

---

### `perform_optimization`

| Property | Value |
|---|---|
| Type | `bool` |
| Default | `True` |

Controls whether onnx-optimizer passes are applied. Setting this to `False` is equivalent to passing `skipped_optimizers=None` (skip all optimizers). The constant folding step is controlled separately by `skip_constant_folding`.

```python
# Disable all optimizer passes, keep constant folding:
sim_model, ok = simplify(model, perform_optimization=False)
```

Sources: [onnxsim/onnx_simplifier.py:157-161]()

---

### `skip_fuse_bn`

| Property | Value |
|---|---|
| Type | `bool` |
| Default | `False` |

If `True`, appends `"fuse_bn_into_conv"` to `skipped_optimizers`. This is a targeted escape hatch for models where batch norm fusion causes numerical issues. Prefer `skipped_optimizers` for more granular control.

Sources: [onnxsim/onnx_simplifier.py:163-164]()

---

### `overwrite_input_shapes`

| Property | Value |
|---|---|
| Type | `Optional[Dict[Optional[str], List[int]]]` |
| Default | `None` |

Overwrites the shape annotations on the model's input tensors before simplification. This is used when the original model has dynamic dimensions (e.g., symbolic batch size) and the simplifier needs a concrete shape to propagate through the graph.

- Dict key: input tensor name, or `None` if the model has exactly one input.
- Dict value: list of integer dimension sizes.

The shape overwrite is applied directly to the `ModelProto` before serialization to C++. It does **not** affect what shapes are used during validation; use `test_input_shapes` for that.

```python
sim_model, ok = simplify(
    model,
    overwrite_input_shapes={"input": [1, 3, 224, 224]},
)
```

Sources: [onnxsim/onnx_simplifier.py:167-178]()

---

### `test_input_shapes`

| Property | Value |
|---|---|
| Type | `Optional[Dict[Optional[str], List[int]]]` |
| Default | `None` |

The shapes used when generating random inputs for the `check_n` validation pass. Does not affect the simplification itself — only the checking step. Useful when the model retains a dynamic batch dimension after simplification.

Same dict format as `overwrite_input_shapes`.

```python
# Model has dynamic batch dim; overwrite for simplification,
# and supply test shapes for validation:
sim_model, ok = simplify(
    model,
    check_n=3,
    overwrite_input_shapes={"input": [1, 3, 224, 224]},
    test_input_shapes={"input": [2, 3, 224, 224]},
)
```

See [tests/test_python_api.py:105-124]() for the `test_dynamic_batch_size` test.

Sources: [onnxsim/onnx_simplifier.py:170-172](), [onnxsim/model_checking.py:100-129]()

---

### `skipped_optimizers`

| Property | Value |
|---|---|
| Type | `Optional[List[str]]` |
| Default | `None` (all optimizers run when `perform_optimization=True`) |

List of onnx-optimizer pass names to skip. When `perform_optimization=True` and this is `None`, all available passes are applied. When `perform_optimization=False`, this is set to `None` (skip all). To skip a specific pass by name, provide a list:

```python
sim_model, ok = simplify(
    model,
    skipped_optimizers=["fuse_bn_into_conv", "fuse_pad_into_pool"],
)
```

Sources: [onnxsim/onnx_simplifier.py:157-164](), [onnxsim/onnx_simplifier.py:199-205]()

---

### `skip_constant_folding`

| Property | Value |
|---|---|
| Type | `bool` |
| Default | `False` |

If `True`, the C++ constant folding loop is disabled. Shape inference and optimizer passes still run (unless also disabled). The value is negated before being passed to `C.simplify()` as the `fold_constant` argument.

Sources: [onnxsim/onnx_simplifier.py:199-205]()

---

### `skip_shape_inference`

| Property | Value |
|---|---|
| Type | `bool` |
| Default | `False` |

If `True`, skips ONNX shape inference within the C++ simplification loop. Useful when shape inference crashes or produces incorrect results for certain custom or non-standard ops.

Sources: [onnxsim/onnx_simplifier.py:199-205]()

---

### `input_data`

| Property | Value |
|---|---|
| Type | `Optional[Dict[str, np.ndarray]]` |
| Default | `None` |

Custom input tensors to use instead of randomly generated inputs during the `check_n` validation pass. Dict keys are input tensor names; values are NumPy arrays. Has no effect if `check_n=0`.

Sources: [onnxsim/onnx_simplifier.py:209-211](), [onnxsim/model_checking.py:164-167]()

---

### `dynamic_input_shape`

| Property | Value |
|---|---|
| Type | `bool` |
| Default | `False` |
| Status | **Deprecated** |

Emits a deprecation warning if set to `True`. Dynamic input shapes are handled natively in the current version; this flag has no functional effect.

Sources: [onnxsim/onnx_simplifier.py:140-146]()

---

### `custom_lib`

| Property | Value |
|---|---|
| Type | `Optional[str]` |
| Default | `None` |

Path to a shared library implementing ONNX Runtime custom operators. Passed through to `model_checking.compare()`, which registers the library with `rt.SessionOptions.register_custom_ops_library()`. Only relevant if the model uses custom ops and `check_n > 0`.

Sources: [onnxsim/onnx_simplifier.py:209-211](), [onnxsim/model_checking.py:137-141]()

---

### `include_subgraph`

| Property | Value |
|---|---|
| Type | `bool` |
| Default | `False` |

**Experimental.** When `True`, the simplifier attempts to apply simplification to subgraphs embedded in nodes such as `If`, `Loop`, and `Scan`, in addition to the main graph. The CLI warns that this feature is not fully supported in v0.4. See [tests/test_python_api.py:80-101]() for the `test_exprimental_simplify_subgraph` test.

Sources: [onnxsim/onnx_simplifier.py:113]()

---

### `unused_output`

| Property | Value |
|---|---|
| Type | `Optional[Sequence[str]]` |
| Default | `None` |

List of output tensor names to remove from the model before simplification. Nodes that exclusively produce these removed outputs become unreachable and are pruned. The names must exactly match entries in `model.graph.output`; an unrecognized name raises a `RuntimeError`.

```python
sim_model, ok = simplify(
    model,
    unused_output=["output1", "output2"],
)
```

Implemented by `remove_unused_output()` at [onnxsim/onnx_simplifier.py:44-57]().

Sources: [onnxsim/onnx_simplifier.py:179-180](), [tests/test_python_api.py:180-214]()

---

### `tensor_size_threshold`

| Property | Value |
|---|---|
| Type | `str` |
| Default | `'1.5GB'` |

A human-readable size string (e.g. `'1KB'`, `'100MB'`, `'1.5GB'`) that caps the output tensor size for constant folding. Ops like `Tile` and `ConstantOfShape` can produce very large output tensors; this parameter prevents the model from ballooning after folding. The string is parsed by the internal `parse_size()` helper at [onnxsim/onnx_simplifier.py:185-191]().

**Constraint:** Must be less than 2 GB (the protobuf serialization limit). Values at or above 2 GB raise a `ValueError`.

```python
# Skip folding of any op that would produce a tensor larger than 1MB:
sim_model, ok = simplify(model, tensor_size_threshold="1MB")
```

Recognized unit suffixes (case-insensitive): `B`, `KB`, `MB`, `GB`, `TB`.

Sources: [onnxsim/onnx_simplifier.py:97](), [onnxsim/onnx_simplifier.py:185-195]()

---

### `mutable_initializer`

| Property | Value |
|---|---|
| Type | `bool` |
| Default | `False` |

By default (`False`), the function calls `remove_initializer_from_input()` to strip any graph inputs that are also initializers (a common artifact of older PyTorch exports). This enables optimizations such as `fuse_bn_into_conv` that require weight tensors to be immutable. Set to `True` to preserve the original input list.

Sources: [onnxsim/onnx_simplifier.py:181-182](), [onnxsim/onnx_simplifier.py:60-65]()

---

### `input_shapes` *(keyword-only, deprecated)*

| Property | Value |
|---|---|
| Type | `Optional[Dict[Optional[str], List[int]]]` |
| Default | `None` |
| Status | **Deprecated** |

Emits a deprecation warning. Equivalent to setting both `overwrite_input_shapes` and `test_input_shapes` to the same value. Use those two separate parameters instead.

Sources: [onnxsim/onnx_simplifier.py:147-155]()

---

## Parameter Summary Table

| Parameter | Type | Default | Notes |
|---|---|---|---|
| `model` | `str` or `ModelProto` | — | Required |
| `check_n` | `int` | `0` | 0 = skip validation |
| `perform_optimization` | `bool` | `True` | Enables optimizer passes |
| `skip_fuse_bn` | `bool` | `False` | Shorthand for skipping `fuse_bn_into_conv` |
| `overwrite_input_shapes` | `dict` | `None` | Overwrites model input shapes before simplification |
| `test_input_shapes` | `dict` | `None` | Shapes for validation random inputs only |
| `skipped_optimizers` | `List[str]` | `None` | Named passes to skip |
| `skip_constant_folding` | `bool` | `False` | Disables constant folding in C++ core |
| `skip_shape_inference` | `bool` | `False` | Disables ONNX shape inference |
| `input_data` | `dict` | `None` | Custom numpy arrays for validation |
| `dynamic_input_shape` | `bool` | `False` | **Deprecated**, no effect |
| `custom_lib` | `str` | `None` | Path to custom-op shared library |
| `include_subgraph` | `bool` | `False` | Experimental subgraph simplification |
| `unused_output` | `Sequence[str]` | `None` | Output names to remove before simplification |
| `tensor_size_threshold` | `str` | `'1.5GB'` | Max folded tensor size, e.g. `'1MB'` |
| `mutable_initializer` | `bool` | `False` | Preserve initializers-as-inputs |
| `input_shapes` | `dict` | `None` | **Deprecated**, use `overwrite_input_shapes` + `test_input_shapes` |

---

## Parameter Relationships

**Diagram: Parameter Interaction Map**

```mermaid
flowchart TD
    PM["perform_optimization=False"]
    SO["skipped_optimizers=None\n(skip all passes)"]
    SFB["skip_fuse_bn=True"]
    APPEND["append 'fuse_bn_into_conv'\nto skipped_optimizers"]
    OIS["overwrite_input_shapes"]
    TIS["test_input_shapes"]
    IS["input_shapes (deprecated)"]
    BOTH["sets both overwrite_input_shapes\nand test_input_shapes"]
    CPPSIMP["C.simplify()\nor C.simplify_path()"]
    MCK["model_checking.compare()"]
    CN["check_n > 0"]

    PM -->|"forces"| SO
    SFB --> APPEND
    IS -->|"deprecated alias"| BOTH
    BOTH --> OIS
    BOTH --> TIS
    OIS -->|"written into ModelProto\nbefore C.simplify()"| CPPSIMP
    TIS -->|"used only during"| MCK
    CN -->|"triggers"| MCK
    CPPSIMP --> MCK
```

Sources: [onnxsim/onnx_simplifier.py:140-235]()

---

## Return Value

`Tuple[onnx.ModelProto, bool]`

- **`ModelProto`** — the simplified model. Always returned even if `check_ok` is `False`.
- **`bool`** — `True` if validation passed (or was skipped with `check_n=0`); `False` if any inference comparison failed.

Callers should check the boolean before deploying the simplified model. The model is still returned on failure to allow inspection of what changed.

Sources: [onnxsim/onnx_simplifier.py:119](), [onnxsim/onnx_simplifier.py:234-235]()

---

## Common Call Patterns

### Minimal — no validation

```python
import onnx
from onnxsim import simplify

model = onnx.load("model.onnx")
sim_model, check_ok = simplify(model)
onnx.save(sim_model, "model_sim.onnx")
```

### With output validation

```python
sim_model, check_ok = simplify(model, check_n=3)
assert check_ok, "Simplified model outputs differ from original"
```

### From file path (recommended for large models)

```python
sim_model, check_ok = simplify("model.onnx", check_n=3)
```

### Dynamic batch size

The model is exported with a symbolic batch dimension. `overwrite_input_shapes` pins it for simplification; `test_input_shapes` controls the validation input size.

```python
sim_model, check_ok = simplify(
    model,
    check_n=3,
    overwrite_input_shapes={"input": [1, 3, 224, 224]},
    test_input_shapes={"input": [2, 3, 224, 224]},
)
```

See [tests/test_python_api.py:105-124]() for this pattern.

### Removing unused outputs

```python
sim_model, check_ok = simplify(
    model,
    unused_output=["aux_output", "debug_output"],
)
```

See [tests/test_python_api.py:180-214]() for this pattern.

### Limiting folded tensor size

```python
# Prevent Tile/ConstantOfShape from expanding the model:
sim_model, check_ok = simplify(model, tensor_size_threshold="1MB")
```

### Skipping all optimizer passes (constant folding only)

```python
sim_model, check_ok = simplify(model, perform_optimization=False)
```

---

## Large Model Handling (> 2 GB)

ONNX's protobuf serialization limit is 2 GB. When the model serialized size exceeds this, `C.simplify()` returns an empty byte string and a `ValueError` or `ValidationError` is raised. The function transparently falls back to a file-based path:

1. Saves the model to a temporary directory with `save_as_external_data=True`.
2. Calls `C.simplify_path()` with the on-disk path.
3. Loads the simplified model back from disk.

This fallback is transparent to the caller. Passing a file path string as `model` is slightly more efficient for these cases since the initial `onnx.load()` avoids loading all weights into memory.

See [onnxsim/onnx_simplifier.py:212-234]() and [tests/test_python_api.py:240-267]() for the large model test.

Sources: [onnxsim/onnx_simplifier.py:197-234]()

---

## Data Flow: Python Boundary

**Diagram: Python-to-C++ Serialization Boundary**

```mermaid
sequenceDiagram
    participant "simplify()" as PY
    participant "model.SerializeToString()" as SER
    participant "C.simplify()" as CPP
    participant "onnx.load_from_string()" as DESER
    participant "model_checking.compare()" as CHK

    PY ->> SER: "ModelProto → bytes"
    SER ->> CPP: "bytes (skipped_optimizers, fold_constant, infer_shapes, tensor_size_threshold)"
    CPP -->> DESER: "simplified bytes"
    DESER -->> PY: "ModelProto (model_opt)"
    PY ->> CHK: "(model_opt, model_ori, check_n, test_input_shapes, input_data, custom_lib)"
    CHK -->> PY: "bool (check_ok)"
```

The entire model is serialized to bytes at the Python boundary on each call. For the C++ binding details, see [Python-C++ Bridge](#5.2).

Sources: [onnxsim/onnx_simplifier.py:197-211]()

---

# Page: Model Validation and Output Comparison

# Model Validation and Output Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnxsim/model_checking.py](onnxsim/model_checking.py)
- [onnxsim/model_info.py](onnxsim/model_info.py)
- [onnxsim/onnx_simplifier.py](onnxsim/onnx_simplifier.py)

</details>



This page covers how onnxsim validates that a simplified model is numerically equivalent to the original, and how it reports before/after statistics. The validation step is optional (controlled by `check_n`) and runs entirely in Python after the C++ simplification core returns.

For details on the C++ simplification algorithm itself, see [5.1](#5.1). For the full `simplify()` parameter reference including `check_n`, see [2.1](#2.1).

---

## Where Validation Fits in the Pipeline

After the C++ core returns a simplified model proto, `simplify()` in [onnxsim/onnx_simplifier.py:197-235]() calls `model_checking.compare()`. If the simplified model exceeded 2 GB and was handled via the file-path path, the same `compare()` call is made with file paths instead of in-memory protos.

**Validation flow within `simplify()`:**

```mermaid
flowchart TD
    A["simplify()"]
    B["C.simplify() or C.simplify_path()\n(C++ core returns bytes or writes file)"]
    C["model_checking.compare(\n  model_opt, model_ori,\n  check_n, test_input_shapes,\n  input_data, custom_lib\n)"]
    D["returns (model_opt, check_ok: bool)"]

    A --> B --> C --> D
```

Sources: [onnxsim/onnx_simplifier.py:197-235]()

---

## model_checking.py — The `compare()` Function

`compare()` in [onnxsim/model_checking.py:15-185]() is the single public entry point for validation. It accepts either `onnx.ModelProto` objects or file paths for both models.

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `model_opt` | `str` or `ModelProto` | — | The simplified model |
| `model_ori` | `str` or `ModelProto` | — | The original model |
| `n_times` | `int` | `5` | Number of random-input inference runs |
| `input_shapes` | `Dict[str, List[int]]` | `None` | Override shapes for random input generation |
| `input_data` | `Dict[str, np.ndarray]` | `None` | Use fixed user-supplied inputs instead of random |
| `custom_lib` | `str` | `None` | Path to an ORT custom-ops shared library |
| `verbose` | `bool` | `True` | Print diff details on mismatch |

### Return Value

Returns `True` if all `n_times` runs pass; `False` on the first mismatch (short-circuits). If `n_times` is `0`, the loop body never executes and `True` is returned immediately after the model validity check.

### Internal Structure

**Data flow through `compare()`:**

```mermaid
flowchart TD
    subgraph "compare(model_opt, model_ori, n_times, ...)"
        V["onnx.checker.check_model(model_opt)"]
        LOOP["for i in range(n_times)"]
        GEN["generate_rand_input(model_opt, input_shapes)\nor use input_data if provided"]
        FWD_ORI["forward(model_ori, inputs, custom_lib)"]
        FWD_OPT["forward(model_opt, inputs, custom_lib)"]
        CMP["np.allclose(res_opt[name], res_ori[name],\nrtol=1e-4, atol=1e-5)\nfor each output tensor name"]
        FAIL["return False\n(print diff if verbose=True)"]
        PASS["return True"]

        V --> LOOP --> GEN --> FWD_ORI & FWD_OPT --> CMP
        CMP -->|"mismatch"| FAIL
        CMP -->|"all match"| LOOP
        LOOP -->|"exhausted"| PASS
    end
```

Sources: [onnxsim/model_checking.py:15-185]()

---

### `generate_rand_input()`

Defined at [onnxsim/model_checking.py:100-129]().

- Excludes initializers from the set of inputs that need values (uses `get_input_names()` which subtracts `graph.initializer` names from `graph.input`).
- Reads each input's shape via `get_shape()`, which inspects `graph.value_info`, `graph.input`, and `graph.output` in order.
- If the batch dimension (`shape[0]`) is dynamic (≤ 0), it is automatically set to `1` and a message is printed.
- If any non-batch dimension is dynamic, a `RuntimeError` is raised asking the caller to provide `--test-input-shape`.
- Values are drawn from `np.random.rand(...)` and cast to the correct dtype via the element-type map at [onnxsim/model_checking.py:68-91]().

### `forward()`

Defined at [onnxsim/model_checking.py:131-157]().

- Creates an `rt.InferenceSession` with `GraphOptimizationLevel(0)` — no ORT-level graph optimization, so results are not modified by ORT's own simplifications.
- Accepts either an `onnx.ModelProto` (serializes it inline) or a file path string.
- Returns an `OrderedDict` mapping output name → `np.ndarray`.

### Numerical Tolerance

Output tensors are compared with `np.allclose` using:

- `rtol=1e-4` (relative tolerance)
- `atol=1e-5` (absolute tolerance)

This is intentionally permissive to tolerate floating-point reordering introduced by optimizer passes, while still catching significant numerical divergence.

Sources: [onnxsim/model_checking.py:169-184]()

---

## `check_n` Parameter and When Validation Runs

The `check_n` parameter in `simplify()` maps directly to `n_times` in `compare()`. The mapping:

| `check_n` value | Behavior |
|---|---|
| `0` (default) | Model structure check only (`onnx.checker.check_model`), no inference run |
| `1` | One inference pass with random inputs |
| `N > 1` | N independent passes, each with freshly generated random inputs |

When `input_data` is provided, the same fixed inputs are reused for every iteration. This is useful for models with non-random-friendly inputs (e.g., integer index tensors).

Sources: [onnxsim/onnx_simplifier.py:102-103](), [onnxsim/model_checking.py:159-185]()

---

## model_info.py — Before/After Statistics

`model_info.py` provides the `ModelInfo` class and `print_simplifying_info()`. This module is called at [onnxsim/onnx_simplifier.py:529-535]() after the check result is known.

### `ModelInfo`

Defined at [onnxsim/model_info.py:21-54]().

Traverses the model graph recursively (including subgraphs attached to node attributes) and collects:

| Metric | Source |
|---|---|
| Op counts by type | `node.op_type` counter over `graph.node` |
| Initializer count | Added to `Constant` op count bucket |
| Model size (bytes) | `graph.ByteSize()` accumulated over all graphs |

### `print_simplifying_info()`

Defined at [onnxsim/model_info.py:57-88]().

Renders a `rich` table with three columns: op/metric name, original value, simplified value. Simplified values that are strictly smaller than their originals are rendered in bold green.

**Example output structure:**

```
┌─────────────┬────────────────┬──────────────────┐
│             │ Original Model │ Simplified Model │
├─────────────┼────────────────┼──────────────────┤
│ Add         │ 12             │ 3                │
│ BatchNorm   │ 4              │ 0                │
│ Constant    │ 40             │ 10               │
│ Conv        │ 8              │ 8                │
│ Model Size  │ 14.2MiB        │ 6.1MiB           │
└─────────────┴────────────────┴──────────────────┘
```

Sources: [onnxsim/model_info.py:57-88]()

---

## Code Entity Map

The following diagram maps the validation subsystem's key code entities and their relationships:

```mermaid
graph TD
    simplify["simplify()\nonnx_simplifier.py"]
    compare["compare()\nmodel_checking.py"]
    gen["generate_rand_input()\nmodel_checking.py"]
    fwd["forward()\nmodel_checking.py"]
    checker["onnx.checker.check_model()"]
    allclose["np.allclose(rtol=1e-4, atol=1e-5)"]
    psi["print_simplifying_info()\nmodel_info.py"]
    mi["ModelInfo\nmodel_info.py"]
    ort["rt.InferenceSession\n(GraphOptimizationLevel=0)"]

    simplify -->|"check_n, test_input_shapes,\ninput_data, custom_lib"| compare
    simplify -->|"check_ok result"| psi
    psi --> mi
    compare --> checker
    compare --> gen
    compare --> fwd
    gen -->|"random np.ndarray inputs"| fwd
    fwd --> ort
    fwd -->|"Dict[str, np.ndarray]"| allclose
```

Sources: [onnxsim/onnx_simplifier.py:197-235](), [onnxsim/model_checking.py:15-185](), [onnxsim/model_info.py:21-88]()

---

## Behavior on Validation Failure

If `compare()` returns `False`:

- `simplify()` still returns the simplified `ModelProto` as the first element of the tuple.
- The second element of the tuple is `False`.
- In the CLI (`main()` in [onnxsim/onnx_simplifier.py:527-536]()), `print_simplifying_info` is still called to show the diff, and the process exits with code `1`.
- In the Python API, the caller is responsible for checking the boolean and deciding whether to use the simplified model.

Sources: [onnxsim/onnx_simplifier.py:527-536](), [onnxsim/onnx_simplifier.py:209-211]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [onnxsim/bin/onnxsim_bin.cpp](onnxsim/bin/onnxsim_bin.cpp)
- [onnxsim/bin/onnxsim_option.cpp](onnxsim/bin/onnxsim_option.cpp)
- [onnxsim/bin/onnxsim_option.h](onnxsim/bin/onnxsim_option.h)

</details>



This page covers the `onnxsim` command-line tool: its arguments, flags, execution flow, and error handling. The CLI is a thin C++ wrapper around the same `Simplify()` core used by the Python API, but it does **not** perform output validation against the original model — that capability is exclusive to the Python API. For output validation details, see [Model Validation and Output Comparison](#2.2). For the full Python `simplify()` function, see [simplify() Function Reference](#2.1).

---

## Invocation

```
onnxsim <input-model> <output-model> [options]
```

Both positional arguments are required. Running `onnxsim` without them (or with `--help`) prints the help message and exits.

---

## Arguments and Flags

| Argument / Flag | Type | Required | Default | Description |
|---|---|---|---|---|
| `input-model` (`-i`) | string | Yes | — | Path to the input `.onnx` file |
| `output-model` (`-o`) | string | Yes | — | Path where the simplified `.onnx` file is written |
| `--no-opt` | bool flag | No | `false` | Disable onnx-optimizer passes |
| `--no-sim` | bool flag | No | `false` | Disable constant folding (simplification) |
| `--no-shape-inference` | bool flag | No | `false` | Disable ONNX shape inference |
| `-h`, `--help` | flag | No | — | Print help message and exit |

All three flags are independent and can be combined. For example, `--no-opt --no-shape-inference` disables optimizer passes and shape inference while keeping constant folding active.

Sources: [onnxsim/bin/onnxsim_option.cpp:1-36]()

---

## How Flags Map to `Simplify()` Parameters

The `main()` function translates the parsed flags into arguments for the C++ `Simplify()` call as follows:

**Execution Flow Diagram: `main()` to `Simplify()`**

```mermaid
flowchart TD
    A["main(argc, argv)"]
    B["InitEnv()\n(register ONNX opsets)"]
    C["OnnxsimOption(argc, argv)\n.Parse()"]
    D["onnx::LoadProtoFromPath\n(input_model_filename)"]
    E["Simplify(model, optimizer_passes, do_sim, do_shape_infer, SIZE_MAX)"]
    F["model.SerializeToOstream\n(output_model_filename)"]
    G["return 0"]

    A --> B --> C --> D --> E --> F --> G

    C -->|"--no-opt → std::nullopt\n(else empty vector)"| E
    C -->|"--no-sim → false\n(else true)"| E
    C -->|"--no-shape-inference → false\n(else true)"| E
```

Sources: [onnxsim/bin/onnxsim_bin.cpp:1-31]()

The exact mapping from flags to `Simplify()` parameters:

| Flag present | `Simplify()` argument | Effect |
|---|---|---|
| *(no --no-opt)* | `std::make_optional<std::vector<std::string>>({})` | Run all optimizer passes |
| `--no-opt` | `std::nullopt` | Skip all optimizer passes |
| *(no --no-sim)* | `true` | Enable constant folding |
| `--no-sim` | `false` | Disable constant folding |
| *(no --no-shape-inference)* | `true` | Enable shape inference |
| `--no-shape-inference` | `false` | Disable shape inference |

The tensor size threshold is always passed as `SIZE_MAX`, meaning there is no cap on foldable tensor size in the CLI. The Python API's `tensor_size_threshold` parameter has no CLI equivalent.

Sources: [onnxsim/bin/onnxsim_bin.cpp:20-23]()

---

## Code Entity Map

**Diagram: Source Files and Key Symbols**

```mermaid
graph TD
    subgraph "onnxsim/bin/onnxsim_bin.cpp"
        main["main()"]
        InitEnv["InitEnv()"]
        LoadProto["onnx::LoadProtoFromPath()"]
        SimplifyCall["Simplify()"]
        Serialize["model.SerializeToOstream()"]
    end

    subgraph "onnxsim/bin/onnxsim_option.h / .cpp"
        OnnxsimOption["OnnxsimOption (class)"]
        Parse["OnnxsimOption::Parse()"]
        Get["OnnxsimOption::Get<T>()"]
    end

    subgraph "onnxsim/onnxsim.cpp"
        SimplifyCore["Simplify() (C++ core)"]
    end

    subgraph "third_party / cxxopts"
        cxxopts_lib["cxxopts::Options\ncxxopts::ParseResult"]
    end

    main --> InitEnv
    main --> OnnxsimOption
    OnnxsimOption --> Parse
    Parse --> cxxopts_lib
    main --> Get
    main --> LoadProto
    main --> SimplifyCall
    SimplifyCall --> SimplifyCore
    main --> Serialize
```

Sources: [onnxsim/bin/onnxsim_bin.cpp:1-31](), [onnxsim/bin/onnxsim_option.h:1-21](), [onnxsim/bin/onnxsim_option.cpp:1-36]()

---

## `OnnxsimOption` Class

`OnnxsimOption` is declared in [onnxsim/bin/onnxsim_option.h:5-21]() and implemented in [onnxsim/bin/onnxsim_option.cpp:1-36](). It wraps the `cxxopts` library to parse command-line arguments.

- **Constructor** `OnnxsimOption(int argc, char** argv)` calls `Parse()` immediately.
- **`Parse()`** registers all options, calls `cxxopts::Options::parse()`, and handles two exit paths:
  - Prints help and exits `0` if `--help` is given.
  - Prints help and exits `1` if `input-model` or `output-model` are missing, or if parsing throws `cxxopts::OptionParseException`.
- **`Get<T>(key)`** is a thin template accessor over the internal `cxxopts::ParseResult`.

Sources: [onnxsim/bin/onnxsim_option.cpp:4-36](), [onnxsim/bin/onnxsim_option.h:1-21]()

---

## Error Handling

| Condition | Behavior |
|---|---|
| Missing `input-model` or `output-model` | Prints help, exits with code `1` |
| Unrecognized or malformed option | Prints `[Error] Can not parse your options`, prints help, exits with code `1` |
| `--help` / `-h` | Prints help, exits with code `0` |
| Input file unreadable / invalid | `onnx::LoadProtoFromPath` throws; unhandled, propagates to OS |
| Output file write failure | Throws `std::invalid_argument("save model error")` |

Sources: [onnxsim/bin/onnxsim_option.cpp:18-33](), [onnxsim/bin/onnxsim_bin.cpp:25-29]()

---

## Differences from the Python API

The CLI and Python API share the same `Simplify()` C++ core but differ in several respects:

| Feature | CLI | Python API |
|---|---|---|
| Output validation (`check_n`) | Not available | Available via `check_n` parameter |
| Tensor size threshold | Always `SIZE_MAX` (no limit) | Configurable via `tensor_size_threshold` |
| Dynamic input shapes | Not configurable | Configurable via `input_shapes` |
| Skip specific optimizers | Not configurable | Configurable via `skip_optimizers` |
| Subgraph simplification | Not configurable | Configurable via `include_subgraph` |
| Large model (> 2 GB) | Not handled | Handled via `SimplifyPath()` path |

For models requiring any of the Python-only features, use `python -m onnxsim` (which dispatches through `onnxsim/__main__.py` to the Python `simplify()`) or the Python API directly.

Sources: [onnxsim/bin/onnxsim_bin.cpp:1-31]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/convertmodel/index.html](scripts/convertmodel/index.html)
- [scripts/convertmodel/interface.cpp](scripts/convertmodel/interface.cpp)
- [scripts/convertmodel/worker.js](scripts/convertmodel/worker.js)

</details>



This page describes the browser-based ONNX model converter hosted at `onnxsim.github.io/onnxsim`. It covers the client-side architecture, the UI flow in `index.html`, the Web Worker in `worker.js`, and the Emscripten bindings in `interface.cpp` that expose the C++ simplification logic to JavaScript. All processing happens entirely in the browser — no model data is sent to a server.

For the build process that produces the WASM artifact consumed here, see [WebAssembly Build](#6.2). For deployment via GitHub Actions, see [Web App Deployment](#7.2).

---

## How It Works

The web app compiles the same C++ simplification core used by the Python API and CLI into a WebAssembly module (`onnxsim.js` + `onnxsim.wasm`). The JavaScript frontend loads this module and offloads all computation to a Web Worker so the browser UI remains responsive during processing.

**Key property:** The `.onnx` file bytes never leave the browser. Parsing, simplification, and serialization all happen within the WASM runtime in the worker thread.

---

## Component Map

**Figure: Web Interface Component Relationships**

```mermaid
flowchart TD
    subgraph "Browser Main Thread"
        UI["index.html\n(UI, radio buttons, checkboxes, file input)"]
        Worker_API["new Worker(\"worker.js\")"]
        DL["Download Button\n(data: URL trigger)"]
    end

    subgraph "Browser Worker Thread"
        WJ["worker.js\nWeb Worker"]
        WASM["onnxsim.js + onnxsim.wasm\n(Emscripten WASM module)"]
    end

    subgraph "WASM Exports (interface.cpp)"
        SIM["onnxsimplify_export()"]
        OPT["onnxoptimizer_optimize()"]
        OPT_FIXED["onnxoptimizer_optimize_fixed()"]
        PASSES["onnxoptimizer_passes()"]
        FUSE_PASSES["onnxoptimizer_fuse_elimination_passes()"]
    end

    subgraph "C++ Core"
        SIMPLIFY_CPP["Simplify() in onnxsim.cpp"]
        OPT_LIB["onnx::optimization::Optimize()"]
        OPT_FIXED_LIB["onnx::optimization::OptimizeFixed()"]
    end

    UI -->|"postMessage([mode, buf, passes, ...])"| Worker_API
    Worker_API --> WJ
    WJ -->|"importScripts"| WASM
    WJ -->|"runtime.onnxsimplify_export()"| SIM
    WJ -->|"runtime.onnxoptimizer_optimize()"| OPT
    WJ -->|"runtime.onnxoptimizer_optimize_fixed()"| OPT_FIXED
    SIM --> SIMPLIFY_CPP
    OPT --> OPT_LIB
    OPT_FIXED --> OPT_FIXED_LIB
    WJ -->|"postMessage(['convert-done', dataURL])"| UI
    UI --> DL
```

Sources: [scripts/convertmodel/index.html:1-115](), [scripts/convertmodel/worker.js:1-55](), [scripts/convertmodel/interface.cpp:1-119]()

---

## Operation Modes

The UI exposes three distinct processing modes, selectable via radio buttons. The chosen mode is sent as the first element of the `postMessage` array from the main thread to the worker.

| Mode | Radio Value | Worker Dispatch | C++ Function Called |
|---|---|---|---|
| Simplify | `simplify` | `runtime.onnxsimplify_export()` | `Simplify()` in `onnxsim.cpp` |
| Optimize | `optimize` | `runtime.onnxoptimizer_optimize()` | `onnx::optimization::Optimize()` |
| Fixed Optimize | `optimize_fixed` | `runtime.onnxoptimizer_optimize_fixed()` | `onnx::optimization::OptimizeFixed()` |

Sources: [scripts/convertmodel/index.html:88-99](), [scripts/convertmodel/worker.js:20-44](), [scripts/convertmodel/interface.cpp:55-101]()

### Mode-Specific Options

**Simplify mode** reads three additional controls that are passed to `onnxsimplify_export()`:

| Control | Element ID | Parameter |
|---|---|---|
| Constant folding toggle | `id_simplify_constant_fold` | `constant_folding` (bool) |
| Shape inference toggle | `id_simplify_shape_inference` | `shape_inference` (bool) |
| Tensor size threshold | `id_simplify_tensor_size_threshold` | `tensor_size_threshold` (size_t, default `1000000000`) |

When mode is `simplify`, the pass list sent to the worker is the set of **unchecked** optimizer passes (i.e., passes to skip). When mode is `optimize` or `optimize_fixed`, the pass list is the set of **checked** passes to apply.

Sources: [scripts/convertmodel/index.html:59-78](), [scripts/convertmodel/index.html:101-111]()

---

## UI Flow

**Figure: User Interaction Sequence**

```mermaid
sequenceDiagram
    participant U as "User (Browser)"
    participant M as "index.html (Main Thread)"
    participant W as "worker.js (Worker Thread)"
    participant C as "WASM (interface.cpp)"

    U->>M: "Select .onnx file"
    M->>M: "Read mode, passes, options"
    M->>M: "file.arrayBuffer() → buf"
    M->>W: "postMessage([mode, buf, passes, constant_fold, shape_inference, threshold])"
    W->>C: "runtime.onnxsimplify_export() or optimize variant"
    C->>C: "ParseFromArray → Simplify/Optimize → SerializeToString"
    C-->>W: "typed_memory_view (byte array)"
    W->>W: "result.toBase64() → data: URL"
    W-->>M: "postMessage(['convert-done', dataURL])"
    M->>U: "Enable Download button"
    U->>M: "Click Download"
    M->>U: "Trigger <a> download"
```

Sources: [scripts/convertmodel/index.html:31-80](), [scripts/convertmodel/worker.js:15-54]()

### Output Filename

The download filename is derived from the input filename with the mode appended before `.onnx`. For example, uploading `resnet.onnx` with mode `simplify` produces `resnet.simplify.onnx`.

Sources: [scripts/convertmodel/index.html:63-63]()

---

## WASM Module: `interface.cpp`

`scripts/convertmodel/interface.cpp` is compiled by Emscripten and serves as the bridge between JavaScript and the C++ core. It uses the `emscripten::bind` API to expose five functions to JavaScript.

### Exported Functions

**Figure: WASM Binding Exports**

```mermaid
flowchart LR
    subgraph "EMSCRIPTEN_BINDINGS (interface.cpp:111-119)"
        F1["onnxsimplify_export(data, skip_optimizers, constant_folding, shape_inference, tensor_size_threshold)"]
        F2["onnxoptimizer_optimize(data, passes_ary)"]
        F3["onnxoptimizer_optimize_fixed(data, passes_ary)"]
        F4["onnxoptimizer_passes()"]
        F5["onnxoptimizer_fuse_elimination_passes()"]
    end

    F1 -->|"calls"| SIMPLIFY["Simplify() (onnxsim.h)"]
    F1 -->|"validates via"| CHECK["onnx::checker::check_model()"]
    F2 -->|"calls"| OPT["onnx::optimization::Optimize()"]
    F3 -->|"calls"| OPT_FIXED["onnx::optimization::OptimizeFixed()"]
    F4 -->|"calls"| GET_PASSES["onnx::optimization::GetAvailablePasses()"]
    F5 -->|"calls"| GET_FUSE["onnx::optimization::GetFuseAndEliminationPass()"]
```

Sources: [scripts/convertmodel/interface.cpp:10-119]()

### `onnxsimplify_export`

[scripts/convertmodel/interface.cpp:10-53]()

Takes raw model bytes as a `std::string`, deserializes with `ParseFromArray`, calls `Simplify()`, then validates the result with `onnx::checker::check_model()`. If any step fails, returns `em::val::null()`. On success, returns a `typed_memory_view` over the serialized bytes.

Note the `static std::string result` for the serialized output — this is a module-lifetime buffer reused across calls.

### `onnxoptimizer_optimize` and `onnxoptimizer_optimize_fixed`

[scripts/convertmodel/interface.cpp:55-101]()

Both follow the same pattern: deserialize → apply optimizer passes → serialize. `optimize` calls `onnx::optimization::Optimize()` and `optimize_fixed` calls `onnx::optimization::OptimizeFixed()`. Neither performs ONNX model validity checking after the fact, unlike `onnxsimplify_export`.

### Pass List Initialization

When the page loads, `create_onnxsim()` is called in the main thread (separately from the worker) to populate the checkbox list using `onnxoptimizer_passes()` and `onnxoptimizer_fuse_elimination_passes()`. Passes returned by `onnxoptimizer_fuse_elimination_passes()` are pre-checked.

Sources: [scripts/convertmodel/index.html:6-29]()

---

## Web Worker: `worker.js`

[scripts/convertmodel/worker.js:1-55]()

The worker uses `importScripts("./onnxsim.js")` to load the WASM module, then calls `create_onnxsim()` with two hooks:

- **`preRun`**: Sets `runtime.ENV.LOG_THRESHOLD = "-1"` to enable verbose C++ logging output.
- **`print` / `printErr`**: Forwards `stdout` and `stderr` lines to the main thread via `postMessage(["stdout", str])` and `postMessage(["stderr", str])`, which the main thread appends to the `#log-output` `<pre>` element.

After `create_onnxsim()` resolves, the worker registers a `message` listener that dispatches on `e.data[0]` (the mode string) and calls the appropriate WASM export.

### Message Protocol

| Direction | Format | Description |
|---|---|---|
| Main → Worker | `[mode, buf, passes, constant_fold?, shape_inference?, threshold?]` | Trigger processing; `buf` is `ArrayBuffer` (transferred) |
| Worker → Main | `["stdout", str]` | C++ stdout line |
| Worker → Main | `["stderr", str]` | C++ stderr line |
| Worker → Main | `["convert-done", dataURL]` | Base64 `data:` URL of result bytes |

Sources: [scripts/convertmodel/worker.js:1-55](), [scripts/convertmodel/index.html:37-57]()

---

## Deployment

The files `index.html`, `worker.js`, `onnxsim.js`, and `onnxsim.wasm` are all placed together in `scripts/convertmodel/` and deployed as a static site to GitHub Pages. The WASM artifact is produced by the `static.yml` workflow using Emscripten. See [Web App Deployment](#7.2) for the full CI pipeline. See [WebAssembly Build](#6.2) for the build instructions.

---

# Page: Architecture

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

# Page: Simplification Algorithm

# Simplification Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnxsim/onnxsim.cpp](onnxsim/onnxsim.cpp)
- [onnxsim/onnxsim.h](onnxsim/onnxsim.h)

</details>



This page covers the internals of the core C++ simplification engine: how it decomposes a model, runs constant folding, applies optimizer passes, and iterates to a fixed point. The implementation lives in [onnxsim/onnxsim.cpp]() and its header [onnxsim/onnxsim.h]().

This page is scoped to algorithmic behavior. For how this C++ code is exposed to Python callers, see [Python-C++ Bridge](#5.2). For the Python-side pre/post-processing around the call (input shape overrides, output validation), see [Python API](#2).

---

## Entry Points

Two public functions are declared in [onnxsim/onnxsim.h:34-42]():

| Function | Input | Output | Used by |
|---|---|---|---|
| `Simplify()` | `onnx::ModelProto` (in-memory) | `onnx::ModelProto` | Python binding, tests |
| `SimplifyPath()` | File paths (strings) | Writes file | CLI binary |

`SimplifyPath` is a thin wrapper: it loads the model via `onnx::optimization::loadModel`, calls `Simplify`, and saves the result. All algorithm logic is in `Simplify`.

Sources: [onnxsim/onnxsim.h:34-42](), [onnxsim/onnxsim.cpp:534-545]()

---

## Configuration

Before the fixed-point loop runs, `Simplify` populates a module-level `Config` struct [onnxsim/onnxsim.cpp:20-26]():

```
struct Config {
  std::vector<std::string> optimizer_passes;
  size_t tensor_size_threshold = -1;   // default: unlimited
};
```

- `optimizer_passes` — list of onnxoptimizer pass names to apply. Built from `GetFuseAndEliminationPass()` minus any names in the `skip_optimizers` argument.
- `tensor_size_threshold` — upper bound in bytes for tensors that constant folding will materialize. Set from the `tensor_size_threshold` argument to `Simplify`.

If `skip_optimizers` is `std::nullopt`, `optimizer_passes` is left empty (all optimization is skipped).

Sources: [onnxsim/onnxsim.cpp:486-532]()

---

## Fixed-Point Loop Structure

The algorithm is built from a generic higher-order utility `FixedPointFn` [onnxsim/onnxsim.cpp:442-480](), which takes two functions `f1` and `f2` and repeatedly applies them until the output stops changing (measured by protobuf byte equality via `MessageDifferencer::Equals`) or a maximum iteration count is exhausted.

Two nested fixed-point loops are composed:

**Fixed-point loop diagram — `Simplify()` structure**

```mermaid
flowchart TD
    A["Input: onnx::ModelProto"] --> B["Check(model)\n onnx::checker::check_model"]
    B --> C["Build optimizer pass list\n from GetFuseAndEliminationPass()"]
    C --> D["Construct OptAndShape\n = FixedPointFn(InferShapes, Optimize, max_iters)"]
    D --> E["Construct OptAndShapeAndFold\n = FixedPointFn(OptAndShape, FoldConstant, max_iters)"]
    E --> F["OptAndShapeAndFold(model)"]

    subgraph "Inner loop: OptAndShape"
        G["_InferShapes\n onnx::shape_inference::InferShapes"] --> H["Optimize\n onnxoptimizer::OptimizeFixed"]
        H -->|"MessageDifferencer::Equals?"| G
    end

    subgraph "Outer loop: OptAndShapeAndFold"
        I["OptAndShape (inner loop)"] --> J["_FoldConstant\n GetConstantNodes + RunOp per node"]
        J -->|"MessageDifferencer::Equals?"| I
    end

    F --> K["Check(sim_model)"]
    K --> L["Return simplified ModelProto"]
```

Sources: [onnxsim/onnxsim.cpp:486-532](), [onnxsim/onnxsim.cpp:442-480]()

### Iteration Limit

The maximum number of iterations for each fixed-point loop defaults to **50** but is overridable via the `ONNXSIM_FIXED_POINT_ITERS` environment variable [onnxsim/onnxsim.cpp:511-514](). If the outer loop does not converge within the limit, a warning is printed to `stderr` but the best-so-far result is still returned.

### Enabling / Disabling Passes

The `constant_folding` and `shape_inference` booleans select which functions are actually used [onnxsim/onnxsim.cpp:508-509]():

```
auto FoldConstant = constant_folding ? _FoldConstant : Identity;
auto InferShapes  = shape_inference  ? _InferShapes  : Identity;
```

When either flag is `false`, the `Identity` function (which returns the model unchanged) is substituted, making the associated fixed-point loop a no-op.

---

## Shape Inference Pass (`_InferShapes`)

`_InferShapes` [onnxsim/onnxsim.cpp:407-412]() copies the model and runs `onnx::shape_inference::InferShapes` on it. This populates the `value_info` field of the graph with type and shape information for all intermediate tensors. Shape information is required by:

- `ProduceLargeTensor` (to check output tensor size before folding)
- onnxoptimizer passes that need known shapes to apply their rewrites

---

## Optimizer Pass (`Optimize`)

`Optimize` [onnxsim/onnxsim.cpp:437-439]() calls `onnx::optimization::OptimizeFixed(model, config.optimizer_passes)`. This applies the list of fusion and elimination passes from onnxoptimizer in a single call. The pass list was constructed during the `Simplify` setup phase.

---

## Constant Folding (`_FoldConstant`)

`_FoldConstant` [onnxsim/onnxsim.cpp:414-435]() is the most complex step. It:

1. Calls `GetConstantNodes` to partition graph nodes into constant and non-constant sets.
2. For each constant node, calls `RunOpAndAddInitializer` which executes the node via ORT and injects the result as a new graph initializer.
3. Replaces the graph's node list with only the non-constant nodes (the folded nodes are effectively deleted — their outputs are now initializers).

If `RunOpAndAddInitializer` throws, the node is treated as non-constant (moved back to `non_const_nodes`) and a warning is printed.

---

## Node Eligibility: `GetConstantNodes`

`GetConstantNodes` [onnxsim/onnxsim.cpp:373-405]() performs a single topological scan of the graph (nodes are already topo-sorted). A node is classified as constant if and only if **all** of the following predicates are true:

**Node eligibility predicate table**

| Predicate | Function | What it checks |
|---|---|---|
| Official op | `IsOfficialOp(domain, op)` | Domain is `ai.onnx`, `ai.onnx.ml`, or empty, and op is not a deprecated experimental op |
| Deterministic | `IsDeterministic(domain, op)` | Op is not in the set `{RandomUniform, RandomNormal, RandomUniformLike, RandomNormalLike, Multinomial}` |
| Not QDQ | `!IsQDQ(domain, op)` | Op is not `QuantizeLinear` or `DequantizeLinear` |
| No subgraph | `!HasSubgraph(node)` | Node has no `GRAPH` or `GRAPHS` attributes |
| Small output | `!ProduceLargeTensor(model, node, threshold)` | Estimated output byte size ≤ `tensor_size_threshold` |
| All inputs constant | (inline check) | Every input name already appears in the `const_names` accumulator |

If a node passes all predicates, its outputs are added to `const_names`, allowing downstream nodes to see them as constants.

**Predicate function locations diagram**

```mermaid
flowchart LR
    GCN["GetConstantNodes()\nonnxsim.cpp:373"] --> IO["IsOfficialOp()\nonnxsim.cpp:30"]
    GCN --> ID["IsDeterministic()\nonnxsim.cpp:50"]
    GCN --> IQ["IsQDQ()\nonnxsim.cpp:64"]
    GCN --> HS["HasSubgraph()\nonnxsim.cpp:306"]
    GCN --> PLT["ProduceLargeTensor()\nonnxsim.cpp:348"]
    GCN --> ALI["all_of(node.input)\nagainst const_names"]
```

Sources: [onnxsim/onnxsim.cpp:373-405](), [onnxsim/onnxsim.cpp:30-70](), [onnxsim/onnxsim.cpp:306-314](), [onnxsim/onnxsim.cpp:348-371]()

### `IsOfficialOp`

[onnxsim/onnxsim.cpp:30-48]() — accepts only nodes in the `ai.onnx`, `ai.onnx.ml`, or empty (default) domains. Additionally excludes a hardcoded set of ONNX experimental ops that are no longer supported: `ATen`, `Affine`, `ConstantFill`, `Crop`, `DynamicSlice`, `GRUUnit`, `GivenTensorFill`, `ImageScaler`, `ParametricSoftplus`, `Scale`, `ScaledTanh`.

### `IsDeterministic`

[onnxsim/onnxsim.cpp:50-62]() — folding a non-deterministic op would produce a different result each run, making it incorrect to bake in as a constant. Unknown domains are treated as non-deterministic.

### `IsQDQ`

[onnxsim/onnxsim.cpp:64-69]() — `QuantizeLinear` and `DequantizeLinear` are excluded from folding to preserve quantization structure downstream.

### `HasSubgraph`

[onnxsim/onnxsim.cpp:306-314]() — nodes with embedded `GRAPH` or `GRAPHS` attributes (e.g., `If`, `Loop`, `Scan`) are excluded because ORT cannot run them in isolation the way `RunOp` does.

### `ProduceLargeTensor`

[onnxsim/onnxsim.cpp:348-371]() — guards against materializing huge constant tensors that would bloat the model. Only checked for ops known to potentially produce large outputs: `Tile`, `ConstantOfShape`, `Expand`. The check reads the first output's shape from `value_info` (populated by shape inference), computes `byte_size = prod(dims) * size_of_dtype`, and compares to `tensor_size_threshold`.

If the output is not yet in `value_info`, the function conservatively returns `true` (assume large), allowing a later iteration (after shape inference runs) to re-evaluate it.

---

## Executing a Foldable Node: `RunOp`

`RunOp` [onnxsim/onnxsim.cpp:242-296]() constructs a minimal, self-contained `onnx::ModelProto` containing exactly one node and the initializers it needs, then delegates to `ModelExecutor::Run` to execute it.

**`RunOp` model construction diagram**

```mermaid
flowchart TD
    RO["RunOp(model, node)"] --> CM["Build op_model\n- copy ir_version\n- copy opset_import\n- add single node"]
    CM --> INP["For each node input:\n  if 0-dim: add as initializer\n  else: add as graph input\n  look up TensorProto via FindInitializerByName"]
    INP --> OUT["For each node output:\n  add as graph output\n  (type not required)"]
    OUT --> RUN["ModelExecutor::Run(op_model, input_tps)"]
    RUN --> SET["Set output TensorProto names\n from node.output()"]
    SET --> RET["Return vector<TensorProto>"]
```

`RunOpAndAddInitializer` [onnxsim/onnxsim.cpp:298-304]() calls `RunOp` and then appends each returned `TensorProto` to the model's `graph.initializer` list.

Sources: [onnxsim/onnxsim.cpp:242-304]()

---

## ModelExecutor and ORT Backend

The `ModelExecutor` abstract class [onnxsim/onnxsim.h:9-30]() is the inference backend abstraction. It uses a singleton pattern: `ModelExecutor::instance_` holds a shared pointer to the active implementation.

In the native C++ build (`#ifndef NO_BUILTIN_ORT`), `CppModelExecutor` [onnxsim/onnxsim.cpp:194-228]() is registered at static initialization time. It:

1. Serializes the `op_model` to a string.
2. Creates an `Ort::Session` with `ORT_DISABLE_ALL` graph optimization (to avoid ORT mutating the model beyond what `RunOp` asked for).
3. Converts input `TensorProto` → `Ort::Value` via `TensorProtoToTensor`.
4. Calls `session.Run`.
5. Converts output `Ort::Value` → `TensorProto` via `TensorToTensorProto`.

When the Python bridge is active, `CppModelExecutor` is replaced by a `PyModelExecutor` (see [Python-C++ Bridge](#5.2)).

**`ModelExecutor` class hierarchy diagram**

```mermaid
classDiagram
    class ModelExecutor {
        +set_instance(instance) void$
        +Run(model, inputs) vector~TensorProto~$
        +_Run(model, inputs) vector~TensorProto~*
        -instance_ shared_ptr~ModelExecutor~$
    }
    class CppModelExecutor {
        +_Run(model, inputs) vector~TensorProto~
    }
    class PyModelExecutor {
        +_Run(model, inputs) vector~TensorProto~
    }
    ModelExecutor <|-- CppModelExecutor
    ModelExecutor <|-- PyModelExecutor
```

Sources: [onnxsim/onnxsim.h:9-30](), [onnxsim/onnxsim.cpp:194-233]()

---

## Convergence Detection

Convergence is tested by `google::protobuf::util::MessageDifferencer::Equals(y1, y2)` inside `FixedPointFn` [onnxsim/onnxsim.cpp:452-466](). This is a byte-level comparison of the serialized protobuf message. The loop terminates early as soon as two consecutive model states are identical.

The outer `OptAndShapeAndFold` loop tracks convergence via a `bool converged` flag passed as the fourth argument to `FixedPointFn` [onnxsim/onnxsim.cpp:519-521](). If it remains `false` after exhausting iterations, a warning message is emitted [onnxsim/onnxsim.cpp:524-530]().

---

## Data-Flow Summary

**Full data flow through `Simplify()`**

```mermaid
flowchart LR
    IN["onnx::ModelProto\n(input)"] --> CHK1["Check()\nonnx checker"]
    CHK1 --> CFG["Config setup\n optimizer_passes\n tensor_size_threshold"]
    CFG --> IS["_InferShapes()\nonnx::shape_inference::InferShapes"]
    IS --> OPT["Optimize()\nonnxoptimizer::OptimizeFixed"]
    OPT -->|"inner fixed-point"| IS
    OPT --> GCN["GetConstantNodes()\npartition graph.node"]
    GCN --> RUNOP["RunOp() per const_node\nCppModelExecutor / PyModelExecutor"]
    RUNOP --> ADI["add_initializer()\ninject result tensors"]
    ADI --> CLRN["clear_node()\nreplace with non_const_nodes"]
    CLRN -->|"outer fixed-point"| IS
    CLRN --> CHK2["Check()\nonnx checker"]
    CHK2 --> OUT["onnx::ModelProto\n(simplified)"]
```

Sources: [onnxsim/onnxsim.cpp:486-532]()

---

# Page: Python-C++ Bridge

# Python-C++ Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnxsim/__init__.py](onnxsim/__init__.py)
- [onnxsim/cpp2py_export.cc](onnxsim/cpp2py_export.cc)

</details>



This page documents the binding layer that connects the Python simplification API to the C++ `Simplify()` engine. It covers the `cpp2py_export.cc` nanobind module, the `ModelExecutor` class hierarchy, the proto-serialization contract at the language boundary, and the package initialization sequence in `__init__.py` that registers the executor singleton and manages its lifecycle.

For details on what `Simplify()` does internally, see [Simplification Algorithm](#5.1). For details on the Python-facing `simplify()` function and `PyModelExecutor` Python implementation, see [Python API](#2).

---

## Role of the Bridge

The C++ core (`onnxsim.cpp`) operates entirely on `onnx::ModelProto` objects and has no Python runtime dependency. The bridge has two responsibilities:

1. **Expose `Simplify()` to Python** — accept a `ModelProto` serialized as bytes, invoke the C++ fixed-point loop, return the result as bytes.
2. **Route C++ inference calls back into Python** — during constant folding, C++ needs to execute individual ONNX nodes. Rather than bundling a second inference engine, it delegates to a Python `ModelExecutor` implementation (which uses ONNX Runtime) through a virtual dispatch chain.

The module produced by the build is `onnxsim_cpp2py_export` (a `.so` or `.pyd` file), exposed to Python as `onnxsim.onnxsim_cpp2py_export`.

Sources: [onnxsim/cpp2py_export.cc:1-108](), [onnxsim/__init__.py:1-15]()

---

## Module Contents

The `NB_MODULE` block in [onnxsim/cpp2py_export.cc:65-108]() registers the following symbols into `onnxsim_cpp2py_export`:

| Symbol | Kind | Description |
|---|---|---|
| `simplify` | function | Accepts model as `bytes`, returns simplified model as `bytes` |
| `simplify_path` | function | Accepts file paths as `str`, simplifies in-place on disk, returns `bool` |
| `_set_model_executor` | function | Registers (or clears) the `PyModelExecutor` singleton used for constant folding |
| `ModelExecutor` | class | Python-subclassable abstract class; subclasses must implement `Run()` |

Sources: [onnxsim/cpp2py_export.cc:65-108]()

---

## Class Hierarchy

Three classes form the dispatch chain from C++ through the language boundary to Python:

**Class hierarchy and dispatch chain:**

```mermaid
classDiagram
    class ModelExecutor {
        <<C++ abstract, onnxsim.h>>
        +_Run(ModelProto, inputs) TensorProto[]
        +set_instance(shared_ptr) void
        +get_instance() ModelExecutor*
    }

    class PyModelExecutor_cpp {
        <<C++ struct, cpp2py_export.cc>>
        +_Run(ModelProto, inputs) TensorProto[]
        #_PyRun(bytes, bytes[]) bytes[] abstract
    }

    class PyModelExecutorTrampoline {
        <<C++ struct, cpp2py_export.cc>>
        +_PyRun(bytes, bytes[]) bytes[]
    }

    class PyModelExecutor_py {
        <<Python class, onnx_simplifier.py>>
        +Run(model_bytes, inputs_bytes) bytes[]
    }

    ModelExecutor <|-- PyModelExecutor_cpp : "extends"
    PyModelExecutor_cpp <|-- PyModelExecutorTrampoline : "NB_TRAMPOLINE"
    PyModelExecutorTrampoline <|-- PyModelExecutor_py : "Python subclass"
```

Sources: [onnxsim/cpp2py_export.cc:18-63]()

---

## The `simplify` Binding: Proto-Serialization at the Boundary

The top-level `simplify` binding ([onnxsim/cpp2py_export.cc:70-85]()) follows a strict pattern: Python passes all data as opaque byte strings, and C++ parses and re-serializes them.

**Data flow across the language boundary:**

```mermaid
sequenceDiagram
    participant PY as "onnx_simplifier.py simplify()"
    participant BIND as "cpp2py_export.cc simplify binding"
    participant CORE as "onnxsim.cpp Simplify()"

    PY->>PY: "model.SerializeToString() → bytes"
    PY->>BIND: "py::bytes (serialized ModelProto)"
    BIND->>BIND: "ParseProtoFromBytes → onnx::ModelProto"
    BIND->>CORE: "onnx::ModelProto (C++ object)"
    CORE-->>BIND: "onnx::ModelProto (simplified)"
    BIND->>BIND: "result.SerializeToString() → std::string"
    BIND-->>PY: "py::bytes"
    PY->>PY: "onnx.load_from_string(bytes) → ModelProto"
```

The `simplify_path` variant ([onnxsim/cpp2py_export.cc:86-99]()) avoids this overhead by accepting file paths as `str` and calling `SimplifyPath()`, which reads and writes the protobuf directly on disk in C++. This is preferred for models larger than 2 GB.

Sources: [onnxsim/cpp2py_export.cc:70-99]()

---

## ModelExecutor: Virtual Dispatch for Constant Folding

During constant folding, the C++ engine needs to execute individual ONNX subgraph nodes through an inference backend. Rather than linking ONNX Runtime directly into the C++ library unconditionally, the design uses an abstract `ModelExecutor` interface with a singleton pattern.

The full dispatch chain when C++ needs to run a node is:

```mermaid
flowchart TD
    A["C++ FoldConstant()"]
    B["ModelExecutor::get_instance()->_Run(model, inputs)"]
    C["PyModelExecutor::_Run() — C++ impl"]
    D["serialize: model → py::bytes\ninputs → vector<py::bytes>"]
    E["_PyRun(model_bytes, inputs_bytes) — pure virtual"]
    F["PyModelExecutorTrampoline::_PyRun()"]
    G["NB_OVERRIDE_PURE_NAME dispatches to Python Run()"]
    H["Python PyModelExecutor.Run(model_bytes, inputs_bytes)"]
    I["ONNX Runtime inference"]
    J["return vector<py::bytes>"]
    K["deserialize: bytes → TensorProto[]"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K
```

### `PyModelExecutor` (C++ struct)

Defined at [onnxsim/cpp2py_export.cc:18-46](). It overrides the C++ `_Run()` method from `ModelExecutor`. Its implementation:

1. Iterates over `inputs` (`onnx::TensorProto` objects) and serializes each to `py::bytes` via `SerializeAsString()`.
2. Serializes the `model` (`onnx::ModelProto`) to `py::bytes`.
3. Calls `_PyRun()` — a pure virtual function that Python must implement.
4. Deserializes the returned `py::bytes` back into `onnx::TensorProto` objects via `ParseFromString()`.

### `PyModelExecutorTrampoline` (C++ struct)

Defined at [onnxsim/cpp2py_export.cc:48-63](). This is a nanobind trampoline — a standard pattern for allowing Python to subclass C++ types with virtual methods. It uses `NB_TRAMPOLINE(PyModelExecutor, 1)` (1 virtual method) and overrides `_PyRun()` using `NB_OVERRIDE_PURE_NAME`, mapping the C++ name `_PyRun` to the Python method name `Run`.

The trampoline is the concrete type registered with nanobind ([onnxsim/cpp2py_export.cc:105]()):

```
py::class_<PyModelExecutor, PyModelExecutorTrampoline>(m, "ModelExecutor")
```

This means Python code that subclasses `onnxsim_cpp2py_export.ModelExecutor` and implements `Run()` participates in the full dispatch chain above.

Sources: [onnxsim/cpp2py_export.cc:18-63](), [onnxsim/cpp2py_export.cc:105-107]()

---

## `_set_model_executor`: The Singleton Registration API

[onnxsim/cpp2py_export.cc:100-103]() exposes `_set_model_executor`, which calls `ModelExecutor::set_instance()` with a `shared_ptr<PyModelExecutor>`. Passing `None` from Python passes a null `shared_ptr`, clearing the singleton.

This function is the only way to install or replace the inference backend that C++ constant folding uses. The Python package calls it once during import and once on shutdown.

Sources: [onnxsim/cpp2py_export.cc:100-103]()

---

## Package Initialization Sequence (`__init__.py`)

`__init__.py` ([onnxsim/__init__.py:1-15]()) performs the bridge setup as a side effect of `import onnxsim`:

```mermaid
sequenceDiagram
    participant USER as "import onnxsim"
    participant INIT as "__init__.py"
    participant ORT_PY as "onnx_simplifier.PyModelExecutor()"
    participant CPP as "onnxsim_cpp2py_export._set_model_executor()"
    participant ATEXIT as "atexit registry"

    USER->>INIT: "module load"
    INIT->>ORT_PY: "x = PyModelExecutor()"
    INIT->>CPP: "_set_model_executor(x)"
    note over CPP: "C++ shared_ptr<ModelExecutor> now holds the instance"
    INIT->>INIT: "del x  (Python ref dropped)"
    INIT->>ATEXIT: "register lambda: _set_model_executor(None)"
```

Key points:

| Step | Code | Effect |
|---|---|---|
| Create executor | `x = onnxsim.onnx_simplifier.PyModelExecutor()` | Instantiates the Python ONNX Runtime backend |
| Register | `onnxsim_cpp2py_export._set_model_executor(x)` | C++ `shared_ptr` takes ownership |
| Drop Python ref | `del x` | Python no longer holds a reference; C++ `shared_ptr` is sole owner |
| Teardown hook | `atexit.register(lambda: _set_model_executor(None))` | Clears C++ static `shared_ptr` before nanobind module teardown |

Sources: [onnxsim/__init__.py:1-15]()

---

## Lifecycle and Shutdown Safety

Without the `atexit` hook, the C++ `shared_ptr<ModelExecutor>` would hold a reference to a Python object across Python interpreter shutdown. nanobind detects lingering instances during module teardown and emits warnings about leaked instances/types.

By calling `_set_model_executor(None)` before shutdown, the `shared_ptr` is reset, the `PyModelExecutor` Python object is destroyed while the interpreter is still healthy, and nanobind tears down cleanly.

The sequence at shutdown is:

```mermaid
sequenceDiagram
    participant INTERP as "CPython shutdown"
    participant ATEXIT as "atexit handlers"
    participant CPP as "_set_model_executor(None)"
    participant NB as "nanobind module teardown"

    INTERP->>ATEXIT: "run registered handlers"
    ATEXIT->>CPP: "lambda fires"
    CPP->>CPP: "ModelExecutor::set_instance(nullptr)"
    note over CPP: "shared_ptr reset; PyModelExecutor destroyed"
    INTERP->>NB: "module teardown"
    NB->>NB: "no leaked instances — clean exit"
```

Sources: [onnxsim/__init__.py:11-13]()

---

## Proto-Serialization Overhead Summary

Every call through the bridge serializes and deserializes ONNX protobuf messages. The cost depends on call site:

| Call Site | Serialized Objects | Direction |
|---|---|---|
| `simplify()` (Python → C++) | Full `ModelProto` | Python → C++ (once per `simplify()` call) |
| `simplify()` return (C++ → Python) | Full `ModelProto` | C++ → Python (once per `simplify()` call) |
| `_Run()` per constant-fold node | `ModelProto` (subgraph) + `N` `TensorProto` inputs | C++ → Python |
| `_Run()` return | `M` `TensorProto` outputs | Python → C++ |

The per-node serialization inside `_Run()` ([onnxsim/cpp2py_export.cc:21-40]()) is called once per foldable node per fixed-point iteration. For models with many foldable nodes and many iterations, this overhead can be significant relative to the inference time itself. Large models that exceed 2 GB should use `simplify_path` to avoid the full-model serialization cost at the Python boundary.

Sources: [onnxsim/cpp2py_export.cc:21-45](), [onnxsim/cpp2py_export.cc:86-99]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [VERSION](VERSION)
- [setup.py](setup.py)

</details>



This page covers the two distinct build paths available in the onnxsim repository, the third-party dependencies shared between them, and how the top-level build files (`CMakeLists.txt`, `setup.py`, and `build_wasm.sh`) relate to each other. It is intended as an orientation before diving into either build in detail.

- For step-by-step instructions on building the **native Python wheel**, see [Native Python Package Build](#6.1).
- For step-by-step instructions on building the **WebAssembly module**, see [WebAssembly Build](#6.2).

---

## Repository Prerequisites

Before building, initialize the `onnx-optimizer` git submodule. It is the only submodule in the repository.

| Dependency | Type | Location |
|---|---|---|
| `onnx-optimizer` | git submodule | `third_party/onnx-optimizer/` |
| ONNX Runtime (ORT) | downloaded by CMake or system-installed | controlled by `ONNXSIM_BUILTIN_ORT` |
| CMake ≥ 3.22 | system tool | required by `CMakeLists.txt` |
| Python ≥ 3.7 | system tool | required by `setup.py` |
| Emscripten SDK | system tool | required only for WASM build |

The submodule declaration is in [.gitmodules:1-4]().

```bash
git submodule update --init --recursive
```

---

## Build System Overview

**Diagram: Build files and their output artifacts**

```mermaid
flowchart TD
    subgraph "Source Files"
        CMAKELISTS["CMakeLists.txt"]
        SETUP["setup.py"]
        BUILD_WASM["build_wasm.sh"]
        THIRD["third_party/onnx-optimizer\n(git submodule)"]
        SRC_CPP["onnxsim/onnxsim.cpp\nonnxsim/cpp2py_export.cc\nonnxsim/bin/onnxsim_bin.cpp"]
        SRC_WASM["scripts/convertmodel/interface.cpp"]
    end

    SETUP -->|"cmake_build command invokes"| CMAKELISTS
    BUILD_WASM -->|"emcmake cmake"| CMAKELISTS
    THIRD --> CMAKELISTS
    SRC_CPP --> CMAKELISTS
    SRC_WASM -->|"only when EMSCRIPTEN"| CMAKELISTS

    CMAKELISTS -->|"ONNXSIM_PYTHON=ON"| EXT["onnxsim_cpp2py_export.so/.pyd"]
    CMAKELISTS -->|"native target onnxsim_bin"| CLI["onnxsim CLI binary"]
    CMAKELISTS -->|"EMSCRIPTEN target onnxsim_bin"| WASM["onnxsim.js + onnxsim.wasm"]

    EXT -->|"copied into package"| WHEEL["onnxsim wheel (.whl)"]
    SETUP -->|"find_packages + SRC_PY"| WHEEL
```

Sources: [CMakeLists.txt:1-90](), [setup.py:1-330](), [MANIFEST.in:1-10]()

---

## Shared Dependencies

### `onnx-optimizer` Submodule

The optimizer submodule is added unconditionally in all build paths:

[CMakeLists.txt:48]()

```
add_subdirectory(third_party/onnx-optimizer EXCLUDE_FROM_ALL)
```

The `EXCLUDE_FROM_ALL` flag means its targets are only built on demand (i.e., when `onnxsim` links against `onnx_optimizer`). The MANIFEST.in includes all submodule source files in the sdist, excluding pre-built artifacts:

[MANIFEST.in:3-4]()

### ONNX Runtime

ORT integration is controlled by the `ONNXSIM_BUILTIN_ORT` CMake option.

| `ONNXSIM_BUILTIN_ORT` | Behavior |
|---|---|
| `ON` (default) | ORT is downloaded and built by `cmake/build_ort.cmake`; a `NO_BUILTIN_ORT` compile definition is **not** set. |
| `OFF` | Used by `setup.py` for the Python wheel build; the system-installed ORT (e.g., `onnxruntime` pip package) is used at runtime. |

The `setup.py` build explicitly passes `-DONNXSIM_BUILTIN_ORT=OFF` so that the pip-installed `onnxruntime` package provides the ORT shared library at runtime rather than linking it statically. The WASM build requires `ONNXSIM_BUILTIN_ORT=ON` because there is no system-level ORT for Emscripten targets.

[CMakeLists.txt:18](), [CMakeLists.txt:25-27](), [CMakeLists.txt:38-45](), [setup.py:151]()

---

## CMakeLists.txt: Key Options

**Diagram: CMake options and their effects on build targets**

```mermaid
flowchart LR
    subgraph "CMake Options"
        OPT_PYTHON["ONNXSIM_PYTHON\n(default: OFF)"]
        OPT_ORT["ONNXSIM_BUILTIN_ORT\n(default: ON)"]
        OPT_WASM["ONNXSIM_WASM_NODE\n(default: OFF)"]
        EMSCRIPTEN_FLAG["EMSCRIPTEN\n(set by Emscripten toolchain)"]
    end

    subgraph "Targets"
        LIB["onnxsim (static library)\nonnxsim/onnxsim.cpp"]
        BIN["onnxsim_bin (executable)\noutput name: onnxsim"]
        PYEXT["onnxsim_cpp2py_export\n(nanobind module)\ncpp2py_export.cc"]
        WASM_IF["WASM interface\nscripts/convertmodel/interface.cpp"]
    end

    OPT_PYTHON -->|"adds nanobind_add_module"| PYEXT
    OPT_ORT -->|"ON: build_ort.cmake"| LIB
    OPT_ORT -->|"OFF: -DNO_BUILTIN_ORT"| LIB
    EMSCRIPTEN_FLAG -->|"adds interface.cpp to onnxsim_bin"| WASM_IF
    EMSCRIPTEN_FLAG -->|"sets LINK_FLAGS for WASM"| BIN
    OPT_WASM -->|"WITH_NODE_RAW_FS behavior"| BIN

    LIB --> BIN
    LIB --> PYEXT
```

Sources: [CMakeLists.txt:17-89]()

The full table of options:

| CMake Option | Default | Purpose |
|---|---|---|
| `ONNXSIM_PYTHON` | `OFF` | Builds the `onnxsim_cpp2py_export` nanobind Python extension module. |
| `ONNXSIM_BUILTIN_ORT` | `ON` | Downloads and statically links ORT via `cmake/build_ort.cmake`. Turn `OFF` when system ORT is available (Python wheel build). |
| `ONNXSIM_WASM_NODE` | `OFF` | Enables Node.js-specific WASM flags (e.g., `NODERAWFS`) for server-side WASM execution. |

[CMakeLists.txt:17-19]()

---

## Core Library and Executables

The `CMakeLists.txt` defines three build artifacts at all times:

| Target | Source(s) | Output |
|---|---|---|
| `onnxsim` (library) | `onnxsim/onnxsim.cpp` | Static library; core simplification logic |
| `onnxsim_bin` | `onnxsim/bin/onnxsim_bin.cpp`, `onnxsim/bin/onnxsim_option.cpp` | CLI binary (named `onnxsim`) |
| `onnxsim_cpp2py_export` | `onnxsim/cpp2py_export.cc` | Python `.so`/`.pyd` (only when `ONNXSIM_PYTHON=ON`) |

When building for Emscripten, `scripts/convertmodel/interface.cpp` is appended to the `onnxsim_bin` sources, and WASM-specific linker flags are applied.

[CMakeLists.txt:50-89]()

---

## Environment Variables Recognized by `setup.py`

The `cmake_build` command in `setup.py` reads several environment variables to customize the CMake invocation.

| Variable | Effect |
|---|---|
| `CMAKE_ARGS` | Appended verbatim to the CMake configure command. Consumed and deleted to prevent downstream interference. |
| `MAX_JOBS` | Parallelism for the build step (also settable via `-j` flag). |
| `ONNXSIM_RELEASE` | When set, overrides the version to `0.0.0` and clears git version info. |
| `ONNX_OPT_USE_SYSTEM_PROTOBUF` | Passes `-DONNX_OPT_USE_SYSTEM_PROTOBUF=ON` to CMake. |
| `USE_MSVC_STATIC_RUNTIME` | Windows only; passes `-DONNX_USE_MSVC_STATIC_RUNTIME=ON`. |
| `ARCHFLAGS` | macOS only; parsed for `-arch` values to set `CMAKE_OSX_ARCHITECTURES`. |
| `DEBUG` or `COVERAGE` | Switches build type to `Debug` and optionally enables coverage flags. |

[setup.py:33-41](), [setup.py:135-198]()

---

## Stable ABI / py-limited-api

For Python ≥ 3.12, `setup.py` enables the stable ABI (`py_limited_api = 'cp312'`) so that a single wheel binary is compatible with Python 3.12 and later. This is reflected in the `nanobind_add_module` call with the `STABLE_ABI` keyword in `CMakeLists.txt`.

[setup.py:247-255](), [CMakeLists.txt:87]()

---

## MANIFEST.in and sdist Scope

The `MANIFEST.in` controls what is included when building a source distribution (sdist). This is relevant for users who want to build onnxsim from an sdist rather than a git clone.

[MANIFEST.in:1-10]()

| Pattern | Action |
|---|---|
| `recursive-include onnxsim *.h *.hpp *.cc *.cpp` | All C/C++ source and headers in `onnxsim/` |
| `recursive-include cmake *` | All CMake helper scripts |
| `recursive-include third_party/onnx-optimizer *` | Entire submodule source tree |
| `recursive-exclude third_party/onnx-optimizer/*build* *` | Excludes any pre-built directories |
| `include CMakeLists.txt` | Top-level CMake file |
| `include VERSION` | Fallback version file (`0.4.36`) |
| `recursive-exclude third_party *.onnx *.pb *.zip *.so` | Strips binary blobs from the sdist |

---

For the detailed build procedure for each path, see [Native Python Package Build](#6.1) and [WebAssembly Build](#6.2).

---

# Page: Native Python Package Build

# Native Python Package Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [VERSION](VERSION)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page describes how the native Python wheel for `onnxsim` is built, covering the `setup.py` command chain, version string resolution, CMake configuration options, and what the source distribution (`sdist`) includes. For the equivalent WebAssembly build, see [6.2](#6.2). For a general overview of all build paths and their shared dependencies, see [6](#6).

---

## Overview

The Python package is built via a custom `setup.py` that drives a CMake build internally. The sole C extension produced is `onnxsim_cpp2py_export` (a nanobind module), which is then copied into the `onnxsim` package directory alongside the pure-Python sources. All CMake configuration is performed inside `setup.py`; users only need to invoke standard `pip` or `setuptools` commands.

---

## Command Chain

`setup.py` defines five custom setuptools commands that replace or extend the standard ones:

| Command | Class | What it does |
|---|---|---|
| `create_version` | `create_version` | Writes `onnxsim/version.py` from computed version info |
| `cmake_build` | `cmake_build` | Runs `cmake` configure + `cmake --build` targeting `onnxsim_cpp2py_export` |
| `build_py` | `build_py` | Runs `create_version`, then standard `build_py` |
| `build_ext` | `build_ext` | Runs `cmake_build`, then copies the built `.so`/`.pyd` into the package |
| `develop` | `develop` | Runs `build_py`, then standard `develop` |

Sources: [setup.py:98-245]()

**Dependency diagram: custom command chain**

```mermaid
flowchart TD
    pip["pip install / python setup.py build"]
    build_py["build_py\n(build_py class)"]
    build_ext["build_ext\n(build_ext class)"]
    create_version["create_version\n(create_version class)\nwrites onnxsim/version.py"]
    cmake_build["cmake_build\n(cmake_build class)\ncmake configure + build"]
    ext["onnxsim_cpp2py_export.so/.pyd\n(copied to onnxsim/)"]

    pip --> build_py
    pip --> build_ext
    build_py --> create_version
    build_ext --> cmake_build
    cmake_build --> ext
```

Sources: [setup.py:98-245]()

---

## Version String Resolution

Version information is resolved at import time in `setup.py` before any command runs. The logic is:

**Step 1 — base version tag:**
1. Run `git describe --tags --abbrev=0` in the repo root.
2. Strip a leading `v` if present (e.g., `v0.4.36` → `0.4.36`).
3. On failure (no git, no tags), fall back to reading the `VERSION` file.

**Step 2 — git commit SHA:**
Run `git rev-parse HEAD`. Stored as `git_version` in `VersionInfo`. Falls back to `None`.

**Step 3 — dev commit count:**
Run `git rev-list --count v{version}..HEAD`. Stored as `dev_count`. Falls back to `None`.

**Step 4 — release override:**
If the `ONNXSIM_RELEASE` environment variable is set, all three fields are overridden: `version = '0.0.0'`, `git_version = None`, `dev_count = None`.

**Step 5 — final version string:**
- If `dev_count` is set: `{version}.dev{dev_count}`
- Otherwise: `{version}`

The `git_version` local segment is intentionally disabled in the final string (see commented-out code at [setup.py:290-292]()).

The `create_version` command writes these values to `onnxsim/version.py`:

```
version = '0.4.36'
git_version = 'abc1234...'
dev_count = 3
```

Sources: [setup.py:43-72](), [setup.py:285-292](), [setup.py:98-108](), [VERSION:1-1]()

---

## CMake Configuration

The `cmake_build` command creates a build directory at `.setuptools-cmake-build/` and invokes CMake with the following fixed and conditional arguments:

### Fixed CMake Arguments

| CMake Flag | Value | Purpose |
|---|---|---|
| `-DPython_INCLUDE_DIR` | `sysconfig.get_python_inc()` | Python headers path |
| `-DPython_EXECUTABLE` | `sys.executable` | Active Python interpreter |
| `-DONNX_BUILD_PYTHON` | `ON` | Build ONNX Python bindings |
| `-DONNXSIM_PYTHON` | `ON` | Enable the nanobind extension target |
| `-DONNXSIM_BUILTIN_ORT` | `OFF` | Use system ONNX Runtime (not bundled) |
| `-DONNX_USE_LITE_PROTO` | `OFF` | Use full protobuf |
| `-DCMAKE_EXPORT_COMPILE_COMMANDS` | `ON` | Emit `compile_commands.json` |
| `-DONNX_NAMESPACE` | `onnx` (or `ONNX_NAMESPACE` env) | ONNX protobuf namespace |
| `-DONNX_OPT_USE_SYSTEM_PROTOBUF` | `OFF` (or `ON` via env) | Use system vs. bundled protobuf |

Sources: [setup.py:145-157]()

### Conditional CMake Arguments

| Condition | Flag added |
|---|---|
| `DEBUG=1` or `COVERAGE=1` env | `-DCMAKE_BUILD_TYPE=Debug` |
| Otherwise | `-DCMAKE_BUILD_TYPE=Release` |
| Windows | `-DPY_VERSION={major}.{minor}` |
| Windows + `USE_MSVC_STATIC_RUNTIME=1` | `-DONNX_USE_MSVC_STATIC_RUNTIME=ON` |
| macOS + `ARCHFLAGS` env set | `-DCMAKE_OSX_ARCHITECTURES={archs}` |
| `ONNX_ML` not disabled | `-DONNX_ML=1` |
| `ONNX_VERIFY_PROTO3=1` env | `-DONNX_VERIFY_PROTO3=1` |
| `ONNX_BUILD_TESTS=1` env | `-DONNX_BUILD_TESTS=ON` |
| `CMAKE_ARGS` env set | contents appended after all other flags |

Sources: [setup.py:157-191]()

### The `CMAKE_ARGS` Passthrough

Any extra flags can be injected by setting the `CMAKE_ARGS` environment variable before building. `cmake_build` reads it with `shlex.split`, logs it, and appends it to the argument list. The environment variable is then deleted to prevent it from interfering with any downstream scripts [setup.py:186-191]().

### Build Target

After the configure step, `cmake_build` runs:

```
cmake --build . --target onnxsim_cpp2py_export
```

This builds only the Python extension, not `onnxsim_bin` (the CLI binary) [setup.py:196-198]().

---

## What CMakeLists.txt Does When `ONNXSIM_PYTHON=ON`

When the `ONNXSIM_PYTHON` option is enabled (as `setup.py` does), the top-level CMake configuration:

1. Requires Python 3.10+, with `Interpreter` and `Development.Module` components; `Development.SABIModule` is optional (for stable ABI).
2. Calls `nanobind_add_module(onnxsim_cpp2py_export onnxsim/cpp2py_export.cc STABLE_ABI)`.
3. Links `onnxsim_cpp2py_export` privately against the `onnxsim` static library.

Sources: [CMakeLists.txt:82-89]()

**Diagram: CMake target graph for Python build**

```mermaid
graph TD
    CPP2PY["onnxsim_cpp2py_export\n(nanobind module, STABLE_ABI)\ncpp2py_export.cc"]
    ONNXSIMLIB["onnxsim (static library)\nonnxsim/onnxsim.cpp"]
    OPT["onnx_optimizer\n(third_party/onnx-optimizer)"]
    ORT["onnxruntime\n(system, ONNXSIM_BUILTIN_ORT=OFF)"]
    ONNXLIB["onnx"]

    CPP2PY -->|"PRIVATE link"| ONNXSIMLIB
    ONNXSIMLIB --> OPT
    ONNXSIMLIB --> ORT
    ONNXSIMLIB --> ONNXLIB
```

Sources: [CMakeLists.txt:50-89]()

---

## Stable ABI (Limited API)

For Python 3.12 and above, `setup.py` sets `py_limited_api = True` and tags the wheel as `cp312`:

```python
py_limited_api = sys.version_info[0] >= 3 and sys.version_info[1] >= 12
```

The corresponding nanobind module is built with the `STABLE_ABI` flag in CMakeLists.txt, enabling the CPython stable ABI (`Py_LIMITED_API`). This allows a single `.abi3.so` binary to run on Python 3.12 and any later version.

Sources: [setup.py:247-261](), [CMakeLists.txt:87]()

---

## Copying the Extension Into the Package

After CMake builds `onnxsim_cpp2py_export`, the custom `build_ext.build_extensions` method locates the compiled file in `.setuptools-cmake-build/` (or its `Debug`/`Release` subdirectory on Windows) and copies it to `build/lib/onnxsim/`. This makes the extension available as `onnxsim.onnxsim_cpp2py_export` in the installed package.

Sources: [setup.py:213-236]()

---

## Source Distribution Contents (`sdist`)

`MANIFEST.in` specifies what is bundled in the `.tar.gz` source distribution so that it can be built from source without a git checkout:

| Include pattern | What it captures |
|---|---|
| `recursive-include onnxsim *.h *.hpp *.cc *.cpp` | All C++ headers and sources in `onnxsim/` |
| `recursive-include cmake *` | CMake helper modules (e.g., `cmake/build_ort.cmake`) |
| `recursive-include third_party/onnx-optimizer *` | The entire onnx-optimizer submodule |
| `include CMakeLists.txt` | Top-level CMake file |
| `include VERSION` | Fallback version file |

The following are explicitly excluded to keep the sdist small:

| Exclude pattern | What it removes |
|---|---|
| `third_party/onnx-optimizer/*build* *` | Build artifacts from the submodule |
| `third_party *.onnx *.pb` | ONNX test models and protobuf binaries |
| `third_party *.zip` | Compressed archives |
| `third_party *.so` | Pre-built shared libraries |

Sources: [MANIFEST.in:1-9]()

---

## Runtime Dependencies

The installed wheel declares two Python-level dependencies:

| Package | Purpose |
|---|---|
| `onnx` | Model protobuf format and utilities |
| `rich` | Terminal formatting for model info output |

ONNX Runtime is intentionally not listed as a mandatory `install_requires` dependency because it is published under three different PyPI names (`onnxruntime`, `onnxruntime-gpu`, `onnxruntime-noopenmp`). The build system links against system ORT at compile time (`ONNXSIM_BUILTIN_ORT=OFF`), so users must ensure one of those packages is installed separately [setup.py:267-276]().

Sources: [setup.py:267-276](), [requirements.txt:1-6]()

---

# Page: WebAssembly Build

# WebAssembly Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build_wasm.sh](build_wasm.sh)
- [cmake/build_ort.cmake](cmake/build_ort.cmake)

</details>



This page covers how to build the WebAssembly (WASM) module for onnxsim and explains the relevant CMake options, Emscripten link flags, and dependency setup. The WASM module powers the browser-based web interface described in [Web Interface](#4). For documentation on the CI/CD workflow that automates this build and deploys the result to GitHub Pages, see [Web App Deployment](#7.2). For the native Python package build, see [Native Python Package Build](#6.1).

---

## Overview

The WASM build produces a JavaScript/WebAssembly module (`onnxsim.js` + `onnxsim.wasm`) that bundles the entire C++ simplification core, ONNX Runtime, and onnx-optimizer into a single artifact that runs in a browser (or Node.js). The entry point is the shell script `build_wasm.sh`, which drives an Emscripten-based CMake build.

**Build process diagram — file and target relationships:**

```mermaid
flowchart TD
    SCRIPT["build_wasm.sh"]
    PROTO["protoc\n(system or built from source)"]
    ORT_ZIP["onnxruntime-1.23.2.zip\n(downloaded from GitHub)"]
    ORT_PATCH["onnx/pull/7609.diff\n(applied to ORT onnx.patch)"]

    SCRIPT -->|"resolves"| PROTO
    SCRIPT -->|"downloads + patches"| ORT_ZIP
    ORT_ZIP -->|"patch applied"| ORT_PATCH

    EMCMAKE["emcmake cmake\n-DONNX_CUSTOM_PROTOC_EXECUTABLE\n-DCMAKE_BUILD_TYPE=Release"]
    SCRIPT --> EMCMAKE

    subgraph "cmake/build_ort.cmake"
        ORT_WASM["onnxruntime_webassembly\n(static lib)"]
    end

    subgraph "CMakeLists.txt"
        ONNXSIM_LIB["onnxsim (library)\nonnxsim/onnxsim.cpp"]
        INTERFACE_CPP["scripts/convertmodel/interface.cpp\n(ONNXSIM_WASM_INTERFACE)"]
        BIN["onnxsim_bin (executable)\nOUTPUT_NAME: onnxsim"]
    end

    EMCMAKE --> ORT_WASM
    EMCMAKE --> ONNXSIM_LIB
    EMCMAKE --> INTERFACE_CPP
    ORT_WASM --> ONNXSIM_LIB
    ONNXSIM_LIB --> BIN
    INTERFACE_CPP --> BIN

    BIN -->|"emscripten emits"| OUT["onnxsim.js\nonnxsim.wasm"]
    OUT --> WEB["scripts/convertmodel/\n(web app)"]
```

Sources: `build_wasm.sh`, `CMakeLists.txt`, `cmake/build_ort.cmake`

---

## Prerequisites

Before running `build_wasm.sh`, the following must be available in your environment:

| Requirement | Notes |
|---|---|
| Emscripten SDK (`emcmake`) | Must be activated in the shell (`source emsdk_env.sh`) |
| `protoc` (optional) | If not on `PATH`, the script builds it from source |
| Internet access | Script downloads ORT 1.23.2 if not already present in `third_party/` |
| Git submodules initialized | `third_party/onnx-optimizer` and its nested `third_party/onnx` must exist |

The script checks for `emcmake` using `command -v emcmake` and will fail immediately if it is not found [build_wasm.sh:5]().

---

## Running the Build

The build is invoked by executing `build_wasm.sh` from the repository root:

```
./build_wasm.sh [WITH_NODE_RAW_FS]
```

The single optional argument controls the `WITH_NODE_RAW_FS` flag (default `OFF`). This flag selects whether the module is built with Node.js raw filesystem access enabled (`NODERAWFS`). The build directory name encodes this choice: `build-wasm-node-OFF` or `build-wasm-node-ON`.

### protoc Resolution

`protoc` is needed at CMake configure time to generate protobuf code for the host platform (cross-compilation requires a native host `protoc`). The script checks with `which protoc` [build_wasm.sh:11-16]():

- If found on `PATH`: used directly.
- If not found: `build_protobuf_unix.sh` from the nested onnx submodule is invoked to build it, and the result is placed in `$PWD/protobuf`.

The resolved path is passed to CMake as `-DONNX_CUSTOM_PROTOC_EXECUTABLE=$PROTOC`.

### ONNX Runtime Download and Patching

The script expects ONNX Runtime sources in `third_party/onnxruntime-1.23.2/`. If that directory does not exist [build_wasm.sh:21-27]():

1. `v1.23.2.zip` is downloaded from the official `microsoft/onnxruntime` GitHub release.
2. The archive is extracted into `third_party/`.
3. A patch from `onnx/pull/7609.diff` is appended to `onnxruntime-1.23.2/cmake/patches/onnx/onnx.patch`. This fixes a known compatibility issue between ORT's bundled onnx and a newer onnx version.

### CMake Invocation

The configure step [build_wasm.sh:31-32]():

```
emcmake cmake \
  -DONNX_CUSTOM_PROTOC_EXECUTABLE=$PROTOC \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CXX_FLAGS="-sNO_DISABLE_EXCEPTION_CATCHING" \
  ..
cmake --build . -t onnxsim_bin
```

Only the `onnxsim_bin` target is built. The `-sNO_DISABLE_EXCEPTION_CATCHING` flag enables C++ exception handling in the WASM module.

Sources: `build_wasm.sh`

---

## CMake Configuration: WASM-Specific Options

The top-level `CMakeLists.txt` contains several branches gated on the `EMSCRIPTEN` variable set automatically by `emcmake`.

### CMake Options

| Option | Default | Purpose |
|---|---|---|
| `ONNXSIM_WASM_NODE` | `OFF` | Enables Node.js-specific build (e.g., `NODERAWFS`) |
| `ONNXSIM_BUILTIN_ORT` | `ON` | Must be `ON` for WASM; using an external ORT is not supported |
| `ONNXSIM_PYTHON` | `OFF` | Must be `OFF` for WASM; Python and Emscripten cannot be combined |

The CMakeLists.txt enforces these constraints with status messages [CMakeLists.txt:21-27]().

### ORT Library Name

When `EMSCRIPTEN` is set, the ORT library target is named `onnxruntime_webassembly` instead of `onnxruntime` [CMakeLists.txt:40-44](). This is a bundled static library produced by ORT's own CMake build.

### WASM Interface Source

When building with Emscripten, `scripts/convertmodel/interface.cpp` is added to the `onnxsim_bin` executable via the `ONNXSIM_WASM_INTERFACE` variable [CMakeLists.txt:64-66](). This file contains the Emscripten `embind` bindings that expose C++ functions to JavaScript.

### Emscripten Link Flags

The `onnxsim_bin` target receives the following Emscripten linker flags [CMakeLists.txt:74-80]():

| Flag | Effect |
|---|---|
| `-s ALLOW_MEMORY_GROWTH=1` | Allows the WASM heap to grow dynamically at runtime |
| `-s EXIT_RUNTIME=0` | Prevents the runtime from shutting down on `main()` return |
| `-s FORCE_FILESYSTEM=1` | Forces inclusion of the virtual filesystem |
| `-s MODULARIZE=1` | Wraps the output in a factory function instead of running immediately |
| `-s EXPORT_NAME="create_onnxsim"` | Names the factory function `create_onnxsim` |
| `-s EXPORTED_RUNTIME_METHODS=[ENV]` | Exports the `ENV` runtime object to JS |
| `-s ERROR_ON_UNDEFINED_SYMBOLS=0` | Suppresses linker errors for undefined symbols |
| `-sASSERTIONS=2` | Enables Emscripten runtime assertions |
| `-sINVOKE_RUN=0` | Prevents automatic `main()` invocation on module load |
| `-Wl,--lto-O0 -Wl,--lto-CGO0` | Disables LTO optimization (improves build speed) |

The `MODULARIZE=1` and `EXPORT_NAME="create_onnxsim"` flags are critical: they cause the emitted JS file to export a single async factory function `create_onnxsim()` that the web worker calls to instantiate the module.

Sources: `CMakeLists.txt:64-80`

---

## ORT Configuration for WASM

`cmake/build_ort.cmake` sets ORT-specific options before including ORT's own CMake build [cmake/build_ort.cmake:3-25]():

```mermaid
flowchart TD
    EMCHECK{"EMSCRIPTEN\ndefined?"}
    EMCHECK -->|"yes"| WASM_OPTS["WASM ORT Options"]
    EMCHECK -->|"no"| NATIVE_OPTS["Native ORT Options\n(shared lib mode)"]

    subgraph WASM_OPTS ["WASM ORT Options (cmake/build_ort.cmake)"]
        direction TB
        W1["onnxruntime_BUILD_WEBASSEMBLY=ON"]
        W2["onnxruntime_BUILD_WEBASSEMBLY_STATIC_LIB=ON"]
        W3["onnxruntime_ENABLE_WEBASSEMBLY_SIMD=ON"]
        W4["onnxruntime_ENABLE_WEBASSEMBLY_EXCEPTION_CATCHING=ON"]
        W5["onnxruntime_ENABLE_WEBASSEMBLY_THREADS=ON"]
        W6["onnxruntime_BUILD_UNIT_TESTS=OFF"]
        W7["onnxruntime_EMSCRIPTEN_SETTINGS=MALLOC=dlmalloc"]
        W8["ONNX_TARGET_NAME=onnxruntime_webassembly"]
    end

    PROTO_CHECK{"ONNX_CUSTOM_PROTOC_EXECUTABLE\ndefined?"}
    EMCHECK -->|"yes"| PROTO_CHECK
    PROTO_CHECK -->|"no"| FATAL["FATAL_ERROR"]
    PROTO_CHECK -->|"yes"| WASM_OPTS
```

Key points:

- `onnxruntime_BUILD_WEBASSEMBLY_STATIC_LIB=ON` produces a single bundled static archive (`libonnxruntime_webassembly.a`) that onnxsim can link against without double-linking the onnx dependency.
- `ONNX_TARGET_NAME=onnxruntime_webassembly` informs the onnx-optimizer's CMake that it should not create its own onnx target, deferring to ORT's bundled copy.
- `ONNX_CUSTOM_PROTOC_EXECUTABLE` is required and enforced with a `FATAL_ERROR` if absent [cmake/build_ort.cmake:4-6]().

Sources: `cmake/build_ort.cmake`

---

## Source File Roles

```mermaid
flowchart LR
    subgraph "Core (shared with native build)"
        ONNXSIM_CPP["onnxsim/onnxsim.cpp\nSimplify() implementation"]
        BIN_CPP["onnxsim/bin/onnxsim_bin.cpp\nmain() entry point"]
        OPT_CPP["onnxsim/bin/onnxsim_option.cpp\nOnnxsimOption parsing"]
    end

    subgraph "WASM-only"
        IFACE_CPP["scripts/convertmodel/interface.cpp\nembind bindings\n(added via ONNXSIM_WASM_INTERFACE)"]
    end

    subgraph "Compiled output"
        JS["onnxsim.js\n(factory: create_onnxsim)"]
        WASM_FILE["onnxsim.wasm\n(binary WASM module)"]
    end

    ONNXSIM_CPP --> JS
    BIN_CPP --> JS
    OPT_CPP --> JS
    IFACE_CPP --> JS
    JS --- WASM_FILE
```

`interface.cpp` provides the JavaScript-callable surface via Emscripten's `embind`. The `main()` in `onnxsim_bin.cpp` is not auto-invoked (due to `-sINVOKE_RUN=0`); instead JS code calls into the functions exported by `interface.cpp`.

Sources: `CMakeLists.txt:64-80`, `build_wasm.sh`

---

## Output Artifacts

After a successful build, the relevant outputs in the build directory are:

| File | Description |
|---|---|
| `onnxsim.js` | JavaScript loader; exports the `create_onnxsim()` async factory |
| `onnxsim.wasm` | Binary WebAssembly module |

These two files are then copied into `scripts/convertmodel/` alongside `index.html` and `worker.js` to form the complete static web app. The CI workflow that performs this copy and deploys to GitHub Pages is documented in [Web App Deployment](#7.2).

Sources: `build_wasm.sh`, `CMakeLists.txt`

---

## Build Directory Layout

The build directory name is `build-wasm-node-<WITH_NODE_RAW_FS>`:

```
build-wasm-node-OFF/       ← default (browser target)
build-wasm-node-ON/        ← Node.js target (NODERAWFS enabled)
```

The `WITH_NODE_RAW_FS` argument to `build_wasm.sh` selects which build directory is created. Both can coexist in the repository root simultaneously.

Sources: `build_wasm.sh:29-30`

---

# Page: CI/CD and Deployment

# CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/static.yml](.github/workflows/static.yml)
- [scripts/onnx-simplifier/pyproject.toml](scripts/onnx-simplifier/pyproject.toml)

</details>



This page describes the two GitHub Actions workflows that automate building, testing, and deploying the onnxsim project. It covers what events trigger each workflow, what artifacts they produce, and how the workflows relate to each other.

For build system internals (CMake options, `setup.py` command chains, `build_wasm.sh`), see [Building from Source](#6). For test suite details, see [Testing](#8). Detailed documentation of each workflow is in the sub-pages:

- [Build and Test Pipeline](#7.1) — wheel builds, sdist, PyPI uploads
- [Web App Deployment](#7.2) — WASM build, GitHub Pages deployment

---

## Workflows at a Glance

There are two workflow files, each responsible for a distinct artifact and deployment target.

| Workflow file | Name | Primary output | Deploy target |
|---|---|---|---|
| `.github/workflows/build-and-test.yml` | Build and Test | Python wheels + sdist | PyPI / Test PyPI |
| `.github/workflows/static.yml` | Deploy static content to Pages | WASM module + web app | GitHub Pages |

Sources: [.github/workflows/build-and-test.yml:1-10](), [.github/workflows/static.yml:1-10]()

---

## Trigger Matrix

The two workflows use different trigger sets, so they run independently.

**Workflow: `build-and-test.yml`**

| Event | Condition | Effect |
|---|---|---|
| `push` | branches `main` or `master` | Builds all wheels + sdist, uploads to **Test PyPI** |
| `pull_request` | any | Builds and tests wheels + sdist, no upload |
| `release: published` | tag matching `refs/tags/v*` | Builds all wheels + sdist, uploads to **PyPI** |

**Workflow: `static.yml`**

| Event | Condition | Effect |
|---|---|---|
| `push` | branches `master` or `pages` | Builds WASM, deploys to GitHub Pages |
| `workflow_dispatch` | manual | Builds WASM, **does not** deploy to GitHub Pages |

Sources: [.github/workflows/build-and-test.yml:3-10](), [.github/workflows/static.yml:6-11](), [.github/workflows/static.yml:78-79]()

---

## Workflow Overview Diagram

The diagram below maps triggers to jobs and final deployment destinations.

**Diagram: CI/CD Trigger and Job Map**

```mermaid
flowchart TD
    subgraph "Triggers: build-and-test.yml"
        T1["push to main/master"]
        T2["pull_request"]
        T3["release: published (refs/tags/v*)"]
    end

    subgraph "Triggers: static.yml"
        T4["push to master/pages"]
        T5["workflow_dispatch"]
    end

    subgraph "build-and-test.yml Jobs"
        BW["build_wheels\n4 OS × 3 Python versions\n(cibuildwheel)"]
        BS["build_sdist\nonnxsim sdist\n+ onnx-simplifier sdist"]
        UP["upload_pypi\npypa/gh-action-pypi-publish"]
    end

    subgraph "static.yml Jobs"
        DEP["deploy\nEmscripten build\n+ actions/deploy-pages"]
    end

    subgraph "Outputs"
        WHL["*.whl wheels\n(wheelhouse/)"]
        SDIST["*.tar.gz sdists\n(dist/)"]
        TPYPI["Test PyPI\n(push to master)"]
        PYPI["PyPI\n(release tag)"]
        GHPAGES["GitHub Pages\nscripts/convertmodel/"]
    end

    T1 --> BW
    T2 --> BW
    T3 --> BW
    T1 --> BS
    T2 --> BS
    T3 --> BS
    BW --> WHL
    BS --> SDIST
    WHL --> UP
    SDIST --> UP
    UP -->|"github.ref == refs/heads/master"| TPYPI
    UP -->|"startsWith(github.ref, refs/tags/v)"| PYPI
    T4 --> DEP
    T5 --> DEP
    DEP -->|"event == push"| GHPAGES
```

Sources: [.github/workflows/build-and-test.yml:1-138](), [.github/workflows/static.yml:1-80]()

---

## Artifact Lineage Diagram

This diagram shows the source files consumed by each workflow and the artifacts produced, mapped to the relevant code and configuration files.

**Diagram: Source-to-Artifact Flow**

```mermaid
flowchart LR
    subgraph "Source"
        SRC_PY["onnxsim/*.py"]
        SRC_CPP["onnxsim/onnxsim.cpp\ncpp2py_export.cc\nbin/onnxsim_bin.cpp"]
        SRC_WASM["scripts/convertmodel/interface.cpp"]
        THIRD["third_party/onnx-optimizer"]
        SETUP["setup.py"]
        ALIAS["scripts/onnx-simplifier/pyproject.toml"]
    end

    subgraph "build-and-test.yml"
        CIBW["cibuildwheel\n(build_wheels job)"]
        BUILD_SDIST["pipx run build --sdist\n(build_sdist job)"]
    end

    subgraph "static.yml"
        EMCMAKE["emcmake cmake\n+ build_wasm.sh"]
    end

    subgraph "Artifacts"
        WHL["onnxsim-*.whl\npython-dist-{os}-{pyver}"]
        ONNXSIM_SDIST["onnxsim-*.tar.gz\npython-dist-sdist"]
        ALIAS_SDIST["onnx_simplifier-*.tar.gz\n(removed before upload)"]
        WASM["onnxsim.js\nonnxsim.wasm\n(build-wasm-node-OFF/)"]
        PAGES["scripts/convertmodel/\n(GitHub Pages artifact)"]
    end

    SRC_PY --> CIBW
    SRC_CPP --> CIBW
    THIRD --> CIBW
    SETUP --> CIBW
    CIBW --> WHL

    SRC_PY --> BUILD_SDIST
    SETUP --> BUILD_SDIST
    ALIAS --> BUILD_SDIST
    BUILD_SDIST --> ONNXSIM_SDIST
    BUILD_SDIST --> ALIAS_SDIST

    SRC_CPP --> EMCMAKE
    SRC_WASM --> EMCMAKE
    THIRD --> EMCMAKE
    EMCMAKE --> WASM
    WASM --> PAGES
```

Sources: [.github/workflows/build-and-test.yml:13-62](), [.github/workflows/build-and-test.yml:64-109](), [.github/workflows/static.yml:54-79](), [scripts/onnx-simplifier/pyproject.toml:1-4]()

---

## Shared Infrastructure

Both workflows use compiler caching to reduce build times, but via different tools.

| Workflow | Cache tool | Configuration |
|---|---|---|
| `build-and-test.yml` | `sccache` (via `mozilla-actions/sccache-action@v0.0.9`) | `SCCACHE_GHA_ENABLED=on`, `CMAKE_CXX_COMPILER_LAUNCHER=sccache` |
| `static.yml` | `ccache` (via `actions/cache@v5` on `.ccache` dir) | `CCACHE_DIR`, `CCACHE_MAXSIZE=500M`, `_EMCC_CCACHE=1` |

The `build-and-test.yml` workflow also requires the MSVC toolchain on Windows, activated via `ilammy/msvc-dev-cmd@v1` with `arch: amd64` [.github/workflows/build-and-test.yml:45-48]().

Sources: [.github/workflows/build-and-test.yml:26-27](), [.github/workflows/build-and-test.yml:39-40](), [.github/workflows/static.yml:43-61]()

---

## Package Publishing Logic

The `upload_pypi` job in `build-and-test.yml` uses trusted publishing (`id-token: write`) and applies conditional logic to select the registry:

- **Test PyPI** — when `github.ref == 'refs/heads/master'` (every push to master)
- **PyPI** — when `github.ref` starts with `refs/tags/v` (release tags only)

The `onnx-simplifier` alias sdist (from `scripts/onnx-simplifier/pyproject.toml`) is built and smoke-tested locally but is **removed** before the upload step [.github/workflows/build-and-test.yml:103-104](), so only the canonical `onnxsim` package is published.

Sources: [.github/workflows/build-and-test.yml:111-138](), [.github/workflows/build-and-test.yml:99-104]()

---

For detailed documentation of the build matrix, `cibuildwheel` configuration, and ABI3 audit steps, see [Build and Test Pipeline](#7.1). For the Emscripten build sequence and GitHub Pages deployment details, see [Web App Deployment](#7.2).

---

# Page: Build and Test Pipeline

# Build and Test Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [scripts/onnx-simplifier/pyproject.toml](scripts/onnx-simplifier/pyproject.toml)
- [setup.py](setup.py)

</details>



This page documents the `build-and-test.yml` GitHub Actions workflow: what triggers it, the three jobs it contains, how wheels are built across a matrix of operating systems and Python versions, and how distribution artifacts are published. For information about building the project locally, see [Building from Source](#6) and its sub-pages. For the separate web app deployment pipeline, see [Web App Deployment](#7.2).

---

## Triggers

[.github/workflows/build-and-test.yml:3-10]()

| Event | Condition | Effect |
|---|---|---|
| `push` | branches `main` or `master` | Builds wheels + sdist; uploads to **Test PyPI** |
| `pull_request` | any | Builds wheels + sdist; no upload |
| `release: published` | tag matches `refs/tags/v*` | Builds wheels + sdist; uploads to **PyPI** |

---

## Job Overview

**Workflow: `build-and-test.yml`**

```mermaid
flowchart TD
    trigger["push / pull_request / release"]

    subgraph "build_wheels"
        matrix["4 OS × 3 Python versions\n(12 parallel jobs)"]
        cibw["cibuildwheel@v3.3.1"]
        abi3["abi3audit (cp312, cp313 only)"]
        upload_whl["upload-artifact: python-dist-{os}-{py_ver}\n(cp310, cp312 only)"]
        matrix --> cibw --> abi3 --> upload_whl
    end

    subgraph "build_sdist"
        alias_sdist["pipx run build --sdist\n(scripts/onnx-simplifier)"]
        main_sdist["pipx run build --sdist\n(root)"]
        test_sdist["install + smoke test both sdists"]
        upload_sdist["upload-artifact: python-dist-sdist"]
        alias_sdist --> main_sdist --> test_sdist --> upload_sdist
    end

    subgraph "upload_pypi"
        dl["download-artifact: python-dist-*"]
        test_pypi["Publish to Test PyPI\n(if refs/heads/master)"]
        prod_pypi["Publish to PyPI\n(if refs/tags/v*)"]
        dl --> test_pypi
        dl --> prod_pypi
    end

    trigger --> build_wheels
    trigger --> build_sdist
    build_wheels --> upload_pypi
    build_sdist --> upload_pypi
```

Sources: [.github/workflows/build-and-test.yml:12-138]()

---

## `build_wheels` Job

### Build Matrix

[.github/workflows/build-and-test.yml:28-33]()

| OS (`matrix.os`) | Runner |
|---|---|
| `ubuntu-24.04` | Linux x86-64 |
| `ubuntu-24.04-arm` | Linux ARM64 |
| `windows-2025` | Windows x86-64 |
| `macos-15` | macOS (Apple Silicon) |

Python selectors (`matrix.py_ver`): `cp310`, `cp312`, `cp313`

This produces up to 12 parallel build jobs.

### cibuildwheel Configuration

All wheel builds use `pypa/cibuildwheel@v3.3.1`. The relevant environment variables are set as job-level `env` and passed into the cibuildwheel environment.

[.github/workflows/build-and-test.yml:13-27]()

| Variable | Value | Purpose |
|---|---|---|
| `CIBW_ARCHS` | `native` | Build only for the runner's native architecture |
| `CIBW_BUILD_FRONTEND` | `pip; args: --no-build-isolation` | Invoke `setup.py` directly without build isolation |
| `CIBW_MANYLINUX_X86_64_IMAGE` | `manylinux_2_28` | Use GLIBC 2.28 Linux image for x86-64 |
| `CIBW_SKIP` | `*-win32 *-manylinux_i686 *-musllinux_*` | Skip 32-bit Windows, 32-bit Linux, and musl-libc builds |
| `CIBW_BEFORE_BUILD` | `pip install cmake ninja setuptools sccache` | Pre-install build tools inside each wheel environment |
| `CIBW_ENVIRONMENT` | `CMAKE_ARGS="-DONNX_USE_PROTOBUF_SHARED_LIBS=OFF" CMAKE_GENERATOR=Ninja CMAKE_CXX_COMPILER_LAUNCHER=sccache` | Configure static protobuf, Ninja generator, sccache compiler launcher |
| `CIBW_TEST_REQUIRES` | `pytest flake8 onnxruntime onnxscript==0.2.3` | Test dependencies installed in each wheel environment |
| `CIBW_BEFORE_TEST` | `pip install torch==2.6.0 torchvision==0.21.0 --index-url ...` | Install CPU-only PyTorch before running tests |
| `CIBW_TEST_COMMAND` | `pytest -v {project}/tests/test_python_api.py && onnxsim -h` | Run the full test suite and verify the CLI entry point |

The specific Python version(s) built in each job are controlled by:

```
CIBW_BUILD: "${{ matrix.py_ver }}-*"
```

[.github/workflows/build-and-test.yml:51-52]()

### sccache Integration

[.github/workflows/build-and-test.yml:26-27, 39]()

The workflow uses `mozilla-actions/sccache-action@v0.0.9` for C++ compiler caching. The GHA backend is enabled via:

- `SCCACHE_GHA_ENABLED: on`
- `ACTIONS_CACHE_SERVICE_V2: on`
- `CIBW_ENVIRONMENT_PASS_LINUX` forwards `SCCACHE_GHA_ENABLED`, `ACTIONS_RESULTS_URL`, `ACTIONS_RUNTIME_TOKEN`, and `ACTIONS_CACHE_SERVICE_V2` into the Linux container environment so the cache works inside the manylinux Docker image.

### Windows MSVC Setup

[.github/workflows/build-and-test.yml:45-48]()

On `windows-2025`, the `ilammy/msvc-dev-cmd@v1` action is run with `arch: amd64` before the build step. This sets up the MSVC compiler environment variables (`INCLUDE`, `LIB`, `PATH`) required by CMake.

### Version Stamping on Release

[.github/workflows/build-and-test.yml:40-44]()

When the trigger is a `refs/tags/v*` tag, the workflow patches `setup.py` to replace the placeholder version `0.0.0` with the actual release version derived from the tag, and sets `ONNXSIM_RELEASE=ON` in the environment. This causes `setup.py`'s `create_version` command to skip appending `.dev<count>` to the version string.

### ABI3 Audit

[.github/workflows/build-and-test.yml:53-57]()

For `cp312` and `cp313` builds only, `abi3audit` is run against the produced wheel:

```
abi3audit --strict -v --report ./wheelhouse/*.whl
```

This verifies that the wheel's C extension (`onnxsim_cpp2py_export.so`) uses only symbols from the stable ABI (`cp312` limited API tag). In `setup.py`, the `py_limited_api` flag is set when Python ≥ 3.12 is detected:

[setup.py:247-253]()

### Artifact Upload

[.github/workflows/build-and-test.yml:58-62]()

Wheels are uploaded with artifact name `python-dist-{os}-{py_ver}`. Notably, `cp313` wheels are **not uploaded** (the `if` condition excludes them), meaning the cp313 build runs for test coverage only and does not publish to PyPI.

---

## `build_sdist` Job

[.github/workflows/build-and-test.yml:64-109]()

This job builds two source distributions and smoke-tests both:

**Source distributions built:**

```mermaid
flowchart LR
    A["scripts/onnx-simplifier/\npyproject.toml"]
    B["root setup.py"]
    A -->|"pipx run build --sdist"| C["onnx_simplifier-*.tar.gz\n(alias package)"]
    B -->|"pipx run build --sdist"| D["onnxsim-*.tar.gz\n(main package)"]
    C --> E["install test:\nimport onnxsim"]
    D --> E
    C -->|"removed before upload"| F["not uploaded to PyPI"]
    D --> G["upload-artifact: python-dist-sdist"]
```

The `onnx-simplifier` package at `scripts/onnx-simplifier/pyproject.toml` is a thin alias — it declares a single dependency on `onnxsim`:

[scripts/onnx-simplifier/pyproject.toml:1-4]()

The smoke test installs each sdist, runs `python3 -c "import onnxsim; print(dir(onnxsim))"`, and uninstalls it. The alias sdist (`onnx_simplifier-*.tar.gz`) is deleted before the artifact upload step so it is not published to PyPI.

---

## `upload_pypi` Job

[.github/workflows/build-and-test.yml:111-138]()

This job runs only when the event is `push` or `release`. It downloads all artifacts matching `python-dist-*` into a single `dist/` directory (via `merge-multiple: true`) and then publishes based on the ref:

| Condition | Target |
|---|---|
| `github.ref == 'refs/heads/master'` | Test PyPI (`https://test.pypi.org/legacy/`) |
| `startsWith(github.ref, 'refs/tags/v')` | Production PyPI |

Authentication uses OIDC trusted publishing (`id-token: write` permission), so no API tokens are stored as secrets.

```mermaid
flowchart TD
    A["download-artifact\npattern: python-dist-*\nmerge-multiple: true"]
    A --> B{"github.ref?"}
    B -->|"refs/heads/master"| C["gh-action-pypi-publish\nrepository_url: test.pypi.org"]
    B -->|"refs/tags/v*"| D["gh-action-pypi-publish\n(production pypi.org)"]
    B -->|"pull_request ref"| E["(no upload)"]
```

Sources: [.github/workflows/build-and-test.yml:111-138]()

---

## Artifacts Summary

| Artifact Name Pattern | Contents | Condition |
|---|---|---|
| `python-dist-{os}-{py_ver}` | `.whl` for that OS/Python | All builds except `cp313` |
| `python-dist-sdist` | `onnxsim-*.tar.gz` | Always (on `build_sdist`) |

The `onnx_simplifier-*.tar.gz` alias sdist is tested locally within the `build_sdist` job but explicitly removed before upload.

---

# Page: Web App Deployment

# Web App Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/static.yml](.github/workflows/static.yml)
- [build_wasm.sh](build_wasm.sh)

</details>



This page documents the `static.yml` GitHub Actions workflow, which builds the WebAssembly module from source and deploys the browser-based ONNX simplifier to GitHub Pages. It covers the trigger conditions, build steps, caching strategy, artifact staging, and deployment guard.

For details about what the deployed web app does and how users interact with it, see [Web Interface](#4). For how the WASM module is built locally, see [WebAssembly Build](#6.2). For the separate workflow that builds and publishes Python packages, see [Build and Test Pipeline](#7.1).

---

## Triggers and Permissions

The workflow is defined in [.github/workflows/static.yml]().

**Triggers:**

| Event | Condition | Effect |
|---|---|---|
| `push` | Branch is `master` or `pages` | Full build + deploy |
| `workflow_dispatch` | Manual via Actions tab | Full build, deploy gated (see below) |

The `pages` branch allows staging deployments without merging to `master`.

**Token permissions** granted to the job:

| Permission | Level |
|---|---|
| `contents` | `read` |
| `pages` | `write` |
| `id-token` | `write` |

The `pages: write` and `id-token: write` permissions are required by the `actions/deploy-pages` action to authenticate the deployment.

Sources: [.github/workflows/static.yml:1-16]()

---

## Concurrency Control

[.github/workflows/static.yml:19-22]()

```yaml
concurrency:
  group: "pages"
  cancel-in-progress: true
```

Only one deployment runs at a time in the `pages` concurrency group. If a new run is queued while another is in-progress, the queued run is cancelled (but the in-progress run is allowed to complete). This prevents partial deployments from racing each other.

Sources: [.github/workflows/static.yml:19-22]()

---

## Job Structure

There is a single job named `deploy` that runs all steps in sequence on `ubuntu-latest`. The Emscripten version is pinned as a job-level environment variable.

**Emscripten version:** `5.0.0` (set at [.github/workflows/static.yml:33]())

**Title: Job Step Sequence**

```mermaid
flowchart TD
    T1["Checkout (submodules: recursive)"]
    T2["Setup Pages (actions/configure-pages@v5)"]
    T3["pip install cmake ninja"]
    T4["apt install protobuf-compiler"]
    T5["Prepare ccache timestamp"]
    T6["Restore ccache (actions/cache@v5)"]
    T7["Install + configure ccache\n(_EMCC_CCACHE=1)"]
    T8["Clone emsdk, install + activate\nEmscripten 5.0.0"]
    T9["./build_wasm.sh"]
    T10["Copy onnxsim.* → scripts/convertmodel"]
    T11["ccache -s (print stats)"]
    T12["Upload artifact (scripts/convertmodel)"]
    T13["Deploy to GitHub Pages\n(if event == push)"]

    T1 --> T2 --> T3 --> T4 --> T5 --> T6 --> T7 --> T8 --> T9 --> T10 --> T11 --> T12 --> T13
```

Sources: [.github/workflows/static.yml:34-79]()

---

## Emscripten Setup and WASM Build

[.github/workflows/static.yml:61-68]()

The Emscripten SDK is cloned fresh each run from `emscripten-core/emsdk` with `--depth 1`. The target version (`5.0.0`) is installed and activated, sourcing `emsdk_env.sh` to put `emcmake` on `PATH`.

`build_wasm.sh` is then invoked with `EMPROFILE=1`. The script:
1. Resolves `protoc` from `apt` or builds it from the onnx submodule's bundled scripts.
2. Downloads ONNX Runtime source (`v1.23.2`) if not cached.
3. Runs `emcmake cmake` with `Release` build type and `-sNO_DISABLE_EXCEPTION_CATCHING`.
4. Builds the `onnxsim_bin` CMake target, producing `onnxsim.js` and `onnxsim.wasm` in `build-wasm-node-OFF/`.

The `WITH_NODE_RAW_FS` flag defaults to `OFF` when `build_wasm.sh` is called without arguments, so the output directory is `build-wasm-node-OFF/`.

Sources: [.github/workflows/static.yml:61-68](), [build_wasm.sh:1-33]()

---

## Artifact Staging

After the build, the workflow stages the deployable content:

```bash
rm scripts/convertmodel/onnxsim.*
cp build-wasm-node-OFF/onnxsim.* scripts/convertmodel
```

[.github/workflows/static.yml:67-68]()

This removes any previously committed or stale WASM artifacts from the `scripts/convertmodel/` directory in the checked-out workspace, then replaces them with the freshly compiled `onnxsim.js` and `onnxsim.wasm` from the build output directory.

**Title: Artifact File Flow**

```mermaid
flowchart LR
    SRC["scripts/convertmodel/\ninterface.cpp\nindex.html\nworker.js"]
    BUILD["build-wasm-node-OFF/\nonnxsim.js\nonnxsim.wasm"]
    STAGED["scripts/convertmodel/\nindex.html\nworker.js\nonnxsim.js\nonnxsim.wasm"]
    ARTIFACT["GitHub Pages artifact\n(actions/upload-pages-artifact)"]
    PAGES["GitHub Pages\nonnxsim.github.io/onnxsim"]

    SRC -->|"static files"| STAGED
    BUILD -->|"cp onnxsim.*"| STAGED
    STAGED --> ARTIFACT --> PAGES
```

Sources: [.github/workflows/static.yml:67-79]()

---

## Caching Strategy

The workflow uses `ccache` to cache Emscripten compilation results across workflow runs.

**Title: ccache Integration with Emscripten**

```mermaid
flowchart TD
    ENV["_EMCC_CCACHE=1\nCCACHE_DIR=.ccache\nCCACHE_MAXSIZE=500M"]
    CACHE["actions/cache@v5\npath: .ccache\nkey: matrix.config.name-ccache-timestamp\nrestore-keys: matrix.config.name-ccache-"]
    EMCC["emcc (Emscripten compiler)"]
    CCACHE["ccache (compiler wrapper)"]

    ENV -->|"activates ccache for emcc"| EMCC
    CACHE -->|"restores .ccache dir"| CCACHE
    CCACHE -->|"wraps"| EMCC
```

| Variable | Value | Purpose |
|---|---|---|
| `_EMCC_CCACHE` | `1` | Tells Emscripten to route compiler calls through `ccache` |
| `CCACHE_DIR` | `${PWD}/.ccache` | Points ccache to the cached directory |
| `CCACHE_MAXSIZE` | `500M` | Limits cache size to 500 MB |

The cache key includes `matrix.config.name` and a timestamp, with a fallback `restore-keys` prefix that allows reusing the most recent cache even when the exact key doesn't match.

> **Note:** The workflow references `matrix.config.name` in the cache key ([.github/workflows/static.yml:51-53]()), but there is no build matrix defined in this job. In practice, `matrix.config.name` evaluates to an empty string, so the effective cache key is `-ccache-<timestamp>` and the restore key is `-ccache-`.

Sources: [.github/workflows/static.yml:43-59]()

---

## Deployment Guard

[.github/workflows/static.yml:76-79]()

```yaml
- name: Deploy to GitHub Pages
  id: deployment
  uses: actions/deploy-pages@v4
  if: ${{ github.event_name == 'push' }}
```

The `actions/deploy-pages` step is conditional on `github.event_name == 'push'`. When the workflow is triggered by `workflow_dispatch`, the artifact is still uploaded (allowing manual inspection), but the Pages deployment step is skipped. This prevents accidental overwrites of the production site when testing the build manually.

| Trigger | Artifact uploaded | Pages deployed |
|---|---|---|
| `push` to `master` or `pages` | Yes | Yes |
| `workflow_dispatch` | Yes | No |

Sources: [.github/workflows/static.yml:71-79]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnxsim/model_checking.py](onnxsim/model_checking.py)
- [onnxsim/onnx_simplifier.py](onnxsim/onnx_simplifier.py)
- [tests/test_python_api.py](tests/test_python_api.py)

</details>



This page describes the test suite for onnxsim, located in `tests/test_python_api.py`. It covers the central test helper, the categories of tests included, how CI skipping is handled, and how to run the tests locally. For information about the model validation logic that the tests exercise (random-input inference and output comparison), see [Model Validation and Output Comparison](#2.2). For information about the `simplify()` function parameters exercised by these tests, see [simplify() Function Reference](#2.1).

---

## Test Infrastructure

### Central Helper: `export_simplify_and_check_by_python_api`

All functional tests delegate to a single helper function, `export_simplify_and_check_by_python_api` [tests/test_python_api.py:14-37](). Its role is to encapsulate the full round-trip:

1. Export a `torch.nn.Module` to ONNX via `torch.onnx.export`
2. Optionally validate the exported model via an `is_model_valid` predicate
3. Call `onnxsim.simplify()` with `check_n=3` (three random-input verification passes)
4. Assert that `check_ok` is `True`
5. Return the simplified `onnx.ModelProto` for further structural assertions

The model path (not the `ModelProto` object) is passed to `onnxsim.simplify` [tests/test_python_api.py:35](). This is intentional: it allows the test to cover models larger than 2 GB without loading them fully into memory as Python objects.

**Signature:**

```
export_simplify_and_check_by_python_api(
    m: torch.nn.Module,
    input: Any,
    *,
    is_model_valid: Optional[Callable[[Any], bool]] = None,
    export_kwargs: Optional[Dict[str, Any]] = None,
    simplify_kwargs: Optional[Dict[str, Any]] = None,
) -> onnx.ModelProto
```

| Parameter | Purpose |
|---|---|
| `m` | The `torch.nn.Module` to export and simplify |
| `input` | Dummy input for `torch.onnx.export` |
| `is_model_valid` | Optional predicate to assert something about the pre-simplification model |
| `export_kwargs` | Passed verbatim to `torch.onnx.export` (e.g., `opset_version`, `dynamic_axes`) |
| `simplify_kwargs` | Passed verbatim to `onnxsim.simplify` (e.g., `include_subgraph`, `unused_output`, `test_input_shapes`) |

Sources: [tests/test_python_api.py:14-37]()

---

### CI Skip Decorator

Some tests are excluded from CI due to memory constraints (typically requiring several gigabytes of RAM). The helper `skip_in_ci()` [tests/test_python_api.py:44-47]() reads the `CI` environment variable. If that variable is set to a logically positive value (`"1"`, `"on"`, or `"true"` — checked case-insensitively by `str_is_logical_positive` [tests/test_python_api.py:40-41]()), the test is skipped with a `"memory limited"` reason message.

```python
# Applied as a decorator on memory-heavy tests:
@skip_in_ci()
def test_model_larger_than_2gb(): ...
```

Sources: [tests/test_python_api.py:40-47]()

---

## Test Flow Diagram

**Diagram: Test execution flow through the onnxsim stack**

```mermaid
flowchart TD
    T["pytest test function"]
    H["export_simplify_and_check_by_python_api()"]
    EXP["torch.onnx.export()\n→ writes tmp.onnx"]
    VALID["is_model_valid(model)\n(optional pre-check)"]
    SIM["onnxsim.simplify(model_fn, check_n=3, **simplify_kwargs)"]
    CPP["C.simplify() via cpp2py_export"]
    CHK["model_checking.compare()\n→ generate_rand_input → forward × 3"]
    ASSERT_OK["assert check_ok"]
    ASSERT_STRUCT["structural assertions\n(node count, op types, etc.)"]

    T --> H
    H --> EXP
    EXP --> VALID
    VALID --> SIM
    SIM --> CPP
    CPP --> SIM
    SIM --> CHK
    CHK --> SIM
    SIM --> ASSERT_OK
    ASSERT_OK --> ASSERT_STRUCT
```

Sources: [tests/test_python_api.py:14-37](), [onnxsim/onnx_simplifier.py:100-235](), [onnxsim/model_checking.py:15-185]()

---

## Test Categories

### Basic Constant Folding

These tests verify that pure constant subgraphs are folded away, leaving only the residual computation. They use `do_constant_folding=False` in `torch.onnx.export` to prevent PyTorch from pre-folding before the model even reaches onnxsim.

| Test | Module behavior | Expected result |
|---|---|---|
| `test_just_reshape` | `x.view(...)` with shape arithmetic | 1 node remaining |
| `test_a_model_not_need_simplification` | `x + 1` (no constant sub-expression) | 1 node remaining |
| `test_remove_unused_initializer` | `x + w.T` (transpose of parameter) | 1 node, 1 initializer |

`test_just_reshape` passes `do_constant_folding=False` [tests/test_python_api.py:61](). Without it, PyTorch itself would fold the shape constants before export, making the test trivial.

`test_remove_unused_initializer` uses `is_model_valid` to confirm that a `Transpose` node is present in the pre-simplification model [tests/test_python_api.py:231-233](), ensuring onnxsim actually performed the folding.

Sources: [tests/test_python_api.py:50-78](), [tests/test_python_api.py:217-237]()

---

### Subgraph Simplification

`test_exprimental_simplify_subgraph` [tests/test_python_api.py:80-102]() uses `torch.jit.script` to produce a model with an `If` operator (control flow with true/false branch subgraphs). It calls `simplify_kwargs={"include_subgraph": True}`.

The test comment notes that even with `include_subgraph=True`, onnxsim cannot fully simplify the conditional because a canonical pass in `onnx-optimizer` is needed. The test therefore only verifies that the output model is structurally valid and has the expected node counts in both branches [tests/test_python_api.py:88-102]():

- Top-level graph: 3 nodes
- True-branch subgraph: 2 nodes
- False-branch subgraph: 1 node

Sources: [tests/test_python_api.py:80-102]()

---

### Dynamic Input Shapes

`test_dynamic_batch_size` [tests/test_python_api.py:105-124]() exports a model with a dynamic batch dimension (`dynamic_axes={"input": {0: "batch_size"}}`), then passes `simplify_kwargs={"test_input_shapes": {"input": [2, 3, 4, 5]}}` to provide a concrete shape for the validation runs. This exercises the `test_input_shapes` path in `simplify()` and the `generate_rand_input` path in `model_checking.compare()`.

Sources: [tests/test_python_api.py:105-124](), [onnxsim/model_checking.py:100-129]()

---

### Unused Output Pruning

`test_unused_output` [tests/test_python_api.py:180-214]() defines a model with three independent output branches and passes `simplify_kwargs={"unused_output": ["output1", "output2"]}`. The resulting simplified model should retain only the computation path for `output0`, yielding 4 nodes.

This exercises `remove_unused_output()` in `onnx_simplifier.py` [onnxsim/onnx_simplifier.py:44-57]().

Sources: [tests/test_python_api.py:180-214](), [onnxsim/onnx_simplifier.py:44-57]()

---

### Optional Input Handling

`test_unset_optional_input` [tests/test_python_api.py:270-305]() constructs an ONNX model directly (without PyTorch) using `onnx.helper.make_node` and `onnx.helper.make_model`. The model has a `Resize` node with an empty string (`""`) for optional inputs. After simplification, all inputs are constant initializers, so the entire node should be folded into a single initializer.

This test does **not** use `export_simplify_and_check_by_python_api`; it calls `onnxsim.simplify(model, check_n=3)` directly [tests/test_python_api.py:300](), verifying that the model goes from 1 node and 2 initializers to 0 nodes and 1 initializer.

Sources: [tests/test_python_api.py:270-305]()

---

### `perform_optimization=False` Path

`test_perform_optimization_false` [tests/test_python_api.py:308-327]() verifies that calling `onnxsim.simplify(onnx_model, perform_optimization=False, skip_shape_inference=True)` does not raise an error and returns a non-`None` model. This tests the branch in `simplify()` where `skipped_optimizers` is set to `None` [onnxsim/onnx_simplifier.py:157-159]().

Sources: [tests/test_python_api.py:308-327](), [onnxsim/onnx_simplifier.py:157-159]()

---

### Large Model (>2 GB) — CI-Skipped

`test_model_larger_than_2gb` [tests/test_python_api.py:240-267]() defines a model with five `500 MB` parameters. The total model weight is `~2.5 GB`. This exercises the fallback path in `simplify()` that serializes to a temporary directory and uses `C.simplify_path()` instead of the in-memory `C.simplify()` [onnxsim/onnx_simplifier.py:215-234]().

This test is decorated with `@skip_in_ci()` and will not run in GitHub Actions.

Sources: [tests/test_python_api.py:240-267](), [onnxsim/onnx_simplifier.py:210-234]()

---

### torchvision Integration Tests — CI-Skipped

Several tests run `export_simplify_and_check_by_python_api` against real torchvision models. All are decorated with `@skip_in_ci()`.

| Test | Model | Notes |
|---|---|---|
| `test_torchvision_fasterrcnn_fpn` | `fasterrcnn_resnet50_fpn` | opset 11, `include_subgraph` excluded |
| `test_torchvision_maskrcnn_fpn_opset11` | `maskrcnn_resnet50_fpn` | opset 11 required |
| `test_torchvision_keypointrcnn_fpn` | `keypointrcnn_resnet50_fpn` | opset 11 required |
| `test_torchvision_shufflenet_v2` | `shufflenet_v2_x1_0` | segfaults in CI due to memory |
| `test_torchvision_mnasnet` | `mnasnet1_0` | segfaults in CI due to memory |
| `test_torchvision_deeplabv3` | `deeplabv3_resnet50` | — |

Sources: [tests/test_python_api.py:128-177]()

---

## Test-to-Code Entity Map

**Diagram: Test cases and the `onnxsim` code paths they exercise**

```mermaid
flowchart LR
    subgraph "tests/test_python_api.py"
        T1["test_just_reshape"]
        T2["test_a_model_not_need_simplification"]
        T3["test_exprimental_simplify_subgraph"]
        T4["test_dynamic_batch_size"]
        T5["test_unused_output"]
        T6["test_remove_unused_initializer"]
        T7["test_unset_optional_input"]
        T8["test_perform_optimization_false"]
        T9["test_model_larger_than_2gb\n(skip_in_ci)"]
        T10["test_torchvision_*\n(skip_in_ci)"]
    end

    subgraph "onnxsim/onnx_simplifier.py"
        SIM["simplify()"]
        RUO["remove_unused_output()"]
        RII["remove_initializer_from_input()"]
        PARSE["parse_size()"]
    end

    subgraph "onnxsim/model_checking.py"
        CMP["compare()"]
        GRI["generate_rand_input()"]
        FWD["forward()"]
    end

    subgraph "onnxsim/cpp2py_export.cc"
        CSIM["C.simplify()"]
        CPATH["C.simplify_path()"]
    end

    T1 --> SIM
    T2 --> SIM
    T3 --> SIM
    T4 --> SIM
    T5 --> RUO
    T5 --> SIM
    T6 --> RII
    T6 --> SIM
    T7 --> SIM
    T8 --> SIM
    T9 --> CPATH
    T10 --> SIM

    SIM --> CSIM
    SIM --> CMP
    CMP --> GRI
    CMP --> FWD
    T9 --> CPATH
```

Sources: [tests/test_python_api.py:1-329](), [onnxsim/onnx_simplifier.py:100-235](), [onnxsim/model_checking.py:15-185]()

---

## Test Summary Table

| Test | CI | Key assertion |
|---|---|---|
| `test_just_reshape` | ✅ runs | `len(graph.node) == 1` |
| `test_a_model_not_need_simplification` | ✅ runs | `len(graph.node) == 1` |
| `test_exprimental_simplify_subgraph` | ✅ runs | Subgraph node counts; model valid |
| `test_dynamic_batch_size` | ✅ runs | `len(graph.node) == 1` |
| `test_unused_output` | ✅ runs | `len(graph.node) == 4` |
| `test_remove_unused_initializer` | ✅ runs | `len(graph.node) == 1`, `len(graph.initializer) == 1` |
| `test_unset_optional_input` | ✅ runs | 0 nodes, 1 initializer |
| `test_perform_optimization_false` | ✅ runs | `model is not None` |
| `test_model_larger_than_2gb` | ⛔ skipped | `len(graph.node) == 1` |
| `test_torchvision_fasterrcnn_fpn` | ⛔ skipped | `check_ok == True` |
| `test_torchvision_maskrcnn_fpn_opset11` | ⛔ skipped | `check_ok == True` |
| `test_torchvision_keypointrcnn_fpn` | ⛔ skipped | `check_ok == True` |
| `test_torchvision_shufflenet_v2` | ⛔ skipped | `check_ok == True` |
| `test_torchvision_mnasnet` | ⛔ skipped | `check_ok == True` |
| `test_torchvision_deeplabv3` | ⛔ skipped | `check_ok == True` |

Sources: [tests/test_python_api.py:50-329]()

---

## Running Tests Locally

Tests use `pytest`. The following dependencies must be installed:

- `onnxsim` (built from source or installed)
- `torch`
- `torchvision`
- `pytest`
- `onnxruntime`

```bash
# From the repository root
pytest tests/test_python_api.py -v
```

To also run the CI-skipped tests (requires several GB of available RAM):

```bash
# Do not set CI=1 / CI=true in your environment
pytest tests/test_python_api.py -v
```

If the environment variable `CI` is set to `"1"`, `"on"`, or `"true"` (any casing), all tests decorated with `@skip_in_ci()` will be skipped automatically [tests/test_python_api.py:44-47]().

Sources: [tests/test_python_api.py:40-47]()