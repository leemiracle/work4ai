<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · page 2 NCCL EP: Expert Parallelism Library · fetched 2026-11-24 -->

# NCCL EP: Expert Parallelism Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/README.md](nccl_ep/README.md)
- [nccl_ep/ep_bench.cu](nccl_ep/ep_bench.cu)
- [nccl_ep/include/nccl_ep.h](nccl_ep/include/nccl_ep.h)
- [nccl_ep/nccl_ep.cc](nccl_ep/nccl_ep.cc)
- [nccl_ep/nccl_ep_env.cc](nccl_ep/nccl_ep_env.cc)
- [nccl_ep/nccl_ep_env.h](nccl_ep/nccl_ep_env.h)

</details>



## Purpose and Scope

The NCCL EP (Expert Parallelism) library is a specialized extension built on top of the NCCL Device API designed to accelerate Mixture-of-Experts (MoE) communication workloads in distributed deep learning systems [`nccl_ep/README.md:1-5`](). It provides optimized, hardware-aware primitives for token "dispatch" (routing tokens from attention/MLP layers to designated expert ranks) and "combine" (gathering expert outputs back to source token layouts) [`nccl_ep/README.md:53-56`](). 

As a parent overview page, this document introduces the core architectural pillars of NCCL EP—including its dual execution paths, routing metadata layouts, and lifecycle APIs—while deferring granular technical deep-dives to its dedicated child pages.

Sources: `nccl_ep/README.md:1-5`, `nccl_ep/README.md:53-56`

---

## Core Architecture and Execution Pillars

NCCL EP bridges distributed token routing by exposing two distinct communication engines tailored for specific operational regimes: the **Low-Latency (LL)** path and the **High-Throughput (HT)** path [`nccl_ep/README.md:57-61`]. 

```mermaid
graph TD
    UserApp["User Application"] -->|Calls API| PublicAPI["Public API Runtime\nncclEpCreateGroup / ncclEpDispatch"]
    PublicAPI -->|Selects Engine| Decision{Algorithm Mode}
    Decision -->|LL Mode| LLPath["Low-Latency Engine\nll_ep.cuh / LSA / GIN"]
    Decision -->|HT Mode| HTPath["High-Throughput Engine\nht_ep.cuh / TMA / NVLink"]
    LLPath --> DeviceExecution["GPU Device Execution"]
    HTPath --> DeviceExecution
```
*Diagram 1: Natural Language to Code Entity Space for NCCL EP Dispatch Routing.*
Sources: `nccl_ep/README.md:53-64`

### Algorithms: Low-Latency vs. High-Throughput
- **Low-Latency (LL):** Tailored for latency-sensitive workloads such as auto-regressive LLM inference with small batch sizes [`nccl_ep/README.md:57-59`]. It utilizes direct point-to-point communication channels, Load-Store Accessible (LSA) primitives over NVLink, and GPU-Initiated Networking (GIN) `put`/`signal` operations over RDMA fabrics [`nccl_ep/README.md:5-6`, `nccl_ep/README.md:59`].
- **High-Throughput (HT):** Tailored for training and large-batch prefilling workloads [`nccl_ep/README.md:60`]. HT employs hierarchical communication strategies (NVLink intra-node aggregation combined with RDMA inter-node transport) while leveraging advanced Hopper hardware primitives including warp-specialized execution pipelines and Tensor Memory Accelerator (TMA) units [`nccl_ep/README.md:60-61`].

---

## Sub-Topics and Child Pages

### 2.1 Public API and Host Runtime

The host runtime manages group initialization, tensor descriptors, routing metadata lifecycle, and execution sequencing. Host-side entry points such as `ncclEpCreateGroup` and `ncclEpGroupDestroy` handle cluster topology and memory allocator configuration, while handle management functions (`ncclEpCreateHandle`, `ncclEpUpdateHandle`) cache static token routing maps [`nccl_ep/README.md:76-90`]. Communication is executed via `ncclEpDispatch`, `ncclEpCombine`, and `ncclEpComplete` [`nccl_ep/README.md:96-98`]. The runtime also incorporates environment variable parsing for operational toggles via `nccl_ep_env_init` [`nccl_ep/nccl_ep_env.cc:87-127`].

For details, see [Public API and Host Runtime](#2.1).

Sources: `nccl_ep/README.md:76-98`, `nccl_ep/nccl_ep_env.cc:87-127`

### 2.2 High-Throughput (HT) Path

The High-Throughput subsystem implements hierarchical data movement designed for maximum bandwidth utilization during large-batch training and prefill phases. It orchestrates pull-push transfer pipelines, local expert permutations, and metadata preprocessing via scan kernels that dynamically construct expert routing tables (`scan_impl_flat`, `scan_impl_em`) [`nccl_ep/README.md:60-61`].

For details, see [High-Throughput (HT) Path](#2.2).

Sources: `nccl_ep/README.md:60-61`

### 2.3 Low-Latency (LL) Path

The Low-Latency path minimizes CPU overhead and synchronization delays for inference queries. It manages epoch-based ring/all-to-all buffers, Low-Latency layouts, and LSA/GIN transport primitives [`nccl_ep/README.md:5-6`, `nccl_ep/README.md:57-59`]. Host adapters (`call_dispatch`, `call_combine`) resolve SM and warp geometry at runtime to dispatch optimized LSA or TMA execution kernels [`nccl_ep/include/nccl_ep.h:1-164`].

For details, see [Low-Latency (LL) Path](#2.3).

Sources: `nccl_ep/README.md:5-6`, `nccl_ep/README.md:57-59`, `nccl_ep/include/nccl_ep.h:1-164`

### 2.4 JIT Compilation Subsystem

To accommodate varying token counts, hardware configurations, and quantization recipes without incurring massive binary static compilation bloat, NCCL EP features a runtime JIT compilation subsystem (`jit_runtime`). It leverages the `nvcc` compiler driver to compile source literals dynamically, staging generated headers (`config.h`) and caching specialized per-operation kernels.

For details, see [JIT Compilation Subsystem](#2.4).

Sources: `nccl_ep/README.md:41`

### 2.5 Quantization Recipes

To support lower-precision tensor representations efficiently, NCCL EP implements multiple dispatch and combine quantization schemes (including `NONE`, `FWD`, `DS_FP8E3M4`, `NVFP4`, and `MXFP8`). Host-side recipe resolution coordinates with device-side conversion paths to pack and unpack token features during transit.

For details, see [Quantization Recipes](#2.5).

Sources: `nccl_ep/README.md:42`

### 2.6 EP Testing and Benchmarking

Validation and performance profiling are driven by a comprehensive test suite (`tests/` directory) and benchmarking binaries like `ep_bench.cu` [`nccl_ep/README.md:119`]. These drivers execute rank-spawning, UID bootstrapping, receive-budget calculations, and CUDA graph capture validation under various chunk configurations and overflow policies [`nccl_ep/ep_bench.cu:6-40`].

For details, see [EP Testing and Benchmarking](#2.6).

```mermaid
graph TD
    TestHarness["run_tests.sh Shell Orchestration"] -->|Spawns MPI Ranks| GTestSuites["GTest Suites & Drivers\nep_test.cu / ep_bench.cu"]
    GTestSuites -->|Exercises| HostRuntime["ncclEpDispatch / ncclEpCombine"]
    HostRuntime -->|Validates| CoreEngines["HT & LL Communication Kernels"]
```
*Diagram 2: Verification and Testing Flow across Code Entities.*
Sources: `nccl_ep/README.md:119`, `nccl_ep/ep_bench.cu:6-40`

---

