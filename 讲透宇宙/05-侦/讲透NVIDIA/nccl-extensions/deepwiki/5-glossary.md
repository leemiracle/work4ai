<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · page 5 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/README.md](nccl_ep/README.md)
- [nccl_ep/device/ht_ep.cuh](nccl_ep/device/ht_ep.cuh)
- [nccl_ep/device/ht_ep_adapter.cu](nccl_ep/device/ht_ep_adapter.cu)
- [nccl_ep/device/ht_ep_adapter.cuh](nccl_ep/device/ht_ep_adapter.cuh)
- [nccl_ep/device/ht_ep_configs.cuh](nccl_ep/device/ht_ep_configs.cuh)
- [nccl_ep/device/jit/ht_combine_jit.cuh](nccl_ep/device/jit/ht_combine_jit.cuh)
- [nccl_ep/device/jit/ht_dispatch_jit.cuh](nccl_ep/device/jit/ht_dispatch_jit.cuh)
- [nccl_ep/device/jit/ll_dispatch_jit.cuh](nccl_ep/device/jit/ll_dispatch_jit.cuh)
- [nccl_ep/device/ll_ep.cuh](nccl_ep/device/ll_ep.cuh)
- [nccl_ep/include/common.hpp](nccl_ep/include/common.hpp)
- [nccl_ep/nccl_ep_env.cc](nccl_ep/nccl_ep_env.cc)
- [nccl_ep/nccl_ep_env.h](nccl_ep/nccl_ep_env.h)
- [nccl_ep/tests/test_quantization_recipe.cu](nccl_ep/tests/test_quantization_recipe.cu)
- [nccl_m2n/src/m2n_init.cc](nccl_m2n/src/m2n_init.cc)
- [nccl_m2n/src/nccl_m2n.h](nccl_m2n/src/nccl_m2n.h)
- [nccl_m2n/src/reshard_cache.cc](nccl_m2n/src/reshard_cache.cc)
- [nccl_m2n/src/reshard_call_setup.h](nccl_m2n/src/reshard_call_setup.h)
- [python/README.md](python/README.md)
- [python/nccl/ep/group.py](python/nccl/ep/group.py)
- [python/tests/test_api_parity.py](python/tests/test_api_parity.py)

</details>



This page serves as the comprehensive technical glossary for the `nccl-extensions` codebase (`nccl_ep` for Expert Parallelism and `nccl_m2n` for cross-group resharding). It defines the domain-specific jargon, architectural concepts, communication protocols, memory layout strategies, and runtime features used throughout the repository, tying each term directly to its code implementation and files.

---

## Term Definitions

### EP (Expert Parallelism)
A form of distributed parallelism for Mixture-of-Experts (MoE) models where different transformer layers' expert networks are distributed across multiple GPUs. Tokens from a batch are dynamically routed to the ranks hosting their selected top-$k$ experts.
* **Code pointers:** `nccl_ep/README.md:1-142` [nccl_ep/README.md:1-142](), `nccl_ep/device/ht_ep.cuh:1-163` [nccl_ep/device/ht_ep.cuh:1-163]()

### MoE (Mixture of Experts)
A neural network architecture layer where the feed-forward network (FFN) is replaced by a sparse router and multiple "expert" subnetworks. Only a subset of experts ($K$ out of $N$) process each token.
* **Code pointers:** `nccl_ep/README.md:1-142` [nccl_ep/README.md:1-142]()

### HT (High-Throughput Path)
An execution pathway optimized for training and large-batch inference prefilling. It uses hierarchical communication structures, leveraging NVLink for intra-node aggregation and RDMA for inter-node transport.
* **Code pointers:** `nccl_ep/README.md:57-64` [nccl_ep/README.md:57-64](), `nccl_ep/device/jit/ht_dispatch_jit.cuh:1-165` [nccl_ep/device/jit/ht_dispatch_jit.cuh:1-165]()

### LL (Low-Latency Path)
An execution pathway optimized for small-batch inference where latency is critical. It bypasses hierarchical aggregation in favor of direct point-to-point all-to-all communication across expert ranks.
* **Code pointers:** `nccl_ep/README.md:57-64` [nccl_ep/README.md:57-64](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:1-153` [nccl_ep/device/jit/ll_dispatch_jit.cuh:1-153]()

### LSA (Load-Store Accessible)
Communication primitives that rely on direct GPU load and store operations (such as via NVLink peer-to-peer memory mapping), eliminating CPU involvement and software queue overhead in the critical path.
* **Code pointers:** `nccl_ep/README.md:63-64` [nccl_ep/README.md:63-64](), `nccl_ep/device/ll/ll_lsa_primitives.cuh`

### GIN (GPU-Initiated Networking)
Networking operations initiated directly from the GPU (using instructions like `put`/`signal` over RDMA fabrics) without host CPU intervention.
* **Code pointers:** `nccl_ep/README.md:63-64` [nccl_ep/README.md:63-64](), `nccl_ep/device/ll/ll_gin.cuh`

### RDMA Rail
A dedicated physical network interface card (NIC) or link path used for remote direct memory access across nodes in a cluster.
* **Code pointers:** `nccl_ep/device/ht_ep_adapter.cuh:37-40` [nccl_ep/device/ht_ep_adapter.cuh:37-40]()

### TMA (Tensor Memory Accelerator)
A hardware engine found on NVIDIA Hopper and newer architectures that enables asynchronous bulk data transfers between global memory and shared memory with multi-dimensional tensor layout formatting.
* **Code pointers:** `nccl_ep/device/ht_ep.cuh:73-130` [nccl_ep/device/ht_ep.cuh:73-130](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:84-91` [nccl_ep/device/jit/ll_dispatch_jit.cuh:84-91]()

### mbarrier (hardware managed barrier)
A hardware-accelerated synchronization object in CUDA used in conjunction with TMA transfers to track asynchronous transaction arrivals and coordinate consumer/producer warp pipelines in shared memory.
* **Code pointers:** `nccl_ep/device/ht_ep.cuh:80-117` [nccl_ep/device/ht_ep.cuh:80-117]()

### CFT (Counted Fabric Transport)
An opt-in fabric transport protocol utilizing Blackwell+ architecture and driver features to manage counted payload transfers and guarantees within an NVLink domain.
* **Code pointers:** `nccl_ep/nccl_ep_env.h:93-100` [nccl_ep/nccl_ep_env.h:93-100](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:39-44` [nccl_ep/device/jit/ll_dispatch_jit.cuh:39-44]()

### AFD (Asynchronous Flow Disaggregation / Attention-Feedforward Decoupling)
An architectural configuration that decouples attention ranks from expert (feedforward) ranks, allowing asymmetric workload distribution where specialized ranks handle token generation versus expert execution.
* **Code pointers:** `nccl_ep/device/ll_ep.cuh:45-51` [nccl_ep/device/ll_ep.cuh:45-51]()

### LERM
Low-latency execution and routing mechanisms that optimize token-to-expert mapping metadata exchanges.

### EM / RM / FLAT Layouts
Data ordering conventions for tokens and metadata:
* **EM (Expert Major):** Tokens are grouped contiguously by their target expert.
* **RM (Rank Major):** Tokens are grouped contiguously by their destination rank.
* **FLAT:** A flattened rank-level layout sequence without expert padding boundaries.
* **Code pointers:** `nccl_ep/device/ht_ep_adapter.cuh:107-125` [nccl_ep/device/ht_ep_adapter.cuh:107-125](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:32-48` [nccl_ep/device/jit/ll_dispatch_jit.cuh:32-48]()

### Eager Mode
An execution mode where receive buffer allocation sizing is dynamically determined per routing pass rather than pre-allocated to maximum static limits.
* **Code pointers:** `nccl_ep/README.md:45` [nccl_ep/README.md:45]()

### Zero-Copy
An optimization strategy where dispatch and combine operations write directly into caller-provided peer buffers or window regions, avoiding staging buffers or internal copy overhead.
* **Code pointers:** `nccl_ep/README.md:43` [nccl_ep/README.md:43](), `nccl_ep/device/ll_ep.cuh:107-110` [nccl_ep/device/ll_ep.cuh:107-110]()

### Elastic Buffers
Receive buffers backed jointly by GPU and CPU memory spaces to handle memory pressure and overflow safely.
* **Code pointers:** `nccl_ep/README.md:33,49` [nccl_ep/README.md:33,49]()

### Overflow Policy
The rule governing behavior when incoming tokens exceed receive buffer capacity (e.g., dropping excess tokens via trap mechanisms vs. retaining them).
* **Code pointers:** `nccl_ep/README.md:44` [nccl_ep/README.md:44]()

### Quantization Recipes (`NONE`, `FWD`, `DS_FP8E3M4`, `NVFP4`, `MXFP8`)
Compression and formatting configurations applied to token payloads and scaling factors during dispatch and combine:
* `NONE`: Unquantized raw data.
* `FWD`: Forward scaling factors passed alongside.
* `DS_FP8E3M4`: DeepSeek FP8 format.
* `NVFP4` / `MXFP8`: Block-scaled FP4/FP8 micro-scaling formats.
* **Code pointers:** `nccl_ep/README.md:42` [nccl_ep/README.md:42](), `nccl_ep/include/common.hpp:121-148` [nccl_ep/include/common.hpp:121-148](), `nccl_ep/tests/test_quantization_recipe.cu:125-136` [nccl_ep/tests/test_quantization_recipe.cu:125-136]()

### JIT (Just-In-Time Compilation)
Runtime specialization subsystem that compiles custom CUDA kernel variants using `nvcc` based on runtime dimensions like hidden size, token dtype, and warp layouts.
* **Code pointers:** `nccl_ep/README.md:41` [nccl_ep/README.md:41](), `nccl_ep/device/jit/ht_dispatch_jit.cuh:83-159` [nccl_ep/device/jit/ht_dispatch_jit.cuh:83-159](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:106-153` [nccl_ep/device/jit/ll_dispatch_jit.cuh:106-153]()

### Device Glue
The runtime header files and glue infrastructure binding host parameters into device-compatible kernel parameter structs.
* **Code pointers:** `nccl_ep/device/ht_ep_adapter.cuh:1-133` [nccl_ep/device/ht_ep_adapter.cuh:1-133]()

### M2N (Many-to-Many Resharding Library)
A separate library (`libnccl_m2n`) within `nccl-extensions` designed for cross-group tensor resharding across different communicator meshes.
* **Code pointers:** `nccl_m2n/src/nccl_m2n.h`

### Reshard
The operation of redistributing distributed tensors across different logical process meshes or layout geometries.
* **Code pointers:** `nccl_m2n/src/nccl_m2n.h`

### Mesh
A topological grid abstraction defining the dimensions and rank coordinates for M2N reshard operations.
* **Code pointers:** `nccl_m2n/src/nccl_m2n.h`

### Placement
The specific layout mapping specifying how tensor shards are assigned to ranks within a mesh.
* **Code pointers:** `nccl_m2n/src/nccl_m2n.h`

### Staging / Pack Transports
Intermediate memory buffers and transport routines used to pack, unpack, and route non-contiguous tensor segments during resharding.
* **Code pointers:** `nccl_m2n/src/m2n_init.cc`

### User Window
A memory window registered by the application that allows direct remote access via transport layers without intermediate copying.
* **Code pointers:** `nccl_ep/device/ll_ep.cuh:107-110` [nccl_ep/device/ll_ep.cuh:107-110]()

### SONAME
The shared object name used for versioning shared libraries (e.g., `libnccl_ep.so`, `libnccl_m2n.so`).

### cybind
A template and codegen tool used to generate Cython binding layers (`.pxd`/`.pyx`) from C/C++ APIs for Python integration.
* **Code pointers:** `python/README.md`

---

## Architectural Mapping: Glossary to Code Entities

The following diagrams bridge the natural language definitions of core glossary components to their concrete implementation classes and compilation entry points in the codebase.

### Diagram 1: EP Execution Paths & Code Entities

```mermaid
graph TD
    A[""User Dispatch Call""] --> B[""ll_dispatch_select_algo""]
    B --> C[""LlDispatchAlgo::kDefault""]
    B --> D[""LlDispatchAlgo::k2SidedRmLsa""]
    B --> E[""LlDispatchAlgo::kCftRmLsa""]
    
    C --> F[""ll_dispatch_jit_source""]
    D --> F
    E --> F
    
    F --> G[""nccl_ep_jit_ll_dispatch_kernel""]
    
    subgraph "HT Path Components"
        H[""ht_ep::dispatch_kernel_impl""] --> I[""PullTmaStage""]
        J[""ht_ep::combine_kernel_impl""] --> K[""acc_prob_storage_t""]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
**Sources:** `nccl_ep/device/jit/ll_dispatch_jit.cuh:52-94` [nccl_ep/device/jit/ll_dispatch_jit.cuh:52-94](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:106-153` [nccl_ep/device/jit/ll_dispatch_jit.cuh:106-153](), `nccl_ep/device/ht_ep.cuh:75-139` [nccl_ep/device/ht_ep.cuh:75-139]()

### Diagram 2: Environment Config and JIT Subsystem

```mermaid
graph TD
    AA[""std::getenv""] --> BB[""nccl_ep_env_init""]
    BB --> CC[""ncclEpEnvConfig""]
    CC --> DD[""handle->group->env""]
    
    DD --> EE[""dispatch_jit_source""]
    EE --> FF[""kDispatchJitEntryName""]
    
    GG[""Quantization Recipes""] --> HH[""DispatchRecipeDeviceTypes""]
    HH --> II[""size_u8""]
    
    style AA fill:#fff,stroke:#000,stroke-width:1px
    style CC fill:#fff,stroke:#000,stroke-width:1px
    style FF fill:#fff,stroke:#000,stroke-width:1px
```
**Sources:** `nccl_ep/nccl_ep_env.cc:87-127` [nccl_ep/nccl_ep_env.cc:87-127](), `nccl_ep/device/jit/ht_dispatch_jit.cuh:83-159` [nccl_ep/device/jit/ht_dispatch_jit.cuh:83-159](), `nccl_ep/include/common.hpp:156-198` [nccl_ep/include/common.hpp:156-198]()

---
## Summary Table of Key Concepts

| Term | Category | Primary Code File / Header | Core Role |
| :--- | :--- | :--- | :--- |
| **HT** | Algorithm | `nccl_ep/device/ht_ep.cuh` [nccl_ep/device/ht_ep.cuh:1-163]() | High-throughput hierarchical dispatch/combine |
| **LL** | Algorithm | `nccl_ep/device/ll_ep.cuh` [nccl_ep/device/ll_ep.cuh:1-35]() | Low-latency point-to-point dispatch/combine |
| **TMA** | Hardware | `nccl_ep/device/ht_ep.cuh` [nccl_ep/device/ht_ep.cuh:73-130]() | Asynchronous tensor memory bulk transfers |
| **CFT** | Fabric | `nccl_ep/nccl_ep_env.h` [nccl_ep/nccl_ep_env.h:93-98]() | Counted fabric transport optimization |
| **JIT** | Runtime | `nccl_ep/device/jit/ll_dispatch_jit.cuh` [nccl_ep/device/jit/ll_dispatch_jit.cuh:26-105]() | Runtime kernel specialization and compilation |
| **M2N** | Library | `nccl_m2n/src/nccl_m2n.h` | Cross-group resharding and mesh management |

**Sources:** `nccl_ep/README.md:57-64` [nccl_ep/README.md:57-64](), `nccl_ep/device/ht_ep.cuh:73-130` [nccl_ep/device/ht_ep.cuh:73-130](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:26-105` [nccl_ep/device/jit/ll_dispatch_jit.cuh:26-105](), `nccl_ep/nccl_ep_env.h:93-98` [nccl_ep/nccl_ep_env.h:93-98]()