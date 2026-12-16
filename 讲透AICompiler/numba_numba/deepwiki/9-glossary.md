<!-- source: DeepWiki mcp.deepwiki.com · repo numba/numba · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/Bug_report.md](.github/ISSUE_TEMPLATE/Bug_report.md)
- [.github/ISSUE_TEMPLATE/Feature_request.md](.github/ISSUE_TEMPLATE/Feature_request.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.readthedocs.yml](.readthedocs.yml)
- [CHANGE_LOG](CHANGE_LOG)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.rst](README.rst)
- [buildscripts/condarecipe.local/meta.yaml](buildscripts/condarecipe.local/meta.yaml)
- [buildscripts/incremental/setup_conda_environment.cmd](buildscripts/incremental/setup_conda_environment.cmd)
- [buildscripts/incremental/setup_conda_environment.sh](buildscripts/incremental/setup_conda_environment.sh)
- [docs/_static/numba-white-icon-rgb.svg](docs/_static/numba-white-icon-rgb.svg)
- [docs/environment.yml](docs/environment.yml)
- [docs/source/_ext/ghfiles.py](docs/source/_ext/ghfiles.py)
- [docs/source/cuda/cuda_array_interface.rst](docs/source/cuda/cuda_array_interface.rst)
- [docs/source/cuda/external-memory.rst](docs/source/cuda/external-memory.rst)
- [docs/source/cuda/fastmath.rst](docs/source/cuda/fastmath.rst)
- [docs/source/cuda/overview.rst](docs/source/cuda/overview.rst)
- [docs/source/developer/architecture.rst](docs/source/developer/architecture.rst)
- [docs/source/developer/generators.rst](docs/source/developer/generators.rst)
- [docs/source/developer/live_variable_analysis.rst](docs/source/developer/live_variable_analysis.rst)
- [docs/source/developer/numba-runtime.rst](docs/source/developer/numba-runtime.rst)
- [docs/source/developer/rewrites.rst](docs/source/developer/rewrites.rst)
- [docs/source/glossary.rst](docs/source/glossary.rst)
- [docs/source/reference/aot-compilation.rst](docs/source/reference/aot-compilation.rst)
- [docs/source/reference/deprecation.rst](docs/source/reference/deprecation.rst)
- [docs/source/release/0.59.0-notes.rst](docs/source/release/0.59.0-notes.rst)
- [docs/source/release/0.61.0-notes.rst](docs/source/release/0.61.0-notes.rst)
- [docs/source/user/5minguide.rst](docs/source/user/5minguide.rst)
- [docs/source/user/installing.rst](docs/source/user/installing.rst)
- [docs/source/user/jit.rst](docs/source/user/jit.rst)
- [docs/source/user/performance-tips.rst](docs/source/user/performance-tips.rst)
- [docs/source/user/pycc.rst](docs/source/user/pycc.rst)
- [docs/source/user/troubleshoot.rst](docs/source/user/troubleshoot.rst)
- [docs/upcoming_changes/10618.performance.rst](docs/upcoming_changes/10618.performance.rst)
- [numba/__init__.py](numba/__init__.py)
- [numba/core/boxing.py](numba/core/boxing.py)
- [numba/core/bytecode.py](numba/core/bytecode.py)
- [numba/core/byteflow.py](numba/core/byteflow.py)
- [numba/core/cgutils.py](numba/core/cgutils.py)
- [numba/core/controlflow.py](numba/core/controlflow.py)
- [numba/core/datamodel/models.py](numba/core/datamodel/models.py)
- [numba/core/debuginfo.py](numba/core/debuginfo.py)
- [numba/core/fastmathpass.py](numba/core/fastmathpass.py)
- [numba/core/interpreter.py](numba/core/interpreter.py)
- [numba/core/ir.py](numba/core/ir.py)
- [numba/core/lowering.py](numba/core/lowering.py)
- [numba/core/object_mode_passes.py](numba/core/object_mode_passes.py)
- [numba/core/sigutils.py](numba/core/sigutils.py)
- [numba/core/transforms.py](numba/core/transforms.py)
- [numba/core/typeinfer.py](numba/core/typeinfer.py)
- [numba/core/types/__init__.py](numba/core/types/__init__.py)
- [numba/core/types/abstract.py](numba/core/types/abstract.py)
- [numba/core/types/abstract.pyi](numba/core/types/abstract.pyi)
- [numba/core/types/function_type.py](numba/core/types/function_type.py)
- [numba/core/types/scalars.py](numba/core/types/scalars.py)
- [numba/core/typing/setdecl.py](numba/core/typing/setdecl.py)
- [numba/core/withcontexts.py](numba/core/withcontexts.py)
- [numba/cpython/setobj.py](numba/cpython/setobj.py)
- [numba/cuda/api.py](numba/cuda/api.py)
- [numba/cuda/codegen.py](numba/cuda/codegen.py)
- [numba/cuda/compiler.py](numba/cuda/compiler.py)
- [numba/cuda/cudadrv/devicearray.py](numba/cuda/cudadrv/devicearray.py)
- [numba/cuda/cudadrv/driver.py](numba/cuda/cudadrv/driver.py)
- [numba/cuda/decorators.py](numba/cuda/decorators.py)
- [numba/cuda/dispatcher.py](numba/cuda/dispatcher.py)
- [numba/cuda/target.py](numba/cuda/target.py)
- [numba/cuda/tests/cudadrv/test_linker.py](numba/cuda/tests/cudadrv/test_linker.py)
- [numba/cuda/tests/cudapy/test_cuda_array_interface.py](numba/cuda/tests/cudapy/test_cuda_array_interface.py)
- [numba/cuda/tests/cudapy/test_debuginfo.py](numba/cuda/tests/cudapy/test_debuginfo.py)
- [numba/cuda/tests/cudapy/test_dispatcher.py](numba/cuda/tests/cudapy/test_dispatcher.py)
- [numba/cuda/tests/cudapy/test_inspect.py](numba/cuda/tests/cudapy/test_inspect.py)
- [numba/cuda/tests/cudapy/test_ipc.py](numba/cuda/tests/cudapy/test_ipc.py)
- [numba/cuda/tests/cudapy/test_lineinfo.py](numba/cuda/tests/cudapy/test_lineinfo.py)
- [numba/cuda/tests/cudapy/test_optimization.py](numba/cuda/tests/cudapy/test_optimization.py)
- [numba/misc/help/inspector.py](numba/misc/help/inspector.py)
- [numba/np/ufunc/array_exprs.py](numba/np/ufunc/array_exprs.py)
- [numba/parfors/parfor.py](numba/parfors/parfor.py)
- [numba/tests/support.py](numba/tests/support.py)
- [numba/tests/test_controlflow.py](numba/tests/test_controlflow.py)
- [numba/tests/test_debuginfo.py](numba/tests/test_debuginfo.py)
- [numba/tests/test_deprecations.py](numba/tests/test_deprecations.py)
- [numba/tests/test_fastmath.py](numba/tests/test_fastmath.py)
- [numba/tests/test_flow_control.py](numba/tests/test_flow_control.py)
- [numba/tests/test_interpreter.py](numba/tests/test_interpreter.py)
- [numba/tests/test_mixed_tuple_unroller.py](numba/tests/test_mixed_tuple_unroller.py)
- [numba/tests/test_nrt.py](numba/tests/test_nrt.py)
- [numba/tests/test_parfors.py](numba/tests/test_parfors.py)
- [numba/tests/test_parfors_passes.py](numba/tests/test_parfors_passes.py)
- [numba/tests/test_sets.py](numba/tests/test_sets.py)
- [numba/tests/test_stencils.py](numba/tests/test_stencils.py)
- [numba/tests/test_try_except.py](numba/tests/test_try_except.py)
- [numba/tests/test_typenames.py](numba/tests/test_typenames.py)
- [numba/tests/test_withlifting.py](numba/tests/test_withlifting.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides definitions for codebase-specific terminology, architectural components, and domain concepts used throughout the Numba project.

## Purpose and Scope

The Numba codebase involves a complex interaction between Python's high-level semantics, an intermediate compiler representation (IR), and low-level machine code generation via LLVM. This glossary serves as a technical reference for onboarding engineers to navigate terms ranging from bytecode analysis to hardware-specific implementations like CUDA and SVML.

## Core Compilation Terms

### Bytecode Analysis
The process of transforming Python bytecode into Numba Intermediate Representation (IR). This involves simulating the Python stack to resolve data flow and control flow.
*   **Implementation**: `Flow` in [numba/core/byteflow.py:75-79]().
*   **Key Class**: `Interpreter` in [numba/core/interpreter.py:1-20]().

### IR (Intermediate Representation)
A collection of classes representing the state of a Python function in a format suitable for compiler optimizations. It consists of `Block` objects containing a sequence of `Stmt` (Statement) objects.
*   **Definition**: [numba/core/ir.py:1-20]().

### Nopython Mode
A compilation mode where Numba generates code that does not rely on the Python C-API. If any part of the function cannot be compiled to machine code without the Python runtime, compilation fails.
*   **Usage**: Triggered via `@njit` or `@jit(nopython=True)` [numba/__init__.py:87-88]().

### Object Mode
A fallback compilation mode where Numba handles values as Python objects and uses the Python C-API for operations. This mode is generally slower but supports more Python features.
*   **Reference**: [numba/core/withcontexts.py:1-15]().

### Dispatcher
The entry point for a JIT-compiled function. It manages multiple "overloads" (specialized versions of the function for different input types) and handles the selection of the best version for a given set of arguments.
*   **C-Extension**: `numba._dispatcher` [setup.py:162-168]().
*   **Python Interface**: `Dispatcher` and `Dispatcher.overloads` [numba/tests/test_parfors.py:159-159]().

---
**Sources**: [numba/core/byteflow.py:75-79](), [numba/core/interpreter.py:1-20](), [numba/__init__.py:87-88](), [setup.py:162-168](), [numba/tests/test_parfors.py:159-159]().

## Parallel Computing Concepts

### Parfor (Parallel For)
A high-level IR node representing a data-parallel loop. Parfors are generated from NumPy array expressions or explicit `prange` loops.
*   **Implementation**: [numba/parfors/parfor.py:1-14]().
*   **Key Function**: `init_prange` used as a sentinel for initialization blocks [numba/parfors/parfor.py:116-118]().

### Array Analysis
A compiler pass that reasons about array shapes and dimensions to ensure parallel safety and optimize memory allocations. It uses symbolic reasoning to track equalities between array dimensions.
*   **Implementation**: [numba/parfors/array_analysis.py:1-20]().

### Threading Layer
The backend library used to execute parallel code. Numba supports TBB, OpenMP, and a built-in Workqueue.
*   **Selection**: Controlled via `numba.np.ufunc.threading_layer()` [numba/__init__.py:91-94]().
*   **Conda Requirements**: [buildscripts/condarecipe.local/meta.yaml:40-48]().

### Natural Language to Code Entity: Parallel Pipeline
The following diagram maps the logical stages of parallelization to specific code entities.

```mermaid
graph TD
    subgraph "ParallelPipeline"
        A["Python_prange/NumPy_Call"] -- "Bytecode_Analysis" --> B["Interpreter.interpret()"]
        B -- "IR_Generation" --> C["numba.core.ir.FunctionIR"]
        C -- "ParforPass" --> D["numba.parfors.parfor.Parfor"]
        D -- "Array_Analysis" --> E["numba.parfors.array_analysis.ArrayAnalysis"]
        E -- "Lowering" --> F["numba.parfors.parfor.sequential_parfor_lowering"]
        F -- "LLVM" --> G["llvmlite.ir.Module"]
    end
```
**Sources**: [numba/parfors/parfor.py:1-118](), [numba/core/interpreter.py:1-20](), [numba/parfors/array_analysis.py:1-20](), [numba/__init__.py:91-94]().

## Memory Management

### NRT (Numba Runtime)
A small C library used by Numba to manage memory, specifically providing reference counting for arrays and other heap-allocated objects in `nopython` mode.
*   **C-Extension**: `numba._helperlib` [setup.py:170-186]().
*   **Testing**: `MemoryLeakMixin` and `numba.tests.test_nrt` [numba/tests/test_parfors.py:45-45]().

### Boxing / Unboxing
The process of converting between Python objects (boxed) and Numba's internal native representation (unboxed).
*   **API**: `unbox` and `NativeValue` [numba/tests/test_parfors.py:34-35]().

---
**Sources**: [setup.py:170-186](), [numba/tests/test_parfors.py:34-45]().

## CUDA Specifics

### DeviceNDArray
A GPU-resident array that mirrors the NumPy `ndarray` interface but stores data in CUDA device memory.
*   **Implementation**: `DeviceNDArrayBase` in [numba/cuda/cudadrv/devicearray.py:62-118]().

### CUDA Driver Bridge
The interface between Numba and the CUDA Driver API (`libcuda.so` or `nvcuda.dll`).
*   **Implementation**: `Driver` class in [numba/cuda/cudadrv/driver.py:212-232]().
*   **Loading Logic**: `find_driver()` in [numba/cuda/cudadrv/driver.py:168-171]().

### CUDA Array Interface
A standard protocol for sharing GPU memory between different libraries (e.g., Numba, PyTorch, CuPy) without copying.
*   **Implementation**: `__cuda_array_interface__` property in [numba/cuda/cudadrv/devicearray.py:120-139]().

### Natural Language to Code Entity: CUDA Execution
Mapping of CUDA concepts to their implementation files and classes.

```mermaid
graph LR
    subgraph "CUDARuntimeSpace"
        A["Device_Management"] --> B["numba/cuda/cudadrv/devices.py"]
        C["Memory_Allocation"] --> D["numba/cuda/cudadrv/driver.py:Driver.memalloc()"]
        E["Kernel_Compilation"] --> F["numba/cuda/compiler.py:CUDACompiler"]
    end
    
    subgraph "DataEntities"
        G["GPU_Array"] --> H["numba/cuda/cudadrv/devicearray.py:DeviceNDArray"]
        I["Context_Management"] --> J["numba/cuda/cudadrv/driver.py:Driver.get_context()"]
    end
```
**Sources**: [numba/cuda/cudadrv/devicearray.py:62-139](), [numba/cuda/cudadrv/driver.py:168-232](), [numba/cuda/compiler.py:119-150]().

## Build and Infrastructure

### llvmlite
A lightweight Python wrapper around LLVM. Numba uses `llvmlite` for all code generation and JIT execution.
*   **Version Requirements**: [setup.py:26-27](), [numba/__init__.py:147-148]().

### SVML (Short Vector Math Library)
An Intel library providing optimized vector implementations of math functions (e.g., `sin`, `exp`).
*   **Loading**: `_try_enable_svml` in [numba/__init__.py:185-214]().

### Conda Recipe
The configuration for building Numba packages, defining hard and optional dependencies.
*   **Location**: [buildscripts/condarecipe.local/meta.yaml:1-63]().

### Incremental Setup
Scripts used in CI to establish reproducible environments for testing different Python and NumPy version combinations.
*   **Location**: [buildscripts/incremental/setup_conda_environment.sh:1-110]().

---
**Sources**: [setup.py:26-27](), [numba/__init__.py:147-214](), [buildscripts/condarecipe.local/meta.yaml:1-63](), [buildscripts/incremental/setup_conda_environment.sh:1-110]().