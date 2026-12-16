<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · extra page Split Prefill, Ring Collectives and Kernels · fetched 2026-11-19 -->

# Split Prefill, Ring Collectives and Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/split/src/engine_parts.hpp](src/split/src/engine_parts.hpp)
- [src/split/src/gguf.cpp](src/split/src/gguf.cpp)
- [src/split/src/gguf.hpp](src/split/src/gguf.hpp)
- [src/split/src/hip/cuda.h](src/split/src/hip/cuda.h)
- [src/split/src/hip/fnx_hip.h](src/split/src/hip/fnx_hip.h)
- [src/split/src/hip/peer.h](src/split/src/hip/peer.h)
- [src/split/src/hip/peer_policy.hpp](src/split/src/hip/peer_policy.hpp)
- [src/split/src/hip/rccl.h](src/split/src/hip/rccl.h)
- [src/split/src/hip/rccl_dl.hpp](src/split/src/hip/rccl_dl.hpp)
- [src/split/src/kernels.cu](src/split/src/kernels.cu)
- [src/split/src/kernels.hpp](src/split/src/kernels.hpp)
- [src/split/src/moe_mma.cu](src/split/src/moe_mma.cu)
- [src/split/src/moe_mma_iq.cuh](src/split/src/moe_mma_iq.cuh)
- [src/split/src/pf_common.cuh](src/split/src/pf_common.cuh)
- [src/split/src/pf_ring_plan.hpp](src/split/src/pf_ring_plan.hpp)
- [src/split/src/prefill.cu](src/split/src/prefill.cu)
- [src/split/src/qsa.cuh](src/split/src/qsa.cuh)
- [src/split/src/rope.hpp](src/split/src/rope.hpp)
- [src/split/src/store.cpp](src/split/src/store.cpp)
- [src/split/src/tensor_convert.hpp](src/split/src/tensor_convert.hpp)
- [src/split/src/topk.cuh](src/split/src/topk.cuh)
- [src/split/tools/convert_dump.cpp](src/split/tools/convert_dump.cpp)
- [src/split/tools/peer_policy_test.cpp](src/split/tools/peer_policy_test.cpp)
- [src/split/tools/rccl_policy_test.cpp](src/split/tools/rccl_policy_test.cpp)
- [tests/split/convert_check.py](tests/split/convert_check.py)

</details>



This page documents the distributed chunked prefill subsystem, ring communication planning, dynamic RCCL loading, peer execution policies, and platform-specific device kernels located in `src/split/src/`. It details how multi-card setups process prompt tokens through tensor-core GEMMs, ring-based reduce-scatter/all-gather collectives, hyper-connection mixing, recurrent GDN steps, and HIP/CUDA compatibility shims.

---

## 1. Chunked Distributed Prefill Architecture

Prompt evaluation (`prefill.cu`) splits incoming token rows into chunks of up to `FNX_PF_ROWS` (default `4096`) [src/split/src/prefill.cu:1-6](). Dense matrices are dequantized to `f16` and multiplied via cuBLAS tensor cores (`f16 x f16` with `fp32` accumulation). Router and indexer projections execute as `f32` SGEMMs, and routed experts run through decode-style arithmetic kernels in batches of up to `PF_JOB` rows per expert [src/split/src/prefill.cu:1-6]().

Memory allocation for the prompt pipeline is managed via custom device and pinned host allocators (`Arena`, `palloc`, `hpalloc`) that track byte consumption against available VRAM [src/split/src/prefill.cu:44-55](), [src/split/src/pf_common.cuh:41-74]().

```mermaid
graph TD
    PromptInput["PromptInputTokens"] --> ChunkSplit["ChunkSplitter(FNX_PF_ROWS)"]
    ChunkSplit --> ArenaAlloc["fnx::Arena & fnx::palloc()"]
    ArenaAlloc --> DenseDeq["Dequantize Dense to f16"]
    DenseDeq --> CublasGemm["cuBLAS Tensor-Core GEMM"]
    CublasGemm --> HcbPrep["k_hcb_prep / k_hcb_lo"]
    HcbPrep --> RingCollect["Ring Collectives (pf_ring_run)"]
    RingCollect --> StateOut["Residuals, KV, QSA, Recurrent States"]

    subgraph CodeSpace["Code Entities"]
        ArenaAlloc -.->|uses| ArenaStruct["fnx::Arena [src/split/src/prefill.cu:44-55]()"]
        DenseDeq -.->|calls| DeqKernel["k_q8s_f16 [src/split/src/pf_common.cuh:80-83]()"]
        HcbPrep -.->|executes| HcbKernel["k_hcb_prep [src/split/src/prefill.cu:97-145]()"]
    end
```

**Sources:** `src/split/src/prefill.cu:1-120]`, `src/split/src/pf_common.cuh:1-87]()`

---

## 2. Ring Collectives and Execution Planning

To sum chunk additions across multiple accelerator cards without centralized bottlenecks, Strata utilizes a ring-based reduce-scatter and all-gather strategy planned statically via `pf_ring_plan.hpp` [src/split/src/pf_ring_plan.hpp:1-12](). 

The prompt token states are partitioned into `n` parts across `n` cards. Each card executes a sequence of `PfRingOp` operations.

```mermaid
graph TD
    PlanGen["fnx::pf_ring_plan(n, g)"] --> OpSeq["Sequence of PfRingOp"]
    OpSeq --> OpPack["PfRingOp::PACK (Pack local addend)"]
    OpPack --> OpSend["PfRingOp::SEND / PASS (Transfer chunk)"]
    OpSend --> OpWait["PfRingOp::WAIT (Sync on flag)"]
    OpWait --> OpAdd["PfRingOp::ADD / GADD (Accumulate sum)"]
    OpAdd --> OpOut["PfRingOp::OUT (Write finished rows)"]

    subgraph CodeMapping["Code Entity Space"]
        OpPack -.->|kernel| PackKernel["k_pfr_pack [src/split/src/pf_common.cuh:91-97]()"]
        OpAdd -.->|kernel| AddKernel["k_pfr_add [src/split/src/pf_common.cuh:98-107]()"]
        OpWait -.->|driver op| WaitOp["cuStreamWaitValue32 / fnx_memop_wait [src/split/src/hip/cuda.h:30-37]()"]
    end
```

### Ring Operations (`PfRingOp::Kind`)
- `PACK`: Packs local addend rows into `f16` send buffers [src/split/src/pf_ring_plan.hpp:18]().
- `ADD`: Adds incoming remote slice to local addend [src/split/src/pf_ring_plan.hpp:19-20]().
- `SEND` / `PASS`: Forwards chunks around the ring [src/split/src/pf_ring_plan.hpp:21-22]().
- `SIGNAL` / `WAIT`: Synchronizes stream progress using 32-bit flags [src/split/src/pf_ring_plan.hpp:23-24]().
- `GADD`: Direct gather accumulation used in `pf_ring_plan_direct` [src/split/src/pf_ring_plan.hpp:28-30]().

**Sources:** `src/split/src/pf_ring_plan.hpp:1-108]`, `src/split/src/pf_common.cuh:88-131]()`

---

## 3. RCCL Dynamic Loading and Peer Policy Decisions

To optimize multi-GPU/multi-HIP performance on AMD platforms, Strata dynamically loads AMD's RCCL library (`librccl.so.1`) at runtime via `dlopen`, avoiding hard linking dependencies [src/split/src/hip/rccl_dl.hpp:1-4]().

### Runtime Loading and Peer Policy Flow
- **`rccl_load()`**: Resolves symbols (`ncclCommInitAll`, `ncclAllReduce`, `ncclGroupStart`, etc.) from the shared object [src/split/src/hip/rccl_dl.hpp:33-59]().
- **`rccl_decide()`**: Evaluates environment variables (`FNX_PF_RCCL`) and peer-push availability to determine if RCCL should handle prompt reduction sums [src/split/src/hip/rccl_dl.hpp:63-83]().
- **`rccl_open()`**: Initializes communicators and executes a rigorous 4-card `fp16` all-reduce self-test [src/split/src/hip/rccl.h:40-125](). If validation fails, Strata seamlessly falls back to the host memory exchange path with a single log warning.
- **`peer_decide()`**: Probes directed peer-to-peer memory access between cards governed by `FNX_PEER` [src/split/src/hip/peer_policy.hpp:1-41]().

**Sources:** `src/split/src/hip/rccl_dl.hpp:1-85]`, `src/split/src/hip/rccl.h:1-127]`, `src/split/src/hip/peer_policy.hpp:1-43]()`

---

## 4. Device Kernels, Shims and Platform Compatibility

The split engine relies on specialized device kernels for matrix vector multiplication (`mmvq`), quantized GEMV (`q8s_gemv`), hyper-connection setup (`k_hcb_prep`), MoE routing (`route`, `moe_combine`), and recurrent chunk processing (`gdn_core`) [src/split/src/kernels.hpp:40-112]().

For AMD HIP compilation targets, a compatibility layer maps CUDA driver stream memory operations and execution constraints to HIP equivalents:

- **Stream Memory Operations (`cuda.h`)**: Implements `cuStreamWriteValue32` and `cuStreamWaitValue32` using custom kernel spinners (`fnx_memop_write`, `fnx_memop_wait`) or native runtime calls depending on `FNX_HIP_MEMOP` [src/split/src/hip/cuda.h:1-53]().
- **Side Streams and Memory Shims (`fnx_hip.h`)**: Provides asynchronous non-blocking stream allocation for `cudaMemcpy` and `cudaMemset` to avoid deadlocks during CUDA graph capture [src/split/src/hip/fnx_hip.h:44-85]().

**Sources:** `src/split/src/kernels.hpp:1-404]`, `src/split/src/hip/cuda.h:1-55]`, `src/split/src/hip/fnx_hip.h:1-86]()`

---

