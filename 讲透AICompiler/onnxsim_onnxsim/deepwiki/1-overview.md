<!-- source: DeepWiki mcp.deepwiki.com · repo onnxsim/onnxsim · page 1 Overview · fetched 2026-11-17 -->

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

