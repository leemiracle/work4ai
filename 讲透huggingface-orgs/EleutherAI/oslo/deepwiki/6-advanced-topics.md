<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/oslo · page 6 Advanced Topics · fetched 2026-11-18 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [oslo/torch/distributed/_initializers/initializer_tensor_3d.py](oslo/torch/distributed/_initializers/initializer_tensor_3d.py)
- [oslo/torch/distributed/nn/__init__.py](oslo/torch/distributed/nn/__init__.py)
- [oslo/torch/distributed/nn/functional.py](oslo/torch/distributed/nn/functional.py)
- [oslo/torch/nn/parallel/tensor_parallel/utils.py](oslo/torch/nn/parallel/tensor_parallel/utils.py)

</details>



This page covers advanced usage patterns and lower-level implementation details for power users and contributors to the OSLO framework. The material here focuses on internal mechanisms, distributed communication primitives, development workflows, and optimization techniques that underpin OSLO's high-level APIs.

For basic usage of parallelization strategies, see [Parallelization Strategies](#2). For information about performance optimizations at the user level, see [Performance Optimizations](#5). For development setup and contribution guidelines, see [Development and Contributing](#6.2).

## Core Distributed Communication Primitives

OSLO's parallelization strategies are built on a foundation of distributed communication primitives that handle tensor synchronization across processes. These operations are implemented in the `oslo.torch.distributed.nn.functional` module and provide the building blocks for all higher-level parallelization strategies.

**Distributed Communication Architecture**

```mermaid
graph TB
    subgraph "High-Level APIs"
        TP["TensorParallel"]
        PP["PipelineParallel"] 
        DP["DataParallel"]
        EP["ExpertParallel"]
    end
    
    subgraph "Communication Primitives"
        AG["all_gather()"]
        RS["reduce_scatter()"]
        AR["all_reduce()"]
        BC["broadcast()"]
        RD["reduce()"]
        SC["scatter()"]
        SOL["scatter_object_list()"]
    end
    
    subgraph "Point-to-Point Operations"
        P2P["_P2P"]
        SEND["send()"]
        RECV["recv()"]
    end
    
    subgraph "Specialized Operations"
        RQK["ring_qk()"]
        RAV["ring_av()"]
        RINGQK["_RingQK"]
        RINGAV["_RingAV"]
    end
    
    subgraph "PyTorch Backend"
        DIST["torch.distributed"]
        NCCL["NCCL Backend"]
        GLOO["Gloo Backend"]
    end
    
    TP --> AG
    TP --> RS
    TP --> AR
    
    PP --> SEND
    PP --> RECV
    
    DP --> AR
    DP --> RS
    
    EP --> SOL
    EP --> AG
    
    AG --> DIST
    RS --> DIST
    AR --> DIST
    BC --> DIST
    RD --> DIST
    SC --> DIST
    SOL --> DIST
    
    SEND --> P2P
    RECV --> P2P
    P2P --> DIST
    
    RQK --> RINGQK
    RAV --> RINGAV
    RINGQK --> AG
    RINGAV --> AG
    
    DIST --> NCCL
    DIST --> GLOO
```

**Sources:** [oslo/torch/distributed/nn/functional.py:1-292]()

### Core Communication Operations

The fundamental communication operations support both synchronous and asynchronous execution patterns:

| Operation | Purpose | Key Parameters | Async Support |
|-----------|---------|----------------|---------------|
| `all_gather` | Gather tensors from all processes | `tensor`, `dim`, `parallel_context`, `parallel_mode` | Yes |
| `reduce_scatter` | Reduce and scatter results | `tensor`, `dim`, `op`, `parallel_context`, `parallel_mode` | Yes |
| `all_reduce` | Reduce across all processes | `tensor`, `op`, `parallel_context`, `parallel_mode` | Yes |
| `broadcast` | Broadcast from source rank | `tensor`, `src`, `parallel_context`, `parallel_mode` | Yes |
| `send`/`recv` | Point-to-point communication | `data`, `src_rank`, `dst_rank`, `parallel_context` | No |

**Sources:** [oslo/torch/distributed/nn/functional.py:43-195]()

### Process Group Management

All communication operations accept `parallel_context` and `parallel_mode` parameters that determine which process group to use. The system automatically handles:

- CPU vs GPU group selection based on `on_cpu` parameter
- Fallback to single-process execution when `world_size == 1`
- Proper tensor contiguity and device placement
- Backend-specific optimizations (NCCL vs Gloo)

**Sources:** [oslo/torch/distributed/nn/functional.py:63-67](), [oslo/torch/distributed/nn/functional.py:103-107]()

## Process Group Initialization Patterns

Complex parallelization strategies like 3D tensor parallelism require sophisticated process group topologies. OSLO uses a hierarchical initialization system that creates multiple interconnected process groups with specific communication patterns.

**3D Tensor Parallelism Process Group Architecture**

```mermaid
graph TD
    subgraph "Initialization Entry Point"
        TPI["TensorParallel3DGroupInitializer"]
    end
    
    subgraph "Group Calculators"
        NG["num_group = world_size // tensor_parallel_size"]
        CD["cubic_dim = tensor_parallel_size^(1/3)"]
    end
    
    subgraph "Specialized Initializers"
        INPUT["_TensorParallel3DInputGroupInitializer"]
        WEIGHT["_TensorParallel3DWeightGroupInitializer"] 
        OUTPUT["_TensorParallel3DOutputGroupInitializer"]
    end
    
    subgraph "Process Group Creation"
        IG["Input Groups<br/>ranks[i,j,*]"]
        WG["Weight Groups<br/>ranks[*,j,k]"]
        OG["Output Groups<br/>ranks[i,*,k]"]
    end
    
    subgraph "PyTorch Groups"
        DNG["dist.new_group(ranks)"]
        DNGCPU["dist.new_group(ranks, backend='gloo')"]
    end
    
    subgraph "ParallelMode Assignment"
        PMI["ParallelMode.TENSOR_3D_INPUT"]
        PMW["ParallelMode.TENSOR_3D_WEIGHT"]
        PMO["ParallelMode.TENSOR_3D_OUTPUT"]
    end
    
    TPI --> NG
    TPI --> CD
    
    TPI --> INPUT
    TPI --> WEIGHT  
    TPI --> OUTPUT
    
    INPUT --> IG
    WEIGHT --> WG
    OUTPUT --> OG
    
    IG --> DNG
    WG --> DNG
    OG --> DNG
    
    DNG --> DNGCPU
    
    INPUT --> PMI
    WEIGHT --> PMW
    OUTPUT --> PMO
```

**Sources:** [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:160-194]()

### 3D Process Group Mathematics

The 3D tensor parallelism strategy partitions processes into a cubic topology where each process participates in three different process groups:

- **Input Groups**: Processes that share the same `i` and `k` coordinates but vary in `j`
- **Weight Groups**: Processes that share the same `j` and `k` coordinates but vary in `i`  
- **Output Groups**: Processes that share the same `i` and `j` coordinates but vary in `k`

The rank calculation formula for a process at position `(i,j,k)` in the cube is:
```
rank = h * cubic_dim³ + i + cubic_dim * (j + cubic_dim * k)
```

Where `h` represents the tensor parallel group number when multiple such groups exist.

**Sources:** [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:36-41](), [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:163-167]()

### Initialization Validation

The system enforces strict mathematical constraints:

```python
assert self.tensor_parallel_size == self.cubic_dim**3
```

This ensures that the tensor parallel size is a perfect cube, which is required for the 3D algorithm to work correctly.

**Sources:** [oslo/torch/distributed/_initializers/initializer_tensor_3d.py:165-167]()

## Tensor Manipulation Utilities

OSLO provides a comprehensive set of utility functions for splitting and gathering tensors across different parallelization dimensions. These utilities are used internally by all parallelization strategies to partition model parameters and activations.

**Tensor Splitting and Gathering Operations**

```mermaid
graph LR
    subgraph "1D Operations"
        S1D["split_1d()"]
        G1D["gather_1d()"] 
    end
    
    subgraph "2D Operations"
        SB2D["split_batch_2d()"]
        S2D["split_2d()"]
        SE2D["split_embedding_2d()"]
        SL2D["split_layernorm_2d()"]
        SBI2D["split_bias_2d()"]
        G2D["gather_2d()"]
    end
    
    subgraph "2.5D Operations"
        SB25D["split_batch_2p5d()"]
        S25D["split_2p5d()"]
        SL25D["split_layernorm_2p5d()"]
        SBI25D["split_bias_2p5d()"]
        SE25D["split_embedding_2p5d()"]
        G25D["gather_2p5d()"]
    end
    
    subgraph "3D Operations"
        SB3D["split_batch_3d()"]
        SI3D["split_input_3d()"]
        SW3D["split_weight_3d()"]
        SL3D["split_layernorm_3d()"]
        SBI3D["split_bias_3d()"]
        SE3D["split_embedding_3d()"]
        GO3D["gather_output_3d()"]
    end
    
    subgraph "ParallelMode Usage"
        PM1D["ParallelMode.TENSOR_1D"]
        PM2DR["ParallelMode.TENSOR_2D_ROW"]
        PM2DC["ParallelMode.TENSOR_2D_COL"]
        PM25DR["ParallelMode.TENSOR_2P5D_ROW"]
        PM25DC["ParallelMode.TENSOR_2P5D_COL"]
        PM3DI["ParallelMode.TENSOR_3D_INPUT"]
        PM3DW["ParallelMode.TENSOR_3D_WEIGHT"]
        PM3DO["ParallelMode.TENSOR_3D_OUTPUT"]
    end
    
    S1D --> PM1D
    G1D --> PM1D
    
    S2D --> PM2DR
    S2D --> PM2DC
    G2D --> PM2DR
    G2D --> PM2DC
    
    S25D --> PM25DR
    S25D --> PM25DC
    G25D --> PM25DR
    G25D --> PM25DC
    
    SW3D --> PM3DI
    SW3D --> PM3DW
    SW3D --> PM3DO
    GO3D --> PM3DI
    GO3D --> PM3DW
    GO3D --> PM3DO
```

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/utils.py:1-227]()

### Dimension-Specific Splitting Patterns

Each parallelization strategy requires different tensor splitting patterns:

**1D Tensor Parallelism:**
- Simple chunking along a specified dimension
- Uses `tensor.chunk(world_size, dim=dim)[local_rank]`

**2D Tensor Parallelism (SUMMA Algorithm):**
- Splits along both row and column dimensions
- Sequential application: first split by columns, then by rows
- Different patterns for embeddings, layer norms, and biases

**2.5D Tensor Parallelism (Enhanced SUMMA):**
- Adds depth partitioning to 2D approach
- Batch dimension splitting for input tensors
- Specialized handling for different layer types

**3D Tensor Parallelism (Cubic Algorithm):**
- Three-dimensional partitioning across input, weight, and output dimensions
- Complex gather operation requiring three sequential `all_gather` calls
- Careful coordinate management for proper reconstruction

**Sources:** [oslo/torch/nn/parallel/tensor_parallel/utils.py:7-11](), [oslo/torch/nn/parallel/tensor_parallel/utils.py:32-39](), [oslo/torch/nn/parallel/tensor_parallel/utils.py:95-102](), [oslo/torch/nn/parallel/tensor_parallel/utils.py:170-181]()

## Development and Contribution Workflow

OSLO maintains code quality through automated tooling and continuous integration. The development workflow enforces consistency and prevents common issues through pre-commit hooks and automated testing.

### Pre-commit Hook Configuration

The project uses multiple code quality tools configured in `.pre-commit-config.yaml`:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `check-ast` | Python syntax validation | Built-in hook |
| `black` | Code formatting | Python 3.8, consistent style |
| `clang-format` | C++/CUDA formatting | For custom kernels |
| `codespell` | Spelling checker | Custom ignore list for technical terms |
| `check-added-large-files` | File size limits | 500KB maximum |

**Sources:** [.pre-commit-config.yaml:6-47]()

### Continuous Integration Pipeline

The GitHub Actions workflow validates all pull requests:

```yaml
name: Pull Request
on: [pull_request]
jobs:
  pre-commit:
    runs-on: ubuntu-20.04
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: 3.8
      - uses: pre-commit/action@v2.0.3
```

**Sources:** [.github/workflows/pull_request.yml:1-14]()

### Code Style Requirements

- **Python**: Formatted with Black using Python 3.8 compatibility
- **C++/CUDA**: Formatted with clang-format for kernel implementations  
- **Documentation**: Spell-checked with custom technical vocabulary
- **Files**: Unix line endings (LF), no trailing whitespace, proper encoding

**Sources:** [.pre-commit-config.yaml:33-37](), [.pre-commit-config.yaml:28-31](), [.pre-commit-config.yaml:39-47]()

## Ring Attention Implementation

OSLO includes optimized ring attention mechanisms that enable memory-efficient attention computation across multiple devices. This is particularly useful for long sequence processing where attention matrices become prohibitively large.

### Ring Attention Operations

The ring attention implementation splits the attention computation into two phases:

1. **Query-Key Phase** (`ring_qk`): Computes attention scores in a ring-reduce pattern
2. **Attention-Value Phase** (`ring_av`): Applies attention weights to values using ring communication

```python
def ring_qk(sub_q: Tensor, sub_k: Tensor, parallel_context: ParallelContext):
    return _RingQK.apply(sub_q, sub_k, parallel_context)

def ring_av(sub_attn: Tensor, sub_v: Tensor, parallel_context: ParallelContext):
    return _RingAV.apply(sub_attn, sub_v, parallel_context)
```

These functions use custom autograd operations (`_RingQK` and `_RingAV`) that implement both forward and backward passes with proper gradient handling across the ring topology.

**Sources:** [oslo/torch/distributed/nn/functional.py:286-291](), [oslo/torch/distributed/nn/_ring_self_attention.py]()

### Memory Efficiency Benefits

Ring attention reduces peak memory usage from O(sequence_length²) to O(sequence_length²/num_devices) while maintaining computational equivalence to standard attention. This enables processing of sequences that would otherwise exceed GPU memory limits.

**Sources:** [oslo/torch/distributed/nn/functional.py:10]()

---

