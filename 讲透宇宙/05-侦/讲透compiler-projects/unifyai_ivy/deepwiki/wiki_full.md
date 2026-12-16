# Page: Ivy Overview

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

# Page: Getting Started & Project Setup

# Getting Started & Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/commit-tests.yml](.github/workflows/commit-tests.yml)
- [.github/workflows/duplication.yml](.github/workflows/duplication.yml)
- [.github/workflows/full-integration-tests.yml](.github/workflows/full-integration-tests.yml)
- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)
- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-docstrings.yml](.github/workflows/test-docstrings.yml)
- [.github/workflows/test-frontends.yml](.github/workflows/test-frontends.yml)
- [.github/workflows/test-transpiler.yml](.github/workflows/test-transpiler.yml)
- [CITATION.cff](CITATION.cff)
- [docs/_templates/functional_module.rst](docs/_templates/functional_module.rst)
- [docs/_templates/top_data_toc.rst](docs/_templates/top_data_toc.rst)
- [docs/_templates/top_functional_module.rst](docs/_templates/top_functional_module.rst)
- [docs/_templates/top_functional_toc.rst](docs/_templates/top_functional_toc.rst)
- [docs/_templates/top_ivy_toc.rst](docs/_templates/top_ivy_toc.rst)
- [docs/overview/contributing/building_the_docs.rst](docs/overview/contributing/building_the_docs.rst)
- [docs/overview/contributing/open_tasks.rst](docs/overview/contributing/open_tasks.rst)
- [docs/overview/contributing/setting_up.rst](docs/overview/contributing/setting_up.rst)
- [docs/overview/contributing/the_basics.rst](docs/overview/contributing/the_basics.rst)
- [docs/overview/deep_dive/array_api_tests.rst](docs/overview/deep_dive/array_api_tests.rst)
- [docs/overview/deep_dive/arrays.rst](docs/overview/deep_dive/arrays.rst)
- [docs/overview/deep_dive/backend_setting.rst](docs/overview/deep_dive/backend_setting.rst)
- [docs/overview/deep_dive/building_the_docs_pipeline.rst](docs/overview/deep_dive/building_the_docs_pipeline.rst)
- [docs/overview/deep_dive/containers.rst](docs/overview/deep_dive/containers.rst)
- [docs/overview/deep_dive/data_types.rst](docs/overview/deep_dive/data_types.rst)
- [docs/overview/deep_dive/devices.rst](docs/overview/deep_dive/devices.rst)
- [docs/overview/deep_dive/docstring_examples.rst](docs/overview/deep_dive/docstring_examples.rst)
- [docs/overview/deep_dive/docstrings.rst](docs/overview/deep_dive/docstrings.rst)
- [docs/overview/deep_dive/exception_handling.rst](docs/overview/deep_dive/exception_handling.rst)
- [docs/overview/deep_dive/formatting.rst](docs/overview/deep_dive/formatting.rst)
- [docs/overview/deep_dive/function_arguments.rst](docs/overview/deep_dive/function_arguments.rst)
- [docs/overview/deep_dive/function_types.rst](docs/overview/deep_dive/function_types.rst)
- [docs/overview/deep_dive/function_wrapping.rst](docs/overview/deep_dive/function_wrapping.rst)
- [docs/overview/deep_dive/gradients.rst](docs/overview/deep_dive/gradients.rst)
- [docs/overview/deep_dive/inplace_updates.rst](docs/overview/deep_dive/inplace_updates.rst)
- [docs/overview/deep_dive/ivy_frontends_tests.rst](docs/overview/deep_dive/ivy_frontends_tests.rst)
- [docs/overview/deep_dive/ivy_tests.rst](docs/overview/deep_dive/ivy_tests.rst)
- [docs/overview/deep_dive/navigating_the_code.rst](docs/overview/deep_dive/navigating_the_code.rst)
- [docs/overview/deep_dive/superset_behaviour.rst](docs/overview/deep_dive/superset_behaviour.rst)
- [docs/overview/faq.rst](docs/overview/faq.rst)
- [docs/overview/glossary.rst](docs/overview/glossary.rst)
- [docs/partial_conf.py](docs/partial_conf.py)
- [ivy/data_classes/container/__init__.py](ivy/data_classes/container/__init__.py)
- [ivy/data_classes/container/base.py](ivy/data_classes/container/base.py)
- [ivy/functional/frontends/numpy/random/functions.py](ivy/functional/frontends/numpy/random/functions.py)
- [ivy/functional/frontends/paddle/fft.py](ivy/functional/frontends/paddle/fft.py)
- [ivy/functional/frontends/paddle/nn/functional/norm.py](ivy/functional/frontends/paddle/nn/functional/norm.py)
- [ivy_tests/conftest.py](ivy_tests/conftest.py)
- [ivy_tests/test_integrations/helpers.py](ivy_tests/test_integrations/helpers.py)
- [ivy_tests/test_integrations/test_kornia.py](ivy_tests/test_integrations/test_kornia.py)
- [ivy_tests/test_ivy/helpers/available_frameworks.py](ivy_tests/test_ivy/helpers/available_frameworks.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_random/test_functions.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_random/test_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_fft.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_fft.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_norm.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_norm.py)
- [requirements/optional.txt](requirements/optional.txt)
- [requirements/requirements.txt](requirements/requirements.txt)
- [scripts/run_tests_from_diff.py](scripts/run_tests_from_diff.py)
- [scripts/shell/run_integration_tests.sh](scripts/shell/run_integration_tests.sh)
- [scripts/shell/run_transpiler_tests.sh](scripts/shell/run_transpiler_tests.sh)
- [scripts/test_dependencies.py](scripts/test_dependencies.py)

</details>



This page provides the technical requirements and procedural steps for setting up a development environment for the Ivy framework. It covers installation, backend configuration, and the workflows required for contributing to the codebase.

## Environment Setup & Installation

Ivy is designed to be used with the latest source code due to its rapid development cycle. While stable versions are available on PyPI, developers are encouraged to work directly from a forked repository [docs/overview/contributing/setting_up.rst:91-93]().

### Requirements
Ivy separates its dependencies into core requirements and optional framework-specific dependencies.
*   **Core Dependencies**: Essential packages including `numpy`, `einops`, `packaging`, and `tqdm` [requirements/requirements.txt:1-13]().
*   **Optional Dependencies**: Required for specific backends (e.g., `torch`, `tensorflow`, `jax`, `paddlepaddle`) and testing utilities like `hypothesis` and `pytest` [requirements/optional.txt:1-22]().

### Local Installation
The recommended setup involves creating a virtual environment (using `conda` or `venv`) and installing Ivy in editable mode [docs/overview/contributing/setting_up.rst:102-125]().

```bash
# Clone the repository with submodules
git clone --recurse-submodules https://github.com/YOUR_USERNAME/ivy.git
cd ivy

# Create and activate environment
conda create --name ivy_dev python=3.10.0
conda activate ivy_dev

# Install Ivy in editable mode
pip install -e .

# Install framework-specific dependencies
pip install -r requirements/optional.txt
```
Sources: [docs/overview/contributing/setting_up.rst:20-45](), [docs/overview/contributing/setting_up.rst:102-150](), [requirements/requirements.txt:1-13](), [requirements/optional.txt:1-22]()

## Selecting and Setting a Backend

Ivy's core functionality depends on dispatching operations to a specific backend framework. The backend can be set globally or within a context manager.

### Backend Initialization Data Flow
The following diagram illustrates how Ivy resolves a functional call by dispatching to the active backend.

**Diagram: Backend Dispatch Mechanism**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCode["User calls ivy.matmul"]
        ActiveBackend["Active Backend (e.g. PyTorch)"]
    end

    subgraph "Code Entity Space"
        [ivy.matmul] --> [ivy.backend_stack]
        [ivy.backend_stack] --> [ivy.current_backend]
        [ivy.current_backend] --> |"Resolves to"| [ivy.functional.backends.torch.matmul]
        [ivy.functional.backends.torch.matmul] --> [Native_Torch_Function]
    end

    UserCode -.-> [ivy.matmul]
    ActiveBackend -.-> [ivy.current_backend]
```
Sources: [docs/overview/contributing/setting_up.rst:163-164](), [ivy/data_classes/container/base.py:135-138]()

## Contributing Workflow

Contributors interact with the Ivy project through a structured "ToDo List Issue" system on GitHub [docs/overview/contributing/the_basics.rst:48-55]().

### Development Lifecycle
1.  **Task Allocation**: Find an unassigned task in a `ToDo` list issue and create a new sub-task issue [docs/overview/contributing/the_basics.rst:55-63]().
2.  **Pre-Commit Hooks**: Ivy uses `pre-commit` to enforce linting (Ruff, Black) before code is committed [docs/overview/contributing/setting_up.rst:47-67]().
3.  **Testing**: All new functions must be verified using the Ivy testing suite, which heavily utilizes `hypothesis` for property-based testing [ivy_tests/conftest.py:76-123]().

**Diagram: Contribution to CI Pipeline**
```mermaid
sequenceDiagram
    participant Dev as Contributor
    participant PC as Pre-Commit Hook
    participant GH as GitHub Actions (CI)
    
    Dev->>PC: git commit
    PC->>PC: [ruff/black]
    Dev->>GH: git push (Pull Request)
    GH->>GH: [test-frontends.yml]
    GH->>GH: [test-transpiler.yml]
    GH->>GH: [commit-tests.yml]
```
Sources: [docs/overview/contributing/setting_up.rst:47-67](), [.github/workflows/test-transpiler.yml:1-12](), [.github/workflows/commit-tests.yml:1-5]()

## Continuous Integration (CI) Workflows

Ivy employs a robust CI suite to ensure cross-framework compatibility and prevent regressions.

| Workflow | Purpose | File Reference |
| :--- | :--- | :--- |
| **Transpiler Tests** | Validates AST transformations and translations between frameworks. | [.github/workflows/test-transpiler.yml]() |
| **Frontend Tests** | Ensures frontend functions (e.g., `ivy.functional.frontends.numpy`) match native behavior. | [.github/workflows/test-frontends.yml]() |
| **Release Workflow** | Orchestrates deployment to PyPI upon new releases. | [.github/workflows/release.yml]() |
| **Integration Tests** | Tests Ivy against external libraries like Kornia. | [.github/workflows/integration-tests.yml]() |

### Test Configuration
The testing infrastructure uses `pytest` and `hypothesis`. Configuration for these tests, including the number of examples and deadlines, is managed in `ivy_tests/conftest.py` [ivy_tests/conftest.py:34-73]().

Sources: [.github/workflows/test-transpiler.yml:1-131](), [.github/workflows/release.yml:1-16](), [ivy_tests/conftest.py:34-73]()

---

# Page: Design Philosophy & Architecture

# Design Philosophy & Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/contributing/open_tasks.rst](docs/overview/contributing/open_tasks.rst)
- [docs/overview/contributing/setting_up.rst](docs/overview/contributing/setting_up.rst)
- [docs/overview/contributing/the_basics.rst](docs/overview/contributing/the_basics.rst)
- [docs/overview/deep_dive/array_api_tests.rst](docs/overview/deep_dive/array_api_tests.rst)
- [docs/overview/deep_dive/arrays.rst](docs/overview/deep_dive/arrays.rst)
- [docs/overview/deep_dive/backend_setting.rst](docs/overview/deep_dive/backend_setting.rst)
- [docs/overview/deep_dive/containers.rst](docs/overview/deep_dive/containers.rst)
- [docs/overview/deep_dive/data_types.rst](docs/overview/deep_dive/data_types.rst)
- [docs/overview/deep_dive/devices.rst](docs/overview/deep_dive/devices.rst)
- [docs/overview/deep_dive/docstring_examples.rst](docs/overview/deep_dive/docstring_examples.rst)
- [docs/overview/deep_dive/docstrings.rst](docs/overview/deep_dive/docstrings.rst)
- [docs/overview/deep_dive/exception_handling.rst](docs/overview/deep_dive/exception_handling.rst)
- [docs/overview/deep_dive/formatting.rst](docs/overview/deep_dive/formatting.rst)
- [docs/overview/deep_dive/function_arguments.rst](docs/overview/deep_dive/function_arguments.rst)
- [docs/overview/deep_dive/function_types.rst](docs/overview/deep_dive/function_types.rst)
- [docs/overview/deep_dive/function_wrapping.rst](docs/overview/deep_dive/function_wrapping.rst)
- [docs/overview/deep_dive/gradients.rst](docs/overview/deep_dive/gradients.rst)
- [docs/overview/deep_dive/inplace_updates.rst](docs/overview/deep_dive/inplace_updates.rst)
- [docs/overview/deep_dive/ivy_frontends_tests.rst](docs/overview/deep_dive/ivy_frontends_tests.rst)
- [docs/overview/deep_dive/ivy_tests.rst](docs/overview/deep_dive/ivy_tests.rst)
- [docs/overview/deep_dive/navigating_the_code.rst](docs/overview/deep_dive/navigating_the_code.rst)
- [docs/overview/deep_dive/superset_behaviour.rst](docs/overview/deep_dive/superset_behaviour.rst)
- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/__init__.py](ivy/__init__.py)
- [ivy/func_wrapper.py](ivy/func_wrapper.py)
- [ivy/functional/backends/jax/__init__.py](ivy/functional/backends/jax/__init__.py)
- [ivy/functional/backends/mxnet/__init__.py](ivy/functional/backends/mxnet/__init__.py)
- [ivy/functional/backends/numpy/__init__.py](ivy/functional/backends/numpy/__init__.py)
- [ivy/functional/backends/tensorflow/__init__.py](ivy/functional/backends/tensorflow/__init__.py)
- [ivy/functional/backends/torch/__init__.py](ivy/functional/backends/torch/__init__.py)
- [ivy/functional/ivy/__init__.py](ivy/functional/ivy/__init__.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_misc/test_shape.py](ivy_tests/test_ivy/test_misc/test_shape.py)
- [pyproject.toml](pyproject.toml)

</details>



This page outlines the core design decisions that govern the Ivy codebase. Ivy is built to be a unified machine learning framework that enables code portability across PyTorch, TensorFlow, JAX, and NumPy. It achieves this through a unique "superset" API design, a sophisticated backend dispatch mechanism, and a source-to-source transpilation pipeline.

## 1. The Superset API Philosophy

Ivy’s primary design goal is to provide a unified functional API (`ivy.functional.ivy`) that acts as a superset of all major ML frameworks. Unlike other wrappers that target a "lowest common denominator," Ivy aims to support the union of all behaviors found in the supported backends [docs/overview/deep_dive/superset_behaviour.rst:1-10]().

### Backend Wrapping vs. Composition
Ivy functions are implemented in two ways:
1.  **Backend-Specific Implementations:** Operations that have native counterparts in frameworks (e.g., `torch.add`, `tf.add`) are implemented in the backend folders [ivy/functional/backends/torch/__init__.py:168-170]().
2.  **Compositional Implementations:** If a backend lacks a native implementation for an Ivy function, Ivy provides a "compositional" version built from other existing Ivy functions [ivy/utils/backend/handler.py:206-213]().

### Data Structure Unification
Ivy introduces unified wrappers for fundamental ML primitives:
*   **`ivy.Array`**: A unified array class that wraps native tensors (e.g., `torch.Tensor`, `tf.Tensor`) [ivy/__init__.py:80-81]().
*   **`ivy.Container`**: A recursive, dictionary-like structure used for managing model weights or nested data [ivy/__init__.py:76-77]().
*   **`ivy.Dtype` & `ivy.Device`**: Unified string-based representations for data types and compute devices [ivy/__init__.py:117-133](), [ivy/__init__.py:104-114]().

**Sources:** [ivy/__init__.py:76-133](), [ivy/utils/backend/handler.py:202-213](), [docs/overview/deep_dive/superset_behaviour.rst:1-10]()

---

## 2. Architecture Overview: The Frontend/Backend Split

Ivy acts as a bridge between "Frontends" (the API the user writes in) and "Backends" (the engine that executes the code).

### The Dispatch Mechanism
When an Ivy function is called, the `current_backend` function determines which framework implementation to use based on a global stack or the types of the input arguments [ivy/utils/backend/handler.py:146-192]().

### System Flow: Bridging Entities
The following diagram illustrates how high-level concepts map to specific code entities during execution.

**Entity Mapping: Call Dispatch to Backend Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCall["User calls ivy.add"]
        DispatchLogic["Determine Backend"]
        DecoratorChain["Apply Logic (Dtype, Device, etc.)"]
        NativeExec["Execute Framework Code"]
    end

    subgraph "Code Entity Space"
        ivy_add["ivy.functional.ivy.elementwise.add"]
        backend_handler["ivy.utils.backend.handler.current_backend"]
        fn_wrapper["ivy.func_wrapper._wrap_function"]
        FN_DECORATORS["ivy.func_wrapper.FN_DECORATORS"]
        torch_add["ivy.functional.backends.torch.elementwise.add"]
    end

    UserCall --> ivy_add
    DispatchLogic --> backend_handler
    DecoratorChain --> fn_wrapper
    fn_wrapper --> FN_DECORATORS
    NativeExec --> torch_add

    ivy_add -.-> backend_handler
    backend_handler -.-> fn_wrapper
    fn_wrapper -.-> torch_add
```
**Sources:** [ivy/utils/backend/handler.py:146-192](), [ivy/func_wrapper.py:17-39](), [ivy/functional/backends/torch/__init__.py:168-170]()

---

## 3. The Function Wrapping Pipeline

A core architectural pillar is the `FN_DECORATORS` pipeline. Every backend function is wrapped to ensure consistent behavior across frameworks. This pipeline handles array conversion, out-argument support, and data type inference.

| Decorator Name | Purpose |
| :--- | :--- |
| `handle_nestable` | Allows the function to accept `ivy.Container` and apply the op to every leaf [ivy/func_wrapper.py:33](). |
| `inputs_to_native_arrays` | Converts `ivy.Array` to native framework tensors (e.g., `torch.Tensor`) [ivy/func_wrapper.py:25](). |
| `infer_dtype` | Automatically determines the output dtype if not provided [ivy/func_wrapper.py:20](). |
| `handle_device` | Ensures the operation happens on the correct compute device [ivy/func_wrapper.py:19](). |
| `outputs_to_ivy_arrays` | Converts native results back into `ivy.Array` for the user [ivy/func_wrapper.py:22](). |

**Sources:** [ivy/func_wrapper.py:17-39](), [ivy/utils/backend/handler.py:211-213]()

---

## 4. Ivy as a Transpiler

Ivy is not just a library; it is a source-to-source transpiler. It can convert a PyTorch model into JAX code or a TensorFlow function into a NumPy function.

### The Transpilation Pipeline
1.  **Frontend IR:** The source framework code (e.g., PyTorch) is traced into an Ivy intermediate representation using the **Frontend** modules [docs/overview/contributing/open_tasks.rst:73-76]().
2.  **Ivy Core:** The code is represented as a sequence of `ivy.functional` calls.
3.  **Backend Translation:** The Ivy representation is then mapped to the target framework's native functions.

**Entity Mapping: Transpilation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SourceModel["Source Model (e.g. PyTorch)"]
        FrontendMapping["Frontend API Mapping"]
        UnifiedCore["Unified Functional Calls"]
        TargetCode["Target Code (e.g. JAX)"]
    end

    subgraph "Code Entity Space"
        torch_frontend["ivy.functional.frontends.torch"]
        ivy_core["ivy.functional.ivy"]
        jax_backend["ivy.functional.backends.jax"]
        transpile_func["ivy.transpile"]
    end

    SourceModel --> transpile_func
    transpile_func --> torch_frontend
    torch_frontend --> ivy_core
    ivy_core --> jax_backend
    jax_backend --> TargetCode
```
**Sources:** [docs/overview/contributing/open_tasks.rst:73-76](), [ivy/functional/backends/jax/__init__.py:200-241](), [ivy/functional/backends/torch/__init__.py:145-199]()

---

## 5. Backend Handler and State Management

The `ivy.utils.backend.handler` module manages the state of which backend is currently active. It uses a `backend_stack` to allow temporary backend switching via context managers [ivy/utils/backend/handler.py:20-38]().

*   **`set_backend`**: Pushes a backend onto the stack and updates the `ivy` namespace by wrapping backend functions [ivy/utils/backend/handler.py:33]().
*   **`current_backend`**: Peeks at the stack or infers the backend from inputs [ivy/utils/backend/handler.py:182-192]().
*   **`ivy_original_dict`**: A copy of the original Ivy functional API used to reset or compose functions when switching backends [ivy/utils/backend/handler.py:24]().

**Sources:** [ivy/utils/backend/handler.py:20-192](), [ivy/func_wrapper.py:648-656]()

---

# Page: Core Architecture: Backend System

# Core Architecture: Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/__init__.py](ivy/__init__.py)
- [ivy/func_wrapper.py](ivy/func_wrapper.py)
- [ivy/functional/backends/jax/__init__.py](ivy/functional/backends/jax/__init__.py)
- [ivy/functional/backends/mxnet/__init__.py](ivy/functional/backends/mxnet/__init__.py)
- [ivy/functional/backends/numpy/__init__.py](ivy/functional/backends/numpy/__init__.py)
- [ivy/functional/backends/tensorflow/__init__.py](ivy/functional/backends/tensorflow/__init__.py)
- [ivy/functional/backends/torch/__init__.py](ivy/functional/backends/torch/__init__.py)
- [ivy/functional/ivy/__init__.py](ivy/functional/ivy/__init__.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_misc/test_shape.py](ivy_tests/test_ivy/test_misc/test_shape.py)
- [pyproject.toml](pyproject.toml)

</details>



The backend system is the foundation of Ivy's framework-agnostic capabilities. Rather than implementing its own low-level kernels, Ivy acts as a high-level dispatching layer that wraps the functional APIs of existing frameworks like **PyTorch**, **TensorFlow**, **JAX**, and **NumPy** [docs/overview/design/building_blocks.rst:9-10](). By aligning these backends into a unified syntax and semantics, Ivy allows code written in its API to execute on any supported hardware through the chosen backend.

### Backend Dispatch & Orchestration

The dispatch system determines which framework-specific implementation should be executed when an `ivy` function is called. This is managed via a `backend_stack` [ivy/utils/backend/handler.py:20](), which tracks the currently active backend.

When a function in the `ivy.functional.ivy` namespace is invoked, it typically delegates the call using `ivy.current_backend()` [ivy/functional/ivy/elementwise.py:166-168](). This utility identifies the backend to use based on the following priority [ivy/utils/backend/handler.py:147-148]():
1. The globally set backend (via `ivy.set_backend`).
2. Inferred backend from the input arguments (e.g., if a `torch.Tensor` is passed).
3. The default `implicit_backend` (defaults to `numpy`) [ivy/utils/backend/handler.py:23]().

#### System-to-Code Mapping: Dispatch Flow
The following diagram illustrates how a call to `ivy.stack` is routed to a specific framework implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCall["User calls ivy.stack"]
        Switch["Backend Switching"]
    end

    subgraph "Code Entity Space"
        IVY_STACK["ivy.stack (ivy/functional/ivy/manipulation.py)"]
        CURR_BACK["ivy.current_backend() (ivy/utils/backend/handler.py)"]
        BACK_STACK["backend_stack (ivy/utils/backend/handler.py)"]
        
        subgraph "Backend Implementations"
            TORCH_STACK["stack (ivy/functional/backends/torch/manipulation.py)"]
            TF_STACK["stack (ivy/functional/backends/tensorflow/manipulation.py)"]
            JAX_STACK["stack (ivy/functional/backends/jax/manipulation.py)"]
        end
    end

    UserCall --> IVY_STACK
    IVY_STACK --> CURR_BACK
    CURR_BACK -- "Reads" --> BACK_STACK
    CURR_BACK -- "Dispatches to" --> TORCH_STACK
    CURR_BACK -- "Dispatches to" --> TF_STACK
    CURR_BACK -- "Dispatches to" --> JAX_STACK
```
**Sources:** [ivy/utils/backend/handler.py:146-193](), [docs/overview/design/building_blocks.rst:11-68]()

For details on how backends are dynamically loaded and switched, see **[Backend Handler & Switching](#2.1)**.

---

### Function Wrapping Pipeline

To ensure that backend-specific functions adhere to Ivy's unified behavior, every backend function is wrapped during the backend setting process [ivy/utils/backend/handler.py:211-213](). This wrapping applies a sequence of decorators defined in `FN_DECORATORS` [ivy/func_wrapper.py:17-39]().

These decorators handle critical cross-framework concerns such as:
*   **Data Conversion:** Converting `ivy.Array` to `NativeArray` (e.g., `torch.Tensor`) before execution and back again after [ivy/func_wrapper.py:22-27]().
*   **Inplace Updates:** Managing the `out` argument across frameworks that may not support it natively [ivy/func_wrapper.py:28]().
*   **Automatic Dtype/Device:** Inferring and placing tensors on the correct device and ensuring dtype consistency [ivy/func_wrapper.py:19-20]().

For details on the specific decorators and their execution order, see **[Function Wrapping Pipeline](#2.2)**.

---

### Unified Data Structures

Ivy introduces its own data classes to wrap native framework objects, ensuring a consistent interface regardless of the backend.

*   **`ivy.Array`**: A wrapper around native tensors (e.g., `torch.Tensor`, `jax.Array`) that implements unified dunder methods and properties [ivy/__init__.py:80]().
*   **`ivy.Container`**: A recursive, dict-like structure used to handle collections of arrays, enabling "nestable" functions that can operate on entire model weights or batches of data simultaneously [ivy/__init__.py:76]().
*   **`ivy.Shape` and `ivy.Dtype`**: Standardized representations of array metadata that bridge the gap between framework-specific types like `torch.Size` or `tf.DType` [ivy/__init__.py:117](), [ivy/__init__.py:228]().

#### Data Class Association
```mermaid
graph LR
    subgraph "Data Structures"
        IA["ivy.Array"]
        IC["ivy.Container"]
        IS["ivy.Shape"]
    end

    subgraph "Backend Native Entities"
        TA["torch.Tensor"]
        TS["torch.Size"]
        JA["jax.Array"]
        NP["np.ndarray"]
    end

    IA -- "Wraps" --> TA
    IA -- "Wraps" --> JA
    IA -- "Wraps" --> NP
    IS -- "Standardizes" --> TS
    IC -- "Contains many" --> IA
```
**Sources:** [ivy/__init__.py:80-264](), [ivy/functional/backends/jax/__init__.py:57-67]()

For details on these data classes and their methods, see **[ivy.Array and ivy.Container Data Classes](#2.3)**.

---

### Data Types & Device Management

Device and Dtype management in Ivy is designed to be "soft." While each backend defines its own `valid_dtypes` and `invalid_dtypes` [ivy/functional/backends/torch/__init__.py:56-128](), Ivy provides a unified interface for casting and device placement.

*   **Dtype Promotion:** Ivy uses internal promotion tables to resolve dtypes when operations involve mixed types, ensuring behavior is consistent even if the backend frameworks differ in their default promotion rules [ivy/func_wrapper.py:46-150]().
*   **Device Placement:** Ivy abstracts device strings (e.g., `"gpu:0"`) and maps them to `NativeDevice` objects like `torch.device` [ivy/__init__.py:104]().

For details on the promotion logic and device handling, see **[Data Types & Device Management](#2.4)**.

---

### Subsystems Overview

| Subsystem | Responsibility | Key Symbols |
| :--- | :--- | :--- |
| **Backend Handler** | Manages the `backend_stack` and `set_backend` logic. | `set_backend`, `current_backend`, `backend_stack` |
| **Func Wrapper** | Applies the `FN_DECORATORS` pipeline to backend ops. | `_wrap_function`, `inputs_to_native_arrays`, `handle_nestable` |
| **Data Classes** | Provides the `ivy.Array` and `ivy.Container` wrappers. | `ivy.Array`, `ivy.Container`, `ivy.Shape` |
| **Backend Impls** | Framework-specific implementations of the Ivy API. | `ivy.functional.backends.torch`, `ivy.functional.backends.jax` |

**Sources:** [ivy/utils/backend/handler.py:20-37](), [ivy/func_wrapper.py:17-39](), [ivy/__init__.py:76-264]()

---

# Page: Backend Handler & Switching

# Backend Handler & Switching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/__init__.py](ivy/__init__.py)
- [ivy/func_wrapper.py](ivy/func_wrapper.py)
- [ivy/functional/backends/jax/__init__.py](ivy/functional/backends/jax/__init__.py)
- [ivy/functional/backends/mxnet/__init__.py](ivy/functional/backends/mxnet/__init__.py)
- [ivy/functional/backends/numpy/__init__.py](ivy/functional/backends/numpy/__init__.py)
- [ivy/functional/backends/tensorflow/__init__.py](ivy/functional/backends/tensorflow/__init__.py)
- [ivy/functional/backends/torch/__init__.py](ivy/functional/backends/torch/__init__.py)
- [ivy/functional/ivy/__init__.py](ivy/functional/ivy/__init__.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_misc/test_shape.py](ivy_tests/test_ivy/test_misc/test_shape.py)
- [pyproject.toml](pyproject.toml)

</details>



The Backend Handler is the core orchestration layer in Ivy that enables framework-agnostic code execution. It manages the lifecycle of backends, provides mechanisms for switching between them (e.g., PyTorch to TensorFlow), and ensures that unified Ivy functions are dispatched to the correct framework-specific implementation.

## Backend Management and Dispatch

Ivy does not implement its own low-level kernels; instead, it wraps the functional APIs of existing frameworks like JAX, TensorFlow, PyTorch, and NumPy [docs/overview/design/building_blocks.rst:9-10](). The `ivy.utils.backend.handler` manages these backends using a stack-based approach.

### The Backend Stack
The `backend_stack` is a list that tracks the current active backend [ivy/utils/backend/handler.py:20](). When a user calls `set_backend`, the specified framework is pushed onto this stack.

*   **`set_backend`**: Validates the framework string, imports the corresponding backend module from `ivy.functional.backends`, and updates the `ivy` namespace to point to the backend's functions [ivy/utils/backend/handler.py:246-324]().
*   **`current_backend`**: Returns the active backend. It prioritizes the `backend_stack` if it is not empty; otherwise, it attempts to infer the backend from the input arguments (e.g., if a `torch.Tensor` is passed, it returns the PyTorch backend) [ivy/utils/backend/handler.py:146-192]().
*   **`previous_backend`**: Pops the current backend from the stack, reverting to the previous state [ivy/utils/backend/handler.py:327-353]().

### Backend Dispatch Logic
When a unified function in `ivy.functional.ivy` (like `ivy.prod`) is called, it uses `current_backend(x)` to retrieve the active framework module and dispatches the call to that module's implementation [docs/overview/design/building_blocks.rst:166-168]().

**Backend Selection Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["ivy.functional.ivy.prod(x)"] --> B["current_backend(x)"]
        B --> C{"backend_stack empty?"}
        C -- "No" --> D["Return backend_stack[-1]"]
        C -- "Yes" --> E["_determine_backend_from_args(x)"]
        E --> F["Return inferred backend"]
        D --> G["backend.prod(x)"]
        F --> G
    end

    subgraph "Natural Language Space"
        Direction["Function Dispatch"]
        Logic["Priority: Explicit > Inferred"]
    end
```
*Sources: [ivy/utils/backend/handler.py:146-192](), [docs/overview/design/building_blocks.rst:104-168]()*

## Dynamic Backend Conversion

Ivy facilitates seamless switching between backends via the `ContextManager`. This allows blocks of code to be executed under a specific framework regardless of the global state.

| Function | Description |
| :--- | :--- |
| `set_backend` | Globally sets the framework for all subsequent Ivy calls [ivy/utils/backend/handler.py:246](). |
| `ContextManager` | A context manager (used via `with ivy.set_backend(...)`) that sets the backend on entry and reverts on exit [ivy/utils/backend/handler.py:28-37](). |
| `_determine_backend_from_args` | Recursively inspects arguments (arrays, lists, dicts) to identify the native framework (e.g., `torch.Tensor` -> `torch`) [ivy/utils/backend/handler.py:77-120](). |

### Sub-Backend Versioning
Ivy handles version-specific differences within a framework using `set_backend_to_specific_version`. This updates the backend dictionary so that original function names point to version-specific implementations (e.g., `_v_0_4_1_stack`) based on the detected framework version [ivy/utils/backend/handler.py:122-144]().

## LocalIvyImporter and Isolation

To prevent global state pollution when multiple instances of Ivy might be required (e.g., in complex transpilation tasks), Ivy uses an isolation mechanism.

*   **`LocalIvyImporter`**: This mechanism ensures that an instance of Ivy can operate independently without affecting the global `ivy` namespace.
*   **`ivy.is_local()`**: A check used throughout the codebase to determine if the current Ivy instance is a local package [ivy/__init__.py:37-38]().
*   **`prevent_access_locally`**: A decorator that prevents certain backend handler functions from being called on local Ivy objects to maintain isolation [ivy/utils/backend/handler.py:60-67]().

**Isolation and Module Loading**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["ivy.functional.backends.jax.__init__"] --> B{"ivy.is_local()?"}
        B -- "No" --> C["_module_in_memory = sys.modules[__name__]"]
        B -- "Yes" --> D["_module_in_memory = sys.modules[ivy.import_module_path].import_cache[__name__]"]
        C --> E["use = ContextManager(_module_in_memory)"]
        D --> E
    end

    subgraph "Natural Language Space"
        Mechanism["LocalIvyImporter Isolation"]
        Storage["Import Cache for Local Instances"]
    end
```
*Sources: [ivy/functional/backends/jax/__init__.py:50-55](), [ivy/functional/backends/torch/__init__.py:16-21](), [ivy/__init__.py:34-38]()*

## Backend Initialization and Metadata

Each backend module (e.g., `ivy/functional/backends/torch/__init__.py`) defines essential metadata and type mappings that Ivy uses for unification:

1.  **Native Type Mappings**: Definitions for `NativeArray`, `NativeDevice`, `NativeDtype`, and `NativeShape` [ivy/functional/backends/torch/__init__.py:23-26]().
2.  **Dtype Validity**: Tables defining `valid_dtypes`, `invalid_dtypes`, and version-specific support [ivy/functional/backends/torch/__init__.py:56-128]().
3.  **Framework Properties**: Boolean flags like `native_inplace_support` and `supports_gradients` [ivy/functional/backends/torch/__init__.py:130-132]().
4.  **Sub-module Imports**: Backends import their specific functional implementations (e.g., `activations`, `layers`, `linear_algebra`) into their local namespace [ivy/functional/backends/torch/__init__.py:158-200]().

*Sources: [ivy/functional/backends/torch/__init__.py:1-208](), [ivy/functional/backends/jax/__init__.py:1-253](), [ivy/functional/backends/numpy/__init__.py:1-196]()*

## Data Handling during Switching

When the backend is switched via `_set_module_backend`, Ivy performs the following:
1.  Iterates through the `ivy` functional namespace [ivy/utils/backend/handler.py:202]().
2.  Identifies if a function is "compositional" (defined in Ivy core but not in the backend) or "native" (implemented in the backend) [ivy/utils/backend/handler.py:205]().
3.  Wraps the function using `_wrap_function` to inject the `FN_DECORATORS` pipeline, which handles array conversion between Ivy and the native framework [ivy/utils/backend/handler.py:211-213]().

*Sources: [ivy/utils/backend/handler.py:195-226](), [ivy/func_wrapper.py:17-39]()*

---

# Page: Function Wrapping Pipeline

# Function Wrapping Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/__init__.py](ivy/__init__.py)
- [ivy/func_wrapper.py](ivy/func_wrapper.py)
- [ivy/functional/backends/jax/__init__.py](ivy/functional/backends/jax/__init__.py)
- [ivy/functional/backends/mxnet/__init__.py](ivy/functional/backends/mxnet/__init__.py)
- [ivy/functional/backends/numpy/__init__.py](ivy/functional/backends/numpy/__init__.py)
- [ivy/functional/backends/tensorflow/__init__.py](ivy/functional/backends/tensorflow/__init__.py)
- [ivy/functional/backends/torch/__init__.py](ivy/functional/backends/torch/__init__.py)
- [ivy/functional/ivy/__init__.py](ivy/functional/ivy/__init__.py)
- [ivy/utils/decorator_utils.py](ivy/utils/decorator_utils.py)
- [ivy_tests/test_ivy/test_misc/test_shape.py](ivy_tests/test_ivy/test_misc/test_shape.py)

</details>



The **Function Wrapping Pipeline** is a core architectural component of Ivy that enables the unification of diverse backend frameworks. Every function in the Ivy functional API is wrapped with a sequence of decorators defined in `FN_DECORATORS` [ivy/func_wrapper.py:17-39](). This pipeline ensures consistent behavior across backends by handling data type inference, device placement, nestable container support, and the conversion between Ivy and native framework arrays.

## The Wrapping Mechanism: `_wrap_function`

When a backend is set, Ivy iterates through the functional API and applies `_wrap_function` to the backend-specific implementations. This process dynamically builds a decorator chain around the raw backend functions.

### Data Flow Overview

The following diagram illustrates how an input travels through the decorator stack to reach the backend implementation and how the result is processed back to the user.

**Function Call Interception Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCall["User calls ivy.add(x, y)"]
    end

    subgraph "Code Entity Space: ivy/func_wrapper.py"
        DecoratorChain["FN_DECORATORS Chain"]
        Nestable["handle_nestable"]
        InNative["inputs_to_native_arrays"]
        OutNative["outputs_to_native_arrays"]
        OutIvy["outputs_to_ivy_arrays"]
        InferDT["infer_dtype"]
        DeviceH["handle_device"]
    end

    subgraph "Backend Space"
        BackendOp["torch.add / jnp.add / tf.add"]
    end

    UserCall --> Nestable
    Nestable --> DeviceH
    DeviceH --> InferDT
    InferDT --> InNative
    InNative --> BackendOp
    BackendOp --> OutNative
    OutNative --> OutIvy
    OutIvy --> UserCall
```
Sources: [ivy/func_wrapper.py:17-39](), [ivy/func_wrapper.py:6960-7000]() (inferred logic from `FN_DECORATORS` sequence).

## The `FN_DECORATORS` Chain

The order of decorators in `FN_DECORATORS` is critical as it defines the preprocessing and postprocessing stages of every Ivy operation [ivy/func_wrapper.py:16-17]().

| Order | Decorator Name | Responsibility |
| :--- | :--- | :--- |
| 1 | `handle_nestable` | Recursively applies the function to `ivy.Container` inputs [ivy/func_wrapper.py:33](). |
| 2 | `handle_out_argument` | Manages the `out` keyword for in-place updates or output redirection [ivy/func_wrapper.py:28](). |
| 3 | `inputs_to_native_arrays` | Converts `ivy.Array` instances to `NativeArray` (e.g., `torch.Tensor`) [ivy/func_wrapper.py:25](). |
| 4 | `infer_dtype` | Determines the correct `dtype` based on inputs and global defaults [ivy/func_wrapper.py:20](). |
| 5 | `handle_device` | Ensures the operation occurs on the correct target device [ivy/func_wrapper.py:19](). |
| 6 | `outputs_to_ivy_arrays` | Wraps the native backend result back into an `ivy.Array` [ivy/func_wrapper.py:22](). |

Sources: [ivy/func_wrapper.py:17-39]().

## Key Pipeline Components

### 1. Nestable Handling (`handle_nestable`)
This decorator allows Ivy functions to accept `ivy.Container` objects. If a container is detected, the function is mapped across all leaves of the container, maintaining the structure [ivy/func_wrapper.py:33]().

### 2. Array Conversion
To interface with backends, Ivy must strip its own wrappers before calling native code and re-apply them afterwards.
*   **`inputs_to_native_arrays`**: Iterates through arguments and calls `ivy.to_native` on any `ivy.Array` [ivy/func_wrapper.py:25]().
*   **`outputs_to_ivy_arrays`**: Takes the return value of the backend function and wraps it in `ivy.Array` so the user always interacts with the unified Ivy interface [ivy/func_wrapper.py:22]().

### 3. Dtype and Device Inference
These decorators ensure that even if the user doesn't specify a `dtype` or `device`, the backend receives explicit instructions that match Ivy's global state or the input's properties.
*   **`infer_dtype`**: Uses `ivy.default_dtype` logic to resolve ambiguity [ivy/func_wrapper.py:20]().
*   **`handle_device`**: Uses `ivy.default_device` to place tensors correctly [ivy/func_wrapper.py:19]().

## Backend Integration Logic

Each backend (JAX, PyTorch, TensorFlow, NumPy) defines its own `NativeArray`, `NativeDevice`, and `NativeDtype` [ivy/functional/backends/torch/__init__.py:23-25](), [ivy/functional/backends/jax/__init__.py:59-67](). The wrapping pipeline uses these definitions to perform the necessary type casting and conversion.

**Array Wrapping Interaction**
```mermaid
graph LR
    subgraph "ivy.Array"
        A["ivy.Array instance"]
    end

    subgraph "Wrapping Pipeline"
        I2N["inputs_to_native_arrays"]
        O2I["outputs_to_ivy_arrays"]
    end

    subgraph "Native Backend"
        NA["NativeArray (e.g. torch.Tensor)"]
        OP["Backend Implementation"]
    end

    A -- "Unwrap" --> I2N
    I2N --> NA
    NA --> OP
    OP --> O2I
    O2I -- "Wrap" --> A
```
Sources: [ivy/func_wrapper.py:22-25](), [ivy/functional/backends/torch/__init__.py:23](), [ivy/functional/backends/tensorflow/__init__.py:96]().

## Complex Input and NAN Handling
The pipeline also includes specialized decorators for edge cases:
*   **`handle_complex_input`**: Manages complex numbers for backends with limited complex support [ivy/func_wrapper.py:18]().
*   **`handle_nans`**: Provides unified behavior for `NaN` propagation across frameworks [ivy/func_wrapper.py:39]().
*   **`handle_exceptions`**: Standardizes error messages and stack traces [ivy/func_wrapper.py:37]().

Sources: [ivy/func_wrapper.py:17-39]().

---

# Page: ivy.Array and ivy.Container Data Classes

# ivy.Array and ivy.Container Data Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/__init__.py](ivy/__init__.py)
- [ivy/data_classes/array/array.py](ivy/data_classes/array/array.py)
- [ivy/data_classes/array/elementwise.py](ivy/data_classes/array/elementwise.py)
- [ivy/data_classes/array/experimental/sorting.py](ivy/data_classes/array/experimental/sorting.py)
- [ivy/data_classes/array/general.py](ivy/data_classes/array/general.py)
- [ivy/data_classes/array/gradients.py](ivy/data_classes/array/gradients.py)
- [ivy/data_classes/array/layers.py](ivy/data_classes/array/layers.py)
- [ivy/data_classes/array/linear_algebra.py](ivy/data_classes/array/linear_algebra.py)
- [ivy/data_classes/array/losses.py](ivy/data_classes/array/losses.py)
- [ivy/data_classes/array/manipulation.py](ivy/data_classes/array/manipulation.py)
- [ivy/data_classes/array/random.py](ivy/data_classes/array/random.py)
- [ivy/data_classes/array/searching.py](ivy/data_classes/array/searching.py)
- [ivy/data_classes/array/sorting.py](ivy/data_classes/array/sorting.py)
- [ivy/data_classes/container/container.py](ivy/data_classes/container/container.py)
- [ivy/data_classes/container/elementwise.py](ivy/data_classes/container/elementwise.py)
- [ivy/data_classes/container/experimental/__init__.py](ivy/data_classes/container/experimental/__init__.py)
- [ivy/data_classes/container/general.py](ivy/data_classes/container/general.py)
- [ivy/data_classes/container/gradients.py](ivy/data_classes/container/gradients.py)
- [ivy/data_classes/container/layers.py](ivy/data_classes/container/layers.py)
- [ivy/data_classes/container/linear_algebra.py](ivy/data_classes/container/linear_algebra.py)
- [ivy/data_classes/container/losses.py](ivy/data_classes/container/losses.py)
- [ivy/data_classes/container/manipulation.py](ivy/data_classes/container/manipulation.py)
- [ivy/data_classes/container/random.py](ivy/data_classes/container/random.py)
- [ivy/data_classes/container/searching.py](ivy/data_classes/container/searching.py)
- [ivy/data_classes/container/sorting.py](ivy/data_classes/container/sorting.py)
- [ivy/data_classes/container/utility.py](ivy/data_classes/container/utility.py)
- [ivy/func_wrapper.py](ivy/func_wrapper.py)
- [ivy/functional/backends/jax/__init__.py](ivy/functional/backends/jax/__init__.py)
- [ivy/functional/backends/mxnet/__init__.py](ivy/functional/backends/mxnet/__init__.py)
- [ivy/functional/backends/numpy/__init__.py](ivy/functional/backends/numpy/__init__.py)
- [ivy/functional/backends/tensorflow/__init__.py](ivy/functional/backends/tensorflow/__init__.py)
- [ivy/functional/backends/torch/__init__.py](ivy/functional/backends/torch/__init__.py)
- [ivy/functional/frontends/onnx/__init__.py](ivy/functional/frontends/onnx/__init__.py)
- [ivy/functional/frontends/onnx/linalg.py](ivy/functional/frontends/onnx/linalg.py)
- [ivy/functional/ivy/__init__.py](ivy/functional/ivy/__init__.py)
- [ivy_tests/test_ivy/test_frontends/test_onnx/test_elementwise.py](ivy_tests/test_ivy/test_frontends/test_onnx/test_elementwise.py)
- [ivy_tests/test_ivy/test_frontends/test_onnx/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_onnx/test_tensor.py)
- [ivy_tests/test_ivy/test_misc/test_array.py](ivy_tests/test_ivy/test_misc/test_array.py)
- [ivy_tests/test_ivy/test_misc/test_container.py](ivy_tests/test_ivy/test_misc/test_container.py)
- [ivy_tests/test_ivy/test_misc/test_shape.py](ivy_tests/test_ivy/test_misc/test_shape.py)

</details>



This page covers the core data structures used in Ivy to wrap native framework tensors and provide a unified interface. It explores the `ivy.Array` wrapper, the recursive `ivy.Container` structure, and auxiliary classes like `ivy.Shape` and `ivy.Dtype`.

## 1. ivy.Array

`ivy.Array` is the primary wrapper class in Ivy. It encapsulates a native framework array (e.g., `torch.Tensor`, `tf.Tensor`, `jax.Array`, or `np.ndarray`) and provides a unified set of methods that work across all backends [ivy/data_classes/array/array.py:95-136]().

### 1.1 Implementation & Composition
The `Array` class is built using multiple inheritance from specialized mixin classes. This allows the `Array` class to support a vast functional API (elementwise, linear algebra, gradients, etc.) without having a single monolithic file [ivy/data_classes/array/array.py:54-94]().

**Key Mixins include:**
*   `_ArrayWithElementwise`: Implements arithmetic and logical operators [ivy/data_classes/array/array.py:59]().
*   `_ArrayWithLinearAlgebra`: Implements matrix operations like `matmul` and `svd` [ivy/data_classes/array/array.py:64]().
*   `_ArrayWithGradients`: Handles autograd-related methods [ivy/data_classes/array/array.py:61]().

### 1.2 Data Flow: Native to Ivy
When an `ivy.Array` is initialized, it extracts the underlying native data and identifies the backend [ivy/data_classes/array/array.py:138-163]().

| Attribute | Role | Source |
| :--- | :--- | :--- |
| `_data` | Holds the actual native tensor (e.g., `torch.Tensor`) | [ivy/data_classes/array/array.py:141]() |
| `_backend` | String identifier of the current backend (e.g., "torch") | [ivy/data_classes/array/array.py:163]() |
| `_base` | Reference to the base array if this is a view | [ivy/data_classes/array/array.py:171]() |

### 1.3 Method Dispatching
Most methods on `ivy.Array` simply call the corresponding functional Ivy API, passing `self` as the first argument. This is often handled by the `handle_nestable` decorator in the functional API, which recognizes `ivy.Array` and `ivy.Container` inputs [ivy/func_wrapper.py:33]().

**Sources:** [ivy/data_classes/array/array.py:54-177](), [ivy/func_wrapper.py:16-39]()

---

## 2. ivy.Container

`ivy.Container` is a recursive, dict-like structure that inherits from `dict`. It is used to manage groups of arrays, such as model weights or batches of data.

### 2.1 Recursive Mapping
The most powerful feature of `ivy.Container` is its ability to automatically map functions across all its leaves. If an Ivy function is called with a container as an argument, the `handle_nestable` decorator ensures the function is applied to every array inside the container [ivy/func_wrapper.py:33]().

### 2.2 Static vs Instance Methods
Containers provide two ways to invoke operations:
1.  **Static Methods**: `ivy.Container.static_abs(x)` [ivy/data_classes/container/elementwise.py:11-20]().
2.  **Instance Methods**: `x.abs()` [ivy/data_classes/container/elementwise.py:71-79]().

Both ultimately call `ContainerBase.cont_multi_map_in_function`, which traverses the tree structure and applies the operation to each leaf [ivy/data_classes/container/elementwise.py:61-69]().

### 2.3 Framework Compatibility
Ivy registers `ivy.Container` with specific backends to ensure they are treated as valid "pytrees" or "collections":
*   **JAX**: Registered using `register_pytree_node` so `jax.jit` can traverse Ivy containers [ivy/functional/backends/jax/__init__.py:21-28]().

**Sources:** [ivy/data_classes/container/elementwise.py:9-128](), [ivy/functional/backends/jax/__init__.py:10-29](), [ivy/func_wrapper.py:33]()

---

## 3. Shape and Dtype Classes

Ivy uses dedicated classes to unify metadata across backends.

### 3.1 ivy.Shape
The `ivy.Shape` class wraps native shape objects (like `torch.Size` or `tf.TensorShape`) to provide a consistent tuple-like interface [ivy/__init__.py:228-238]().
*   **Initialization**: It converts various inputs (list, tuple, native shapes) into a unified internal representation [ivy/__init__.py:239-246]().
*   **Behavior**: It implements `Sequence` behaviors, allowing indexing and iteration [ivy/__init__.py:228]().

### 3.2 ivy.Dtype
`ivy.Dtype` is a string subclass used to represent data types [ivy/__init__.py:117-133]().
*   **Properties**: Provides boolean checks like `is_float_dtype` or `is_int_dtype` [ivy/__init__.py:183-201]().
*   **Promotion**: Implements comparison operators (`<`, `>`, `<=`, `>=`) based on type promotion rules [ivy/__init__.py:135-181]().

**Sources:** [ivy/__init__.py:117-266](), [ivy/functional/backends/torch/__init__.py:24-26]()

---

## 4. Factorized Tensors

Ivy supports specialized tensor representations, particularly for tensor decompositions. These are defined as placeholders in the core and implemented in experimental extensions [ivy/__init__.py:84-102]().

*   `CPTensor`: Canonical Polyadic decomposition.
*   `TuckerTensor`: Tucker decomposition.
*   `TRTensor`: Tensor Ring decomposition.
*   `TTTensor`: Tensor Train decomposition.

**Sources:** [ivy/__init__.py:84-102]()

---

## 5. Architectural Diagrams

### 5.1 Array and Container Class Hierarchy
The following diagram illustrates how the `Array` and `Container` classes bridge the gap between Ivy's unified API and the backend-specific native entities.

Title: Data Class Entity Mapping
```mermaid
graph TD
    subgraph "Ivy Unified Space"
        A["ivy.Array"] 
        C["ivy.Container"]
        S["ivy.Shape"]
        D["ivy.Dtype"]
    end

    subgraph "Backend Space (e.g. PyTorch)"
        NA["torch.Tensor"]
        NS["torch.Size"]
        ND["torch.dtype"]
    end

    A -- "wraps" --> NA
    C -- "contains" --> A
    S -- "wraps" --> NS
    D -- "maps to" --> ND

    subgraph "Code Entities"
        A_init["Array._init()"]
        S_init["Shape.__init__()"]
        C_map["Container.cont_multi_map_in_function()"]
    end

    A_init --> A
    S_init --> S
    C_map --> C
```
**Sources:** [ivy/data_classes/array/array.py:95-163](), [ivy/__init__.py:228-246](), [ivy/data_classes/container/elementwise.py:61-69]()

### 5.2 Functional Wrapping Data Flow
This diagram shows how data classes interact with the `FN_DECORATORS` pipeline during a function call.

Title: Function Wrapping Pipeline Flow
```mermaid
graph LR
    Input["ivy.Array / ivy.Container"] --> H_Nestable["handle_nestable"]
    H_Nestable --> I_Native["inputs_to_native_arrays"]
    I_Native --> NativeOp["Native Backend Function"]
    NativeOp --> O_Ivy["outputs_to_ivy_arrays"]
    O_Ivy --> Output["ivy.Array / ivy.Container"]

    subgraph "Decorators in ivy/func_wrapper.py"
        H_Nestable
        I_Native
        O_Ivy
    end
```
**Sources:** [ivy/func_wrapper.py:17-39]()

---

## 6. Summary Table: Data Class Roles

| Class | File Path | Primary Responsibility |
| :--- | :--- | :--- |
| `ivy.Array` | [ivy/data_classes/array/array.py]() | Wraps native tensors; provides unified operator overloading. |
| `ivy.Container` | [ivy/data_classes/container/container.py]() | Recursive dict-like structure for batch/parameter management. |
| `ivy.Shape` | [ivy/__init__.py]() | Normalizes `torch.Size`, `tf.TensorShape`, and `tuple`. |
| `ivy.Dtype` | [ivy/__init__.py]() | String-based representation of data types with promotion logic. |
| `NativeArray` | [ivy/functional/backends/*/]() | Backend-specific alias (e.g., `torch.Tensor` in torch backend). |

**Sources:** [ivy/data_classes/array/array.py:54](), [ivy/data_classes/container/container.py](), [ivy/__init__.py:117](), [ivy/__init__.py:228](), [ivy/functional/backends/torch/__init__.py:23]()

---

# Page: Data Types & Device Management

# Data Types & Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/functional/backends/jax/data_type.py](ivy/functional/backends/jax/data_type.py)
- [ivy/functional/backends/jax/device.py](ivy/functional/backends/jax/device.py)
- [ivy/functional/backends/mxnet/data_type.py](ivy/functional/backends/mxnet/data_type.py)
- [ivy/functional/backends/mxnet/device.py](ivy/functional/backends/mxnet/device.py)
- [ivy/functional/backends/numpy/data_type.py](ivy/functional/backends/numpy/data_type.py)
- [ivy/functional/backends/numpy/device.py](ivy/functional/backends/numpy/device.py)
- [ivy/functional/backends/paddle/data_type.py](ivy/functional/backends/paddle/data_type.py)
- [ivy/functional/backends/paddle/device.py](ivy/functional/backends/paddle/device.py)
- [ivy/functional/backends/tensorflow/data_type.py](ivy/functional/backends/tensorflow/data_type.py)
- [ivy/functional/backends/tensorflow/device.py](ivy/functional/backends/tensorflow/device.py)
- [ivy/functional/backends/torch/data_type.py](ivy/functional/backends/torch/data_type.py)
- [ivy/functional/backends/torch/device.py](ivy/functional/backends/torch/device.py)
- [ivy/functional/ivy/data_type.py](ivy/functional/ivy/data_type.py)
- [ivy/functional/ivy/device.py](ivy/functional/ivy/device.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_device.py](ivy_tests/test_ivy/test_functional/test_core/test_device.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_dtype.py](ivy_tests/test_ivy/test_functional/test_core/test_dtype.py)

</details>



This section covers Ivy's unified approach to handling data types and hardware placement across different backends. Ivy provides a framework-agnostic interface for casting, type promotion, and device management, ensuring that code written in Ivy behaves consistently whether executing on PyTorch, TensorFlow, JAX, or NumPy.

## Data Types (Dtypes)

Ivy manages data types through a unified `ivy.Dtype` class and a set of conversion utilities that map Ivy-specific dtypes to native framework dtypes (e.g., `torch.float32`, `tf.float32`).

### Dtype Conversion and Mapping
The core of the dtype system relies on two-way mapping dictionaries defined in each backend. For example, in the PyTorch backend:
*   `ivy_dtype_dict` maps `torch.dtype` to Ivy string representations [ivy/functional/backends/torch/data_type.py:12-25]().
*   `native_dtype_dict` maps Ivy strings back to `torch.dtype` [ivy/functional/backends/torch/data_type.py:27-40]().

Key functions include:
*   `as_ivy_dtype`: Converts a native dtype, string, or Python type (int, float) to an Ivy-compatible `Dtype` [ivy/functional/ivy/data_type.py:152-191]().
*   `as_native_dtype`: Converts an Ivy `Dtype` or string to the current backend's native type [ivy/functional/ivy/data_type.py:194-215]().

### Dtype Inference and Promotion
Ivy implements the Array API standard for type promotion. The `result_type` function determines the resulting dtype of an operation given a set of input arrays or dtypes [ivy/functional/ivy/data_type.py:133-146]().

### Dtype Information Space
Ivy provides `finfo` and `iinfo` to query machine limits for floating-point and integer types, respectively. These are often wrapped in backend-specific classes to provide a consistent interface for attributes like `min`, `max`, `eps`, and `bits` [ivy/functional/backends/tensorflow/data_type.py:51-86]().

**Sources:** [ivy/functional/ivy/data_type.py:1-130](), [ivy/functional/backends/torch/data_type.py:12-40](), [ivy/functional/backends/tensorflow/data_type.py:14-48]().

---

## Device Management

Ivy abstracts hardware devices (CPU, GPU, TPU) using a standardized string format: `cpu`, `gpu:0`, `tpu:0`.

### Device Placement and Soft Device Mode
Ivy uses a `default_device_stack` to manage the current active device [ivy/functional/ivy/device.py:38](). 
*   **Soft Device Mode:** When enabled, Ivy attempts to automatically move native arrays to the current default device if they are not already there [ivy/functional/ivy/device.py:149-161]().
*   **DefaultDevice Context:** The `ivy.DefaultDevice` class allows for context-managed device placement using `with` blocks [ivy/functional/ivy/device.py:49-130]().

### Native Device Interop
Each backend implements `as_ivy_dev` and `as_native_dev` to bridge the gap between Ivy's strings and framework-specific objects like `torch.device` or `jax.Device`.

| Function | Description |
| :--- | :--- |
| `dev(x)` | Returns the device of the input array `x` [ivy/functional/ivy/device.py:27-37](). |
| `to_device(x, device)` | Moves array `x` to the specified `device` [ivy/functional/backends/jax/device.py:53-65](). |
| `clear_cached_mem_on_dev` | Clears framework-specific memory caches (e.g., `torch.cuda.empty_cache()`) [ivy/functional/backends/torch/device.py:84-92](). |

### System Logic Flow: Device Assignment
The following diagram illustrates how Ivy resolves the target device for an operation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User wants to run op on 'gpu:0'"]
    end

    subgraph "Code Entity Space"
        Context["ivy.DefaultDevice('gpu:0')"]
        Stack["default_device_stack"]
        SoftMode["ivy.set_soft_device_mode(True)"]
        NativeOp["Backend Native Function"]
        Shift["_shift_native_arrays_on_default_device"]
    end

    UserReq --> Context
    Context -->|__enter__| Stack
    Context -->|__enter__| SoftMode
    SoftMode --> Shift
    Shift -->|Convert to Native| NativeOp
```
**Sources:** [ivy/functional/ivy/device.py:49-91](), [ivy/functional/ivy/device.py:149-161](), [ivy/functional/backends/torch/device.py:73-81]().

---

## Backend-Specific Implementation Details

While Ivy provides a unified API, the underlying implementations vary significantly to match backend behaviors.

### PyTorch Backend
PyTorch maps Ivy's `gpu` to `cuda` or `mps` depending on the available hardware [ivy/functional/backends/torch/device.py:79-81](). It also handles `torch.nn.Parameter` specifically during device transfers to ensure the parameter nature is preserved [ivy/functional/backends/torch/device.py:51-52]().

### JAX Backend
JAX uses `jax.device_put` for transfers [ivy/functional/backends/jax/device.py:64](). Because JAX is functional, device placement is often handled via the `jax.default_device` context manager within `handle_soft_device_variable` [ivy/functional/backends/jax/device.py:101-106]().

### TensorFlow Backend
TensorFlow implementations utilize `tf.cast` for dtype conversion [ivy/functional/backends/tensorflow/data_type.py:119]() and `tf.broadcast_to` for shape management [ivy/functional/backends/tensorflow/data_type.py:159]().

### Dtype Mapping Logic
The following diagram maps the high-level dtype request to the backend-specific dictionary lookup.

```mermaid
graph LR
    subgraph "Natural Language Space"
        FloatReq["Request 'float32'"]
    end

    subgraph "Code Entity Space"
        IvyDT["ivy.Dtype('float32')"]
        TorchMap["ivy.functional.backends.torch.native_dtype_dict"]
        TFMap["ivy.functional.backends.tensorflow.native_dtype_dict"]
        TorchNative["torch.float32"]
        TFNative["tf.float32"]
    end

    FloatReq --> IvyDT
    IvyDT --> TorchMap
    IvyDT --> TFMap
    TorchMap --> TorchNative
    TFMap --> TFNative
```
**Sources:** [ivy/functional/backends/torch/data_type.py:27-40](), [ivy/functional/backends/tensorflow/data_type.py:32-48](), [ivy/functional/ivy/data_type.py:194-215]().

---

## Summary Table: Key Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| `ivy.functional.ivy.data_type` | `ivy/functional/ivy/data_type.py` | Unified entry point for all dtype operations. |
| `ivy.functional.ivy.device` | `ivy/functional/ivy/device.py` | Unified entry point for device and memory management. |
| `DefaultDevice` | `ivy/functional/ivy/device.py` | Context manager for setting default devices. |
| `native_dtype_dict` | `ivy/functional/backends/<backend>/data_type.py` | Backend-specific mapping from Ivy strings to native types. |
| `as_native_dev` | `ivy/functional/backends/<backend>/device.py` | Backend-specific conversion from Ivy strings to native device objects. |

**Sources:** [ivy/functional/ivy/data_type.py:1-20](), [ivy/functional/ivy/device.py:1-48](), [ivy/functional/backends/torch/data_type.py:27-40](), [ivy/functional/backends/jax/device.py:89-98]().

---

# Page: Unified Functional API

# Unified Functional API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/creation.py](ivy/data_classes/array/creation.py)
- [ivy/data_classes/container/creation.py](ivy/data_classes/container/creation.py)
- [ivy/functional/backends/jax/creation.py](ivy/functional/backends/jax/creation.py)
- [ivy/functional/backends/jax/general.py](ivy/functional/backends/jax/general.py)
- [ivy/functional/backends/mxnet/creation.py](ivy/functional/backends/mxnet/creation.py)
- [ivy/functional/backends/mxnet/general.py](ivy/functional/backends/mxnet/general.py)
- [ivy/functional/backends/numpy/creation.py](ivy/functional/backends/numpy/creation.py)
- [ivy/functional/backends/numpy/general.py](ivy/functional/backends/numpy/general.py)
- [ivy/functional/backends/paddle/creation.py](ivy/functional/backends/paddle/creation.py)
- [ivy/functional/backends/paddle/general.py](ivy/functional/backends/paddle/general.py)
- [ivy/functional/backends/tensorflow/creation.py](ivy/functional/backends/tensorflow/creation.py)
- [ivy/functional/backends/tensorflow/general.py](ivy/functional/backends/tensorflow/general.py)
- [ivy/functional/backends/torch/creation.py](ivy/functional/backends/torch/creation.py)
- [ivy/functional/backends/torch/general.py](ivy/functional/backends/torch/general.py)
- [ivy/functional/ivy/creation.py](ivy/functional/ivy/creation.py)
- [ivy/functional/ivy/general.py](ivy/functional/ivy/general.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_creation.py](ivy_tests/test_ivy/test_functional/test_core/test_creation.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_general.py](ivy_tests/test_ivy/test_functional/test_core/test_general.py)

</details>



The Unified Functional API is the core of Ivy, providing a framework-agnostic namespace (`ivy.functional.ivy`) that standardizes operations across PyTorch, TensorFlow, JAX, NumPy, and PaddlePaddle. It serves as a superset of the [Array API Standard](https://data-apis.org/array-api/latest/), extending it with neural network layers, gradients, and specialized mathematical operations.

### The Dispatch Pattern
Every function in the unified API follows a dispatch pattern. When an Ivy function is called, it delegates the execution to the currently active backend. This is achieved through a pipeline of decorators that handle array conversion, device placement, and nestable container support.

For example, `ivy.asarray` uses several specialized decorators to ensure the input object is correctly transformed for the backend:
- `_asarray_to_native_arrays_and_back` [ivy/functional/ivy/creation.py:135-157]()
- `_asarray_infer_dtype` [ivy/functional/ivy/creation.py:160-181]()
- `_asarray_handle_nestable` [ivy/functional/ivy/creation.py:42-74]()

### System Architecture: API to Backend Mapping

The following diagram illustrates how a high-level call to the Unified API is dispatched to specific backend implementations.

**Functional Dispatch Flow**
```mermaid
graph TD
    User["User Code"] -- "calls" --> IvyAPI["ivy.functional.ivy (e.g., arange)"]
    IvyAPI -- "decorated by" --> Wrap["Function Wrapping Pipeline"]
    Wrap -- "calls" --> BackendHandler["ivy.utils.backend.current_backend"]
    
    subgraph Backends ["Backend Implementations"]
        Torch["ivy.functional.backends.torch.creation.arange"]
        TF["ivy.functional.backends.tensorflow.creation.arange"]
        JAX["ivy.functional.backends.jax.creation.arange"]
        NP["ivy.functional.backends.numpy.creation.arange"]
    end
    
    BackendHandler -- "dispatches to" --> Torch
    BackendHandler -- "dispatches to" --> TF
    BackendHandler -- "dispatches to" --> JAX
    BackendHandler -- "dispatches to" --> NP
```
Sources: [ivy/functional/ivy/creation.py:51-60](), [ivy/functional/backends/torch/creation.py:51-79](), [ivy/functional/backends/tensorflow/creation.py:37-75](), [ivy/functional/backends/jax/creation.py:31-50](), [ivy/functional/backends/numpy/creation.py:25-43]()

---

## 3.1 Array Creation & Manipulation
This domain covers the fundamental operations for generating new arrays and changing their structure. It includes standard creators like `zeros`, `ones`, and `arange`, as well as manipulation ops like `reshape`, `stack`, and `roll`. Ivy also supports `DLPack` for zero-copy memory sharing between frameworks via `to_dlpack` and `from_dlpack`.

For details, see [Array Creation & Manipulation](#3.1).

**Key Entities:**
- `ivy.asarray`: The primary entry point for creating Ivy arrays from various inputs [ivy/functional/ivy/creation.py:110-143]().
- `ivy.eye`: Creates identity matrices with support for batch shapes and diagonal offsets [ivy/functional/backends/torch/creation.py:176-231]().

Sources: [ivy/functional/ivy/creation.py:1-203](), [ivy/functional/backends/torch/creation.py:105-143]()

---

## 3.2 Elementwise & Statistical Operations
These operations perform computations on individual array elements or aggregate values across specified axes. This category includes basic arithmetic, trigonometric functions, logical comparisons, and statistical reductions like `mean`, `std`, and `sum`.

For details, see [Elementwise & Statistical Operations](#3.2).

**Key Entities:**
- `ivy.elementwise`: Logic for pointwise operations.
- `ivy.statistical`: Aggregation logic.

Sources: [ivy_tests/test_ivy/test_functional/test_core/test_general.py:24-25]()

---

## 3.3 Linear Algebra
Ivy provides a comprehensive set of linear algebra operations, including matrix multiplication (`matmul`), decompositions (`svd`, `qr`, `cholesky`), and solvers. It also includes experimental extensions for advanced tensor factorizations (e.g., CP and Tucker decompositions).

For details, see [Linear Algebra](#3.3).

**Key Entities:**
- `ivy.matmul`: Standard matrix multiplication [ivy_tests/test_ivy/test_functional/test_core/test_general.py:71-72]().
- `ivy.vecdot`: Vector dot product [ivy_tests/test_ivy/test_functional/test_core/test_general.py:76-77]().

Sources: [ivy_tests/test_ivy/test_functional/test_core/test_general.py:71-77]()

---

## 3.4 Neural Network Layers, Activations & Losses
This section defines the functional building blocks of neural networks. It includes convolution (`conv2d`), linear transformations, activation functions (`relu`, `gelu`), and loss functions (`cross_entropy`). These are framework-agnostic functions that form the basis for Ivy's stateful `Module` system.

For details, see [Neural Network Layers, Activations & Losses](#3.4).

**Key Entities:**
- `ivy.relu`: Standard rectified linear unit [ivy_tests/test_ivy/test_functional/test_core/test_general.py:63-64]().
- `ivy.conv2d`: 2D convolution operation.

Sources: [ivy_tests/test_ivy/test_functional/test_core/test_general.py:63-64]()

---

## 3.5 Gradients, Searching, Sorting & Utility
This domain encompasses higher-order functions and utility operations. It includes automatic differentiation tools (`execute_with_gradients`), array searching (`argmax`, `where`), and sorting. It also contains the `ivy.nest` namespace for operating on recursive `ivy.Container` structures.

For details, see [Gradients, Searching, Sorting & Utility](#3.5).

**Key Entities:**
- `ivy.Container`: A recursive dictionary-like structure for handling groups of arrays [ivy/functional/ivy/general.py:229-233]().
- `ivy.gather`: Dispatches to backend-specific gathering logic [ivy/functional/backends/tensorflow/general.py:143-155]().
- `ivy.inplace_update`: Handles in-place modifications, ensuring compatibility with functional backends like JAX [ivy/functional/backends/numpy/general.py:209-241]().

**Entity Mapping: Nestable Operations**
```mermaid
graph LR
    subgraph NestableLogic ["ivy.func_wrapper.handle_nestable"]
        direction LR
        Entry["Function Call"] --> IsCont{Is Input Container?}
        IsCont -- "Yes" --> Map["ivy.Container.static_fn"]
        IsCont -- "No" --> Native["Backend Implementation"]
    end
    
    Map --> Leaf1["Leaf 1: ivy.Array"]
    Map --> Leaf2["Leaf 2: ivy.Array"]
```
Sources: [ivy/functional/ivy/general.py:35-50](), [ivy/functional/ivy/creation.py:42-74]()

Sources: [ivy/functional/ivy/general.py:187-233](), [ivy/functional/backends/tensorflow/general.py:143-155](), [ivy/functional/backends/numpy/general.py:209-244]()

---

# Page: Array Creation & Manipulation

# Array Creation & Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/creation.py](ivy/data_classes/array/creation.py)
- [ivy/data_classes/array/experimental/creation.py](ivy/data_classes/array/experimental/creation.py)
- [ivy/data_classes/array/experimental/manipulation.py](ivy/data_classes/array/experimental/manipulation.py)
- [ivy/data_classes/container/creation.py](ivy/data_classes/container/creation.py)
- [ivy/data_classes/container/experimental/creation.py](ivy/data_classes/container/experimental/creation.py)
- [ivy/data_classes/container/experimental/manipulation.py](ivy/data_classes/container/experimental/manipulation.py)
- [ivy/functional/backends/jax/creation.py](ivy/functional/backends/jax/creation.py)
- [ivy/functional/backends/jax/experimental/creation.py](ivy/functional/backends/jax/experimental/creation.py)
- [ivy/functional/backends/jax/experimental/manipulation.py](ivy/functional/backends/jax/experimental/manipulation.py)
- [ivy/functional/backends/jax/manipulation.py](ivy/functional/backends/jax/manipulation.py)
- [ivy/functional/backends/mxnet/creation.py](ivy/functional/backends/mxnet/creation.py)
- [ivy/functional/backends/mxnet/experimental/creation.py](ivy/functional/backends/mxnet/experimental/creation.py)
- [ivy/functional/backends/mxnet/manipulation.py](ivy/functional/backends/mxnet/manipulation.py)
- [ivy/functional/backends/numpy/creation.py](ivy/functional/backends/numpy/creation.py)
- [ivy/functional/backends/numpy/experimental/creation.py](ivy/functional/backends/numpy/experimental/creation.py)
- [ivy/functional/backends/numpy/experimental/manipulation.py](ivy/functional/backends/numpy/experimental/manipulation.py)
- [ivy/functional/backends/numpy/manipulation.py](ivy/functional/backends/numpy/manipulation.py)
- [ivy/functional/backends/paddle/creation.py](ivy/functional/backends/paddle/creation.py)
- [ivy/functional/backends/paddle/experimental/creation.py](ivy/functional/backends/paddle/experimental/creation.py)
- [ivy/functional/backends/paddle/experimental/manipulation.py](ivy/functional/backends/paddle/experimental/manipulation.py)
- [ivy/functional/backends/paddle/manipulation.py](ivy/functional/backends/paddle/manipulation.py)
- [ivy/functional/backends/tensorflow/creation.py](ivy/functional/backends/tensorflow/creation.py)
- [ivy/functional/backends/tensorflow/experimental/creation.py](ivy/functional/backends/tensorflow/experimental/creation.py)
- [ivy/functional/backends/tensorflow/experimental/manipulation.py](ivy/functional/backends/tensorflow/experimental/manipulation.py)
- [ivy/functional/backends/tensorflow/manipulation.py](ivy/functional/backends/tensorflow/manipulation.py)
- [ivy/functional/backends/torch/creation.py](ivy/functional/backends/torch/creation.py)
- [ivy/functional/backends/torch/experimental/creation.py](ivy/functional/backends/torch/experimental/creation.py)
- [ivy/functional/backends/torch/experimental/manipulation.py](ivy/functional/backends/torch/experimental/manipulation.py)
- [ivy/functional/backends/torch/manipulation.py](ivy/functional/backends/torch/manipulation.py)
- [ivy/functional/ivy/creation.py](ivy/functional/ivy/creation.py)
- [ivy/functional/ivy/experimental/creation.py](ivy/functional/ivy/experimental/creation.py)
- [ivy/functional/ivy/experimental/manipulation.py](ivy/functional/ivy/experimental/manipulation.py)
- [ivy/functional/ivy/manipulation.py](ivy/functional/ivy/manipulation.py)
- [ivy/utils/assertions.py](ivy/utils/assertions.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_creation.py](ivy_tests/test_ivy/test_functional/test_core/test_creation.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_manipulation.py](ivy_tests/test_ivy/test_functional/test_core/test_manipulation.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_creation.py](ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_creation.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_manipulation.py](ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_manipulation.py)

</details>



The **Array Creation & Manipulation** module provides the foundation for generating and transforming tensors across all supported backends. It is partitioned into two main namespaces: `ivy.functional.ivy.creation` for generating new arrays (e.g., `zeros`, `ones`, `asarray`) and `ivy.functional.ivy.manipulation` for altering the structure or properties of existing arrays (e.g., `reshape`, `stack`, `concat`).

## Array Creation

Creation functions in Ivy follow the Array API Standard while providing extensions for framework-agnostic ML development. The primary entry point for converting external data into the Ivy ecosystem is `ivy.asarray`.

### The `asarray` Pipeline
Unlike simple wrappers, `ivy.asarray` utilizes a specialized set of decorators to handle the complexities of cross-framework data conversion, including nested lists, native shapes, and device placement.

| Component | Responsibility |
|:---|:---|
| `_asarray_handle_nestable` | Maps the function to container leaves if the input is an `ivy.Container` [ivy/functional/ivy/creation.py:42-74](). |
| `_asarray_infer_dtype` | Determines the correct `dtype` by inspecting input objects or using `ivy.default_dtype` [ivy/functional/ivy/creation.py:160-205](). |
| `_asarray_to_native_arrays_and_back` | Converts `ivy.Array` inputs to `ivy.NativeArray` for the backend and wraps the result back into `ivy.Array` [ivy/functional/ivy/creation.py:135-157](). |

### Key Creation Operations
- **Basic Generators**: `ivy.zeros`, `ivy.ones`, `ivy.full`, and `ivy.empty` create arrays of specified shapes and types [ivy/functional/ivy/creation.py:785-832]().
- **Sequence Generators**: `ivy.arange` and `ivy.linspace` generate numerical ranges. The Torch backend, for example, implements a `_differentiable_linspace` to ensure gradients can flow through the start/stop parameters [ivy/functional/backends/torch/creation.py:35-47]().
- **Identity & Diagonal**: `ivy.eye` generates identity matrices, supporting `batch_shape` and diagonal offsets `k` [ivy/functional/ivy/creation.py:444-498]().
- **Interoperability**: `ivy.to_dlpack` and `ivy.from_dlpack` facilitate zero-copy memory sharing between frameworks using the DLPack protocol [ivy/functional/ivy/creation.py:530-575]().

**Sources:** [ivy/functional/ivy/creation.py:1-205](), [ivy/functional/backends/torch/creation.py:35-144](), [ivy/functional/backends/tensorflow/creation.py:37-125]().

---

## Array Manipulation

Manipulation functions allow for reshaping, joining, and splitting arrays. These operations are critical for aligning tensor dimensions during model forward passes.

### Structural Transformations
- **Reshaping**: `ivy.reshape` supports both C-style and Fortran-style ordering. Backends like Torch implement `_reshape_fortran_torch` using permutations to emulate Fortran ordering [ivy/functional/backends/torch/manipulation.py:18-21]().
- **Joining**: `ivy.concat` joins arrays along existing axes [ivy/functional/ivy/manipulation.py:67-117](), while `ivy.stack` joins them along a new axis [ivy/functional/ivy/manipulation.py:657-703]().
- **Expansion/Reduction**: `ivy.expand_dims` inserts singleton dimensions [ivy/functional/ivy/manipulation.py:128-232](), and `ivy.squeeze` removes them [ivy/functional/ivy/manipulation.py:706-816]().

### Data Flow: Reshape Logic
The following diagram illustrates how a `reshape` call traverses from the unified API to backend-specific implementations.

**Reshape Execution Flow**
```mermaid
graph TD
    User["User Code: ivy.reshape(x, shape)"] --> API["ivy.functional.ivy.manipulation.reshape"]
    API --> Wrap1["@handle_nestable"]
    Wrap1 --> Wrap2["@to_native_arrays_and_back"]
    Wrap2 --> BackendDispatch{"current_backend(x)"}
    
    BackendDispatch -- "torch" --> TorchReshape["ivy.functional.backends.torch.manipulation.reshape"]
    BackendDispatch -- "tensorflow" --> TFReshape["ivy.functional.backends.tensorflow.manipulation.reshape"]
    
    TorchReshape --> TorchNative["torch.reshape / _reshape_fortran_torch"]
    TFReshape --> TFNative["tf.reshape / _reshape_fortran_tf"]
```
**Sources:** [ivy/functional/ivy/manipulation.py:465-516](), [ivy/functional/backends/torch/manipulation.py:100-120](), [ivy/functional/backends/tensorflow/manipulation.py:153-171]().

---

## Experimental Extensions

Ivy includes an `experimental` namespace for operations not yet standardized or those providing advanced functionality like tensor decompositions.

### Advanced Creation & Manipulation
- **Tensor Decomposition**: Experimental creation includes `random_cp`, `random_tucker`, and `random_tt` for generating tensors in factorized formats [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_creation.py:16-87]().
- **Segment Operations**: Functions like `unsorted_segment_min` allow for reducing data based on segment IDs, a common pattern in Graph Neural Networks [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_creation.py:90-127]().
- **Padding & Flipping**: `ivy.flatten` provides fine-grained control over which dimensions to collapse [ivy/functional/ivy/experimental/manipulation.py:96-232]().

### Entity Mapping: Creation & Manipulation Space
This diagram maps high-level concepts to the specific code entities responsible for their execution.

**System Entity Map**
```mermaid
graph LR
    subgraph "Creation Entities"
        C1["asarray"] --> E1["_asarray_infer_dtype"]
        C1 --> E2["_asarray_handle_nestable"]
        C2["eye"] --> E3["batch_shape support"]
    end

    subgraph "Manipulation Entities"
        M1["concat"] --> E4["axis validation"]
        M2["reshape"] --> E5["order='F' logic"]
        M3["split"] --> E6["with_remainder logic"]
    end

    subgraph "Experimental"
        X1["flatten"] --> E7["start_dim / end_dim"]
        X2["random_cp"] --> E8["Tensor Decomposition"]
    end

    style C1 fill:none
    style M2 fill:none
    style X1 fill:none
```
**Sources:** [ivy/functional/ivy/creation.py:160-205](), [ivy/functional/ivy/manipulation.py:67-117](), [ivy/functional/ivy/experimental/manipulation.py:96-232]().

## Backend Implementations

Each backend implements these functions to map Ivy's unified signature to native operations.

| Backend | Implementation Detail |
|:---|:---|
| **Torch** | Uses `torch.cat` for `concat` and `torch.reshape` for `expand_dims` [ivy/functional/backends/torch/manipulation.py:28-53](). |
| **TensorFlow** | Handles `tf.errors.InvalidArgumentError` during `concat` to perform automatic type promotion if native TF fails [ivy/functional/backends/tensorflow/manipulation.py:28-53](). |
| **JAX** | Uses `jnp.tile` and `jnp.reshape` to implement `eye` with batch support [ivy/functional/backends/jax/creation.py:111-130](). |
| **NumPy** | Wraps standard `np.arange`, `np.zeros`, and `np.ones` while ensuring default Ivy dtypes (e.g., `float32` instead of `float64`) [ivy/functional/backends/numpy/creation.py:25-43](). |

**Sources:** [ivy/functional/backends/torch/manipulation.py:28-53](), [ivy/functional/backends/tensorflow/manipulation.py:28-53](), [ivy/functional/backends/jax/creation.py:111-130](), [ivy/functional/backends/numpy/creation.py:25-43]().

---

# Page: Elementwise & Statistical Operations

# Elementwise & Statistical Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/experimental/elementwise.py](ivy/data_classes/array/experimental/elementwise.py)
- [ivy/data_classes/array/experimental/statistical.py](ivy/data_classes/array/experimental/statistical.py)
- [ivy/data_classes/array/statistical.py](ivy/data_classes/array/statistical.py)
- [ivy/data_classes/container/experimental/elementwise.py](ivy/data_classes/container/experimental/elementwise.py)
- [ivy/data_classes/container/experimental/statistical.py](ivy/data_classes/container/experimental/statistical.py)
- [ivy/data_classes/container/statistical.py](ivy/data_classes/container/statistical.py)
- [ivy/functional/backends/jax/elementwise.py](ivy/functional/backends/jax/elementwise.py)
- [ivy/functional/backends/jax/experimental/elementwise.py](ivy/functional/backends/jax/experimental/elementwise.py)
- [ivy/functional/backends/jax/experimental/statistical.py](ivy/functional/backends/jax/experimental/statistical.py)
- [ivy/functional/backends/jax/statistical.py](ivy/functional/backends/jax/statistical.py)
- [ivy/functional/backends/mxnet/elementwise.py](ivy/functional/backends/mxnet/elementwise.py)
- [ivy/functional/backends/mxnet/experimental/elementwise.py](ivy/functional/backends/mxnet/experimental/elementwise.py)
- [ivy/functional/backends/mxnet/statistical.py](ivy/functional/backends/mxnet/statistical.py)
- [ivy/functional/backends/numpy/elementwise.py](ivy/functional/backends/numpy/elementwise.py)
- [ivy/functional/backends/numpy/experimental/elementwise.py](ivy/functional/backends/numpy/experimental/elementwise.py)
- [ivy/functional/backends/numpy/experimental/statistical.py](ivy/functional/backends/numpy/experimental/statistical.py)
- [ivy/functional/backends/numpy/statistical.py](ivy/functional/backends/numpy/statistical.py)
- [ivy/functional/backends/paddle/elementwise.py](ivy/functional/backends/paddle/elementwise.py)
- [ivy/functional/backends/paddle/experimental/elementwise.py](ivy/functional/backends/paddle/experimental/elementwise.py)
- [ivy/functional/backends/paddle/experimental/statistical.py](ivy/functional/backends/paddle/experimental/statistical.py)
- [ivy/functional/backends/paddle/statistical.py](ivy/functional/backends/paddle/statistical.py)
- [ivy/functional/backends/tensorflow/elementwise.py](ivy/functional/backends/tensorflow/elementwise.py)
- [ivy/functional/backends/tensorflow/experimental/elementwise.py](ivy/functional/backends/tensorflow/experimental/elementwise.py)
- [ivy/functional/backends/tensorflow/experimental/statistical.py](ivy/functional/backends/tensorflow/experimental/statistical.py)
- [ivy/functional/backends/tensorflow/statistical.py](ivy/functional/backends/tensorflow/statistical.py)
- [ivy/functional/backends/torch/elementwise.py](ivy/functional/backends/torch/elementwise.py)
- [ivy/functional/backends/torch/experimental/elementwise.py](ivy/functional/backends/torch/experimental/elementwise.py)
- [ivy/functional/backends/torch/experimental/statistical.py](ivy/functional/backends/torch/experimental/statistical.py)
- [ivy/functional/backends/torch/statistical.py](ivy/functional/backends/torch/statistical.py)
- [ivy/functional/ivy/elementwise.py](ivy/functional/ivy/elementwise.py)
- [ivy/functional/ivy/experimental/elementwise.py](ivy/functional/ivy/experimental/elementwise.py)
- [ivy/functional/ivy/experimental/statistical.py](ivy/functional/ivy/experimental/statistical.py)
- [ivy/functional/ivy/statistical.py](ivy/functional/ivy/statistical.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_elementwise.py](ivy_tests/test_ivy/test_functional/test_core/test_elementwise.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_statistical.py](ivy_tests/test_ivy/test_functional/test_core/test_statistical.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_elementwise.py](ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_elementwise.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_statistical.py](ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_statistical.py)

</details>



This section covers the unified functional API for elementwise and statistical operations. These operations form the backbone of tensor computations, providing framework-agnostic implementations for arithmetic, trigonometry, bitwise logic, and descriptive statistics.

## Elementwise Operations

Elementwise operations in Ivy are defined in `ivy.functional.ivy.elementwise`. These functions apply a transformation to each individual element of an array independently. They follow the [Array API Standard](https://data-apis.org/array-api/latest/) and are designed to handle broadcasting, type promotion, and device placement automatically through Ivy's decorator pipeline.

### Implementation Architecture
Every elementwise function in Ivy follows a dispatch pattern. The high-level API in `ivy/functional/ivy/elementwise.py` acts as a router that delegates the computation to the currently active backend (e.g., PyTorch, TensorFlow, JAX, or NumPy).

**Data Flow for `ivy.abs`:**
1.  **Call:** `ivy.abs(x)` is called.
2.  **Decorators:** The function is wrapped by multiple decorators including `handle_nestable` (to support `ivy.Container`), `to_native_arrays_and_back` (to convert `ivy.Array` to backend-native tensors), and `handle_device` [ivy/functional/ivy/elementwise.py:25-32]().
3.  **Dispatch:** The function calls `ivy.current_backend(x).abs(x)` [ivy/functional/ivy/elementwise.py:125]().
4.  **Backend Execution:** The specific backend implementation (e.g., `tf.abs` or `torch.abs`) executes the operation [ivy/functional/backends/tensorflow/elementwise.py:23](), [ivy/functional/backends/torch/elementwise.py:251]().

### Mapping Natural Language to Code Entities (Elementwise)

The following diagram illustrates how standard mathematical categories map to specific Ivy code entities and their backend counterparts.

| Diagram: Elementwise Dispatch Mapping |
| :--- |
```mermaid
graph TD
    subgraph "Unified API (ivy.functional.ivy.elementwise)"
        ABS["abs()"]
        ADD["add()"]
        BIT_AND["bitwise_and()"]
        SIN["sin()"]
    end

    subgraph "Backend Implementations"
        TORCH_OP["ivy.functional.backends.torch.elementwise"]
        TF_OP["ivy.functional.backends.tensorflow.elementwise"]
        JAX_OP["ivy.functional.backends.jax.elementwise"]
        NP_OP["ivy.functional.backends.numpy.elementwise"]
    end

    ABS -->|dispatch| TORCH_OP
    ADD -->|dispatch| TF_OP
    BIT_AND -->|dispatch| JAX_OP
    SIN -->|dispatch| NP_OP

    style ABS stroke-width:2px
    style ADD stroke-width:2px
    style BIT_AND stroke-width:2px
    style SIN stroke-width:2px
```
**Sources:** [ivy/functional/ivy/elementwise.py:33-125](), [ivy/functional/backends/torch/elementwise.py:24-35](), [ivy/functional/backends/tensorflow/elementwise.py:45-60]()

### Key Elementwise Categories
| Category | Examples | File Reference |
| :--- | :--- | :--- |
| **Arithmetic** | `add`, `subtract`, `multiply`, `divide`, `pow`, `sqrt` | [ivy/functional/ivy/elementwise.py:229-270]() |
| **Trigonometric** | `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `atan2` | [ivy/functional/ivy/elementwise.py:136-210]() |
| **Logical** | `logical_and`, `logical_or`, `logical_xor`, `logical_not` | [ivy/functional/ivy/elementwise.py:270-350]() |
| **Bitwise** | `bitwise_and`, `bitwise_or`, `bitwise_xor`, `bitwise_invert` | [ivy/functional/ivy/elementwise.py:111-190]() |
| **Rounding** | `ceil`, `floor`, `trunc`, `round` | [ivy/functional/ivy/elementwise.py:193-205]() |

## Statistical Operations

Statistical operations in `ivy.functional.ivy.statistical` reduce the dimensionality of arrays by computing aggregates (like mean or sum) along specified axes.

### Reduction Logic
Most statistical functions support an `axis` argument, which can be an integer or a sequence of integers. If `axis` is `None`, the reduction is performed over the entire array [ivy/functional/ivy/statistical.py:77-81]().

Ivy handles specific backend quirks, such as PyTorch's `unbiased` parameter for variance and standard deviation, by mapping Ivy's `correction` argument to the appropriate backend flags [ivy/functional/backends/torch/statistical.py:170-185]().

### Mapping Natural Language to Code Entities (Statistical)

| Diagram: Statistical Reduction Flow |
| :--- |
```mermaid
graph LR
    subgraph "Input Space"
        ARR["ivy.Array (shape: 2,3)"]
    end

    subgraph "Ivy Statistical API"
        MEAN["ivy.mean(axis=0)"]
        SUM["ivy.sum(axis=1)"]
    end

    subgraph "Backend Execution"
        TORCH_MEAN["torch.mean"]
        TF_SUM["tf.reduce_sum"]
    end

    ARR --> MEAN
    ARR --> SUM
    MEAN --> TORCH_MEAN
    SUM --> TF_SUM

    subgraph "Output Space"
        RES1["Result (shape: 3)"]
        RES2["Result (shape: 2)"]
    end

    TORCH_MEAN --> RES1
    TF_SUM --> RES2
```
**Sources:** [ivy/functional/ivy/statistical.py:380-450](), [ivy/functional/backends/torch/statistical.py:88-107](), [ivy/functional/backends/tensorflow/statistical.py:1-20]()

### Primary Statistical Functions
*   **`min` / `max`**: Computes the minimum or maximum value along axes [ivy/functional/ivy/statistical.py:46-170]().
*   **`mean`**: Computes the arithmetic mean. It automatically promotes integer inputs to the default float dtype to maintain precision [ivy/functional/backends/torch/statistical.py:88-107]().
*   **`sum` / `prod`**: Computes the sum or product of elements [ivy/functional/ivy/statistical.py:455-580]().
*   **`std` / `var`**: Computes standard deviation and variance, supporting custom `correction` (degrees of freedom) [ivy/functional/backends/torch/statistical.py:156-221]().

## Experimental & Special Functions

Ivy includes an `experimental` namespace for operations not yet part of the formal Array API standard or those providing specialized mathematical capabilities.

### Special Functions
Located in `ivy.functional.ivy.experimental.elementwise`, these include:
*   **`lgamma`**: Log-gamma function [ivy/functional/backends/tensorflow/experimental/elementwise.py:60-66]().
*   **`sinc`**: The normalized sinc function [ivy/functional/backends/tensorflow/experimental/elementwise.py:69-77]().
*   **`erf`**: Error function (often used in Gaussian distributions).

### Advanced Statistical Ops
*   **`nansum` / `nanmean`**: Versions of sum/mean that ignore `NaN` values [ivy/functional/backends/tensorflow/experimental/elementwise.py:150-160]().
*   **`allclose` / `isclose`**: Numerical comparison functions with tolerance [ivy/functional/ivy/experimental/elementwise.py:195-232]().

## Testing and Verification

Elementwise and statistical operations are rigorously tested using Hypothesis to ensure cross-backend parity. The tests verify:
1.  **Broadcasting**: Correct behavior when operating on arrays of different shapes [ivy_tests/test_ivy/test_functional/test_core/test_elementwise.py:73-90]().
2.  **Dtype Promotion**: Verification that the resulting dtype matches the expected promotion rules [ivy_tests/test_ivy/test_functional/test_core/test_elementwise.py:108-119]().
3.  **Gradient Consistency**: Ensuring that backpropagation through these operations yields identical results across frameworks [ivy_tests/test_ivy/test_functional/test_core/test_statistical.py:138-144]().

**Sources:**
*   [ivy/functional/ivy/elementwise.py:1-125]()
*   [ivy/functional/ivy/statistical.py:1-170]()
*   [ivy/functional/backends/torch/elementwise.py:1-251]()
*   [ivy/functional/backends/tensorflow/elementwise.py:1-60]()
*   [ivy/functional/backends/jax/elementwise.py:1-52]()
*   [ivy/functional/backends/numpy/elementwise.py:1-55]()
*   [ivy/functional/backends/torch/statistical.py:1-221]()
*   [ivy/functional/backends/tensorflow/experimental/elementwise.py:1-160]()
*   [ivy_tests/test_ivy/test_functional/test_core/test_elementwise.py:27-152]()
*   [ivy_tests/test_ivy/test_functional/test_core/test_statistical.py:39-107]()

---

# Page: Linear Algebra

# Linear Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/experimental/linear_algebra.py](ivy/data_classes/array/experimental/linear_algebra.py)
- [ivy/data_classes/container/experimental/linear_algebra.py](ivy/data_classes/container/experimental/linear_algebra.py)
- [ivy/functional/backends/jax/experimental/linear_algebra.py](ivy/functional/backends/jax/experimental/linear_algebra.py)
- [ivy/functional/backends/jax/linear_algebra.py](ivy/functional/backends/jax/linear_algebra.py)
- [ivy/functional/backends/mxnet/experimental/linear_algebra.py](ivy/functional/backends/mxnet/experimental/linear_algebra.py)
- [ivy/functional/backends/mxnet/experimental/norms.py](ivy/functional/backends/mxnet/experimental/norms.py)
- [ivy/functional/backends/mxnet/linear_algebra.py](ivy/functional/backends/mxnet/linear_algebra.py)
- [ivy/functional/backends/numpy/experimental/linear_algebra.py](ivy/functional/backends/numpy/experimental/linear_algebra.py)
- [ivy/functional/backends/numpy/linear_algebra.py](ivy/functional/backends/numpy/linear_algebra.py)
- [ivy/functional/backends/paddle/experimental/linear_algebra.py](ivy/functional/backends/paddle/experimental/linear_algebra.py)
- [ivy/functional/backends/paddle/linear_algebra.py](ivy/functional/backends/paddle/linear_algebra.py)
- [ivy/functional/backends/tensorflow/experimental/linear_algebra.py](ivy/functional/backends/tensorflow/experimental/linear_algebra.py)
- [ivy/functional/backends/tensorflow/linear_algebra.py](ivy/functional/backends/tensorflow/linear_algebra.py)
- [ivy/functional/backends/torch/experimental/linear_algebra.py](ivy/functional/backends/torch/experimental/linear_algebra.py)
- [ivy/functional/backends/torch/linear_algebra.py](ivy/functional/backends/torch/linear_algebra.py)
- [ivy/functional/ivy/experimental/linear_algebra.py](ivy/functional/ivy/experimental/linear_algebra.py)
- [ivy/functional/ivy/linear_algebra.py](ivy/functional/ivy/linear_algebra.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_linalg.py](ivy_tests/test_ivy/test_functional/test_core/test_linalg.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_linalg.py](ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_linalg.py)

</details>



The `ivy.functional.ivy.linear_algebra` module provides a unified interface for standard linear algebra operations, adhering to the [Array API Standard](https://data-apis.org/array-api/latest/extensions/index.html). It enables framework-agnostic execution of matrix factorizations, decompositions, and solvers by delegating to backend-specific implementations in PyTorch, TensorFlow, JAX, and NumPy.

## System Architecture and Data Flow

The linear algebra subsystem follows Ivy's standard dispatch pattern. The high-level API functions in `ivy/functional/ivy/linear_algebra.py` are decorated with the `FN_DECORATORS` pipeline to handle array conversion, device management, and nestable container operations.

### Linear Algebra Dispatch Flow

This diagram illustrates how a call to a linear algebra function (e.g., `matmul`) flows from the unified API to the specific backend implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["Compute Matrix Multiplication"]
    end

    subgraph "Code Entity Space"
        IvyLA["ivy.matmul"]
        Wrapper["to_native_arrays_and_back"]
        BackendSwitch["current_backend(x1).matmul"]
        
        subgraph "Backends"
            TorchImpl["ivy.functional.backends.torch.linear_algebra.matmul"]
            TFImpl["ivy.functional.backends.tensorflow.linear_algebra.matmul"]
            JaxImpl["ivy.functional.backends.jax.linear_algebra.matmul"]
            NumpyImpl["ivy.functional.backends.numpy.linear_algebra.matmul"]
        end
    end

    UserReq --> IvyLA
    IvyLA --> Wrapper
    Wrapper --> BackendSwitch
    BackendSwitch --> TorchImpl
    BackendSwitch --> TFImpl
    BackendSwitch --> JaxImpl
    BackendSwitch --> NumpyImpl
```

**Sources:**
- `ivy/functional/ivy/linear_algebra.py:302-315` (matmul definition)
- `ivy/functional/backends/torch/linear_algebra.py:165-190` (Torch matmul)
- `ivy/functional/backends/tensorflow/linear_algebra.py:204-214` (TF matmul)

---

## Core Linear Algebra Operations

The module covers fundamental operations required for scientific computing and machine learning.

### Matrix Factorizations
| Function | Description | Source |
| :--- | :--- | :--- |
| `cholesky` | Computes the Cholesky decomposition of a square symmetric positive-definite matrix. | [ivy/functional/ivy/linear_algebra.py:36-42]() |
| `qr` | Computes the QR decomposition of a matrix. | [ivy/functional/ivy/linear_algebra.py:654-661]() |
| `svd` | Computes the singular value decomposition. | [ivy/functional/ivy/linear_algebra.py:879-887]() |

### Eigenvalues and Solvers
| Function | Description | Source |
| :--- | :--- | :--- |
| `eigh` | Computes eigenvalues and eigenvectors of a Hermitian matrix. | [ivy/functional/ivy/linear_algebra.py:348-356]() |
| `eigvalsh` | Computes eigenvalues only for a Hermitian matrix. | [ivy/functional/ivy/linear_algebra.py:441-449]() |
| `solve` | Solves a linear system of equations `AX = B`. | [ivy/functional/ivy/linear_algebra.py:814-821]() |
| `inv` | Computes the multiplicative inverse of a square matrix. | [ivy/functional/ivy/linear_algebra.py:537-545]() |

### Norms and Metrics
| Function | Description | Source |
| :--- | :--- | :--- |
| `matrix_norm` | Computes the matrix norm (Frobenius, Nuclear, etc.). | [ivy/functional/ivy/linear_algebra.py:596-606]() |
| `vector_norm` | Computes the vector norm of an array. | [ivy/functional/ivy/linear_algebra.py:1020-1029]() |
| `det` | Computes the determinant of a square matrix. | [ivy/functional/ivy/linear_algebra.py:228-234]() |
| `matrix_rank` | Returns the numerical rank of a matrix. | [ivy/functional/ivy/linear_algebra.py:618-626]() |

**Sources:**
- `ivy/functional/ivy/linear_algebra.py:1-1100` (API Definitions)

---

## Backend Implementation Details

Ivy handles the nuances of different backend engines, such as handling `upper`/`lower` triangular flags or managing `out` arguments for in-place updates.

### Backend Complexity Diagram

This diagram maps specific backend functions and how Ivy reconciles their differences (e.g., PyTorch's `support_native_out` vs TensorFlow's lack thereof for certain ops).

```mermaid
graph LR
    subgraph "Ivy API Layer"
        IVY_CHOL["ivy.cholesky(x, upper=True)"]
    end

    subgraph "Backend Adaptors"
        subgraph "Torch Backend"
            TORCH_L["torch.linalg.cholesky"]
            TORCH_T["torch.transpose"]
            TORCH_L --> TORCH_T
        end

        subgraph "TF Backend"
            TF_L["tf.linalg.cholesky"]
            TF_T["tf.transpose"]
            TF_L --> TF_T
        end
    end

    IVY_CHOL -- "upper=True" --> TORCH_T
    IVY_CHOL -- "upper=True" --> TF_T
```

### Implementation Notes:
- **TensorFlow**: Many operations like `cholesky` [ivy/functional/backends/tensorflow/linear_algebra.py:28-33]() and `det` [ivy/functional/backends/tensorflow/linear_algebra.py:71-77]() use the `tf.linalg` namespace. TF requires manual transposition if `upper=True` is requested but not natively supported by the specific op.
- **PyTorch**: Ivy utilizes `torch.linalg`. Functions often explicitly set `.support_native_out = True` [ivy/functional/backends/torch/linear_algebra.py:42]() to indicate that the backend function can handle the `out` argument directly.
- **JAX**: JAX implementations typically rely on `jnp.linalg` [ivy/functional/backends/jax/linear_algebra.py:29-34](). Because JAX is functional/immutable, `out` arguments are handled via Ivy's wrapper rather than native JAX support.

**Sources:**
- `ivy/functional/backends/tensorflow/linear_algebra.py:21-33` (TF Cholesky)
- `ivy/functional/backends/torch/linear_algebra.py:24-42` (Torch Cholesky)
- `ivy/functional/backends/jax/linear_algebra.py:26-34` (JAX Cholesky)

---

## Experimental Extensions

The `ivy.functional.ivy.experimental` namespace contains advanced linear algebra routines that are not yet part of the standard Array API but are essential for deep learning research.

### Advanced Solvers and Factorizations
- **`lu_factor` & `lu_solve`**: Standard LU decomposition used for solving systems of equations. JAX implementation uses `jax.scipy.linalg.lu_factor` [ivy/functional/backends/jax/experimental/linear_algebra.py:177-193]().
- **`eigh_tridiagonal`**: Efficient eigenvalue computation for tridiagonal matrices. Ivy provides a compositional fallback in `ivy/functional/ivy/experimental/linear_algebra.py:140-162]() using `ivy.diag` and `ivy.linalg.eigh`.
- **`matrix_exp`**: Computes the matrix exponential. Supported via `torch.linalg.matrix_exp` [ivy/functional/backends/torch/experimental/linear_algebra.py:115-121]() and `tf.linalg.expm` [ivy/functional/backends/tensorflow/experimental/linear_algebra.py:130-136]().

### Utility Functions
- **`diagflat`**: Creates a 2D array with the flattened input as a diagonal. Backends like Torch [ivy/functional/backends/torch/experimental/linear_algebra.py:15-96]() implement complex logic to handle `num_rows`, `num_cols`, and `padding_value`.
- **`adjoint`**: Computes the conjugate transpose. It includes a dimension check via `_check_valid_dimension_size` [ivy/functional/ivy/experimental/linear_algebra.py:24-25]().

**Sources:**
- `ivy/functional/ivy/experimental/linear_algebra.py:32-162` (Experimental API)
- `ivy/functional/backends/torch/experimental/linear_algebra.py:178-216` (Experimental Torch)
- `ivy/functional/backends/jax/experimental/linear_algebra.py:177-206` (Experimental JAX)

---

## Testing and Stability

Linear algebra operations are tested for stability and precision using Hypothesis.
- **Stability Checks**: Matrix stability is verified using `matrix_is_stable` [ivy_tests/test_ivy/test_functional/test_core/test_linalg.py:11-13]().
- **Data Generation**: Custom strategies like `_det_helper` [ivy_tests/test_ivy/test_functional/test_core/test_linalg.py:20-32]() and `_get_dtype_and_matrix` [ivy_tests/test_ivy/test_functional/test_core/test_linalg.py:57-92]() ensure that matrices generated for tests are well-conditioned (e.g., symmetric for `eigh`).

**Sources:**
- `ivy_tests/test_ivy/test_functional/test_core/test_linalg.py:20-92` (Hypothesis helpers)

---

# Page: Neural Network Layers, Activations & Losses

# Neural Network Layers, Activations & Losses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/activations.py](ivy/data_classes/array/activations.py)
- [ivy/data_classes/array/experimental/activations.py](ivy/data_classes/array/experimental/activations.py)
- [ivy/data_classes/array/experimental/layers.py](ivy/data_classes/array/experimental/layers.py)
- [ivy/data_classes/array/experimental/losses.py](ivy/data_classes/array/experimental/losses.py)
- [ivy/data_classes/array/experimental/norms.py](ivy/data_classes/array/experimental/norms.py)
- [ivy/data_classes/container/activations.py](ivy/data_classes/container/activations.py)
- [ivy/data_classes/container/experimental/activations.py](ivy/data_classes/container/experimental/activations.py)
- [ivy/data_classes/container/experimental/layers.py](ivy/data_classes/container/experimental/layers.py)
- [ivy/data_classes/container/experimental/losses.py](ivy/data_classes/container/experimental/losses.py)
- [ivy/data_classes/container/experimental/norms.py](ivy/data_classes/container/experimental/norms.py)
- [ivy/functional/backends/jax/activations.py](ivy/functional/backends/jax/activations.py)
- [ivy/functional/backends/jax/experimental/activations.py](ivy/functional/backends/jax/experimental/activations.py)
- [ivy/functional/backends/jax/experimental/layers.py](ivy/functional/backends/jax/experimental/layers.py)
- [ivy/functional/backends/jax/experimental/losses.py](ivy/functional/backends/jax/experimental/losses.py)
- [ivy/functional/backends/jax/experimental/norms.py](ivy/functional/backends/jax/experimental/norms.py)
- [ivy/functional/backends/jax/layers.py](ivy/functional/backends/jax/layers.py)
- [ivy/functional/backends/jax/set.py](ivy/functional/backends/jax/set.py)
- [ivy/functional/backends/mxnet/activations.py](ivy/functional/backends/mxnet/activations.py)
- [ivy/functional/backends/mxnet/experimental/layers.py](ivy/functional/backends/mxnet/experimental/layers.py)
- [ivy/functional/backends/mxnet/layers.py](ivy/functional/backends/mxnet/layers.py)
- [ivy/functional/backends/mxnet/set.py](ivy/functional/backends/mxnet/set.py)
- [ivy/functional/backends/numpy/activations.py](ivy/functional/backends/numpy/activations.py)
- [ivy/functional/backends/numpy/experimental/activations.py](ivy/functional/backends/numpy/experimental/activations.py)
- [ivy/functional/backends/numpy/experimental/layers.py](ivy/functional/backends/numpy/experimental/layers.py)
- [ivy/functional/backends/numpy/experimental/losses.py](ivy/functional/backends/numpy/experimental/losses.py)
- [ivy/functional/backends/numpy/experimental/norms.py](ivy/functional/backends/numpy/experimental/norms.py)
- [ivy/functional/backends/numpy/layers.py](ivy/functional/backends/numpy/layers.py)
- [ivy/functional/backends/numpy/set.py](ivy/functional/backends/numpy/set.py)
- [ivy/functional/backends/paddle/activations.py](ivy/functional/backends/paddle/activations.py)
- [ivy/functional/backends/paddle/experimental/activations.py](ivy/functional/backends/paddle/experimental/activations.py)
- [ivy/functional/backends/paddle/experimental/layers.py](ivy/functional/backends/paddle/experimental/layers.py)
- [ivy/functional/backends/paddle/experimental/losses.py](ivy/functional/backends/paddle/experimental/losses.py)
- [ivy/functional/backends/paddle/experimental/norms.py](ivy/functional/backends/paddle/experimental/norms.py)
- [ivy/functional/backends/paddle/experimental/sparse_array.py](ivy/functional/backends/paddle/experimental/sparse_array.py)
- [ivy/functional/backends/paddle/layers.py](ivy/functional/backends/paddle/layers.py)
- [ivy/functional/backends/paddle/random.py](ivy/functional/backends/paddle/random.py)
- [ivy/functional/backends/paddle/searching.py](ivy/functional/backends/paddle/searching.py)
- [ivy/functional/backends/paddle/set.py](ivy/functional/backends/paddle/set.py)
- [ivy/functional/backends/paddle/sorting.py](ivy/functional/backends/paddle/sorting.py)
- [ivy/functional/backends/tensorflow/activations.py](ivy/functional/backends/tensorflow/activations.py)
- [ivy/functional/backends/tensorflow/experimental/activations.py](ivy/functional/backends/tensorflow/experimental/activations.py)
- [ivy/functional/backends/tensorflow/experimental/layers.py](ivy/functional/backends/tensorflow/experimental/layers.py)
- [ivy/functional/backends/tensorflow/experimental/losses.py](ivy/functional/backends/tensorflow/experimental/losses.py)
- [ivy/functional/backends/tensorflow/experimental/norms.py](ivy/functional/backends/tensorflow/experimental/norms.py)
- [ivy/functional/backends/tensorflow/layers.py](ivy/functional/backends/tensorflow/layers.py)
- [ivy/functional/backends/tensorflow/set.py](ivy/functional/backends/tensorflow/set.py)
- [ivy/functional/backends/torch/activations.py](ivy/functional/backends/torch/activations.py)
- [ivy/functional/backends/torch/experimental/activations.py](ivy/functional/backends/torch/experimental/activations.py)
- [ivy/functional/backends/torch/experimental/layers.py](ivy/functional/backends/torch/experimental/layers.py)
- [ivy/functional/backends/torch/experimental/losses.py](ivy/functional/backends/torch/experimental/losses.py)
- [ivy/functional/backends/torch/experimental/norms.py](ivy/functional/backends/torch/experimental/norms.py)
- [ivy/functional/backends/torch/layers.py](ivy/functional/backends/torch/layers.py)
- [ivy/functional/backends/torch/set.py](ivy/functional/backends/torch/set.py)
- [ivy/functional/frontends/jax/nn/non_linear_activations.py](ivy/functional/frontends/jax/nn/non_linear_activations.py)
- [ivy/functional/frontends/torch/nn/functional/__init__.py](ivy/functional/frontends/torch/nn/functional/__init__.py)
- [ivy/functional/frontends/torch/nn/functional/layer_functions.py](ivy/functional/frontends/torch/nn/functional/layer_functions.py)
- [ivy/functional/frontends/torch/nn/functional/loss_functions.py](ivy/functional/frontends/torch/nn/functional/loss_functions.py)
- [ivy/functional/frontends/torch/nn/functional/non_linear_activation_functions.py](ivy/functional/frontends/torch/nn/functional/non_linear_activation_functions.py)
- [ivy/functional/frontends/torch/nn/functional/norms.py](ivy/functional/frontends/torch/nn/functional/norms.py)
- [ivy/functional/ivy/activations.py](ivy/functional/ivy/activations.py)
- [ivy/functional/ivy/experimental/activations.py](ivy/functional/ivy/experimental/activations.py)
- [ivy/functional/ivy/experimental/layers.py](ivy/functional/ivy/experimental/layers.py)
- [ivy/functional/ivy/experimental/losses.py](ivy/functional/ivy/experimental/losses.py)
- [ivy/functional/ivy/experimental/norms.py](ivy/functional/ivy/experimental/norms.py)
- [ivy/functional/ivy/layers.py](ivy/functional/ivy/layers.py)
- [ivy/functional/ivy/losses.py](ivy/functional/ivy/losses.py)
- [ivy/functional/ivy/norms.py](ivy/functional/ivy/norms.py)
- [ivy/functional/ivy/set.py](ivy/functional/ivy/set.py)
- [ivy/functional/ivy/sorting.py](ivy/functional/ivy/sorting.py)
- [ivy/functional/ivy/utility.py](ivy/functional/ivy/utility.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_nn/test_non_linear_activations.py](ivy_tests/test_ivy/test_frontends/test_jax/test_nn/test_non_linear_activations.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_layer_functions.py](ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_layer_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_loss_functions.py](ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_loss_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_non_linear_activation_functions.py](ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_non_linear_activation_functions.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_set.py](ivy_tests/test_ivy/test_functional/test_core/test_set.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_sorting.py](ivy_tests/test_ivy/test_functional/test_core/test_sorting.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_norms.py](ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_norms.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_activations.py](ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_activations.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_layers.py](ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_layers.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_losses.py](ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_losses.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_norms.py](ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_norms.py)
- [ivy_tests/test_ivy/test_functional/test_nn/test_activations.py](ivy_tests/test_ivy/test_functional/test_nn/test_activations.py)
- [ivy_tests/test_ivy/test_functional/test_nn/test_layers.py](ivy_tests/test_ivy/test_functional/test_nn/test_layers.py)
- [ivy_tests/test_ivy/test_functional/test_nn/test_losses.py](ivy_tests/test_ivy/test_functional/test_nn/test_losses.py)
- [ivy_tests/test_ivy/test_functional/test_nn/test_norms.py](ivy_tests/test_ivy/test_functional/test_nn/test_norms.py)

</details>



This page covers the functional implementation of neural network components in Ivy, specifically focusing on layers (convolutions, linear, attention), activation functions, loss functions, and normalization techniques. These functions are framework-agnostic and dispatch to backend-specific implementations (PyTorch, TensorFlow, JAX, etc.).

## 1. Neural Network Layers

Ivy provides a comprehensive suite of layers in `ivy.functional.ivy.layers`. These are designed to handle both standard execution and batched weight scenarios, which is useful for meta-learning or ensemble methods.

### 1.1 Linear Transformation
The `linear` function applies $y = xW^T + b$. It supports batching of weight matrices, allowing different parameters for different samples in a batch [ivy/functional/ivy/layers.py:94-102]().

### 1.2 Convolutional Layers
Ivy supports 1D, 2D, and 3D convolutions and their transposed (deconvolution) counterparts. The implementation handles complex padding logic and data format conversions (e.g., NWC vs NCW) to ensure consistency across backends [ivy/functional/ivy/layers.py:270-320]().

| Function | Description | Typical Data Format |
| :--- | :--- | :--- |
| `conv1d` | 1D convolution | `NWC` (Batch, Width, Channel) |
| `conv2d` | 2D convolution | `NHWC` (Batch, Height, Width, Channel) |
| `conv3d` | 3D convolution | `NDHWC` (Batch, Depth, Height, Width, Channel) |
| `conv_general_dilated` | Generic N-D convolution | User-defined |

### 1.3 Attention Mechanisms
The `multi_head_attention` layer is a core component for Transformer architectures. It efficiently handles self-attention and cross-attention by utilizing an internal `_in_projection` helper [ivy/functional/ivy/layers.py:40-84]().

**Data Flow: Multi-Head Attention Projection**
```mermaid
graph TD
    subgraph "ivy.functional.ivy.layers"
        Q["query"] --> INP["_in_projection"]
        K["key"] --> INP
        V["value"] --> INP
        W["in_proj_weights"] --> INP
        
        INP --> L["ivy.linear"]
        L --> S["split(axis=-1)"]
        
        S --> Qp["q_proj"]
        S --> Kp["k_proj"]
        S --> Vp["v_proj"]
    end
```
*Sources: [ivy/functional/ivy/layers.py:40-84](), [ivy/functional/ivy/layers.py:601-620]()*

---

## 2. Activation Functions

Activations are located in `ivy.functional.ivy.activations`. They provide the non-linearities required for deep networks.

### 2.1 Standard Activations
*   **ReLU**: `ivy.relu` computes $max(0, x)$.
*   **Leaky ReLU**: `ivy.leaky_relu` computes $max(0, x) + \alpha \cdot min(0, x)$.
*   **GELU**: `ivy.gelu` supports both exact and `tanh` approximations [ivy/functional/frontends/torch/nn/functional/non_linear_activation_functions.py:52-61]().
*   **Sigmoid/Softmax**: Standard probabilistic activations.

### 2.2 Experimental Activations
The experimental namespace `ivy.functional.ivy.experimental.activations` contains newer or less common functions like `mish`, `swish`, and `thresholded_relu`.

**Activation Entity Mapping**
```mermaid
graph LR
    subgraph "API Space"
        A["ivy.relu"]
        B["ivy.gelu"]
        C["ivy.softmax"]
    end

    subgraph "Backend Implementation (e.g. PyTorch)"
        A --> AT["torch.nn.functional.relu"]
        B --> BT["torch.nn.functional.gelu"]
        C --> CT["torch.nn.functional.softmax"]
    end
    
    subgraph "Backend Implementation (e.g. TensorFlow)"
        A --> ATF["tf.nn.relu"]
        B --> BTF["tf.nn.gelu"]
        C --> CTF["tf.nn.softmax"]
    end
```
*Sources: [ivy/functional/backends/torch/activations.py](), [ivy/functional/backends/tensorflow/activations.py]()*

---

## 3. Loss Functions

Loss functions are defined in `ivy.functional.ivy.losses`. They typically support various `reduction` modes: `'none'`, `'sum'`, and `'mean'` [ivy/functional/ivy/losses.py:19-26]().

### 3.1 Cross Entropy
The `cross_entropy` function handles both class indices and one-hot encoded labels. It includes an `epsilon` parameter for label smoothing [ivy/functional/ivy/losses.py:37-47]().

*   **Logic**: If `true` labels are integers, Ivy internally applies `one_hot` before computing the negative log-likelihood of the `softmax` predictions [ivy/functional/ivy/losses.py:91-107]().

### 3.2 Binary Cross Entropy
`binary_cross_entropy` computes the loss between binary labels and predictions. It supports `from_logits` to internally apply the sigmoid for better numerical stability [ivy/functional/ivy/losses.py:145-157]().

| Loss Function | Key Parameters | Purpose |
| :--- | :--- | :--- |
| `cross_entropy` | `axis`, `epsilon`, `reduction` | Multi-class classification |
| `binary_cross_entropy` | `from_logits`, `pos_weight` | Binary classification |
| `sparse_cross_entropy` | `true` (indices) | Efficient multi-class |

---

## 4. Normalization Layers

Normalization functions are found in `ivy.functional.ivy.norms` and `ivy.functional.ivy.experimental.norms`.

*   **Layer Normalization**: `ivy.layer_norm` normalizes across the feature dimension.
*   **Batch Normalization**: `ivy.batch_norm` (experimental) maintains running means and variances.
*   **Local Response Normalization**: `ivy.local_response_norm` implements the normalization used in AlexNet [ivy/functional/frontends/torch/nn/functional/non_linear_activation_functions.py:129-138]().

---

## 5. Experimental Layers & Pooling

The `ivy.functional.ivy.experimental.layers` module contains advanced pooling operations and specialized layers that are still in the experimental phase.

### 5.1 Max Pooling
Ivy supports 1D, 2D, and 3D max pooling. A significant technical detail is the handling of `ceil_mode` and `dilation`, which often differ in implementation between JAX, TensorFlow, and PyTorch.

*   **JAX Backend**: Uses `jlax.reduce_window` to implement pooling [ivy/functional/backends/jax/experimental/layers.py:154-159]().
*   **TensorFlow Backend**: Uses `tf.nn.pool` and manually handles `ceil_mode` via `tf.pad` if necessary [ivy/functional/backends/tensorflow/experimental/layers.py:96-98]().
*   **PyTorch Backend**: Dispatches to `torch.nn.functional.max_pool2d` but includes logic to handle asymmetric padding not natively supported by Torch [ivy/functional/backends/torch/experimental/layers.py:150-162]().

**Sources:**
- `ivy/functional/ivy/layers.py`
- `ivy/functional/ivy/activations.py`
- `ivy/functional/ivy/losses.py`
- `ivy/functional/ivy/experimental/layers.py`
- `ivy/functional/backends/jax/experimental/layers.py`
- `ivy/functional/backends/tensorflow/experimental/layers.py`
- `ivy/functional/backends/torch/experimental/layers.py`
- `ivy/functional/frontends/torch/nn/functional/loss_functions.py`
- `ivy/functional/frontends/torch/nn/functional/non_linear_activation_functions.py`

---

# Page: Gradients, Searching, Sorting & Utility

# Gradients, Searching, Sorting & Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/experimental/random.py](ivy/data_classes/array/experimental/random.py)
- [ivy/data_classes/container/experimental/random.py](ivy/data_classes/container/experimental/random.py)
- [ivy/functional/__init__.py](ivy/functional/__init__.py)
- [ivy/functional/backends/jax/control_flow_ops.py](ivy/functional/backends/jax/control_flow_ops.py)
- [ivy/functional/backends/jax/experimental/random.py](ivy/functional/backends/jax/experimental/random.py)
- [ivy/functional/backends/jax/experimental/sparse_array.py](ivy/functional/backends/jax/experimental/sparse_array.py)
- [ivy/functional/backends/jax/gradients.py](ivy/functional/backends/jax/gradients.py)
- [ivy/functional/backends/jax/random.py](ivy/functional/backends/jax/random.py)
- [ivy/functional/backends/jax/searching.py](ivy/functional/backends/jax/searching.py)
- [ivy/functional/backends/jax/set.py](ivy/functional/backends/jax/set.py)
- [ivy/functional/backends/mxnet/gradients.py](ivy/functional/backends/mxnet/gradients.py)
- [ivy/functional/backends/mxnet/random.py](ivy/functional/backends/mxnet/random.py)
- [ivy/functional/backends/mxnet/searching.py](ivy/functional/backends/mxnet/searching.py)
- [ivy/functional/backends/mxnet/set.py](ivy/functional/backends/mxnet/set.py)
- [ivy/functional/backends/numpy/control_flow_ops.py](ivy/functional/backends/numpy/control_flow_ops.py)
- [ivy/functional/backends/numpy/experimental/random.py](ivy/functional/backends/numpy/experimental/random.py)
- [ivy/functional/backends/numpy/experimental/sparse_array.py](ivy/functional/backends/numpy/experimental/sparse_array.py)
- [ivy/functional/backends/numpy/gradients.py](ivy/functional/backends/numpy/gradients.py)
- [ivy/functional/backends/numpy/random.py](ivy/functional/backends/numpy/random.py)
- [ivy/functional/backends/numpy/searching.py](ivy/functional/backends/numpy/searching.py)
- [ivy/functional/backends/numpy/set.py](ivy/functional/backends/numpy/set.py)
- [ivy/functional/backends/paddle/control_flow_ops.py](ivy/functional/backends/paddle/control_flow_ops.py)
- [ivy/functional/backends/paddle/experimental/random.py](ivy/functional/backends/paddle/experimental/random.py)
- [ivy/functional/backends/paddle/gradients.py](ivy/functional/backends/paddle/gradients.py)
- [ivy/functional/backends/paddle/random.py](ivy/functional/backends/paddle/random.py)
- [ivy/functional/backends/paddle/searching.py](ivy/functional/backends/paddle/searching.py)
- [ivy/functional/backends/paddle/set.py](ivy/functional/backends/paddle/set.py)
- [ivy/functional/backends/paddle/sorting.py](ivy/functional/backends/paddle/sorting.py)
- [ivy/functional/backends/tensorflow/control_flow_ops.py](ivy/functional/backends/tensorflow/control_flow_ops.py)
- [ivy/functional/backends/tensorflow/experimental/random.py](ivy/functional/backends/tensorflow/experimental/random.py)
- [ivy/functional/backends/tensorflow/experimental/sparse_array.py](ivy/functional/backends/tensorflow/experimental/sparse_array.py)
- [ivy/functional/backends/tensorflow/gradients.py](ivy/functional/backends/tensorflow/gradients.py)
- [ivy/functional/backends/tensorflow/random.py](ivy/functional/backends/tensorflow/random.py)
- [ivy/functional/backends/tensorflow/searching.py](ivy/functional/backends/tensorflow/searching.py)
- [ivy/functional/backends/tensorflow/set.py](ivy/functional/backends/tensorflow/set.py)
- [ivy/functional/backends/torch/control_flow_ops.py](ivy/functional/backends/torch/control_flow_ops.py)
- [ivy/functional/backends/torch/experimental/random.py](ivy/functional/backends/torch/experimental/random.py)
- [ivy/functional/backends/torch/experimental/sparse_array.py](ivy/functional/backends/torch/experimental/sparse_array.py)
- [ivy/functional/backends/torch/gradients.py](ivy/functional/backends/torch/gradients.py)
- [ivy/functional/backends/torch/random.py](ivy/functional/backends/torch/random.py)
- [ivy/functional/backends/torch/searching.py](ivy/functional/backends/torch/searching.py)
- [ivy/functional/backends/torch/set.py](ivy/functional/backends/torch/set.py)
- [ivy/functional/frontends/torch/utilities.py](ivy/functional/frontends/torch/utilities.py)
- [ivy/functional/ivy/control_flow_ops.py](ivy/functional/ivy/control_flow_ops.py)
- [ivy/functional/ivy/experimental/random.py](ivy/functional/ivy/experimental/random.py)
- [ivy/functional/ivy/experimental/sparse_array.py](ivy/functional/ivy/experimental/sparse_array.py)
- [ivy/functional/ivy/gradients.py](ivy/functional/ivy/gradients.py)
- [ivy/functional/ivy/meta.py](ivy/functional/ivy/meta.py)
- [ivy/functional/ivy/nest.py](ivy/functional/ivy/nest.py)
- [ivy/functional/ivy/norms.py](ivy/functional/ivy/norms.py)
- [ivy/functional/ivy/random.py](ivy/functional/ivy/random.py)
- [ivy/functional/ivy/searching.py](ivy/functional/ivy/searching.py)
- [ivy/functional/ivy/set.py](ivy/functional/ivy/set.py)
- [ivy/functional/ivy/sorting.py](ivy/functional/ivy/sorting.py)
- [ivy/functional/ivy/utility.py](ivy/functional/ivy/utility.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_utilities.py](ivy_tests/test_ivy/test_frontends/test_torch/test_utilities.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_gradients.py](ivy_tests/test_ivy/test_functional/test_core/test_gradients.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_meta.py](ivy_tests/test_ivy/test_functional/test_core/test_meta.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_nest.py](ivy_tests/test_ivy/test_functional/test_core/test_nest.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_random.py](ivy_tests/test_ivy/test_functional/test_core/test_random.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_searching.py](ivy_tests/test_ivy/test_functional/test_core/test_searching.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_random.py](ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_random.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_sparse_array.py](ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_sparse_array.py)
- [ivy_tests/test_ivy/test_functional/test_nn/test_norms.py](ivy_tests/test_ivy/test_functional/test_nn/test_norms.py)

</details>



This section covers the functional groups within Ivy that handle automatic differentiation, complex data structure traversal, array searching and sorting, set operations, random number generation, and control flow. These modules provide the infrastructure for optimization and advanced data manipulation across different backends.

## 1. Gradients and Automatic Differentiation

Ivy provides a unified interface for automatic differentiation, abstracting the disparate mechanisms used by backends like PyTorch (Autograd), TensorFlow (GradientTape), and JAX (Functional transformations).

### Gradient Execution Pipeline
The core function for gradient calculation is `execute_with_gradients`. It coordinates the conversion of inputs to variables, function execution, and gradient extraction.

| Function | Role |
| :--- | :--- |
| `execute_with_gradients` | Executes a function and returns both the output and the gradients with respect to specified inputs. |
| `value_and_grad` | Returns a function that computes both the value and the gradient of the input function. |
| `jac` | Computes the Jacobian matrix of a function. |
| `stop_gradient` | Prevents gradients from flowing through a specific tensor during backpropagation. |
| `variable` | Converts an array into a backend-specific trainable variable (e.g., `torch.Tensor` with `requires_grad=True`). |

### Implementation Flow: `execute_with_gradients`
The implementation in `ivy/functional/ivy/gradients.py` follows a strict sequence to ensure compatibility with both eager and graph-based backends:

1.  **Variable Preparation**: `_get_required_float_variables` converts relevant input arrays into float-typed variables [ivy/functional/ivy/gradients.py:108-129]().
2.  **Duplicate Handling**: `_set_duplicates` ensures that if the same array appears multiple times in a nest, they share the same memory reference so gradients accumulate correctly [ivy/functional/ivy/gradients.py:172-197]().
3.  **Backend Dispatch**: The call is dispatched to the backend implementation (e.g., `ivy/functional/backends/torch/gradients.py`).
4.  **Gradient Extraction**: Backend-specific logic (like `torch.autograd.grad` or `tf.GradientTape`) calculates the derivatives [ivy/functional/backends/torch/gradients.py:39-94](), [ivy/functional/backends/tensorflow/gradients.py:36-62]().
5.  **Post-Processing**: `_process_func_ret_and_grads` packages the results back into Ivy arrays or Containers [ivy/functional/ivy/gradients.py:223-255]().

**Natural Language to Code Entity: Gradient System**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Calculate Derivatives"]
        B["Stop Backprop"]
        C["Trainable Tensor"]
    end

    subgraph "Code Entity Space"
        A --> D["ivy.execute_with_gradients"]
        A --> E["ivy.value_and_grad"]
        B --> F["ivy.stop_gradient"]
        C --> G["ivy.variable"]
    end

    D --> H["_get_required_float_variables"]
    D --> I["_grad_func (Backend)"]
    G --> J["torch.Tensor.requires_grad_"]
    G --> K["tf.Variable"]
```
Sources: [ivy/functional/ivy/gradients.py:1-129](), [ivy/functional/backends/torch/gradients.py:23-94](), [ivy/functional/backends/tensorflow/gradients.py:23-62]().

## 2. Nested Data Structures (`ivy.nest`)

The `nest` module provides utilities for manipulating "nests"—recursive structures composed of lists, tuples, dictionaries, and `ivy.Container` instances.

### Key Nesting Operations
*   **`nested_map`**: Applies a function to every leaf (array/scalar) within a nest, preserving the structure [ivy/functional/ivy/nest.py:455-520]().
*   **`index_nest`**: Retrieves a value at a specific path (sequence of keys/indices) [ivy/functional/ivy/nest.py:18-90]().
*   **`set_nest_at_index`**: Updates a value at a specific path, supporting both shallow and deep updates [ivy/functional/ivy/nest.py:111-213]().
*   **`prune_empty`**: Recursively removes empty sub-structures (empty dicts/lists) from a nest [ivy/functional/ivy/nest.py:355-385]().

Sources: [ivy/functional/ivy/nest.py:1-520]().

## 3. Searching, Sorting & Sets

These modules implement standard array operations for locating elements and ordering data.

### Searching
Functions in `ivy.functional.ivy.searching` allow finding indices based on value criteria.
*   **`argmax` / `argmin`**: Returns indices of the maximum/minimum values [ivy/functional/ivy/searching.py:32-158]().
*   **`where`**: Returns elements chosen from `x` or `y` depending on a condition.
*   **`argwhere`**: Returns the indices of all non-zero elements.

### Sorting
Functions in `ivy.functional.ivy.sorting` handle data ordering.
*   **`sort`**: Returns a sorted copy of an array.
*   **`argsort`**: Returns the indices that would sort an array.
*   **`msort`**: Sorts an array along its first axis.

### Set Operations
The `ivy.functional.ivy.set` module provides unique element operations.
*   **`unique_values`**: Returns the unique elements of an input array.
*   **`unique_all`**: Returns unique values, indices, inverse indices, and counts.

Sources: [ivy/functional/ivy/searching.py:1-158](), [ivy/functional/ivy/sorting.py:1-50](), [ivy/functional/ivy/set.py:1-40]().

## 4. Random Number Generation

Ivy manages a global and backend-specific random state to ensure reproducibility across different frameworks.

### Random State Management
Each backend implements a `seed` function and maintains its own RNG state. For example, JAX uses a `PRNGKey` wrapped in `RNGWrapper` [ivy/functional/backends/jax/random.py:24-40]().

### Distribution Functions
*   **`random_uniform`**: Samples from a uniform distribution [ivy/functional/ivy/random.py:88-191]().
*   **`random_normal`**: Samples from a normal distribution [ivy/functional/ivy/random.py:203-245]().
*   **`multinomial`**: Draws samples from a multinomial distribution [ivy/functional/ivy/random.py:257-300]().
*   **`shuffle`**: Randomly permutes an array along a given axis [ivy/functional/ivy/random.py:356-385]().

**Data Flow: Random Sampling**
```mermaid
sequenceDiagram
    participant User
    participant Ivy as ivy.random_uniform
    participant Wrap as Function Wrappers
    participant Backend as Backend (e.g. Jax)

    User->>Ivy: shape=(2,2), seed=42
    Ivy->>Wrap: inputs_to_native_shapes
    Wrap->>Backend: random_uniform(shape, seed)
    Backend->>Backend: jax.random.PRNGKey(seed)
    Backend->>Backend: jax.random.uniform(...)
    Backend-->>User: ivy.Array
```
Sources: [ivy/functional/ivy/random.py:88-212](), [ivy/functional/backends/jax/random.py:42-70]().

## 5. Utility and Control Flow

### Utility Functions
The `ivy.functional.ivy.utility` module contains logic for array properties:
*   **`all` / `any`**: Tests whether all or any elements evaluate to True.
*   **`exists`**: Simple check if a variable is not None.

### Control Flow Ops
Ivy provides functional wrappers for control flow to support tracing and graph compilation:
*   **`if_else`**: Functionally chooses between two branches.
*   **`while_loop`**: Repeatedly executes a body function while a condition is met.
*   **`for_loop`**: Iterates over a range or sequence.

These are particularly important for the JAX and TensorFlow backends where Python-native loops might trigger expensive recompilations or be incompatible with certain transformations [ivy/functional/backends/jax/control_flow_ops.py:1-30]().

Sources: [ivy/functional/ivy/utility.py:1-50](), [ivy/functional/ivy/control_flow_ops.py:1-100]().

---

# Page: Framework Frontends

# Framework Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/container/conversions.py](ivy/data_classes/container/conversions.py)
- [ivy/functional/frontends/__init__.py](ivy/functional/frontends/__init__.py)
- [ivy/functional/frontends/jax/__init__.py](ivy/functional/frontends/jax/__init__.py)
- [ivy/functional/frontends/jax/func_wrapper.py](ivy/functional/frontends/jax/func_wrapper.py)
- [ivy/functional/frontends/jax/numpy/__init__.py](ivy/functional/frontends/jax/numpy/__init__.py)
- [ivy/functional/frontends/jax/numpy/scalars.py](ivy/functional/frontends/jax/numpy/scalars.py)
- [ivy/functional/frontends/numpy/__init__.py](ivy/functional/frontends/numpy/__init__.py)
- [ivy/functional/frontends/numpy/data_type_routines/creating_data_types.py](ivy/functional/frontends/numpy/data_type_routines/creating_data_types.py)
- [ivy/functional/frontends/numpy/func_wrapper.py](ivy/functional/frontends/numpy/func_wrapper.py)
- [ivy/functional/frontends/numpy/linalg/matrix_and_vector_products.py](ivy/functional/frontends/numpy/linalg/matrix_and_vector_products.py)
- [ivy/functional/frontends/numpy/scalars/scalars.py](ivy/functional/frontends/numpy/scalars/scalars.py)
- [ivy/functional/frontends/onnx/func_wrapper.py](ivy/functional/frontends/onnx/func_wrapper.py)
- [ivy/functional/frontends/paddle/__init__.py](ivy/functional/frontends/paddle/__init__.py)
- [ivy/functional/frontends/paddle/func_wrapper.py](ivy/functional/frontends/paddle/func_wrapper.py)
- [ivy/functional/frontends/tensorflow/__init__.py](ivy/functional/frontends/tensorflow/__init__.py)
- [ivy/functional/frontends/tensorflow/dtypes.py](ivy/functional/frontends/tensorflow/dtypes.py)
- [ivy/functional/frontends/tensorflow/func_wrapper.py](ivy/functional/frontends/tensorflow/func_wrapper.py)
- [ivy/functional/frontends/torch/__init__.py](ivy/functional/frontends/torch/__init__.py)
- [ivy/functional/frontends/torch/func_wrapper.py](ivy/functional/frontends/torch/func_wrapper.py)
- [ivy/functional/frontends/torch/utils/__init__.py](ivy/functional/frontends/torch/utils/__init__.py)
- [ivy/functional/frontends/torch/utils/dlpack.py](ivy/functional/frontends/torch/utils/dlpack.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_dtypes.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_dtypes.py)

</details>



Ivy's frontend layer provides a compatibility interface that allows code written for specific ML frameworks (PyTorch, NumPy, TensorFlow, JAX, Paddle, etc.) to run seamlessly on any Ivy-supported backend. This is achieved by mapping native framework APIs onto the unified `ivy.functional` namespace.

### Architecture Overview

The frontend system consists of two primary components:
1.  **Frontend Functions**: Re-implementations of framework-specific APIs (e.g., `torch.matmul`, `np.add`) that internally call Ivy functions.
2.  **Function Wrappers**: A set of decorators that handle the conversion of inputs/outputs between framework-specific tensor classes and `ivy.Array`.

The following diagram illustrates the translation flow:

**Frontend Translation Pipeline**
```mermaid
graph TD
    subgraph "Framework Space (e.g., PyTorch)"
        A["torch.Tensor"] --> B["torch.add(x, y)"]
    end

    subgraph "Frontend Layer"
        B --> C["@to_ivy_arrays_and_back"]
        C --> D["ivy.functional.frontends.torch.add"]
    end

    subgraph "Ivy Core"
        D --> E["ivy.add"]
        E --> F["Backend Dispatch"]
    end

    subgraph "Backend Space"
        F --> G["torch.add (Native)"]
        F --> H["jax.lax.add (Native)"]
    end

    G --> I["Result"]
    H --> I
    I --> J["Wrap as torch.Tensor"]
```
**Sources:** [ivy/functional/frontends/torch/func_wrapper.py:127-130](), [ivy/functional/frontends/numpy/func_wrapper.py:223-227]()

---

### Core Decorator Patterns

Every frontend function is typically decorated with a combination of wrappers found in its respective `func_wrapper.py`. The most critical decorator is `to_ivy_arrays_and_back`, which composes two other decorators:

*   `inputs_to_ivy_arrays`: Recursively searches positional and keyword arguments, converting any frontend-specific tensor (like `torch_frontend.Tensor`) or native array into an `ivy.Array` [ivy/functional/frontends/torch/func_wrapper.py:131-150]().
*   `outputs_to_frontend_arrays`: Converts the `ivy.Array` returned by the function back into the framework-specific wrapper class (e.g., `torch.Tensor` or `np.ndarray`) [ivy/functional/frontends/torch/func_wrapper.py:168-208]().

| Decorator | Role |
| :--- | :--- |
| `handle_out_argument` | Manages the `out=` parameter common in NumPy and PyTorch to ensure in-place updates [ivy/functional/frontends/numpy/func_wrapper.py:307-336](). |
| `handle_numpy_casting` | Implements framework-specific casting rules (e.g., "safe", "same_kind") [ivy/functional/frontends/numpy/func_wrapper.py:378-410](). |
| `from_zero_dim_arrays_to_scalar` | Converts 0-D arrays to Python scalars to match NumPy's behavior in specific ops [ivy/functional/frontends/numpy/func_wrapper.py:227-254](). |

**Sources:** [ivy/functional/frontends/torch/func_wrapper.py:97-124](), [ivy/functional/frontends/numpy/func_wrapper.py:168-221]()

---

### Data Type Promotion

Each frontend maintains its own promotion table to strictly adhere to the original framework's behavior, which often differs between JAX, PyTorch, and NumPy.

**DType Management Logic**
```mermaid
graph LR
    subgraph "DType Mapping"
        [torch_promotion_table] -- "Defines" --> [promote_types_torch]
        [numpy_promotion_table] -- "Defines" --> [promote_types_numpy]
        [jax_promotion_table] -- "Defines" --> [promote_types_jax]
    end

    subgraph "Implementation Entities"
        [ivy/functional/frontends/torch/__init__.py]
        [ivy/functional/frontends/numpy/__init__.py]
        [ivy/functional/frontends/jax/numpy/__init__.py]
    end

    [promote_types_torch] -.-> [ivy/functional/frontends/torch/__init__.py:194-222]
    [torch_promotion_table] -.-> [ivy/functional/frontends/torch/__init__.py:40-185]
    [numpy_promotion_table] -.-> [ivy/functional/frontends/numpy/__init__.py:35-212]
    [jax_promotion_table] -.-> [ivy/functional/frontends/jax/numpy/__init__.py:150-266]
```

Frontends also handle version-specific function aliases using the `set_frontend_to_specific_version` utility, which updates the frontend module's dictionary to point to the correct implementation based on the detected framework version [ivy/functional/frontends/__init__.py:70-98]().

---

### Frontend Modules

Ivy supports a wide range of frontends, each implemented in its own sub-package under `ivy.functional.frontends`.

#### [PyTorch Frontend](#4.1)
Wraps `torch.Tensor` and implements `torch.nn.functional`, `torch.linalg`, and `torch.random`. It includes complex logic for `GradFn` and `AccumulateGrad` to support PyTorch-style autograd during transpilation [ivy/functional/frontends/torch/func_wrapper.py:20-91]().

#### [NumPy Frontend](#4.2)
Provides the `np.ndarray` wrapper and exhaustive implementations of `numpy.linalg`, `numpy.fft`, and mathematical routines. It includes strict handling for NumPy's unique casting and `out` argument behaviors [ivy/functional/frontends/numpy/func_wrapper.py:17-112]().

#### [TensorFlow Frontend](#4.3)
Implements `tf.EagerTensor`, `tf.math`, `tf.nn`, and `tf.raw_ops`. It maps TensorFlow's integer-based DType enums to Ivy DTypes [ivy/functional/frontends/tensorflow/__init__.py:15-31]().

#### [JAX Frontend](#4.4)
Covers `jax.numpy` and `jax.lax`. It features special handling for `weak_type` arrays and the `jax_enable_x64` configuration toggle [ivy/functional/frontends/jax/func_wrapper.py:132-165]().

#### [PaddlePaddle Frontend](#4.5)
Maps `paddle.Tensor` and its functional API, including activations, convolution, and pooling operations [ivy/functional/frontends/paddle/__init__.py:1-20]().

#### [Other Frontends: SciPy, sklearn, pandas, ONNX, MindSpore, TorchVision](#4.6)
Includes specialized support for:
*   **SciPy**: Signal processing and linear algebra routines.
*   **ONNX**: Mapping ONNX operators to Ivy for model ingestion.
*   **Pandas**: Experimental `Series` and `DataFrame` wrappers.
*   **Scikit-learn**: Tree-based models and metrics.

**Sources:** [ivy/functional/frontends/torch/__init__.py:1-38](), [ivy/functional/frontends/numpy/__init__.py:1-33](), [ivy/functional/frontends/tensorflow/__init__.py:88-116](), [ivy/functional/frontends/jax/__init__.py:1-19]()

---

# Page: PyTorch Frontend

# PyTorch Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/conversions.py](ivy/data_classes/array/conversions.py)
- [ivy/data_classes/array/experimental/activations.py](ivy/data_classes/array/experimental/activations.py)
- [ivy/data_classes/array/experimental/losses.py](ivy/data_classes/array/experimental/losses.py)
- [ivy/data_classes/container/experimental/activations.py](ivy/data_classes/container/experimental/activations.py)
- [ivy/data_classes/container/experimental/losses.py](ivy/data_classes/container/experimental/losses.py)
- [ivy/functional/backends/jax/experimental/activations.py](ivy/functional/backends/jax/experimental/activations.py)
- [ivy/functional/backends/jax/experimental/losses.py](ivy/functional/backends/jax/experimental/losses.py)
- [ivy/functional/backends/jax/module.py](ivy/functional/backends/jax/module.py)
- [ivy/functional/backends/mxnet/module.py](ivy/functional/backends/mxnet/module.py)
- [ivy/functional/backends/numpy/experimental/activations.py](ivy/functional/backends/numpy/experimental/activations.py)
- [ivy/functional/backends/numpy/experimental/losses.py](ivy/functional/backends/numpy/experimental/losses.py)
- [ivy/functional/backends/numpy/module.py](ivy/functional/backends/numpy/module.py)
- [ivy/functional/backends/paddle/experimental/activations.py](ivy/functional/backends/paddle/experimental/activations.py)
- [ivy/functional/backends/paddle/experimental/losses.py](ivy/functional/backends/paddle/experimental/losses.py)
- [ivy/functional/backends/paddle/module.py](ivy/functional/backends/paddle/module.py)
- [ivy/functional/backends/tensorflow/experimental/activations.py](ivy/functional/backends/tensorflow/experimental/activations.py)
- [ivy/functional/backends/tensorflow/experimental/losses.py](ivy/functional/backends/tensorflow/experimental/losses.py)
- [ivy/functional/backends/tensorflow/module.py](ivy/functional/backends/tensorflow/module.py)
- [ivy/functional/backends/torch/experimental/activations.py](ivy/functional/backends/torch/experimental/activations.py)
- [ivy/functional/backends/torch/experimental/losses.py](ivy/functional/backends/torch/experimental/losses.py)
- [ivy/functional/frontends/jax/numpy/fft.py](ivy/functional/frontends/jax/numpy/fft.py)
- [ivy/functional/frontends/jax/random.py](ivy/functional/frontends/jax/random.py)
- [ivy/functional/frontends/numpy/ndarray/ndarray.py](ivy/functional/frontends/numpy/ndarray/ndarray.py)
- [ivy/functional/frontends/paddle/nn/functional/conv.py](ivy/functional/frontends/paddle/nn/functional/conv.py)
- [ivy/functional/frontends/paddle/nn/functional/pooling.py](ivy/functional/frontends/paddle/nn/functional/pooling.py)
- [ivy/functional/frontends/tensorflow/keras/activations.py](ivy/functional/frontends/tensorflow/keras/activations.py)
- [ivy/functional/frontends/tensorflow/tensor.py](ivy/functional/frontends/tensorflow/tensor.py)
- [ivy/functional/frontends/torch/blas_and_lapack_ops.py](ivy/functional/frontends/torch/blas_and_lapack_ops.py)
- [ivy/functional/frontends/torch/comparison_ops.py](ivy/functional/frontends/torch/comparison_ops.py)
- [ivy/functional/frontends/torch/creation_ops.py](ivy/functional/frontends/torch/creation_ops.py)
- [ivy/functional/frontends/torch/indexing_slicing_joining_mutating_ops.py](ivy/functional/frontends/torch/indexing_slicing_joining_mutating_ops.py)
- [ivy/functional/frontends/torch/linalg.py](ivy/functional/frontends/torch/linalg.py)
- [ivy/functional/frontends/torch/miscellaneous_ops.py](ivy/functional/frontends/torch/miscellaneous_ops.py)
- [ivy/functional/frontends/torch/nn/functional/convolution_functions.py](ivy/functional/frontends/torch/nn/functional/convolution_functions.py)
- [ivy/functional/frontends/torch/nn/functional/loss_functions.py](ivy/functional/frontends/torch/nn/functional/loss_functions.py)
- [ivy/functional/frontends/torch/nn/functional/non_linear_activation_functions.py](ivy/functional/frontends/torch/nn/functional/non_linear_activation_functions.py)
- [ivy/functional/frontends/torch/nn/functional/pooling_functions.py](ivy/functional/frontends/torch/nn/functional/pooling_functions.py)
- [ivy/functional/frontends/torch/nn/functional/vision_functions.py](ivy/functional/frontends/torch/nn/functional/vision_functions.py)
- [ivy/functional/frontends/torch/nn/modules/module.py](ivy/functional/frontends/torch/nn/modules/module.py)
- [ivy/functional/frontends/torch/pointwise_ops.py](ivy/functional/frontends/torch/pointwise_ops.py)
- [ivy/functional/frontends/torch/random_sampling.py](ivy/functional/frontends/torch/random_sampling.py)
- [ivy/functional/frontends/torch/reduction_ops.py](ivy/functional/frontends/torch/reduction_ops.py)
- [ivy/functional/frontends/torch/tensor.py](ivy/functional/frontends/torch/tensor.py)
- [ivy/functional/frontends/torch/tensor_functions.py](ivy/functional/frontends/torch/tensor_functions.py)
- [ivy/functional/ivy/experimental/activations.py](ivy/functional/ivy/experimental/activations.py)
- [ivy/functional/ivy/experimental/losses.py](ivy/functional/ivy/experimental/losses.py)
- [ivy/stateful/__init__.py](ivy/stateful/__init__.py)
- [ivy/stateful/converters.py](ivy/stateful/converters.py)
- [ivy/stateful/losses.py](ivy/stateful/losses.py)
- [ivy/stateful/utilities.py](ivy/stateful/utilities.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_fft.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_fft.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_random.py](ivy_tests/test_ivy/test_frontends/test_jax/test_random.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_matrix_and_vector_products.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_matrix_and_vector_products.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_ndarray/test_ndarray.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_ndarray/test_ndarray.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_conv.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_conv.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_pooling.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_pooling.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_keras/test_activations.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_keras/test_activations.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_tensor.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_blas_and_lapack_ops.py](ivy_tests/test_ivy/test_frontends/test_torch/test_blas_and_lapack_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_comparison_ops.py](ivy_tests/test_ivy/test_frontends/test_torch/test_comparison_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_creation_ops.py](ivy_tests/test_ivy/test_frontends/test_torch/test_creation_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_indexing_slicing_joining_mutating_ops.py](ivy_tests/test_ivy/test_frontends/test_torch/test_indexing_slicing_joining_mutating_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_linalg.py](ivy_tests/test_ivy/test_frontends/test_torch/test_linalg.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_miscellaneous_ops.py](ivy_tests/test_ivy/test_frontends/test_torch/test_miscellaneous_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_convolution_functions.py](ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_convolution_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_loss_functions.py](ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_loss_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_non_linear_activation_functions.py](ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_non_linear_activation_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_pooling_functions.py](ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_pooling_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_vision_functions.py](ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_vision_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_pointwise_ops.py](ivy_tests/test_ivy/test_frontends/test_torch/test_pointwise_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_random_sampling.py](ivy_tests/test_ivy/test_frontends/test_torch/test_random_sampling.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_reduction_ops.py](ivy_tests/test_ivy/test_frontends/test_torch/test_reduction_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_tensor_functions.py](ivy_tests/test_ivy/test_frontends/test_torch/test_tensor_functions.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_activations.py](ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_activations.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_losses.py](ivy_tests/test_ivy/test_functional/test_experimental/test_nn/test_losses.py)
- [ivy_tests/test_ivy/test_stateful/test_converters.py](ivy_tests/test_ivy/test_stateful/test_converters.py)
- [ivy_tests/test_ivy/test_stateful/test_losses.py](ivy_tests/test_ivy/test_stateful/test_losses.py)

</details>



The PyTorch frontend in Ivy provides a compatibility layer that allows users to execute PyTorch-specific code using Ivy's backend-agnostic infrastructure. It functions by wrapping the core `torch.Tensor` class and mapping PyTorch's functional and stateful APIs to their equivalent Ivy operations.

## Core Tensor Class

The `torch.Tensor` class in the Ivy frontend acts as a proxy for `ivy.Array`. It mirrors the behavior, properties, and methods of a native PyTorch tensor while storing the underlying data as an `ivy.Array` [ivy/functional/frontends/torch/tensor.py:20-38]().

### Data Flow and Initialization
When a `Tensor` is initialized, it converts the input data into an `ivy.Array` and assigns it to the internal `_ivy_array` attribute [ivy/functional/frontends/torch/tensor.py:23-29](). Key properties like `device`, `dtype`, and `shape` are dynamically retrieved from this underlying Ivy array [ivy/functional/frontends/torch/tensor.py:63-73]().

### Instance Methods
The class implements standard PyTorch methods by delegating to functional frontend implementations. For example:
*   **Reshaping**: `reshape` and `reshape_as` call `torch_frontend.reshape` [ivy/functional/frontends/torch/tensor.py:143-160]().
*   **In-place Ops**: Methods like `add_` use `ivy.inplace_update` to modify the internal `_ivy_array` after computing the result via the functional frontend [ivy/functional/frontends/torch/tensor.py:186-189]().

**Sources:** [ivy/functional/frontends/torch/tensor.py:20-200]()

## Functional API Mapping

The frontend maps PyTorch's functional namespaces to Ivy's unified functional API. This is primarily achieved through the `to_ivy_arrays_and_back` decorator, which handles the conversion of `torch.Tensor` frontend objects to `ivy.Array` objects before calling the Ivy backend, and converts the result back to a frontend `Tensor` [ivy/functional/frontends/torch/func_wrapper.py:9-9]().

### Pointwise Operations
Pointwise operations like `abs`, `add`, and `cos` are implemented by calling the corresponding `ivy` function. The frontend also handles PyTorch-specific logic such as type promotion via `promote_types_of_torch_inputs` [ivy/functional/frontends/torch/pointwise_ops.py:37-39]().

### Reduction and Linear Algebra
*   **Reductions**: Functions like `all`, `any`, and `max` map to `ivy.all`, `ivy.any`, and `ivy.max`. They often include logic to preserve specific PyTorch return types, such as `int64` for indices [ivy/functional/frontends/torch/reduction_ops.py:25-30]().
*   **Linalg**: The `torch.linalg` namespace (e.g., `cholesky`, `inv`, `matrix_norm`) delegates to `ivy.linalg` functions [ivy/functional/frontends/torch/linalg.py:15-16]().

### Frontend Execution Flow
The following diagram illustrates how a call to a PyTorch frontend function is processed.

**Diagram: PyTorch Frontend Function Dispatch**
```mermaid
graph TD
    User["User Call: torch.add(a, b)"] --> Wrapper["@to_ivy_arrays_and_back"]
    Wrapper --> Convert["Convert torch.Tensor to ivy.Array"]
    Convert --> Logic["torch_frontend.add logic"]
    Logic --> Promotion["promote_types_of_torch_inputs"]
    Promotion --> IvyCall["ivy.add(input, other)"]
    IvyCall --> Backend["Backend Implementation (e.g. torch, jax, tf)"]
    Backend --> OutputConvert["Convert ivy.Array to torch.Tensor"]
    OutputConvert --> Result["Resulting torch.Tensor"]
```
**Sources:** [ivy/functional/frontends/torch/pointwise_ops.py:1-40](), [ivy/functional/frontends/torch/linalg.py:1-50](), [ivy/functional/frontends/torch/reduction_ops.py:1-65]()

## Neural Network Frontend (`torch.nn`)

Ivy provides a frontend for PyTorch's neural network components, covering both functional activations/losses and stateful modules.

### Functional Activations and Losses
Functions in `torch.nn.functional` are mapped to `ivy.functional.ivy`.
*   **Activations**: `relu`, `sigmoid`, and `softmax` are implemented using Ivy's activation suite [ivy/functional/frontends/torch/nn/functional/non_linear_activation_functions.py]().
*   **Losses**: `cross_entropy`, `mse_loss`, etc., are mapped to `ivy.functional.ivy.losses` [ivy/functional/frontends/torch/nn/functional/loss_functions.py]().

### Stateful Modules (`torch.nn.Module`)
The `torch.nn.Module` frontend class provides a compatible interface for PyTorch's object-oriented API. It integrates with Ivy's stateful system by inheriting or wrapping `ivy.Module` logic to handle parameters and buffers [ivy/functional/frontends/torch/nn/modules/module.py]().

**Sources:** [ivy/functional/frontends/torch/nn/functional/non_linear_activation_functions.py:1-50](), [ivy/functional/frontends/torch/nn/modules/module.py:1-100]()

## Implementation Details

### Data Types and Device Management
The frontend maintains a mapping of PyTorch dtypes to Ivy dtypes. The `Tensor` class property `device` handles the string representation (e.g., `"cuda:0"`) and maps it to Ivy's device management system [ivy/functional/frontends/torch/tensor.py:116-121]().

### Argument Handling
Many PyTorch functions use `out=` arguments for in-place operations. Ivy's frontend functions explicitly accept these and pass them to the underlying Ivy functional call to ensure memory efficiency where the backend supports it [ivy/functional/frontends/torch/pointwise_ops.py:17-18]().

### System Entity Mapping
The following diagram maps the frontend's high-level components to their specific code entities.

**Diagram: Entity Association Map**
```mermaid
graph LR
    subgraph "Frontend Space"
        T["torch.Tensor"] -- "Wraps" --> IA["ivy.Array"]
        F["torch.nn.functional"] -- "Maps to" --> IF["ivy.functional"]
        M["torch.nn.Module"] -- "Uses" --> IM["ivy.Module"]
    end

    subgraph "Code Entities"
        T_Class["tensor.py: Tensor"]
        Wrapper_Decorator["func_wrapper.py: to_ivy_arrays_and_back"]
        Promote_Func["func_wrapper.py: promote_types_of_torch_inputs"]
    end

    T --- T_Class
    F --- Wrapper_Decorator
    IA --- Promote_Func
```

**Sources:** [ivy/functional/frontends/torch/tensor.py:20-80](), [ivy/functional/frontends/torch/func_wrapper.py:1-50]()

## Testing Infrastructure
Parity between the Ivy frontend and native PyTorch is verified using a specialized test suite. These tests use `handle_frontend_test` to compare the output of the Ivy frontend implementation against the ground-truth PyTorch execution [ivy_tests/test_ivy/test_frontends/test_torch/test_pointwise_ops.py:115-131]().

**Sources:** [ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py:1-100](), [ivy_tests/test_ivy/test_frontends/test_torch/test_pointwise_ops.py:1-150]()

---

# Page: NumPy Frontend

# NumPy Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/functional/frontends/jax/array.py](ivy/functional/frontends/jax/array.py)
- [ivy/functional/frontends/jax/numpy/indexing.py](ivy/functional/frontends/jax/numpy/indexing.py)
- [ivy/functional/frontends/numpy/creation_routines/__init__.py](ivy/functional/frontends/numpy/creation_routines/__init__.py)
- [ivy/functional/frontends/numpy/creation_routines/building_matrices.py](ivy/functional/frontends/numpy/creation_routines/building_matrices.py)
- [ivy/functional/frontends/numpy/creation_routines/from_existing_data.py](ivy/functional/frontends/numpy/creation_routines/from_existing_data.py)
- [ivy/functional/frontends/numpy/creation_routines/from_shape_or_value.py](ivy/functional/frontends/numpy/creation_routines/from_shape_or_value.py)
- [ivy/functional/frontends/numpy/creation_routines/matrix_class.py](ivy/functional/frontends/numpy/creation_routines/matrix_class.py)
- [ivy/functional/frontends/numpy/creation_routines/numerical_ranges.py](ivy/functional/frontends/numpy/creation_routines/numerical_ranges.py)
- [ivy/functional/frontends/numpy/fft/discrete_fourier_transform.py](ivy/functional/frontends/numpy/fft/discrete_fourier_transform.py)
- [ivy/functional/frontends/numpy/indexing_routines/generating_index_arrays.py](ivy/functional/frontends/numpy/indexing_routines/generating_index_arrays.py)
- [ivy/functional/frontends/numpy/indexing_routines/indexing_like_operations.py](ivy/functional/frontends/numpy/indexing_routines/indexing_like_operations.py)
- [ivy/functional/frontends/numpy/indexing_routines/inserting_data_into_arrays.py](ivy/functional/frontends/numpy/indexing_routines/inserting_data_into_arrays.py)
- [ivy/functional/frontends/numpy/linalg/norms_and_other_numbers.py](ivy/functional/frontends/numpy/linalg/norms_and_other_numbers.py)
- [ivy/functional/frontends/numpy/linalg/solving_equations_and_inverting_matrices.py](ivy/functional/frontends/numpy/linalg/solving_equations_and_inverting_matrices.py)
- [ivy/functional/frontends/numpy/logic/array_contents.py](ivy/functional/frontends/numpy/logic/array_contents.py)
- [ivy/functional/frontends/numpy/logic/array_type_testing.py](ivy/functional/frontends/numpy/logic/array_type_testing.py)
- [ivy/functional/frontends/numpy/logic/comparison.py](ivy/functional/frontends/numpy/logic/comparison.py)
- [ivy/functional/frontends/numpy/logic/logical_operations.py](ivy/functional/frontends/numpy/logic/logical_operations.py)
- [ivy/functional/frontends/numpy/logic/truth_value_testing.py](ivy/functional/frontends/numpy/logic/truth_value_testing.py)
- [ivy/functional/frontends/numpy/ma/MaskedArray.py](ivy/functional/frontends/numpy/ma/MaskedArray.py)
- [ivy/functional/frontends/numpy/ma/__init__.py](ivy/functional/frontends/numpy/ma/__init__.py)
- [ivy/functional/frontends/numpy/manipulation_routines/adding_and_removing_elements.py](ivy/functional/frontends/numpy/manipulation_routines/adding_and_removing_elements.py)
- [ivy/functional/frontends/numpy/manipulation_routines/basic_operations.py](ivy/functional/frontends/numpy/manipulation_routines/basic_operations.py)
- [ivy/functional/frontends/numpy/manipulation_routines/changing_array_shape.py](ivy/functional/frontends/numpy/manipulation_routines/changing_array_shape.py)
- [ivy/functional/frontends/numpy/manipulation_routines/changing_number_of_dimensions.py](ivy/functional/frontends/numpy/manipulation_routines/changing_number_of_dimensions.py)
- [ivy/functional/frontends/numpy/manipulation_routines/joining_arrays.py](ivy/functional/frontends/numpy/manipulation_routines/joining_arrays.py)
- [ivy/functional/frontends/numpy/manipulation_routines/rearranging_elements.py](ivy/functional/frontends/numpy/manipulation_routines/rearranging_elements.py)
- [ivy/functional/frontends/numpy/manipulation_routines/splitting_arrays.py](ivy/functional/frontends/numpy/manipulation_routines/splitting_arrays.py)
- [ivy/functional/frontends/numpy/manipulation_routines/tiling_arrays.py](ivy/functional/frontends/numpy/manipulation_routines/tiling_arrays.py)
- [ivy/functional/frontends/numpy/manipulation_routines/transpose_like_operations.py](ivy/functional/frontends/numpy/manipulation_routines/transpose_like_operations.py)
- [ivy/functional/frontends/numpy/mathematical_functions/arithmetic_operations.py](ivy/functional/frontends/numpy/mathematical_functions/arithmetic_operations.py)
- [ivy/functional/frontends/numpy/mathematical_functions/exponents_and_logarithms.py](ivy/functional/frontends/numpy/mathematical_functions/exponents_and_logarithms.py)
- [ivy/functional/frontends/numpy/mathematical_functions/extrema_finding.py](ivy/functional/frontends/numpy/mathematical_functions/extrema_finding.py)
- [ivy/functional/frontends/numpy/mathematical_functions/floating_point_routines.py](ivy/functional/frontends/numpy/mathematical_functions/floating_point_routines.py)
- [ivy/functional/frontends/numpy/mathematical_functions/handling_complex_numbers.py](ivy/functional/frontends/numpy/mathematical_functions/handling_complex_numbers.py)
- [ivy/functional/frontends/numpy/mathematical_functions/hyperbolic_functions.py](ivy/functional/frontends/numpy/mathematical_functions/hyperbolic_functions.py)
- [ivy/functional/frontends/numpy/mathematical_functions/miscellaneous.py](ivy/functional/frontends/numpy/mathematical_functions/miscellaneous.py)
- [ivy/functional/frontends/numpy/mathematical_functions/rounding.py](ivy/functional/frontends/numpy/mathematical_functions/rounding.py)
- [ivy/functional/frontends/numpy/mathematical_functions/sums_products_differences.py](ivy/functional/frontends/numpy/mathematical_functions/sums_products_differences.py)
- [ivy/functional/frontends/numpy/mathematical_functions/trigonometric_functions.py](ivy/functional/frontends/numpy/mathematical_functions/trigonometric_functions.py)
- [ivy/functional/frontends/numpy/matrix/methods.py](ivy/functional/frontends/numpy/matrix/methods.py)
- [ivy/functional/frontends/numpy/ndarray/ndarray.py](ivy/functional/frontends/numpy/ndarray/ndarray.py)
- [ivy/functional/frontends/numpy/sorting_searching_counting/searching.py](ivy/functional/frontends/numpy/sorting_searching_counting/searching.py)
- [ivy/functional/frontends/numpy/sorting_searching_counting/sorting.py](ivy/functional/frontends/numpy/sorting_searching_counting/sorting.py)
- [ivy/functional/frontends/numpy/statistics/averages_and_variances.py](ivy/functional/frontends/numpy/statistics/averages_and_variances.py)
- [ivy/functional/frontends/numpy/statistics/correlating.py](ivy/functional/frontends/numpy/statistics/correlating.py)
- [ivy/functional/frontends/numpy/statistics/order_statistics.py](ivy/functional/frontends/numpy/statistics/order_statistics.py)
- [ivy/functional/frontends/numpy/ufunc/methods.py](ivy/functional/frontends/numpy/ufunc/methods.py)
- [ivy/functional/frontends/tensorflow/tensor.py](ivy/functional/frontends/tensorflow/tensor.py)
- [ivy/functional/frontends/torch/func.py](ivy/functional/frontends/torch/func.py)
- [ivy/functional/frontends/torch/reduction_ops.py](ivy/functional/frontends/torch/reduction_ops.py)
- [ivy/functional/frontends/torch/tensor.py](ivy/functional/frontends/torch/tensor.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_array.py](ivy_tests/test_ivy/test_frontends/test_jax/test_array.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_indexing.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_indexing.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/helpers.py](ivy_tests/test_ivy/test_frontends/test_numpy/helpers.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/__init__.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/__init__.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/test_building_matrices.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/test_building_matrices.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/test_from_existing_data.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/test_from_existing_data.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/test_from_shape_or_value.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/test_from_shape_or_value.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/test_matrix_class.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/test_matrix_class.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/test_numerical_ranges.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_creation_routines/test_numerical_ranges.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_fft/test_discrete_fourier_transform.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_fft/test_discrete_fourier_transform.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_func_wrapper.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_generating_index_arrays.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_generating_index_arrays.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_indexing_like_operations.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_indexing_like_operations.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_inserting_data_into_arrays.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_inserting_data_into_arrays.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_logic/test_array_contents.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_logic/test_array_contents.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_logic/test_array_type_testing.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_logic/test_array_type_testing.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_logic/test_comparison.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_logic/test_comparison.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_logic/test_logical_operations.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_logic/test_logical_operations.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_logic/test_truth_value_testing.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_logic/test_truth_value_testing.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_ma/test_MaskedArray.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_ma/test_MaskedArray.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_adding_and_removing_elements.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_adding_and_removing_elements.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_basic_operations.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_basic_operations.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_changing_array_shape.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_changing_array_shape.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_changing_number_of_dimensions.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_changing_number_of_dimensions.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_joining_arrays.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_joining_arrays.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_rearranging_elements.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_rearranging_elements.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_splitting_arrays.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_splitting_arrays.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_tiling_arrays.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_tiling_arrays.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_transpose_like_operations.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_manipulation_routines/test_transpose_like_operations.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_arithmetic_operations.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_arithmetic_operations.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_exponents_and_logarithms.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_exponents_and_logarithms.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_extrema_finding.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_extrema_finding.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_floating_point_routines.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_floating_point_routines.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_handling_complex_numbers.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_handling_complex_numbers.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_hyperbolic_functions.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_hyperbolic_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_miscellaneous.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_miscellaneous.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_rounding.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_rounding.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_sums_products_differences.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_sums_products_differences.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_trigonometric_functions.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_trigonometric_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_matrix/test_methods.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_matrix/test_methods.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_ndarray/test_ndarray.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_ndarray/test_ndarray.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_sorting_searching_counting/test_searching.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_sorting_searching_counting/test_searching.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_sorting_searching_counting/test_sorting.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_sorting_searching_counting/test_sorting.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_statistics/test_averages_and_variances.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_statistics/test_averages_and_variances.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_statistics/test_correlating.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_statistics/test_correlating.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_statistics/test_order_statistics.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_statistics/test_order_statistics.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_func_wrapper.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_tensor.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_func_wrapper.py](ivy_tests/test_ivy/test_frontends/test_torch/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_reduction_ops.py](ivy_tests/test_ivy/test_frontends/test_torch/test_reduction_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py)

</details>



The NumPy frontend in Ivy provides a compatibility layer that allows users to execute NumPy-style code using Ivy's backend dispatch system. It maps the standard NumPy API, including the `ndarray` class and its extensive functional library, onto the unified `ivy.functional` namespace.

## The `ndarray` Class

The core of the NumPy frontend is the `ivy.functional.frontends.numpy.ndarray` class. This class acts as a wrapper around an `ivy.Array`, providing the properties and instance methods expected by NumPy users [ivy/functional/frontends/numpy/ndarray/ndarray.py:18-19]().

### Implementation and Data Flow
When an `ndarray` is initialized, it stores the underlying data in a private `_ivy_array` attribute [ivy/functional/frontends/numpy/ndarray/ndarray.py:25-29](). Most properties and methods are implemented by delegating to the corresponding function in the NumPy frontend functional library or directly to Ivy core functions.

| Property | Implementation Detail | Source |
| :--- | :--- | :--- |
| `.T` | Calls `np_frontend.transpose(self)` | [ivy/functional/frontends/numpy/ndarray/ndarray.py:54-55]() |
| `.shape` | Returns `tuple(self.ivy_array.shape.shape)` | [ivy/functional/frontends/numpy/ndarray/ndarray.py:58-59]() |
| `.dtype` | Wraps Ivy dtype in `np_frontend.dtype` | [ivy/functional/frontends/numpy/ndarray/ndarray.py:66-67]() |
| `.ndim` | Returns length of the shape tuple | [ivy/functional/frontends/numpy/ndarray/ndarray.py:70-71]() |

### Code Mapping: ndarray Instance Methods
The following diagram illustrates how calling a method on an `ndarray` instance flows through the frontend to the Ivy functional API.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["ndarray.astype()"] -- "Calls" --> B["np_frontend.array()"]
        A -- "Calls" --> C["ivy.Array.astype()"]
        D["ndarray.reshape()"] -- "Calls" --> E["np_frontend.reshape()"]
        F["ndarray.mean()"] -- "Calls" --> G["np_frontend.mean()"]
        G -- "Calls" --> H["ivy.mean()"]
    end

    subgraph "Natural Language Space"
        A1["Type Casting"]
        D1["Shape Manipulation"]
        F1["Statistical Reduction"]
    end

    A1 --> A
    D1 --> D
    F1 --> F
```
**Sources:** [ivy/functional/frontends/numpy/ndarray/ndarray.py:90-113](), [ivy/functional/frontends/numpy/ndarray/ndarray.py:130-139](), [ivy/functional/frontends/numpy/ndarray/ndarray.py:171-179]()

## Functional Routines

The frontend implements various NumPy submodules by wrapping Ivy core functions. These wrappers often handle NumPy-specific behaviors such as the `out`, `where`, and `casting` arguments.

### Mathematical Functions
Mathematical operations are categorized into arithmetic, trigonometric, exponents, and rounding. These functions utilize decorators like `@handle_numpy_out` and `@handle_numpy_dtype` to maintain parity with NumPy's `ufunc` behavior [ivy/functional/frontends/numpy/mathematical_functions/arithmetic_operations.py:19-23]().

*   **Arithmetic:** Functions like `add`, `divide`, and `multiply` use `promote_types_of_numpy_inputs` to ensure correct type promotion before calling Ivy core [ivy/functional/frontends/numpy/mathematical_functions/arithmetic_operations.py:36-37]().
*   **Rounding:** Functions such as `floor`, `ceil`, and `trunc` map directly to Ivy equivalents while supporting the `where` mask [ivy/functional/frontends/numpy/mathematical_functions/rounding.py]().
*   **Extrema:** `amin` and `amax` map to `ivy.min` and `ivy.max` respectively [ivy/functional/frontends/numpy/mathematical_functions/extrema_finding.py]().

### Statistical Routines
Statistical functions in the frontend, such as `mean`, `average`, and `cov`, often involve complex logic for handling weights and degrees of freedom.
*   `numpy.mean`: Supports the `where` argument by masking inputs before reduction [ivy/functional/frontends/numpy/statistics/averages_and_variances.py]().
*   `numpy.cov`: Computes the covariance matrix, supporting `fweights` (frequency weights) and `aweights` (reliability weights) [ivy/functional/frontends/numpy/statistics/averages_and_variances.py]().

### Discrete Fourier Transform (FFT)
The FFT module maps NumPy's signal processing routines to Ivy's `fft` and `ifft` implementations.
*   `fft`: Casts input to `complex128` to match NumPy precision requirements before calling `ivy.fft` [ivy/functional/frontends/numpy/fft/discrete_fourier_transform.py:32-33]().
*   `fftfreq`: Calculates the DFT sample frequencies using `ivy.arange` [ivy/functional/frontends/numpy/fft/discrete_fourier_transform.py:38-53]().

## Frontend Data Flow

The frontend relies on a specific pipeline to convert inputs and outputs, ensuring that native Ivy arrays are processed by the core functional API while the user interacts with `ndarray` objects.

```mermaid
graph LR
    subgraph "Input Processing"
        NP_IN["ndarray"] -- "@to_ivy_arrays_and_back" --> IVY_IN["ivy.Array"]
    end

    subgraph "Core Logic"
        IVY_IN -- "ivy.functional" --> IVY_OUT["ivy.Array"]
    end

    subgraph "Output Processing"
        IVY_OUT -- "@to_ivy_arrays_and_back" --> NP_OUT["ndarray"]
    end

    style NP_IN stroke-dasharray: 5 5
    style NP_OUT stroke-dasharray: 5 5
```
**Sources:** [ivy/functional/frontends/numpy/func_wrapper.py](), [ivy/functional/frontends/numpy/mathematical_functions/arithmetic_operations.py:21]()

## MaskedArray (Conceptual)
The NumPy frontend also provides infrastructure for `MaskedArray` support, allowing operations to ignore specific elements based on a boolean mask. This is typically implemented by utilizing Ivy's `where` and `optional` argument handling in the core API.

## Testing Parity
Parity is enforced via `handle_frontend_test`, which compares the output of the Ivy NumPy frontend against the ground truth (actual NumPy).
*   **Arithmetic Tests:** Validate `add`, `sub`, `mul`, etc., across various dtypes and shapes [ivy_tests/test_ivy/test_frontends/test_numpy/test_mathematical_functions/test_arithmetic_operations.py:15-31]().
*   **Statistical Tests:** Use `_statistical_dtype_values` to generate valid combinations of axis and keepdims for testing functions like `mean` [ivy_tests/test_ivy/test_frontends/test_numpy/test_statistics/test_averages_and_variances.py:208-213]().

**Sources:**
* `ivy/functional/frontends/numpy/ndarray/ndarray.py`
* `ivy/functional/frontends/numpy/mathematical_functions/arithmetic_operations.py`
* `ivy/functional/frontends/numpy/fft/discrete_fourier_transform.py`
* `ivy/functional/frontends/numpy/statistics/averages_and_variances.py`
* `ivy_tests/test_ivy/test_frontends/test_numpy/test_ndarray/test_ndarray.py`

---

# Page: TensorFlow Frontend

# TensorFlow Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/functional/frontends/numpy/ndarray/ndarray.py](ivy/functional/frontends/numpy/ndarray/ndarray.py)
- [ivy/functional/frontends/tensorflow/compat/__init__.py](ivy/functional/frontends/tensorflow/compat/__init__.py)
- [ivy/functional/frontends/tensorflow/compat/v1/__init__.py](ivy/functional/frontends/tensorflow/compat/v1/__init__.py)
- [ivy/functional/frontends/tensorflow/compat/v1/general_functions.py](ivy/functional/frontends/tensorflow/compat/v1/general_functions.py)
- [ivy/functional/frontends/tensorflow/compat/v1/nn.py](ivy/functional/frontends/tensorflow/compat/v1/nn.py)
- [ivy/functional/frontends/tensorflow/general_functions.py](ivy/functional/frontends/tensorflow/general_functions.py)
- [ivy/functional/frontends/tensorflow/linalg.py](ivy/functional/frontends/tensorflow/linalg.py)
- [ivy/functional/frontends/tensorflow/math.py](ivy/functional/frontends/tensorflow/math.py)
- [ivy/functional/frontends/tensorflow/nn.py](ivy/functional/frontends/tensorflow/nn.py)
- [ivy/functional/frontends/tensorflow/random.py](ivy/functional/frontends/tensorflow/random.py)
- [ivy/functional/frontends/tensorflow/raw_ops.py](ivy/functional/frontends/tensorflow/raw_ops.py)
- [ivy/functional/frontends/tensorflow/signal.py](ivy/functional/frontends/tensorflow/signal.py)
- [ivy/functional/frontends/tensorflow/tensor.py](ivy/functional/frontends/tensorflow/tensor.py)
- [ivy/functional/frontends/torch/reduction_ops.py](ivy/functional/frontends/torch/reduction_ops.py)
- [ivy/functional/frontends/torch/tensor.py](ivy/functional/frontends/torch/tensor.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_ndarray/test_ndarray.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_ndarray/test_ndarray.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_compat/__init__.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_compat/__init__.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_compat/test_v1/__init__.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_compat/test_v1/__init__.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_compat/test_v1/test_general_functions.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_compat/test_v1/test_general_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_compat/test_v1/test_nn.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_compat/test_v1/test_nn.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_general_functions.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_general_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_linalg.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_linalg.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_math.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_math.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_nn.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_nn.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_random.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_random.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_raw_ops.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_raw_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_signal.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_signal.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_tensor.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_reduction_ops.py](ivy_tests/test_ivy/test_frontends/test_torch/test_reduction_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py)

</details>



The TensorFlow frontend in Ivy provides a compatibility layer that allows users to execute TensorFlow-specific code using Ivy as the underlying engine. It maps the TensorFlow API surface—including Eager execution, mathematical operations, neural network primitives, and linear algebra—directly onto the Ivy functional API.

## Core Wrapper: EagerTensor

The central entity in the TensorFlow frontend is the `EagerTensor` class. This class acts as a thin wrapper around an `ivy.Array`, mimicking the behavior and properties of a native TensorFlow `tf.EagerTensor`.

### Implementation Details
- **Storage**: The underlying data is stored in the `_ivy_array` attribute [ivy/functional/frontends/tensorflow/tensor.py:11-13]().
- **Properties**: It exposes standard TensorFlow properties such as `shape`, `dtype`, and `device` by delegating to the wrapped Ivy array [ivy/functional/frontends/tensorflow/tensor.py:38-52]().
- **Interoperability**: It implements `__array__` to allow seamless conversion to NumPy [ivy/functional/frontends/tensorflow/tensor.py:27-28]().

### Data Flow: EagerTensor Integration
The following diagram illustrates how a TensorFlow-style operation interacts with the `EagerTensor` wrapper and the Ivy functional core.

**Diagram: TensorFlow Frontend Data Flow**
```mermaid
graph TD
    subgraph "TensorFlow Frontend Space"
        A["tf_frontend.math.add(x, y)"] --> B["to_ivy_arrays_and_back"]
        C["EagerTensor(x)"] -- "._ivy_array" --> D["ivy.Array"]
    end

    subgraph "Ivy Core Space"
        B -- "Unwraps Inputs" --> E["ivy.add(ivy_x, ivy_y)"]
        E -- "Result" --> F["ivy.Array"]
    end

    subgraph "Return Path"
        F -- "Wraps Output" --> G["EagerTensor(result)"]
    end
```
**Sources:** [ivy/functional/frontends/tensorflow/tensor.py:11-60](), [ivy/functional/frontends/tensorflow/func_wrapper.py:175-200]()

---

## API Submodules

The frontend is organized into submodules that mirror the structure of the `tensorflow` package.

### 1. tf.math
This module implements element-wise operations, reductions, and logical functions.
- **Reductions**: Functions like `tf.math.reduce_mean` and `tf.math.reduce_max` map to `ivy.mean` and `ivy.max` respectively [ivy/functional/frontends/tensorflow/math.py:530-545](), [ivy/functional/frontends/tensorflow/math.py:560-575]().
- **Casting Rules**: TensorFlow has specific casting requirements (e.g., `int32` + `float32` is not allowed). The frontend enforces this via `check_tensorflow_casting` [ivy/functional/frontends/tensorflow/math.py:181-182]().

### 2. tf.nn
Covers neural network primitives including activations, convolutions, and normalization.
- **Activations**: Implements `tf.nn.relu`, `tf.nn.softmax`, and `tf.nn.leaky_relu` by calling the corresponding `ivy` functions [ivy/functional/frontends/tensorflow/nn.py:25-40]().
- **Convolutions**: Supports `conv1d`, `conv2d`, and `conv3d`. These functions handle the conversion of TensorFlow's `data_format` (e.g., "NHWC") to Ivy's expected format [ivy/functional/frontends/tensorflow/nn.py:150-200]().
- **Losses**: Includes implementations for `sparse_softmax_cross_entropy_with_logits` and `sigmoid_cross_entropy_with_logits` [ivy/functional/frontends/tensorflow/nn.py:400-450]().

### 3. tf.linalg
Implements linear algebra operations.
- **Matrix Ops**: `tf.linalg.matmul`, `tf.linalg.inv`, and `tf.linalg.det` are mapped to `ivy.matmul`, `ivy.inv`, and `ivy.det` [ivy/functional/frontends/tensorflow/linalg.py:20-80]().
- **Decompositions**: Supports `tf.linalg.cholesky` and `tf.linalg.svd` [ivy/functional/frontends/tensorflow/linalg.py:100-130]().

### 4. tf.raw_ops
The `raw_ops` module provides direct access to the low-level TensorFlow operations. In Ivy, these are often implemented as aliases to the `tf.math` or `tf.nn` frontend functions using the `map_raw_ops_alias` wrapper [ivy/functional/frontends/tensorflow/raw_ops.py:15-30]().

**Sources:** [ivy/functional/frontends/tensorflow/math.py:1-600](), [ivy/functional/frontends/tensorflow/nn.py:1-500](), [ivy/functional/frontends/tensorflow/raw_ops.py:1-250]()

---

## General Functions & Control Flow

Beyond mathematical operations, the frontend handles tensor creation, manipulation, and basic control flow.

| Function | Ivy Implementation | File Reference |
| :--- | :--- | :--- |
| `tf.constant` | `ivy.array` wrapped in `EagerTensor` | [ivy/functional/frontends/tensorflow/general_functions.py:137-142]() |
| `tf.concat` | `ivy.concat` | [ivy/functional/frontends/tensorflow/general_functions.py:113-114]() |
| `tf.cond` | Python-based branch selection | [ivy/functional/frontends/tensorflow/general_functions.py:118-134]() |
| `tf.strided_slice` | `ivy.get_item` with complex slicing logic | [ivy/functional/frontends/tensorflow/general_functions.py:350-400]() |

### Signal and Random
- **tf.signal**: Implements signal processing routines like `tf.signal.fft` and `tf.signal.ifft` using `ivy.fft` and `ivy.ifft` [ivy/functional/frontends/tensorflow/signal.py:10-50]().
- **tf.random**: Provides stochastic operations such as `tf.random.normal` and `tf.random.uniform`, utilizing Ivy's global seed management [ivy/functional/frontends/tensorflow/random.py:15-60]().

---

## Compatibility Layer (v1)

Ivy provides a `tf.compat.v1` layer to support legacy TensorFlow code. This includes:
- **Namespacing**: Mapping `tf.compat.v1.nn` and `tf.compat.v1.math` to their respective frontend implementations [ivy/functional/frontends/tensorflow/compat/v1/__init__.py:1-20]().
- **V1 Specifics**: Handling functions that were deprecated or moved in TensorFlow 2.0 but remain in the `compat.v1` namespace [ivy/functional/frontends/tensorflow/compat/v1/nn.py:10-50]().

**Sources:** [ivy/functional/frontends/tensorflow/compat/v1/nn.py:1-100](), [ivy/functional/frontends/tensorflow/compat/v1/general_functions.py:1-100]()

---

## Implementation Mapping: Frontend to Core

The diagram below bridges the "TensorFlow API" names with the specific Ivy entities that implement them.

**Diagram: Entity Mapping**
```mermaid
classDiagram
    class tf_math {
        +abs(x) --> ivy.abs
        +add(x, y) --> ivy.add
        +reduce_mean(x) --> ivy.mean
    }
    class tf_nn {
        +relu(x) --> ivy.relu
        +conv2d(x, filters) --> ivy.conv2d
        +softmax(x) --> ivy.softmax
    }
    class tf_general {
        +constant(v) --> EagerTensor
        +variable(v) --> EagerTensor
    }
    class tf_raw_ops {
        +Add --> tf_math.add
        +Relu --> tf_nn.relu
    }

    tf_math ..> EagerTensor : uses
    tf_nn ..> EagerTensor : uses
    tf_raw_ops ..> tf_math : aliases
```
**Sources:** [ivy/functional/frontends/tensorflow/math.py:157-182](), [ivy/functional/frontends/tensorflow/nn.py:220-230](), [ivy/functional/frontends/tensorflow/raw_ops.py:17-227]()

---

# Page: JAX Frontend

# JAX Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [ivy/functional/frontends/jax/_src/__init__.py](ivy/functional/frontends/jax/_src/__init__.py)
- [ivy/functional/frontends/jax/_src/array.py](ivy/functional/frontends/jax/_src/array.py)
- [ivy/functional/frontends/jax/_src/numpy/__init__.py](ivy/functional/frontends/jax/_src/numpy/__init__.py)
- [ivy/functional/frontends/jax/_src/numpy/array_methods.py](ivy/functional/frontends/jax/_src/numpy/array_methods.py)
- [ivy/functional/frontends/jax/_src/numpy/lax_numpy.py](ivy/functional/frontends/jax/_src/numpy/lax_numpy.py)
- [ivy/functional/frontends/jax/_src/tree_util.py](ivy/functional/frontends/jax/_src/tree_util.py)
- [ivy/functional/frontends/jax/array.py](ivy/functional/frontends/jax/array.py)
- [ivy/functional/frontends/jax/lax/__init__.py](ivy/functional/frontends/jax/lax/__init__.py)
- [ivy/functional/frontends/jax/lax/control_flow_operators.py](ivy/functional/frontends/jax/lax/control_flow_operators.py)
- [ivy/functional/frontends/jax/lax/custom_gradient_operators.py](ivy/functional/frontends/jax/lax/custom_gradient_operators.py)
- [ivy/functional/frontends/jax/lax/linalg.py](ivy/functional/frontends/jax/lax/linalg.py)
- [ivy/functional/frontends/jax/lax/operators.py](ivy/functional/frontends/jax/lax/operators.py)
- [ivy/functional/frontends/jax/lax/parallel_operators.py](ivy/functional/frontends/jax/lax/parallel_operators.py)
- [ivy/functional/frontends/jax/nn/__init__.py](ivy/functional/frontends/jax/nn/__init__.py)
- [ivy/functional/frontends/jax/numpy/creation.py](ivy/functional/frontends/jax/numpy/creation.py)
- [ivy/functional/frontends/jax/numpy/indexing.py](ivy/functional/frontends/jax/numpy/indexing.py)
- [ivy/functional/frontends/jax/numpy/linalg.py](ivy/functional/frontends/jax/numpy/linalg.py)
- [ivy/functional/frontends/jax/numpy/logic.py](ivy/functional/frontends/jax/numpy/logic.py)
- [ivy/functional/frontends/jax/numpy/manipulations.py](ivy/functional/frontends/jax/numpy/manipulations.py)
- [ivy/functional/frontends/jax/numpy/mathematical_functions.py](ivy/functional/frontends/jax/numpy/mathematical_functions.py)
- [ivy/functional/frontends/jax/numpy/searching_sorting.py](ivy/functional/frontends/jax/numpy/searching_sorting.py)
- [ivy/functional/frontends/jax/numpy/statistical.py](ivy/functional/frontends/jax/numpy/statistical.py)
- [ivy/functional/frontends/jax/random.py](ivy/functional/frontends/jax/random.py)
- [ivy/functional/frontends/mindspore/ops/function/nn_func.py](ivy/functional/frontends/mindspore/ops/function/nn_func.py)
- [ivy/functional/frontends/numpy/indexing_routines/generating_index_arrays.py](ivy/functional/frontends/numpy/indexing_routines/generating_index_arrays.py)
- [ivy/functional/frontends/numpy/indexing_routines/indexing_like_operations.py](ivy/functional/frontends/numpy/indexing_routines/indexing_like_operations.py)
- [ivy/functional/frontends/numpy/indexing_routines/inserting_data_into_arrays.py](ivy/functional/frontends/numpy/indexing_routines/inserting_data_into_arrays.py)
- [ivy/functional/frontends/tensorflow/keras/activations.py](ivy/functional/frontends/tensorflow/keras/activations.py)
- [ivy/functional/frontends/torch/random_sampling.py](ivy/functional/frontends/torch/random_sampling.py)
- [ivy/utils/einsum_path_helpers.py](ivy/utils/einsum_path_helpers.py)
- [ivy_tests/test_ivy/helpers/assertions.py](ivy_tests/test_ivy/helpers/assertions.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_array.py](ivy_tests/test_ivy/test_frontends/test_jax/test_array.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_func_wrapper.py](ivy_tests/test_ivy/test_frontends/test_jax/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_lax/test_operators.py](ivy_tests/test_ivy/test_frontends/test_jax/test_lax/test_operators.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_creation.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_creation.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_indexing.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_indexing.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_linalg.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_linalg.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_logic.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_logic.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_manipulations.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_manipulations.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_mathematical_functions.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_mathematical_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_searching_sorting.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_searching_sorting.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_statistical.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_statistical.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_random.py](ivy_tests/test_ivy/test_frontends/test_jax/test_random.py)
- [ivy_tests/test_ivy/test_frontends/test_mindspore/test_numpy.py](ivy_tests/test_ivy/test_frontends/test_mindspore/test_numpy.py)
- [ivy_tests/test_ivy/test_frontends/test_mindspore/test_ops/test_function/test_mindspore_nn_func.py](ivy_tests/test_ivy/test_frontends/test_mindspore/test_ops/test_function/test_mindspore_nn_func.py)
- [ivy_tests/test_ivy/test_frontends/test_mindspore/test_ops/test_mindspore_nn_func.py](ivy_tests/test_ivy/test_frontends/test_mindspore/test_ops/test_mindspore_nn_func.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_generating_index_arrays.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_generating_index_arrays.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_indexing_like_operations.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_indexing_like_operations.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_inserting_data_into_arrays.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_indexing_routines/test_inserting_data_into_arrays.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_matrix_and_vector_products.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_matrix_and_vector_products.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_solving_equations_and_inverting_matrices.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_solving_equations_and_inverting_matrices.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_keras/test_activations.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_keras/test_activations.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_random_sampling.py](ivy_tests/test_ivy/test_frontends/test_torch/test_random_sampling.py)

</details>



The JAX frontend in Ivy provides a compatibility layer that allows JAX-based code to be executed using Ivy's unified backend system. It implements the `jax.numpy` (jnp), `jax.lax`, `jax.nn`, and `jax.random` namespaces by mapping their functional behavior to the corresponding `ivy.functional.ivy` operations.

## Architecture and Data Flow

The JAX frontend follows the standard Ivy frontend pattern, wrapping native JAX API calls and redirecting them to Ivy's functional API. The data flow typically involves converting inputs to `ivy.Array` instances, performing the operation, and converting the output back to a JAX-compatible frontend array.

### Data Flow Diagram

"Frontend to Ivy Execution Flow"
```mermaid
graph TD
    subgraph "JAX Frontend Space"
        A["jax.numpy.add(x1, x2)"] --> B["promote_types_of_jax_inputs"]
        B --> C["@to_ivy_arrays_and_back"]
    end

    subgraph "Ivy Core Space"
        C --> D["ivy.add(x1, x2)"]
        D --> E["Backend Dispatch"]
    end

    subgraph "Backend Space"
        E --> F["torch.add / jax.numpy.add / tf.add"]
    end

    F --> G["ivy.Array"]
    G --> H["jax.functional.frontends.jax.Array"]
```
**Sources:** [ivy/functional/frontends/jax/numpy/mathematical_functions.py:27-29](), [ivy/functional/frontends/jax/func_wrapper.py:1-20]()

## jax.Array Class

The frontend implements a custom `Array` class located at `ivy/functional/frontends/jax/array.py`. This class acts as a wrapper around `ivy.Array` to provide the expected JAX interface and attributes.

- **Initialization**: The `Array` class wraps an `ivy.Array` and handles `weak_type` metadata common in JAX for type promotion.
- **Creation**: The `jax.numpy.array` and `jax.numpy.asarray` functions utilize this class to ensure that outputs are returned as frontend-specific objects.

**Sources:** [ivy/functional/frontends/jax/numpy/creation.py:43-57](), [ivy/functional/frontends/jax/array.py:1-20]()

## jax.numpy (jnp)

The `jax.numpy` implementation is split across several sub-modules based on functionality.

### Mathematical Functions
These functions handle arithmetic, trigonometric, and complex number operations. Most are implemented as direct mappings to Ivy.
- `jnp.add`, `jnp.sub`, `jnp.mul`, `jnp.div`: Map to `ivy.add`, `ivy.subtract`, etc., with JAX-specific type promotion via `promote_types_of_jax_inputs`.
- `jnp.convolve`: Implemented using `ivy.conv_general_dilated` after reshaping the 1D input to a 3D tensor compatible with Ivy's general convolution.

**Sources:** [ivy/functional/frontends/jax/numpy/mathematical_functions.py:27-29](), [ivy/functional/frontends/jax/numpy/mathematical_functions.py:111-139]()

### Creation and Manipulation
- **Creation**: Functions like `jnp.arange`, `jnp.ones`, and `jnp.zeros` use decorators like `@handle_jax_dtype` to manage JAX-specific data type defaults.
- **Manipulation**: Functions like `jnp.concatenate` map to `ivy.concat`, while `jnp.repeat` maps to `ivy.repeat`.

**Sources:** [ivy/functional/frontends/jax/numpy/creation.py:37-39](), [ivy/functional/frontends/jax/numpy/manipulations.py:127-131]()

### Linear Algebra (linalg)
The `jax.numpy.linalg` module provides standard matrix operations.
- `jnp.linalg.norm`: Dispatches to either `ivy.matrix_norm` or `ivy.vector_norm` depending on the `axis` argument.
- `jnp.linalg.lstsq`: Implements the least squares solution using `ivy.pinv` and `ivy.matmul` for stability.

**Sources:** [ivy/functional/frontends/jax/numpy/linalg.py:94-99](), [ivy/functional/frontends/jax/numpy/linalg.py:60-71]()

## jax.lax Operators

The `lax` module provides lower-level primitives that JAX uses as a backend for `numpy`. In Ivy, these are often more complex as they expose lower-level parameters like dilations and dimension numbers.

### Convolution Primitives
The `lax.conv_general_dilated` function is a core primitive. It handles complex dimension permutations to match JAX's `dimension_numbers` specification (e.g., "NCHW" vs "NHWC").

"Lax Convolution Dimension Mapping"
```mermaid
graph LR
    subgraph "JAX Lax Input"
        IN["lhs (Input)"]
        KN["rhs (Kernel)"]
        DN["dimension_numbers"]
    end

    subgraph "Ivy Logic"
        P1["_dimension_numbers(DN)"]
        P2["ivy.permute_dims(lhs)"]
        P3["ivy.permute_dims(rhs)"]
    end

    subgraph "Ivy Core"
        IC["ivy.conv_general_dilated"]
    end

    IN --> P2
    KN --> P3
    DN --> P1
    P1 --> P2
    P1 --> P3
    P2 --> IC
    P3 --> IC
```
**Sources:** [ivy/functional/frontends/jax/lax/operators.py:218-252](), [ivy/functional/frontends/jax/lax/operators.py:40-62]()

## jax.random

JAX uses a stateless PRNG system based on keys. Ivy emulates this by extracting seeds from the JAX `PRNGKey` and passing them to Ivy's random functions.

- **PRNGKey**: In the frontend, this is represented as an array `[0, seed]`.
- **Stateless Ops**: Functions like `jax.random.normal` or `jax.random.bernoulli` take a `key` as the first argument, which Ivy converts to a scalar seed using `_get_seed(key)`.

| JAX Function | Ivy Implementation | Seed Extraction |
| :--- | :--- | :--- |
| `jax.random.bernoulli` | `ivy.bernoulli` | `_get_seed(key)` |
| `jax.random.uniform` | `ivy.random_uniform` | `_get_seed(key)` |
| `jax.random.gamma` | `ivy.gamma` | `_get_seed(key)` |

**Sources:** [ivy/functional/frontends/jax/random.py:17-21](), [ivy/functional/frontends/jax/random.py:64-66](), [ivy/functional/frontends/jax/random.py:206-208]()

## Function Wrappers and Dtypes

The JAX frontend heavily utilizes Ivy's function wrapping pipeline to maintain framework parity.

1.  **`to_ivy_arrays_and_back`**: Converts all JAX `Array` inputs to `ivy.Array` and ensures the output is converted back to a JAX `Array`.
2.  **`handle_jax_dtype`**: Manages the default integer and floating-point types, which in JAX are often `int32` and `float32` unless `jax_enable_x64` is set.
3.  **`with_supported_dtypes`**: Used to restrict functions to specific types supported by JAX versions (e.g., `bfloat16` support in newer versions).

**Sources:** [ivy/functional/frontends/jax/func_wrapper.py:1-20](), [ivy/functional/frontends/jax/numpy/creation.py:35-37]()

---

# Page: PaddlePaddle Frontend

# PaddlePaddle Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/deep_dive.rst](docs/overview/deep_dive.rst)
- [docs/overview/deep_dive/fix_failing_tests.rst](docs/overview/deep_dive/fix_failing_tests.rst)
- [docs/overview/deep_dive/ivy_lint.rst](docs/overview/deep_dive/ivy_lint.rst)
- [docs/overview/deep_dive/operating_modes.rst](docs/overview/deep_dive/operating_modes.rst)
- [ivy/functional/frontends/paddle/creation.py](ivy/functional/frontends/paddle/creation.py)
- [ivy/functional/frontends/paddle/logic.py](ivy/functional/frontends/paddle/logic.py)
- [ivy/functional/frontends/paddle/manipulation.py](ivy/functional/frontends/paddle/manipulation.py)
- [ivy/functional/frontends/paddle/math.py](ivy/functional/frontends/paddle/math.py)
- [ivy/functional/frontends/paddle/nn/functional/activation.py](ivy/functional/frontends/paddle/nn/functional/activation.py)
- [ivy/functional/frontends/paddle/nn/functional/common.py](ivy/functional/frontends/paddle/nn/functional/common.py)
- [ivy/functional/frontends/paddle/nn/functional/distance.py](ivy/functional/frontends/paddle/nn/functional/distance.py)
- [ivy/functional/frontends/paddle/nn/functional/loss.py](ivy/functional/frontends/paddle/nn/functional/loss.py)
- [ivy/functional/frontends/paddle/nn/functional/vision.py](ivy/functional/frontends/paddle/nn/functional/vision.py)
- [ivy/functional/frontends/paddle/random.py](ivy/functional/frontends/paddle/random.py)
- [ivy/functional/frontends/paddle/search.py](ivy/functional/frontends/paddle/search.py)
- [ivy/functional/frontends/paddle/stat.py](ivy/functional/frontends/paddle/stat.py)
- [ivy/functional/frontends/paddle/tensor/attribute.py](ivy/functional/frontends/paddle/tensor/attribute.py)
- [ivy/functional/frontends/paddle/tensor/creation.py](ivy/functional/frontends/paddle/tensor/creation.py)
- [ivy/functional/frontends/paddle/tensor/linalg.py](ivy/functional/frontends/paddle/tensor/linalg.py)
- [ivy/functional/frontends/paddle/tensor/logic.py](ivy/functional/frontends/paddle/tensor/logic.py)
- [ivy/functional/frontends/paddle/tensor/manipulation.py](ivy/functional/frontends/paddle/tensor/manipulation.py)
- [ivy/functional/frontends/paddle/tensor/math.py](ivy/functional/frontends/paddle/tensor/math.py)
- [ivy/functional/frontends/paddle/tensor/random.py](ivy/functional/frontends/paddle/tensor/random.py)
- [ivy/functional/frontends/paddle/tensor/search.py](ivy/functional/frontends/paddle/tensor/search.py)
- [ivy/functional/frontends/paddle/tensor/stat.py](ivy/functional/frontends/paddle/tensor/stat.py)
- [ivy/functional/frontends/paddle/tensor/tensor.py](ivy/functional/frontends/paddle/tensor/tensor.py)
- [ivy/functional/frontends/paddle/vision/transforms.py](ivy/functional/frontends/paddle/vision/transforms.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_attribute.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_attribute.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_creation.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_creation.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_logic.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_logic.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_manipulation.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_manipulation.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_math.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_math.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_activation.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_activation.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_common.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_common.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_loss.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_loss.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_vision.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_nn/test_functional/test_vision.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_random.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_random.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_search.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_search.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_stat.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_stat.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_tensor/test_manipulation.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_tensor/test_manipulation.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_tensor/test_math.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_tensor/test_math.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_tensor/test_random.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_tensor/test_random.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_tensor/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_tensor/test_tensor.py)
- [ivy_tests/test_ivy/test_frontends/test_paddle/test_vision/test_transforms.py](ivy_tests/test_ivy/test_frontends/test_paddle/test_vision/test_transforms.py)

</details>



The PaddlePaddle frontend provides a compatibility layer that allows users to execute PaddlePaddle-specific code using Ivy as the underlying engine. This is achieved by mapping the Paddle API to Ivy’s functional API, enabling Paddle models and functions to run on any backend supported by Ivy (PyTorch, JAX, TensorFlow, or NumPy).

## The `paddle.Tensor` Class

The core of the PaddlePaddle frontend is the `Tensor` class, defined in `ivy/functional/frontends/paddle/tensor/tensor.py`. This class acts as a wrapper around an `ivy.Array` instance, providing the interface expected by Paddle users.

### Implementation Details
- **Data Storage**: The underlying data is stored in the `_ivy_array` attribute `[ivy/functional/frontends/paddle/tensor/tensor.py:14-18]()`.
- **Properties**: It exposes standard Paddle properties such as `place` (mapped to `ivy_array.device`), `dtype`, `shape`, and `ndim` `[ivy/functional/frontends/paddle/tensor/tensor.py:32-51]()`.
- **Operator Overloading**: Standard Python operators like `__add__`, `__sub__`, and `__mul__` are overloaded to call the corresponding frontend functions (e.g., `paddle_frontend.add`) `[ivy/functional/frontends/paddle/tensor/tensor.py:68-90]()`.
- **In-place Operations**: Methods ending in an underscore (e.g., `add_`) perform in-place updates using `ivy.inplace_update` `[ivy/functional/frontends/paddle/math.py:41-43]()`.

### Data Flow: Paddle Frontend to Ivy Core

The following diagram illustrates how a call to a Paddle frontend method is dispatched through Ivy's wrapping system to the functional core.

**Paddle Frontend Dispatch Flow**
```mermaid
graph TD
    subgraph "Paddle Frontend Space"
        P_OP["paddle.add(x, y)"]
        P_TEN["paddle.Tensor.__add__(y)"]
        WRAP["to_ivy_arrays_and_back"]
    end

    subgraph "Ivy Functional Core"
        I_ADD["ivy.add(x, y)"]
    end

    subgraph "Backend Space"
        B_OP["Backend Op (e.g., torch.add)"]
    end

    P_OP --> WRAP
    P_TEN --> P_OP
    WRAP --> I_ADD
    I_ADD --> B_OP
```
**Sources:** `[ivy/functional/frontends/paddle/tensor/tensor.py:68-69]()`, `[ivy/functional/frontends/paddle/math.py:33-34]()`, `[ivy/functional/frontends/paddle/func_wrapper.py:8-9]()`

## Functional Subsystems

The frontend is organized into several sub-modules that mirror Paddle's library structure.

### Tensor Math and Logic
Math operations are split between `paddle.math` and `paddle.tensor.math`. The latter specifically handles in-place variants.
- **Math Ops**: Implements `abs`, `acos`, `add`, `exp`, and `matmul` by delegating to `ivy.abs`, `ivy.acos`, etc. `[ivy/functional/frontends/paddle/math.py:13-252]()`.
- **In-place Math**: Operations like `ceil_`, `exp_`, and `tanh_` use `ivy.inplace_update` to modify the tensor in memory `[ivy/functional/frontends/paddle/tensor/math.py:14-91]()`.
- **Logic & Search**: Includes bitwise operations (`bitwise_and`, `bitwise_or`) and searching operations like `argmax` and `argmin` `[ivy/functional/frontends/paddle/tensor/logic.py:1-20]()`.

### Neural Network Functional (`nn.functional`)
This module contains essential components for building neural networks, categorized into activations, losses, and pooling.

| Category | File Path | Key Functions |
| :--- | :--- | :--- |
| **Activations** | `ivy/functional/frontends/paddle/nn/functional/activation.py` | `relu`, `gelu`, `sigmoid`, `softmax`, `silu` |
| **Losses** | `ivy/functional/frontends/paddle/nn/functional/loss.py` | `binary_cross_entropy`, `l1_loss`, `mse_loss` |
| **Common** | `ivy/functional/frontends/paddle/nn/functional/common.py` | `linear`, `dropout`, `cosine_similarity` |

**Example: Activation Implementation**
The `gelu` activation calls `ivy.gelu` directly `[ivy/functional/frontends/paddle/nn/functional/activation.py:37-38]()`, while `glu` involves a more complex mapping using `ivy.split` and `ivy.multiply` `[ivy/functional/frontends/paddle/nn/functional/activation.py:43-49]()`.

### Data Flow for NN Losses
Loss functions often require specific reduction logic. The frontend uses a helper `_get_reduction_func` to map Paddle's reduction strings (`'mean'`, `'sum'`, `'none'`) to Ivy functions `[ivy/functional/frontends/paddle/nn/functional/loss.py:17-31]()`.

**Loss Function Internal Logic**
```mermaid
graph TD
    input["input (Tensor)"]
    label["label (Tensor)"]
    
    subgraph "paddle.nn.functional.binary_cross_entropy"
        BCE["ivy.binary_cross_entropy"]
        RED_FUNC["_get_reduction_func(reduction)"]
        WEIGHT["ivy.multiply (if weight)"]
    end
    
    input --> BCE
    label --> BCE
    BCE --> WEIGHT
    WEIGHT --> RED_FUNC
    RED_FUNC --> out["Result"]
```
**Sources:** `[ivy/functional/frontends/paddle/nn/functional/loss.py:52-58]()`

## Frontend Function Wrappers

To ensure compatibility, Paddle frontend functions are decorated with Ivy wrappers:
1.  `@to_ivy_arrays_and_back`: Automatically converts incoming `paddle.Tensor` objects to `ivy.Array` for processing and converts the result back to a `paddle.Tensor` `[ivy/functional/frontends/paddle/func_wrapper.py:8-9]()`.
2.  `@with_supported_dtypes`: Restricts the function to specific data types supported by the Paddle version being emulated `[ivy/functional/frontends/paddle/tensor/math.py:18-20]()`.

## Testing Infrastructure

Testing for the Paddle frontend is located in `ivy_tests/test_ivy/test_frontends/test_paddle/`.
- **Method Testing**: Tests for `paddle.Tensor` methods are in `test_tensor/test_tensor.py` `[ivy_tests/test_ivy/test_frontends/test_paddle/test_tensor/test_tensor.py:1-27]()`.
- **Function Testing**: Each sub-module has a corresponding test file (e.g., `test_math.py`) using `handle_frontend_test` to verify parity with native Paddle behavior `[ivy_tests/test_ivy/test_frontends/test_paddle/test_math.py:69-81]()`.

**Sources:**
- `ivy/functional/frontends/paddle/tensor/tensor.py`
- `ivy/functional/frontends/paddle/math.py`
- `ivy/functional/frontends/paddle/tensor/math.py`
- `ivy/functional/frontends/paddle/nn/functional/activation.py`
- `ivy/functional/frontends/paddle/nn/functional/loss.py`
- `ivy_tests/test_ivy/test_frontends/test_paddle/test_tensor/test_tensor.py`
- `ivy_tests/test_ivy/test_frontends/test_paddle/test_math.py`

---

# Page: Other Frontends: SciPy, sklearn, pandas, ONNX, MindSpore, TorchVision

# Other Frontends: SciPy, sklearn, pandas, ONNX, MindSpore, TorchVision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/experimental/sorting.py](ivy/data_classes/array/experimental/sorting.py)
- [ivy/data_classes/array/general.py](ivy/data_classes/array/general.py)
- [ivy/data_classes/array/set.py](ivy/data_classes/array/set.py)
- [ivy/data_classes/array/sorting.py](ivy/data_classes/array/sorting.py)
- [ivy/data_classes/container/general.py](ivy/data_classes/container/general.py)
- [ivy/data_classes/container/set.py](ivy/data_classes/container/set.py)
- [ivy/functional/frontends/jax/lax/operators.py](ivy/functional/frontends/jax/lax/operators.py)
- [ivy/functional/frontends/jax/numpy/logic.py](ivy/functional/frontends/jax/numpy/logic.py)
- [ivy/functional/frontends/mindspore/ops/function/nn_func.py](ivy/functional/frontends/mindspore/ops/function/nn_func.py)
- [ivy/functional/frontends/mxnet/numpy/random.py](ivy/functional/frontends/mxnet/numpy/random.py)
- [ivy/functional/frontends/onnx/__init__.py](ivy/functional/frontends/onnx/__init__.py)
- [ivy/functional/frontends/onnx/linalg.py](ivy/functional/frontends/onnx/linalg.py)
- [ivy/functional/frontends/pandas/__init__.py](ivy/functional/frontends/pandas/__init__.py)
- [ivy/functional/frontends/pandas/dataframe.py](ivy/functional/frontends/pandas/dataframe.py)
- [ivy/functional/frontends/pandas/func_wrapper.py](ivy/functional/frontends/pandas/func_wrapper.py)
- [ivy/functional/frontends/pandas/generic.py](ivy/functional/frontends/pandas/generic.py)
- [ivy/functional/frontends/pandas/index.py](ivy/functional/frontends/pandas/index.py)
- [ivy/functional/frontends/pandas/series.py](ivy/functional/frontends/pandas/series.py)
- [ivy/functional/frontends/scipy/fft/fft.py](ivy/functional/frontends/scipy/fft/fft.py)
- [ivy/functional/frontends/scipy/func_wrapper.py](ivy/functional/frontends/scipy/func_wrapper.py)
- [ivy/functional/frontends/scipy/linalg/linalg.py](ivy/functional/frontends/scipy/linalg/linalg.py)
- [ivy/functional/frontends/scipy/spatial/distance.py](ivy/functional/frontends/scipy/spatial/distance.py)
- [ivy/functional/frontends/sklearn/__init__.py](ivy/functional/frontends/sklearn/__init__.py)
- [ivy/functional/frontends/sklearn/base.py](ivy/functional/frontends/sklearn/base.py)
- [ivy/functional/frontends/sklearn/metrics/__init__.py](ivy/functional/frontends/sklearn/metrics/__init__.py)
- [ivy/functional/frontends/sklearn/metrics/_classification.py](ivy/functional/frontends/sklearn/metrics/_classification.py)
- [ivy/functional/frontends/sklearn/model_selection/__init__.py](ivy/functional/frontends/sklearn/model_selection/__init__.py)
- [ivy/functional/frontends/sklearn/model_selection/_split.py](ivy/functional/frontends/sklearn/model_selection/_split.py)
- [ivy/functional/frontends/sklearn/tree/__init__.py](ivy/functional/frontends/sklearn/tree/__init__.py)
- [ivy/functional/frontends/sklearn/tree/_classes.py](ivy/functional/frontends/sklearn/tree/_classes.py)
- [ivy/functional/frontends/sklearn/tree/_criterion.py](ivy/functional/frontends/sklearn/tree/_criterion.py)
- [ivy/functional/frontends/sklearn/tree/_splitter.py](ivy/functional/frontends/sklearn/tree/_splitter.py)
- [ivy/functional/frontends/sklearn/tree/_tree.py](ivy/functional/frontends/sklearn/tree/_tree.py)
- [ivy/functional/frontends/torchvision/__init__.py](ivy/functional/frontends/torchvision/__init__.py)
- [ivy/functional/frontends/torchvision/ops.py](ivy/functional/frontends/torchvision/ops.py)
- [ivy_tests/test_ivy/test_frontends/config/torchvision.py](ivy_tests/test_ivy/test_frontends/config/torchvision.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test__src/test_tree_util.py](ivy_tests/test_ivy/test_frontends/test_jax/test__src/test_tree_util.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_lax/test_operators.py](ivy_tests/test_ivy/test_frontends/test_jax/test_lax/test_operators.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_logic.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_logic.py)
- [ivy_tests/test_ivy/test_frontends/test_mindspore/test_numpy.py](ivy_tests/test_ivy/test_frontends/test_mindspore/test_numpy.py)
- [ivy_tests/test_ivy/test_frontends/test_mindspore/test_ops/test_function/test_mindspore_nn_func.py](ivy_tests/test_ivy/test_frontends/test_mindspore/test_ops/test_function/test_mindspore_nn_func.py)
- [ivy_tests/test_ivy/test_frontends/test_mindspore/test_ops/test_mindspore_nn_func.py](ivy_tests/test_ivy/test_frontends/test_mindspore/test_ops/test_mindspore_nn_func.py)
- [ivy_tests/test_ivy/test_frontends/test_onnx/test_elementwise.py](ivy_tests/test_ivy/test_frontends/test_onnx/test_elementwise.py)
- [ivy_tests/test_ivy/test_frontends/test_onnx/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_onnx/test_tensor.py)
- [ivy_tests/test_ivy/test_frontends/test_pandas/__init__.py](ivy_tests/test_ivy/test_frontends/test_pandas/__init__.py)
- [ivy_tests/test_ivy/test_frontends/test_pandas/test_dataframe.py](ivy_tests/test_ivy/test_frontends/test_pandas/test_dataframe.py)
- [ivy_tests/test_ivy/test_frontends/test_pandas/test_series.py](ivy_tests/test_ivy/test_frontends/test_pandas/test_series.py)
- [ivy_tests/test_ivy/test_frontends/test_scipy/test_fft/test_fft.py](ivy_tests/test_ivy/test_frontends/test_scipy/test_fft/test_fft.py)
- [ivy_tests/test_ivy/test_frontends/test_scipy/test_linalg/test_linalg.py](ivy_tests/test_ivy/test_frontends/test_scipy/test_linalg/test_linalg.py)
- [ivy_tests/test_ivy/test_frontends/test_scipy/test_spatial/test_distance.py](ivy_tests/test_ivy/test_frontends/test_scipy/test_spatial/test_distance.py)
- [ivy_tests/test_ivy/test_frontends/test_sklearn/__init__.py](ivy_tests/test_ivy/test_frontends/test_sklearn/__init__.py)
- [ivy_tests/test_ivy/test_frontends/test_sklearn/test_metrics/__init__.py](ivy_tests/test_ivy/test_frontends/test_sklearn/test_metrics/__init__.py)
- [ivy_tests/test_ivy/test_frontends/test_sklearn/test_metrics/test_classification.py](ivy_tests/test_ivy/test_frontends/test_sklearn/test_metrics/test_classification.py)
- [ivy_tests/test_ivy/test_frontends/test_sklearn/test_model_selection/__init__.py](ivy_tests/test_ivy/test_frontends/test_sklearn/test_model_selection/__init__.py)
- [ivy_tests/test_ivy/test_frontends/test_sklearn/test_model_selection/test_split.py](ivy_tests/test_ivy/test_frontends/test_sklearn/test_model_selection/test_split.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_linear_functions.py](ivy_tests/test_ivy/test_frontends/test_torch/test_nn/test_functional/test_linear_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_torchvision/__init__.py](ivy_tests/test_ivy/test_frontends/test_torchvision/__init__.py)
- [ivy_tests/test_ivy/test_frontends/test_torchvision/conftest.py](ivy_tests/test_ivy/test_frontends/test_torchvision/conftest.py)
- [ivy_tests/test_ivy/test_frontends/test_torchvision/test_ops.py](ivy_tests/test_ivy/test_frontends/test_torchvision/test_ops.py)

</details>



This section covers the specialized and niche frontends within Ivy. While major frameworks like PyTorch and TensorFlow have extensive dedicated namespaces, Ivy also provides compatibility layers for scientific computing (SciPy), machine learning utilities (scikit-learn), data manipulation (pandas), exchange formats (ONNX), and specific domain libraries (MindSpore, TorchVision). These frontends allow users to run code written for these libraries on any Ivy-supported backend.

## 1. SciPy Frontend
The SciPy frontend implements key scientific routines, focusing on Fast Fourier Transforms (`fft`), linear algebra (`linalg`), and spatial distances.

### Fast Fourier Transforms (FFT)
The `scipy.fft` module maps to Ivy’s unified FFT operations.
*   **Implementation**: Functions like `fft` are wrapped to ensure inputs are converted to Ivy arrays and outputs return to the expected SciPy-like format [ivy/functional/frontends/scipy/fft/fft.py]().

### Linear Algebra and Spatial
*   **Linalg**: Provides routines for matrix decompositions and solvers [ivy/functional/frontends/scipy/linalg/linalg.py]().
*   **Spatial**: Implements distance metrics (e.g., Euclidean, Cosine) in `scipy.spatial.distance` [ivy/functional/frontends/scipy/spatial/distance.py]().

**Sources:** [ivy/functional/frontends/scipy/fft/fft.py](), [ivy/functional/frontends/scipy/linalg/linalg.py](), [ivy/functional/frontends/scipy/spatial/distance.py]()

---

## 2. Scikit-learn (sklearn) Frontend
The `sklearn` frontend focuses on model selection utilities, evaluation metrics, and tree-based algorithms.

### Model Selection
Implements cross-validation strategies and dataset splitting.
*   **KFold & StratifiedKFold**: Inherit from `BaseCrossValidator` [ivy/functional/frontends/sklearn/model_selection/_split.py:7-29]().
*   **train_test_split**: Uses `ivy.gather` and `ivy.shuffle` to partition data [ivy/functional/frontends/sklearn/model_selection/_split.py:106-154]().

### Decision Trees
A significant portion of the `sklearn.tree` module is implemented, including the core splitting logic.
*   **Splitter**: Manages sample and feature indices for node splitting [ivy/functional/frontends/sklearn/tree/_splitter.py:6-23]().
*   **DensePartitioner**: Handles the sorting of samples and feature values to find optimal thresholds [ivy/functional/frontends/sklearn/tree/_splitter.py:84-103]().

**Sources:** [ivy/functional/frontends/sklearn/model_selection/_split.py](), [ivy/functional/frontends/sklearn/tree/_splitter.py]()

---

## 3. Pandas Frontend
The pandas frontend provides a functional and class-based wrapper for data manipulation using Ivy arrays as the underlying storage.

### Core Data Structures
*   **NDFrame**: The base class for `Series` and `DataFrame`, handling data initialization and NumPy conversion [ivy/functional/frontends/pandas/generic.py:9-63]().
*   **Series**: A 1D labeled array. Implements methods like `sum`, `mean`, and `add` by delegating to `ivy.nansum` and `ivy.add` [ivy/functional/frontends/pandas/series.py:5-79]().
*   **DataFrame**: A 2D labeled structure. It manages column labels and translates them into integer indices for `ivy.Array` operations [ivy/functional/frontends/pandas/dataframe.py:8-43]().

### Data Flow Diagram: Pandas to Ivy
This diagram shows how a `pandas.Series` operation is dispatched to the Ivy functional API.

| Entity | Code Symbol |
| :--- | :--- |
| **Frontend Class** | `frontends.pandas.Series` |
| **Storage** | `self.array` (an `ivy.Array`) |
| **Unified Op** | `ivy.nansum` |

```mermaid
graph TD
    A["frontends.pandas.Series.sum()"] --> B{"skipna?"}
    B -- "True" --> C["ivy.nansum(self.array)"]
    B -- "False" --> D["self.array.sum()"]
    C --> E["Return Scalar/Array"]
    D --> E
```
**Sources:** [ivy/functional/frontends/pandas/series.py:57-69](), [ivy/functional/frontends/pandas/dataframe.py:80-97](), [ivy/functional/frontends/pandas/generic.py:9-15]()

---

## 4. MindSpore Frontend
The MindSpore frontend focuses on neural network functional operations (`nn_func`).

### Convolutional Operations
MindSpore convolutions are implemented via a private helper `_conv` that maps parameters like `pad_mode` to Ivy’s `padding` logic.
*   **_conv**: Handles dimension detection and calls `ivy.conv` [ivy/functional/frontends/mindspore/ops/function/nn_func.py:12-37]().
*   **conv2d**: Translates MindSpore's `pad_mode` ("valid", "same", "pad") into Ivy-compatible padding [ivy/functional/frontends/mindspore/ops/function/nn_func.py:181-197]().

### Pooling and Dropout
*   **avg_pool2d**: Uses `_broadcast_pooling_helper` to standardize kernel and stride shapes before calling `ivy.avg_pool2d` [ivy/functional/frontends/mindspore/ops/function/nn_func.py:112-155]().
*   **dropout**: Directly maps to `ivy.dropout` [ivy/functional/frontends/mindspore/ops/function/nn_func.py:236-237]().

**Sources:** [ivy/functional/frontends/mindspore/ops/function/nn_func.py](), [ivy/functional/frontends/mindspore/func_wrapper.py]()

---

## 5. TorchVision and ONNX Frontends

### TorchVision
The TorchVision frontend implements specific computer vision operations.
*   **Ops**: Includes operations like `nms` (Non-Maximum Suppression) and ROI pooling, mapped to Ivy’s experimental or core vision functions [ivy/functional/frontends/torchvision/ops.py]().

### ONNX
The ONNX frontend allows Ivy to act as a backend for ONNX operators, facilitating the execution of exported models.
*   **Elementwise**: Maps ONNX ops like `Add`, `Sub`, `Mul` to `ivy.add`, `ivy.sub`, etc.
*   **Linalg & Tensor**: Implements tensor manipulation ops like `Reshape`, `Transpose`, and `MatMul`.

**Sources:** [ivy/functional/frontends/torchvision/ops.py](), [ivy/functional/frontends/onnx/__init__.py]()

---

## 6. Implementation Patterns
Across these "other" frontends, a consistent pattern is used to bridge the gap between the source framework's API and Ivy's functional core.

### The Conversion Pipeline
1.  **Input Wrapping**: The `@to_ivy_arrays_and_back` decorator converts native framework tensors (or lists/dicts) into `ivy.Array` objects [ivy/functional/frontends/jax/lax/operators.py:69-70]().
2.  **Logic Mapping**: The frontend function re-arranges arguments to match Ivy's signature. For example, MindSpore's `pad_mode` is converted to Ivy's `padding` string [ivy/functional/frontends/mindspore/ops/function/nn_func.py:170-176]().
3.  **Ivy Dispatch**: The function calls an `ivy.<op>` method.
4.  **Output Wrapping**: The decorator converts the resulting `ivy.Array` back to the framework's native tensor type.

### System Mapping Diagram
This diagram bridges the Natural Language concepts of "Frontend Compatibility" to the specific Code Entities used for implementation.

```mermaid
graph LR
    subgraph "Natural Language Space"
    A["Scientific Computing"]
    B["DataFrames"]
    C["ML Metrics"]
    end

    subgraph "Code Entity Space"
    A --> D["ivy.functional.frontends.scipy"]
    B --> E["ivy.functional.frontends.pandas.DataFrame"]
    C --> F["ivy.functional.frontends.sklearn.metrics"]
    
    D --> G["ivy.fft / ivy.linalg"]
    E --> H["ivy.Array storage"]
    F --> I["ivy.functional.ivy.statistical"]
    end
```

**Sources:** [ivy/functional/frontends/jax/lax/operators.py](), [ivy/functional/frontends/pandas/dataframe.py](), [ivy/functional/frontends/sklearn/metrics/_classification.py]()

---

# Page: Stateful API: Modules, Layers & Optimizers

# Stateful API: Modules, Layers & Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/conversions.py](ivy/data_classes/array/conversions.py)
- [ivy/functional/backends/jax/module.py](ivy/functional/backends/jax/module.py)
- [ivy/functional/backends/mxnet/module.py](ivy/functional/backends/mxnet/module.py)
- [ivy/functional/backends/numpy/module.py](ivy/functional/backends/numpy/module.py)
- [ivy/functional/backends/paddle/module.py](ivy/functional/backends/paddle/module.py)
- [ivy/functional/backends/tensorflow/module.py](ivy/functional/backends/tensorflow/module.py)
- [ivy/functional/frontends/jax/numpy/fft.py](ivy/functional/frontends/jax/numpy/fft.py)
- [ivy/functional/frontends/torch/nn/modules/module.py](ivy/functional/frontends/torch/nn/modules/module.py)
- [ivy/stateful/__init__.py](ivy/stateful/__init__.py)
- [ivy/stateful/activations.py](ivy/stateful/activations.py)
- [ivy/stateful/converters.py](ivy/stateful/converters.py)
- [ivy/stateful/helpers.py](ivy/stateful/helpers.py)
- [ivy/stateful/initializers.py](ivy/stateful/initializers.py)
- [ivy/stateful/layers.py](ivy/stateful/layers.py)
- [ivy/stateful/losses.py](ivy/stateful/losses.py)
- [ivy/stateful/module.py](ivy/stateful/module.py)
- [ivy/stateful/norms.py](ivy/stateful/norms.py)
- [ivy/stateful/optimizers.py](ivy/stateful/optimizers.py)
- [ivy/stateful/sequential.py](ivy/stateful/sequential.py)
- [ivy/stateful/utilities.py](ivy/stateful/utilities.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_fft.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_fft.py)
- [ivy_tests/test_ivy/test_stateful/test_activations.py](ivy_tests/test_ivy/test_stateful/test_activations.py)
- [ivy_tests/test_ivy/test_stateful/test_converters.py](ivy_tests/test_ivy/test_stateful/test_converters.py)
- [ivy_tests/test_ivy/test_stateful/test_initializers.py](ivy_tests/test_ivy/test_stateful/test_initializers.py)
- [ivy_tests/test_ivy/test_stateful/test_layers.py](ivy_tests/test_ivy/test_stateful/test_layers.py)
- [ivy_tests/test_ivy/test_stateful/test_losses.py](ivy_tests/test_ivy/test_stateful/test_losses.py)
- [ivy_tests/test_ivy/test_stateful/test_modules.py](ivy_tests/test_ivy/test_stateful/test_modules.py)
- [ivy_tests/test_ivy/test_stateful/test_norms.py](ivy_tests/test_ivy/test_stateful/test_norms.py)
- [ivy_tests/test_ivy/test_stateful/test_optimizers.py](ivy_tests/test_ivy/test_stateful/test_optimizers.py)
- [ivy_tests/test_ivy/test_stateful/test_sequential.py](ivy_tests/test_ivy/test_stateful/test_sequential.py)

</details>



The Stateful API in Ivy provides an object-oriented layer built on top of the functional API. It allows developers to define neural network architectures using high-level abstractions like `ivy.Module`, which manage internal state (trainable variables and non-trainable buffers) while maintaining compatibility with Ivy's unified functional operations.

### System Overview: Functional to Stateful Mapping

The following diagram illustrates how the high-level Stateful API entities map to the underlying functional infrastructure and backend implementations.

**Stateful Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Neural Network Model"]
        B["Trainable Weights"]
        C["Non-trainable State"]
        D["Update Rule"]
    end

    subgraph "Code Entity Space"
        A --> Module["ivy.Module [ivy/stateful/module.py:39]"]
        B --> Variables["ivy.Container (v) [ivy/data_classes/container.py]"]
        C --> Buffers["ivy.Container (buffers) [ivy/stateful/module.py:101]"]
        D --> Optimizer["ivy.Optimizer [ivy/stateful/optimizers.py]"]
        
        Module --> Forward["_forward() [ivy/stateful/module.py:465]"]
        Forward --> FuncAPI["ivy.functional.ivy [ivy/functional/ivy]"]
        
        Variables --> Grad["execute_with_gradients [ivy/functional/ivy/gradients.py]"]
    end
```
*Sources: [ivy/stateful/module.py:39-101](), [ivy/stateful/module.py:465-470]()*

---

## 5.1 ivy.Module Base Class
The `ivy.Module` class is the foundational building block for all stateful components. It automates the discovery of variables, handles initialization across different backends, and supports functional execution by allowing an external variable container (`v`) to be passed during the forward call [ivy/stateful/module.py:39-56]().

Key features include:
*   **Build Modes**: Supports `on_init`, `explicit`, and `on_call` initialization to accommodate different framework behaviors [ivy/stateful/module.py:91-93]().
*   **Variable Discovery**: Automatically finds sub-modules and variables defined in `__init__` via `_find_variables` [ivy/stateful/module.py:393-410]().
*   **State Management**: Separates trainable `v` from non-trainable `buffers` [ivy/stateful/module.py:97-101]().

For details, see [ivy.Module Base Class](#5.1).

*Sources: [ivy/stateful/module.py:39-112](), [ivy/stateful/module.py:393-410]()*

---

## 5.2 Built-in Layers, Activations, Norms & Optimizers
Ivy provides a comprehensive suite of pre-defined stateful components that wrap unified functional calls into reusable objects. These components are designed to be backend-agnostic, meaning a `Linear` layer created in Ivy will work identically whether the backend is PyTorch, JAX, or TensorFlow.

| Category | Key Classes | File Reference |
| :--- | :--- | :--- |
| **Layers** | `Linear`, `Conv2D`, `LSTM`, `MultiHeadAttention` | [ivy/stateful/layers.py:1-205]() |
| **Activations** | `GELU`, `ReLU`, `Softmax`, `LeakyReLU` | [ivy/stateful/activations.py:9-234]() |
| **Norms** | `BatchNorm`, `LayerNorm` | [ivy/stateful/norms.py:1-50]() |
| **Optimizers** | `SGD`, `Adam`, `LAMB`, `LARS` | [ivy/stateful/optimizers.py:1-100]() |

These classes inherit from `ivy.Module` and typically implement `_create_variables` to initialize weights and `_forward` to define the computation graph [ivy/stateful/layers.py:68-118]().

For details, see [Built-in Layers, Activations, Norms & Optimizers](#5.2).

*Sources: [ivy/stateful/layers.py:17-118](), [ivy/stateful/activations.py:9-234](), [ivy/stateful/optimizers.py:15-250]()*

---

## 5.3 Cross-Framework Module Conversion & Synchronization
A core strength of the Stateful API is the ability to convert native modules (e.g., a `torch.nn.Module` or a `tf.keras.Layer`) into an `ivy.Module`. This is facilitated by `to_ivy_module` and specialized converters [ivy/stateful/converters.py:15-61]().

**Module Conversion Flow**
```mermaid
graph LR
    Native["Native Module (Torch/TF/JAX)"] --> Conv["to_ivy_module [ivy/stateful/converters.py:15]"]
    Conv --> IvyMod["ivy.Module"]
    IvyMod --> Backend["Backend-Specific Implementation [ivy/functional/backends]"]
    
    subgraph "Synchronization"
        Sync["sync_models_torch_and_jax [ivy/stateful/utilities.py:134]"]
        Trans["transpose_weights_pt_to_tf_jax [ivy/stateful/utilities.py:65]"]
    end
    
    IvyMod -.-> Sync
```
*Sources: [ivy/stateful/converters.py:15-61](), [ivy/stateful/utilities.py:65-134]()*

Ivy also provides utilities to synchronize weights between frameworks, handling differences in weight layout (e.g., transposing convolution kernels between PyTorch's `OIHW` and TensorFlow's `HWIO`) [ivy/stateful/utilities.py:65-97]().

For details, see [Cross-Framework Module Conversion & Synchronization](#5.3).

*Sources: [ivy/stateful/converters.py:15-61](), [ivy/stateful/utilities.py:65-146](), [ivy/functional/frontends/torch/nn/modules/module.py:15-35]()*

---

# Page: ivy.Module Base Class

# ivy.Module Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/stateful/activations.py](ivy/stateful/activations.py)
- [ivy/stateful/helpers.py](ivy/stateful/helpers.py)
- [ivy/stateful/initializers.py](ivy/stateful/initializers.py)
- [ivy/stateful/layers.py](ivy/stateful/layers.py)
- [ivy/stateful/module.py](ivy/stateful/module.py)
- [ivy/stateful/norms.py](ivy/stateful/norms.py)
- [ivy/stateful/optimizers.py](ivy/stateful/optimizers.py)
- [ivy/stateful/sequential.py](ivy/stateful/sequential.py)
- [ivy_tests/test_ivy/test_stateful/test_activations.py](ivy_tests/test_ivy/test_stateful/test_activations.py)
- [ivy_tests/test_ivy/test_stateful/test_initializers.py](ivy_tests/test_ivy/test_stateful/test_initializers.py)
- [ivy_tests/test_ivy/test_stateful/test_layers.py](ivy_tests/test_ivy/test_stateful/test_layers.py)
- [ivy_tests/test_ivy/test_stateful/test_modules.py](ivy_tests/test_ivy/test_stateful/test_modules.py)
- [ivy_tests/test_ivy/test_stateful/test_norms.py](ivy_tests/test_ivy/test_stateful/test_norms.py)
- [ivy_tests/test_ivy/test_stateful/test_optimizers.py](ivy_tests/test_ivy/test_stateful/test_optimizers.py)
- [ivy_tests/test_ivy/test_stateful/test_sequential.py](ivy_tests/test_ivy/test_stateful/test_sequential.py)

</details>



`ivy.Module` is the fundamental stateful base class in Ivy, designed to bridge the gap between object-oriented neural network layers and Ivy's core functional API. It manages trainable variables, non-trainable buffers, and submodules while providing a unified interface for model construction, weight initialization, and functional execution.

## Core Lifecycle and Build Modes

The `ivy.Module` lifecycle is governed by its `build_mode`, which determines when internal variables are initialized. This flexibility allows Ivy modules to be defined statically or dynamically based on input shapes.

### Build Modes
1.  **`on_init`**: The module calls `self.build()` immediately during `__init__`. This is standard for layers where all shapes are known upfront. `[ivy/stateful/module.py:71-71]()`, `[ivy/stateful/module.py:112-113]()`.
2.  **`explicit`**: The user must manually call `self.build(*args, **kwargs)` before the module can be used. `[ivy/stateful/module.py:91-92]()`.
3.  **`on_call`**: The module delays building until the first time `__call__` is executed. This is useful for lazy shape inference (e.g., determining the number of input channels from the first input tensor). `[ivy/stateful/module.py:91-92]()`, `[ivy/stateful/module.py:230-233]()`.

### Variable Creation Flow
When a module builds, it executes two primary internal methods:
- **`_create_variables`**: Responsible for returning an `ivy.Container` of `ivy.Array` (variables). Subclasses override this to define their weights and biases. `[ivy/stateful/module.py:196-215]()`.
- **`_build`**: An optional method for more complex initialization logic, such as creating submodules or non-variable state. `[ivy/stateful/module.py:217-228]()`.

### Initialization Logic Diagram
This diagram illustrates the flow from the constructor to the finalized state.

```mermaid
graph TD
    subgraph "ivy.Module.__init__ [ivy/stateful/module.py:42-56]"
        A["__init__(v, build_mode, ...)"] --> B{"build_mode == 'on_init'?"}
        B -- "Yes" --> C["self.build()"]
        B -- "No" --> D["Return (Lazy Build)"]
    end

    subgraph "self.build() [ivy/stateful/module.py:154-194]"
        C --> E["_create_variables()"]
        E --> F["_build()"]
        F --> G["_find_variables()"]
        G --> H["_remove_duplicate_variables()"]
        H --> I["_wrap_call_methods()"]
    end
```
**Sources:** `[ivy/stateful/module.py:42-150]()`, `[ivy/stateful/module.py:154-194]()`.

---

## Variable Discovery and Duplicate Handling

Ivy uses a recursive discovery mechanism to identify variables and submodules. This allows users to define submodules as class attributes, lists, or dictionaries, and Ivy will automatically track them.

### `_find_variables`
This method recursively traverses the module's attributes. It identifies:
- Submodules (instances of `ivy.Module`). `[ivy/stateful/helpers.py:48-57]()`.
- Variables stored in lists or dictionaries. `[ivy/stateful/helpers.py:58-77]()`.
- Nested variables within standard Python objects. `[ivy/stateful/helpers.py:85-94]()`.

### Duplicate Variable Handling
To prevent redundant memory usage and ensure correct gradient flow when the same submodule or variable is used multiple times (e.g., weight sharing), Ivy employs `_remove_duplicate_variables`.
- It maps object IDs to their first discovered keychain. `[ivy/stateful/helpers.py:161-181]()`.
- Duplicate keychains are pruned from the primary variable container `self.v`. `[ivy/stateful/helpers.py:182-184]()`.
- A `keychain_mappings` dictionary is maintained to reinstantiate these references during execution. `[ivy/stateful/helpers.py:158-160]()`.

**Sources:** `[ivy/stateful/helpers.py:14-94]()`, `[ivy/stateful/helpers.py:144-184]()`.

---

## Functional Execution

One of Ivy's most powerful features is the ability to execute stateful modules functionally. By passing an external variable container `v` to the `__call__` method, the module uses those variables instead of its internal ones.

### Variable Injection Mechanism
When `__call__` is invoked:
1.  If a `v` argument is provided, it is used to override the module's state. `[ivy/stateful/module.py:235-240]()`.
2.  `_extract_v` is used to slice the relevant variables for each submodule based on their keychains. `[ivy/stateful/helpers.py:107-141]()`.
3.  The module's `_forward` method is executed with these injected variables. `[ivy/stateful/module.py:246-248]()`.

### Call Wrapper Data Flow
This diagram shows how `_fn_with_var_arg` handles the injection of variables into submodules.

```mermaid
sequenceDiagram
    participant U as User/Trainer
    participant M as ivy.Module (__call__)
    participant H as ModuleHelpers (_fn_with_var_arg)
    participant F as _forward

    U->>M: module(x, v=external_v)
    M->>H: _fn_with_var_arg(x, v=external_v)
    H->>H: _extract_v(external_v, keychain)
    Note right of H: Extracts weights for this specific layer
    H->>F: _forward(x)
    F-->>U: Result
```
**Sources:** `[ivy/stateful/module.py:230-262]()`, `[ivy/stateful/helpers.py:107-141]()`, `[ivy/stateful/helpers.py:211-255]()`.

---

## Built-in Layers and Utilities

Ivy provides a standard library of layers inheriting from `ivy.Module`, implementing common deep learning components.

| Layer Class | File Path | Key Variables |
| :--- | :--- | :--- |
| `Linear` | `[ivy/stateful/layers.py:17-125]()` | `w` (weights), `b` (bias) |
| `Dropout` | `[ivy/stateful/layers.py:131-199]()` | None (stateless) |
| `MultiHeadAttention` | `[ivy/stateful/layers.py:205-373]()` | `q`, `k`, `v`, `out` projections |
| `LayerNorm` | `[ivy/stateful/norms.py:9-96]()` | `weight`, `bias` |
| `BatchNorm2D` | `[ivy/stateful/norms.py:98-212]()` | `w`, `b`, `running_mean`, `running_var` |

### Serialization and Tracing
- **Save/Load**: Modules can be saved and loaded using `dill` (via `module.save()` and `ivy.Module.load()`), which preserves the variable container and module structure. `[ivy/stateful/module.py:291-326]()`.
- **Tracing**: The `trace_graph` method allows a module's forward pass to be traced into an Ivy Graph for optimization or transpilation. `[ivy/stateful/module.py:273-289]()`.

**Sources:** `[ivy/stateful/layers.py:17-373]()`, `[ivy/stateful/norms.py:9-212]()`, `[ivy/stateful/module.py:273-326]()`.

---

# Page: Built-in Layers, Activations, Norms & Optimizers

# Built-in Layers, Activations, Norms & Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/activations.py](ivy/data_classes/array/activations.py)
- [ivy/data_classes/container/activations.py](ivy/data_classes/container/activations.py)
- [ivy/functional/backends/jax/activations.py](ivy/functional/backends/jax/activations.py)
- [ivy/functional/backends/mxnet/activations.py](ivy/functional/backends/mxnet/activations.py)
- [ivy/functional/backends/numpy/activations.py](ivy/functional/backends/numpy/activations.py)
- [ivy/functional/backends/paddle/activations.py](ivy/functional/backends/paddle/activations.py)
- [ivy/functional/backends/tensorflow/activations.py](ivy/functional/backends/tensorflow/activations.py)
- [ivy/functional/backends/torch/activations.py](ivy/functional/backends/torch/activations.py)
- [ivy/functional/frontends/jax/nn/non_linear_activations.py](ivy/functional/frontends/jax/nn/non_linear_activations.py)
- [ivy/functional/ivy/activations.py](ivy/functional/ivy/activations.py)
- [ivy/stateful/activations.py](ivy/stateful/activations.py)
- [ivy/stateful/helpers.py](ivy/stateful/helpers.py)
- [ivy/stateful/initializers.py](ivy/stateful/initializers.py)
- [ivy/stateful/layers.py](ivy/stateful/layers.py)
- [ivy/stateful/module.py](ivy/stateful/module.py)
- [ivy/stateful/norms.py](ivy/stateful/norms.py)
- [ivy/stateful/optimizers.py](ivy/stateful/optimizers.py)
- [ivy/stateful/sequential.py](ivy/stateful/sequential.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_nn/test_non_linear_activations.py](ivy_tests/test_ivy/test_frontends/test_jax/test_nn/test_non_linear_activations.py)
- [ivy_tests/test_ivy/test_functional/test_nn/test_activations.py](ivy_tests/test_ivy/test_functional/test_nn/test_activations.py)
- [ivy_tests/test_ivy/test_stateful/test_activations.py](ivy_tests/test_ivy/test_stateful/test_activations.py)
- [ivy_tests/test_ivy/test_stateful/test_initializers.py](ivy_tests/test_ivy/test_stateful/test_initializers.py)
- [ivy_tests/test_ivy/test_stateful/test_layers.py](ivy_tests/test_ivy/test_stateful/test_layers.py)
- [ivy_tests/test_ivy/test_stateful/test_modules.py](ivy_tests/test_ivy/test_stateful/test_modules.py)
- [ivy_tests/test_ivy/test_stateful/test_norms.py](ivy_tests/test_ivy/test_stateful/test_norms.py)
- [ivy_tests/test_ivy/test_stateful/test_optimizers.py](ivy_tests/test_ivy/test_stateful/test_optimizers.py)
- [ivy_tests/test_ivy/test_stateful/test_sequential.py](ivy_tests/test_ivy/test_stateful/test_sequential.py)

</details>



Ivy provides a comprehensive suite of stateful objects for building neural networks, located in the `ivy.stateful` namespace. These components are built atop Ivy's functional API and the `ivy.Module` base class, providing a unified interface that works across all supported backends (PyTorch, TensorFlow, JAX, etc.).

## 1. Stateful Layers

Ivy layers are implemented as classes inheriting from `ivy.Module` [ivy/stateful/layers.py:17](). They manage their own trainable variables (weights and biases) and define a `_forward` method that utilizes Ivy's functional API.

### Key Layer Implementations
*   **Linear**: A fully connected layer. It initializes weights using `GlorotUniform` and biases with `Zeros` by default [ivy/stateful/layers.py:24-25](). The forward pass executes `ivy.linear` [ivy/stateful/layers.py:118]().
*   **MultiHeadAttention**: Implements scaled dot-product attention with multiple heads. It supports custom projection functions for queries, keys, and values [ivy/stateful/layers.py:205-240]().
*   **Convolutions (1D, 2D, 3D)**: Stateful wrappers around `ivy.conv1d`, `ivy.conv2d`, and `ivy.conv3d`.
*   **LSTM**: A Long Short-Term Memory cell managing four internal gates (input, forget, cell, output) [ivy/stateful/layers.py:850-900]().

### Data Flow in Linear Layer
The following diagram illustrates how a stateful `Linear` layer interacts with the functional backend.

```mermaid
graph TD
    subgraph "Stateful Space (ivy.stateful.layers)"
        Linear["Linear Class"]
        LinearV["self.v (Container)"]
        LinearW["v.w (Weights)"]
        LinearB["v.b (Bias)"]
    end

    subgraph "Functional Space (ivy.functional.ivy)"
        FuncLinear["ivy.linear()"]
    end

    subgraph "Backend Space"
        NativeOp["Native Backend Op (e.g., torch.nn.functional.linear)"]
    end

    Linear -- "calls" --> FuncLinear
    LinearV -- "provides" --> LinearW
    LinearV -- "provides" --> LinearB
    LinearW -- "input" --> FuncLinear
    LinearB -- "input" --> FuncLinear
    FuncLinear -- "dispatches to" --> NativeOp
```
**Sources:** [ivy/stateful/layers.py:17-125](), [ivy/stateful/module.py:40-150]()

---

## 2. Activations

Activations in Ivy exist in two forms: functional and stateful.

### Functional Activations
Functional activations are located in `ivy.functional.ivy.activations`. They are backend-agnostic and support complex numbers via the `complex_mode` parameter [ivy/functional/ivy/activations.py:43-50]().
*   **Common Ops**: `relu`, `leaky_relu`, `gelu`, `sigmoid`, `softmax`, `softplus`, `mish` [ivy/functional/ivy/activations.py:43-300]().
*   **JAX-like GELU**: Ivy provides a specific `_gelu_jax_like` helper to ensure consistency with JAX's approximation behavior [ivy/functional/ivy/activations.py:21-31]().

### Stateful Activations
Stateful activations (e.g., `ivy.stateful.activations.GELU`) inherit from `ivy.Module`. While most activations don't have trainable parameters, this allows them to be included in `ivy.Sequential` blocks [ivy/stateful/activations.py:10-50]().

**Sources:** [ivy/functional/ivy/activations.py:1-300](), [ivy/stateful/activations.py:1-100]()

---

## 3. Normalization Layers

Normalization layers manage running statistics (buffers) or trainable scales and shifts.

*   **LayerNorm**: Normalizes across the feature dimension. It creates `scale` and `offset` variables during the `_build` phase [ivy/stateful/norms.py:15-80]().
*   **BatchNorm**: Normalizes across the batch dimension. It manages `running_mean` and `running_var` as **buffers** (non-trainable state) rather than variables [ivy/stateful/norms.py:100-200]().

### Variable vs. Buffer Mapping
This diagram shows how `ivy.Module` distinguishes between trainable variables and non-trainable buffers within a `BatchNorm` layer.

```mermaid
graph LR
    subgraph "BatchNorm : Module"
        direction TB
        V["v (Container)"]
        B["buffers (Container)"]
    end

    subgraph "Trainable Variables"
        Scale["scale (gamma)"]
        Offset["offset (beta)"]
    end

    subgraph "Non-Trainable State"
        RM["running_mean"]
        RV["running_var"]
    end

    V --> Scale
    V --> Offset
    B --> RM
    B --> RV
```
**Sources:** [ivy/stateful/norms.py:15-200](), [ivy/stateful/module.py:100-101]()

---

## 4. Initializers

Initializers are used to populate the values of variables when a `Module` is built.

*   **Constant Initializers**: `Zeros`, `Ones`, `Constant` [ivy/stateful/initializers.py:20-60]().
*   **Stochastic Initializers**: `GlorotUniform` (Xavier), `KaimingNormal` (He), `Uniform`, `Gaussian` [ivy/stateful/initializers.py:80-250]().

Every `Module` calls `create_variables` on its assigned initializers during the `_create_variables` method [ivy/stateful/layers.py:83-100]().

**Sources:** [ivy/stateful/initializers.py:1-300](), [ivy/stateful/layers.py:68-102]()

---

## 5. Optimizers

Ivy optimizers are stateful objects that update a `Module`'s variables (`v`) based on calculated gradients.

*   **SGD**: Basic stochastic gradient descent with momentum support [ivy/stateful/optimizers.py:15-60]().
*   **Adam**: Implements adaptive moment estimation, maintaining `mean` and `variance` buffers for every parameter [ivy/stateful/optimizers.py:100-180]().
*   **LAMB**: Layer-wise Adaptive Moments optimizer for Batch training [ivy/stateful/optimizers.py:250-320]().

### Optimizer Data Flow
Optimizers take a `Container` of variables and a `Container` of gradients, returning the updated variables.

| Optimizer | Key Parameters | State Managed |
| :--- | :--- | :--- |
| **SGD** | `lr`, `momentum` | `velocity` |
| **Adam** | `lr`, `beta1`, `beta2`, `epsilon` | `mean`, `variance` |
| **LAMB** | `lr`, `decay_lambda` | `mean`, `variance` |

**Sources:** [ivy/stateful/optimizers.py:1-400](), [ivy_tests/test_ivy/test_stateful/test_optimizers.py:10-100]()

---

## 6. ivy.Sequential

`ivy.Sequential` is a container module that facilitates the stacking of layers. It overrides the `_forward` method to pass the output of one sub-module as the input to the next [ivy/stateful/sequential.py:10-40]().

### Implementation Detail
`Sequential` automatically discovers sub-modules passed to its constructor and organizes their variables into a nested `ivy.Container` structure [ivy/stateful/sequential.py:25-35]().

```python
# Example structure
model = ivy.Sequential(
    ivy.Linear(16, 64),
    ivy.ReLU(),
    ivy.Linear(64, 1)
)
# model.v contains:
# {
#   'layers': {
#     'v0': {'w': [...], 'b': [...]},
#     'v2': {'w': [...], 'b': [...]}
#   }
# }
```

**Sources:** [ivy/stateful/sequential.py:1-60](), [ivy_tests/test_ivy/test_stateful/test_sequential.py:10-50]()

---

# Page: Cross-Framework Module Conversion & Synchronization

# Cross-Framework Module Conversion & Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/conversions.py](ivy/data_classes/array/conversions.py)
- [ivy/functional/backends/jax/module.py](ivy/functional/backends/jax/module.py)
- [ivy/functional/backends/mxnet/module.py](ivy/functional/backends/mxnet/module.py)
- [ivy/functional/backends/numpy/module.py](ivy/functional/backends/numpy/module.py)
- [ivy/functional/backends/paddle/module.py](ivy/functional/backends/paddle/module.py)
- [ivy/functional/backends/tensorflow/module.py](ivy/functional/backends/tensorflow/module.py)
- [ivy/functional/frontends/jax/numpy/fft.py](ivy/functional/frontends/jax/numpy/fft.py)
- [ivy/functional/frontends/torch/nn/modules/module.py](ivy/functional/frontends/torch/nn/modules/module.py)
- [ivy/stateful/__init__.py](ivy/stateful/__init__.py)
- [ivy/stateful/activations.py](ivy/stateful/activations.py)
- [ivy/stateful/converters.py](ivy/stateful/converters.py)
- [ivy/stateful/helpers.py](ivy/stateful/helpers.py)
- [ivy/stateful/initializers.py](ivy/stateful/initializers.py)
- [ivy/stateful/layers.py](ivy/stateful/layers.py)
- [ivy/stateful/losses.py](ivy/stateful/losses.py)
- [ivy/stateful/module.py](ivy/stateful/module.py)
- [ivy/stateful/norms.py](ivy/stateful/norms.py)
- [ivy/stateful/optimizers.py](ivy/stateful/optimizers.py)
- [ivy/stateful/sequential.py](ivy/stateful/sequential.py)
- [ivy/stateful/utilities.py](ivy/stateful/utilities.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_fft.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_fft.py)
- [ivy_tests/test_ivy/test_stateful/test_activations.py](ivy_tests/test_ivy/test_stateful/test_activations.py)
- [ivy_tests/test_ivy/test_stateful/test_converters.py](ivy_tests/test_ivy/test_stateful/test_converters.py)
- [ivy_tests/test_ivy/test_stateful/test_initializers.py](ivy_tests/test_ivy/test_stateful/test_initializers.py)
- [ivy_tests/test_ivy/test_stateful/test_layers.py](ivy_tests/test_ivy/test_stateful/test_layers.py)
- [ivy_tests/test_ivy/test_stateful/test_losses.py](ivy_tests/test_ivy/test_stateful/test_losses.py)
- [ivy_tests/test_ivy/test_stateful/test_modules.py](ivy_tests/test_ivy/test_stateful/test_modules.py)
- [ivy_tests/test_ivy/test_stateful/test_norms.py](ivy_tests/test_ivy/test_stateful/test_norms.py)
- [ivy_tests/test_ivy/test_stateful/test_optimizers.py](ivy_tests/test_ivy/test_stateful/test_optimizers.py)
- [ivy_tests/test_ivy/test_stateful/test_sequential.py](ivy_tests/test_ivy/test_stateful/test_sequential.py)

</details>



Ivy provides a robust suite of tools for converting stateful neural network modules between different ML frameworks (PyTorch, TensorFlow/Keras, JAX/Flax) and Ivy's own `ivy.Module`. This system ensures that not only the functional logic is preserved but also the state (weights and buffers) is correctly mapped and synchronized across framework boundaries.

## 1. Module Conversion Logic

The primary entry point for module conversion is `ivy.to_ivy_module` [ivy/stateful/converters.py:15-61](), which dispatches to backend-specific implementations via `current_backend().to_ivy_module` [ivy/stateful/converters.py:53-61]().

### ModuleConverters Class
The `ModuleConverters` class [ivy/stateful/converters.py:64-210]() provides static methods to wrap native modules into Ivy:

*   **`from_flax_module`**: Converts a Flax module to an Ivy module. It handles both class-based and instance-based conversion, using `flax.linen.Module` and JAX's RNG system [ivy/stateful/converters.py:160-204]().
*   **`from_haiku_module`**: Wraps Haiku modules using `hk.transform` to manage JAX-based state [ivy/stateful/converters.py:67-157]().
*   **`from_torch_module`**: (Referenced in [ivy/stateful/module.py:16]()) converts `torch.nn.Module` instances, ensuring that PyTorch parameters and buffers are correctly identified and mapped to `ivy.Container` structures.

### Data Flow: Native to Ivy
The conversion process typically involves:
1.  **Variable Discovery**: Identifying parameters and buffers in the native module.
2.  **State Mapping**: Mapping native state to an `ivy.Container`.
3.  **Forward Wrapping**: Wrapping the native `forward` or `__call__` method to accept Ivy arrays and return Ivy arrays.

| Function | Source Framework | Target Framework | Key File |
| :--- | :--- | :--- | :--- |
| `to_ivy_module` | Any Native | `ivy.Module` | [ivy/stateful/converters.py]() |
| `from_flax_module` | JAX/Flax | `ivy.Module` | [ivy/stateful/converters.py]() |
| `from_torch_module` | PyTorch | `ivy.Module` | [ivy/stateful/module.py]() |

**Sources:** [ivy/stateful/converters.py:15-210](), [ivy/stateful/module.py:16-39]()

---

## 2. Weight Transposition & Synchronization

Frameworks often use different conventions for weight shapes (e.g., PyTorch uses `(out_channels, in_channels)` for Linear layers, while JAX/TF use `(in_channels, out_channels)`).

### Weight Transposition Functions
Ivy provides utilities to handle these discrepancies:
*   **`transpose_weights_pt_to_tf_jax`**: Converts PyTorch weights to TF/JAX format. It specifically handles `Conv` (1D, 2D, 3D), `DepthwiseConv`, and `Linear` layers [ivy/stateful/utilities.py:65-97]().
*   **`transpose_weights_tf_jax_to_pt`**: Performs the inverse operation, mapping TF/JAX weights back to PyTorch's layout [ivy/stateful/utilities.py:100-132]().

### Model Synchronization
The function `_sync_models_torch_and_jax` [ivy/stateful/utilities.py:134-200]() synchronizes parameters between a PyTorch model and a converted Flax model. It performs name mapping (e.g., PyTorch `weight` to Flax `kernel`) and updates the underlying `flax.nnx.Variable` values [ivy/stateful/utilities.py:148-194]().

**Sources:** [ivy/stateful/utilities.py:65-200]()

---

## 3. Backend-Specific Module Implementations

Ivy leverages backend-specific logic to integrate with the native module systems of JAX and TensorFlow.

### JAX/Flax Integration
In `ivy/functional/backends/jax/module.py`, Ivy implements PyTree registration for custom nodes to allow JAX's `jit` and `grad` to work seamlessly with Ivy structures [ivy/functional/backends/jax/module.py:103-117](). It uses `TreeSpec` [ivy/functional/backends/jax/module.py:134-167]() to track the structure of modules during flattening and unflattening.

### TensorFlow/Keras Integration
The TensorFlow backend [ivy/functional/backends/tensorflow/module.py]() integrates with Keras 2 and Keras 3. It handles `KerasVariable` [ivy/functional/backends/tensorflow/module.py:34-38]() and utilizes `tensorflow.python.util.nest` for PyTree-like operations [ivy/functional/backends/tensorflow/module.py:8]().

**Sources:** [ivy/functional/backends/jax/module.py:1-200](), [ivy/functional/backends/tensorflow/module.py:1-210]()

---

## 4. The torch.nn.Module Frontend

Ivy provides a `torch.nn.Module` compatibility layer [ivy/functional/frontends/torch/nn/modules/module.py:15-210](). This allows PyTorch code to run on any Ivy backend.

### Implementation Details
*   **Inheritance**: The frontend `Module` inherits from `ivy.Module` [ivy/functional/frontends/torch/nn/modules/module.py:15]().
*   **Attribute Mapping**: It uses `_attr_mapping` to link PyTorch's `_parameters` to Ivy's `v` and `_modules` to `module_dict` [ivy/functional/frontends/torch/nn/modules/module.py:32-34]().
*   **Variable Creation**: `_create_variables` scans the `__dict__` for `Parameter` objects to populate the Ivy container [ivy/functional/frontends/torch/nn/modules/module.py:36-70]().
*   **Submodule Management**: Methods like `add_module` [ivy/functional/frontends/torch/nn/modules/module.py:117-131]() and `get_submodule` [ivy/functional/frontends/torch/nn/modules/module.py:168-186]() replicate PyTorch's API while updating Ivy's internal `module_dict`.

### System Association Diagram: PyTorch Frontend to Ivy Core

```mermaid
graph TD
    subgraph "PyTorch Frontend Space"
        PT_MOD["torch.nn.Module"]
        PT_PARAM["torch.nn.Parameter"]
        ADD_MOD["add_module()"]
    end

    subgraph "Ivy Core Space"
        IVY_MOD["ivy.Module"]
        IVY_CONT["ivy.Container (self.v)"]
        IVY_DICT["self.module_dict"]
    end

    PT_MOD -- "inherits from" --> IVY_MOD
    PT_PARAM -- "stored in" --> IVY_CONT
    ADD_MOD -- "updates" --> IVY_DICT
    PT_MOD -- "_create_variables()" --> IVY_CONT
```

**Sources:** [ivy/functional/frontends/torch/nn/modules/module.py:15-200](), [ivy/stateful/module.py:39-100]()

---

## 5. Conversion Data Flow

The following diagram illustrates the flow of data when a native PyTorch module is converted and synchronized across backends.

### Conversion and Sync Flow

```mermaid
sequenceDiagram
    participant User
    participant Conv as to_ivy_module
    participant IVY as ivy.Module
    participant Util as weight_transposition

    User->>Conv: to_ivy_module(torch_model)
    Conv->>IVY: __init__(v=torch_params)
    IVY->>IVY: _create_variables()
    Note over IVY: State stored in ivy.Container
    
    User->>Util: transpose_weights_pt_to_tf_jax(layer, params)
    Util->>Util: np.transpose(params, axes)
    Util-->>User: Transposed Weights
    
    User->>IVY: sync_models_torch_and_jax(pt_model, flax_model)
    IVY->>IVY: _pt_name_to_flax_name()
    IVY->>IVY: _maybe_update_flax_layer_weights()
```

**Sources:** [ivy/stateful/converters.py:15-61](), [ivy/stateful/utilities.py:65-150](), [ivy/stateful/module.py:42-150]()

---

# Page: Graph Tracer

# Graph Tracer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/stateful/activations.py](ivy/stateful/activations.py)
- [ivy/stateful/helpers.py](ivy/stateful/helpers.py)
- [ivy/stateful/initializers.py](ivy/stateful/initializers.py)
- [ivy/stateful/layers.py](ivy/stateful/layers.py)
- [ivy/stateful/module.py](ivy/stateful/module.py)
- [ivy/stateful/norms.py](ivy/stateful/norms.py)
- [ivy/stateful/optimizers.py](ivy/stateful/optimizers.py)
- [ivy/stateful/sequential.py](ivy/stateful/sequential.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_stateful/test_activations.py](ivy_tests/test_ivy/test_stateful/test_activations.py)
- [ivy_tests/test_ivy/test_stateful/test_initializers.py](ivy_tests/test_ivy/test_stateful/test_initializers.py)
- [ivy_tests/test_ivy/test_stateful/test_layers.py](ivy_tests/test_ivy/test_stateful/test_layers.py)
- [ivy_tests/test_ivy/test_stateful/test_modules.py](ivy_tests/test_ivy/test_stateful/test_modules.py)
- [ivy_tests/test_ivy/test_stateful/test_norms.py](ivy_tests/test_ivy/test_stateful/test_norms.py)
- [ivy_tests/test_ivy/test_stateful/test_optimizers.py](ivy_tests/test_ivy/test_stateful/test_optimizers.py)
- [ivy_tests/test_ivy/test_stateful/test_sequential.py](ivy_tests/test_ivy/test_stateful/test_sequential.py)
- [pyproject.toml](pyproject.toml)

</details>



The Ivy Graph Tracer is a sophisticated subsystem designed to capture arbitrary Python code and framework-specific operations into a unified Directed Acyclic Graph (DAG). This process, initiated via `ivy.trace_graph`, allows Ivy to convert dynamic Python execution into a structured format suitable for optimization, serialization, and cross-framework transpilation.

## Overview of ivy.trace_graph

The primary entry point for tracing is `ivy.trace_graph`, which orchestrates a four-stage pipeline to transform a function or `ivy.Module` into a `Graph` object. This utility is critical for Ivy's ability to act as a transpiler, as it provides a clean Intermediate Representation (IR) of the logic being executed.

### The Tracing Pipeline

The tracing process follows a structured sequence:
1.  **Setup**: Initializing the tracing environment and preparing the input arguments.
2.  **Wrapping**: Monkey-patching functions and operators to log their execution.
3.  **Tracing**: Executing the code with `tracked_var_proxy` objects that record every operation performed on them.
4.  **Graph Construction**: Compiling the recorded operations into a `Graph` or `LazyGraph`.

For a deep dive into the entry point and the four stages, see [Tracing Pipeline & Graph Construction](#6.1).

### Key Components

| Component | Role | Source |
| :--- | :--- | :--- |
| `Graph` | The core data structure representing the traced DAG. | [ivy/utils/exceptions.py:61-61]() |
| `ivy.Module.trace_graph` | Method to trace stateful modules, capturing both logic and variables. | [ivy/stateful/module.py:105-107]() |
| `tracked_var_proxy` | A proxy object that intercepts operations to build the graph nodes. | (Details in [Special Ops, Control Flow & Graph Optimization](#6.2)) |
| `LazyGraph` | A graph that defers construction until the first execution, often used for dynamic shapes. | (Details in [Tracing Pipeline & Graph Construction](#6.1)) |

**Tracer Component Relationships**
```mermaid
graph TD
    Entry["ivy.trace_graph()"] --> Setup["Stage 1: Setup"]
    Setup --> Wrapping["Stage 2: Wrapping (wrapping.py)"]
    Wrapping --> Execution["Stage 3: Tracing (tracked_var_proxy)"]
    Execution --> Construction["Stage 4: Graph Construction (graph.py)"]
    Construction --> Output["Graph / LazyGraph Object"]

    subgraph "Stateful Tracing"
    Module["ivy.Module"] -- calls --> Entry
    end
```
Sources: [ivy/stateful/module.py:105-107](), [ivy/utils/exceptions.py:61-61]()

---

## Tracing and Stateful Modules

Stateful tracing is a core feature of the `ivy.Module` class. When a module is traced, Ivy ensures that internal variables (weights) and buffers are correctly represented as constants or inputs within the graph.

*   **Variable Discovery**: The tracer uses `_find_variables` to identify `ivy.Array` objects within the module's attributes [ivy/stateful/module.py:114-149]().
*   **Buffer Handling**: Non-trainable state is managed via `register_buffer` and stored in `self._buffers` [ivy/stateful/module.py:101-101]().

For details on how modules interact with the tracer, see [Tracing Pipeline & Graph Construction](#6.1).

---

## Special Operations and Control Flow

Tracing standard functional code is straightforward, but Python-native control flow (like `if` statements or `for` loops) and special built-in functions require specific handling.

*   **Control Flow**: Ivy uses experimental control flow operators to ensure that logical branches are preserved in the graph rather than being "baked in" based on the tracing-time values.
*   **Special Ops**: Helpers for operations like `len()`, `min()`, and `max()` are used to ensure these Python built-ins are recorded as nodes in the DAG.
*   **Graph Optimization**: Once a graph is constructed, the `graph_optimizer` can be applied to fuse operations or remove redundant nodes.

For details, see [Special Ops, Control Flow & Graph Optimization](#6.2).

**Code Entity Mapping: Tracing Infrastructure**
```mermaid
graph LR
    subgraph "Tracing Entry"
        Tracer["tracer.py"]
    end

    subgraph "Core Logic"
        Wrapping["wrapping.py"]
        Proxy["tracked_var_proxy"]
        CF["control_flow_experimental.py"]
    end

    subgraph "Output IR"
        G["graph.py: Graph"]
        LG["graph.py: LazyGraph"]
    end

    Tracer --> Wrapping
    Wrapping --> Proxy
    Proxy --> CF
    CF --> G
    G -.-> LG
```
Sources: [ivy/stateful/module.py:105-107](), [ivy/utils/exceptions.py:61-61]()

---

## Sub-Sections

### 6.1 [Tracing Pipeline & Graph Construction](#6.1)
Deep dive into `tracer.py`, `wrapping.py`, and the `Graph` classes. Covers how Ivy monkey-patches the backend to intercept calls and how `LazyGraph` handles dynamic inputs.

### 6.2 [Special Ops, Control Flow & Graph Optimization](#6.2)
Covers the complexities of tracing: handling Python built-ins, experimental control flow support, and the post-tracing optimization passes that clean up the generated DAG.

---

# Page: Tracing Pipeline & Graph Construction

# Tracing Pipeline & Graph Construction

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



The tracing pipeline is the mechanism by which Ivy converts arbitrary Python code, frontend framework code, or stateful `ivy.Module` instances into a framework-agnostic Directed Acyclic Graph (DAG). This process is central to Ivy's ability to optimize execution and perform source-to-source transpilation.

## Overview of the Tracing Pipeline

Tracing in Ivy is a multi-stage process that moves from high-level Python execution to a structured representation of operations. The entry point for this process is typically `ivy.trace_graph` or the `trace_graph` method within an `ivy.Module` [ivy/functional/frontends/torch/nn/modules/module.py:22-30]().

The pipeline consists of four primary stages:
1.  **Setup & Configuration**: Initializing the tracing context and global properties.
2.  **Function Wrapping & Monkey Patching**: Intercepting calls to backend and frontend functions to log them into the graph.
3.  **Execution & Logging**: Running the code with "tracked" proxies that record every operation.
4.  **Graph Construction**: Compiling the logged operations into a `Graph` or `LazyGraph` object.

### Bridge: From Code Entities to Graph Logic

The following diagram maps the logical flow of tracing to the specific code entities responsible for each phase.

**Tracing Architecture Map**
```mermaid
graph TD
    subgraph "Execution Space"
        A["trace_graph()"] -- calls --> B["_wrap_function_for_op_logging"]
        B -- patches --> C["ivy.functional.backends"]
        D["User Code / Module"] -- executes --> E["TrackedVarProxy"]
    end

    subgraph "State Management"
        E -- logs to --> F["globals.py / _trace_stack"]
        F -- references --> G["param.py / Parameter"]
    end

    subgraph "Graph Space"
        F -- builds --> H["graph.py / Graph"]
        H -- contains --> I["SubGraph"]
        H -- optionally --> J["LazyGraph"]
    end

    [ivy/utils/backend/handler.py:211-213] --> B
    [ivy/stateful/module.py:15-20] --> D
    [ivy/utils/exceptions.py:61-61] --> H
```
**Sources:** [ivy/utils/backend/handler.py:211-213](), [ivy/stateful/module.py:15-20](), [ivy/utils/exceptions.py:61-61]()

---

## Stage 1 & 2: Wrapping and Monkey Patching

To capture operations, Ivy must intercept calls to the underlying functional API. This is handled by `wrapping.py` and the backend handler. When a backend is set via `set_backend`, Ivy iterates through the `ivy_original_dict` and wraps functions using `_wrap_function` [ivy/utils/backend/handler.py:202-213]().

### Function Interception
The `_wrap_function` utility applies a chain of decorators (defined in `ivy.func_wrapper`) that handle:
*   **Nestable Arguments**: Allowing `ivy.Container` to be passed to functions [ivy/functional/ivy/elementwise.py:107-107]().
*   **Array Conversions**: Converting `ivy.Array` to native arrays for the backend and back again [ivy/functional/ivy/elementwise.py:105-105]().
*   **Out Arguments**: Handling the `out` parameter common in NumPy/PyTorch [ivy/functional/ivy/elementwise.py:106-106]().

During tracing, an additional layer of wrapping is applied to log the function name, arguments, and keyword arguments into the current active trace stack found in `globals.py`.

**Sources:** [ivy/utils/backend/handler.py:195-225](), [ivy/functional/ivy/elementwise.py:104-168]()

---

## Stage 3: Execution and Tracked Proxies

When the code executes, inputs are wrapped in `TrackedVarProxy` objects. These proxies override magic methods (e.g., `__add__`, `__getitem__`) to ensure that even standard Python operators are captured in the graph.

### Module Variable Discovery
For stateful modules, Ivy uses `_find_variables` to identify parameters and buffers [ivy/functional/frontends/torch/nn/modules/module.py:36-70](). This is critical for ensuring that weights are represented as constant or trainable nodes in the graph rather than being re-traced as new constants every time.

**Sources:** [ivy/functional/frontends/torch/nn/modules/module.py:36-70](), [ivy/stateful/converters.py:15-61]()

---

## Stage 4: Graph Construction (`graph.py`)

Once execution finishes, the recorded operations are organized into a `Graph` object.

### Key Classes
*   **`Graph`**: The primary container for the DAG. It stores nodes (operations) and edges (data flow).
*   **`LazyGraph`**: Used when the graph structure might depend on input shapes or types that are only known at runtime.
*   **`SubGraph`**: Represents nested structures, such as the body of a loop or a conditional branch.

### Data Flow to Graph Node
The following diagram illustrates how a simple addition in code is transformed into a Graph entity.

**Operation to Graph Node Transformation**
```mermaid
sequenceDiagram
    participant U as User Code (x + y)
    participant P as TrackedVarProxy
    participant S as Trace Stack (globals.py)
    participant G as Graph Object

    U->>P: Call __add__(y)
    P->>S: Record Op: "ivy.add", args=(x, y)
    S->>S: Generate Unique ID for Result
    P-->>U: Return new Proxy(id)
    Note over U,P: Execution Finishes
    S->>G: build_nodes()
    G->>G: Add Node(op="add", inputs=[id_x, id_y], output=id_res)
```
**Sources:** [ivy/utils/exceptions.py:61-90](), [ivy/data_classes/array/conversions.py:152-182]()

---

## Weight Transposition and Synchronization

When tracing across frameworks (e.g., tracing a PyTorch model to run on a JAX backend), weight formats must be aligned. Ivy provides utilities in `ivy/stateful/utilities.py` to handle these transformations:

*   **`transpose_weights_pt_to_tf_jax`**: Converts PyTorch's `(out_channels, in_channels, ...)` convolution weights to the `(..., in_channels, out_channels)` format used by TensorFlow and JAX [ivy/stateful/utilities.py:65-97]().
*   **`_sync_models_torch_and_jax`**: Ensures that the parameters in a translated Flax model match the current state of the original PyTorch model [ivy/stateful/utilities.py:134-166]().

| Feature | PyTorch Format | JAX/TF Format |
| :--- | :--- | :--- |
| **Linear/Dense** | `(out, in)` | `(in, out)` |
| **Conv2D** | `(out, in, h, w)` | `(h, w, in, out)` |
| **BatchNorm** | `weight` (scale) | `scale` |

**Sources:** [ivy/stateful/utilities.py:65-97](), [ivy/stateful/utilities.py:100-132](), [ivy/stateful/utilities.py:148-165]()

---

## Summary of Key Functions

| Function/Class | File | Description |
| :--- | :--- | :--- |
| `set_backend` | [ivy/utils/backend/handler.py:195]() | Triggers the wrapping of backend functions for the unified API. |
| `to_ivy_module` | [ivy/stateful/converters.py:15]() | Entry point for converting native framework modules to Ivy modules. |
| `_align_source` | [ivy/utils/exceptions.py:59]() | Aligns traced operations with original source code lines for debugging. |
| `_to_native` | [ivy/data_classes/array/conversions.py:119]() | Unwraps `ivy.Array` to native backend tensors for execution. |
| `_pt_name_to_flax_name` | [ivy/stateful/utilities.py:148]() | Maps parameter names (e.g., `weight` to `kernel`) during cross-framework sync. |

**Sources:** [ivy/utils/backend/handler.py:195-227](), [ivy/stateful/converters.py:15-61](), [ivy/utils/exceptions.py:59-96](), [ivy/data_classes/array/conversions.py:119-133](), [ivy/stateful/utilities.py:148-166]()

---

# Page: Special Ops, Control Flow & Graph Optimization

# Special Ops, Control Flow & Graph Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/functional/backends/jax/control_flow_ops.py](ivy/functional/backends/jax/control_flow_ops.py)
- [ivy/functional/backends/numpy/control_flow_ops.py](ivy/functional/backends/numpy/control_flow_ops.py)
- [ivy/functional/backends/paddle/control_flow_ops.py](ivy/functional/backends/paddle/control_flow_ops.py)
- [ivy/functional/backends/tensorflow/control_flow_ops.py](ivy/functional/backends/tensorflow/control_flow_ops.py)
- [ivy/functional/backends/torch/control_flow_ops.py](ivy/functional/backends/torch/control_flow_ops.py)
- [ivy/functional/frontends/torch/utilities.py](ivy/functional/frontends/torch/utilities.py)
- [ivy/functional/ivy/control_flow_ops.py](ivy/functional/ivy/control_flow_ops.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_utilities.py](ivy_tests/test_ivy/test_frontends/test_torch/test_utilities.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [pyproject.toml](pyproject.toml)

</details>



This section covers the specialized operational components of Ivy that facilitate advanced computation patterns, framework-agnostic control flow, and the optimization of traced computational graphs. These systems bridge the gap between high-level Python logic and low-level, backend-optimized execution.

## Control Flow Operations

Ivy provides a unified interface for control flow that allows conditional logic and loops to be traced and executed across different backends (PyTorch, JAX, TensorFlow, etc.). These operations are defined in `ivy/functional/ivy/control_flow_ops.py` and dispatched to backend-specific implementations to ensure compatibility with framework-specific compilers like JAX's `lax` or TensorFlow's graph mode.

### Key Control Flow Functions

| Function | Purpose | Implementation Details |
| :--- | :--- | :--- |
| `if_else` | Functional conditional | Dispatches to `current_backend().if_else`. Uses `jax.lax.cond` in JAX [ivy/functional/backends/jax/control_flow_ops.py:4-9]() and native Python logic or graph ops in others. |
| `while_loop` | Functional loop | Repeatedly executes `body_fn` while `test_fn` is True. Dispatches to `current_backend().while_loop` [ivy/functional/ivy/control_flow_ops.py:64-113](). |
| `for_loop` | Iterable loop | A wrapper around `while_loop` that handles iterators and state updates via a dictionary-to-tuple conversion mechanism [ivy/functional/ivy/control_flow_ops.py:116-173](). |
| `try_except` | Error handling | Provides a functional wrapper for try-except blocks [ivy/functional/ivy/control_flow_ops.py:176-184](). |

### Control Flow Data Flow
The following diagram illustrates how a high-level `if_else` call travels through the Ivy functional API to a specific backend.

**Control Flow Dispatch Path**
```mermaid
graph TD
    User["User Code"] -- calls --> ivy_if_else["ivy.if_else (control_flow_ops.py)"]
    ivy_if_else -- "to_native_arrays_and_back" --> Wrapper["Decorator Wrapper"]
    Wrapper -- "current_backend()" --> Dispatcher["Backend Dispatcher"]
    Dispatcher -- "jax" --> JAX_if["jax.control_flow_ops.if_else"]
    Dispatcher -- "torch" --> Torch_if["torch.control_flow_ops.if_else"]
    JAX_if -- "calls" --> lax_cond["jax.lax.cond"]
```
Sources: [ivy/functional/ivy/control_flow_ops.py:10-61](), [ivy/functional/backends/jax/control_flow_ops.py:4-9]().

## Backend Handler & Local Importer

The `Backend Handler` is the core mechanism for managing the active framework context. It utilizes a `backend_stack` to allow temporary backend switching via `ContextManager` [ivy/utils/backend/handler.py:20-37]().

### LocalIvyImporter & AST Transformation
To support graph optimization and isolated execution, Ivy uses `LocalIvyImporter` to intercept the Python import system. This allows Ivy to "impersonate" modules and apply AST transformations during import.

*   **`LocalIvyImporter`**: Inserts a custom `finder` into `sys.meta_path` to handle local Ivy instances [ivy/utils/_importlib.py:20-36]().
*   **`ImportTransformer`**: An `ast.NodeTransformer` that rewrites `import` and `import from` statements to use Ivy's internal `_absolute_import` and `_from_import` helpers [ivy/utils/backend/ast_helpers.py:176-222]().

**System-to-Code Mapping: Import Interception**
```mermaid
graph LR
    subgraph "Python Import Space"
        PY_IMP["import ivy.functional..."]
    end

    subgraph "Ivy Code Entities"
        LI_IMP["LocalIvyImporter (ivy/utils/_importlib.py)"]
        AST_H["ast_helpers.ImportTransformer (ivy/utils/backend/ast_helpers.py)"]
        ABS_IMP["_absolute_import (ivy/utils/_importlib.py)"]
    end

    PY_IMP --> LI_IMP
    LI_IMP --> AST_H
    AST_H -- "rewrites to" --> ABS_IMP
```
Sources: [ivy/utils/_importlib.py:20-130](), [ivy/utils/backend/ast_helpers.py:176-222]().

## Exception Handling & Stack Trace Alignment

Ivy provides a sophisticated exception handling system designed to clean up stack traces, especially when dealing with transpiled code or deep decorator chains.

*   **`_remove_so_log`**: Extracts and filters stack traces to remove Cython (`.pyx`) or internal string-compiled frames [ivy/utils/exceptions.py:15-56]().
*   **`_align_source`**: Attempts to map errors in transpiled/compiled code back to the original source file by analyzing the `Graph` object and using `CallVisitor` to inspect the AST [ivy/utils/exceptions.py:59-96]().
*   **Trace Modes**: Users can set `ivy.exception_trace_mode` to "ivy" or "frontend" to filter the visibility of stack frames [ivy/utils/exceptions.py:170-199]().

Sources: [ivy/utils/exceptions.py:15-220]().

## Graph Optimization & Visualization

When `ivy.trace_graph` is called, the tracer extracts a computational graph. This graph is subject to several optimization and utility passes:

1.  **Graph Optimizer**: (Conceptualized in `graph_optimizer`) Analyzes the DAG to fuse operations or remove redundant computations.
2.  **Source Gen**: Generates framework-specific source code from the traced graph, which is saved in `ivy_transpiled_outputs/` [docs/overview/design/ivy_as_a_transpiler.rst:55-57]().
3.  **Tracked Variable Proxy**: During tracing, `tracked_var_proxy` objects are used to record operations performed on tensors, which are later converted into `Node` entities in the `Graph` [docs/overview/design/ivy_as_a_transpiler.rst:62-68]().

### Tracing Logic Mapping
The tracer converts Python function calls into a static representation.

**System-to-Code Mapping: Tracing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Process"
        Trace["Trace Function"]
        Log["Log Operation"]
        Build["Build DAG"]
    end

    subgraph "Code Entity Space"
        TG["ivy.trace_graph (tracer.py)"]
        TVP["tracked_var_proxy (param.py)"]
        GR["Graph (graph.py)"]
        WF["_wrap_function_for_op_logging (wrapping.py)"]
    end

    Trace --> TG
    TG -- "uses" --> WF
    WF -- "creates" --> TVP
    TVP -- "populates" --> GR
    Log --> WF
    Build --> GR
```
Sources: [docs/overview/design/ivy_as_a_transpiler.rst:59-106](), [ivy/utils/backend/handler.py:211-213]().

## Utility Subsystems

### Profiler
Ivy includes a profiling utility in `ivy/utils/profiler.py` to measure execution time and resource usage across different backend implementations.

### Einsum Parser
The `ivy/utils/einsum_parser.py` provides helpers to parse Einstein summation strings, ensuring that complex contractions can be decomposed into standard matrix operations supported by all backends.

### Dynamic Import
`ivy/utils/dynamic_import.py` provides the `ivy_import` mechanism, which allows Ivy to lazily load frontends and backends only when they are required, reducing the initial memory footprint.

Sources: [ivy/utils/profiler.py](), [ivy/utils/einsum_parser.py](), [ivy/utils/dynamic_import.py]().

---

# Page: Source-to-Source Transpiler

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

# Page: AST Transformation Pipeline

# AST Transformation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/decorator_utils.py](ivy/utils/decorator_utils.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [pyproject.toml](pyproject.toml)

</details>



The **AST Transformation Pipeline** is the core engine of Ivy's source-to-source transpiler. It leverages Python's Abstract Syntax Tree (AST) to convert code between frameworks by rewriting the source code at a structural level. This process ensures that high-level constructs, framework-specific decorators, and native method calls are correctly mapped to their Ivy or target-framework equivalents while maintaining the original logic's semantic integrity [docs/overview/design/ivy_as_a_transpiler.rst:22-25]().

## Pipeline Overview

The transpilation process follows a multi-stage transformation pattern. The `Translator` orchestrates a series of specialized transformers that inherit from a `base_transformer` pattern. These transformers traverse the AST, identifying nodes that require modification—such as function calls, class definitions, or attribute accesses—and replacing them with the appropriate target nodes.

### Data Flow and Transformation Sequence

The pipeline typically processes source code through the following conceptual stages:

1.  **Canonicalization**: Normalizing the source AST to a standard form (e.g., resolving relative imports, expanding keyword arguments).
2.  **Frontend IR Mapping**: Identifying framework-specific calls (e.g., `torch.add`) and mapping them to Ivy's frontend compatibility layer.
3.  **Structural Refactoring**: Handling complex Python constructs like closures, decorators, and global variable references.
4.  **Target Generation**: Converting the intermediate Ivy-based AST into the final target framework code (e.g., TensorFlow or JAX).

### System Entity Map

The following diagram maps the logical transformation steps to the specific code entities responsible for executing them.

**Diagram: AST Transformation Flow**
```mermaid
graph TD
    subgraph "Source Space"
        A["Original Source Code"] --> B["ast.parse"]
    end

    subgraph "Transformation Pipeline (transformers/)"
        B --> C["canonicalize_transformer"]
        C --> D["annotation_transformer"]
        D --> E["method_transformer"]
        E --> F["rename_transformer"]
        F --> G["inplace_update_transformer"]
        G --> H["closure_transformer"]
        H --> I["decorator_transformer"]
    end

    subgraph "Target Generation"
        I --> J["ast.unparse"]
        J --> K["Transpiled Output"]
    end

    style C fill:none,stroke-dasharray: 5 5
    style I fill:none,stroke-dasharray: 5 5
```
**Sources:** [docs/overview/design/ivy_as_a_transpiler.rst:44-58](), [ivy/utils/backend/ast_helpers.py:176-180]()

---

## Key Transformers

### Base Transformer Pattern
All specialized transformers extend a base class (often utilizing `ast.NodeTransformer`) that provides utility methods for node replacement and recursive traversal. This ensures a consistent interface for the `Translator` to apply multiple passes over the same AST [ivy/utils/backend/ast_helpers.py:176-181]().

### Canonicalize Transformer
Responsible for resolving ambiguity in the source code. It handles:
*   **Import Resolution**: Converting relative imports to absolute imports using `ImportTransformer` [ivy/utils/backend/ast_helpers.py:187-194]().
*   **Argument Normalization**: Ensuring function calls follow a predictable pattern for easier matching in subsequent stages.

### Method and Rename Transformers
These are critical for framework interoperability. 
*   **Rename Transformer**: Maps function names from the source framework to Ivy (e.g., `torch.cat` to `ivy.concat`) [docs/overview/design/building_blocks.rst:56-64]().
*   **Method Transformer**: Handles the conversion of native tensor methods (e.g., `x.add(y)`) into functional calls or Ivy-wrapped method calls, often utilizing `handle_methods` logic [ivy/utils/decorator_utils.py:171-199]().

### Inplace Update Transformer
ML frameworks handle in-place operations differently (e.g., PyTorch's `add_` vs. JAX's immutable arrays). This transformer identifies in-place patterns and replaces them with Ivy’s `handle_out_argument` pattern or explicit assignments to ensure compatibility across backends [docs/overview/design/building_blocks.rst:69-70]().

### Import and Global Management
The `ImportTransformer` specifically manages how the transpiled code interacts with the Ivy ecosystem. It can "impersonate" imports to redirect standard library or framework calls to Ivy's backend-aware versions [ivy/utils/backend/ast_helpers.py:196-222]().

**Diagram: Import Impersonation Logic**
```mermaid
sequenceDiagram
    participant T as ImportTransformer
    participant H as ast_helpers
    participant M as ast.Module

    T->>H: visit_Import / visit_ImportFrom
    H->>H: _parse_absolute_fromimport()
    Note right of H: Redirects local imports to Ivy utils
    H->>T: Returns modified AST node
    T->>M: impersonate_import(tree, local_ivy_id)
    M->>M: Insert ivy.utils._importlib calls
```
**Sources:** [ivy/utils/backend/ast_helpers.py:42-63](), [ivy/utils/backend/ast_helpers.py:196-222]()

---

## Advanced Structural Transformers

| Transformer | Role | Key Function/Class |
|:---|:---|:---|
| **Decorator Transformer** | Handles framework-specific decorators (e.g., `@tf.function`, `@torch.no_grad`) and replaces them with Ivy equivalents. | `decorator_transformer` |
| **Closure Transformer** | Detects and refactors Python closures that capture variables that might need to be tracked as Ivy constants or parameters. | `closure_transformer` |
| **Globals Transformer** | Manages references to global variables, ensuring they are correctly scoped in the transpiled module. | `globals_transformer` |
| **Native Layers Transformer** | Specifically targets high-level module definitions (like `torch.nn.Linear`) to map them to `ivy.Module` or target native layers. | `native_layers_transformer` |

**Sources:** [docs/overview/design/ivy_as_a_transpiler.rst:35-42](), [ivy/utils/decorator_utils.py:10-26]()

## Exception Handling and Alignment
During transformation, the pipeline uses `_align_source` to ensure that if an error occurs in the transpiled code, the stack trace can be mapped back to the original source line. This involves using a `CallVisitor` to track the relationship between the original AST and the generated code [ivy/utils/exceptions.py:59-90](), [ivy/utils/decorator_utils.py:267-275]().

**Sources:** [ivy/utils/exceptions.py:15-56](), [ivy/utils/exceptions.py:99-140]()

---

# Page: Translation Configurations & Caching

# Translation Configurations & Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/commit-tests.yml](.github/workflows/commit-tests.yml)
- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)
- [.github/workflows/test-frontends.yml](.github/workflows/test-frontends.yml)
- [.github/workflows/test-transpiler.yml](.github/workflows/test-transpiler.yml)
- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/data_classes/container/__init__.py](ivy/data_classes/container/__init__.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/conftest.py](ivy_tests/conftest.py)
- [ivy_tests/test_integrations/helpers.py](ivy_tests/test_integrations/helpers.py)
- [ivy_tests/test_integrations/test_kornia.py](ivy_tests/test_integrations/test_kornia.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [pyproject.toml](pyproject.toml)
- [scripts/run_tests_from_diff.py](scripts/run_tests_from_diff.py)
- [scripts/shell/run_integration_tests.sh](scripts/shell/run_integration_tests.sh)
- [scripts/shell/run_transpiler_tests.sh](scripts/shell/run_transpiler_tests.sh)

</details>



The Ivy Transpiler relies on a structured orchestration layer to manage the conversion of source code between frameworks. This involves stage-specific configurations, graph caching for performance optimization, and the `Translator` class which coordinates the transformation pipeline.

## Translator Orchestration & Data Classes

The `Translator` class is the central entity that manages the lifecycle of a transpilation task. It coordinates the conversion from a source framework's Intermediate Representation (IR) to Ivy core, and finally to the target framework.

### The Translator Class
The `Translator` manages the state of the transpilation, including the source/target framework specifications and the transformation sequence [docs/overview/design/ivy_as_a_transpiler.rst:50-53](). It interfaces with the `ivy.trace_graph` utility to extract computational graphs from functional APIs [docs/overview/design/ivy_as_a_transpiler.rst:62-65]().

### Configuration Containers
Orchestration is handled via specific containers that manage the available translators and their respective configurations:
*   **`translators_container`**: Stores active `Translator` instances and manages their lifecycle.
*   **`configurations_container`**: Holds stage-specific settings that dictate how AST transformers (like `canonicalize_transformer` or `rename_transformer`) behave during different phases of the pipeline.

### Data Flow: Source to Target
The following diagram illustrates the relationship between the `Translator` and the underlying backend handler which resolves framework-specific implementations.

**Diagram: Transpilation Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCode["Source Code (e.g. PyTorch)"]
        Config["Translation Config"]
        Result["Target Code (e.g. JAX)"]
    end

    subgraph "Code Entity Space"
        UserCode --> IvyTranspile["ivy.transpile()"]
        IvyTranspile --> TranslatorClass["class Translator"]
        TranslatorClass --> BackendHandler["ivy.utils.backend.handler.set_backend"]
        BackendHandler --> BackendStack["backend_stack (List)"]
        Config --> ConfigContainer["configurations_container"]
        TranslatorClass --> Result
    end

    style TranslatorClass stroke-width:2px
    style BackendHandler stroke-width:2px
```
**Sources:** [ivy/utils/backend/handler.py:20-37](), [docs/overview/design/ivy_as_a_transpiler.rst:25-57]()

## Translation Configurations (`configs/`)

Configurations define the rules for the AST transformation pipeline. They are organized by translation stages and targets.

| Configuration Type | Purpose | Key File Reference |
| :--- | :--- | :--- |
| **Stage-Specific** | Defines which transformers (e.g., `annotation_transformer`) are active for a specific pass. | `ivy/compiler` |
| **Backend Mappings** | Maps native framework ops to `ivy.functional.ivy` equivalents. | `ivy/functional/backends` |
| **Sub-Backend Config** | Manages version-specific overrides for specific framework releases. | `ivy/utils/backend/sub_backend_handler.py` |

### Version-Specific Configurations
Ivy handles framework versioning through dynamic name mapping. The function `fn_name_from_version_specific_fn_name` parses version strings (e.g., `_v_1p10_and_above`) to determine if a specific implementation should be used for the current environment [ivy/utils/backend/sub_backend_handler.py:37-84]().

**Sources:** [ivy/utils/backend/sub_backend_handler.py:18-36](), [ivy/utils/backend/handler.py:122-145]()

## Graph Caching Utilities (`caching/`)

To avoid redundant tracing and transformation of the same code blocks, Ivy employs a caching mechanism.

1.  **Compiled Backends Cache**: The `compiled_backends` dictionary in the backend handler stores previously resolved backend modules to speed up subsequent `set_backend` calls [ivy/utils/backend/handler.py:21-22]().
2.  **Hypothesis Example Database**: For testing transpilation integrity, Ivy uses a `DirectoryBasedExampleDatabase` to cache generated test cases, reducing CI time [ivy_tests/conftest.py:82-84]().
3.  **Local Ivy Importer**: Prevents namespace pollution during translation by isolating backend imports [ivy/utils/backend/handler.py:10-14]().

**Sources:** [ivy/utils/backend/handler.py:20-25](), [ivy_tests/conftest.py:10-15]()

## Implementation Detail: Backend Resolution

The `current_backend` function is critical for the transpiler to identify which functional API to target. It uses a priority system: `global_backend` (set via `set_backend`) > `argument's backend` (inferred from input tensors) [ivy/utils/backend/handler.py:146-160]().

**Diagram: Backend Dispatch Logic**
```mermaid
graph TD
    subgraph "Dispatch Logic"
        CB["current_backend(*args)"]
        Stack{"backend_stack empty?"}
        Infer["_determine_backend_from_args(args)"]
        GetArg["_get_backend_for_arg(module_name)"]
        
        CB --> Stack
        Stack -- "No" --> ReturnTop["Return backend_stack[-1]"]
        Stack -- "Yes" --> Infer
        Infer --> GetArg
        GetArg --> ImportMod["importlib.import_module"]
    end

    subgraph "Data Entities"
        BStack["backend_stack (handler.py:20)"]
        BDict["_backend_dict (handler.py:40)"]
    end

    ReturnTop -.-> BStack
    ImportMod -.-> BDict
```
**Sources:** [ivy/utils/backend/handler.py:182-192](), [ivy/utils/backend/handler.py:71-75]()

## Testing & Validation Pipeline

The transpiler's configurations are validated through a multi-stage CI process defined in GitHub Actions.

*   **Transformation Tests**: Validates individual AST transformers [ .github/workflows/test-transpiler.yml:12-35]().
*   **Translation Tests**: Validates the full `Translator` pipeline [ .github/workflows/test-transpiler.yml:36-59]().
*   **Integration Tests**: Uses libraries like `Kornia` to ensure complex real-world code transpiles correctly across backends (JAX, NumPy, TensorFlow) [ .github/workflows/integration-tests.yml:15-20](), [ivy_tests/test_integrations/test_kornia.py:9-23]().

**Sources:** [ .github/workflows/test-transpiler.yml:1-107](), [scripts/shell/run_integration_tests.sh:23]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/commit-tests.yml](.github/workflows/commit-tests.yml)
- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)
- [.github/workflows/test-frontends.yml](.github/workflows/test-frontends.yml)
- [.github/workflows/test-transpiler.yml](.github/workflows/test-transpiler.yml)
- [ivy/data_classes/container/__init__.py](ivy/data_classes/container/__init__.py)
- [ivy_tests/conftest.py](ivy_tests/conftest.py)
- [ivy_tests/test_integrations/helpers.py](ivy_tests/test_integrations/helpers.py)
- [ivy_tests/test_integrations/test_kornia.py](ivy_tests/test_integrations/test_kornia.py)
- [ivy_tests/test_ivy/conftest.py](ivy_tests/test_ivy/conftest.py)
- [ivy_tests/test_ivy/helpers/function_testing.py](ivy_tests/test_ivy/helpers/function_testing.py)
- [ivy_tests/test_ivy/helpers/globals.py](ivy_tests/test_ivy/helpers/globals.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py)
- [ivy_tests/test_ivy/helpers/multiprocessing.py](ivy_tests/test_ivy/helpers/multiprocessing.py)
- [ivy_tests/test_ivy/helpers/pipeline_helper.py](ivy_tests/test_ivy/helpers/pipeline_helper.py)
- [ivy_tests/test_ivy/helpers/test_parameter_flags.py](ivy_tests/test_ivy/helpers/test_parameter_flags.py)
- [ivy_tests/test_ivy/helpers/testing_helpers.py](ivy_tests/test_ivy/helpers/testing_helpers.py)
- [ivy_tests/test_ivy/test_frontends/config/base.py](ivy_tests/test_ivy/test_frontends/config/base.py)
- [scripts/run_tests_from_diff.py](scripts/run_tests_from_diff.py)
- [scripts/shell/run_integration_tests.sh](scripts/shell/run_integration_tests.sh)
- [scripts/shell/run_transpiler_tests.sh](scripts/shell/run_transpiler_tests.sh)

</details>



Ivy's testing infrastructure is designed to ensure mathematical parity across all supported backends and frontends. It relies heavily on **Property-Based Testing (PBT)** via the [Hypothesis](https://hypothesis.readthedocs.io/) library, which generates a wide range of data types, shapes, and values to stress-test every operation.

The infrastructure is split into two primary domains:
1.  **Ivy API Testing**: Validating that `ivy.functional` operations behave identically across backends (e.g., PyTorch, TensorFlow, JAX).
2.  **Frontend Parity Testing**: Validating that Ivy's frontend implementations (e.g., `ivy.functional.frontends.torch`) match the behavior of the original framework's native functions.

### Core Testing Philosophy
Instead of writing manual test cases with fixed inputs, Ivy developers define strategies that describe valid inputs. The testing pipeline then automatically:
*   Generates random (but reproducible) tensors and parameters.
*   Executes the function using a "Ground Truth" backend (usually NumPy).
*   Executes the function using the target backend.
*   Compares the results using rigorous value assertions.

### System Architecture
The following diagram illustrates how the testing helpers bridge the gap between abstract test definitions and framework-specific execution.

**Testing Infrastructure Overview**
```mermaid
graph TD
    subgraph "Natural Language Space (Test Definitions)"
        A["Test Definition (@given)"] -- "Uses" --> B["Hypothesis Strategies"]
    end

    subgraph "Code Entity Space (Testing Helpers)"
        B -- "array_helpers.py" --> C["dtype_and_values"]
        B -- "dtype_helpers.py" --> D["get_dtypes"]
        
        A -- "Calls" --> E["test_function"]
        A -- "Calls" --> F["test_frontend_function"]
        
        E -- "Wraps" --> G["handle_test"]
        F -- "Wraps" --> H["handle_frontend_test"]
        
        G -- "Manages" --> I["BackendHandler"]
        I -- "Dispatches to" --> J["mod_backend (multiprocessing)"]
    end

    subgraph "Execution Space"
        J -- "Runs on" --> K["PyTorch / JAX / TF / NumPy"]
    end
```
**Sources:** [ivy_tests/test_ivy/helpers/function_testing.py:84-86](), [ivy_tests/test_ivy/helpers/pipeline_helper.py:21-24](), [ivy_tests/test_ivy/helpers/globals.py:30-37]()

---

### 8.1 Test Execution Pipeline & Helpers
The execution pipeline is the engine that drives every test. It handles the complexity of backend switching, device placement, and output comparison.

*   **`test_function`**: The primary entry point for testing Ivy's unified API [ivy_tests/test_ivy/helpers/function_testing.py:137-139]().
*   **`test_frontend_function`**: The entry point for validating frontend parity against native frameworks [ivy_tests/test_ivy/helpers/function_testing.py:657-659]().
*   **Multiprocessing**: To ensure backend isolation (especially for different versions of the same framework), Ivy uses `backend_proc` and `frontend_proc` to run computations in isolated processes [ivy_tests/test_ivy/helpers/multiprocessing.py:20-20]().
*   **Flags**: `FunctionTestFlags` and `FrontendFunctionTestFlags` manage variations like `as_variable`, `native_array`, and `container` inputs during a single Hypothesis run [ivy_tests/test_ivy/helpers/test_parameter_flags.py:90-121]().

For details, see [Test Execution Pipeline & Helpers](#8.1).

---

### 8.2 Hypothesis Strategies & Data Generation
Data generation is centralized in the `hypothesis_helpers` module. These helpers ensure that the generated data is valid for the specific backend being tested.

*   **`array_helpers`**: Provides strategies like `dtype_and_values` for generating tensors with specific properties [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py:291-294]().
*   **`dtype_helpers`**: Manages backend-specific data type support via `get_dtypes`, ensuring tests don't fail due to unsupported types like `bfloat16` on certain hardware [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:106-115]().
*   **`general_helpers`**: Includes utilities like `apply_safety_factor` to avoid numerical overflow and `matrix_is_stable` for linear algebra testing [ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py:53-63]().

For details, see [Hypothesis Strategies & Data Generation](#8.2).

---

### 8.3 CI/CD Workflows & Integration Tests
Ivy employs a comprehensive CI suite to prevent regressions across its massive matrix of backends and frontends.

*   **GitHub Actions**: Workflows are split by framework (e.g., `test-frontends.yml`) and functionality (e.g., `test-transpiler.yml`) [.github/workflows/test-frontends.yml:15-16](), [.github/workflows/test-transpiler.yml:1-12]().
*   **Integration Tests**: The suite includes high-level tests for libraries like Kornia to ensure the transpiler and unified API work in real-world scenarios [ivy_tests/test_integrations/test_kornia.py:1-10]().
*   **Test Dashboard**: Results from the CI are aggregated into a public dashboard using `update_test_dashboard` scripts to track framework coverage.

For details, see [CI/CD Workflows & Integration Tests](#8.3).

---

### Testing State Management
The testing infrastructure maintains a global state to track the `CURRENT_BACKEND`, `CURRENT_DEVICE`, and `CURRENT_RUNNING_TEST`. This allows helpers to dynamically adjust their behavior (e.g., pruning unsupported dtypes) without passing state through every function call.

**Testing State Flow**
```mermaid
sequenceDiagram
    participant P as Pytest (conftest.py)
    participant G as Globals (globals.py)
    participant B as BackendHandler
    participant H as Hypothesis Strategy

    P->>G: setup_api_test(backend, device)
    G->>G: Set CURRENT_BACKEND
    H->>G: Request valid dtypes for CURRENT_BACKEND
    G-->>H: Return filtered list
    B->>B: update_backend(CURRENT_BACKEND)
    P->>G: teardown_api_test()
```
**Sources:** [ivy_tests/test_ivy/helpers/globals.py:72-84](), [ivy_tests/test_ivy/conftest.py:64-75]()

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Global State** | `ivy_tests/test_ivy/helpers/globals.py` | Tracks active backend, device, and test metadata [ivy_tests/test_ivy/helpers/globals.py:41-49]() |
| **Pipeline Core** | `ivy_tests/test_ivy/helpers/function_testing.py` | Implements the core logic for running and comparing tests [ivy_tests/test_ivy/helpers/function_testing.py:1-10]() |
| **Assertions** | `ivy_tests/test_ivy/helpers/assertions.py` | Handles mathematical parity checks and tolerance management [ivy_tests/test_ivy/helpers/function_testing.py:30-34]() |
| **CI Config** | `ivy_tests/conftest.py` | Configures Hypothesis profiles (e.g., `num_examples`, `deadline`) [ivy_tests/conftest.py:34-42]() |

---

# Page: Test Execution Pipeline & Helpers

# Test Execution Pipeline & Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy_tests/test_docstrings.py](ivy_tests/test_docstrings.py)
- [ivy_tests/test_ivy/conftest.py](ivy_tests/test_ivy/conftest.py)
- [ivy_tests/test_ivy/helpers/function_testing.py](ivy_tests/test_ivy/helpers/function_testing.py)
- [ivy_tests/test_ivy/helpers/globals.py](ivy_tests/test_ivy/helpers/globals.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py)
- [ivy_tests/test_ivy/helpers/multiprocessing.py](ivy_tests/test_ivy/helpers/multiprocessing.py)
- [ivy_tests/test_ivy/helpers/pipeline_helper.py](ivy_tests/test_ivy/helpers/pipeline_helper.py)
- [ivy_tests/test_ivy/helpers/test_parameter_flags.py](ivy_tests/test_ivy/helpers/test_parameter_flags.py)
- [ivy_tests/test_ivy/helpers/testing_helpers.py](ivy_tests/test_ivy/helpers/testing_helpers.py)
- [ivy_tests/test_ivy/test_frontends/config/base.py](ivy_tests/test_ivy/test_frontends/config/base.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_utility.py](ivy_tests/test_ivy/test_functional/test_core/test_utility.py)

</details>



The Ivy test execution pipeline is a robust infrastructure designed to validate framework-agnostic functional APIs and framework-specific frontends. It leverages **Hypothesis** for property-based testing, ensuring that Ivy operations behave consistently across all supported backends (PyTorch, TensorFlow, JAX, NumPy, and PaddlePaddle) and match the behavior of the original framework frontends.

## 1. Core Test Handlers

Ivy uses specialized decorators to manage the complexity of cross-backend and cross-frontend testing. These handlers interface with Hypothesis to inject test configurations and data.

### handle_test and handle_frontend_test
These decorators serve as the entry points for most functional tests. They are responsible for:
1.  **Backend/Frontend Setup**: Initializing the global state for the specific test run [ivy_tests/test_ivy/helpers/globals.py:72-106]().
2.  **Flag Generation**: Creating `FunctionTestFlags` or `FrontendFunctionTestFlags` that determine if inputs should be converted to `ivy.Array`, `ivy.Container`, or native framework arrays [ivy_tests/test_ivy/helpers/test_parameter_flags.py:90-230]().
3.  **Multiprocessing**: If multiversion testing is enabled, delegating execution to backend-specific processes [ivy_tests/test_ivy/conftest.py:91-144]().

### handle_method and handle_frontend_method
Similar to the functional handlers, these are tailored for testing class methods (e.g., `ivy.Array.add` or `torch.Tensor.add`). They handle the additional complexity of "instance method" flags, which determine if the function should be called as `ivy.add(x, y)` or `x.add(y)` [ivy_tests/test_ivy/helpers/function_testing.py:182-185]().

Sources: [ivy_tests/test_ivy/helpers/function_testing.py:137-230](), [ivy_tests/test_ivy/helpers/test_parameter_flags.py:90-156](), [ivy_tests/test_ivy/conftest.py:64-152]().

## 2. Test Execution Data Flow

The data flow from a test definition to the actual backend computation involves several layers of wrapping and conversion.

### Entity Relationship Diagram
This diagram shows how natural language test requirements map to specific code entities in the pipeline.

```mermaid
graph TD
    subgraph "Test Definition Space"
        A["@handle_test"] -->|Wraps| B["test_function_name"]
        B -->|Calls| C["helpers.test_function"]
    end

    subgraph "Code Execution Space"
        C --> D["test_function_backend_computation"]
        D --> E["create_args_kwargs"]
        E -->|Uses| F["FunctionTestFlags.apply_flags"]
        F --> G["BackendHandler.update_backend"]
        G --> H["ivy.functional.fn"]
    end

    subgraph "State Tracking"
        I["t_globals.CURRENT_RUNNING_TEST"]
        J["t_globals.CURRENT_BACKEND"]
    end
    
    D -.-> I
    G -.-> J
```
Sources: [ivy_tests/test_ivy/helpers/function_testing.py:137-230](), [ivy_tests/test_ivy/helpers/test_parameter_flags.py:123-135](), [ivy_tests/test_ivy/helpers/globals.py:41-49]().

### FunctionTestFlags
The `FunctionTestFlags` class encapsulates the variability of ML inputs. It contains boolean lists that tell the pipeline whether each input argument should be:
*   `as_variable`: Wrapped in a gradient-tracking variable [ivy_tests/test_ivy/helpers/test_parameter_flags.py:128-129]().
*   `native_arrays`: Converted to the backend's native array type (e.g., `torch.Tensor`) [ivy_tests/test_ivy/helpers/test_parameter_flags.py:130-131]().
*   `container`: Wrapped in an `ivy.Container` for recursive operation testing [ivy_tests/test_ivy/helpers/test_parameter_flags.py:132-133]().

## 3. Multiprocessing Bridge

To support testing against multiple versions of the same framework simultaneously, Ivy uses a multiprocessing bridge. This prevents symbol collisions between different framework versions (e.g., Torch 1.12 and Torch 2.0) in the same Python process.

### Process Architecture
The `mod_backend` and `mod_frontend` dictionaries in `globals.py` store communication queues for these sub-processes [ivy_tests/test_ivy/helpers/globals.py:21-37]().

```mermaid
sequenceDiagram
    participant M as Main Process (Pytest)
    participant P as Backend Process (backend_proc)
    participant Q as Input/Output Queues

    M->>Q: Put(backend_string)
    M->>P: Start Process
    P->>Q: Get(backend_string)
    P->>P: Import framework version (sys.path.insert)
    Note over P: Framework Isolated
    M->>Q: Put(Test Task: "num_positional_args_helper")
    P->>Q: Put(Result: [min, total, kw_only])
    M->>Q: Get(Result)
```
Sources: [ivy_tests/test_ivy/conftest.py:91-144](), [ivy_tests/test_ivy/helpers/multiprocessing.py:1-50](), [ivy_tests/test_ivy/helpers/testing_helpers.py:120-125]().

## 4. BackendHandler & State Management

The `BackendHandler` is a context manager that ensures the correct backend is set during the execution of a test slice. It works in tandem with `ivy_tests/test_ivy/helpers/globals.py` to track the current test state.

*   **`CURRENT_RUNNING_TEST`**: A `TestData` dataclass storing the function name, tree, and supported dtypes [ivy_tests/test_ivy/helpers/globals.py:52-59]().
*   **`CURRENT_DEVICE_STRIPPED`**: Used to prune dtypes based on device capabilities (e.g., removing `float64` for certain TPU tests) [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:33-39]().
*   **`traced_if_required`**: A helper that wraps functions in `ivy.trace_graph` if the `test_trace` flag is active, enabling validation of Ivy's graph compiler during standard functional tests [ivy_tests/test_ivy/helpers/function_testing.py:38-81]().

## 5. Key Helper Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `test_function` | `function_testing.py` | Main entry point for functional parity tests. Compares backend output vs. ground truth. |
| `test_frontend_function` | `function_testing.py` | Validates frontend implementation parity against the native framework. |
| `value_test` | `assertions.py` | Performs numerical comparison between results, handling tolerances and dtypes. |
| `get_dtypes` | `dtype_helpers.py` | Hypothesis strategy that draws dtypes supported by both the backend and the specific function. |
| `apply_safety_factor` | `general_helpers.py` | Scales down the range of generated numbers to avoid overflows/underflows near dtype limits. |

Sources: [ivy_tests/test_ivy/helpers/function_testing.py:137-230](), [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:106-202](), [ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py:53-141]().

---

# Page: Hypothesis Strategies & Data Generation

# Hypothesis Strategies & Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [ivy/functional/frontends/jax/numpy/creation.py](ivy/functional/frontends/jax/numpy/creation.py)
- [ivy/functional/frontends/jax/numpy/linalg.py](ivy/functional/frontends/jax/numpy/linalg.py)
- [ivy/functional/frontends/jax/numpy/manipulations.py](ivy/functional/frontends/jax/numpy/manipulations.py)
- [ivy/functional/frontends/jax/numpy/mathematical_functions.py](ivy/functional/frontends/jax/numpy/mathematical_functions.py)
- [ivy/functional/frontends/jax/numpy/searching_sorting.py](ivy/functional/frontends/jax/numpy/searching_sorting.py)
- [ivy/functional/frontends/jax/numpy/statistical.py](ivy/functional/frontends/jax/numpy/statistical.py)
- [ivy/utils/einsum_path_helpers.py](ivy/utils/einsum_path_helpers.py)
- [ivy_tests/test_ivy/conftest.py](ivy_tests/test_ivy/conftest.py)
- [ivy_tests/test_ivy/helpers/assertions.py](ivy_tests/test_ivy/helpers/assertions.py)
- [ivy_tests/test_ivy/helpers/function_testing.py](ivy_tests/test_ivy/helpers/function_testing.py)
- [ivy_tests/test_ivy/helpers/globals.py](ivy_tests/test_ivy/helpers/globals.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py)
- [ivy_tests/test_ivy/helpers/multiprocessing.py](ivy_tests/test_ivy/helpers/multiprocessing.py)
- [ivy_tests/test_ivy/helpers/pipeline_helper.py](ivy_tests/test_ivy/helpers/pipeline_helper.py)
- [ivy_tests/test_ivy/helpers/test_parameter_flags.py](ivy_tests/test_ivy/helpers/test_parameter_flags.py)
- [ivy_tests/test_ivy/helpers/testing_helpers.py](ivy_tests/test_ivy/helpers/testing_helpers.py)
- [ivy_tests/test_ivy/test_frontends/config/base.py](ivy_tests/test_ivy/test_frontends/config/base.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_creation.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_creation.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_linalg.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_linalg.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_manipulations.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_manipulations.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_mathematical_functions.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_mathematical_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_searching_sorting.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_searching_sorting.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_statistical.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_statistical.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_solving_equations_and_inverting_matrices.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_solving_equations_and_inverting_matrices.py)

</details>



The Ivy testing framework relies heavily on property-based testing via [Hypothesis](https://hypothesis.readthedocs.io/). This page details the specialized strategies and helper functions used to generate diverse, framework-compliant data for testing Ivy's functional API and frontends. These helpers ensure that generated arrays, dtypes, and shapes are compatible with the specific backend and device being tested.

## Array Helpers

The `array_helpers` module provides composite Hypothesis strategies for generating complex array-related data structures. These strategies often combine shape, dtype, and value generation into a single draw.

### Key Strategies
*   `dtype_and_values`: The primary strategy for generating a data type along with a corresponding NumPy array of values. It ensures values are within the representable range of the chosen dtype [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py:291-320]().
*   `array_bools`: Generates a list of booleans of a specific or randomized size [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py:27-76]().
*   `lists`: A wrapper around `st.lists` that allows for dynamic `min_size` and `max_size` drawing [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py:154-287]().

### Data Generation Flow
The following diagram illustrates how natural language test requirements (e.g., "test a function with valid float dtypes") map to specific code entities in the `array_helpers` space.

**Data Generation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["Generate Valid Dtypes"]
        R2["Generate Array Values"]
        R3["Generate Random Shapes"]
    end

    subgraph "Code Entity Space (array_helpers.py)"
        E1["get_dtypes()"]
        E2["dtype_and_values()"]
        E3["ah.list_of_size()"]
        E4["nph.arrays()"]
    end

    R1 --> E1
    R2 --> E2
    R3 --> E3
    E2 --> E1
    E2 --> E4
```
**Sources:** [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py:26-291](), [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:106-202]()

## Dtype Helpers

Dtype generation is sensitive to the current backend and device. `dtype_helpers.py` provides the logic to filter dtypes based on what the underlying framework (PyTorch, JAX, etc.) supports on a specific hardware target (CPU, GPU, TPU).

### Dtype Categorization
Dtypes are categorized into "kinds" to allow tests to request specific subsets:
*   `valid`: All dtypes supported by the backend/device [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:59-60]().
*   `numeric`: All non-boolean dtypes [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:61-62]().
*   `float_and_complex`: Intersection of floating-point and complex types [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:83-88]().

### Implementation Details
*   `_get_type_dict`: Fetches the supported dtypes from the backend module (e.g., `ivy.valid_float_dtypes`) [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:41-47]().
*   `get_dtypes`: The main strategy that prunes dtypes based on the function being tested, ensuring that only dtypes listed in a function's `supported_dtypes` or `unsupported_dtypes` decorators are drawn [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:106-222]().

**Sources:** [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:17-102](), [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:106-222]()

## Test Parameter Flags

To thoroughly test Ivy, functions must be executed under various configurations (e.g., as native arrays, as `ivy.Array`, as `ivy.Container`, or as gradients). The `test_parameter_flags.py` module defines these configurations using `DynamicFlag` objects.

### Flag Classes
*   `FunctionTestFlags`: Holds boolean flags for a single test execution, including `native_arrays`, `as_variable`, `container`, and `instance_method` [ivy_tests/test_ivy/helpers/test_parameter_flags.py:90-121]().
*   `FrontendFunctionTestFlags`: Specialized flags for frontend tests, including `generate_frontend_arrays` and `inplace` [ivy_tests/test_ivy/helpers/test_parameter_flags.py:198-212]().

### Flag Application Logic
The `apply_flags` method in `FunctionTestFlags` transforms raw NumPy data into the requested Ivy types:
1.  Converts data to `ivy.Array` with specified `dtype` and `device` [ivy_tests/test_ivy/helpers/test_parameter_flags.py:127]().
2.  Wraps in `ivy.variable` if `as_variable` is True [ivy_tests/test_ivy/helpers/test_parameter_flags.py:128-129]().
3.  Converts to native framework array if `native_arrays` is True [ivy_tests/test_ivy/helpers/test_parameter_flags.py:130-131]().
4.  Nests inside an `ivy.Container` if `container` is True [ivy_tests/test_ivy/helpers/test_parameter_flags.py:132-133]().

**Sources:** [ivy_tests/test_ivy/helpers/test_parameter_flags.py:10-52](), [ivy_tests/test_ivy/helpers/test_parameter_flags.py:123-135]()

## Frontend Configuration

The `FrontendConfig` base class defines the interface for framework-specific testing configurations.

### Configuration Roles
Every frontend (NumPy, PyTorch, JAX, etc.) implements a subclass that specifies:
*   `supported_dtypes`: The dtypes the frontend supports.
*   `native_arrays`: The class used for native arrays in that framework (e.g., `torch.Tensor`).
*   `func_wrappers`: Decorators used to handle array conversion during frontend execution.

**Sources:** [ivy_tests/test_ivy/helpers/pipeline_helper.py:21-24](), [ivy_tests/test_ivy/test_frontends/config/base.py]()

## System Data Flow

The following diagram shows how a test function uses these strategies to prepare data for execution.

**Test Data Preparation Flow**
```mermaid
sequenceDiagram
    participant Test as "test_function()"
    participant Flags as "function_flags strategy"
    participant Data as "dtype_and_values strategy"
    participant Backend as "BackendHandler"

    Test->>Flags: Draw test configuration
    Flags-->>Test: FunctionTestFlags instance
    Test->>Data: Draw input data
    Data->>Backend: Check supported dtypes
    Backend-->>Data: List of valid dtypes
    Data-->>Test: (dtype, np_array) list
    Test->>Flags: apply_flags(np_array)
    Flags->>Backend: ivy.array(np_array)
    Backend-->>Flags: ivy.Array
    Flags-->>Test: Final inputs (Arrays/Containers/Variables)
```
**Sources:** [ivy_tests/test_ivy/helpers/function_testing.py:137-195](), [ivy_tests/test_ivy/helpers/test_parameter_flags.py:123-135](), [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py:291-320]()

## General & Number Helpers

These modules provide low-level mathematical and primitive strategies.

### Number Helpers
*   `ints`: Strategy for generating integers within safe bounds for the backend [ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py]().
*   `floats`: Strategy for generating floating-point numbers, often used for scalar arguments [ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py]().

### General Helpers
*   `apply_safety_factor`: Adjusts generated values to avoid numerical instability (e.g., preventing division by zero or log of negative numbers) [ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py]().
*   `matrix_is_stable`: Checks if a generated matrix is well-conditioned for linear algebra operations [ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py]().

**Sources:** [ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py](), [ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py]()

---

# Page: CI/CD Workflows & Integration Tests

# CI/CD Workflows & Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/missing_function.md](.github/ISSUE_TEMPLATE/missing_function.md)
- [.github/ISSUE_TEMPLATE/sub-task.md](.github/ISSUE_TEMPLATE/sub-task.md)
- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/commit-tests.yml](.github/workflows/commit-tests.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/duplication.yml](.github/workflows/duplication.yml)
- [.github/workflows/full-integration-tests.yml](.github/workflows/full-integration-tests.yml)
- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)
- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/publish-docs.yml](.github/workflows/publish-docs.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-docstrings.yml](.github/workflows/test-docstrings.yml)
- [.github/workflows/test-frontends.yml](.github/workflows/test-frontends.yml)
- [.github/workflows/test-transpiler.yml](.github/workflows/test-transpiler.yml)
- [.gitmodules](.gitmodules)
- [CITATION.cff](CITATION.cff)
- [ivy/data_classes/container/__init__.py](ivy/data_classes/container/__init__.py)
- [ivy_tests/conftest.py](ivy_tests/conftest.py)
- [ivy_tests/test_integrations/helpers.py](ivy_tests/test_integrations/helpers.py)
- [ivy_tests/test_integrations/test_kornia.py](ivy_tests/test_integrations/test_kornia.py)
- [scripts/run_tests_from_diff.py](scripts/run_tests_from_diff.py)
- [scripts/shell/run_integration_tests.sh](scripts/shell/run_integration_tests.sh)
- [scripts/shell/run_transpiler_tests.sh](scripts/shell/run_transpiler_tests.sh)

</details>



The Ivy CI/CD infrastructure manages the validation of unified functional APIs, framework frontends, and the source-to-source transpiler across multiple backends. It utilizes GitHub Actions to orchestrate extensive property-based testing (via Hypothesis) and large-scale integration tests with external libraries like Kornia.

## GitHub Actions Workflow Architecture

Ivy's automation is divided into distinct workflows targeting specific layers of the stack. These range from per-commit validation to scheduled full-suite integration tests.

### Workflow Categories

| Workflow | Purpose | Frequency |
| :--- | :--- | :--- |
| `commit-tests.yml` | Validates core functional API changes. | On Push/PR |
| `test-frontends.yml` | Runs frontend parity tests across backends (JAX, TF, PyTorch, NumPy). | Scheduled/Manual |
| `test-transpiler.yml` | Validates AST transformations, translations, and module conversion. | On Push/PR |
| `integration-tests.yml` | Transpiles and runs external library suites (e.g., Kornia). | On Push/PR |
| `release.yml` | Handles PyPI deployment via `pypi.yml`. | On Release |
| `docs.yml` | Builds and updates technical documentation. | Scheduled/Manual |

### Transpiler Testing Pipeline
The `transpiler-tests` workflow is partitioned into several jobs, each focusing on a specific stage of the transpilation process [ .github/workflows/test-transpiler.yml:12-131 ]().

1.  **Transformations**: Validates AST-level changes via `run_transpiler_tests.sh transformations` [ .github/workflows/test-transpiler.yml:34 ]().
2.  **Translations**: Checks the `Translator` class and its ability to map frontend IR to Ivy core [ .github/workflows/test-transpiler.yml:58 ]().
3.  **Module**: Validates stateful module conversion (e.g., `torch.nn.Module` to Ivy) [ .github/workflows/test-transpiler.yml:82 ]().
4.  **SourceGen**: Tests the generation of target-framework source code [ .github/workflows/test-transpiler.yml:106 ]().

**Sources:** [ .github/workflows/test-transpiler.yml:1-131 ](), [ .github/workflows/test-frontends.yml:1-42 ](), [ .github/workflows/release.yml:1-16 ](), [ .github/workflows/docs.yml:1-18 ]().

---

## Integration Test Suite: Kornia

The integration suite validates Ivy's ability to transpile complex, real-world libraries. The primary focus is `kornia`, a computer vision library for PyTorch.

### Test Execution Flow
Integration tests use `scripts/shell/run_integration_tests.sh` to set up the environment and invoke `pytest` on specific integration targets [ scripts/shell/run_integration_tests.sh:1-23 ]().

```mermaid
graph TD
    subgraph "CI Environment"
        Workflow["integration-tests.yml"] --> Shell["run_integration_tests.sh"]
        Shell --> Env["Install Kornia, Torch, JAX, TF"]
        Env --> Pytest["pytest ivy_tests/test_integrations/test_kornia.py"]
    end

    subgraph "Test Implementation"
        Pytest --> KorniaTest["test_rgb_to_grayscale"]
        KorniaTest --> Helper["_test_function (helpers.py)"]
        Helper --> Transpile["ivy.transpile(kornia_func)"]
        Transpile --> Exec["Execute on target_framework"]
    end
```

### Key Integration Functions
The `test_kornia.py` file contains wrappers for Kornia's functional API, ensuring that transpiled versions match the original PyTorch output within a specific `tolerance` (typically `1e-3`) [ ivy_tests/test_integrations/test_kornia.py:9-23 ]().

*   **Color Conversions**: `test_rgb_to_grayscale`, `test_bgr_to_rgba`, `test_rgb_to_hsv` [ ivy_tests/test_integrations/test_kornia.py:9-63 ]().
*   **Enhancements**: `test_adjust_contrast_with_mean_subtraction`, `test_normalize_min_max` [ ivy_tests/test_integrations/test_kornia.py:177-272 ]().
*   **Patches**: `test_combine_tensor_patches` [ ivy_tests/test_integrations/test_kornia.py:140-174 ]().

**Sources:** [ ivy_tests/test_integrations/test_kornia.py:1-272 ](), [ scripts/shell/run_integration_tests.sh:1-23 ](), [ .github/workflows/integration-tests.yml:1-44 ]().

---

## Testing Configuration & `conftest.py`

Ivy uses `pytest` hooks and Hypothesis profiles to manage the complexity of testing across multiple backends and devices.

### Hypothesis Profiles
In `ivy_tests/conftest.py`, several profiles are registered to control the intensity of property-based tests [ ivy_tests/conftest.py:96-117 ]():

1.  **`ivy_profile`**: The default profile. Uses `max_examples` (default 15) and a `deadline` of 100,000ms [ ivy_tests/conftest.py:39-46 ]().
2.  **`robust`**: Disables shrinking and suppresses health checks for development [ ivy_tests/conftest.py:64-73 ]().
3.  **`diff`**: Used by `run_tests_from_diff.py`. It is derandomized and runs 100 examples to ensure stability when testing changes [ ivy_tests/conftest.py:109-117 ]().

### CLI Options
The `pytest_addoption` function adds Ivy-specific flags [ ivy_tests/conftest.py:34-73 ]():
*   `--num-examples`: Overrides Hypothesis `max_examples`.
*   `--backend`: Specifies the backend to use for the test session.
*   `--ivy-tb`: Controls the traceback verbosity (defaulting to `full`).

**Sources:** [ ivy_tests/conftest.py:1-123 ]().

---

## Deployment & Documentation Workflows

### PyPI Release
The `release.yml` workflow triggers on a published release, delegating the build and upload process to `pypi.yml` [ .github/workflows/release.yml:1-16 ]().
*   **Version Injection**: The workflow dynamically creates `ivy/_version.py` using the GitHub tag name (`github.ref_name`) [ .github/workflows/pypi.yml:21-24 ]().
*   **Deployment**: Uses `scripts/shell/deploy_pypi.sh` to perform the final upload via `twine` [ .github/workflows/pypi.yml:26-32 ]().

### Documentation Updates
The `docs.yml` workflow runs on a schedule (daily at 03:00) or via manual trigger [ .github/workflows/docs.yml:1-6 ](). It calls `build-docs.yml` to generate the API reference and update the documentation site [ .github/workflows/docs.yml:12-18 ]().

### Docstring Validation
To ensure the accuracy of examples in the code, `test-docstrings.yml` runs `pytest` against `ivy_tests/test_docstrings.py` [ .github/workflows/test-docstrings.yml:29-33 ](). This prevents stale documentation by executing the code snippets within docstrings.

```mermaid
graph LR
    subgraph "Release Process"
        Tag["GitHub Tag"] --> Release["release.yml"]
        Release --> PyPI["pypi.yml"]
        PyPI --> ShellDeploy["deploy_pypi.sh"]
    end

    subgraph "Documentation Process"
        Schedule["Cron / Dispatch"] --> Docs["docs.yml"]
        Docs --> Build["build-docs.yml"]
        Build --> Sphinx["Sphinx / Doxygen Build"]
    end
```

**Sources:** [ .github/workflows/release.yml:1-16 ](), [ .github/workflows/pypi.yml:1-33 ](), [ .github/workflows/docs.yml:1-18 ](), [ .github/workflows/test-docstrings.yml:1-33 ]().

---

# Page: Utilities & Developer Tools

# Utilities & Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/data_classes/array/experimental/creation.py](ivy/data_classes/array/experimental/creation.py)
- [ivy/data_classes/container/experimental/creation.py](ivy/data_classes/container/experimental/creation.py)
- [ivy/functional/backends/jax/experimental/creation.py](ivy/functional/backends/jax/experimental/creation.py)
- [ivy/functional/backends/mxnet/experimental/creation.py](ivy/functional/backends/mxnet/experimental/creation.py)
- [ivy/functional/backends/numpy/experimental/creation.py](ivy/functional/backends/numpy/experimental/creation.py)
- [ivy/functional/backends/paddle/experimental/creation.py](ivy/functional/backends/paddle/experimental/creation.py)
- [ivy/functional/backends/tensorflow/experimental/creation.py](ivy/functional/backends/tensorflow/experimental/creation.py)
- [ivy/functional/backends/torch/experimental/creation.py](ivy/functional/backends/torch/experimental/creation.py)
- [ivy/functional/ivy/experimental/creation.py](ivy/functional/ivy/experimental/creation.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/assertions.py](ivy/utils/assertions.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/decorator_utils.py](ivy/utils/decorator_utils.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_creation.py](ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_creation.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [pyproject.toml](pyproject.toml)

</details>



The `ivy.utils` module provides the foundational infrastructure required for framework-agnostic error handling, performance profiling, and advanced mathematical parsing. These utilities ensure that Ivy remains robust across different backends while providing developers with tools to debug and optimize their cross-framework code.

## Exception Handling & Assertions

Ivy implements a unified exception hierarchy to manage errors consistently across JAX, PyTorch, TensorFlow, and NumPy. The core of this system is the `IvyException` class, which serves as the base for specialized errors like `IvyBackendException` and `IvyValueError` [ivy/utils/exceptions.py:236-258]().

A key feature is the `handle_exceptions` decorator, which wraps functional API calls to catch native framework errors and re-raise them as Ivy-compatible exceptions [ivy/utils/exceptions.py:302-317](). Ivy also provides a sophisticated stack trace alignment system that can filter out internal Ivy wrappers or align traces to the original source code during transpilation [ivy/utils/exceptions.py:161-199]().

Complementing this is `ivy.utils.assertions`, a suite of validation helpers (e.g., `check_shape`, `check_same_dtype`, `check_less`) that enforce API contracts before execution reaches the backend [ivy/utils/assertions.py:24-199]().

For details, see [Exception Handling & Assertions](#9.1).

### Logic Flow: Exception Wrapping
The following diagram illustrates how a backend-specific error is intercepted and transformed into a unified `IvyException`.

**Exception Interception Pipeline**
```mermaid
graph TD
    subgraph "Native Space"
        A["Native Backend Call"] -->|Error| B["Native Exception (e.g. RuntimeError)"]
    end

    subgraph "Ivy Utility Space"
        B --> C["@handle_exceptions"]
        C --> D["_configure_stack_trace()"]
        D --> E["_add_native_error()"]
        E --> F["IvyException / IvyBackendException"]
    end

    subgraph "User Space"
        F --> G["Unified Error Message"]
    end
```
**Sources:** [ivy/utils/exceptions.py:161-225](), [ivy/utils/exceptions.py:302-317]()

---

## Profiler, Einsum Utilities & Dynamic Import

Ivy includes specialized tools for performance analysis and complex tensor operations:

*   **Profiler:** A context manager and decorator-based tool for measuring execution time and resource usage across different backends [ivy/utils/profiler.py]().
*   **Einsum Utilities:** The `einsum_parser` and `einsum_path_helpers` provide framework-agnostic logic for parsing Einstein summation strings and determining optimal contraction paths, which is critical for performance in linear algebra operations [ivy/utils/einsum_parser.py]().
*   **Dynamic Import & Importlib:** Custom import logic, including `IvyPathFinder` and `ImportTransformer`, allows Ivy to intercept and modify module loading, enabling features like automatic frontend conversion during import [ivy/utils/_importlib.py]().

For details, see [Profiler, Einsum Utilities & Dynamic Import](#9.2).

### System Mapping: Utility Classes
This diagram maps high-level developer tasks to the specific internal utility classes and functions.

**Developer Tooling Map**
```mermaid
graph LR
    subgraph "Developer Tasks"
        T1["Performance Debugging"]
        T2["Complex Tensor Contraction"]
        T3["Dynamic Backend Loading"]
    end

    subgraph "Code Entity Space (ivy.utils)"
        T1 --> P["Profiler class"]
        T2 --> E["einsum_parser.py"]
        T3 --> D["dynamic_import()"]
        T3 --> I["_importlib.IvyPathFinder"]
    end
```
**Sources:** [ivy/utils/profiler.py:1-50](), [ivy/utils/einsum_parser.py:1-20](), [ivy/utils/dynamic_import.py:1-15](), [ivy/utils/_importlib.py:145-160]()

---

## Backend Handler Internals

The `ivy.utils.backend.handler` is the orchestration layer for backend switching. It manages the `backend_stack`, which determines which framework's functional implementation is currently active [ivy/utils/backend/handler.py:20-41](). 

Key functions include:
*   `set_backend()`: Pushes a new backend onto the stack and updates the `ivy` namespace [ivy/utils/backend/handler.py:195-226]().
*   `current_backend()`: Infers the active backend by checking the stack or inspecting the types of input arguments [ivy/utils/backend/handler.py:146-192]().
*   `_wrap_function()`: Dynamically applies the standard Ivy wrapper pipeline (nestable, out arguments, etc.) to backend-specific functions [ivy/utils/backend/handler.py:211-213]().

**Sources:** [ivy/utils/backend/handler.py:20-226]()

## Decorator Utilities

Ivy relies heavily on decorators to maintain its unified API. `ivy.utils.decorator_utils` contains helpers for managing these decorators, such as `handle_methods` (which allows Ivy functions to be called as instance methods on arrays) and logic for tracking configuration info in stateful modules [ivy/utils/decorator_utils.py:171-246]().

**Sources:** [ivy/utils/decorator_utils.py:171-246]()

---

# Page: Exception Handling & Assertions

# Exception Handling & Assertions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/functional/frontends/jax/numpy/creation.py](ivy/functional/frontends/jax/numpy/creation.py)
- [ivy/functional/frontends/jax/numpy/linalg.py](ivy/functional/frontends/jax/numpy/linalg.py)
- [ivy/functional/frontends/jax/numpy/manipulations.py](ivy/functional/frontends/jax/numpy/manipulations.py)
- [ivy/functional/frontends/jax/numpy/mathematical_functions.py](ivy/functional/frontends/jax/numpy/mathematical_functions.py)
- [ivy/functional/frontends/jax/numpy/searching_sorting.py](ivy/functional/frontends/jax/numpy/searching_sorting.py)
- [ivy/functional/frontends/jax/numpy/statistical.py](ivy/functional/frontends/jax/numpy/statistical.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/einsum_path_helpers.py](ivy/utils/einsum_path_helpers.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/helpers/assertions.py](ivy_tests/test_ivy/helpers/assertions.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_creation.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_creation.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_linalg.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_linalg.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_manipulations.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_manipulations.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_mathematical_functions.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_mathematical_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_searching_sorting.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_searching_sorting.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_statistical.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_statistical.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_solving_equations_and_inverting_matrices.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_solving_equations_and_inverting_matrices.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [pyproject.toml](pyproject.toml)

</details>



This section covers Ivy's specialized exception hierarchy, the decoration logic used to unify error reporting across backends, and the utilities for stack trace alignment and assertions. Ivy provides a robust mechanism to handle framework-specific errors and present them in a unified format, which is critical for maintaining consistency across the JAX, TensorFlow, PyTorch, and NumPy backends.

## The IvyException Hierarchy

Ivy defines a custom exception hierarchy to categorize errors that occur within the unified API or during backend execution. The base class for all Ivy-related errors is `IvyException` [ivy/utils/exceptions.py:230]().

### Key Exception Classes

| Class | Purpose | Source |
| :--- | :--- | :--- |
| `IvyException` | Base class for all Ivy exceptions. | [ivy/utils/exceptions.py:230]() |
| `IvyBackendException` | Thrown when an error occurs within a specific backend implementation. | [ivy/utils/exceptions.py:257]() |
| `IvyValueError` | A unified version of `ValueError` for Ivy operations. | [ivy/utils/exceptions.py:270]() |
| `InplaceUpdateException` | Raised when an in-place update fails, often due to layout or dtype mismatches. | [ivy/utils/exceptions.py:283]() |
| `IvyNotImplementedException` | Raised when a specific function or argument is not yet supported for the active backend. | [ivy/utils/exceptions.py:296]() |

**Sources:** [ivy/utils/exceptions.py:230-310]()

## Exception Handling Decorator

The `handle_exceptions` decorator is the primary mechanism for catching native framework errors and wrapping them into Ivy exceptions. It ensures that regardless of which backend is active, the user receives a consistent error type.

### Logic Flow
1. The decorator wraps a function and monitors its execution [ivy/utils/exceptions.py:313-316]().
2. If an exception occurs, it checks the `ivy.exception_trace_mode` [ivy/utils/exceptions.py:321]().
3. It uses `_configure_stack_trace` to prune internal Ivy wrappers from the traceback, making the error easier to debug for end-users [ivy/utils/exceptions.py:161-200]().
4. Native backend errors are appended to the Ivy exception message via `_add_native_error` [ivy/utils/exceptions.py:201-228]().

### Exception Processing Diagram
This diagram illustrates how a native backend error (e.g., from PyTorch or JAX) is intercepted by the `handle_exceptions` decorator and transformed into an `IvyException`.

```mermaid
graph TD
    subgraph "Native Space"
        A["Native Backend Function"] -- "Raises" --> B["Native Error (e.g. RuntimeError)"]
    end

    subgraph "Ivy Logic Space"
        C["handle_exceptions Decorator"] -- "Catches" --> B
        C --> D{"Check Trace Mode"}
        D --> E["_configure_stack_trace"]
        E --> F["_add_native_error"]
        F --> G["Raise IvyBackendException"]
    end

    subgraph "User Space"
        G -- "Displays" --> H["Unified Stack Trace"]
    end
```
**Sources:** [ivy/utils/exceptions.py:313-345](), [ivy/utils/exceptions.py:161-228]()

## Stack Trace Alignment & Trace Modes

Ivy allows developers to control the verbosity and focus of stack traces using `set_exception_trace_mode`. This is particularly useful when transpiling code or debugging deep backend issues.

### Trace Modes
*   **`ivy`**: Filters the stack trace to only show frames within the `ivy/functional/ivy` directory [ivy/utils/exceptions.py:180-184]().
*   **`frontend`**: Shows frames from both the unified Ivy API and the specific frontend compatibility layers [ivy/utils/exceptions.py:185-191]().
*   **`full`**: Standard Python behavior, showing all frames including internal function wrappers [ivy/utils/exceptions.py:192-199]().

### Stack Trace Alignment Entities
When Ivy's compiler or tracer is involved, stack traces can become disconnected from the original source. The following internal utilities align these traces:
*   `_remove_so_log`: Extracts and filters the traceback to remove shared object (`.pyx`) logs and string-compiled function noise [ivy/utils/exceptions.py:15-56]().
*   `_align_source`: Maps a frame in a compiled/traced graph back to the original source line using `inspect` and `ast` parsing [ivy/utils/exceptions.py:59-96]().
*   `_get_traces`: Recursively finds the source code for non-library objects to provide context in the aligned trace [ivy/utils/exceptions.py:99-140]().

**Sources:** [ivy/utils/exceptions.py:15-140](), [ivy/utils/exceptions.py:161-200]()

## Assertions Utility

Ivy provides a set of assertion helpers in `ivy.utils.assertions` to validate inputs and states consistently across backends.

### Key Assertion Functions

| Function | Description |
| :--- | :--- |
| `check_all_or_any_fn` | Validates if all or any elements in a set of inputs satisfy a condition (e.g., checking for `None` values) [ivy/functional/frontends/jax/numpy/manipulations.py:97-104](). |
| `assert_all_close` | Compares two arrays (often a backend result vs. a ground truth) for numerical parity within tolerances [ivy_tests/test_ivy/helpers/assertions.py:13-69](). |
| `assert_same_type_and_shape` | Ensures that two objects have matching shapes and data types [ivy_tests/test_ivy/helpers/assertions.py:71-83](). |
| `check_unsupported_dtype` | Validates if a function is correctly identifying and raising errors for unsupported dtypes on the current backend [ivy_tests/test_ivy/helpers/assertions.py:197-206](). |

### Assertion Implementation Diagram
This diagram shows the relationship between the assertion utilities and the testing infrastructure.

```mermaid
graph LR
    subgraph "ivy.utils.assertions"
        check_all_or_any_fn["check_all_or_any_fn"]
    end

    subgraph "ivy_tests.test_ivy.helpers.assertions"
        AAC["assert_all_close"]
        AST["assert_same_type_and_shape"]
        CUD["check_unsupported_dtype"]
    end

    subgraph "Testing Pipeline"
        VT["value_test"] -- "Calls" --> AAC
        VT -- "Calls" --> AST
        TF["test_function"] -- "Uses" --> CUD
    end
```
**Sources:** [ivy_tests/test_ivy/helpers/assertions.py:13-206](), [ivy/functional/frontends/jax/numpy/manipulations.py:97-104]()

## In-place Update Handling

A specific category of error handling involves in-place updates. Ivy tracks an `inplace_mode` which determines how operations that modify arrays in-place are handled. The function `_handle_inplace_mode` is used by the backend handler to ensure that in-place operations are either permitted or correctly converted to functional updates depending on the backend's capabilities.

**Sources:** [ivy/utils/backend/handler.py:18](), [ivy/utils/exceptions.py:283-294]()

---

# Page: Profiler, Einsum Utilities & Dynamic Import

# Profiler, Einsum Utilities & Dynamic Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/functional/frontends/jax/numpy/creation.py](ivy/functional/frontends/jax/numpy/creation.py)
- [ivy/functional/frontends/jax/numpy/linalg.py](ivy/functional/frontends/jax/numpy/linalg.py)
- [ivy/functional/frontends/jax/numpy/manipulations.py](ivy/functional/frontends/jax/numpy/manipulations.py)
- [ivy/functional/frontends/jax/numpy/mathematical_functions.py](ivy/functional/frontends/jax/numpy/mathematical_functions.py)
- [ivy/functional/frontends/jax/numpy/searching_sorting.py](ivy/functional/frontends/jax/numpy/searching_sorting.py)
- [ivy/functional/frontends/jax/numpy/statistical.py](ivy/functional/frontends/jax/numpy/statistical.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/einsum_path_helpers.py](ivy/utils/einsum_path_helpers.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/helpers/assertions.py](ivy_tests/test_ivy/helpers/assertions.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_creation.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_creation.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_linalg.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_linalg.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_manipulations.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_manipulations.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_mathematical_functions.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_mathematical_functions.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_searching_sorting.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_searching_sorting.py)
- [ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_statistical.py](ivy_tests/test_ivy/test_frontends/test_jax/test_numpy/test_statistical.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_solving_equations_and_inverting_matrices.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_linalg/test_solving_equations_and_inverting_matrices.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [pyproject.toml](pyproject.toml)

</details>



This section covers the low-level utility modules within Ivy that support performance analysis, complex tensor contractions, and the dynamic infrastructure required for backend-agnostic imports and version management.

## Profiler

The `ivy.utils.profiler` module provides tools for performance profiling across different backends. It is designed to measure execution time and resource utilization of Ivy functions, helping developers identify bottlenecks in unified code.

**Sources:** `ivy/utils/profiler.py`

## Einsum Utilities

Ivy provides robust support for Einstein summation through two primary utility modules: `einsum_parser` and `einsum_path_helpers`. These utilities allow Ivy to parse complex summation subscripts and determine the most computationally efficient path for tensor contractions.

### Einsum Parsing and Path Optimization
The `parse_einsum_input` function [ivy/utils/einsum_path_helpers.py:245-250]() is responsible for normalizing various einsum input formats (e.g., string subscripts vs. interleaved lists) into a standardized internal representation.

Once parsed, Ivy can compute the optimal contraction path to minimize Floating Point Operations (FLOPs) or memory usage.

| Function | Role |
| :--- | :--- |
| `greedy_path` | Computes a contraction path using a heuristic greedy algorithm. [ivy/utils/einsum_path_helpers.py:14]() |
| `optimal_path` | Exhaustively searches for the mathematically optimal contraction order. [ivy/utils/einsum_path_helpers.py:15]() |
| `flop_count` | Calculates the total number of operations for a given contraction step. [ivy/utils/einsum_path_helpers.py:13]() |
| `compute_size_by_dict` | Determines the size of a resulting tensor given a dimension dictionary. [ivy/utils/einsum_path_helpers.py:12]() |

### Code Mapping: JAX Frontend to Einsum Helpers
The JAX frontend heavily utilizes these utilities to implement `einsum_path`, ensuring that JAX-based code running on Ivy benefits from optimized contraction logic.

```mermaid
graph TD
    subgraph "JAX Frontend Space"
        JAX_EP["jax.numpy.einsum_path"]
    end

    subgraph "Code Entity Space (ivy.utils)"
        EP_H["parse_einsum_input"]
        GP["greedy_path"]
        OP["optimal_path"]
        FC["flop_count"]
    end

    JAX_EP -->|calls| EP_H
    JAX_EP -->|calls| GP
    JAX_EP -->|calls| OP
    GP -->|uses| FC
```
**Sources:** [ivy/functional/frontends/jax/numpy/mathematical_functions.py:10-18](), [ivy/functional/frontends/jax/numpy/mathematical_functions.py:212-255]()

## Dynamic Import & Importlib

Ivy uses a sophisticated import system to handle backend-specific code loading and to provide the "transpiler" functionality where code from one framework can be imported as if it were another.

### IvyPathFinder and ImportTransformer
The `ivy.utils._importlib` module implements custom meta-path finders and search-and-replace machinery for Python's import system.

*   **`IvyPathFinder`**: A custom finder that intercepts imports to redirect them to Ivy's frontend or backend implementations.
*   **`ImportTransformer`**: An AST-based transformer that modifies import statements on the fly, enabling the seamless transition between native frameworks and Ivy frontends.

### Dynamic Import Logic
The `ivy.utils.dynamic_import` module provides `dynamic_import`, which allows Ivy to load modules or functions by string names, facilitating the backend dispatch mechanism where `set_backend` must swap out the functional implementation at runtime.

**Sources:** `ivy/utils/_importlib.py`, `ivy/utils/dynamic_import.py`, [ivy/utils/backend/handler.py:6-10]()

## Exception Handling Internals

Ivy implements a specialized exception system to ensure that errors originating in backend-specific code are presented clearly to the user, often aligning the stack trace with the unified Ivy API rather than showing deep internal framework frames.

### Stack Trace Alignment
The `_remove_so_log` [ivy/utils/exceptions.py:15-56]() and `_align_source` [ivy/utils/exceptions.py:59-96]() functions are critical for the transpiler and compiler. They use AST visitors (like `CallVistior` [ivy/utils/exceptions.py:109]()) to map errors back to the original source code lines even after complex transformations.

### Configuration and Filtering
Users can control the verbosity of these traces via `ivy.set_exception_trace_mode`. The `_configure_stack_trace` [ivy/utils/exceptions.py:161-199]() function filters the traceback based on three primary modes:
1.  **`ivy`**: Only shows frames within `ivy/functional/ivy` [ivy/utils/exceptions.py:173]().
2.  **`frontend`**: Shows frames within Ivy frontends [ivy/utils/exceptions.py:174]().
3.  **Full**: Standard Python behavior, though `show_wrappers=False` can hide `ivy.func_wrapper` frames [ivy/utils/exceptions.py:175]().

### Exception Data Flow
```mermaid
graph LR
    subgraph "Error Source"
        BE["Backend Native Error"]
    end

    subgraph "Processing (ivy.utils.exceptions)"
        HE["handle_exceptions (Decorator)"]
        CST["_configure_stack_trace"]
        AS["_align_source"]
    end

    subgraph "Output"
        IE["IvyException / IvyBackendException"]
    end

    BE --> HE
    HE --> CST
    CST --> AS
    AS --> IE
```
**Sources:** [ivy/utils/exceptions.py:1-200](), [ivy/utils/backend/handler.py:18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/__init__.py](ivy/__init__.py)
- [ivy/data_classes/array/creation.py](ivy/data_classes/array/creation.py)
- [ivy/data_classes/container/creation.py](ivy/data_classes/container/creation.py)
- [ivy/func_wrapper.py](ivy/func_wrapper.py)
- [ivy/functional/backends/jax/__init__.py](ivy/functional/backends/jax/__init__.py)
- [ivy/functional/backends/jax/creation.py](ivy/functional/backends/jax/creation.py)
- [ivy/functional/backends/jax/data_type.py](ivy/functional/backends/jax/data_type.py)
- [ivy/functional/backends/jax/general.py](ivy/functional/backends/jax/general.py)
- [ivy/functional/backends/jax/gradients.py](ivy/functional/backends/jax/gradients.py)
- [ivy/functional/backends/jax/linear_algebra.py](ivy/functional/backends/jax/linear_algebra.py)
- [ivy/functional/backends/mxnet/__init__.py](ivy/functional/backends/mxnet/__init__.py)
- [ivy/functional/backends/mxnet/creation.py](ivy/functional/backends/mxnet/creation.py)
- [ivy/functional/backends/mxnet/data_type.py](ivy/functional/backends/mxnet/data_type.py)
- [ivy/functional/backends/mxnet/general.py](ivy/functional/backends/mxnet/general.py)
- [ivy/functional/backends/mxnet/gradients.py](ivy/functional/backends/mxnet/gradients.py)
- [ivy/functional/backends/mxnet/linear_algebra.py](ivy/functional/backends/mxnet/linear_algebra.py)
- [ivy/functional/backends/numpy/__init__.py](ivy/functional/backends/numpy/__init__.py)
- [ivy/functional/backends/numpy/creation.py](ivy/functional/backends/numpy/creation.py)
- [ivy/functional/backends/numpy/data_type.py](ivy/functional/backends/numpy/data_type.py)
- [ivy/functional/backends/numpy/general.py](ivy/functional/backends/numpy/general.py)
- [ivy/functional/backends/numpy/gradients.py](ivy/functional/backends/numpy/gradients.py)
- [ivy/functional/backends/numpy/linear_algebra.py](ivy/functional/backends/numpy/linear_algebra.py)
- [ivy/functional/backends/paddle/creation.py](ivy/functional/backends/paddle/creation.py)
- [ivy/functional/backends/paddle/data_type.py](ivy/functional/backends/paddle/data_type.py)
- [ivy/functional/backends/paddle/general.py](ivy/functional/backends/paddle/general.py)
- [ivy/functional/backends/paddle/gradients.py](ivy/functional/backends/paddle/gradients.py)
- [ivy/functional/backends/paddle/linear_algebra.py](ivy/functional/backends/paddle/linear_algebra.py)
- [ivy/functional/backends/tensorflow/__init__.py](ivy/functional/backends/tensorflow/__init__.py)
- [ivy/functional/backends/tensorflow/creation.py](ivy/functional/backends/tensorflow/creation.py)
- [ivy/functional/backends/tensorflow/data_type.py](ivy/functional/backends/tensorflow/data_type.py)
- [ivy/functional/backends/tensorflow/general.py](ivy/functional/backends/tensorflow/general.py)
- [ivy/functional/backends/tensorflow/gradients.py](ivy/functional/backends/tensorflow/gradients.py)
- [ivy/functional/backends/tensorflow/linear_algebra.py](ivy/functional/backends/tensorflow/linear_algebra.py)
- [ivy/functional/backends/torch/__init__.py](ivy/functional/backends/torch/__init__.py)
- [ivy/functional/backends/torch/creation.py](ivy/functional/backends/torch/creation.py)
- [ivy/functional/backends/torch/data_type.py](ivy/functional/backends/torch/data_type.py)
- [ivy/functional/backends/torch/general.py](ivy/functional/backends/torch/general.py)
- [ivy/functional/backends/torch/gradients.py](ivy/functional/backends/torch/gradients.py)
- [ivy/functional/backends/torch/linear_algebra.py](ivy/functional/backends/torch/linear_algebra.py)
- [ivy/functional/frontends/numpy/ndarray/ndarray.py](ivy/functional/frontends/numpy/ndarray/ndarray.py)
- [ivy/functional/frontends/tensorflow/tensor.py](ivy/functional/frontends/tensorflow/tensor.py)
- [ivy/functional/frontends/torch/reduction_ops.py](ivy/functional/frontends/torch/reduction_ops.py)
- [ivy/functional/frontends/torch/tensor.py](ivy/functional/frontends/torch/tensor.py)
- [ivy/functional/ivy/__init__.py](ivy/functional/ivy/__init__.py)
- [ivy/functional/ivy/creation.py](ivy/functional/ivy/creation.py)
- [ivy/functional/ivy/data_type.py](ivy/functional/ivy/data_type.py)
- [ivy/functional/ivy/general.py](ivy/functional/ivy/general.py)
- [ivy/functional/ivy/gradients.py](ivy/functional/ivy/gradients.py)
- [ivy/functional/ivy/linear_algebra.py](ivy/functional/ivy/linear_algebra.py)
- [ivy/functional/ivy/nest.py](ivy/functional/ivy/nest.py)
- [ivy/stateful/activations.py](ivy/stateful/activations.py)
- [ivy/stateful/helpers.py](ivy/stateful/helpers.py)
- [ivy/stateful/initializers.py](ivy/stateful/initializers.py)
- [ivy/stateful/layers.py](ivy/stateful/layers.py)
- [ivy/stateful/module.py](ivy/stateful/module.py)
- [ivy/stateful/norms.py](ivy/stateful/norms.py)
- [ivy/stateful/optimizers.py](ivy/stateful/optimizers.py)
- [ivy/stateful/sequential.py](ivy/stateful/sequential.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/conftest.py](ivy_tests/test_ivy/conftest.py)
- [ivy_tests/test_ivy/helpers/function_testing.py](ivy_tests/test_ivy/helpers/function_testing.py)
- [ivy_tests/test_ivy/helpers/globals.py](ivy_tests/test_ivy/helpers/globals.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py)
- [ivy_tests/test_ivy/helpers/multiprocessing.py](ivy_tests/test_ivy/helpers/multiprocessing.py)
- [ivy_tests/test_ivy/helpers/pipeline_helper.py](ivy_tests/test_ivy/helpers/pipeline_helper.py)
- [ivy_tests/test_ivy/helpers/test_parameter_flags.py](ivy_tests/test_ivy/helpers/test_parameter_flags.py)
- [ivy_tests/test_ivy/helpers/testing_helpers.py](ivy_tests/test_ivy/helpers/testing_helpers.py)
- [ivy_tests/test_ivy/test_frontends/config/base.py](ivy_tests/test_ivy/test_frontends/config/base.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_ndarray/test_ndarray.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_ndarray/test_ndarray.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_tensor.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_reduction_ops.py](ivy_tests/test_ivy/test_frontends/test_torch/test_reduction_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_creation.py](ivy_tests/test_ivy/test_functional/test_core/test_creation.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_dtype.py](ivy_tests/test_ivy/test_functional/test_core/test_dtype.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_general.py](ivy_tests/test_ivy/test_functional/test_core/test_general.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_gradients.py](ivy_tests/test_ivy/test_functional/test_core/test_gradients.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_linalg.py](ivy_tests/test_ivy/test_functional/test_core/test_linalg.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_nest.py](ivy_tests/test_ivy/test_functional/test_core/test_nest.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_misc/test_shape.py](ivy_tests/test_ivy/test_misc/test_shape.py)
- [ivy_tests/test_ivy/test_stateful/test_activations.py](ivy_tests/test_ivy/test_stateful/test_activations.py)
- [ivy_tests/test_ivy/test_stateful/test_initializers.py](ivy_tests/test_ivy/test_stateful/test_initializers.py)
- [ivy_tests/test_ivy/test_stateful/test_layers.py](ivy_tests/test_ivy/test_stateful/test_layers.py)
- [ivy_tests/test_ivy/test_stateful/test_modules.py](ivy_tests/test_ivy/test_stateful/test_modules.py)
- [ivy_tests/test_ivy/test_stateful/test_norms.py](ivy_tests/test_ivy/test_stateful/test_norms.py)
- [ivy_tests/test_ivy/test_stateful/test_optimizers.py](ivy_tests/test_ivy/test_stateful/test_optimizers.py)
- [ivy_tests/test_ivy/test_stateful/test_sequential.py](ivy_tests/test_ivy/test_stateful/test_sequential.py)
- [pyproject.toml](pyproject.toml)

</details>



This glossary defines the core technical terms, abbreviations, and domain-specific concepts used throughout the Ivy codebase. It serves as a reference for engineers to understand how high-level ML concepts are mapped to specific implementation details in Ivy.

## Core Concepts & Data Structures

### Ivy Array (`ivy.Array`)
A unified array class that wraps a backend-specific native array (e.g., `torch.Tensor`, `tf.Tensor`). It provides a consistent interface for operations regardless of the active backend.
*   **Implementation**: Defined as a placeholder in `ivy/__init__.py` and implemented as a wrapper around `NativeArray`. [ivy/__init__.py:80-81]().
*   **Data Flow**: When a function is called, `inputs_to_native_arrays` extracts the underlying native tensor, and `outputs_to_ivy_arrays` wraps the result back into an `ivy.Array`. [ivy/func_wrapper.py:22-25]().

### Ivy Container (`ivy.Container`)
A recursive, dictionary-like data structure used to handle nested collections of arrays (e.g., model weights, batches of data).
*   **Implementation**: [ivy/__init__.py:76-77]().
*   **Key Feature**: `handle_nestable` allows functional API calls to be automatically mapped over every leaf in a container. [ivy/func_wrapper.py:33](), [ivy/functional/ivy/general.py:44]().

### Native Array (`ivy.NativeArray`)
The raw tensor object belonging to a specific backend framework (e.g., `tf.Tensor` in TensorFlow).
*   **Implementation**: Defined as a type placeholder. [ivy/__init__.py:56-57]().
*   **Detection**: Each backend implements `is_native_array` to identify its own tensor types. [ivy/functional/backends/tensorflow/general.py:27-35]().

### Backend Dispatch
The mechanism by which Ivy routes a call from the unified `ivy.functional` namespace to a specific framework implementation (e.g., `ivy.functional.backends.torch`).
*   **Logic**: Managed via `current_backend` and the `backend_stack`. [ivy/functional/ivy/general.py:32]().

---

## The Function Wrapping Pipeline

Ivy uses a chain of decorators defined in `FN_DECORATORS` to standardize behavior across all backend functions.

### Function Wrapping Flow
"Natural Language Space" -> "Code Entity Space"

```mermaid
graph TD
    A["Call ivy.add(x, y)"] --> B["_wrap_function in backend handler"]
    B --> C["FN_DECORATORS Chain"]
    
    subgraph "Decorator Pipeline [ivy/func_wrapper.py]"
        C1["handle_nestable"] --> C2["inputs_to_native_arrays"]
        C2 --> C3["infer_dtype"]
        C3 --> C4["Backend Implementation (e.g. tf.add)"]
        C4 --> C5["outputs_to_ivy_arrays"]
    end
    
    C5 --> D["Return ivy.Array"]
```
**Sources:** [ivy/func_wrapper.py:17-39](), [ivy/functional/ivy/general.py:35-50]()

---

## Framework Frontends

Frontends allow users to run code written in other frameworks (like PyTorch or NumPy) using Ivy as the execution engine.

### Frontend Tensor Wrappers
Classes that mimic the API of native framework tensors but store data as `ivy.Array`.
*   **`torch.Tensor` Frontend**: Wraps `ivy.Array` and implements PyTorch-specific methods like `.add_()` or `.reshape()`. [ivy/functional/frontends/torch/tensor.py:20-37]().
*   **`tf.EagerTensor` Frontend**: Equivalent for TensorFlow. [ivy/functional/frontends/tensorflow/tensor.py]().

### Frontend Mapping Diagram
"Natural Language Space" -> "Code Entity Space"

```mermaid
graph LR
    subgraph "User Code"
        UC["torch.add(a, b)"]
    end

    subgraph "Frontend Layer [ivy/functional/frontends/torch/]"
        UC --> F_OP["add() in elementwise.py"]
        F_OP --> F_WRAP["to_ivy_arrays_and_back"]
    end

    subgraph "Ivy Core"
        F_WRAP --> IVY_OP["ivy.add()"]
        IVY_OP --> BACKEND["ivy.functional.backends.torch.add()"]
    end
```
**Sources:** [ivy/functional/frontends/torch/tensor.py:163-165](), [ivy/func_wrapper.py:39]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Inplace Update** | Modifying an array's buffer directly. Handled via `ivy.inplace_update`. | [ivy/functional/frontends/torch/tensor.py:188]() |
| **Dtype Promotion** | The logic for determining the result type when operating on two different dtypes. | [ivy/functional/ivy/general.py:152-168]() |
| **Precise Mode** | A mode that uses a promotion table to avoid precision loss (e.g., keeping float64). | [ivy/functional/ivy/general.py:79-98]() |
| **Trace Graph** | Compiling a sequence of Ivy operations into a static computational graph. | [ivy_tests/test_ivy/helpers/function_testing.py:54-56]() |
| **Handle Out** | The logic for supporting the `out` argument found in NumPy/PyTorch. | [ivy/func_wrapper.py:28]() |
| **Compositional** | A function implemented using other Ivy functions rather than a native backend op. | [ivy/functional/ivy/data_type.py:158-163]() |

---

## Testing & Infrastructure

### Test Flags (`FunctionTestFlags`)
A dataclass used in the testing suite to parameterize how a function is tested (e.g., as a variable, with a container, or using a specific device).
*   **Implementation**: [ivy_tests/test_ivy/helpers/function_testing.py:23-24]().

### Backend Handler (`BackendHandler`)
A context manager used in tests to switch the active framework dynamically.
*   **Usage**: `with BackendHandler.update_backend(backend):`. [ivy_tests/test_ivy/helpers/function_testing.py:41-56]().

### Hypothesis Strategies
Custom data generators for property-based testing.
*   **`dtype_and_values`**: Generates a valid combination of dtypes and corresponding array values. [ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py:71-75]().

**Sources:**
- `ivy/__init__.py`
- `ivy/func_wrapper.py`
- `ivy/functional/ivy/general.py`
- `ivy/functional/frontends/torch/tensor.py`
- `ivy_tests/test_ivy/helpers/function_testing.py`
- `ivy/functional/backends/tensorflow/general.py`