<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · extra page LSA Primitives and TMA Pipelines · fetched 2026-11-22 -->

# LSA Primitives and TMA Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/cuda_compat_shims.cuh](nccl_ep/device/cuda_compat_shims.cuh)
- [nccl_ep/device/device_primitives.cuh](nccl_ep/device/device_primitives.cuh)
- [nccl_ep/device/ll/ll_combine_lsa.cuh](nccl_ep/device/ll/ll_combine_lsa.cuh)
- [nccl_ep/device/ll/ll_common.cuh](nccl_ep/device/ll/ll_common.cuh)
- [nccl_ep/device/ll/ll_dispatch_lsa.cuh](nccl_ep/device/ll/ll_dispatch_lsa.cuh)
- [nccl_ep/device/ll/ll_ep_smem.cuh](nccl_ep/device/ll/ll_ep_smem.cuh)
- [nccl_ep/device/macros.cuh](nccl_ep/device/macros.cuh)

</details>



## Purpose and Scope

This page provides full technical documentation for the Low-Latency (LL) Local Sub-Agent (LSA) primitives, data movement kernels, shared-memory budgeting, and TMA (Tensor Memory Accelerator) pipelines implemented in `nccl_ep/device/ll/ll_dispatch_lsa.cuh`, `nccl_ep/device/ll/ll_combine_lsa.cuh`, and `nccl_ep/device/device_primitives.cuh`. 

Unlike the general LL dispatch and combine paths which include fallback routes via GIN (Global Inter-Node) RDMA transport, the LSA path assumes all destination ranks are NVLink-reachable within the same local team. This specialized scope enables streamlined, high-performance execution using direct P2P stores, hardware atomics, `mbarrier` objects, and TMA asynchronous bulk copies.

---

## 1. Device Primitives and Wire-Type Helpers (`device_primitives.cuh`)

The LSA and LL data paths rely on specialized device-level primitives for warp-unrolled copying, type casting, wire-format mapping, and atomic signaling.

### Warp-Level Copying and Wire Types
Vectorized copies across warp lanes are managed by compile-time unrolled macros and type-trait templates defined in `nccl_ep/device/device_primitives.cuh`:
* `UNROLLED_WARP_COPY`: A macro that unrolls loops over warp lanes (`LANE_ID < 32` multiplied by an unroll factor) to load and store data blocks using customizable load/store functions [nccl_ep/device/device_primitives.cuh:23-48]().
* `wire_type`: A template mapping NCCL data types (`ncclDataType_t`) to their corresponding unsigned integer wire representations (e.g., `ncclFloat32` $\to$ `uint32_t`, `ncclFloat16`/`ncclBfloat16` $\to$ `uint16_t`, and 8-bit types $\to$ `uint8_t`) [nccl_ep/device/device_primitives.cuh:115-142]().
* Token Pair Converters: `ld_token_pair` and `st_token_pair` handle per-dtype conversions (such as `__half22float2` and `__float22half2_rn`) between raw buffer bases and `float2` accumulator pairs [nccl_ep/device/device_primitives.cuh:150-177]().

### Atomics, Fences, and Compatibility Shims
* `compiler_fence`: Emits a compiler barrier memory clobber (`asm volatile("" ::: "memory");`) without issuing a hardware fence [nccl_ep/device/device_primitives.cuh:56-58]().
* `ld_read_only_global`: Wraps `__ldg` for read-only global memory cache loads [nccl_ep/device/device_primitives.cuh:60-63]().
* `atomic_add_relaxed_global` and `atomic_or_relaxed_shared`: Provide relaxed atomic updates for counters and masks [nccl_ep/device/device_primitives.cuh:65-72]().
* CUDA Compatibility Shims (`nccl_ep/device/cuda_compat_shims.cuh`): Provide fallback implementations for CUDA 13+ features (such as `cuda::ptx::elect_sync` for warp leader election and `cp_async_bulk` for shared-to-global asynchronous bulk copies with `mbarrier` completion tracking) when compiling on earlier CUDA toolchains [nccl_ep/device/cuda_compat_shims.cuh:34-93]().

Sources: `nccl_ep/device/device_primitives.cuh`, `nccl_ep/device/cuda_compat_shims.cuh`

---

## 2. LSA Kernels: 1-Sided vs 2-Sided Execution

The LSA dispatch and combine operations remove RDMA/GIN fallbacks, operating entirely over NVLink direct peer-to-peer (P2P) memory accesses.

### LSA Dispatch Pipeline (`ll_dispatch_lsa.cuh`)
The LSA dispatch kernel splits token routing into header copying and payload writing:
* `lsaDispatchScaleBytes`: Computes per-token scale byte requirements for unquantized, forwarded scales (`NCCL_EP_DISP_QUANT_FWD`), or fused DS-FP8E3M4 payloads [nccl_ep/device/ll/ll_dispatch_lsa.cuh:32-42]().
* `sendTokenHeaderLsa`: Copies the split-layout routing header (`DispatchHdr`) into the destination rank's slot and computes the peer payload destination address [nccl_ep/device/ll/ll_dispatch_lsa.cuh:46-67]().
* `sendTokenLsa`: Executes direct NVLink vector copies of token data and optional scales into peer buffers or zero-copy output windows [nccl_ep/device/ll/ll_dispatch_lsa.cuh:74-116]().
* `sendTokenDsFp8Lsa`: Handles pre-quantized or on-the-fly DS-FP8E3M4 quantization and scale writing across NVLink [nccl_ep/device/ll/ll_dispatch_lsa.cuh:119-157]().

```mermaid
graph TD
    A["InputTokenData(srcData)"] --> B["sendTokenHeaderLsa"]
    B --> C["PeerHeaderSlot(dstHdrInt4)"]
    B --> D["ComputePayloadDest(payloadDst)"]
    D --> E["ZeroCopyWindowResolve(resolveLsaRecvPointer)"]
    E --> F["VectorStoreNVLink(dstDataVec)"]
    
    sub_sources[Sources: nccl_ep/device/ll/ll_dispatch_lsa.cuh]
```
Sources: `nccl_ep/device/ll/ll_dispatch_lsa.cuh`

### LSA Combine Pipeline (`ll_combine_lsa.cuh`)
The LSA combine kernel executes a rank-major 2-sided reduction flow:
* `sendRankFinishFlagLsa`: Publishes a ready/finish flag into the target rank's receive flag buffer via relaxed system atomics (`st_relaxed_sys_global`) [nccl_ep/device/ll/ll_combine_lsa.cuh:84-97]().
* `waitForAllRanksFinishLsa`: Each thread independently polls peer completion flags with timeout tracking (`clock64()`), using warp-parallel checks and `__syncthreads()` propagation to synchronize access without grid-wide barriers [nccl_ep/device/ll/ll_combine_lsa.cuh:119-140]().

Sources: `nccl_ep/device/ll/ll_combine_lsa.cuh`

---

## 3. Shared-Memory Budgeting and TMA Pipelines (`ll_ep_smem.cuh`)

Dynamic shared-memory allocation and asynchronous TMA transfers are governed by layout formulas in `nccl_ep/device/ll/ll_ep_smem.cuh`.

### Layout and Unroll Calculations
* `send_unrolls`: Determines the warp unroll factor (`kMaxSendUnrolls` = 4 or `kMinSendUnrolls` = 2) based on hidden dimension alignment [nccl_ep/device/ll/ll_ep_smem.cuh:60-63]().
* `recv_unrolls`: Selects the smallest receive unroll factor where the receive group (decode warps plus TMA management warps) fits within the maximum CTA warp limit (`kMaxCtaWarps` = 32) [nccl_ep/device/ll/ll_ep_smem.cuh:88-93]().
* `send_warp_smem_bytes` / `send_smem_bytes`: Computes per-warp shared memory required for multi-stage (`kNumStages` = 3) TMA buffers and metadata tails [nccl_ep/device/ll/ll_ep_smem.cuh:128-138]().
* `recv_tma_buffer_bytes`: Calculates buffer sizes for receive groups, including TMA barriers (`kRecvTmaBarriers` = 2 `mbarrier` objects) and padded token payloads [nccl_ep/device/ll/ll_ep_smem.cuh:140-143]().

```mermaid
graph TD
    A["HiddenDimensionAndDtype(hidden, elem_bytes)"] --> B["recv_unrolls"]
    B --> C["recv_padded_hidden_int4"]
    C --> D["recv_tma_buffer_bytes"]
    D --> E["mbarrierAndPayloadAllocation(kRecvTmaBarriers)"]
    E --> F["TMAAsyncBulkCopyAndPipeline"]

    sub_sources[Sources: nccl_ep/device/ll/ll_ep_smem.cuh]
```
Sources: `nccl_ep/device/ll/ll_ep_smem.cuh`

---

## Summary Table of Key LSA and TMA Functions

| Component / File | Symbol / Function Name | Role / Description |
| :--- | :--- | :--- |
| `device_primitives.cuh` | `UNROLLED_WARP_COPY` | Warp-unrolled memory copy macro across 32 lanes [nccl_ep/device/device_primitives.cuh:23-48]() |
| `device_primitives.cuh` | `wire_type` / `wire_t` | Compile-time wire datatype mapping for token transfers [nccl_ep/device/device_primitives.cuh:115-142]() |
| `ll_dispatch_lsa.cuh` | `sendTokenHeaderLsa` | Copies routing headers and computes peer slot addresses [nccl_ep/device/ll/ll_dispatch_lsa.cuh:46-67]() |
| `ll_dispatch_lsa.cuh` | `sendTokenLsa` | Executes direct NVLink token and scale transfers [nccl_ep/device/ll/ll_dispatch_lsa.cuh:74-116]() |
| `ll_combine_lsa.cuh` | `sendRankFinishFlagLsa` | Publishes 2-sided rank finish flags via system atomics [nccl_ep/device/ll/ll_combine_lsa.cuh:84-97]() |
| `ll_combine_lsa.cuh` | `waitForAllRanksFinishLsa` | Parallel peer readiness poll with timeout enforcement [nccl_ep/device/ll/ll_combine_lsa.cuh:119-140]() |
| `ll_ep_smem.cuh` | `recv_unrolls` | Computes optimal decode warp unrolling under CTA limits [nccl_ep/device/ll/ll_ep_smem.cuh:88-93]() |
| `ll_ep_smem.cuh` | `recv_tma_buffer_bytes` | Sizes TMA staging buffers and `mbarrier` storage [nccl_ep/device/ll/ll_ep_smem.cuh:140-143]() |

Sources: `nccl_ep/device/device_primitives.cuh`, `nccl_ep/device/ll/ll_dispatch_lsa.cuh`, `nccl_ep/device/ll/ll_combine_lsa.cuh`, `nccl_ep/device/ll/ll_ep_smem.cuh`

---

