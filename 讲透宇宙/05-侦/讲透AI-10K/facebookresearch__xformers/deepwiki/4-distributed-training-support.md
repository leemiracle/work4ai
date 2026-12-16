<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · page 4 Distributed Training Support · fetched 2026-11-19 -->

# Distributed Training Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_seqpar.py](tests/test_seqpar.py)
- [tests/test_sequence_parallel_fused_ops.py](tests/test_sequence_parallel_fused_ops.py)
- [xformers/benchmarks/benchmark_sequence_parallel_fused.py](xformers/benchmarks/benchmark_sequence_parallel_fused.py)
- [xformers/ops/differentiable_collectives.py](xformers/ops/differentiable_collectives.py)
- [xformers/ops/modpar_layers.py](xformers/ops/modpar_layers.py)
- [xformers/ops/seqpar.py](xformers/ops/seqpar.py)
- [xformers/ops/sequence_parallel_fused_ops.py](xformers/ops/sequence_parallel_fused_ops.py)
- [xformers/ops/tiled_matmul.py](xformers/ops/tiled_matmul.py)

</details>



This document describes xFormers' support for large-scale distributed training through optimized sequence parallelism and model parallelism operations. These features enable efficient training of large transformer models by overlapping communication with computation, using direct GPU-to-GPU memory transfers via IPC, and fusing operations to minimize synchronization overhead.

For details on memory optimization techniques including activation checkpointing, see [Memory Optimization](#5).

## Overview

xFormers provides distributed training support primarily through **sequence parallelism** and **model parallelism** implementations that fuse communication primitives (all-gather, reduce-scatter) with linear operations. The key innovation is overlapping computation with communication using IPC (Inter-Process Communication) memory sharing, which allows direct GPU-to-GPU data transfers over NVLink without CPU involvement.

**Key Components:**

| Component | Purpose | Primary Files |
|-----------|---------|---------------|
| `_FusedSequenceParallel` | Manages communication ring and staging buffers | [xformers/ops/sequence_parallel_fused_ops.py:26-334]() |
| `fused_allgather_and_linear` | Fuses all-gather with matrix multiplication | [xformers/ops/sequence_parallel_fused_ops.py:408-514]() |
| `fused_linear_and_reducescatter` | Fuses matrix multiplication with reduce-scatter | [xformers/ops/sequence_parallel_fused_ops.py:649-741]() |
| `ColumnParallelLinear` | Linear layer partitioned along output dimension | [xformers/ops/modpar_layers.py:45-105]() |
| `RowParallelLinear` | Linear layer partitioned along input dimension | [xformers/ops/modpar_layers.py:108-160]() |
| `tiled_matmul` | Tiled matrix multiplication for efficiency | [xformers/ops/tiled_matmul.py:266-318]() |

**Sources:** [xformers/ops/sequence_parallel_fused_ops.py:1-848](), [xformers/ops/seqpar.py:1-366](), [xformers/ops/modpar_layers.py:1-161]()

## Sequence Parallelism

Sequence parallelism distributes the sequence dimension across multiple GPUs. xFormers optimizes this by fusing the necessary communication with the subsequent or preceding linear layers.

- **Fused Operations**: Implements `fused_allgather_and_linear` and `fused_linear_and_reducescatter` to overlap NVLink communication with GEMM kernels [xformers/ops/sequence_parallel_fused_ops.py:100-334]().
- **IPC Memory Sharing**: Uses `SymmetricMemory` (via `get_symm_mem_workspace`) to map remote GPU buffers into the local virtual address space [xformers/ops/sequence_parallel_fused_ops.py:120-136]().
- **Synchronization**: Employs custom GPU kernels for busy-waiting on sequence numbers in shared memory, avoiding the host-side overhead of IPC events [xformers/ops/sequence_parallel_fused_ops.py:47-64]().

For details, see [Sequence Parallelism](#4.1).

**Sources:** [xformers/ops/sequence_parallel_fused_ops.py:26-66](), [xformers/ops/seqpar.py:209-366]()

## Model Parallelism

Model parallelism (specifically Tensor Parallelism) partitions individual layers across GPUs. xFormers provides specialized linear layers that integrate with sequence parallelism.

- **ColumnParallelLinear**: Partitions weights along the output dimension. When `sequence_parallel=True`, it uses `fused_allgather_and_linear` to ingest scattered sequence shards [xformers/ops/modpar_layers.py:45-105]().
- **RowParallelLinear**: Partitions weights along the input dimension. When `sequence_parallel=True`, it uses `fused_linear_and_reducescatter` to produce scattered sequence shards for the next layer [xformers/ops/modpar_layers.py:108-160]().
- **Fused Communication**: These layers automatically handle the necessary `all-gather` or `reduce-scatter` operations, either through standard collectives or the optimized fused path [xformers/ops/modpar_layers.py:95-101]().

For details, see [Model Parallelism](#4.2).

**Sources:** [xformers/ops/modpar_layers.py:45-160](), [xformers/ops/seqpar.py:12-23]()

## Tiled Matrix Multiplication

To support efficient fused operations, xFormers uses a tiled matrix multiplication approach. This is particularly effective for attention mechanisms where multiple projections (Q, K, V) can be processed together.

```mermaid
graph TB
    subgraph "tiled_matmul Architecture"
        direction TB
        Input["Tile Grids<br/>List[List[Tensor]]"]
        Check{"Backend<br/>Selection"}
        Triton["Triton Kernel<br/>(Fused Tiles)"]
        Fallback["Torch MM Loop<br/>(Sequential)"]
        Output["Result Grid"]
    end

    Input --> Check
    Check -- "SM80+, <=3 tiles" --> Triton
    Check -- "Fallback" --> Fallback
    Triton --> Output
    Fallback --> Output

    subgraph "Code Entities"
        Triton --- T1["_launch_triton_matmul"]
        Fallback --- F1["torch.mm + addmm_"]
        Input --- I1["check_inputs"]
    end
```

- **Wave Quantization Avoidance**: By processing multiple tiles in a single kernel launch, it improves GPU utilization [xformers/ops/tiled_matmul.py:145-150]().
- **Triton Integration**: Uses a custom Triton kernel when the number of tiles is small (≤3) and hardware supports it (SM 8.0+) [xformers/ops/tiled_matmul.py:150-158]().

**Sources:** [xformers/ops/tiled_matmul.py:16-29](), [xformers/ops/tiled_matmul.py:137-166]()

## System Integration

The following diagram illustrates how the high-level distributed layers interact with the low-level communication and computation primitives.

```mermaid
graph TD
    subgraph "Natural Language: Model Layers"
        CPL["ColumnParallelLinear"]
        RPL["RowParallelLinear"]
    end

    subgraph "Code Entity: Sequence Parallel Ops"
        SPLM["sequence_parallel_leading_matmul"]
        SPTM["sequence_parallel_trailing_matmul"]
        FAGL["fused_allgather_and_linear"]
        FLRS["fused_linear_and_reducescatter"]
    end

    subgraph "Code Entity: Infrastructure"
        SYM["SymmetricMemory"]
        TM["tiled_matmul"]
        FPS["_FusedSequenceParallel"]
    end

    CPL -- "uses" --> SPLM
    RPL -- "uses" --> SPTM
    SPLM -- "calls" --> FAGL
    SPTM -- "calls" --> FLRS
    FAGL -- "manages" --> FPS
    FLRS -- "manages" --> FPS
    FAGL -- "computes" --> TM
    FLRS -- "computes" --> TM
    FPS -- "allocates" --> SYM
```

**Sources:** [xformers/ops/modpar_layers.py:96-156](), [xformers/ops/seqpar.py:41-237](), [xformers/ops/sequence_parallel_fused_ops.py:120-204]()

---

