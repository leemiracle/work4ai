<!-- source: DeepWiki mcp.deepwiki.com · repo tinygrad/tinygrad · page 6 JIT Compilation and Execution · fetched 2026-11-19 -->

# JIT Compilation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tinygrad/device.py](tinygrad/device.py)
- [tinygrad/engine/jit.py](tinygrad/engine/jit.py)
- [tinygrad/engine/realize.py](tinygrad/engine/realize.py)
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

</details>



The Just-In-Time (JIT) compilation and execution system in tinygrad is designed to efficiently capture sequences of tensor operations during Python function calls, enabling replay of precompiled computation graphs directly on hardware backends. This reduces Python overhead by recording kernel launches (as UOps) during execution and replaying them without repeating graph construction, compilation, and scheduling steps.

This page provides a high-level overview of the JIT processes: capturing, batching, execution, and support for dynamic, symbolic shapes. Details of each component are available in the dedicated child pages linked below.

---

## The JIT Lifecycle

tinygrad’s JIT system revolves around the `TinyJit` decorator, which manages a three-phase lifecycle to amortize compilation overhead and optimize execution:

| Phase    | `cnt` Value | Description                                                                                   |
|----------|-------------|-----------------------------------------------------------------------------------------------|
| **Warmup** | 0           | The decorated function runs normally; kernels compile as needed and cache without graph capture. |
| **Capture**| 1           | The system sets `capturing=True` to intercept kernel launches, appending kernel UOps to the JIT cache (`_jit_cache`). |
| **Replay** | ≥ 2          | The cached graph replays on subsequent calls through the `GraphRunner`, updating buffer pointers and symbolic parameters without recompiling. |

At capture time, kernel launches recorded via `run_linear()` are collected into the JIT cache. This cached graph is then linked and optimized by the `jit_lower()` lowering function [tinygrad/engine/jit.py:25-37](). Replay reuses this graph directly, eliminating both kernel compilation and graph scheduling overhead.

### JIT Lifecycle Diagram: Mapping Concepts to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Python Function Call"]
        B["Tracing & Capture (capturing=True)"]
        C["Graph Batching & Replay (cnt≥2)"]
        D["Hardware Kernel Execution"]
    end

    subgraph "Code Entity Space"
        A --> TJ["_TinyJit.__call__()"]
        TJ -->|cnt=1| CAP["capturing context in tinygrad/engine/realize.py"]
        CAP --> RL["run_linear(): append kernels to cache"]
        RL --> JC["CapturedJit instance stored in _TinyJit.captured"]

        JC -->|cnt≥2| JL["jit_lower() replaces linear graph with PARAMS"]
        JL --> GC["compile_linear() compiles lowered graph"]
        GC --> GR["CapturedJit.__call__() runs linear graph"]
        GR --> HW["Device runtime launches kernels on hardware"]
    end
```

Sources: [tinygrad/engine/realize.py:7-13](), [tinygrad/engine/jit.py:24-37](), [tinygrad/engine/jit.py:66-78]()

---

## Graph Batching and Optimization

tinygrad batches consecutive kernels into device-native execution graphs to reduce overhead and improve throughput during JIT replay:

- **Batching Process:** After capture, kernels are iterated and grouped by device and kernel compatibility. Batching limits are controlled by flags like `JIT` and `JITBEAM`.
- **Device-Specific Graph Backends:** These batched graphs are rendered or executed using device-native command libraries:
  - **MetalGraph**: Uses Apple's Indirect Command Buffers (ICB) on Metal [tinygrad/runtime/ops_metal.py:102-108]().
  - **CUDAGraph**: Leverages CUDA Graphs on NVIDIA GPUs [tinygrad/runtime/ops_cuda.py:24-45]().
  - **HCQGraph & Queues**: The HCQ2 framework batches commands directly for AMD (via `AMDComputeQueue` [tinygrad/runtime/ops_amd.py:87-107]()) and Qualcomm (`QCOMComputeQueue` [tinygrad/runtime/ops_qcom.py:58-74]()) hardware, plus NVIDIA (`NVQueue` [tinygrad/runtime/ops_nv.py:103-115]()).
- **Dependency Tracking:** The runtime tracks buffer dependencies via command queues and fences to correctly order commands and avoid conflicts during batched execution [tinygrad/runtime/support/hcq2.py:7-13]().

This staging reduces the overhead of multiple small kernel dispatches, enabling bulk submission to hardware, which can improve performance significantly.

### Graph Batching Flowchart: Kernel Iteration and Batch Formation

```mermaid
flowchart TD
    L["Input: linear UOp list (captured kernels)"] --> I["Iterate over calls in linear.src"]
    I --> CHK["Is kernel graphable? (Prog/Copy on same device)"]
    CHK -- No --> APP["Append kernel directly to execution queue"]
    CHK -- Yes --> BCHK["Can kernel be added to current batch?"]
    BCHK -- No --> FLUSH["flush_batch(): finalize current batch execution call"]
    BCHK -- Yes --> ADDB["Add kernel to current batch"]
    FLUSH --> I
    ADDB --> I
    I --> ENDFLUSH["flush last batch after loop"]
    ENDFLUSH --> OUT["Return replaced linear UOp with batched kernels"]
```

Sources: [tinygrad/runtime/ops_nv.py:103-115](), [tinygrad/runtime/ops_cuda.py:24-45](), [tinygrad/runtime/support/hcq2.py:7-13](), [tinygrad/runtime/ops_amd.py:87-107](), [tinygrad/runtime/ops_qcom.py:58-74]()

---

## The Runner System

The execution abstraction layer consists of runners responsible for:

- **Executing the JIT Graph:** `CapturedJit.__call__()` drives the replay of a captured and lowered kernel graph [tinygrad/engine/jit.py:66-78](). It manages runtimes per call, handles input buffers, applies substitutions for symbolic parameters, and executes via `run_linear()` [tinygrad/engine/jit.py:76-76]().
- **Device Runtimes:** The system utilizes different runtime classes per hardware:
  - For CPUs: `CPUProgram` handles native execution of compiled LLVM or JITed code [tinygrad/runtime/ops_cpu.py:15-54]().
  - For GPUs: Queues such as `CUDAQueue` [tinygrad/runtime/ops_cuda.py:32-59](), `AMDComputeQueue` [tinygrad/runtime/ops_amd.py:87-107](), `NVQueue` [tinygrad/runtime/ops_nv.py:103-115](), and `QCOMComputeQueue` [tinygrad/runtime/ops_qcom.py:58-74]() manage kernel submission and synchronization.
- **Memory Optimization:** The `memory_plan_rewrite()` pass optimizes buffer allocation for minimized memory footprint across JIT runs [tinygrad/engine/jit.py:32-32]().

Through this layered abstraction, tinygrad achieves backend-agnostic kernel execution with hardware-specific optimizations encapsulated in device runtimes and queues.

### Runner System Class Diagram: Components and Relationships

```mermaid
classDiagram
    class CapturedJit {
      +ret: Any
      +_linear: UOp
      +expected_names: list
      +__call__(input_uops, var_vals)
      +free_intermediates()
    }
    class AMDComputeQueue {
      +pkt3(cmd, *vals)
      +wreg(reg, *args, **kwargs)
    }
    class NVQueue {
      +nvm(subc, mthd, *vals, typ)
      +sem(addr, value, **flags)
      +wait(signal, value)
      +signal(signal, value)
    }
    class QCOMComputeQueue {
      +cmd(opcode, *vals)
      +reg(reg, *vals)
      +signal(signal, value)
      +wait(signal, value)
    }
    class CUDAQueue {
      +stream: UOp
    }
    class CPUProgram {
      +_load(lib, base)
      +__init__(dev, obj)
      +__call__(*args, global_size, local_size, wait, timeout)
    }

    HWQueue <|-- AMDComputeQueue
    HWQueue <|-- NVQueue
    HWQueue <|-- QCOMComputeQueue
    HWQueue <|-- CUDAQueue
    Program <|-- CPUProgram
```

Sources: [tinygrad/engine/jit.py:50-78](), [tinygrad/runtime/ops_cpu.py:15-54](), [tinygrad/runtime/ops_cuda.py:32-59](), [tinygrad/runtime/ops_amd.py:87-107](), [tinygrad/runtime/ops_nv.py:103-115](), [tinygrad/runtime/ops_qcom.py:58-74]()

---

## Dynamic Shapes and Symbolic Variables

tinygrad’s JIT supports dynamic input shapes using symbolic variables (`Variable` objects), enabling reuse of captured graphs for inputs that vary in size:

- **Symbolic Variable Binding:** Variables track symbolic expressions representing variable dimensions, bound to concrete integers via the `var_vals` mapping supplied at runtime [tinygrad/engine/jit.py:66-76]().
- **Parametrization in Lowering:** During lowering (`jit_lower()`), input buffers are replaced by `Ops.PARAM` nodes indexed by slot, enabling the kernel graph to refer to input buffers abstractly rather than concretely [tinygrad/engine/jit.py:28-29]().
- **Unbinding Variables:** Input variables that change every call are unbound so they can be read dynamically from `var_vals` at every JIT invocation [tinygrad/engine/jit.py:30-31]().
- **Symbolic Expression Resolution:** The `sym_infer()` function resolves symbolic expressions into integer values using the current environment, facilitating execution dimension calculations [tinygrad/engine/realize.py:41-41]().

This infrastructure allows tinygrad’s JIT to efficiently run models with varying batch sizes and shapes without recompiling or recapturing kernels repeatedly.

Sources: [tinygrad/engine/jit.py:28-31](), [tinygrad/engine/jit.py:66-76](), [tinygrad/engine/realize.py:41-41]()

---

## Performance Tuning and Debugging

tinygrad exposes several environment variables and debugging flags for controlling and inspecting the JIT compilation and execution pipeline:

| Variable       | Purpose                                                                                        |
|----------------|------------------------------------------------------------------------------------------------|
| `JIT`          | Controls JIT execution and capturing behavior.                                                 |
| `JITBEAM`      | Enables BEAM search for kernel-level optimization during JIT lowering [tinygrad/engine/jit.py:35-35]() |
| `DEBUG`        | Logging verbosity; values `>= 2` show detailed JIT execution and kernel timing info [tinygrad/engine/realize.py:69-70]() |
| `PROFILE`      | Enables detailed profiling of JIT kernel execution, including timing and memory stats [tinygrad/engine/realize.py:69-70]() |

Profiling events collected during JIT replay allow analysis of kernel run times, memory bandwidth, and execution order, facilitating tuning and performance troubleshooting.

Sources: [tinygrad/engine/jit.py:35-35](), [tinygrad/engine/realize.py:62-101]()

---

# See Also

- [TinyJit Decorator](#6.1) — Detailed three-phase JIT lifecycle: warmup, capture, optimized execution, including `CapturedJit`, `jit_lower`, and the precompiled function system in `tinygrad/function.py`.
- [Graph Batching and Optimization](#6.2) — Techniques for batching kernels into device-native graphs to reduce overhead and improve performance. Covers MetalGraph, CUDAGraph, HCQ batching, and cross-device coordination.
- [Runner System](#6.3) — Execution abstraction in `tinygrad/engine/realize.py`: `compile_linear`, `link_linear`, `run_linear`, `ExecContext`, buffer copies, transfers, and timing.
- [Dynamic Shapes and Symbolic Variables](#6.4) — Handling of variable tensor dimensions and symbolic expressions in the JIT system via `Variable`, `sym_infer`, and symbolic ops. Includes testing and schedule caching.

---

This high-level overview presents the core flow and components of tinygrad’s JIT compilation and execution, illustrating how kernels are captured in Python, lowered into parametric graphs, batched for device-specific execution, and replayed efficiently with shape dynamism. For implementation details and usage patterns, the linked child pages provide comprehensive coverage.

Sources:  
[tinygrad/engine/jit.py:1-183](), [tinygrad/engine/realize.py:1-299](), [tinygrad/runtime/support/hcq2.py:1-559]()

---

