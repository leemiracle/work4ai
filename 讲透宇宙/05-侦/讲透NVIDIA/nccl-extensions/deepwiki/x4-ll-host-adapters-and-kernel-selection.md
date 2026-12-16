<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · extra page LL Host Adapters and Kernel Selection · fetched 2026-11-24 -->

# LL Host Adapters and Kernel Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/ll/ll_dispatch_recipe.cuh](nccl_ep/device/ll/ll_dispatch_recipe.cuh)
- [nccl_ep/device/ll/ll_lsa_primitives.cuh](nccl_ep/device/ll/ll_lsa_primitives.cuh)
- [nccl_ep/device/ll_ep_adapter.cu](nccl_ep/device/ll_ep_adapter.cu)
- [nccl_ep/device/ll_ep_adapter.cuh](nccl_ep/device/ll_ep_adapter.cuh)
- [nccl_ep/device/ll_ep_cft.cuh](nccl_ep/device/ll_ep_cft.cuh)
- [nccl_ep/tests/test_ll_kernel_selection.cu](nccl_ep/tests/test_ll_kernel_selection.cu)

</details>



## Purpose and Scope
This page details the host-side infrastructure supporting the Low-Latency (LL) Expert Parallelism (EP) path in `nccl-extensions`. Specifically, it covers the host adapters (`call_dispatch`, `call_combine`, and `call_clean`), parameter structures, dynamic SM and warp geometry resolution, runtime kernel eligibility and recipe selection (`ll_dispatch_select_algo`, `ll_combine_select_kernel`), and the Compressed Fabric Transport (CFT) device path (`cftPairUsesCft`, `CftTileGeometry`).

---

## 1. Host Adapters: `call_dispatch`, `call_combine`, and `call_clean`

The host runtime coordinates low-latency operations by validating workspace geometry, configuring shared memory limits, setting up quantization recipes, and marshaling parameters into device-bound argument structures (`dispatch_kernel_args_t`). 

The primary adapter function for dispatch is `call_dispatch`, defined in `nccl_ep/device/ll_ep_adapter.cu` [nccl_ep/device/ll_ep_adapter.cu:92-149](). It performs the following orchestration tasks:
1. Validates that CFT zero-copy requests are paired with an LSA dispatch kernel and that peer IDs are correctly bound [nccl_ep/device/ll_ep_adapter.cu:97-101]().
2. Verifies that top-$k$ routing constraints fall within `[1, MAX_NUM_TOPK]` [nccl_ep/device/ll_ep_adapter.cu:103-106]().
3. Computes warp group and SM allocations based on the active expert and device SM counts [nccl_ep/device/ll_ep_adapter.cu:107-135]().
4. Constructs `dispatch_kernel_args_t` parameters (input/output pointers, scale buffers, rank masks, error flags) and invokes the JIT compiler launcher [nccl_ep/device/ll_ep_adapter.cu:137-149]().

For CFT-backed operations, shared memory budgeting is dynamically evaluated via `cft_dispatch_smem_bytes` [nccl_ep/device/ll_ep_adapter.cu:46-79](), which accounts for multi-slot stage sizing, metadata headers, destination scratch regions, and LSA-CFT list headers. Small payloads also evaluate adaptive put forms via `cft_counted_payload` [nccl_ep/device/ll_ep_adapter.cu:34-44]().

```mermaid
graph TD
    subgraph HostAdapterSpace
        A["call_dispatch"] --> B["cft_dispatch_smem_bytes"]
        A --> C["ll_cft_zero_copy_supported"]
        A --> D["Geometry Resolution"]
        D --> E["dispatch_kernel_args_t"]
        E --> F["launch_ll_dispatch"]
    end
    subgraph JITRuntimeSpace
        F --> G["ll_dispatch_jit_source"]
        G --> H["Compiled LL Kernel"]
    end
```
*Diagram 1: Control flow from `call_dispatch` host adapter to JIT compilation and kernel launch.*

**Sources:** `nccl_ep/device/ll_ep_adapter.cu` [nccl_ep/device/ll_ep_adapter.cu:25-149](), `nccl_ep/device/ll_ep_adapter.cuh` [nccl_ep/device/ll_ep_adapter.cuh:23-83]()

---

## 2. SM and Warp Geometry Resolution

Low-latency kernels rely on structured threadblock and warp geometry to overlap compute, communication, and quantization. The host adapter determines the execution grid dimensions using expert counts, maximum dynamic shared memory limits, and target hidden dimensions.

- **Warp Groups & Warps per Group**: The number of warp groups is calculated as `ceil_div(params.numExperts, params.numDeviceSms)` [nccl_ep/device/ll_ep_adapter.cu:107](). Each group's warp allocation is bounded by `combine_smem::kWarpSize / numWarpGroups` [nccl_ep/device/ll_ep_adapter.cu:108]().
- **Shared Quantization Staging**: When shared quantization (`DS_FP8E3M4`) is active under rank-major layouts, `ll_dispatch_stage_quant` checks whether the hidden dimension fits within shared memory limits (`kLlDsFp8SharedHiddenLimit = 16384`, bounded to 48 KiB) [nccl_ep/device/ll_ep_adapter.cuh:53-62]() and scales forwarding warps accordingly (`kLlDsFp8CompactWarps = 16`) [nccl_ep/device/ll_ep_adapter.cu:109-121]().
- **Control Warps**: The total warp count must satisfy `params.numTopk + kLlDispatchControlWarps <= numWarps`, ensuring sufficient control and forwarding warps exist to process all top-$k$ slots [nccl_ep/device/ll_ep_adapter.cu:131-135]().

**Sources:** `nccl_ep/device/ll_ep_adapter.cu` [nccl_ep/device/ll_ep_adapter.cu:92-149](), `nccl_ep/device/ll_ep_adapter.cuh` [nccl_ep/device/ll_ep_adapter.cuh:49-76]()

---

## 3. Kernel Eligibility and Recipe Selection

Runtime selection of low-latency algorithms is mediated by enums and selector functions defined in `ll_ep_adapter.cuh` and specialized JIT headers.

### Dispatch Modes and Combine Kernel Enums
- `NcclEpDispatchLsaMode`: Configures LSA dispatch behavior via `NCCL_EP_DISPATCH_LSA` (`kSimt`, `kTma`, or `kUniversal`) [nccl_ep/device/ll_ep_adapter.cuh:23-31]().
- `LlCombineKernel`: Resolves combine operations to specific execution paths (`kNone`, `kDefault`, `k2SidedRmLsa`, `k1SidedRmLsa`, `kAutoRmLsa`, `kInvalid`) [nccl_ep/device/ll_ep_adapter.cuh:33-47]().

### Algorithm Selection Logic
Kernel eligibility is determined by checking structural constraints such as layout types, quantization recipes, hidden dimension tile alignments, and NVLink-only flags. For instance:
- `ll_dispatch_select_algo` evaluates whether an operation qualifies for optimized TMA or SIMT LSA paths versus falling back to `LlDispatchAlgo::kDefault` [nccl_ep/tests/test_ll_kernel_selection.cu:29-37]().
- Partial input warp tiles or mismatched tensor element alignments automatically fall back to universal/default paths [nccl_ep/tests/test_ll_kernel_selection.cu:14-38]().
- `ll_combine_select_kernel` and `ll_combine_lsa_eligible` verify that receive buffers satisfy full tile requirements before enabling optimized LSA combine kernels [nccl_ep/tests/test_ll_kernel_selection.cu:102-137]().

```mermaid
graph TD
    subgraph SelectionLogic
        X["LL Request"] --> Y{"ll_dispatch_select_algo"}
        Y -->| "NVLink + Rank-Major + Full Tile" | Z1["kTma / kSimt LSA Kernel"]
        Y -->| "Partial Tile / Non-NVLink / Universal" | Z2["kDefault General Kernel"]
    end
```
*Diagram 2: Algorithm selection flow for low-latency dispatch operations.*

**Sources:** `nccl_ep/device/ll_ep_adapter.cuh` [nccl_ep/device/ll_ep_adapter.cuh:23-48](), `nccl_ep/tests/test_ll_kernel_selection.cu` [nccl_ep/tests/test_ll_kernel_selection.cu:14-139]()

---

## 4. CFT Device Path and Zero-Copy

The Compressed Fabric Transport (CFT) path provides accelerated peer-to-peer data movement for rank-major dispatches. 

- **Pair Transport Predicate**: `cftPairUsesCft` determines whether a given source and destination rank pair utilizes CFT fabrics (active when CFT is enabled and `srcRank != dstRank`) [nccl_ep/device/ll_ep_cft.cuh:70-74](). Self-sends always fall back to local stores because fabric loopback puts are unsupported [nccl_ep/device/ll_ep_cft.cuh:72]().
- **Tile Geometry**: `CftTileGeometry` defines ring buffering (`kRingDepth = 2`), header alignment (`kTileHdrBytes` aligned to 128 bytes), and payload offsets [nccl_ep/device/ll_ep_cft.cuh:80-100]().
- **Error Handling & Fault Tolerance**: `cftReportSendFailure` and `cftReportRecvFailure` monitor fabric completion and receive polling timeouts. Upon expiry, they atomically update the `asyncErrorFlag` in pinned host memory and trigger a device trap to safeguard against uncancelled asynchronous fabric writes [nccl_ep/device/ll_ep_cft.cuh:43-62]().
- **Zero-Copy Support**: `ll_cft_zero_copy_supported` checks compatibility with peer LSA windows and recipe constraints [nccl_ep/device/ll_ep_adapter.cu:25-30](), allowing direct remote pointer resolution via `resolveLsaRecvPointer` [nccl_ep/device/ll/ll_lsa_primitives.cuh:40-51]() and `ncclGetP2pPtr` [nccl_ep/device/ll/ll_lsa_primitives.cuh:53-80]().

**Sources:** `nccl_ep/device/ll_ep_adapter.cu` [nccl_ep/device/ll_ep_adapter.cu:25-30](), `nccl_ep/device/ll_ep_cft.cuh` [nccl_ep/device/ll_ep_cft.cuh:43-140](), `nccl_ep/device/ll/ll_lsa_primitives.cuh` [nccl_ep/device/ll/ll_lsa_primitives.cuh:40-80]()

---

