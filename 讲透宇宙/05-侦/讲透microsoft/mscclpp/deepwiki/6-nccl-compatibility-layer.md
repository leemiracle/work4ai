<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mscclpp · page 6 NCCL Compatibility Layer · fetched 2026-11-24 -->

# NCCL Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/mscclpp-torch-integration.md](docs/guide/mscclpp-torch-integration.md)
- [examples/customized-collective-algorithm/customized_allgather.cu](examples/customized-collective-algorithm/customized_allgather.cu)
- [examples/torch-integration/customized_comm_with_default_algo.py](examples/torch-integration/customized_comm_with_default_algo.py)
- [examples/torch-integration/customized_comm_with_tuning.py](examples/torch-integration/customized_comm_with_tuning.py)
- [include/mscclpp/executor.hpp](include/mscclpp/executor.hpp)
- [src/ext/collectives/algorithm_collection_builder.cc](src/ext/collectives/algorithm_collection_builder.cc)
- [src/ext/collectives/allreduce/allreduce_nvls_block_pipeline.cu](src/ext/collectives/allreduce/allreduce_nvls_block_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_packet.cu](src/ext/collectives/allreduce/allreduce_nvls_packet.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_warp_pipeline.cu](src/ext/collectives/allreduce/allreduce_nvls_warp_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_zero_copy.cu](src/ext/collectives/allreduce/allreduce_nvls_zero_copy.cu)
- [src/ext/collectives/include/allreduce/allreduce_nvls_block_pipeline.hpp](src/ext/collectives/include/allreduce/allreduce_nvls_block_pipeline.hpp)
- [src/ext/collectives/include/allreduce/allreduce_nvls_packet.hpp](src/ext/collectives/include/allreduce/allreduce_nvls_packet.hpp)
- [src/ext/collectives/include/collective_utils.hpp](src/ext/collectives/include/collective_utils.hpp)
- [src/ext/nccl/algorithm_selector.cc](src/ext/nccl/algorithm_selector.cc)
- [test/nvls_test.cu](test/nvls_test.cu)
- [tools/lint.sh](tools/lint.sh)

</details>



## Purpose and Scope

The NCCL Compatibility Layer provides a high-level interface for MSCCL++ that can serve as a drop-in replacement for NVIDIA's NCCL (NVIDIA Collective Communications Library) or AMD's RCCL. It implements standard collective communication APIs while leveraging MSCCL++'s low-latency transport and GPU-driven execution model.

This layer handles the complexity of selecting the optimal communication strategy—whether using MSCCL++'s native kernels, compiled execution plans, or falling back to an external NCCL library.

For implementation details, see [NCCL API Implementation](#6.1). For the decision logic behind performance optimization, see [Algorithm Selection and Fallback](#6.2).

## Architecture Overview

The compatibility layer translates high-level collective requests into specific MSCCL++ primitives. It bridges the gap between the standard NCCL API and the underlying `Executor`, `Algorithm`, and `Channel` systems.

### Code Entity Mapping: NCCL to MSCCL++

The following diagram illustrates how standard NCCL concepts map to specific MSCCL++ code entities.

```mermaid
graph TD
    subgraph "NCCL Concept Space"
        NCCL_COMM["ncclComm_t"]
        NCCL_OP["ncclAllReduce/ncclAllGather"]
        NCCL_DTYPE["ncclDataType_t"]
    end

    subgraph "MSCCL++ Code Entity Space"
        MS_COMM["mscclpp::Communicator<br/>(src/ext/collectives/include/collective_utils.hpp)"]
        MS_ALGO["mscclpp::Algorithm<br/>(include/mscclpp/algorithm.hpp)"]
        MS_EXEC["mscclpp::Executor<br/>(include/mscclpp/executor.hpp)"]
        MS_COLL["mscclpp::AlgorithmCollection<br/>(src/ext/collectives/algorithm_collection_builder.cc)"]
    end

    NCCL_COMM --> MS_COMM
    NCCL_OP --> MS_ALGO
    NCCL_OP --> MS_EXEC
    NCCL_DTYPE --> MS_COLL
```

**Sources:** [src/ext/collectives/include/collective_utils.hpp:71-88](), [include/mscclpp/executor.hpp:58-93](), [src/ext/collectives/algorithm_collection_builder.cc:42-50]()

## Algorithm Selection and Dispatch

A key responsibility of this layer is selecting the most efficient algorithm for a given message size and hardware configuration. MSCCL++ provides a rich set of native algorithms, particularly for NVLink Switch (NVLS) enabled systems like NVIDIA Hopper and Blackwell.

### Algorithm Selection Logic

The selection logic evaluates several criteria to dispatch the best kernel:
1.  **Hardware Capability:** Presence of NVLS (NVLink SHARP) [src/ext/nccl/algorithm_selector.cc:14-42]().
2.  **Message Size:** Different algorithms are used for "Very Small" (<=16KB), "Small" (<=32KB), and "Large" messages [src/ext/nccl/algorithm_selector.cc:112-134]().
3.  **Memory Type:** Whether the buffer is allocated via symmetric memory (`cuMemMap`) [src/ext/nccl/algorithm_selector.cc:110-111]().

| Algorithm Name | Use Case | Implementation File |
| :--- | :--- | :--- |
| `default_allreduce_nvls_packet` | Small messages via NVLS | [src/ext/collectives/allreduce/allreduce_nvls_packet.cu:14-53]() |
| `default_allreduce_rsag_zero_copy` | Large messages, zero-copy | [src/ext/collectives/algorithm_collection_builder.cc:95-97]() |
| `default_allreduce_fullmesh` | General fallback for AMD/Non-NVLS | [src/ext/nccl/algorithm_selector.cc:135-141]() |

For details, see [Algorithm Selection and Fallback](#6.2).

## Execution Strategy

When a collective operation is invoked, the compatibility layer uses either a **Native Algorithm** (C++/CUDA kernels) or an **Execution Plan** (compiled DSL).

### Execution Flow

The `Executor` class is responsible for dispatching these operations onto CUDA streams.

```mermaid
sequenceDiagram
    participant API as NCCL API Wrapper
    participant Selector as AlgorithmSelector
    participant Exec as mscclpp::Executor
    participant Kernel as GPU Kernel

    API->>Selector: selectSingleNodeAllreduce(request)
    Selector-->>API: returns mscclpp::Algorithm
    API->>Exec: execute(plan/algo, stream)
    Exec->>Kernel: Launch (e.g., allreduceNvlsPacket)
```

**Sources:** [src/ext/nccl/algorithm_selector.cc:97-145](), [include/mscclpp/executor.hpp:87-88](), [src/ext/collectives/allreduce/allreduce_nvls_packet.cu:102-129]()

## Resource Management

The compatibility layer manages a complex set of resources via the `AlgorithmCtx` (Algorithm Context). This context caches the necessary `MemoryChannel`, `SwitchChannel`, and `Semaphore` handles to avoid expensive re-initialization during the data path.

*   **Memory Channels:** Used for direct Peer-to-Peer (P2P) transfers [src/ext/collectives/include/collective_utils.hpp:38-41]().
*   **NVLS Channels:** Used for hardware-accelerated multicast and reduction [src/ext/collectives/include/collective_utils.hpp:53-54]().
*   **Scratch Buffers:** Managed memory for intermediate reduction steps [src/ext/collectives/include/collective_utils.hpp:33]().

**Sources:** [src/ext/collectives/include/collective_utils.hpp:71-88](), [src/ext/collectives/allreduce/allreduce_nvls_packet.cu:88-100]()

## Child Pages
- [NCCL API Implementation](#6.1) — Detailed mapping of NCCL functions to MSCCL++ internal logic.
- [Algorithm Selection and Fallback](#6.2) — Deep dive into the `AlgorithmSelector` and external library fallback mechanisms.

---

