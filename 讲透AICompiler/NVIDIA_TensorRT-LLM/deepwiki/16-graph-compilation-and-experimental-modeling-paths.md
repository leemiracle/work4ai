<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 16 Graph Compilation and Experimental Modeling Paths · fetched 2026-11-17 -->

# Graph Compilation and Experimental Modeling Paths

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



## Purpose and Scope

This page maps TensorRT-LLM’s PyTorch graph compilation and experimental modeling topics to their key code entities. It provides a high-level overview of the compilation backend, graph fusion, piecewise CUDA graph execution, and related experimental paths; implementation details are delegated to the child pages. The compilation backend configures custom graph passes and can enable piecewise CUDA graphs, while the optimizer provides graph-module runners for piecewise execution. [tensorrt_llm/_torch/compilation/backend.py:46-83](), [tensorrt_llm/_torch/compilation/piecewise_optimizer.py:47-75]()

Sources: [tensorrt_llm/_torch/compilation/backend.py:46-83](), [tensorrt_llm/_torch/compilation/piecewise_optimizer.py:47-75]()

---

## 1. torch.compile Backend and Piecewise CUDA Graphs

`Backend` configures optimization passes and options such as Inductor, user buffers, piecewise CUDA graph capture, and stream count. Its custom passes select different fusion patterns depending on distributed world size, including allreduce-residual-norm patterns for distributed execution and add-norm patterns otherwise. [tensorrt_llm/_torch/compilation/backend.py:46-83](), [tensorrt_llm/_torch/compilation/backend.py:85-115]()

`PiecewiseInterpreter` and `PiecewiseRunner` represent the graph-splitting and execution path. The interpreter creates runners for graph modules, with optional multi-stream scheduling and Inductor compilation; the runner maintains capture entries keyed by shape. For details on the Dynamo backend, graph capture and splitting, multi-stream passes, and fusion patterns, see [torch.compile Backend and Piecewise CUDA Graphs](#16.1). [tensorrt_llm/_torch/compilation/piecewise_optimizer.py:47-75](), [tensorrt_llm/_torch/compilation/piecewise_optimizer.py:85-134](), [tensorrt_llm/_torch/compilation/piecewise_optimizer.py:137-183]()

### Compilation Concepts Mapped to Code Entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLBackend[""Graph optimization backend""]
        NLFusion[""AllReduce plus residual and normalization fusion""]
        NLPiece[""Piecewise CUDA graph execution""]
    end
    subgraph "Code Entity Space"
        Backend[""Backend""]
        Passes[""Backend.build_custom_passes""]
        Pattern[""register_ar_fusions""]
        Interpreter[""PiecewiseInterpreter""]
        Runner[""PiecewiseRunner""]
    end
    NLBackend --> Backend
    Backend --> Passes
    NLFusion --> Pattern
    NLPiece --> Interpreter
    Interpreter --> Runner
```

Sources: [tensorrt_llm/_torch/compilation/backend.py:46-115](), [tensorrt_llm/_torch/compilation/piecewise_optimizer.py:47-75](), [tensorrt_llm/_torch/compilation/piecewise_optimizer.py:85-134]()

### Fusion Vocabulary and Distributed Operations

The functional API defines `AllReduceStrategy`, `AllReduceFusionOp`, and `AllReduceParams`; the fusion enum includes residual/RMSNorm and quantized variants. [tensorrt_llm/functional.py:108-159]() The pattern registration code describes a graph pattern that combines allreduce output, residual addition, and RMS normalization into a fused allreduce operation. [tensorrt_llm/_torch/compilation/patterns/ar_residual_norm.py:60-107]() The `_NCCL_SYMMETRIC_ZERO_COPY` flag in `tensorrt_llm/_torch/distributed/ops.py` controls whether GEMM output is written directly into the NCCL window buffer for zero-copy allreduce. [tensorrt_llm/_torch/distributed/ops.py:46-47]() The `_MNNVL_ONE_SHOT_THRESHOLD_BYTES` environment variable configures the threshold for the one-shot MNNVL kernel. [tensorrt_llm/_torch/distributed/ops.py:50-52]() The `_warmup_named_allreduce_topology` function ensures native TP topology discovery happens before piecewise CUDA graph capture. [tensorrt_llm/_torch/distributed/ops.py:121-143]() The implementation details and related CUDA kernels belong in the child page. [cpp/tensorrt_llm/kernels/communicationKernels/allReduceFusionKernels.cu:195-211]()

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLReduce[""Distributed reduction""]
        NLFuse[""Residual and RMSNorm fusion""]
        NLKernel[""Fused communication kernel""]
        NLZeroCopy[""Zero-copy AllReduce""]
        NLMNNVL[""MNNVL one-shot threshold""]
        NLWarmup[""TP topology warmup""]
    end
    subgraph "Code Entity Space"
        Strategy[""AllReduceStrategy""]
        FusionOp[""AllReduceFusionOp.RESIDUAL_RMS_NORM""]
        Params[""AllReduceParams""]
        PatternFn[""register_ar_residual_norm""]
        Native[""allReduceFusionKernels.cu""]
        ZeroCopyFlag[""_NCCL_SYMMETRIC_ZERO_COPY""]
        MNNVLThreshold[""_MNNVL_ONE_SHOT_THRESHOLD_BYTES""]
        WarmupFunc[""_warmup_named_allreduce_topology""]
    end
    NLReduce --> Strategy
    NLFuse --> FusionOp
    NLFuse --> Params
    PatternFn --> FusionOp
    NLKernel --> Native
    NLZeroCopy --> ZeroCopyFlag
    NLMNNVL --> MNNVLThreshold
    NLWarmup --> WarmupFunc
```

Sources: [tensorrt_llm/functional.py:108-159](), [tensorrt_llm/_torch/compilation/patterns/ar_residual_norm.py:60-107](), [cpp/tensorrt_llm/kernels/communicationKernels/allReduceFusionKernels.cu:195-211](), [tensorrt_llm/_torch/distributed/ops.py:46-47](), [tensorrt_llm/_torch/distributed/ops.py:50-52](), [tensorrt_llm/_torch/distributed/ops.py:121-143]()

---

## 2. ModelingV2 Routing and Catalog

ModelingV2 is a separate experimental modeling topic in this section. The supplied code excerpts do not include its routing index or catalog implementation, so this overview does not describe its routing behavior or resolution mechanics. For details on routing decisions, catalog building blocks, and synthetic registered class-name resolution, see [ModelingV2 Routing and Catalog](#16.2).

Sources: [tensorrt_llm/_torch/compilation/backend.py:46-83]()

---

## 3. Locality Domain and Memory Utilities

Locality-domain and memory-placement utilities are an adjacent optimization topic, distinct from the graph compilation flow described above. Their implementation files were not included in the supplied excerpts; see [Locality Domain and Memory Utilities](#16.3) for the detailed treatment of layout, policy, runtime autotuning, shared tensors, pinned weight staging, and mmap utilities.

Sources: [tensorrt_llm/_torch/compilation/backend.py:46-83]()

---

## Child Pages

- **[torch.compile Backend and Piecewise CUDA Graphs](#16.1)** — Covers the custom Dynamo backend, `piecewise_optimizer`, graph capture and splitting, multi-stream passes, and fusion patterns such as allreduce-residual-norm. [tensorrt_llm/_torch/compilation/backend.py:46-115](), [tensorrt_llm/_torch/compilation/piecewise_optimizer.py:47-75]()
- **[ModelingV2 Routing and Catalog](#16.2)** — Covers the `_experimental/modeling_v2` routing index, per-model decision trees, catalog building blocks, and synthetic registered class-name resolution.
- **[Locality Domain and Memory Utilities](#16.3)** — Covers `tensorrt_llm/_torch/locality_domain`, including layout, policy, runtime autotuning, `shared_tensor`, pinned weight staging, and mmap utilities.

Sources: [tensorrt_llm/_torch/compilation/backend.py:46-115](), [tensorrt_llm/_torch/compilation/piecewise_optimizer.py:47-75]()

---

