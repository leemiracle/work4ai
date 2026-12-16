<!-- source: DeepWiki mcp.deepwiki.com · repo unifyai/ivy · page 1 Ivy Overview · fetched 2026-11-19 -->

# Ivy Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [docs/_templates/data_module.rst](docs/_templates/data_module.rst)
- [docs/_templates/top_data_module.rst](docs/_templates/top_data_module.rst)
- [docs/index.rst](docs/index.rst)
- [docs/overview/api_key.rst](docs/overview/api_key.rst)
- [docs/overview/contributing.rst](docs/overview/contributing.rst)
- [docs/overview/contributing/error_handling.rst](docs/overview/contributing/error_handling.rst)
- [docs/overview/deep_dive/ivy_frontends.rst](docs/overview/deep_dive/ivy_frontends.rst)
- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [docs/overview/get_started.rst](docs/overview/get_started.rst)
- [docs/overview/one_liners.rst](docs/overview/one_liners.rst)
- [docs/overview/one_liners/transpile.rst](docs/overview/one_liners/transpile.rst)
- [docs/overview/related_work/ivy_vs_onnx.rst](docs/overview/related_work/ivy_vs_onnx.rst)
- [ivy/_version.py](ivy/_version.py)
- [ivy/functional/frontends/tensorflow/python/__init__.py](ivy/functional/frontends/tensorflow/python/__init__.py)
- [ivy/functional/frontends/tensorflow/python/ops/__init__.py](ivy/functional/frontends/tensorflow/python/ops/__init__.py)
- [ivy/transpiler/exceptions/exceptions.py](ivy/transpiler/exceptions/exceptions.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/binaries.py](ivy/utils/binaries.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



Ivy is a unified machine learning framework designed to enable complete interoperability between existing ML libraries such as **PyTorch**, **TensorFlow**, **JAX**, and **NumPy**. Its primary mission is to allow developers to convert models, tools, and libraries between frameworks seamlessly, effectively breaking down the silos created by framework-specific APIs [README.md:31-34]().

Ivy acts as both a **unified functional API** and a **source-to-source transpiler**. By providing a superset of operations that map to all supported backends, Ivy allows code written in one framework to run efficiently on any other [README.md:85-95]().

### The Multi-Framework Landscape
The diagram below illustrates how Ivy sits at the center of the ML ecosystem, bridging the gap between various frontend APIs and backend execution engines.

**Ivy Ecosystem Connectivity**
```mermaid
graph TD
    subgraph Frontends ["Frontends (Source Code)"]
        [torch_frontend] -- "torch.mul" --> [Ivy_Core]
        [tf_frontend] -- "tf.math.abs" --> [Ivy_Core]
        [jax_frontend] -- "jax.lax.add" --> [Ivy_Core]
        [numpy_frontend] -- "np.mean" --> [Ivy_Core]
    end

    subgraph [Ivy_Core]
        [ivy.functional.ivy]
        [ivy.trace_graph]
        [ivy.transpile]
    end

    subgraph Backends ["Backends (Execution)"]
        [Ivy_Core] -- "dispatch" --> [torch_backend]
        [Ivy_Core] -- "dispatch" --> [tf_backend]
        [Ivy_Core] -- "dispatch" --> [jax_backend]
        [Ivy_Core] -- "dispatch" --> [numpy_backend]
    end

    [torch_frontend]:::code
    [tf_frontend]:::code
    [jax_frontend]:::code
    [numpy_frontend]:::code
    [torch_backend]:::code
    [tf_backend]:::code
    [jax_backend]:::code
    [numpy_backend]:::code
    [ivy.functional.ivy]:::code

    classDef code font-family:monospace,fill:none,stroke:#333;
```
Sources: [README.md:31-56](), [docs/overview/deep_dive/ivy_frontends.rst:23-30](), [ivy/utils/backend/handler.py:146-193]()

---

## Key Architectural Pillars

Ivy's architecture is built on five major subsystems that work in concert to provide framework independence.

### 1. Unified Functional API
The `ivy.functional.ivy` namespace contains a comprehensive set of framework-agnostic operations. These functions are categorized into domains such as `creation`, `manipulation`, `linear_algebra`, and `layers` [docs/index.rst:62-69](). When an Ivy function is called, it identifies the current backend and dispatches the operation to the corresponding backend-specific implementation [ivy/utils/backend/handler.py:146-193]().

### 2. Backend Dispatch System
The backend system manages how Ivy interacts with native frameworks. It uses a `backend_stack` to track the active execution engine and a `_wrap_function` pipeline to handle data conversion (e.g., converting native tensors to `ivy.Array` and back) [ivy/utils/backend/handler.py:20-25](), [ivy/func_wrapper.py:13-13]().
*   For details, see [Core Architecture: Backend System](#2).

### 3. Framework Frontends
Frontends are compatibility layers that mimic the API of other frameworks (e.g., `ivy.functional.frontends.torch`). They allow users to run native PyTorch or TensorFlow code as if it were Ivy code by mapping native calls to Ivy's internal functional API [docs/overview/deep_dive/ivy_frontends.rst:31-38]().
*   For details, see [Framework Frontends](#4).

### 4. Graph Tracer
The `ivy.trace_graph` utility traces arbitrary Python or framework-specific code into an optimized Directed Acyclic Graph (DAG) of Ivy operations [README.md:125-143](). This is essential for removing Python overhead and preparing code for transpilation.
*   For details, see [Graph Tracer](#6).

### 5. Source-to-Source Transpiler
The `ivy.transpile` function is the highest-level tool in the ecosystem. It uses AST (Abstract Syntax Tree) transformations to convert source code from one framework directly into the source code of another (e.g., converting a `torch.nn.Module` into a `tf.keras.Model`) [README.md:103-123]().
*   For details, see [Source-to-Source Transpiler](#7).

---

## Subsystem Relationships

The following diagram maps the logical flow of a transpilation or execution task to the specific code entities responsible for each step.

**Logical Flow to Code Entity Mapping**
```mermaid
graph LR
    [User_Code] -- "1. Call" --> [ivy.transpile]
    [ivy.transpile] -- "2. Trace" --> [ivy.trace_graph]
    [ivy.trace_graph] -- "3. Log Ops" --> [_wrap_function_for_op_logging]
    
    subgraph "Execution & Dispatch"
        [ivy.functional.ivy.add] -- "4. Dispatch" --> [current_backend]
        [current_backend] -- "5. Resolve" --> [backend_stack]
        [backend_stack] -- "6. Execute" --> [ivy.functional.backends.torch.add]
    end

    [ivy.transpile]:::code
    [ivy.trace_graph]:::code
    [_wrap_function_for_op_logging]:::code
    [ivy.functional.ivy.add]:::code
    [current_backend]:::code
    [backend_stack]:::code
    [ivy.functional.backends.torch.add]:::code

    classDef code font-family:monospace,fill:none,stroke:#333;
```
Sources: [README.md:153-159](), [ivy/utils/backend/handler.py:20-25](), [ivy/utils/backend/handler.py:146-160](), [ivy/func_wrapper.py:13-13]()

---

## Child Sections for Deeper Reading

For more specific information on setting up the project or understanding the underlying design philosophy, refer to the child pages below:

*   **[Getting Started & Project Setup](#1.1)**
    Covers installation via `pip install ivy` or source, environment configuration, and basic backend selection [README.md:60-81](), [docs/overview/get_started.rst:1-44]().
*   **[Design Philosophy & Architecture](#1.2)**
    Explains why Ivy uses a superset API, how it handles the frontend/backend split, and the logic behind backend wrapping vs. composition [docs/overview/design.rst:47-47](), [docs/overview/deep_dive/ivy_frontends.rst:23-30]().

---

