<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · page 12 Communication Primitives · fetched 2026-11-17 -->

# Communication Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/trtllm_allreduce.cu](csrc/trtllm_allreduce.cu)
- [csrc/trtllm_allreduce_fusion.cu](csrc/trtllm_allreduce_fusion.cu)
- [csrc/trtllm_dcp_alltoall.cu](csrc/trtllm_dcp_alltoall.cu)
- [csrc/trtllm_mnnvl_allreduce.cu](csrc/trtllm_mnnvl_allreduce.cu)
- [csrc/trtllm_moe_allreduce_fusion.cu](csrc/trtllm_moe_allreduce_fusion.cu)
- [csrc/vllm_custom_all_reduce.cu](csrc/vllm_custom_all_reduce.cu)
- [docs/api/comm.rst](docs/api/comm.rst)
- [flashinfer/comm/__init__.py](flashinfer/comm/__init__.py)
- [flashinfer/comm/allreduce.py](flashinfer/comm/allreduce.py)
- [flashinfer/comm/cake_qkv_exchange_plan.py](flashinfer/comm/cake_qkv_exchange_plan.py)
- [flashinfer/comm/cake_qkv_norm_rope_exchange_overlap.py](flashinfer/comm/cake_qkv_norm_rope_exchange_overlap.py)
- [flashinfer/comm/cuda_ipc.py](flashinfer/comm/cuda_ipc.py)
- [flashinfer/comm/dcp_alltoall.py](flashinfer/comm/dcp_alltoall.py)
- [flashinfer/comm/dlpack_utils.py](flashinfer/comm/dlpack_utils.py)
- [flashinfer/comm/mapping.py](flashinfer/comm/mapping.py)
- [flashinfer/comm/mnnvl.py](flashinfer/comm/mnnvl.py)
- [flashinfer/comm/qkv_norm_rope_exchange_overlap.py](flashinfer/comm/qkv_norm_rope_exchange_overlap.py)
- [flashinfer/comm/torch_symmetric_memory.py](flashinfer/comm/torch_symmetric_memory.py)
- [flashinfer/comm/trtllm_ar.py](flashinfer/comm/trtllm_ar.py)
- [flashinfer/comm/trtllm_mnnvl_ar.py](flashinfer/comm/trtllm_mnnvl_ar.py)
- [flashinfer/comm/vllm_ar.py](flashinfer/comm/vllm_ar.py)
- [flashinfer/comm/workspace_base.py](flashinfer/comm/workspace_base.py)
- [flashinfer/cuda_utils.py](flashinfer/cuda_utils.py)
- [flashinfer/jit/cake_qkv_norm_rope_exchange_overlap.py](flashinfer/jit/cake_qkv_norm_rope_exchange_overlap.py)
- [flashinfer/jit/comm.py](flashinfer/jit/comm.py)
- [include/flashinfer/comm/trtllm_allreduce.cuh](include/flashinfer/comm/trtllm_allreduce.cuh)
- [include/flashinfer/comm/trtllm_allreduce_fusion.cuh](include/flashinfer/comm/trtllm_allreduce_fusion.cuh)
- [include/flashinfer/comm/trtllm_mnnvl_allreduce.cuh](include/flashinfer/comm/trtllm_mnnvl_allreduce.cuh)
- [include/flashinfer/comm/trtllm_moe_allreduce_fusion.cuh](include/flashinfer/comm/trtllm_moe_allreduce_fusion.cuh)
- [scripts/task_test_multi_node_comm_kernels.sh](scripts/task_test_multi_node_comm_kernels.sh)
- [scripts/task_test_single_node_comm_kernels.sh](scripts/task_test_single_node_comm_kernels.sh)
- [tests/comm/test_allreduce_fusion_moe_unified_api.py](tests/comm/test_allreduce_fusion_moe_unified_api.py)
- [tests/comm/test_allreduce_negative.py](tests/comm/test_allreduce_negative.py)
- [tests/comm/test_allreduce_unified_api.py](tests/comm/test_allreduce_unified_api.py)
- [tests/comm/test_dcp_alltoall.py](tests/comm/test_dcp_alltoall.py)
- [tests/comm/test_dlpack_utils.py](tests/comm/test_dlpack_utils.py)
- [tests/comm/test_mnnvl_dcp_alltoall.py](tests/comm/test_mnnvl_dcp_alltoall.py)
- [tests/comm/test_qkv_norm_rope_exchange_overlap.py](tests/comm/test_qkv_norm_rope_exchange_overlap.py)
- [tests/comm/test_trtllm_allreduce_fusion.py](tests/comm/test_trtllm_allreduce_fusion.py)
- [tests/comm/test_trtllm_allreduce_fusion_mxfp8.py](tests/comm/test_trtllm_allreduce_fusion_mxfp8.py)
- [tests/comm/test_trtllm_mnnvl_allreduce.py](tests/comm/test_trtllm_mnnvl_allreduce.py)
- [tests/comm/test_trtllm_mnnvl_allreduce_custom_comm.py](tests/comm/test_trtllm_mnnvl_allreduce_custom_comm.py)
- [tests/comm/test_trtllm_mnnvl_allreduce_mxfp8.py](tests/comm/test_trtllm_mnnvl_allreduce_mxfp8.py)
- [tests/comm/test_trtllm_moe_allreduce_fusion_finalize.py](tests/comm/test_trtllm_moe_allreduce_fusion_finalize.py)
- [tests/jit/test_ulysses_lowp_aot.py](tests/jit/test_ulysses_lowp_aot.py)

</details>



The communication primitives in FlashInfer provide high-performance multi-GPU synchronization and data exchange infrastructure tailored for Large Language Model (LLM) inference. This system is designed to minimize latency by fusing communication with compute operations (such as RMSNorm, quantization, or MoE reductions) and leveraging advanced hardware interconnects including NVLink, MNNVL, and InfiniBand.

FlashInfer integrates several backends, including **TensorRT-LLM** (TRT-LLM) for low-latency intra-node communication, **MNNVL** (Multi-Node NVLink) for scalable multi-node operations, and `CommBackend` abstractions (`MPIBackend`, `TorchDistBackend`) [flashinfer/comm/mnnvl.py:48-53]().

## System Architecture

The communication layer bridges Python-side orchestration with highly optimized CUDA kernels. It manages specialized memory regions (Symmetric Memory/IPC) to allow GPUs to directly access each other's memory without CPU intervention.

### Logic to Entity Mapping
The following diagram illustrates how high-level communication concepts map to specific code entities within the FlashInfer infrastructure.

```mermaid
graph TD
    subgraph "Python API Space"
        API["allreduce_fusion()"]
        MoeA2A["MoEEpLayer (flashinfer.moe_ep)"]
        WS["AllReduceFusionWorkspace"]
    end

    subgraph "Backend Space"
        TRT_AR_PY["trtllm_ar.py"]
        MNNVL_PY["mnnvl.py"]
        MNNVL_AR_PY["trtllm_mnnvl_ar.py"]
    end

    subgraph "Kernel Space (C++)"
        AR_FUSE_CUH["trtllm_allreduce_fusion.cuh"]
        MOE_FUSE_CUH["trtllm_moe_allreduce_fusion.cuh"]
        MNNVL_AR_CUH["trtllm_mnnvl_allreduce.cuh"]
    end

    API --> WS
    WS --> TRT_AR_PY
    WS --> MNNVL_AR_PY
    TRT_AR_PY --> AR_FUSE_CUH
    TRT_AR_PY --> MOE_FUSE_CUH
    MNNVL_AR_PY --> MNNVL_AR_CUH
    MoeA2A --> MNNVL_PY
```
Sources: [flashinfer/comm/allreduce.py:54-106](), [flashinfer/comm/trtllm_ar.py:116-187](), [flashinfer/comm/mnnvl.py:48-53](), [flashinfer/comm/trtllm_mnnvl_ar.py:109-124](), [include/flashinfer/comm/trtllm_allreduce_fusion.cuh:23-41](), [include/flashinfer/comm/trtllm_moe_allreduce_fusion.cuh:22-32](), [include/flashinfer/comm/trtllm_mnnvl_allreduce.cuh:40-49]()

## Core Components and Child Pages

FlashInfer's communication subsystem is organized into three core functional areas detailed in the child pages below.

### 12.1 AllReduce and Fused Communication
FlashInfer provides a unified interface for AllReduce operations that can be fused with subsequent compute steps. This is critical for performance in Tensor Parallel (TP) deployments where an AllReduce is typically followed by a residual add and RMSNorm.

*   **Fusion Patterns:** Supports patterns such as `kARResidualRMSNorm` and `kARResidualRMSNormFP8Quant` [flashinfer/comm/trtllm_ar.py:73-94]() defined in the `AllReduceFusionPattern` enum [flashinfer/comm/trtllm_ar.py:68-98]().
*   **Strategies:** Implements "One-shot" and "Two-shot" communication strategies to optimize for different message sizes and network topologies, managed via `AllReduceStrategyType` [flashinfer/comm/trtllm_ar.py:37-45]() and `MNNVLAllreduceFusionStrategy` [flashinfer/comm/trtllm_mnnvl_ar.py:34-48]().
*   **MoE Integration:** Includes specialized kernels for Mixture of Experts that fuse expert weighted reduction with AllReduce, such as `kMoEReductionARResidualRMSNorm` and `kMoEFinalizeARResidualRMSNorm` [flashinfer/comm/trtllm_ar.py:82-88]().

For detailed documentation, implementation strategies, NVSHMEM, MNNVL CuTe DSL allreduce kernels, and quantization paths, see [AllReduce and Fused Communication](#12.1).

Sources: [flashinfer/comm/trtllm_ar.py:37-98](), [flashinfer/comm/trtllm_mnnvl_ar.py:34-48](), [include/flashinfer/comm/trtllm_allreduce_fusion.cuh]()

---

### 12.2 AllToAll and MoE Communication
For MoE models utilizing Expert Parallelism (EP) and context-parallel attention, FlashInfer provides `AllToAll` primitives to dispatch tokens, exchange head chunks, and combine outputs across GPUs.

*   **MNNVL AllToAll:** Leverages Multi-Node NVLink for high-bandwidth AllToAll operations (`MnnvlMemory`) [flashinfer/comm/mnnvl.py:200-222]().
*   **Ulysses and QKV-Norm-RoPE Overlap:** Combines projection, RMSNorm, RoPE, and head-chunk exchanges via `QkvNormRopeExchangeOverlap` [flashinfer/comm/qkv_norm_rope_exchange_overlap.py:16-32]().
*   **Fused Collectives:** Implements `all_gather_matmul` and FP8 row-wise `fp8_rowwise_gemm_allreduce` for single-node multi-rank pipelines [docs/api/comm.rst:36-114]().

For detailed documentation on MoE dispatch/combine, DCP AllToAll, and rank topology routing, see [AllToAll and MoE Communication](#12.2).

Sources: [flashinfer/comm/mnnvl.py:200-222](), [flashinfer/comm/qkv_norm_rope_exchange_overlap.py:16-32](), [docs/api/comm.rst:36-114]()

---

### 12.3 Communication Backends and Workspaces
The communication infrastructure relies on robust memory management to handle cross-device pointers, IPC handles, and backend abstractions.

| Component | Description | Code Entity |
| :--- | :--- | :--- |
| **Symmetric Memory** | Allocates memory accessible by all GPUs in a group, used by `SymmDeviceMemory`. | `_alloc_symm_buffer_bytes` [flashinfer/comm/torch_symmetric_memory.py:34-37]() |
| **Lamport Polling** | Low-latency synchronization mechanism using memory polling instead of heavy barriers. | `kBarrierFlagCount` [include/flashinfer/comm/trtllm_allreduce_fusion.cuh:33-33](), `bufferFlags` [include/flashinfer/comm/trtllm_mnnvl_allreduce.cuh:59-59]() |
| **Workspace** | Manages lifecycle of buffers and metadata required for fused operations. | `AllReduceFusionWorkspace` [flashinfer/comm/workspace_base.py:16-16]() |

```mermaid
graph LR
    subgraph "Process Coordination"
        MPI["MPIBackend"]
        TDB["TorchDistBackend"]
    end

    subgraph "Memory Transport"
        IPC["CUDA IPC (cuda.cuMemAlloc)"]
        NVL["NVLink / MNNVL (McastGPUBuffer)"]
    end

    subgraph "Operation"
        FusedAR["Fused AllReduce (trtllm_allreduce_fusion)"]
        EP_A2A["Expert AllToAll (flashinfer.moe_ep)"]
    end

    MPI --> IPC
    TDB --> IPC
    IPC --> FusedAR
    NVL --> EP_A2A
```
Sources: [flashinfer/comm/mnnvl.py:50-53](), [flashinfer/comm/mnnvl.py:165-175](), [flashinfer/comm/trtllm_mnnvl_ar.py:154-160](), [flashinfer/comm/trtllm_ar.py:171-187](), [flashinfer/comm/allreduce.py:85-91]()

For detailed documentation on the `CommBackend` abstraction, file descriptor exchange (`fd_exchange`), CUDA IPC workspace layout, and `mixed_comm` topology utilities, see [Communication Backends and Workspaces](#12.3).

Sources: [flashinfer/comm/torch_symmetric_memory.py:34-37](), [include/flashinfer/comm/trtllm_allreduce_fusion.cuh:33-33](), [include/flashinfer/comm/trtllm_mnnvl_allreduce.cuh:59-59](), [flashinfer/comm/workspace_base.py:16-16](), [flashinfer/comm/mnnvl.py:48-53]()

---

