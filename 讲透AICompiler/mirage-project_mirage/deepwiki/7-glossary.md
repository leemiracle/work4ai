<!-- source: DeepWiki mcp.deepwiki.com · repo mirage-project/mirage · page 7 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [demo/demo_chameleon_attn.py](demo/demo_chameleon_attn.py)
- [demo/demo_group_query_attention.py](demo/demo_group_query_attention.py)
- [demo/demo_llama3-8b.py](demo/demo_llama3-8b.py)
- [include/mirage/kernel/graph.h](include/mirage/kernel/graph.h)
- [include/mirage/kernel/task_register.h](include/mirage/kernel/task_register.h)
- [include/mirage/persistent_kernel/persistent_kernel.cuh](include/mirage/persistent_kernel/persistent_kernel.cuh)
- [include/mirage/persistent_kernel/runtime_header.h](include/mirage/persistent_kernel/runtime_header.h)
- [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_32_64.cuh](include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_32_64.cuh)
- [include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh](include/mirage/persistent_kernel/tasks/ampere/multitoken_paged_attention_4_16.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh](include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh)
- [include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh](include/mirage/persistent_kernel/tasks/blackwell/task_header.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh](include/mirage/persistent_kernel/tasks/hopper/multitoken_paged_attention_hopper.cuh)
- [include/mirage/persistent_kernel/tasks/hopper/task_header.cuh](include/mirage/persistent_kernel/tasks/hopper/task_header.cuh)
- [include/mirage/persistent_kernel/tma.cuh](include/mirage/persistent_kernel/tma.cuh)
- [include/mirage/search/config.h](include/mirage/search/config.h)
- [include/mirage/search/dim_strategy.h](include/mirage/search/dim_strategy.h)
- [include/mirage/search/op_utils.h](include/mirage/search/op_utils.h)
- [include/mirage/search/search.h](include/mirage/search/search.h)
- [include/mirage/search/search_context.h](include/mirage/search/search_context.h)
- [include/mirage/threadblock/graph.h](include/mirage/threadblock/graph.h)
- [include/mirage/type.h](include/mirage/type.h)
- [include/mirage/utils/containers.h](include/mirage/utils/containers.h)
- [python/mirage/_cython/CCore.pxd](python/mirage/_cython/CCore.pxd)
- [python/mirage/_cython/core.pyx](python/mirage/_cython/core.pyx)
- [python/mirage/kernel.py](python/mirage/kernel.py)
- [python/mirage/mpk/persistent_kernel.py](python/mirage/mpk/persistent_kernel.py)
- [src/kernel/customized.cc](src/kernel/customized.cc)
- [src/kernel/graph.cc](src/kernel/graph.cc)
- [src/kernel/runtime.cc](src/kernel/runtime.cc)
- [src/kernel/task_register.cc](src/kernel/task_register.cc)
- [src/search/config.cc](src/search/config.cc)
- [src/search/dim_strategy.cc](src/search/dim_strategy.cc)
- [src/search/op_utils.cc](src/search/op_utils.cc)
- [src/search/search.cc](src/search/search.cc)
- [src/search/search_context.cc](src/search/search_context.cc)
- [src/threadblock/graph.cc](src/threadblock/graph.cc)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and architectural concepts used in Mirage.

## Core Architectural Terms

### Persistent Kernel (MegaKernel)
A unified GPU kernel that executes an entire LLM inference pass (or a significant portion of it) within a single kernel launch [README.md:12-14](). By maintaining state in registers and shared memory across "iterations," it eliminates the overhead of launching multiple small kernels and transferring data back to device memory [README.md:12-14](). In the code, this is often referred to as **MPK** (Mirage Persistent Kernel) [README.md:10]().

### Worker CTA
A Cooperative Thread Array (CTA) or threadblock designated to perform actual computational tasks (e.g., MatMul, Softmax) [include/mirage/persistent_kernel/persistent_kernel.cuh:63-72](). The number of workers is typically tuned to match the physical SM count of the GPU [README.md:53-61](). The constant `MAX_NUM_WORKERS` is set to 160 to accommodate architectures like Blackwell [include/mirage/persistent_kernel/runtime_header.h:82]().

### Scheduler CTA
A specialized threadblock responsible for orchestrating the execution of the task graph [README.md:54-55](). Schedulers manage dependencies between tasks and dispatch work to available Worker CTAs [include/mirage/persistent_kernel/persistent_kernel.cuh:189-192](). Mirage supports both local and remote schedulers for multi-GPU execution [README.md:55]().

### KNGraph (Kernel-Level Graph)
The high-level representation of computational operations that typically involve global memory (DRAM) [python/mirage/kernel.py:208-210](). Operators at this level include `KN_MATMUL_OP`, `KN_RMS_NORM_OP`, and communication primitives like `KN_ALLREDUCE_OP` [include/mirage/_cython/CCore.pxd:58-100]().

### TBGraph (Threadblock-Level Graph)
A fine-grained representation of operations occurring within a single threadblock, primarily utilizing shared memory [python/mirage/kernel.py:12](). This level allows Mirage to superoptimize fusion patterns inside a kernel [include/mirage/_cython/CCore.pxd:101-160]().

---

## Data Structures and Code Entities

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **DTensor** | `mirage::kernel::DTensor` | Device Tensor. Represents a tensor in global memory [include/mirage/_cython/CCore.pxd:176-188](). |
| **STensor** | `mirage::threadblock::STensor` | Shared Tensor. Represents a tensor chunk stored in GPU shared memory (SRAM) [include/mirage/threadblock/graph.h:1-20](). |
| **TaskId** | `mirage::runtime::TaskId` | A 64-bit value encoding the iteration ID (high 32 bits) and task index (low 32 bits) [include/mirage/persistent_kernel/runtime_header.h:68-71](). |
| **EventId** | `mirage::runtime::EventId` | A 64-bit value encoding the NVSHMEM tag, owner node, and event index [include/mirage/persistent_kernel/runtime_header.h:72-75](). |
| **TaskRegister** | `mirage::runtime::TaskRegister` | A singleton registry that maps high-level task types to specific CUDA implementation variants [src/kernel/task_register.cc:25-34](). |

### Natural Language to Code Mapping: Persistent Kernel API
The following diagram bridges conceptual model definitions to the actual Python and C++ entities.

**Persistent Kernel API Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Define Model Layers"] 
        B["Register Custom Tasks"]
        C["Compile Megakernel"]
        D["Execute Inference"]
    end

    subgraph "Code Entity Space"
        A --> E["mirage.mpk.PersistentKernel"]
        B --> F["mirage::runtime::TaskRegister"]
        C --> G["mirage::kernel::Graph::generate_task_graph"]
        D --> H["launch_persistent_kernel"]
    end

    E["PersistentKernel (Python)"]
    F["TaskRegister (C++)"]
    G["generate_task_graph (C++)"]
    H["launch_persistent_kernel (C++)"]
```
**Sources:** [python/mirage/mpk/persistent_kernel.py:10-20](), [src/kernel/task_register.cc:36-47](), [src/kernel/runtime.cc:76-90](), [python/mirage/mpk/persistent_kernel.py:112-115]()

---

## Domain Concepts

### Fingerprint
A numerical value (often computed via randomized testing) used to verify the functional equivalence of two different graph structures [src/kernel/graph.cc:29-33](). Fingerprint memory allocation is managed within the `Graph` class [src/kernel/graph.cc:112-118]().

### TMA (Tensor Memory Accelerator)
A hardware feature in NVIDIA Hopper (H100) and Blackwell (B200) architectures for asynchronous data movement [include/mirage/persistent_kernel/persistent_kernel.cuh:18-20](). Mirage defines specific task types for TMA operations such as `TASK_SM100_TMA_START_TASK` [include/mirage/persistent_kernel/runtime_header.h:128]().

### Paged KV-Cache
A memory management strategy that stores Key and Value tensors in non-contiguous pages to handle variable sequence lengths efficiently [include/mirage/persistent_kernel/persistent_kernel.cuh:160-169](). The `RuntimeConfig` maintains `paged_kv_indptr_buffer` for this purpose [include/mirage/persistent_kernel/persistent_kernel.cuh:162]().

### Speculative Decoding
A technique to accelerate LLM inference by using a smaller draft model to predict multiple tokens, which are then verified by the larger target model [python/mirage/mpk/persistent_kernel.py:12-15](). Mirage implements specific tasks for this, such as `TASK_MTP_VERIFY_STRICT` [include/mirage/persistent_kernel/runtime_header.h:155]().

### Persistent Kernel Runtime Logic
The runtime flow involves an initialization phase followed by a persistent loop where workers poll for tasks.

**MegaKernel Runtime Execution Flow**
```mermaid
sequenceDiagram
    participant H as Host (Python)
    participant I as init_kernel
    participant P as prepare_kernel
    participant W as Worker CTA
    participant S as Scheduler CTA

    H->>I: Launch init_func
    I->>I: Initialize config.step & page_queue
    H->>P: Launch prepare_kernel
    P->>P: Setup Worker Queues
    loop Inference Iterations
        S->>S: Process Events (EventId)
        S->>W: Dispatch Task (TaskId)
        W->>W: _execute_task (e.g., TASK_MLA_DECODE_SM100)
        W->>S: Signal Task Completion
    end
```
**Sources:** [include/mirage/persistent_kernel/persistent_kernel.cuh:143-187](), [include/mirage/persistent_kernel/persistent_kernel.cuh:189-200](), [include/mirage/persistent_kernel/runtime_header.h:150](), [python/mirage/mpk/persistent_kernel.py:29-35]()

---

## Abbreviations

*   **CTA**: Cooperative Thread Array (NVIDIA term for a Thread Block).
*   **DFlash**: A specialized attention implementation for SM100 [include/mirage/persistent_kernel/runtime_header.h:185]().
*   **GQA**: Group Query Attention, supported via specific kernel variants [include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh:49]().
*   **MLA**: Multi-Latent Attention, a feature of DeepSeek models supported in Mirage [include/mirage/persistent_kernel/runtime_header.h:150]().
*   **MTP**: Multi-Token Prediction [include/mirage/persistent_kernel/runtime_header.h:153]().
*   **NVSHMEM**: A communication library for GPU-to-GPU memory access [include/mirage/persistent_kernel/persistent_kernel.cuh:23-41]().
*   **SM**: Streaming Multiprocessor.
*   **TMA**: Tensor Memory Accelerator [include/mirage/persistent_kernel/runtime_header.h:128]().

**Sources:**
- `PersistentKernel`: [include/mirage/persistent_kernel/persistent_kernel.cuh:1-53]()
- `Graph Types`: [include/mirage/_cython/CCore.pxd:58-160]()
- `Task Registration`: [src/kernel/task_register.cc:1-125]()
- `Runtime Headers`: [include/mirage/persistent_kernel/runtime_header.h:1-190]()
- `Python API`: [python/mirage/kernel.py:208-250]()
- `Attention Tasks`: [include/mirage/persistent_kernel/tasks/blackwell/attention_sm100.cuh:30-80]()