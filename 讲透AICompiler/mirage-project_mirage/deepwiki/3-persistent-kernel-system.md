<!-- source: DeepWiki mcp.deepwiki.com · repo mirage-project/mirage · page 3 Persistent Kernel System · fetched 2026-11-17 -->

# Persistent Kernel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [demo/demo_chameleon_attn.py](demo/demo_chameleon_attn.py)
- [demo/demo_group_query_attention.py](demo/demo_group_query_attention.py)
- [demo/demo_llama3-8b.py](demo/demo_llama3-8b.py)
- [include/mirage/kernel/task_register.h](include/mirage/kernel/task_register.h)
- [include/mirage/persistent_kernel/persistent_kernel.cuh](include/mirage/persistent_kernel/persistent_kernel.cuh)
- [include/mirage/persistent_kernel/runtime_header.h](include/mirage/persistent_kernel/runtime_header.h)
- [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh](include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh)
- [include/mirage/persistent_kernel/tma.cuh](include/mirage/persistent_kernel/tma.cuh)
- [python/mirage/mpk/persistent_kernel.py](python/mirage/mpk/persistent_kernel.py)
- [src/kernel/graph.cc](src/kernel/graph.cc)
- [src/kernel/runtime.cc](src/kernel/runtime.cc)
- [src/kernel/task_register.cc](src/kernel/task_register.cc)

</details>



The Persistent Kernel System (also known as Mirage Persistent Kernel or MPK) is Mirage's core runtime infrastructure that transforms entire LLM inference workloads into a single persistent GPU megakernel. This architecture eliminates kernel launch overhead and CPU-GPU synchronization by executing all computation and communication within one long-running GPU kernel using a task-graph-based execution model.

**Key Innovation**: Instead of launching hundreds of small CUDA kernels for each LLM operation (attention, linear layers, normalization, etc.), MPK compiles the entire computation into a single persistent kernel where worker threads execute tasks and scheduler threads manage dependencies—all without returning control to the CPU.

**Performance Impact**: This approach reduces LLM inference latency by 1.2× to 6.7× compared to traditional kernel-launch-based approaches, particularly benefiting scenarios with small batch sizes where kernel launch overhead dominates [README.md:14-14]().

**Scope**: This page provides an overview of the Persistent Kernel System architecture and execution model. For detailed information, see:
- [Architecture and Design](#3.1) — Deep dive into the persistent kernel architecture: workers, schedulers, task/event model, and execution flow.
- [Python API and Layer Definitions](#3.2) — Documentation of the `PersistentKernel` Python API and available layer operations (embed, rmsnorm, linear, attention, etc.) [python/mirage/mpk/persistent_kernel.py:47-94]().
- [Task Graph Generation and Runtime](#3.3) — Explanation of how computational graphs are converted to task graphs, event creation, and runtime initialization [src/kernel/runtime.cc:76-162]().
- [Worker and Scheduler Execution](#3.4) — Detailed explanation of the worker CTA execution loop, scheduler CTA event processing, and producer-consumer model [include/mirage/persistent_kernel/persistent_kernel.cuh:109-142]().
- [CUDA Kernel Implementations](#3.5) — Overview of the architecture-specific CUDA kernel implementations for various operations, linking to child pages for linear algebra, attention, and Hopper/Blackwell optimizations.
- [Paged KV-Cache Management](#3.6) — Explanation of the paged KV-cache architecture for efficient memory usage in attention mechanisms [include/mirage/persistent_kernel/persistent_kernel.cuh:164-170]().
- [Speculative Decoding](#3.7) — Documentation of promptlookup, lookahead, and Eagle3 speculative decoding strategies for faster token generation [python/mirage/mpk/persistent_kernel.py:12-15]().
- [Multi-GPU Support](#3.8) — Explanation of multi-GPU execution using NVSHMEM, remote schedulers, and allreduce operations [include/mirage/persistent_kernel/persistent_kernel.cuh:23-41]().

## Architecture Overview

The Persistent Kernel System architecture consists of three main layers: the Python API layer for defining computation, the compilation layer for generating task graphs and CUDA code, and the GPU runtime layer for execution.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Python_API_Layer"
        PersistentKernel["PersistentKernel<br/>(persistent_kernel.py)"]
        LayerAPIs["Layer APIs:<br/>rmsnorm_linear_layer()<br/>attention_layer()<br/>new_tensor()"]
    end
    
    subgraph "Compilation_Layer"
        KNGraph["kernel::Graph<br/>(graph.cc)"]
        TaskRegister["TaskRegister<br/>(task_register.cc)"]
        TaskJSON["task_graph.json<br/>(TaskDesc[], EventDesc[])"]
        CUDACode["Generated CUDA:<br/>persistent_kernel.cu"]
        NVCC["nvcc compilation<br/>→ __mirage_launcher.so"]
    end
    
    subgraph "GPU_Runtime_Layer"
        init_kernel["init_kernel()"]
        prepare_kernel["prepare_kernel()"]
        PersistentKernel_GPU["Persistent Megakernel:<br/>execute_worker() +<br/>execute_scheduler()"]
    end
    
    subgraph "Runtime_Structures"
        RuntimeConfig["RuntimeConfig<br/>(runtime_header.h)"]
        TaskDesc_Array["TaskDesc*<br/>all_tasks"]
        EventDesc_Array["EventDesc*<br/>all_events"]
        EventCounters["EventCounter*<br/>all_event_counters"]
    end
    
    PersistentKernel --> LayerAPIs
    LayerAPIs --> KNGraph
    KNGraph --> TaskRegister
    TaskRegister --> TaskJSON
    TaskRegister --> CUDACode
    CUDACode --> NVCC
    TaskJSON --> NVCC
    
    NVCC --> init_kernel
    NVCC --> prepare_kernel
    NVCC --> PersistentKernel_GPU
    
    RuntimeConfig --> TaskDesc_Array
    RuntimeConfig --> EventDesc_Array
    RuntimeConfig --> EventCounters
    
    init_kernel --> RuntimeConfig
    prepare_kernel --> RuntimeConfig
    PersistentKernel_GPU --> RuntimeConfig
```

**Architecture Layers**:

1. **Python API Layer**: User-facing interface for defining LLM computations using high-level layer primitives [python/mirage/mpk/persistent_kernel.py:47-94]().
2. **Compilation Layer**: Transforms Python layer definitions into task graphs and optimized CUDA code via the `TaskRegister` [src/kernel/task_register.cc:36-47]().
3. **GPU Runtime Layer**: Single persistent kernel executing tasks via worker/scheduler pattern [include/mirage/persistent_kernel/persistent_kernel.cuh:109-142]().
4. **Runtime Structures**: Shared memory structures coordinating execution between threads [include/mirage/persistent_kernel/runtime_header.h:43-100]().

**Sources**: [python/mirage/mpk/persistent_kernel.py:21-167](), [src/kernel/graph.cc:29-40](), [include/mirage/persistent_kernel/persistent_kernel.cuh:1-142](), [include/mirage/persistent_kernel/runtime_header.h:43-100](), [src/kernel/task_register.cc:36-47]()

## Core Concepts

### Task-Based Execution Model

The Persistent Kernel System replaces traditional kernel launches with a task-based execution model where the CPU launches the megakernel once, and the GPU manages its own execution flow.

**Traditional Approach**: Each LLM operation (embedding, attention, MLP) launches a separate kernel, incurring ~5-10μs overhead per launch plus CPU-GPU synchronization.

**Persistent Kernel Approach**: A single megakernel runs continuously on the GPU, with internal task scheduling eliminating launch overhead and CPU involvement.

**Sources**: [include/mirage/persistent_kernel/persistent_kernel.cuh:109-142](), [include/mirage/persistent_kernel/runtime_header.h:101-190](), [README.md:14-14]()

### Task Graph Structure

Computation is represented as a directed acyclic graph (DAG) of tasks connected by events. The `TaskDesc` structure contains pointers to inputs and outputs, and links to events for synchronization [include/mirage/persistent_kernel/runtime_header.h:79-82]().

**Task Types** (defined in [include/mirage/persistent_kernel/runtime_header.h:84-201]()):
- `TASK_EMBEDDING`: Token embedding lookup.
- `TASK_RMS_NORM_LINEAR`: Fused RMSNorm and Linear layer.
- `TASK_PAGED_ATTENTION_HOPPER`: Hopper-optimized paged attention.
- `TASK_MLA_DECODE_SM100`: Blackwell-optimized MLA decode for DeepSeek models.
- `TASK_MOE_W13_FP8_SM100`: FP8 Mixture-of-Experts kernel for Blackwell.
- `TASK_EAGLE3_COMMIT`: Speculative decoding commit operation.

**Event Types** (defined in [include/mirage/persistent_kernel/runtime_header.h:203-211]()):
- `EVENT_LAUNCH_TASKS`: Launch small number of tasks.
- `EVENT_LAUNCH_MASSIVE_TASKS`: Launch large batch of tasks.
- `EVENT_END_OF_TASK_GRAPH`: End of current inference step.

**Sources**: [include/mirage/persistent_kernel/runtime_header.h:84-211](), [src/kernel/runtime.cc:30-41]()

## Worker-Scheduler Pattern

The persistent kernel employs a producer-consumer pattern with worker CTAs (Cooperative Thread Arrays) executing tasks and scheduler CTAs managing task dispatch.

**Key Functions**:
- `_execute_task()` [include/mirage/persistent_kernel/persistent_kernel.cuh:109-111](): Dispatches a `TaskDesc` to its specific CUDA implementation.
- `init_kernel()` [include/mirage/persistent_kernel/persistent_kernel.cuh:143-187](): Single-threaded metadata and page manager initialization.
- `prepare_kernel()` [include/mirage/persistent_kernel/persistent_kernel.cuh:189-216](): Parallel queue and counter initialization.

### GPU Thread Allocation

The persistent kernel allocates GPU threadblocks as workers and schedulers. Blackwell B200 has 148 SMs, so `MAX_NUM_WORKERS` is set to 160 to ensure full utilization [include/mirage/persistent_kernel/runtime_header.h:82]().

| Component | Threads per CTA | Function |
|-----------|-----------------|----------|
| **Workers** | 256 (Hopper/Blackwell), 128 (Ampere) | Execute computational tasks |
| **Schedulers** | 32 per scheduler | Dispatch tasks and manage events |
| **Init Kernel** | 128 | Metadata initialization |

**Thread Configuration** (defined in [include/mirage/persistent_kernel/persistent_kernel.cuh:63-73]()):
```cpp
#if defined(MIRAGE_GRACE_HOPPER) || defined(MIRAGE_GRACE_BLACKWELL)
#define WORKER_NUM_THREADS 256
#else
#define WORKER_NUM_THREADS 128
#endif
```

**Sources**: [include/mirage/persistent_kernel/persistent_kernel.cuh:63-73](), [include/mirage/persistent_kernel/runtime_header.h:82-100]()

## Compilation and Execution Flow

The Persistent Kernel System transforms Python layer definitions into an executable megakernel through a multi-stage compilation process.

**Compilation Steps** (implemented in [python/mirage/mpk/persistent_kernel.py:184-216]()):

1. **Task Graph Generation**: Converts Python layer definitions to task graph JSON and CUDA code.
2. **Python Wrapper Generation**: Creates a Python extension module (`__mirage_launcher`) wrapping initialization and launch functions [python/mirage/mpk/persistent_kernel.py:21-167]().
3. **NVCC Compilation**: Compiles CUDA code with architecture-specific flags (e.g., `-arch=sm_90a` for Hopper, `-arch=sm_100` for Blackwell) [python/mirage/mpk/persistent_kernel.py:200-220]().
4. **Runtime Initialization**: `init_func` allocates GPU memory and initializes structures [python/mirage/mpk/persistent_kernel.py:45-111]().

**Sources**: [python/mirage/mpk/persistent_kernel.py:21-220](), [src/kernel/task_register.cc:36-47]()

## Integration with Mirage System

The Persistent Kernel System integrates with the `KNGraph` for high-level graph management and `TaskRegister` for kernel code generation.

**Graph API vs Persistent Kernel API**:
- **Graph API** (`KNGraph`/`TBGraph`): Low-level operators for matmul, reduction, etc. [src/kernel/graph.cc:49-78]().
- **Persistent Kernel API**: High-level LLM layers like `rmsnorm_linear_layer` and `attention_layer` registered via `TaskRegister` [src/kernel/task_register.cc:49-172]().

**Sources**: [src/kernel/graph.cc:49-78](), [src/kernel/task_register.cc:49-172](), [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:1-62]()

## Execution Modes and Configuration

### Supported Execution Modes

The Persistent Kernel System supports different execution modes for various deployment scenarios [python/mirage/mpk/persistent_kernel.py:153]():

- **Offline**: Batched inference mode.
- **Online / Online Pinned**: Low-latency streaming modes.
- **Multi-Turn**: Conversational state management.

**Hardware Support**:
- **Hopper**: Enabled via `MIRAGE_GRACE_HOPPER` with TMA support [include/mirage/persistent_kernel/tma.cuh:31-37]().
- **Blackwell**: Enabled via `MIRAGE_GRACE_BLACKWELL` with SM100 PTX, 2SM multicast, and FP8 optimizations [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:22-62]().

**Sources**: [python/mirage/mpk/persistent_kernel.py:153-182](), [include/mirage/persistent_kernel/tma.cuh:31-37](), [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh:22-62]()

---

