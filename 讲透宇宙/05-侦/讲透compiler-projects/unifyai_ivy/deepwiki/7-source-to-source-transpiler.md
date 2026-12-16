<!-- source: DeepWiki mcp.deepwiki.com · repo unifyai/ivy · page 7 Source-to-Source Transpiler · fetched 2026-11-19 -->

# Source-to-Source Transpiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/data_classes/array/conversions.py](ivy/data_classes/array/conversions.py)
- [ivy/functional/backends/jax/module.py](ivy/functional/backends/jax/module.py)
- [ivy/functional/backends/mxnet/module.py](ivy/functional/backends/mxnet/module.py)
- [ivy/functional/backends/numpy/module.py](ivy/functional/backends/numpy/module.py)
- [ivy/functional/backends/paddle/module.py](ivy/functional/backends/paddle/module.py)
- [ivy/functional/backends/tensorflow/module.py](ivy/functional/backends/tensorflow/module.py)
- [ivy/functional/frontends/jax/numpy/fft.py](ivy/functional/frontends/jax/numpy/fft.py)
- [ivy/functional/frontends/torch/nn/modules/module.py](ivy/functional/frontends/torch/nn/modules/module.py)
- [ivy/stateful/__init__.py](ivy/stateful/__init__.py)
- [ivy/stateful/converters.py](ivy/stateful/converters.py)
- [ivy/stateful/losses.py](ivy/stateful/losses.py)
- [ivy/stateful/utilities.py](ivy/stateful/utilities.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_fft.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_fft.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_stateful/test_converters.py](ivy_tests/test_ivy/test_stateful/test_converters.py)
- [ivy_tests/test_ivy/test_stateful/test_losses.py](ivy_tests/test_ivy/test_stateful/test_losses.py)
- [pyproject.toml](pyproject.toml)

</details>



The `ivy.transpile` pipeline is an AST-based (Abstract Syntax Tree) engine designed to convert code written in one ML framework (e.g., PyTorch) directly into the source code of another framework (e.g., JAX or TensorFlow). Unlike the [Graph Tracer](#6), which logs operations during execution to build a DAG, the transpiler performs static analysis and transformation of Python source code.

## High-Level Pipeline

The transpilation process follows a three-stage transformation logic that leverages Ivy's [Framework Frontends](#4) and [Core Architecture: Backend System](#2) as intermediate representations.

1.  **Source to Frontend IR**: The original source code (e.g., PyTorch) is parsed into an AST. Transformers map native calls to Ivy's frontend implementations (e.g., `torch.add` becomes `ivy.functional.frontends.torch.add`).
2.  **Frontend to Ivy Core**: The frontend calls are simplified into Ivy's core functional API (`ivy.add`).
3.  **Ivy Core to Target**: The Ivy core calls are mapped to the target framework's native API (e.g., `jax.numpy.add`).

### The Translator Class
The `Translator` class coordinates these transformations, managing the flow from raw source to the final transformed output. It utilizes specific configurations to determine how imports, function calls, and classes should be renamed or restructured.

*   **For details on the orchestration layer, see [Translation Configurations & Caching](#7.2).**

| Component | Role | Source |
| :--- | :--- | :--- |
| `ivy.transpile` | Entry point for source-to-source translation. | [ivy/utils/backend/handler.py:40-43]() |
| `Translator` | Orchestrates AST transformation passes. | [ivy/stateful/converters.py:64-77]() |
| `to_ivy_module` | Converts native modules to Ivy modules for stateful transpilation. | [ivy/stateful/converters.py:15-61]() |

**Sources:**
- [ivy/utils/backend/handler.py:40-54]()
- [ivy/stateful/converters.py:15-61]()
- [ivy/stateful/converters.py:64-204]()

---

## AST Transformation Pipeline

The core of the transpiler resides in a suite of specialized `Transformer` classes. These classes inherit from a base pattern and perform targeted modifications to the AST.

### Key Transformers
*   **Canonicalization**: Standardizes code patterns (e.g., converting all arguments to keyword arguments where possible).
*   **Rename Transformer**: Replaces framework-specific function calls with Ivy equivalents.
*   **Method Transformer**: Handles the conversion of framework-specific object methods (e.g., `tensor.add(x)`) into functional calls.
*   **Stateful Conversion**: Converts native model classes (like `torch.nn.Module` or `tf.keras.Model`) into `ivy.Module` equivalents, ensuring weights and buffers are synchronized.

*   **For a deep dive into individual transformers, see [AST Transformation Pipeline](#7.1).**

### Bridge: Natural Language to Code Entity Space (AST Logic)

```mermaid
graph TD
    subgraph "Source Code (AST)"
        A["torch.add(x, y)"]
        B["model.forward(x)"]
    end

    subgraph "Transformation Engine"
        C["RenameTransformer"]
        D["MethodTransformer"]
        E["ModuleConverters"]
    end

    subgraph "Ivy Code Entity Space"
        F["ivy.functional.frontends.torch.add"]
        G["ivy.Module.forward"]
        H["to_ivy_module"]
    end

    A --> C
    C --> F
    B --> D
    D --> G
    E --> H
```
**Sources:**
- [ivy/stateful/converters.py:15-61]()
- [ivy/stateful/utilities.py:65-97]()

---

## Weight & State Synchronization

Transpiling stateful code (Models/Layers) requires more than just logic conversion; it requires migrating parameters. Ivy provides utilities to transpose weights between formats (e.g., `Conv2D` weight shapes differing between PyTorch `[out, in, h, w]` and TensorFlow `[h, w, in, out]`).

### Transposition Logic
Functions like `transpose_weights_pt_to_tf_jax` and `transpose_weights_tf_jax_to_pt` handle the mathematical reordering of tensor dimensions during the conversion process.

| Function | Direction | Purpose |
| :--- | :--- | :--- |
| `transpose_weights_pt_to_tf_jax` | Torch -> TF/JAX | Adjusts Conv and Linear weights for JAX/TF backends. |
| `transpose_weights_tf_jax_to_pt` | TF/JAX -> Torch | Reverts weights to Torch-compatible dimension ordering. |
| `_sync_models_torch_and_jax` | Torch <-> JAX | High-level utility for parameter and buffer synchronization. |

**Sources:**
- [ivy/stateful/utilities.py:65-97]()
- [ivy/stateful/utilities.py:100-132]()
- [ivy/stateful/utilities.py:134-165]()

---

## Usage Example

The transpiler is typically invoked via `ivy.transpile`, specifying the object to convert and the target framework.

```python
import torch
import ivy

def torch_fn(x):
    return torch.add(x, x)

# Transpile the PyTorch function to JAX source code
jax_fn = ivy.transpile(torch_fn, to="jax")

# The resulting jax_fn now executes using jax.numpy
import jax.numpy as jnp
x = jnp.array([1.0])
res = jax_fn(x)
```

### System Architecture: Transpilation Flow

```mermaid
flowchart LR
    subgraph "Input Space"
        Source["Native Python Code"]
        Weights["Native Weights"]
    end

    subgraph "Transpiler Core"
        direction TB
        AST["AST Parser"]
        Passes["Transformation Passes (7.1)"]
        Conv["ModuleConverters (5.3)"]
    end

    subgraph "Output Space"
        Target["Target Framework Code"]
        SyncedWeights["Transposed Weights"]
    end

    Source --> AST
    AST --> Passes
    Weights --> Conv
    Passes --> Target
    Conv --> SyncedWeights
```

**Sources:**
- [ivy/stateful/converters.py:15-61]()
- [ivy/utils/backend/handler.py:195-226]()
- [docs/overview/design/building_blocks.rst:92-168]()

---

