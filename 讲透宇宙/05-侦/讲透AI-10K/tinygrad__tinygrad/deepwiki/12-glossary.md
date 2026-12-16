<!-- source: DeepWiki mcp.deepwiki.com · repo tinygrad/tinygrad · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/null/test_attention.py](test/null/test_attention.py)
- [test/null/test_dtype_spec.py](test/null/test_dtype_spec.py)
- [test/null/test_linearizer_rewrite.py](test/null/test_linearizer_rewrite.py)
- [test/null/test_tensor.py](test/null/test_tensor.py)
- [tinygrad/codegen/__init__.py](tinygrad/codegen/__init__.py)
- [tinygrad/device.py](tinygrad/device.py)
- [tinygrad/dtype.py](tinygrad/dtype.py)
- [tinygrad/engine/jit.py](tinygrad/engine/jit.py)
- [tinygrad/engine/realize.py](tinygrad/engine/realize.py)
- [tinygrad/mixin/dtype.py](tinygrad/mixin/dtype.py)
- [tinygrad/runtime/ops_amd.py](tinygrad/runtime/ops_amd.py)
- [tinygrad/runtime/ops_cpu.py](tinygrad/runtime/ops_cpu.py)
- [tinygrad/runtime/ops_cuda.py](tinygrad/runtime/ops_cuda.py)
- [tinygrad/runtime/ops_disk.py](tinygrad/runtime/ops_disk.py)
- [tinygrad/runtime/ops_hip.py](tinygrad/runtime/ops_hip.py)
- [tinygrad/runtime/ops_metal.py](tinygrad/runtime/ops_metal.py)
- [tinygrad/runtime/ops_null.py](tinygrad/runtime/ops_null.py)
- [tinygrad/runtime/ops_nv.py](tinygrad/runtime/ops_nv.py)
- [tinygrad/runtime/ops_qcom.py](tinygrad/runtime/ops_qcom.py)
- [tinygrad/runtime/support/hcq2.py](tinygrad/runtime/support/hcq2.py)
- [tinygrad/schedule/indexing.py](tinygrad/schedule/indexing.py)
- [tinygrad/schedule/rangeify.py](tinygrad/schedule/rangeify.py)
- [tinygrad/uop/__init__.py](tinygrad/uop/__init__.py)
- [tinygrad/uop/ops.py](tinygrad/uop/ops.py)
- [tinygrad/uop/spec.py](tinygrad/uop/spec.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout tinygrad. It serves as a technical reference for navigating the relationship between mathematical abstractions and their implementation in code.

---

## 1. Core Abstractions

### Tensor
The primary user-facing class in tinygrad. A `Tensor` represents a multi-dimensional array with potential lazy computation. Internally, a `Tensor` wraps a `UOp` (Unified Operation) graph node which describes the computation needed to produce the tensor's data without immediately executing it. Actual data is stored in `Buffer` objects upon realization. Gradients are also tracked if autograd is used [tinygrad/tensor.py:10-13]().

### UOp (Unified Operation)
A universal intermediate representation (IR) building block of tinygrad. Each node in the computation graph is a `UOp` representing operations like ALU computations, memory LOAD/STORE, REDUCE operations, RANGE loops, WMMA tensor cores, CALLs, and PROGRAMs. `UOp` graphs form DAGs with deduplication to ensure that equivalent computations share nodes [tinygrad/uop/ops.py:17-127]().

### Buffer
A `Buffer` is a concrete memory allocation residing on a hardware device. It manages allocation, deallocation, and lifetime of device memory holding tensor data or intermediate results. Buffers can wrap preallocated memory or lazily allocate on demand [tinygrad/device.py:110-128](). Multi-device operations use `MultiBuffer` [tinygrad/device.py:97-105]().

### Device
An abstraction representing a hardware backend such as AMD, NVIDIA, Metal, CUDA, CPU, DSP, or WebGPU. The `Device` singleton manages all devices available in the environment, opening runtimes dynamically by importing their implementation modules (e.g., `ops_amd.py`, `ops_nv.py`) [tinygrad/device.py:22-63]().

Sources:
- [tinygrad/tensor.py:10-13]()
- [tinygrad/uop/ops.py:17-127]()
- [tinygrad/device.py:22-128]()

---

## 2. Domain Terms and Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **sint** | "Symbolic Int". An integer-like type that may be a Python `int` or a symbolic value represented by a `UOp`. Used for dynamic shapes and symbolic computation. | [tinygrad/uop/ops.py:74-75]() |
| **Realize** | The process of executing a `UOp` graph and storing the result into an allocated `Buffer`. Triggers computation on the hardware backend. | [tinygrad/engine/realize.py:9-9]() |
| **Lazy** | Execution model where tensor operations build a `UOp` graph without immediate data movement or computation. Execution happens only upon realization. | [tinygrad/tensor.py:19-20]() |
| **Movement Op** | Operations that modify the interpretation of tensor data without copying memory (e.g., `Reshape`, `Permute`, `Expand`, `Pad`, `Shrink`, `Flip`). | [tinygrad/schedule/rangeify.py:12-13]() |
| **HCQ (Hardware Command Queue)** | A low-level abstraction for pushing command packets directly to hardware GPUs or accelerators. Supports AMD PM4, NVIDIA QMD, Qualcomm PM commands. | [tinygrad/runtime/support/hcq2.py:6-32]() |
| **BEAM** | A heuristic search technique used during kernel optimization for exploring combinations of upcasts, vectorization, and unrolls to find low-cost compiled kernels. | [tinygrad/codegen/__init__.py:3-3]() |
| **Pattern Matcher** | Framework to match subgraphs of `UOp` graphs specified by `UPat` patterns and rewrite them via user-defined functions, enabling graph transforms and optimizations. | [tinygrad/uop/ops.py:10-10]() |
| **VIZ** | Visualization server used to display `UOp` graphs, steps of rewriting, kernel execution profiles, and timeline views for debugging. | [tinygrad/helpers.py:12-12]() |
| **JIT (Just In Time Compilation)** | System capturing groups of `UOp`s into a single compiled executable graph, enabling faster repeat execution of repeated workloads via `jit_lower`. | [tinygrad/engine/jit.py:24-37]() |
| **UPat** | Pattern language and object used for describing graph shapes in `UOp` pattern matching and graph rewrites. | [tinygrad/uop/ops.py:10-10]() |
| **rangeify** | The process of lowering tensor-level operations into loop-kernel form with explicit `RANGE` nodes, preparing for kernel generation and scheduling via `run_rangeify`. | [tinygrad/schedule/rangeify.py:11-11]() |
| **bufferize** | Allocation and substitution of concrete `Buffer` objects in place of abstract tensor ops inside the `UOp` computation graph. | [tinygrad/schedule/rangeify.py:11-11]() |
| **SQTT (Shader Query and Traversal Tool)** | AMD's GPU profiling tool integrated at runtime for tracing shader execution and performance counters. | [tinygrad/runtime/ops_amd.py:24-26]() |
| **TLSF (Two-Level Segregated Fit)** | Memory allocator used aggressively for efficient buffer allocation, minimizing fragmentation for GPU buffers. | [tinygrad/runtime/support/memory.py:1-1]() |
| **MXFP4** | A mixed precision floating-point data type (mixed exponent and mantissa bits), used for quantized low-bit datatypes in tensor computation. | [tinygrad/dtype.py:130-134]() |
| **weak dtypes** | DTypes with special priority used in early stages of IR graph construction (`weakint`, `weakfloat`). | [tinygrad/dtype.py:120-130]() |
| **AxisType** | Enum defining different levels of parallelism and axis categories for loops and ranges: `DEVICE`, `GLOBAL`, `LOCAL`, `WARP`, `WEAK`, `LOOP`, `UPCAST`. | [tinygrad/uop/ops.py:17-23]() |
| **process replay** | A testing and debugging mechanism that records and replays process-level operations and system calls to reproduce errors and validate results deterministically. | [.github/workflows/benchmark.yml:5-5]() |
| **tinybox** | Reference custom hardware platform used in continuous benchmarking and CI to measure performance and stability of tinygrad builds. | [.github/workflows/benchmark.yml:84-84]() |

Sources:
- [tinygrad/uop/ops.py:17-75]()
- [tinygrad/engine/realize.py:9-9]()
- [tinygrad/tensor.py:19-20]()
- [tinygrad/schedule/rangeify.py:11-13]()
- [tinygrad/runtime/support/hcq2.py:6-32]()
- [tinygrad/codegen/__init__.py:3-3]()
- [tinygrad/helpers.py:12-12]()
- [tinygrad/engine/jit.py:24-37]()
- [tinygrad/runtime/ops_amd.py:24-26]()
- [tinygrad/dtype.py:120-134]()
- [.github/workflows/benchmark.yml:5-84]()

---

## 3. Hardware Backend Specifics (AMD / NVIDIA)

### AMD (RDNA/CDNA)
- **PM4**: Packet format used to send commands to the AMD Graphics Command Processor. Encoded through software in `pkt3()` and `wreg()` functions [tinygrad/runtime/ops_amd.py:53-106]().
- **KFD (Kernel Fusion Driver)**: Linux kernel interface for managing AMD GPU kernels and memory [tinygrad/runtime/ops_amd.py:13-13]().
- **HWQueue (AMDComputeQueue)**: Handles command packet building and submission for AMD devices through PM4 packets, responsible for batching and synchronization [tinygrad/runtime/ops_amd.py:87-111]().

### NVIDIA (CUDA / NV)
- **GPFIFO**: General Purpose FIFO ring buffer used by NVIDIA GPUs for submitting command buffers [tinygrad/runtime/ops_nv.py:96-102]().
- **QMD (Queued Message Descriptor)**: Describes an individual GPU kernel launch. The `QMD` class provides fields and machinery to configure kernel dispatch parameters in the NV runtime [tinygrad/runtime/ops_nv.py:46-90]().
- **HWQueue (NVQueue)**: NVIDIA-specific hardware queue implementation managing ring buffers, semaphores, and kernel submission [tinygrad/runtime/ops_nv.py:103-118]().

Diagram: Hardware Command Queue Submission Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL1["Compute Kernel Launch"]
        NL2["Queue Packet Building"]
        NL3["Driver Submission"]
    end

    subgraph CodeEntitySpace
        HWQueue["tinygrad.runtime.support.hcq2.HWQueue"]
        AMDQueue["tinygrad.runtime.ops_amd.AMDComputeQueue"]
        NVQueue["tinygrad.runtime.ops_nv.NVQueue"]
        PM4["tinygrad.runtime.ops_amd.amd_push"]
        QMD["tinygrad.runtime.ops_nv.QMD"]
    end

    NL1 --> HWQueue
    HWQueue --> AMDQueue
    HWQueue --> NVQueue
    AMDQueue -- "encodes via PM4" --> PM4
    NVQueue -- "configures" --> QMD
```

Sources:
- [tinygrad/runtime/ops_amd.py:13-111]()
- [tinygrad/runtime/ops_nv.py:46-118]()
- [tinygrad/runtime/support/hcq2.py:58-62]()

---

## 4. Symbolic and Simplification

tinygrad uses symbolic analysis throughout the computation graph to optimize and verify programs.

- **vmin / vmax**: Symbolic minimum and maximum values a `UOp` can have, used for bounds checks, indexing validations, and simplifications [tinygrad/uop/ops.py:64-68]().
- **ssimplify**: Symbolic simplification method applied to `UOp` nodes to reduce expressions and canonicalize forms [tinygrad/uop/ops.py:94-94]().
- **Rangeify**: Conversion of tensor-level computations into kernel-level loops represented by `RANGE` UOps, enabling explicit loop boundaries and indices via `run_rangeify` [tinygrad/schedule/rangeify.py:11-13]().
- **PatternMatcher Passes**: Repeated application of rewrite rules on `UOp` graphs via pattern matchers (`PatternMatcher`) combined with `UPat` patterns [tinygrad/codegen/__init__.py:5-15]().

Sources:
- [tinygrad/uop/ops.py:64-94]()
- [tinygrad/schedule/rangeify.py:11-13]()
- [tinygrad/codegen/__init__.py:5-15]()

---

## 5. Bridging Natural Language to Code Entities

Diagram: Tensor Operation to Hardware Execution
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        T["Tensor Creation"]
        G["Lazy UOp Graph Construction"]
        S["Schedule Generation & Rangeify"]
        K["Kernel Optimization & Compilation"]
        H["Hardware Execution"]
    end

    subgraph CodeEntitySpace
        Tensor["tinygrad.tensor.Tensor"]
        UOp["tinygrad.uop.ops.UOp"]
        Rangeify["tinygrad.schedule.rangeify.run_rangeify"]
        Codegen["tinygrad.codegen.to_program"]
        Realize["tinygrad.engine.realize.run_linear"]
    end

    T --> Tensor
    Tensor -- "builds graph" --> UOp
    UOp -- "lowered by" --> Rangeify
    Rangeify -- "compiled via" --> Codegen
    Codegen -- "executed via" --> Realize
```

Sources:
- [tinygrad/tensor.py:10-13]()
- [tinygrad/uop/ops.py:17-127]()
- [tinygrad/schedule/rangeify.py:11-13]()
- [tinygrad/codegen/__init__.py:5-15]()
- [tinygrad/engine/realize.py:1-106]()