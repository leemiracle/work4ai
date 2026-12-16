<!-- source: DeepWiki mcp.deepwiki.com · repo tinygrad/tinygrad · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/developer/am.md](docs/developer/am.md)
- [docs/developer/developer.md](docs/developer/developer.md)
- [docs/developer/uop.md](docs/developer/uop.md)
- [docs/tinygpu.md](docs/tinygpu.md)
- [extra/gemm/triton_nv_matmul.py](extra/gemm/triton_nv_matmul.py)
- [mkdocs.yml](mkdocs.yml)
- [sz.py](sz.py)
- [test/external/external_benchmark_multitensor_allreduce.py](test/external/external_benchmark_multitensor_allreduce.py)
- [test/external/external_llm_eval.py](test/external/external_llm_eval.py)
- [test/external/external_test_simple_tokenizer.py](test/external/external_test_simple_tokenizer.py)
- [test/external/process_replay/README.md](test/external/process_replay/README.md)
- [test/external/process_replay/local.sh](test/external/process_replay/local.sh)
- [test/external/process_replay/reset.py](test/external/process_replay/reset.py)
- [test/null/test_schedule.py](test/null/test_schedule.py)
- [test/null/test_tensor_uop_mixin.py](test/null/test_tensor_uop_mixin.py)
- [tinygrad/mixin/__init__.py](tinygrad/mixin/__init__.py)
- [tinygrad/mixin/elementwise.py](tinygrad/mixin/elementwise.py)
- [tinygrad/mixin/rand.py](tinygrad/mixin/rand.py)
- [tinygrad/tensor.py](tinygrad/tensor.py)

</details>



This page introduces tinygrad: its purpose as a minimal neural network framework, its central design philosophy of lazy evaluation via a unified UOp graph, and a map of all major subsystems. Detailed documentation for each area is covered in child pages. For walkthrough usage and environment setup, see [Quick Start Guide](#1.1). For the compilation pipeline in depth, see [System Architecture](#1.2).

---

## What is tinygrad?

tinygrad is an end-to-end deep learning stack. It provides a `Tensor` library with autograd, an intermediate representation (IR) and compiler that fuse and lower kernels, JIT graph execution, and standard neural network primitives such as `nn`, `optim`, and `datasets`. The project emphasizes being minimal and hackable, focusing on reducing complexity and enhancing readability.

The primary entry point for users is the `Tensor` class implemented in `tinygrad/tensor.py`. The `Tensor` class offers a multi-dimensional matrix abstraction with support for lazy evaluation and automatic differentiation [tinygrad/tensor.py:44-146]().

Supported accelerators and devices are implemented with modularity, allowing easy backend addition. Common devices include:

| Device  | Backend file                       | Description                    |
|---------|----------------------------------|--------------------------------|
| METAL   | `tinygrad/runtime/ops_metal.py`  | Apple GPU support              |
| AMD     | `tinygrad/runtime/ops_amd.py`    | AMD GPUs via KFD               |
| NV      | `tinygrad/runtime/ops_nv.py`     | NVIDIA user-space driver       |
| CUDA    | `tinygrad/runtime/ops_cuda.py`   | CUDA runtime                  |
| CPU     | `tinygrad/runtime/ops_cpu.py`    | Reference CPU implementation  |
| WEBGPU  | `tinygrad/runtime/ops_webgpu.py` | WebGPU support                |

Sources: [tinygrad/tensor.py:44-146](), [tinygrad/uop/ops.py:1-123]()

---

## Core Design: Lazy Evaluation via Unified Operation Graph (UOp)

tinygrad’s computations are **lazy**: tensor operations like addition and matrix multiplication build an internal computation graph instead of running immediately.

At the core is the **UOp (Unified Operation)** graph node. Each `Tensor` contains a reference to a `UOp` describing its computation in a compact, immutable DAG [tinygrad/tensor.py:15-33](). This allows fusion, optimization, and delayed execution.

### UOp Node Structure

| Field   | Description                                                        |
|---------|-------------------------------------------------------------------|
| `op`    | Operation kind (from `Ops` enum, e.g., `ADD`, `SINK`, `CONST`) [tinygrad/uop/ops.py:5-40]() |
| `dtype` | Data type of the output                                           |
| `src`   | Tuple of input `UOp` nodes forming the inputs                     |
| `arg`   | Operation-specific metadata or constants                          |

UOps are interned and deduplicated to enable structural sharing and efficient rewriting.

### Pattern Matching and Graph Rewrites

tinygrad features a powerful **pattern matcher** (`PatternMatcher`) and graph rewrite engine (`graph_rewrite`) over UOps. These tools perform:

- Algebraic simplifications [tinygrad/uop/symbolic.py:10-110]()
- Device-specific lowering and kernel fusion [tinygrad/schedule/rangeify.py:1-139]()

This unified IR and rewriting system underpin core compiler optimizations.

For full details, see the [UOp Graph System](#3).

Sources: [tinygrad/tensor.py:15-33](), [tinygrad/uop/ops.py:1-123](), [tinygrad/uop/symbolic.py:10-110](), [tinygrad/schedule/rangeify.py:1-139]()

---

## System Architecture

tinygrad’s architecture is layered to clearly separate user-facing APIs, graph IR, compilation, execution, and device backends:

Diagram: "System Architecture Layering"
```mermaid
graph TD
    subgraph "User Interface Layer"
        Tensor["Tensor\n(tinygrad/tensor.py)"]
        NN["Neural Networks\n(tinygrad/nn/)"]
        Optim["Optimizers\n(tinygrad/nn/optim.py)"]
    end
    
    subgraph "Computation Graph Layer"
        UOp["UOp IR\n(tinygrad/uop/ops.py)"]
    end
    
    subgraph "Compilation Pipeline"
        Schedule["Schedule Creation\n(tinygrad/schedule/)"]
        Rangeify["Rangeify\n(tinygrad/schedule/rangeify.py)"]
    end
    
    subgraph "Execution & Realization Layer"
        RunLinear["run_linear()\n(tinygrad/engine/realize.py)"]
        Buffer["Buffer\n(tinygrad/device.py)"]
    end
    
    subgraph "Hardware Backend Layer"
        Compiled["Compiled Device\n(tinygrad/device.py)"]
    end
    
    Tensor --> NN
    Tensor --> Optim
    Tensor -- "builds" --> UOp
    
    UOp -- "transformed by" --> Schedule
    Schedule -- "lowers to" --> Rangeify
    
    RunLinear -- "dispatches to" --> Buffer
    Buffer -- "allocated on" --> Compiled
```

Highlights:

- **User Layer**: The `Tensor` API with neural nets and optimizers provides familiar front-end Python interfaces [tinygrad/tensor.py:44-146]().

- **Graph Layer**: `UOp` IR captures lazy computations as DAGs of operations [tinygrad/uop/ops.py:10-120]().

- **Compilation Layer**: `Schedule` partitions the UOp graph into kernels; `Rangeify` transforms higher-level ops into loops and memory ops [tinygrad/schedule/rangeify.py:1-154]().

- **Execution Layer**: `run_linear` executes compiled kernels; `Buffer` manages device memory [tinygrad/engine/realize.py:10-50](), [tinygrad/device.py:1-40]().

- **Hardware Layer**: Abstracts devices and runtimes to execute device-specific code.

For more details, see the [System Architecture](#1.2) page.

Sources: [tinygrad/tensor.py:44-146](), [tinygrad/uop/ops.py:10-120](), [tinygrad/schedule/rangeify.py:1-154](), [tinygrad/engine/realize.py:10-50](), [tinygrad/device.py:1-40]()

---

## End-to-End Data Flow

When evaluating a tensor, tinygrad executes this pipeline:

Diagram: "Tensor Realization Data Flow"
```mermaid
flowchart TD
    A["Tensor.realize()\n(tinygrad/tensor.py)"] --> B["create_linear_with_vars()\n(tinygrad/schedule/)"];
    B --> C["run_linear()\n(tinygrad/engine/realize.py)"];
    C --> D["Device-specific Kernel Execution\n(tinygrad/runtime/)"];

    subgraph "tinygrad/tensor.py"
        A
    end

    subgraph "tinygrad/schedule/"
        B["create_linear_with_vars\n(tinygrad/schedule/)"]
    end

    subgraph "tinygrad/engine/realize.py"
        C["run_linear\n(tinygrad/engine/realize.py)"]
    end

    subgraph "tinygrad/runtime/"
        D["Runtime Execution\n(ops_*.py)"]
    end
```

1. **Realize**: Calling `Tensor.realize()` triggers the evaluation of the lazy `UOp` graph.

2. **Scheduling**: `create_linear_with_vars()` breaks the computation graph into kernel-sized units, managing dependencies and memory.

3. **Rangeify and Indexing**: Tensor operations are lowered into explicit loops and buffer accesses.

4. **Execution**: `run_linear()` dispatches compiled kernels to the hardware backend for execution.

This pipeline efficiently bridges user-level code to optimized hardware kernels.

Sources: [tinygrad/tensor.py:15-33](), [tinygrad/schedule/__init__.py:1-80](), [tinygrad/engine/realize.py:10-50]()

---

## Major Subsystems Overview

| Subsystem           | Location                            | Role                                               |
|---------------------|-----------------------------------|--------------------------------------------------|
| Tensor API          | `tinygrad/tensor.py`               | Multi-dimensional tensors, autograd               |
| UOp Graph IR       | `tinygrad/uop/`                   | Core intermediate representation                   |
| Scheduling         | `tinygrad/schedule/`              | Dependency analysis, kernel grouping               |
| Codegen            | `tinygrad/codegen/`               | Translating UOps to device source/machine code     |
| Symbolic Optimizer  | `tinygrad/uop/symbolic.py`        | Algebraic simplification and rewriting             |
| Neural Networks     | `tinygrad/nn/`                    | Layers, loss functions, training infrastructure     |
| Runtime Backends    | `tinygrad/runtime/`               | Device-specific kernel execution and memory        |
| JIT Compilation    | `tinygrad/function.py`, `tinygrad/engine/realize.py` | JIT kernel capture and optimized dispatch           |

Further subdivisions, tests, and tools are detailed in the child pages.

---

## Getting Started and Architecture Details

- **[Quick Start Guide](#1.1)** — Step-by-step usage examples to create tensors, run operations, and understand lazy evaluation.

- **[System Architecture](#1.2)** — Deep dive into the compilation pipeline: from `Tensor` graphs to hardware executable kernels.

---

This overview acts as a roadmap for new contributors and users to understand tinygrad’s fundamental architecture, design decisions, and major components. For practical usage and deep technical insights, please explore the corresponding child pages.

---

Sources: [tinygrad/tensor.py:44-146](), [tinygrad/uop/ops.py:1-123](), [tinygrad/uop/symbolic.py:10-110](), [tinygrad/schedule/rangeify.py:1-154](), [tinygrad/engine/realize.py:10-50](), [tinygrad/device.py:1-40](), [docs/developer/developer.md:1-42]()

---

