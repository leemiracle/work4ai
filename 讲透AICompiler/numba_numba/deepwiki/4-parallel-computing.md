<!-- source: DeepWiki mcp.deepwiki.com · repo numba/numba · page 4 Parallel Computing · fetched 2026-11-17 -->

# Parallel Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer/threading_implementation.rst](docs/source/developer/threading_implementation.rst)
- [docs/source/user/threading-layer.rst](docs/source/user/threading-layer.rst)
- [numba/_pymodule.h](numba/_pymodule.h)
- [numba/core/typing/setdecl.py](numba/core/typing/setdecl.py)
- [numba/cpython/setobj.py](numba/cpython/setobj.py)
- [numba/np/ufunc/_num_threads.c](numba/np/ufunc/_num_threads.c)
- [numba/np/ufunc/gufunc_scheduler.cpp](numba/np/ufunc/gufunc_scheduler.cpp)
- [numba/np/ufunc/gufunc_scheduler.h](numba/np/ufunc/gufunc_scheduler.h)
- [numba/np/ufunc/omppool.cpp](numba/np/ufunc/omppool.cpp)
- [numba/np/ufunc/parallel.py](numba/np/ufunc/parallel.py)
- [numba/np/ufunc/tbbpool.cpp](numba/np/ufunc/tbbpool.cpp)
- [numba/np/ufunc/workqueue.c](numba/np/ufunc/workqueue.c)
- [numba/np/ufunc/workqueue.h](numba/np/ufunc/workqueue.h)
- [numba/parfors/parfor.py](numba/parfors/parfor.py)
- [numba/tests/doc_examples/test_parallel_chunksize.py](numba/tests/doc_examples/test_parallel_chunksize.py)
- [numba/tests/support.py](numba/tests/support.py)
- [numba/tests/test_interpreter.py](numba/tests/test_interpreter.py)
- [numba/tests/test_mixed_tuple_unroller.py](numba/tests/test_mixed_tuple_unroller.py)
- [numba/tests/test_parfors.py](numba/tests/test_parfors.py)
- [numba/tests/test_parfors_passes.py](numba/tests/test_parfors_passes.py)
- [numba/tests/test_sets.py](numba/tests/test_sets.py)
- [numba/tests/test_stencils.py](numba/tests/test_stencils.py)

</details>



This page documents Numba's automatic parallelization capabilities, which allow efficient multi-core execution of Python and NumPy code. It covers the architecture of the parallelization system, the transformation of data-parallel patterns into parallel regions (parfors), and the underlying threading infrastructure.

## Overview

Numba's parallel computing system is activated by the `parallel=True` keyword argument in the `@jit` or `@njit` decorators. It automatically transforms data-parallel operations—such as NumPy array math, ufuncs, and explicit `prange` loops—into a specialized Intermediate Representation (IR) node called a `Parfor` [[numba/parfors/parfor.py:5-14]]().

The system relies on three major subsystems:
1.  **Array Analysis**: A symbolic reasoning engine that proves array shapes are compatible, enabling safe fusion and parallelization [[numba/parfors/parfor.py:89-92]]().
2.  **Parfor Transformations**: A series of compiler passes that identify parallel patterns, fuse adjacent loops, and optimize data access [[numba/parfors/parfor.py:7-10]]().
3.  **Threading Backends**: Low-level execution engines (TBB, OpenMP, or a built-in Workqueue) that manage thread pools and task scheduling [[docs/source/user/threading-layer.rst:20-27]]().

### System Architecture

The following diagram illustrates the flow from Python source to parallel execution backends.

```mermaid
graph TD
    subgraph "Compilation Pipeline"
        A["Python Source"] --> B["Numba IR"]
        B --> C["Type Inference"]
        C --> D["Array Analysis"]
        D --> E["Parfor Pass"]
        E --> F["Parfor Fusion"]
        F --> G["Parfor Lowering"]
    end

    subgraph "Runtime Execution"
        G --> H["GUFunc Kernel"]
        H --> I["Thread Scheduler"]
        I --> J["Threading Backend"]
        J --> K1["TBB"]
        J --> K2["OpenMP"]
        J --> K3["Workqueue"]
    end

    style E fill:none
    style F fill:none
    style G fill:none
```
**Sources:** [[numba/parfors/parfor.py:6-14]](), [[numba/np/ufunc/parallel.py:49-72]](), [[docs/source/user/threading-layer.rst:20-27]]()

## Parallel For-Loops (Parfors)

The `Parfor` is a high-level IR node representing a data-parallel loop nest [[numba/parfors/parfor.py:6-10]](). Unlike standard Python loops, `Parfor` nodes explicitly encode the iteration space and are designed for transformation into multi-threaded kernels.

The transformation pipeline involves:
*   **Pattern Recognition**: Identifying NumPy functions (e.g., `np.dot`, `np.sum`) and converting them to `Parfor` nodes [[numba/parfors/parfor.py:131-163]]().
*   **Loop Fusion**: Combining multiple `Parfor` nodes into a single loop to improve cache locality and reduce synchronization overhead [[numba/parfors/parfor.py:9-10]]().
*   **Stencil Optimization**: Special handling for stencil patterns via `StencilPass` [[numba/parfors/parfor.py:37-37]]().

For details, see [Parallel For-Loops (Parfors)](#4.1).

**Sources:** [[numba/parfors/parfor.py:1-14]](), [[numba/parfors/parfor.py:131-163]](), [[numba/parfors/parfor.py:37-37]]()

## Array Analysis System

Array analysis is the mathematical foundation of Numba's parallelizer. It uses symbolic reasoning to track relationships between array dimensions [[numba/parfors/parfor.py:89-92]](). This system allows Numba to:
*   Verify that arrays in an expression like `A + B` have the same shape without knowing the exact runtime dimensions.
*   Insert `assert_equiv` checks to ensure runtime safety [[numba/parfors/parfor.py:92-92]]().
*   Inform the fusion pass when two parallel regions share the same iteration space.

For details, see [Array Analysis System](#4.2).

**Sources:** [[numba/parfors/parfor.py:89-99]]()

## Parfor Lowering and Code Generation

Lowering transforms high-level `Parfor` nodes into LLVM-compatible instructions. This process extracts the loop body into a kernel suitable for parallel execution.

Key steps in lowering include:
*   **GUFunc Generation**: The body of the parfor is extracted into a "Generalized Universal Function" kernel [[numba/np/ufunc/parallel.py:49-72]]().
*   **Scheduling**: Code is generated to call `numba_parallel_for`, which invokes the underlying scheduler to distribute work across threads [[numba/np/ufunc/parallel.py:140-143]]().
*   **GIL Management**: The parallel wrapper handles ensuring the GIL is released/acquired correctly during thread dispatch [[numba/np/ufunc/parallel.py:125-127]]().

For details, see [Parfor Lowering and Code Generation](#4.3).

**Sources:** [[numba/np/ufunc/parallel.py:49-176]]()

## Threading Backends

Numba abstracts the underlying hardware concurrency through a "Threading Layer". Users can select between different backends via the `NUMBA_THREADING_LAYER` environment variable or `numba.config.THREADING_LAYER` [[docs/source/user/threading-layer.rst:50-52]]().

| Backend | Requirements | Best For |
| :--- | :--- | :--- |
| `tbb` | `tbb` package installed [[docs/source/user/threading-layer.rst:30-33]]() | Complex workloads, Intel CPUs |
| `omp` | OpenMP runtime (e.g., `libgomp`) [[docs/source/user/threading-layer.rst:29-29]]() | Standard Linux/Windows environments |
| `workqueue` | None (Built-in) [[docs/source/user/threading-layer.rst:28-28]]() | Lightweight tasks, zero dependencies |

For details, see [Threading Backends](#4.4).

**Sources:** [[docs/source/user/threading-layer.rst:20-38]](), [[docs/source/user/threading-layer.rst:142-160]]()

## Code Entity Map

The following diagram maps high-level parallel concepts to the specific classes and functions in the Numba codebase.

```mermaid
graph LR
    subgraph "Logic Space"
        L1["IR Transformation"]
        L2["Shape Reasoning"]
        L3["LLVM Generation"]
        L4["Thread Management"]
    end

    subgraph "Code Space"
        C1["Parfor"]
        C2["array_analysis"]
        C3["ParallelUFuncBuilder"]
        C4["numba_parallel_for"]
    end

    L1 --- C1
    L2 --- C2
    L3 --- C3
    L4 --- C4

    subgraph "File Locations"
        F1["numba/parfors/parfor.py"]
        F2["numba/parfors/array_analysis.py"]
        F3["numba/np/ufunc/parallel.py"]
        F4["numba/np/ufunc/workqueue.c"]
    end

    C1 --- F1
    C2 --- F2
    C3 --- F3
    C4 --- F4
```
**Sources:** [[numba/parfors/parfor.py:6-33]](), [[numba/np/ufunc/parallel.py:140-160]](), [[numba/np/ufunc/parallel.py:181-181]]()

---

