<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · extra page Layouts, Handles and Routing Metadata · fetched 2026-11-22 -->

# Layouts, Handles and Routing Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/ep_test.cu](nccl_ep/ep_test.cu)
- [nccl_ep/ep_test.py](nccl_ep/ep_test.py)
- [nccl_ep/include/ep_enums.h](nccl_ep/include/ep_enums.h)
- [nccl_ep/nccl_ep_cft.cc](nccl_ep/nccl_ep_cft.cc)
- [nccl_ep/nccl_ep_cft.h](nccl_ep/nccl_ep_cft.h)
- [nccl_ep/tests/test_handle_maps.cu](nccl_ep/tests/test_handle_maps.cu)
- [nccl_ep/tests/test_ht_bwd.cu](nccl_ep/tests/test_ht_bwd.cu)
- [nccl_ep/tests/test_lifecycle.cu](nccl_ep/tests/test_lifecycle.cu)
- [nccl_ep/tests/test_output_layout.cu](nccl_ep/tests/test_output_layout.cu)
- [nccl_ep/tests/test_zero_copy.cu](nccl_ep/tests/test_zero_copy.cu)

</details>



This section details the internal data layouts (`EXPERT_MAJOR`, `RANK_MAJOR`, `FLAT`), routing maps (`topk_idx` and sparse-to-dense S2D tables), handle sizing, initialization, import mechanics, and Counted Fabric (CFT) host support in NCCL Expert Parallelism (`nccl_ep`).

Sources: `nccl_ep/include/ep_enums.h:53-146]`, `nccl_ep/nccl_ep_cft.h:25-72]()`

---

## 1. Dispatch Output Layouts

The `ncclEpLayout_t` enumeration defines how tokens, top-k weights, and expert routing indices are arranged in memory following a dispatch operation. The library supports three primary layouts, each tailored to specific communication algorithms (High-Throughput HT vs. Low-Latency LL) and computational requirements.

```
Diagram: Layout Architecture to Code Enums
```
```mermaid
graph TD
    Root["ncclEpLayout_t Enumeration"] --> EM["NCCL_EP_LAYOUT_EXPERT_MAJOR<br/>nccl_ep/include/ep_enums.h:93"]
    Root --> RM["NCCL_EP_LAYOUT_RANK_MAJOR<br/>nccl_ep/include/ep_enums.h:113"]
    Root --> FL["NCCL_EP_LAYOUT_FLAT<br/>nccl_ep/include/ep_enums.h:145"]

    EM -->|LL Mode| EMTokens3D["Tokens: 3D [num_local_experts, tokens_per_rank*nRanks, hidden]<br/>nccl_ep/include/ep_enums.h:69"]
    EM -->|HT Mode| EMTokens2D["Tokens: 2D [num_recv_slots, hidden]<br/>Weights: 1D [num_recv_slots]<br/>nccl_ep/include/ep_enums.h:74-75"]

    RM -->|LL Mode Only| RMTokens["Tokens: 3D [nRanks, max_tokens, hidden]<br/>Weights/Idx: 3D [nRanks, max_tokens, num_topk]<br/>nccl_ep/include/ep_enums.h:99-101"]

    FL -->|HT Mode Only| FLTokens["Tokens: 2D [num_recv_slots, hidden]<br/>Weights/Idx: 2D [num_recv_slots, num_topk]<br/>nccl_ep/include/ep_enums.h:120-121"]
```

Sources: `nccl_ep/include/ep_enums.h:53-146]`, `nccl_ep/tests/test_output_layout.cu:5-20]()`

### Expert-Major (`NCCL_EP_LAYOUT_EXPERT_MAJOR`)
* **Low-Latency (LL)**: Tensors are shaped as `3D [num_local_experts, max_dispatch_tokens_per_rank * num_ranks, hidden]`. Top-k weights and indices are implicit (`nullptr`), as slot ordering and indices directly encode the expert assignment `[nccl_ep/include/ep_enums.h:69-71]()`.
* **High-Throughput (HT)**: Tokens are shaped as `2D [num_recv_slots, hidden]`, with weights as `1D [num_recv_slots]` `[nccl_ep/include/ep_enums.h:74-75]()`. Per-expert zones are padded according to `dispatch_output_per_expert_alignment` to ensure cache-aligned starts for each expert `[nccl_ep/include/ep_enums.h:79-81]()`.

### Rank-Major (`NCCL_EP_LAYOUT_RANK_MAJOR`)
* **Low-Latency (LL) Only**: Tensors are organized by source rank rather than expert. Tokens, top-k weights, and indices share the shape `[num_ranks, max_dispatch_tokens_per_rank, hidden]` or `[num_ranks, max_dispatch_tokens_per_rank, num_topk]` `[nccl_ep/include/ep_enums.h:99-101]()`. The host pre-reduces local expert outputs before combining.

### Flat Layout (`NCCL_EP_LAYOUT_FLAT`)
* **High-Throughput (HT) Only**: Tokens form a single contiguous 2D sequence `[num_recv_slots, hidden]`, accompanied by `2D` weights and indices `[num_recv_slots, num_topk]` `[nccl_ep/include/ep_enums.h:120-121]()`. Callers use `recv_topk_idx` to map slots to local experts.

Sources: `nccl_ep/include/ep_enums.h:53-146]`, `nccl_ep/tests/test_output_layout.cu:5-72]()`

---

## 2. Sparse-to-Dense Routing Maps and Layout Info Counters

Routing metadata translates sparse token assignments into dense tensor slots. The sparse-to-dense (S2D) map structure varies depending on whether a rank-major or expert-major layout is active.

### Sparse-to-Dense (S2D) Map Structure
* **Rank-Major S2D**: Stored as an `int32_t[max_tokens_per_rank][n_ranks_per_node]` array where `s2d[t][d]` maps token `t` to a receive slot at destination rank `d`, or `-1` if unrouted `[nccl_ep/tests/test_handle_maps.cu:10-15]()`.
* **Expert-Major S2D**: Stored as an `int32_t[max_tokens_per_rank][num_topk]` array. Entries are bit-packed (`rank_id << 22 | slot_index`), utilizing `kEmS2dSlotBits = 22` to encode both the destination rank and local slot index `[nccl_ep/tests/test_handle_maps.cu:10-110]()`.

```
Diagram: S2D Map Inspection and Unpacking
```
```mermaid
graph TD
    Inspector["NcclEpHandleInspector<br/>nccl_ep/tests/test_handle_maps.cu:60"] --> S2DHost["s2d_host() Copy<br/>nccl_ep/tests/test_handle_maps.cu:82"]
    S2DHost --> CheckType{Expert Major?}
    
    CheckType -->|Yes| UnpackEM["em_unpack_rank / em_unpack_slot<br/>nccl_ep/tests/test_handle_maps.cu:105-109"]
    CheckType -->|No| RMRow["Rank-Major s2d[t][d]<br/>nccl_ep/tests/test_handle_maps.cu:11-15"]
    
    UnpackEM --> BitPacked["Packed Bits: [31:22] Rank ID, [21:0] Slot Index<br/>nccl_ep/tests/test_handle_maps.cu:103-104"]
```

Sources: `nccl_ep/tests/test_handle_maps.cu:1-115]()`

### Layout Info Counters and Query-Then-Allocate
To prevent static over-allocation of receive buffers, the library supports query-then-allocate workflows via `ncclEpLayoutInfo_t`.
* **`recv_total_counter`**: Populated by metadata scan kernels to report the exact number of incoming tokens prior to memory allocation `[nccl_ep/include/ep_enums.h:130-136]()`.
* **Overflow Handling**: Governed by `ncclEpOverflowPolicy_t`, which dictates whether excess tokens trigger a device trap (`NCCL_EP_OVERFLOW_TRAP`) or are silently dropped (`NCCL_EP_OVERFLOW_DROP`) while updating `recv_total_counter` `[nccl_ep/include/ep_enums.h:33-41]()`.

Sources: `nccl_ep/include/ep_enums.h:20-42]`, `nccl_ep/tests/test_output_layout.cu:16-19]()`

---

## 3. Handle Memory Sizing, Initialization, and Import

Handles manage communication state, routing tables, and device-side workspace memory. Their lifecycle transitions through sizing, initialization, updates, and cross-address-space imports.

```
Diagram: Handle Lifecycle and Memory Flow
```
```mermaid
graph LR
    Size["ncclEpHandleMemSize()<br/>Calculates bytes"] --> Alloc["Caller Allocates<br/>handle_mem buffer"]
    Alloc --> Init["ncclEpInitHandle()<br/>Binds group & config"]
    Init --> Update["ncclEpUpdateHandle()<br/>Refreshes routing"]
    Update --> Import["ncclEpImportHandle()<br/>Relocates snapshot"]
    Import --> Destroy["ncclEpHandleDestroy()<br/>Releases handles"]
```

Sources: `nccl_ep/tests/test_lifecycle.cu:5-24]()`

### Key Lifecycle Operations
* **Memory Sizing**: `ncclEpHandleMemSize()` determines the byte footprint required for routing tables and auxiliary scratchpads based on group parameters `[nccl_ep/tests/test_lifecycle.cu:9-11]()`.
* **Initialization & Updates**: `ncclEpInitHandle()` attaches a caller-provided or library-allocated buffer to an `ncclEpHandle_t`. `ncclEpUpdateHandle()` refreshes internal sparse-to-dense maps when routing metadata changes between iterations without reallocating state `[nccl_ep/tests/test_lifecycle.cu:6-8]()`.
* **Import & Relocatability**: `ncclEpImportHandle()` allows a handle snapshot (`handle_mem`) to be imported at a different virtual address space. This supports asynchronous worker threads or relocated graph buffers while maintaining valid routing resolution `[nccl_ep/tests/test_lifecycle.cu:12-18]()`.

Sources: `nccl_ep/tests/test_lifecycle.cu:1-24]()`

---

## 4. Counted Fabric (CFT) Host Support

For advanced Low-Latency (LL) transport across network fabrics, `nccl_ep` implements Counted Fabric (CFT) support using driver-level logical endpoints (`CUlogicalEndpoint`).

### Platform Facts and Validation
Before establishing CFT bindings, host logic collects `ncclEpCftPlatformFacts` and allgathers them across ranks to evaluate compatibility against `ncclEpCftPlatformFloors` (e.g., Blackwell architecture, CUDA 13.3+, driver API level 13030) `[nccl_ep/nccl_ep_cft.h:88-124]()`.

### Driver API Loading and Binding
Dynamic entry points for logical endpoints (`cuLogicalEndpointIdReserve`, `cuLogicalEndpointCreate`, `cuLogicalEndpointBindAddr`, etc.) are resolved at runtime via `cudaGetDriverEntryPointByVersion` `[nccl_ep/nccl_ep_cft.cc:28-68]()`.

```
Diagram: CFT Endpoint Initialization Flow
```
```mermaid
graph TD
    Query["Load CftDriverApi<br/>nccl_ep/nccl_ep_cft.cc:56"] --> Facts["Gather ncclEpCftPlatformFacts<br/>nccl_ep/nccl_ep_cft.h:91"]
    Facts --> Validate["Validate against ncclEpCftPlatformFloors<br/>nccl_ep/nccl_ep_cft.h:117"]
    Validate --> Reserve["cuLogicalEndpointIdReserve()<br/>nccl_ep/nccl_ep_cft.cc:44"]
    Reserve --> Create["cuLogicalEndpointCreate()<br/>nccl_ep/nccl_ep_cft.cc:46"]
    Create --> Bind["cuLogicalEndpointBindAddr()<br/>nccl_ep/nccl_ep_cft.cc:52"]
    Bind --> Buffers["Populate ncclEpLlCftBuffers<br/>nccl_ep/nccl_ep_cft.h:25"]
```

Sources: `nccl_ep/nccl_ep_cft.h:25-132]`, `nccl_ep/nccl_ep_cft.cc:25-144]()`

* **`ncclEpLlCftBuffers` Structure**: Embeds fabric memory mappings (`recv_base`, `recv_va`, `recv_mem_handle`), parity tracking (`dispatch_parity`), and cumulative byte expectation counters (`cumul_byte_expect_dev`) used by device kernels to verify transaction arrivals via hardware byte counters `[nccl_ep/nccl_ep_cft.h:25-72]()`.

Sources: `nccl_ep/nccl_ep_cft.h:25-72]`, `nccl_ep/nccl_ep_cft.cc:100-176]()`

---

