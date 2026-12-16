<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · extra page LL Kernels and Layout · fetched 2026-11-22 -->

# LL Kernels and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/jit/ll_dispatch_jit.cuh](nccl_ep/device/jit/ll_dispatch_jit.cuh)
- [nccl_ep/device/ll/ll_common.cuh](nccl_ep/device/ll/ll_common.cuh)
- [nccl_ep/device/ll/ll_gin.cuh](nccl_ep/device/ll/ll_gin.cuh)
- [nccl_ep/device/ll/ll_logfmt.cuh](nccl_ep/device/ll/ll_logfmt.cuh)
- [nccl_ep/device/ll/ll_mask.cuh](nccl_ep/device/ll/ll_mask.cuh)
- [nccl_ep/device/ll_ep.cuh](nccl_ep/device/ll_ep.cuh)
- [nccl_ep/include/common.hpp](nccl_ep/include/common.hpp)
- [nccl_ep/tests/test_ll_epoch_protocol.cu](nccl_ep/tests/test_ll_epoch_protocol.cu)
- [nccl_ep/tests/test_quantization_recipe.cu](nccl_ep/tests/test_quantization_recipe.cu)

</details>



## Purpose and Scope

This page provides full technical documentation for the Low-Latency (LL) path within `nccl-extensions` (`nccl_ep`), focusing on dispatch and combine kernel implementations (`dispatch/combine_kernel_impl`), low-latency layouts, buffer architectures, wire formats (`DispatchHdr`), epoch protocols, active-rank masking, LogFMT compression, and GIN (GPU Initiated Network) communication helpers.

Sources: `nccl_ep/device/ll_ep.cuh:1-162`, `nccl_ep/include/common.hpp:1-52`

---

## Low-Latency Layouts and Buffer Architecture

The low-latency subsystem organizes communication buffers into double-buffered epochs, maintaining strict 128-byte alignment (`NUM_BUFFER_ALIGNMENT_BYTES = 128`) to facilitate efficient vector loads and stores (`int4`) [nccl_ep/include/common.hpp:21()]. Tokens are routed via two primary transport paths depending on peer topology:
1. **Intra-LSA (NVLink Direct Path):** Peers reachable via NVLink bypass receive staging buffers by writing directly into the target rank's receive window (`recvBuf`) using split layouts. Headers and payloads are written independently [nccl_ep/device/ll_ep.cuh:66-138].
2. **Cross-LSA (RDMA Path):** Peers across network boundaries utilize `gin.put` transactions to transmit interleaved message slots containing headers, payloads, and optional scales [nccl_ep/device/ll_ep.cuh:74-75, nccl_ep/device/ll/ll_gin.cuh:31-54()].

```mermaid
graph TD
    subcode["Code Entity Space"]
        ST["sendToken()"] --> P2P{"dstSrcRankP2pPtr != 0"}
        P2P -->|Yes NVLink| NV["st_na_global() -> Split Layout"]
        P2P -->|No RDMA| RD["ginPut() -> Interleaved Slot"]
        NV --> RW["recvDataWindow / rcvScalesWin"]
        RD --> SW["syncWindow / GIN Net"]
    end
```
*Figure 1: Natural Language to Code Entity Space mapping for low-latency token dispatch routing.*

Sources: `nccl_ep/device/ll_ep.cuh:66-158`, `nccl_ep/include/common.hpp:18-22`, `nccl_ep/device/ll/ll_gin.cuh:31-54`

---

## DispatchHdr Wire Format and Token Routing Metadata

Messages transferred over the LL path are prefixed with a `DispatchHdr` structure that dictates routing, token identifiers, and top-k expert selection indices (`rtr`) [nccl_ep/device/ll/ll_common.cuh:99-137()]. 

When tokens arrive at a destination rank under the rank-major layout (`NCCL_EP_LAYOUT_RANK_MAJOR`), the `recordRankMajorRecvTokenMetadata` helper processes the wire header cooperatively across warp lanes [nccl_ep/device/ll/ll_common.cuh:99-137()]:

```cpp
__device__ __forceinline__ void recordRankMajorRecvTokenMetadata(
    const DispatchHdr<NCCL_EP_LAYOUT_RANK_MAJOR>* recvHdr,
    int slot, int numTopk, int numLocalExperts, int currRank,
    int laneId, int* recvSrcInfo, int32_t* outRecvTopkIdx,
    float* outRecvTopkWeights, ncclEpExpertIdKind_t recvTopkIdxKind)
```

- **Lane 0 Actions:** Records the `token_id` and staging `slot` into `recvSrcInfo` [nccl_ep/device/ll/ll_common.cuh:113-115()].
- **Top-K Evaluation:** Evaluates expert routing IDs against local expert ranges (`globalExpertStartIdx`) and populates global or local expert indices into output tensors [nccl_ep/device/ll/ll_common.cuh:116-136()].

Sources: `nccl_ep/device/ll/ll_common.cuh:99-137`, `nccl_ep/device/ll_ep.cuh:126-140`

---

## Epoch Protocol and Double-Buffering Mechanics

Low-latency communications rely on an epoch state machine (`LowLatencyEpochState`) to alternate between buffer banks without synchronization hazards [nccl_ep/device/ll/ll_common.cuh:18-72()]. Split-phase operations allow send and receive actions to be invoked independently or combined [nccl_ep/tests/test_ll_epoch_protocol.cu:23-45()].

```mermaid
graph TD
    Start["selectLowLatencyEpoch()"] --> CheckPhases{"phases & SEND_PHASE"}
    CheckPhases -->|Send Only| SetPending["epochState->pending_epoch = epoch; send_in_flight = 1"]
    CheckPhases -->|Full Op| IncEpoch["epochState->epoch++"]
    SetPending --> RecvCall["recvOnly() / completeFullLowLatencyEpoch()"]
    RecvCall --> IncEpochRecv["epochState->epoch++ ; send_in_flight = 0"]
```
*Figure 2: State transitions in `selectLowLatencyEpoch` and epoch advancement.*

Key functions governing epoch transitions:
- `selectLowLatencyEpoch`: Determines the active send buffer bank and tracks in-flight split-phase transactions [nccl_ep/device/ll/ll_common.cuh:18-40()].
- `completeFullLowLatencyEpoch`: Advances the epoch counter at grid-wide synchronization points or elected CTA boundaries [nccl_ep/device/ll/ll_common.cuh:59-72()].

Sources: `nccl_ep/device/ll/ll_common.cuh:18-72`, `nccl_ep/tests/test_ll_epoch_protocol.cu:23-45`

---

## Mask Kernels and Hybrid Synchronization Barriers

Active-rank fault tolerance utilizes rank bitmasks where `1` indicates an active rank and `0` signifies a failed or masked rank (`rankMask == nullptr` disables masking) [nccl_ep/device/ll/ll_mask.cuh:18-29()].

The `maskAwareBarrier` implementation coordinates synchronization across mixed NVLink and RDMA topologies [nccl_ep/device/ll/ll_mask.cuh:44-151()]:
- **NVLink Peers:** Exchange state via direct P2P atomic updates and acquire loads (`st_release_sys_global` / `ld_acquire_sys_global`) [nccl_ep/device/ll/ll_mask.cuh:89, 112()].
- **RDMA Peers:** Utilize asynchronous GIN signals via `sendGinBarrierSignal` (a 0-byte put carrying `ncclGin_SignalAdd`) [nccl_ep/device/ll/ll_mask.cuh:86(), nccl_ep/device/ll/ll_gin.cuh:79-88()].
- **Timeouts:** Bounded by `timeoutCycles` (derived from `NUM_TIMEOUT_CYCLES`), exceeding which forces the unresponsive peer's mask bit to `0` [nccl_ep/include/common.hpp:44(), nccl_ep/device/ll/ll_mask.cuh:110-117()].

Sources: `nccl_ep/device/ll/ll_mask.cuh:19-151`, `nccl_ep/device/ll/ll_gin.cuh:79-88`, `nccl_ep/include/common.hpp:42-48`

---

## LogFMT Compression and GIN Transport Helpers

### LogFMT-10 Compression
The LL path supports LogFMT-10 compression to reduce bandwidth consumption for float16/bfloat16 payloads [nccl_ep/device/ll/ll_logfmt.cuh:15-104()]:
- `logfmtEncode`: Computes per-128-channel amax/amin values, converts values into 10-bit logarithmic representations packed into 160-bit words, and preserves sign bits [nccl_ep/device/ll/ll_logfmt.cuh:16-92()].
- `logfmtCheckAmaxmin` & `logfmtDecodeAccumulate`: Verify scaling factors and reconstruct floating-point accumulations during receive operations [nccl_ep/device/ll/ll_logfmt.cuh:107-148()].

### GIN Transport Helpers
Network operations interface with NCCL's GIN transport layer using specialized context extractors and put primitives [nccl_ep/device/ll/ll_gin.cuh:18-75()]:
- `getCommId(int hashKey)` and `getCtxId(int hashKey)`: Decompose launch hash keys into communicator and context IDs based on `MAX_NCCL_GIN_CTX_PER_COMM` [nccl_ep/device/ll/ll_gin.cuh:16-24()].
- `ginPut`: Wraps `ncclGin::put` across world teams with zero-counter configurations [nccl_ep/device/ll/ll_gin.cuh:31-54()].
- `waitGinSignal`: Polls signal slots until receipt thresholds are satisfied or timeouts occur [nccl_ep/device/ll/ll_gin.cuh:60-75()].

Sources: `nccl_ep/device/ll/ll_logfmt.cuh:15-148`, `nccl_ep/device/ll/ll_gin.cuh:18-88`

---

## Kernel Implementation Dispatch

Kernel variants are selected dynamically at runtime via `ll_dispatch_select_algo` based on hardware features, quantization recipes, layout specifications, and CFT (Custom Fabric Transport) configurations [nccl_ep/device/jit/ll_dispatch_jit.cuh:30-94()].

| `LlDispatchAlgo` Enum | Target Implementation / Role | Key Constraints & Eligibility |
| :--- | :--- | :--- |
| `kDefault` | General umbrella dispatch kernel | Universal fallback for complex layouts, expert-major modes, or partial tiles [nccl_ep/device/jit/ll_dispatch_jit.cuh:33-35()]. |
| `k2SidedRmLsa` | STORE LSA-only rank-major SIMT kernel | NVLink-only, rank-major layout, full warp-sized vector tiles, recipes: NONE, FWD, DS_FP8E3M4 [nccl_ep/device/jit/ll_dispatch_jit.cuh:36-38()]. |
| `kCftRmLsa` | CFT LSA-only rank-major kernel | Enabled when CFT is active and recipe is `NONE` [nccl_ep/device/jit/ll_dispatch_jit.cuh:39-42()]. |
| `k2SidedRmLsaTma` | TMA-pipelined SEND LSA kernel | Selected when `lsaMode == NcclEpDispatchLsaMode::kTma` and eligibility criteria are met [nccl_ep/device/jit/ll_dispatch_jit.cuh:43-47()]. |

Sources: `nccl_ep/device/jit/ll_dispatch_jit.cuh:30-94`

---

