<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 14 Distributed Execution Patterns · fetched 2026-11-17 -->

# Distributed Execution Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/tensorrt_llm/common/customAllReduceUtils.h](cpp/tensorrt_llm/common/customAllReduceUtils.h)
- [cpp/tensorrt_llm/kernels/communicationKernels/allReduceFusionKernels.cu](cpp/tensorrt_llm/kernels/communicationKernels/allReduceFusionKernels.cu)
- [cpp/tensorrt_llm/kernels/communicationKernels/allReduceFusionKernels.h](cpp/tensorrt_llm/kernels/communicationKernels/allReduceFusionKernels.h)
- [cpp/tensorrt_llm/kernels/communicationKernels/customLowPrecisionAllReduceKernels.cu](cpp/tensorrt_llm/kernels/communicationKernels/customLowPrecisionAllReduceKernels.cu)
- [cpp/tensorrt_llm/kernels/communicationKernels/customLowPrecisionAllReduceKernels.h](cpp/tensorrt_llm/kernels/communicationKernels/customLowPrecisionAllReduceKernels.h)
- [cpp/tensorrt_llm/kernels/customAllReduceKernels.h](cpp/tensorrt_llm/kernels/customAllReduceKernels.h)
- [cpp/tensorrt_llm/thop/allreduceOp.cpp](cpp/tensorrt_llm/thop/allreduceOp.cpp)
- [cpp/tensorrt_llm/thop/thUtils.h](cpp/tensorrt_llm/thop/thUtils.h)
- [tensorrt_llm/_ipc_utils.py](tensorrt_llm/_ipc_utils.py)
- [tensorrt_llm/_torch/compilation/backend.py](tensorrt_llm/_torch/compilation/backend.py)
- [tensorrt_llm/_torch/compilation/patterns/ar_residual_norm.py](tensorrt_llm/_torch/compilation/patterns/ar_residual_norm.py)
- [tensorrt_llm/_torch/compilation/piecewise_optimizer.py](tensorrt_llm/_torch/compilation/piecewise_optimizer.py)
- [tensorrt_llm/_torch/compilation/utils.py](tensorrt_llm/_torch/compilation/utils.py)
- [tensorrt_llm/_torch/distributed/__init__.py](tensorrt_llm/_torch/distributed/__init__.py)
- [tensorrt_llm/_torch/distributed/ops.py](tensorrt_llm/_torch/distributed/ops.py)
- [tensorrt_llm/functional.py](tensorrt_llm/functional.py)
- [tests/microbenchmarks/all_reduce.py](tests/microbenchmarks/all_reduce.py)
- [tests/scripts/allreduce_perf/README.md](tests/scripts/allreduce_perf/README.md)
- [tests/scripts/allreduce_perf/allreduce_heuristic_code_gen.py](tests/scripts/allreduce_perf/allreduce_heuristic_code_gen.py)
- [tests/scripts/allreduce_perf/allreduce_perf_viz.py](tests/scripts/allreduce_perf/allreduce_perf_viz.py)
- [tests/unittest/_torch/multi_gpu/test_allreduce.py](tests/unittest/_torch/multi_gpu/test_allreduce.py)
- [tests/unittest/_torch/multi_gpu/test_user_buffers.py](tests/unittest/_torch/multi_gpu/test_user_buffers.py)

</details>



## Purpose and scope

This page gives a high-level map of TensorRT-LLM’s distributed inference patterns and how their configuration and communication concepts relate to code entities. It links to child pages for implementation detail. `Mapping` is the central configuration object for rank topology and parallelism dimensions; distributed communication is exposed through `Distributed` and the operations exported by `tensorrt_llm._torch.distributed`. [tensorrt_llm/mapping.py:34-60](), [tensorrt_llm/_torch/distributed/communicator.py:105-116](), [tensorrt_llm/_torch/distributed/__init__.py:4-11]()

Sources: [tensorrt_llm/mapping.py:34-60](), [tensorrt_llm/_torch/distributed/communicator.py:105-116](), [tensorrt_llm/_torch/distributed/__init__.py:4-11]()

---

## Overview of Parallelism Strategies

TensorRT-LLM represents multiple dimensions of distributed execution in `Mapping`: tensor, pipeline, and context sizes; MoE tensor and expert parallel sizes; attention TP/CP sizes and attention data-parallel settings; and DWDP size/rank. The mapping validates the TP × PP × CP world-size relationship and resolves related MoE and attention dimensions. [tensorrt_llm/mapping.py:41-60](), [tensorrt_llm/mapping.py:91-155]()

The strategies are complementary: model-wide partitioning, MoE expert placement, context and attention layouts, and weight distribution can be expressed through the mapping and paired with communication primitives. The following diagram connects user-facing concepts to searchable code symbols. [tensorrt_llm/mapping.py:41-60](), [tensorrt_llm/_torch/distributed/__init__.py:4-11]()

Sources: [tensorrt_llm/mapping.py:41-60](), [tensorrt_llm/mapping.py:91-155](), [tensorrt_llm/_torch/distributed/__init__.py:4-11]()

### Parallelism concepts and code entities

```mermaid
flowchart LR
    TP["Tensor Parallelism"] --> MAP["Mapping.tp_size"]
    PP["Pipeline Parallelism"] --> MAP
    CP["Context Parallelism"] --> CP_TYPE["CpType.ULYSSES / RING / HELIX"]
    ADP["Attention Data Parallelism"] --> MAP_ADP["Mapping.enable_attention_dp"]
    EP["Expert Parallelism"] --> MOE["Mapping.moe_ep_size"]
    DWDP["Distributed Weight Data Parallelism"] --> DWDPSIZE["Mapping.dwdp_size / dwdp_rank"]
    MAP --> DIST["Distributed.get(mapping)"]
    DIST --> TORCH["TorchDist"]
    DIST --> MPI["MPIDist"]
    OPS["Distributed operations"] --> EXPORTS["AllReduce / allgather / reducescatter / all_to_all_4d"]
```

Sources: [tensorrt_llm/mapping.py:25-60](), [tensorrt_llm/mapping.py:91-155](), [tensorrt_llm/_torch/distributed/communicator.py:105-116](), [tensorrt_llm/_torch/distributed/__init__.py:4-11]()

### Strategy overview

| Strategy | Configuration or code anchor | High-level role |
|---|---|---|
| Tensor parallelism (TP) | `Mapping.tp_size`, `Mapping.tp_rank` | Distributes computation across TP ranks. |
| Pipeline parallelism (PP) | `Mapping.pp_size`, `Mapping.pp_rank` | Represents pipeline stages and rank navigation. |
| Expert parallelism (EP) | `Mapping.moe_ep_size` | Configures MoE expert parallel layout. |
| Context parallelism (CP) | `Mapping.cp_size`, `CpType` | Configures context-parallel layout; recognized types include Ulysses, Ring, and Helix. |
| Attention data parallelism (ADP) | `Mapping.enable_attention_dp`, attention TP/CP sizes | Configures attention-specific parallel dimensions. |
| DWDP | `Mapping.dwdp_size`, `Mapping.dwdp_rank` | Represents a separate distributed weight-parallel dimension. |

These anchors are configuration and API entry points, not a full account of each execution algorithm. For details, see the corresponding child pages. [tensorrt_llm/mapping.py:25-60](), [tensorrt_llm/mapping.py:91-155]()

Sources: [tensorrt_llm/mapping.py:25-60](), [tensorrt_llm/mapping.py:91-155]()

---

## Tensor Parallelism (TP)

`Mapping` exposes TP size, rank, and group information. Distributed operations include `AllReduce`, `allgather`, and `reducescatter`; `AllReduceStrategy` names available strategy families, including NCCL, user buffers, MNNVL, and symmetric memory. [tensorrt_llm/mapping.py:34-60](), [tensorrt_llm/_torch/distributed/__init__.py:6-11](), [tensorrt_llm/functional.py:108-119]()

For sharding layouts, column- and row-parallel linear layers, and TP communication patterns, see [Tensor Parallelism](#14.1). [tensorrt_llm/functional.py:108-119]()

Sources: [tensorrt_llm/mapping.py:34-60](), [tensorrt_llm/_torch/distributed/__init__.py:6-11](), [tensorrt_llm/functional.py:108-119]()

---

## Pipeline Parallelism (PP)

`Mapping` tracks PP size and rank, including first/last-stage checks and previous/next-stage rank helpers through the `Distributed` interface. The compilation utility’s mutation metadata also recognizes `torch.ops.trtllm.pp_send_tensors` and `torch.ops.trtllm.pp_recv_tensors`; this identifies graph-visible PP operations without specifying the full stage execution flow. [tensorrt_llm/_torch/distributed/communicator.py:138-176](), [tensorrt_llm/_torch/compilation/utils.py:123-127]()

For layer distribution and pipeline initialization in `DecoderModelForCausalLM`, see [Pipeline Parallelism](#14.2). [tensorrt_llm/_torch/distributed/communicator.py:138-176](), [tensorrt_llm/_torch/compilation/utils.py:123-127]()

Sources: [tensorrt_llm/_torch/distributed/communicator.py:138-176](), [tensorrt_llm/_torch/compilation/utils.py:123-127]()

---

## Expert Parallelism (EP)

`Mapping` includes MoE tensor- and expert-parallel dimensions, and the distributed API exports MoE-related operations and `MoEAllReduceParams`. DWDP changes the MoE layout defaults in `Mapping`, so these dimensions should be understood together when configuring MoE deployments. [tensorrt_llm/mapping.py:91-129](), [tensorrt_llm/_torch/distributed/__init__.py:6-11](), [tensorrt_llm/functional.py:174-205]()

For expert placement, EP communication, and integration with MoE backend selection, see [Expert Parallelism](#14.3). [tensorrt_llm/mapping.py:91-129](), [tensorrt_llm/_torch/distributed/__init__.py:6-11]()

Sources: [tensorrt_llm/mapping.py:91-129](), [tensorrt_llm/_torch/distributed/__init__.py:6-11](), [tensorrt_llm/functional.py:174-205]()

---

## Context Parallelism and Attention Data Parallelism (ADP)

`CpType` defines Ulysses, Ring, and Helix context-parallel types. `Mapping` also carries attention TP/CP sizes and an `enable_attention_dp` setting; its initialization resolves defaults and checks compatibility between CP type and attention dimensions. [tensorrt_llm/mapping.py:25-33](), [tensorrt_llm/mapping.py:55-60](), [tensorrt_llm/mapping.py:131-150]()

For Helix CP attention, ADP balance strategies, and locality-domain utilities, see [Context Parallelism and Attention DP](#14.4). [tensorrt_llm/mapping.py:25-33](), [tensorrt_llm/mapping.py:131-150]()

Sources: [tensorrt_llm/mapping.py:25-33](), [tensorrt_llm/mapping.py:55-60](), [tensorrt_llm/mapping.py:131-150]()

---

## Communication Operations and Backends

`Distributed.get(mapping)` selects `TorchDist` when MPI is disabled and `MPIDist` otherwise. The public distributed package exports collective operations and the `AllReduce` API; `AllReduceStrategy` includes NCCL, MNNVL, symmetric-memory, and user-buffer-related choices. [tensorrt_llm/_torch/distributed/communicator.py:105-116](), [tensorrt_llm/_torch/distributed/__init__.py:6-11](), [tensorrt_llm/functional.py:108-119]()

The C++ all-reduce operator includes dependencies for NCCL, custom all-reduce, MNNVL, fusion kernels, and user buffers. The high-level strategy and operation APIs therefore connect to multiple native communication components. `AllReduceFusionOp` enumerates fusion operations like `RESIDUAL_RMS_NORM` and various quantization fusions, which are implemented in kernels such as those found in [cpp/tensorrt_llm/kernels/communicationKernels/allReduceFusionKernels.cu](). For backend selection and implementation details, see [Communication Operations and Backends](#14.5). [cpp/tensorrt_llm/thop/allreduceOp.cpp:18-42](), [tensorrt_llm/functional.py:121-132]()

Sources: [tensorrt_llm/_torch/distributed/communicator.py:105-116](), [tensorrt_llm/_torch/distributed/__init__.py:6-11](), [tensorrt_llm/functional.py:108-132](), [cpp/tensorrt_llm/thop/allreduceOp.cpp:18-42](), [cpp/tensorrt_llm/kernels/communicationKernels/allReduceFusionKernels.cu]()

### Distributed execution concepts and code entities

```mermaid
flowchart LR
    CONFIG["Mapping"] --> SELECT["Distributed.get(mapping)"]
    SELECT --> TORCHDIST["TorchDist"]
    SELECT --> MPIDIST["MPIDist"]
    MODEL["AllReduce"] --> STRATEGY["AllReduceStrategy"]
    STRATEGY --> NCCL["NCCL"]
    STRATEGY --> MNNVL["MNNVL"]
    STRATEGY --> SYMMEM["SYMM_MEM"]
    STRATEGY --> UB["UB"]
    MODEL --> FUSION["AllReduceFusionOp"]
    FUSION --> KERNEL["allReduceOp.cpp"]
    FUSION --> FUSION_KERNELS["allReduceFusionKernels.cu"]
    GROUPS["Mapping.tp_group"] --> WARMUP["warmup_named_allreduce_topologies"]
    WARMUP --> NAMEDOP["torch.ops.trtllm.allreduce_pg_warmup_by_name"]
```

Sources: [tensorrt_llm/_torch/distributed/communicator.py:105-116](), [tensorrt_llm/_torch/distributed/ops.py:121-155](), [tensorrt_llm/functional.py:108-132](), [cpp/tensorrt_llm/thop/allreduceOp.cpp:18-42](), [cpp/tensorrt_llm/kernels/communicationKernels/allReduceFusionKernels.cu]()

---

## Distributed Weight Data Parallelism (DWDP)

`Mapping` has explicit `dwdp_size` and `dwdp_rank` fields and validates their values. When DWDP is enabled, its initialization adjusts the MoE TP/EP defaults and treats the DWDP dimension separately from the legacy MoE TP/EP size check. [tensorrt_llm/mapping.py:41-69](), [tensorrt_llm/mapping.py:93-119](), [tensorrt_llm/mapping.py:157-168]()

For expert-weight offloading, `WeightManager`/`WeightBuffer`, memory management, prefetch, and serving integration, see [DWDP: Distributed Weight Data Parallelism](#14.6). [tensorrt_llm/mapping.py:93-119]()

Sources: [tensorrt_llm/mapping.py:41-69](), [tensorrt_llm/mapping.py:93-119](), [tensorrt_llm/mapping.py:157-168]()

---

## Child pages

- [Tensor Parallelism](#14.1)
- [Pipeline Parallelism](#14.2)
- [Expert Parallelism](#14.3)
- [Context Parallelism and Attention DP](#14.4)
- [Communication Operations and Backends](#14.5)
- [DWDP: Distributed Weight Data Parallelism](#14.6)

Sources: [tensorrt_llm/mapping.py:25-60](), [tensorrt_llm/_torch/distributed/__init__.py:6-11]()

---

